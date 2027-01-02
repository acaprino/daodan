# Gap kinds

[← Gaps](../concepts/gaps.md) · [L4 · Tools and catalogs](../README.md#tools-and-catalogs) · [Upstream gaps →](../upstream-gaps.md)

Every identifier the code writes in the `kind` field of a gap, by the step or service that emits it. What a gap is,
its record and its classes are in [Gaps](../concepts/gaps.md); this page is the list.

## How the list is derived

The list holds what four searches find over `daodan/` (Python, and the scripts Daodan runs in a container: `.cjs`,
`.js`, `.mjs`, `.go`, `.cs`, `.kt`):

1. every literal after a `kind` key (`"kind": "..."`, `dict(kind='...')`, and `kind: '...'` in the scripts), kept when
   the record is appended to a list of gaps or returned as one;
2. every call of a function named `gap` or `Gap` with a literal first argument;
3. every `kind` given as a constant or a variable (`*_GAP_KIND`, `DEFERRED`, `WINDOW_GAP`, `FRONTIERS_GAP`,
   `_step_gaps`);
4. the tuples `pipeline.RUNTIME_GAPS` and `code_graph.HOLES`.

A `kind` that names something else (a node, an edge, a command, a unit such as `cargo-crate`) is left out. Some
records have [no identifier](#gaps-with-no-identifier), including certain flow gaps, the exception
`container.Gap`, and the cause an analyzer or an observer returns with the state `gap`.

The column *Remedy* is filled only where the code states one: as the record's `remedy`, or inside its `detail`
(`approval_required`, `image_port_missing`), or on the result that carries the gap (`observer-failed`).

## Before the pipeline: `list_files` and `read_code`

| Kind | Emitted by | Cause | Remedy |
| --- | --- | --- | --- |
| `file_name_not_utf8` | `daodan/core/file_inventory.py` | a file whose name is not UTF-8 is not inventoried | |
| `file_too_large` | `daodan/core/file_inventory.py`, `daodan/core/snapshot.py` | a file exceeds `MAX_FILE_BYTES`, at the inventory or at reading | |
| `file_unreadable` | `daodan/core/file_inventory.py`, `daodan/core/snapshot.py` | a file could not be read | |
| `directory_unreadable` | `daodan/core/file_inventory.py` | a folder could not be listed: its files are not inventoried | |

**Example.** The shop keeps a 25 MB `prices.json`, and Daodan reads files up to 20 MB. `file_too_large` names the
file, which is not in the map, so a search does not find it. The rest of the project is analysed as usual. Split the
file if you need it there.

## `recognize_stack`

| Kind | Emitted by | Cause | Remedy |
| --- | --- | --- | --- |
| `checker_failed` | `daodan/core/stack_recognition.py` | a checker (such as stack-analyser) did not give an answer; `detail` is its reason | |
| `evidence_without_technology` | `daodan/core/stack_recognition.py` | the checker gave evidence that names no technology (`count`) | |
| `evidence_outside_snapshot` | `daodan/core/stack_recognition.py` | evidence cites files the snapshot does not hold (`count`, `paths`) | |
| `evidence_malformed` | `daodan/core/stack_recognition.py` | evidence rows that cannot be read (`count`) | |
| `not_in_registry` | `daodan/core/stack_recognition.py` | a technology the checker names has no entry in the service registry | |
| `perimeter_entry_left_out` | `daodan/core/stack_recognition.py` | an `ignore` entry of the perimeter is refused and not given to the checker | |
| `signs_kept` | `daodan/core/technologies.py` | signs are kept from an earlier record instead of being found again (`sources`, `scans`) | |
| `host_values_unreadable` | `daodan/core/registry_hosts.py` | a file is too large to parse, or does not parse, when looking for host values | |
| `source_grammar_unavailable` | `daodan/core/registry_hosts.py` | the grammar of a file's language did not load | |
| `host_contract_missing` | `daodan/core/stack_recognition.py` | the checker's answer lacks the lists of the service addresses it read | |
| `override_unresolved` | `daodan/core/mercury.py` | a rule of `overrides` or `resolutions` is read and no release is linked to it. npm refuses the field, the rule asks for no release of a registry, the lockfile is missing, older than the rules or without what ties them, npm's reading took too long, or the rules or their npm lockfile do not fit in the room that all the lockfiles share | by cause, in `OVERRIDE_GAPS` |
| `override_inactive` | `daodan/core/mercury.py` | rules that change nothing: no package manager with a lockfile in the folder reads that field, or its lockfile does not list them | move them to the field that the package manager reads, or install again |
| `lock_format_unsupported` | `daodan/core/mercury.py` | a `pnpm-lock.yaml` or a `bun.lock` in a newer format, such as pnpm's 13.0: its releases are listed without what asks for them | `pnpm why <package>`, or the same command of the package manager |
| `model_partial` | `daodan/core/mercury.py` | Mercury did not read a manifest or a lockfile whole (`path`, and the reason in `detail`): a damaged file, an entry that the format does not allow, a version that no reader knows of any other lockfile, `bun.lockb`, or packages that come from Git. What was read stays, and the dependency check is incomplete | |
| `lockfile_unreadable` | `daodan/core/stack_recognition.py` | a lockfile was not read whole (`path`, and `reason`: `invalid`, `parser`, `too-large` or `unreadable`). `too-large` is a file that OSV-SCALIBR reads and is over 4 MiB (1 MiB for `Pipfile.lock`), or any lockfile that does not fit in the 200,000 rows and 12 MiB that they all share. The releases it gave stay, and the dependency check is incomplete. In a plain text lockfile, such as `Gemfile.lock`, only the marks of a merge are noticed | |

**Example.** Last week the checker, the tool that recognises technologies, found PostgreSQL in `docker-compose.yml`.
Today it stops with an error, which is `checker_failed`. The map still shows PostgreSQL, taken from last week's scan,
and `signs_kept` says so. A technology added since then is missing until the checker works again.

**Example.** The shop's `package.json` overrides `color` with 2 and its lockfile was written before. `override_unresolved`
says so and asks to install again. The `color` of the lockfile stays in the map, without a link to the rule.

**Example.** A merge left its `<<<<<<<` marks in the shop's `poetry.lock`. `lockfile_unreadable` names the file with the
reason `invalid`. The packages that `pyproject.toml` asks for stay in the inventory, without the exact versions.

**Example.** The shop's `uv.lock` says `version = 2`. `model_partial` names the file, its releases are in the map without
their groups, and the dependency check is incomplete. Lock the project with a uv that writes `version = 1`, or wait for a
Daodan that reads the new one.

## `find_modules`

### Build units and the module graph

| Kind | Emitted by | Cause | Remedy |
| --- | --- | --- | --- |
| `manifest_unreadable` | `daodan/core/build_units.py` | a build manifest could not be parsed | check the syntax and the parser for that format |
| `directory_missing` | `daodan/core/build_units.py`, `daodan/core/module_derive.py` | a unit's folder is not in the inventory | include the unit's folder and rescan |
| `manifest_partial` | `daodan/core/build_units.py`, `daodan/core/premap/jvm_files.py`, `daodan/core/premap/python_build.py`, `daodan/core/premap/dotnet.py`, `daodan/core/premap/requirements.py`, `daodan/core/premap/nextest.py` | a computed declaration needs evaluation, a value of `.config/nextest.toml` has a type nextest refuses and is left out (cause `profile not read`), a manifest lacks a suitable grammar, a `setup.cfg` option takes its requirements from another file, the entry points of a `setup.cfg` (a `file:` reference) or of a `setup()` call (a computed value) are not read (cause `entry points not read`), a NuGet package source names an environment variable (cause `package source not read`), a Gradle dependency is inside a condition or a loop, a Gradle script is applied from outside the project, or a requirements file includes (`-r`) one the snapshot does not hold (cause `include not read`) | check the named declaration or file with its build tool; for a Gradle dependency, declare it as a literal coordinate or a `libs` catalog entry; for entry points, declare the programs literally or in `pyproject.toml` (`[project.scripts]`); for a package source, write its URL in the `nuget.config`; for an include, keep the file in the project or correct its path |
| `member_missing` | `daodan/core/module_derive.py` | a workspace member, or a member of a declared module, is not in the inventory, or a model workspace member has no unit of its build tool; a member given as an address is "outside the project", without its text | check the member path and the build tool's output |
| `evidence_missing` | `daodan/core/module_derive.py` | a declared or proposed module cites no evidence, or evidence that does not resolve | |
| `modules_unreadable` | `daodan/core/module_derive.py` | `codebase-modules.json` could not be read | |
| `proposal_superseded` | `daodan/core/module_derive.py` | a proposed module has the name of a declared one | |
| `ownership_ambiguous` | `daodan/core/module_derive.py` | two units in one folder hold its files at the same depth | |
| `dependency_ambiguous` | `daodan/core/module_derive.py` | several build units match a dependency | |
| `dependency_unresolved` | `daodan/core/module_derive.py`, `daodan/core/premap/dotnet.py`, `daodan/core/premap/requirements.py` | a local dependency or project reference names a place with no build unit, or a model unit's dependency matches none or several units; for a requirements file, the detail names the line and not its text; an address given as a path is "outside the project", without its text | check the dependency's path or project reference, include the project it names, and read the build tool's diagnostics |
| `calls_unavailable` | `daodan/core/module_derive.py` | the call edges between modules could not be derived | |

**Example.** The server's `pyproject.toml` lists `api` and `legacy` as parts of one uv workspace, and somebody deleted
the folder `legacy`. The map shows `api`, and `member_missing` names the folder that is not there. Remove the old name
from the list, or bring the folder back.

**Example.** The shop's `pubspec.yaml` asks for `till` with `path: https://shop:secret@git.example.test/till`, where `git:`
was meant. `dependency_unresolved` says "till -> outside the project: no build unit there". The address and its password are
in no file of the map. The same address in a list of workspace members is `member_missing`: "workspace member outside the
project: not a project-relative path".

**Example.** The shop's `pyproject.toml` says `till = "https://shop:secret@git.example.test/till"` under Poetry's
dependencies, where `{git = "…"}` was meant. The map shows `till` with no version, and the address is in none of its files.

### The pre-map

Emitted by `daodan/core/premap/__init__.py` where no file is named, else by the source under `daodan/core/premap/`.
A source's gap that states no remedy takes the one `_REMEDIES` (`premap/__init__.py`) gives its kind, with its
`detail` as `cause`.

| Kind | Emitted by | Cause | Remedy |
| --- | --- | --- | --- |
| `model_not_run` | `__init__.py` | a source's commands await a container run: a scan without a runner deferred them (cause `deferred`; also for the sources of `daodan/core/entry_points/`), or no container engine answered (the engine's cause) | complete the scan with the container enabled (deferred), or the engine's remedy |
| `model_unit_missing` | `module_graph.py` | the selected model supplied no unit or workspace for a manifest, or the source was skipped; a failure the source named at that file or its folder is the gap instead, and so, while the source has not run, is a `manifest_unreadable` of any source at that very file; there is none where the source answers that no unit belongs in that folder (`covers`) | by the source's state: read its output (it ran), check that the file is in the snapshot (nothing to run), complete the scan in the container (not run), complete it and check the build tool's diagnostics (failed or unavailable), check the stack record (not selected) |
| `source_unavailable` | `__init__.py`, `compose.py` | a source cannot run here (a missing dependency such as PyYAML) | what to install |
| `source_failed` | `__init__.py` | a source raised an error | inspect the error and retry the scan |
| `model_failed` | most sources (`npm.py`, `cargo.py`, `gradle.py`, `maven.py`, `go.py`, `cmake.py`, `compose.py`, `dockerfile.py`, `mercury_ci.py`, `mercury_yarn.py` and the others) | a build tool's or framework's model command failed; for `cmake.py`, `installed` lists the system packages Daodan installed before the last try; inside the root of a suite whose CI job installs system packages (an installation only offered does not count), `__init__.py` adds the `packages` the pre-map ran without, and cause `system prerequisites not applied` when the source gave none; `__init__.py` adds one for a command its run's memory limit killed (exit 137 outside `timeout`, or no exit status: where the kill ended the run's shell, the first command without one), cause `killed at the memory limit of its run (N GB)` | check the pre-map tool diagnostics and rerun the model in the container; for a command killed at the memory limit: free memory on this machine and analyze again, or, where the run had the most a pre-map run gets (16 GB, `container.MEMORY`), nothing on this machine helps: the tool needs more |
| `image_build_unstated` | `dockerfile.py` | no Compose service or CI step builds a Dockerfile, and its folder as the context lacks a source of its COPY or ADD: no start | state the build (context and arguments) in a Compose file or a CI step |
| `model_partial` | `angular_workspace.py`, `autotools.py`, `bazel.py`, `cargo.py`, `cmake.py`, `compose.py`, `dockerfile.py`, `go.py`, `gradle.py`, `lerna.py`, `make.py`, `maven.py`, `meson.py`, `npm.py`, `nx.py`, `mercury_ci.py`, `profiles.py`, `sbt.py`, `tsc.py`, `zig.py` | the model command answered in part; for `meson.py`, `installed` lists the system packages Daodan installed before the last try; for `compose.py`, also a missing `env_file` whose only example the secret check withholds, so Compose reads no copy; for `maven.py`, also an imported BOM that is in force only at another release than the POM writes, with both; for `dockerfile.py`, also a CI build with a word the shell or the CI computes that Buildx fails on or places in the target or an argument, or one in a folder the CI computes or outside the checkout, which is not read; for `mercury_ci.py`, also a service of a CI job it does not place on an Ubuntu runner (a `container:` job, an unresolved condition or runner, a GitLab job with `rules`, `only`, `except` or `when`), which does not start, and a job that installs APT packages no installation bound to a suite chooses and runs no command Daodan reads as a test runner, and a CI step that installs APT packages in a form Daodan does not prepare (after another command of the tests' step, or with a condition, a redirection or a computed word); for `sbt.py`, the projects `sbt projects` lists that a failing `show` does not show; for `compose.py` and `profiles.py`, also a service or a container whose image is no valid reference, as one with a user and a password in front of its registry; a CI file's `model_partial` does not make the security report partial | check the missing model inputs and rerun the tool in the container, or follow the source's own remedy; write a valid image reference, without a user or a password |
| `not_executed` | `__init__.py`, `make.py`, `npm_lock.py`, `autotools.py`, `python_build.py`, `daodan/core/build_units.py` | a build script, install script, makefile or build backend is not run or read: what it generates is unknown | where the source states one: declare the metadata, name or package folders statically (`pyproject.toml`, `setup.cfg`, a literal `setup()` argument), or include the Autoconf input and run Autotools in the container |
| `no_analyzer` | `__init__.py` | files of a language no analyzer lists | |
| `code_outside_units` | `__init__.py` | files of a language that no unit able to index it holds | |
| `superseded` | `__init__.py` | a unit another source answers for without it | |
| `attributes_unread` | `__init__.py` | exclusions of the inventory that could not be read | |
| `command_origin_missing` | `ant.py`, `compose.py`, `make.py`, `nx.py`, `task_commands.py` | a command's origin is outside the inventory or cannot be located | keep the declaring file inside the project and in the snapshot; a generated command has no line to cite |
| `compose_not_read` | `compose.py`, `mercury_ci.py`, `module_graph.py` | a Compose file is invalid, or is started where Daodan does not read it | where the source states one: name the Compose command directly in the CI step |
| `include_not_read` | `mercury_ci.py` | a CI file includes another that Daodan does not read | |
| `ci_not_read` | `mercury_ci_files.py` | a file has the name of a CI service Daodan does not read | check its commands and services by hand |
| `reference_not_found` | `mercury_ci.py` | a CI job references something that is not there | |
| `config_outside_units` | `tsc.py` | a `tsconfig` with no unit above it | declare the package that holds it: a `package.json`, `deno.json` or `project.json` in its folder or above |
| `toolchain_undeclared` | `gradle.py`, `jvm_files.py`, `project_files.py` | a toolchain version is a property or value the manifest does not define, a Gradle build's Java version with no `gradle/gradle-daemon-jvm.properties` until Gradle's model configures the build, a directive or constraint Daodan cannot read, or an Android SDK version Gradle's model does not give | the source's own: declare the version as a literal, or the property it references, in a field the tool reads (for Swift, the first-line `// swift-tools-version:` directive); declare the daemon JVM version or run the Gradle model in the container; set an Android value to a level or version the SDK manager installs |
| `profile_mechanism_not_supported` | `profiles.py` | files declare profiles by a mechanism Daodan does not read | |
| `override_inactive` | `npm_lock.py` | rules of `overrides` or `resolutions` that change nothing: the package manager of the folder does not read that field, or the project asks for an npm older than 8.3 | move them to the field that the package manager reads, ask for npm 8.3 or later, or delete them |
| `lock_format_unsupported` | `npm_lock.py` | an npm lockfile of version 1 has no table of places, or a project that asks for npm 12 has an `npm-shrinkwrap.json`, which npm 12 does not read, and no `package-lock.json` | write the lockfile again with npm 7 or later; rename the file to `package-lock.json`, or ask for npm 11 |
| `manifest_unreadable` | `gitmodules.py` | the Git config syntax tree is unavailable or a submodule has no readable literal path | check the grammar and each submodule's `path` in `.gitmodules` |
| `manifest_unreadable` | `cmake.py`, `jvm_files.py`, `mercury_manifests.py`, `nextest.py`, `npm_lock.py`, `project_files.py`, `python_build.py`, `python_tests.py`, `requirements.py`, `shell.py` | a file the source reads does not parse (a `CMakePresets.json`, a pom, a lockfile, a script), or, for `requirements.py`, a `.in` file is a link or cannot be read, or pip refuses a line, which the gap gives by its number, or, for `mercury_manifests.py`, a Dockerfile that BuildKit refuses, such as `FROM node:22 build` without `AS`, or the template of one | check the file's syntax; keep the file itself in the project, not a link; write a `FROM` as BuildKit takes it (a template needs none) |
| `submodule_absent` | `gitmodules.py` | a Git submodule is missing or empty | check out the submodule and rescan |
| `submodule_outside_project` | `gitmodules.py` | a submodule points to the project root, outside the project or through a link | use a relative folder inside the project |
| `no_start_command` | `npm_start.py`, `daodan/core/dynamic/app.py` | a script starts nothing, or no start command was found | `npm_start.py`'s: declare a `dev` or `start` script that starts the app, or state the folder's start command in the App |
| `build_command_missing` | `npm_start.py` | a start reads compiled output and the package declares no `build` script | declare a `build` script that writes what the start reads |
| `shell_grammar_unavailable` | `shell.py` | the Bash grammar could not read package scripts | restore the bundled grammar and scan again |
| `deno_specifier_unread` | `daodan/core/build_units.py` | JSON gives the alias but cannot parse Deno's `npm:`, `jsr:` and URL specifiers: their packages and versions are not stated | check the import mapping in `deno.json`, `deno.jsonc` or the import map |
| `tests_not_declared` | `npm_tests.py` | only scripts other than `test` start a test runner, in a watch mode or waiting for a debugger | |
| `tests_run_elsewhere` | `turbo.py`, `nx.py` | a package script whose suites a Turborepo or Nx task run runs (a package's `test` script that a Turborepo task with dependencies runs, or that an Nx `test` target with a `dependsOn` runs (`nx:run-script`, `script: test`), a root script whose only command is a Turborepo run that Turborepo says runs only those tasks and what they depend on, with no arguments (`cliArguments`)): step 7 does not run it again, unless it starts Playwright or Bun, which step 7 prepares for the script alone | |
| `test_script_placeholder` | `npm_tests.py` | the test script runs no suite | |
| `no_tests` | `cmake.py`, `meson.py`, and the observers of step 7 | the build tool registers no test | |
| `choice` | `cmake.py` | a choice the configure made, said with the command | |
| `restore_failed` | `cmake.py`, `daodan/core/preparation/`, `daodan/core/docker_build.py`, `daodan/core/indexers/python.py` | a restore of dependencies failed, or installed only the requirements file its detail names | |
| `jdk_from_build_error` | `daodan/core/container_runner.py`, `daodan/core/preparation/jvm.py` | the build named a JDK in its error and ran again on it, or that second run did not happen | |

**Example.** To list the packages of the web app, Daodan runs npm in its container. `model_not_run` means that npm
never started, for example because the container is off, and says nothing about your project. `model_failed` means
that npm ran and gave no usable answer. Read the error that the gap quotes first.

**Example.** The web app's one test script is `test:watch`, which runs `jest --watch`: it waits for changes and never
ends. Daodan does not run it, and `tests_not_declared` names it. The tests are there, and the map has no calls seen in
them. Add a script that runs them once.

### Preparation of the environment

| Kind | Emitted by | Cause | Remedy |
| --- | --- | --- | --- |
| `toolchain_unavailable` | `daodan/core/preparation/__init__.py`, `daodan/core/preparation/jvm.py` | a stated tool version has no installer, is a range no resolver reads or no release satisfies, is an image's tag that names no release, or conflicts with another | |
| `generation_failed` | `daodan/core/preparation/__init__.py` | a generation step of the preparation failed | |
| `vcs_not_installed` | `daodan/core/preparation/__init__.py` | installed without the VCS requirements the project declares | |
| `host_unreachable` | `daodan/core/preparation/__init__.py` | an allowed host could not be reached during a restore | |
| `local_dependency_refused` | `daodan/core/preparation/base.py` | a local dependency lies outside the copy: the restore does not run | |
| `lifecycle_scripts_not_run` | `daodan/core/preparation/node.py` | Bun has no rebuild: lifecycle scripts were not run | |
| `malicious_dependency_refused` | `daodan/security/preflight.py` | the npm lockfile selects a release that an advisory names as malware: that root is not installed ([example](../architecture/services/security.md#before-an-npm-restore)) | replace the release and refresh the snapshot |
| `dependency_check_unavailable` | `daodan/security/preflight.py`, `daodan/core/preparation/node.py` | the releases of an npm lockfile could not be compared with the malware advisories; `reason_code` says why and the restore goes on | what the reason asks |
| `not_reproduced` | `daodan/core/docker_build.py` | an instruction of a Dockerfile is not reproduced in the preparation | |
| `system_package_unavailable` | `daodan/core/preparation/pkgconfig.py`, `daodan/core/preparation/configure_packages.py` | a build or a test that stopped asked pkg-config for a module the image lacks, and the detail names the Ubuntu package that ships it; or a configure of CMake or Meson that stopped looked for a name that several Ubuntu packages ship, and the detail names them | install the package the detail names, or state it in the CI's steps |
| `system_packages_failed` | `daodan/core/container_runner.py`, `daodan/core/preparation/configure_packages.py`, `daodan/core/indexers/clang.py` | the second run of a configure, which installs the system packages it lacks, did not end or lost its vcpkg or Conan restore, and the first answer stays; or APT did not install a package the configure still asks for, which the detail names; or APT did not install them again for the index of step 5, which ran without them ([rule](build-tools/cmake.md#system-packages-the-configure-lacks)) | read the cause in the detail and analyze again |

**Example.** Line 3 of `api/requirements.txt` asks for `../../widget`, a folder outside the project. The container gets no
copy of it, so Daodan installs none of the packages of `api`, and `local_dependency_refused` names the file and the line.
Move the folder into the project and correct the path. A folder missing inside the project is `dependency_unresolved`
instead.

### Delegated tasks

Emitted through `delegated_tasks.gap` (`daodan/core/delegated_tasks/`). `graph_consolidation.py` uses
`box_engine_failed`, `box_prompt_withheld`, `box_answer_malformed` and `box_item_malformed` for the model calls of
Steps 6 and 8, with the request's name first (`flow_cards: …`).

| Kind | Emitted by | Cause | Remedy |
| --- | --- | --- | --- |
| `box_engine_unavailable` | `__init__.py` | no engine is set for the task | set `DAODAN_TASK_<NAME>` or `DAODAN_TASK` ([Configuration](configuration.md)) |
| `box_setting_invalid` | `__init__.py` | the task's setting is not a JSON object with its engine | |
| `box_engine_failed` | `__init__.py` | the engine failed, Mukade said the answer was cut (`truncated`), or the run was cancelled | after two failures: retry later |
| `box_input_malformed` | `__init__.py` | what Daodan prepared for the task does not fit its schema, so nothing was asked | |
| `box_prompt_withheld` | `__init__.py` | the prompt could not be masked, so it was not sent | |
| `box_answer_malformed` | `__init__.py` | the answer is not the JSON object of the schema | |
| `box_item_malformed` | `__init__.py` | one item of the answer is dropped | |
| `box_evidence_partial` | `commands.py`, `module_commands.py` | the task read only part of the evidence; `module_commands` names what a unit's text does not give, with why, every name in one gap or more: a file past a call's characters, a CI file or job past the CI's, an unreadable CI file, a node, a FOUND fact, a BASE line, a SERVICES name or a listed file past its list's limit; the base plan's items of a unit not asked, and a base plan that is no list of plan items | |
| `box_places_unchecked` | `commands.py` | no project was given, so no place the answer cites is checked | give the project's folder |
| `box_commands_dropped` | `commands.py`, `module_commands.py` | commands of the answer, or items of a unit's plan (`module_commands`), fail the checks and are dropped | |
| `box_read_dropped` | `module_commands.py` | a file the task asked to read was not given | |
| `box_runnable_failed`, `box_compose_services_failed` | `pipeline/__init__.py` | a question of step 4 stopped with an error, named in the gap; the modules stay as the tools found them | |
| `box_modules_dropped` | `runnable.py`, `compose_services.py` | an answer for a unit or a Compose service that does not exist or is answered twice; the answer on a service names a module that does not exist, or gives one to somebody else's product | none: the next run asks again only where something is left without an answer (`box_modules_unanswered`) |
| `box_module_inconsistent` | `runnable.py` | an answer breaks the classification constraints, or says `runnable: false` with no classification; the module stays in the plan | |
| `box_modules_unanswered` | `runnable.py`, `compose_services.py`, `commands.py`, `module_commands.py` | units, or Compose services, left without an answer | none: the next run asks the task again |
| `box_hosts_dropped` | `hosts.py` | an answer cites an address twice or one that was not asked | |
| `box_hosts_unanswered` | `hosts.py` | addresses left without an answer | |
| `box_stack_review_dropped` | `stack_review.py` | an answer cites another question's site, cites a site twice, repeats a question or lacks the sites its decision needs; `detail` names which | |
| `box_stack_review_unanswered` | `stack_review.py` | questions asked and given no answer | ask again: the next request retries them |
| `box_stack_review_questions_skipped` | `stack_review.py` | questions left out by the budget (4 calls of 12,000 characters) | |
| `box_stack_review_modules_skipped` | `stack_review.py` | modules whose questions were not asked, the budget's calls spent | |
| `box_stack_review_stale` | `stack_review.py` | assignments that rest only on signs kept from an earlier scan, so not reviewed | run `find_modules` again |

**Example.** The model proposes `npm run demo` and cites line 1 of the README, which holds only the title. Daodan
reads that line, does not find the command and drops it. `box_commands_dropped` says which command and why. The
commands whose citation holds stay in the list.

### The UI model

| Kind | Emitted by | Cause | Remedy |
| --- | --- | --- | --- |
| `ui_model_unavailable` | `daodan/ui/__init__.py` | no UI model is configured: detection is a stub | set start commands in the project's commands list |
| `ui_runtime_error` | `daodan/core/ui_context.py` | the configured model or `llama-server` could not be prepared | verify the `DAODAN_UI_*` settings |
| `ui_model_error` | `daodan/ui/remote_model.py`, `daodan/core/ui_context.py` | the model did not answer, its answer was cut, or the prompt could not be masked | by cause: run `daodan secrets check` and `daodan secrets build` for the masking, or check Mukade and the model's server |
| `ui_model_malformed` | `daodan/ui/remote_model.py` | the answer, a target or a gap of the answer is not valid | |
| `ui_command_rejected` | `daodan/ui/__init__.py`, `daodan/ui/remote_model.py` | a start command the model proposed cannot be built or fails the checks; its interface stays | verify or enter the start command in the App |

**Example.** The shop has a web page and you have set no UI model. `ui_model_unavailable` says that no model looked
for interfaces, not that the shop has none. The start that `web/package.json` declares, `npm run dev`, is still
offered. A start that no file declares is missing until you state it in the App.

A gap the UI model itself returns keeps the `kind` the model wrote (`daodan/ui/remote_model.py`): those are not fixed by
code. A gap in the answer of the `commands` task is `{kind, why}`, where `kind` is `starts` or `tests`: what the task
could not find, not an identifier of this list (`daodan/core/delegated_tasks/commands.py`).

## `find_entry_points`

| Kind | Emitted by | Cause | Remedy |
| --- | --- | --- | --- |
| `model_failed`, `model_partial` | `daodan/core/entry_points/` (`angular.py`, `astro.py`, `nextjs.py`, `nuxt.py`, `react_router.py`, `sveltekit.py`, `noir.py`) | the framework's own command failed, or answered in part | |
| `outside_snapshot` | `angular.py`, `nextjs.py`, `nuxt.py`, `react_router.py`, `sveltekit.py`, `noir.py` | the tool names a file the snapshot does not hold | |
| `noir_unavailable` | `daodan/core/entry_points/noir.py` | the record of the entry points holds no Noir run or cannot be read; a run of Noir that fails is `source_failed` | refresh the entry points in Daodan's container |
| `declared_entries_unavailable` | `daodan/core/entry_points/flow_entries.py` | the pre-map's declared entries could not be read | refresh the pre-map for this snapshot |
| `address_sites_unread` | [`address_sites.py`](../architecture/steps/06-find-entry-points.md#candidate-addresses) | missing reader, unavailable or changed source, incomplete syntax or failed secret check. One gap for each cause, with the number of files in `count` and the first five in `paths` | |
| `file_unreadable`, `file_too_large`, `file_name_not_utf8` | `address_sites.py` | the files the inventory left out, whose addresses are not read either. One gap for each kind, with `count` and `paths` as above. A file alone keeps its own gap, which says why | |
| `address_snapshot_missing` | `address_sites.py` | inventory only or obsolete semantic resolver | refresh the snapshot |
| `address_record_too_large` | `address_sites.py` | address record exceeds the byte limit, route discovery remains available | analyze a smaller project |

**Example.** One page of the web app is written in `page.mdx`, a format Daodan does not read. Next.js lists the page with
its file. That page is missing from the entry points, and `model_partial` gives its address and file. If the file were
missing from the snapshot (a folder the project ignores), the gap would be `outside_snapshot`. Look at both by hand.

**Example.** The shop has `app/orders/page.tsx` and `pages/orders.tsx`. Both answer `/orders`, and `next build` stops there.
Daodan gives no row for `/orders` and one `model_partial` with the two files. Delete one of them.

## `link_calls`

| Kind | Emitted by | Cause | Remedy |
| --- | --- | --- | --- |
| `language_not_indexed` | `daodan/core/engine_pass.py` | the index of one language failed and the same analyzer indexed another; when none is indexed the gap is `no-graph` | |
| `build_not_indexed` | `daodan/core/engine_pass.py`, `daodan/core/analyzer_strategy.py`, `daodan/core/indexers/go.py` | one build of a language gave no index (`state`), or one that did not end, did not come back whole or cannot be read, while another did | |
| `time_limit_reached` | `daodan/core/container.py` | a container of the analyzer was cut off at its time limit, or not started because the analyzer's [time](../architecture/steps/05-link-calls.md#time-and-phases) was spent. What had ended before it is kept | `<log>` says what was under way. A new analysis tries again |
| `scip_records_withheld` | `daodan/core/container.py` | [Protected SCIP records](../adr/2027-01-01-keep-only-complete-safe-scip-records.md) were omitted | Treat coverage as partial |
| `build_edited` | `daodan/core/indexers/jvm.py`, `daodan/core/indexers/typescript.py` | the index ran on a build changed from the one declared | |
| `build_input_missing` | `daodan/core/indexers/jvm.py` | the build stopped without a file kept out of the repository | |
| `jdk_unsupported` | `daodan/core/indexers/java.py` | the build states a Java older than the indexer's compiler plugin runs on | |
| `implementations_both_ways` | `daodan/core/indexers/java.py` | implementations are read both ways, so a call may also name parent and sibling methods | |
| `build_failed` | `daodan/core/indexers/` (`clang.py`, `jvm.py`, `kotlin.py`) | a build step exited with an error, or the second run on another JDK gave nothing and the first run's index is kept | |
| `analysis_failed` | `daodan/core/indexers/` (`clang.py`, `components.py`, `css.py`, `java.py`, `kotlin.py`) | a program that adds to the index ended with an error, did not end, or left no whole answer. `detail` names it and its cause | |
| `workspace_failure` | `daodan/core/indexers/csharp.py` | the C# workspace reported a failure for a project | |
| `restore_failed`, `python_unavailable`, `manifest_unread` | `daodan/core/indexers/python.py` | a package was not installed, the stated Python is not available, or a manifest is not read for the environment | |
| `library_types_unread` | `daodan/core/indexers/python.py` | scip-python did not end the types of one file, or ended with an error, and indexed the project without the type stubs of its packages ([example](build-tools/families/python.md#the-index-step-5)) | |
| `checker_not_run` | `daodan/core/indexers/runtime.py`, for Pyright and for TypeScript's checker | the pass that gives the cause of an unnamed member did not end well. The index stands | |
| `build_script_failed`, `build_scripts_not_run`, `proc_macro_not_built`, `proc_macros_not_expanded` | `daodan/core/indexers/rust.py` | a build script or procedural macro did not build or run | |
| `alias_ambiguous`, `config_not_generated`, `manifest_unreadable` | `daodan/core/indexers/typescript.py` | a path alias has several targets, a `tsconfig` extends a file nothing wrote, or TypeScript finds an error in a `tsconfig`. `detail` has its words | |
| `component_import_unresolved` | `daodan/core/indexers/components.py` | imports of a `.vue` component that TypeScript resolves to nothing | |

**Example.** The repository holds two Java programs, and one of them does not compile. `build_not_indexed` names it:
of its calls the map has only the simplest, which need no compiler, and the other program is mapped as usual. Fix that
build, then analyse again. If neither compiled, the gap would be [`no-graph`](#assemble_graph).

**Example.** The shop has three makefiles: cart, till and stock. cart is indexed, then till's build takes the rest of
the time. `time_limit_reached` says which container was cut. The map keeps cart's calls, C is `partial`, and
`build_not_indexed` says that till was not finished and stock not reached.

**Example.** The shop has `shop.css` and `cart.scss`, and the Sass engine gives no answer. The map keeps the links of
`shop.css`, and `analysis_failed` names `css_sass.js` and why. A missing brace in `shop.css` is no such gap: the parser
did answer, and the file is listed with its error.

The states `not-cmake` and `no-database` of `daodan/core/indexers/clang.py` are the `kind` of a build that is not
indexed; they reach the person as `build_not_indexed`.

### Hole classes

A hole is a call or a read no engine answers. `code_graph.HOLES` (`daodan/core/code_graph.py`) is the set of classes that
have no callee name:

| Class | Cause |
| --- | --- |
| `no-position` | the reference has no position in the file |
| `no-document` | the index holds no document for the file |
| `no-occurrence` | the index names nothing at the position |
| `dangling-local` | a local symbol with no definition |
| `undefined-project-symbol` | a symbol of the project the index does not define |
| `cycle` | the definitions lead back to the symbol |
| `call-result` | the callee is the result of a call, `f(x)(y)` |
| `element` | the callee is an element, `handlers[i]()` |
| `computed-callee` | the callee is another computed value |
| `super-call` | `super(...)` with no constructor named by the index |
| `dynamic-import` | `import(x)` |

**Example.** `pickHandler(kind)(order)` holds two calls. The first has a name, `pickHandler`, and gets its link.
The second calls whatever the first gives back, so there is no name to look up, and it is a hole of class
`call-result`. [Gaps](../concepts/gaps.md#gap-and-hole) shows the class `element`.

An analyzer may state its own cause as the class of a dead end (`code_graph._undefined`, the adapters' `unanswered`
and `classify`). These classes are each adapter's own and are not a closed list. Examples: `unnamed-constructor`
(`indexers/csharp.py`), `implicit-operator` (`indexers/kotlin.py`), and for stylesheets `unparsed`,
`value-not-matched`, `interpolated-selector`, `no-rule`, `undeclared`, `no-keyframes`, `no-font-face` and
`unresolved-import` (`indexers/css.py`). See [05 · Link calls](../architecture/steps/05-link-calls.md).

## `run_and_observe`

### The step

Emitted by `daodan/core/dynamic/__init__.py`.

| Kind | Cause | Remedy |
| --- | --- | --- |
| `no-static-graph` | a language has no static graph to place observed calls on | |
| `observer-failed` | an observer raised an error | analyze again |
| `observer-malformed` | a test batch returned an invalid result | |
| `tests_not_started` | a batch gave a cause instead of running | |
| `chosen_command_gone` | a command a person chose is not among the ones found | |
| `chosen_step_gone` | a CI step a person chose is no longer offered (the workflow, or how Daodan names its steps, changed): it does not run | |
| `not_planned` | a command chosen to run that the observer's plan of the chosen commands together holds no run of: its receipt is `not_planned`. Also, in `dynamic/rust.py`, a cargo-nextest suite whose tests another suite runs with the same setup, and a Cargo suite in a folder that the project or no package of the pre-map holds | |
| `runner_not_observed` | a test command no observer takes (also `dynamic/clang.py`, `dynamic/javascript.py`), or a cargo-nextest suite that no `cargo test` command runs (`dynamic/rust.py`) | |
| `test_selection_widened` | `dynamic/rust.py`: a cargo-nextest suite runs with `cargo test`, which cannot leave out the same tests (`-E`, `--partition`, a profile's `default-filter`), prepare them as its profile does (`scripts`, `run-extra-args`), use its toolchain or tell its profile | |
| `tests_not_in_ci` | no workflow Daodan reads runs these tests | |
| `ci_step_incomplete` | the tests do not get a variable a CI step computes, or one that two steps set differently; a CI step wrote `GITHUB_ENV`, `GITHUB_PATH` or `GITHUB_OUTPUT`, which only the CI's own runner reads | |
| `ci_step_not_run` | a CI pre-step does not run before the tests | |
| `ci_step_failed` | a CI pre-step did not end with code 0 | |
| `service_unavailable`, `service_incomplete` | a service the tests need did not start, or started in part | |
| `explore_failed` | the app could not be explored (also `dynamic/app.py`) | |

**Example.** The shop's tests need a database, and the CI works out its version in an expression that Daodan does
not evaluate. The database does not start, and the tests run without it. When `service_unavailable` stands beside a
failed test, look at the missing database before the code.

**Example.** The shop's CI runs `cargo nextest run -E 'not test(slow)'`. Daodan runs the same programs with `cargo test`,
which has no such filter. When `test_selection_widened` stands beside a failed `slow` test, that test is one the CI leaves
out.

### Outcome of a test run

Each observer names the outcome of a run through its own `gap` function, with the same identifiers.

| Kind | Emitted by (`daodan/core/dynamic/`) | Cause |
| --- | --- | --- |
| `no_tests` | `clang.py`, `dotnet.py`, `go.py`, `javascript.py`, `jvm.py`, `python.py`, `rust.py`, `runner.py` | nothing to run, or the run found no test, or ran none (pytest: code 5, or code 0 with only skipped or deselected tests) |
| `no_test_command` | `javascript.py`, `python.py` | the project declares no way to run its tests |
| `tests_not_started` | `clang.py`, `dotnet.py`, `go.py`, `javascript.py`, `jvm.py`, `python.py`, `rust.py`, `runner.py` | the build or the command failed before any test |
| `tests_failed` | `clang.py`, `dotnet.py`, `go.py`, `javascript.py`, `jvm.py`, `python.py`, `rust.py`, `runner.py` | the tests ran and failed |
| `tests_timeout` | `callgrind.py`, `dotnet.py`, `go.py`, `javascript.py`, `jvm.py`, `python.py` | the run did not end in its limit |
| `tests_killed` | `callgrind.py`, `dotnet.py`, `go.py`, `javascript.py`, `jvm.py`, `python.py` | a process was killed, as at the memory limit |
| `tests_not_collected` | `python.py` | test modules could not be imported, so their tests did not run |
| `tests_need_container_engine` | `dotnet.py`, `javascript.py` | the tests start services as containers, and a run is given no container engine |
| `not_observed` | `clang.py`, `dotnet.py`, `javascript.py`, `jvm.py` | tests ran and no call was recorded |
| `nothing_recorded`, `processes_killed`, `bun_inspection_incomplete` | `javascript.py` | the recorder wrote nothing, processes were killed, or Bun's inspection is incomplete |
| `services_unreachable` | `javascript.py`, `python.py` | the tests could not reach a service |
| `recorder_failed` | `callgrind.py`, `dotnet.py`, `go.py`, `jvm.py` | the recorder did not rewrite or read what ran |
| `recorder_messages` | `callgrind.py` | Valgrind wrote messages, a process it could not run among the causes, a program was killed, or became another, before its trace was whole, the line table of one was not read, a program was deleted before the traces were read, as rustdoc does with each documentation example, or a call stops in a shared library's linkage table, where the dynamic linker's symbols were not found or the trace was cut short, or in code made as the program runs |
| `recorder_timeouts` | `callgrind.py` | tests that ran out of time under Callgrind and passed alone at normal speed: their later calls, or all those of a test CTest killed, are not observed |
| `recorder_unverified` | `python.py` | the tests ran on a Python version the recorder is not verified on |
| `sites_ambiguous` | `dotnet.py`, `jvm.py` | observed sites share a line with another call of the same name and are not placed |
| `sites_unrecorded` | `go.py` | Go files have no site numbers |
| `assemblies_unrecorded` | `dotnet.py` | assemblies the rewriter could not rewrite ran unrecorded |
| `classes_unrecorded` | `jvm.py` | classes the agent could not rewrite ran unrecorded |
| `callee_unplaced` | `javascript.py` | observed calls reach a function the recorder could not place in its source |
| `python_too_old`, `python_unavailable` | `python.py` | the stated Python is older than the recorder needs, or two of its statements for one suite have no release in common |
| `project_not_installed`, `test_dependencies_not_installed`, `runner_brought` | `python.py` | the project or its test dependencies were not installed, or Daodan's own pytest ran the tests |
| `browser_unavailable`, `ui_controls_unobserved`, `ui_controls_partial` | `javascript.py` | Playwright's browsers were not prepared, or the control observations are missing or incomplete |
| `memory_limit_reached` | `runner.py`, `container.py` | the kernel killed a process at the container's memory limit. Remedy: give the containers more memory, or free some |

**Example.** With `tests_failed` the shop's Python tests ran and at least one went wrong: the calls they made are in
the map. With `tests_not_started` no test ran, for example because `conftest.py`, which pytest loads first, imports a
missing package. The map then has no call seen in them. The gap ends with the last lines the command wrote.

**Example.** With `recorder_timeouts` a test of the shop gives the server five seconds, and under Callgrind the answer
comes after eight. Run again alone at normal speed, the test passes. The project has no broken test. The map lacks what
that test calls after its deadline. If it failed again, you would read `tests_failed`.

**Example.** The command `pytest` ends without an error, and its last line says `12 skipped`. No test checked
anything, so Daodan writes `no_tests` and does not count the run as passed. Find out why the tests are skipped before
you trust the result.

`daodan/core/dynamic/playwright_controls.cjs` writes its own codes in the `gaps` of its report, which
`ui_controls_partial` names: `invalid_report`, `report_limit`, `reader_unavailable`, `page_unreadable`,
`context_unavailable`, `teardown_timeout`, `unfinished_document`.

### Starting and exploring an app

| Kind | Emitted by (`daodan/core/dynamic/`) | Cause |
| --- | --- | --- |
| `no_start_command` | `app.py` | no start command was found |
| `start_runner_not_supported` | `app.py` | the start's runner cannot be prepared |
| `ui_execution_deferred:<surface>` | `app.py` | a start or a module on a surface the step does not run |
| `window_not_explored` | `app.py`, `app.cjs` | a desktop window opened and the visit left controls unexplored. The reader found no action, a reader or recorder was unavailable, the app closed, or the driver could no longer verify the original window as the only target. A partial visit keeps the presses already made. |
| `sequential_starts` | `app.py` | servers of the project started one at a time, so requests between them may have failed ([example](../architecture/steps/07-run-and-observe.md#explicit-gaps-and-edge-cases)) |
| `frontiers_not_observed` | `app.py` | the app was explored beside non-HTTP services that are not instrumented |
| `passive_scan_not_piloted` | `app.py` | the selected start lacks a supported web pilot |
| `passive_scan_not_started` | `app.py` | the launcher cannot verify isolation and a private reader for this request. A successful visit gives no scan result |
| `build_failed` | `runner.py` | the build before the start exited with an error |
| `app_not_started` | `runner.py` | the start wrote nothing, opened no window or exited. A failed test does not hold it |
| `display_failed` | `runner.py` | the display for a desktop app failed |
| `app_port_in_use` | `runner.py` | the port already answers |
| `not_ready` | `runner.py` | readiness failed, including when the verified web start could not establish ownership of its listener |
| `port_not_declared` | `runner.py` | no local address could be established |
| `app_not_stopped` | `runner.py` | processes outlived the stop |
| `image_build_failed`, `image_port_missing` | `runner.py` | the image did not build, or declares no port. Remedy for the port: set one in the App or expose one |
| `module_environment_failed` | `runner.py` | the tools or dependencies of the module were not prepared |
| `module_tests_need_image_runner` | `runner.py` | the selected image cannot run the module's required tests: it is started without them, `not_verified` |
| `module_test_unresolved` | `runner.py` | the declared test command could not be resolved |
| `module_test_failed` | `runner.py` | a required test failed or did not end; the start is tried all the same. Remedy: choose a test command that ends |
| `module_verification_incomplete` | `runner.py` | the launch did not record every required test result |
| `page_without_controls` | `explore.cjs` | a page shows no control to press; `shows` is the text it shows |
| `explore_page_failed` | `explore.cjs` | a page did not load or the document returned HTTP 4xx or 5xx. Its launch has partial coverage |
| `calls_unmapped` | `explore.cjs` | scripts of the app ran with no source map: their functions are named by script, not by file |
| `explore_cap` | `explore.cjs` | the exploration stopped at a cap |
| `login_not_passed` | `explore.cjs` | pages behind a login the exploration did not pass; its [keys](#the-keys-of-login_not_passed) say what became of the person's user and password |
| `call_tree_not_recorded` | `explore.cjs`, `app.py` | the app's recorder did not answer the exploration's signals: the server's call tree was not recorded; or a Python window opened and its recorder gave no call of the start (it did not answer in the time the window had, or the start ran no Python code of the project) |

**Example.** The shop shows its orders only after a login. The exploration presses the controls of the pages it
reaches and does not get past the login page. `login_not_passed` counts the pages that ask for a login. What stands
behind them was never tried, which does not mean that it is broken. In the App Daodan then
[asks for a test account](../adr/2026-12-24-ask-in-the-conversation-for-what-a-start-needs.md#the-login) and explores again.

#### The keys of `login_not_passed`

The App's conversation decides by these what to ask and what to say. Each is there only when it holds, except `typed`,
which is also `false`.

| Key | What it says |
| --- | --- |
| `answerable` | an HTTP login whose challenge a browser answers with a user and a password |
| `user: false` | the login's forms have no field for a user |
| `typed` | the pair was written whole and sent, by the page, a frame or a socket; `false` where a pair was given and no form took it, or its button could not be pressed |
| `unanswered` | the press with the pair got no answer, or only failed requests |
| `signed_in` | a page kept out by the login opened with the session. The pages counted are of another login, or stay closed to this user |
| `unverified` | what followed the press was explored, and no page could say whether the pair got in |

**Example.** The shop's `/orders` sends to `/login`. The person's account opens `/orders`, but `/admin` still sends to
the login. The gap counts `/admin` with `signed_in` and `typed`, and Daodan asks nothing: the account is in and has no
right to that page.

Every gap of a start also has `root`, its folder, and the gap of a start that stopped can have `names`: the variables
its output names, which the conversation asks for.

The map uses `reason` for gaps in [saved passive evidence](../specs/project-file.md#technical_records).
`passive_scan_not_finished` covers incomplete coverage or a rejected report.
`alert_without_entry` counts alerts without a unique matching entry. `passive_scan_not_started`
and `passive_scan_not_piloted` can leave a gap even without a report. The map adds the ZAP source,
`passive` scope and a suggested check. Opening a saved map never starts a scan.

**Example.** You ask for the passive security scan on Windows, where it does not run. The shop's pages are still
opened and visited, and `passive_scan_not_started` says that no scan looked at them. A map without alerts is then no
sign that the shop is safe.

## `assemble_graph`

Emitted by `AssembleGraph` in `daodan/core/pipeline/__init__.py`. The five marked *runtime* are
`pipeline.RUNTIME_GAPS`.

| Kind | Cause | Remedy |
| --- | --- | --- |
| `module-graph-unavailable` | the module graph could not be built | scan again to build the module graph |
| `stage-failed` | an earlier step failed | |
| `no-graph` | a language has no graph (`state`, and `install` where a tool is missing) | |
| `partial-graph` | a language has a graph with a part missing, and the reason | |
| `files-unread` | files of a language that could not be read completely | |
| `files-missing` | files of a language are missing from its graph, with the reasons | |
| `unreadable-language-report` | the report of a language could not be read | analyze again to refresh the report |
| `no-analyzer` | no analyzer lists the language | |
| `not-joined` | two languages indexed apart: calls between them are not joined | |
| `routes-unavailable` | the static links could not be computed | analyze again to compute links from the snapshot |
| `routes-not-joined` | HTTP calls that no route answers | |
| `tests-not-run` (runtime) | a test command did not run | |
| `not-observed` (runtime) | no edge of the language was observed in a run | |
| `observed-earlier` (runtime) | the observed calls of the language are of a run before this analysis, whose dynamic step did not observe it (unavailable, failed, off, or ran none of its commands): the graph is not `ready`. The tests and the start of an app are two runs: the calls of the one this analysis did not run are said, beside the other's fresh ones | |
| `files-not-executed` (runtime) | files of the language that no run executed | |
| `observed-conflict` (runtime) | observed calls that contradict the static graph | |

**Example.** On Monday the tests ran, and the map kept the calls they made. On Tuesday you analyse the same code and
choose to run nothing. Monday's calls are still there, and `observed-earlier` gives their date, because this analysis
did not see them. Run the tests again to refresh them.

**Example.** From the source, one line of the server calls `save_order`. In a run, the same line was seen calling
`save_draft`. One of the two tools is wrong, and Daodan does not know which, so it keeps both links.
`observed-conflict` gives the line to open.

## Cross-cutting services

| Kind | Service | Emitted by | Cause | Remedy |
| --- | --- | --- | --- | --- |
| `gateway_open` | container | `daodan/core/container.py` | the engine cannot isolate the host from the run's network | update Daodan: its engine must be Kiri 0.3.0 or later |
| `link_outside` | container | `daodan/core/container.py` | a path traverses a symbolic link or junction: left out of the copy | |
| `execution_not_repeated` | container | `daodan/core/container.py`, `daodan/core/node_preparation.py` | network approval arrived after a request stopped waiting, and the execution or the Node restore was not repeated: it had already begun, the memory for a second run was no longer free, or the analyzer had less time left than the first run took. The first result was kept, and in step 5 its language is `partial` | analyze again |
| `approval_required` | egress | `daodan/core/egress.py` | hosts nobody has decided about, where no person can answer | answer in the App, then analyze again |
| `host_denied` | egress | `daodan/core/egress.py` | a denied host or a connection the proxy refused, including an allowed host: at port 443 where its name leads to no public address, at port 80 for a plain HTTP request that is not an apt archive's file | |
| `proxy_connections_full` | egress | `daodan/core/egress.py` | the proxy closed connections beyond its limit | |
| `contact_limit` | egress | `daodan/core/egress.py` | the [proxy](../architecture/services/container-and-egress.md#wire-protocol) stopped reporting further contacts | |
| `contact_private` | egress | `daodan/core/egress.py` | contact destination invalid or withheld by the secret check | |
| `contact_phase_unknown` | egress | `daodan/core/egress.py` | a contact cannot be assigned to a specific phase | |
| `download_size_unknown` | plan | `daodan/core/pipeline/plan.py` | no source gives a run's download size in advance | |
| `no-analyzer`, `no-observer` | plan | `daodan/core/pipeline/plan.py` | a language with files and no analyzer, or no observer | |
| `output_withheld` | secrets | `daodan/core/container.py` | Daodan withheld a result it could not verify or safely redact | |

**Example.** You allowed `files.example.org`, and its name leads to `10.0.0.5`, an address of your office network.
The proxy connects a name only to public addresses, so it refuses the connection and the gap is `host_denied` although
you said yes. It gives the host and the port. A request for `http://files.example.org` is the same gap, with port
80: a yes opens a host at port 443 only. A connection to another port than 443 and 80 is different: it
[never reaches the proxy](../architecture/services/container-and-egress.md#what-does-not-pass) and leaves no gap.
[Gaps](../concepts/gaps.md#network-refusals) follows a host nobody has decided about.

See [Container and egress](../architecture/services/container-and-egress.md),
[Secrets and masking](../architecture/services/secrets-and-masking.md) and
[Pipeline orchestration](../architecture/services/pipeline-orchestration.md).

## The map

Entry sources, link readers and the map projection supply these diagnostics. A trace includes the
ones that affect its path. Entry source gaps remain visible at project scope.

| Kind | Emitted by | Cause | Remedy |
| --- | --- | --- | --- |
| `observations_stale` | `observed_entries.py` | browser evidence belongs to another snapshot or dependency resolution | repeat exploration on the current revision |
| `observations_unreadable` | `observed_entries.py` | browser data or its binding could not be read | refresh the pre-map and explore again |
| `unmatched_route` | `flows.py` | no route matches the request | compare method and path with the service routes |
| `ambiguous_link` | `flow_evidence.py` | several possible handlers | check the deployment profile against the candidates |
| `conflict` | `flow_evidence.py` | a site has conflicting destinations | compare the destinations on the same snapshot |
| `unproved_destination`, `unproved_entry` | `flow_evidence.py`, `visual.py` | the target or entry binding is uncertain; for a call the analysis leaves open, `candidates` holds the destinations it names | verify the binding at the site |
| `limit` | `flow_evidence.py` | the trace reached its edge budget | narrow the boundary or continue from the omitted site |
| `incoherent_relation` | `daodan/core/visual.py` | a relation names a node the map does not have, or is more certain than the weaker of its two nodes; `relation` is its ref, `refs` its nodes, `reason` the cause. The relation is left as it is | run the analysis again; if the gap stays, what produced the relation is wrong |

**Example.** Yesterday Daodan explored the app and pressed its buttons. Today you change the code. The presses
point at lines of yesterday's code, so the map leaves them out and `observations_stale` says so. Explore the app
again to get them back.

For `unmatched_route` and `ambiguous_link`, see the order request at the top of [Gaps](../concepts/gaps.md).

## Queries on a finished analysis

These are returned by a query, not written by a step.

| Kind | Emitted by | Cause |
| --- | --- | --- |
| `graph_<state>` | `daodan/core/modules.py` | the module graph is not fresh; `repair` names the command |
| `limit` | `daodan/core/modules.py` | further candidates omitted |
| `outside_read_boundary`, `impact_target_unavailable`, `stale_card`, `projection_limit`, `variant_limit` | `daodan/core/context_packet.py` | an entity outside the read boundary, without an impact target, with a stale card, or omitted at a limit |
| `projection_limit`, `scope_frontier`, `localization` | `daodan/core/map_slice.py` | a map slice omitted entities or edges at its limits, left part of its scope deferred, or has no localized component |
| `missing_entity`, `anchor`, `ambiguous_anchor`, `no_base`, `impact_overflow`, `incompatible_digests`, `incompatible_parser`, `ambiguous_proposal`, `retrieval_missing`, `retrieval_boundary`, `retrieval`, `retrieval_overflow`, `static_limits`, `engine_conflicts` | `daodan/core/scope_planner.py` | what a scope plan could not establish; `reason` says it |

**Example.** You change a file of the module `web`, and Daodan reads the project again without rebuilding the module
graph. You ask for `web`, and the answer still comes from the older graph, with the status `incomplete` and the gap
`graph_stale`. Rebuild the module graph, then ask again.

A search on an index that is not fresh returns one gap as text, `retrieval_<state>: <reason>; run <repair>`
(`daodan/core/retrieval.py`).

## Gaps with no identifier

- **Flow links.** Some gaps in `flow-links.json` supply only `site`, `symbol` and `reason` (`daodan/core/flows.py`,
  `daodan/core/http_wrappers.py`). See [Flows and links](../concepts/flows-and-links.md).
- **No container.** `container.Gap(cause, remedy)` is raised by `daodan/core/container.py`,
  `daodan/core/container_runner.py`, `daodan/core/kiri_linux.py`, `daodan/core/node_preparation.py`,
  `daodan/core/preparation/`, `daodan/core/indexers/clang.py`, `daodan/core/indexers/python.py`,
  `daodan/core/indexers/rust.py`, `daodan/core/dynamic/callgrind.py`, `daodan/core/secret_mask.py`,
  `daodan/core/stack_analyser.py` and `daodan/core/stack_recognition.py`. A run that meets one ends with the state
  `gap` and the pair `cause`, `remedy`.
  `container.unavailable` gives three before anything starts: the engine switched off (`DAODAN_CONTAINER=off`, remedy
  "unset DAODAN_CONTAINER to run in a container"), Linux without root, and a system where Daodan's engine does not run.
- **The map and the project file.** A gap of the envelope is `{refs, reason}`, with a `kind` only for
  [`incoherent_relation`](#the-map), and a row of the `gaps` table has `description`, `cause` and `remedy`
  ([Gaps](../concepts/gaps.md#the-record-of-a-gap)).
