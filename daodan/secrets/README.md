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

The Python [engine](engine.py) loads one offline [Daodan catalog](../data/secret-patterns.json).
It searches for keywords with Aho-Corasick, then runs the matching RE2 expressions and their local checks.
The catalog that masks also decodes each run of base64 that is text and reads it with the same rules, two levels
deep: a secret in a Kubernetes Secret's `data` is masked at the base64 that encodes it. The diagnostics by origin
read the text only. Each finding has a stable Daodan ID and a character range. [The mask](../core/secret_mask.py) replaces UTF-16
units with asterisks and keeps line breaks. A corrupt or empty catalog stops disclosure; it is read once per process,
so each later text is the same `Gap` without compiling it again. Any other failure of the engine is a `Gap` too, and a
check that raises (Python's `json` refuses a nesting that JavaScript's `JSON.parse` reads) keeps its match masked.
The rules read text. A PKCS#12 key store encrypts its key, so `secret_mask.key_store` tells it by its first bytes and
the review withholds it whole. Betterleaks's `pkcs12-file`, a rule on file paths, stays refused.

The hand-maintained [register](data/secret-rules.json) uses schema `daodan/secret-rules/v3`. Its
`identities` map each credential type to the origins that recognize it. For example, `github.pat`
covers both classic and fine-grained personal access tokens. The GitHub OAuth and refresh token IDs
are separate. The name of a scanner never appears in `masked(...)["kinds"]`.

The generated file uses `daodan/secret-catalog/v1`. Its `rules` dictionary holds a list of detection
variants for each ID. Identical matchers share a variant with multiple origins in `from`. A different
capture, path, keyword, check, line scope or resumption point keeps a separate variant. Matches of
the same ID on the same interval yield one finding. All intervals across all IDs contribute to the mask.
`sources` records versions and file digests. The register digest and catalog checksum detect stale inputs
and accidental edits. A hand edit that writes the checksum again is found offline in Daodan's own variants and
the overrides, which `check` writes again from the register. A variant read from a pinned catalogue needs that
file: the rebuild in the [catalog workflow](../../.github/workflows/secret-catalog.yml) compares it on each pull
request into `develop`. A direct push to `develop` is not rebuilt.

### Intake

| Input | Data and review boundary |
|---|---|
| Secretlint | [Port](secretlint.py) reads pinned TypeScript with tree-sitter. Compare each changed file with its `PORTS` digest and [local checks](checks.py). Pattern numbers after `#` start at 1 in the selected port. Review the split by prefix when a pattern covers several credentials. |
| Betterleaks | TOML, including the reviewed standalone `components`. A part that a measured harm keeps out is under `except` alone: the register refuses a part named in both. Compare its filter with our policy using the intake report. |
| Gitleaks | TOML from the predecessor of Betterleaks. Shared matchers keep both origins. Other candidates wait for explicit admission in `identities` after comparison. |
| Kingfisher | Native and Veles YAML. Review named groups, visibility and paths. Its Betterleaks mirror is redundant. |
| Titus | Pinned Go module read as ZIP. Review the default ruleset, visibility, noise tags and the regexp2 translation. |
| Microsoft security-utilities | `PreciselyClassifiedSecurityKeys.json`, the RE2 expressions its own command exports, pinned by commit. Only patterns whose `DetectionMetadata` holds `FixedSignature` (alone or in `Identifiable`) are read; the intake report lists the others with their flags, and the reader refuses a flag it does not know. Each origin is `<Id>.<Name>`, since one `Id` can name two patterns. The secret is the group `refine`, the keywords its `Signatures`; no checksum or other filter of its scanner runs. |
| Daodan | Provider formats and scoped credential settings in `patterns` with local positive and negative cases. |
| TruffleHog | Independent evidence from the [benchmark](../../benchmarks/secret-detection/README.md) with verification disabled. Import detector names and project counts for investigation. Keep external code and project credentials out of the catalog. |

