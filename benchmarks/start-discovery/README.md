# Static discovery of start and test commands

**Historical prototype.** The comparison below describes the 2026 experiment. For the current sources of commands
see [the four-source decision](../../docs/adr/2026-12-18-take-programmatic-commands-from-four-sources.md).
The retired launcher is preserved at `c3f116eca`.

## Question

Can a library that only reads files, and runs nothing, find how to start and test the modules of interest of a
project? And which of its sources earns a place: declarations, launchers, entry points in the code, framework
defaults?

## Component

The prototype in this folder: `discover(project, modules=())` in `discovery.py`, with `model.py`, `readers.py` and
`trees.py`. Nothing in `daodan/` uses it. Its design, and what it takes from Netlify Build Info and Railpack, is in
[Design the static start-discovery prototype after Netlify Build Info and Railpack](../../docs/adr/2026-12-05-design-static-start-discovery-after-netlify-build-info-and-railpack.md).
The modules of interest and their labels are those of [`box-context`](../box-context/README.md)
(`benchmarks/box-context/needed/`).

## Method

### Contract

`discover(project, modules=()) -> bytes` receives an immutable snapshot with `files() -> Iterable[str]` and
`read_text(path) -> str`; paths are relative POSIX and `.` is the root. `Module(folder, manifests=(),
technologies=(), runnable=False)` is an optional fact of the caller; `runnable=True` states a need the caller knows.

The result is UTF-8 JSON with `commands` and `gaps`, repeatable byte for byte: sorted keys and arrays, fixed
separators, one final LF.

- A command is identified by `(cwd, argv)` and has `kind` (`start` or `test`), `status`, `modules` and `provenance`;
  `port` and `surface` are left out when unknown or discordant, and a port always has a source in the project.
- Each provenance gives `source`, `file` and `line` (from 1). `source` is `declared`, `launcher`, `entry_point` or
  `framework_default`, in order of priority.
- `status` is `candidate` for declarations and launchers and `proposed` for entry points and defaults; `proposed`
  asks a person's confirmation before any start.
- A gap has `code` and `why`, and `module`, `file` and `line` where the evidence has them. Every runnable module
  without a start gets one. A dynamic reference that is not resolved stays a gap, never an invented argument.

The library reads only listed files. It starts no process, imports no analysed source, evaluates no configuration
or expression and uses neither network nor environment.

### Sources and readers

| Source | Reader |
| --- | --- |
| a · npm scripts | `json` for the data and tree-sitter JSON for positions; Daodan's Bash reader for the content. |
| a · `[project.scripts]` / `gui-scripts` | `tomllib`, the TOML grammar for positions, `importlib.metadata.EntryPoint` for the declared reference. |
| a · Makefile / justfile | tree-sitter grammars for Make and Just; only literal recipes (a dry run of GNU Make can evaluate `$(shell …)`). |
| a · Taskfile / Procfile | PyYAML nodes for the Taskfile, Honcho's in-memory reader for the Procfile (`task --dry` can run `sh` variables). |
| a · Dockerfile | the tree-sitter Containerfile grammar; an external command from `CMD` / `ENTRYPOINT` needs the image's context. |
| a · Compose | PyYAML nodes with positions, read literally; what needs resolution stays a gap. |
| a · Launch configurations / CI | a JSONC tree for VS Code; PyYAML nodes for the `run` steps of the CI with their `shell` and `working-directory`. Only local literal values. |
| b · Launchers | Daodan's Bash reader. |
| c · Entry points in the code | tree-sitter queries on the constructs Python, Java and Go define. Not implemented. |
| d · Defaults | the data cards of Netlify's framework catalogue, pinned by revision. Not implemented as a source. |

