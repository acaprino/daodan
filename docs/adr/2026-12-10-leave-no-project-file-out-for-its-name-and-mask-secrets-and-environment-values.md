# Leave no project file out for its name; mask secrets with Secretlint, and environment values by one name rule

- **Status:** Accepted
- **Date:** 2026-12-10

## Context

Daodan kept files whose name suggested a secret away from the analysis. The container copy withheld `credentials.*`,
`secrets.*`, `*.pem`, `*.key`, `.npmrc` and untracked `.env` files, and a classifier of secret-like names, an entropy
check and a content scanner of Daodan's own made the walk, the snapshot, the stack tool's perimeter, the source
reader, the boxes and the review guard skip them. In the Kiri corpus 25 of 84 projects had such files, and their
build, tests or restore broke on them: `secrets.rs` in atuin, test keys in dex, an `.npmrc` with
`legacy-peer-deps=true` in spring-boot-admin, so `npm ci` failed. A name is no evidence of a secret: a module called
`secrets.rs` is code.

Environment files are the exception by convention: they hold the values a project does not publish, and they decide
how it starts. Four rules said which files were environment files (the container, the dynamic step, `review_guard`
and the commands box), and they did not see the same files: a true `*.env` (`netbox.env`, paperless-ngx's
`docker-compose.env`) entered the container with no placeholder and no mask, so its values could reach logs a model
reads.

## Decision

The owner's rule: what is in the project is in the project.

1. **No file is left out, or treated apart, for its name or content.** The walk (`source_files.iter_walked`), the
   snapshot (`source_files.is_inventory_path` decides by kind; an environment file is recorded by its name, with no
   language), the stack tool's perimeter (`stack_recognition.perimeter`), the source reader, the delegated tasks, the
   review guard and the container copy (`container.carried`, `copy_perimeter`) treat `secrets.rs`,
   `credentials.json`, `*.pem`, `.npmrc`, `*.tfvars` and `.env` like any other file of their kind. The copy carries
   every file the perimeter walks and every file Git tracks; what stays out is what neither holds (what Git ignores,
   an untracked file in a folder the perimeter skips, `tree_scope.Perimeter`) and a link that leads outside the
   project (`link_outside`), never a file for its name.
2. **Secretlint is the one secret detector, and it fails closed.** Secretlint, pinned by version and SHA-256
   (`secret_mask.VERSION`, `ASSETS`), with the recommended preset alone (`daodan/data/secretlintrc.json`), masks a
   secret where a text leaves Daodan for a model, an MCP client or a persisted context artifact
   (`secret_mask.masked`, `tool_result`). When it cannot run, times out or answers what cannot be read, `masked`
   raises a `Gap` and `tool_result` withholds the whole result (`{status: withheld}`, `UNAVAILABLE`): nothing is sent
   or written. The review guard blocks the files Secretlint flags, none for its name (`review_guard.scan_target`,
   `evaluate`).
3. **One rule, by name alone, says which files are environment files.** A file is an environment file if Linguist's
   `Dotenv` entry names it (its file names and every `*.env`) or the data file does (`.env`, `.env.*`, `.env-*`,
   `.env_*`, `.flaskenv`, `.flaskenv.*`). It is a published example if the deciding part of its name is `example`,
   `sample`, `template` or `dist`: the last segment of a `.env.*`, `.env-*`, `.env_*` or `.flaskenv.*` name, any
   segment before the suffix of a `*.env` name. The rule never opens a file. It is `daodan.secrets` (`ENV_PATTERNS`,
   `classify`, `is_env_file`, `is_env_example`, `filter_env_paths`, `find_env_shell`;
   `daodan/secrets/data/secret-files.json`), used by the snapshot, the container copy, its placeholder shell and value
   reader, the dynamic step, the Compose pre-map and the measure (`benchmarks/box-context/measure_env_files.py`). A
   sign gets code only if, in more than one project, it finds files the other signs miss (written before the
   measure).
