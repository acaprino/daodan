# Join Secretlint's, gitleaks's and Daodan's own secret rules in one Secretlint configuration

- **Status:** Accepted
- **Date:** 2026-12-15

## Context

Daodan masks the secrets of every text that leaves for a model with the pinned Secretlint executable
([Leave no project file out for its name and mask secrets](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)).
The measure of 15 December 2026 on 80 projects ([`benchmarks/secret-detection`](../../benchmarks/secret-detection/README.md))
found no false positive of Secretlint and 12 provider tokens it missed. gitleaks, a second opinion there, found some of
them (a Google API key in two projects, a Pulumi token), and keeps 222 rules as data in `config/gitleaks.toml` (MIT).
The owner's decision the same day: Daodan keeps a module of its own that joins Secretlint's rules with the others, as
`daodan.formats` joins Linguist's catalogue with Daodan's register
([Use GitHub Linguist only as pinned static data](2026-11-27-use-github-linguist-only-as-pinned-static-data.md)), and
improves the masking without changing Secretlint. Secretlint 14 has a built-in rule that reads expressions from its
configuration, `@secretlint/secretlint-rule-pattern`.

## Decision

- `daodan.secrets` holds the rules Secretlint runs (`daodan/secrets/patterns.py`). Its register,
  `data/secret-rules.json`, kept by hand, names Secretlint's presets and rules by id (`secretlint`), gitleaks's rules
  by id (`gitleaks`) and Daodan's own expressions (`patterns`). `daodan secrets build`, a development tool, writes
  `daodan/data/secretlintrc.json` from it, the configuration `secret_mask` names; `daodan secrets check` says where the
  two disagree.
- gitleaks is data, never code: `config/gitleaks.toml` at a fixed version, checked by sha256. No gitleaks executable
  runs beside Secretlint: one engine scans and one mask covers what all the rules find.
- `patterns.convert` writes a gitleaks rule for the pattern rule only in two forms both engines read the same way: a
  token rule of gitleaks's `GenerateUniqueTokenRegex`, written with a lookahead so the match, and so the mask, is the
  token alone; and an expression without a capturing group. Any other rule is refused with its reason, never rewritten
  by hand. A rule's entropy and allowlists, which the pattern rule cannot express, are dropped.
- A gitleaks rule enters by id only after the measure (rules 7 to 12 of the benchmark): it means the same in both
  engines on the corpus and the seeded values, finds a provider token the canary preset misses and no `not_secret`.
  A rule of Daodan's own enters only for a documented shape seen in at least two projects that neither tool reads.
- Updates follow both upstreams ([Following gitleaks upstream](../upstream-gaps.md#following-gitleaks-upstream)).

## Alternatives considered

- Run gitleaks beside Secretlint: rejected; a second engine, a second process per text and a second mask to keep
  consistent with the first.
- Translate every gitleaks expression from RE2 to JavaScript: rejected; a hand-written translator of a regex dialect.
  The two forms above need none.
- Carry Secretlint's source as a subtree and add the rules there: rejected; no measured fix needs Secretlint's code
  (rule 5 of the benchmark).
- Propose each rule upstream to Secretlint and wait for a release: kept as the way to give a rule to every Secretlint
  user, no longer the only way for Daodan to take one.

## Consequences

- The first measure (15 December 2026) let in two of gitleaks's rules: `gcp-api-key` and `pulumi-api-token`, which
  find 3 of the 12 provider tokens Daodan missed on 80 projects, with no false positive. Of the 222 rules, `convert`
  writes 81 and both engines read 80 of them the same way; 77 stay candidates until a measure finds them needed.
- What gitleaks checks besides the expression is lost: entropy and allowlists. The measure counts it for each rule
  before it enters, and a rule that needs them to stay clean (as `sourcegraph-access-token` needs its keywords)
  stays out.
- `secret_mask` reports the rules taken from gitleaks as one kind, `@secretlint/secretlint-rule-pattern`: Secretlint
  names the pattern only in the message, which quotes the secret.
- A gap in a gitleaks rule is an issue upstream, as for Secretlint: its Google API key rule misses a key followed by
  `<` (a property list), which the rule proposed to Secretlint finds.
- The masking now depends on two upstreams, each followed at every release and monthly.

## Evidence

- [`benchmarks/secret-detection`](../../benchmarks/secret-detection/README.md), «gitleaks's rules in Secretlint's engine»
- [`daodan.secrets`](../../daodan/secrets/README.md#secret-rules)
- [`REGISTRY-NOTICES.md`](../../daodan/data/REGISTRY-NOTICES.md), «gitleaks»

## Related

- [Use GitHub Linguist only as pinned static data](2026-11-27-use-github-linguist-only-as-pinned-static-data.md)
- [Keep the service registry as Daodan's own data, built from pinned public catalogs](2026-12-12-keep-the-service-registry-as-daodans-own-data-built-from-pinned-public-catalogs.md)
- [Leave no project file out for its name and mask secrets and environment values](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