Format references: [npm](https://docs.npmjs.com/cli/npm-run/) · [Yarn](https://yarnpkg.com/cli/workspace) ·
[PyPA](https://packaging.python.org/en/latest/specifications/pyproject-toml/#entry-points) ·
[Make](https://www.gnu.org/software/make/manual/make.html#Shell-Function) ·
[Taskfile](https://taskfile.dev/docs/guide/running-tasks) ·
[Honcho](https://github.com/nickstenning/honcho/blob/main/honcho/environ.py) ·
[Compose](https://docs.docker.com/reference/cli/docker/compose/config/) ·
[VS Code](https://code.visualstudio.com/docs/debugtest/debugging-configuration) ·
[GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) ·
[Python](https://docs.python.org/3/library/__main__.html) · [Go](https://go.dev/ref/spec#Program_execution) ·
[Netlify Build Info](https://github.com/netlify/build/blob/main/packages/build-info/src/get-commands.ts) ·
[Railpack](https://railpack.com/reference/cli/).

### Prototype scope

| Source | What the prototype covers |
| --- | --- |
| a · npm | Invocations and aliases in Bash, declared workspaces, script globs, literal launchers, Node commands and documented wrappers (`cross-env`, `nodemon --exec`, `npm-run-all` globs through `wcmatch`). |
| a · Python | Packaging entry points of PEP 621, with TOML positions. |
| a · Compose and Dockerfile | Literal services and dependencies, local build context, published TCP ports in long and short syntax (the Docker SDK's parser, ranges not expanded). A lone `CMD` / `ENTRYPOINT` gives a gap on the image. |
| a · Make, Taskfile, Procfile | Literal recipes and commands. Just stays a gap. |
| a · Launch and CI | Literal Node configurations of VS Code and Bash or sh steps of GitHub Actions. CI expressions, GitLab, debugger variables and unresolved runtimes stay gaps. |
| b · Launchers | `.sh` files and references to launchers with a shebang, files without extension included. Batch and PowerShell give a platform gap. |
| c / d | The contract of `proposed` only. The catalogue recognises explicit invocations and produces no default. |

`framework-commands.json` is the mechanical projection of every `dev.command` in `src/frameworks/*.json` of
[`netlify/framework-info`](https://github.com/netlify/framework-info/tree/db4604fc35bcea5dfdb502571ba257ea17d877ca/src/frameworks)
at revision `db4604fc35bcea5dfdb502571ba257ea17d877ca`; the MIT licence is beside the data.

A dynamic `cd` stops the attribution that follows, inside a launcher too. A chain with evidence of both a test and
a start is classified as a test. The root of a monorepo is a launch directory, not evidence about the modules
started.

### Corpus and rerun

The corpus is the thirteen cases of `cases.CASES` in [`box-context/cases.py`](../box-context/cases.py), at the
commits of `examples/<case>/source.json`. `benchmark.py` takes the checkout and the static pre-map from `cases.py`;
the `runnable` facts it passes are a start of the pre-map or a framework on the module's card, inputs and not
labels. Each case is read twice, the second time with files and module facts in reverse order. The packages are
those of `requirements.txt`; `tree-sitter` is pinned to `0.26.1`, because `0.26.0` stops on the Makefile of
`otel-demo` ([upstream issue](https://github.com/tree-sitter/py-tree-sitter/issues/472)).

The original run checked the fixtures in [test_discovery.py](test_discovery.py) without network access.
[benchmark.py](benchmark.py) recorded raw outputs in `results/<case>.json` and times, counts, the byte check
and the check on `actual` in `results/measurement.json`.

The source comparison, in a container with the saved snapshots and the packages of `requirements.txt`:

```sh
python benchmarks/start-discovery/benchmark.py --work <work> --results <results> --saved-snapshots --ablate
python benchmarks/start-discovery/evaluate.py <work> --results <results> --out <comparison.json>
```

No GitHub Actions workflow runs this benchmark.

## Decision rule

1. The raw outputs of the thirteen cases are kept and scored against `box-context/needed/`. Counts and times alone
   describe the prototype, not its coverage.
2. A source enters the core only if it finds at least one expected command that no other source finds, in each of
   at least two projects. Exclusivity is measured by disabling one source at a time and repeating the same runs. A
   source with one project stays a gap.
3. Regression check on `actual`: among the candidates at the root there must be `yarn start:server-dev` and
   `yarn start:desktop`
   ([pinned manifest](https://github.com/actualbudget/actual/blob/9f046e7d638b0e775d678af3c15380fa43a2f3d3/package.json#L20)).
4. Two readings with files and facts reordered give the same bytes. The fixtures hold effects that would be seen if
   their text were run, and that stay absent.

## Result

Corpus, measured on Modal (Linux x86-64, Python 3.13, py-tree-sitter 0.26.1,
[run](https://modal.com/apps/alfio-caprino/main/ap-igeAHoymVxVCQl1p6t8GpO)). Results file:
[`results/measurement.json`](results/measurement.json), with one raw output per case beside it. The file records
neither the date of the run nor Daodan's commit.

| Parameter | Result |
| --- | --- |
| Cases completed, with identical JSON in both readings | 13 of 13 |
| Start candidates | 94: 93 declared, 1 launcher |
| Test candidates | 0 in the corpus |
| Gaps | 404 |
| Time of the discovery alone, per project | 3.5 to 439.2 ms, median 44.6 ms |

- `actual`: both root commands appear ([output](results/actual.json)).

Source comparison, measured on 2026-12-05 in a Linux container without network on the saved snapshots. Results
file: [`results/source-comparison.json`](results/source-comparison.json).

| Source disabled | Projects that lose an expected command | Rule 2 |
| --- | --- | --- |
| Declarations | `actual` (`yarn start:server-dev`), `tududi` (`npm start`) | passes |
| Launchers | `tududi` (`npm start`) | does not pass: 1 project of 2 |

- The prototype covers **2 of 33 modules with an expected start**, with 94 start candidates given (`starts_given`)
  and 48 of them stray (`starts_stray`), and **0 of 33 modules with an expected test**.
- Entry points in the code and framework defaults are not implemented as sources (`unimplemented` in the file).

## Limits

- The syntactic coverage is partial by design: see «Prototype scope».
- Starts that need a build stay uncovered.
- In `actual` the web part of `start:server-dev` goes through the launcher `bin/watch-browser`, whose directory is
  computed in the shell, and stays unresolved.
- The corpus has no test candidate; only the fixtures cover the test commands the prototype reads.
