# Stack review

**Status · ran, no arm measured.** The labels and the frozen inputs' script were published before any model run, as the
[spec](../../docs/specs/proposed/stack-review.md#decision-rule) asks; the arms' model and the scoring's input checks
were changed after the first runs, as steps 3 and 4 say. The arms ran on 2026-12-18; the [result](#result) says why the
rule scores neither, and shows that the review's questions reach one labelled error of 132.

## Question

Does a model, asked the review's questions about each module's technologies with the evidence Daodan already holds,
correct errors of Step 4's assignments (an omission, a wrong assignment) without adding or challenging what is right?
And do the three guidance texts add to that?

## Component

- `daodan/core/delegated_tasks/stack_review.py`: the questions (`build`), the call (`asked`), the checks (`check`) and
  `GUIDANCE`.
- The records it reads: `technologies.json`, `premap.json` and `modules.json` of `find_modules`.

## Method

Corpus: `actual`, `healthchecks`, `paperless-ngx`, `normcap`, `atuin` and `alacritty` at the commits of their
`examples/<case>/source.json` (`corpus.py`).

1. **Labels** (`cases.json`): for one module (its root in `examples/<case>/graph.json`), one technology or component
   (`ids`: the registry id where there is one, and `ecosystem:name`), whether the module uses it, the scope
   (`application`, `build`, `test`, `example`, `mixed`) and the `path:line` sites that show it. Written by reading the
   pinned sources only, never Daodan's output, and checked again line by line by a second reader that tried to refute
   each one; a label it refuted was corrected from the source or dropped. They include declarations whose scope is not
   obvious, services a module's manifest does not declare, cross-module confusions, and controls for a correct presence
   and a correct absence. A label is not exhaustive: what has none is unscored. Each case's `limits` says how its source
   was fetched and what was left out.

   | Case | Labels | Absent | Components | Corrected | Dropped |
   | --- | ---: | ---: | ---: | ---: | ---: |
   | actual | 60 | 10 | 19 | 1 | 0 |
   | healthchecks | 46 | 9 | 19 | 0 | 0 |
   | paperless-ngx | 59 | 12 | 18 | 2 | 0 |
   | normcap | 38 | 12 | 20 | 4 | 5 |
   | atuin | 58 | 10 | 28 | 1 | 1 |
   | alacritty | 48 | 11 | 34 | 2 | 7 |

   *Components* are labels with only `ecosystem:name` ids (no registry entry). Of the 13 dropped, 12 named a system tool or service
   with neither a registry entry nor a package (tesseract, xclip, wl-clipboard, dylibbundler, flatpak, builds.sr.ht,
   scdoc, terminfo twice, make, snapcraft, nix), and one gave cargo-deny a test scope its CI step does not show.
2. **Frozen inputs** (`discover.py`, on Modal's VM worker with Daodan's own Kiri, no model): each project fetched at
   its pin and analysed up to `find_modules`; `inputs/<case>.json` keeps the physical modules (paths, assigned
   technologies, libraries), the records' gaps, the sources' states, the container engine, the review's input
   (`stack_review.build`) and, in `open`, every question it would ask with no budget. The members of a monorepo come
   from the build tools' own models, which run only in Daodan's container: without it `discover.py` stops (measured on
   `actual`: one virtual module instead of its workspace). Each host Kiri asks for is allowed once for that analysis,
   as AGENTS.md says, and kept in `network`; unanswered, the models that need one do not run (measured on `actual`'s
   npm and `atuin`'s cargo). One case per invocation:
   ```sh
   for case in actual healthchecks paperless-ngx normcap atuin alacritty; do
     modal run tests/modal_engine_pytest.py --command "python benchmarks/stack-review/discover.py $case" \
       --fetch benchmarks/stack-review/inputs/$case.json
   done
   ```
3. **Arms** (`ask.py`, on Modal's live worker with `openrouter-qwen4-35b`: `janura-bench` was offline on 2026-12-18,
   and the models to test on are Qwen 4 and Sonnet, the owner's rule of the same day). A is the records themselves and
   asks nothing. B asks the frozen calls with the task contract only, C with the three guidance texts as well. B and C
   send the same calls, questions and evidence: `build` reserves room for the longest instructions before it selects.
   Three repetitions each. A guard lets through only the frozen call texts, with no tools, and keeps per call which
   frozen call it carried, its tokens, cost, time and how it ended (the tool's state and exit code, Mukade's HTTP
   status, transport error, timeout or error kind, a cut answer; never a message).

   OpenRouter sends each request to one of the model's providers, and not every provider reads the system message,
   where the task contract and the guidance are. On 2026-12-18, with `qwen/qwen3.5-27b`, seven calls of nine counted the
   same input tokens in B and C (whose system messages differ by the guidance's 163 tokens, as Qwen's tokenizer counts
   them): the user message plus a fixed 186 tokens, no system message. The other two counted it to the token. Those
   three logs (`results/unpinned/`) measure no arm, and `score.py` says so (step 4). Which provider answers is not
   Daodan's to choose (the owner, 2026-12-18): a log whose counts do not show a system message read is run again
   (below). `qwen/qwen4-35b-a3b` has 18 endpoints, at int4, fp4, fp8 or bf16; the counts do not show which served a
   call.

   A call takes up to two minutes (measured on `actual`: about 110 s and 15,000 reasoning tokens), so one invocation runs
   one repetition of both arms of one case, within the worker's half hour (`run_live`):
   ```sh
   mkdir -p benchmarks/stack-review/results
   for case in actual healthchecks paperless-ngx normcap atuin alacritty; do for r in 1 2 3; do
     modal run tests/modal_live_llm.py --args "benchmarks/stack-review/ask.py -m live_llm -s -q -k $case-r$r" \
       | tee benchmarks/stack-review/results/<date>-$case-r$r.log
   done; done
   ```
   The calls run no project code and need no Kiri, so they also run in a cloud session, which costs nothing (AGENTS.md,
   «Modal si lancia da qui»): `python -B -m pytest -p no:cacheprovider benchmarks/stack-review/ask.py -m live_llm -s -q
   -k <case>-r<n>` with the profile's key and the variables `run_live` sets (`DAODAN_LIVE_LLM`, `DAODAN_MUKADE`, a
   `MUKADE_DATA_DIR` outside the repository holding `.mukade/endpoints.json`).
   An invocation is run again, and its log replaced, whatever the review answered, when a call failed for a cause outside
   the review: the provider refused the key (`http_401`) or had no credit (`http_402`), the worker stopped before the log
   ended, or a call's input count does not show its system message read (`guidance_unread` or `input_unproven`, step 4),
   both arms again and at most twice; past that the case is not measured. A failure the request can cause (another
   status, a malformed or cut answer) stays in the log. Written on 2026-12-18, after the key was refused in `actual-r3`
   and the unread system messages were found, before the remaining invocations.
4. **Score** (`score.py`, offline): `python benchmarks/stack-review/score.py benchmarks/stack-review/results/*.log`.
   Against the labels, A's assignments give each label an error (an omission, a wrong assignment) or a control. An
   assignment is a technology among the module's technologies, as the review reads one: a declared package with no
   registry entry is not, the review asks it as an omission and a `suggest` flags the catalogue gap. Those errors are
   also counted apart (`component_errors`, `components_corrected`). Identities are compared as Daodan spells them
   (`daodan/core/ecosystems.py`: `cargo:` is `crates:`, a PyPI name is normalised), and a package that the frozen
   records map to one registry id anywhere in the case is that id too, as the review asks it, when the label says it is
   present (a package's absence does not say no other brings its technology). A proposal answers the one label it names
   most closely (its own identity, then what it is, then what a present label's package is; the first label among
   equals), whatever the labels' order. A `suggest` on an omission recovers it, a `challenge` on a wrong assignment
   corrects it, each label once per module and run, as A's errors are counted; recall counts what is corrected, not
   how many proposals said so. A `suggest` on a label of absence is a false addition, a `challenge` on a
   label of presence a false challenge.
   Reported per project and arm: errors corrected per run and their median, false moves on controls, precision and
   recall of suggestions and of challenges, scope accuracy, labelled errors the review asked about (`asked_errors`) and
   would ask with no budget (`askable_errors`), each with a question whose decisions can correct it (an omission
   question only suggests); the rest are blind spots, errors no question reaches, unscored labels
   and proposals, failed runs and failed calls, tokens, cost and time. Each case also says what its input counts show:
   `guidance_unread`, C calls not above the B call of their repetition, and `input_unproven`, counted calls that no
   count of the same call in the other arm, in any repetition, sets apart by exactly the guidance's 163 tokens
   (`GUIDANCE_TOKENS` in `corpus.py`, for `PROFILE`'s model), the one sign in the counts that both system messages were
   read whole. Either above zero, no arm is measured. `input_varies`, calls of an arm whose count changes between
   repetitions of the same call (another provider), is only reported. Changed on 2026-12-18 after `actual-r1` and
   `actual-r2` on `qwen/qwen4-35b-a3b`, whose `score.py` output had been read: `input_varies` stopped on a B call that
   counted 161 tokens more in one repetition, and let through a call routed the same way in every repetition, such as
   a B call whose system message is dropped while C's is read. An arm is scored only with its three repetitions in
   every case, and a repetition logged twice (two logs of one case) is refused: pass one log per case.
   `pytest benchmarks/stack-review/score.py benchmarks/stack-review/ask.py benchmarks/stack-review/discover.py` runs
   their offline checks.

## Decision rule

Written before any run, as the spec gives it. An arm **advances** only if its median number of errors corrected per
repository beats A in at least two repositories, never falls below A elsewhere, and no repetition makes a false
addition or a false challenge on a control. A gets credit for an error a gap of its own record names (a gap with the
candidate's id). C keeps the guidance only if it also beats B by the same rule; then each source is removed in turn and
kept only if removing it reduces the gain. Fewer than two repositories with a labelled error is insufficient evidence.
No result here says anything about builds, tests or starts.

The review runs in `find_modules` by default with the guidance on (the owner, 2026-12-18); the benchmark says whether
it and the guidance earn their place.

## Result

Run on 2026-12-18 with `qwen/qwen4-35b-a3b` (`openrouter-qwen4-35b`), three repetitions of B and C in each case, with
`stack_review.py` as at 274b9173 and `ask.py` at 274b9173 but for `actual-r2`, which ran before it with the `ask.py` of
7fe59b0b (the same request, no call index). The logs are in `results/`, the attempts run again in `results/retried/`,
but for the first two of `actual-r1` (the first is in git at d42cb7b6, the second was not kept). `actual` r1–r3, the
first two attempts of `healthchecks-r1` and `normcap-r1` ran on Modal's live worker, the rest in a cloud session with
the same Mukade (0.1.8, built from its tag), the same key and the same environment. `MukadeRemote` passed each system
message with `--system`, which Mukade 0.1.8 sends as the request's system message. `score.py` over the 18 logs, run
again after the logs were merged, gives the figures below.

**No arm is measured.** In five cases of six a call's input count does not show both system messages read
(`input_unproven` 2, 4, 3, 1 and 1 in `actual`, `alacritty`, `atuin`, `healthchecks` and `normcap`; 0 in
`paperless-ngx`; `guidance_unread` 0 everywhere), so B, C and C over B are not scored. `actual-r1`, `alacritty-r1`,
`atuin-r1`, `healthchecks-r1` and `paperless-ngx-r1` were run again twice, the most step 3 allows; `alacritty-r2` three
times (once after the worker stopped), once more, so `alacritty` is not measured by that rule either. OpenRouter chooses
which of the model's providers answers a call, and Daodan does not choose it.

**What does not depend on the model: the questions reach one labelled error of 132.** A's records hold 132 labelled
errors (130 omissions, 2 wrong assignments; 90 of them packages with no registry entry) and A gets credit for none. With
the budget the review asks about one of them (`asked_errors`, a wrong assignment in `paperless-ngx`); with no budget it
would also ask about that one alone (`askable_errors`). Of the 261 open questions of the six cases 191 are about scope,
69 about an omission (none of them reaches a labelled omission) and one about a conflict; within the budget no omission
question is sent in `actual`, `paperless-ngx`, `atuin` and `alacritty`. Whatever the model or the guidance, an arm can
then correct an error in one repository at most, and the rule asks for two: running again with another model or provider
cannot meet it while `build` asks no question about those omissions.

What the runs show besides, outside the rule:

| Case | Errors (packages) | Asked · askable | Corrected B · C | False on controls B · C | Scope accuracy B · C | Failed calls B · C | Output tokens B · C |
| --- | ---: | ---: | --- | --- | --- | --- | --- |
| actual | 2 (1) | 0 · 0 | 0 · 0 | 0 · 0 | 0.0 · 1.0 | 1 · 2 | 19,535 · 47,971 |
| alacritty | 29 (24) | 0 · 0 | 0 · 0 | 0 · 0 | 0.875 · 0.909 | 0 · 0 | 54,190 · 78,806 |
| atuin | 29 (20) | 0 · 0 | 0 · 0 | 0 · 0 | 1.0 · 1.0 | 0 · 0 | 77,576 · 89,064 |
| healthchecks | 31 (16) | 0 · 0 | 0 · 0 | 0 · 0 | 1.0 · 0.75 | 1 · 1 | 26,776 · 40,344 |
| normcap | 18 (15) | 0 · 0 | 0 · 0 | 1 · 0 | 0.357 · 0.429 | 1 · 1 | 22,723 · 32,664 |
| paperless-ngx | 23 (14) | 1 · 1 | 0 · 0 | 0 · 0 | 0.679 · 0.667 | 2 · 3 | 50,019 · 58,404 |

*Corrected* is per repetition (0 in each of the three). The false move is a challenge of a correct assignment in one
`normcap` repetition of B. Every failed call (12 of 96) ended with Mukade's error kind `answer` (exit 4): no usable
answer, or one its schema check refused; the logs do not say which. Two `normcap` runs failed (B in r3, C in r1). C
wrote 1.15 to 2.5 times B's output tokens. The logs record no cost: no call carries one, and `score.py`'s `cost_usd` 0
sums absent values.

## Limits

- The labels are a sample of each project, not its whole stack: a technology no label names is not scored, and the
  counts above say how many labels and proposals are unscored.
- Step 4 rests every compose service of one image on the first image line of the file, so in a module per service the
  review asks the later services' image as a `conflict`.
- A system tool with no registry entry and no package (a binary installed by apt or Homebrew, a build tool such as
  make) has no identity a detector could emit, so it has no label: neither arm can be scored on it.
- The labels were written and checked by two model readers working from the pinned sources, each told to verify every
  `path:line`; the sites, modules and ids were then checked again mechanically. A wrong label left after that moves A
  and the arms alike.
- A label's module is a root of the reference graph; a label whose root is no physical module of Daodan's record is
  unscored.
- A source that did not run on the VM worker is in `sources`, and its facts are missing from every arm alike.
