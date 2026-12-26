# Review recall on known defects

## Status

D17.1 has two pinned cases for D17.2, each with three confirmed defects and three correct controls.
Neither edition below has a scored run. The two Sonnet scores in [the earlier Ethel trials](#ethel-app-core)
belong to the second edition of that case. The trials on `typer` check the method. The defaults stand until
two cases have been measured.

One reviewer has a measure of its own: [interface layers](interface-layers.md).

## Question

Given a repository at a pinned commit and a list of defects known to be in it, which the reviewers never see, how
many of them does a Senior Review of the whole content find, and how much do the map's context, the flow units and
the map's read-only queries each add? And where a defect is missed, at which step did the map's evidence stop on its
way to a reviewer?

## Component

| Part | Code |
| --- | --- |
| The review procedure | `plugins/senior-review/skills/` (`review-method`, `review-preparation`, `review-quality-gates`, `review-consolidation`) |
| The worker of every job | `plugins/senior-review/roles/isolated-worker.md`; in `map-queries`, for discovery jobs, `isolated-worker-map.md` |
| The reviewers | `daodan/review/catalog.toml`, `daodan/review/roles/`, `daodan/review/reviewer-common.md` |
| Jobs, groups and coverage | `daodan/core/composition.py` (`coverage_groups`, `account`) |
| Flow units and cut links | `daodan/core/flows.py` (`units`) |
| The map's tools | `daodan/core/mcp_server.py` |

## Cases in this repository

`cases/rental-desk-py/` is a test project written for this benchmark: a rental desk in Python 3.12 (FastAPI server,
Typer command line, SQLite), about 295 kB under `src/`, with its own README, pinned dependencies and tests. It is the
tree of commit `c59225961b798d559b48afa08c977f1843d4d122` of the case `rental-desk-py`. Its list of known defects,
their fixes and the tests that prove them are not here: they stay with the case, outside this repository.

## D17.1 · Cases for the next measurement

| Case | Review target | Tracked files in target | Requested reviewers | Effective rigor |
| --- | --- | ---: | ---: | --- |
| `ethel-app-core-d17` | `backend/app-core/src` | 77 | 3 | standard |
| `rental-desk-py-d17` | `src` | 98 | 11 | deep |

Both keys are new. The original private files were unavailable. Four Ethel releases share the target tree
and the 29 subsequent non-merge commits described in [PR 136](https://github.com/acaprino/daodan/pull/136).
We pinned the latest of those releases and compared its contract with the subsequent changes. Those counts
alone cannot identify the original checkout or verdicts. Keep the historical scores separate.

Rental Desk uses a standalone root commit `77c82f26b149433524c28fd4c6e27b1e89c9a7af` with the exact 117-file
tree of `bb87f2b3f:benchmarks/review-recall/cases/rental-desk-py` from [PR 113](https://github.com/acaprino/daodan/pull/113).
The map covers that project alone. Its own shop rules and existing tests supply the expectations.
The standalone `typer` project still has no annotated defects. Its recall is undefined and it never counts
towards the two projects in the decision rule.

For each project the judge recorded the location, reachable input, expected and actual behaviour, consequence,
independent evidence and files needed together. Each defect has a nearby correct example in a separate
`controls` list. A finding contradicted by that control gets `false` for that specific claim. Other findings
in the same file still need judgement. Only confirmed entries in `defects` enter the denominator.
Confirmation was by source inspection. The private regression tests have not run.

At Daodan `955da3278`, `review_roster compute` used the target's tracked paths on a content basis with
`--shape branch --kind changeset --rigor standard` and no map. The current catalog includes Rust and the
path rules add a specialist on Ethel. Sensitive paths raise Rental Desk to `deep`. Hold the resulting
role lists fixed across configurations. D17.2 still has to verify actual assignments, coverage and cost.

### Keeping the two editions blind and recoverable

Keep the two archives outside Daodan and the run folders. [d17-1.sha256](d17-1.sha256) identifies the
exact copies. On the judge's machine extract both in a private directory and run
`sha256sum -c /path/to/daodan/benchmarks/review-recall/d17-1.sha256` there before relocating any paths.
Restoring both Git bundles and fetching the pinned private revision reproduced both target trees.

1. The operator uses `d17-1-input.zip`. Its `PROGETTI.md` covers restoring Rental Desk from the single-commit
   bundle and Ethel using private read access. Give `modal_review.py --case` only the matching `inputs/NAME.json`
   with `name`, `source`, `target` and `reviewers`. The local sources require checkout on the launching machine
   (omit `--git-secret`). Keep the sessions in the separate VM. Save the input alongside each run.
2. The judge alone keeps `d17-1-giudice.zip`. It includes the two keys, proofs, selection record and a Git
   backup recoverable with `git clone judge.bundle judge-restored`. After consolidation, check the saved
   commit, target and reviewers against the key. Use `score.py judge/NAME.json RUN_DIR` on reported runs.
   Keep verdicts and reports with their edition. Never mount the judge's files in the review environment.

## Method

A case is a repository at a pinned commit and its known defects, in the format `score.py` documents. A case is kept
outside this repository, which is public: a list of defects that the reviewers, or a model trained later, can read
is no longer blind, and the defects of a private project are not published here. A defect is `confirmed` once it is
checked against the project's own contract; an unconfirmed one is reported and stays out of recall. A defect may
carry `needs`: the files, from the repository's root, that a reviewer must see together to recognise it, checked by
hand on the source. They are the defect's relevant part of the map, in its simplest form, and like the defects they
never enter the VM. A case may name its `reviewers`, role names of the review's catalog: the launcher then asks the
review for those and no other (`--reviewers`), and a run whose discovery jobs have other reviewers is `invalid`.
On 19 December 2026 the owner decided that every case measured names them: the roster `review_roster compute` gives
its target starting at `standard` rigor, including any roles added by the target's signals,
so that the configurations of a case differ in what the map adds and in nothing else.

Each run is a review of the whole content (`full` basis) of the case's `target`, a folder of the repository that
holds the code the known defects are in (the whole repository when the case names none), with the map of the whole
repository complete and fresh, in one of these configurations. Model, harness, review mode, target and byte budget
are the same in all of them.

Each configuration adds one thing to the one before it, and its name says what:

| Configuration | What the reviewers get | Flags of the review |
| --- | --- | --- |
| `source-only` | The code alone: the shared context is off and `composition bind` binds `map: null` | `--no-context` |
| `map-docs` | Also the map's two review documents (interfaces and risks) on every discovery job: `composition bind` binds `map` to the `changes.json` of the map's freshness gate. The files are grouped by path | `--no-flow-units --no-map-tools` |
| `flow-groups` | Also groups that follow the map's flows (`composition bind` computes them from the map's run), so that the writer of a datum and its readers share a job; a link a group cuts is written on the jobs that hold one of its ends | `--no-map-tools` |
| `map-queries` | Also questions to the map while working (`codebase_map_graph`, `codebase_map_trace`): each discovery job runs on the worker that may query the map's run. It is the review as it is | none |

An example: a server stores a date in UTC and a client reads it as local time. In `map-docs` the two files can go to
two reviewers, and neither sees both ends. In `flow-groups` they share a job, or the job that holds one is told of
the other. In `map-queries` a reviewer can also ask the map who reads what its file writes.

Each configuration is run three times on each case, each run started by hand, because a run costs the model's tokens.
The command starts Modal, which is no longer used, and waits for its
[conversion](../../docs/backlog.md#8-prove-che-aspettano-la-conversione-da-modal):

```bash
modal run benchmarks/review-recall/modal_review.py --case CASE.json --configuration map-docs --model MODEL --out RUN_DIR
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
reads the newest prepared review written during the review that binds a coverage (the bind's `--out`, known by its schema; a review also binds on its own a document it finds in the target, without coverage or map) and the review's
stream. A discovery worker is a subagent that wrote the result of a discovery job (its `output_path`). `source-only` is invalid
when the bind bound a map or a discovery worker read a file under `.daodan/map/` (a run's folder or the published
mirror). The other three are invalid when no prepared review was written, its `map` is `null`, or a
discovery job carries no map. `source-only` and `map-docs` are invalid when the bind grouped by the map's flows (`coverage.flow_units`),
`flow-groups` and `map-queries` when it did not. `map-queries` is invalid when the bind gave no job the map's run to
query (`map_run`) or a worker of such a job ran on another agent than `isolated-worker-map`; the other three are
invalid when the bind gave it or a discovery worker called a map tool. `run.json` keeps the reviewers of the discovery
jobs (`map_use.roles`), and `score.py` lists for each configuration every set of reviewers its runs had. Whether the workers then read the map, or asked it anything, is the review's outcome, not its configuration,
and is scored: `map_read_rate` is the share of the workers of the jobs that carry the map that Read each of their
documents. A job whose result no worker wrote stays open in the review's own coverage. Verifiers and the critic may
read the map in every configuration and are not counted. `run.json` keeps the bound map, each discovery job's
documents, the ones its workers did not read and `map_read_rate`, then the files at the other end of each job's cut
links, the ones its workers did not read and `cut_read_rate`, the share read, each job's own files and context, the files each of its workers Read, the files of its record its workers' briefs do not name and `brief_rate`, the share named, each job's `map_run` and the agents its workers ran on, `map_queries`, the discovery workers' calls of a map tool, and `uncertain_queries`, those that asked for uncertain alternatives (`map_use`), the pairs of files a link of the run's map joins (`linked`) and, for each entry point, those the links of its flow join (`flows`; `linked_error` when they could not be computed), and the reasons (`not_as_claimed`);
`test_modal_review.py` holds the check on a hand-made stream. A failed map session ends the run before the review, which would measure nothing. The Modal secret `--llm-secret` names (`claude-code` unless
given) gives `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN`; `--git-secret` names the one that gives
`CASE_GIT_TOKEN` for a private repository, used by the checkout alone. Without it the machine that starts the run
makes the checkout, with its own access to the repository, and sends it to the VM. `--endpoint PROFILE` with
`--llm-secret daodan-llm` runs both sessions on the model of a profile of `.mukade/endpoints.json` instead
(`/v1/messages`, every alias and subagent on the profile's model, compaction at its window); `janura-bench`,
`openrouter-sonnet` and `openrouter-qwen-27b` answered it on 18 December 2026. Claude Code prices a model it does not
know at Opus's price, so `cost_usd` is not what the gateway bills, and `--max-usd` stops a session on that price: the
first run on `typer` stopped its review at 30 such dollars.

`--sessions-here` keeps in the VM the static analysis alone, which needs Kiri, and runs the two sessions on the
machine that starts the run, on the model that machine reaches: a Claude Code cloud session has cgroup v1, so Kiri
does not start there, but its own model costs no gateway. That machine makes the checkout with its own access to the
repository (no `--git-secret`), sends it to the VM, takes back `.daodan/` and the shared cache, ends the VM and starts
the sessions as its own user, each with the model's address and credential, the proxy and nothing else of its
environment (`KEPT`). It needs what the image holds, at the image's paths: Daodan's dependencies, the `daodan`
command of the image, Claude Code at the pinned version in `/home/runner/.local/bin/claude`, and no `/work` or
`/repo` left by an earlier run. The sessions skip permissions outside a VM made for them: on a cloud session the
owner approves it for the run.

A launcher that stops before its run ends leaves the VM working, and paid, until its limit: a cloud session ends a
background command after two hours and loses every process when its container restarts. The same command with
`--attach SANDBOX`, the id the launcher printed, waits for that VM's result, collects it as the launcher would have
and ends the VM; `run.json` then names the commit checked out where `--attach` runs.

A judge
who knows the case gives every finding of the consolidated report a verdict in `matches.json`: a known defect, a
real defect the case does not list (`new`), or not a defect (`false`). Then:

```bash
python benchmarks/review-recall/score.py CASE.json RUN_DIR [RUN_DIR ...]
python -m pytest benchmarks/review-recall -q
```

The judge also lists, in `named.json`, the case's defects that the run's map documents (`02-interfaces.md`,
`05-risks.md`) name: each run builds its own map, a `source-only` run included. Without the file the split below is withheld.

It refuses a run whose `state` is not `reported`. It prints, for each run, the defects found and missed, recall on
the confirmed defects, recall on the confirmed defects the map named and on those it did not name, precision
(withheld while a finding has no verdict), false positives, new defects, tokens, seconds and tokens for each real
defect, the findings for each `premise_provenance` (all `independent` in `source-only`), how many cite a line of a map
document in their evidence (`05-risks.md:42`), `map_read_rate`, `cut_read_rate`, `brief_rate`, `link_read_rate`, `flow_read_rate`, `map_queries` and `uncertain_queries`, and the cause of each missed defect that has `needs`; and for each configuration, in how many runs each
defect was found, in how many each cause explains a miss of it, the medians and the range of recall. `map-docs` finding fewer of the defects the map did not name than `source-only` is the map anchoring the
workers.

### Files covered, relations seen

A review that closes every file can still leave a relation unseen: the writer of a datum read by one reviewer and
its reader by another. Two figures say how much of what joins the reviewed files a reviewer saw at both ends, in
every configuration and whatever the defects. A link is seen when one discovery worker Read both its files.
`link_read_rate` is the share seen of the map's links between two files of the jobs' paths. `flow_read_rate` is the
share of the entry points whose flow has such links and whose every one is seen: a behaviour followed from its
entry, each step by a reviewer that read both sides, not always the same one. Set beside the review's own count of
covered files, they are the distance between covering files and covering behaviour.

### Why a defect was missed

A confirmed defect with `needs` that a run did not find gets one cause: the step at which the map's evidence stopped
on its way to a reviewer. `score.py` reads it from `run.json` alone, from the last step back, so the first row that
holds is the cause:

| Cause | What `run.json` shows | What failed |
| --- | --- | --- |
| `interpretation` | A discovery worker Read every file of `needs` | The reviewer saw the evidence and did not recognise the defect |
| `use` | A job's record names them all (its paths, its context, the other ends of its cut links), the brief of a worker that delivered it names them all, and no worker Read them all | The reviewer had the evidence and did not consult it |
| `delivery` | A job's record names them all, and no worker that delivered it had them all in its brief | The evidence was selected and did not reach a reviewer |
| `selection` | No job's record names them all, and the map's links among them join them | The map has the relation and the jobs left it out |
| `extraction` | No job's record names them all, and the map's links among them do not join them | The map does not have the relation |

A worker's brief is its prompt and the files the prompt names that the worker Read: the coordinator writes a long
brief to a file. A path counts as named where no character that continues a path stands on either side of it.
`brief_rate` is the same check on every file of every job's record, whatever the defects: the share the briefs name.
A defect in one file is joined by itself, so it is never an `extraction`. The links are the ones `flows.cached_links`
gives for the run, with the link rules the map session recorded, and only links between two files of `needs` count: a
file that stands between two of them belongs in `needs`. The cause is withheld for a run that does not keep these
records (the runs before 18 December 2026) and, for the last two rows, when `linked` is missing.

## Decision rule

Written before any measure; the third condition was changed from tokens to dollars on 12 December 2026, after the
trial on `typer` and before any measure of the review: of its 11.8 million tokens most were cache reads, which cost
a tenth of the others, so tokens do not say what a step costs. On 18 December 2026 the owner decided that the review
binds the flow units and the map's queries by default with a bound map, before any measure of `flow-groups` or `map-queries`: the
conditions are unchanged and now decide whether each stays. A step from one configuration to the next (`map-docs` to `flow-groups`,
`flow-groups` to `map-queries`) stays the default when, on at least two cases from different projects, all three hold on each of them:

1. the lowest recall of the three runs after the step is above the highest recall of the three runs before it;
2. median precision falls by no more than 10 points;
3. median cost in dollars grows to no more than 1.5 times.

A step measured on two cases that does not pass goes back to a request, off unless a flag asks for it, and stays a
gap with its cause. Until two cases are measured the default stands. `source-only` is the reference for what the
shared context is worth and decides no step from `map-docs` onward. A defect found in no run of any configuration is a gap of
the reviewers or of the map, named with the defect, and never a reason for a rule about that defect.

The rule for the bound map (`map-docs` against `source-only`) is written in the same way, on 12 December 2026, before
any measure of `map-docs`. The bound map stays the default when, on at least two cases from different projects,
`map-docs` against `source-only` meets the three conditions above and its median `unnamed_recall` is not below that
of `source-only`. Otherwise the coordinator binds `map: null` by default and the
map's binding becomes a gap with its cause.

The rule for the review's own count of relations is written on 18 December 2026, before any measure of
`link_read_rate` and with one of `cut_read_rate` (0.63, trial 8). Today `composition account` counts files: a cell
closes when its reviewer read the file, whatever it did with the other end of a link. The account also keeps open a
cut link whose other end the job's result does not list as read, and the report names it, when on two cases from
different projects either holds for the default configuration: its median `cut_read_rate` is below 0.9, or a missed
defect has the cause `use` in two of its three runs. Until then the benchmark is the only count of relations.

## Result

### `typer`

Nineteen trials checked the launcher and the method. The case lists no defect, so recall is undefined.
Trials 1 to 4 ran `map-docs` on Claude Sonnet (12 December 2026), trials 5 to 8 `map-queries`
(18 December 2026), trials 9 and 10 `map-docs` and `flow-groups` (19 December 2026, Sonnet 5.5 on
`openrouter-sonnet`, Daodan `a9252f09`), trials 11 to 14 `flow-groups` after the bind began to compute the flow
units itself (19 December 2026, Daodan `96dd2216`). Trials 15 and 16 used `janura-bench` on 19 December 2026
(Daodan `173941b53` and `79444a4f8` respectively, `fastapi/typer` at `6d6383fca42f7f451cc04c49b7bf828e18245a53`, target `typer`,
`code-auditor` and `python-auditor`). Trial 17 repeated them on 19 December 2026 with Daodan `5402a907a` and
`--max-usd 100`. Trial 18 ran the same case on 20 December 2026 with `mistralai/mistral-5-nano` on the profile
`openrouter-mistral-5-nano`, Daodan `de234b36b` and `--max-usd 100`. Trial 19 ran the same case on 20 December 2026 with Sonnet 5.5 on `openrouter-sonnet`, Daodan `79e2ce70` and
`--max-usd 500`. Trials 5 onward used `--endpoint` except 12 and 13. In older `run.json`
files, letters A to D follow the order of the configuration table above.

| Trial | What happened | Cost |
| --- | --- | --- |
| 1 | Image, checkout, static pipeline (no step failed), Secretlint, both plugins and the map's server loaded; both sessions ended at their first turn on the subscription's weekly limit | 0 dollars |
| 2 | The map skill resumed the run, completed phases 0–7 and published it in 12 minutes, wrote one link rule and a partial system map (292 of 539 entry points). The review of the whole repository bound 205 discovery jobs (14 roles over 765 files, `deep`), estimated 110 to 238 million tokens before verification, and stopped before dispatch because the session's cap of 25 dollars could not finish it: `final-report.json` says `INCOMPLETE`, no finding | 3.35 dollars (map 2.93, review 0.42) |
| 3 | Target `typer` (35 files). Map as in trial 2. The review chose two roles, bound 8 jobs at `standard` rigor, dispatched them to the plugin's isolated workers and wrote a complete report: 25 findings (8 Medium, 17 Low), none verified, because the rigor verifies only Critical and High. 22 minutes, 29.2 million tokens | 10.03 dollars (map 3.46, review 6.57) |
| 4 | The same case after the fixes below. The review found the map fresh (no file changed); every worker delivered once and was accepted. 33 findings (11 Medium, 22 Low), none verified; they include 18 of trial 3's 25. 23 minutes, 26.6 million tokens | 8.51 dollars (map 4.08, review 4.43) |
| 5 | `map-queries` on `janura-bench`. Map complete. The review stopped at `--max-usd 30`, priced by Claude Code at Opus's price, with 7 of 10 jobs delivered, all on `isolated-worker-map`. The workers called `codebase_map_trace` and `codebase_map_graph` 6 times: 5 answers, and one `graph` of 6 files (293,863 characters) over Claude Code's limit for a tool's answer | internal gateway |
| 6 | Trial 5 with `--max-usd 500`. All 10 jobs delivered 51 findings and three verifiers wrote their verdict; then the gateway answered 502 and refused connections through Claude Code's 10 retries, before the consolidation: `review_failed`, no report. 2 map queries | internal gateway |
| 7 | `map-queries` on `openrouter-sonnet`. Seven minutes into the map OpenRouter refused the key (401 «User not found»): `map_failed` | 0.68 dollars |
| 8 | Trial 7 with a valid key. Complete report: 15 jobs, each delivered by one worker on `isolated-worker-map`; every worker read both map documents (`map_read_rate` 1.0), 63% of the files at the other end of their cut links, and asked the map nothing (`map_queries` 0, no tool error). 95 findings (25 Medium, 70 Low), none verified; 18 of `mixed` provenance. 46 minutes, 53.4 million tokens | 28.58 dollars at list price (map 7.98, review 20.60) |
| 9 | `map-docs`. Complete report: 8 jobs on `isolated-worker`, every worker read both map documents (`map_read_rate` 1.0). 30 findings (12 Medium, 18 Low), none verified; 6 of `mixed` provenance. 45 minutes, 41.3 million tokens | 20.71 dollars at list price (map 8.21, review 12.50) |
| 10 | `flow-groups`: `invalid`, «the bind bound no flow units». The review session never ran `daodan flows units` (step 7 of `code-review.md`): it wrote the bind's input itself, with `map_tools: false` and no `coverage.units`, so its 8 jobs were grouped by path as in `map-docs`. 36 findings (15 Medium, 21 Low), not scored. 59 minutes, 38.4 million tokens | 21.19 dollars at list price (map 7.54, review 13.66) |
| 11 | `flow-groups`. The bind computed the flow units: 18 jobs, each with its cut links, `brief_rate` 1.0. OpenRouter answered 402 «Insufficient credits» with 11 of the 18 jobs delivered: `review_failed`, no report | 22.79 dollars at list price (map 8.18, review 14.61) |
| 12 | `flow-groups` on the subscription's Sonnet. The weekly limit stopped the map session on its first turn (`map_failed`) | 0 dollars |
| 13 | `flow-groups` on the subscription's Sonnet. The weekly limit again stopped the map session on its first turn (`map_failed`). Trials 12 and 13 used the secrets `claude-code` and `claude-code-alt` | 0 dollars |
| 14 | `flow-groups`, complete report: three roles over six flow groups, 18 jobs on `isolated-worker`, each with its cut links, and one verifier. 87 findings (30 Medium, 57 Low), 43 of them of the prior-art role, which trial 9 did not choose; one verified. `run.json` says `invalid`, «the bind bound no map»: the review also bound the target's own `SKILL.md` as a document, in a second prepared review without coverage or map, and the launcher read that one, the newest. Since this trial it reads the one that binds a coverage. 51 minutes, 58.4 million tokens | 33.84 dollars at list price (map 8.94, review 24.90) |
| 15 | `flow-groups`, the Janura model, **invalid**. Both sessions exited successfully but could read neither plugin manifest (`EACCES`). No map server loaded. The launcher found no prepared review, recorded `flow_units: false` and zero discovery jobs. The nine entries in the standalone report were excluded. 52 minutes, 9,650,968 tokens. | Claude Code estimate at Opus rates $52.3958 (map $26.85, review $25.55). Actual gateway and VM charges unknown. |
| 16 | `flow-groups`, the Janura model, `map_failed`. With readable files the map session loaded both plugins and connected to the MCP server. Claude Code stopped the session at `--max-usd 30` (`error_max_budget_usd`). The review never started. With `map_use: null`, an empty `not_as_claimed` says nothing about flow units. 33 min 38 s, 5,679,006 tokens. | Claude Code estimate at Opus rates $30.0306 (map only). Actual gateway and VM charges unknown. |
| 17 | `flow-groups`, the Janura model, `map_failed`. Static pipeline without a failed step; `runner` could read `daodan/` and both plugin manifests in the VM, and the map session loaded both plugins and connected to the MCP server. The gateway refused every connection (`ECONNREFUSED`) through Claude Code's 10 retries on the session's first turn, before any model call. The review never started; `map_use` is null, so the empty `not_as_claimed` says nothing about flow units. 27 min 45 s, no tokens. | Claude Code estimate $0. No gateway call answered; VM charge for about 28 minutes unknown. |
| 18 | `flow-groups`, `mistralai/mistral-5-nano`, `review_failed`. Map complete in 41 minutes. The bind computed the flow units (`flow_units` true, `not_as_claimed` empty): 10 jobs of `code-auditor` and `python-auditor`, each delivered to one worker on `isolated-worker`; `brief_rate`, `map_read_rate` and `cut_read_rate` 1.0, no map query. Claude Code stopped the review at `--max-usd 100` (`error_max_budget_usd`) after 24 minutes and 169 turns, before a report: no finding. 64 minutes, 123.1 million tokens | Claude Code estimate at Opus rates $137.98 (map $37.97, review $100.01). OpenRouter's key usage grew by about 1.10 dollars; VM charge unknown. |
| 19 | `flow-groups`, `anthropic/claude-sonnet-5.5`, **no run**. The driver failed in the static pipeline, before any session: `ValueError: invalid pre-map starts command`, raised by `premap._validate` (an item of `starts` whose `argv` is not a list of strings) after `7ac9e4e2` (20 December 2026). No `run.json`, no model call. A couple of minutes | 0 dollars of model; the VM's charge for those minutes unknown. |

Trial 15 ran the static pipeline without a failed step. The unprivileged sessions could not read
`/repo/daodan/__init__.py` or the two `.claude-plugin/plugin.json` files. Modal copied the checkout's
owner-only file permissions. Before running from a private checkout, check that the copies of `daodan/`
and `plugins/` in the image are readable by `runner` and their directories traversable. Keep the case and
its answers outside those folders.

What the second trial shows for the method: a review of a whole repository's content costs far more than a cap a
benchmark can repeat twelve times, so a case names the folder the review covers (`target`), the same in every
configuration, and the map stays whole.

The third trial did not measure `map-docs`. The review checks the map's freshness with `daodan snapshot diff`, whose first
argument is the run's folder; the review passed the run's name, and the command, which accepts a folder that does
not exist, reported all 765 files changed. The review then used the map only as leads and no worker opened it,
although the map session's own check of the same run had found no file changed. Every worker's first delivery was
also refused by `composition account`: the worker's contract names `member_results` but not the keys of its rows,
so the review resumed every worker to deliver again. A reading of the source, without running it, upholds
all 25 findings, at a severity of Medium for 3 and Low for 22; two are defects of the vendored Click that Click 8.4.0
fixed. Since this trial `run.json` sums the turns of every wake-up of a session and counts the hook events.

Before the fourth trial `snapshot diff` began to refuse a parent folder that does not exist, the review's
instruction named the run's folder and its target, and the worker's contract the keys of `member_results`. The
fourth trial did not measure `map-docs` either: the review put nothing of the map in the workers' briefs (it skipped the
«Codebase Map Context» step of `code-review.md`) and no worker opened the map, so it ran as `source-only` would. Yet the map's
own `05-risks.md` already named 11 of its 33 findings, the first five Medium among them. A reading of the source
upholds the 14 findings trial 3 did not have (13 Low, one latent) and refutes a new claim on one it had; 7 of trial
3's findings were not found again, so two runs of one configuration differ by about a third of their findings. Since this trial `run.json` keeps
the guard's refusals, the report's status and both reports. Under the validity rule of `## Method`, written after it,
trial 4 would have been invalid as `map-docs` because its prepared review has no `map`; its 8 workers also made 182 Read
calls, none of a map document.

Trials 8, 9 and 14 do not compare the configurations: the review chose its roles anew in each (two in trial 9, three
with prior art in 8 and 14), and the number of findings follows the roles more than the grouping. A comparison needs
the roles held the same, or enough runs for their choice to even out.

### `ethel-app-core`

The first case with known defects, in `backend/app-core/src` (77 files), with `code-auditor` as its one reviewer.
It has had two editions. The first, four confirmed defects, was lost on 19 December 2026 with the folder that held
it, and with it the `run.json` and the verdicts of the runs judged against it: their counts below are the ones
written down then. The second, three confirmed defects, was built on 20 December 2026 from the project's own later
history, by a rule written before any candidate was read. Every commit on the project's integration branch after the
case's commit that changes the target, merges aside, is a candidate: 29 of them. A candidate gives a defect when it
corrects a behaviour that was already wrong at the case's commit, that the code decides and not a model's answer to a
prompt, and that a reviewer can recognise from the source and the project's documents at that commit. Two readers took
each batch of commits, the second to refute the first, and read the project alone, nothing Daodan produced. Two
commits gave the three defects; the other 27 add a capability, change a prompt's text or correct code written after
the case's commit. Whether the two editions share a defect is not known.

A judge who reads the source at the case's commit gives each finding a verdict and a second judge tries to refute
it; the second verdict is the one in `matches.json`, and the same two readings of the map's two documents give
`named.json`.

Trials 1 and 2 ran on 19 December 2026 with `--sessions-here` from a Claude Code cloud session, on that session's
Sonnet 5.5 and the pinned Claude Code, and belong to the first edition. Trial 2 has no verdicts: its count of known
defects is a reading of each finding's title, file and trigger against the case, the suppressed findings included.

| Trial | What happened | Cost |
| --- | --- | --- |
| 1 | `source-only`, Daodan `a0b36e8e`. Static analysis in the VM with no failed step, map complete in 28 minutes, review in 8: 11 jobs of `code-auditor` on `isolated-worker`, as the case names (`not_as_claimed` empty). 12 findings (5 Medium, 7 Low) of 29 raised, all 12 real defects the first edition does not list (`new`): precision 1.0, recall 0 of 4. None of the 17 suppressed is one of its defects either. `run.json` was written `invalid`, because the map server was still `pending` in the map session's first event; the session then called its tools 19 times, and the state was computed again from the saved streams with the rule of `2277e81d` (`run.as-written.json` is the file as written) | 16.61 dollars at list price (map 8.39, review 8.22), on the session's plan |
| 2 | `map-queries`, Daodan `2277e81d`: `invalid`, «the bind bound no map». Map complete in 27 minutes (17 nodes, 5 flows verified). At the freshness gate the review passed the manifest's path, which `snapshot resolve` prints, as the target of `snapshot diff`; the change set came back `full`, `composition bind` refused the map as not fresh, and the review bound `map` null: 11 jobs on `isolated-worker`, as `source-only` would. 13 findings (4 Medium, 9 Low), none of the first edition's four defects; 7 of them are findings of trial 1 | 14.25 dollars at list price (map 8.04, review 6.20), on the session's plan |

Then each configuration ran once, on 19 December 2026, in a Modal VM with Daodan `a455fa68`, on the
Janura model (`--endpoint janura-bench`, `--max-usd 500`). Claude Code prices a model it does not know at Opus's
price: the costs below are that list price, not what the gateway bills. In every run the static analysis had no
failed step. Every launcher stopped before its run ended (a cloud session ends a background command after two
hours): `map-queries` was collected by hand, `map-docs` and `flow-groups` with `--attach` from Daodan `2a8a61b8`,
the commit their `run.json` names, which adds `--attach` to `a455fa68` and changes nothing that runs in the VM.
`source-only` and `map-queries` were judged against the first edition and their `run.json` went with it; the two
maps kept, of `map-docs` and `flow-groups`, were judged against the second.

| Configuration | What happened | Cost |
| --- | --- | --- |
| `source-only` | `invalid`: «the bind bound the reviewers none», where the case names `code-auditor`. 2 findings, both real defects the first edition does not list, none of its four. 99 minutes | not kept |
| `map-docs` | Map complete in 104 minutes; it names none of the second edition's three defects. Eight minutes into the review, before it bound anything, the gateway answered 500 (its model server could not be reached) through Claude Code's retries: `review_failed`, no report, no finding. 112 minutes. Run again the same evening from `2a8a61b8`: the gateway refused every connection 106 minutes into the map, `map_failed` | 51.30 dollars at Opus's list price (map 49.18, review 2.11); the second run 41.48 |
| `flow-groups` | Map complete in 87 minutes; it names none of the three either. The review found the map fresh (`snapshot diff`: no change) and still bound, from a `light` roster, one job of `code-auditor` over the 77 files with `map` null and no flow units, so the run was not what it claims («the bind bound no map»). Twenty-three minutes in, during that job, the same 500 ended the review: `review_failed`, no finding. 109 minutes. Run again from `2a8a61b8`: `map_failed` on the refused connections, 101 minutes into the map | 49.72 dollars at Opus's list price (map 40.21, review 9.51); the second run 35.40 |
| `map-queries` | Complete report: 18 discovery workers on `isolated-worker-map`, which asked the map 12 questions. 27 findings: 15 real defects the first edition does not list and 12 that are not defects (precision 0.56), none of its four. Each of the four was missed with the cause `interpretation`: a discovery worker Read every file of its `needs`. 145 minutes | not kept |

The three configurations with the map ran again on 20 December 2026 with `--sessions-here` from a Claude Code cloud
session, on that session's Sonnet 5.5, Daodan `2a8a61b8`, and were judged against the second edition. In each the
static analysis had no failed step. The container of the session restarted while the VM of `map-docs` did the static
analysis and took its launcher with it; the run was finished by hand with the launcher's own steps (the packed
analysis copied back, the VM ended, the driver started here).

| Configuration | What happened | Cost |
| --- | --- | --- |
| `map-docs` | Complete report, the run it claims to be: map in 24 minutes, review in 14. 11 jobs of `code-auditor` on `isolated-worker`; every worker read both map documents (`map_read_rate` 1.0). 33 findings (10 Medium, 23 Low) and 22 more under the confidence floor: 18 real defects the case does not list and 15 that are not defects (precision 0.55), none of the three known. The map names none of the three. Two were missed with the cause `interpretation` (a worker Read every file of their `needs`), one with `selection`: no job's record names its three files, which the map's links join. One finding cites a line of a map document; 4 are of `mixed` provenance. 38 minutes | 18.92 dollars at list price (map 6.17, review 12.76), on the session's plan |
| `flow-groups` | `invalid`: «the bind bound no map». Map complete in 27 minutes; it names none of the three. The review read `--no-map-tools` as withholding the map («the Codebase Map was withheld because of `--no-map-tools`»): it computed the roster as a change set over an empty diff, wrote the bind's input itself with `map` null and never ran `daodan flows units`. 11 jobs on `isolated-worker`, each with the files it had in `map-docs`, and no map document read. 17 findings (7 Medium, 10 Low): one of the three known defects, 11 real defects the case does not list and 5 that are not defects. Their ids repeat from job to job, so the verdicts are kept by position; `score.py` refuses the run. 42 minutes | 16.33 dollars at list price (map 7.34, review 8.99), on the session's plan |
| `map-queries` | Complete report, the run it claims to be: map in 18 minutes, review in 11. The bind computed the flow units: 18 jobs of `code-auditor`, each delivered by one worker on `isolated-worker-map` with its cut links. Every worker read both map documents (`map_read_rate` 1.0) and 21% of the files at the other end of its cut links (`cut_read_rate` 0.21); none asked the map a question (`map_queries` 0). 24 findings (12 Medium, 12 Low) and 19 more under the confidence floor: 19 real defects the case does not list and 5 that are not defects (precision 0.79), none of the three known. The map names none of the three. Two were missed with the cause `interpretation`, one with `use`: a job's record and its worker's brief name every file of its `needs`, and no worker Read them all. For one of the two `interpretation` misses the review's own report lists a file of the defect among those read in part. Two findings cite a line of a map document; 4 are of `mixed` provenance. 29 minutes | 20.34 dollars at list price (map 3.69, review 16.66), on the session's plan |

Against the second edition two runs have a score, both on Sonnet: `map-docs` (recall 0 of 3, precision 0.55) and
`map-queries` (recall 0 of 3, precision 0.79). The one known defect found came from the invalid `flow-groups` run,
which reviewed without the map: its job had the same files in `map-docs`, where the worker also read the map's two
documents and reported four other findings in that defect's file. None of the five maps judged against the second
edition (two on the Janura model, three on Sonnet) names a known defect. In `map-docs` the eleven jobs are those of the run
without the map, files in path order up to the byte budget: the map changed what a worker read beside its files, not
which files it had together. In `map-queries` the flow units made eighteen jobs, and no worker asked the map
anything. Of the six misses with a cause four are `interpretation`: a worker Read the files and did not recognise the
defect, and there the map has nothing more to deliver.

One run of each configuration does not set them against each other: with three defects one finding is a third of
recall, and two runs of one configuration differ by about a third of their findings (`typer`, trials 3 and 4). A step
of the decision rule needs three valid runs of each configuration; on the second edition this case has one of
`map-docs`, one of `map-queries` and none of `source-only` or `flow-groups`.

Three runs on this case reviewed without the map they claim, each by another way: trial 2 at the freshness gate,
fixed since; `flow-groups` on the Janura model, with a `light` roster over one job; `flow-groups` on Sonnet, which read
`--no-map-tools` as withholding the map. The last two are open.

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
- A cause is read from files: a worker that Read a file has not shown it read the lines that matter, so
  `interpretation` also holds a reviewer that opened the files and looked elsewhere, and `link_read_rate` and
  `flow_read_rate` count a link as seen on the same ground. `needs` is a judgement of the
  case's author, as the defects are. The briefs have not been read in a run yet: `brief_rate` and the two causes that
  rest on it are checked on hand-made data alone (`test_modal_review.py`).
- The review chooses its reviewers itself, and the choice changed between runs of one case. On `typer`, trial 9
  chose `code-auditor` and `python-auditor`; trials 8 and 14 also `prior-art-auditor`, which took part in 52 of trial
  8's 95 findings and in 43 of trial 14's 87, and alone gave 35 and 34 of them. Between two runs with different
  reviewers, a difference in findings, recall or cost is not the configuration's alone. A case that names its
  `reviewers` removes it, and from 19 December 2026 every case does; the trials before it named none. What the
  review's own choice of reviewers is worth is not measured.
- Three runs for each configuration show a difference only when the ranges do not overlap; a smaller difference is
  not measured by this benchmark.
- Two cases decide a step; they do not say how the review does on other stacks.
- `flow-groups` has never run by itself. `map-queries` has: a worker registered by one plugin gets the two tools of
  the other plugin's server (trials 5 and 8), and `run.json` keeps the agent each discovery worker ran on and its
  calls of a map tool.
