# Task runners

A task runner is a tool that runs named commands a project file declares: the targets of a `Makefile`, the recipes of
a `justfile`, the tasks of a `Taskfile.yml`, of a `mise.toml`, or of Python script runners — Poe the Poet
(`[tool.poe.tasks]` in `pyproject.toml` and `poe_tasks.{toml,yaml,json}`), Hatch (`[tool.hatch.envs.*.scripts]` and
`hatch.toml`), PDM (`[tool.pdm.scripts]`), Taskipy (`[tool.taskipy.tasks]`) and Pipenv (`Pipfile` `[scripts]`). This
page states once what [GNU Make](../make.md), [Just](../just.md), [Task](../task.md) and [mise](../mise.md) share, and
how the Python-venv script runners differ. Each card keeps only its differences.

A task runner restores no dependencies and no analyzer of [step 5](../../../architecture/steps/05-link-calls.md)
reads its files. Make's second role, building C and C++ under Bear for the compilation database, belongs to
[C and C++](c-cpp.md).

The problems met with these tools, the rule that holds today and the tests to run when one changes are in the
[tool playbook](../../tool-playbook.md#ci-steps-apt-and-task-runners).

## How the family is recognised

The four model sources (`make`, `just`, `mise`, `task`) are not named in `daodan/data/build-tools.json`, so
[step 3](../../../architecture/steps/03-recognize-stack.md) does not gate them: they run on every project
(`premap/__init__.py`, `_chosen`). Each source finds its own files in the inventory by name and emits its listing command
in each folder that holds one (Just and Task once per file, see their cards); a project without such a file gets no
command.

## The model in step 4

Each runner is modelled by its own listing command, run in Daodan's container
([Take command nodes from the build tool first](../../../adr/2026-12-05-take-command-nodes-from-the-build-tool-first-and-read-files-statically-as-a-fallback.md),
[Run project code only in Daodan's container](../../../adr/2026-12-11-run-project-code-only-in-daodans-container.md)).

| Runner | Listing command | Module |
| --- | --- | --- |
| Make | `make -pnk --no-print-directory` | `premap/make.py` |
| Just | `just --justfile <name> --dump --dump-format json` | `premap/task_commands.py` |
| Task | `task --taskfile <name> --list-all --json` | `premap/task_commands.py` |
| mise | `mise tasks ls --json --hidden` | `premap/task_commands.py` |

- The commands are data (`{tool, argv, cwd, env, phase}`) that `container.run_commands` runs in one container over a
  copy of the project, in the folder of the file. They reach the network only through the run's proxy.
  The [pre-map copy](../../../architecture/services/secrets-and-masking.md#container-environment-protection-and-output-masking)
  uses placeholders, including for examples. Empty values, boolean words and numbers of up to five digits stay intact.
- Each listed task becomes a **command node** in the `command_files` facet of `premap.json`
  ([data model](../../../concepts/data-model.md)): `id` (`<invocation file>:<name>`), `by` (`tool`), `file` and `line`
  of its declaration, `root` (the folder it runs in), `call` (the argv, such as `["just", "build"]`), `runs` (its
  lines as written), `needs` (its dependencies) and `open` (what the text leaves unresolved).
- The listing decides names and invocations. The static reader of the same file supplies the recipe as written and
  the line where the listing omits them. A node is kept only when its declaration lies in the snapshot.
- A script longer than 8 KiB is staged as a file and run after its SHA-256 is checked
  ([Stage long command scripts as SHA-256 verified files](../../../adr/2026-12-11-stage-long-command-scripts-as-sha-256-verified-files.md)).

## The static fallback

`premap/command_nodes.py` reads the same files on the host and runs nothing. Its nodes carry `by: static`, resolve no
variable, parameter or include, and say so in `open` and in their gaps.

| File | Parser |
| --- | --- |
| Makefile | tree-sitter grammar `make` |
| justfile | tree-sitter grammar `just` |
| Taskfile | PyYAML nodes (`yaml.compose`), with a guard against an alias that repeats a list or a mapping |
| mise configuration | `tomllib`, with the tree-sitter grammar `toml` for the lines |
| Poe the Poet (`pyproject.toml`, `poe_tasks.{toml,yaml,json}`) | `tomllib` + tree-sitter `toml`, alias-guarded `yaml.compose`, or `json` + tree-sitter `json` (`premap/poe.py`) |
| Hatch (`pyproject.toml` `[tool.hatch.envs.*]`, `hatch.toml` `[envs.*]`) | `tomllib` + tree-sitter `toml` (`premap/python_scripts.py`) |
| PDM (`pyproject.toml` `[tool.pdm.scripts]`) | `tomllib` + tree-sitter `toml` (`premap/python_scripts.py`) |
| Taskipy (`pyproject.toml` `[tool.taskipy.*]`) | `tomllib` + tree-sitter `toml` (`premap/python_scripts.py`) |
| Pipenv (`Pipfile` `[scripts]`) | `tomllib` + tree-sitter `toml` (`premap/python_scripts.py`) |

**Example.** The shop defines `[tool.poe.tasks]` with `check = ["lint", "test"]` and `test = "pytest -q"`, and its CI
runs `uv run poe check` after `apt-get install -y tesseract-ocr`. Daodan reads the Poe tasks statically without running
Python on the host, follows `check` -> `test` -> `pytest`, attaches `tesseract-ocr` to the `pytest` suite, and runs any
selected `poe` command inside the Python virtual environment in step 7 (`preparation/python.py`).

A native listing replaces the static nodes of its file. The static nodes fill in where the listing is absent, partial
or cites a file that changed (`delegated_tasks/module_commands.py`, `_nodes`). Poe the Poet, Hatch, PDM, Taskipy and
Pipenv load or create a Python environment when listing commands and omit declaration line numbers, so their declarative
TOML/YAML/JSON tables are read statically by `premap/poe.py` and `premap/python_scripts.py`. Because Taskipy shares the
`task` executable name with Go Task (`Taskfile.yml`), Daodan routes `task <name>` to Taskipy only when `pyproject.toml`
declares `[tool.taskipy.tasks]` and skips unpacking Go Task onto `PATH` for Python-family modules (`preparation/task.py`).

## Who reads the command nodes

- The `commands` task ([AI touchpoints](../../../architecture/services/ai-touchpoints.md)) gives each module the
  native listings its files own as `CALL` lines: folder, argv, declaration and the first recipe line
  (`delegated_tasks/commands.py`, `_calls`).
- The `runnable` task reads the nodes through `module_commands._nodes`, native first, static as the fallback.

## Step 5

No analyzer reads a task runner's file. See [C and C++](c-cpp.md) for Make targets that compile C or C++.

## Step 7: running a task

A start, build or test whose runner is `make`, `just`, `task` or `mise` belongs to the family of that name
(`dynamic/runner.py`, `TASK_RUNNERS`; the tuple also holds `tox`, described in [tox](../tox.md)). The person chooses
what runs ([Verify only selected suites before application starts](../../../adr/2026-12-21-verify-only-selected-suites-before-application-starts.md)).

- **Preparation.** Just, Task and mise are unpacked onto `PATH` from the pins of `preparation.NEEDS`, the same pins
  step 4 uses. Make is the image's. Toolchains the project declares are installed by mise
  ([mise](../mise.md#project-toolchains)).
- **Execution.** The node's `call` runs in its `root` as written, under `timeout -k 30 900` for a build. A start runs
  under Daodan's driver, which waits up to 90 seconds for the port. A test has 900 seconds.
- What the recipe itself runs (a compiler, a package manager) is the recipe's: Daodan restores nothing for it.

The mechanics of the step are in [Run and observe](../../../architecture/steps/07-run-and-observe.md).

## Shared gaps

Kinds are defined in [Gap kinds](../../gap-kinds.md).

| Gap | When |
| --- | --- |
| `model_not_run` | the listing waits for a run in the container |
| `model_failed` | the listing exited with an error, or its output could not be read |
| `command_origin_missing` | a listed task is declared outside the inventory, or no declaration line is found; the file's listing is marked `partial` |
| `memory_limit_reached` | step 7: the kernel killed a process of a build, test or start |

## CPU and memory in the container

- **Step 4.** A listing runs no recipe and gets no jobs flag. Its container has no CPU limit and a memory limit of at
  least 2 GB, raised to what the host's free memory gives (`container.granted`). A listing the kernel kills is a
  `model_failed` gap that carries its exit status, and a second one on its folder whose cause names the memory
  limit of its run in GB.
- **Step 7.** The container takes the run's shape (`dynamic/runner.py`, `shape`): the memory the person set for the
  project with 4 CPUs, else `container.shape` of the host's free memory (up to 4 CPUs and 16 GB, 2.5 GB per CPU). The
  shape reaches the script as `DAODAN_CPUS`, and the script pins itself to that many CPUs with `taskset`. Daodan adds
  no `-j` or concurrency flag to `make`, `just`, `task` or `mise run`: a recipe that counts CPUs by affinity
  (`nproc`) sees the step's allowance, and one that counts the machine's CPUs can start more workers than the memory
  holds. What runs at once is the runner's own number, not a count of CPUs: `mise run` up to 8 tasks (`jobs`), `task`
  all the `deps` of a task, `just` all the dependencies of a `[parallel]` recipe, `make` one job unless `-j` is asked.
- **A kill for memory.** The script prints the cgroup's `oom_kill` count before and after each build, test and start.
  A step that ends with a higher count is a `memory_limit_reached` gap: it names the limit, the log, the CPUs the step
  had against those the machine shows, and the remedy (more memory for the project's containers).

The sizing rule is decided in
[Size project containers like a CI runner from free memory](../../../adr/2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md).
None of the four specialists declares `VERSION_RULES` or a parameter that receives the container's shape: the
runners start what the recipe says. The register of version rules is in
[Upstream gaps](../../../upstream-gaps.md#version-rules-how-they-are-maintained).

## Code

- [`daodan/core/premap/make.py`](../../../../daodan/core/premap/make.py),
  [`task_commands.py`](../../../../daodan/core/premap/task_commands.py): the model sources.
- [`daodan/core/premap/command_nodes.py`](../../../../daodan/core/premap/command_nodes.py),
  [`poe.py`](../../../../daodan/core/premap/poe.py),
  [`python_scripts.py`](../../../../daodan/core/premap/python_scripts.py): the static readers, Python task-runner
  CI expanders and the shape of a node.
- [`daodan/core/preparation/`](../../../../daodan/core/preparation/) (`make.py`, `just.py`, `task.py`, `mise.py`): the
  pins and what each runner needs in a container run.
- [`daodan/core/dynamic/runner.py`](../../../../daodan/core/dynamic/runner.py): families, the run's shape, the
  scripts and the memory gap.
- [`daodan/core/delegated_tasks/commands.py`](../../../../daodan/core/delegated_tasks/commands.py): the consumer of
  the native listings.
