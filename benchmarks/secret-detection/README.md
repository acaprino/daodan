# Where Secretlint misses a secret or masks what is not one

## Question

Daodan masks the secrets of a text before it leaves for a model with Secretlint alone (`daodan/core/secret_mask.py`,
the recommended preset). Which secrets does Secretlint miss in the projects Daodan reads (false negatives), which
texts does it mask that are not secrets (false positives), and which of those can be fixed where Secretlint keeps
its rules, upstream, without a second rule in Daodan?

## Component

- `daodan/core/secret_mask.py`: the pinned executable (`VERSION`, `ASSETS`), one process per text, the ranges masked.
- `daodan/data/secretlintrc.json`: the rules turned on, written since this measure from
  `daodan/secrets/data/secret-rules.json` (at the time, `@secretlint/secretlint-rule-preset-recommend` alone).
- The register and the upstream review in [`docs/upstream-gaps.md`](../../docs/upstream-gaps.md) («Following
  Secretlint upstream»).

## Method

Nothing of a project runs: the three scanners only read its tracked files.

**Corpus.** Every third project of `examples/` in alphabetical order, 80 of 238, chosen before any measure and kept
by name (`CASES` in `measure.py`). Each is fetched at the commit of its `source.json`, as `box-context/cases.py` does.

**Scanners**, each at a pinned release checked by its sha256 (`TOOLS` in `measure.py`):

