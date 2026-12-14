# Can a scan with no rules offer every call site to the model?

Status: measured once on 14 December 2026. Rule A alone passes the decision rule on this set.

[The proposed decision](../../docs/adr/2026-12-13-find-addresses-and-connections-in-daodan-not-in-the-stack-recognizer.md)
has a scan that finds candidate sites and decides nothing, and a model that judges each one. Its first open choice
is what makes an expression a candidate. Two forces pull apart: a site the scan loses is one the model never sees,
and the cost of the judgement grows with the number of sites.

## Protocol fixed before running the scan

Use the 20 projects of [cases.json](cases.json) at their pinned commits, with the labels of [corpus.md](corpus.md)
unchanged. Read regular source and configuration files from the inventory. Never run a project.

A candidate is a string node, with or without interpolated parts, selected by grammar from the syntax tree
(`daodan/core/languages/_treesitter.py`), outside comments, whose fixed text satisfies one of these rules. No rule
names a service, a library, a function or an identifier.

| Rule | A candidate when the fixed text |
|---|---|
| A, scheme | contains `://` |
| B, authority | has a dot-separated name that the standard URL parser accepts as a hostname with a public suffix shape, and no whitespace |
| C, path | starts with `/` and has a second `/` or an interpolated part |

Measure each of A, A+B and A+B+C, on Modal, once per project:

- candidates per project and per 1,000 inventoried files, and the bytes of the rows a model would receive with three
  lines of context on each side;
- for each of the 20 labelled sites: whether its line is a candidate, and whether the line of its `proof` (the
  binding or the literal) is a candidate;
- scan time and peak memory of the Python worker.

## Decision rule

- A rule set is kept only if the labelled line or its proof line is a candidate in all 20 projects, cases 8, 14 and
  15 included. One missed project rejects the set.
- Among the sets kept, take the one with the fewest candidates.
- If no set is kept, the missed sites are reported with their syntax and the rules are not widened to fit them: a
  case seen on one project gets no rule of its own.
- If the smallest kept set gives more than 500 candidates on the median project, the count is reported as a cost
  the owner has to accept before anything is built.

## What this cannot show

The 20 projects were chosen by searching for interpolated Telegram, OpenAI, GitHub and Twilio hostnames. They say
whether the scan loses known sites. They do not estimate recall on a random repository, nor how well a model judges
a site: that is a second measure, on the same labels, after a rule set is kept.

## Result on 14 December 2026

One serial run of [candidates.py](candidates.py) on Modal at `5004c8f5` plus the fix for the mixed case's two proof
lines: 21 tests passed in 109.85 s. The scan read 40,470 source files of the eleven grammars it has, with none
unreadable. Configuration files (JSON, YAML, dotenv) were not scanned. Peak Python memory was 144,580 KiB, as a high
water across the whole serial run.

| Rule set | Labelled line is a candidate | Proof line is a candidate | Median per project | Largest | Total |
|---|---:|---:|---:|---:|---:|
| A | 20 of 20 | 5 of 20 | 295 | 4,887 | 20,830 |
| A+B | 20 of 20 | 19 of 20 | 2,122 | 51,342 | 182,483 |
| A+B+C | 20 of 20 | 19 of 20 | 2,835 | 58,576 | 216,658 |

By the rule fixed above, A is kept: every labelled line is a candidate, cases 8, 14 and 15 included, with the fewest
candidates, and its median of 295 is under 500. With three lines of context on each side, A's rows are 112,529
bytes on the median project and 2,324,043 on the largest. These bytes count overlapping contexts twice and are an
upper bound.

Three limits on reading this:

- All 20 labelled lines hold `://` because the set was found by searching for interpolated URLs. A site that joins a
  bare hostname bound elsewhere to a path has no `://` on its line. Only B sees its binding, at seven times the
  candidates. This set cannot say how often that form occurs.
- A offers the use site and, for 15 of the 20, not the line that binds the variable. The model would need that
  binding in its context to name the host. Three lines on each side do not reach it: in case 14 the binding is at
  line 26 and the site at line 80.
- A counts every string with `://`: tests, documentation links, XML namespaces, repeated literals. No deduplication
  and no perimeter were applied.

| # | Project | Files | A | A+B | A+B+C | A context bytes | ms |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | PiniShv/MergeStory | 580 | 705 | 7367 | 7954 | 224726 | 3479 |
| 2 | teydra/OpenAutark | 5128 | 3822 | 51342 | 53081 | 2324043 | 11789 |
| 3 | rawdash/rawdash | 739 | 638 | 2194 | 3058 | 159078 | 1315 |
| 4 | egornomic/feedfold | 333 | 689 | 1995 | 2841 | 230736 | 671 |
| 5 | diffary/chanel_radar | 19 | 25 | 37 | 38 | 7038 | 16 |
| 6 | csjophon/AIi18n | 54 | 8 | 53 | 85 | 1896 | 32 |
| 7 | manusa/electronim | 164 | 210 | 543 | 562 | 72308 | 206 |
| 8 | InspectorHub/OpenInspection | 5812 | 1715 | 15091 | 21290 | 637026 | 8777 |
| 9 | ma2za/telegram-llm-bot | 55 | 24 | 79 | 98 | 7257 | 50 |
| 10 | ramseyroot/skeleton-crew | 689 | 69 | 3002 | 3079 | 29869 | 684 |
| 11 | levi-xy/vantage | 456 | 281 | 782 | 1778 | 86254 | 1180 |
| 12 | qertis/telegram-bot-api-express | 3 | 4 | 6 | 8 | 797 | 6 |
| 13 | experientiallabs/experiential | 2721 | 2550 | 11154 | 12478 | 867333 | 7736 |
| 14 | Yeraze/meshmonitor | 6721 | 2803 | 47059 | 58576 | 944399 | 14196 |
| 15 | OpenDigitalProductFactory/opendigitalproductfactory | 14330 | 4887 | 28769 | 36648 | 1790330 | 24984 |
| 16 | telegraf/telegraf | 63 | 161 | 309 | 325 | 39758 | 130 |
| 17 | grammyjs/grammY | 45 | 229 | 363 | 364 | 69912 | 157 |
| 18 | openai/openai-node | 1163 | 1463 | 8094 | 8990 | 453945 | 2597 |
| 19 | healthchecks/healthchecks | 699 | 309 | 2153 | 2576 | 138059 | 804 |
| 20 | atuinsh/atuin | 696 | 238 | 2091 | 2829 | 86998 | 2356 |
