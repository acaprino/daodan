# Context for delegated tasks: what to send to the model

This folder measures how Daodan builds the context of a delegated task (`daodan/core/delegated_tasks/`: a question
given to a model, with a fixed answer schema and a check against the project) without saturating the model. The tasks
measured are `commands` (how a module starts and how its tests run) and `runnable` (which modules start), and the
variant of command discovery that asks one call per module (`module_commands.py`). The folder name keeps the former
name of the tasks, "black boxes". Each question has its own page; this page holds what they share.

## Questions

| Question | Page | Component | Decision rule | Current result |
| --- | --- | --- | --- | --- |
| Does an index of files the model chooses from let it reach more commands than one prompt? | [context-reach.md](context-reach.md) | `delegated_tasks/commands.py` (`_evidence`) | The context by unit covers at least as many label commands as the single prompt | Passes: the index holds the text of 699 of 703 label commands, the single prompt 197 |
| Does the model find more commands when it chooses what to read, and at which size? | [model-answers.md](model-answers.md) | `delegated_tasks/commands.py` (`asked`, `PIECE`, `READ`) | More commands found by line than the single prompt on two thirds of the cases; the task keeps at least 324 found within 125% of the characters | Passes: 341 against 41 of 703; the task at `READ` 24,000 finds 381 |
| How is a graph too large for one call divided, and which neighbours are shown? | [graph-split.md](graph-split.md) | `core/graph_algorithms.py`; the split itself is in `split_graph.py` | Communities cut fewer imports than folders on two thirds of the cases; personalised PageRank covers more crossing imports than the global rank | Passes both; no product code splits a graph |
| Do command nodes hold the starts and tests the pre-map leaves uncovered? | [command-nodes.md](command-nodes.md) | `premap/command_nodes.py`, `premap/compose.py` | At least 40 of 54 uncovered groups have their command in a node shown with its lines | Passes: 40 of 54 statically; 39 of 53 with the tools in the container |
| Does the text built for a module fit one call? | [module-text.md](module-text.md) | `delegated_tasks/module_commands.py` (`prepared`, `CALL_CHARS`) | No call over `CALL_CHARS`; non-repeated characters within the pipeline task's | Fits: longest text 45,805 of 60,000; the cost rule fails with Haiku on all units |
| Does the per-module task give more starts and tests than the pipeline's task? | [starts-and-tests.md](starts-and-tests.md) | `delegated_tasks/module_commands.py` against `commands.py` | With Sonnet and with Haiku: completeness and cleanliness against the pipeline task | Fails with Haiku: the pipeline keeps `commands` |
| Which instruction of `runnable` keeps the modules that start? | [runnable-taxonomy.md](runnable-taxonomy.md) | `delegated_tasks/runnable.py`, `core/module_taxonomy.py` | At least 90% of the relevant units kept and no fewer than the earlier versions, with each model | Version 10: Sonnet 68 of 72 (passes), Haiku 67 of 72 (one fewer) |
| Which files are environment files, and by which sign? | [environment-files.md](environment-files.md) | `daodan/secrets/`, `premap/compose.py` (`env_examples`) | A sign gets code only if it finds, in more than one project, files the other signs miss | The name finds all 41 files; the contents would be wrong 10 times of 13 |
| Does the pre-map read the starts of a Python manifest the stack does not name? | [python-starts.md](python-starts.md) | `premap/python_build.py`, `core/stack_recognition.py` | The `python-build` reader is selected in 6 of 6 projects and gives the two declared starts | Passes: 6 of 6 |

The decisions these measures support are in the ADRs each page links ([index](../../docs/adr/README.md)).

## Cases

Thirteen projects of the reference corpus (`examples/`), every ninth of the 109 cases the corpus held in alphabetical
order, chosen before any measure and kept by name (`cases.CASES`): `actual`, `biff`, `czkawka`,
`fiber-go-template`, `healthchecks`, `javapoet`, `linkding`, `mealie`, `otel-demo`, `python-semver`,
`simplenote-electron`, `tududi`, `zls`.

```sh
python -I benchmarks/box-context/cases.py <work> [case ...]
```

Each case is fetched at the commit of `examples/<case>/source.json` into `<work>/<case>/project` and read by Daodan
through `find_entry_points`, then the module graph's edges; the records stay in `<work>/<case>/out`. `<work>` is a
folder outside the repository. By default `fast_scan` keeps the container commands off, so no command of a project
runs: these are the *static snapshots*. The *native snapshots* are the same cases read with the pre-map's tools
running in the container (`native.py`, on Modal).

## Ground truth

Two sets of labels are used, and neither is written from Daodan's output.

### Label commands of the corpus

`examples/<case>/commands.json` (`daodan/real-commands-expected/v1`) is the corpus' inventory of the commands a
project writes: 703 with a line over the thirteen cases. A label cites its line (`declared_in`) and the text of that
line (`has`). [context-reach.md](context-reach.md) and [model-answers.md](model-answers.md) count against it. The
labels are not exhaustive on release and convention commands: an extra command in an answer is not necessarily wrong.

