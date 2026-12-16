# Join Secretlint's rules, the rule catalogues and Daodan's own in one Secretlint configuration

- **Status:** Accepted; its Secretlint configuration superseded by [Run the rule catalogues in Daodan's own engine](2026-12-16-run-the-rule-catalogues-in-daodans-own-engine.md) (16 December 2026)
- **Date:** 2026-12-15

## Context

Daodan masks the secrets of every text that leaves for a model with the pinned Secretlint executable
([Leave no project file out for its name and mask secrets](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)).
The measure of 15 December 2026 on 80 projects ([`benchmarks/secret-detection`](../../benchmarks/secret-detection/README.md))
found no false positive of Secretlint and 12 provider tokens it missed. Other scanners keep their rules as data:
gitleaks (222 rules, MIT), and Betterleaks, which continues it by the same author (466 rules in
`config/betterleaks.toml`, MIT), while gitleaks receives security fixes only; Kingfisher (MongoDB, Apache-2.0)
carries 105 rules of its own beside Betterleaks's; Titus (Praetorian, Apache-2.0) carries 544, 295 of them
taken from an older Kingfisher.
The owner's decisions the same day: Daodan keeps a module of its own that joins Secretlint's rules with the others, as
`daodan.formats` joins Linguist's catalogue with Daodan's register
([Use GitHub Linguist only as pinned static data](2026-11-27-use-github-linguist-only-as-pinned-static-data.md)), and
improves the masking without changing Secretlint; the source is Betterleaks, not gitleaks, and Kingfisher's rules
and Titus's too where they can be used as rules; and every rule of the official catalogues is taken, since a project can be any project and a corpus of a few projects says nothing against
a rule that finds nothing there. Secretlint 14 has a built-in rule that reads expressions from its configuration,
`@secretlint/secretlint-rule-pattern`.

## Decision

- `daodan.secrets` holds the rules the masking runs (`daodan/secrets/patterns.py`). Its register,
  `data/secret-rules.json`, kept by hand, names Secretlint's presets and rules by id (`secretlint`), the rules of
  each catalogue left out, each with its harm (`betterleaks.except`, `kingfisher.except`, `titus.except`), and Daodan's own
  expressions (`patterns`). `daodan secrets build`, a development tool, writes from it
  `daodan/data/secret-patterns.json`, every rule that Daodan's engine runs ([Run the rule catalogues in Daodan's own engine](2026-12-16-run-the-rule-catalogues-in-daodans-own-engine.md));
  `daodan secrets check` says, without the network, where that file is not what `build` writes (all but which
  rules of a catalogue they hold and their expressions and keywords, which a test on Modal compares).
- A catalogue is data, never code: Betterleaks's `config/betterleaks.toml`, Kingfisher's `kingfisher.yml` and
  `veles.yml`, and Titus's Go module, each at a fixed version, checked by sha256 (`patterns.SOURCES`). No executable of a catalogue's tool runs: one mask covers what all the rules find.
- Every rule Betterleaks reports and the engine runs is taken. A `skipReport` rule is a part of another
  rule, reported only within some lines of it, which the engine does not say: the parts that are a secret
  themselves, named in the register (`components`), are taken as rules of their own; the others (a client id, a
  domain) are not.
  A rule's `filter` (entropy, placeholders, paths) and its `validate` are not run: without a filter a rule masks
  more, never less.
- Kingfisher's rules are written for Rust's `regex` without Unicode, most under the flag `x`; the secret is the
  group Kingfisher itself would choose. A rule Kingfisher does not show (`visible: false`) is a part of another
  rule and no secret.
- Titus's rules (Praetorian, Apache-2.0) are read from its Go module at a fixed version, `pkg/rule/rules/*.yml`, in
  Titus's dialect: Go's `regexp2` with RE2's syntax and `Multiline`. A rule Titus does not report by default
  (hidden, noisy, or outside its default ruleset) is not taken.
- A rule stays out only for a measured harm (rules 7 to 20 of the benchmark): on the corpus, or in an example its
  own catalogue gives as no secret of that rule, it finds a `not_secret`, which masks code a model reads; or it
  finds otherwise than its catalogue's own tool with the same expression, so the engine changed its meaning. A rule of Daodan's own enters only for a documented shape seen in at least two
  projects that neither tool reads.
- Updates follow each upstream ([Following Betterleaks upstream](../upstream-gaps.md#following-betterleaks-upstream),
  [Following Kingfisher upstream](../upstream-gaps.md#following-kingfisher-upstream),
  [Following Titus upstream](../upstream-gaps.md#following-titus-upstream)).

## Alternatives considered

- Run Betterleaks beside Secretlint: rejected; a second engine, a second process per text and a second mask to keep
  consistent with the first.
- gitleaks 8.30.1's catalogue, the source of the first version of this decision: replaced by Betterleaks, which
  continues it with a catalogue twice as large.
- Let a rule in only for provider tokens it finds in two projects of the corpus, as the first version did: replaced by
  the owner's decision above; it judged the rules by a sample that cannot hold every provider.
- Carry Secretlint's source as a subtree and add the rules there: rejected; no measured fix needs Secretlint's code
  (rule 5 of the benchmark).
- Propose each rule upstream to Secretlint and wait for a release: kept as the way to give a rule to every Secretlint
  user, no longer the only way for Daodan to take one.

## Consequences

- Of Betterleaks 1.10.1's 466 rules, 38 are parts of another rule that are no secret and one reads file paths; the
  engine runs 419 of the others. Of Kingfisher 2.22.0's 105 rules, 19 are parts of another rule and the engine runs
  74. Of Titus 1.3.1's 544 rules, 474 are reported by default and the engine runs 268. Each rule left out is named in
  the register with its harm or its reason.
- A tool result goes to the engine under one name for several files, so `secret_mask` checks the source of such a
  file under its own name as well.
- What a rule's filter checks is lost: entropy, placeholders and paths, so a rule masks more than its catalogue's
  tool reports, never less. A placeholder masked is no harm; a `not_secret` is, and keeps the rule out.
- A gap in a catalogue's rule is an issue upstream and a row of [the register](../upstream-gaps.md#register-of-forks-and-gaps),
  as for Secretlint: Betterleaks's Google API key rule misses a key followed by `<` (a property list), which the
  rule proposed to Secretlint finds.
- The masking now depends on four upstreams, each followed at every release and monthly.

## Evidence

- [`benchmarks/secret-detection`](../../benchmarks/secret-detection/README.md), «The catalogues' rules in Daodan's
  engine»
- [`daodan.secrets`](../../daodan/secrets/README.md#secret-rules)
- [`REGISTRY-NOTICES.md`](../../daodan/data/REGISTRY-NOTICES.md), «Betterleaks», «Kingfisher and Veles», «Titus»

## Related

- [Run the rule catalogues in Daodan's own engine](2026-12-16-run-the-rule-catalogues-in-daodans-own-engine.md)

- [Use GitHub Linguist only as pinned static data](2026-11-27-use-github-linguist-only-as-pinned-static-data.md)
- [Keep the service registry as Daodan's own data, built from pinned public catalogs](2026-12-12-keep-the-service-registry-as-daodans-own-data-built-from-pinned-public-catalogs.md)
- [Leave no project file out for its name and mask secrets and environment values](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
