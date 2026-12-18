# Secret detection benchmarks

See the [current Stack Analyzer coverage](#stack-analyzer-credential-probes) for the offline Daodan engine.
The original Secretlint investigation below records the historical baseline.

## Question

At the time of this measurement, Daodan masked text before sending it to a model using Secretlint alone (`daodan/core/secret_mask.py`,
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

The scanners read tracked files without running project code. Keep the projects, binaries, raw
findings and label queues in a private working directory outside the checkout.

**Corpus.** Every third project of `examples/` in alphabetical order, 80 of 238, chosen before any measure and kept
by name (`CASES` in `measure.py`). Each is fetched at the commit of its `source.json`, as `box-context/cases.py` does.

**Scanners**, each at a pinned release checked by its sha256 (`TOOLS` in `measure.py`):

- Daodan's Python engine with the bundled [canonical catalog](#canonical-catalog) (`daodan`).
  Earlier runs used Secretlint 14.0.1 with the recommended preset and then 14.1.0.
- Secretlint 14.1.0 with the canary preset, which holds the recommended rules and the new ones (`canary`);
- gitleaks 8.30.1 (`gitleaks dir`) and TruffleHog 3.100.1 (`trufflehog filesystem --no-verification`): second
  opinions in this measure. Betterleaks 1.10.1, which continues gitleaks, is the source of rules of the next one
  ([Betterleaks's rules in Secretlint's engine](#betterleakss-rules-in-secretlints-engine)). As a second opinion
  here it was tried on 15 December 2026 and not kept: its `generic-password` rule alone reports 2,173 values, 1,865
  of them in the translation files of ten projects (`"password": "Password"`), each one a label that no rule below
  reads.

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
there. [`run.sh`](run.sh) runs every step of the measures in one go (this one,
[Betterleaks's rules](#betterleakss-rules-in-secretlints-engine) and
[Kingfisher's](#kingfishers-rules-in-secretlints-engine) and [Titus's](#tituss-rules-in-secretlints-engine)), since
the later steps read the raw findings in `<work>`.
The default benchmark workflow is `gh workflow run modal.yml --ref <branch> -f run=secrets`.
It returns the result files in the `secret-detection` artifact. For a local run explicitly requested
by the owner, use a disposable checkout and `sh benchmarks/secret-detection/run.sh <work>` with
an absolute private path. Record the environment, commit, file count and errors with the results.
A finding with no label is counted as unlabelled. Its line stays in the private working directory.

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

Measured on 15 December 2026: 80 projects, 98,177 tracked files, 443 secrets to label. The table and the rules read
on it are the first run, when `daodan` was the recommended preset; what Daodan's configuration finds now is
[below](#with-the-configuration-as-it-is-built-now), with the files of `results/`.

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

### With the configuration as it is built now

A later run the same day, in a cloud container, with the configuration `daodan secrets build` writes now (the
recommended preset, the ten canary rules and Betterleaks's rules): 452 secrets to label
([`results/corpus.json`](results/corpus.json), [`results/summary.json`](results/summary.json),
[`labels.json`](labels.json)); the contexts in [`results/seeded.json`](results/seeded.json).

| Label | `daodan` | `canary` | gitleaks | TruffleHog | missed by `daodan` |
| --- | --- | --- | --- | --- | --- |
| `provider_token` | 20 | 14 | 24 | 19 | 7 |
| `chosen_secret` | 41 | 37 | 76 | 39 | 83 |
| `placeholder` | 57 | 34 | 66 | 58 | 85 |
| `not_secret` | 0 | 0 | 120 | 40 | 159 |

`daodan` now finds the Google API keys of `kotlinconf` (`google-services.json`) and `subtitleedit`, the PostHog keys
of `atuin` and `hoppscotch`, and the Pulumi and the Vault token of `atuin`. The 7 `provider_token` it still misses:
the three PKCS#12 key stores (binary files), the base64 key of `bank-of-anthos` (two places), the Google API key of
`GoogleService-Info.plist`, which a `<` follows (a gap of Betterleaks's rule, in
[the register](../../docs/upstream-gaps.md#register-of-forks-and-gaps)), and the Google OAuth client secret of
`plausible`, which no rule of Secretlint or of Betterleaks reads. On a bare line it finds 66 of the 71 seeded values.

The 65 rules of Kingfisher taken later the same day find one value on the corpus, the npm token of `atuin`, which
`canary` finds too ([below](#kingfishers-rules-in-secretlints-engine)): the table holds with them. `measure.py` was
not run again with them; the run on Modal counts the seeded values again.

### With Daodan's engine

Run on Modal on 16 December 2026 ([run 49771212023](https://github.com/acaprino/daodan/actions/runs/49771212023)),
after the move to Daodan's own engine: the 818 rules of `daodan/data/secret-patterns.json` with Betterleaks's
placeholder filter. The same 80 projects and 98,177 files. `daodan` reports 598 values, `canary` 138. 448 secrets to
label; the 25 new ones were labelled from a local run that gave the same findings (17 `placeholder`, 7
`chosen_secret`, 1 `provider_token`).

| Label | `daodan` | `canary` | gitleaks | TruffleHog | missed by `daodan` |
| --- | --- | --- | --- | --- | --- |
| `provider_token` | 35 | 14 | 24 | 19 | 5 |
| `chosen_secret` | 41 | 25 | 76 | 28 | 72 |
| `placeholder` | 74 | 31 | 66 | 43 | 62 |
| `not_secret` | 0 | 0 | 120 | 40 | 159 |

A column counts secrets, and a secret is a group of findings on the same line or with the same value: what `daodan`
now finds joins groups that were apart (one `password` found on many lines makes them one secret). So `canary` and
TruffleHog have fewer `chosen_secret` and `placeholder` here with the same findings; the counts compare within a
run, not across runs. `daodan` still masks no `not_secret`. The 5 `provider_token` it misses: the three PKCS#12 key
stores (binary files), the base64 key block of `bank-of-anthos` at its second place (the first is now found, by
Titus's `np.pem.2`) and the Google API key of `GoogleService-Info.plist`. The Google OAuth client secret of
`plausible` is now found (Titus's `np.google.2` and `np.google.6`). On a bare line it finds 64 of the 71 seeded
values, 2 fewer than before: the sample Figma and Grafana keys, written with the alphabet, which the placeholder
filter drops ([below](#secretlints-rules-in-daodans-engine)). The Titus rules waiting on these labels are taken, as
before: 268.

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
rules are `skipReport`: parts of another rule, which Betterleaks reports only within some lines of it. The pattern
rule cannot say «within five lines of», so a part is either left out or a rule of its own. 38 are no secret (a client
id, a domain, a user name) and are left out. Six are a secret themselves, by what the catalogue says of them (the
secret beside an Exoscale key id, a Polymarket secret and its passphrase, an Alibaba STS token, an OVH consumer key,
an AWS secret key): the register names them (`components`) and they are measured as the other rules.

**Conversion.** Secretlint's pattern rule reads JavaScript expressions and masks the whole match, while Betterleaks
keeps the secret in a group of an RE2 expression, inside a wider match (`key = "` secret `"`).
`daodan/secrets/translate.py` writes the second as the first (the owner's choice of 15 December 2026, in place of
taking only the 163 rules whose match was already the secret): Python's own parser of expressions reads the RE2
expression into a tree, what stands before the group becomes a lookbehind and what stands after it a lookahead, and
the tree is written in JavaScript's syntax with RE2's meaning (`\s`, `\d`, `\w` as ASCII sets, `.` as `[^\n]`, `^`
and `$` as the ends of the text, a flag group that does not lead as a scoped one). The secret is the group the rule
names (`secretGroup`), else the first group, and in an alternation the first group of each alternative, as
Betterleaks takes it. The pinned Secretlint reads lookbehinds of any length and scoped flags, and compiles every
expression with the flags `ug`: the executable itself says that each rule `convert` writes compiles
(`test_the_real_secretlint_compiles_every_rule_convert_writes`, on Modal). Refused, with the reason: a group inside
a repetition or an assertion, a secret that can be empty, `\p`, the flag `U`. The rule's `keywords` go with the
entry: the pattern rule, like Betterleaks, runs an entry only where one of them is. A rule's `path` goes with it
too, as the globs of the pattern rule's `filePathGlobs`: four rules read only their files (`.tf` and `.hcl`,
`nuget.config`, `.php`, YAML), and a path that says more than how a path ends is refused. A written expression can still
read otherwise in the two engines, and rule 8 measures it: a lookahead does not consume what a match would, so the
next match can start earlier; with `iu`, JavaScript's `\b` counts U+017F and U+212A as word characters. The keywords
too: Betterleaks looks for them in each fragment of up to 125 kB, folding the Unicode letters that fold to one,
Secretlint in each file, folding only ASCII letters, so a keyword written with U+212A is found by Betterleaks alone.
Secretlint's documentation of the pattern rule also says that each match must hold one of the keywords; 14.1.0 reads
them only per file, and the monthly review checks that it still does
([`docs/upstream-gaps.md`](../../docs/upstream-gaps.md#following-secretlint-upstream)). Not written, and counted by
the corpus: a rule's `filter` (entropy, placeholders and paths, as Expr programs), the catalogue's `prefilter` and
`filter`, a rule's `components` and `validate` (a request that carries the secret to its provider). A filter only
takes findings away, so without it a rule masks more, never less.

The form is also written for the time. JavaScriptCore tries a leading lookbehind at every character of a text, from
its end backwards. One that ends in a class or a literal fails at once nearly everywhere. One that ends in any
characters (`key.{0,24}?`, two rules) is tried through each time, so a lookahead for the secret stands before it,
which changes no match: `azure-storage-account-key` on a 3 MB bundle took 0.53 s without it and 0.09 s with it.
Before the other lookbehinds the same lookahead costs more than it saves, and before a secret without an end it is
read to the end of a long run at every character, where a bundle with megabytes of base64 did not end in two
minutes: those get none.

**Measure.** On the same 80 projects and on the seeded values (`measure_rules.py`):

- `own`: Secretlint 14.1.0 with Secretlint's own rules of the register, timed;
- `rules`: Secretlint 14.1.0 with those rules plus every rule `entries` takes with nothing left out, each named
  `betterleaks:<id>`, timed;
- `daodan`: Secretlint 14.1.0 with Daodan's configuration as built, the same without the rules left out, timed;
- `betterleaks_bare`: Betterleaks 1.10.1 with the same expressions, keywords, secret groups and paths, without
  their filters, without the catalogue's prefilter and filter, without decoding and archives
  (`--max-decode-depth 0 --max-archive-depth 0`) and without validation. It is the reference for «the same meaning».

A finding of a taken rule gets a label, as above, when the canary preset (Secretlint's own rules) has no finding at
the same place or with the same value.

```sh
python -I benchmarks/secret-detection/measure_rules.py <work> --seeded <work>/seeded --out benchmarks/secret-detection/results/rules.json
python -I benchmarks/secret-detection/measure_rules.py <work> --report --queue <work>/rules-queue.jsonl --out benchmarks/secret-detection/results/rules-summary.json
```

It reads what `measure.py` and `seeded.py` leave in `<work>`. On Modal it runs with the first measure, through
`run.sh` (above). With gitleaks's 81 rules, `measure.py` and `measure_rules.py` took 822 s on 4 cores in the cloud
container, the measure of Kingfisher's rules 463 s more, and Titus's 4,180 s more (840 s of them `time_rules.js`);
`run` in `tests/modal_pytest.py` allows 12,600 s on 2.

**Decision rule**, written on 15 December 2026 before this measure. It replaces the rules 7 to 10 and 12 written for
gitleaks, which let a rule in only for tokens seen in two projects: the owner's decision above.

7. Every rule of the catalogue that Betterleaks reports (not `skipReport`) and `patterns.convert` writes is taken,
   whether or not it finds anything on the corpus. A refused rule stays out with its reason, and is never rewritten
   by hand. So is every part of another rule that is a secret itself (`components` in the register: added the same
   day after a review, which found the key id masked and its secret not, and before their measure).
8. A taken rule goes under `except` in `secret-rules.json`, with its cases, when `rules` and `betterleaks_bare` find
   different values in a text file of the corpus or of the seeded values, or the same value a different number of
   times: the conversion changed what it means. The line is not compared, since Betterleaks reports the line where
   the whole match starts and Secretlint the line of the secret, nor a line break at either end of a value, which
   Betterleaks trims.
9. A taken rule goes under `except`, with its cases, when on the corpus it finds a `not_secret`: it masks code a
   model reads. One project is enough, since the harm is measured, not supposed.
10. A `placeholder` or a `chosen_secret` found is no harm: it stands for a secret or is one, and a model needs
    neither.
11. A rule of Daodan's own (`patterns` in `secret-rules.json`) enters only for a documented shape seen in at least 2
    projects that neither Secretlint nor Betterleaks reads.
12. If Secretlint with Daodan's configuration (`daodan`: the taken rules without those rules 8 and 9 leave out) takes
    more than 1.5 times its time with Secretlint's own rules (`own`) on the corpus, the choice goes to the owner.

**Result**, measured on 15 December 2026 in a cloud container, to be run again on Modal
([`results/rules.json`](results/rules.json), [`results/rules-summary.json`](results/rules-summary.json)). Of the
catalogue's 466 rules, 38 are parts of another rule that are no secret, `pkcs12-file` reads only file paths, and
`convert` writes 426 of the other 427: `microsoft-teams-webhook` keeps its group inside a repetition. The pinned
Secretlint compiles the 426.

| Rule | Rules of Betterleaks | What was measured |
| --- | --- | --- |
| 8 | 3 out: `generic-api-key`, `generic-password`, `kubernetes-secret-yaml` | 6,746, 303 and 292 values that one engine finds and the other does not. The two generic rules end where a value does, which the two engines read apart; the Kubernetes rule, as a lookbehind, finds every key after `data:` where Betterleaks finds the first. The other 423 find the same values in both engines, on the corpus and on the seeded values. |
| 9 | 5 out: `private-key`, `generic-credential-uri`, `curl-auth-user`, `mongodb-connection-string`, `aws-secret-access-key` | 1, 12, 3, 1 and 6 `not_secret`: a `-----BEGIN` joined to a later `KEY-----` of other text, references to variables in place of a password (`${GITHUB_TOKEN}` in a workflow, `$MVNW_USERNAME:$MVNW_PASSWORD` in `mvnw`, `mongodb://${DATABASE_USERNAME}:${DATABASE_PASSWORD}@mongo` in a compose file), and identifiers after a word such as `token` (`displayDeleteInfraTokenConfirmationModal`: the part of the AWS rule, alone; Secretlint's own rule reads the AWS secret keys). The two generic rules of rule 8 mask code as well: 121 and 6 `not_secret` among the labelled ones, such as the identifier `defaultItemKey`. |
| 7, 10 | 418 in the configuration | 20 of them find something on the corpus: 11 provider tokens (6 that Secretlint's own rules miss: the Google API keys of `kotlinconf` and `subtitleedit`, the PostHog keys of `atuin` and `hoppscotch`, a Pulumi and a Vault token of `atuin`), 31 placeholders, 4 chosen secrets and no `not_secret`. The other 398 find nothing here, the five parts taken among them, which says nothing against them. |
| 12 | the owner chooses | `daodan` takes 2.24 times the time of `own` on the corpus (92.8 s and 41.5 s for 98,177 files: half a millisecond more a file; 23 of 80 projects stay under 1.5, the median is 1.81). One text at a time, as Daodan masks, a source file of 11 kB goes from 0.06 s to 0.08 s (Secretlint reads the 418 entries at each start) and a 3 MB bundle from 0.08 s to 1.08 s. |

The harm of each rule left out is beside its id in `daodan/secrets/data/secret-rules.json`. What the eight have in
common is the filter Secretlint's pattern rule cannot run: Betterleaks itself drops a reference to a variable, an
identifier or a low-entropy word after the expression matched.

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

## Kingfisher's rules in Secretlint's engine

**Question.** The owner, on 15 December 2026: after Betterleaks, Kingfisher's rules too, if they can be used as
rules. Which of them does a harm in Secretlint's engine?

**Source.** [Kingfisher](https://github.com/mongodb/kingfisher) 2.22.0 (Apache-2.0), the rules it carries built in
(`crates/kingfisher-rules/generated/rules/`), two files pinned by sha256: `kingfisher.yml`, its own 83 rules, and
`veles.yml`, 22 rules it adapted from Google's OSV-SCALIBR (Apache-2.0). The third file, `betterleaks.yml`, is
Betterleaks's catalogue, which Daodan takes from Betterleaks. 19 of the 105 are rules Kingfisher does not show
(`visible: false`): parts another rule needs to check its secret (a key id, a host, an address), no secret
themselves, and left out as Betterleaks's parts are.

**Conversion.** The same `convert`. Kingfisher's expressions are written for Rust's `regex`, which it compiles
without Unicode: its classes are RE2's ASCII ones (its `\s` also takes the vertical tab, which the written one does
not). 80 of the 105 lead with `(?x)`: `translate` reads it as Rust does, without the spaces and comments. The secret
is the group `betterleaks_secret_group` names, else as Kingfisher chooses it (`find_secret_capture`): the group
named `TOKEN`, else the first named one, else the first. Ten rules read only some files, by a `path` that names a
folder (`.modal.toml` in the home folder, `.git/config`, `.prime/config.json`): Daodan hands Secretlint a file's
name alone, and a glob of the pattern rule cannot say «a file of this name in any folder and no other», so
`translate.globs` refuses them and they stay out. `convert` writes the other 76. Not written: a rule's `min_entropy`
and `pattern_requirements` (a count of digits, words that make a match a placeholder), which only take findings
away, and its `validation`.

The rules bring no keywords: Kingfisher looks for all of them at once with a multi-pattern matcher. Secretlint finds
keywords itself in an entry that has none, but 14.1.0 finds none in an expression with a scoped flag
(`extract-keywords.ts`), and 27 of the 76 keep their secret's case under `i` with one (`(?-i:…)`). Those 27 ran on
every file, and the 76 took five times the time of Secretlint's own rules on `actual` (10.9 s and 2.3 s, in a first
run stopped there). `translate.keywords` writes the keywords with the algorithm Secretlint uses (the literals every
match holds), on the expression as the catalogue writes it: all 76 get some. Betterleaks's rules, which bring their
own, are written as before.

**Measure.** `measure_rules.py --source kingfisher`, as for Betterleaks, with Kingfisher 2.22.0 itself as the
reference for «the same meaning» (`kingfisher_bare`): `scan` with only the taken rules, each with its expression,
its secret group, `min_entropy: -1` and nothing else (`--load-builtins=false --no-validate --no-dedup --no-base64
--no-extract-archives --no-ignore --no-ignore-if-contains --git-history none --confidence low --verbose`).
Kingfisher gives
83 of its rules examples: texts that hold a secret of the rule (`examples`) and texts that hold none
(`negative_examples`, which its entropy and requirements drop). Each example of a taken rule is a file of the case
`kingfisher-examples`, read by both engines.

```sh
python -I benchmarks/secret-detection/measure_rules.py <work> --source kingfisher --seeded <work>/seeded --out benchmarks/secret-detection/results/kingfisher.json
python -I benchmarks/secret-detection/measure_rules.py <work> --source kingfisher --report --queue <work>/kingfisher-queue.jsonl --out benchmarks/secret-detection/results/kingfisher-summary.json
```

**Decision rule**, written on 15 December 2026 before this measure. A prototype of the conversion had already
counted, in Bun alone, that the examples that hold a secret were found and that 54 of the 360 that hold none still
matched; no rule was read one by one. Rules 7 to 10 and 12 hold for Kingfisher's rules as they are written, with
`kingfisher_bare` in the place of `betterleaks_bare`, and two more:

13. Rule 8 reads the catalogue's examples too: a taken rule goes under `except` when `rules` and `kingfisher_bare`
    find different values in an example, as in a file of the corpus.
14. What a taken rule finds in an example the catalogue gives as no secret of that rule is labelled as a finding of
    the corpus is, and rules 9 and 10 read the label: a `not_secret` keeps the rule out (the catalogue itself shows
    the text it would mask without its filter), a `placeholder` or a secret of another shape does not.

Rule 13 was amended the same day, after the first whole run and before any rule was decided. In that run seven
values were found by `rules` alone, and none for the conversion: Kingfisher keeps two filters the bare rules had
not turned off. It drops a value whose entropy is not above the rule's `min_entropy`, which at 0 is still `****`,
`XXXX` and `aaaa…` (six of the seven): the bare rules now say `-1`. And it drops what its built-in safe list calls a
placeholder (`src/safe_list.rs`; `bb_live_your_key_here_1234567890`, the seventh), which no option turns off: with
`--verbose` it writes a line for each match dropped so, and `measure_rules.py` counts them (`filtered`). So, for
rule 8 and rule 13: the values `rules` alone finds in a case are no difference when they are no more than the
matches the reference says its safe list dropped there. A value the reference alone finds is a difference, as
before.

**Result**, measured on 15 December 2026 in a cloud container, to be run again on Modal
([`results/kingfisher.json`](results/kingfisher.json),
[`results/kingfisher-summary.json`](results/kingfisher-summary.json)). Of the 105 rules, 19 are parts of another
rule, 10 read a path `translate.globs` refuses, and `convert` writes the other 76, which the pinned Secretlint
compiles. 62 of the 76 have examples: 214 that hold a secret and 314 that hold none.

| Rule | Rules of Kingfisher | What was measured |
| --- | --- | --- |
| 8, 13 | none out | The 76 find the same values in both engines: 11 on the corpus, in 4 projects, the 12 places of a seeded value, and in the examples 292, with one more in `rules`, the placeholder Kingfisher says its safe list dropped. Each of the 214 examples that hold a secret is found by its rule, in both. |
| 9, 14 | 11 out: `blacksmith-api-key`, `browser-use.api-key`, `browserbase-api-key`, `dagger-cloud-token.prefixed`, `lovable-workspace-api-key`, `luma-agents-api-key`, `modal-token-secret`, `typesafe-jev-api-key`, `connection-string.password.unquoted`, `.double-quoted`, `.single-quoted` | 16 `not_secret`, each in an example Kingfisher gives as no secret of the rule: an identifier after the provider's prefix (`lov_stripe_layout_metadata_cleanup`, `bu_backup_scheduler_config_v2_production`, `as-AuthenticationServiceTokenName`), a reference to a variable in the place of a key or a password (`process.env.BLACKSMITH_API_KEY`, `${DB_PASSWORD}`, `$env:DB_PASSWORD`, `%DB_PASSWORD%`), a call (`getPassword()`). Kingfisher drops them by the rule's `min_entropy` and `pattern_requirements`, which the pattern rule cannot run. The unquoted connection string is the only one of the 11 that finds something on the corpus: passwords a project chose and placeholders, 9 places in 4 projects. |
| 7, 10 | 65 in the configuration | One finds something on the corpus: `veles.secrets/npmjsaccesstoken`, the npm token of `atuin` (2 places), which the canary preset finds too. In the examples that hold no secret of the rule, 29 of the 65 find 19 placeholders (`sgamp_aaaa…`, `replace-with-your-prime-key`), 13 chosen secrets and 7 provider tokens of another rule's shape, and no `not_secret`. The other 64 find nothing on the corpus, which says nothing against them. |
| 12 | the owner chooses | `daodan`, now Secretlint's own rules, Betterleaks's 418 and these 65, takes 2.67 times the time of `own` on the corpus (108.7 s and 40.7 s for 98,177 files; 9 of 80 projects stay under 1.5, the median is 2.12). The 76 alone, without Betterleaks's, take 1.63 times (66.5 s); Betterleaks's 418 alone took 2.24. One text at a time, a source file of 11 kB goes from 0.06 s to 0.10 s and a 3 MB bundle from 0.10 s to 1.17 s. |

The harm of each rule left out is beside its id in `daodan/secrets/data/secret-rules.json`. The cause is the one of
Betterleaks's eight: a filter that runs after the expression matched.

## Titus's rules in Secretlint's engine

**Question.** The owner, on 15 December 2026: Titus's rules too, «se serve», if they can be used as rules. Which of
them does a harm in Secretlint's engine, and which add nothing to the rules already taken?

**Source.** [Titus](https://github.com/praetorian-inc/titus) 1.3.1 (Apache-2.0, with a `NOTICE`), which replaces
Nosey Parker: its module as the Go module proxy keeps it (`v1.3.1.zip`, pinned by sha256), whose
`pkg/rule/rules/*.yml` hold 544 rules: 247 of Nosey Parker (`np.*`), 295 of an older Kingfisher (`kingfisher.*`, no
id the same as one of Kingfisher 2.22.0's) and 2 of Titus's own. Taken: what Titus reports unless asked otherwise,
474 rules: those of its `default` ruleset (it leaves out hashes and assets), not `noisy` (credit card numbers, two
generic rules, Windows commands), and shown (`visible: false`: a part of another rule).

**Conversion.** The same `convert`, with `translate`'s dialect `regexp2`: Titus compiles every expression with
regexp2 (.NET's syntax) in its RE2 mode and with `Multiline`, so `^` and `$` end a line, and under `x` a space
inside a class is a member. Its `\b` knows Unicode's letters, the one written here only ASCII's: beside a secret's
ASCII character it masks more, never less. The secret is the group Titus takes (`SecretCapture`): the one
`secret_group` names, else the group named `token`, else the only named one, else the second of the groups that
took part in the match, else the first; a rule where that is not the same group in every match is refused. `convert`
writes 468 of the 474 (3 for that, 2 that name one group twice, 1 for a class inside a negated class), and the
pinned Secretlint compiles the 468. The rules bring no keywords: `translate.keywords` writes them, for all but 9.
Not written: `min_entropy`, `pattern_requirements`, the scores, `validation`.

**Measure.** `measure_rules.py --source titus`, as for Kingfisher, with Titus 1.3.1's release executable as the
reference (`titus_bare`): `scan` with only the taken rules, each with its expression and its `secret_group` and
nothing else (no entropy, no requirements), on the files as they are (`--ignore /dev/null`, no size limit, no git
history, no extraction, no validation). The 474 have examples; each example is a file of the case
`titus-examples`. `time_rules.js`, run by the pinned Secretlint executable itself as Bun (`BUN_BE_BUN=1`: the same
JavaScriptCore), times each taken entry alone on every file of the corpus, with its keywords as Secretlint reads
them: in all and on the file where it is slowest.

```sh
python -I benchmarks/secret-detection/measure_rules.py <work> --source titus --seeded <work>/seeded --out benchmarks/secret-detection/results/titus.json
python -I benchmarks/secret-detection/measure_rules.py <work> --source titus --report --queue <work>/titus-queue.jsonl --out benchmarks/secret-detection/results/titus-summary.json
```

**Decision rule**, written on 15 December 2026 before this measure. A prototype had counted, in Bun alone, the
examples each translated rule finds, which of them the configuration already masked, and the time of all 539 rules
together on three texts (25 s on a 3 MB bundle); no rule was decided. Rules 7 to 14, with rule 13 as amended,
hold for Titus's rules, with `titus_bare` in the place of `kingfisher_bare`, and three more:

15. Titus reports a value once per file and rule, and of the matches whose groups share a value, of one rule or of
    several, it keeps one (`CrossRuleDeduplicator`, which no option turns off). So rule 8 compares, for each rule and
    file, the values found, not how many times; and a value `rules` alone finds is no difference when Titus finds it
    with that rule alone on a copy of that file, scanned again with the matches it reported blanked until it reports
    nothing new. (Amended the same day after a trial on one project, before the whole measure: as first written,
    with the rule alone on the file, it missed `postgres://user:****@host` beside `postgres://user:hunter2@host`,
    which share the user and the host.)
16. A taken rule goes under `except` when, alone, it takes more than 1 s on one file of the corpus (`time_rules.js`):
    ten times what all of Secretlint's own rules take on the corpus's largest bundle (0.10 s on 3 MB). One rule
    that slow turns a large text into one `secret_mask` withholds past its limit.
17. «Se serve»: a taken rule goes under `except` when Daodan's configuration without Titus's rules (Secretlint's own,
    Betterleaks's and Kingfisher's taken rules) already masks the secret of every example Titus gives the rule as one
    (a finding of that configuration in the same example holds the secret). Titus gathers other catalogues' rules,
    and such a rule adds no shape the configuration lacks. One example it alone masks is enough to take it.

**Result**, measured on 15 December 2026 in a cloud container, to be run again on Modal
([`results/titus.json`](results/titus.json), [`results/titus-summary.json`](results/titus-summary.json),
[`results/titus-times.json`](results/titus-times.json)). `convert` writes 468 of the 474 rules, which the pinned
Secretlint compiles; their examples are 1,053 that hold a secret and 445 that hold none. 253 findings were labelled.

| Rule | Rules of Titus | What was measured |
| --- | --- | --- |
| 8, 13, 15 | 7 out: `np.generic.2`, `np.generic.4`, `np.generic.5`, `np.pem.1`, `np.google.3`, `kingfisher.cisco.1`, `kingfisher.powershell.1` | 185 differences, 167 of them `np.generic.2`: values Titus finds and `rules` does not, or the reverse, in the same file with the rule alone (a greedy context against the earliest start of a secret, a key block across lines). The other 461 find the same values in both engines. |
| 9, 14 | 15 out: `np.generic.1`, `.3`, `.6`, `.15`, `.16`, `np.http.2`, `np.maven.1`, `np.odbc.1`, `kingfisher.curl.1`, `.dotnet.connstring.2`, `.jdbc.2`, `.jdbc.3`, `.mongodb.3`, `.mysql.1`, `.sqlddl.1` | `not_secret` without the rules' filters: translation strings (`'Password': 'Passwort'`, 33 locale lines of one project), identifiers after `secret` (`generateTwoFactorCredentialsFromEmail`), code (`typeof password !== "string"`, `IDENTIFIED BY @password`), references to variables and templates (`$MVNW_PASSWORD`, `${env.SONATYPE_DEPLOY_PASSWORD}`, `{{password}}`, `Password={password}`), on the corpus or in Titus's own examples of what the rule is not to find. |
| 16 | 20 out | Alone, each takes over 1 s on one file: `np.mattermost.1` 3.3 s on a 7.8 MB C# client, `kingfisher.azurestorage.2` 1.1 s on a `.gitignore` of 3 kB (0.93 and 0.94 s when timed again: it stays near the limit), `kingfisher.travisci.2` 1.4 s on a page of documentation of 6 kB (and 1.0 s on a source file of `documenso` when timed again), the other 17 1.0 to 1.8 s on bundles and generated files of 3 to 17 MB. The 468 together take 679 s on the corpus, one entry at a time. |
| 17 | 174 out | Daodan's configuration without Titus's rules already masks the secret of each of their examples: rules Titus took from Kingfisher or Nosey Parker that Betterleaks or Kingfisher 2.22 already carries. |
| 7, 10 | 252 in the configuration | 16 find something on the corpus, in 21 projects, and none a `not_secret`: of the findings the canary preset lacks, on the corpus and in the examples, 70 placeholders, 35 chosen secrets and 13 provider tokens. The provider tokens on the corpus: Sentry DSNs with their key (`codex-monitor`, `electron-fiddle`, `karakeep`), Google OAuth client secrets (`GOCSPX-…` in `hoppscotch` and `plausible`), a HashiCorp Vault token (`atuin`), a key block (`bank-of-anthos`). The other 236 find nothing on the corpus, which says nothing against them. |
| 12 | the owner chose to keep them all (16 December 2026) | `daodan`, now Secretlint's own rules, Betterleaks's 418, Kingfisher's 65 and these 252 (735 entries), takes 5.13 times the time of `own` on the corpus (206.6 s and 40.3 s; 1.9 times the configuration before Titus, 108.5 s; 2 of 80 projects stay under 1.5, the median is 3.13). One text at a time, a source file of 11 kB goes from 0.06 s to 0.10 s, as before, and a 3 MB bundle from 0.09 s to 4.58 s (1.17 s before Titus). |

The harm of each rule left out is beside its id in `daodan/secrets/data/secret-rules.json`.

## The catalogues' rules in Daodan's engine

**Question.** The owner's decision of 16 December 2026: Daodan runs the catalogues' rules in an engine of its own
(`daodan/secrets/engine.py`), RE2 with an Aho-Corasick pass on the keywords, in place of Secretlint's pattern rule.
The rule runs as its catalogue wrote it, and the secret is the group its tool takes, so nothing is written as a
lookbehind. Which rules does a harm in this engine, and does the configuration stay within today's time?

**Conversion.** `patterns.engine_rule`: the expression and the path as RE2 reads them (`translate.re2`: the tree of
Python's parser written back without `(?x)`, with regexp2's `^` and `$` as `(?m:^)` and `(?m:$)`, a count over 1000
open), the keywords as for Secretlint, and the secret as the tool takes it: Betterleaks's `secretGroup`, else its
first group that matched; Kingfisher's group as `patterns` reads it; Titus's `secret_group`, else its `SecretCapture`
on the groups that took part in each match (`take: titus`), so no Titus rule is refused for that any more. Refused,
with the reason: a lookaround and a repetition RE2 does not read.

**Measure.** `measure_rules.py`, for each catalogue: the engine with every rule `engine_rule` writes, each
alone in its findings, on the corpus, the seeded values and the catalogue's examples, timed per rule and file, beside
the bare tool's findings of the measure above (`<source>_bare`); a rule that was not in that measure (one
`convert` refused) runs now in the bare tool too.

```sh
python -I benchmarks/secret-detection/measure_rules.py <work> --source <name> --seeded <work>/seeded --out benchmarks/secret-detection/results/<stem>-engine.json
python -I benchmarks/secret-detection/measure_rules.py <work> --source <name> --report --queue <work>/<stem>-engine-queue.jsonl --out benchmarks/secret-detection/results/<stem>-engine-summary.json
```

**Decision rule**, written on 16 December 2026 before this measure. Rules 7 to 17 hold, with the engine in the place
of `rules`, and the `except` of each catalogue in `secret-rules.json` is written again from this measure alone (a
rule Secretlint's engine left out, by rule 8 or 16, is decided again):

18. A rule `engine_rule` writes is taken (rule 7). A rule RE2 does not read stays out with its reason, never written
    again by hand.
19. Rule 16 reads the engine's time: a rule goes under `except` when, alone in the engine, it takes more than 1 s on
    one file of the corpus.
20. Rule 12 for the engine: the configuration (Secretlint's own rules, and the engine with the rules taken) does not
    take more than today's on the corpus (206.6 s) and on the 3 MB bundle (4.58 s), the engine's start included. If it
    does, the owner chooses.

**Result**, measured on 16 December 2026 in a cloud container, to be run again on Modal
([`results/rules-engine.json`](results/rules-engine.json), [`results/kingfisher-engine.json`](results/kingfisher-engine.json),
[`results/titus-engine.json`](results/titus-engine.json), their `-summary.json`, and
[`results/engine-times.json`](results/engine-times.json)). The bare tools' findings are those of the measures above,
read again; the rules `convert` had refused ran in the bare tools now. 33 findings were labelled.

| Rule | Rules | What was measured |
| --- | --- | --- |
| 18 | written: Betterleaks 421 of 422, Kingfisher 85 of 86, Titus 467 of 474 | Refused: Betterleaks's `pkcs12-file` (a rule on file paths), Kingfisher's `connection-string.password.jdbc-query` (a repetition RE2 does not read), Titus's `np.aws.6`, `np.generic.5`, `np.generic.6`, `titus.http-json.1` (a lookaround), `kingfisher.gcp.1`, `np.html.1` (a group name twice) and `np.phpmailer.1` (a class with two negations). New beside Secretlint's pattern rule: Betterleaks's `microsoft-teams-webhook`, ten Kingfisher rules with a `path` that names a file (`.netrc`, a tool's configuration), three Titus rules whose secret depends on the groups that matched. |
| 8, 13, 15 | out: Betterleaks's `generic-api-key`, `generic-password`; Titus's `kingfisher.privkey.2`, `np.google.3` | The two generic rules end where a value does, which RE2 and Betterleaks read apart (6 and 225 differences; they mask code too, rule 9). `kingfisher.privkey.2` finds three key blocks indented in YAML and in mail that Titus does not; `np.google.3` one value in a locale file. The other rules find the same values as their tools, on the corpus, the seeded values and the examples: so do `kubernetes-secret-yaml`, `np.generic.2`, `np.pem.1` and `kingfisher.powershell.1`, which differed in Secretlint's engine. |
| 9, 14 | out: Betterleaks 6, Kingfisher 11, Titus 19 | As in Secretlint's engine, and now `kubernetes-secret-yaml` (a key of a Secret's `data` with a user name in it), `kingfisher.openweather.1` (a run of base64 inside a bundle), `kingfisher.powershell.1` (a reference to a workflow's secret), `np.generic.2` (a public search key), `np.generic.4` (`password = null;`) and `np.github.6` (commit hashes after `create-github-app-token@`). |
| 17 | out: Titus 178 | The 174 of Secretlint's engine, and 4 that rule 16 had left out first: `kingfisher.ibm.1`, `kingfisher.messagebird.1`, `kingfisher.nytimes.1`, `np.linkedin.2`. |
| 19 | none out | No rule takes 0.1 s on one file of the corpus (the slowest, `kubernetes-secret-yaml`, 0.095 s on a Kubernetes manifest); in Secretlint's engine 20 of Titus's took over 1 s. |
| 7, 10 | in: Betterleaks 419, Kingfisher 74, Titus 268: 761 | 735 in Secretlint's engine. |
| 20 | within today's time | The engine with the 761, compiled once (0.31 s), takes 79.1 s on the corpus; with Secretlint's own rules (40.3 s) 119.4 s, against 206.6 s. One text at a time, the 3 MB bundle takes 0.78 s in the engine (4.58 s before); the slowest file, a 17 MB type declaration of `workbench-gtk`, 2.43 s. |

The three sections above measured Secretlint's pattern rule, which no longer runs these rules: their results stay as
they were measured, with the commands of commit `c29f5a1f`.

## Secretlint's rules in Daodan's engine

**Question.** The owner's decision of 16 December 2026 («Sì, porta anche Secretlint»): Secretlint's own rules run in
Daodan's engine too, and Secretlint's executable leaves Daodan. Does the engine find what the executable finds, with
the same rules, in no more time?

**Port.** `daodan/secrets/secretlint.py` reads each rule's patterns from `@secretlint/core` 14.1.0 (its npm tarball,
by sha256) with tree-sitter's TypeScript grammar; `translate.javascript` writes them for RE2, a lookaround at an edge
as a consumed group around the secret; `checks.py` holds what each rule's `report` checks. A pattern behind an option
Daodan does not set (`when`) is not taken, nor `filter-comments`, which reads Secretlint's own directives.

**Measure.** `compare_secretlint.py`, with the rules the register names in `secretlint` alone: Secretlint's own
snapshot inputs (`packages/@secretlint/core/test/builtin/rules/*/snapshots/*/input.*` at tag `v14.1.0`, commit
`1ef7689b`), each in the engine and in the release's executable, by rule and UTF-16 range; and the 80 corpus projects,
by file, rule and value, against the `canary` findings `measure.py` kept, with the engine's time.

```sh
python -I benchmarks/secret-detection/compare_secretlint.py <work> --snapshots <secretlint checkout at v14.1.0> --out benchmarks/secret-detection/results/compare-secretlint-14.1.0.json
```

**Decision rule**, written on 16 December 2026 in the plan the owner approved, before this measure:

21. The port replaces the executable only if, on every snapshot input and every corpus project, the engine finds the
    same rules at the same ranges as Secretlint 14.1.0, and takes no more time on the corpus than Secretlint's own
    rules took in the executable (40.3 s, rule 12). A difference is fixed in the port, never labelled away.

**Result**, measured on 16 December 2026 in a cloud container
([`results/compare-secretlint-14.1.0.json`](results/compare-secretlint-14.1.0.json)): 193 of 193 snapshot inputs
the same, 0 different; on the 80 projects the same 138 findings, 0 projects different; 27.3 s in the engine against
40.3 s. A case neither set holds, two secrets glued together at the text's start, came out of the tests
(`tests/test_secrets_secretlint.py`): the second search read `\A` where JavaScript reads the character before
`lastIndex`. Fixed in the engine (`engine._compiled`, `resume`) and measured again with these numbers. The executable
left Daodan the same day.

With the placeholders below, 5 snapshot inputs differ from the executable: a sample key that holds the alphabet
(`figd_aBcDeFgHiJ…`, `glsa_abcdefghij…`), which Betterleaks's catalogue filter calls a placeholder. The corpus is
to be measured again with them.

## False positives: the catalogues' negative examples

**Question.** The owner, on 16 December 2026: many tests of false positives. What does Daodan's engine mask in a
text a catalogue gives as no secret?

**Measure.** `false_positives.py`: every negative example of the pinned catalogues (Kingfisher's and Titus's
`negative_examples`, Betterleaks's `fps`, written in Go beside each rule in its module, `cmd/generate/config/rules`,
read with tree-sitter's Go grammar; 348 that the Go code builds are not read), each alone in the engine with all its
rules. Its result names each masked example, the rules, the sha256 of what they mask and the cause: `own`, a rule of
the same catalogue, which drops the value with a filter of its own the engine does not run; `other`, only rules of
the other catalogues.

```sh
python -I benchmarks/secret-detection/false_positives.py [--catalogue FILE ...]
```

**Decision rule**, written on 16 December 2026 after a first count (325 of 1,635 masked) and before any change:

22. What the engine masks in a negative example is listed in `results/false-positives.json`, and
    `tests/test_secrets_false_positives.py` fails on any change of the list (on Modal: it downloads the catalogues).
    A masked value that is no secret and that a model reads (rule 9's `not_secret`) goes to the owner with the rules
    that mask it and what leaving them out loses; a placeholder, a sample key or a secret of another shape is no harm
    (rule 10). A rule of Daodan's own is held to the same: its negatives are written in its test.

**The owner's choice** («Solo i segnaposto», 16 December 2026): of the catalogues' filters, the engine runs only the
placeholders of Betterleaks's catalogue filter (`patterns._placeholders`, `engine.Placeholders`), on every rule's
secret: a variable (`$DB_PASSWORD`, `${X}`, `%X%`), a template (`{{ x }}`), a run of one letter, `true`, `false` or
`null` (as Betterleaks writes it, any secret that holds `false`), a path, the alphabet. A rule's own filter (an
entropy, what a value must hold) is not run, since it lets a secret through.

**Result**, measured on 16 December 2026 in a cloud container
([`results/false-positives.json`](results/false-positives.json)): of 1,635 examples (Betterleaks 721, Titus 554,
Kingfisher 360), 288 are masked (325 without the placeholders): 212 by a rule of the same catalogue, 76 only by others.
They are placeholders a rule's own filter drops (`ghp_xxxx…`, `sk_aaaa…`), sample keys of a real shape (Google's
`AIzaSy…`, `AKIAIOSFODNN7EXAMPLE`, keys with a wrong checksum) and chosen passwords. Code a model reads, in three
rules: Betterleaks's `vault-service-token` and Titus's `np.hashicorp.1` mask `s.makeKubeConfigController` after the
word `vault`; Titus's `kingfisher.uri.1` masks the port of a URL with a password, the group its `SecretCapture` takes.
They stay: without them Vault's legacy tokens (`s.` and 24 characters) and the passwords of
`postgresql://user:secret@host` go unmasked (checked on Titus's and Betterleaks's own examples). Titus's
`np.postgres.1` masked `$DB_PASSWORD`, which the placeholders now leave.

**LaunchDarkly**, the owner's decision of 16 December 2026, in the place of rule 11 (no corpus project holds a key):
the rule `daodan:launchdarkly-sdk-key` reads `sdk-` and a UUID. LaunchDarkly's documentation says only that SDK keys
start with `sdk-` and mobile keys with `mob-` ("do not need to be kept secret"), and gives API tokens no format; the
UUID is the 40 characters the catalogues' rules read after the word `launchdarkly`, so a key of another shape is not
masked by it. Titus's `kingfisher.launchdarkly.2` is under `except`: it masks the client-side ID, which "does not need
to be kept secret". Both in `tests/test_secrets_own_rules.py`.

## Canonical catalog

The [secret catalog workflow](../../.github/workflows/secret-catalog.yml) rebuilds the pinned inputs in a PR.
It replays the upstream negatives and retains detector-level attribution in the historical comparison by
expanding the origins of each shipped variant. Only this diagnostic view reports upstream names. The
application and the timing benchmark run the deduplicated catalog with the reviewed placeholder policy.
Keep the full corpus and label queue private to the benchmark environment.

On 17 December 2026 the [rebuild](https://github.com/acaprino/daodan/actions/runs/50027512857)
produced 674 identities and 821 variants. The same 288 of 1,635 negatives were masked. Two examples
changed ranges, `titus:np.generic.9#1` and `betterleaks:generic_credential_uri.go#18`. An HTTP credential URI
with a port now masks the URI. A boolean placeholder must occupy the entire value. New tests also check
encrypted RSA blocks and adjacent SDK keys. The earlier corpus and timing measurements remain historical.
The canary miss counts in the historical summary now use total groups per label minus canary hits,
independently of Daodan misses.

On the same private benchmark data, `report.py <work> --intake <work>/intake.json` counts projects with
a labelled provider credential missed by Daodan per second-opinion detector, including TruffleHog.
The report carries detector IDs and counts only. Unlabelled groups remain in the private review queue.
Check provider documentation and add independent synthetic tests before proposing a new Daodan rule.
A grouped hit can cover another value on the same line, so confirm the interval separately.

### Pending rules and exclusions, 17 December 2026

**Question.** Of the 155 Gitleaks rules pending comparison and of the rules the register leaves out, which mask a
value the shipped catalog leaves, and at what cost?

**Measure** (aggregates and value fingerprints only, no value written; a cloud container, no provider contacted,
no project code run): each rule alone in the engine with the placeholders, against the shipped catalog, on the pinned
catalogues' positive and negative examples (1,870 and 1,926, Go `tps` and `fps` read with tree-sitter) and on the 80
corpus projects (79,773 text files walked from disk, not the tracked set); for each Gitleaks rule also 150 values
generated from its expression (`hypothesis.from_regex`, derandomized) and checked against the catalog.

**Decision rule**, written on 17 December 2026 after the measure, so it is no blind test:

23. A pending rule whose identity the catalog already ships enters only when it masks, on the corpus or on the
    catalogues' positive examples, a value the shipped catalog leaves or leaves in part, and masks no `not_secret` on
    the corpus and no negative example the catalog leaves; otherwise it goes under `except` with what it adds or its
    harm.
24. Rule 17 reads the corpus too: a Titus rule it left out is taken when it alone masks a labelled `provider_token`,
    under the conditions of rule 23. A rule whose harm no longer reproduces (the placeholders of rule 22 keep it)
    is taken under rule 23, or goes to the owner when it would mask a placeholder or a sample secret of the negatives.

**Result.** Gitleaks: 135 rules mask nothing the catalog leaves. `authress-service-client-access-key` is taken, since
Betterleaks's value ends at `\b` and leaves a trailing `=` or `-`; 154 rules go under `except`. Titus's
`np.google.5` is taken (a Google API key closed by `<` in kotlinconf's `GoogleService-Info.plist`, labelled
`provider_token`), `np.youtube.1` stays out (only the same key), Kingfisher's
`connection-string.password.single-quoted` stays out (it masks code and references between single quotes). Kingfisher's
`connection-string.password.double-quoted` and Titus's `np.generic.3` go to the owner (two placeholders; one sample
password of the negatives). The catalog then had 693 identities and 872 variants. The same 288 of 1,635 negatives are
masked, with the same values: 16 Betterleaks `gcp.go` examples (Google's sample keys) also list `titus:np.google.5`.
The scoped settings pass 8,175 checks and the Stack Analyzer probes 385 of 385. On the corpus the 575 findings are
unchanged and one is added, the kotlinconf key. The catalog took 67.1 and 67.9 s on the 79,773 files before and
70.7 and 66.2 s after, interleaved: no measurable change.

### Where a token ends, 17 December 2026

**Question.** Betterleaks's and Gitleaks's generator closes every unique token with `secretSuffix`
(`cmd/generate/config/utils/generate.go`): a quote, a space, `;`, an escaped line break or the end. A token followed by
`<` (XML, a plist, Android strings), `&` (a URL query), `,`, `)`, `]`, `}`, `>` or `|` is lost, in 316 of the
catalog's variants (the adversarial oracle, `tests/test_secrets_adversarial.py`). Betterleaks 2.0.3 adds `)` alone.
Does widening the suffix by those characters lose anything?

**Decision rule**, written on 17 December 2026 before the measure:

25. `patterns.engine_rule` widens the generator's suffix by `<>&,)]}|` in every Betterleaks and Gitleaks rule that
    ends with it, when, against the catalog without the change: the catalogues' negative examples (rule 22) show no
    further masked example but placeholders and sample keys (rule 10); the 80 corpus projects show no further
    `not_secret`; the Stack Analyzer probes and the scoped settings pass as before; the time on the corpus does not
    change measurably. Otherwise the widening goes to the owner with what it adds and its harm. The deviation from the
    upstream expression is a row of `docs/upstream-gaps.md`, to be proposed upstream.

**Result of rule 25** (aggregates only, the 79,773 files of the 80 projects walked from disk): the oracle's 10
boundary cases pass, the probes pass 385 of 385 and the scoped settings 8,175 checks, 80.9 s before and 79.1 s after.
It fails twice. On the corpus the 586 findings stay and 6 are added: 2 `not_secret` (a C# identifier after
`GetString("…_Dropbox", `, closed by `)`, in `sharex`: the generator's name-bound form,
`(?:dropbox)…(?:=|…|,)…([a-z0-9]{15})`, reads `,` as an assignment), 2 more `not_secret` (`s.` and a 24-letter
property of a minified bundle closed by `||`, Vault's legacy token, in the same Yarn release of `actual` and
`electron-fiddle`) and 2 placeholders (`sk_live_abc123xyz789)` in `hoppscotch`). Of the negatives, 291 are masked
instead of 288: two placeholders of Hugging Face's (`api_org_XXXX…`) and a Power BI link closed by `)` that
Grafana's rule reads as a key. So rule 25 is not applied.

26. Written on 17 December 2026 after rule 25's measure, before its own: the suffix is widened by `<>&,)]}` (no `|`)
    only in the generator's unique tokens, `\b(` and the secret before the suffix (`generateUniqueTokenRegex`); the
    name-bound form (`generateSemiGenericRegex`), whose value has no prefix of its own, keeps it. Rule 25's conditions
    hold.

**Result of rule 26**, taken: 132 Betterleaks rules (and 50 of Gitleaks's, which enter only by rule 23) end their
token there. On the corpus the 586 findings stay and 2 are added, the placeholders `sk_live_abc123xyz789)` of
`hoppscotch` (labelled `placeholder`); 82.3 s before and 81.2 s after. The negatives masked are 291: Hugging Face's
two placeholders and the Power BI link, an access key of a report published to the web (a secret of another shape,
rule 10). The probes pass 385 of 385 and the scoped settings 8,175 checks. The oracle's boundary cases of
`tests/test_secrets_adversarial.py` pass; a token followed by `|`, `:`, `(`, `[`, `{`, `#` and the like stays a
known gap there.

### After the review, 17 December 2026

`run.sh` on the 80 projects with every change of the review (base64 decoding, UTF-16 runs, the overrides, rules 23 and
26): 588 findings instead of 575, no error, no unlabelled group. Daodan finds 36 of the 40 labelled `provider_token`
(35 before), 43 `chosen_secret` (42), 75 `placeholder` (75) and still no `not_secret`. The 13 findings added are 6
private keys in base64 in `bank-of-anthos`'s Kubernetes Secrets (the decoding), 4 `SECRET_KEY_BASE` values of
`plausible` that start with `/` (`configured_literal`), `kotlinconf`'s Google key closed by `<` (`np.google.5`) and
`hoppscotch`'s 2 placeholders (rule 26); 13 key blocks that now end before their line break have a new fingerprint and
keep their label. Of the 4 `provider_token` missed, 3 are the PKCS#12 key stores (binary files) and the fourth is no
miss: `bank-of-anthos`'s line-18 group is gitleaks's `jwtRS256.key: ` and the base64 block that Daodan masks from the
end of its key name on, the same secret as the line-23 group (the "second place" above is that). Every provider
credential written as text is masked: 36 of 36 distinct ones, the grouping of `report.py` counting the duplicate apart.

The time is the cost: 61.7 and 61.8 s before, 77.2 and 77.5 s after, interleaved on an idle machine
(`measure_rules.py --times`, the 79,773 files walked from disk). With the decoding off (`engine.DECODE_DEPTH = 0`) the
same tree takes 62.7 s: base64 decoding is the 15 s, a quarter more. On the 25 projects of the review's extra corpus
(not in this repository) the time goes from 76.0 to 81.1 s and the peak memory stays 111.5 MB median, 421.6 MB at most.

### Cheaper decoding and masking, 17 December 2026

**Question.** The owner keeps the base64 decoding (decision 1 of the review). Can the engine find the same secrets at
the same places in less time, and can the mask hold less than its 9 to 10 times a large text's size?

**Decision rule**, written on 17 December 2026 before the measure:

27. (B1-engine) A change that only makes `engine.py` or `secret_mask.py` cheaper is taken when all three hold:
    (a) on every tracked text file of the 80 corpus projects (the 79,773 files `measure_rules.py --times` reads) and on
    every case of the adversarial oracle (each format of `tests/secret_formats.py` in each context it applies to),
    `Engine.findings` (each rule, start and end, in its order) and `secret_mask.masked` (the masked text, `found` and
    `kinds`) are the same before and after, compared by their sha256 only; (b) `measure_rules.py --times` on the 80
    projects, run before, after, before, after in one session, gives each run after less time than each run before,
    the mean at least 5 % lower; (c) the peak resident memory of `secret_mask.masked` on large synthetic texts without
    a credential (a 50 MB log, a 10 MB bundle, one 2.9 MB line of keywords, 5 MB of 100-character lines, as the
    review's `perf.py` writes them, each in a fresh process) is no higher on any of them and lower on the log. A part
    that changes any output, or brings no gain under (b) or (c), is not taken. The time per decodable run (the review's
    85,000 runs in 3.5 MB) is reported, not a condition.

**Decision rule**, written on 17 December 2026 after a probe showed that a text with a credential still peaks at four
times its size under rule 27, and before the measure:

28. (B1-engine) The offsets of the findings are converted (`engine._characters`, `secret_mask._units`) with no copy of
    a text whose characters are all ASCII, where an offset in bytes, in characters and in UTF-16 units is the same.
    Taken when rule 27 (a) holds with it, and the peak of Python's allocations during `secret_mask.masked` (tracemalloc,
    each in a fresh process) is lower on an 8 MB log of `perf.py` with one synthetic GitHub token in its middle, and no
    higher on the same log with an `é` on its first line.

**Decision rule**, written on 17 December 2026 after a probe showed that the second log of rule 28 peaks at 13 times
its size in CPython's `str.lower`, which reserves three UCS-4 characters for each character of a text outside ASCII,
and before the measure:

29. (B1-engine) The keyword prefilter (`Engine._candidates`) lowers the text piece by piece, each piece longer by a
    keyword less one character, and lowers it whole only when it holds `Σ` (U+03A3), the one character whose lower case
    in CPython depends on the characters around it. Taken when rule 27 (a) holds with it, and the peak of Python's
    allocations during `secret_mask.masked` (as rule 28 measures it) is lower on the second log of rule 28 and no
    higher on the first log of rule 28 and on the four texts of rule 27 (c).

**Result of rules 27, 28 and 29**, all taken, measured on 17 December 2026 in a cloud container that other jobs
shared:

- (a) On 133,953 texts the sha256 of `Engine.findings` and of `secret_mask.masked` are the same before and after:
  the 98,177 tracked files of the 80 projects (the 79,773 text files, and the binary ones as the review hook reads them)
  and 35,776 oracle texts (each of the 4,472 pairs of a format and a context, alone, after an astral character, after
  an `é`, with a lone surrogate, after a BOM, and in base64, base64url and base64 twice).
- (b) `measure_rules.py --times`: 113.6 and 109.5 s before, 90.3 and 88.3 s after, 20 % less. Of the 4,294,229
  runs of base64 the 79,773 files hold, the 2,296,209 whose first digit cannot begin text are no longer matched, and
  529,569 of the 1,998,020 left are not decoded, their length one more than a multiple of four; the other 1,468,451
  are still decoded one by one, and 300 of them are text (in those 300 texts, 334 runs more are decoded, none of them
  text): 92.8 s with the decoding, 81.0 s without, run one after the other. The first match of each rule, searched once
  (`spans_of`), saves 0.9 s of 56.4 on the 1.1 million rule runs, paired file by file. The review's 86,267 decodable
  runs in 3.6 MB take 1.61 s instead of 2.04, 19 µs a run, as each decoded text is read again by the rules; its one run
  of 4.7 MB 1.04 s instead of 1.20.
- (c) Peak RSS, each in a fresh process: the 50 MB log 497.8 MB before, 220.0 after (writing the text peaks there,
  before `masked`), the 10 MB bundle 176.0 and 134.6, the 2.9 MB line of keywords 122.8 and 122.2, the 5 MB of lines
  135.3 and 109.5. Python's allocations during `masked` alone (tracemalloc): 350 and 50 MB, 70 and 20, 19.2 and 6.0,
  35 and 6.0. Each part lowers them, measured with the others in place: the keywords looked for before the UTF-8 copy
  and the lower-case bytes made only for a rule of lines (the log 155 MB without it), the mask written in the text's
  own characters (250 MB without it), the text lowered for pyahocorasick a piece at a time (250 MB without it).
- Rule 28: on the 8 MB log with a token, 24 MB without the ASCII path and 16 with it (56 before); with an `é`, 104 and
  104. Rule 29: on the log with an `é`, 104 MB before it and 28 after (120 before all three); the others no higher
  (16 and 16, 55 and 50, 20 and 20, 7.7 and 6.0, 10 and 6.0).

A text that holds `Σ` is still lowered whole, 14 times its size; the 1,468,451 runs that can begin text and have a
length base64 can have are still decoded one by one.

Before rule 27 was written, the engine was profiled on a synthetic text, and the decoding's time, candidate decoders,
candidate run expressions and the rules' runs were measured on the corpus files, to choose what to build. Those
measures are no part of the result: (a), (b) and (c) came after the rule's commit, and rules 28 and 29 were each
committed before their own measures.

### Tokens closed by `:`, `(`, `[`, `{`, `#` or `@`, 17 December 2026

**Question.** Rule 26 left a unique token followed by `|`, `:`, `(`, `[`, `{`, `#` and the like unmasked (rule 25
failed on `|`, in minified bundles). Which of the others can close a token too?

**Decision rule**, written on 17 December 2026 before the measure:

30. (B1-engine) The suffix of the generator's unique tokens (rule 26) is widened by `:`, `(`, `[`, `{`, `#` and `@`,
    which follow a token in a URL's user and path, a call, an index, a literal or a comment. Each character is taken
    when the findings it adds on the 80 corpus projects (a finding is added by the character after its secret) hold no
    `not_secret`, and the negative examples it adds to those masked (rule 22) are placeholders, sample keys or secrets
    of another shape (rule 10); with the characters taken, the Stack Analyzer probes and the scoped settings pass as
    before, and the time on the corpus does not change measurably. A character left out stays a known gap in
    `tests/test_secrets_adversarial.py` and in `docs/upstream-gaps.md`.

**Result of rule 30**: `:`, `[`, `{`, `#` and `@` taken, `(` not. With the six characters, the 588 findings of the 80
projects stay and 7 are added: 6 `not_secret` closed by `(`, Vault's legacy `s.` token on a camel-case method call of
a minified bundle (three in each Yarn release of `actual` and `electron-fiddle`, as rule 25 found with `||`), and 1
closed by `:`, `hoppscotch`'s Stripe placeholder of line 253 again (the same value, so the same labelled group).
`[`, `{`, `#` and `@` add nothing. The negatives masked stay the same 291 examples with the same values. Without `(`:
the 588 stay and the placeholder is added; on the 25 projects of the extra corpus the 366 findings stay, none added.
126 variants of the catalogue end with the widened suffix (125 of Betterleaks's, 1 of Gitleaks's). The probes pass 387
of 387 and the scoped settings 8,175 checks. Paired on each of the 79,773 files, the engine took 85.12 s with the
catalogue before and 85.25 s after. In `tests/test_secrets_adversarial.py` the nine token formats of `ADJACENT_KNOWN`
now keep both tokens joined by `:`, `[`, `{`, `#` or `@`; `|`, `(`, `!`, `?`, `*`, `%`, `$`, `^`, a backslash and a
no-break space stay a known gap, with its row in `docs/upstream-gaps.md`.

### A value without a digit at a named setting, 17 December 2026

**Question.** `configured_literal` (`daodan/secrets/checks.py`) keeps the value of a named setting only when it holds
a digit and a letter. A random value without a digit stays in clear: about 3 % of 20-character base64url keys and
0.36 % of 32-character base62 ones (the review's ENG-10). Gitleaks's and Betterleaks's `generic-api-key` drop it too
(`^[a-zA-Z_.-]+$`), but they read any name, while at a named setting a secret is expected. Can such a value be kept
without masking words?

**Decision rule**, written on 17 December 2026 before the measure:

31. (B1-engine) `configured_literal` keeps a value with a letter and no digit when its Shannon entropy is above 3.5
    bits per character, the floor of Gitleaks's and Betterleaks's `generic-api-key`; every other exclusion stays, and
    a short chosen value (`changethis`) stays as written, since the shapes read 20 characters at least. It is taken
    when, against the check without the change: the 80 corpus projects show no further `not_secret` (rule 9) and
    every further finding is listed with its label; the negatives masked change only by placeholders, sample keys or
    secrets of another shape (rule 22); `false_positives.py --check-settings` and the Stack Analyzer probes pass as
    before. Otherwise the digit test stays, and a value without a digit stays a known gap with its test.

**Result of rule 31**: the conditions it writes hold, it is not taken on one it does not write, and taking it is the
owner's decision. With the floor, a random value without a digit is masked at the 132 generic named settings of
`.env` (32 letters: 132 instead of 1; 20 characters of base64url's letters, `-` and `_`: 130 instead of 0, the other
two at or under the floor). The 589 findings of the 80 projects and the 366 of the extra corpus do not change, nor
do the 291 negatives masked; the scoped settings pass 8,175 checks and the probes 387 of 387. Those negatives are the
catalogues', as `false_positives.py` lists them: rule 22, which rule 31 cites, also writes the negatives of Daodan's
own rules in their tests, and rule 31 did not name them. With it 8 tests fail: `tests/test_secrets_adversarial.py`
finds the reference `settings.DB_PASSWORD` masked at `DB_PASSWORD=` in `.env` and in a Maven `<password>` (2 cases),
a value a model reads; the own rules' tests find two placeholders masked,
`bb_live_lowercase_identifier_without_digits_or_caps` (1 case) and `django-insecure-$(KEY)` (4), no harm by rule 10;
and the gap's own strict xfail passes. A test's expectation is not changed to take a rule, and rule 22 sends the
masked reference to the owner with what leaving the floor out loses (the values above). Telling a random value from a
reference or a phrase takes Betterleaks's `failsTokenEfficiency` (`internal/exprruntime/bindings_filter.go`, the
cl100k BPE vocabulary through `tiktoken-go`), which the engine does not run. Until the owner decides, the digit test
stays; the value without a digit is a known gap (`test_a_random_value_without_a_digit_is_masked_at_every_named_setting`,
strict xfail) and a row of the Known secret holes table.

### Placeholders, tails, extents and public values, 17 December 2026

**Question.** The review left four behaviours of the catalogue open: an angle-bracket placeholder (`<db_password>`,
as MongoDB Atlas writes its connection strings) masked by the protocol rules (COV-11); a fixed-length token rule
(`ghp_` and 36 characters) that leaves the rest of a longer run in clear (SEC-ADV-08); Secretlint's URI rule, which
runs to the next whitespace, and Betterleaks's `jwt`, which takes the backslash of an escaped quote (SEC-ADV-09); and
public values masked, AWS's documentation key pair and Stripe's publishable keys (SEC-ADV-10). Which of them does
Daodan change?

**Decision rules**, written on 17 December 2026 before the measure. Each counts the findings of the current catalogue
on the 80 corpus projects and the 25 of the extra corpus, with their labels:

32. (B1-engine) An angle-bracket placeholder stays masked where a rule reads it: the placeholders are Betterleaks's
    filter alone (the owner's choice «Solo i segnaposto»), which writes no such form in 1.10.1 or 2.0.3, and a masked
    placeholder is no harm (rule 10); the cost is its name, hidden from the model. The rule holds when no finding
    whose secret holds a `<…>` is labelled `not_secret`; otherwise the form goes to the owner with those findings.
33. (B1-engine) A fixed-length token rule keeps its upstream expression: the characters it masks are a whole token,
    and an end boundary would leave a token followed by a letter or a digit wholly in clear. The tail of a longer run
    stays a known gap, with its row and proposal in `docs/upstream-gaps.md`, unless a finding of such a rule is
    followed by a letter or a digit: each is listed, and a `provider_token` among them goes to the owner.
34. (B1-engine) Secretlint's URI rule and Betterleaks's `jwt` keep their upstream extent (Daodan's port of the URI
    rule is at parity with Secretlint): what they mask beyond the secret is the text around it, never a secret left
    readable. It stays a known gap with its row in `docs/upstream-gaps.md`; the findings of those rules whose masked
    text ends in a quote, a backslash, `,`, `]` or `}` are counted as its cost.
35. (B1-engine) A public value of a known shape stays masked: the owner's pact of 15 December 2026 masks «a token of
    a known shape wherever it is», and a sample key found is no harm (rules 10 and 22). A rule that reads a public
    value without a shape of its own goes under `except`, as Titus's `kingfisher.launchdarkly.2` did (the owner's
    decision of 16 December 2026). The findings of the catalogue's identities for public values (publishable and
    public keys, client and access IDs, the AWS key ID, Sentry's DSN) are counted; one labelled `not_secret` sends its
    rule under `except` (rule 9).

**Results**, measured on the 589 findings of the 80 projects and the 366 of the extra corpus; all four rules hold and
nothing changes.

- Rule 32: 2 findings hold a `<…>`, both `placeholder` (a .NET connection string's password); on the extra corpus 1,
  a GCP service account's whole JSON (`provider_token`), where the brackets are incidental. Angle-bracket
  placeholders stay masked.
- Rule 33: 2 findings of a fixed-length rule are followed by a letter or a digit, both `atuin`'s GitHub placeholders:
  one leaves one digit in clear, a longer finding covers the other. On the extra corpus, Azurite's public emulator key
  (`not_secret` there) leaves 9 characters in clear. No `provider_token`: the tail stays a known gap.
- Rule 34: the masked text of 26 of the 190 findings of `database.connection-string` (6 of 21 on the extra corpus)
  ends in a quote, `,`, `]` or `}`; none of the 9 (22) of `jwt.token` ends in a backslash. The extent stays
  Secretlint's and Betterleaks's, with their rows in `docs/upstream-gaps.md`.
- Rule 35: the identities for public values find the AWS key ID 8 times (`placeholder`; 18 on the extra corpus, 8 of
  them `provider_token`) and Sentry's DSN 3 times (1), labelled `provider_token`; AWS's documentation pair is 8 key IDs
  and 2 secret keys (8 key IDs), all `placeholder`. None is `not_secret`, and no client ID or publishable key is
  found: they stay masked; the text keeps their place and length, and `secret_mask.masked` names their kind.

### Named settings beyond environment files, 18 December 2026

**Question.** A named setting (`dotenv` in `secret-rules.json`: 28 patterns, each a list of names its publishers
document and the shape of their value) is read only in an environment file (`ENV_PATTERNS`). The same names hold a
literal in the forms their tools document outside it: the Compose file's `environment` map and list
(`KEY: value`, `- KEY=value`), Kubernetes's `EnvVar` (`- name: KEY`, then `value: …`), GitHub Actions's `env` and
GitLab CI's `variables` (a map, and GitLab's `KEY:` with `value:` under it). A value of 32 characters at 12 reviewed
names is masked in `.env` (12 of 12) and in none of 7 YAML forms (0 of 84); the review found them in Compose,
Kubernetes and GitHub Actions files (COV-04). It also left open database container names and connection forms
(COV-07), names and a settings package without a rule (COV-13), URI and file forms (TC2-05) and wallet and registry
forms (TC2-14). Which of them does Daodan read, and from which source?

**Upstream first.** Every rule of the pinned catalogues and of Betterleaks 2.0.3, those under `except`, the noisy and
the components too, ran alone in the engine on 112 synthetic forms of the six findings (and, after the stage's
verification, on the 145 names whose patterns read 20 to 256 characters, in five YAML forms). No rule reads a named
setting in a YAML form but the generic ones under `except` by rules 8 and 9 (Betterleaks's `generic-api-key` and
`generic-password`, Gitleaks's `generic-api-key`, Titus's `np.generic.1`, `np.generic.2` and `np.generic.17`) and
Betterleaks's `upstash-redis-rest-token`, whose keyword `upstash` reads `UPSTASH_KAFKA_REST_PASSWORD`; none reads a
Kubernetes `EnvVar` or GitLab's `KEY:` with `value:` under it. Titus's
`kingfisher.jdbc.2` and `kingfisher.jdbc.3` read JDBC credentials in a query (`?password=`) and in `;` properties
(SQL Server), and Betterleaks's `generic-credential-uri` reads a credential URI with an empty user
(`redis://:…@`): all three are under `except` by rule 9 for a reference to a variable, which the placeholders of
rule 22 keep when the rule takes the password alone. Titus's `np.redis.1` does not read its own example
`redis://:…@`, since its user name needs a character. No rule of any catalogue reads `mssql://`, SQLAlchemy's
`dialect+driver://` (but `mysql+pymysql`, Secretlint's), a NATS seed, a BIP-39 phrase outside an environment file, a
Polkadot seed in code or a Solana keypair; Prisma's `sqlserver://`, a Polkadot `secretSeed` in JSON, `.npmrc`'s
`_auth` and `_password` and containerd's registry credentials are read only by the generic rules under `except`
(Betterleaks's `generic-password` and `generic-api-key`, Gitleaks's `generic-api-key`), as the named settings are;
Kingfisher's `connection-string.password.jdbc-query` is refused by RE2 (`invalid repetition size`).
A Kubernetes Secret's base64 `.dockerconfigjson` is masked since the base64 decoding (After the review, above): the
52 characters that encode the credential, in 5 synthetic secrets of 5; the review measured it before.

**Decision rules**, written on 18 December 2026 before the measure. Each counts the findings of the catalog with and
without the change on the 80 corpus projects and on the 25 of the extra corpus, every finding added listed with its
label:

36. (B2-settings) A named setting is read in its YAML forms too: in a `.yaml` or `.yml` file, the map entry
    (`KEY: value`, the key quoted or not, in a list item or not), the entry whose `value:` is on the next line
    (Kubernetes's `- name: KEY`, GitLab CI's `KEY:`), and the list item (`- KEY=value`, quoted whole or not). The
    names, the value's expression and `configured_literal` stay as they are, so a value shorter than a pattern's
    minimum still goes as written (the owner's rule of 10 December 2026). The forms are two more variants of each
    `dotenv` pattern, `daodan:<id>#yaml` and `daodan:<id>#yaml-item`, in the pattern's identity and with its
    overrides; the variant of environment files does not change. They are taken when: the corpora show no
    `not_secret` among the findings added; the negatives masked do not change (291, rule 22);
    `false_positives.py --check-settings`, with `compose.yaml` added to its paths, finds nothing; the Stack Analyzer
    probes pass as before; the time on the corpus does not change measurably. A form that fails one stays out, a
    known gap with its test.
37. (B2-settings) Rule 24's second sentence, for three rules under `except` for a reference to a variable: Titus's
    `kingfisher.jdbc.2` and `kingfisher.jdbc.3`, with `take: password` (their `token` is the whole URL, which Titus
    keeps from references by a filter Daodan does not run), and Betterleaks's `generic-credential-uri`, whose secret
    is the password. Each is taken alone under rule 23, in the identity of its kind (`jdbc.credentials`,
    `uri.credentials`), when it masks on either corpus or on the catalogues' positive examples a value the catalog
    leaves, no `not_secret` on either corpus and no negative example the catalog leaves. It goes to the owner when
    what it masks there is a placeholder or a sample secret; otherwise it stays under `except`, its reason updated
    with what it adds and its harm.
38. (B2-settings) A name, a path scope or a shape that no catalogue reads (COV-07, COV-13, TC2-05, TC2-14) enters
    Daodan's own rules only under rule 11 read across both corpora: its publisher documents it as a secret, and a
    literal value (not a reference to a variable, not kept by the placeholders) of any length is seen at that name or
    in that shape in at least 2 of the 105 projects: in an environment file or a form of rule 36 for a name, in a
    module of a `settings` package for Django's `SECRET_KEY`, in any text file for a shape. A name joins the
    `dotenv` pattern of its kind (a password, a key, a token) with that pattern's expression, under rule 36's
    conditions. Otherwise it stays a known gap with its count, a row of the Known secret holes table and a strict
    xfail.

A short database password (COV-05: 6 to 17 characters in the corpus) needs no rule: it is a chosen value, which
«still goes as the project wrote it» (the owner's rule of 10 December 2026); the minimum of 20 characters stays.

**Results**, measured on 18 December 2026 against the catalog of the stage's base (873 rules), on the 589 findings
of the 80 projects and the 366 of the extra corpus.

- Rule 36 is taken. The 56 variants (two for each of the 28 `dotenv` patterns, 929 rules) leave the findings of both
  corpora as they were, byte for byte, and the 291 negatives masked; `--check-settings`, now under `compose.yaml`
  too, makes no hit in 9,810 checks (8,175 under the five paths before); the probes pass 387 of 387, their CSV the
  same. The 12 reviewed names are masked in the 7 YAML forms (84 of 84). Time on the corpus (`measure_rules.py
  --times`, runs interleaved with the base's): 64.7 s and 66.0 s before, 66.3 s and 65.2 s after, a ratio of 1.006.
  Outside the forms, each a strict xfail (`test_a_named_setting_outside_its_read_forms_is_a_known_gap`): a
  Dockerfile's `ENV`, JSON (`app.json`), TOML, YAML's flow collections (`{KEY: value}`, `[KEY=value]`), block
  scalars, explicit keys (`? KEY`), anchors and tags, Kubernetes's `value:` before `name:` or after a comment or
  blank line, GitLab's `description:` before `value:`, Compose's `- KEY="value"` and `- KEY='value'`, and YAML
  under another file name (`docker-compose.yml.example`, `values.yaml.tpl`); `- "KEY"=value` is no YAML (PyYAML
  refuses it). Read with PyYAML's composer, `json`, `tomllib` and the `ENV` lines, the 105 projects hold 2 literals
  at a named setting's name in them: 12 characters in a Kubernetes `EnvVar` with a comment line before `value:`
  (extra corpus) and 5 in a Dockerfile's `ENV`, both under their pattern's 20. JSON holds only 168 translations of a
  label at `SECRET_KEY` and `APP_SECRET` (one project's locale files), TOML none.
- Rule 37 is taken for `kingfisher.jdbc.3`, goes to the owner for `kingfisher.jdbc.2` and fails for
  `generic-credential-uri`, each measured alone. `jdbc.3` (`take: password`, in `jdbc.credentials`) masks its 3
  examples, which the catalog leaves, adds no finding on either corpus and masks no negative. `jdbc.2` does the same,
  but masks one negative the catalog leaves, a sample password of Kingfisher's
  `connection-string.password.jdbc-query` (`?PASSWORD=` in capitals): it stays under `except` with that reason until
  the owner chooses. `generic-credential-uri` adds 70 findings on the 80 projects, 11 of them `not_secret` (one by its
  key: its user name stops at the `:` of `${DB_USER:-default}`, so it takes the rest of the references as a password,
  in tududi's `docker-compose.yml`; ten by the same value labelled in their project), 20 on the extra corpus, and
  masks 9 negatives the catalog leaves, all placeholders or sample passwords: it stays under `except`, its reason
  updated. With it stays a Redis URL with an empty user (`redis://:…@`, as redis-py and Celery write it), which
  Titus's `np.redis.1` misses in its own example (a row of `docs/upstream-gaps.md`): a literal stands in that form in
  3 of the 105 projects (Rust, TypeScript and Ruby sources, an `.env` example). Rule 38 does not reach it, since a
  catalogue's rule reads it. A JDBC password in a query stays a gap too: Kingfisher's rule is refused by RE2 and
  `jdbc.2` waits for the owner (`test_database_urls_left_to_the_owner_or_under_except_are_a_known_gap`). A SQL
  Server password in braces (`password={…}`, the driver's escape) carries two labels: `jdbc.3` takes the braces with
  it, up to a `;`, nested around Kingfisher's `connection-string.password.odbc-braced`, which takes the whole value
  inside; nothing stays readable, and `prefer_over` drops only an identical interval
  (`test_a_braced_sql_server_jdbc_password_is_masked_whole_under_two_labels`).
- Rule 38 is taken for three names and one shape. `MARIADB_ROOT_PASSWORD` and `MARIADB_PASSWORD` (the MariaDB
  Knowledge Base, «MariaDB Docker Environment Variables») hold a literal in 4 projects each, `MYSQL_PASSWORD` (the
  MySQL image on Docker Hub) in 6: they join `dotenv-password-env`. Their values hold 4 to 14 characters, under the
  pattern's 20, so they add no finding today. SQLAlchemy's `dialect+driver://user:password@host` (its «Database
  URLs») holds one in 2 projects: `sqlalchemy-url-password` (in `database.connection-string`, the password alone;
  Python's `{password}` and `%(password)s` stay as written) adds 5 findings on the 80 projects, one 8-character test
  password in sqlmodel's `.github/workflows/test.yml`, labelled `chosen_secret`, and 2 on the extra corpus, the word
  `password` in a CI file, a chosen test value. With the three rules (931 rules) the negatives, `--check-settings` and
  the probes give what rule 36 gave; the time is 65.5 s and 66.6 s before, 66.6 s and 66.2 s after, a ratio of
  1.005. The rest stays a gap with its count of projects: `MSSQL_SA_PASSWORD`, `SA_PASSWORD` and
  `MONGO_INITDB_ROOT_PASSWORD` 1 each; `MSSQL_PASSWORD`, `ORACLE_PWD`, `ORACLE_PASSWORD`, `APP_USER_PASSWORD`,
  `PGPASSWORD`, `CLICKHOUSE_PASSWORD`, `DOCKER_INFLUXDB_INIT_PASSWORD`, `DOCKER_INFLUXDB_INIT_ADMIN_TOKEN`,
  `COUCHDB_PASSWORD`, `KEYCLOAK_ADMIN_PASSWORD`, `REDIS_PASSWORD`, `FLASK_SECRET_KEY`, `HCAPTCHA_SECRET`,
  `HCAPTCHA_SECRET_KEY`, `SANITY_AUTH_TOKEN`, `X_BEARER_TOKEN` and `DJANGO_SECRET_KEY` 0; `mssql://` 1 (a Markdown
  file); Prisma's `sqlserver://`, a NATS seed, a BIP-39 phrase outside an environment file, a Polkadot seed, a Solana
  keypair (`id.json`), `.npmrc`'s `_auth` and `_password`, containerd's registry password and Django's `SECRET_KEY` in
  a settings package 0 (`test_names_and_scopes_without_two_projects_are_a_known_gap`,
  `test_wallet_registry_and_connection_forms_without_a_rule_are_a_known_gap`). For the owner: `SA_PASSWORD` and
  `MSSQL_SA_PASSWORD` are one setting, which Microsoft's
  [list](https://learn.microsoft.com/en-us/sql/linux/configure/environment-variables) describes as «Configures the
  `sa` password. The `SA_PASSWORD` environment variable is deprecated»: read by setting, a literal stands at it in 2
  projects (one of 25 characters), but rule 38, written before the measure, counts at a name, so it stays out.
- COV-05: at the database images' passwords Daodan reads (`POSTGRES_PASSWORD`, `MYSQL_ROOT_PASSWORD` and the three of
  rule 38) the 105 projects hold 220 literals of 4 to 17 characters, none of 20 or more (5 to 17 on the 80 projects,
  not 6 as written above, which came from the review's count of environment files and Compose): 219 in the forms
  Daodan reads and one, of 12, in a Kubernetes `EnvVar` with a comment line before `value:`; PyYAML counts 222, since
  a merge key (`<<: *anchor`) repeats 2 of them in one project. One project of the extra corpus holds 25 at
  `SA_PASSWORD`, which no rule reads. The minimum stays (`test_a_short_chosen_database_password_goes_as_written`).
- A reference `$(NAME)` (Make, Kubernetes's dependent variables, Azure Pipelines' macros) written as a password is
  masked by `sqlalchemy-url-password` and `jdbc.3`, as by Titus's URI rules at the base (`np.postgres.1`,
  `np.redis.1`, `kingfisher.rabbitmq.1`), and at a name of `dotenv-signing-secret-env` (Django's alphabet) in `.env`
  at the base and now in YAML: Betterleaks's filter, the only placeholders the engine runs (the owner's choice), has
  no such form, and a masked placeholder is no harm (rule 10), as rule 32 found for `<…>`. No finding on the 105
  projects holds `$(`, which 2,186 of their files contain
  (`test_a_make_or_kubernetes_reference_is_masked_where_a_rule_takes_its_characters`).
- TC2-14: a Kubernetes Secret's `.dockerconfigjson` was already masked at the stage's base;
  `test_a_kubernetes_registry_secret_in_base64_is_masked_where_it_encodes_the_credential` keeps it so.

## Stack Analyzer credential probes

The [catalog workflow](../../.github/workflows/secret-catalog.yml) runs
`python -I benchmarks/secret-detection/stack_coverage.py --out stack-coverage.json --csv stack-coverage.csv`.
It compares the IDs of the shipped CLI with the registry at the bundled version. A missing, extra or
duplicate ID requires review. The workflow uploads both files in the `secret-catalog` artifact.
Filter the CSV by technology, category or status. Follow a case key into the JSON for the intended
rule, all matching IDs, file name, exact interval, final mask and placeholder result. Neither file
contains matched text.

### Review criteria

For every technology, check public display names, hosts, named dependencies and imports for unwanted
masking, plus placeholders in the declared dotenv settings. Test a separate opaque 32-character hex
value in the first declared dotenv prefix ending in an underscore, or the normalized technology ID,
followed by `API_KEY`. This diagnostic measures sensitivity to variable names. An incidental match
does not establish the provider or the shape of one of its tokens.

For a concrete fixture, require an exact finding on the target interval, equality of the entire
masked text, and preservation of a placeholder in the same context. Provider fixtures require
their specified canonical ID. A configuration case without an assigned detector records any exact
match for attribution review. All values are synthetic. These are examples of credential shapes
and settings, including legacy shapes. They carry no assertion of validity, provider acceptance,
deployment frequency or exhaustive support.

| Technology status | Evidence |
| --- | --- |
| `direct` | All assigned contexts passed with their intended rule, including at least one technology-specific case. A case under an ID in `shared_ids` of [stack-review.json](stack-review.json) is never technology-specific. |
| `setting` | All cases passed only as explicit settings, possibly with a shared protocol case: a `dotenv.*` ID, or an ID whose every catalog variant reads only named files (`rails.master-key` at `RAILS_MASTER_KEY`, `maven.server-password` in `settings.xml`). No issuer-specific token shape is established. |
| `partial` | Both passing and failing examples exist. |
| `missed` | Every assigned example failed. |
| `other_rule` | The value was protected, with attribution still open. |
| `account` | A reviewed shared credential or parent framework setting passed. |
| `protocol` | Only the specified protocol example passed, such as a database URL or a Bearer value in a curl command, either reviewed in the `protocol` group or assigned directly under a shared ID. |
| `consumer` | The recognized role is a client, public integration, local tool or library. No independent issuer format was assigned. |
| `pending` | Evidence is insufficient to identify a specific credential or a shared example. |

The scopes are disjoint. Each shared reference points to a single passing case. Count distinct cases
once, even if several clients consume them. A cloud control-plane credential says nothing about
data-plane credentials. A curl example says nothing about the same token in a plain header or a file.
A consumer can still handle an application secret.

### Maintain the mapping

1. Edit [stack_fixtures.py](stack_fixtures.py) for a direct example. Record the expected context and
   synthetic shape independently of the detector. Include the path, prefix and any suffix around the
   target. Keep the provider or upstream evidence with the change. Inspect every additional hit.
2. In [stack-review.json](stack-review.json) put every other ID in one group. For `account` and
   `protocol`, use the exact case key from the report. Check the actual authentication mechanism.
   Examples include [AWS SDK settings](https://docs.aws.amazon.com/sdkref/latest/guide/feature-static-credentials.html),
   [Google token types](https://cloud.google.com/docs/authentication/token-types),
   [Azure service principals](https://learn.microsoft.com/en-us/azure/developer/python/sdk/authentication/service-principal),
   [PostgreSQL URIs](https://www.postgresql.org/docs/current/libpq-connect.html#LIBPQ-CONNSTRING-URIS)
   and [HTTP Basic](https://www.rfc-editor.org/rfc/rfc7617). Group `consumer` and `pending` by CLI type.
3. Review differences in the artifact. Only an observed complete miss can enter `known_misses`.
   List every additional label under `known_other_rules`, including nested matches. A label appearing
   or disappearing requires review even when the expected ID still masks the full value. A partial mask,
   a masked placeholder or a newly passing gap requires review. Remove a resolved gap and pin the
   expected ID in the fixture. Never update expectations automatically from scanner output.
4. For new rules follow [catalog maintenance](../../daodan/secrets/README.md#maintenance) and the
   project benchmark criteria. Confirm both the CI result and upstream negative comparison. Catalog
   imports and Daodan originals use the same test. The benchmark never changes the shipping catalog.

### Results on 17 December 2026

The [initial run](https://github.com/acaprino/daodan/actions/runs/50028586467) exercised 28 contexts
across 25 technologies. The [extended review](https://github.com/acaprino/daodan/actions/runs/50032713606) matches all 1,330 bundled IDs. Public signals and
placeholders survived for every ID. Of 318 distinct cases, 204 met the exact mask and placeholder
criteria. Of these, 203 also matched the assigned rule. The other 114 cases produced no finding.
The separate opaque experiment protected 45 of 1,330 values.

| Evidence for the technology | IDs |
| --- | ---: |
| All assigned cases passed with the intended rule | 181 |
| Both hits and misses | 13 |
| Only misses | 100 |
| Masked under a different provider | 1 |
| Shared credential or parent setting only | 157 |
| Shared protocol only | 135 |
| Consumer role | 542 |
| Further evidence needed | 201 |

The PostgreSQL and MySQL URI examples passed. The same technologies missed standalone password
settings. Django's default settings comment changed the result for an otherwise identical assignment.
The Paystack test key was protected under `stripe.access-token`. In the opaque experiment a Box
rule fired for TypeBox, CodeSandbox and two NetBox IDs. Review these overlaps before attributing
detections to a provider. The examples are deliberately selected and cannot estimate real-world recall.
That baseline contained 666 identities with 835 variants.

### Follow-up on named configuration settings

Fix the 114 recorded misses without enabling generic password or API-key rules. Hold the original
technology, value, delimiters and file context fixed. Require the exact intended ID, interval, mask
and unchanged placeholder. Give shared opaque settings a configuration identity. A successful
setting example cannot establish a provider token format. Check key names, paths, references, labels,
delimiters, adjacent assignments, comments and lookalike files as negatives. Require zero new masks
on the pinned upstream negatives and review the separate opaque experiment and Modal corpus before
integration. Any new finding on public source code or a placeholder needs investigation.

On 17 December 2026 the [configuration run](https://github.com/acaprino/daodan/actions/runs/50035218109)
retained all 318 case keys and file paths. All 114 previous misses passed with the intended rule.
All 318 values were fully masked and all placeholders survived. The Paystack sample still matched
Stripe, leaving 317 cases with a confirmed intended ID. Of 295 technologies with direct examples,
205 have a technology-specific case and 89 have only named dotenv evidence. One has the attribution
issue above. Shared credentials, protocol cases, consumers and the 201 pending IDs are unchanged.
The opaque experiment protected 55 values, including ten more explicit API key names.

The catalog now has 684 identities and 861 variants. The original 1,635 negatives still give the same
288 masks under `example.txt`. The catalog workflow also runs `false_positives.py --check-settings`
under `.env`, `settings.py`, `config.py`, `build.gradle` and `settings.xml`. The first replay caught
a WooCommerce placeholder with a repeated suffix. After the fix the scoped rules made zero hits in
8,175 checks. These are repeated contexts of the same upstream examples.
The [80-project run](https://github.com/acaprino/daodan/actions/runs/50034734174) stopped at the Modal
workspace spending limit before measurement. The local comparison below uses the later catalog.

### Attribution and remaining technologies

Keep the original 318 cases and the exact masked intervals. For explicitly named Paystack, Clerk,
Magic and WorkOS settings require only the more specific provider at that interval. Keep the same value under
Stripe on another line and preserve the original source detections for diagnostics. Revisit the 201
pending IDs against the recognized role, authentication mechanism and published settings. Count
opaque settings, shared protocols and consumer roles separately. Keep every unresolved ID visible.

The [17 December run](https://github.com/acaprino/daodan/actions/runs/50038380550) keeps all original
paths and intervals. All 385 distinct cases, including 67 new ones, pass with the intended ID, full
mask and unchanged placeholder. All 1,330 public-signal and placeholder controls pass.

| Evidence | Of the original 201 pending IDs | All IDs |
| --- | ---: | ---: |
| Technology-specific case | 8 | 214 |
| Named dotenv settings only | 47 | 136 |
| Shared credential or parent setting | 6 | 163 |
| Shared protocol or format | 95 | 230 |
| Consumer role | 43 | 585 |
| Further evidence needed | 2 | 2 |

These are catalog IDs. Stack Analyzer lists [Fabric](../../stack-analyzer/src/rules/cms/fabric.ts)
and [Vialink](../../stack-analyzer/src/rules/saas/vialink.ts) as
[catalog-only entries](../../stack-analyzer/src/rules/quality.test.ts). Neither provides a host,
package or setting to establish the intended product. Keep them pending until a recognition signal
or reliable product reference identifies the credential. The CLI spelling `browerbase` is intentional
in the mapping to Browserbase. Other catalog-only IDs with a known product can have a credential
example even when the CLI has no direct detector for the product.

Shared evidence includes headers in a curl command, a JWT, a PEM private key, registry auth and
the shape of an English mnemonic at a named setting. For example,
[CTFd](https://github.com/CTFd/CTFd/blob/0cead44aa696f0e72eea19072ad269e60781dafc/CTFd/auth.py)
uses Bearer authentication with Major League Cyber. The mnemonic example represents a format used by
[Atuin](https://github.com/atuinsh/atuin/blob/a08aeb714e3945ce5db8bdcf42799f6f6674acaa/crates/atuin/src/command/client/account/login.rs),
[IOTA](https://github.com/iotaledger/iota/blob/9c010675c83ae696aee4cf93156445072a03bfd5/docs/content/developer/iota-sdk/how-tos/accounts-and-addresses/create-mnemonic.mdx),
[Polkadot](https://github.com/polkadot-js/docs/blob/473a7fb2dc850b7076588c7032f7065fb46449ed/docs/util-crypto/examples/create-mnemonic.md)
and [Solana](https://github.com/solana-foundation/solana-com/blob/5fb06120b562c4525a6d757f8b81d7227a86deb8/apps/docs/content/cookbook/wallets/restore-from-mnemonic.mdx).
The one synthetic fixture uses non-dictionary words. It gives no evidence about other languages,
base64 keys or wallet files.

The 693 identities have 870 variants. Named settings now disambiguate Paystack, Clerk, WorkOS and
Magic from Stripe, the Upstash Kafka password from Redis and the Yandex API key from X. Fifteen
cases retain reviewed additional labels, including JWT matches and a partial Contentful match.
The separate opaque experiment protected 68 values. Box still matches unrelated variable names
containing `BOX`, including TypeBox and Mapbox. Treat those hits as diagnostics only.
The upstream negative report is unchanged. The additional replay caught a prefixed Browserbase
placeholder during development. After the fix the scoped rules made zero hits in 8,175 checks.

### Shared IDs and the coverage matrix review (17 December 2026)

A database URL carries a password the user chose, under one ID for MongoDB, MySQL and PostgreSQL. Counting it as a
technology-specific case made five database and broker technologies `direct`. With the reviewed `shared_ids`, MongoDB
and Redis are now `protocol`, MySQL, PostgreSQL and RabbitMQ are `setting`. A technology ID whose every variant is
path-scoped also names a setting, not a token shape: Rails, Laravel, Consul, Nomad, Neo4j, Flask, Maven, Terraform
and eight more move from `direct` to `setting`. `direct` falls from 214 to 193 and `setting` rises from 136 to 155.
A new case pins the short-term Amazon Bedrock key: the upstream rules read only its fixed prefix, so the mask stopped
after 44 of its characters and left the presigned URL with its signature readable. Daodan's
`aws-bedrock-short-lived-api-key` takes the whole key as AWS's
[token generator](https://github.com/aws/aws-bedrock-token-generator-python/blob/228eec2bfcf209d53dc776c902e00d9e6548e508/aws_bedrock_token_generator/token_generator.py)
writes it. Django draws `SECRET_KEY` from `abcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*(-_=+)`
([`get_random_secret_key`](https://github.com/django/django/blob/main/django/core/management/utils.py)), but the
value class of `django-secret-key-literal` stopped at `#`, `$`, `(` and `)` and masked 32 of 800 such keys. It now
holds the whole alphabet, and a case drawn from it pins the result. The `.env` rule for `SECRET_KEY`, where Django's
deployment checklist reads the key from (`dotenv-signing-secret-env`), lacked `!@#$%^&*()` as well and masked none
of them; its class now holds them. On the 80 pinned projects neither change adds or removes a finding. All 387 cases pass.

### Local corpus comparison on 17 December 2026

The [Modal retry](https://github.com/acaprino/daodan/actions/runs/50038367467) also stopped before
measurement. At the owner's request the full comparison ran locally on Linux with Python 3.12.
The [aggregate report](results/stack-settings.json) compares `d7005b213` on develop with `aad5c1de0`
on the same 80 pinned projects and 98,177 tracked files. No scanned project code ran. The private
working directory held the raw outputs. No provider verification was enabled.

To reproduce, use the commands in [Method](#method), run `measure.daodan` on the same tracked
files from the baseline checkout and compare the per-project lists by file, line, length, value
fingerprint and rule. Use the same three external scanner outputs and labels for both group counts.
The local run processed 21 projects in sequence and the other 59 in three disjoint batches.
All projects completed. The two revisions produced the same 575 findings in the same order.
The 67 new synthetic cases extend the set of checked contexts. This corpus shows no change in recall.

| Label | Groups | Found by Daodan on both revisions |
| --- | ---: | ---: |
| Provider credential | 40 | 35 |
| Chosen secret | 114 | 42 |
| Placeholder | 137 | 75 |
| Non-secret | 159 | 0 |

Five provider groups remain open. Three are binary PKCS#12 stores reported by file type.
One is a base64 key block in Kubernetes YAML and one is a Google API key next to markup in a
property list. All groups have labels. The Betterleaks, Kingfisher and Titus comparisons retained
the same intake decisions. The 71 seeded values in twelve contexts reproduced the previous report.
The [Secretlint comparison](compare_secretlint.py) matched all 193 snapshot inputs by rule and
UTF-16 interval, and all 138 corpus findings by file, rule and value across 80 projects.
The configured engine took 141.3 s across the corpus plus 0.95 s to compile. It took 1.121 s on
the 3 MB bundle. Other scans were running during timing, so these numbers apply to this run only.
