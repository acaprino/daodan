# `daodan.secrets`

`daodan.secrets` recognises environment files and examples by name. Its classification says nothing about
whether a file is safe to share. [Secretlint checks the contents](../../docs/architecture/services/secrets-and-masking.md#environment-files-by-name),
including examples. Kiri uses placeholders in private files unless a command has
[permission to read selected keys](../../docs/reference/configuration.md#project-settings-in-kiri).

## Contract

- **Input**: a file name or a path that the caller already found (POSIX, Windows or drive-relative). Only the bare
  name is compared, in lower case.
- **Output**: `classify(name) -> Classification(kind, pattern, env, example)`. `kind` is `env_secret` (an environment
  file), `env_example` (a published example) or `none`; `pattern` is the glob that matched, or `None`.
- **Patterns** (`ENV_PATTERNS`): `.env`, `.env.*`, `.env-*`, `.env_*`, `.flaskenv`, `.flaskenv.*`, `*.env`. They are
  `env_patterns` of the data file, plus the names and extensions Linguist's `Dotenv` language lists in
  [`daodan.formats`](../formats/README.md).
- **Examples**: the words `example`, `sample`, `template` and `dist`. For `.env.*`, `.env-*`, `.env_*` and
  `.flaskenv.*` only the last segment counts (`.env.example` is an example, `.env.example.local` is not); for `*.env`
  any segment before the suffix counts (`template.env`).
- **Helpers**: `is_env_file(name)`, `is_env_example(name)`, `bare_name(path)`,
  `filter_env_paths(paths) -> [(path, is_example), ...]` in sorted order, and `find_env_shell(root)`, the POSIX `find`
  command a container's shell runs to list environment files.

## Commands

```sh
daodan secrets check
daodan secrets classify <path> [<path> ...]
python -m daodan.secrets check | classify <path> ...
```

`check` validates the data file and a fixed set of sample names; it prints `daodan.secrets: ok (7 env patterns)` and
exits 0, or prints the problems on standard error and exits 1. `classify` prints one JSON object keyed by each path as
given, with `kind`, `pattern`, `env` and `example`, and exits 0. Without a subcommand the help is printed and the exit
code is 2.

## What it never does

It reads names only: it opens no file and walks no tree. It imports nothing from `daodan.core`. It leaves no file out
and marks none as forbidden: `secrets.rs`, `server.pem`, `.npmrc` and `credentials.json` are `none`. Secrets inside a
text are masked by Secretlint where the text leaves for a model (`daodan.core.secret_mask`), see the
[ADR](../../docs/adr/2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md) and
[Secrets and masking](../../docs/architecture/services/secrets-and-masking.md).

## Data file

`data/secret-files.json`, schema `daodan/secret-files/v1`: `env_linguist` (the Linguist language, `Dotenv`),
`env_patterns` and `env_examples`. A file with another schema is refused at import.

## Tests

`tests/test_secrets_module.py` holds the contract: no import of `daodan.core`, the command in process and in a fresh
process, the three kinds on real names, `filter_env_paths` and `find_env_shell`.
`tests/test_codebase_map_secret_files.py` holds that the walk and the snapshot leave no file out for its name.
