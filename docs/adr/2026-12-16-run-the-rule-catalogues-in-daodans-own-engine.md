# Run the rule catalogues in Daodan's own engine

- **Status:** Accepted
- **Date:** 2026-12-16

## Context

Daodan takes the rules of Betterleaks, Kingfisher and Titus as data
([Join Secretlint's rules, the rule catalogues and Daodan's own](2026-12-15-join-secretlints-rules-the-rule-catalogues-and-daodans-own-in-one-secretlint-configuration.md)).
Until this decision Secretlint's pattern rule ran them. That rule masks the whole match of a JavaScript
expression, so each rule's context had to be written as a lookbehind and a lookahead. Each expression then ran
over the whole text: the masking took 5.13 times what Secretlint's own rules take, and a 3 MB bundle took 4.58 s
in place of 0.09 s. On 16 December 2026 the owner asked why a Python tool masks through JavaScript. He chose a
Python engine of Daodan's own for the catalogues' rules, with Secretlint's own rules ported after them.

## Decision

- `daodan/secrets/engine.py` runs the catalogues' rules in RE2 (`google-re2`, the engine Betterleaks compiles its
  rules with). Each rule runs as its catalogue writes it, with its groups. The secret is the group its own tool
  takes (`Rule.take`: Betterleaks's first non-empty group, Kingfisher's named group, Titus's `SecretCapture`).
- One Aho-Corasick pass (`pyahocorasick`) finds which rules' keywords a text holds, and only those run. A rule's
  keywords are its own, else the literals every match of its expression holds (`translate.keywords`). A rule with a
  `path` runs only on the texts whose name it finds.
- `translate.re2` writes an expression in RE2's syntax: Rust's `x` and regexp2's `Multiline` written out, a count
  over 1000 left open. A lookaround, which RE2 does not read, refuses the rule with its reason. The translator to
  JavaScript is gone.
- `daodan secrets build` writes the engine's rules to `daodan/data/secret-patterns.json`, with each catalogue's
  version, files and sha256. `secret_mask` runs the engine and Secretlint on the same text, and one mask covers
  what both find. Secretlint keeps its own rules and Daodan's own patterns until they are ported.
- A rule enters by the benchmark's rules 18 to 20: RE2 compiles it; on the corpus it finds what its catalogue's
  own tool finds, or the difference is labelled; no rule takes over 1 s on one file; the whole engine takes no more
  time than the rules did in Secretlint.

## Alternatives considered

- Keep the rules in Secretlint's pattern rule: rejected; a JavaScript engine for a Python tool, and five times the
  time of Secretlint's own rules.
- Python's `re`: rejected; backtracking, so one rule can take seconds on a long line, and it reads RE2's syntax
  otherwise in places.
- Run Betterleaks, Kingfisher or Titus as executables: rejected; three processes per text, three masks to keep
  consistent, and a Go or Rust executable for each platform.

## Consequences

- The engine holds 761 rules: Betterleaks 419 of 422, Kingfisher 74 of 86, Titus 268 of 474. Two rules
  Secretlint ran are refused by RE2: `titus.http-json.1` (a lookaround) and Kingfisher's `jdbc-query` (a nested
  repetition RE2 caps).
- On the corpus the 761 rules take 79 s, and with Secretlint's own rules 119 s in place of 207 s. A 3 MB bundle
  takes 0.78 s in place of 4.58 s. The slowest rule takes 0.095 s on one file.
- A rule runs with its catalogue's groups, so the mask is the secret its tool reports, and the measure compares
  each rule's ranges with that tool's.
- Two engines mask until Secretlint's own rules are ported. Then Secretlint's executable leaves Daodan.

## Evidence

- [`benchmarks/secret-detection`](../../benchmarks/secret-detection/README.md), «The catalogues' rules in Daodan's
  engine»
- [`daodan.secrets`](../../daodan/secrets/README.md#secret-rules)

## Related

- [Join Secretlint's rules, the rule catalogues and Daodan's own in one Secretlint configuration](2026-12-15-join-secretlints-rules-the-rule-catalogues-and-daodans-own-in-one-secretlint-configuration.md)
- [Leave no project file out for its name and mask secrets and environment values](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