Source adapters in [patterns.py](patterns.py) translate candidates as data. A skipped component,
unsupported expression, measured exclusion or pending Gitleaks comparison appears in the intake report.
Source-specific `except` entries record measured harm. `overrides` are reviewed masking decisions.
For example, taking the entire credential URI protects the password even when an optional port participates.
A capture that holds only literal markers, or one inside a repetition (it keeps one iteration), is never the
credential: such an origin takes the whole match (`take: 0`), as `jwt-base64` and `microsoft-teams-webhook` do
(`test_no_variant_masks_a_constant_or_one_iteration_instead_of_the_credential`). Titus's choice of the second group
masks a user name when a Gradle block lists the password first, so `np.gradle.1` takes the whole block too.
`kingfisher.jdbc.3` takes its `password` group, whose whole match is the JDBC URL: the placeholders then keep
`password=${SQL_PASS}`, which Titus keeps by a filter the engine does not run (rule 48 of the benchmark). A SQL Server
password in braces (`password={…}`) it takes with the braces, nested around Kingfisher's
`connection-string.password.odbc-braced`, which takes the value inside: both labels stay
(`test_a_braced_sql_server_jdbc_password_is_masked_whole_under_two_labels`).
Use `prefer_over` on an origin only when its context distinguishes a more specific identity. It drops
the target label only for an identical start and end. Adjacent values, nested matches and every
masked position are preserved. Targets must exist and cannot themselves have a preference. The
`by_origin=True` diagnostics keep both matches for upstream comparison. Test the same value in
both settings and record every remaining additional label in the credential review.
The `placeholders` policy applies across sources. Expressions match complete values, including standalone
booleans. The separate `contains` list names literal fragments. Upstream entropy thresholds, project
suppression comments and network validators have no authority over masking. An angle-bracket placeholder
(`<db_password>`) is no form of Betterleaks's filter, so a rule that reads it masks it (rule 43 of
[the benchmark](../../benchmarks/secret-detection/README.md)). Nor is a reference `$(NAME)` of Make, of Kubernetes's
dependent variables or of Azure Pipelines' macros: a rule whose value takes `$`, `(` and `)` masks it
(`test_a_make_or_kubernetes_reference_is_masked_where_a_rule_takes_its_characters`); no finding of the benchmark's
105 projects holds one.

### Named configuration settings

