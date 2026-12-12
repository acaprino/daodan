# Review recall on known defects

## Status

Not measured yet. The scorer and its test are here; the launcher that runs a review without a person is not written,
because the harness that hosts it is not chosen (`## Limits`). No case is bound yet.

## Question

Given a repository at a pinned commit and a list of defects known to be in it, which the reviewers never see, how
many of them does a Senior Review of the whole content find, and how much do the map's context, the flow units and
the map's read-only queries each add?

## Component

| Part | Code |
| --- | --- |
| The review procedure | `plugins/senior-review/skills/` (`review-method`, `review-preparation`, `review-quality-gates`, `review-consolidation`) |
| The worker of every job | `plugins/senior-review/roles/isolated-worker.md` |
| The reviewers | `daodan/review/catalog.toml`, `daodan/review/roles/`, `daodan/review/reviewer-common.md` |
| Jobs, groups and coverage | `daodan/core/composition.py` (`coverage_groups`, `account`) |
| Flow units and cut links | `daodan/core/flows.py` (`units`) |
| The map's tools | `daodan/core/mcp_server.py` |

## Method

A case is a repository at a pinned commit and its known defects, in the format `score.py` documents. A case is kept
outside this repository, which is public: a list of defects that the reviewers, or a model trained later, can read
is no longer blind, and the defects of a private project are not published here. A defect is `confirmed` once it is
checked against the project's own contract; an unconfirmed one is reported and stays out of recall.

Each run is a review of the whole content (`full` basis) of the case, with the map complete and fresh, in one of
these configurations. Model, harness, review mode, perimeter and byte budget are the same in all of them.

| Configuration | What differs |
| --- | --- |
| A | `--no-context`: the shared context is off |
| B | The review as it is: map and ordinary context, groups packed by path |
| C | B, with `coverage.units` taken from `daodan flows units` and the cut links given to the jobs that hold an end |
| D | C, with the map's read-only queries among the worker's tools |

C and D are measured when the product can run them. Each configuration is run three times on each case. A judge
who knows the case gives every finding of the consolidated report a verdict in `matches.json`: a known defect, a
real defect the case does not list (`new`), or not a defect (`false`). Then:

```bash
python benchmarks/review-recall/score.py CASE.json RUN_DIR [RUN_DIR ...]
python -m pytest benchmarks/review-recall/test_score.py -q
```

It prints, for each run, the defects found and missed, recall on the confirmed defects, precision (withheld while a
finding has no verdict), false positives, new defects, tokens, seconds and tokens for each real defect; and for each
configuration, in how many runs each defect was found, the medians and the range of recall.

## Decision rule

Written before any measure. A step from one configuration to the next (B to C, C to D) is adopted when, on at
least two cases from different projects, all three hold on each of them:

1. the lowest recall of the three runs after the step is above the highest recall of the three runs before it;
2. median precision falls by no more than 10 points;
3. median tokens grow to no more than 1.5 times.

A step that passes on one case only is not adopted: it stays a gap with its cause. A is the reference for what the
shared context is worth and decides nothing. A defect found in no run of any configuration is a gap of the
reviewers or of the map, named with the defect, and never a reason for a rule about that defect.

## Result

None yet.

## Limits

- A review is run by a host agent that loads the plugin, its skills, its worker and the map's MCP server. Which
  harness does that without a person, and with which model, is not decided; the launcher waits for it.
- The verdicts of `matches.json` are a judgement. One judge gives them for every run of a case, without knowing the
  configuration of the run.
- Three runs for each configuration show a difference only when the ranges do not overlap; a smaller difference is
  not measured by this benchmark.
- Two cases decide a step; they do not say how the review does on other stacks.