- Secretlint 14.0.1 with Daodan's configuration: what Daodan masks today (`daodan`);
- Secretlint 14.1.0 with the canary preset, which holds the recommended rules and the new ones (`canary`);
- gitleaks 8.30.1 (`gitleaks dir`) and TruffleHog 3.100.1 (`trufflehog filesystem --no-verification`): second
  opinions in this measure. gitleaks's rules became a source of rules in the next one
  ([gitleaks's rules in Secretlint's engine](#gitleakss-rules-in-secretlints-engine)).

**Findings.** A finding is a file, a line, the scanner's rule and the sha256 of the matched value. Nothing of the
value is written in the repository: the results hold the hash, its length and the rule. Two findings are the same
secret when the hash matches, or when the file and the line match.

**Labels.** Every finding of `daodan` and `canary`, and every finding of a second opinion that `daodan` lacks, gets
one label, read in the project at its line (`labels.json`):

- `provider_token`: a credential with a shape its provider documents (a prefix, a checksum, a key block), a test
  fixture included when it has that shape;
- `chosen_secret`: a secret without a fixed shape: a password a project chose (`POSTGRES_PASSWORD=changethis`), a
  key whose provider documents no prefix (32 hex characters);
- `placeholder`: a value written to stand for one: `your-api-key`, `[password]`, `user:pass`, `****`, a run of
  `1234567890` or `XXXX`, a key block cut short, a token split across two literals;
- `not_secret`: code or data that is no credential (an integrity hash, a commit, an identifier, a UUID).

A label says what the text is, not whether the secret is live: nothing is verified against a provider. The URLs
with a password (`Postgres`, `URI`, `BasicAuth` and the like) are labelled by their password: `placeholder` when it
is one of the words above, `chosen_secret` otherwise, `not_secret` without one.

**Contexts.** `seeded.py` takes, from Secretlint's own tests at v14.1.0
(`packages/@secretlint/core/test/builtin/rules/*/snapshots/ng.*`), one value per message that a rule reports on a
single line, and writes it in twelve contexts a project uses (a bare line, `.env` with and without quotes, YAML,
JSON, Python, JavaScript, a comment, a URL query, an `Authorization` header, a value between commas, a value inside
a longer string). A value its rule finds bare and misses in a context is a context miss of that rule.

```sh
python -I benchmarks/secret-detection/measure.py <work> --out benchmarks/secret-detection/results/corpus.json
python -I benchmarks/secret-detection/seeded.py <work> --out benchmarks/secret-detection/results/seeded.json
```

`<work>` is a folder outside the repository: the projects, the scanners and the raw findings with their lines stay
there. The measure that holds a result runs on Modal:
`modal run tests/modal_pytest.py --command "python -I benchmarks/secret-detection/measure.py /tmp/work --out benchmarks/secret-detection/results/corpus.json" --fetch benchmarks/secret-detection/results/corpus.json`.

## Decision rule

Written on 15 December 2026, before any measure. «In scope» means a `provider_token`; `chosen_secret` is outside
Secretlint by the owner's rule of 10 December 2026 and outside these rules.

1. A false negative on a value whose provider a Secretlint rule already covers (a context miss, or a variant of the
   format the rule does not read) is an issue and a pull request upstream, with the case as the rule's test. Daodan
   adds nothing; it moves to the release that holds the fix.
2. A false negative on a provider with a documented shape that no rule covers, seen in at least 2 projects, is a pull
   request upstream for a new rule in the canary preset. Seen in one project, it stays a gap with its cause.
3. A rule of the canary preset enters `daodan/data/secretlintrc.json`, by its id, only with no `not_secret` finding
   on the corpus.
4. A false positive (`not_secret`) that masks text Daodan reads (an identifier, a hash a graph or a version uses) in
   at least 2 projects is an issue upstream; until a release fixes it, it is a row of the register.
5. Daodan carries Secretlint's source (a subtree, as for Stack Analyzer) only if a fix measured in at least 2
   projects cannot be a rule, or upstream refuses it or leaves it unreleased for 30 days. Otherwise it keeps the
   pinned executable.
6. With no false negative in scope and no `not_secret` finding, nothing changes but the monthly review.

## Result

Measured on 15 December 2026: 80 projects, 98,177 tracked files, 443 secrets to label
([`results/corpus.json`](results/corpus.json), [`results/summary.json`](results/summary.json),
[`labels.json`](labels.json)); the contexts in [`results/seeded.json`](results/seeded.json).

| Label | `daodan` | `canary` | gitleaks | TruffleHog | missed by `daodan` |
| --- | --- | --- | --- | --- | --- |
| `provider_token` | 14 | 14 | 24 | 19 | 12 |
| `chosen_secret` | 37 | 37 | 75 | 39 | 86 |
| `placeholder` | 32 | 34 | 67 | 58 | 103 |
| `not_secret` | 0 | 0 | 120 | 40 | 159 |

**Contexts.** Of 71 values from Secretlint's tests, `canary` finds 65 on a bare line, and each of the 65 in all eleven
other contexts: no context miss. The six it does not find are by design: the AWS key id is reported only with the
`enableIDScanRule` option, the AWS secret key and account id only beside an AWS variable name, and the Azure rule is
in neither preset. `daodan` finds 43 (the recommended rules), gitleaks 14, TruffleHog 15.

**The `provider_token` values `daodan` misses**, by rule:

| Value | Projects | Rule that applies |
| --- | --- | --- |
| Google API key (`AIza…`): `google-services.json`, `GoogleService-Info.plist`, a constant in C# | 2 (`kotlinconf`, `subtitleedit`) | 2: a pull request upstream for a new canary rule |
| PKCS#12 key store (`.p12`, `.pfx`), a binary file | 3 (`documenso`, `eartrumpet`, `jhipster-sample`) | 2 by count; a binary file is no text Daodan sends to a model, so it changes nothing in Daodan |
| A PEM private key encoded in base64 in a Kubernetes `Secret` | 1 (`bank-of-anthos`) | 1: a variant of `privatekey`; an issue upstream |
| Google OAuth client secret (`GOCSPX-`) | 1 (`plausible`) | 2: one project, a gap |
| PostHog project key (`phc_`), Pulumi token (`pul-`), Vault legacy token (`s.`) | 1 each (`hoppscotch`, `atuin`, `atuin`) | 2: one project, a gap; the `s.` shape alone also matches `s.MergeTwoSubtitlesItalic1` in `subtitleedit` |

**Rule by rule.** 1: one issue (base64 key blocks). 2: one rule upstream (Google API key); PKCS#12 by count, outside
Daodan's texts. 3: the canary preset adds 2 findings (Telegram tokens of tests, `placeholder`) and no `not_secret`:
its ten rules may enter by id. 4: no `not_secret` from `daodan`. 5: no fix needs Secretlint's source: no subtree.
6 does not apply.

## Limits

- The corpus is public code: a live credential is rare there, and most `provider_token` findings are fixtures or
  revoked keys. Recall on real secrets is measured by the contexts, not by the corpus.
- gitleaks and TruffleHog find what their own rules know: a secret none of the three knows is not counted.
- The labels are read by one reader (Claude), the URLs with a password by the word rule above; each label is keyed by
  file, line and hash, so it can be checked again.
- This first run was made in a disposable cloud container, not on Modal: nothing of a project ran, but the measure
  that holds the result is to be run again on Modal with the command above.
- In this first run `measure.py` read Secretlint's ranges one unit off in a file that starts with a byte order mark,
  which Secretlint skips; the next measure found it and `measure.py` now skips it too. The hashes of those findings in
  `results/corpus.json` carry the offset. A group joins on file and line as well as on the value, so the counts hold.

## gitleaks's rules in Secretlint's engine

**Question.** The owner's decision of 15 December 2026: Daodan keeps a module of its own that joins Secretlint's
rules with the others, as `daodan.formats` joins Linguist's catalogue with Daodan's own register. One engine runs
them all, the pinned Secretlint, through its built-in `@secretlint/secretlint-rule-pattern`, which reads expressions
from the configuration. The rules come from Secretlint, from gitleaks's catalogue taken as pinned data, and from
Daodan. Which of gitleaks's rules can enter?

**Component.** `daodan/secrets/patterns.py` (`convert`, `daodan secrets build`, `check`), the register
`daodan/secrets/data/secret-rules.json` (which rules Daodan turns on) and `daodan/data/secretlintrc.json`, which
`build` writes from it.

**Conversion.** The source is gitleaks 8.30.1's `config/gitleaks.toml` (MIT), pinned by sha256, with 222 rules.
Secretlint's pattern rule reads JavaScript expressions and masks the whole match, while gitleaks keeps the secret in
a group of an RE2 expression. `patterns.convert` writes a rule only in the two forms where both engines read the
same thing:

- a token rule made by gitleaks's `GenerateUniqueTokenRegex` (`cmd/generate/config/utils/generate.go`:
  `\b(` + token + `)(?:[\x60'"\s;]|\\[nr]|$)`). The group becomes `(?:`, and the closing alternatives become a
  lookahead `(?=`, so the match is the token alone;
- an expression without a capturing group, whose match is the secret.

In both forms a leading `(?i)` becomes the flag `i`. Any other rule stays out with its reason: a capturing group
inside a wider match, or a construct that RE2 and JavaScript read differently (a POSIX class `[[:`, `\p`, `\z`,
`\A`, `\Q`, `\x{`, a flag group other than a leading `(?i)`, a named group). What Secretlint's pattern rule cannot
express is dropped, and the corpus counts what that costs: the rule's `entropy`, its `allowlists` and `path`, and
the global `[allowlist]`. `keywords` are not copied, because Secretlint finds them in the expression, as it does for
every pattern.

**Measure.** On the same 80 projects and on the seeded values (`measure_rules.py`):

- `rules`: Secretlint 14.1.0 with Daodan's configuration plus every converted rule, each named `gitleaks:<id>`;
- `gitleaks_bare`: gitleaks 8.30.1 with the same rules, without their entropy and allowlists, without the global
  allowlist and without decoding (`--max-decode-depth 0`). It is the reference for «the same meaning».

A finding of a converted rule gets a label, as above, when the canary preset (what Daodan's configuration finds
since the move to 14.1.0) has no finding at the same place or with the same value. The time Secretlint takes on
each project is recorded, with Daodan's configuration and with the converted rules.

```sh
python -I benchmarks/secret-detection/measure_rules.py <work> --out benchmarks/secret-detection/results/rules.json
python -I benchmarks/secret-detection/measure_rules.py <work> --report --queue <work>/rules-queue.jsonl
```

**Decision rule**, written on 15 December 2026 before this measure:

7. A gitleaks rule is a candidate only if `patterns.convert` writes it. A refused rule stays out with its reason, and
   is never rewritten by hand.
8. A candidate means the same in both engines when `rules` and `gitleaks_bare` find the same values on the same lines
   of the text files, on the corpus and on the seeded values. One that differs stays out, with its cases.
9. A candidate that means the same enters `secret-rules.json`, by its id, when on the corpus it finds at least one
   `provider_token` that the canary preset misses, and no `not_secret`.
10. A candidate with no `not_secret` that finds nothing the canary preset misses stays a candidate. It is listed with
    the result, and enters when a later measure (the monthly review) finds it needed.
11. A rule of Daodan's own (`patterns` in `secret-rules.json`) enters only for a documented shape seen in at least 2
    projects that neither Secretlint nor gitleaks reads.
12. If Secretlint with the converted rules takes more than 1.5 times its time with Daodan's configuration alone on the
    corpus, the rules do not enter and the choice goes to the owner.

**Result**, measured on 15 December 2026 on the same 80 projects and the 71 seeded values
([`results/rules.json`](results/rules.json), [`results/rules-summary.json`](results/rules-summary.json)).

- **7.** `convert` writes 81 of gitleaks's 222 rules. It refuses 141: 98 keep the secret in a group inside a wider
  match (mostly the `keyword = value` rules), 42 use a construct JavaScript reads otherwise (29 a `(?i` that does not
  lead, 6 `(?-i`, 4 `\z`, one each `[[:`, `(?P<` and `(?s`), and one is a rule on file paths.
- **8.** 80 of the 81 find the same values on the same lines in both engines, on the corpus and on the seeded values.
  `sourcegraph-access-token` differs in 5,015 places: its third alternative, 40 hexadecimal characters, runs only
  where gitleaks's `keywords` are in the file, and Secretlint finds no keyword in an alternative without a literal.
  It stays out, and its 3,415 findings (mostly commit hashes) are not labelled.
- **9.** Two rules enter `secret-rules.json`. `gcp-api-key` finds the Google API keys of `kotlinconf`
  (`google-services.json`) and `subtitleedit` (a C# constant), and `pulumi-api-token` finds the Pulumi token of
  `atuin`. `private-key` stays out: one `not_secret` in `localsend`, a test that asserts on a
  `-----BEGIN PRIVATE KEY-----` line, which its expression joins to a later `KEY-----`.
- **10.** 77 rules stay candidates. 66 find nothing on the corpus. 11 find only placeholders (`jwt`, `stripe-access-token`,
  `github-refresh-token`, `github-app-token`) or tokens the canary preset already finds (GitHub, GitLab, npm, Slack).
- **11.** No rule of Daodan's own: Google OAuth secrets (`GOCSPX-`), PostHog and Vault's legacy tokens are one project
  each.
- **12.** With all 81 converted rules, Secretlint took 55.7 s on the corpus, against 42.6 s with Daodan's
  configuration (1.31 times, the faster of two alternating runs per project). The two rules that enter cost less.

Of the 12 `provider_token` values Daodan missed, these two rules find 3. Still missed: the three PKCS#12 files
(binary), the base64 key block of `bank-of-anthos` (two places), `GOCSPX-`, PostHog and Vault (one project each),
and the Google API key of `kotlinconf`'s `GoogleService-Info.plist`. gitleaks's own rule misses that one too:
its token must be followed by a quote, a space, `;`, an escaped line break or the end, and in a property list `<`
follows it. That is a gap of gitleaks's rule, for an issue upstream; the rule proposed to Secretlint
(`google-api-key`, which ends the key at any character that is not a letter, a digit, `_` or `-`) finds it.
