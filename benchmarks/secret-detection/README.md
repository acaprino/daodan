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

**Found and masked.** `report.py` counts two things for each label. `found_by_<scanner>` (the scanner's column in the
tables below) is detection: the scanner has a finding in the group, however little of the value it spans.
`masked_whole_by_daodan` is masking: every place each finding's value is written in its file comes out of
`secret_mask.masked` masked, line breaks aside (a mask keeps them), with or without a finding of Daodan's in the group.
It is strict: a second opinion's value that takes a setting name or a key block's armour along with the secret is not
masked whole when Daodan masks the secret alone. `found_not_masked_whole` lists each `provider_token` and
`chosen_secret` Daodan finds and does not mask whole, with the units its worst value keeps in the clear and its length,
for a reader to check. A group none of whose values is written in a text file (a binary key store, a value a scanner
decoded) is `not_in_text`: it still counts in `found_by_<scanner>`, and `masked_whole_by_daodan` leaves it out. The
tables up to 17 December 2026 count detection only.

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
The default run is on Modal, started from a cloud session or the owner's computer when the owner asks for it:
`modal run tests/modal_pytest.py --command "sh benchmarks/secret-detection/run.sh /tmp/work" --fetch <result files>`,
where `--fetch` names, separated by commas, the files of `benchmarks/secret-detection/results/` to bring back
(`corpus.json`, `seeded.json`, `summary.json`, each engine's file and its summary, `engine-times.json`,
`false-positives.json`). For a local run explicitly requested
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
open), the keywords as for Secretlint, and the secret as the tool takes it: Betterleaks's `valueGroup` (`secretGroup`
before 2.0), else its first group that matched with some text, else the whole match; Kingfisher's group as `patterns` reads it; Titus's `secret_group`, else its `SecretCapture`
on the groups that took part in each match (`take: titus`), so no Titus rule is refused for that any more. Refused,
with the reason: a lookaround and a repetition RE2 does not read.

**Measure.** `measure_rules.py`, for each catalogue: the engine with every rule `engine_rule` writes, each
alone in its findings, on the corpus, the seeded values and the catalogue's examples, timed per rule and file, beside
the bare tool's findings of the measure above (`<source>_bare`); a rule that was not in that measure (one
`convert` refused) runs now in the bare tool too, and so does every rule when that measure is of another version of
the catalogue (Betterleaks 2.0.3, with its `filesystem` command, since 17 December 2026).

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
`negative_examples`; Betterleaks's tests that expect no finding, written in Go beside each rule in its module,
`rules/`: `rulebuilder.NoMatch`, `NoMatchComponent` and a `config.RuleTest` whose `Expect` is empty, read with
tree-sitter's Go grammar, each under the path its test gives; 107 that the Go code builds are not read; before
17 December 2026, 1.10.1's `fps` of `cmd/generate/config/rules`, 348 built), each alone in the engine with all its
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

### Betterleaks 2.0.3 and two translations, 17 December 2026

**Question.** Betterleaks 2.0 is released (v2.0.3, 16 December 2026; `main` is 8 commits ahead, unreleased): what does
the move from 1.10.1 cost and give? And of the rules `translate.re2` refuses, which can a faithful translation keep?

**Decision rules**, written on 17 December 2026 before the measure:

27. Betterleaks moves to 2.0.3, its `valueGroup` read as its scanner takes the value (`config/rule.go`,
    `captureSpan` in `scan/spans.go`). Its new rules that it reports are pending rules: one whose credential an
    identity already holds joins it under rule 23; one of a new credential gets an identity of its own and is taken
    under rule 7. Either goes under `except` with its harm when it masks a `not_secret` on the corpus (rule 9), a
    negative example the catalog leaves that is no placeholder, sample key or secret of another shape (rules 10, 22),
    or when the engine and Betterleaks 2.0.3 find different values (rule 8); the changed expressions are held to the
    same. Of the 8 rules 2.0.3 removes, an identity keeps its other origins; one left with none keeps a rule of another
    catalogue that the register left out because Betterleaks's covered it, decided again by rules 23 and 24, or else
    is retired. Rule 26 holds for 2.0's unique tokens. Against the catalog of 1.10.1 the move then adds no `not_secret`
    on the corpus, no negative but those of rule 10, passes the Stack Analyzer probes and the scoped settings as before,
    and takes less than 10 % more time on the corpus (interleaved); otherwise the owner chooses, with the cost.
28. `translate.re2` writes a construct it refused only where the written expression finds what the
    catalogue's engine finds: a group name regexp2 (Titus) lets stand twice, renamed in its repeats when they stand in
    different alternatives of one alternation outside any repetition (at most one takes part in a match) and the
    secret is not taken by that name; a class with a negated class inside a negated one or beside another
    (`[^\S\n]`), written as its members, which RE2's ASCII classes keep finite. A rule so written is then decided as
    any rule of its catalogue (rules 8, 9, 17, 22 and 24). A lookaround and a count past 1000 stay refused, listed in
    the intake report by construct.

**Result of rule 27**, taken (aggregates only; a cloud container shared with other jobs, no provider contacted, no
project code run). `main`, at `dc012bc9` when measured, is 11 commits ahead of v2.0.3. 2.0.3 bare in
`measure_rules.py`, on the 80 projects and the seeded values: of 506 rules, 459 written, `pkcs12-file` refused (a rule
on paths) and 46 parts it never reports; the same 6 rules as with 1.10.1 find a `not_secret` (rule 9), under `except`,
and the same 23 other values than the engine (rule 8): 21 only a token Betterleaks's suffix loses and rule 26 keeps (a
seeded value before `,` or `&`, `kotlinconf`'s key before `<`), and `generic-api-key` and `generic-password`, under
`except`; no group unlabelled. Of the 40 new rules it reports, 30
make 26 identities (rule 7); of the 10 whose credential an identity holds, 7 enter by rule 23, each masking a positive
example the rest leaves (`cloudflare-api-key.1`, `discord-webhook-url`, `dropbox-short-lived-api-token.2`,
`jina-ai-api-key`, `mapbox-secret-token`, `tavily-api-key`, `zhipu-api-key`), and `cypress-record-key`,
`firecrawl-api-key` and `infura-api-key` go under `except`. Two changed expressions go under `except` too: without their
filters, which the engine does not run, `curl-auth-header` (now also a header without quotes) masks the scheme
`AWS4-HMAC-SHA256` and `ibm-cloud-user-api-key` (whose value now also ends at `)`) a macro argument after `,`, both
Betterleaks's own negative examples. Gitleaks's `curl-auth-header` keeps the quoted headers (8 of Betterleaks's
examples, headers without quotes, are lost; none on the corpus) and Titus's `kingfisher.ibm.1` the IBM Cloud key: no
longer covered (rule 17), it finds Titus's values on the corpus, the seeded values and its examples (rule 8), nothing
on the corpus or in the negatives, in under 0.05 s a file. It reads the key under fewer names than 1.10.1's rule did,
which this gate did not measure: rule 29's result. Of the 8 rules removed, 3 leave identities with other
origins; `adobe-client-id` and `lob-pub-api-key` give way to Gitleaks's rules (1 and 2 positive examples the rest
leaves) and `posthog-project-api-key` to Titus's `kingfisher.posthog.1` (2 corpus `provider_token`, rule 24); DevCycle's
client and mobile SDK keys are retired. 2.0.3 lists the keys of PostHog projects and Lob's publishable keys among the
public ones its generic rule leaves (`rules/generic/filter.go`): those two identities mask values upstream calls public.

