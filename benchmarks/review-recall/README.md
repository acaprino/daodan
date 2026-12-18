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
| The worker of every job | `plugins/senior-review/roles/isolated-worker.md`; in D, for discovery jobs, `isolated-worker-map.md` |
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
| A | `--no-context`: the shared context is off, and `composition bind` binds `map: null` |
| B | `--no-flow-units --no-map-tools`: map and ordinary context, groups packed by path; `composition bind` binds `map` to the `changes.json` of the map's freshness gate, and every discovery job carries its documents |
| C | `--no-map-tools`: B, with `coverage.units` taken from `daodan flows units` and the cut links given to the jobs that hold an end |
| D | No flag, the review as it is: C, with each discovery job on the worker that may query the map's run (`codebase_map_graph`, `codebase_map_trace`) |

Each configuration is run three times on each case, each run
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
(`--resume-from --run-name review`), then `/senior-review:review-method` on the case's `target` (`.` when it names
none), on the `full` basis. Each session loads the two plugins of this repository from their folders and the user's settings alone (`--setting-sources user`, so
the case's own hooks never run outside Kiri; a case with a root `.mcp.json` is refused), has the web tools denied,
the fork subagent off as in an interactive session, and a spending cap (`--max-usd`, 30 dollars unless given).
RUN_DIR receives `run.json` (configuration, model, findings of `final-report.json`, tokens and cost of every model
call, subagents included, seconds, for each session the plugins and servers it loaded and the tools it called, and
the review's use of the map),
the two sessions' event streams, `final-report.json` and the review's HTML and Markdown reports. A run whose sessions did not load both plugins
and the map's server is `invalid`, and one whose session ended in error is `map_failed` or `review_failed` with its
cause; none of these is scored. A run that is not what its configuration claims is `invalid` too. The launcher
reads the newest prepared review written during the review (the bind's `--out`, known by its schema) and the review's
stream. A discovery worker is a subagent that wrote the result of a discovery job (its `output_path`). A is invalid
when the bind bound a map or a discovery worker read a file under `.daodan/map/` (a run's folder or the published
mirror). B, C and D are invalid when no prepared review was written, its `map` is `null`, or a
discovery job carries no map. A and B are invalid when the bind bound the units of `flows units`, C and D when it did not. D is invalid when the bind gave no job the map's run to query (`map_run`) or a worker of such a job ran on another agent than `isolated-worker-map`; A, B and C are invalid when the bind gave it or a discovery worker called a map tool. Whether the workers then read the map, or asked it anything, is the review's outcome, not its configuration,
and is scored: `map_read_rate` is the share of the workers of the jobs that carry the map that Read each of their
documents. A job whose result no worker wrote stays open in the review's own coverage. Verifiers and the critic may
read the map in every configuration and are not counted. `run.json` keeps the bound map, each discovery job's
documents, the ones its workers did not read and `map_read_rate`, then the files at the other end of each job's cut
links, the ones its workers did not read and `cut_read_rate`, the share read, each job's `map_run` and the agents its workers ran on, `map_queries`, the discovery workers' calls of a map tool, and `uncertain_queries`, those that asked for uncertain alternatives (`map_use`), and the reasons (`not_as_claimed`);
`test_modal_review.py` holds the check on a hand-made stream. A failed map session ends the run before the review, which would measure nothing. The Modal secret `--llm-secret` names (`claude-code` unless
given) gives `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN`; `--git-secret` names the one that gives
`CASE_GIT_TOKEN` for a private repository, used by the checkout alone. `--endpoint PROFILE` with
`--llm-secret daodan-llm` runs both sessions on the model of a profile of `.mukade/endpoints.json` instead
(`/v1/messages`, every alias and subagent on the profile's model, compaction at its window); `janura-bench`,
`openrouter-sonnet` and `openrouter-qwen-27b` answered it on 18 December 2026. Claude Code prices a model it does not
know at Opus's price, so `cost_usd` is not what the gateway bills, and `--max-usd` stops a session on that price: the
first run on `typer` stopped its review at 30 such dollars.

A judge
who knows the case gives every finding of the consolidated report a verdict in `matches.json`: a known defect, a
real defect the case does not list (`new`), or not a defect (`false`). Then:

```bash
python benchmarks/review-recall/score.py CASE.json RUN_DIR [RUN_DIR ...]
python -m pytest benchmarks/review-recall -q
```

The judge also lists, in `named.json`, the case's defects that the run's map documents (`02-interfaces.md`,
`05-risks.md`) name: each run builds its own map, A's included. Without the file the split below is withheld.

It refuses a run whose `state` is not `reported`. It prints, for each run, the defects found and missed, recall on
the confirmed defects, recall on the confirmed defects the map named and on those it did not name, precision
(withheld while a finding has no verdict), false positives, new defects, tokens, seconds and tokens for each real
defect, the findings for each `premise_provenance` (all `independent` in A), how many cite a line of a map
document in their evidence (`05-risks.md:42`), `map_read_rate`, `cut_read_rate`, `map_queries` and `uncertain_queries`; and for each configuration, in how many runs each
defect was found, the medians and the range of recall. B finding fewer of the defects the map did not name than A is the map anchoring the
workers.

## Decision rule

Written before any measure; the third condition was changed from tokens to dollars on 12 December 2026, after the
trial on `typer` and before any measure of the review: of its 11.8 million tokens most were cache reads, which cost
a tenth of the others, so tokens do not say what a step costs. On 18 December 2026 the owner decided that the review
binds the flow units and the map's queries by default with a bound map, before any measure of C or D: the
conditions are unchanged and now decide whether each stays. A step from one configuration to the next (B to C, C to
D) stays the default when, on at least two cases from different projects, all three hold on each of them:

1. the lowest recall of the three runs after the step is above the highest recall of the three runs before it;
2. median precision falls by no more than 10 points;
3. median cost in dollars grows to no more than 1.5 times.

A step measured on two cases that does not pass goes back to a request, off unless a flag asks for it, and stays a
gap with its cause. Until two cases are measured the default stands. A is the reference for what the
shared context is worth and decides no step from B onward. A defect found in no run of any configuration is a gap of
the reviewers or of the map, named with the defect, and never a reason for a rule about that defect.

The rule for the bound map (B against A) is written in the same way, on 12 December 2026, before any measure of B. The bound map
stays the default when, on at least two cases from different projects, B against A meets the three conditions above
and B's median `unnamed_recall` is not below A's. Otherwise the coordinator binds `map: null` by default and the
map's binding becomes a gap with its cause.

## Result

None yet. Eight trials on `typer` checked the launcher and the method, not the review's recall: the case lists no
defect. Trials 1 to 4 ran configuration B on Claude Sonnet (12 December 2026), trials 5 to 8 configuration D
(18 December 2026), through `--endpoint`.

| Trial | What happened | Cost |
| --- | --- | --- |
| 1 | Image, checkout, static pipeline (no step failed), Secretlint, both plugins and the map's server loaded; both sessions ended at their first turn on the subscription's weekly limit | 0 dollars |
| 2 | The map skill resumed the run, completed phases 0–7 and published it in 12 minutes, wrote one link rule and a partial system map (292 of 539 entry points). The review of the whole repository bound 205 discovery jobs (14 roles over 765 files, `deep`), estimated 110 to 238 million tokens before verification, and stopped before dispatch because the session's cap of 25 dollars could not finish it: `final-report.json` says `INCOMPLETE`, no finding | 3.35 dollars (map 2.93, review 0.42) |
| 3 | Target `typer` (35 files). Map as in trial 2. The review chose two roles, bound 8 jobs at `standard` rigor, dispatched them to the plugin's isolated workers and wrote a complete report: 25 findings (8 Medium, 17 Low), none verified, because the rigor verifies only Critical and High. 22 minutes, 29.2 million tokens | 10.03 dollars (map 3.46, review 6.57) |
| 4 | The same case after the fixes below. The review found the map fresh (no file changed); every worker delivered once and was accepted. 33 findings (11 Medium, 22 Low), none verified; they include 18 of trial 3's 25. 23 minutes, 26.6 million tokens | 8.51 dollars (map 4.08, review 4.43) |
| 5 | D on `janura-bench` (Qwen). Map complete. The review stopped at `--max-usd 30`, priced by Claude Code at Opus's price, with 7 of 10 jobs delivered, all on `isolated-worker-map`. The workers called `codebase_map_trace` and `codebase_map_graph` 6 times: 5 answers, and one `graph` of 6 files (293,863 characters) over Claude Code's limit for a tool's answer | internal gateway |
| 6 | Trial 5 with `--max-usd 500`. All 10 jobs delivered 51 findings and three verifiers wrote their verdict; then the gateway answered 502 and refused connections through Claude Code's 10 retries, before the consolidation: `review_failed`, no report. 2 map queries | internal gateway |
| 7 | D on `openrouter-sonnet`. Seven minutes into the map OpenRouter refused the key (401 «User not found»): `map_failed` | 0.68 dollars |
| 8 | Trial 7 with a valid key. Complete report: 15 jobs, each delivered by one worker on `isolated-worker-map`; every worker read both map documents (`map_read_rate` 1.0), 63% of the files at the other end of their cut links, and asked the map nothing (`map_queries` 0, no tool error). 95 findings (25 Medium, 70 Low), none verified; 18 of `mixed` provenance. 46 minutes, 53.4 million tokens | 28.58 dollars at list price (map 7.98, review 20.60) |

What the second trial shows for the method: a review of a whole repository's content costs far more than a cap a
benchmark can repeat twelve times, so a case names the folder the review covers (`target`), the same in every
configuration, and the map stays whole.

The third trial did not measure B. The review checks the map's freshness with `daodan snapshot diff`, whose first
argument is the run's folder; the review passed the run's name, and the command, which accepts a folder that does
not exist, reported all 765 files changed. The review then used the map only as leads and no worker opened it,
although the map session's own check of the same run had found no file changed. Every worker's first delivery was
also refused by `composition account`: the worker's contract names `member_results` but not the keys of its rows,
so the review resumed every worker to deliver again. A reading of the source, without running it, upholds
all 25 findings, at a severity of Medium for 3 and Low for 22; two are defects of the vendored Click that Click 8.4.0
fixed. Since this trial `run.json` sums the turns of every wake-up of a session and counts the hook events.

Before the fourth trial `snapshot diff` began to refuse a parent folder that does not exist, the review's
instruction named the run's folder and its target, and the worker's contract the keys of `member_results`. The
fourth trial did not measure B either: the review put nothing of the map in the workers' briefs (it skipped the
«Codebase Map Context» step of `code-review.md`) and no worker opened the map, so it ran as A would. Yet the map's
own `05-risks.md` already named 11 of its 33 findings, the first five Medium among them. A reading of the source
upholds the 14 findings trial 3 did not have (13 Low, one latent) and refutes a new claim on one it had; 7 of trial
3's findings were not found again, so two runs of one configuration differ by about a third of their findings. Since this trial `run.json` keeps
the guard's refusals, the report's status and both reports. Under the validity rule of `## Method`, written after it,
trial 4 would have been invalid as B because its prepared review has no `map`; its 8 workers also made 182 Read
calls, none of a map document.

## Limits

- The model is Claude through Claude Code, not the internal gateway: the owner's choice for this benchmark
  (12 December 2026), because the plugin's worker, hook and tools are declared in Claude Code's format.
- A `claude -p` session loads the plugins' worker and MCP server from `--plugin-dir`, and the map skill completes a
  map as the unprivileged user on the run that root prepared (trials 2 and 3). Whether the review guard's hook runs
  is in the hook events that `run.json` counts, from the run after trial 3.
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
- C and D have never run. For D the first trial shows whether a worker registered by one plugin gets the two
  tools of the other plugin's server: `run.json` keeps the agent each discovery worker ran on and its calls of a
  map tool. A worker that could not call them leaves `map_queries` at 0 and tool errors in the review's stream.
