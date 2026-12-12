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

Corpus: every `examples/*/source.json`, at its commit. `modal_corpus.py` gives each project a Modal VM (4 CPUs,
16 GB), clones it, takes the plans from Daodan's pre-map and uses Kiri to verify and start the modules. A project can
declare several modules: each uses Daodan's preselected start, with its builds, dependencies and services. The
observers then run the suites they find for the modules without a start, or left without a verification in that run.
A project that declares no app is measured all the same; a failed checkout, a time limit or a missing requirement
gives an outcome with its phase and cause. Each phase has 30 minutes (`LIMIT`).

### Parameters

| Parameter | Workflow input | Effect |
| --- | --- | --- |
| Projects | `only` | Comma-separated cases; empty for the whole catalogue. |
| Revision | `corpus_revision` | A full commit SHA in the history of the dispatched revision; empty for the dispatched one. |
| Network | `approve_network` | `true`: the analysis of each project runs as with `--dangerously-allow-all-hosts` (`egress.analysis(project, allow_all_hosts=True)`, the entry that flag sets): a request for a public host is answered «allow once» for the analysis of that project only, one for an address of the user's network «no», and Kiri's proxy checks again that the destination is public. The benchmark copies each answer, with its author (`by`: `flag`), into `network_decisions` under the phase that asked. No host is added to a pre-approved list. `false`: Daodan's normal handling of requests. |
| Memory | `memory_gb` | GB for each container that builds, tests and starts a project, as when a person sets it (`commands.set_memory_gb`); empty, Daodan sizes each container from the free memory of the VM (`runner.automatic`). The run's file carries the value in `memory_gb`. |
| Discovery | `discovery` | `true`: the model reads the same commit and its proposals are compared with `examples/<case>/commands.json` (below). |
| Width | `wide` | The size of the groups and of the matrix (`plan.py`). |

`plan.py` sizes the matrix. Without discovery: groups of 30 projects, at most 8 jobs, 3 projects at a time in a job;
with `wide`, groups of 6 and at most 256 jobs. With discovery: at most 4 jobs, in groups of 6, or of 30 with `wide`;
each job sends the model one request at a time.

### Discovery with the model

With `discovery=true` the VM prepares the input of the `commands` task from the pre-map and the module graph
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

### Output

Each job writes `kiri-corpus-<shard>.json` (artifact `kiri-corpus-<shard>`) and prints a line `KIRI_CASE` for each
project as it ends. `summarize.py` checks that the shards used one Daodan commit, one discovery mode, one network
policy and one memory, and that each project appears once at the commit of its source; it writes the artifact
`kiri-corpus-report`:

- `kiri-corpus.csv`, one row per project: outcome (`esito`), modules, starts found and attempted (`avvii_tentati`:
  the modules whose command Kiri took on), ready modules (`pronti`), test commands and passed tests, toolchain
  versions, gaps and cause, seconds, and the columns of the discovery (`stato_llm`, `chiamate_llm`, `risposte_llm`,
  `retry_llm`, `comandi_llm`, `citazioni_scartate`, `gateway_irraggiungibile`);
- `kiri-host.csv`: the network decisions by phase, tool, host and port;
- `kiri-summary.json`: the counts by outcome, the pre-map gaps where an expected start is missing, the gaps where a
  module was started and none is ready, and the projects still missing.

A start counts when its module has the state `ready`. The catalogue result is complete when the artifacts hold one
row per project.

### Rerun

The workflow **Modal** (`.github/workflows/modal.yml`) runs only by hand:

```sh
gh workflow run modal.yml -f run=corpus
gh workflow run modal.yml -f run=corpus -f only=solid-hackernews,spring-petclinic -f memory_gb=4
gh workflow run modal.yml -f run=corpus -f discovery=true -f wide=true
gh workflow run modal.yml -f run=report -f corpus_run=<run id>
```

`run=report` summarises a corpus run that is still going: the projects not yet uploaded are marked `in_attesa`.
With `supplement_run` it adds the projects of a second run at the same commit and network policy; for a project in
both, the first run's result is used.

One part directly on Modal (`KIRI_CORPUS_LLM=1` for the discovery, `KIRI_AUTO_APPROVE=0` to turn the automatic
answers off, `KIRI_MEMORY_GB` for the memory):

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
- **Command citations.** Sample: the fourteen projects with most discards in the four parts of the full run the
  gateway served without interruption (lldap, antennapod, atuin, navidrome, pdfsam, jellyfin, auto-dark-mode,
  clash-verge-rev, czkawka, actual, auth0-go, paperless-ngx, quarkus-super-heroes, jasontaylor-cleanarchitecture).
  Version 6 stays if the `does not hold` discards of the sample (`citazioni_scartate`) fall at least by half, from
  89, and the commands kept (`comandi_llm`) fall by no more than 5%, from 113. Projects where the gateway does not
  answer leave both sides of the comparison. Otherwise version 5 returns.

## Result

The measures are runs of `modal.yml`; their artifacts are on GitHub Actions and no results file is kept in this
folder. Each figure below carries its run and the Daodan commit.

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
- **System libraries.** Not measured.
- **Command citations.** Not measured: no result of the sample is recorded. `commands.VERSION` is 6.

## Limits

- No results file of these runs is in the repository: the figures rest on the run ids above.
- «What each tool sees» does not cover the JVM, .NET, Go and Rust, which by their documentation count the affinity.
- A container does not hide the machine's CPUs from `os.cpus()`, and Node has no parameter for it: a tool that counts
  the machine's CPUs needs a version rule of its own or stays a row of the register.
- In «Python desktop apps» the Qt libraries were not reached, because `fluent-m3u8` stops before them.
- The discovery depends on the gateway: a project where it does not answer has no model result.
