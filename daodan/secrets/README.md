# `daodan.secrets`

`daodan.secrets` recognises environment files and examples by name, and holds the rules that find the secrets in the
texts Daodan masks, with the engine that runs them. Its classification says nothing about whether a file is safe to share. [The secret check reads the contents](../../docs/architecture/services/secrets-and-masking.md#environment-files-by-name),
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

One engine finds, one mask covers what it finds (`daodan.core.secret_mask`): Daodan's own (`engine.py`) runs every
rule. Which rules it runs is this module's (`patterns.py`), joined from five sources the way
[`daodan.formats`](../formats/README.md) joins Linguist's catalogue with Daodan's register:

- **Secretlint**: its built-in presets and rules, by id (`secretlint` in `data/secret-rules.json`), read from its npm
  package `@secretlint/core` (MIT) at the version and sha256 of `patterns.SOURCES` by `secretlint.py`: the
  expressions with tree-sitter's TypeScript grammar, written for RE2 by `translate.javascript` (a lookbehind or
  lookahead at an edge becomes a consumed group around the secret), and what each rule's `report` checks ported to
  `checks.py` (Base64, CRC-32, JSON, lengths). Each rule's `index.ts` is pinned by its sha256 in `secretlint.PORTS`:
  a rule that changes upstream is refused until it is ported again. Nothing of Secretlint runs: its executable
  masked until 16 December 2026, the owner's decision. On Secretlint's own snapshot inputs the engine finds the same
  ranges with the same rules, 193 of 193, and on the corpus the same findings in 27.3 s against Secretlint's 40.3 s
  ([the measure](../../benchmarks/secret-detection/README.md#secretlints-rules-in-daodans-engine)).
- **Betterleaks**: every rule of its catalogue (`config/betterleaks.toml` at the version of `patterns.SOURCES`, MIT)
  that Betterleaks reports and `engine_rule` writes, and the parts of another rule that are a secret themselves
  (`components`: the secret beside an Exoscale key id), but those under `except` in `betterleaks`, each with the harm
  [the measure](../../benchmarks/secret-detection/README.md#the-catalogues-rules-in-daodans-engine) found (a
  `not_secret` masked, or values Betterleaks itself does not find). The owner's decision of 15 December 2026: a
  project can be any project, so a rule that finds nothing on the corpus stays in. The catalogue is read as data,
  checked by the sha256 of `patterns.SOURCES`: nothing of Betterleaks is installed or run. A rule's `filter`,
  `components` and `validate` and the catalogue's `prefilter` are not written: without a filter a rule masks more,
  never less. Of the catalogue's `filter`, the placeholders (a variable, a template, a run of one letter, the
  alphabet) are read, with tree-sitter's JavaScript grammar, and the engine drops a secret they find whichever rule
  found it (the owner's choice of 16 December 2026, «Solo i segnaposto»).
- **Kingfisher**: the rules [Kingfisher](https://github.com/mongodb/kingfisher) carries built in, its own
  (`kingfisher.yml`) and those it adapted from OSV-SCALIBR (`veles.yml`), both Apache-2.0, at the version and
  sha256 of `patterns.SOURCES`, under the same decision, but those under `except` in `kingfisher`. Its expressions
  are Rust's, compiled without Unicode: `translate` reads their leading `(?x)`. The secret is the group
  `betterleaks_secret_group` names, else the one Kingfisher chooses (the group named `TOKEN`, else the first named
  one, else the first). A rule Kingfisher does not show (`visible: false`) is a part of another and is not taken. Its
  `betterleaks.yml` is Betterleaks's catalogue, taken from Betterleaks.
- **Titus**: the rules [Titus](https://github.com/praetorian-inc/titus) carries built in (`pkg/rule/rules/*.yml`,
  Nosey Parker's and an older Kingfisher's, Apache-2.0), read from its Go module as the module proxy keeps it, at
  the version and sha256 of `patterns.SOURCES`, under the same decision, but those under `except` in `titus`. Only
  what Titus reports unless asked: the rules of its `default` ruleset that are neither `noisy` nor hidden. Its
  expressions are regexp2's in RE2 mode, always `Multiline` (`translate`'s dialect `regexp2`); the secret is the
  group `secret_group` names, else the one Titus's `SecretCapture` takes in each match.
- **Daodan's own** (`patterns`, the source `daodan`): rules in Betterleaks's form (`id`, `regex` in RE2, `keywords`,
  `secretGroup`) with `source`, the provider's page that gives the format, for a shape none of the catalogues reads,
  each with its negative cases in `tests/test_secrets_own_rules.py`. The first: LaunchDarkly's SDK key, `sdk-` and a
  UUID, wherever it stands (the catalogues read it only after the word `launchdarkly`).

What the engine masks in the catalogues' own negative examples is a measured list, each with its cause, and a test
([false positives](../../benchmarks/secret-detection/README.md#false-positives-the-catalogues-negative-examples)).

**The engine** (`engine.py`, the owner's decision of 16 December 2026): a catalogue's rule runs as its catalogue
writes it, in RE2 (`google-re2`, the engine Betterleaks compiles its rules with). `translate.re2` writes an
expression in RE2's own syntax with its groups (Rust's `x` and regexp2's `Multiline` written out; a lookaround, which
RE2 does not read, refused). `Engine` finds, in one Aho-Corasick pass (`pyahocorasick`) over the text, which rules'
keywords it holds (the rule's own, else the words every match of its expression holds, `translate.keywords`), runs
those, and takes the secret as each tool takes it (`Rule.take`); a rule with a `path` runs only on the texts whose
name it finds. Each rule runs alone, in time linear in the text: on the corpus no rule takes 0.1 s on one file, and
the 761 together take 79 s on 98,177 files, a 3 MB bundle 0.78 s. A Secretlint rule's scope is kept: one that reads
lines runs on each line holding its keyword, one that resumes the search after a lookbehind resumes as JavaScript does
(`Rule.line`, `Rule.behind`), and its ported check decides what it reports (`Rule.check`).

`daodan secrets build` writes `daodan/data/secret-patterns.json`, the engine's rules (`engine_rule`: name, expression,
secret, keywords, path, and for Secretlint's scope and check) with each source's version, files, their sha256 and the
number of rules taken under its name. `check`, without the network, says where the file is not what `build` writes:
all of it but which rules of a source it holds and their expressions and keywords, which only the source gives.

## Commands

```sh
daodan secrets check
daodan secrets build [--catalogue FILE ...]
daodan secrets classify <path> [<path> ...]
python -m daodan.secrets check | build [--catalogue FILE ...] | classify <path> ...
```

`check` validates the data files, a fixed set of sample names and that `secret-patterns.json` is what `build`
writes, and that the engine loads its rules (above); it prints `daodan.secrets: ok (7 env patterns, <n> secret patterns)` and exits 0, or prints
the problems on standard error and exits 1. `build` downloads each catalogue file over HTTPS only (capped at 1 MiB),
or reads it from a `--catalogue FILE` (repeatable); in both cases its SHA-256 must equal the one `patterns.SOURCES`
pins, and a file that is none of them is refused. It writes `secret-patterns.json`, then
runs `check`; a download that fails is one line on standard error and exit 1. `classify` prints one JSON object keyed by each path as
given, with `kind`, `pattern`, `env` and `example`, and exits 0. Without a subcommand the help is printed and the exit
code is 2.

## What it never does

Its classifier reads names only: it opens no project file and walks no tree. It runs no Secretlint, Betterleaks, Kingfisher or
Titus: their rules are data, run by the engine where `secret_mask` asks. It imports nothing from `daodan.core`. It leaves no file out
and marks none as forbidden: `secrets.rs`, `server.pem`, `.npmrc` and `credentials.json` are `none`. Secrets inside a
text are masked where the text leaves for a model (`daodan.core.secret_mask`), see the
[ADR](../../docs/adr/2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md) and
[Secrets and masking](../../docs/architecture/services/secrets-and-masking.md).

## Data files

`data/secret-files.json`, schema `daodan/secret-files/v1`: `env_linguist` (the Linguist language, `Dotenv`),
`env_patterns` and `env_examples`. A file with another schema is refused at import.

`data/secret-rules.json`, schema `daodan/secret-rules/v2`, kept by hand: `secretlint` (rule ids), `betterleaks`, `kingfisher` and `titus`
(`except`: rule id → the harm that keeps it out) and `patterns`, as above. Updating a catalogue means changing its
version, files and sha256 in `patterns.SOURCES`, running `daodan secrets build`, measuring again
(`benchmarks/secret-detection/run.sh`) and running the real-tool tests on Modal ([Following Secretlint upstream](../../docs/upstream-gaps.md#following-secretlint-upstream),
[Following Betterleaks upstream](../../docs/upstream-gaps.md#following-betterleaks-upstream),
[Following Kingfisher upstream](../../docs/upstream-gaps.md#following-kingfisher-upstream),
[Following Titus upstream](../../docs/upstream-gaps.md#following-titus-upstream)).

## Tests

`tests/test_secrets_module.py` holds the contract: no import of `daodan.core`, the command in process and in a fresh
process, the three kinds on real names, `filter_env_paths` and `find_env_shell`, what `engine_rule` writes for each
form of expression and what it refuses, the readers of Kingfisher and Titus with the secret each takes, the files
`build` joins, `check` on a file `build` would not write and `build` when the download fails. On Modal,
`test_the_engine_rules_are_what_build_writes_from_the_pinned_catalogues` (in
`tests/test_codebase_map_host_programs.py`) compares `secret-patterns.json` with what `build` writes from the
catalogues. `tests/test_secrets_engine.py` holds how `Engine` takes the secret, runs a rule by its keywords and path,
counts offsets in characters and refuses what RE2 does not read. `tests/test_secrets_secretlint.py` holds
`translate.javascript`, each ported check on Secretlint's own ok and ng cases, a rule's line scope and resumed search,
and the sha256 guard on Secretlint's sources.
`tests/test_codebase_map_secret_files.py` holds that the walk and the snapshot leave no file out for its name.
