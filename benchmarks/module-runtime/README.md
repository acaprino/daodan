# Dynamic start over the whole catalogue

## Question

Does Daodan build, test and start the modules of every project of `examples/`, and what stops the ones it does not?
On that run the folder also measures the parameters of the containers the modules run in:

| Name | Question |
| --- | --- |
| Catalogue | For each project at its pinned commit: which modules are ready, which tests pass, with which tool versions, and which gaps remain? |
| CPUs of the modules | Do builds, tests and starts keep their memory when they run on the four CPUs of a CI runner instead of every CPU the machine shows? |
| Memory from the machine | Without a setting of the person, does a container sized from the free memory of the machine do better than a fixed 4 GB? |
| What each tool sees | Inside a step pinned to four CPUs, which counters see the CPUs given and which those of the machine? |
| Next.js version rule | Does Next.js before 16.5.0 start as many build workers as the CPUs given when `CIRCLE_NODE_TOTAL` is set? |
| Python desktop apps | Do the system packages and the window probe make real Python desktop apps of three toolkits ready? |
| System libraries | Does the scan of the shared objects after the restores install the system libraries a desktop start lacks? |
| Command citations | Does version 6 of the `commands` task halve the commands discarded because the cited line does not hold `has`? |
| Model-planned environment and start | Which additional objectives can the model and Kiri reach together, and which previously verified outcomes are lost? |
| Planner answers without a machine | Does every id planner v16 offers resolve or drop with a cause, and do the native commands stay when the answer has nothing to use? |
| Environment files | Can the app connect to its database when the URL comes from Kiri's copy of `.env`? |
| Readiness | Does a start become ready more often when any HTTP answer but 502, 503 and 504 counts? |

## Component

- The dynamic step on a project's own commands: `daodan/core/dynamic/app.py` (`plan`, `observe`), the test observers
  of `daodan/core/dynamic/` and `runner.stage_tests`, on the record of the pre-map (`daodan/core/premap/`), in
  Daodan's container engine.
- Container shape: `container.CPUS`, `container.shape` (`daodan/core/container.py`), `runner.automatic`,
  `runner.shape` and `runner.memory_gap` (`daodan/core/dynamic/runner.py`), `commands.set_memory_gb`
  (`daodan/core/commands.py`). Decision:
  [Size project containers like a CI runner, from free memory](../../docs/adr/2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md).
- Version rules: `VERSION_RULES` in `daodan/core/preparation/node.py`, with its row in
  [`docs/upstream-gaps.md`](../../docs/upstream-gaps.md).
- Desktop starts: `DESKTOP` in `daodan/core/preparation/display.py`, `daodan/core/dynamic/window_probe.py`,
  `daodan/core/preparation/libraries.py` with the table `daodan/data/system-libraries.tsv`.
- Model discovery: the delegated task `commands` (`daodan/core/delegated_tasks/commands.py`, `SYSTEM`, `VERSION`).

## Method

### Operational context and skills

Decision rule before comparing the inputs. Check at least two pinned projects with the same ambiguity.
For each test or start, compare the emitted relationships with the tool's declarations. A matching word
alone must never be shown as a prerequisite. Keep explicit prerequisites, direct invocations and the
source of each operation distinct. Check that the runner configuration can be requested by its owning
module, and that an unrelated module gets neither the file nor the advice. A failed operation and a
blocked one must remain distinguishable in a correction, even when both belong to the same module.

For the execution comparison keep the same commits, goals, models, three repetitions and limits of M.
Measure the graph change first, then compare the corrected planner with and without technology guidance
on the same revision. Keep a card only if its problem recurs on multiple projects, at least one affected
goal improves on the median and no previously passing goal regresses. Count all text sent, including
guidance and requested files. A suggested command, a static match or a skipped test earns no success.

For container starts, replay saved pilot records before comparing execution. Require the exact base
start to retain its build file and declared dependencies in its own unit, with no environment values
and no dependencies from another start. In at least two projects, replay proposals for the same folder
as a native start. A different command must leave the native choice in place unless its own plan
explicitly sets that start aside with a reason. Keep the original and additional goals in both cases.

