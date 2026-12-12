# Environment files: finding and recognising them

Part of [box-context](README.md), which holds the cases.

## Question

By which sign is a file of a project an environment file: its name, a declaration (`env_file:` of Compose,
`--env-file` of a command), or its contents? And what does Docker Compose itself say of the environment files its
services read?

## Component

- `daodan/secrets/` (`__init__.py`: `classify`, `is_env_file`, `is_env_example`, `filter_env_paths`,
  `ENV_PATTERNS`; `data/secret-files.json`). One rule names an environment file everywhere, by its name and without
  opening it: Linguist's `Dotenv` catalogue (`daodan.formats`) and the patterns of the data file. A published example
  is a name with `example`, `sample`, `template` or `dist` in the place the rule reads. A true environment file is
  opened only in the container
  ([ADR](../../docs/adr/2026-12-06-name-environment-files-with-one-rule-and-open-a-true-one-only-in-the-container.md);
  no file is left out for its name:
  [ADR](../../docs/adr/2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-with-secretlint.md)).
- `daodan/core/premap/command_nodes.py`: `env_file` is one of the lines of a Compose service's node (`COMPOSE_KEYS`).
- `daodan/core/premap/compose.py`, `env_examples`: for an environment file a Compose file requires and the project
  does not hold, the command that copies the one example published beside it, before Compose reads the files.
- `daodan/core/delegated_tasks/module_commands.py`, `_environment`: an example is given whole to the model, any other
  environment file is only named.

## Method

```sh
python benchmarks/box-context/measure_env_files.py <work> <work-python> --out benchmarks/box-context/results/env-files.json
modal run tests/modal_pytest.py --command "python benchmarks/box-context/compose_env.py /tmp/work <case> ... --out benchmarks/box-context/results/compose-env.json" --fetch benchmarks/box-context/results/compose-env.json
```

`measure_env_files.py` reads fetched projects (each `<work>/<case>/project`): the thirteen cases and the 33 Python
projects of the corpus, 46 in all. It opens no file but the command files, runs nothing and asks no model. Per
project: `files`, the environment files Git tracks, each an example or not, recognised by the patterns of the data
file (`register`) or by Linguist alone (`linguist`: `*.env`); `declared`, the files an `env_file:` or an
`--env-file` names, each `found` (recognised by name), `unrecognised` (tracked, its name no sign) or `untracked` (the
project does not carry it); `shaped`, the other tracked files that the shell grammar reads as assignments of
variables alone, up to `SHAPED_BYTES` (65,536).

`compose_env.py` runs only on Modal: Compose is a tool of the project. It runs
`docker-compose -f <file> config --format json` (the pinned binary of `premap/compose.py`, no engine, nothing
started) on every Compose file whose services name an `env_file`. Where Compose fails and the missing file has one
example beside it, it repeats after copying the example to the missing name, and removes the copy. No value of a
variable is kept.

## Decision rule

A sign gets code only if it finds, in more than one project, files the other signs do not find.

## Result

The name is the sign. Measured on 6 December 2026; file `results/env-files.json`.

| Measure | Result |
| --- | --- |
| Projects with tracked environment files | 19 / 46 |
| Files found | 41: 30 by the patterns of the data file, 11 by Linguist alone (`*.env`, 7 projects) |
| Examples | 20, of which 4 by a word of a `*.env` name (`biff`, `mealie`, `simplenote-electron`) |
| Files declared by `env_file:` or `--env-file`, already found by name | 4 |
| Declared, tracked and not recognised by name | 0 |
| Declared that the project does not carry | 6, in 5 projects (`healthchecks`, `linkding`, `tududi`, `paperless-ngx`, `polar`) |
| Other files the contents would call environment files (`shaped`) | 13 |

- **The declaration is no sign for recognising**: it finds no tracked file the name misses. It says that a start asks
  for a file the project does not carry (`.env` beside `.env.sample`).
- **The contents are no sign.** Of the 13 `shaped` files, three are environment files, each of its own kind and in a
  different project (`.flaskenv` of ctfd, `paperless.conf.example`, `.buildkite/shared-pipeline-vars` of
  simplenote-electron); ten are not (six `*-wrapper.properties` of Gradle and Maven, three pip requirement files,
  `.codex_sdk`). The contents alone would be wrong ten times of thirteen.

What Compose itself gives, measured on 6 December 2026 on Modal with Docker Compose 5.6.1; file
`results/compose-env.json`. Thirteen Compose files of the five projects that name an `env_file`:

| Outcome | Files |
| --- | --- |
| Compose answers as the project is | 7: six of paperless-ngx (the file is tracked), `docker-compose.dev.yml` of tududi (`required: false`) |
| Refused: the environment file is missing | 4: healthchecks, linkding, polar, `docker-compose.portainer.yml` of paperless-ngx |
| Refused: a required variable has no value | 2, of tududi |
| Of the 4, with one example beside: answers after the copy | 3 of 3 (healthchecks, linkding, polar) |

- Compose does not give back the link to the file: in its model `env_file` is empty for every service and the file's
  variables are in `environment` (85 names for `web` of healthchecks). The written link is the one the parser reads.
- A missing environment file stops Compose itself. The copy of the example to the missing name is a real preparation
  step, proved on three projects.
- tududi does not answer even with the example: a password is left for whoever starts it to choose.

## Limits

- `results/env-files.json` was measured with the patterns `.env`, `.env.*` and `*.env`. The data file of the
  checkout also lists `.env-*`, `.env_*`, `.flaskenv` and `.flaskenv.*`, so the `.flaskenv` of ctfd, counted above
  among the `shaped` files, is recognised by name by the checkout.
- Gaps seen in one project each, with no code: `dev/secrets.env.template` (polar) and examples with the word inside
  a part of the name (`sample_base.env`), which are treated as true files and only named.
- Compose says nothing where there is no Compose: 7 of the 19 projects with environment files declare one to Compose
  or with `--env-file`; in the other 12 the app's library or framework loads it by convention.
- python-dotenv was evaluated: it reads the variables of a file, so it opens it; the question here is which files
  are environment files.
