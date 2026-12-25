# Mask with one catalogue of pinned rule sources, run in Daodan's own engine

- **Status:** Accepted
- **Date:** 2026-12-16

## Context

Daodan masks the secrets of every text that leaves for a model
([Leave no project file out for its name; mask secrets with Daodan's engine, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)).
It did so with the pinned Secretlint executable. The measure of 15 December 2026 on 80 projects
([`benchmarks/secret-detection`](../../benchmarks/secret-detection/README.md)) found no false positive of Secretlint
and 12 provider tokens it missed. Other scanners keep their rules as data: gitleaks and Betterleaks, which continues
it by the same author (MIT), Kingfisher (MongoDB, Apache-2.0) and Titus (Praetorian, Apache-2.0).

The owner's decisions of that day: Daodan keeps a module of its own that joins Secretlint's rules with the others, as
`daodan.formats` joins Linguist's catalogue with Daodan's register
([Use GitHub Linguist only as pinned static data](2026-11-27-use-github-linguist-only-as-pinned-static-data.md)); and
every rule of the official catalogues is taken, since a project can be any project and a corpus of a few projects says
nothing against a rule that finds nothing there.

Secretlint's pattern rule could run the catalogues' rules, but it masks the whole match of a JavaScript expression.
Each rule's context had to be written as a lookbehind and a lookahead, and each expression ran over the whole text:
the masking took 5.13 times what Secretlint's own rules take, and a 3 MB bundle took 4.58 s in place of 0.09 s. On
16 December 2026 the owner asked why a Python tool masks through JavaScript, and chose a Python engine of Daodan's own
for the catalogues' rules and then for Secretlint's rules too.

## Decision

- **One module holds the rules.** `daodan.secrets` (`daodan/secrets/patterns.py`) keeps a register by hand,
  `daodan/secrets/data/secret-rules.json`. It names the Secretlint rules taken (`secretlint`), for each other source
  the rules left out, each with its harm (`<source>.except`), the parts of Betterleaks's rules taken as rules of their
  own (`betterleaks.components`), Daodan's own expressions (`patterns`), the placeholders (`placeholders`), the reviewed
  masking decisions (`overrides`) and the credential types (`identities`).
- **The catalogue is built, and checked offline.** `python -m daodan.secrets build`, a development tool, writes
  `daodan/data/secret-patterns.json` from the register: every rule the engine runs, with each source's version, files
  and sha256. `python -m daodan.secrets check` says, without the network, where that file is not what `build` writes.
  The variants read from a source's file cannot be written again offline: `.github/workflows/secret-catalog.yml`
  rebuilds and compares them on each pull request into `develop` (`patterns.WORKFLOW`).
- **A source is data, never code.** `patterns.SOURCES` pins each one at a version and checks its files by sha256:
  Secretlint's npm package `@secretlint/core`, Betterleaks's `config/betterleaks.toml`, gitleaks's
  `config/gitleaks.toml`, Kingfisher's `kingfisher.yml` and `veles.yml`, Titus's Go module and Microsoft
  security-utilities' `PreciselyClassifiedSecurityKeys.json`. No executable of a source's tool runs, and
  `secret_mask` starts no program: one mask covers what all the rules find, and no suppression comment in a project
  turns a rule off.
- **Daodan's engine runs every rule.** `daodan/secrets/engine.py` runs each rule in RE2 (`google-re2`) as its source
  writes it, with its groups. The secret is the group the rule's own tool takes (`Rule.take`), unless an override of
  the register names another. One Aho-Corasick pass (`pyahocorasick`) finds which rules' keywords a text holds, and
  only those run. A rule's keywords are its own, else the literals every match of its expression holds
  (`translate.keywords`). A rule with a `path` runs only on the texts whose name it finds. A run of base64 that is
  text is decoded and read with the same rules, two levels deep (`DECODE_DEPTH`).
- **Expressions are translated, never rewritten by hand.** `translate.re2` writes an expression in RE2's syntax:
  Rust's `x` and regexp2's `Multiline` written out, a count over 1000 left open. A lookaround RE2 does not read
  refuses the rule with its reason.
- **Secretlint's rules are data too.** `daodan/secrets/secretlint.py` reads each rule's expressions from the pinned
  package with tree-sitter's TypeScript grammar. `translate.javascript` writes them for RE2: a lookbehind or lookahead
  at an edge becomes a consumed group around the secret, and the engine resumes the search as JavaScript's `g` does
  (`Rule.behind`); a rule of scope `line` runs on each line that holds its keyword (`Rule.line`). What a rule's
  `report` checks (a CRC-32, a decoded JSON, a length) is ported to `daodan/secrets/checks.py` (`Rule.check`). Each
  rule's `index.ts` is pinned by its sha256 (`secretlint.PORTS`): a rule that changes upstream stops `build` until it
  is ported again.
- **Which rules run.** Every rule a source reports by default and RE2 compiles is taken. A part of another rule
  (Betterleaks's `skipReport`, Kingfisher's `visible: false`) is taken only where it is a secret itself and the
  register names it. A rule Titus does not report by default (hidden, noisy, or outside its default ruleset) is not
  taken. A rule of gitleaks, the predecessor of Betterleaks, that differs from Betterleaks's runs only once the
  register's `identities` name it (`patterns.entries`). Any other rule stays out only for a measured harm, written
  beside its id in the register: on the corpus, or in an example its own source gives as no secret, it masks code a
  model reads, or it finds otherwise than its source's own tool. Daodan's own rules are written in Betterleaks's
  form, each with the publisher's page that gives the format.
- **A placeholder is no finding, whichever rule found it.** The register's `placeholders` apply across sources
  (`engine.Placeholders`). A rule's own filter, an upstream entropy threshold and a network validator have no
  authority over masking: they would let a secret through.
- **One identity for each credential type.** `identities` maps a Daodan ID to the origins that recognise the
  credential. The name of a scanner never appears in what `secret_mask.masked` reports.
- **Updates follow each upstream** ([Maintaining the Daodan secret catalog](../upstream-gaps.md#maintaining-the-daodan-secret-catalog)
  and the sections after it), with the `secret-catalog` agent ([maintenance](../../daodan/secrets/README.md#maintenance)).

## Alternatives considered

- Keep the rules in Secretlint's pattern rule: rejected; a JavaScript engine for a Python tool, and five times the
  time of Secretlint's own rules.
- Python's `re`: rejected; backtracking, so one rule can take seconds on a long line, and it reads RE2's syntax
  otherwise in places.
- Run Betterleaks, Kingfisher or Titus as executables: rejected; a process per tool for each text, as many masks to
  keep consistent, and a Go or Rust executable for each platform.
- Keep Secretlint's executable for its own rules: rejected by the owner; a JavaScript runtime per text beside the
  engine, and two masks.
- Run Secretlint's `report` functions in a JavaScript engine: rejected; the runtime this decision removes.
- Run each rule's own filter (an entropy, what a value must hold): rejected by the owner («Solo i segnaposto»); a
  filter would let a secret through.
- Let a rule in only for provider tokens it finds in two projects of the corpus: rejected by the owner; it judges the
  rules by a sample that cannot hold every provider.
- Carry Secretlint's source as a subtree and add the rules there: rejected; no measured fix needs Secretlint's code
  (rule 5 of the benchmark).
- Propose each rule upstream to Secretlint and wait for a release: kept as the way to give a rule to every Secretlint
  user, not as the way Daodan takes one.

## Consequences

- A rule runs with its source's groups, so the mask is the secret its tool reports, and the measure compares each
  rule's ranges with that tool's.
- Without the rules' filters a rule masks more than its source's tool reports, never less. A placeholder masked is no
  harm; code masked is, and keeps the rule out. The examples the sources give as no secret that the engine still masks
  are a list a test holds: a new false positive fails it.
- A tool result goes to the engine under one name for several files, so `secret_mask` checks the source of such a
  file under its own name as well (`secret_mask.read_by_name`).
- Where Secretlint changes a rule, Daodan ports it by hand: the sha256 of `PORTS` says which
  ([Following Secretlint upstream](../upstream-gaps.md#following-secretlint-upstream)).
- A gap in a source's rule is an issue upstream and a row of
  [the register](../upstream-gaps.md#register-of-forks-and-gaps).
- The masking depends on every pinned source, each followed at every release and monthly.
- How many rules each source gives, which are left out and why is read in the register and in the generated
  catalogue, not here.

## Evidence

- [`benchmarks/secret-detection`](../../benchmarks/secret-detection/README.md), «The catalogues' rules in Daodan's
  engine», «Secretlint's rules in Daodan's engine» and «False positives: the catalogues' negative examples»
- [`daodan.secrets`](../../daodan/secrets/README.md#secret-rules)
- [`REGISTRY-NOTICES.md`](../../daodan/data/REGISTRY-NOTICES.md)
- [`tests/test_secrets_catalog.py`](../../tests/test_secrets_catalog.py),
  [`tests/test_secrets_engine.py`](../../tests/test_secrets_engine.py),
  [`tests/test_secrets_secretlint.py`](../../tests/test_secrets_secretlint.py),
  [`tests/test_secrets_false_positives.py`](../../tests/test_secrets_false_positives.py)

## Related

- [Leave no project file out for its name; mask secrets with Daodan's engine, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
- [Withhold a PKCS#12 key store whole, and name what stays unread](2026-12-21-withhold-a-pkcs12-key-store-whole-and-name-what-stays-unread.md)
- [Use GitHub Linguist only as pinned static data](2026-11-27-use-github-linguist-only-as-pinned-static-data.md)
- [Keep the service registry as Daodan's own data, built from pinned public catalogs and its own additions](2026-12-12-keep-the-service-registry-as-daodans-own-data-built-from-pinned-public-catalogs.md)