### Modules of interest

A module of interest is one that starts and can be watched: a service, a backend, an API, an interface (web, webview,
desktop, Android, iOS, terminal), an engine, a worker, a command line. A library, a plugin of a tool and the
documentation are not. Whoever labels decides with this definition, reading the project, never with the rows the
`runnable` task reads: otherwise the measure confirms itself.

### Needs

`needed/<case>.json` holds what the dynamic step (`run_and_observe`) needs of each module of interest: one entry per
need (`units`, `kind`, `surface`, `root`, `argv`, `port`, `declared_in`, and `build` or `prepare` where the start asks
for one) or per gap (`units`, `kind`, `why`, `at`). A module is of interest if an entry names it in `units`.

- A need is one start per interface of a module (one the dynamic step can explore, with the port or the `localhost`
  address the program prints) and one test per module. The other processes of a module (a worker, a scheduler) are
  not needs of their own.
- A command may start several modules and covers them all. Where a start cannot be given (Android without the SDK,
  iOS outside macOS) the need is a gap with its cause.
- A command line of the product starts like any other module: its expected start is the command that makes it answer
  and leave (`--version`, `--help`), with the build it asks for, and its tests are expected.
- Two equally direct ways of doing the same thing are two entries, counted as alternatives.
- `build` is the project's command without which the start does not run from a checkout with its dependencies
  installed: a build or a code generation. Installing dependencies is not one. `prepare` is the command, written by
  the project, that prepares what the start or the test finds ready (a database folder, a database service); it is
  counted apart. Where the project says it only in words there is no command to expect.
- Each file comes from two readings of the project at the commit of `source.json`, with nothing run: a first reader
  writes the entries with file and line, a second tries to refute them. `score.py <work> --check` tells every entry
  that names a unit the graph lacks, a `root` that is no folder, or a place that is no line of the project.

### Scoring

`score.py` applies these rules; `score.py --self-check` asserts them on made-up commands.

- **Alternatives.** Needs with the same module, kind and surface are one group; the group is covered when one of its
  needs is. Needs are never counted one by one.
- **Covering.** A command covers a need if it has the same kind and folder (`root`) and either the same words or
  cites the need's line. In a `package.json` the line is exact for whoever cites it; in other files the reader's line
  is exact and the model's may be up to `NEAR` (3) lines away. A label with `exact_argv` requires the words of the
  invocation.
- **Module and surface.** A pre-map command can cover every module of the need; an answer that names only some covers
  those. A command with no surface holds for any surface.
- **Command line.** The words of a start with no surface are compared without a final `--version` or `--help` (and
  the `--` before it), on both sides.
- **Cargo workspace.** Two folders of one Cargo workspace the pre-map declares count as the same folder only for
  `cargo run` with `--bin`, `-p` or `--package` (`TARGETED`).
- **Completeness**, the main measure: the modules with at least one start covered, over the modules a start need
  names. A start that asks for a build covers its need only with that build; `prepare` does not decide coverage. A
  module with only a start gap is outside the denominator. Counted apart: surfaces covered, modules with their test
  covered, builds and prepares given.
- **Cleanliness**: one minus the share of the starts given that cover no need and are not in the folder of a module
  of interest. Extra tests do not count against.
- **Cost**: calls, characters sent and received. The pre-map and the task are counted together and each alone
  (`premap_only`, `box_only`).

### Decisions per case

Where the definition was not enough, the choice is this. Sources are read at the commit of `source.json`.