4. **An environment file's name decides what the container does with its values, never whether the file is read.**
   A true file's variables are parsed only in a reader container of Daodan's, `RESOLVE` in the proxy's image with
   `--network none` (`container.dotenv_values`). Before project code starts, the copy's true files carry
   `./daodan-dotenv-<file>-<name>` placeholders in place of their values (`_named_copy` in `run_once` and
   `_build_image_once`; the shell `named` in `run_commands`, whose commands take no value). What a run keeps is masked
   with the values of the true files that no other tracked file holds, and those a person typed (`container.secret`,
   `masker`, `scrubbed`). The real values reach only Daodan's helper `daodan-dockerfile`, which runs BuildKit's
   parser and Compose's `config` and no project code (`container_runner.TOOLS["daodan-dockerfile"]["values"]`,
   `container.run_commands(values=True)`), the services a run starts that name them (`container.filled`), and the
   variables a run names from a tracked `.env` file (`dotenv_env`: the person's choice, a Dockerfile build argument),
   which reach its phases with their value, never on record.
   Examples are public: the dynamic step offers their values and names a true file's variables with none
   (`dynamic._example_files`, `variables_of`, `runner.examples`), and the Compose pre-map copies the one example
   beside a file a Compose `env_file` requires and the project lacks (`premap.compose.env_examples`).
5. **`env_file` goes into the Compose node.** A declaration (`env_file:` of Compose, `--env-file`) finds no tracked
   file the name misses. It does show that a start asks for a file the project may lack, so Compose's `env_file`
   line enters the service's node (`command_nodes.COMPOSE_KEYS`).

Not in code yet: Secretlint is also to run before a text enters the graph (the owner's requirement), once its cost on
a whole repository is measured.

## Alternatives considered

- Exclude files by a secret-like name, the previous behaviour: it broke the build or tests of 25 of 84 corpus
  projects, and a name says nothing reliable about content.
- An entropy check and Daodan's own content scanner: a hand-written detector where a maintained tool, Secretlint,
  does the job.
- Recognise environment files by content (a file the shell grammar reads as assignments only): 13 such files, 10 of
  them not environment files (Gradle and Maven wrapper properties, pip requirements). The three true ones had no sign
  in common.
- python-dotenv: it reads a file's variables, so it opens the file; only the question of which files qualify was
  needed.

## Consequences

- A secret in any file is read, hashed and indexed in full (`manifest.sqlite`, `retrieval.sqlite`), and a true `.env`
  file is in the `commands` task's index of files like any other: it is guarded only where a text leaves, until the
  scan before the graph is built.
- What the preset does not recognise, such as a password the project chose (`POSTGRES_PASSWORD=changethis`), passes
  unmasked; it is a listed secret hole, as are the channels Secretlint does not guard.
- Placeholders keep empty values, booleans and numbers of up to five digits (`container.UNMASKED`), so Compose still
  reads ports and flags. The masks leave those values and match one shorter than four characters only as a whole
  word, a `mask_partial` gap (`container.partial`).
- An output that is neither text nor JSON and holds a masked value is removed, never patched (`output_withheld`).
- The measured variant `module_commands` gives an example whole and names a true file `ENV:` unread
  (`_environment`, `_around`).
- Measured on 46 projects (the 13 box cases and 33 Python projects): 19 had environment files. Of 41 files found, 30
  came from the data file's names and 11 only from Linguist (`*.env`, in 7 projects). No declared and tracked file was
  missed. The data file also names `.env-*`, `.env_*`, `.flaskenv` and `.flaskenv.*`; no measure admitting them is
  recorded.
- One-project gaps, left without code: polar's `dev/secrets.env.template`, which no pattern names, and examples with
  the word inside a name part (posting's `sample_base.env`, treated as true).

## Evidence

- [`benchmarks/box-context/environment-files.md`](../../benchmarks/box-context/environment-files.md)
- [Secrets and masking](../architecture/services/secrets-and-masking.md), including «Known secret holes»
- [`daodan/secrets/__init__.py`](../../daodan/secrets/__init__.py), [`daodan/secrets/README.md`](../../daodan/secrets/README.md)
- Kiri corpus run `48558041954`: the 25 of 84 projects whose build broke on a withheld file
- [`tests/test_secrets_module.py`](../../tests/test_secrets_module.py),
  [`tests/test_codebase_map_secret_files.py`](../../tests/test_codebase_map_secret_files.py),
  [`tests/test_codebase_map_secret_mask.py`](../../tests/test_codebase_map_secret_mask.py),
  [`tests/test_senior_review_guard.py`](../../tests/test_senior_review_guard.py)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Accept hardening gaps inside the container perimeter, never at the host boundary](2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md)
- [Describe a module to the commands model by its subgraph, in three levels](2026-12-05-describe-a-module-to-the-commands-model-by-its-subgraph-in-three-levels.md)
- [Keep `module_commands` v6 out of the pipeline until it passes its promotion gate](2026-12-06-keep-module-commands-v6-out-of-the-pipeline-until-it-passes-its-gate.md)
- [Start Compose services from the resolved model in Daodan's pod](2026-11-28-start-compose-services-from-the-resolved-model-in-daodans-pod.md)
- [Keep the file-format register independent of `daodan.core`](2026-12-11-keep-the-file-format-register-independent-of-daodan-core.md)
