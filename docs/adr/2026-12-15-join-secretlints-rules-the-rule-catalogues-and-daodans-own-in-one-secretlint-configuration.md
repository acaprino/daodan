# Join Secretlint's rules, the rule catalogues and Daodan's own in one Secretlint configuration

- **Status:** Accepted
- **Date:** 2026-12-15

## Context

Daodan masks the secrets of every text that leaves for a model with the pinned Secretlint executable
([Leave no project file out for its name and mask secrets](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)).
The measure of 15 December 2026 on 80 projects ([`benchmarks/secret-detection`](../../benchmarks/secret-detection/README.md))
found no false positive of Secretlint and 12 provider tokens it missed. Other scanners keep their rules as data:
gitleaks (222 rules, MIT), and Betterleaks, which continues it by the same author (466 rules in
`config/betterleaks.toml`, MIT), while gitleaks receives security fixes only; Kingfisher (MongoDB, Apache-2.0)
carries 105 rules of its own beside Betterleaks's.
The owner's decisions the same day: Daodan keeps a module of its own that joins Secretlint's rules with the others, as
`daodan.formats` joins Linguist's catalogue with Daodan's register
([Use GitHub Linguist only as pinned static data](2026-11-27-use-github-linguist-only-as-pinned-static-data.md)), and
improves the masking without changing Secretlint; the source is Betterleaks, not gitleaks, and Kingfisher's rules
too where they can be used as rules; and every rule of the official catalogues is taken, since a project can be any project and a corpus of a few projects says nothing against
a rule that finds nothing there. Secretlint 14 has a built-in rule that reads expressions from its configuration,
`@secretlint/secretlint-rule-pattern`.

## Decision

- `daodan.secrets` holds the rules Secretlint runs (`daodan/secrets/patterns.py`). Its register,
  `data/secret-rules.json`, kept by hand, names Secretlint's presets and rules by id (`secretlint`), the rules of
  each catalogue left out, each with its harm (`betterleaks.except`, `kingfisher.except`), and Daodan's own
  expressions (`patterns`). `daodan secrets build`, a development tool, writes `daodan/data/secretlintrc.json` from
  it, the configuration `secret_mask` names, with the catalogues it was written from; `daodan secrets check` says,
  without the network, where that file is not what `build` writes (all but which rules of a catalogue it holds and
  their expressions and keywords, which a test on Modal compares).
- A catalogue is data, never code: Betterleaks's `config/betterleaks.toml` and Kingfisher's `kingfisher.yml` and
  `veles.yml`, each at a fixed version, checked by sha256 (`patterns.SOURCES`). Neither executable runs beside
  Secretlint: one engine scans and one mask covers what all the rules find.
- Every rule Betterleaks reports and `patterns.convert` writes is taken. A `skipReport` rule is a part of another
  rule, reported only within some lines of it, which the pattern rule cannot say: the parts that are a secret
  themselves, named in the register (`components`), are taken as rules of their own; the others (a client id, a
  domain) are not.
  Betterleaks keeps the secret in a group of an RE2 expression and the pattern rule masks the whole match of a
  JavaScript one, so `daodan/secrets/translate.py` writes each expression with the context of the group as a
  lookbehind and a lookahead: the match, and so the mask, is the secret alone. Python's own parser of expressions
  reads the RE2 (the few constructs it does not read are rewritten first, with its tokenizer), and the tree is
  written with RE2's meaning of `\s`, `.`, `^` and `$`. The rule's `keywords` go with it, which the pattern rule of
  14.1.0 reads per file (its documentation says per match: the monthly review checks it). A rule the translator
  refuses stays out with its reason, never rewritten by hand. Secretlint compiles with the flag `u`, so the pinned
  executable says that every rule `convert` writes compiles (a test on Modal). A rule's `path`, the files it
  reads, goes with it as the globs of the pattern rule's `filePathGlobs`. A rule's `filter` (entropy, placeholders,
  paths), which the pattern rule cannot run, and its `validate` are not written: without a filter a rule masks
  more, never less.
- Kingfisher's rules pass through the same `convert`. They are written for Rust's `regex` without Unicode, most
  under the flag `x`, which the translator reads as Rust does; the secret is the group Kingfisher itself would
  choose. A rule Kingfisher does not show (`visible: false`) is a part of another rule and no secret. They bring no
  keywords, and Secretlint 14.1.0 finds none in an expression with a scoped flag and then runs it on every file, so
  `translate.keywords` writes them with Secretlint's own algorithm: the literals every match holds. A rule whose
  `path` names a folder is refused: Daodan hands Secretlint a file's name alone.