Rule 17 again: 186 Titus rules covered instead of 181. `kingfisher.posthog.1` and `kingfisher.ibm.1` are taken; of the 7
newly covered, `kingfisher.discord.1` and `np.facebook.3` go under `except`, `np.github.6` already is (rule 9), and 4 stay
for the owner, since leaving them out loses tokens: without `np.adobe.1`, `np.jina.1` or `np.tavily.1` a token followed
by `!`, `#`, `$`, `%`, `(`, `*`, `:`, `?`, `@`, `[`, `\`, `^`, `{`, `|` or a no-break space is lost (Titus ends it at `\b`;
the oracle, `tests/test_secrets_adversarial.py`, shows it for Tavily, a probe for the other two), without `np.mapbox.2`
the probe `mapbox/MAPBOX_ACCESS_TOKEN` and 33 of the oracle's contexts (an `sk.` token whose signature does not end in
`A`, `Q`, `g` or `w`, which 2.0.3's `mapbox-secret-token` requires). Corrected on 18 December 2026 after the review:
rule 27 measured no positive form, and rule 29 decides these six rules (its result). Rule 26 holds: 141 of the
catalog's variants end a generated token at `<>&,)]}` (125 with 1.10.1).

On the corpus (79,773 files) the 588 findings stay and one changes: `atuin`'s PostHog project key, 44 characters after
`phc_`, is masked by `kingfisher.posthog.1` but its last (Titus reads 43: a gap, `tests/test_secrets_catalog.py`); no
`not_secret` is added. Of the same 2,705 negatives (2.0.3's 1,070 tests that expect no finding, 1.10.1's 721 `fps`,
Kingfisher's 360, Titus's 554), 530 are masked instead of 506: 27 more, and 3 fewer, DevCycle's and PostHog's public
keys. Of the 27, 19 are placeholders, sample keys and secrets of another shape (rule 10: 10 Mapbox fixtures, 4
Anthropic OAuth samples, 3 runs of `0` or `x`, a Mailchimp sample key, a Gitalk configuration's GitHub OAuth client
secret) and 8 are `np.html.1`'s, which this result first called placeholders and templates: 4 template expressions are
`not_secret` (rule 28's result, corrected, leaves the rule out). Positives: 2.0.3's 1,263 tests with a secret have it masked whole in 1,085 instead of 1,019,
Titus's examples 1,001 instead of 990 of 1,240, Kingfisher's (186 of 261) and 1.10.1's `tps` (195 of 279) unchanged; one
is lost, 2.0.3's example of a Dropbox app key, a client ID it reads apart and never reports. The probes pass 387 of 387
as before, the scoped settings 9,920 checks (8,175 on 1.10.1's examples). Time on the corpus
(`measure_rules.py --times`, interleaved): 98.7 and 98.8 s before, 103.3 and 104.2 s after, 5.1 % more.

On the private extra corpus (aggregates only, kept outside the repository) Daodan finds the same `provider_token` (40
of 48 in text), `chosen_secret` (6 of 26) and `placeholder` (71 of 102) groups, and `kingfisher.ibm.1` masks 2 more
`not_secret`, runs of a notebook's base64 image output after `bx` and `key` (16 instead of 14; precision 0.880 instead
of 0.893), the class of the 8 runs the catalog already masks there (`brave-search.api-key`, `wpengine.api-key`). Rule
27 counts the corpus, and leaving the rule out fails the probe `ibmcloud/IBMCLOUD_API_KEY`: the cost goes to the owner.

**Result of rule 28**, taken: `translate.re2` writes 3 Titus rules it refused, `kingfisher.gcp.1` and `np.html.1` (a group
name twice, in two alternatives of one alternation) and `np.phpmailer.1` (`[^\S\n]`, written `[\t\x{c}\r ]`). With them
alone, Titus 1.3.1 and the engine find the same 23 values on the 80 projects, the seeded values and their examples
(rule 8). `np.phpmailer.1` is taken: it masks 2 positive examples the rest leaves and no negative. `np.html.1` goes to
the owner, under `except` meanwhile (rules 9 and 14, which rule 28 names, and rule 22; corrected on 18 December 2026
after the review: this result first took it, calling its negatives placeholders and templates of rule 10). Of the 8 of
Titus's negative examples it masks, 4 are template expressions (`${config.password}`, `<%= dbPassword %>`,
`<?= $password ?>`, `{% block password %}{% endblock %}`), code a model reads, labelled `not_secret` as the corpus
labels its 29 template references; the other 4 are 3 placeholders and a chosen password (`changeme`). On the corpus it
finds one template, `bank-of-anthos`'s `{{ default_password }}`, labelled `not_secret` (it was labelled `placeholder`)
and left by the placeholders. Leaving it out loses 5 of its 6 positive examples, a password written in the `value` of
an HTML password field: a chosen password in code, which the owner's pact of 15 December leaves outside the mask.
`kingfisher.gcp.1` goes to the owner, under `except` meanwhile (rule 22): it masks whole Titus's own negative example, a
service account's JSON without a key and with example values (labelled `not_secret`), and leaving it out loses two of
its examples. Still refused, in the intake report by
construct: a lookaround in 4 Titus rules (`np.aws.6`, `np.generic.5`, `np.generic.6`, `titus.http-json.1`) and a nested
count past 1000 in Kingfisher's `connection-string.password.jdbc-query` (`{0,16}` around `{0,63}` and `{0,200}`).

**Decision rule**, written on 18 December 2026 after the review of rules 27 and 28 and before its own measure. The
review found forms that the catalog of 1.10.1 masked whole and the catalog of rules 27 and 28 leaves (an IBM Cloud key
after `APP_IBM_API_KEY=` or `export TF_VAR_ibmcloud_api_key=`, Facebook app credentials written on one line): rule 27's
gate read no positive form but the catalogues' examples.

29. For every identity whose variants rules 27 and 28 change, 150 values are sampled from each of its
    variants in the catalog of 1.10.1 (`hypothesis.from_regex`, derandomized, as rule 23 samples) and masked by the
    catalog after the move, and 150 from each of its variants after the move by the catalog of 1.10.1: what the move
    loses and what it gains. A Titus rule that rule 17 leaves out after the move and did not before is taken again
    when, without it, the catalog leaves whole or in part the secret of one of its sampled values or of one of the
    adversarial oracle's contexts (`tests/test_secrets_adversarial.py`), and it masks no `not_secret` on the corpus
    and no negative but rule 10's. Every other identity that loses sampled values keeps the decision of rule 27 or 28;
    its loss is written with its cause (the register's reason, `docs/upstream-gaps.md`, the known holes, a strict
    `xfail` on a lost form) and goes to the owner with the cost of the rule that would keep it.

**Result of rule 29**, measured on 18 December 2026 (aggregates only, synthetic values generated at run time, never
written) with [`containment.py`](containment.py): `python -I benchmarks/secret-detection/containment.py <catalog of
79866434> --keepers --catalogue …` for the move, `--drop titus:<rule>` for one Titus rule left out; `--keepers` names,
for each lost value, the rules of the pinned catalogues that alone mask it whole. The catalog of rules 27 and 28 changes
231 identities. Of the values sampled from the variants of 1.10.1 that it removes, 28,797 are found by their variant
alone: it masks 27,168 whole, 7 in part and 1,622 not at all, 150 of them `np.facebook.3`'s.

Titus's rules that rule 17 leaves out after the move: `np.facebook.3` is taken again, since without it the catalog
leaves all 150 of its values (app credentials after `fb` or on one line, which Betterleaks 2.0.3's `facebook-secret`
reads only in a scope `facebook` owns: `tests/test_secrets_catalog.py`), and it masks no negative and nothing on the 80
projects or the extra corpus. So are `np.adobe.1` (147 of 150 values lost without it), `np.mapbox.2` (150, and 33 of the
oracle's contexts) and `np.tavily.1` (no sampled value, but two keys side by side at 15 of the oracle's delimiters),
none of which masks a negative or anything on either corpus: they no longer wait for the owner. `kingfisher.discord.1` stays out: the catalog masks all 150 of its values whole, and the
oracle's Discord webhooks keep the same two known gaps (the webhook's ID) with it or without it. `np.jina.1` loses
nothing by this measure (its values end at `\b`, and the oracle has no Jina key), so rule 29 gives no reason to take it,
and it stays as rule 27's result left it, for the owner and kept: without it a key followed by `|`, `:`, `(`, `[`, `{`,
`#`, `!`, `?`, `@`, `*`, `%`, `$`, `^`, a no-break space, `.` or `/` is lost (a probe; `tests/test_secrets_catalog.py`
holds six), a token of a known shape that the owner's pact of 15 December masks wherever it is; it masks no negative
and nothing on either corpus.

Every other identity that loses sampled values keeps rule 27's decision. Its loss, with the rule that would keep it (how
many of the lost values it alone masks whole, and the rule that leaves it out) and that rule's cost, measured alone on
the 2,705 negatives, the 80 projects and the extra corpus:

| Identity | Values lost, of those found | Cause | The rule that keeps them | Its cost |
|---|---|---|---|---|
| `ibm-cloud.user-api-key` | 85 of 85 | Betterleaks's rule is under `except` (rule 27); Titus's `kingfisher.ibm.1` reads the key only where `ibm`, `ibmcloud` or `bx` starts a word and `key`, `token`, `secret`, `access` or `private` follows: after `export TF_VAR_ibmcloud_api_key=`, `APP_IBM_API_KEY=`, `MY_IBM_CLOUD_KEY=`, `IBM_CLOUD_PASSWORD=` or `ibmcloud_iam:` it is lost (strict `xfail`s); it gains 149 of its own 150 values, among them `ibmcloud login --apikey`, and masks 2 `not_secret` of the extra corpus (rule 27's result) | Betterleaks's `ibm-cloud-user-api-key` (85, rule 27) | its own negative example, a macro argument (rule 22); nothing on either corpus |
| `posthog.project-api-key` | 146 of 150 (7 in part) | Betterleaks 2.0 removed its rule (a public key upstream); Titus's `kingfisher.posthog.1` reads `phc_` and exactly 43 characters in lower case: a key of 41 or 42 is not masked, one of 44 keeps its last (strict `xfail`s) | none | — |
| `pinecone.api-key` | 129 of 150 | 2.0's grammar reads `PINECONE_API_KEY` but no name that goes on after it (`PINECONE_API_KEY_DEV=`, strict `xfail`) | only generic rules (`generic-api-key`, Betterleaks's 96 and Gitleaks's 112; `np.generic.2`, 1) | identifiers and a public key on the corpus (rules 8 and 9) |
| `cohere.api-token` | 30 of 150 | the same for `CO_API_KEY` (`CO_API_KEY_PROD=`, strict `xfail`) | Gitleaks's `cohere-api-token` (30, rule 23) | none measured |
| `endorlabs.api-key`, `endorlabs.api-secret` | 73 and 71 of 150 | 2.0.3 reads `key` or `secret` after `endor` (`ENDOR_TOKEN=`, strict `xfail`) | none | — |
| `mailchimp.api-key` | 25 of 150 | `MailchimpSDK`, one character and `initialize` before an assignment (23), which 2.0.3 reads as a call (`MailchimpSDK.initialize(token:` is gained), and a value followed by an escaped quote (2) | Gitleaks's `mailchimp-api-key` (23, rule 23), Titus's `np.mailchimp.1` (9, rule 17) | none measured |
| `lob.pub-api-key` | 14 of 150 | a value followed by an escaped quote (`\'`), which 1.10.1's suffix read and Gitleaks's rule does not; a public key upstream (`rules/generic/filter.go`) | Titus's `kingfisher.lob.2` (14, rule 17) | none measured |
| `adobe.client-id` | 6 of 150 | the same, in Gitleaks's `adobe-client-id` | none | — |
| `dropbox.api-token` | 150 of 150 | 2.0.3 names the field (`secret`, `token`); 1.10.1's values are 15 characters, an app key, which 2.0.3 reads as an identifier it never reports | Gitleaks's `dropbox-api-token` (140, rule 23) | none measured |
| `plaid.client-id` | 150 of 150 | 2.0.3 names the field (`client_id`) | Gitleaks's `plaid-client-id` (141, rule 23) | none measured |
| `mapbox.api-token` | 150 of 150 | 2.0.3 reads a public token by its shape (`pk.eyJ1Ijoi…`), which 1.10.1's expression does not generate | Gitleaks's `mapbox-api-token` (146, rule 23); Titus's `np.mapbox.1` (150), outside Titus's default rules | none measured |
| `tailscale.api-key` | 150 of 150 | 2.0.3 and Secretlint read the key's shape (`tskey-api-…-…`), which 1.10.1's expression does not generate | Titus's `kingfisher.tailscale.1` (149, rule 17) | one negative the catalog already masks |
| `devcycle.client-sdk-key`, `devcycle.mobile-sdk-key` | 150 and 150 of 150 | retired: 2.0.3 removed the rules and lists the keys among the public ones | none | — |

The catalog after rule 29 changes 229 identities against 1.10.1's (three variants scoped to a path are not sampled):
of the values sampled from those removed, 28,647 found, 27,168 masked whole, 7 in part, 1,472 not at all (the 1,479 of
the table); of those sampled from the variants added, 32,969 found, of which 1.10.1's catalog masks 18,118 whole, 5 in
part and 14,846 not at all (178 identities gain). It masks 522 of the 2,705 negatives (506 with 1.10.1: the 19 of rule
10 added, DevCycle's and PostHog's 3 public keys gone); on the corpus the same 588 findings, no `not_secret`; 2.0.3's
tests with a secret have it masked whole in 1,085, and it masks 996 of Titus's examples (990 with 1.10.1; 5 of
`np.html.1`'s went with it, rule 28), Kingfisher's 186 and 1.10.1's `tps` 195 as before; the oracle passes 553 cases with its 69 known gaps; the
probes pass 387 of 387 and the scoped settings 9,920 checks. The owner chooses, with the costs above, whether to take
back Betterleaks's `ibm-cloud-user-api-key` and the other rules of the table, or to retire `posthog.project-api-key` as
a public key.

### Microsoft security-utilities, 18 December 2026

**Question.** The owner's decision of 18 December 2026 (INTAKE-13 of the review): Microsoft's
[security-utilities](https://github.com/microsoft/security-utilities) (MIT) as a sixth catalogue, of which only the
patterns it marks `Identifiable` or `FixedSignature` are taken. Do they mask what the catalog leaves, and at what cost?

**The source.** Its rules are data, `GeneratedRegexPatterns/PreciselyClassifiedSecurityKeys.json`, which its own command
writes from its high-confidence models (`src/Microsoft.Security.Utilities.Cli/ExportDetectionsCommand.cs`), in RE2's
syntax (its tests run them in RE2 too, `RE2RegexEngine.cs`): `Id`, `Name`, `Label`, `DetectionMetadata`, `Pattern`
(the secret in the group `refine`, the one its scanner takes, `RegexPattern.GetDetections`), `Signatures` (literals of
which one must occur, in its case, before the pattern runs), `CreatedVersion`, `LastUpdatedVersion`. Its git tags stop at
v1.4.22: a release is a branch (`release/v1.21.0`) and a NuGet package (`Microsoft.Security.Utilities.Core` 1.21.0, 15
October 2025, the latest), whose `.nuspec` names the same commit, `a164cb75`; `main` holds the same file. Of its 79
patterns, 74 hold the flag `FixedSignature`, alone (3) or within `Identifiable` (71; `Identifiable = FixedSignature |
EmbeddedChecksum | HighEntropy | HighConfidence` in `src/Microsoft.Security.Utilities.Core/DetectionMetadata.cs`); five
do not (Azure DevOps's legacy PAT, the legacy Cosmos DB, messaging and storage credentials, Databricks's PAT). The 74
have 68 distinct expressions: upstream tells Azure Search's query and admin keys, IoT Hub's three keys and API
Management's four apart only by the checksum seed `GetMatchIdAndName` tries. The Id `SEC101/199` names two patterns
(Event Grid's identifiable key and its legacy common annotated one). It ships no example: its tests generate keys in C#
(each class's `GenerateTruePositiveExamples`, and for NuGet alone `GenerateFalsePositiveExamples`: a key of mixed case,
which `GetMatchIdAndName` drops).

**Decision rule**, written on 18 December 2026 before the measure:

30. security-utilities 1.21.0 enters as a catalogue read as data: `PreciselyClassifiedSecurityKeys.json`
    at commit `a164cb75`, by its sha256, each pattern under its `Id` and `Name`. Only the patterns whose
    `DetectionMetadata` holds `FixedSignature` are read; the others are listed in the intake report with their flags.
    The secret is the group `refine`, the keywords its `Signatures` in lower case; no filter of `GetMatchIdAndName` runs
    (the checksum, NuGet's case, the provider list of `SEC101/200`), as rule 22's choice runs none. A pattern joins the
    identity of its credential when the catalog has one, patterns of one expression share one, and the others get
    identities of their own. Each pattern is measured against the catalog without the source: it enters when it masks,
    whole, a secret that catalog leaves or masks in part, of the values sampled from its expression (rule 29's
    `containment.py`), of the source's own true-positive forms rebuilt at run time as its generators write them (a key
    with its Marvin32 checksum; alone, after `=` and before `;`), of the 80 projects, of the extra corpus or of the
    catalogues' positive examples; and when it masks no `not_secret` on the 80 projects or the extra corpus (rule 9)
    and no negative example that catalog leaves but rule 10's. A value upstream's own filter drops (NuGet's mixed case,
    its negative example, and a sampled value of mixed case) counts as no gain; masked, it is rule 10's sample key of a
    wrong form. `SecretScanningSampleToken`, «a non-functional secret scanning sample token» by its `Label`, is no
    credential: it has nothing to gain (rule 10) and goes under `except`. A pattern that does not enter goes under
    `except` with what it adds or its harm. The legacy common annotated patterns that name a provider prefer their
    identity over `SEC101/200`'s on the same interval (`prefer_over`), since upstream names a key `SEC101/200` only when
    its provider is none of theirs (`LegacyCaskProviderSignatures`); any other additional label is recorded. With the
    patterns that enter, the Stack Analyzer probes and the scoped settings pass as before and the time on the corpus
    grows by less than 10 % (interleaved); otherwise the source does not enter and the measure is written here. Rule 8
    is not measured: the source is a .NET library, with no executable here, and its expressions are written in RE2's
    syntax.

**Result of rule 30**, measured on 18 December 2026 against the catalog of `f61d20af`, the catalog without the source
(aggregates only; every key sampled or generated at run time, never written). The reader takes 74 of the 79 patterns;
the intake report lists the other five with their flags (`SEC101/102` `HighEntropy, EmbeddedChecksum`, `SEC101/104`
`ObsoleteFormat, HighEntropy`, `SEC101/105` `ObsoleteFormat, HighEntropy, MediumConfidence`, `SEC101/106`
`HighEntropy`, `SEC101/110` `HighEntropy, HighConfidence`).

- Sampled values (`containment.py`, 150 from each of the 67 expressions but `SEC101/565`'s): the catalog without the
  source masks 283 of the 10,050 whole, none in part and 9,767 not at all. It leaves every value of the expressions of
  19 credentials it has no identity for and of the Storage, Search, App Configuration and Azure OpenAI keys it has
  one for; 140 of the 150 of the Entra ID client secret (`SEC101/156`: Betterleaks's `azure-ad-client-secret` reads the
  secret only between the delimiters it lists, upstream's pattern wherever the characters around it cannot be part
  of it); 32 of Azure DevOps's (`SEC101/201`), all of the long form of 88 characters, which no rule of the catalog
  reads; and 145 of NuGet's (`SEC101/031`), all of mixed case, which upstream's filter drops and which count as no gain.
  It masks all 150 of npm's (`SEC101/050`).
- The source's own forms (10,228, rebuilt as its generators write them, each key with its Marvin32 checksum, alone,
  after `=` and before `;`): the catalog without the source masks 388 whole (npm's 50, the client secret's 2, the 186
  of Azure DevOps's short form, NuGet's 150 in lower case) and 9,840 not at all (NuGet's 50 in upper case and every
  form of the other 69 patterns). With the source all 10,228 are masked whole, each under one label, its identity.
  NuGet's negative example, a key of mixed case, in 50 forms: 1 masked without the source, all 50 with it, rule 10's
  sample key of a wrong form.
- The catalogues' positive examples (2,764: 1,263 of Betterleaks's tests with a secret, 1,240 of Titus's, 261 of
  Kingfisher's): the source's patterns read 38, and the catalog without it masks all of them whole but one of Titus's
  `np.redis.1` examples, an Azure Cache for Redis key it does not mask at all and `SEC101/154` masks whole.
- The 80 projects (all 79,773 files of their checkouts): the same 588 findings with the source and without it, none
  added or removed; on the review's private extra corpus (25 projects) the same 368 findings. By origin, the source's
  patterns read two values on the 80 projects, both `SEC101/050`'s and both masked whole without the source, and none
  in the 50,652 files of the extra corpus's checkouts.
- The negatives (1,984: Kingfisher's 360, Titus's 554, Betterleaks's 1,070): 351 masked, 350 without the source. The
  one more is Kingfisher's `kingfisher.azure-openai.api-key` #9, a common annotated key with AI Services' provider
  data, which Kingfisher's rule leaves as no OpenAI key: masked as `azure.ai-services-key`, a sample key of a true
  shape (rule 10). Nine negatives the catalog already masks get the source's origins too and no masked character
  more (Betterleaks's `nuget.go` #8 and #10 to #12 and `azure.go` #1, Titus's `np.generic.1` #1, Kingfisher's
  `kingfisher.azure-openai.api-key` #10 to #12).
- Labels: on its own forms each pattern gives one label. The long form (88 characters) of a provider's common
  annotated key has `azure.common-annotated-security-key` too: the provider's patterns leave its last four characters
  out of `refine` and `SEC101/200`'s takes them, so the two intervals differ and `prefer_over` keeps both labels
  (the strict `xfail` `test_the_long_form_of_a_providers_key_has_its_providers_label_alone`); all 88 characters are
  masked. The catalog without the source already labels a key after `SharedAccessKey=` as Notification Hubs' (281 of
  the short forms tried there) and some after `AccountKey=` as Storage's (32): those labels stay beside the source's.
- The adversarial oracle (`tests/test_secrets_adversarial.py`): the Entra ID client secret in a URL query, one of its
  known gaps, is masked exactly, and two client secrets side by side are both masked across `(`, `:` and `>` (the
  second of its values has `2Q~`, which `SEC101/156` does not read, so the other delimiters stay known gaps); 553
  cases pass with 68 known gaps, 69 without the source.
- The Stack Analyzer probes pass 387 of 387 (69 masked as opaque) and the scoped settings 9,920 checks, with the
  source and without it; the per-ID CSV is the same. The time on the corpus (`measure_rules.py --times`, interleaved):
  78.9 and 78.5 s without the source (908 rules), 79.7 and 79.2 s with it (974), 158.9 s against 157.4 s, 1.0 % more,
  with other measures running on the machine's four CPUs; the verification's own interleaved measure gave 78.1 and
  78.1 s without it and 78.9 and 81.0 s with it, 159.9 s against 156.2 s, 2.4 % more.

So 72 of the 74 patterns enter, in 66 variants (one for each distinct expression) under 26 identities: they join
`nuget.api-key`, `azure.storage-account-key`, `azure.ad-client-secret`, `azure.search-query-key`,
`azure.app-configuration-connection-string`, `azure-devops.personal-access-token` and `azure.openai-api-key`, and
give 19 new ones (the register's `security-utilities` block and `identities`). `SEC101/050` goes under `except`: it
adds nothing, since Kingfisher's `veles.secrets/npmjsaccesstoken` reads `npm_` and 36 characters at any edge.
`SEC101/565` goes under `except` as rule 10's sample. The 49 patterns of a common annotated key that name a provider
prefer their identity over `azure.common-annotated-security-key`. The tests rebuild the keys at run time
(`tests/test_secrets_security_utilities.py`, upstream's Marvin32 checked on its own vectors).

**Identities.** Rule 30's «the identity of its credential» is read as the identity whose variants mask the same
characters. Betterleaks's `azure-app-configuration-connection-string` takes the `Secret=` of its connection string, the
key `SEC101/197` reads, so that key joins it and is one finding. Betterleaks's `azure-servicebus-connection-string`
masks a Service Bus connection string whole, while `SEC101/171` reads the key wherever it stands, alone in a setting
too: the key is `azure.servicebus-key`, spelled as that identity is, and in a connection string it keeps the labels the
catalog already gave it there (`azure.connection-string`, `azure.notification-hub-access-key`). The credentials one
expression reads alike share an identity named for all of them: API Management's direct management, subscription,
gateway and repository keys, which only the checksum's seed tells apart, are `azure.api-management-key`, since
`azure.api-management-subscription-key` is another form of one of them, the 32 hexadecimal characters Titus's
`np.azure.5` reads after the subscription header; IoT's three keys are `azure.iot-key`. Search's query and admin keys
join `azure.search-query-key` all the same: Titus's `kingfisher.azuresearch.key.1` already gives that label to any 52
characters after `azure` and a key word, an admin key too, and an identity of their own would label the same interval
twice (the name is a row of [the register of upstream gaps](../../docs/upstream-gaps.md)). The tests hold the Service
Bus, App Configuration and API Management cases.

### The exclusions measured again, 17 December 2026

**Question.** The review found three rules left to the owner by rule 22 (INTAKE-06), four rule-17 exclusions that do
not hold on Titus's own examples (SEC-ADV-06) and a rule 17 that reads only those examples while rule 24 says it reads
the corpus (CORP-02). Which of these rules does Daodan take?

**Decision rules**, written on 17 December 2026 before their measures. For SEC-ADV-06's four rules, rule 32 came after
a diagnosis on Titus's examples, with and without the placeholders: for those four it is no blind test.

31. The owner's choice of 17 December 2026 (the review's proposal, «fix all»): rule 10 holds for the
    three rules rule 22 left to the owner, Kingfisher's `connection-string.password.double-quoted`, Titus's
    `np.generic.3` and Gitleaks's `flyio-access-token`, so a placeholder or a sample secret they mask among the negative
    examples is no harm. Each is taken when, alone with the catalog's placeholders and against the shipped catalog:
    it masks no `not_secret` on the 80 corpus projects (rule 9), and what it adds there and on the 25 projects of the
    review's extra corpus is labelled; every negative example it adds (`false_positives.py`) is listed here and judged
    a placeholder, a sample secret or a secret of another shape (rule 10); the code and references that keep
    `single-quoted` out, written as each language writes them with double quotes (a C# or PHP concatenation, an
    interpolation, a format verb, a PowerShell variable), are judged as rule 9 judges the corpus, a mask of code being a
    `not_secret`; the scoped settings (`--check-settings`) and the Stack Analyzer probes pass as before. A rule that
    fails a condition stays out with that evidence.
32. Rules 17 and 24 read what the engine masks. `measure_rules.py --report` compares intervals, not
    values: a secret a Titus rule finds in one of its examples, or on the corpus, is masked by Daodan's configuration
    without Titus's rules when the union of that configuration's findings in the same file covers its interval; a
    value the catalog's placeholders take (rule 22) is masked by neither, as `Engine.findings` drops it. The report
    decides rule 24: a rule rule 17 leaves out is taken when, on the corpus, it masks a value labelled
    `provider_token` that the configuration leaves or leaves in part, unless it also masks one of Titus's negative
    examples that the configuration leaves (rule 23); rule 9 comes first, and a value it alone masks that has no label
    waits for one. The register follows this measure for the rules rule 17 left out (the four of SEC-ADV-06 among
    them): one the report now takes enters when the negative examples it adds (`false_positives.py`) are listed and
    judged as in rule 31. A rule the register takes and the report would leave out by rule 17 is listed here and
    stays: rule 17 weighs a rule against what the examples and the corpus hold, not against what it masks beyond them.

**Result of rule 31** (aggregates only: the 79,773 tracked text files of the 80 projects and the 50,652 of the 25 extra
ones, each rule alone with the placeholders against the shipped catalog; no provider contacted, no project code run).
Gitleaks's `flyio-access-token` is taken under `flyio.access-token`: it finds nothing on either corpus, adds no negative
of `false_positives.py` and masks none of the code forms; of its own negatives (Gitleaks's `fps`, read from its module
with tree-sitter, which `false_positives.py` does not read) it masks `fo1_` and 43 `x`, a placeholder. Titus's
`np.generic.3` stays out. What it adds is no harm: on the 80 projects 3 `chosen_secret` (the test passwords of gotify
and harlequin, one of them in two files) and 1 `placeholder` (`password = 'password'` in a sample script of teslamate's
documentation, labelled here: the label `not_secret` its value has elsewhere is a psql variable the rule does not
find); on the extra corpus 1 placeholder (`password="password"` of a Spring Security sample's `tomcat-users.xml`,
judged here); of the negatives `titus:np.generic.4#1`, the sample password `open_sesame`. But it takes any 5 to 30
characters between quotes after a quoted user name, and there it masks code forms the catalog leaves, written in its
own shape (`user = "admin"`, then `password = "…"`, or the same in single quotes): an interpolation (`#{pw}`), two
format verbs (`{password}`, `%(password)s`), a command substitution (`$(cat /run/secrets/db)`), an ERB tag, a call
(`getpass()`) and the text of a form (`Password`, `At least 8 characters`). Recorded as taken at first, it went back
under `except` the same day, when the stage's review measured these forms. Kingfisher's
`connection-string.password.double-quoted` stays out: it finds nothing on either corpus, and of the negatives it adds
two of its own, the placeholders `[REDACTED]` and `YOUR_PASSWORD_HERE` (no harm), but it masks five of the code forms,
a C# and a PHP concatenation (`" + password + "`, `" . $pw . "`), a Python and a Ruby interpolation (`{pw}`,
`#{pw}`) and a PowerShell variable (`$Password`), the harm that keeps `single-quoted` out. The masked negatives stay
291, the scoped settings pass 8,175 checks and the probes 387 of 387, as before; the catalog keeps its 693 identities,
with 874 variants instead of 873.

**Result of rule 32** (`measure_rules.py --source titus` and `--report` again on the 80 projects, `seeded` and the
examples; the results stay out of the repository until the integration runs `run.sh`). Rule 17 leaves out 187 rules
(180 before), 259 are taken (266), 19 are out by rule 9 and 2 by rule 8; no group is unlabelled. Rule 24 takes none:
of the 187, 15 find 39 values on the corpus, in 9 projects; the configuration without Titus's rules masks 37 of them
wholly and the other 2 are placeholders. The Google keys of `np.google.5` and `np.youtube.1` (kotlinconf's closed by
`<`, subtitleedit's) are masked by Betterleaks's `gcp-api-key` since rule 26. SEC-ADV-06's four stay out: the one
example secret of each that the configuration leaves holds the alphabet, which the placeholders take, so the rule
would not mask it either (`np.gitlab.4`, `kingfisher.mergify.1` and `kingfisher.readme.1`: 2 secrets, 1 placeholder,
the other masked; `kingfisher.planetscale.1`: 1 secret, a placeholder). Read as values without the placeholders, as
rule 17 was, the configuration masked 1 of 2, 1 of 2, 1 of 2 and 0 of 1: the review's finding. The register and the
report differ on 11 rules: 10 the register takes stay (rule 32), `np.google.5`, `kingfisher.microsoftteamswebhook.1`
and `np.sourcegraph.1`, whose example secrets the configuration masks, and 7 whose only example secrets the
configuration leaves are placeholders (`kingfisher.contentful.1`, `.discord.1`, `.discord.2`, `.kickbox.1`, `.lark.1`,
`.optimizely.1`, `np.twitter.4`); `kingfisher.launchdarkly.2`, taken by the report, stays out by the owner's decision of
16 December 2026. `np.generic.3` is out in both: by rule 9 in the report (its `not_secret`, harlequin's
`${PGPASSWORD}`, is a reference the placeholders keep, as rule 24 foresaw) and by rule 31 in the register.

### Provider formats of the review, 17 December 2026

**Question.** The review found documented formats that the catalog reads only near the provider's name or in some
file forms (SEC-ADV-05: Plaid, Airtable, Algolia and Mailchimp), Dynatrace tokens other than `dt0c01` that no rule
reads (COV-12), ADO.NET and ODBC passwords masked only up to their first `$`, `%`, `*` or `{` (COV-06), a Box rule
that takes any name ending in `box` (COV-09), and 14 `not_secret` values masked by 7 rules on the 25 projects of its
extra corpus (CORP-05). Which of these does Daodan fix, and at what cost?

**Decision rules**, written on 17 December 2026 before their measures. The candidates of rule 33 come from a sweep
made first (each rule the register leaves out, alone against the oracle), so for them rule 33 is no blind test.

33. Rule 17 reads the oracle's documented formats too. A Titus rule left out by rule 17 is taken when,
    alone with the catalog's placeholders, it masks wholly a format of the adversarial oracle
    (`tests/secret_formats.py`, each format with its provider's page) in a context where the shipped catalog leaves
    it or leaves it in part, and: it masks no `not_secret` on the 80 projects or on the 25 of the review's extra
    corpus, and what it adds there is labelled; every negative example it adds (`false_positives.py`) is listed and
    judged (rule 10); the oracle's cases of other formats gain no over-mask, extra or wrong label; the scoped settings
    and the probes pass as before. Dynatrace's token (a prefix such as `dt0s01`, a public part of 24 characters and a
    secret of 64, [Dynatrace's token format](https://docs.dynatrace.com/docs/manage/identity-access-management/access-tokens-and-oauth-clients/access-tokens#token-format))
    enters the oracle first, so that Titus's `np.dynatrace.1` is weighed by the same rule.
34. Box: Betterleaks's `box-api-access-token` goes under `except` and Daodan's `box-api-access-token`
    takes its place under `box.api-access-token`. It is Betterleaks's expression with the boundary that Betterleaks
    2.0.3 writes before `dropbox` (`(?:\b|_)`) written before `box`, and nothing else changed. It is taken when,
    against the shipped catalog, on both corpora it masks nothing the upstream rule leaves and loses no labelled
    `provider_token`, the Box probe and the scoped settings pass, and it masks no negative example the upstream rule
    leaves. The deviation stays a row of `docs/upstream-gaps.md`.
35. Connection strings: Titus's `kingfisher.dotnet.connstring.1` goes under `except` and Daodan's
    `connection-string-password` takes its place under `dotnet.connection-string`. It reads a password where the
    [connection string syntax](https://learn.microsoft.com/en-us/dotnet/framework/data/adonet/connection-string-syntax)
    puts one: a `Password` or `Pwd` keyword in a pair of its own, after `Data Source` or `Server`, the pairs ended by
    `;`. It takes the value whole, past `$`, `%`, `*` and `{`, to the `;`, quote or space that ends it. A value that
    starts with one of those four characters (a reference: `$env:…`, `%…%`, `{…}`) is left, as Titus's rule leaves it.
    It is taken when, against the shipped catalog: on both corpora it loses no labelled `provider_token` or
    `chosen_secret` and what it adds is labelled and holds no `not_secret`; it masks no negative example the shipped
    catalog leaves; the code forms of rule 31 stay unmasked; the scoped settings and the probes pass as before.
36. Rule 9 reads the 25 extra projects too, for the 7 rules that mask a `not_secret` there (CORP-05).
    A rule whose `not_secret` is code (an identifier, a variable, an interpolation) is narrowed by rules 34 and 35,
    or goes under `except` when its identity keeps without it every labelled `provider_token` of both corpora, every
    oracle case and every probe; otherwise it stays, and its harm is a row of `docs/upstream-gaps.md`. A `not_secret`
    inside opaque data (a run of an image's base64, a package's integrity digest) or a public value written in a
    secret's own shape (a reCAPTCHA site key) hides no text that a reader of Daodan uses (rule 4): the rule stays, with
    that reason written here.

**Result of rule 33** (aggregates only: every tracked text file of the 80 projects and of the 25 extra ones scanned
with the catalog before and after, rule by rule; the oracle; `false_positives.py`; no provider contacted, no project
code run). Five Titus rules are taken, each under its provider's identity: `kingfisher.plaid.4`,
`kingfisher.airtable.1`, `kingfisher.algolia.1`, `np.mailchimp.1` and `np.dynatrace.1`. In the oracle Plaid's access
token is masked exactly in 48 of its 48 cases (26 before), Airtable's personal access token in 48 of 48 (35),
Algolia's admin key in 34 of 34 (26), Mailchimp's key in 34 of 48 (28: `np.mailchimp.1` reads it within 20 characters
of `mailchimp` or `mc`, so far from the name it stays in `KNOWN`) and Dynatrace's OAuth client secret, new in the
oracle, in 48 of 48 (1). On both corpora none of the five masks anything the catalog leaves, so they add no
`not_secret` and nothing to label, and they mask none of the negative examples. The oracle's other formats keep their
results: 563 cases pass and 64 are known gaps (553 and 69 before, without the Dynatrace format). Titus's `np.azure.7`
fails: it has no boundary of its own and masks part of the oracle's Azure client secret when characters of its
alphabet follow it, so it stays under `except` and the URL-query case of `azure-ad-client-secret` stays in `KNOWN`.
Dynatrace's token format gives every token a public part of 24 characters, and `np.dynatrace.1` reads only that length.
Its [page on OAuth clients](https://docs.dynatrace.com/docs/manage/identity-access-management/access-tokens-and-oauth-clients/oauth-clients)
shows a client ID with a public part of 8 (`dt0s17.ABCDE123`, an example) and no client secret. If a client secret
carries a public part of another length, no rule reads it: no Dynatrace token is in the 105 projects to settle it.

**Result of rule 34**: not taken. Its measures hold: against Betterleaks's rule, the bounded one masks nothing that
rule leaves on either corpus, drops one `not_secret` of the extra corpus (a 32-letter Vue identifier after `Inbox,`),
loses no labelled value (neither finds a Box token on either corpus), passes the Box probe and the settings, masks the
same six negatives of Betterleaks's `box.go`, and in the probes' opaque experiment takes the Box label from 6 names
that only end in `box` (62 values protected instead of 68). But rule 11 comes first: a rule of Daodan's own enters only
for a documented shape seen in at least 2 projects, and no Box token is in any of the 105 (the review counted no hit
of the Box rule in the 13,401 files holding `box` of the 80). An override cannot add a boundary
(`patterns._validate` lets one set only `take`, `path`, `behind` and `prefer_over`). Betterleaks's rule stays, by rule
36, and the bounded expression is the proposal of its row in
[the upstream register](../../docs/upstream-gaps.md#register-of-forks-and-gaps). Rule 34 was refused on a condition
its own text did not name: rule 11 binds every rule of Daodan's own before the decision rule that takes it, whether
that rule names it or not, and rules 34, 35 and 37 do not. Rules 35 and 37 meet it: Microsoft documents the syntax
they read, and a password in that syntax stands in 4 of the 80 projects.

**Result of rule 35**: taken. Daodan's `connection-string-password` replaces Titus's `kingfisher.dotnet.connstring.1`
under `dotnet.connection-string`. The other upstream readers stay out: Kingfisher's
`connection-string.password.unquoted` also reads to the `;`, but without its filter it masks references (rule 9), and
the quoted forms mask code (rules 9 and 31). On the 80 projects the rule masks the password of the same 9 places, in
atuin, ardalis-cleanarchitecture, uptime-kuma and voting-app, now alone instead of the whole string, and in one (a
design-time default connection string) whole for the first time: Titus's rule stopped at its `$` and left 11 of its
15 characters readable. The counts stay those of the catalog before: `provider_token` 36 of 40 found, `chosen_secret`
43, `placeholder` 75, `not_secret` 0, and 588 findings. Two placeholder groups have a new key, labelled in
`labels.json`: a sample password in a comment, and a form's `<your password>`, masked up to its space as Titus's
rule masked it. On the extra corpus it drops the 2 `not_secret` of Python keyword arguments (`server=…, password=…`) and masks a
labelled `chosen_secret` on its password alone (a new key, labelled in the review's private copy): precision 117 of
129 groups instead of 117 of 131, the other labels unchanged. Of the negative examples it masks 2, both masked before
by Titus's rule (`titus:kingfisher.dotnet.connstring.2#2`, `titus:np.generic.9#1`), and leaves
`kingfisher:kingfisher.connection-string.password.unquoted#3`, a `ProxyServer=` pair Titus's rule took for `Server=`:
290 masked instead of 291. `$env:…`, `%…%`, Python's keyword arguments, `NewPassword=` and a C# concatenation stay
unmasked (`tests/test_secrets_own_rules.py`). The settings pass 8,175 checks and the probes 387 of 387. The catalog
keeps 693 identities, with 879 variants instead of 874 (the five of rule 33).

*Corrected on 18 December 2026.* This result first said that the code forms of rule 31 stay unmasked, and its measures
missed two defects of the reader, which the stage's review found on synthetic connection strings. The reader masked
Ruby's `#{pw}`, one of rule 31's code forms, and other template openings that Titus's rule left (`<%=…%>`,
`[[${…}]]`). It also left whole a password that Titus's rule masked, when more than 10 pairs, or a pair longer than
100 characters, stood between the server and the password. Neither form is in the 105 projects, so the counts above
stand. Rule 37 corrects the reader.

*Corrected again on 18 December 2026, after the fix-all review.* «The counts stay» holds for the values found, not
for the values masked whole, and rule 35's condition («loses no labelled … `chosen_secret`») holds only in that
sense; rule 37 keeps rule 35's masks, so the same holds of it. On the 80 projects one `chosen_secret` group is no
longer masked whole: `voting-app`'s `worker/Program.cs` (lines 19 and 49), whose password is also the connection
string's `Username=`. Titus's rule masked the whole string; rule 35 masks the password alone, so the same 8-character
word stays readable at the user name. A chosen password in code is outside the owner's pact of 15 December 2026; the
strict count of [after the fix-all](#after-the-fix-all-18-december-2026) holds it, and so does the connection
string's row of the Known secret holes.

**Result of rule 36.** Of the 14 `not_secret` of the extra corpus, the 2 of Titus's `kingfisher.dotnet.connstring.1`
go with rule 35. Two rules stay because their identity would lose its probe without them, and their harm is a row of
the upstream register: Kingfisher's `connection-string.password.odbc-braced` masks a C# interpolation
(`Pwd={password}`, 1) but is the only reader of a braced ODBC password (`PWD={…}`), and Betterleaks's
`box-api-access-token` (1, rule 34). The other 10 hide no text a reader of Daodan uses and their rules stay: Titus's
`kingfisher.azurestorage.2` masks an npm `sha512-` integrity value (1), Titus's `kingfisher.recaptcha.1` a public
reCAPTCHA site key (1), and Betterleaks's `brave-search-api-key` (6) and Titus's `np.wpengine.1` (2) runs inside the
base64 of images and sounds in notebook outputs. 12 `not_secret` stay masked there, none on the 80 projects.
Rule 36 waits for the owner's confirmation. CORP-05 left the choice to the owner: apply rule 9, which puts each of the
7 rules under `except`, or amend it for a corpus extension. Rule 36 is such an amendment, written by the stage, so its
two exceptions to rule 9 (a rule its identity needs for a probe, and a `not_secret` that hides no text a reader uses)
and the 12 masks they keep stand only once the owner confirms them. If the owner holds rule 9 as written, the 6 rules
that still mask a `not_secret` go under `except`, and what they alone read becomes a gap.

*Measured again after the fix-all, 18 December 2026*: the merged tree masks 14 `not_secret` of the extra corpus, these
12 and 2 runs of a notebook's base64 image output that Titus's `kingfisher.ibm.1` masks, taken by rule 27 at a cost it
left to the owner. If the owner holds rule 9 as written, that rule goes under `except` too, a seventh, and the probe
`ibmcloud/IBMCLOUD_API_KEY` fails (rule 27's result). The precision there is 118 of 132 groups
([after the fix-all](#after-the-fix-all-18-december-2026)).

**Decision rule**, written on 18 December 2026 after the stage's review and before its measure. The review found two
defects of rule 35's reader on synthetic connection strings, which rule 35's measures did not hold. It read each pair
up to 100 characters and at most 10 pairs between the server and the password, so a password Titus's rule had masked
was left whole after 11 pairs, an option of 120 characters, a long file path or an Oracle descriptor written with
spaces. It also masked a value that opens a template and that Titus's rule left, because a `$`, `%`, `*` or `{` stands
among its first four characters: `#{pw}` (Ruby, one of rule 31's code forms), `<%=pw%>` (ERB), `[[${pw}]]`
(Thymeleaf). The expression below was tried on those synthetic forms before this rule was written, so for them rule 37
is no blind test. The corpora, the negatives, the settings and the probes are measured after it.

37. Rule 35's reader, again. `connection-string-password` keeps rule 35's syntax (a `Password` or `Pwd`
    pair after a `;`, behind `Data Source` or `Server`) and takes the value whole. It changes two things. Between the
    server's value and that `;` it reads what Titus's rule reads: up to 200 characters outside quotes and line breaks,
    with any number of pairs. A value that starts with a letter or a digit is taken whole, as rule 35 takes it. A value
    that starts with another character is taken only when its first four characters hold none of `$`, `%`, `*` and `{`,
    the start Titus's rule requires of every value: there a reference or a template opens (`${…}`, `$(…)`, `%…%`,
    `{…}`, `#{…}`, `<%=…%>`, `<?=$…?>`, `[[${…}]]`, `@{…}`). It is taken when three conditions hold. First, on synthetic
    connection strings (`tests/test_secrets_own_rules.py`), every password Titus's rule masked, in whole or in part, in
    pairs ended by `;`, is masked whole. Second, no code or reference that Titus's rule left is masked, the code forms
    of rule 31 among them. Third, against the catalog of rule 35: on both corpora it loses no labelled `provider_token`
    or `chosen_secret`, and what it adds is labelled and holds no `not_secret`; it masks no negative example the
    shipped catalog leaves; the scoped settings and the probes pass as before. Some forms Titus's rule read outside the
    syntax, which rule 35 left: pairs separated by a comma or a space, and a keyword that only ends in `Server` or
    `Password`. They stay left, and are written in the register and among the known holes.

**Result of rule 37**: taken. On synthetic connection strings (`tests/test_secrets_own_rules.py`, run at rule 35's
commit and at this one) the reader masks whole, and alone, every password of the new cases that rule 35 left and
Titus's rule masked with the string around it: after 11 pairs, after Npgsql's 11 options, after an `Application Name`
of 120 characters, after an `AttachDbFilename` path and after an Oracle descriptor written with spaces. It leaves the
12 template openings of the new cases, which rule 35 masked and Titus's rule left: Ruby's and Elixir's `#{…}`,
Octopus's `#{…}` and `#{…}#`, ERB's `<%=…%>`, PHP's `<?=$…?>`, Thymeleaf's `[[${…}]]` and `[(${…})]`, and Razor's
`@{…}`. Rule 35's cases pass unchanged: a password that starts with a letter or a digit is masked whole past `$`, `%`,
`*` and `{`. On both corpora its masks are rule 35's, interval by interval, in each of the 130,425 tracked text files
of the 105 projects, scanned with the three catalogs in turn. No connection string there has more than 100
characters between the server's value and the password (23 places in 8 projects), and none has a template where
its password stands. So the counts stay rule 35's: on the 80 projects `provider_token` 36 of 40, `chosen_secret` 43,
`placeholder` 75, `not_secret` 0 and 588 findings; on the extra corpus a precision of 117 of 129 groups. The negative
examples give rule 35's 290 masks, entry by entry. The settings pass 8,175 checks. The probes pass 387 of 388: the one
that fails is the known miss of Instagram's current token ([below](#instagrams-token-after-the-basic-display-api-18-december-2026)).
On those files the catalog before rule 35 took 137.0 s, rule 35's 139.8 s and rule 37's 139.3 s, in a rotating order
on the same run. What the reader leaves is a strict `xfail` each, with its cause
(`test_what_the_connection_string_reader_leaves`). Titus's rule left these too: more than 200 characters between the
server and the password, a pair on a line of its own between them, a password before the server, Npgsql's `Host=` and
a quoted value (the syntax's form for a password that holds `;`). It also left a value that starts with punctuation
and holds `$`, `%`, `*` or `{` among its first four characters, which rule 35 masked. A value that holds a space is
masked up to it, as Titus's rule masked it. Titus's rule masked the string around a password in pairs separated by a
space or a comma, which rules 35 and 37 leave (Python's keyword arguments are written so). Both also leave, by their
syntax and without an `xfail`, a keyword that only ends in `Server` or `Password`, which Titus's rule read:
`ProxyServer=` (one of Kingfisher's negative examples) and `NewPassword=` (a case of what stays unmasked). The
register's Titus row and the known secret holes list all of them.

### Cheaper decoding and masking, 17 December 2026

**Question.** The owner keeps the base64 decoding (decision 1 of the review). Can the engine find the same secrets at
the same places in less time, and can the mask hold less than its 9 to 10 times a large text's size?

**Decision rule**, written on 17 December 2026 before the measure:

38. A change that only makes `engine.py` or `secret_mask.py` cheaper is taken when all three hold:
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
times its size under rule 38, and before the measure:

39. The offsets of the findings are converted (`engine._characters`, `secret_mask._units`) with no copy of
    a text whose characters are all ASCII, where an offset in bytes, in characters and in UTF-16 units is the same.
    Taken when rule 38 (a) holds with it, and the peak of Python's allocations during `secret_mask.masked` (tracemalloc,
    each in a fresh process) is lower on an 8 MB log of `perf.py` with one synthetic GitHub token in its middle, and no
    higher on the same log with an `é` on its first line.

**Decision rule**, written on 17 December 2026 after a probe showed that the second log of rule 39 peaks at 13 times
its size in CPython's `str.lower`, which reserves three UCS-4 characters for each character of a text outside ASCII,
and before the measure:

40. The keyword prefilter (`Engine._candidates`) lowers the text piece by piece, each piece longer by a
    keyword less one character, and lowers it whole only when it holds `Σ` (U+03A3), the one character whose lower case
    in CPython depends on the characters around it. Taken when rule 38 (a) holds with it, and the peak of Python's
    allocations during `secret_mask.masked` (as rule 39 measures it) is lower on the second log of rule 39 and no
    higher on the first log of rule 39 and on the four texts of rule 38 (c).

**Result of rules 38, 39 and 40**, all taken, measured on 17 December 2026 in a cloud container that other jobs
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
- Rule 39: on the 8 MB log with a token, 24 MB without the ASCII path and 16 with it (56 before); with an `é`, 104 and
  104. Rule 40: on the log with an `é`, 104 MB before it and 28 after (120 before all three); the others no higher
  (16 and 16, 55 and 50, 20 and 20, 7.7 and 6.0, 10 and 6.0).

A text that holds `Σ` is still lowered whole, 14 times its size; the 1,468,451 runs that can begin text and have a
length base64 can have are still decoded one by one.

Before rule 38 was written, the engine was profiled on a synthetic text, and the decoding's time, candidate decoders,
candidate run expressions and the rules' runs were measured on the corpus files, to choose what to build. Those
measures are no part of the result: (a), (b) and (c) came after the rule's commit, and rules 39 and 40 were each
committed before their own measures.

### Tokens closed by `:`, `(`, `[`, `{`, `#` or `@`, 17 December 2026

**Question.** Rule 26 left a unique token followed by `|`, `:`, `(`, `[`, `{`, `#` and the like unmasked (rule 25
failed on `|`, in minified bundles). Which of the others can close a token too?

**Decision rule**, written on 17 December 2026 before the measure:

41. The suffix of the generator's unique tokens (rule 26) is widened by `:`, `(`, `[`, `{`, `#` and `@`,
    which follow a token in a URL's user and path, a call, an index, a literal or a comment. Each character is taken
    when the findings it adds on the 80 corpus projects (a finding is added by the character after its secret) hold no
    `not_secret`, and the negative examples it adds to those masked (rule 22) are placeholders, sample keys or secrets
    of another shape (rule 10); with the characters taken, the Stack Analyzer probes and the scoped settings pass as
    before, and the time on the corpus does not change measurably. A character left out stays a known gap in
    `tests/test_secrets_adversarial.py` and in `docs/upstream-gaps.md`.

**Result of rule 41**: `:`, `[`, `{`, `#` and `@` taken, `(` not. With the six characters, the 588 findings of the 80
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

*Measured again after the fix-all, 18 December 2026*: with Betterleaks 2.0.3, 143 variants end with the widened suffix
(141 of Betterleaks's, 2 of Gitleaks's). `:[{#@` still adds that one placeholder on the 79,773 files and removes
nothing, and the same 350 negatives are masked with it and without it
([after the fix-all](#after-the-fix-all-18-december-2026)).

### A value without a digit at a named setting, 17 December 2026

**Question.** `configured_literal` (`daodan/secrets/checks.py`) keeps the value of a named setting only when it holds
a digit and a letter. A random value without a digit stays in clear: about 3 % of 20-character base64url keys and
0.36 % of 32-character base62 ones (the review's ENG-10). Gitleaks's and Betterleaks's `generic-api-key` drop it too
(`^[a-zA-Z_.-]+$`), but they read any name, while at a named setting a secret is expected. Can such a value be kept
without masking words?

**Decision rule**, written on 17 December 2026 before the measure:

42. `configured_literal` keeps a value with a letter and no digit when its Shannon entropy is above 3.5
    bits per character, the floor of Gitleaks's and Betterleaks's `generic-api-key`; every other exclusion stays, and
    a short chosen value (`changethis`) stays as written, since the shapes read 20 characters at least. It is taken
    when, against the check without the change: the 80 corpus projects show no further `not_secret` (rule 9) and
    every further finding is listed with its label; the negatives masked change only by placeholders, sample keys or
    secrets of another shape (rule 22); `false_positives.py --check-settings` and the Stack Analyzer probes pass as
    before. Otherwise the digit test stays, and a value without a digit stays a known gap with its test.

**Result of rule 42**: the conditions it writes hold, it is not taken on one it does not write, and taking it is the
owner's decision. With the floor, a random value without a digit is masked at the 132 generic named settings of
`.env` (32 letters: 132 instead of 1; 20 characters of base64url's letters, `-` and `_`: 130 instead of 0, the other
two at or under the floor). The 589 findings of the 80 projects and the 366 of the extra corpus do not change, nor
do the 291 negatives masked; the scoped settings pass 8,175 checks and the probes 387 of 387. Those negatives are the
catalogues', as `false_positives.py` lists them: rule 22, which rule 42 cites, also writes the negatives of Daodan's
own rules in their tests, and rule 42 did not name them. With it 8 tests fail: `tests/test_secrets_adversarial.py`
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

43. An angle-bracket placeholder stays masked where a rule reads it: the placeholders are Betterleaks's
    filter alone (the owner's choice «Solo i segnaposto»), which writes no such form in 1.10.1 or 2.0.3, and a masked
    placeholder is no harm (rule 10); the cost is its name, hidden from the model. The rule holds when no finding
    whose secret holds a `<…>` is labelled `not_secret`; otherwise the form goes to the owner with those findings.
44. A fixed-length token rule keeps its upstream expression: the characters it masks are a whole token,
    and an end boundary would leave a token followed by a letter or a digit wholly in clear. The tail of a longer run
    stays a known gap, with its row and proposal in `docs/upstream-gaps.md`, unless a finding of such a rule is
    followed by a letter or a digit: each is listed, and a `provider_token` among them goes to the owner.
45. Secretlint's URI rule and Betterleaks's `jwt` keep their upstream extent (Daodan's port of the URI
    rule is at parity with Secretlint): what they mask beyond the secret is the text around it, never a secret left
    readable. It stays a known gap with its row in `docs/upstream-gaps.md`; the findings of those rules whose masked
    text ends in a quote, a backslash, `,`, `]` or `}` are counted as its cost.
46. A public value of a known shape stays masked: the owner's pact of 15 December 2026 masks «a token of
    a known shape wherever it is», and a sample key found is no harm (rules 10 and 22). A rule that reads a public
    value without a shape of its own goes under `except`, as Titus's `kingfisher.launchdarkly.2` did (the owner's
    decision of 16 December 2026). The findings of the catalogue's identities for public values (publishable and
    public keys, client and access IDs, the AWS key ID, Sentry's DSN) are counted; one labelled `not_secret` sends its
    rule under `except` (rule 9).

**Results**, measured on the 589 findings of the 80 projects and the 366 of the extra corpus; all four rules hold and
nothing changes.

- Rule 43: 2 findings hold a `<…>`, both `placeholder` (a .NET connection string's password); on the extra corpus 1,
  a GCP service account's whole JSON (`provider_token`), where the brackets are incidental. Angle-bracket
  placeholders stay masked.
- Rule 44: 2 findings of a fixed-length rule are followed by a letter or a digit, both `atuin`'s GitHub placeholders:
  one leaves one digit in clear, a longer finding covers the other. On the extra corpus, Azurite's public emulator key
  (`not_secret` there) leaves 9 characters in clear. No `provider_token`: the tail stays a known gap.
- Rule 45: the masked text of 26 of the 190 findings of `database.connection-string` (6 of 21 on the extra corpus)
  ends in a quote, `,`, `]` or `}`; none of the 9 (22) of `jwt.token` ends in a backslash. The extent stays
  Secretlint's and Betterleaks's, with their rows in `docs/upstream-gaps.md`.
- Rule 46: the identities for public values find the AWS key ID 8 times (`placeholder`; 18 on the extra corpus, 8 of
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

47. A named setting is read in its YAML forms too: in a `.yaml` or `.yml` file, the map entry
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
48. Rule 24's second sentence, for three rules under `except` for a reference to a variable: Titus's
    `kingfisher.jdbc.2` and `kingfisher.jdbc.3`, with `take: password` (their `token` is the whole URL, which Titus
    keeps from references by a filter Daodan does not run), and Betterleaks's `generic-credential-uri`, whose secret
    is the password. Each is taken alone under rule 23, in the identity of its kind (`jdbc.credentials`,
    `uri.credentials`), when it masks on either corpus or on the catalogues' positive examples a value the catalog
    leaves, no `not_secret` on either corpus and no negative example the catalog leaves. It goes to the owner when
    what it masks there is a placeholder or a sample secret; otherwise it stays under `except`, its reason updated
    with what it adds and its harm.
49. A name, a path scope or a shape that no catalogue reads (COV-07, COV-13, TC2-05, TC2-14) enters
    Daodan's own rules only under rule 11 read across both corpora: its publisher documents it as a secret, and a
    literal value (not a reference to a variable, not kept by the placeholders) of any length is seen at that name or
    in that shape in at least 2 of the 105 projects: in an environment file or a form of rule 47 for a name, in a
    module of a `settings` package for Django's `SECRET_KEY`, in any text file for a shape. A name joins the
    `dotenv` pattern of its kind (a password, a key, a token) with that pattern's expression, under rule 47's
    conditions. Otherwise it stays a known gap with its count, a row of the Known secret holes table and a strict
    xfail.

A short database password (COV-05: 6 to 17 characters in the corpus) needs no rule: it is a chosen value, which
«still goes as the project wrote it» (the owner's rule of 10 December 2026); the minimum of 20 characters stays.

**Results**, measured on 18 December 2026 against the catalog of the stage's base (873 rules), on the 589 findings
of the 80 projects and the 366 of the extra corpus.

- Rule 47 is taken. The 56 variants (two for each of the 28 `dotenv` patterns, 929 rules) leave the findings of both
  corpora as they were, byte for byte, and the 291 negatives masked; `--check-settings`, now under `compose.yaml`
  too, makes no hit in 9,810 checks (8,175 under the five paths before); the probes pass 387 of 387, their CSV the
  same. The 12 reviewed names are masked in the 7 YAML forms (84 of 84). Time on the corpus (`measure_rules.py
  --times`, runs interleaved with the base's): 64.7 s and 66.0 s before, 66.3 s and 65.2 s after, a ratio of 1.006.
  Outside the forms, each a strict xfail (`test_a_named_setting_outside_its_read_forms_is_a_known_gap`): a
  Dockerfile's `ENV`, JSON (`app.json`), TOML, YAML's flow collections (`{KEY: value}`, `[KEY=value]`), block
  scalars, explicit keys (`? KEY`), anchors and tags, Kubernetes's `value:` before `name:` or after a comment or
  blank line, GitLab's `description:` before `value:`, Compose's `- KEY="value"` and `- KEY='value'`, and YAML
  under another file name (`docker-compose.yml.example`, `values.yaml.tpl`); `- "KEY"=value` is no YAML (PyYAML
  refuses it). Added by the fix-all review of 18 December 2026, each a strict xfail too: a scalar on the line after
  its key or its `value:` (Compose, Kubernetes, GitLab), and a plain scalar that goes on over several lines, which
  is masked on its first line only (`test_a_named_setting_s_plain_scalar_over_two_lines_is_a_known_gap`). Of the
  249 literals PyYAML's composer reads at a named setting's name in the YAML files of the 105 projects (229 in a
  map entry or at a `value:`, 20 in Compose's list items), none is on the line after its key or its `value:` and
  none goes over several lines. Read with PyYAML's composer, `json`, `tomllib` and the `ENV` lines, the 105
  projects hold 2 literals at a named setting's name in the forms rule 47 does not read: 12 characters in a
  Kubernetes `EnvVar` with a comment line before `value:` (extra corpus) and 5 in a Dockerfile's `ENV`, both under
  their pattern's 20. JSON holds only 168 translations of a label at `SECRET_KEY` and `APP_SECRET` (one project's
  locale files), TOML none.
- Rule 48 is taken for `kingfisher.jdbc.3`, goes to the owner for `kingfisher.jdbc.2` and fails for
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
  3 of the 105 projects (Rust, TypeScript and Ruby sources, an `.env` example). Rule 49 does not reach it, since a
  catalogue's rule reads it. A JDBC password in a query stays a gap too: Kingfisher's rule is refused by RE2 and
  `jdbc.2` waits for the owner (`test_database_urls_left_to_the_owner_or_under_except_are_a_known_gap`). A SQL
  Server password in braces (`password={…}`, the driver's escape) carries two labels: `jdbc.3` takes the braces with
  it, up to a `;`, nested around Kingfisher's `connection-string.password.odbc-braced`, which takes the whole value
  inside; nothing stays readable, and `prefer_over` drops only an identical interval
  (`test_a_braced_sql_server_jdbc_password_is_masked_whole_under_two_labels`).
- Rule 49 is taken for three names and one shape. `MARIADB_ROOT_PASSWORD` and `MARIADB_PASSWORD` (the MariaDB
  Knowledge Base, «MariaDB Docker Environment Variables») hold a literal in 4 projects each, `MYSQL_PASSWORD` (the
  MySQL image on Docker Hub) in 6: they join `dotenv-password-env`. Their values hold 4 to 14 characters, under the
  pattern's 20, so they add no finding today. SQLAlchemy's `dialect+driver://user:password@host` (its «Database
  URLs») holds one in 2 projects: `sqlalchemy-url-password` (in `database.connection-string`, the password alone;
  Python's `{password}` and `%(password)s` stay as written) adds 5 findings on the 80 projects, one 8-character test
  password in sqlmodel's `.github/workflows/test.yml`, labelled `chosen_secret`, and 2 on the extra corpus, the word
  `password` in a CI file, a chosen test value. With the three rules (931 rules) the negatives, `--check-settings` and
  the probes give what rule 47 gave; the time is 65.5 s and 66.6 s before, 66.6 s and 66.2 s after, a ratio of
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
  projects (one of 25 characters), but rule 49, written before the measure, counts at a name, so it stays out.
- COV-05: at the database images' passwords Daodan reads (`POSTGRES_PASSWORD`, `MYSQL_ROOT_PASSWORD` and the three of
  rule 49) the 105 projects hold 220 literals of 4 to 17 characters, none of 20 or more (5 to 17 on the 80 projects,
  not 6 as written above, which came from the review's count of environment files and Compose): 219 in the forms
  Daodan reads and one, of 12, in a Kubernetes `EnvVar` with a comment line before `value:`; PyYAML counts 222, since
  a merge key (`<<: *anchor`) repeats 2 of them in one project. One project of the extra corpus holds 25 at
  `SA_PASSWORD`, which no rule reads. The minimum stays (`test_a_short_chosen_database_password_goes_as_written`).
- A reference `$(NAME)` (Make, Kubernetes's dependent variables, Azure Pipelines' macros) written as a password is
  masked by `sqlalchemy-url-password` and `jdbc.3`, as by Titus's URI rules at the base (`np.postgres.1`,
  `np.redis.1`, `kingfisher.rabbitmq.1`), and at a name of `dotenv-signing-secret-env` (Django's alphabet) in `.env`
  at the base and now in YAML: Betterleaks's filter, the only placeholders the engine runs (the owner's choice), has
  no such form, and a masked placeholder is no harm (rule 10), as rule 43 found for `<…>`. No finding on the 105
  projects holds `$(`, which 2,186 of their files contain
  (`test_a_make_or_kubernetes_reference_is_masked_where_a_rule_takes_its_characters`).
- TC2-14: a Kubernetes Secret's `.dockerconfigjson` was already masked at the stage's base;
  `test_a_kubernetes_registry_secret_in_base64_is_masked_where_it_encodes_the_credential` keeps it so.

### After the fix-all, 18 December 2026

The fix-all merged four chains of stages, each measured alone against the same base: C (Betterleaks 2.0.3 and two
translations, rules 27 to 29; Microsoft security-utilities, rule 30), D (the exclusions measured again, rules 31 and
32; the review's provider formats, rules 33 to 37), B (cheaper decoding and masking, rules 38 to 40; tokens closed by
`:[{#@`, rule 41; rules 42 to 46; named settings beyond environment files, rules 47 to 49) and A (what a run and the
review let through, the catalogue agents and the masked-whole count, the Stack Analyzer probes). This measures the
merged tree once against its base, side by side: `3b0f0ff5` against `79866434`, in a cloud container (Linux 6.18, 4
CPUs, Python 3.12.3), no provider contacted, no project code run. `run.sh` ran on the 80 projects with each tree
(98,177 tracked files, 79,773 read as text) and ended without an error; [`results/`](results/) holds the merged tree's
run, `seeded.json` unchanged. Every group has its label, so `labels.json` does not change, and no `not_secret` is
masked. The base's `report.py` counts detection only: its masked-whole count is the merged tree's `report.py` run with
the base's engine. The times were taken on an otherwise idle machine, the two trees interleaved. The extra corpus is
the review's 25 projects (55,137 files, 1,102 MB), kept private with their labels; its second opinions are the
review's own gitleaks and TruffleHog findings (469 and 173), since both scanners find nothing in its linked checkouts
here.

| Measure | Base `79866434` | After the fix-all `3b0f0ff5` |
| --- | --- | --- |
| Catalog: identities, variants (Daodan's own alone) | 693, 873 (37) | 737, 1,038 (95) |
| Findings on the 80 projects: `daodan`, `canary`, gitleaks, TruffleHog | 588, 138, 1,089, 434 | 594, 138, 1,089, 432 |
| `provider_token`: groups, found by `daodan`, masked whole, not in text | 40, 36, 36, 3 | 40, 36, 36, 3 |
| `chosen_secret`: the same | 115, 43, 26, 1 | 116, 44, 25, 1 |
| `placeholder`: the same | 137, 75, 39, 7 | 137, 75, 39, 7 |
| `not_secret`: the same | 159, 0, 0, 2 | 159, 0, 0, 2 |
| Found and not masked whole (all `chosen_secret`) | 17 | 19 |
| Seeded values found on a bare line by `daodan` | 64 of 71 | 64 of 71 |
| Negatives masked: Kingfisher's, Titus's, Betterleaks's | 54 of 360, 66 of 554, 171 of 721 (1.10.1): 291 | 54 of 360, 67 of 554, 229 of 1,070 (2.0.3): 350 |
| Scoped settings (`--check-settings`) | 8,175 checks under 5 paths, no hit | 11,904 checks under 6 paths, no hit |
| Stack Analyzer probes passed; values masked in the opaque experiment | 387 of 387; 68 of 1,330 | 414 of 541; 69 of 1,330 |
| Adversarial oracle (each tree's `tests/test_secrets_adversarial.py`): passed, known gaps | 553, 69 | 566, 63 |
| The oracle's 4,520 cases of 99 formats (`secret_formats.verdict`): exact, missed, in part, another identity, over | 3,716, 623, 0, 95, 86 | 3,835, 479, 47, 73, 86 |
| Engine on the 79,773 files (`measure_rules.py --times`), two runs; compiling the catalog | 75.0 and 75.0 s; 0.33 s | 70.2 and 72.1 s; 0.46 and 0.48 s (`run.sh`'s own run, in `results/engine-times.json`: 70.9 s; 0.46 s) |
| Extra corpus, groups `daodan` finds of those in text: `provider_token`, `chosen_secret`, `placeholder`, `not_secret` | 40 of 48, 6 of 26, 71 of 102, 14 of 138 | 40 of 48, 7 of 27, 71 of 102, 14 of 137 |
| Extra corpus: precision, findings | 117 of 131 groups, 366 | 118 of 132 groups, 367 |
| Extra corpus: scan, two passes; peak RSS, median and highest | 65.4 and 60.4 s; 113.3 to 113.5 and 423.7 MB | 71.5 and 70.2 s; 119.5 and 330.4 MB |
| Peak RSS of `secret_mask.masked`, each in a fresh process: 50 MB log, 10 MB bundle, 2.9 MB line of keywords, 5 MB of lines, 8 MB log with a token, the same with an `é` | 497.8, 175.1, 121.9, 134.4, 158.9, 159.4 MB | 231.3, 145.0, 132.8, 116.0, 139.0, 139.0 MB |
| Python's allocations during `masked` (tracemalloc), the same six | 350, 70, 19.2, 35, 56, 120 MB | 50, 20, 6.0, 6.0, 16, 28 MB |
| Resident size with the engine loaded | 93.7 to 93.9 MB | 104.1 to 104.4 MB |

What changed, and why:

- **Findings.** 6 more: 5 are a test password of `sqlmodel` in SQLAlchemy URLs of `.github/workflows/test.yml`
  (rule 49), one new `chosen_secret` group, and 1 is `hoppscotch`'s Stripe placeholder at line 506, closed by `:`
  (rule 41), the value of the group of line 253. The 9 connection strings of rule 35 are masked on their password
  alone, and `atuin`'s PostHog key is masked but its last character (Titus reads 43 after `phc_`, rule 27): only
  `daodan` reports it, so its group counts as masked whole, a limit of the strict measure. TruffleHog reports 2 URIs
  fewer in `mediamtx`'s `internal/core/api_conf_redact_test.go`, with the same pinned binary and command on copies of
  the same files: the difference is TruffleHog's, and no count by label moves. The base commit's own
  `results/corpus.json` holds 432 TruffleHog findings, as the merged tree's does: the 434 are the base's run here.
  The 4 `provider_token` missed are those of [after the review](#after-the-review-17-december-2026).
- **Masking.** `voting-app`'s `worker/Program.cs:19` is no longer masked whole: rule 35 masks the password alone, and
  the same 8-character word is the connection string's `Username=`, which Titus's rule masked with the rest of the
  string. `sqlmodel`'s new group is in the same case: its password is also the URL's user and database name, and rule
  49 takes the password alone. A chosen password equal to its user name stays readable there, and the strict count
  says so. `uptime-kuma`'s group in `test-mssql.js` changes its key and stays in the list. Of the 37 `provider_token`
  groups written as text 36 are masked whole, as at the base; the other is gitleaks's group of `bank-of-anthos`'s
  line 18, whose value starts at its key's name.
- **Negatives.** Of Kingfisher's and Titus's examples, `kingfisher.connection-string.password.unquoted#3` (a
  `ProxyServer=` pair) is no longer masked (rule 35), and `kingfisher.azure-openai.api-key#9` (security-utilities,
  rule 30) and `np.gitalk.1#2` (Betterleaks 2.0.3's `github-legacy-oauth-client-secret`, rule 27) are: a sample key and
  a configuration's OAuth client secret, no harm under rule 10. Betterleaks's examples are 2.0.3's tests that expect no
  finding, in place of 1.10.1's `fps`.
- **Settings, probes and the oracle.** The checks are 2.0.3's examples (9,920 under five paths, rule 27's result) under
  `compose.yaml` too (rule 47). The 387 probes of the base pass; of the 154 added (the 153 of
  [the coverage claims](#coverage-claims-and-their-proof-18-december-2026) and Instagram's `IGAA` token), 27 pass and
  127 are known misses, each with its cause in [`stack-review.json`](stack-review.json). No case of the oracle is
  worse: 97 missed cases are now exact (the Dynatrace OAuth client secret, Plaid, Airtable, Algolia, Mailchimp, a JDBC
  Postgres password where `&` is written `&amp;`, which Titus's `kingfisher.jdbc.3` reads as a `;password=` property
  (5 cases: XML, HTML, property lists; in properties, YAML and code it stays unread), Twilio and the Entra ID client
  secret), 22 masked under another identity now carry their own (these and nine other formats), and 47 missed are
  masked in part: Discord's webhook URL, whose ID stays readable (46; the known gap `discord-webhook-id` replaces
  `discord-webhook-missing`), and Algolia's admin key in a Kubernetes Secret's base64 (1). Six known gaps close:
  Airtable's and Plaid's tokens side by side and in context, Algolia's admin key at its name and the Entra ID client
  secret at its boundary. The fix-all review pinned what the known gaps still skipped: the 5 JDBC cases and 4 of
  Twilio's (rule 47's 3 and a .NET `appSettings` value) leave `KNOWN`, and a floor test keeps Discord's token masked.
- **Time.** On the 80 projects the merged engine takes 5.1 % less (142.3 s against 150.0 s). The ratios the stages
  measured, each against its own base, multiply to 11 to 13 % less: 20 % less for rules 38 to 40 (with other jobs on the
  machine), then more for Betterleaks 2.0.3 (5.1 %), security-utilities (1.0 to 2.4 %), rules 35 and 37 (1.7 %, on the
  105 projects) and rules 47 and 49 (0.6 and 0.5 %). The merged tree keeps less of the gain than that. On the extra
  corpus the scan takes 13 % more (141.7 s against 125.8 s), all of it in its one project of notebooks: 34.2 and 34.5 s
  instead of 22.8 and 23.0 (50 % more); the other 24 projects take 9 % less (73.0 s against 80.0). On that project's six
  largest notebooks (67 MB, per rule): 19.2 s instead of 12.5; the 26 identities with a security-utilities variant take
  6.3 s instead of 0.4, 4.8 of them in the 11 that hold the 50 variants whose keyword is `jqqj` (3.6 s for
  `azure.ai-services-key`, 40 of them). `JQQJ` is the signature of 50 of Microsoft's 79 patterns, which upstream looks
  for in its case (the docstring of `patterns._security_utilities`); Daodan's prefilter folds case, so a text that holds
  `jqqj` in any case runs those 50 expressions: 27 of the project's 258 texts, 117 of its 130 MB, in the base64 of their
  outputs. Rule 30 measured the time on the 80 projects only.
- **Memory.** Rules 38 to 40 halve the peak on the 50 MB log and cut Python's allocations during `masked` 3 to 7 times;
  the extra corpus's highest peak (its notebooks) falls from 424 to 330 MB. The catalog adds 10.4 MB to the loaded
  engine, which is the peak where masking needs little: the 2.9 MB line of keywords peaks at 132.8 MB, its resident size
  before `masked` runs (121.9 MB at the base, the same there), and the extra corpus's median peak rises from 113.3 and
  113.5 to 119.5 MB. Rule 38 (c) held at its stage (122.2 against 122.8 MB) and no longer holds against the base on that
  line, by the engine's size and not by masking. The base's figures are within 1 MB of rule 38's «before»; the merged
  tree's are 6 to 11 MB over its «after».
- **Extra corpus.** One `chosen_secret` group more (rule 49's test password in a CI file). 14 `not_secret` stay
  masked, not the same 14: the 2 of Titus's connection string rule go with rule 35, and Titus's `kingfisher.ibm.1`
  (rule 27) masks 2 runs of a notebook's base64 image output. With the 12 of rule 36 they are 14 masks of 7 rules.
- **Containment** (`containment.py --keepers`, 150 values from each variant, the base's catalog against the merged one).
  Of the 48,000 values sampled from the 322 variants the merged catalog drops or changes, 46,273 are found by their own
  variant: the merged catalog masks 44,653 whole and leaves 1,620 (7 of them in part), in 16 identities: the 1,479 of
  rule 29's table, less 9 of Mailchimp's that Titus's `np.mailchimp.1` masks (rule 33), and the 150 of Titus's
  `kingfisher.dotnet.connstring.1` (rule 35). Those 150 are values its expression generates, and none has a `;` before
  its `Password=` or `Pwd=`: none is a string of the `;` pairs rule 35 reads, and the 9 places of the 80 projects are
  masked. Of the 64,050 values sampled from the 487 variants it adds, the base's catalog leaves 26,698 unmasked and 22
  in part, in 299 identities (by origin: Betterleaks 15,412, security-utilities 9,767, Titus 1,199, Daodan's own 192,
  Gitleaks 150). 62 variants scoped to a path are not sampled: 56 YAML forms of rule 47, 2 path rules of Betterleaks
  2.0.3 (`coveralls-repo-token-coveralls-yml`, `nx-cloud-access-token-nx-json`), and 2 variants changed, whose old
  forms are the 2 removed (`dotenv-password-env` by rule 49's names, `hashicorp-tf-password` by 2.0.3).
- **Rule 41 again.** With 2.0.3, 143 variants end with the widened suffix (141 of Betterleaks's, 2 of Gitleaks's).
  Against the same catalog without `:[{#@`, the 79,773 files give the same 1 finding added, `hoppscotch`'s
  placeholder closed by `:`, none removed, and the same 350 negatives; paired file by file, 71.44 s without the five
  characters and 71.55 s with them.

What stays open, each with where it is recorded (rule numbers as merged; holes are the
[Known secret holes](../../docs/architecture/services/secrets-and-masking.md#known-secret-holes), the register is
[`docs/upstream-gaps.md`](../../docs/upstream-gaps.md#register-of-forks-and-gaps)):

| Finding | What stays open | Where it is recorded |
| --- | --- | --- |
| LEAK-F4 | The owner's rule: a short chosen value in an environment file (under 20 characters, or at a name no named setting lists) stays readable on the review page, which differs from `codebase_map_read` by design | `docs/overview/safety-model.md` («When reading source», «Remaining risks»), `docs/architecture/services/review.md` (Guard, Report), the boundary rows of `secrets-and-masking.md` |
| LEAK-F6 | A run with no private value brings its files back as printed: what a pre-map or entry-point source states from them enters `.daodan` unchecked; its live chunks reach the progress reader before the check; a log cut at 64 MiB can hide a token cut in two | Two rows of the holes, «How Daodan checks a run's output» in `secrets-and-masking.md`, `docs/overview/safety-model.md` |
| LEAK-M4 | The review guard's start scan spends about 4.0 s of 22.9 s on binary files; a text file over 2 MB forbids a Grep of its folder unless a glob or type leaves it out | `docs/architecture/services/review.md` (Guard) |
| AG-F5 | The catalogue agents' hooks run only in a trusted folder (never in a `-p` or SDK session), a mod can approve what they refuse without managed settings, their filter is best-effort (the one on git refuses any command that holds `push`, a path to Pusher's rules too; what each `if` matches rests on the docs alone, since Claude Code's validator does not check it), and the GitHub and Modal tokens stay in the environment | `AGENTS.md` («Agenti locali per i cataloghi»), `.claude/agents/secret-catalog.md`, `.claude/agents/stack-catalog.md`, `tests/test_secrets_agents.py` |
| AG-F12 | The owner's rule: the Claude and Codex profiles are compared by reading | `CLAUDE.md` and `AGENTS.md` («Markdown documentation») |
| ENG-12 | A text holding `Σ` is still lowered whole, about 14 times its size; a text outside ASCII peaks at 3.5 to 5 times its size | Rules 38 to 40 and their result; the docstrings of `engine.py` and `secret_mask.py` |
| SEC-ADV-11 | 1,468,451 runs of base64 are still decoded one at a time, 300 of them text | Rule 38's result (b) |
| SEC-ADV-01 | A unique token followed by `\|`, `(`, `!`, `?`, `*`, `%`, `$`, `^`, a backslash or a no-break space, and a name-bound value followed by anything but a quote, a space, `;` or `)` | Rule 41, the register's `secretSuffix` row, the holes, `test_known_gaps_of_adjacent_credentials`, `daodan/secrets/README.md` (maintenance) |
| ENG-10 | A random value without a digit at a named setting (one 20-character base64url key in 30): rule 42 waits for the owner | Rule 42, the holes, `daodan/secrets/README.md` («Named configuration settings»), a strict xfail in `tests/test_secrets_own_rules.py` |
| COV-11 | The owner's rule: where a protocol rule reads an angle-bracket placeholder, the model loses its name | Rule 43, `daodan/secrets/README.md` (placeholders) |
| SEC-ADV-08 | The tail of a longer run in a fixed-length token's alphabet stays readable until upstream takes the whole run | Rule 44, the register's fixed-length row, `FIXED_LENGTH` in `tests/test_secrets_adversarial.py` |
| SEC-ADV-09 | A URI is masked to the next whitespace, with a closing quote, `,`, `]` or `}`; a JWT in an escaped JSON string takes the escape's backslash | Rule 45, the register's `database-connection-string` and `jwt` rows, `OVER_URI` and `OVER_ESCAPE` |
| SEC-ADV-10 | The owner's pact: public values of a known shape (AWS's documentation pair, Stripe's publishable keys) stay masked | Rule 46, `OVER_MASKED` |
| INTAKE-09 | Offline, a hand edit of a variant read from a pinned catalogue, its checksum written again, passes `check`; only the workflow's rebuild on a pull request into `develop` refuses it | `daodan/secrets/README.md`, the strict xfail `test_check_refuses_a_hand_edit_of_a_variant_read_from_a_pinned_catalogue` |
| INTAKE-03 | The values Betterleaks 2.0.3's rules no longer read, each the owner's choice: 1,470 of the values sampled from 1.10.1's rules at the merged tree (rule 29's 1,479, less Mailchimp's 9) | Rule 29's table, the register, the holes, strict xfails in `tests/test_secrets_catalog.py` |
| INTAKE-07 | Titus's `np.html.1` and `kingfisher.gcp.1` translated but under `except` for the owner (5 and 2 positive examples unmasked); lookarounds and Kingfisher's `jdbc-query` stay refused | Rule 28's result, `secret-rules.json`, a strict xfail in `tests/test_secrets_catalog.py` |
| TC2-01, TC2-06 | A header outside curl and `curl -u`: Titus's `np.http.2` and Betterleaks's `curl-auth-user` stay under `except` (rule 9) until a path-scoped measure | [The coverage claims](#coverage-claims-and-their-proof-18-december-2026), `stack-review.json`, the holes |
| TC2-07 | Betterleaks's `generic-credential-uri` under `except` (rules 9 and 48), Kingfisher's `jdbc-query` refused (rule 18), nine URL schemes unread | The coverage claims, `stack-review.json`, the register's `kingfisher.jdbc.1` row, the holes |
| TC2-08 | `AWS_SESSION_TOKEN`, a Terraform provider's `secret_key`, a storage SAS and other forms without a rule; four forms unprobed with their reason | The coverage claims («Still unprobed»), `stack-review.json`, the holes |
| TC2-03, TC2-09 | The settings of the missed IDs are not masked: `setting-not-named` (59 cases, 110 IDs), `secret-in-url` (5) | The coverage claims, `stack-review.json`, `stack_fixtures.py` |
| TC2-10 | Nine documented token shapes no rule reads, and Instagram's `IGAA` token (`shape-not-known`, 10 cases) | The coverage claims, `stack-review.json`, the holes |
| TC2-13 | The shipped Stack Analyzer CLI (1.27.6-daodan.18) keeps the `php` entries of Browserbase and Firecrawl, and the three the fix-all review found (Qdrant's Ruby gem, a DataDome class, `prestashop_plausible`), until the owner refreshes the archive; until then the workflow's packed-CLI comparison fails, and the fork's tests and hand-edited snapshots await its first Vitest run | The register's two Specfy rows |
| COV-04 | A Dockerfile's `ENV`, JSON, TOML and the YAML forms rule 47 does not read, among them a scalar on the line after its key or its `value:` and a plain scalar over several lines (2 literals in the 105 projects, both under 20 characters) | Rule 47's result, `daodan/secrets/README.md`, the holes, `test_a_named_setting_outside_its_read_forms_is_a_known_gap`, `test_a_named_setting_s_plain_scalar_over_two_lines_is_a_known_gap` |
| Fix-all review | Rule 47's forms are regular expressions over YAML, a text with a grammar: an exception to `AGENTS.md` open for the owner, who chooses between them and PyYAML's composer, whose ranges would go to the masker and would read the forms of COV-04 | The comment beside `FORMS` in `daodan/secrets/patterns.py`, the holes |
| COV-05 | The owner's rule: a short chosen password at a named setting goes as written (220 literals of 4 to 17 characters) | The results of rules 47 to 49 (COV-05), the holes |
| COV-07 | A JDBC password in a query (`kingfisher.jdbc.2` waits for the owner), `mssql://`, Prisma's `sqlserver://`, `SA_PASSWORD` and `MSSQL_SA_PASSWORD` (one setting: the owner's call), `ORACLE_PWD` and the other database names without two projects | Rules 48 and 49, the holes, the register |
| COV-13 | `FLASK_SECRET_KEY`, `HCAPTCHA_SECRET`, `SANITY_AUTH_TOKEN`, `X_BEARER_TOKEN` and Django's `SECRET_KEY` in a settings package wait for a second project | Rule 49's result, the holes, `test_names_and_scopes_without_two_projects_are_a_known_gap` |
| TC2-05 | `redis://:…@` with an empty user (Titus's `np.redis.1` misses its own example) and a NATS seed; a `$(NAME)` reference is masked where a rule takes its characters | Rules 48 and 49, the register's `np.redis.1` row, the holes |
| TC2-14 | A BIP-39 phrase in JSON or JavaScript, a Polkadot seed, Solana's `id.json`, `.npmrc`'s `_auth` and `_password`, containerd's registry password (0 literals in the 105 projects) | Rule 49's result, the holes, `test_wallet_registry_and_connection_forms_without_a_rule_are_a_known_gap` |
| SEC-ADV-04 | Eight documented formats no rule reads, and a Discord webhook's ID beside its masked token | `KNOWN` in `tests/test_secrets_adversarial.py`, with `test_a_known_readable_id_still_leaves_its_token_masked`, the holes |
| SEC-ADV-05 | Mailchimp's key and a Mapbox token far from their name, Twilio's auth token outside `.env` files and YAML's forms of rule 47 (at `twilio_auth_token`, in JSON, TOML, a Dockerfile or code), the AWS secret key in XML, a property list or code | Rule 33's result, the holes, `KNOWN` |
| COV-06 | What the connection-string reader leaves: a password before the server, Npgsql's `Host=`, a quoted value, pairs separated by a space or a comma and the like | Rules 35 and 37, `test_what_the_connection_string_reader_leaves`, the register's `kingfisher.dotnet.connstring.1` row, the holes |
| COV-08 | Closed at the merge for Mapbox's own shape by Betterleaks 2.0.3 (its strict xfail passed and became a test); a secret token of another shape holding `_` stays readable | The register's `np.mapbox.2` row, `test_a_mapbox_secret_token_with_an_underscore_is_masked_whole`, the holes |
| COV-09 | `box-api-access-token` has no boundary before `box`, in 2.0.3 too: names ending in `box` keep the Box label; Box's JSON `clientSecret` and `developerToken` stay unread | Rule 34, the register's Box row, `test_a_name_that_only_ends_in_box_is_not_box` |
| COV-10 | The masks are whole; the labels of another issuer stay | [Labels of another issuer](#labels-of-another-issuer-17-december-2026) |
| COV-12 | Instagram's `IGAA` token and Brevo's `xsmtpsib-` key stay unread (no upstream rule, rule 11); a Dynatrace OAuth public part of another length than 24 is unverified | [Instagram's token](#instagrams-token-after-the-basic-display-api-18-december-2026), `stack_fixtures.py`, the holes |
| CORP-04 | 8 groups of 5 formats of the extra corpus stay unmasked | The CORP-04 paragraph of [the local corpus comparison](#local-corpus-comparison-on-17-december-2026), the holes |
| CORP-05 | 14 `not_secret` masked on the extra corpus wait for the owner: the 12 that rule 36 keeps and the 2 of `kingfisher.ibm.1` (rule 27's result) | Rule 36's result and its note, rule 29's table, the register's `odbc-braced` and Box rows |
| This measure | Microsoft's signature `jqqj`, folded to lower case, runs 50 expressions over base64 notebooks: 13 % more time on the extra corpus | This section |
| This measure | A chosen password equal to its user name stays readable at the user name where rules 35 and 49 mask the password alone (2 groups on the 80 projects) | This section |
| This measure | The catalog's size: 10.4 MB more with the engine loaded, so rule 38 (c) no longer holds against the base on the line of keywords | This section |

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
| `partial` | Both passing and failing examples exist, at least one passing with its intended rule. For a group member they include the shared credential's other documented forms (`contexts`). Each failing case names its cause. |
| `missed` | Every assigned example failed, or passed only by a rule written for another credential, a diagnostic that covers nothing. Each failing case names its cause. |
| `other_rule` | The value was protected only by a rule written for another credential. This is a diagnostic, never coverage. |
| `account` | A reviewed shared credential or parent framework setting passed in every reviewed form. |
| `protocol` | Only the specified protocol example passed, in every reviewed form, such as a database URL or a Bearer value in a curl command, either reviewed in the `protocol` group or assigned directly under a shared ID. |
| `consumer` | The recognized role is a client, public integration, local tool or library. No independent issuer format was assigned. A documented form left out of the probes names its reason in `outside_probes`. |
| `pending` | Evidence is insufficient to identify a specific credential or a shared example. |

A technology belongs to one group at most. Each group points to one passing case. Its `contexts` are the
other forms the publisher documents for the same credential, such as the header in a request file or in code,
an option file or a URL query. A member's own cases add to the group's, and one missed form makes it `partial`.
Count distinct cases once, even if several clients consume them. A cloud control-plane credential says nothing
about data-plane credentials. A curl example proves only the curl form.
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
   Add a technology to a group only when its publisher documents that credential, never because of a name.
   List the credential's other documented forms under `contexts`, with the page in the fixture. A documented
   form that stays out of the probes goes under `outside_probes` with its reason: a chosen password in code,
   which is outside the owner's pact, a name the publisher's page does not give, a service that has shut down.
   The CSV shows the reason in its `outside_probes` column, and the status stays what the cases prove.
3. Review differences in the artifact. Only an observed complete miss can enter `known_misses`, mapped to
   a cause that `causes` describes. A miss with no intended ID may still carry another rule's hits: list
   them under `known_other_rules` as a diagnostic. A miss with an intended ID must have no hit.
   List every additional label under `known_other_rules`, including nested matches. A label appearing
   or disappearing requires review even when the expected ID still masks the full value. A partial mask,
   a masked placeholder or a newly passing gap requires review. When another rule misreads a gap's context and
   masks its placeholder too, list the case under `known_placeholder_masks`. Remove a resolved gap and pin the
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

### Instagram's token after the Basic Display API (18 December 2026)

The Instagram case holds `IGQVJ` and base64url at `INSTAGRAM_ACCESS_TOKEN`, the shape Titus's `np.instagram.1` reads.
It is the token of Instagram's Basic Display API, which Meta ended on 4 December 2024
([Meta's notice](https://developers.facebook.com/blog/post/2024/09/04/update-on-instagram-basic-display-api/)), so the
case stays as a legacy shape. The API that replaced it, the Instagram API with Instagram Login, documents no token
format, and the review's coverage matrix probes its tokens as `IGAA` and base64url. No pinned catalogue reads that
shape, nor do Betterleaks 2.0.3 or Gitleaks's master branch, and no project of the 105 holds one (`IGAA` stands there
only inside longer base64 runs). A second case puts it at the same setting as a known miss
(`instagram/instagram-login` in `known_misses` of [stack-review.json](stack-review.json)). Instagram is now `partial`
instead of `direct`: `direct` falls from 193 to 192, and 387 of the 388 cases pass. A rule waits for a documented
format or a token in 2 projects (rule 11); the hole is among the
[known secret holes](../../docs/architecture/services/secrets-and-masking.md#known-secret-holes).

### Labels of another issuer (17 December 2026)

The review's coverage matrix masked 46 values whole under another issuer's label. The mask is right; the label names
the rule that matched. These labels stay diagnostics:

| Value | Label | Rule and cause |
| --- | --- | --- |
| An `X-API-Key` header (Friendly Captcha, Immich, MailChannels) | `twitter.x-secret-key` | Titus's `np.twitter.2` reads `x[-_]?api` as X's name |
| A Clerk, Magic or Paystack secret key away from its own name (JavaScript, YAML) | `stripe.access-token` | The Stripe rules of Secretlint and Betterleaks. The rules that `prefer_over` Stripe read only `clerk` within 20 characters, `MAGIC_SECRET_KEY` in an environment file and `paystack_secret_key` |
| Huawei OBS's `OBS_SECRET_ACCESS_KEY` | `aws.secret-access-key` | Secretlint's AWS rule reads any `secret_access_key` name |

`prefer_over` drops a label only on the same interval under a more specific identity. None of these values is in the
80 projects or the 25 extra ones, where every Stripe and AWS label falls on Stripe's or AWS's own key shapes, so no
preference is added.

### Coverage claims and their proof (18 December 2026)

A shared case proved one form of a credential, and the review counted it for every form. The probes now add the
other forms each publisher documents and the credentials that 77 technologies issue or read themselves. The page
for each form is beside its fixture. This review changes no rule. Of its 153 new cases 27 pass, 8 of them through
the rules of other sections: Titus `kingfisher.jdbc.3` (rule 48) masks a JDBC URL's `;password=` for SQL Server and
Hive, rule 49 the images' `MYSQL_PASSWORD`, `MARIADB_PASSWORD` and `MARIADB_ROOT_PASSWORD` and SQLAlchemy's
`postgresql+psycopg2://`, and Betterleaks 2.0.3's `cal-api-key` (rule 27) Cal.com's key. Each of the 126 failing
cases, and Instagram's `IGAA` case above, is a known miss with its cause in [stack-review.json](stack-review.json).
The report counts them under `gaps`, and the CSV gives each technology its `group`, its `gap_causes` and, for a
documented form the probes leave out, the reason in `outside_probes`. The tables count the rules and cases of every
section above: 414 of the 541 cases pass.

| Status | 17 December | 18 December |
| --- | ---: | ---: |
| `direct` | 193 | 189 |
| `setting` | 155 | 152 |
| `partial` | 0 | 256 |
| `missed` | 0 | 31 |
| `other_rule` | 0 | 3 |
| `account` | 163 | 91 |
| `protocol` | 232 | 48 |
| `consumer` | 585 | 558 |
| `pending` | 2 | 2 |

| Cause | Failing cases | IDs |
| --- | ---: | ---: |
| `setting-not-named`: no rule names the setting or file | 59 | 110 |
| `header-outside-curl`: the header in a request file, a `fetch` call or Python `requests` | 28 | 115 |
| `shape-not-known`: no rule reads the issuer's documented shape, or Instagram's `IGAA` token | 10 | 10 |
| `password-not-in-userinfo`: a password outside a URL's `user:password@` | 9 | 35 |
| `url-scheme-not-read`: a scheme or DSN the URL rules do not read | 9 | 15 |
| `secret-in-url`: a key in a URL's query or path | 5 | 5 |
| `scheme-not-read`: an authorization scheme `curl.auth-header` does not read | 3 | 4 |
| `curl-user-option`: `curl -u user:password` | 1 | 29 |
| `basic-in-code`: Basic credentials in code | 1 | 29 |
| `url-empty-user`: `redis://:password@` | 1 | 9 |
| `url-misread`: a JDBC URL's properties read as `user:password@host` | 1 | 1 |

IDs counts the technologies a cause leaves `partial` or `missed`; 287 IDs have at least one gap.

`curl.auth-header` reads a header only in a curl command. The same header in a `.http` request file, a `fetch` call
or Python `requests` stays readable: the 114 members of the nine curl header groups and thirdweb are `partial`. A Bearer
header in a README's curl block is masked. Basic credentials are masked in a curl header and a curl URL, not after
`curl -u` or in code. Titus `np.http.2` and Betterleaks `curl-auth-user` and `generic-credential-uri` read these
forms. Rule 9 excludes them because they masked a comment's words and `$VAR` or `${VAR}` references. Each can come
back only with a path scope, under a new decision rule and its measure.

Database URLs are masked, including `rediss://`, `mongodb+srv://` and SQLAlchemy's `postgresql+psycopg2://`, and so
are the password of an ADO.NET string (rule 35) and of SQL Server's in `MSSQL_CONNECTION_STRING`, a JDBC URL's
`;password=` for SQL Server and in Hive's `beeline-site.xml`, an ODBC `PWD={...}`, Oracle's thin JDBC URL and the
official images' `MYSQL_PASSWORD`, `MARIADB_PASSWORD` and `MARIADB_ROOT_PASSWORD`. SQLAlchemy is now `protocol`. These
forms are not: libpq keywords, `.pgpass`, JDBC query parameters, Teradata's `PASSWORD=` property, Azure SQL's
`application.properties`, an ODBC `PWD=` without braces, `.my.cnf`, a Go DSN, Oracle's Easy Connect
`user/password@host`, StackExchange.Redis options, `redis://:password@`, the `mariadb://`, `cockroachdb://`, `crate://`,
`nats://`, `valkey://` and `esdb://` schemes, node-mssql's `mssql://` URL (versions up to 7.x), the clients'
`PGPASSWORD`, `MYSQL_PWD` and `REDISCLI_AUTH`, the official images' `MONGO_INITDB_ROOT_PASSWORD`, `MSSQL_SA_PASSWORD`,
its older `SA_PASSWORD`, `MSSQL_PASSWORD` and `ORACLE_PWD`, Bitnami's `REDIS_PASSWORD`, Redis's `requirepass` and ACL
users, RabbitMQ's `default_pass` in `rabbitmq.conf`, Spark's `spark.authenticate.secret`, and Spring Boot's
`spring.datasource.password`, `spring.rabbitmq.password`, `spring.mongodb.password` and `spring.data.redis.password`.
PostgreSQL, MySQL, RabbitMQ and Spring Boot fall from `setting` to `partial`, with every member of the PostgreSQL,
MySQL, Redis and DSN groups.

AWS's shared credentials file is masked, and so is the whole of a user's Application Default Credentials file as
gcloud writes it, with the client ID, client secret and refresh token google-auth reads. `AWS_SESSION_TOKEN` and a
Terraform provider block are not masked, so AWS and the 49 IDs of its group are `partial`. So are Scaleway and its 9
for its configuration file, Opsgenie for its `GenieKey` scheme and Firebase for `FIREBASE_TOKEN`. No rule reads a
storage SAS signature, a function key, the GA4 `api_secret` or a Vercel Global Config token in a URL, nor the SAS
token the Azure CLI reads from `AZURE_STORAGE_SAS_TOKEN`: Azure Storage and its blob client are `partial`. No rule
reads the keys Ory, Mercado Pago, Simple Analytics and Apollo GraphOS document, a NATS user seed, a Solana
keypair file, the `DOTENV-PRIVATE-KEY-3-SECP256K1-` key dotenvx writes to `.env.keys`, Tigris's `tsec_` key or R2's
secret under AWS's names. A Cosmos DB connection string is masked by `azure.storage-account-key`, and an Azure Maps
or Azure AI services key by `azure.api-management-subscription-key`. Those three IDs are `other_rule`.

The publishers' documentation moved these IDs; each page is beside the technology's case, or beside the case of the
group it joined or left, in [stack_fixtures.py](stack_fixtures.py):

- Out of `consumer`: Tauri (the updater's signing key and its password), Turborepo (`TURBO_TOKEN`), Testcontainers
  (`TC_CLOUD_TOKEN`), Flyway and Liquibase (their passwords, and Liquibase's `LIQUIBASE_LICENSE_KEY`), JHipster (its
  JWT secret) and Apollo Server (`APOLLO_KEY`) are `missed`, SQLAlchemy (`DATABASE_URL`) `protocol`. Nx
  (`NX_CLOUD_ACCESS_TOKEN` and `nx.json`) is `partial` and LlamaIndex (`LLAMA_CLOUD_API_KEY`) `direct`. dotenv is
  `missed`: Cursor's `cursor.integrations` masks the `DOTENV_KEY` of dotenv 16.1 to 17 (18.0 removed `.env.vault`), a
  diagnostic that covers nothing, and no rule reads the key of dotenvx, to which dotenv's README now sends encryption.
- Out of `consumer`, from the review's matrix: RedwoodJS (`SESSION_SECRET`), Blitz (`SESSION_SECRET_KEY`), Yii 2
  (`cookieValidationKey`), Micronaut (`JWT_GENERATOR_SIGNATURE_SECRET` and `application.properties`), Checkov
  (`BC_API_KEY`), Artillery (`ARTILLERY_CLOUD_API_KEY`), Maestro (`maestro cloud --api-key`), Oban
  (`OBAN_LICENSE_KEY`), Hypertune (`HYPERTUNE_TOKEN`), OpenTelemetry (`OTEL_EXPORTER_OTLP_HEADERS`), Android
  (`keystore.properties`), Capacitor (`capacitor.config.json`), Cordova (`build.json`), Fluentd (`shared_key`), sbt
  (`.sbt/.credentials`), Sequelize (`config/config.json`) and Hibernate (`hibernate.properties`, `persistence.xml`
  and `hibernate.cfg.xml`) are `missed` with `setting-not-named`, and Backendless, whose REST API key is a segment
  of the URL path, with `secret-in-url`. Gravatar joined the Bearer group its page documents and is `partial`. The
  matrix's `gradle.properties` for Android and `MAESTRO_CLOUD_API_KEY` are on no official page: the probes take
  `keystore.properties`, which Android's page names, and the `--api-key` option, the only one Maestro's CLI reads.
- Out of a group whose credential they do not hold: Tigris left AWS, since it issues its own keys, and Bundler left
  Sidekiq's setting, since it reads a setting for any gem host. Both are `missed`. Atuin Sync moved from PostgreSQL to
  the mnemonic its login reads at `ATUIN_ENCRYPTION_KEY` (`setting`). LangChain4j (from LangSmith's group) and
  TruffleHog (from GitHub's PAT) became consumers, and so did Traefik, whose BasicAuth users are password hashes and
  whose TLS page states no key file format.
- Apple, the App Store and Sign in with Apple sign with a `.p8` key, and nginx, httpd, Caddy and HAProxy read PEM
  key files: all seven moved to the PEM group. Firebase Analytics, Novu and Unsplash left the Bearer group for their
  own forms. Simple Analytics and Read the Docs moved to the `Api-Key` and `Token` groups. thirdweb and PocketBase
  have their own cases.

Diagnostics stay diagnostics. Cursor's `cursor.integrations` masks `DOTENV_KEY`, Apollo.io's `apollo.api-key`
masks part of an Apollo GraphOS key, and `http.basic-auth` adds its label to the Basic curl header. Inside the
Application Default Credentials file Google's own `google.oauth-client-secret` and `google.oauth-credentials` add
theirs to the whole-file mask. `jdbc.credentials` (Titus `kingfisher.jdbc.1`) reads Azure SQL's
`host:1433;…;user=demo@srv` as `user:password@host`: it masks the server, port, database and user, also when a
placeholder stands for the password, which Titus `kingfisher.jdbc.3` (rule 48) masks. The case stays a gap with the
cause `url-misread`, its label is in `known_other_rules`, its masked placeholder in `known_placeholder_masks`, and the
misread is a row of [the upstream gaps](../../docs/upstream-gaps.md).
Four of the 15 earlier labels name another credential of the same issuer: `alibaba.sts-access-key-secret` on a
long-term AccessKey secret, `amplitude.api-key` on the secret key, `contentful.delivery-api-token` inside a `CFPAT-`
token and `new-relic.api-service-key` on an `NRAK` user key. Each of those masks is complete under the intended ID.

Still unprobed: Static Web Apps deployment tokens, Supabase's S3 keys, GitHub OAuth client secrets, whose format
GitHub does not document, and a Google Ads developer token, which the example `google-ads.yaml` on the library's main
branch no longer holds. The documented forms the probes leave out are in `outside_probes`, each with its reason. A
chosen password in code is outside the owner's pact: Android's `build.gradle` signing block, Capacitor's
`capacitor.config.ts`, Ecto's `config/dev.exs` (its `ecto://` URL included), Knex's `knexfile.js`, sbt's inline
`Credentials(...)` and TypeORM's DataSource options, the only place its current documentation gives the password.
Gravatar's `GRAVATAR_API_KEY` is a conventional name, not on its page. OpenZeppelin Defender's API secret has a
conventional name too, and Defender, which the Stack Analyzer finds through `@openzeppelin/defender-sdk`, shut down
on 1 July 2026. Ecto, Knex, OpenZeppelin and TypeORM stay consumers. The review's matrix holds more database
forms, each outside the probes for its reason: a password typed in a command (`mongosh -p`, `redis-cli -a`) or set
in code (PHP's PDO, Django's `DATABASES`, Rails' `config/database.yml`, whose template reads it from the environment)
is outside the owner's pact; `ORACLE_PASSWORD` is a community image's setting; and the SQL Server image's settings
are probed under `microsoft-sql-server`, not under the `mssql` client. A named setting outside `.env` files and the
YAML forms of rule 47 (a Dockerfile's `ENV`, JSON, TOML) is a known hole. The opaque experiment protects 69 values,
one more than on 17 December: Betterleaks 2.0.3's `zoom-client-secret` (rule 27) masks the value at `ZOOM_API_KEY`.
Fabric and Vialink stay `pending`.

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

**The review's extra corpus (CORP-04).** On the review's 25 extra projects, kept private, Daodan masks 40 of the 48
`provider_token` groups in text (39 at the review: the base64 of an OpenSSH key in a Java test is masked now). The 8
left are 5 formats, each in one of these projects and in none of the 80. None of the pinned catalogues reads any of
them, nor do Betterleaks 2.0.3 and Microsoft's security-utilities patterns; the only rules that would are generic
ones that rule 9 keeps out. Each stays a gap (rule 11), recorded among the
[known secret holes](../../docs/architecture/services/secrets-and-masking.md#known-secret-holes):

| Format | Groups | Why no rule reads it |
| --- | ---: | --- |
| A Ceph key as base64 in a Kubernetes Secret's `data` | 4 | Decoded, the key has no name around it |
| An Azure storage key as base64 in a Kubernetes Secret's `data` | 1 | Decoded, the key has no name around it; Microsoft's legacy pattern needs `AccountName=` before it |
| An unarmoured DER private key in JSON | 1 | The private key rules read PEM armour; the 80 projects hold only certificates in that form |
| A Cosmos DB key after `password:` in a comment | 1 | It is no identifiable key (no `ACDb`), and Microsoft's legacy pattern needs `.documents.azure.com` on its line; the same key is masked in its connection string |
| A `whsec_` webhook signing secret in a notebook's output | 1 | No rule reads `whsec_` |

### Each format at each channel, 21 December 2026

**Question.** Does a value of the formats this measure had missed leave in clear through any channel Daodan guards?

**Method.** [`tests/test_secrets_channels.py`](../../tests/test_secrets_channels.py) makes one synthetic value of each
format and follows it through the function that guards each channel. The project file, its copy and the export come from
one analysis of a project that holds the three files, with no engine pass and no command run. The first two formats were
already masked, by the engine's decoding with Titus's `np.pem.2` and by the rules of `gcp.api-key`. For the third no
pinned tool gives an answer Daodan can use: Betterleaks has a rule on the path alone, and Secretlint's `gcp` check tells
only Google's own stores. So Daodan tells a key store by its first bytes
([ADR](../../docs/adr/2026-12-21-withhold-a-pkcs12-key-store-whole-and-name-what-stays-unread.md)).

| Channel | PEM key in base64 on one line, Kubernetes Secret | Google API key, XML property list | PKCS#12 key store |
| --- | --- | --- | --- |
| Prompt to the model | masked | masked | Read refused in a review; a Grep prints no line of a binary |
| Source through MCP | masked | masked | no source: the snapshot does not record the file |
| Log of a run | masked | masked | not masked; the store no longer opens from a log |
| Review page | masked | masked | no line shown |
| Project file, its copy and the export | absent | absent | absent |

`secret_mask.key_store` tells the three archives of the corpus at their pinned commits (`documenso`, `eartrumpet`,
`jhipster-sample`). Of 35,479 files of a Linux machine it told one, a `.pfx` that CMake ships. `measure.daodan` now
reports a store as gitleaks does, at line 0 with no value, and the [D16.3 repeat](#d163--detection-after-the-key-store-change-22-december-2026) counts all three.

**Still uncovered.**

| Format | Why |
| --- | --- |
| A PEM key in base64 wrapped over lines (`base64` wraps at 76 columns, and a YAML block scalar keeps the lines) | The engine decodes each line alone, so the header and the body of the key never meet: the key leaves in clear through every channel above. bank-of-anthos writes it on one line |
| A Google API key in a binary property list | The byte after the key is the marker of the next string, often a letter, so the right edge of the rule fails |
| A strong-name key of .NET (`.snk`) | No rule reads the blob, which holds a private key with no encryption. One project (`ilspy`, two files) |
| A PKCS#12 store in base64 inside a text (a Secret's `data`, a CI variable) | The engine decodes only the base64 of a text, and no rule Daodan runs reads the encoded store. No project of the measures is known to hold one |
| A key store of another format (Java's JKS, a KeePass file), a private key in binary DER | The check reads only the text a binary holds in clear. The corpus results name no such file, and gitleaks's rule on key files reads the names `.p12` and `.pfx` alone |
| Compressed or encrypted content of any other binary (an archive, a database) | The check opens no archive |
| Ceph and Azure keys in base64 in a Secret's `data`, a DER private key in JSON, a Cosmos DB key in a comment, a `whsec_` signing secret | One project each (rule 11), with the cause of each [above](#local-corpus-comparison-on-17-december-2026) |
| Stripe's `sk_org_live_` key, Flutterwave's live key, Braintree's access token, an Azure Redis connection string, a password in a JDBC query, Alibaba's AccessKey ID, Notion's token without its 11 digits | No rule Daodan runs reads the documented format: `KNOWN` in [`test_secrets_adversarial.py`](../../tests/test_secrets_adversarial.py) gives each cause |
| Values read only near a name or in some files | Listed with their fix among the [known secret holes](../../docs/architecture/services/secrets-and-masking.md#known-secret-holes) |

A host's Bash tool is outside the guard, so a command can still print any of these files.

### D16.3 · Detection after the key store change, 22 December 2026

[Run on Modal](https://modal.com/apps/alfio-caprino/main/ap-JWjkilprfgRnGTPKjAeWSV) · [Per-project counts and milliseconds](results/repeat.json)

Daodan found three more provider groups, one PKCS#12 store each in Documenso, EarTrumpet and JHipster.
No group previously detected was lost. **New false positives on the 159 labelled non-secrets were zero.**
All 597 findings matched an existing group. There was no additional finding to classify.

| Label | Fixed groups | Found on 18 December, `3b0f0ff5` | Found at `828857169` | Gained | Lost |
| --- | ---: | ---: | ---: | ---: | ---: |
| Provider credential | 40 | 36 | 39 | 3 | 0 |
| Chosen secret | 116 | 44 | 44 | 0 | 0 |
| Placeholder | 137 | 75 | 75 | 0 | 0 |
| Non-secret | 159 | 0 | 0 | 0 | 0 |

The remaining provider group is the [duplicate identified on 17 December](#after-the-review-17-december-2026).
In Bank of Anthos one scanner included the setting name in the span and reported a different line.
Daodan found the encoded value in the other group. Both groups stay in the denominator.
The 72 undetected chosen secrets have no fixed provider format. This change only adds binary store
recognition. The [channel controls](#each-format-at-each-channel-21-december-2026) still apply.
Detection alone does not establish full masking, and no credential was checked against a provider.

[The repeat](repeat.py) reconstructs the 452 original groups from the [18 December findings](results/corpus.json)
and labels. It checks the repository pins and [original totals](results/summary.json) before fetching.
Only Daodan runs again, on all 98,177 tracked files of the same 80 commits. Each group matches on any
member's file and line or equal nonempty value within the project. A file with no text matches at line zero
of that file. New findings cannot change the denominator. The result records each transition as `kept`,
`gained`, `lost` or `missed` (undetected both times). An unread case or any finding outside the groups
fails the comparison. No project code ran. Only counts, timings and project names left the worker.

**Cost.** One sequential pass on two CPUs and 4 GiB took 103.37 s inside `measure.daodan`.
Per project the median was 0.325 s, mean 1.292 s, 95th percentile 6.722 s (nearest rank) and maximum
10.752 s. These times include file reads, store checks and first use of the engine. They exclude checkout,
file listing, scoring and VM setup. The earlier engine-only timings used a different machine and scope.

```sh
modal run tests/modal_pytest.py --command 'python -B -I benchmarks/secret-detection/repeat.py --out benchmarks/secret-detection/results/repeat.json' --fetch benchmarks/secret-detection/results/repeat.json
modal run tests/modal_pytest.py --args 'benchmarks/secret-detection/test_repeat.py tests/test_secrets_minimum_product.py tests/test_secrets_channels.py -q'
```

For a failed checkout, keep the fetched JSON and append `--only` and the failed case names to the Python command.
