# Take programmatic commands from four sources, and give launch files to the model as command nodes

- **Status:** Accepted
- **Date:** 2026-12-18

## Context

The owner's rule of 18 December 2026 names where a command found without a model may come from:

1. a build tool, a package manager or a toolchain, asked with its own commands, or its manifest;
2. a launch file (`.sh`, `.bat` and the like);
3. as an exception, the source, for a `main` or a GUI;
4. the CI.

Documentation and environment files go to the model with what these sources found. The model corrects, finds and
builds the rest, Kiri runs the plan, and its report goes back to the model until the commands hold. A command the
sources do not find is no defect of theirs.

A review of the 30 readers that state a command found every one on an admitted source, and three things missing:

- No reader read a launch file. A script was read only where a CI step or an npm script ran it
  (`premap/compose.py`).
- A Python file with a `main` was no command. Packaging metadata declares only the scripts a project installs
  (`premap/python_build.py`).
- A CI step became a test only where its program was a runner an observer declares (`mercury_ci._declared`,
  `test_runners.ALL_OBSERVED_RUNNERS`). A job that tests with another command (`python manage.py test`,
  `coverage run`, `cargo llvm-cov`) left no trace in the pre-map.

The reference corpus, written before this decision by reading each project's source, gives the measure. Of its 238
projects, 77 have a reference command declared in a `.sh` or `.bash` file (435 commands), and 78 run such a script.
34 run a Python file as a program (160 commands), and 2 declare a start in a `__main__.py`. 13 have a command
declared in a `.bat`, `.cmd` or `.ps1` file (50 commands).

## Decision

- **A command found without a model comes from the four sources of the owner's rule, and from no other.**
  Documentation and environment files go to the model with what the sources found. A command the sources do not find
  is no defect of theirs.
- **A launch file is a command node, never a start.** A start of the pre-map runs in Kiri without a model. Nothing in
  a script's name or text says that it starts the app: of the 24 scripts of the five pilot projects, the reference
  commands cite five. The script is a node of `premap/command_nodes.py` (`READERS`), which the command discovery
  task shows to the model (`module_commands._nodes`), and the model chooses.
- **Shell scripts.** A `.sh` or `.bash` file is one node, itself (`command_nodes._script`): `bash <path>` in the
  project's folder, the words its caller adds (`args`), and the lines that run when it starts, read from the bash
  grammar (`shell.run_lines`): a command of a function's body is left out. The folder is the measured one: of the 174
  reference commands that run a script of a subfolder, 121 run it from the project's folder, 38 from its own and 15
  from a module's.
- **Python programs.** A file with a top-level `if __name__ == "__main__":` is one node (`command_nodes._python`):
  `python <file>` in its own folder, with the lines of that block. A `__main__.py` is `python -m <package>` in the
  folder that holds the package, as Python runs a package. Read from the python grammar. JavaScript has no mark of a
  program in a source file: `scripts` and `bin` of `package.json` declare it, and they are already nodes.
- **In the model's text** (`module_graph.subgraph`, `module_graph.text`). A launch file is a node of its own unit, or
  of one it names, and no other's. It takes the room the declared commands leave, `SCRIPT_LINES` lines at most, and
  those with no room are named in one line, each by the id an item cites (`LAUNCH_ITEMS`). An item that names the node may add words (`args`),
  which the checker accepts for a node with open words (`module_commands._resolved`).
- **A CI job with no test the pre-map reads is marked, not reported.** A job Daodan runs whose shell steps run no
  test of the pre-map has `tests` false in the `ci_jobs` facet (`mercury_ci._ci_steps`, `_gitlab_steps`,
  `_workflows`), and the model reads `untested` beside its verdict (`module_commands._ci`). The reader does not guess
  which step tests.
- **The tables of `premap/npm_start.py` stay.** `BUILT_FIRST`, `NOT_STARTS` and `NEEDS_SUBCOMMAND` hold the tools'
  own command names, as the plugin tables of Gradle and Maven do. They give `needs_build` and the
  `no_start_command` gap, which the dynamic step and the App read, and Daodan runs without a model by default.

Decision rule for the model's part, written before the measure: on the pilot of `benchmarks/module-runtime` with
this change, an item that names a launch-file node runs its command (no exit code 127) in at least two of the five
projects, each in at least two of three repetitions of the larger model, and no project loses a start that was ready
or a suite that passed in the pilot run on the commit before it. Healthchecks is the case seen first: its CI tests
with `python manage.py test`, which no source stated. The nodes leave the model's text if the rule fails.

## Alternatives considered

- A start for every script: Kiri would run installers, release scripts and container entry points as the app.
- A start for the scripts with a known name (`run.sh`, `start.sh`): a rule on the shape of a case.
- A gap for each CI job with no test: 17 of the 20 Ubuntu jobs with shell steps of paperless-ngx (lint, build,
  release, deploy) would be gaps for one that matters.
- A reader for Windows launch files: Daodan's Ubuntu runs none of them, so a node would have no command. The model
  reads the file where it asks.
- A script with no suffix, told by its first line: it needs the text of every file of the project.
- Removing the tables of `npm_start.py`: `next start` would run with no build for whoever has no model.

## Consequences

- A script written for its own folder or a module's fails from the project's (53 of the 174 measured). The model then
  writes its own command and cites the script's line.
- A package inside another (`a/b/__main__.py`) is named by its own folder, `python -m b` in `a`.
- The command discovery task reads the text of every `.py` file to find the block; a file without the word
  `__main__` is not parsed.
- The instruction of the task grows by 86 characters and stays within the budget of rule M (6,814).
- The measure with a model ran on the pilot of 18 and 19 December 2026 and did not meet the rule. The text listed a
  launch file with no room by its path, where an item cites a node by its id; the list was corrected after the run.
  Whether the nodes leave the model's text or the rule is measured again is the owner's decision
  ([result](../../benchmarks/module-runtime/README.md)).

## Evidence

- [`tests/test_command_nodes.py`](../../tests/test_command_nodes.py),
  [`tests/test_planner_context.py`](../../tests/test_planner_context.py),
  [`tests/test_module_evidence.py`](../../tests/test_module_evidence.py)
- [`benchmarks/module-runtime/README.md`](../../benchmarks/module-runtime/README.md)
- [`docs/reference/reference-corpus.md`](../reference/reference-corpus.md)

## Related

- [Take command nodes from the build tool first, and read a file statically only as a fallback](2026-12-05-take-command-nodes-from-the-build-tool-first-and-read-files-statically-as-a-fallback.md)
- [Start a Cargo binary with the subcommand the project's own systemd service gives it](2026-12-24-start-a-cargo-binary-with-the-subcommand-its-systemd-service-gives.md)
- [Plan module commands with the model and resolve tool versions in preparation](2026-12-23-plan-module-commands-with-the-model-and-resolve-tool-versions-in-preparation.md)
- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