The `dotenv` option in an original pattern makes `keywords` the exact, case-sensitive assignment names.
Use a value expression with no capturing groups and set `secretGroup` to 2. At build time the adapter
adds the file scope from `ENV_PATTERNS`, line boundaries, optional `export`, paired quotes and a
trailing comment. It emits ordinary RE2 variants into the single runtime catalog. The quote groups
keep delimiters out of the selected value. A file with several assignments is checked line by line.
The same names are read in YAML (rule 47 of [the benchmark](../../benchmarks/secret-detection/README.md)): two more
variants of each pattern, `daodan:<id>#yaml` and `daodan:<id>#yaml-item`, scoped to `.yaml` and `.yml` files, read the
map entry (`KEY: value`, the key quoted or not, in a list item or not: Compose's `environment`, GitHub Actions's
`env`, GitLab CI's `variables`), the entry whose `value:` is on the next line (Kubernetes's `- name: KEY`, GitLab's
`KEY:`) and Compose's list item (`- KEY=value`, quoted whole or not), with the pattern's expression and check. List
both in the pattern's identity and give them its overrides
(`test_every_named_setting_brings_its_yaml_forms_with_its_identity_and_overrides`). Not read: a Dockerfile's `ENV`,
JSON, TOML, YAML's flow collections (`{KEY: value}`, `[KEY=value]`), block scalars, explicit keys (`? KEY`),
anchors and tags, Kubernetes's `value:` before `name:` or after a comment or blank line, GitLab's `description:`
before `value:`, Compose's `- KEY="value"` and `- KEY='value'`, a scalar on the line after its key or its
`value:`, and YAML under another file name (`compose.yml.example`, `values.yaml.tpl`)
(`test_a_named_setting_outside_its_read_forms_is_a_known_gap`); a plain scalar that goes on over several lines is
masked on its first line only (`test_a_named_setting_s_plain_scalar_over_two_lines_is_a_known_gap`). The 105
projects of the benchmark hold none of these two (PyYAML's composer, 18 December 2026).

Use the existing provider ID where the credential is identifiable. For an opaque setting use
`dotenv.*` to describe its purpose. The source link for a family gives an example of that contract.
The spelling of a setting alone does not establish a provider or guarantee a particular value length.
For example, [MySQL](https://hub.docker.com/_/mysql) and [Postgres](https://hub.docker.com/_/postgres)
document different environment names for database passwords. Both use `dotenv.password`, as do the
[MariaDB image](https://mariadb.com/kb/en/mariadb-docker-environment-variables/)'s `MARIADB_ROOT_PASSWORD` and
`MARIADB_PASSWORD`. A name enters with its publisher's documentation and a literal at it in 2 of the benchmark's 105
projects (rule 49): `MSSQL_SA_PASSWORD`, `MONGO_INITDB_ROOT_PASSWORD` and the like have one or none. Microsoft
[documents](https://learn.microsoft.com/en-us/sql/linux/configure/environment-variables)
`SA_PASSWORD` as the deprecated name of `MSSQL_SA_PASSWORD`: counted by setting, not by name, they have two, which
is the owner's call.

The default `configured_literal` check requires letters and digits, paired quotes when present, and
rejects common references and repeated placeholder payloads. A leading `/` is not a reference: base64
([RFC 4648](https://www.rfc-editor.org/rfc/rfc4648#section-4)) writes 63 as `/`, so one `openssl rand -base64` value
in 64 starts with it; the placeholder policy leaves absolute paths under common folders alone. A random value
without a digit stays readable (one 20-character base64url key in 30): an entropy floor masks it, but also the
reference `settings.DB_PASSWORD` and two placeholders the tests keep readable, so taking it is the owner's
decision (rule 42 of [the benchmark](../../benchmarks/secret-detection/README.md)). The
expression sets the length and alphabet for each setting. The separate `mnemonic` check accepts 12, 15, 18, 21 or 24 space-separated
words in a named setting, using the [English BIP-39 shape](https://github.com/bitcoin/bips/blob/master/bip-0039.mediawiki).
It pairs quotes without checking dictionary membership, computing a checksum or deriving a key.
Ordinary prose matching that shape in a seed setting can be masked. A short password goes as written: a chosen
value such as `POSTGRES_PASSWORD=changethis` «still goes as the project wrote it» (the owner's rule of 10 December
2026), and at the database images' names it reads the benchmark's 105 projects hold 4 to 17 characters, under the
pattern's 20. A multiline value, a value with unsupported punctuation or one outside the reviewed path and
assignment can still be missed. Never rely on this check to classify an environment file as safe. Example files
have the same credential checks as private ones.

## Maintenance

Use the repository's `secret-catalog` agent in Codex or Claude. Its [shared instructions](../../.claude/agents/secret-catalog.md)
also work for a manual review. Work on a short branch from `develop`. Builds and tests run in GitHub Actions,
the benchmarks with external tools on Modal; locally only when the owner asks in the same request. Codex loads the
agent only in a trusted project and with the session's sandbox.

1. On a new release and at least monthly, compare the pinned release, every newer tag and upstream HEAD.
   `git ls-remote --tags --refs https://github.com/<owner>/<repo> | sed 's#.*refs/tags/##; s/-/~/' | sort -V | sed 's/~/-/'`
   lists the tags with each pre-release before its release, as SemVer orders them (a plain `sort -V` puts `v2.0.0`
   before `v2.0.0-rc.1`), and `git ls-remote https://github.com/<owner>/<repo> HEAD` gives HEAD; read a file at a tag from
   `raw.githubusercontent.com`, the npm registry or the Go module proxy. Re-check each condition the register
   sets, such as a release that was awaited. Follow the [per-source procedures](../../docs/upstream-gaps.md#following-secretlint-upstream).
   Record the date, revisions, changes taken or deferred, license and evidence there. Review changes in inputs,
   scope and capture semantics even when the upstream ID stayed the same.
2. Update the adapter's pin, URL and SHA-256 together. Check the [notices](../data/REGISTRY-NOTICES.md).
   Map each newly accepted candidate to an existing identity or give it a stable ID. A changed origin
   can retain the same Daodan ID. Reconcile retired origins and overrides. Revisit exclusions and
   unsupported expressions; a rule that rule 17 left out is weighed against the corpus and the oracle's documented
   formats too (rules 24 and 33 of the benchmark). An eligible unmapped rule or a missing mapped one stops the build.
   So does a rule key the reader does not list in `RULE_KEYS` of `patterns.py` (Betterleaks 1.x's `secretGroup`,
   which 2.0 replaced by `valueGroup`): read what it does upstream, then take it in the reader or list it among the
   keys left to the tool.
   A Betterleaks or Gitleaks pin whose generator closes its tokens with another `secretSuffix` fails
   `test_every_generated_token_ends_at_markup`: write the new suffix and its widened form in `patterns.SUFFIXES`
   and measure them again under rules 26 and 41 of [the benchmark](../../benchmarks/secret-detection/README.md#where-a-token-ends-17-december-2026).
3. For an original format, add `id`, `regex`, `keywords`, `secretGroup` and the provider URL in `source`
   to `patterns`. Add `daodan:<id>` to `identities`. A rule that replaces an upstream one (Titus's connection string
   rule, rule 35 of the benchmark) puts that one under `except`, naming the replacement, and keeps its row in
   `docs/upstream-gaps.md`. Use the LaunchDarkly example and
   [its tests](../../tests/test_secrets_own_rules.py). Include exact spans, delimiters, adjacent values,
   similarly shaped public identifiers and paths. Construct synthetic values inside tests.
   Add a [credential probe](../../benchmarks/secret-detection/README.md#stack-analyzer-credential-probes)
   for the corresponding Stack Analyzer technology when applicable. Check the per-ID CSV and the
   exact intervals in the JSON report. Revisit shared references and their `contexts`, and remove any
   resolved miss and a cause no miss names.
   Keep the case key stable when adding its expected identity. For a new scoped literal include
   the applicable path in `false_positives.check_settings` and test a different file name as a control.
4. The owner or the session that started the agent opens a PR into `develop` from the commits the agent hands over
   (`AGENTS.md`, «Agenti locali per i cataloghi»). [Secret catalog](../../.github/workflows/secret-catalog.yml)
   rebuilds the catalog and replays upstream negatives. Download the `secret-catalog` artifact for that revision.
   Read `intake.json`, the variant diff and every changed negative example. The report lists IDs added,
   removed or changed since the catalog in the checkout. A missing or unreadable baseline yields `null`. For a behavioral
   update use the [decision rules](../../benchmarks/secret-detection/README.md#decision-rule); the owner or that
   session runs `sh benchmarks/secret-detection/run.sh <private-work>` on Modal, from the command the agent hands
   over. Keep raw queues private.
5. Commit the reviewed `daodan/data/secret-patterns.json` and, when warranted, the new
   `benchmarks/secret-detection/results/false-positives.json` from Actions. Check the clean comparison
   on the final revision. Change and roll back pins, register, adapters, tests and generated data together:
   a register ahead of its pins fails `check`. A failed rebuild leaves the previous catalog intact.

## Commands

In the CI checkout the following commands serve different purposes.

```sh
python -m daodan.secrets build --report intake.json
python -m daodan.secrets check
python -m daodan.secrets classify .env .env.example
```

The [catalog workflow](../../.github/workflows/secret-catalog.yml) then runs the checks below. A local run,
when the owner asks for one, runs all of them, not a subset.

```sh
python -I benchmarks/secret-detection/false_positives.py --check-settings
python -I benchmarks/secret-detection/stack_coverage.py --out stack-coverage.json --csv stack-coverage.csv
python -m pytest -q tests/test_secrets_*.py tests/test_codebase_map_secret_mask.py tests/test_codebase_map_context_packet.py \
  tests/test_senior_review_guard.py tests/test_senior_review_html.py tests/test_codebase_map_pipeline_tree.py
```

`build` also accepts repeated `--catalogue FILE` arguments for previously downloaded inputs.
Every file must match a pin. Missing inputs are downloaded over HTTPS with an 8 MiB limit per file.
`check` works offline and validates classification, register, identities, provenance, checksum and compilation.
It writes Daodan's own variants and the overrides again from the register, and its last line names the workflow
that compares the variants of the pinned catalogues.
`classify` prints a JSON object keyed by the paths given. The same commands are available under `daodan secrets`.

## Data files

`data/secret-files.json` uses `daodan/secret-files/v1` for environment names and examples.
The secret register and runtime catalog are described [above](#secret-rules).

## Tests

`tests/test_secrets_module.py` holds the contract: no import of `daodan.core`, the command in process and in a fresh
process, the three kinds on real names, `filter_env_paths` and `find_env_shell`, what `engine_rule` writes for each
form of expression and what it refuses, the readers of Kingfisher and Titus with the secret each takes, each reader refusing a rule key it does not know, the files
`build` joins, `check` on a file `build` would not write (also a hand edit with its checksum written again; a strict
`xfail` keeps the edit of a variant read from a pinned catalogue, which only the workflow refuses) and
`build` when the download fails. On Modal,
`test_the_engine_rules_are_what_build_writes_from_the_pinned_catalogues` (in
`tests/test_codebase_map_host_programs.py`) compares `secret-patterns.json` with what `build` writes from the
catalogues. `tests/test_secrets_engine.py` holds how `Engine` takes the secret, runs a rule by its keywords and path,
counts offsets in characters, refuses what RE2 does not read and writes what RE2 reads another way: a group name
regexp2 lets stand twice, renamed in its repeats, and a negated class inside a negation, written as its members.
`tests/test_secrets_secretlint.py` holds
`translate.javascript`, each ported check on Secretlint's own ok and ng cases, a rule's line scope and resumed search,
and the sha256 guard on Secretlint's sources.
`tests/test_secrets_security_utilities.py` holds the reader of Microsoft security-utilities (what it takes, what it
reports and what it refuses) and keys rebuilt at run time as upstream's generators write them, with the Marvin32
checksum checked on upstream's own vectors: each masked whole under its identity, and the same characters without
their signature or their edges not masked.
`tests/test_secrets_channels.py` holds the formats the corpus measure had missed, each at every guarded channel.
`tests/test_codebase_map_secret_files.py` holds that the walk and the snapshot leave no file out for its name.