- A rule stays out only for a measured harm (rules 7 to 14 of the benchmark): on the corpus, or in an example its
  own catalogue gives as no secret of that rule, it finds a `not_secret`, which masks code a model reads; or it
  finds otherwise than its catalogue's own tool with the same expression, so the conversion changed its meaning. A rule of Daodan's own enters only for a documented shape seen in at least two
  projects that neither tool reads.
- Updates follow each upstream ([Following Betterleaks upstream](../upstream-gaps.md#following-betterleaks-upstream),
  [Following Kingfisher upstream](../upstream-gaps.md#following-kingfisher-upstream)).

## Alternatives considered

- Run Betterleaks beside Secretlint: rejected; a second engine, a second process per text and a second mask to keep
  consistent with the first.
- gitleaks 8.30.1's catalogue, the source of the first version of this decision: replaced by Betterleaks, which
  continues it with a catalogue twice as large.
- Let a rule in only for provider tokens it finds in two projects of the corpus, as the first version did: replaced by
  the owner's decision above; it judged the rules by a sample that cannot hold every provider.
- Write only the rules whose match is already the secret (a token between zero-width edges, or no group), the first
  version: replaced by the translator, the owner's choice; it took 163 rules of 421 and left out every rule that
  reads a key before its value.
- Go's `regexp/syntax`, RE2's own parser, in place of Python's: rejected; a compiled helper in another language for a
  development tool, and it writes RE2, not JavaScript. Python's parser reads the same expressions but a short list of
  constructs.
- Carry Secretlint's source as a subtree and add the rules there: rejected; no measured fix needs Secretlint's code
  (rule 5 of the benchmark).
- Propose each rule upstream to Secretlint and wait for a release: kept as the way to give a rule to every Secretlint
  user, no longer the only way for Daodan to take one.

## Consequences

- Of Betterleaks 1.10.1's 466 rules, 38 are parts of another rule that are no secret, one reads file paths, and
  `convert` writes 426 of the other 427 (one keeps its group inside a repetition). Eight of the 426 stay out for a
  measured harm, each named with it in the register, so the configuration holds 418 of them.
- Of Kingfisher 2.22.0's 105 rules, 19 are parts of another rule, 10 read a path that names a folder, and `convert`
  writes the other 76. Eleven stay out for a `not_secret` in an example Kingfisher itself gives as no secret of the
  rule (an identifier after a provider's prefix, a reference to a variable in the place of a password), so the
  configuration holds 65 of them and 483 rules of the two catalogues. The same translator is to read Titus's
  catalogue, whose rules need a limit of time each.
- The 483 rules cost time: on the corpus the masking takes 2.67 times what Secretlint's own rules take (2.24 with
  Betterleaks's alone; 0.10 s for a source file of 11 kB in place of 0.06 s, 1.17 s for a 3 MB bundle in place of
  0.10 s). That is over the benchmark's rule 12, which leaves the choice to the owner.
- The translator is code of Daodan's own, on a private module of Python's standard library (`re._parser`): its tests
  pin what it writes, and the measure compares each rule with Betterleaks on the corpus.
- A rule with a path runs by the name a text comes under. A tool result and a batch go to Secretlint under one
  name for several files, so `secret_mask` checks the source of such a file under its own name as well.
- What a rule's filter checks is lost: entropy, placeholders and paths, so a rule masks more than its catalogue's
  tool reports, never less. A placeholder masked is no harm; a `not_secret` is, and keeps the
  rule out.
- `secret_mask` reports the rules taken from the catalogues as one kind, `@secretlint/secretlint-rule-pattern`:
  Secretlint names the pattern in `data.PATTERN_NAME`, which it masks with the secret unless `--no-maskSecrets` is
  given, and Daodan keeps the masking on.
- A gap in a Betterleaks rule is an issue upstream and a row of [the register](../upstream-gaps.md#register-of-forks-and-gaps),
  as for Secretlint: its Google API key rule misses a key followed by `<` (a property list), which the rule proposed
  to Secretlint finds.
- The masking now depends on three upstreams, each followed at every release and monthly.

## Evidence

- [`benchmarks/secret-detection`](../../benchmarks/secret-detection/README.md), «Betterleaks's rules in Secretlint's
  engine» and «Kingfisher's rules in Secretlint's engine»
- [`daodan.secrets`](../../daodan/secrets/README.md#secret-rules)
- [`REGISTRY-NOTICES.md`](../../daodan/data/REGISTRY-NOTICES.md), «Betterleaks», «Kingfisher and Veles»

## Related

- [Use GitHub Linguist only as pinned static data](2026-11-27-use-github-linguist-only-as-pinned-static-data.md)
- [Keep the service registry as Daodan's own data, built from pinned public catalogs](2026-12-12-keep-the-service-registry-as-daodans-own-data-built-from-pinned-public-catalogs.md)
- [Leave no project file out for its name and mask secrets and environment values](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
