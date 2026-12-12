# Review recall on known defects

## Status

Not measured yet, and the launcher has never run: nothing is run on the machine that wrote it. Its first run is a
trial on a small public project, to see that the two sessions load the plugins and leave a report, before any case
is measured. No case is bound yet.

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

Each run is a review of the whole content (`full` basis) of the case's `target`, a folder of the repository that
holds the code the known defects are in (the whole repository when the case names none), with the map of the whole
repository complete and fresh, in one of these configurations. Model, harness, review mode, target and byte budget
are the same in all of them.

| Configuration | What differs |
| --- | --- |
| A | `--no-context`: the shared context is off |
| B | The review as it is: map and ordinary context, groups packed by path |
| C | B, with `coverage.units` taken from `daodan flows units` and the cut links given to the jobs that hold an end |
| D | C, with the map's read-only queries among the worker's tools |

C and D are measured when the product can run them. Each configuration is run three times on each case, each run
started by hand, because a run costs the VM and the model's tokens:

```bash
modal run benchmarks/review-recall/modal_review.py --case CASE.json --configuration B --model MODEL --out RUN_DIR
```

`modal_review.py` refuses a tree with changes under `daodan/`, `plugins/` or this folder, so `run.json` names the
code that ran, and sends only the case's `source` to a Modal VM. There, as root, it fetches the commit by URL and
leaves no remote, so no later commit (a fix of a known defect) can be fetched; then it creates the run, runs
Daodan's static pipeline in Kiri (`run_commands="none"`, every public host answered «once» for that analysis, the
answers kept in `run.json`) and fetches Secretlint. Then, as an unprivileged user in the project's folder, Claude
Code (the version pinned in the script) runs two sessions without a person: the map skill on that run
(`--resume-from --run-name review`), then `/senior-review:review-method .` on the `full` basis. Each session loads
the two plugins of this repository from their folders and the user's settings alone (`--setting-sources user`, so
the case's own hooks never run outside Kiri; a case with a root `.mcp.json` is refused), has the web tools denied,
the fork subagent off as in an interactive session, and a spending cap (`--max-usd`, 30 dollars unless given).
RUN_DIR receives `run.json` (configuration, model, findings of `final-report.json`, tokens and cost of every model
call, subagents included, seconds, and for each session the plugins and servers it loaded and the tools it called),
the two sessions' event streams, `final-report.json` and `report.md`. A run whose sessions did not load both plugins
and the map's server is `invalid`, and one whose session ended in error is `map_failed` or `review_failed` with its
cause; neither is scored. A failed map session ends the run before the review, which would measure nothing. The Modal secret `--llm-secret` names (`claude-code` unless
given) gives `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN`; `--git-secret` names the one that gives
`CASE_GIT_TOKEN` for a private repository, used by the checkout alone.

A judge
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

Written before any measure; the third condition was changed from tokens to dollars on 12 December 2026, after the
trial on `typer` and before any measure of the review: of its 11.8 million tokens most were cache reads, which cost
a tenth of the others, so tokens do not say what a step costs. A step from one configuration to the next (B to C, C to D) is adopted when, on at
least two cases from different projects, all three hold on each of them:

1. the lowest recall of the three runs after the step is above the highest recall of the three runs before it;
2. median precision falls by no more than 10 points;
3. median cost in dollars grows to no more than 1.5 times.

A step that passes on one case only is not adopted: it stays a gap with its cause. A is the reference for what the
shared context is worth and decides nothing. A defect found in no run of any configuration is a gap of the
reviewers or of the map, named with the defect, and never a reason for a rule about that defect.

## Result

None yet. Two trials on `typer` (configuration B, Claude Sonnet, 12 December 2026) checked the launcher, not the
review:

| Trial | What happened | Cost |
| --- | --- | --- |
| 1 | Image, checkout, static pipeline (no step failed), Secretlint, both plugins and the map's server loaded; both sessions ended at their first turn on the subscription's weekly limit | 0 dollars |
| 2 | The map skill resumed the run, completed phases 0–7 and published it in 12 minutes, wrote one link rule and a partial system map (292 of 539 entry points). The review of the whole repository bound 205 discovery jobs (14 roles over 765 files, `deep`), estimated 110 to 238 million tokens before verification, and stopped before dispatch because the session's cap of 25 dollars could not finish it: `final-report.json` says `INCOMPLETE`, no finding | 3.35 dollars (map 2.93, review 0.42) |

What the second trial shows for the method: a review of a whole repository's content costs far more than a cap a
benchmark can repeat twelve times, so a case names the folder the review covers (`target`), the same in every
configuration, and the map stays whole.

## Limits

- The model is Claude through Claude Code, not the internal gateway: the owner's choice for this benchmark
  (12 December 2026), because the plugin's worker, hook and tools are declared in Claude Code's format.
- Whether a `claude -p` session loads a plugin's worker, hook and MCP server from `--plugin-dir`, and whether the
  map skill completes a map as an unprivileged user on a run that root prepared, is what the first trial run shows.
- The tokens of `run.json` are those of every model call (`modelUsage`), subagents included, cache reads among
  them; cost in dollars is the figure the decision rule compares.
- The sessions' network stays open (the dependency reviewers check registries): a reviewer with a shell can still
  read the case's issue tracker. Before a case whose defects are written in its tracker is measured, the sessions'
  network is cut down to the model's API.
- An OAuth token of a subscription brings the account's own plugins into the session beside the two of this
  repository (the trial of 12 December 2026 loaded three); `run.json` lists them. An API key of the Console does
  not, and gives the cost in dollars; it is the key to measure with.
- As the unprivileged user, the sessions cannot start Kiri: the checks that need Daodan's container are gaps of
  the review measured.
- The verdicts of `matches.json` are a judgement. One judge gives them for every run of a case, without knowing the
  configuration of the run.
- Three runs for each configuration show a difference only when the ranges do not overlap; a smaller difference is
  not measured by this benchmark.
- Two cases decide a step; they do not say how the review does on other stacks.
