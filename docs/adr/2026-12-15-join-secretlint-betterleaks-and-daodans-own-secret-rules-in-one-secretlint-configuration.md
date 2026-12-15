# Join Secretlint's, Betterleaks's and Daodan's own secret rules in one Secretlint configuration

- **Status:** Accepted
- **Date:** 2026-12-15

## Context

Daodan masks the secrets of every text that leaves for a model with the pinned Secretlint executable
([Leave no project file out for its name and mask secrets](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)).
The measure of 15 December 2026 on 80 projects ([`benchmarks/secret-detection`](../../benchmarks/secret-detection/README.md))
found no false positive of Secretlint and 12 provider tokens it missed. Other scanners keep their rules as data:
gitleaks (222 rules, MIT), and Betterleaks, which continues it by the same author (466 rules in
`config/betterleaks.toml`, MIT), while gitleaks receives security fixes only.
The owner's decisions the same day: Daodan keeps a module of its own that joins Secretlint's rules with the others, as
`daodan.formats` joins Linguist's catalogue with Daodan's register
([Use GitHub Linguist only as pinned static data](2026-11-27-use-github-linguist-only-as-pinned-static-data.md)), and
improves the masking without changing Secretlint; the source is Betterleaks, not gitleaks; and every rule of the
official catalogues is taken, since a project can be any project and a corpus of a few projects says nothing against
a rule that finds nothing there. Secretlint 14 has a built-in rule that reads expressions from its configuration,
`@secretlint/secretlint-rule-pattern`.

## Decision

- `daodan.secrets` holds the rules Secretlint runs (`daodan/secrets/patterns.py`). Its register,
  `data/secret-rules.json`, kept by hand, names Secretlint's presets and rules by id (`secretlint`), the Betterleaks
  rules left out, each with its harm (`betterleaks.except`), and Daodan's own expressions (`patterns`).
  `daodan secrets build`, a development tool, writes `daodan/data/secretlintrc.json` from it, the configuration
  `secret_mask` names, with the catalogue it was written from; `daodan secrets check` says, without the network, where
  that file is not what `build` writes (all but which Betterleaks rules it holds and their expressions and keywords,
  which a test on Modal compares).
- Betterleaks is data, never code: `config/betterleaks.toml` at a fixed version, checked by sha256. No Betterleaks
  executable runs beside Secretlint: one engine scans and one mask covers what all the rules find.
- Every rule Betterleaks reports (not `skipReport`, a part of another rule) and `patterns.convert` writes is taken.
  `convert` writes a rule only in two forms: a token rule of Betterleaks's `GenerateUniqueTokenRegex`, written with a
  lookahead so the match, and so the mask, is the token alone; and an expression without a capturing group; each
  with the rule's `keywords`, which the pattern rule of 14.1.0 reads per file (its documentation says per match: the
  monthly review checks it). Any other rule is refused with its reason, never rewritten by hand. Secretlint compiles
  with the flag `u`, so the pinned executable says that every rule `convert` writes compiles (a test on Modal). A
  rule's `filter` (entropy, placeholders, paths), which the pattern rule cannot run, and its `validate` are not
  written: without a filter a rule masks more, never less.
- A rule stays out only for a harm measured on the corpus (rules 7 to 12 of the benchmark): it finds a `not_secret`,
  which masks code a model reads, or it finds otherwise than Betterleaks with the same expression and keywords, so the
  conversion changed its meaning. A rule of Daodan's own enters only for a documented shape seen in at least two
  projects that neither tool reads.
- Updates follow both upstreams ([Following Betterleaks upstream](../upstream-gaps.md#following-betterleaks-upstream)).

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

- Of Betterleaks 1.10.1's 466 rules, 44 are `skipReport` and `convert` writes 163 of the others; the rest keep the
  secret in a group inside a wider match, or use a construct JavaScript reads otherwise. The owner chose to take them
  too through a translator of the RE2 dialect, written with Python's parser and checked on the catalogues' own
  examples, the same that will read Kingfisher's and Titus's catalogues; until it lands they are out with their
  reason.
- What Betterleaks checks besides the expression and its keywords is lost: entropy, placeholders and paths, so a rule
  masks more than Betterleaks reports, never less. A placeholder masked is no harm; a `not_secret` is, and keeps the
  rule out.
- `secret_mask` reports the rules taken from Betterleaks as one kind, `@secretlint/secretlint-rule-pattern`:
  Secretlint names the pattern in `data.PATTERN_NAME`, which it masks with the secret unless `--no-maskSecrets` is
  given, and Daodan keeps the masking on.
- A gap in a Betterleaks rule is an issue upstream and a row of [the register](../upstream-gaps.md#register-of-forks-and-gaps),
  as for Secretlint: its Google API key rule misses a key followed by `<` (a property list), which the rule proposed
  to Secretlint finds.
- The masking now depends on two upstreams, each followed at every release and monthly.

## Evidence

- [`benchmarks/secret-detection`](../../benchmarks/secret-detection/README.md), «Betterleaks's rules in Secretlint's engine»
- [`daodan.secrets`](../../daodan/secrets/README.md#secret-rules)
- [`REGISTRY-NOTICES.md`](../../daodan/data/REGISTRY-NOTICES.md), «Betterleaks»

## Related

- [Use GitHub Linguist only as pinned static data](2026-11-27-use-github-linguist-only-as-pinned-static-data.md)
- [Keep the service registry as Daodan's own data, built from pinned public catalogs](2026-12-12-keep-the-service-registry-as-daodans-own-data-built-from-pinned-public-catalogs.md)
- [Leave no project file out for its name and mask secrets and environment values](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
