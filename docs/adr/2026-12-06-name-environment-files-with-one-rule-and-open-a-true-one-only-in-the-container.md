# Name environment files with one rule, by name alone, and open a true one only in the container

- **Status:** Accepted, partially superseded by [Leave no project file out for its name; mask secrets with Secretlint where a text leaves](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-with-secretlint.md)
- **Date:** 2026-12-06

## Context

Four rules said which files were environment files, and they did not see the same files: the container (`.env`,
`.env.*`), the dynamic step (the `.env.*` examples), `review_guard` (also `*.env`) and the commands box. A true `*.env`
(`netbox.env`, paperless-ngx's `docker-compose.env`) entered the container like any file, with no placeholder and no
mask, so its values could reach logs a model reads. The owner asked on 2026-12-06 for one module that reads every
environment file and recognises them, so that the model never sees the values.

## Decision

- **One rule for all of Daodan.** A file is an environment file if Linguist's `Dotenv` entry names it (`.env`, the names
  it lists, every `*.env`) or the registry names it as `.env.*`. It is a published example if the deciding part of its
  name is `example`, `sample`, `template` or `dist`. The rule never opens a file. It is `daodan.secrets`
  (`ENV_PATTERNS`, `classify`, `is_env_file`, `is_env_example`, `filter_env_paths`, `find_env_shell`; `env_files` in
  the measure), used by the container copy, the placeholder shell, the value reader, the dynamic step and the Compose
  pre-map.
- **Examples are read whole, true files are only named** (left as an open choice of the owner). In the commands box
  an example is given whole; a true file is listed as `ENV:` and not opened, and its names and values come from the
  container.
- **A sign gets code only if, in more than one project, it finds files the other signs miss** (written before the
  measure).
- **`env_file` goes into the Compose node.** A Compose `env_file:` or `--env-file` finds no extra tracked file. It does
  show that a start asks for a file the project lacks, so the line enters the service's node
  (`command_nodes.COMPOSE_KEYS`) beside the example.

## Alternatives considered

- Recognition by content (a file the shell grammar reads as assignments only): 13 such files, 10 of them not
  environment files (Gradle and Maven wrapper properties, pip requirements). The three true ones had no sign in
  common.
- python-dotenv: it reads a file's variables, so it opens the file; only the question of which files qualify was
  needed.

## Consequences

- Measured on 46 projects (the 13 box cases and 33 Python projects): 19 had environment files. Of 41 files found, 30
  came from the registry's names and 11 only from Linguist (`*.env`, in 7 projects). No declared and tracked file was
  missed.
- One-project gaps, left without code: `.flaskenv` (ctfd), polar's `dev/secrets.env.template`, and examples with the
  word inside a name part (posting's `sample_base.env`, treated as true).
- The registry (`daodan/secrets/data/secret-files.json`) now also names `.env-*`, `.env_*`, `.flaskenv` and
  `.flaskenv.*`; no measure admitting them is recorded.
- Superseded by the owner's rule of 2026-12-10 ([Leave no project file out for its name; mask secrets with Secretlint where a text leaves](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-with-secretlint.md)): no file is left out of the snapshot, the map, a model's context
  or the container copy for its name. Secretlint masks secrets where text leaves for a model. The name now decides
  what the container does with the values (placeholders in the copy, masks on what the run keeps) and which example
  Compose's preparation copies. The research variant `module_commands` still names a true file `ENV:` unread.

## Evidence

- [`benchmarks/box-context/README.md`](../../benchmarks/box-context/README.md), «File d'ambiente: trovarli e
  riconoscerli» and «Che cosa dà Compose stesso»
- [`daodan/secrets/__init__.py`](../../daodan/secrets/__init__.py), [`daodan/secrets/README.md`](../../daodan/secrets/README.md)
- [`tests/test_secrets_module.py`](../../tests/test_secrets_module.py)
- [Secrets and masking](../architecture/services/secrets-and-masking.md)

## Related

- [Leave no project file out for its name; mask secrets with Secretlint where a text leaves](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-with-secretlint.md) (partially supersedes this decision)
- [Describe a module to the commands model by its subgraph, in three levels](2026-12-05-describe-a-module-to-the-commands-model-by-its-subgraph-in-three-levels.md)
