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
Python engine of Daodan's own for the catalogues' rules, and then (the card «Sì, porta anche Secretlint») for
Secretlint's own rules too, so that Secretlint's executable leaves Daodan.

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
- Secretlint's rules are data too: `daodan/secrets/secretlint.py` reads each rule's expressions from its npm package
  `@secretlint/core` at a pinned version and sha256, with tree-sitter's TypeScript grammar. `translate.javascript`
  writes them for RE2: a lookbehind or lookahead at an edge becomes a consumed group around the secret, and the
  engine resumes the search as JavaScript's `g` does (`Rule.behind`); a rule of scope `line` runs on each line that
  holds its keyword (`Rule.line`). What a rule's `report` checks (a CRC-32, a decoded JSON, a length, a placeholder)
  is ported to `daodan/secrets/checks.py` (`Rule.check`). Each rule's `index.ts` is pinned by its sha256: a rule
  that changes upstream stops `build` until it is ported again.
- `daodan secrets build` writes every rule to `daodan/data/secret-patterns.json`, with each source's version, files
  and sha256. `secret_mask` runs the engine alone, in its own process: no program starts, and no
  `secretlint-disable` in a project turns a rule off. Daodan's own rules (`patterns` in the register, the source
  `daodan`) are written in Betterleaks's form, each with the provider's page that gives the format, and run there
  too: the first is LaunchDarkly's SDK key, `sdk-` and a UUID (the owner's decision of 16 December 2026).
- A secret that is a placeholder is no finding, whichever rule found it: `build` reads the placeholders of
  Betterleaks's catalogue filter (a variable, a template, a run of one letter, `true`, the alphabet) with
  tree-sitter's JavaScript grammar, and the engine drops a secret they find (`engine.Placeholders`). The rules' own
  filters, an entropy or what a value must hold, are not run: they would let a secret through (the owner's choice
  of 16 December 2026, «Solo i segnaposto»).
- A rule enters by the benchmark's rules 18 to 21: RE2 compiles it; on the corpus it finds what its catalogue's
  own tool finds, or the difference is labelled; no rule takes over 1 s on one file; the whole engine takes no more
  time than the rules did in Secretlint; a rule of Secretlint finds, on Secretlint's own snapshot inputs and on the
  corpus, the same ranges as Secretlint's executable.

## Alternatives considered

- Keep the rules in Secretlint's pattern rule: rejected; a JavaScript engine for a Python tool, and five times the
  time of Secretlint's own rules.
- Python's `re`: rejected; backtracking, so one rule can take seconds on a long line, and it reads RE2's syntax
  otherwise in places.
- Run Betterleaks, Kingfisher or Titus as executables: rejected; three processes per text, three masks to keep
  consistent, and a Go or Rust executable for each platform.
- Keep Secretlint's executable for its own rules: rejected by the owner; a JavaScript runtime per text beside the
  engine, and two masks.
- Run Secretlint's `report` functions in a JavaScript engine: rejected; the runtime this decision removes.

## Consequences

- The engine holds 818 rules: Secretlint 57 (37 rules), Betterleaks 419 of 422, Kingfisher 74 of 86, Titus 267
  of 474, Daodan 1. Titus's `kingfisher.launchdarkly.2` is out: it masks LaunchDarkly's client-side ID, which the
  provider says need not be kept secret. Two rules Secretlint ran are refused by RE2: `titus.http-json.1` (a lookaround) and Kingfisher's `jdbc-query` (a nested
  repetition RE2 caps).
- On the corpus the 761 rules take 79 s, and with Secretlint's own rules 119 s in place of 207 s. A 3 MB bundle
  takes 0.78 s in place of 4.58 s. The slowest rule takes 0.095 s on one file.
- A rule runs with its catalogue's groups, so the mask is the secret its tool reports, and the measure compares
  each rule's ranges with that tool's.
- Secretlint's executable left Daodan on 16 December 2026, with `daodan/data/secretlintrc.json`. On Secretlint's
  own 193 snapshot inputs the engine finds the same ranges with the same rules, and on the 80 projects of the corpus
  the same 138 findings, in 27.3 s against 40.3 s for the executable. With the placeholders, 5 snapshot inputs
  differ: a sample key that holds the alphabet, which Betterleaks's filter calls a placeholder.
- Of the 1,635 examples the catalogues give as no secret, the engine masks 288 (325 without the placeholders):
  placeholders a rule's own filter drops and sample keys of a real shape. Three rules mask code there
  (Betterleaks's and Titus's Vault rules `s.makeKubeConfigController`, Titus's URL rule a port); they stay, since
  without them Vault's legacy tokens and passwords in URLs go unmasked. The list is a test: a new false positive fails it.
- Where Secretlint changes a rule, Daodan ports it by hand: the sha256 of `PORTS` says which
  ([Following Secretlint upstream](../upstream-gaps.md#following-secretlint-upstream)).

## Evidence

- [`benchmarks/secret-detection`](../../benchmarks/secret-detection/README.md), «The catalogues' rules in Daodan's
  engine», «Secretlint's rules in Daodan's engine» and «False positives: the catalogues' negative examples»
- [`daodan.secrets`](../../daodan/secrets/README.md#secret-rules)

## Related

- [Join Secretlint's rules, the rule catalogues and Daodan's own in one Secretlint configuration](2026-12-15-join-secretlints-rules-the-rule-catalogues-and-daodans-own-in-one-secretlint-configuration.md)
- [Leave no project file out for its name and mask secrets and environment values](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