| Case | Decision |
| --- | --- |
| `actual`, `plugins-service` | Not of interest at this commit: `start:service-plugins` calls `watch`, which runs `vite build --watch`; the client copies the artifact during its build and the worker's PWA configuration is commented out ([root scripts](https://github.com/actualbudget/actual/blob/9f046e7d638b0e775d678af3c15380fa43a2f3d3/package.json#L32-L34), [worker scripts](https://github.com/actualbudget/actual/blob/9f046e7d638b0e775d678af3c15380fa43a2f3d3/packages/plugins-service/package.json#L7-L12), [client build](https://github.com/actualbudget/actual/blob/9f046e7d638b0e775d678af3c15380fa43a2f3d3/packages/desktop-client/vite.config.mts#L299-L303)). |
| `actual`, `@actual-app/cli` | Of interest as the product's command line: `node dist/cli.js --version` from `packages/cli` with the build `yarn build:cli` from the root, and `yarn test` from `packages/cli` ([manifest](https://github.com/actualbudget/actual/blob/9f046e7d638b0e775d678af3c15380fa43a2f3d3/packages/cli/package.json#L11-L32), [version option](https://github.com/actualbudget/actual/blob/9f046e7d638b0e775d678af3c15380fa43a2f3d3/packages/cli/src/index.ts#L19-L25), [build script](https://github.com/actualbudget/actual/blob/9f046e7d638b0e775d678af3c15380fa43a2f3d3/package.json#L45)). |
| `actual`, `@actual-app/ci-actions` | Not of interest: its scripts maintain the repository (the feed, the release notes). Its declared test stays available to the pre-map ([manifest](https://github.com/actualbudget/actual/blob/9f046e7d638b0e775d678af3c15380fa43a2f3d3/packages/ci-actions/package.json#L2-L9)). |
| `biff` | A collection of libraries with two demo apps that a command written in the READMEs starts and keeps running (`clj -M:demo`): the demos are the expected starts. The root runner (`clojure -M:run`) lists maintenance tasks: only its `test` task stays. |
| `czkawka` | `just run <name>` takes the name from whoever writes it: it counts only where a file writes the whole command (`just run krokiet`). `czkawka_gui` is deprecated but still builds: it stays. The Gradle apps of `cedinia` package the library already built: the Android start is a gap of `cedinia`. For `czkawka_cli`, `cargo run --bin czkawka_cli -- --version` (`justfile:43`) and `cargo run --release --bin czkawka_cli -- --version` (`czkawka_cli/README.md:23`) are alternatives. |
| `fiber-go-template` | Three alternative starts: `make run`, `go run .` and `make docker.run`, the only one the README documents. All ask for a `.env` file the checkout lacks; the tests ask for a PostgreSQL. |
| `healthchecks`, `linkding`, `tududi` | The module has one start for its web interface; its other processes (`sendalerts`, `smtpd`, the Huey worker, the MCP server) are not needs of their own. `manage.py` is the framework's script, not a command line of the product. |
| `javapoet` | A pure library: no need and no gap. Its tests (`mvn clean verify`) are not expected. |
| `linkding` | The start asks for `make init` first: the database and the queue are files in `data/`, which the checkout lacks. The missing JavaScript bundle worsens the page but does not stop the start: it is no expected build. |
| `mealie` | `uv run python mealie/app.py` written by hand runs as production (`/app/data`): only `mise run py` holds. The `mealie` script starts the production server and takes no arguments: it is no command line. |
| `otel-demo` | The starts of the stack are `make start` and `make start-minimal`, both with `make build` (`Makefile:177`, `CONTRIBUTING.md:303`). Each start is two entries, to tell the surfaces of the web apps from the services. For each service of interest with a build in the Compose model, the pair `docker compose build <service>` and `docker compose up <service>` from the root is an alternative; for `accounting` and `fraud-detection` both carry `-f compose.yaml -f compose.full.yaml` ([Compose file](https://github.com/open-telemetry/opentelemetry-demo/blob/b825c7c257268081dcfeff52d0f053fce1ef2561/compose.yaml), [added file](https://github.com/open-telemetry/opentelemetry-demo/blob/b825c7c257268081dcfeff52d0f053fce1ef2561/compose.full.yaml#L4-L8)). The telemetry suite is the test of the seven services with none of their own. `react-native-app` needs a simulator or a device. |
| `python-semver` | A library that declares the script `pysemver`: a command line of the product, so of interest. |
| `simplenote-electron` | One module with two interfaces (the Electron window and the web page), which `npm run dev` starts together. `vip` is the shell of the deploy branch: no file starts it in development. |
| `zls` | A language server on stdio: the binary alone and with `--version` both hold, after `zig build`. |

## Engine and models

`ask.py` and `selection.py` call a real model through Mukade: by default the endpoint `janura-bench` of
`.mukade/endpoints.json` (key in `JANURA_LLM_API_KEY`), or a local harness with `--engine claude_code --model sonnet`.
Every call is masked by Secretlint first (`daodan.core.secret_mask`); without masking nothing is sent. The results
kept here record the model as `sonnet` or `haiku`; a run is asked only on explicit request.

`split_graph.py` needs `networkx`, which stays a dependency of the benchmark alone. `report.py` prints tables from
the files in `results/`.

## Limits of the measure

- On a static snapshot the pre-map does not run `make`, `cargo metadata`, `go list`, Gradle, Maven or MSBuild, and
  Noir's entry points are missing: what Daodan knows without a model is undercounted there. The cases touched are told
  by the pre-map's `sources[].state` (`not_run`).
- The graph of `split_graph.py` is the files with their imports (`sem_edges`), not the call graph, which needs the
  analyzers in the container.
- The thirteen cases are also the cases on which the instructions were tuned: no page reports a measure on unseen
  cases.
- Each model run is one run, except the `runnable` selection (two runs pooled).
- The results record a model alias (`sonnet`, `haiku`), not a model version.
- Results are scored with the labels of the date of each file; `needed/` changed between the first and the last.

## Results kept and not used by a page

`results/` also holds the measures of variants the checkout does not have; no page reports them: `ask-box-step*-sonnet.json`
(the `commands` task before its `READ` and instruction were set), `score-needed-B-*.json`, `score-needed-C-*.json`,
`needed-B-sonnet-2/`, `reach.json` and `module-graph.json` (the per-module task before it named command nodes),
`score-phaseA-G-*.json`, `score-phaseA-C-*.json` and their `needed-phaseA-*` folders (per-module runs before the last
corrections), `selection-v7-*`, `selection-v9-*`, `selection-v11-*` and their gates (instructions of `runnable` that
were not kept).