**Offline replay, planner v13.** The seven proposals selected in the [saved pilot](https://github.com/acaprino/daodan/actions/runs/50270699220)
covered three projects. Replaying the same answers retained the native start in five cases
(Healthchecks twice and Paperless three times). The other two proposals still filled empty folders
in Alacritty and Paperless. The image evidence linked Healthchecks to its Dockerfile and database
and Paperless to its own Dockerfile. This measures selection and input only. No app ran again.
To repeat with the extracted artifacts, set `DAODAN_PLANNER_PILOT` to the directory containing the
`kiri-pilot-openrouter-qwen-*` folders and run `tests/test_planner_context.py -k saved_pilot` with pytest.

**Launch files and unread CI tests, planner v14. Rule not met; the list is fixed in v15, not measured yet.** The planner's text now holds each shell script
and Python program of a unit as a command node, and marks `untested` a CI job in which the pre-map read no test
([ADR](../../docs/adr/2026-12-18-take-programmatic-commands-from-four-sources.md)). Decision rule, written before
the measure: with the same commits, models, three repetitions and limits of M, an item that names a launch-file node
runs its command (no exit code 127) in at least two of the five projects, each in at least two of three repetitions
of the larger model, and no project loses a start that was ready or a suite that passed on the commit before the
change. Count the text the nodes add. Offline, the readers give 3 nodes on Healthchecks, 5 on NormCap, 11 on
Paperless-ngx, 9 on LLDAP and 6 on Alacritty, with no gap.

Measured on the pilot of 18 and 19 December (45 cases of 45; provenance below): an item named a launch file in none
of the five projects with a command that ran, against the two the rule asks. In the 15 cases of the larger model one
answer rested an item on a launch file, LLDAP's `app/build.sh` in one repetition, and the checker dropped it
(`'app/build.sh' is no node of this module's text`); in the 15 of the smaller model none did. No project lost a
start that was ready. Healthchecks in the second repetition of the larger model ran four suites and passed none,
where the run before had passed its one. The dropped citation is a defect of the text and not of the answer: a
launch file with no room was listed by its path under `== launch files`, while an item cites a node by its id
(`app/build.sh:build.sh`), which no header there gave. Planner v15 lists the ids
(`tests/test_planner_context.py`). The rule is therefore not measured on a text the model could cite, and what
follows from it (the nodes leave the model's text, or the rule is measured again on v15) is the owner's decision.

**Offline replay, planner v16 (21 December 2026). No plan citation is lost without a cause, and no answer moved a native
start.** The question is whether a planner answer can lose a citation silently or take away the native start.

The pilot's own plans. The [saved pilot](https://github.com/acaprino/daodan/actions/runs/50270699220) has 30 cases of
planner v11: five projects, two models, three repetitions. `replay.py --pilot` lays each plan over the base plan with
today's choice of start (`_planned_run`). The check had kept 77 items and dropped 115, each with its cause: 32 quotes
the cited line does not hold or write, 19 ids that are no node of the module's text, 8 items that rest on no place of
the project, and 56 others. Twelve answers left nothing to use (10 empty, 2 failed), on NormCap, Healthchecks,
Alacritty and once on Paperless-ngx. In all 30 cases every native start stays the one that runs.

A shard has the plan after the check and the cause of each drop, not the model's answer (`tests/corpus_reader.py`), so
the check cannot run again on it: a new pilot has to save the answers. The artifacts are on GitHub until March 2027 and
are not in this repository; the 21 cases of 19 December launched outside GitHub Actions have none.

Rebuilt answers, for the ids of the v16 text. [`replay.py`](replay.py) reads the five projects at their pinned commits with the container engine off. It
builds the v16 text of all six units and gives scripted answers to the product's own task (`delegated_tasks.run`, with
its schema and check). The start is then chosen by the pilot's `_planned_run`. No model is asked and no project code
runs. The answers are

- every node and FOUND id of the text, cited once. A node with no FOUND fact is cited as a start, so that it competes
  with the native start of its folder;
- each launch file by its path, as the pilot's answer cited `app/build.sh`;
- each launch file by the id listed under `== launch files`, with the text cut until none has room for its lines;
- four answers with nothing to use: an empty plan, and the three failures the pilot recorded (no text, a wrong JSON
  root, the output limit).

The replay passes if each text offers ids and launch files, each citation is in the plan or in a gap with its cause,
every launch file's id resolves, and after an answer with nothing to use the record is identical and the same starts are chosen.

| Project | Units | Ids kept / cited | Launch files | Kept by id | Kept by id, no room | Kept by path | Native starts, tests, builds | Proposed starts in a native start's folder |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| NormCap | 1 | 7 / 8 | 5 | 5 | 5 | 0 | 1, 1, 0 | 1 |
| Healthchecks | 1 | 5 / 5 | 3 | 3 | 3 | 0 | 0, 0, 0 | 0 |
| Paperless-ngx | 2 | 58 / 60 | 11 | 11 | 11 | 0 | 1, 3, 1 | 8 |
| Alacritty | 1 | 16 / 16 | 6 | 6 | 6 | 0 | 0, 0, 0 | 0 |
| LLDAP | 1 | 11 / 11 | 9 | 9 | 9 | 0 | 0, 0, 0 | 0 |

- **Citations.** 97 of 100 ids are kept. The other three are dropped as `the same as an earlier item`: a node and the
  FOUND fact with the same words. All 34 launch files resolve by id. All 34 are dropped by path, each with its cause.
  For `app/build.sh` it is the cause the pilot recorded. Since v15 the list of the files with no room gives their ids.
- **Answers with nothing to use.** In 25 cases of 25 (these four and the paths alone, on five projects) the record is
  unchanged. `_plan_problem` calls them `empty` or `failed`, and the pilot then runs the base plan.
- **Native starts.** NormCap's `normcap` and the `pnpm run start` of Paperless-ngx's `src-ui` stay chosen against the
  nine proposed starts, which no answer justified in `set_aside`.

Limits. Without a container Cargo and Compose are not read. Healthchecks, Alacritty and LLDAP therefore have no native
command here, and for them the last two points show only that nothing is added or broken. No text has a `base:<i>` line,
so those ids are not replayed, nor are quotes (`has`) and `rests_on`: their checks are in
`tests/test_module_commands.py`. A reference in `set_aside` that resolves to nothing is kept as words, with no gap:
in the saved pilot 118 rows of 123 did not resolve, some with an id among their words (`prepares:1 (wget)`). It cannot take a
native start away, since a row that does not resolve is ignored. A Cargo crate is no unit here, so the texts are not those of the pilot. This says
nothing of what a model answers on v16 nor of what starts.

```sh
uv run --with 'modal[api-proxy-support]' python benchmarks/module-runtime/replay.py <work> \
  --pilot <artifacts> --out benchmarks/module-runtime/results/planner-replay.json
```

`<work>` is a folder outside the repository. `<artifacts>` holds the extracted `kiri-pilot-*` folders of the saved pilot
(`gh run download 50270699220`). The `modal` package is only imported, for the pilot's selection. The
[results](results/planner-replay.json) have every count and cause, and the command exits 1 if a check fails.

**A start no longer waits for the tests. Rule met.** In the
[pilot of 18 December](https://github.com/acaprino/daodan/actions/runs/50343247474) four of the five projects had a
start no run tried, because a required test failed or the selected image could not run it; on Healthchecks the test
the larger model found took away the image start that was ready, three repetitions of three. The start is now tried
and the module is `not_verified`
([ADR](../../docs/adr/2026-12-18-try-a-modules-start-whatever-its-tests-say.md)). Decision rule, written before the
measure: at the same commits, Healthchecks is started (`ready` or `not_verified`) in every repetition of every arm,
no project has fewer `ready` modules than in that run, and the starts of NormCap, of Paperless-ngx's `src-ui` and of
the images are tried.

Measured on the pilot of 18 and 19 December, 45 cases of 45 at Daodan `956cdbb1`: 24 from [run 50376656734](https://github.com/acaprino/daodan/actions/runs/50376656734) at [`956cdbb1`](https://github.com/acaprino/daodan/commit/956cdbb17ed78495e434d4151679b56af9312112),
whose other 21 were lost to a GitHub outage at checkout, and those 21 launched again on 19 December from a cloud
session at the same commit, outside GitHub Actions (six `modal run` of `modal_corpus.py` at once, 40 minutes, 353
VM-minutes). Healthchecks started in nine cases of nine: `ready` in seven, `not_verified` in two of the larger model,
which had started it in none of three. NormCap started `not_verified` in nine of nine, never tried before. The starts
of Paperless-ngx's `src-ui` and image and of LLDAP's image and three programs were tried in nine of nine and failed
by themselves (`pnpm install`, the image builds, `cargo run --bin lldap` without `run`). Alacritty has no display to
start on. No project has fewer `ready` modules than in the run before.

All guidance is on by default (`skills=both`, the owner's rule of 18 December 2026). To attribute an effect,
compare `skills=off` with `repository` first. Both read the same native plan,
restore roots, locks, service declarations and CI evidence. The latter adds the reviewed
[run-this-repo and repo-runner adaptations](../../daodan/core/delegated_tasks/NOTICE.txt) to the
first review and guidance on diagnosing failures by phase to corrections. Keep the model and
correction limit fixed. Against `repository`, use `method` to isolate the extra debugging guidance,
`technology` for the module's cards, and `both` to measure the combination. The method
adapts ideas from [systematic debugging and verification](https://github.com/obra/superpowers/tree/main/skills)
and [iterate-pr](https://github.com/getsentry/skills/tree/main/skills/iterate-pr). The cards cite tool
documentation beside each specialist that has a `PLANNING` table. Their keys are Stack Analyzer IDs. No external skill or project instruction is run.
The planner records the IDs in `discovery.skills`. The two repository adaptations fit in the system
prompt. Optional cards use at most 2,000 characters of the existing input budget after project evidence.

The static replay in `tests/test_planner_context.py` found a requestable Playwright configuration for
all three pinned projects. In Paperless the same read also exposed the backend's migration command.
To repeat, set `DAODAN_PLANNER_FILES` to a directory with one subdirectory per case at its
`examples/<case>/source.json` revision. Only `package.json` and `playwright.config.ts` are needed in
`paperless-ngx/src-ui`, `epic-stack` and `full-stack-fastapi/frontend`, plus
`paperless-ngx/src-ui/e2e/backend.py`. The replay checks what the planner can read. Execution gains
still require Kiri measurements.

### Does replacing the environment file change what the app can connect to?

Run `modal run tests/modal_engine_pytest.py --smoke DOTENV --args "tests/test_kiri_dotenv.py -q --tb=short"`.
This is the [Kiri prerequisite](../../docs/plans/indirizzi-e-connessioni.md) for addresses and connections.
Measure the actual settings object and a database connection. A successful query does not establish web readiness.

Use the two pins in `examples/` with different readers of the same key. Microblog loads `.env` with
`python-dotenv` in `config.Config`. Full Stack FastAPI reads `../.env` from `backend` with Pydantic Settings
in `app.core.config.settings`. Keep their source unchanged. In a disposable checkout supply a tracked root
`.env` with a generated test password and a `DATABASE_URL` using it. This models an in-scope file even where
the upstream normally ignores it. Use no personal values. Give the other required settings independently.

In Kiri on Modal run each project three times with the same inputs and a fresh PostgreSQL service in its pod.
The service gets `POSTGRES_PASSWORD` through `container.filled`. Use the normal proxy policy and record one-time
answers separately for each analysis. Only the settings loader's input changes.

| Arm | File in Kiri | Process at entry |
|---|---|---|
| File | Normal Daodan copy | No exported URL |
| Process | Normal Daodan copy | Same URL selected through `dotenv_env` |
| Reference | Unmodified test file using the test-only `real_env=True` | No exported URL |

**Decision rule, fixed before running.** Count one divergence per project only if the file arm reads a
placeholder and the project's settings reject that URL or pass the placeholder to the database driver, while
both controls load a valid URL and run `SELECT 1` against the service. Require rejection of an incorrect
test password in the controls. Record only outcomes, causes and network decisions. A failed checkout, restore,
service or control is inconclusive. Require two independent projects with this divergence before changing the
shared handling of authorised file values. Keep a single occurrence as a documented gap.

**15 December 2026.** The protocol was committed in `a6a71f3b6`. The
[first run](https://modal.com/apps/alfio-caprino/main/ap-tFR7f6TSEE603EmuXcK4kR) of
[`tests/test_kiri_dotenv.py`](../../tests/test_kiri_dotenv.py) at `2ecbf5021` parsed the URL with SQLAlchemy's
`make_url`. The [repeat](https://modal.com/apps/alfio-caprino/main/ap-rDjHLEhsgr9CJqjjOBFf0N) at `486c01d4b`
passed the setting directly to `create_engine`. Both runs gave the same results with Kiri 0.3.2, PostgreSQL 16
and Modal client 1.7.0. Client 1.5.5 had rejected the VM option before any tests ran.

| Project at its pin | File | Process | Reference |
|---|---|---|---|
| Microblog `a975ef648` | `Config` returned the placeholder unchanged. SQLAlchemy rejected the URL (11) | Pass (0) | Pass (0) |
| Full Stack FastAPI `aabb90126` | Pydantic rejected the placeholder in `DATABASE_URL` as its only validation error (10) | Pass (0) | Pass (0) |

Each pass means PostgreSQL returned 1 and refused the same connection with a different password. Both file
failures occurred before a database connection. All 12 analyses recorded empty lists of one-time network
answers. No hosts were added to the allowlists.

**Follow-up rule.** Add a fourth arm, `selected`, with exactly `DATABASE_URL` authorised in the root file.
Require both projects to pass the same two database checks. At entry neither the URL nor the service password
may be exported. The file must contain only the URL. Keep the three original arms and the same project pins.

**Decision.** Both projects meet the threshold for changing how Daodan copies authorised file values.
Both loaders gave an exported URL precedence over the placeholder. The failure occurs when the file is the
only source of the URL. This comparison used generated credentials and did not start either web server.

**Selected assignments, 15 December 2026.** [Kiri on Modal](https://modal.com/apps/alfio-caprino/main/ap-jSxHbcl9DdTvxicbWi6alt)
at `1e9d7c69c` passed the fourth arm for both projects (0). The file contained only `DATABASE_URL`. Neither
that key nor `POSTGRES_PASSWORD` was exported. PostgreSQL returned 1 and refused the wrong password.
The three controls repeated the table above. No model was used.

The same run started two synthetic Node HTTP servers in separate copies. Each module had to complete its build
and test without either file's private values or a process override. The API read its own URL from its file.
The web module read a different URL from its file and kept the explicit process override after loading it.
Both returned HTTP responses. The eight database analyses and the module analysis all recorded empty
one-time network decision lists.

The [repeat at `6a9b31bd0`](https://modal.com/apps/alfio-caprino/main/ap-VKa5w9W50eFCpt18sJldgr) added a
conflicting `URL` in both modules' `.env.example`. The two servers passed the same checks, the database
outcomes matched the first run and all nine network decision lists were empty.

**Output protection, 15 December 2026.** In the selected arm both probes also print the generated URL.
Require `database=[.env:DATABASE_URL]` in the published log, no withheld output and no generated password
in any saved file across all four arms. The reference must survive while the database checks still pass.

[Kiri on Modal](https://modal.com/apps/alfio-caprino/main/ap-tTUZT14FEdl7Zejpeq22dP) at `648c9314b` passed all three tests
without a model. Microblog returned 11 and Full Stack FastAPI 10 with the placeholder alone. Both returned
0 in the other three arms. Both logs kept the reference. The two Node servers passed their HTTP checks.
All nine network decision lists were empty.

The [related suite](https://modal.com/apps/alfio-caprino/main/ap-gMIbLutZK3apEpnRnU4StB) covered an ordinary password,
a short PIN, a scanner timeout and an interrupted phase. A synthetic App failure kept the same labels
in a graph node, a copied `.daodan` file and an MCP response. The model tests used scripted responses.
These checks cover literal values in new run outputs. They do not measure transformed secrets or older exports.

**Boundary cases.** The [repeat at `30ea01422`](https://modal.com/apps/alfio-caprino/main/ap-OcSzqUeOs9m91Hg8E8HeDS)
added `DEBUG=0` and `PORT=3811` to both Node modules' selected keys. Both still passed verification and
served HTTP. A fourth test started a Node program that printed a generated failure message long enough to
cut the password in the middle under the earlier limit. Its saved error contained `[user:PASSWORD]`
and no trailing fragment. All four tests passed without a model. The database outcomes were unchanged
and all ten network decision lists were empty.

The [22 targeted tests](https://modal.com/apps/alfio-caprino/main/ap-pIYqMjUdcRIXfztSqEWiSv) also covered
UTF-16 and UTF-32 JSON. With a simulated proxy, a refused private host stayed out of pending approvals,
a held private host received a denial and a different host remained available for approval.

### Worker counts in Kiri

Run `modal run tests/modal_engine_pytest.py --smoke WORKERS --args "tests/test_dynamic_workers.py -q"`.
Assign two CPUs on a host with more than two. The preparation, lifecycle commands, CI steps and execution must
all see two. Check each runtime with its own API and each build with the job count it passes to its children.

On 13 December 2026 the host exposed 20 CPUs. Python affinity, Node `availableParallelism`, Go `GOMAXPROCS`,
Java `availableProcessors` and .NET `Environment.ProcessorCount` each returned 2. CMake gave Make `-j2` and
Cargo set `NUM_JOBS=2` for the build script and kept `1` for a project with `build.jobs=1`. The CI step and
lifecycle command both inherited the limit. A step requesting `GOMAXPROCS=20` saw 2 in Go. With
`OMP_NUM_THREADS=20`, Make received `-j2` from `nproc`. Meson's Ninja backend peaked at 2 concurrent jobs
across eight independent targets, down from 3 without the flag. Bazel's Build Event Protocol recorded
`--jobs=2` in the parsed options. These checks cover worker settings and Ninja concurrency. Peak memory and
application thread counts require separate measurements.

### Catalogue

Corpus: every `examples/*/source.json`, at its commit. `modal_corpus.py` gives each project a Modal VM (4 CPUs,
16 GB), clones it, takes the plans from Daodan's pre-map and uses Kiri to verify and start the modules. A project can
declare several modules: each uses Daodan's preselected start, with its builds, dependencies and services. The
observers then run the suites they find for the modules without a start, or left without a verification in that run.
A project that declares no app is measured all the same; a failed checkout, a time limit or a missing requirement
gives an outcome with its phase and cause. Each phase has 30 minutes (`LIMIT`).

### Parameters

| Parameter | Setting | Effect |
| --- | --- | --- |
| Projects | `--only` | Comma-separated cases; empty for the whole catalogue. |
| Catalogue | `KIRI_CATALOGUE` | The folders of the cases, separated by spaces (`plan.catalogue`); empty for `examples`. A case is a folder with its `source.json`, and `commands.json` for the discovery; `benchmarks/gui-python` adds `benchmarks/gui-python/cases`. |
| Revision | the checkout | The run measures the checkout it is launched from. In a checkout of an earlier revision, one without `corpus.py`, start `modal_corpus.py` directly (below). |
| Network | `KIRI_AUTO_APPROVE` | `1`, the default: the analysis of each project runs as with `--dangerously-allow-all-hosts` (`egress.analysis(project, allow_all_hosts=True)`, the entry that flag sets): a request for a public host is answered «allow once» for the analysis of that project only, one for an address of the user's network «no», and Kiri's proxy checks again that the destination is public. The benchmark copies each answer, with its author (`by`: `flag`), into `network_decisions` under the phase that asked. No host is added to a pre-approved list. `0`: Daodan's normal handling of requests. |
| Memory | `KIRI_MEMORY_GB` | GB for each container that builds, tests and starts a project, as when a person sets it (`commands.set_memory_gb`); empty, Daodan sizes each container from the free memory of the VM (`runner.automatic`). The run's file carries the value in `memory_gb`. |
| Discovery | `--discovery` (`KIRI_CORPUS_LLM=1`) | The model reads the same commit and its proposals are compared with `examples/<case>/commands.json` (below). |
| Module planner | `--planner` (`KIRI_PLANNER=1`) | Off by default. Enabling it also enables discovery and selects the checked per-module proposals by flag. Leave both flags off for the base plan. |
| Correction | `KIRI_CORRECT` | Run zero to three correction rounds from Kiri's report. The launcher's default is three with the planner, none without. Each round can incur additional inference and VM costs. |
| Guidance | `KIRI_SKILLS` | Select `both` (planner default: startup skills, method and cards), `repository`, `off`, `method` or `technology`. In a pilot the base run always has guidance and corrections disabled. |
| Width | `--wide` | The size of the shards and how many run at once (`plan.py`). |
| Reader | `KIRI_CORPUS_ENDPOINT` | Select `janura-bench` (default), `openrouter-sonnet`, `openrouter-qwen-9b` or `openrouter-qwen-27b` from `.mukade/endpoints.json`. OpenRouter uses `OPENROUTER_API_KEY` in the Modal secret `daodan-llm`. Compare each profile against its own baseline. |

The other switches are variables too: `KIRI_VERIFY=0` measures the start alone, `KIRI_EXPLORE=1` also explores each
started app, `KIRI_READERS` sets how many readers ask the model at once (one by default, the internal gateway having
one slot), and `KIRI_HANDLER_AUDIT` reads only the syntax of saved GUI handler sites.

`plan.py` sizes the run. Without discovery: shards of 30 projects, at most 8 at once, 3 projects at a time in a shard;
with `--wide`, shards of 6 and at most 256 at once. With discovery: at most 4 shards at once, of 6 projects, or of 30
with `--wide`; each shard sends the model one request at a time.

### Discovery with the model

With `--discovery` alone the VM prepares the input of the `commands` task from the pre-map and the module graph
(`commands.given`). A separate Modal function (`infer_commands` in `tests/modal_live_llm.py`) reads the same commit
with Secretlint and Mukade on the benchmark profile of the internal gateway; the project VM never receives the model
secret. The comparison with `commands.json` comes after the answer.

- The runner keeps the starts already selected. In a folder without a start it selects the first proposal whose
  folder and arguments are identical to a start of the catalogue. In a folder whose declared start has no surface it
  selects the proposal with the same words that gives the surface the catalogue states.
- The reader has 30 minutes for a project, 300 seconds per request, and two more minutes to return; the runner waits
  32 minutes and 30 seconds.
- A read-only request is tried twice at most. After a second failure the provider counts as unreachable and no
  further call is sent (`gateway.unreachable` in the JSON, `gateway_irraggiungibile` in the CSV).
- The log lines `KIRI_PHASE` name the phase: `discovery`, `waiting_for_model`, `inference`, `resume`, or `native`.

### Correction rounds

With `--planner` and `KIRI_CORRECT` above 0, each project's run is three arms in one: the base plan is a run of its
own (`discovery=false`), round 0 is the model's plan as first run, and the last round is the plan corrected.

- After Kiri ran the plan, each module with a voice that failed or ran no test has a report
  (`module_commands.report`). It gives the voices in order, the selected start's declaration, the module's gaps
  and the last 4 000 characters of the first failed voice's log. The logs are masked as the run keeps them.
  The selected declaration, details and log pass the secret check too. If the check fails,
  the report withholds all three (`log_withheld`).
- A run with a `host_denied` or `approval_required` gap is not corrected: the model never sees a host or a refusal.
- The model is asked again only for the units that planned those folders, one call each, on the same text with the
  plan as kept (`SO FAR`) and the report (`REPORT`). What it asks to read is not followed. `check` keeps the answer
  as any other, and the plans are laid over the record (`module_commands.joined`): the next revision.
- Kiri retries only failed folders in the same VM. A folder omitted from the reply keeps its last result and gaps.
  Each entry in `rounds` records the apps, suites and voices observed that round, model calls, reports and elapsed
  time. It lists missing folders in `missing_roots` and omitted round 0 suites by folder in `missing_tests`.
- `correction` is `corrected` only after a retry leaves every observed app ready with its original suites present
  and all its tests passing. A successful first run needs no correction (`not_needed`). Missing folders or suites
  leave the result `incomplete`. A run with no actionable report and no verified recovery is `unresolved`.
- Other stops include a repeated failure (`same_failure`), an unchanged plan (`plan_unchanged`), an inference
  failure (`inference_<state>`), a blocked retry (`run_<state>`) or the round limit (`rounds`). A blocked retry
  retains the previous results and records the cause when available. `revision` identifies the last revised plan
  that returned a requested folder.
- A failure is the same when its voice, gap, exit code and log are, with digits and hex numbers read as `#`
  (`module_commands._steady`): an address, a duration or a temporary file's suffix changes at every run. A start
  carries its exit code, and its log is `app-<n>.log`. A plan is unchanged when every unit keeps the same item ids
  in the same order (`module_commands._runs`): the `why` and `set_aside` the model rewrites at every answer run
  nothing. SO FAR shows a start's surface, so a revision does not drop the display it chose.

**Example.** Cedar's web tests fail on `EPERM: chown lock.yaml.1284711419`. The model answers the same items with
a new `why`, and Daodan ends the batch with `plan_unchanged` without running Kiri again. Had it changed an item, the
next failure on `lock.yaml.995718809` would end it with `same_failure`. Cedar's start that stops on its usage text
(`exit 2`) and then on a missing setting (`exit 1`) is two failures, and the second goes to the model.

Standalone suites and Dockerfile stages run in round 0 only. Network approvals are scoped to one round.

With `--planner`, the reader runs `runnable` and `module_commands` against the base plan. Each start or test
keeps its preselected CI steps and the model's installations offered for that slot. Suites outside app verification
use the same choices. From v13 a proposed start can fill an empty folder. To replace a native start, the
same unit must cite its original ID in `set_aside` with a reason. If any unit confirms the native start,
the native choice wins. This rule applies only to automatic benchmark choices. The complete checked
reply remains available for review and scoring.

The report rejects mixed planner modes or profiles. It checks B for each project's module
and round, including further reading and retries, and gives the peak in `max_caratteri_per_modulo_e_giro`.
The project-wide `runnable` calls are counted separately from the module budget.

### Output

Each shard writes `kiri-corpus-<shard>.json` in the launch's folder and prints a line `KIRI_CASE` for each project as
it ends (`launch-<shard>.log`). `summarize.py` checks that the shards used one Daodan commit, one discovery mode, one
network policy and one memory, and that each project appears once at the commit of its source; it writes beside them:

- `kiri-corpus.csv`, one row per project: outcome (`esito`), modules, starts found and attempted (`avvii_tentati`:
  the modules whose command Kiri took on), ready modules (`pronti`), test commands and passed tests, toolchain
  versions, gaps and cause, seconds, and the columns of the discovery (`stato_llm`, `chiamate_llm`, `risposte_llm`,
  `retry_llm`, `comandi_llm`, `citazioni_scartate`, `gateway_irraggiungibile`) and those of the correction
  (`giri_correzione`, `pronti_senza_correzione`: the modules ready in round 0, `fine_correzione`), and the modules
  that started with a test of theirs not passed or not run (`avviati_non_verificati`; alone, they make the outcome
  `avviato_non_verificato`);
- `kiri-host.csv`: the network decisions by phase, tool, host and port;
- `kiri-summary.json`: the counts by outcome, the pre-map gaps where an expected start is missing, the gaps where a
  module was started and none is ready, and the projects still missing.

A start counts when its module has the state `ready`. The catalogue result is complete when the report holds one
row per project.

### Rerun

`corpus.py` starts Modal, which is no longer used: the commands below wait for their
[conversion](../../docs/backlog.md#8-prove-che-aspettano-la-conversione-da-modal). It starts the shards `plan.py` sizes, each
a `modal run` of `modal_corpus.py`, and writes the shards, their logs and the report in `--out`:

```sh
launch="uv run --with modal[api-proxy-support] python benchmarks/module-runtime/corpus.py"
$launch --out runs/all
KIRI_MEMORY_GB=4 $launch --out runs/two --only solid-hackernews,spring-petclinic
$launch --out runs/discovery --discovery --wide
KIRI_CORPUS_ENDPOINT=openrouter-sonnet $launch --out runs/planner --only normcap,lldap --planner
```

`summarize.py` alone writes the report of a run that is still going or of one repeated in part: with `--partial` the
projects not yet written are marked `in_attesa`, and `--supplement <folder>` adds the projects of a second run at
the same commit and network policy; for a project in both, the first run's result is used.

```sh
python benchmarks/module-runtime/summarize.py --inputs runs/all --out runs/all --partial
```

`windows_memory.py` measures the memory a container gets on a Windows PC with WSL 2, from a checkout there.

One shard runs directly on Modal with the same variables: `KIRI_CORPUS_LLM=1` for discovery and `KIRI_PLANNER=1` for
the per-module planner, `KIRI_CORRECT` for correction rounds and `KIRI_SKILLS` for guidance.

```sh
modal run benchmarks/module-runtime/modal_corpus.py --out kiri-corpus-0.json --shard 0 --shards 8
modal run benchmarks/module-runtime/modal_corpus.py --out smoke.json --only solid-hackernews,spring-petclinic
```

## Decision rule

The eight projects of the container rules are those that at 4 GB had a step killed by the kernel or a `rustc`
killed: chakra-ui, heroui, koel, paperless-ngx, umami, halloy, czkawka, lapce.

- **CPUs of the modules.** On the eight projects, at 4 GB, the pin to four CPUs stays if at least four no longer
  have a step killed for memory and none loses a ready module or a passed test against the measure at 4 GB without
  the pin. Otherwise it is removed.
- **Memory from the machine.** On the same eight, without `memory_gb`, the automatic shape stays if at least two of
  the three builds still killed for memory at 4 GB (`apps/www` of chakra-ui, the root of umami, `krokiet` of
  czkawka) are no longer killed and no project loses a ready module or a passed test against the run of the pin.
  Otherwise the fixed 4 GB return.
- **Next.js version rule.** On chakra-ui, without `memory_gb`, the row stays if the build log of `apps/www` names as
  many workers as the CPUs given to the step (`DAODAN-CPUS`) and the build is no longer killed for memory, without
  the project losing a ready module or a passed test against the run of the automatic shape. Otherwise it is
  removed, with its row of the register.
- **Python desktop apps.** Three projects, one per toolkit, with the start their references give and the discovery
  on: `fluent-m3u8` (PySide6), `pyfa` (wxPython), `ctk-theme-builder` (CustomTkinter). Each has one of three
  outcomes: ready with its window; a system library missing, named in the log; another cause.
  - A library missing in two projects enters the family's table; in one it stays a gap with its cause.
  - The confirmation of the window (a second reading after one second) enters only if two projects are ready with a
    window that is not theirs.
  - The list stays as it is if no project contradicts it.
- **System libraries.** On the four Python desktop projects of the catalogue (`fluent-m3u8`, `normcap`, `pyfa`,
  `ctk-theme-builder`), with the discovery on, the scan stays if no project stops on a library the table knows,
  `ctk-theme-builder` stays ready with its window, and no project's preparation takes more than three minutes over
  that of the runs of «Python desktop apps». A missing library the table does not know, or knows in more than one
  package, stays a gap with its cause (the line `DAODAN-LIBRARIES` of the log) until two projects show it. If the
  scan does not stay, the hand-written list returns.
- **Readiness** (written 16 December 2026, before the run with the change). Before: a verified web start
  (`DAODAN_VERIFY_HTTP`) was ready only on an HTTP status below 500. After: any HTTP answer but 502, 503 and 504 is
  ready (RFC 9110, 15.6.3 to 15.6.5), the review's reproduction R3-5 (`tests/test_findings_execution.py`). The
  baseline is the full run with discovery `49810972683` at `1e80b121`; the other is the same run at the commit of the change. The
  change stays if no project loses a ready module. Otherwise it is removed.
- **Command citations.** Sample: the fourteen projects with most discards in the four parts of the full run the
  gateway served without interruption (lldap, antennapod, atuin, navidrome, pdfsam, jellyfin, auto-dark-mode,
  clash-verge-rev, czkawka, actual, auth0-go, paperless-ngx, quarkus-super-heroes, jasontaylor-cleanarchitecture).
  Version 6 stays if the `does not hold` discards of the sample (`citazioni_scartate`) fall at least by half, from
  89, and the commands kept (`comandi_llm`) fall by no more than 5%, from 113. Projects where the gateway does not
  answer leave both sides of the comparison. Otherwise version 5 returns.

- **Model-planned environment and start** (plan
  [`docs/plans/avvio-guidato-dal-modello.md`](../../docs/plans/avvio-guidato-dal-modello.md), written 13 December
  2026 before any run of it; the thresholds are the owner's starting ones, calibrated before the runs and never
  after). The base plan is the preselection with no model. Before a run, each project's goals are fixed: the suites
  and starts the base plan declares for each module, and those the model adds. Every goal is counted: a suite or a
  start removed, skipped or replaced counts as missed.

  | Metric | Threshold, against the base plan |
  | --- | ---: |
  | Modules with a verified start (`ready`) | +10 percentage points |
  | Suites actually run (not `no_tests`: see below) | +10 percentage points |
  | Regressions (a module ready or a suite run by the base plan that the model's plan loses) | 0 |
  | Minutes of Kiri, the corpus's total for each configuration (with and without the correction) | at most 2 times |
  | Gain of the correction (model with correction against model without), on each of the first two metrics | +5 percentage points |
  | Characters sent to the model | at most B = 135 000 per module and per round |

  - A suite is run unless it is `no_tests` (`module_runtime.results`): code 5 of pytest or unittest, or code 0 with
    pytest's summaries only skipped or deselected where its log is pytest's alone (pytest, tox). Of any other runner,
    or a script beside pytest, Daodan reads only the exit code, so its code 0 counts as run even with no test: the
    report gives apart how many suites of the goals are of such runners, on each side, so that the metric is read
    with them.
  - B is absolute, because the base plan sends nothing to the model and no multiple of its cost means anything: two
    calls of `module_commands.CALL_CHARS` (60 000), the text and the one request for more it may make, each with the
    instruction and schema it sends (6 814 characters, measured on 14 December 2026), and the second's `SO FAR`
    (`commands.FOUND_CHARS`, 1 000). The characters are counted for the module the call is for, not by the text's
    first line, which is the same root README and CI for every module.
  - Each configuration runs three times. A threshold passes on the median of the three; regressions must be zero in
    each of them.
  - The small and the large model of `janura-bench` each pass on their own. The small one is enough if it stays
    within 10 points of the large one on each of the first two metrics.
  - Projects: normcap, healthchecks, mealie, paperless-ngx, spotify-player, codex-monitor, supersonic, tiny-rdm,
    pdfsam, docuseal, lldap, halloy, alacritty, czkawka, radicale, whisper-webui. The pilot, before the App's
    approval and the correction, runs five of them: normcap, healthchecks, paperless-ngx, alacritty, lldap; it goes
    on only if the model's plan does at least as well as the base plan with no regression.
  - Network requests are answered once per analysis (`KIRI_AUTO_APPROVE`, `by: flag`).
  - The arms (written 18 December 2026, before any run of them). The base plan is the run with `discovery=false`.
    The model's plan without correction is round 0 of the run with `planner=true` and `correct=3`, and the plan
    with correction is that run's last round: one run gives both, so the gain of the correction compares the same
    plan, model answers and VM. Kiri's minutes without the correction are round 0's seconds; with it, the run's.
  - A correction round is one call: at most `CALL_CHARS` of the unit's text, the plan so far, the report and the
    instruction with the correction's paragraph, within B (`tests/test_module_commands.py`).
  - For this pilot the owner authorized OpenRouter. The small model is `qwen/qwen3.5-9b` and the large one
    `qwen/qwen3.5-27b`, each with a 262144-token context and a 16384-token output limit. The paid schema check
    is `modal run tests/modal_live_llm.py --args "tests/live_pilot.py -m live_llm -v"`.
    `pilot.py` runs all 45 cases at the checked-out commit and the five revisions in `examples/*/source.json`. It starts
    Modal, which is no longer used, and waits for its [conversion](../../docs/backlog.md#8-prove-che-aspettano-la-conversione-da-modal):
    `uv run --with 'modal[api-proxy-support]' python benchmarks/module-runtime/pilot.py --out <folder>`.
    Three repetitions each run the base plan and both planners with verification
    enabled. Guidance (`skills=both`) and three correction rounds are the defaults. The nine groups run at once, each with
    its five project VMs and one reader per project (`KIRI_READERS`); a run lasts about as long as its slowest project.
    `--groups 27b-2 --only alacritty,healthchecks` repeats only the cases a run lost.
    Each `<profile>-<repetition>` folder holds the raw shard, its own report and the launch's logs. The shard records
    the base revision, goals before selection (base and added starts and suites by content ID) and
    `kiri_seconds` spent running the project VM commands, excluding queue and model time.
  - For a repeat with planner v11, keep the same goals, thresholds, profiles, projects and repetitions. First check
    that both profiles can return a plan containing the declared suite of `tests/live_pilot.py` and that the
    checker accepts it. This check runs no project command. If the reader fails or names a different base,
    let Kiri finish native verification in the same VM and mark the case incomplete. A checked plan with zero
    usable items also runs the base alone. The raw shard records `planner_fallback` (`failed`, `stale` or `empty`),
    the original reader result and its costs. The CSV identifies these runs in `completezza_llm`.
  - If the rule passes, with an engine the App offers the model's plan by default and the hand-written binding rules
    of `premap/renovate.py` shrink to what the base plan needs. If it does not, the task stays off and the part that
    does not pay is removed.

- **Images no one builds.** A Dockerfile that no Compose service and no CI step builds is built as
  `docker build -f <file> <its folder>`, with no argument. In the full run at `117b77a4`, 40 such builds in 25
  projects fail at a `COPY` whose source that folder does not hold (`priorities.md`, P1 no. 1). To try: before the
  build, BuildKit's reading of the Dockerfile and the files of the folder; a `COPY` or `ADD` from the context whose
  source the folder lacks makes the start an `image_build_unstated` gap with the line and the source, and no build
  runs. Two native runs of the 25 projects (actual, anything-llm, beekeeper-studio, epic-stack, fastapi-forge,
  gin-vue-admin, glances, gotify, huginn, kuvasz, lapce, linkding, litestar-fullstack, mall, mediamtx, memos,
  opengym, otel-demo, petclinic-microservices, pocket-id, teslamate, tilt-example-microservices, uptime-kuma,
  vaultwarden, wger), with and without the check. The check stays if the builds that fail on an absent `COPY`
  source fall to zero, each an `image_build_unstated` gap; no image ready without the check becomes a gap; and the
  seconds fall. Otherwise it is removed.
- **System packages of a build.** In the full run at `117b77a4`, a build or a test run of 12 projects stops because
  pkg-config does not find a module: `dbus-1` (clash-verge-rev, ecopaste, hoppscotch, pake, yaak), `gdk-3.0`
  (codex-monitor, geolibre), `pango` (czkawka), `libsoup-2.4` (pot-desktop), `alsa` (halloy, spotify-player),
  `gpg-error` (gpg-tui) (`priorities.md`, P1 no. 2). The `-dev` package of each comes from the table
  `daodan/data/system-pkgconfig.tsv`, built from the same Contents indexes as the library table and pkg-config's own
  search path in the image. Two native runs of the 12 projects, with and without the install. The install stays if
  in at least eight projects no build or test log says pkg-config lacks a module the table names; no module ready
  without it stops being ready; and the seconds of the 12 rise by no more than half. A module the table does not
  know, or knows in more than one package, stays a gap with its cause. Otherwise it is removed, and the gap names
  the package from the table.

## Result

The measures below are runs of the workflow `modal.yml`, removed on 18 December 2026; their artifacts are on GitHub
Actions and no results file of theirs is kept in this folder. Each figure carries its run and the Daodan commit. From
that day to 26 December 2026 `corpus.py` and `pilot.py` launched the corpus and the pilot, outside GitHub Actions, and
wrote their results in the folder given to them.

- **Pilot P, planner v11 with Kiri feedback.** [Run 50270699220](https://github.com/acaprino/daodan/actions/runs/50270699220)
  at [`005c91094`](https://github.com/acaprino/daodan/commit/005c910945859d77b92065418b980070cc69bc7d)
  used `correct=3` and `skills=off`. The [preflight](https://modal.com/apps/alfio-caprino/main/ap-Zblehht0xnKKNqWSS6wqc7)
  passed for 9B. The 27B model cited a word absent from the source and passed on an
  [unchanged repeat](https://modal.com/apps/alfio-caprino/main/ap-OCBfNOo54FvM2vZnKRNcUk).
  **P failed. Keep F3 and F4 on hold.** Of 45 cases, 42 were complete. Healthchecks was the only module that reached readiness.

  Each cell with three values follows repetition order. A module counts once per project and folder.
  Suite goals include the additions frozen before selection. Parentheses count goals assessed by exit code
  alone. The table counts a failed suite as run under the benchmark convention. The last column counts
  lost base goals. Round 0 and the final outcome share the same VM.

  | Plan | Ready modules | Suites in run 1 | Run 2 | Run 3 | Passed suites | Lost goals |
  | --- | --- | --- | --- | --- | --- | --- |
  | Base | 1/9, 1/9, 1/9 | 6/6 (5) | 6/6 (5) | 6/6 (5) | 2, 2, 2 | 0, 0, 0 |
  | 9B round 0 | 1/9, 1/10, 0/9 | 6/7 (6) | 6/7 (6) | 8/9 (8) | 2, 2, 2 | 0, 0, 1 |
  | 9B final | 1/9, 1/10, 1/9 | 6/7 (6) | 6/7 (6) | 6/9 (8) | 2, 2, 2 | 0, 0, 0 |
  | 27B round 0 | 1/10, 1/9, 0/7 | 6/7 (6) | 7/8 (6) | 3/4 (3) | 2, 2, 1 | 0, 0, 1 |
  | 27B final | 1/10, 1/9, 0/7 | 5/7 (6) | 7/8 (6) | 3/4 (3) | 1, 2, 1 | 1, 0, 1 |

  The [second 27B group](https://github.com/acaprino/daodan/actions/runs/50270699220/job/155052046751)
  includes two incomplete cases. The provider returned no text for healthchecks and exhausted the output
  limit for normcap. Kiri ran the base plan for both. The table records the observed fallback outcomes.
  Neither counts as a model success. The [third group](https://github.com/acaprino/daodan/actions/runs/50270699220/job/155052047327)
  was stopped during Paperless. Run 3 for 27B reports only the other four projects. Healthchecks lost
  its verified start. There is no three-run 27B estimate on the full sample.

  The 9B planner returned no usable items in 8 of 15 cases. In run 3 its two added healthchecks commands
  exited 127, so neither demonstrates that a test actually ran. The correction dropped both and restored
  the base Docker Compose start. The median gain from correction across paired runs was zero on both metrics.

  In 27B run 1, Alacritty passed `cargo test --release` in round 0. The revision retained the suite but
  removed its root start. The rerun returned only the child folder. `correction.laid` discarded the old
  root result and `modal_corpus.measure` skipped standalone tests during correction. This lost a goal in
  the final report. The suite itself had passed. Track every frozen goal across corrections, including
  folders that disappear. An empty set of reports alone cannot establish recovery.

  Median Kiri time was 43.8 minutes for the base and 49.6 for 9B after corrections. The first two 27B
  runs took 53.4 and 50.9 minutes including fallbacks. Recorded peaks were 94,874 (9B) and 107,658 (27B)
  characters per module and round, within 135,000. The recurring failures included missing display variables
  for Alacritty, a missing desktop portal for NormCap and a denied pnpm ownership change for Paperless.
  This run measured the updated planner with guidance off. It cannot isolate the graph's contribution or
  establish the effect of technology cards.

- **Pilot P with openrouter-sonnet, one repetition.** [Run 50261655308](https://github.com/acaprino/daodan/actions/runs/50261655308)
  at [`13591178`](https://github.com/acaprino/daodan/commit/135911780ff63b5847ac4090dc8bd6c680f8a2ed), `planner=true`,
  `correct=3`, against the base [run 50252225559](https://github.com/acaprino/daodan/actions/runs/50252225559) at
  `3f5f2b31`. Ready modules 1/10 in all three arms (Healthchecks); passed suites 2/7 for the base, 4/9 for round 0 and
  the final round (Healthchecks' two added tests). Kiri took 70.6 minutes against 40.2. **P failed.** The rounds
  showed four defects of the loop, fixed since: every failed start had the same identity, so LLDAP's
  `cargo run --bin lldap -- run`, past the usage text and stopped on `LLDAP_JWT_SECRET`, and Alacritty's lost display
  both ended `same_failure` after one round; SO FAR did not show the surface, so Alacritty's revision dropped
  `desktop`; the unchanged-plan check hashed the model's prose, and the same log at other addresses looked new, so
  NormCap and Paperless-ngx spent three rounds on one plan and one failure. NormCap's three failing tests (two need
  the desktop portal and are skipped by the project's CI) and Paperless-ngx's `pnpm install` under a root without
  `CAP_CHOWN` are not the plan's to fix. A package offered at `.` was not applied to Alacritty's start in
  `alacritty`, and no gap says so: still open.

- **Model-planned environment and start, pilot P.** [Run 50140705977](https://github.com/acaprino/daodan/actions/runs/50140705977)
  at `6a9e575f2` (v9) completed 44 of 45 cases. Only healthchecks was ready in each repetition. The table counts
  suites that ran, including those that returned failures. The count in parentheses gives the goals whose runner
  can only be assessed by exit code.

  | Plan | Ready modules | Suites, first run | Second | Third | Regressions by run | Median Kiri minutes | Peak characters |
  | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
  | Base | 1/9 | 6/6 (5) | 6/6 (5) | 6/6 (5) | — | 41.0 | 0 |
  | Qwen 3.5 9B | 1/9 | 6/6 (5) | 6/6 (5) | 6/6 (5) | 0, 0, 0 | 44.4 | 80,694 |
  | Qwen 3.5 27B | 1/9 | 6/7 (6) | 6/7 (6) | 6/8 (6) | 0, 0, 1 | 42.3–45.2 | 102,567 |

  The 27B response for normcap in repetition three had the wrong JSON root type. The runner stopped before the
  base suite ran. Kiri time for that case is missing, so the two complete repetitions bound the median.
  The extra pytest goal for paperless-ngx in the last repetition already ran outside the base goals.
  The checker kept 0 proposals from 9B and 20 from 27B. Fields incompatible with the proposed action accounted
  for 89 of 94 drops and 115 of 237 drops, respectively. **P failed.** Revisit F2 before F3 or F4.

- **Catalogue.** Full run with discovery at `117b77a4`: the gateway did not answer in 77 projects, and the citation
  check discarded 307 model commands in 91 projects (213 tests, 94 starts); 255 of them have in `has` something
  other than a piece of the cited line, 43 have no words.
- **CPUs of the modules.** Run `48657302907` at `7cfe1b5c`, 4 GB, pin to four CPUs, against the measure at 4 GB
  without the pin at `117b77a4`: five of the eight no longer have a step killed for memory (heroui, koel,
  paperless-ngx, halloy, lapce) and none loses a ready module or a passed test. **The pin stays.** Three
  single-process builds stay killed (`memory_limit_reached`): `apps/www` of chakra-ui and the root of umami (Next.js
  builds), `krokiet` of czkawka (`rustc`).
- **Memory from the machine.** Run `48664368662` at `b1a7cc44`, without `memory_gb` (in the 16 GB VM the shape is
  four CPUs and 10 GB): two of the three builds are no longer killed (the root of umami, `krokiet` of czkawka) and
  no project loses a ready module or a passed test. **The automatic shape stays.** The build of `apps/www` of
  chakra-ui stays killed at 10 GB: its log says «Generating static pages using 19 workers» with the pin to four CPUs
  on.
- **Memory from the machine, on Windows.** [Run 51108289426](https://github.com/acaprino/daodan/actions/runs/51108289426),
  22 December 2026, on a GitHub Windows machine with 16 GB and WSL 3.0.5.0, whose WSL 2 machine gets 7.75 GB. Windows
  alone would have halved the container with nothing else running:

  | Moment | Windows reports | Shape from it | Daodan reads | Shape |
  |---|---|---|---|---|
  | Engine started | 12.14 GB | 4 CPUs, 10 GB | 12.52 GB | 4 CPUs, 10 GB |
  | 6 GB of files written in the machine | 6.38 GB | 2 CPUs, 5 GB | 12.72 GB | 4 CPUs, 10 GB |
  | The files just removed | 6.53 GB | 2 CPUs, 5 GB | 12.95 GB | 4 CPUs, 10 GB |
  | 14 seconds later | 10.94 GB | 4 CPUs, 10 GB | 12.50 GB | 4 CPUs, 10 GB |

  A reading takes 0.15 to 0.9 seconds. These 10 GB were more than the machine has. Since then a container started
  beside the engine gets no more than the machine can give, in whole half GB: two CPUs and 7 GB there, with nothing else running.
  [Run 51168402840](https://github.com/acaprino/daodan/actions/runs/51168402840) gave that shape to the containers of
  Paperless on Windows, and all 46 recorded ones ended with 0. The first container of an analysis is sized before the machine runs, by the PC's memory.
- **What each tool sees.** Run `48741325750` at `6f5b48bb`, in the real Kiri, in a step pinned to four CPUs on a
  machine that shows twenty:

  | Counter | Sees |
  | --- | --- |
  | `nproc` | 4 |
  | Python, `os.sched_getaffinity` | 4 |
  | Node, `os.availableParallelism()` | 4 |
  | `nproc --all` | 20 |
  | Python, `os.cpu_count()` | 20 |
  | Node, `os.cpus().length` | 20 |

- **Next.js version rule.** Run `48741901576` at `809b0672`, without `memory_gb`: the build of `apps/www` says
  «Generating static pages using 4 workers», finishes its 281 pages and the app is ready; no step of the project is
  killed for memory. The ready modules go from nine to ten, the two passed tests stay, and the run takes 968 seconds
  instead of 1257. **The row stays.**
- **Python desktop apps.** Runs `48807078262` at `834a60a8` and `48810429330` at `90861107`, with the discovery:

  | Project | Outcome | Cause |
  | --- | --- | --- |
  | `ctk-theme-builder` | ready, window «CTk Theme Builder»; `pytest` passes | |
  | `fluent-m3u8` | system library missing | `ImportError: libdbus-1.so.3` on the import of `PySide6.QtGui` (run `48807078262`); in the other runs the citation check discards the start the model gives |
  | `pyfa` | another cause, of the project | `uv` chooses Python 3.14, for which wxPython 4.3.1 has no ready package: its build from source fails (`restore_failed`) |

  `libdbus-1` is missing in one project and stays a gap with its cause. One app is ready, with its own window: the
  confirmation of the window does not enter. **The list stays.**
- **System libraries.** Run `48852140626` at `a25c5513`, discovery with `openrouter-sonnet` (run `48835746333` with
  `janura-bench` decides nothing: the gateway did not answer in three projects of four). The model here only picks
  the start; the rule does not depend on it.

  | Project | Outcome | Seconds (before: `48807078262` / `48810429330`) |
  | --- | --- | --- |
  | `fluent-m3u8` | ready | 157 (161 / 74) |
  | `ctk-theme-builder` | ready | 132 (185 / 164) |
  | `normcap` | `app_not_started`: the declared test exits with 1 (368 passed, 26 failed, 28 errors), nearly all for «No Tesseract binary found!»; Qt6 and PySide6 load | 349 (not measured) |
  | `pyfa` | `restore_failed`, as before | 227 (349 / 238) |

  `fluent-m3u8` no longer stops on `libdbus-1.so.3`, `ctk-theme-builder` stays ready, and no time rises by three
  minutes. `normcap` declares the `tesseract` executable in CI. The library scan missed it in this run.
  **The scan stays.**
- **Command citations.** Run `48853784847` at `a25c5513`, with `openrouter-sonnet` (the Janura gateway was down):
  on the sample the `does not hold` discards are 1 (from 89) and the commands kept 219 (from 113); the model
  answers in all fourteen projects (372 calls, no retry). The figures pass the rule, but the baseline was measured
  with `janura-bench` and here the prompt and the model change together: **version 6 stays provisionally**, and the
  rule closes with a run of the same sample with `janura-bench`.
- **Images no one builds.** Runs `48955483248` at `5a32f2d0` (without the check) and `48955714301` at `c41ef009`
  (with it), native, read from their `KIRI_CASE` lines. Without the check 24 of the 25 projects have an
  `image_build_failed` gap; with it, 4 (fastapi-forge, lapce, otel-demo, vaultwarden), whose builds
  fail at another instruction in the full run (an empty `ARG` in a `FROM`, a `RUN`). No project loses a ready module
  (17 in both runs). The seconds of the 25 projects go from 12,292 to 11,678. The per-build cause of the four that remain
  is in the runs' artifacts and was not read here. **The check stays.**
- **System packages of a build.** Runs `49009886229` at `f912ddaf` (without the install) and `49009921765` at
  `e06c5313` (with the runs again, at most two), native, read from their `KIRI_CASE` lines. geolibre and hoppscotch
  stop at the native phase's 1,800 s in both runs, czkawka only with the install (1,799 s without it): no log of
  theirs is read. With the install the build gets past pkg-config in gpg-tui, halloy and spotify-player (now ready);
  clash-verge-rev, codex-monitor, ecopaste, pake and yaak, all Tauri, still end with `system_package_unavailable`;
  pot-desktop still fails its build, whose log is in the artifacts and was not read. That is 3 projects of 12, or 4
  with pot-desktop, against the 8 the rule asks. Ready modules go from 4 to 5 and none is lost. The seconds of the 12
  go from 7,630 to 10,808 (+42%), with czkawka cut at the limit. **The install does not stay** by the rule: the runs
  again are removed, and the gap names the package from the table.

## Limits

- No results file of these runs is in the repository: the figures rest on the run ids above. Only the offline replay of
  planner v16 keeps its own (`results/planner-replay.json`).
- «What each tool sees» does not cover the JVM, .NET, Go and Rust, which by their documentation count the affinity.
- A container does not hide the machine's CPUs from `os.cpus()`, and Node has no parameter for it: a tool that counts
  the machine's CPUs needs a version rule of its own or stays a row of the register.
- In «Python desktop apps» the Qt libraries were not reached, because `fluent-m3u8` stops before them.
- The discovery depends on the gateway: a project where it does not answer has no model result.

## CI prerequisites

Use the pinned NormCap and Healthchecks workflows. Keep extraction if the Ubuntu job supplies Tesseract and its
three language packs for NormCap and all three development packages for Healthchecks, with their source steps.
No package from a different platform or an unresolved condition may be selected by default; the job's other facts
stay reported, and an unresolved installation is offered, not selected. A name APT refuses fails its own step only. Check the selected packages in Kiri
before the restore and in the execution image. Count a ready app only after its ordinary verification and launch.
For both repositories require the same package names and workflow sites in the module stack, dependency graph
and installation commands. A shared workflow must leave unrelated modules untouched. Model-only suggestions
stay out of the project's declared dependencies.

Run `modal run tests/modal_engine_pytest.py --smoke CI_PACKAGES --args "tests/test_ci_prerequisites.py -q"`.
Use `--smoke NORMCAP` for the desktop suite and `--smoke NORMCAP_DBUS` to include a reviewer's proposed
`dbus-x11` and `xdg-desktop-portal-gtk` packages. Each analysis uses one-time network approvals.

- Kiri run `ap-q7kzIX5pDolPSxZD9Zn8jw` found all seven required packages with the pinned Stack Analyser active.
  The graph and module stack assigned each set to one module. The installation commands cited the same workflow
  steps, `cicd.yaml#jobs.test.steps.3` and `coverage.yml#jobs.test.steps.2`. Both phases
  exposed the installed programs and libraries. Tesseract listed `eng`, `jpn`, `chi_sim` and `osd`. A separate
  mixed-platform workflow skipped foreign packages and reported a missing matrix value. An unavailable package
  stopped the restore with a named failure.
- In the three-module test, only the API received the shared workflow's Graphviz dependency and installation
  command. Run `ap-Jizmxl5J81snIPkdvmtfiQ` also checked that simulated model suggestions stayed optional
  for both starts and tests and left the declared package list unchanged.
- In run `ap-9dXqU61TCOlg0MNk96JNR3`, selecting the Ubuntu setup and documented start for NormCap gave
  398 passed, 13 skipped and 3 failed. The start stayed blocked. Two tests needed a D-Bus screenshot portal.
  The missing-binary test resolved its simulated bundle path to `/bin/tesseract` under the `/work` checkout,
  where Ubuntu already provides the executable.
- Run `ap-5oODVwHg8U1QldI5hsCcDH` added both proposed D-Bus packages. The portal answered without the
  `org.freedesktop.portal.Screenshot` interface. The same three tests failed and the app stayed blocked.

## Standalone JavaScript suites

The [22 December control](https://modal.com/apps/alfio-caprino/main/ap-lEDOT0LhRR4oA3QzyihWES)
on `7c1df4cbe` checked two independent pnpm 11 projects outside the five-project pilot.
Neither reproduced the permission error on Paperless's installed lockfile. Both exposed a different
problem. The standalone recorder invoked npm despite the pnpm declaration. In Zustand at `5d66d53be`
the test script then failed to find pnpm (127). In Elk the CI setup could not find pnpm and the test
also lacked a module from UnoCSS.

Repeat with `pilot.py --groups base-1 --only elk,zustand` on the same pins. Check which manager actually
invoked the package script, whether the nested pnpm command was available and where the run stopped.
Keep unrelated failures visible. A change of manager alone earns no successful suite.

The [mixed workspace test](../../tests/test_codebase_map_dynamic_javascript.py)
[failed before the change](https://modal.com/apps/alfio-caprino/main/ap-vlf3D04ePoXxNbg1owPDef).
[All 150 recorder, Turbo and preparation tests](https://modal.com/apps/alfio-caprino/main/ap-iso6LS4SztWToOHnAQ2xSL)
passed with the [shared manager choice](../../docs/adr/2026-12-22-run-recorded-package-tests-with-the-restore-manager.md).

The [repeat at `73680a2c2`](https://modal.com/apps/alfio-caprino/main/ap-cwc9ybzZej3YlDODNQCRqA)
ran both root scripts with `pnpm run test`. Neither project reported a missing pnpm in the CI steps.

| Project | Earlier root script | Same pin with the shared manager |
| --- | --- | --- |
| Zustand `5d66d53be` | No recorded process, exit 127 | 15 processes, nested scripts started. Formatting reached the pnpm store and stopped with exit 2. The separate `test:spec` still passed |
| Elk `6b956a6d4` | No recorded call, missing UnoCSS module | Vitest ran 53 tests, 48 passed and 5 failed. It reported 14 errors and exited 1. The earlier postinstall gap remains |

GraphiQL `7a6311da0` provided an independent pnpm 10 check with `--only graphiql`.
In the [control](https://modal.com/apps/alfio-caprino/main/ap-kdYQKAQNDp8tbJKKDuC97F) the root script
exited 127 on a missing pnpm and none of eight explicit Turbo tasks started. On the
[same pin after the change](https://modal.com/apps/alfio-caprino/main/ap-VTXsfzAmhMTbNCMHcEavcf)
the root script reached Turbo and exited 1. All eight explicit tasks ran, seven exited zero and
`graphql-language-service-cli#test` failed. The same six app roots remained ready. These are command
outcomes outside the five-project pilot. An exit code alone cannot establish how many tests ran.

The [app and selection suite](https://modal.com/apps/alfio-caprino/main/ap-eskI1lpniGdDYTxDFrM8qi)
passed 220 tests and skipped 16. The broader VM run mixed ordinary and Kiri tests.
[Before](https://modal.com/apps/alfio-caprino/main/ap-YOJCGojvJjpYdo7KjamPpO) and
[after](https://modal.com/apps/alfio-caprino/main/ap-o7EtNm9USIrSSBTDqysJq4), 25 cases failed
in both runs on the VM without Node and npm. Solid Hacker News also failed on the control.
The changed run had one assertion tied to shell quoting. After checking the quoted argument
as a unit, [all three focused checks](https://modal.com/apps/alfio-caprino/main/ap-lvsCgjJ0aewPjFXT3CMmry)
passed in the VM, including two Node and pnpm versions in one Kiri project.

## What AI adds to command discovery

The [W3 and W7 comparison](../../docs/plans/prodotto-minimo/piano.md#scoperta-dei-comandi-e-verifica-degli-esiti)
uses the same revisions and objectives. W3 repeats `base-1` to catch regressions without a model.
W7 measures which objectives the model helps reach and which its corrections recover after a Kiri report.
For each step, list gains and losses separately. Keep incomplete runs visible.

Finding fewer build, test or start commands without AI is expected. Investigate a lost declaration even
if the model recovers it. A useful suggestion based on the README alone gives no reason to add a parser.
Count each objective once per variant and repetition, only with the evidence below. A proposed command,
its selection and its execution are distinct events.

### D19.2 · Paired diagnostic with Janura

[22 December results, fallback cases and Kiri timings](../minimum-product/pilot.md#d192--what-janura-added)

Run the [base group](#d071--base-pilot-targets-before-execution) and the assisted group from the same
Daodan checkout. Use the same five pins and one repetition for this diagnostic. The assisted group
uses the Janura benchmark profile, one reader, both types of guidance and at most three corrections
on the modules that failed. The benchmark flag selects the proposals for this run only. The product
keeps its normal selection rules. This single pair cannot establish a median or qualify a rollout.

For a separate check of the Janura profile and the planner, use the synthetic package in
[`live_pilot.py`](../../tests/live_pilot.py). Its README names the same `pytest -q` as its test plan.
The [22 December 2026 check](https://modal.com/apps/alfio-caprino/main/ap-IVmhrDP0d8XMMg8vLgDNVa)
kept that command with no gaps. This exercises the response and its validation without running a
project or measuring a launch. The historical two-profile checks used the older test at `7c1df4cbe`.

```sh
uv run --no-project --with 'modal[api-proxy-support]' python -m modal run tests/modal_live_llm.py \
  --args 'tests/live_pilot.py -m live_llm -q -s --tb=short'
```

```sh
export KIRI_PILOT_REPEAT=1 KIRI_VERIFY=1 KIRI_AUTO_APPROVE=1 KIRI_EXPLORE=0 KIRI_READERS=1
KIRI_CORPUS_ENDPOINT=janura-bench KIRI_CORPUS_LLM=1 KIRI_PLANNER=1 KIRI_SKILLS=both KIRI_CORRECT=3 \
  uv run --no-project --with 'modal[api-proxy-support]' python -m modal run benchmarks/module-runtime/modal_corpus.py \
  --only normcap,healthchecks,paperless-ngx,alacritty,lldap --parallel 3 --out runs/janura-1/kiri-corpus-0.json
python -I -B benchmarks/module-runtime/pilot_evidence.py runs/d07-base/base-1/kiri-corpus-0.json
python -I -B benchmarks/module-runtime/pilot_evidence.py --janura runs/janura-1/kiri-corpus-0.json
```

When corrections are attempted, `planner.rounds[0]` holds the first observations and `apps` the final ones.
The other test observers run once. A correction without `apps` contributes only its recorded model usage.
Keep a native fallback separate from any plan the model supplied.
Count the first request batch once in `planner.usage` and add only later rounds' usage. Input characters
include module selection, follow-up reads and retries. Missing metering stays unknown.
The total `kiri_seconds` includes discovery and all executions in the VM, excluding waits for Janura.
Keep the raw reports private. Review the projected records before sharing them.
[Report and correction tests](https://modal.com/apps/alfio-caprino/main/ap-JsAg5tvATQMSXvguy75cnw)
passed 49 cases on 22 December 2026.

### D19.3 · Repeating the paired pilot

**Example.** A proposal adds a test command for Cedar's cart. The test starts, then fails.
That proves execution. The cart still lacks a passing suite, and a passing suite that disappears
in one run remains a regression even if the other two runs keep it.

**Protocol fixed on 23 December 2026 before running.** Pin the first commit with this protocol.
Use three repetitions of the [paired diagnostic](#d192--paired-diagnostic-with-janura), numbered
1–3 with `KIRI_PILOT_REPEAT`. Each uses the five existing pins, the same 15 test objectives and
six launch objectives, with exploration off, verification on and three workers per arm.
The base arm uses `KIRI_CORPUS_ENDPOINT=base KIRI_CORPUS_LLM=0 KIRI_PLANNER=0 KIRI_SKILLS=off KIRI_CORRECT=0`.
Keep Janura at 16,384 tokens, one reader across the experiment. Keep these repetitions separate
from the 22 December run. Start a new pair only after the previous reader stops.

Use the [decision rule](#decision-rule) for medians, per-project losses and cost. Count the initial
and final observations of an assisted VM separately without adding their work together.
Preserve the fallback and mark each incomplete plan. Report verified responses, real suite executions
and passing objectives separately. A stopped stream, missing timing or unanswered request remains
visible. Never treat missing data as zero. Require three comparable repetitions with no lost
objectives in any of them to consider extending the pilot. Leave the extended thresholds separate.
No replacement trials or larger-cap pilot.

**Example.** Cedar sends 30 characters twice and a follow-up of 50 for the same module.
That round costs 110 characters. A project-wide selection adds to the total, while a missing
module or round leaves the peak unknown.

The [evidence reader](pilot_evidence.py) keeps the repetition number and each request batch's
`peak_module_chars`. It uses the [corpus report's](summarize.py) accounting for retries and
follow-ups, with the historical round-one default confined to the corpus report. Count the first
batch once and add only correction batches. A connection probe contributes its path and status.
Review the projected paths before publication. The [report checks on 23 December](https://modal.com/apps/alfio-caprino/main/ap-xEllrTsdByyWsvwi8MsJB1)
passed 38 cases, including a missing round, missing module and invalid retry count.

### Janura output limits on two planning requests

On 22 December 2026, the [comparison at `1a74db846`](https://modal.com/apps/alfio-caprino/main/ap-4Mg65KmJTnSKJX2AZg4bAF)
used the first masked planning request of each project, without the module selection step.
For each project the reader sent the same input and schema twice, first with the default effort,
then with low effort. Consider low effort for a larger test only if both replies match the schema,
at least one failure is recovered and no usable answer is lost.

```sh
KIRI_COMPARE_EFFORT=1 KIRI_CORPUS_LLM=1 KIRI_PLANNER=1 KIRI_SKILLS=both KIRI_READERS=1 \
  uv run --no-project --with 'modal[api-proxy-support]' python -m modal run benchmarks/module-runtime/modal_corpus.py \
  --only normcap:1,healthchecks:1 --out runs/effort.json
```

| Project | Default effort | Low effort |
| --- | --- | --- |
| NormCap | Output limit at 143.43 s | Output limit at 143.69 s |
| Healthchecks | Output limit at 143.92 s | Schema accepted at 136.48 s |

Keep the current setting. One pair recovered a complete reply. NormCap still hit the output limit.
This comparison checked structure only. It skipped citation checks, test execution and app starts.
Its four requests are separate from the 20 in D19.2.

### Planning reply limits and command retention

**Example.** The Cedar shop has a Makefile with a start and a build. A reader can send a complete plan on its
last token, stop halfway through the plan or send no answer at all. Daodan checks a complete reply even at
the limit. If a follow-up read fails, the first usable plan stays visible alongside the failure.

On 22 December 2026 the [pilot at `7c1df4cbe`](../minimum-product/pilot.md#d192--what-janura-added)
recorded [13 module requests](../minimum-product/results/pilot-2026-12-22-planning.tsv), excluding selection
and corrections. Ten went unanswered in 143.55–144.33 seconds each, one attempt each, under a 300 s timeout.
The longest input (59,590 characters) received an answer. Character counts alone do not explain the failures.

| Project | Answered | Limit before an answer | Limit during JSON |
| --- | ---: | --- | --- |
| Alacritty | 1/2 | Yes | |
| Healthchecks | 0/3 | Yes | Yes |
| LLDAP | 2/5 | Yes | |
| NormCap | 0/1 | | Yes |
| Paperless | 0/2 | Yes | |

The original report grouped diagnostics by project. The two columns mark the presence of a diagnostic,
so Healthchecks appears in both. The TSV keeps the order within each module. A second request is a read
requested by the first reply. No cause has been assigned retrospectively to individual requests.

The [Modal check on 22 December](https://modal.com/apps/alfio-caprino/main/ap-R3b4GpeAPqdoLfVk29M0ov)
used [Mukade v0.1.22](https://github.com/acaprino/mukade/blob/v0.1.22/src/ask.rs) and a loopback server
with synthetic replies. A complete plan passed with either `stop` or `length`. At `length`, empty content
gave `before_answer` and incomplete JSON gave `partial_json`. The client sent 16,384 tokens as its cap
at both effort settings. The last two requests differed only in `max_tokens` (16,384 and 32,768).
This checks the client. The live comparison below measures responses, without a count of tokens generated.

**Example.** In Cedar, the first answer names the start target. The second replaces it with the build target
and mentions a nonexistent target. The report shows one checked command in each plan, one lost start and a
rejected item. Nothing in either plan runs.

**Live comparison, fixed before running.** Use one unit for each of the three projects that fell back
and one previously answered unit from each other project. Prepare each checkout once, skip module selection
and compare default effort at both caps on the same initial input, with a temporary profile for the second
arm. Allow the usual follow-up read in each arm. Keep network decisions in the private run file.

```sh
KIRI_COMPARE_OUTPUT=1 KIRI_CORPUS_LLM=1 KIRI_PLANNER=1 KIRI_SKILLS=both KIRI_READERS=1 \
  uv run --no-project --with 'modal[api-proxy-support]' python -m modal run benchmarks/module-runtime/modal_corpus.py \
  --only normcap:normcap,healthchecks:project,paperless-ngx:paperless-ui,alacritty:alacritty,lldap:lldap_set_password \
  --out runs/planning-output.json
```

Record date, revision, request times, extra reads and any loss of declared commands. Count only checked
build, test and start items with a declaration, by the planner's existing item IDs. A schema-valid empty
reply earns zero. A recovery requires a limit in the first arm, all requested replies in the second and
at least one such command. Try the larger cap in a full pilot only with recoveries on two independent
projects, no lost commands or answered units, and no timeout, unavailable service or rejected request.
A missing pair or an unexplained failure leaves the comparison open. Keep the product setting unchanged.
D19.3 still requires repeated runs with actual suite and launch observations.

#### Live results on 22 December 2026

**Example.** Cedar's first plan contains two checked commands and asks for more lines from the guide.
If the next reply never comes, the report still counts those two commands and marks the exchange incomplete.
If a retry succeeds, the report counts the reply once and records the timeout.

The [Modal run](https://modal.com/apps/alfio-caprino/main/ap-bm4Bx6B5gOQ0ygbhtDYul8) at `4adf96975`
used [five pinned units](../minimum-product/results/pilot-2026-12-22-output.jsonl) in the order below.
At 16,384 tokens every first request hit the limit before an answer. At 32,768 all five first requests
received answers. The last three columns refer to the larger allowance. Times include follow-ups and retries.

| Unit | Seconds at 16,384 | Seconds at 32,768 | Replies / requests | Checked commands | Outcome at 32,768 |
| --- | ---: | ---: | ---: | ---: | --- |
| NormCap · `normcap` | 145.81 | 228.33 | 2/2 | 2 | Both replies arrived |
| Healthchecks · `project` | 145.91 | 555.50 | 1/2 | 2 | The follow-up hit the limit before an answer |
| Paperless · `paperless-ui` | 145.85 | 401.27 | 2/2 | 3 | Both replies arrived. Some requested text and proposed items were dropped |
| Alacritty · `alacritty` | 144.27 | 407.93 | 2/2 | 3 | The follow-up timed out and succeeded on retry |
| LLDAP · `lldap_set_password` | 146.30 | 192.41 | 1/1 | 3 | No follow-up requested |
| Total | 728.14 | 1,785.44 | 8/9 | 13 | Three units finished without a retry or missing reply |

Reader time rose by 1,057.30 seconds. Input rose from 183,569 to 438,353 characters including the four
extra reads and the retry. Sum `sent_chars × attempts` per request and count each request's seconds once.
The entire comparison took 63 min 30 s including preparation. Each larger plan had some evidence missing
from its input. The 13 items passed the planner's checks and may overlap with the native plan.
No proposed command ran.

**Decision.** Keep 16,384 and hold the larger pilot. The timeout fails the rule above. The five zeroes
for `lost` have no control commands behind them. Even Alacritty and LLDAP, which had answered in the
[earlier run](../minimum-product/results/pilot-2026-12-22-planning.tsv), were silent at the smaller cap.
One pair per unit, always smaller first, cannot isolate variation between requests. The next check needs
a control that returns checked commands and both orders of the two caps before judging retention.

#### Reverse order and contribution of checked commands

**Example.** Cedar runs `pytest -q` by default. Its tools also found `make preview` without selecting
it. The reader repeats both and adds `make preview` in the API folder. The report shows a base command,
a known alternative and one new invocation. A second suggestion for the same preview with another port
counts as a repeat of that invocation.

Run the same five pairs once with `KIRI_COMPARE_OUTPUT=reverse` in the command above. The larger cap
goes first. Keep request order in the file. In either order `lost` counts the smaller cap's item IDs
absent at the larger cap. Apply the same timeout, loss and recovery rules. Require at least two real
projects with checked commands at the smaller cap to assess retention. Record the date of each run.

For each retained declaration, compare kind, normalized folder and complete argument list with the
preselected plan (`base`), then all native findings (`found`). Mark the first unmatched invocation
`new`. Later occurrences are `repeat`. An image or convention without arguments keeps its plan ID.
Report any exact matches by one-based position in the pinned `commands.json`. These positions help
look up an observation in Kiri. They grant no permission to run a command. The reader never gets the
reference answers in its prompt. The earlier comparison retained counts alone and cannot be reclassified.

The positive control checks whether both caps keep the same declared suite from a small synthetic project.
It does not count towards either threshold.

```sh
uv run --no-project --with 'modal[api-proxy-support]' python -m modal run tests/modal_live_llm.py \
  --args 'tests/live_pilot.py::test_output_control_keeps_the_same_declared_suite_at_both_caps -s -q'
```

On 22 December 2026 the [live control](https://modal.com/apps/alfio-caprino/main/ap-TJeCAWoU9QJ67yub4Sc00Z)
kept `pytest -q` as a base command at both caps with no gaps or retries. The larger cap needed one
reply (32.40 s), the smaller two (21.20 and 4.80 s). Both first inputs had 6,136 characters.
The [client check](https://modal.com/apps/alfio-caprino/main/ap-SwAnTdzKByTiYBZt9jKzuv) passed.
The [four suites below](https://modal.com/apps/alfio-caprino/main/ap-HuBQXxkyTz1H6vu6bOAiHc) passed
128 tests with 11 skips and 8 live tests excluded.

#### Reversing the order on 22–23 December 2026

**Example.** The reader names a test already selected for Cedar. It also names
a second way to open the cart. Only the second invocation adds a choice. A reviewer
still has to select it and verify the outcome in Kiri.

[Janura](https://modal.com/apps/alfio-caprino/main/ap-4EVYcS3XSCQWpwR69ko2kY)
ran the [same five units](../minimum-product/results/pilot-2026-12-22-output-reverse.jsonl)
at `e893c0cde`, from 23:03:34 to 00:02:02 Rome time. The first input lengths
match in both orders for every module. No request was retried.

| Project | Replies at 32,768 | Already selected | Known alternative | New | Replies at 16,384 | Declarations at 16,384 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| NormCap | 2/2 | 1 | 0 | 1 | 0/1 | 0 |
| Healthchecks | 0/1 | 0 | 0 | 0 | 0/1 | 0 |
| Paperless | 2/2 | 2 | 1 | 0 | 0/1 | 0 |
| Alacritty | 0/1 | 0 | 0 | 0 | 0/1 | 0 |
| LLDAP | 2/2 | 2 | 1 | 0 | 2/2 | 3 |
| Total | 6/8 | 5 | 2 | 1 | 2/6 | 3 |

The larger cap used 327,051 input characters and 1,435.77 s. The smaller used 216,200
and 766.45 s. Every unanswered request exhausted its output allowance. Two modules
recovered, NormCap and Paperless. LLDAP retained all three declarations. It was the
only module with declarations at 16,384. NormCap's new invocation matched reference 2.
The [Kiri check](../minimum-product/pilot.md#evening-control-on-22-december-2026)
opened the window. Three tests failed and no interaction was recorded. No new verified launch.

**Retention controls on 23 December 2026.** At `b71570206`, use the same two orders
with `--only koa:koa,requests:requests`. Require the smaller cap's declared commands
to survive in the larger plan. These two extra projects stay outside the pilot.

| Checkout and order | First input characters | Declarations at 16,384 | At 32,768 | Lost at 32,768 |
| --- | ---: | ---: | ---: | ---: |
| Koa, smaller first | 35,921 | 0 | 1 | 0 |
| Requests, smaller first | 38,715 | 1 | 1 | 0 |
| Koa, larger first | 35,921 | 1 | 0 | 1 |
| Requests, larger first | Unknown | Unknown | Unknown | Unknown |

The [first order](https://modal.com/apps/alfio-caprino/main/ap-3Vtdspn1ajO8yWEZxLJr9l)
has [two complete records](../minimum-product/results/pilot-2026-12-23-control-fwd.jsonl).
The [reverse run](https://modal.com/apps/alfio-caprino/main/ap-mV03EYQBdBA8XNhtKIOwaI)
has [one complete record](../minimum-product/results/pilot-2026-12-23-control-reverse.jsonl).
The client stopped during Requests. Its missing result stays outside the totals.
All retained controls were already selected by the tools. Koa exhausted the first
budget in each order, including 32,768. This shows a real loss in that pair.
It cannot separate order effects from variation across responses.

**Decision.** Keep 16,384. The lost Koa command, incomplete control and earlier timeout
each prevent the larger pilot under the original rule. The [regression
checks](../minimum-product/test_pilot_comparison.py) read the saved observations
without calling Janura.

#### Reproducing the client checks

[Regression checks on Modal](https://modal.com/apps/alfio-caprino/main/ap-n3dMYvCKhy14p0huk5gYxs)
on 22 December 2026 passed 126 tests. Ten required separate source samples or archived runs. The client
test ran separately with the pinned CLI. Eight live tests were excluded. Reproduce the offline checks with

```sh
uv run --no-project --with 'modal[api-proxy-support]' python -m modal run tests/modal_pytest.py \
  --args 'tests/test_llm_gateway.py tests/test_module_commands.py tests/test_planner_context.py tests/test_module_runtime_report.py -m "not live_llm" -q'
uv run --no-project --with 'modal[api-proxy-support]' python -m modal run tests/modal_live_llm.py \
  --args 'tests/test_llm_gateway.py::test_planning_output_budget_on_the_wire -q'
```

## D07.1 · Base pilot targets before execution

**Example.** Cedar adds a build above the cart server in its catalogue. Pilot label 7 still selects
the server even if it is now at position 8. If two declarations match or the arguments have changed,
the pilot stops before launching a VM.

The five [W1 revisions](../minimum-product/cases.tsv) and [module targets](pilot-targets.tsv)
were frozen at `b41d99013` before D07.3. The numbers below are permanent labels from that edition.
The table links every suite and launch to its declaration. It also names each graph module without its own
test or start label. There are 100 declared commands, one proposal and 29 unlabelled module/kind pairs.
The three build rows support separate explicit selections and earn no pilot credit.
Do not count alternate invocations, documentation recipes or CI wrappers as additional successful starts.

| Project and revision prefix | Required suite evidence | Required launch evidence |
| --- | --- | --- |
| NormCap `acaccb7604d5` | Root quick suite 10 or the including CI suite 5 | 2 or 4 opens a responsive Qt window in the virtual display |
| Healthchecks `6c05a7adf266` | Root Django suite 1 or 2 | 6–9, one Django server answers a local HTTP request |
| Paperless-ngx `c3fa454ffad4` | Backend 3 or 4, frontend 16 or 28 with all shards, browser suite 17 or 29 | Backend 40 and frontend 21 or equivalent each answer locally. Report consumer 41 and workers separately |
| Alacritty `791efff6d74c` | Workspace 1 or 2, terminal 4, Linux feature suites 5 and 6 | 7 or 33 opens a responsive terminal window. Darwin 3 is inapplicable on Linux |
| LLDAP `99c510a7a603` | Workspace 3 or equivalent with member results for 4–11, server checks 12–16 | Server 17 or 18 accepts its health check and local LDAP query. Migration and password tools are separate administrative commands |

One unit per named objective, with the original command, module, exit status, duration and evidence saved.
For a suite require exit zero and at least one test executed. For a service require an application response,
for a desktop launch a live window and a successful interaction. A process ID alone leaves the launch
`not_verified`. A successful launch is `ready`. An error or timeout is failed with its cause. A refusal or
unmet prerequisite is skipped with its cause. Both stay in the denominator. Only an explicit platform
mismatch or absence of that capability is inapplicable. Keep missing references separate. Attempt the
start even if tests fail and report the two outcomes independently. Record discovery of the remaining
declared commands separately, without running administrative operations to improve the score.

For one **authorized D07.3 run only**, from the repository root, use

```sh
uv run --with 'modal[api-proxy-support]' python benchmarks/module-runtime/pilot.py --groups base-1 --out runs/d07-base
```

[The launcher](pilot.py) enables verification and automatic network approvals within this pilot, with the
planner, skills and corrections off. [The runner](modal_corpus.py) limits the group to five project VMs,
four CPUs and 16,384 MiB each, 1,800 seconds per invocation and 1,860 seconds per VM. Leave
`KIRI_MEMORY_GB` unset for automatic sizing. Stop at these limits. Report suite and launch ratios separately,
plus the count of distinct causes and missing references. See [the D07.3 baseline](../minimum-product/pilot.md).

### Planning failures exposed by the base pilot

The [base run](https://modal.com/apps/alfio-caprino/main/ap-oxq4MoDbeg4h0lDpVXHVxp)
at `a6e1af6b8` stopped during planning for Alacritty. Rust test discovery
called Tree-sitter's shared query helper without the required language.
The Go cgo reader and CSS component re-export lookup used the same obsolete
call. Check all three before repeating the pilot. Preserve the failed
observation in the baseline.

The [three affected suites](https://modal.com/apps/alfio-caprino/main/ap-Ni9VbO0wCWNJ30qizcFcEj) reproduced the same exception in
25 tests and two setup paths, with 96 passes and two skips. The
[repeat](https://modal.com/apps/alfio-caprino/main/ap-RmgslQ3jSFiZa2TvyNwwW9) passed all 123 with the same two skips. Rust checks
attributes attached to functions through the shared Rust grammar. The Go
query uses Go import specs and the component query uses the selected
TypeScript or TSX grammar. The repeat establishes reader behavior. A working
Alacritty launch still requires a Kiri observation.

```sh
modal run tests/modal_pytest.py --args "tests/test_codebase_map_dynamic_rust.py tests/test_codebase_map_indexers_go.py tests/test_codebase_map_css_graph.py -q --tb=short -rs -k 'not real_kiri'"
```

### Resolving pilot labels after a catalogue review

Use `python -I -B benchmarks/module-runtime/pilot_targets.py --resolve` for the label and current
one-based position. Without the flag the script lists today's inventory, including new declarations.
Keep the frozen table when refreshing the inventory. The original columns were retained and the
arguments, surface, port and interface were taken from the same `b41d99013` reference files.

**Example.** Cedar's cart and admin views share a command, folder and source line.
The interface names distinguish them. A second identical cart row leaves two possible matches,
so Daodan reports the ambiguity even if one row still occupies the original position.

For each pinned case, match the module, root, kind, grade, declaration and full argument vector.
Preserve any recorded surface, port and interface. A later review may fill an unknown field.
Reject missing, ambiguous or reused matches. The pilot checks the selected cases before creating
VMs. Its automatic planner receives no selections from the table.

On 23 December 2026 the [old position check](https://modal.com/apps/alfio-caprino/main/ap-TQfkdYYjYUmPEBHaCGzS3f)
failed after [PR #199](https://github.com/acaprino/daodan/pull/199). At `3784ed87b` all 101 test
and start labels resolve uniquely. All 39 Paperless positions changed, including the backend
(40 to 50) and UI (21 to 25). The other 62 stayed in place. All three linked builds also resolve.
The [174 checks](https://modal.com/apps/alfio-caprino/main/ap-KevV3rEjzNiMzciwfhomNd) include
the [full mapping and negative cases](../minimum-product/test_pilot_comparison.py),
[preflight and explicit selections](../../tests/test_module_runtime_report.py).
The [next automatic run](../minimum-product/pilot.md#pilot-after-the-catalogue-review)
records what actually ran on the five projects.

### Checking an explicit suite selection

**Example.** The Cedar workspace suite passes. A second command tests the cart crate with a feature disabled.
A reviewer selects that exact command. Only the result from the cart folder can verify that choice.

Use [selected_command.py](selected_command.py) with `--pilot` to replay the frozen labels, including
`--build` and `--check`. The receipt records the mode. Without `--pilot` every number refers to the current
`examples/<case>/commands.json`. The checkout and labels must agree on case and commit. The benchmark gives
the proposed command to the ordinary observer and records its defaults and the outcome of an explicit choice.
With `--execute`, Kiri runs only a single match on folder, runner, declaration and arguments for each number.
An absent, ambiguous or automatically selected proposal stops there. Inspect the runner's totals as well as
the exit code. This check gives no credit for automatic discovery, a model answer or the launch of an app.

Use a separate private output folder per call. Each checkout gets one-time approvals for public hosts within
that analysis. Keep `receipt.json` private because it contains those decisions, diagnostics and log excerpts.

```sh
modal run tests/modal_engine_pytest.py \
  --command "python -B benchmarks/module-runtime/selected_command.py alacritty dynamic-callgrind-rust 4 5 6 --pilot --execute" \
  --fetch receipt.json
```

**Rule fixed before measuring.** Require two separate workspaces where Cargo identifies a member and the
observer loses its explicitly selected CI suite. Keep the default workspace run and the requirement for a new
choice when proposal arguments change. Leave membership to Cargo and feature resolution to `cargo test`.

**22 December 2026.** The observer at `e893c0cde` gave no selection for three member commands under
two Cargo workspaces. The root command was already selectable. The driver now accepts the registered
observer name `dynamic-callgrind-rust` in place of the first measurement's short name.

| Checkout and reference | Before | With member commands |
| --- | --- | --- |
| [Alacritty 4](https://modal.com/apps/alfio-caprino/main/ap-R9oFtKHVbkh3srWjSiJJ9m), root | 132 passed in 72 s | Control only |
| [Alacritty 5 and 6](https://modal.com/apps/alfio-caprino/main/ap-bFvyqNQatDljnljGs6jdk8), `alacritty` | Neither selectable | 82 passed in 22 s for each of Wayland and X11 |
| [Axum 15](https://modal.com/apps/alfio-caprino/main/ap-2woP4nBnXCpfBA0LQaEiXQ), `axum-macros` | No selection | [One explicit match](https://modal.com/apps/alfio-caprino/main/ap-rugqzsyvPTy0ZL9SKZ31nT) |

Alacritty still reports `tests_not_in_ci`. Its source is `.builds/linux.yml`. These separate choices
leave the [evening pilot](../minimum-product/pilot.md#evening-control-on-22-december-2026) unchanged.
For Axum, use `axum dynamic-callgrind-rust 15` without `--execute` for the selection alone.
The workspace defaults remain. The CI also supplies a member command that becomes eligible for
preselection under its own provenance. The benchmark proposal itself stays unchecked on both projects.

The [Axum execution](https://modal.com/apps/alfio-caprino/main/ap-nKND0uvaufi8eoS7DUd8bl) reached
`cargo test` in `/work/axum-macros`. The stream broke after 52 min 24 s. The VM stopped with
exit 137 and no suite result. The launch proves the working directory only. The
[observer regression run](https://modal.com/apps/alfio-caprino/main/ap-KtPWCzHdGSwwqWWxAJFakN)
passed 945 tests, with 52 skips and five Modal deprecation warnings.

**Example.** A reviewer picks Cedar's second CI variant. Both commands point to the same line.
The recorder must receive only the second argument list. Switching back must send only the first.

The pinned [Indicatif](../../examples/indicatif/commands.json) references 1–3 and
[Ratatui](../../examples/ratatui-lib/commands.json) references 3–6 show why a line can identify
several commands. The [isolated check](https://modal.com/apps/alfio-caprino/main/ap-4TMeYsisqfGh9czDunNteH)
with the member change first received both variants. Repeat
`tests/test_codebase_map_dynamic.py::test_selecting_a_matrix_variant_runs_only_those_arguments_at_the_shared_location`
to check the final observer handoff, including a change in selection.
The [Kiri selection run](https://modal.com/apps/alfio-caprino/main/ap-dVZnPaYtFoMDauYEMfrFHF)
passed this test and all 28 cases in `tests/test_findings_selection.py`. The variant handoff uses a
recording stub so that a mistaken selection cannot execute an extra command.

### Distinguishing setup errors from tests that ran

**Example.** Cedar's script exits with code 1 before it has loaded its settings. In another run
one test fails and the script returns the same code. The second log has a test summary and a recorded
process. The first run keeps the setup error.

**Rule fixed before changing the observer.** Require the same misleading result on two independent
projects. Compare the selected invocation, the recorder, the runner's totals and the first error.
Keep evidence from tests that ran, even if a later command failed. Require separate coverage for a
direct runner, a stopped script, all skips, an absent recorder and more than one test session.

On 22–23 December 2026 three scripts stopped before reaching the suite. All returned 1 and recorded
a Python process. The standalone observer changed from `tests_failed` to `tests_not_started` for all
three. It retained the exit code and diagnostic. The Node and Rust observers are outside this check.

| Checkout and suite | First error | Before | After |
| --- | --- | --- | --- |
| Bakerydemo 1 | uWSGI failed to build during restore. The import of dotenv failed | [Receipt](https://modal.com/apps/alfio-caprino/main/ap-Gq9MA78kmRddh1oG2Fb5k1) | [Restore failed](https://modal.com/apps/alfio-caprino/main/ap-xrDWrQWNMb3dB7tm8h0nyK) |
| Wger 1 | Django could not load `DB_ENGINE` | [Receipt](https://modal.com/apps/alfio-caprino/main/ap-dHz3McGmO28ntVXdWurkjS) | [Settings missing](https://modal.com/apps/alfio-caprino/main/ap-qhVi0770ZoDwMOteMgPYYM) |
| Linkding 8 | SQLite unavailable | [Receipt](https://modal.com/apps/alfio-caprino/main/ap-L3gXBwLgefJI4S4jh8dusw) | [Driver unavailable](https://modal.com/apps/alfio-caprino/main/ap-6oIK1XKmBteLAx9rdtIqur) |

Use the [selection command](#checking-an-explicit-suite-selection) with `<case> dynamic-record-python
<number> --execute`. In the [positive control](https://modal.com/apps/alfio-caprino/main/ap-jkQQm0L99C0F9wv9jB4imv)
`healthchecks dynamic-record-python 1 --execute` ended with 1,786 tests and `OK` in 37 s.
This was a separate selection. Automatic coverage stays unchanged. Linkding's Python 3.14 recorder
still reports `recorder_unverified`.

**Example.** Cedar's CI job sets two public values. The test selector offers neither.
A reviewer enters both for this one suite. The rerun checks what the settings change, keeping the
same working directory and command.

The [pinned public controls](suite_environments.json) come from the jobs at the listed revisions.
Add `--environment inspect` to compare the offered and preselected sources with them.
Use `--environment user` to supply those public values through the per-suite user selection.
Use `--environment ci` to require the exact CI source and values. A mismatch stops the check.
Only `--execute` runs the suite. Never put credentials or private inputs in the control file.

For `wger dynamic-record-python 1 --execute --environment user`, the selector offered 0/2 expected
values. Explicitly supplying both gave **2,512 tests, 36 skipped, OK** in the
[first check](https://modal.com/apps/alfio-caprino/main/ap-GbBqm0OneD8WKVfMvUyOEU)
and [repeat](https://modal.com/apps/alfio-caprino/main/ap-sHAEFmtsQpP0K4tXa6onkE). Runner times
were 192.938 and 185.454 s. The second run used the committed driver's interface.

The [initial regressions](https://modal.com/apps/alfio-caprino/main/ap-qBvYAZyDLXGpsZcUkel3hd) included
three failures. The [expanded check](https://modal.com/apps/alfio-caprino/main/ap-PIyAY7SGm0oAhh7YF3FizX)
passed 541 tests with 35 skips. Repeat the focused cases with
`modal run tests/modal_pytest.py --args "tests/test_findings_outcomes.py tests/test_module_runtime_report.py -q"`.

### Choosing an unbound job's settings

**Example.** Cedar runs a script in its cart folder. CI sets the test configuration,
but the job never names a test runner. A reviewer can choose that setting for one
suite in the cart without copying its value or selecting the rest of the job.

**Rule fixed before measuring.** Require missing literal settings in two independent
projects. Compare the same job, folder and declared command before and after the
change. Require zero new defaults, even with the CI profile selected. Count an exact
source only when the chosen values reach the suite's private environment. Measure
dependency installation and test completion separately.

**23 December 2026.** Repeat the [pinned selections](suite_environments.json) with
`<case> dynamic-record-python 1 --execute --environment ci` in the
[selection command](#checking-an-explicit-suite-selection). In the initial check
use `--environment inspect` to see which sources are available without applying them.

| Checkout | Job settings offered before | Offered now | New defaults | Selected result |
| --- | ---: | ---: | ---: | --- |
| Wger | [0/2](https://modal.com/apps/alfio-caprino/main/ap-sHAEFmtsQpP0K4tXa6onkE) | [2/2](https://modal.com/apps/alfio-caprino/main/ap-tDlnYxz70wJ2y1eJcZkzhg) | 0 | 2,512 tests in 133.670 s, 36 skipped, OK |
| Bakerydemo | [0/1](https://modal.com/apps/alfio-caprino/main/ap-m8NbcGO3OTv7p1zDFHNSeC) | [1/1](https://modal.com/apps/alfio-caprino/main/ap-Lv7P1pb36XvM2IklY11ZPb) | 0 | Restore still failed before the suite |

Wger reached the same test and skip totals as the manual control. The selector
shows each name and job. The value stays hidden and starts receive none of these
options. See the [decision](../../docs/adr/2026-12-23-offer-unbound-ci-job-settings-only-for-explicit-test-selections.md).
The [initial run](https://modal.com/apps/alfio-caprino/main/ap-6wW6JEyhPGQynVCHLtOFqP) had two failures.
The [expanded run](https://modal.com/apps/alfio-caprino/main/ap-QY7PLP9lMyUMujNZXOp3cR) passed
645 tests with 43 skips and five warnings. Recheck the selection rules with
`modal run tests/modal_pytest.py --args "tests/test_findings_selection.py tests/test_module_runtime_report.py -q"`.

### Checking one start on its own

**Example.** Cedar has an application start and a separate test that expects a running service.
Launching the service in another VM proves it can respond there. The test still needs its own
proof that the service was available while it ran.

In the [selection command](#checking-an-explicit-suite-selection), use `<case> app <number> --execute`.
Require a single match for the folder, source, argument list, surface and port without adding the
other tests or builds. Use `--explore` to request interaction with a desktop window. For a service
that needs test credentials, `--fresh NAME` generates a temporary value in the disposable VM.
Repeat the flag per variable. This mode exports only the selection, timing and outcome fields.
The [regression check](https://modal.com/apps/alfio-caprino/main/ap-mz9Bw4soJxXkdTVoJLYoqu)
includes cleanup after interruption and suppression of the temporary value from diagnostics.

**23 December 2026.** Replay these arguments with `selected_command.py` inside the engine VM.

| Arguments | Outcome |
| --- | --- |
| [`lldap app 18 --pilot --execute`](https://modal.com/apps/alfio-caprino/main/ap-74tkU5KXAQuMv4kkYaTz1Q) | `cargo run -- run` reached the server. Its configuration needed the JWT secret |
| [Same start with temporary inputs](https://modal.com/apps/alfio-caprino/main/ap-AWqkY5sZqrOrred3MUFUsE) | HTTP 200 on port 17170 after 63 s. The full check took 160 s |
| [`paperless-ngx app 40 --pilot --execute`](https://modal.com/apps/alfio-caprino/main/ap-DmssQQQXu5z0uGfjXzUq0i) | The Python environment lacked the `granian` executable. No backend response |
| [`alacritty app 33 --pilot --execute --explore`](https://modal.com/apps/alfio-caprino/main/ap-VoZGlZI3e8XzFM2K2TOC3F) | The window opened in 33 s. The visit reported `window_not_explored` |

For LLDAP use `--fresh LLDAP_JWT_SECRET --fresh LLDAP_KEY_SEED --fresh LLDAP_LDAP_USER_PASS`
with the [documented start](https://github.com/lldap/lldap/blob/99c510a7a603df1cdaca00a9ffff95ec73b296eb/docs/install.md#L389).
The client stopped during the run. The completed receipt came from the same VM before shutdown.
The HTTP check establishes neither a working frontend nor a successful LDAP query. Service gaps
remain. The [test fixture](https://github.com/lldap/lldap/blob/99c510a7a603df1cdaca00a9ffff95ec73b296eb/server/tests/common/fixture.rs#L46-L64)
starts its own binary and runs its own checks. That distinction led to the recording controls below.

Paperless declares Granian in the [webserver extra](https://github.com/paperless-ngx/paperless-ngx/blob/c3fa454ffad47388277823f90ea48e1abd17b7a0/pyproject.toml#L94-L96).
The UI's Playwright server separately invokes `uv` through `npm run e2e:backend`.
Installing every optional dependency in every Python project would change unrelated environments.
All four checks are explicit selections outside the paired pilot.

### One approved test before one start

**Example.** Cedar's CI and a reviewer name a test in the same file. A person chooses
the reviewer's version on the command line. The flag tells Daodan who selected the test.
The source, folder, runner, file and arguments identify what it may run.

**23 December 2026.** The pilot's explicit choices carry `by: flag`. Deriving the source
from that field misclassified a CI or assistant selection as a project declaration.
The [CTk](https://modal.com/apps/alfio-caprino/main/ap-MGi8zvxrWB0tSbamSZX2p2) and
[NormCap](https://modal.com/apps/alfio-caprino/main/ap-7IchsJorBL9fGiIxqF6U8v) controls
both stopped before execution because the selected test was missing. The pre-start check
now uses the choice's explicit source. The [approval rule](../../docs/adr/2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
still requires the exact proposed command. Choices from a different source cannot substitute
for it. A proposal alone grants no permission.

Use [selected_command.py](selected_command.py) with one numbered start and `--check` followed
by one declared test number. The two references must share a revision and folder. The guard
rejects extra checks, a changed declaration or arguments, an unselected build and temporary inputs.
For a standalone Python observer, match its interpreter arguments through
[`invocation`](../../daodan/core/dynamic/python.py). Keep the original command for the start.

| Selection | Standalone observer | Test in the start environment |
| --- | --- | --- |
| `ctk-theme-builder app 14 --check 13 --execute` | [No match](https://modal.com/apps/alfio-caprino/main/ap-7lFl90xIToPodB3WqIttPQ) for plain pytest before matching its interpreter arguments. [Three collection errors](https://modal.com/apps/alfio-caprino/main/ap-jn6PhbwFrI73OtmueKMxtD) without Tk afterwards | [24 passed](https://modal.com/apps/alfio-caprino/main/ap-DoI8nSW0dU2s2aG25j1SR0). The window opened in 2 s. |
| `normcap app 2 --check 10 --execute` | [Exit 4](https://modal.com/apps/alfio-caprino/main/ap-wv5HBngDvs9CzB0YwDK6YB) before collection with `libGL.so.1` missing | [340 passed, 1 failed](https://modal.com/apps/alfio-caprino/main/ap-KHp1pwJNUnUZYrIcsxwmd6), 11 skipped and 62 deselected. The missing-binary test found Tesseract. The window opened in 2 s and stayed `not_verified`. |

**Repeat with `--explore`.** Require passing tests, a ready window and a successful press
with recorded calls in one visit. [CTk](https://modal.com/apps/alfio-caprino/main/ap-JdhFTG1WwbbwsWXE8huvsl)
met all three. The same 24 tests passed. Both presses had calls and a second window stopped
the remaining 48. [NormCap](https://modal.com/apps/alfio-caprino/main/ap-gnpH1BX5QKlYwRUYoWT1Sc)
recorded its one eligible press. The same test failed, leaving the module unverified.

These checks use the existing desktop preparation. The standalone observer retains its own
environment and call recording. A passing pre-start test alone gives no trace evidence.
The [selection tests](https://modal.com/apps/alfio-caprino/main/ap-mWGLLPE4ZxUN6C0w63y7L3)
passed 323 cases and skipped 26. [All 16 Kiri cases](https://modal.com/apps/alfio-caprino/main/ap-umCpnirnFdwM73TEXFXiKE)
passed separately. The remaining ten need saved data or source files. After merging #194,
the [combined selection and outcome checks](https://modal.com/apps/alfio-caprino/main/ap-2MIPxKEvi3mfjDhWn1IKm5)
passed 341 cases with the 16 Kiri cases excluded. Keep these visits
separate from the fixed D19.3 trials at `703b03b39`, before the source fix and the
[change to correction rounds](https://github.com/acaprino/daodan/pull/194).
Require an actual check receipt before counting a planned proposal as executed.

### What recording changes in Cargo tests

**Example.** Cedar's test invokes a command and checks its output. Cargo starts the test
under the recorder. If the test also tries to start a recorder from the environment, the
extra process can fail before Cedar's command prints anything.

**Rule fixed before measuring.** Compare the same command in Kiri with and without the
recorder. Require interference on two projects before changing execution. Keep the
selected command, test totals, failures and child call evidence. An alternative that
stops following whole processes and loses recorded locations fails the coverage check.
Never substitute an unrecorded pass for a recorded run.

Use the [selection command](#checking-an-explicit-suite-selection) with
`<case> dynamic-callgrind-rust <number> --execute`. Compare the ordinary execution,
`--cargo-control plain` (Cargo gets no recording runner) and `--cargo-control parent`
(Callgrind leaves child executables alone). The earlier plain control used the flag
`--without-callgrind`. All arms keep the same preparation and recorder self-test.
Locations below count distinct source file, line and column triples before the graph join.

**Example.** Cedar's test starts a server and imposes a five-second response deadline.
Tracing the server may change how long it takes to reply. Skipping the server's trace
also removes evidence for calls that the client never makes itself.

LLDAP's [workspace reference 3](https://modal.com/apps/alfio-caprino/main/ap-jtgsXahw28RhlH49Ofqmu4)
stopped at two GraphQL timeouts after ten passes. The
[plain control](https://modal.com/apps/alfio-caprino/main/ap-5P3QoWVvFA4uOinbudoCeI)
passed 175 tests. For server reference 4 the same comparison gave
[10 passed, 2 failed](https://modal.com/apps/alfio-caprino/main/ap-EEtKbHwyfs0uCPgcsphWnC)
and [15 passed](https://modal.com/apps/alfio-caprino/main/ap-Re7mvPSupcQUsNlAPIuXNi).
In the [full trace](https://modal.com/apps/alfio-caprino/main/ap-z83gM1fIErNVoUrTqoRVqx)
the observer placed 724 locations. The
[parent-only control](https://modal.com/apps/alfio-caprino/main/ap-ijSE51xHeuS9FJy9XEnBpR)
passed all 15 tests and placed 542 locations. Only 335 were common. Losing 389
locations, including 81 in `server/src/jwt_sql_tables.rs`, rules out this change.

On Bottom 6 the [full](https://modal.com/apps/alfio-caprino/main/ap-VyEyNJvEFPcSUn0doX7oQr)
and [parent-only](https://modal.com/apps/alfio-caprino/main/ap-QwVRM5sGjU4ZyYe2AIdQZj)
arms each gave 2 passes, 66 failures and the same 304 locations. The helper used
the entire runner string as an executable path and returned 127. Independently,
[assert_cmd](https://github.com/assert-rs/assert_cmd/blob/bc7285432afc6d441e23addb3ae15c83fd6d7cda/tests/cargo.rs#L15-L18)
parsed the runner and tried to start Valgrind again with an empty environment.
That child could not load Callgrind.

**Decision.** Remove only Daodan's Cargo runner variable as the test starts.
Keep recording children. The [initial Bottom control](https://modal.com/apps/alfio-caprino/main/ap-AR8IwheKzvofgOnu1HaELk)
retained 293 locations and gained 862. The 11 absent locations in the helper include
the path that tried to run the recorder again. In
[assert_cmd](https://modal.com/apps/alfio-caprino/main/ap-lBb0ix6bStpmoRBmZ2UVIo),
79 locations were common, 27 were absent in runner selection and failure reporting,
and 10 appeared on the normal path. The regression check also requires calls in
both the suite and its child executable. See the [decision](../../docs/adr/2026-12-26-run-a-test-that-timed-out-under-callgrind-once-at-normal-speed.md).
Since 26 December 2026 the same decision also runs a test that timed out under Callgrind once more at normal speed. The
[times by phase](../recording-time/README.md) are measured apart.

**Final controls, 23 December 2026.** The cells give passed / failed. Both
recorded arms follow children. The plain arm is a separate diagnostic.

| Selection | Original | Plain | Scoped runner |
| --- | ---: | ---: | ---: |
| Bottom 6 | [2 / 66](https://modal.com/apps/alfio-caprino/main/ap-UTXzf1Utbhj3MKWlgzQ9MZ) | [68 / 0](https://modal.com/apps/alfio-caprino/main/ap-xHJjjUNbdvkfUSWPJhokLR) | [68 / 0](https://modal.com/apps/alfio-caprino/main/ap-D7gMasrxllX0v0QEC5EX7k) |
| assert_cmd, cargo target | [5 / 1](https://modal.com/apps/alfio-caprino/main/ap-zdq8XRMeLYqIyfGg4GQWsK) | — | [6 / 0](https://modal.com/apps/alfio-caprino/main/ap-PdzoCKM6w5X5wvZczRsTY3) |
| Indicatif 2 | [90 / 0](https://modal.com/apps/alfio-caprino/main/ap-DIYwFCvM6xpIFgksNhpQ5Z) | [90 / 0](https://modal.com/apps/alfio-caprino/main/ap-YIJyeDObJvA6W11N5DZO5m) | [90 / 0](https://modal.com/apps/alfio-caprino/main/ap-XtpOCskZ2EH9HjBHzDptbm) |
| Bandwhich 2 | [14 / 0](https://modal.com/apps/alfio-caprino/main/ap-U65dCLgCbNx3bzTJpDSrHI) | — | [14 / 0](https://modal.com/apps/alfio-caprino/main/ap-uxFT2d9Dz7Glj04W7bn15w) |
| LLDAP 4 | 10 / 2 | 15 / 0 | [10 / 2](https://modal.com/apps/alfio-caprino/main/ap-D5EGRNjmLdrMdKV2lMFgNu) |

In the final runs Bottom reached 2,347 locations, retaining 293 of the original 304.
All 11 differences on the original side are in the runner helper. LLDAP kept the same
724 locations and the two timeouts. Location counts vary across runs and cannot
prove graph edges by themselves. The [regression suite](https://modal.com/apps/alfio-caprino/main/ap-pScprF5D81FS6VeHLB5T87)
passed 431 tests with 30 skips. To verify child recording on the pinned assert_cmd suite, run

```sh
modal run tests/modal_engine_pytest.py --smoke CARGO_RUNNER \
  --args "tests/test_codebase_map_dynamic_rust.py::test_the_cargo_runner_stays_out_of_a_real_suites_child_commands -q"
```

### Leaving time to collect a partial run

**Example.** A test in Cedar's order system stalls after visiting the cart. If the VM stops
first, the recorder loses its chance to report the cart call. A shorter test can leave a
trace and an explicit timeout. The complete suite still has no passing result.

**Supplementary protocol, 23 December 2026.** The standalone driver has 3,300 seconds.
The call panel driver has 3,480. Rust, Python and JavaScript each allow 3,600 for one suite,
before accounting for setup, other suites or collecting the results. Use `--test-seconds 900`
only for a separate control. The flag shortens each observer's own timer during execution
and receipt collection. It cannot extend the VM limit or guarantee that the driver finishes.
The default trials and product settings stay unchanged.

For [one selected test](#checking-an-explicit-suite-selection) add the flag to these arguments.

- `alacritty dynamic-callgrind-rust 5 --execute` must retain the 82 passing tests.
- `axum dynamic-callgrind-rust 15 --execute` and `pywebview-lib dynamic-record-python 7 --execute`
  must report their own runner outcomes to count as saved receipts.

Use the original call sites and a new output directory for the second control.

```sh
modal run benchmarks/minimum-product/modal_gate.py --observed --only atuin,geolibre,chi \
  --test-seconds 900 --out runs/short-tests
```

Require both recorded destinations on chi. Keep the control only if at least two previously
lost results return with the suite state. Record incomplete coverage separately. Only a
matching trace from that run can support an observed call. Never replace a full-run result.

The [observer and benchmark tests](https://modal.com/apps/alfio-caprino/main/ap-thM5CHaof3kuVTWE3z9iYM)
passed 318 cases with 14 skips. The [Alacritty control](https://modal.com/apps/alfio-caprino/main/ap-eFuj7SAhG7H5mnN9304I8C)
passed all 82 tests in 16 seconds and recorded 1,272 locations. An earlier upload stopped
before a VM started because the documentation changed during packaging.


### A selected build, test and start in one visit

**Example.** Cedar declares a quick build and a release build on the same line of a job.
The reviewer picks the release build, one suite and one start. If the plan includes
the quick build instead, the benchmark stops before execution.

**23 December 2026.** Use `selected_command.py` with a numbered start, `--build` and
`--check`. Each number refers to a declaration in the same pinned checkout and folder.
The benchmark passes those selections to the existing app planner and checks each
declaration and argument list before calling Kiri. Omit a flag to prohibit that step.
The [selection tests](https://modal.com/apps/alfio-caprino/main/ap-Kqy6l8HV6uVQaLrl1y3K5H)
passed 305 cases with 16 skips. They cover a changed command, a second build at the same
source, a different folder and a request to combine the run with temporary inputs.

Count a complete visit only if the build passes, real tests pass and a ready app answers
HTTP or accepts a press with recorded calls. Keep this separate from the fixed pilot.

| Project and arguments after `selected_command.py` | Build and tests | Start |
| --- | --- | --- |
| [`healthchecks app 7 --pilot --build 17 --check 1 --execute`](https://modal.com/apps/alfio-caprino/main/ap-7wVYd4SXLHt9kVPVt9OR5G) | Static files collected. Django ran 1,786 tests and reported OK. | Ready in 2 s. HTTP 400 proves a response. The page still returned an error. |
| [`normcap app 2 --pilot --build 8 --check 10 --execute --explore`](https://modal.com/apps/alfio-caprino/main/ap-Id3OseaCUXSx1G6xnHWjZp) | `uv build` passed. Quick suite had 339 passes, 2 failures, 11 skips and 62 deselections. | Window in 3 s. One press with calls. Unverified. |
| [`paperless-ngx app 22 --pilot --build 18 --check 28 --execute`](https://modal.com/apps/alfio-caprino/main/ap-sCefb1n1BtblF9q6FwfbxM) | Production build via pnpm passed. Direct `ng test` exited 127 because the shell could not find `ng`. No tests ran. | HTTP 200 in 9 s. Unverified. |

All three builds ran. One visit met all three conditions. NormCap again failed the
missing-binary test. This time the Windows warning check also found an empty log.
The two visits do not isolate the cause of the difference.



### The CI shell in the module environment

**Example.** Cedar's shop uses one version of Node and its warehouse uses another.
Their CI jobs write the versions to a file before the tests. Each suite must find
the same pair of Node and pnpm versions when it reads that file.

**23 December 2026.** QBit and Mealie used `9f28661cc` with the selected build benchmark. ConvertX used `9449a8956`.
The product code was identical. Both QBit and ConvertX had Bun in the test
process but their CI preparation shells reported `bun: command not found`.
Require two projects showing this difference, no remaining missing command on the
same steps and no lost passing suite. Keep Mealie as a pnpm control. Use
[`selected_command.py`](selected_command.py) with the arguments below.

| Selection | Before | After | Tests in each visit | Response |
| --- | --- | --- | ---: | --- |
| `qbitwebui app 17 --check 4 --execute` | [3 failed CI steps](https://modal.com/apps/alfio-caprino/main/ap-F5edgGNQ75129dB28tBV20) | [0](https://modal.com/apps/alfio-caprino/main/ap-DBN9wfst7r39B4FHRpvoXA) | 360 passed on Bun 1.3.2 | 404 |
| `convertx app 24 --check 1 --execute` | [1 failed CI step](https://modal.com/apps/alfio-caprino/main/ap-Mz7vegP5OdlPYJGAn9Jkup) | [0](https://modal.com/apps/alfio-caprino/main/ap-y3hwb8e43YB8Xp4QDgk8K1) | 561 passed on Bun 1.4.5 | 302 |
| `mealie app 52 --check 10 --execute` | [0 failed CI steps](https://modal.com/apps/alfio-caprino/main/ap-CDGrPUUPoQBDaoZ2bwS9G8) | [0](https://modal.com/apps/alfio-caprino/main/ap-Ni9m9Xt2matl1SU3aaQ7Qj) | 775 passed on pnpm 12.20.0 | 200 |

The app runner uses [the folder's existing tool setup](../../daodan/core/preparation/node.py)
in each selected CI shell. An explicit step setting for PATH or Corepack, a conflicting
toolchain or a folder with no matching environment leaves the step unchanged. Package
installation records keep their separate handling. The [two-folder check](../../tests/test_codebase_map_dynamic_app.py)
[failed](https://modal.com/apps/alfio-caprino/main/ap-0FRgsovhxWJbjcH4qfK2dt) and then
[passed in Kiri](https://modal.com/apps/alfio-caprino/main/ap-Wo3xNXd7SVducamQk8oRqf)
on Node 20.19.0 with pnpm 8.15.9 and Node 22.14.0 with pnpm 9.15.9.

Both Bun cases still report skipped lifecycle scripts. Mealie retains two reports of
a skipped CI step and a separate restore failure under `tests/e2e`. An HTTP response
alone cannot verify that the page works. [BetterDiscord Installer](https://modal.com/apps/alfio-caprino/main/ap-xx5tdo8He03Ypprq3MB9Rg)
with `app 29 --check 4 --execute` stopped before execution because the pre-map
had no version for the requested Bun start.

**Example.** Cedar declares `vitest run` inside its test script. Selecting the script
lets the package manager set up its local tools. Selecting the two words directly asks
the shell to find Vitest on its own.

The [direct selection on QBit](https://modal.com/apps/alfio-caprino/main/ap-04rPyxeh07gNxwLPabeg99)
(`--check 5`) and [the one on Mealie](https://modal.com/apps/alfio-caprino/main/ap-hNHBVpqLNePZteR0aruu2t)
(`--check 45`) both exited 127 before Vitest started. The table uses separate selections
of the CI invocations `bun run test` and `pnpm test:ci`. Both worked even before the fix.
The change preserves what the person selected and adds no directory from the project
to the shell's search path.



The [first regression run](https://modal.com/apps/alfio-caprino/main/ap-WaHjh7HWfStzUWNEEfL2g9)
caught a direct dependency on the Node specialist in the app runner. Step 7 now uses the
existing runtime interface. [472 tests passed](https://modal.com/apps/alfio-caprino/main/ap-sGbdN0GfB00mAAU3xhZxlA)
and 28 Kiri cases were skipped. The two-folder test above ran separately with Kiri.



**Example.** Cedar runs a command that briefly starts a preview server and then exits
successfully. A plain command can complete. A web service must keep answering. A single
response before exit leaves that requirement unmet.

The [additional Kiri checks](https://modal.com/apps/alfio-caprino/main/ap-kEb8CbtePOZ5IVseAzhFHa)
passed 36 cases and exposed a missing web requirement in the catalog test. Its limited
source list omits UI discovery. On Solid Hacker News, the [control](https://modal.com/apps/alfio-caprino/main/ap-qChnPRqjtL0WwtENym1CSH)
saw an HTTP 200 before Rollup stopped. A second visit saw only exit zero and correctly
reported a completed command. The test now supplies a web target for both catalog cases
under the [existing readiness rule](../../docs/adr/2026-12-22-separate-process-outcomes-from-observation-coverage.md).
[Solid](https://modal.com/apps/alfio-caprino/main/ap-Cdcwqdwxy1754mf6v86sR2) retained the
Rollup error and no verified launch even without a response. [Spring Petclinic](https://modal.com/apps/alfio-caprino/main/ap-dc3olF24eFmnOAXbY0SG6h)
was ready in 7 seconds with HTTP 200. This fixture supplies a test target and measures no UI discovery.



### Outcomes with the shorter timer

**Example.** Cedar records thousands of calls while testing the catalog. The two
calls in the checkout reference are absent. The report says the checkout calls remain
unobserved. It also keeps the test that exceeded its limit.

**23 December 2026.** Keep the 900-second option for diagnostics. Both previously lost
suite outcomes returned. Both are timeouts. The ordinary limits stay in force.

| Separate selections | Original driver | With 900 seconds per suite |
| --- | --- | --- |
| Axum 15 | [Stopped at 3,300 s](https://modal.com/apps/alfio-caprino/main/ap-VyUNavFeatBqRvoptFvg3N) | [Exit 124 after 900 s](https://modal.com/apps/alfio-caprino/main/ap-ScGXWZGZmwaq3lTqP7GuxW). No location. Recorder gap. Driver finished in 1,103.3 s. |
| pywebview 7 | [Stopped at 3,300 s](https://modal.com/apps/alfio-caprino/main/ap-yo1LJBy2bMM2ielHK94n2z) | [Exit 124 after 901 s](https://modal.com/apps/alfio-caprino/main/ap-P4JLyhkeXWzMzPfKCIc1lb). The log showed 230 passing, 150 failing and 17 skipped tests. Driver finished in 958.7 s. |

The [Axum control without recording](https://modal.com/apps/alfio-caprino/main/ap-P5EFqDyaFSfiOFKoGNOCH8)
passed 28 tests in 64 s. A control without a recorder supplies no observed calls.
The [three-project run](https://modal.com/apps/alfio-caprino/main/ap-VfCwCezjikbcDGzUEEG3Le)
at `31ecd353f` retained the original pins. The client stopped while the VMs were active.
The [partial records](../minimum-product/results/observed-calls-2026-12-23-900s.jsonl)
use the final saved files from each VM and the same readers and site matcher.
Driver seconds exclude VM setup. Missing details of the original reports remain unknown.

| Case | Driver seconds | Final runner exits | Recorded sites | Reference calls confirmed |
| --- | ---: | --- | ---: | ---: |
| chi | 93.4 | 0 | 1,347 | 2/2 |
| Atuin | 1,154.5 | 124 | 0 | 0/2 |
| GeoLibre | 3,278.4 | 1, 124, 0 | 7,937 | 0/2 |

GeoLibre's single driver recorded two execution phases, 1,345.0 and 1,352.1 seconds.
The first log had the same three exits. Only the last output directory provided call
evidence. Keep the original [full panel](../minimum-product/pilot.md#recorded-calls-on-23-december-2026)
unchanged. Neither of the two cases missing there recovered a reference call.



[208 panel and observer checks passed](https://modal.com/apps/alfio-caprino/main/ap-iPKHR053s0tTredYqm1D7D).
Two Rust checks required Cargo and Valgrind outside that test image.



### Recovering a live benchmark

**Example.** The computer collecting Cedar's test report restarts while Kiri is still
working. A second client can check the same process. Starting a new analysis would give
a different observation and pay for another machine.

**23 December 2026.** In the [paired pilot](../minimum-product/pilot.md#receipts-and-cost)
and [call observations](#outcomes-with-the-shorter-timer), the client disappeared
before some reports were collected. Keep the terminal log private. The local Modal
launchers now print `KIRI_EXEC` with the sandbox and process IDs at the start of a run.
The discovery and corpus drivers also include the project's commit. The corpus adds
the phase and prints `KIRI_CALL` with the sandbox and call IDs for the planner and its
corrections. The engine test launcher prints the process IDs for commands with
`--fetch`. The public receipts omit these IDs.

Use the IDs from the local launcher for the intended run and the authenticated Modal SDK.
Verify the project and phase first. Treat project output as untrusted. Read remaining
results only while the VM is live. Version 1.7.1 of the SDK permits process recovery
for up to 600 seconds after exit, ending sooner if the VM stops. The normal cleanup
still applies. There is no new retry or longer VM lifetime.

```python
import modal

sandbox = modal.Sandbox.from_id(sandbox_id)
process = sandbox.processes.get(process_id)
exit_code = process.poll()  # None while running
```

If the original client is gone, use the recovered process's streams or the sandbox
filesystem to retrieve the original result. A planner request has its own handle,
`modal.FunctionCall.from_id(call_id)`. Keep raw results and model output private.
An expired handle leaves a gap. Keep the paid slot reserved and never fill it by
silently submitting another job.

A second client retrieved the same live process ID during [module discovery](https://modal.com/apps/alfio-caprino/main/ap-OUBaoZK02LqBMnwG51XySO)
and a [selected build, check and start](https://modal.com/apps/alfio-caprino/main/ap-t7Y5jMshUoJpSu7hJDDZwC).
On the finished GeoLibre VM, a separate constant-output check recovered the exact
line and exit zero after the process had ended.

Discovery on full-stack-fastapi returned 11 modules, seven links and five module
gaps in 159 VM seconds. The QBit visit (`qbitwebui app 17 --build 8 --check 4 --execute`)
finished in 193.7 seconds. Its build and all 360 tests in 24 files passed, with lifecycle
scripts skipped. The selected server answered HTTP 404. The [observation rule](../../docs/adr/2026-12-22-separate-process-outcomes-from-observation-coverage.md)
keeps that answer separate from the health of the page. Both results came from the
original processes.

### Checking the correction loop after the pilot

**Example.** A server prints usage without its subcommand. A revision supplies the
subcommand and now the server asks for a missing setting. The failure has changed.
Readiness is still unproven.

**Protocol fixed on 23 December 2026.** Check the [change to correction rounds](https://github.com/acaprino/daodan/pull/194)
on the two pilot projects with a previously observed change of failure, LLDAP and
Alacritty. One diagnostic on the first revision containing this protocol, with two VMs,
one reader, three correction requests at most, both skills and 16,384 tokens.
Require a recorded execution with a changed outcome or a distinct observed failure
to count progress. Check that the working launch and suite observations from the
[three pairs](../minimum-product/pilot.md#median-results-and-losses) remain. Report an
unanswered request, fallback or unchanged plan separately. These two cases cannot
change the paired pilot, establish a gain for the full sample or promote a model.

```sh
KIRI_PILOT_REPEAT=1 KIRI_CORPUS_ENDPOINT=janura-bench KIRI_CORPUS_LLM=1 KIRI_PLANNER=1 \
KIRI_SKILLS=both KIRI_CORRECT=3 KIRI_READERS=1 KIRI_VERIFY=1 KIRI_EXPLORE=0 KIRI_AUTO_APPROVE=1 \
  modal run benchmarks/module-runtime/modal_corpus.py --only alacritty,lldap --parallel 2 \
  --out runs/correction-check/kiri-corpus-0.json
```


### Checking calls in a selected suite

**Example.** The tests for the whole Cedar shop stop while building the warehouse.
The cart tests may still run on their own. Only a recording from that command can
show which price calculator they called.

**Protocol fixed on 23 December 2026.** Keep the [full panel](../minimum-product/pilot.md#recorded-calls-on-23-december-2026)
and its shorter control unchanged. On the same pins, select a single declared suite
by number. The explicit selection must reach exactly one planned command. Compare its
returned folder, runner and available arguments or declaration before joining the
events to the two original labels. Retain the exit status, including a timeout.
A target needs the recorded call at its exact byte column and a project declaration.
Use [the same join](../minimum-product/observed_calls.py) as the full panel.

Use chi's root package (3) as a positive control. Require both previously observed
targets before interpreting any additional destinations. Check the two Atuin crates
containing the labelled calls (50 and 48), GeoLibre's Node tests (30) and NormCap's
quick suite (10) separately. The last two are root commands. Do not substitute the
default if the observer cannot offer the selection. Report missing evidence and
new targets separately for each run. A command that stops before any test starts
earns no observation. No change to the product or the W3 totals follows from this check.

```sh
modal run tests/modal_engine_pytest.py \
  --command 'python -B benchmarks/module-runtime/selected_command.py chi dynamic-record-go 3 --execute --test-seconds 900 --calls benchmarks/minimum-product' \
  --fetch receipt.json
```

Use a private directory for each receipt. Keep paths and arguments out of the
published test logs. The other project, observer and number combinations are
`atuin dynamic-callgrind-rust 50`, `atuin dynamic-callgrind-rust 48`,
`geolibre dynamic-record-javascript 30` and `normcap dynamic-record-python 10`.

The [selection and graph panel](https://modal.com/apps/alfio-caprino/main/ap-y6oZern6wSYshWzt193QWw)
passed 194 tests. Twelve required a recorder. [All twelve and the selection control](https://modal.com/apps/alfio-caprino/main/ap-VFlOETLXjKfh4kGlhgRhtH)
passed in Kiri once the VM included the module discovery fixture dependency.

### Choosing an optional Python dependency for one launch

**Example.** Cedar's support tool can read orders with SQLite. Its PostgreSQL driver is
optional. Selecting the driver for this start still leaves the next visit and the tests
of other folders unchanged.

**Protocol fixed on 23 December 2026.** Test a single extra in the existing
[prepared Python environment](../../docs/adr/2026-12-23-share-the-prepared-python-environment-within-each-module.md).
The pinned Paperless backend declares [webserver](https://github.com/paperless-ngx/paperless-ngx/blob/c3fa454ffad47388277823f90ea48e1abd17b7a0/pyproject.toml#L94-L96).
Its [image build](https://github.com/paperless-ngx/paperless-ngx/blob/c3fa454ffad47388277823f90ea48e1abd17b7a0/Dockerfile#L195-L196)
exports all extras. Mealie declares [pgsql](https://github.com/mealie-recipes/mealie/blob/04ba6b722075d9d5428c8310027cded2d42969ae/pyproject.toml#L56-L59).
Its Python app gives a separate control. A local response from Mealie cannot prove a PostgreSQL connection.

Run each pair once at the same revision. Keep the original arguments, folder, source,
port and surface. In the second visit only, select the optional installation
`uv sync --frozen --inexact --no-install-project --extra NAME`. The proposal must match
a declaration in the selected environment and reach the plan before Kiri starts.
Require a lockfile and let uv resolve from it. Keep the failure of the installation, failure of the server process and HTTP response
distinct. Look for Granian actually running and the control retaining its original outcome.
One successful case gives no reason to select an optional dependency automatically.

The runner defaults to web when no surface, UI or stack indication is supplied.
The selection check used to reject the runner's own default as a different choice.
Among commands with a declared source, 627 starts in 119 projects omit their surface.
These are potential mismatches. None of those omissions proves the presence of a web server.
The benchmark now records `fallback_surface` in that case. Any other surface still stops the visit.

```sh
modal run tests/modal_engine_pytest.py \
  --command 'python -B benchmarks/module-runtime/selected_command.py paperless-ngx app 40 --pilot --execute --uv-extra webserver' \
  --fetch receipt.json
```

Use the same command without `--uv-extra webserver` for the first visit. For Mealie use
`mealie app 27 --execute` with and without `--uv-extra pgsql`. Keep the separate Paperless
consumer (`paperless-ngx app 41 --pilot --execute`) outside both pairs and all server counts.

[Selection and preparation checks](https://modal.com/apps/alfio-caprino/main/ap-JoROqR01yCwcTsYofBEQKy)
passed 473 tests, with 28 environment-dependent skips. The tests reject a substituted
surface, a missing installation, an option from another environment and a missing lock.

### Recorded calls from individual suites

The [five receipts](../minimum-product/results/observed-calls-2026-12-23-selected.jsonl)
cover four projects. Each selection reached one command. The [protocol](#checking-calls-in-a-selected-suite)
compares calls across identical project revisions. The first four used `5ad178724`.
NormCap used `9663f53c9`, with the same recorder and join. Only the separate launch
selection changed.

| Project and command | Outcome | Sites | Direct call | Dispatch |
| --- | --- | ---: | --- | --- |
| [chi 3](https://modal.com/apps/alfio-caprino/main/ap-Vcm8kwKult8baMZqwsUloN) | One Go package passed | 713 | Same `mux.go:382` | Same `chain.go:30` |
| [Atuin 50](https://modal.com/apps/alfio-caprino/main/ap-a2dxnOvuGxBUC6GcxSyYSU) | Client tests timed out at 900 s, exit 124 | 0 | No recording | No recording |
| [Atuin 48](https://modal.com/apps/alfio-caprino/main/ap-eK1UwAl760DFyIzPV80Osk) | 943 passed, seven failed, exit 101 | 4,820 | `save_raw` reached line 499 | No event for `entries` |
| [GeoLibre 30](https://modal.com/apps/alfio-caprino/main/ap-FMVzVzrQE3KWm66gzmqP3c) | 17,080 passed, nine failed, one skipped | 5,957 | No event | No event |
| [NormCap 10](https://modal.com/apps/alfio-caprino/main/ap-joiDDeZFIoUwhbJbAFnRTB) | Import stopped before collection. Missing `libGL.so.1` | 0 | No recording | No recording |

The chi recording reached both original destinations at the same byte columns. The
[Atuin call](https://github.com/atuinsh/atuin/blob/fd95859eb5caf78850914493641c56f1f7481312/crates/atuin-client/src/database.rs#L529)
at line 529, byte column 14, resolved to the [local implementation](https://github.com/atuinsh/atuin/blob/fd95859eb5caf78850914493641c56f1f7481312/crates/atuin-client/src/database.rs#L499).
That event also carries an external verdict. It came from the tests of the CLI crate,
even though the file belongs to the client crate. The direct link was already known
in W2. This adds execution evidence in the selected run only. Keep the full run's
timeouts and the [original W3 counts](../minimum-product/pilot.md#recorded-calls-on-23-december-2026).

The [panel checks](https://modal.com/apps/alfio-caprino/main/ap-1xqNs2TfvI0xhqKuA4xSxj)
passed 92 cases. The [Atuin comparison](#what-recording-changes-in-cargo-tests)
uses separate controls to distinguish an unsuccessful suite from a missing observation.

**Atuin 48, same checkout.** [Without recording](https://modal.com/apps/alfio-caprino/main/ap-rrYz2lZHGngS98eUwABHzt)
all 1,370 tests passed in 212 s. [Recording the parent alone](https://modal.com/apps/alfio-caprino/main/ap-ljkd9W09gmr6TsRwd8Qjy0)
gave the same seven failures as the original recording in 235 s. All three finished
before the shorter 900 s limit. Two [editor tests](https://github.com/atuinsh/atuin/blob/fd95859eb5caf78850914493641c56f1f7481312/crates/atuin/src/command/client/scripts.rs#L605-L614)
saw exit 127 where they expected a failure to open the editor. Five [shell cases](https://github.com/atuinsh/atuin/blob/fd95859eb5caf78850914493641c56f1f7481312/crates/atuin/src/command/client/search/interactive.rs#L3109-L3126)
reached the assertion on the process exit instead of reporting a missing executable.
Both recorded runs stopped after the first 950 tests. Treat those failures as
sensitive to recording. Turning off child tracing changes neither failure and
would lose calls in [LLDAP](#what-recording-changes-in-cargo-tests). Keep the
[recorder setting](../../docs/adr/2026-12-26-run-a-test-that-timed-out-under-callgrind-once-at-normal-speed.md).

### Result of the two correction checks

**Example.** Cedar's test plan arrives, but the response to the failing server log
runs out of space before the model writes an answer. The first test still counts.
There is no second launch to compare.

[Run at `0351a80d6`](https://modal.com/apps/alfio-caprino/main/ap-reuQQ3yVMyNBeeTxu7ZNc6) ·
[Two receipts](../minimum-product/results/pilot-2026-12-23-correction.jsonl) ·
[Fixed protocol](#checking-the-correction-loop-after-the-pilot)

| Project | Initial answers | Correction answers | Input characters, initial + correction | Kiri seconds | Outcome |
| --- | ---: | ---: | ---: | ---: | --- |
| Alacritty | 3/3 | No request | 64,424 + 0 | 383.1 | 267 passed. Ready window with zero controls. No interaction evidence |
| LLDAP | 6/8 | 0/2 | 268,531 + 59,345 | 730.5 | 170 passed, five failed. No server response. Two additional proposals with no verified gain |

Both initial plans were partial. Neither used the base fallback. All four missing
replies hit the output limit before an answer. The two correction requests took
144.54 and 143.38 seconds under a 300 s timeout. Kiri ran no revision. The two
projects retained their previous outcomes after 18.56 Kiri minutes and 392,300
input characters. Peak per module and round was 91,866. There is no live evidence
here of progress from a correction or of a regression in [PR #194](https://github.com/acaprino/daodan/pull/194).
Keep the [existing decision](../minimum-product/pilot.md#d193-on-23-december-2026).

[154 checks passed](https://modal.com/apps/alfio-caprino/main/ap-OsFQj08QQElyu7DpARN7ta)
with nine skips. The [comparison](../minimum-product/test_pilot_comparison.py)
checks the original observations, input totals and absence of a second execution.
The [public projection](pilot_evidence.py) accepts only the three output-limit
categories of the [reader](../../tests/corpus_reader.py). An unclassified failure
stays unclassified. Provider text stays private.

### Two optional Python dependencies in Kiri

**Example.** Cedar declares a server in the web extra. Installing the server lets it
read the settings. A missing setting can still stop it before it opens a socket.

[Protocol](#choosing-an-optional-python-dependency-for-one-launch) at `9663f53c9`,
23 December 2026. Each selection matched exactly once. Each visit used a clean copy.
Numbers refer to the [frozen Paperless labels](#resolving-pilot-labels-after-a-catalogue-review) and
[Mealie](../../examples/mealie/commands.json). Times include preparation.

| Start | Original run | With one explicit extra | Evidence |
| --- | --- | --- | --- |
| Paperless 40 | [173.0 s](https://modal.com/apps/alfio-caprino/main/ap-tO3vMxeELM0ySDJfOb5UON) | [186.8 s](https://modal.com/apps/alfio-caprino/main/ap-bqv4jo6Kp2thTgGxmkPI3u) with `webserver` | Granian was missing with exit 127. It then ran and Django stopped for a missing `PAPERLESS_SECRET_KEY`, exit 1. |
| Mealie 27 | [315.1 s](https://modal.com/apps/alfio-caprino/main/ap-xkq5O1PppMVcsaEB6THmEY) | [313.3 s](https://modal.com/apps/alfio-caprino/main/ap-B3pOx3NYZ5erj7vYywgSll) with `pgsql` | Both failed in preparation. The selected installation also encountered a missing LDAP header, `lber.h`. No database observation. |

No server answered in these four visits. Mealie declares
[`UV_FROZEN=1`](https://github.com/mealie-recipes/mealie/blob/04ba6b722075d9d5428c8310027cded2d42969ae/mise.toml#L17).
uv rejected it together with the engine's `--locked`. The project's
[workflow](https://github.com/mealie-recipes/mealie/blob/04ba6b722075d9d5428c8310027cded2d42969ae/.github/workflows/test-backend.yml#L58-L84)
removes the variable for its lock check and requests native libraries before syncing.
The installer choice and the lock conflict are independent.

**Separate follow-up.** The [consumer](https://modal.com/apps/alfio-caprino/main/ap-qopGCpb4UvnNe0NBo9gHCd)
at 41 also stopped at the missing key in 185.7 s. With a [temporary value](https://modal.com/apps/alfio-caprino/main/ap-OTtbdTlrQPhkbsrI53bmgx)
it still failed to start in 121.8 s. Its surface defaulted to web. Neither that
default nor the exit proves any work was performed.
With both the extra and a [disposable setting](https://modal.com/apps/alfio-caprino/main/ap-x5D9BJgwFh94dOeY2zpBPl)
Paperless 40 reached `ready` in four seconds on port 8000. HTTP 302 proves a response.
The 192.5 s visit did not exercise a login, a browser or backend tests.
When using temporary inputs the receipt omits output, network details and error text.
The benchmark allows one declared extra with such inputs. Build and test combinations
remain excluded. [147 tests passed](https://modal.com/apps/alfio-caprino/main/ap-0CAtVNpjlagK2xJzbkDuSi)
including checks of redaction and cleanup on interruption. Another 17 were skipped.

```sh
modal run tests/modal_engine_pytest.py \
  --command 'python -B benchmarks/module-runtime/selected_command.py paperless-ngx app 40 --pilot --execute --uv-extra webserver --fresh PAPERLESS_SECRET_KEY' \
  --fetch receipt.json
```

The controls leave the pilot and all default selections unchanged.

### Checking a lock with an inherited frozen setting

**Example.** Cedar's release job uses the exact dependency versions in its
lockfile. Its test job first checks whether the manifest still agrees with that
lockfile. uv rejects asking for both behaviours on the same command.

In the original pair Mealie inherited the setting from its own configuration.
In a separate control at `14a5450ef`, set just `plan["beside"]["env"]["UV_FROZEN"] = "1"`
after planning Paperless 40 with `--uv-extra webserver`. That is a controlled
input on a second project. Paperless did not supply it. No temporary key was
used in this pair. The [first harness](https://modal.com/apps/alfio-caprino/main/ap-YtweeHmv5N6Psaefsuebj9)
lost command quoting before the launch. It yielded no observation.

| Project | Before | After the scoped change |
| --- | --- | --- |
| Paperless 40, controlled | [194.7 s](https://modal.com/apps/alfio-caprino/main/ap-D6jCd4XL0Z4YaApciUCV8M), conflicting lock options | [161.7 s](https://modal.com/apps/alfio-caprino/main/ap-NUJ4UW3ylDFjlwyLlR2QFQ), Granian ran up to the same Django setting as in the original [extra selection](#two-optional-python-dependencies-in-kiri) |
| Mealie 27 | [315.1 s](https://modal.com/apps/alfio-caprino/main/ap-xkq5O1PppMVcsaEB6THmEY), conflicting lock options | [202.7 s](https://modal.com/apps/alfio-caprino/main/ap-DHjftZaUvEzKanKlHgD5UV), failed to build `python-ldap` 3.4.8 |
| Mealie 27 with `pgsql` | [313.3 s](https://modal.com/apps/alfio-caprino/main/ap-B3pOx3NYZ5erj7vYywgSll), conflict and missing LDAP header | [205.6 s](https://modal.com/apps/alfio-caprino/main/ap-uf67kRyijcLf3XNQSamK5J), same build failure, `lber.h` still missing |

[Rich 6](https://modal.com/apps/alfio-caprino/main/ap-bKSYcuE11a2ZSCNvKMPP92)
stopped before its tests with unavailable coverage options.
[Harlequin 12](https://modal.com/apps/alfio-caprino/main/ap-A3aVPYRydcytVMcXrCBhbQ)
was unavailable for selection. Neither established a frozen setting conflict.

**Decision.** Keep the existing [lock policy](../../docs/adr/2026-12-23-share-the-prepared-python-environment-within-each-module.md)
for the `uv sync --locked` commands Daodan generates. Exclude the inherited variable
from those invocations. Leave the original start, CI steps and the application environment
alone. With the pinned uv the inherited setting [prevented the test server from starting](https://modal.com/apps/alfio-caprino/main/ap-Mgcg33mJQIIKkhh8muObQt).
[Both cases passed](https://modal.com/apps/alfio-caprino/main/ap-T6VZyAthziULUQYINSvxH2)
afterwards. The server saw `UV_FROZEN=1` and the prepared Python prefix in both runs.

```sh
modal run tests/modal_engine_pytest.py --smoke MODULE_RUNTIME \
  --args 'tests/test_findings_execution.py::test_real_kiri_a_uv_run_start_uses_the_prepared_environment -q'
```

The [wider run](https://modal.com/apps/alfio-caprino/main/ap-4lTtSae5XyTeuYjf4Nt084)
caught a stale recorded command. With `UV_FROZEN=1` set in Kiri, the
[recording](https://modal.com/apps/alfio-caprino/main/ap-gaqZx9owgsjX7v3i7Flx8I)
of [two lockfiles](../../tests/fixtures/premap/restore/uv.json) had the original result.
The valid environment was created. Only the outdated lock was refused.
[585 cases passed](https://modal.com/apps/alfio-caprino/main/ap-fNE0geGuo89dR8ngELcJxL)
with 28 environment-dependent skips.

### Visiting a service during a selected launch

**Example.** Cedar's browser tests start an order server on a different port
from the normal application. Seeing a response from the application leaves
the test server unverified. An existing listener can also answer before the
intended server ever starts.

These checks used the Python preparation in `2ca5cc511`. Keep them separate
from the [automatic pilot](../minimum-product/pilot.md#evening-control-on-22-december-2026).
One visit per row, each on a fresh copy in Kiri. Every start matched its
declaration once.

**Mealie.** [Reference 4](../../examples/mealie/commands.json) requests
`libsasl2-dev`, `libldap2-dev` and `libssl-dev` in the root directory.
The [workflow](https://github.com/mealie-recipes/mealie/blob/04ba6b722075d9d5428c8310027cded2d42969ae/.github/workflows/test-backend.yml#L82)
installs them before the Python sync. In a benchmark process, pass that
one pinned entry to [`system_packages.proposal`](../../daodan/core/preparation/system_packages.py)
and add its offer to the record as an assistant choice. Keep the defaults.
Require exactly one selected step with the same source, folder and three
packages before calling the observer. Start 27 uses the project's
[`py` task](https://github.com/mealie-recipes/mealie/blob/04ba6b722075d9d5428c8310027cded2d42969ae/mise.toml#L88).

| Selected additions | Elapsed | Outcome |
| --- | ---: | --- |
| [Reference 4](https://modal.com/apps/alfio-caprino/main/ap-EFUhZGAYLA5GMawARSI0V5) | 339.2 s | Restore completed. Port 9000 already answered before the start. |
| [Reference 4 and pgsql](https://modal.com/apps/alfio-caprino/main/ap-wk3rs96YqSCkJEv6J3P4Ut) | 218.1 s | Same result. The guard withheld the start in both visits. |
| [Reference 4, omit all four companions](https://modal.com/apps/alfio-caprino/main/ap-z5zxcVQe6cRPr996Bi7WN8) | 208.7 s | The API started and returned HTTP 404 in 13 s. |
| [Reference 4, omit only the test application](https://modal.com/apps/alfio-caprino/main/ap-BzrrqokscxFquCHA6ru5ko) | 160.9 s | HTTP 404 in nine seconds. All three other services stayed in the plan. |
| [Reference 4, omit only PostgreSQL](https://modal.com/apps/alfio-caprino/main/ap-ZtGouA1DwB26X2UKz7UQPn) | 322.7 s | Port 9000 was already answering. The new start was withheld. |

Both full service plans cleared the [build error](#checking-a-lock-with-an-inherited-frozen-setting).
No result proves a database connection. Keep the guard against counting
an existing listener as a fresh launch.

For the omissions, change only the planned list of companion services before
observation. Keep its variables, installation, port, original gaps and start
unchanged. Check the four service names first and reject a selection if it
removes a required predecessor. The [end-to-end Compose service](https://github.com/mealie-recipes/mealie/blob/04ba6b722075d9d5428c8310027cded2d42969ae/tests/e2e/docker/docker-compose.yml#L20-L42)
already builds an application image. Retaining it blocks this independent
source launch. The 404 proves an HTTP listener after the selected start.
It leaves the route and its behaviour unverified. One pinned project does
not justify dropping any service by default.

**Paperless.** The [Playwright configuration](https://github.com/paperless-ngx/paperless-ngx/blob/c3fa454ffad47388277823f90ea48e1abd17b7a0/src-ui/playwright.config.ts#L22-L34)
starts two services. The [package script](https://github.com/paperless-ngx/paperless-ngx/blob/c3fa454ffad47388277823f90ea48e1abd17b7a0/src-ui/package.json#L9-L12)
delegates the backend to `uv run --project .. --no-sync python e2e/backend.py`.
The [workflow](https://github.com/paperless-ngx/paperless-ngx/blob/c3fa454ffad47388277823f90ea48e1abd17b7a0/.github/workflows/ci-frontend.yml#L234-L246)
prepares Python separately. Compare the wrapper with its declared body and
check the UI independently in `src-ui`.

| Start | Elapsed | Observation |
| --- | ---: | --- |
| [24 · npm run start:e2e](https://modal.com/apps/alfio-caprino/main/ap-FmafvDnWX8dYFFsvyYQils) | 203.4 s | HTTP 200 on port 4200 |
| [25 · uv run](https://modal.com/apps/alfio-caprino/main/ap-ZkmVTBp5YiqduM3SjbWKDw) | 190.7 s | HTTP 302 on port 8001 after ten seconds |
| [26 · npm run e2e:backend](https://modal.com/apps/alfio-caprino/main/ap-LWL5SUEg7JzoNWZkvNZX7E) | 205.8 s | The same Python command could not find uv. Exit 127. |

The two npm selections reported that a dependency check was unavailable.
The two separate responses do not prove an interaction between the services.
The [backend on 8000](#two-optional-python-dependencies-in-kiri) has a different purpose.

```sh
modal run tests/modal_engine_pytest.py \
  --command 'python -B benchmarks/module-runtime/selected_command.py paperless-ngx app 26 --pilot --execute' \
  --fetch receipt.json
```

### Running the selected Playwright command in Kiri

**Example.** Cedar's test sends a function to the browser to inspect a receipt.
That function can use the page's document. It cannot use a recorder installed
only in the Node process that sent it. A recorder that breaks the test changes
the behaviour being measured.

**Protocol on 23 December 2026.** Keep the [two declared servers](#visiting-a-service-during-a-selected-launch),
checkout and arguments fixed. [Paperless 17](#resolving-pilot-labels-after-a-catalogue-review)
runs `pnpm exec playwright test` from `src-ui`. Use the selected command path in
the engine at `2ca5cc511`. Cap the suite itself at 600 seconds in a new Kiri
copy per visit. Count passing tests from the Playwright report. Count
recorded call sites separately. A site can belong to setup code. It does not
establish that a browser test ran.

| Preparation and recording | Total seconds | Playwright result | Recorded sites |
| --- | ---: | --- | ---: |
| [Default preparation](https://modal.com/apps/alfio-caprino/main/ap-gS05ImFIGfZPC7YBx4P8zn) | 231.9 | `webServer` could not find uv. No browser test started. | Unmeasured |
| [Add the locked Python environment](https://modal.com/apps/alfio-caprino/main/ap-1YrMQHylkN92yLopAHbk42) | 375.4 | 30 passed, one failed at `page.evaluate` | 652 |
| [Same setup without the Node call recorder](https://modal.com/apps/alfio-caprino/main/ap-SvWWWfdbMarLLF76yBrioI) | 301.5 | 31 passed | 0 |
| [Same setup with a fallback at each call](https://modal.com/apps/alfio-caprino/main/ap-UNBynreuIMfrnKoJuwfCVm) | 216.9 | 31 passed | 668 |
| [Forward in the main browser document](https://modal.com/apps/alfio-caprino/main/ap-biSoiKe2gPTy0i8xbP5seN) | 337.4 | 30 passed, one flaky, exit 0 | 668 |

**What changed.** For all four supplemental visits, add [uv from the existing installer](../../daodan/core/preparation/python.py)
and a locked root restore after Node preparation. Supply `UV_PROJECT_ENVIRONMENT`
for that root to the selected suite. The project's `--no-sync` launch can now
use the prepared interpreter. Keep the commands in the checkout unchanged.

The failed test [passes a function to the page](https://github.com/paperless-ngx/paperless-ngx/blob/c3fa454ffad47388277823f90ea48e1abd17b7a0/src-ui/e2e/document-detail/document-detail.spec.ts#L115).
[Playwright executes it in a separate environment](https://playwright.dev/docs/evaluating#different-environments).
The [Node recorder](../../daodan/core/dynamic/javascript_record.js) had added a
call to `globalThis.__dynM` inside it. The browser reported that this was
not a function. The runner's `tests_failed` label was the same for both the
missing server and the failing test. Those outcomes require different fixes.

**Cost of the first prototype.** The private Babel trial used an identity
function when `__dynC` was missing. For `__dynM` it read the property once
and used `Reflect.apply` with its receiver. A [Kiri check](https://modal.com/apps/alfio-caprino/main/ap-ypKBi45KuM7vwUKR8CnSwn)
sent a function with a getter, a direct call and a constructor into a fresh
Node context. It returned 20 and the expected evaluation order, 1, 2, 3.
The original raised a TypeError there. Each logged seven calls in the original
context. With Babel 7.29.7, excluding source maps, 500 direct calls grew from
25,440 to 35,940 bytes. For 500 method calls the size rose from 28,940 to
101,940 bytes. Reject the per-call expansion. The measurements describe generated code size.

**Browser control.** The script path for explicit arguments currently loads
the call recorder alone. The package script path also loads the
[Playwright reader](../../daodan/core/dynamic/playwright_controls.cjs).
In a private control attach that reader to the selected script and install
the two forwarding functions once per main document using the existing
context initialization script. Leave any existing hooks intact. These
functions forward arguments in the browser without generating call evidence.
The original callback error was absent. A different test, bulk edit,
passed only on retry. Its first check of a visible element failed. The
reader captured 74 distinct control, event and state combinations across
45 documents. It reported 2,763 pending combinations and an unfinished
document, so coverage was partial. The earlier four visits yielded no
browser documents. Neither the totals of 668 sites nor the shorter elapsed
time in any single run establish stable call identities or a speedup.

**Other checkouts.** [GeoLibre 32](https://modal.com/apps/alfio-caprino/main/ap-6d7QojSKsQKRgkwsbCaSs3)
failed to locate the Playwright executable in 469.3 s including preparation.
[Full Stack FastAPI 14](https://modal.com/apps/alfio-caprino/main/ap-wtv9Ig1cqp9bpPcq5tPx3E)
took 476.8 s. Authentication setup timed out waiting for a URL. Playwright
reported one failure and 61 tests that did not run. The observer reported
`tests_not_started` and no documents. With the [browser control](https://modal.com/apps/alfio-caprino/main/ap-IotgCT0ITVGv25bcggOzqe)
and the original environment, the same setup timed out again. The 251.8 s
visit captured three observed combinations across three documents, 36
pending and zero call sites.
Neither of these projects establishes a second occurrence of the Paperless callback error.
Keep the prototypes outside the product and the automatic pilot unchanged.

**Next comparison.** Isolate the preload from the forwarding functions on
both projects. Keep the prepared environment fixed within each pair.
Check for differences in test identity, retries, unfinished documents and
lost call sites. Require a second independent callback failure before
changing the recorder. For runner outcome reporting, prefer Playwright's
own test results over a guess based on whether Node recorded a call.

The following command reproduces the unmodified baseline. The other
rows describe instrumented comparisons in disposable benchmark processes.

```sh
modal run tests/modal_engine_pytest.py \
  --command 'python -B benchmarks/module-runtime/selected_command.py paperless-ngx dynamic-record-javascript 17 --pilot --execute --test-seconds 600' \
  --fetch receipt.json
```

## Project tool releases

**Example.** On 23 December 2026, Node 26.15.1 shipped npm 11.21.3. The npm registry already offered 12.2.3.
The project check now prints npm 12.2.3 and runs its script with Node 26.15.1.
[Measurements and host decisions](toolchain_releases.json) cover two [installer runs](toolchain_releases.py)
and twelve small projects. [The decision](../../docs/adr/2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)
explains the boundary between the project's tools and Daodan's own utilities.

| Sample | Success | Median wall time per case |
| --- | ---: | ---: |
| No version, first run | 32/32 | 8.01 s |
| No version, second run | 32/32 | 5.59 s |
| Node, Python, Go and Bun pinned, first and second runs | 4/4 each | 4.66 s and 3.70 s |
| Conan, vcpkg and Arm pinned, one run | 3/3 | 20.60 s |
| Same ten tools at `0f22be9bb` | 10/10 | 7.53 s |
| Same ten tools using the current stable release | 10/10 each | 8.14 s and 8.68 s |
| Project commands | 12/12 | 17.70 s |

Each probe installs a tool in a fresh container and calls its version command in the execution phase.
Each observed release agreed with the resolver or the requested pin. The twelve projects
exercise a Python virtual environment, restores with uv and Poetry, npm, pnpm and Yarn package scripts,
Maven validation, a Gradle task, an Ant target, cross-compilation for Cortex-M4 and two CMake projects.
One configures with Conan's toolchain and the other installs `vcpkg-cmake` with an explicit registry
baseline. The Python lock tests generate each lock with the
selected manager inside Kiri and verify the interpreter in the restored environment. These are small
synthetic projects. Times measure the container call, including
preparation, proxy and download time. A batch can reuse the VM's download cache. VM creation is outside
the timer. The samples are too small to estimate scan latency on an arbitrary repository.

The earlier Zig probe omitted its private binary directory from PATH and has no comparable time.
The stable vcpkg-tool measurements include a Git checkout of the registry. Letting Git populate
the working tree during the partial clone took 17.86 s and 13.90 s including the executable.
Deferring checkout with `--filter=blob:none --no-checkout` took 328.96 s. Changing the filter to
`tree:0` took 148.33 s. The CMake project using vcpkg took 307.53 s with deferred checkout
and 17.65 s with initial checkout. These are single observations. The table uses the measurements
with the initial checkout enabled.
The .NET probe's request to the link-local metadata address was denied in both runs. The benchmark gives
one-time approval to eligible hosts for each synthetic project. Product approval settings stay unchanged.

From the repository root, run these commands on Modal with Kiri and four workers of 4 CPUs and 16 GiB each.

```sh
modal run benchmarks/module-runtime/toolchain_releases.py --cases 'node java rust python go dotnet ruby swift zig bun deno cmake bazel uv gradle maven ant sbt clojure just task meson tox poetry helm ninja pnpm yarn npm node@22.14.0 python@3.12.9 go@1.23.7 bun@1.2.5'
modal run benchmarks/module-runtime/toolchain_releases.py --cases 'vcpkg conan arm-none-eabi'
modal run benchmarks/module-runtime/toolchain_releases.py --cases 'arm-none-eabi@15.2.rel1 conan@2.34.0 vcpkg@2026-10-29'
modal run benchmarks/module-runtime/toolchain_releases.py --projects
```

For the baseline, copy the driver to the same location in a checkout of `0f22be9bb` and run
`modal run benchmarks/module-runtime/toolchain_releases.py --bundled --cases "node go python rust dotnet java bun cmake bazel uv"`.
The comparison measures the bundled tools on that image. No AI service participates in version selection.
