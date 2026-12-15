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

- Secretlint 14.1.0, the release `secret_mask` pins, with Daodan's configuration: what Daodan masks (`daodan`). The
  first run, before the move to 14.1.0, ran 14.0.1 with the recommended preset, Daodan's configuration then: since the
  move that configuration names the canary rules, which 14.0.1 does not load;
- Secretlint 14.1.0 with the canary preset, which holds the recommended rules and the new ones (`canary`);
- Betterleaks 1.10.1 (`betterleaks dir`, its own catalogue with its filters, without validation) and TruffleHog
  3.100.1 (`trufflehog filesystem --no-verification`): second opinions in this measure. The first run took gitleaks
  8.30.1, which Betterleaks continues; Betterleaks's rules are a source of rules in the next measure
  ([Betterleaks's rules in Secretlint's engine](#betterleakss-rules-in-secretlints-engine)).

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
python -I benchmarks/secret-detection/report.py <work> --queue <work>/queue.jsonl --out benchmarks/secret-detection/results/summary.json
```

`<work>` is a folder outside the repository: the projects, the scanners and the raw findings with their lines stay
there. [`run.sh`](run.sh) runs every step of both measures in one go (this one and
[Betterleaks's rules](#betterleakss-rules-in-secretlints-engine)), since the later steps read the raw findings in `<work>`.
The measure that holds a result runs it on Modal, in one container, through the workflow `modal.yml` with
`run: secrets` (`gh workflow run modal.yml --ref <branch> -f run=secrets`), which hands back the five files of
`results/` as the artifact `secret-detection`. With Modal's keys in the shell, the same run is
`modal run tests/modal_pytest.py --command "sh benchmarks/secret-detection/run.sh /tmp/work" --fetch` followed by the
five paths, separated by commas. A finding with no label is counted as unlabelled; its line stays in the container,
so it is labelled from a local run.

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
- `measure.py` read Secretlint's ranges one unit off in a file that starts with a byte order mark, which Secretlint
  skips; the measure of gitleaks's rules found it (a key in such a file) and `measure.py` now skips it too. No finding
  of `daodan` or `canary` in `results/corpus.json` is in such a file, so the first measure is untouched.

## Betterleaks's rules in Secretlint's engine

**Question.** The owner's decision of 15 December 2026: Daodan keeps a module of its own that joins Secretlint's
rules with the others, as `daodan.formats` joins Linguist's catalogue with Daodan's own register. One engine runs
them all, the pinned Secretlint, through its built-in `@secretlint/secretlint-rule-pattern`, which reads expressions
from the configuration. The rules come from Secretlint, from Betterleaks's catalogue taken as pinned data, and from
Daodan. Later the same day the owner chose every rule of the official catalogues, since a project can be any
project: the corpus is a few of them, so a rule that finds nothing here says nothing against it. A rule stays out
only for a harm measured here. Which of Betterleaks's rules does a harm in Secretlint's engine?

**Component.** `daodan/secrets/patterns.py` (`convert`, `entries`, `daodan secrets build`, `check`), the register
`daodan/secrets/data/secret-rules.json` (which rules stay out, each with its harm) and
`daodan/data/secretlintrc.json`, which `build` writes from it.

**Source.** Betterleaks 1.10.1 (MIT, 6 November 2026), the catalogue `config/betterleaks.toml` pinned by sha256, with
466 rules. Betterleaks continues gitleaks, by gitleaks's author, with the same command line and a catalogue twice as
large; gitleaks 8.30.1, the source of the first version of this measure, is feature complete with security fixes
only. Betterleaks's 2.0 line is still a release candidate and changes its schema; the monthly review moves to it
once it is released ([`docs/upstream-gaps.md`](../../docs/upstream-gaps.md#following-betterleaks-upstream)). 44
rules are `skipReport`: parts of another rule (a client id, a domain) that Betterleaks never reports, which Daodan
does not take.

**Conversion.** Secretlint's pattern rule reads JavaScript expressions and masks the whole match, while Betterleaks
keeps the secret in a group of an RE2 expression. `patterns.convert` writes a rule only in two forms:

- a token rule made by Betterleaks's `GenerateUniqueTokenRegex` (`cmd/generate/config/utils/generate.go`:
  `\b(` + token + `)(?:\\?['"\x60]|[\s;]|\\[nr]|$)`). The group becomes `(?:`, and the closing alternatives become
  a lookahead `(?=`, so the match is the token alone;
- an expression without a capturing group, whose match is the secret.

In both forms a leading `(?i)` becomes the flag `i`, and the rule's `keywords` go with it: the pattern rule, like
Betterleaks, runs an entry only where one of them is. Any other rule stays out with its reason: a capturing group
inside a wider match, or a construct that RE2 and JavaScript read differently (a POSIX class `[:…:]`, `\p`, `\z`,
`\A`, `\Q`, `\x{`, a flag group other than a leading `(?i)`, a named group). Secretlint compiles every expression
with the flags `ug`, stricter than RE2 and than Python, which `convert` uses to count groups: the pinned executable
itself says that each rule `convert` writes compiles (`test_the_real_secretlint_compiles_every_rule_convert_writes`,
on Modal). A written expression can still read otherwise in the two engines, and rule 8 measures it: JavaScript's
`\s` also takes the vertical tab and the Unicode spaces, its `.` does not take `\r`, U+2028 or U+2029, and with `iu`
U+017F and U+212A count as `s` and `k`. The keywords too: Betterleaks looks for them in each fragment of up to
125 kB, folding the Unicode letters that fold to one, Secretlint in each file, folding only ASCII letters, so a
keyword written with U+212A is found by Betterleaks alone. Secretlint's documentation of the pattern rule also says
that each match must hold one of the keywords; 14.1.0 reads them only per file, and the monthly review checks that
it still does ([`docs/upstream-gaps.md`](../../docs/upstream-gaps.md#following-secretlint-upstream)). Not written,
and counted by the corpus: a rule's `filter` (entropy, placeholders and paths, as Expr programs), the catalogue's
`prefilter` and `filter`, a rule's `path`, `components` and `validate` (a request that carries the secret to its
provider). A filter only takes findings away, so without it a rule masks more, never less.

**Measure.** On the same 80 projects and on the seeded values (`measure_rules.py`):

- `own`: Secretlint 14.1.0 with Secretlint's own rules of the register, timed;
- `rules`: Secretlint 14.1.0 with those rules plus every rule `entries` takes with nothing left out, each named
  `betterleaks:<id>`, timed;
- `betterleaks_bare`: Betterleaks 1.10.1 with the same expressions and keywords, without their filters, without the
  catalogue's prefilter and filter, without decoding and archives (`--max-decode-depth 0 --max-archive-depth 0`) and
  without validation. It is the reference for «the same meaning».

A finding of a taken rule gets a label, as above, when the canary preset (Secretlint's own rules) has no finding at
the same place or with the same value.

```sh
python -I benchmarks/secret-detection/measure_rules.py <work> --seeded <work>/seeded --out benchmarks/secret-detection/results/rules.json
python -I benchmarks/secret-detection/measure_rules.py <work> --report --queue <work>/rules-queue.jsonl --out benchmarks/secret-detection/results/rules-summary.json
```

It reads what `measure.py` and `seeded.py` leave in `<work>`. On Modal it runs with the first measure, through
`run.sh` (above). With gitleaks's 81 rules, `measure.py` and `measure_rules.py` took 822 s on 4 cores in the cloud
container; `run` in `tests/modal_pytest.py` allows 3,600 s on 2.

**Decision rule**, written on 15 December 2026 before this measure. It replaces the rules 7 to 10 and 12 written for
gitleaks, which let a rule in only for tokens seen in two projects: the owner's decision above.

7. Every rule of the catalogue that Betterleaks reports (not `skipReport`) and `patterns.convert` writes is taken,
   whether or not it finds anything on the corpus. A refused rule stays out with its reason, and is never rewritten
   by hand.
8. A taken rule goes under `except` in `secret-rules.json`, with its cases, when `rules` and `betterleaks_bare` find
   different values or lines in the text files of the corpus or of the seeded values: the conversion changed what it
   means.
9. A taken rule goes under `except`, with its cases, when on the corpus it finds a `not_secret`: it masks code a
   model reads. One project is enough, since the harm is measured, not supposed.
10. A `placeholder` or a `chosen_secret` found is no harm: it stands for a secret or is one, and a model needs
    neither.
11. A rule of Daodan's own (`patterns` in `secret-rules.json`) enters only for a documented shape seen in at least 2
    projects that neither Secretlint nor Betterleaks reads.
12. If Secretlint with the taken rules (`rules`) takes more than 1.5 times its time with Secretlint's own rules
    (`own`) on the corpus, the choice goes to the owner.

**Result**: to be measured.

**Before Betterleaks.** The first version of this measure, the same day, took gitleaks 8.30.1's catalogue (222
rules) under rules that let a rule in only for a `provider_token` seen in at least 2 projects: `convert` wrote 81,
all 81 meant the same in both engines, and only `gcp-api-key` entered (Google API keys of `kotlinconf` and
`subtitleedit`); 81 rules took 1.14 times the time. Three findings of that run still hold. Without its keywords,
`sourcegraph-access-token` found 2,701 values in 5,015 places, half of them the SHA-1 checksums of `yarn.lock`: the
keywords are part of a rule. `private-key` joined a `-----BEGIN PRIVATE KEY-----` line of a test of `localsend` to a
later `KEY-----` (a `not_secret`). And the Google API key of `kotlinconf`'s `GoogleService-Info.plist` is missed by
the token rule, whose token must be followed by a quote, a space, `;`, an escaped line break or the end, while in a
property list `<` follows it: a gap of the rule upstream, a row of
[`docs/upstream-gaps.md`](../../docs/upstream-gaps.md#register-of-forks-and-gaps); the rule proposed to Secretlint
(`google-api-key`, which ends the key at any character that is not a letter, a digit, `_` or `-`) finds it.
