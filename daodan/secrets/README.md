# `daodan.secrets`

`daodan.secrets` recognises environment files and examples by name, and holds the rules Secretlint runs on the texts
Daodan masks. Its classification says nothing about whether a file is safe to share. [Secretlint checks the contents](../../docs/architecture/services/secrets-and-masking.md#environment-files-by-name),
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

## Secret rules

One engine masks: the pinned Secretlint (`daodan.core.secret_mask`). Which rules it runs is this module's
(`patterns.py`), joined from five sources the way [`daodan.formats`](../formats/README.md) joins Linguist's
catalogue with Daodan's register:

- **Secretlint**: its built-in presets and rules, by id (`secretlint` in `data/secret-rules.json`).
- **Betterleaks**: every rule of its catalogue (`config/betterleaks.toml` at the version of `patterns.SOURCES`, MIT) that Betterleaks
  reports and `convert` writes, and the parts of another rule that are a secret themselves (`components`: the
  secret beside an Exoscale key id), but those under `except` in `betterleaks`, each with the harm
  [the measure](../../benchmarks/secret-detection/README.md#betterleakss-rules-in-secretlints-engine) found (a
  `not_secret` masked, or a meaning the conversion changed). The owner's decision of 15 December 2026: a project can
  be any project, so a rule that finds nothing on the corpus stays in. The catalogue is read as data, checked by
  the sha256 of `patterns.SOURCES`: nothing of Betterleaks is installed or run. `convert` writes a rule for Secretlint's built-in
  `@secretlint/secretlint-rule-pattern` with `translate.javascript`: Betterleaks keeps the secret in a group of an
  RE2 expression, the pattern rule masks the whole match of a JavaScript one, so the context before and after the
  group becomes a lookbehind and a lookahead and the match is the secret alone (`translate.py`: Python's parser of
  expressions reads the RE2, RE2's meaning of `\s`, `.`, `^` and `$` is kept). The rule's `keywords` go with it,
  and its `path` as the globs of `filePathGlobs` (`translate.globs`: the Terraform rule reads `.tf` and `.hcl`
  only). A rule's `filter`, `components` and `validate` and the catalogue's `prefilter` and `filter` are not
  written: without a filter a rule masks more, never less. The pinned Secretlint, which compiles with the flag `u`,
  loads every rule `convert` writes (a test on Modal).
- **Kingfisher**: the rules [Kingfisher](https://github.com/mongodb/kingfisher) carries built in, its own
  (`kingfisher.yml`) and those it adapted from OSV-SCALIBR (`veles.yml`), both Apache-2.0, at the version and
  sha256 of `patterns.SOURCES`, under the same decision and with the same `convert`, but those under `except` in
  `kingfisher`, each with the harm
  [the measure](../../benchmarks/secret-detection/README.md#kingfishers-rules-in-secretlints-engine) found. Its
  expressions are Rust's, compiled without Unicode: `translate` reads their leading `(?x)`. The secret is the group
  `betterleaks_secret_group` names, else the one Kingfisher chooses (the group named `TOKEN`, else the first named
  one, else the first). A rule Kingfisher does not show (`visible: false`) is a part of another and is not taken; a
  rule whose `path` names a folder is refused, since Daodan hands Secretlint a file's name alone. Its rules bring no
  keywords: `translate.keywords` writes the words every match of the expression holds, which Secretlint 14.1.0 does
  not find in an expression with a scoped flag. Its `betterleaks.yml` is Betterleaks's catalogue, taken from
  Betterleaks.
- **Titus**: the rules [Titus](https://github.com/praetorian-inc/titus) carries built in (`pkg/rule/rules/*.yml`,
  Nosey Parker's and an older Kingfisher's, Apache-2.0), read from its Go module as the module proxy keeps it, at
  the version and sha256 of `patterns.SOURCES`, under the same decision and with the same `convert`, but those under
  `except` in `titus`, each with the harm
  [the measure](../../benchmarks/secret-detection/README.md#tituss-rules-in-secretlints-engine) found. Only what
  Titus reports unless asked: the rules of its `default` ruleset that are neither `noisy` nor hidden. Its expressions
  are regexp2's in RE2 mode, always `Multiline` (`translate`'s dialect `regexp2`); the secret is the group Titus
  takes (`SecretCapture`), and a rule where that depends on which groups matched is refused.
- **Daodan's own** (`patterns`): entries in the options format of the pattern rule, for a documented shape seen in at
  least two projects that none of the catalogues reads.

`daodan secrets build` writes `daodan/data/secretlintrc.json`, the configuration `secret_mask` names, from the
register and the catalogues, with each catalogue's version, files, their sha256 and the number of rules taken under
its name (`betterleaks`, `kingfisher`, `titus`). `check`, without the network, says where the file is not what `build`
writes: all of it but which rules of a catalogue it holds and their expressions, globs and keywords, which only the
catalogue gives.

**Daodan's own engine** (`engine.py`, the owner's decision of 16 December 2026, being built): the catalogues' rules
run as their catalogue writes them, in RE2, the engine Betterleaks compiles them with (`google-re2`), with no
lookbehind. `translate.re2` writes an expression in RE2's own syntax with its groups (Rust's `x` and regexp2's
`Multiline` written out); `Engine` finds, in one Aho-Corasick pass (`pyahocorasick`), which rules' keywords a text
holds, runs those, and takes the secret as each tool takes it (`Rule.take`). Not yet used by `secret_mask`: the
catalogues join it next, then Secretlint's own rules, written in Python.

## Commands

```sh
daodan secrets check
daodan secrets build [--catalogue FILE ...]
daodan secrets classify <path> [<path> ...]
python -m daodan.secrets check | build [--catalogue FILE ...] | classify <path> ...
```

`check` validates the data files, a fixed set of sample names and that `secretlintrc.json` is what `build` writes
(above); it prints `daodan.secrets: ok (7 env patterns, <n> secret patterns)` and exits 0, or prints
the problems on standard error and exits 1. `build` downloads each catalogue file over HTTPS only (capped at 1 MiB),
or reads it from a `--catalogue FILE` (repeatable); in both cases its SHA-256 must equal the one `patterns.SOURCES`
pins, and a file that is none of them is refused. It writes `secretlintrc.json`, then
runs `check`; a download that fails is one line on standard error and exit 1. `classify` prints one JSON object keyed by each path as
given, with `kind`, `pattern`, `env` and `example`, and exits 0. Without a subcommand the help is printed and the exit
code is 2.

## What it never does

Its classifier reads names only: it opens no project file and walks no tree. It scans no text itself, and runs no
Betterleaks, Kingfisher or Titus: Secretlint scans, with the rules above. It imports nothing from `daodan.core`. It leaves no file out
and marks none as forbidden: `secrets.rs`, `server.pem`, `.npmrc` and `credentials.json` are `none`. Secrets inside a
text are masked by Secretlint where the text leaves for a model (`daodan.core.secret_mask`), see the
[ADR](../../docs/adr/2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md) and
[Secrets and masking](../../docs/architecture/services/secrets-and-masking.md).

## Data files

`data/secret-files.json`, schema `daodan/secret-files/v1`: `env_linguist` (the Linguist language, `Dotenv`),
`env_patterns` and `env_examples`. A file with another schema is refused at import.

`data/secret-rules.json`, schema `daodan/secret-rules/v2`, kept by hand: `secretlint`, `betterleaks`, `kingfisher` and `titus`
(`except`: rule id → the harm that keeps it out) and `patterns`, as above. Updating a catalogue means changing its
version, files and sha256 in `patterns.SOURCES`, running `daodan secrets build`, measuring again and running the
real-tool tests on Modal ([Following Betterleaks upstream](../../docs/upstream-gaps.md#following-betterleaks-upstream),
[Following Kingfisher upstream](../../docs/upstream-gaps.md#following-kingfisher-upstream),
[Following Titus upstream](../../docs/upstream-gaps.md#following-titus-upstream)).

## Tests

`tests/test_secrets_module.py` holds the contract: no import of `daodan.core`, the command in process and in a fresh
process, the three kinds on real names, `filter_env_paths` and `find_env_shell`, what `convert` writes for each form of
expression and what it refuses, the configuration it joins, `check` on a file `build` would not write and `build` when the download
fails. On Modal, `test_the_real_secretlint_compiles_every_rule_convert_writes` (in
`tests/test_codebase_map_host_programs.py`) loads every rule `convert` writes in the pinned Secretlint and compares
`secretlintrc.json` with what `build` writes from the catalogue.
`tests/test_secrets_engine.py` holds what `translate.re2` writes and how `Engine` takes the secret, runs a rule by its
keywords and path, counts offsets in characters and refuses what RE2 does not read.
`tests/test_codebase_map_secret_files.py` holds that the walk and the snapshot leave no file out for its name.
