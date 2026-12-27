# Blind discovery of the system map

## Question

Given only a repository at a pinned commit, how much of a hand-written reference map (`examples/<case>/system.json`)
does a model recover when Daodan's App asks it, with nothing but Daodan's MCP server to read the project?

## Component

| Part | Code |
| --- | --- |
| The pipeline that prepares the run | `daodan/core/pipeline/__init__.py` (`run`, with `run_commands="preselected"`) |
| The two sessions | `daodan/core/app.py` (`App.link`, `App.map` with `flow_questions.Review`), prompts in `daodan/core/llm_orchestrator.py` (`LINKS`, `ROUNDS`, `MAP`) |
| The engine | `daodan/core/engines.py` (`MukadeRemote`, the pinned Mukade, an endpoint profile of `.mukade/endpoints.json`) |
| The tools the model calls | `daodan/core/mcp_server.py` (`codebase_map_flows` and the reading tools), `daodan/core/mcp_service.py` |
| The check of link rules | `daodan/core/flows.py` (`load_rules`, `validate_rules`) |

## Method

- **Corpus.** One project of `examples/`, at the commit of its `source.json`. Only `source.json` enters the sandbox;
  `system.json`, `graph.json`, `commands.json` and the `.daodan` file stay on the launching machine.
- **Preparation.** `blind_driver.py prepare`, as root in the VM: Kiri started once and stopped
  (`container.find_engine()` -> `kiri_linux.start()`), so that a Kiri that cannot start ends the step, where the
  pipeline would turn it into gaps and go on; then the checkout (`real_build_tools.checkout_source`), the run beside it
  as the App keeps it, and the pipeline in Daodan's container on its Kiri. The network questions get the answers of
  `--dangerously-allow-all-hosts` (`pipeline.run(..., allow_all_hosts=True)`): «once» for each public host, «no» for the
  user's own network, for this analysis only; they are recorded in the result (`prep.network`). No host is preapproved.
- **Sessions.** `blind_driver.py sessions`, for each endpoint profile on a fresh copy of the prepared run: the App finds
  the links (`App.link`) and, when they are done, maps the system (`App.map`), with the remote engine on that profile.
  Each phase is closed after `--session-timeout` seconds, as when the person closes the App, and a closed App starts no
  map (`App._follow`): links closed at their time leave `mapped` empty. The App sends these two tasks with no system
  prompt (only `App.ask` has one), and so does the benchmark. They run in a second sandbox, the only one with the
  `daodan-llm` secret, which never runs the project's code: the launcher carries the prepared run there from the VM,
  which never holds the key (as `tests/modal_live_llm.py` and `ui-vision/modal_kiri.py` keep them apart). A short sandbox checks that the secret holds the profile's key before the VM starts, and the sessions'
  sandbox starts only once the run is prepared.
- **Score.** `score_blind.py` compares the recorded map with `system.json` on the launching machine. Names never
  count. An internal node matches at a Jaccard similarity of at least 0.5 over its files, symbols and stores; an
  external node matches by registry id, or by position and evidence files. A flow matches by shape when at least two
  thirds of the reference nodes are present and at least half of the proposed nodes match. See the
  [D20.4 rule](#decision-rule) for how directions and effects count.
- **Parameters.** `--case`, `--endpoints` (profiles of `.mukade/endpoints.json`, default `janura-bench`; the models to
  test on are the Janura model and Sonnet, and runs 1 to 6 used `openrouter-qwen4-35b`), `--commit`,
  `--run-commands` (default `preselected`), `--session-timeout` (seconds of each phase, default 3600), `--out`,
  `--handoff` (where the prepared run is kept on the launching machine, by default `daodan-blind-<case>.tgz` in its
  temporary folder; named with `--handoff` and present, it starts no VM and runs only the sessions again).
- **Rerun.** The run starts Modal, which is no longer used: the command waits for its
  [conversion](../../docs/backlog.md#8-prove-che-aspettano-la-conversione-da-modal).
  Sessions run again on a kept handoff start no VM.

  ```sh
  uv run --with 'modal[api-proxy-support]' modal run benchmarks/blind-discovery/modal_blind.py \
      --case bank-of-anthos --endpoints janura-bench \
      --out benchmarks/blind-discovery/results/bank-of-anthos-janura.json
  ```

## Decision rule

### D20.4 · 27 December 2026, before the new runs

Freeze both references at [`677d76cc7`](https://github.com/acaprino/daodan/tree/677d76cc7c26c9a6e45ed5a9872749ed8a7ac407/examples).
Use the source revision in each case's `source.json`. Score Janura and Sonnet separately on fresh copies of the
same preparation for each case. Record the date, Daodan revision, profile, source pin, files, maps and rule edges.
Keep the four maps for rescoring if the references change. A missing or interrupted session leaves a gap.

**Example.** A shop page calls the price and stock services and displays the result itself. The reference
shows the two calls. Recovering both in the right direction reproduces that structure. Without a return arrow
the benchmark counts no path back to the page and credits no displayed result.

- Use only fresh proved or declared arrows between members of the proposed flow. Keep the shape cutoffs above.
  A directed path from a matched entry to a matched effect must cover at least two thirds of the reference
  participants (`flows_by_path`). Count entry and effect hits only on actual paths of positive length.
- Some references describe side branches or omit a return. Also accept a full reconstruction of the directed
  structure when **every** participant matches and **every** ordered pair in the reference appears. Count a
  flow once, list matches by structure alone in `flows.structure_only` and never infer a reverse arrow.
  This measures topology, not the meaning of the data on an arrow. Event cards still require a write.
- Report the total and its two parts (`flows.with_write`, `flows.without_write`), each as found out of expected.
  Classify by the **reference**. Any `scrive` arrow, including an intermediate save, puts that action in the first
  group. The second has no recorded write. A missing write in the proposal never moves a flow between groups.
  For instance, a search that saves its history belongs to the first group, a plain lookup to the second.
  `flows.proved_store_writes` lists the stricter evidence for the decision below. A qualifying path reaches a
  matched reference write effect through a fresh `proved` write with a store key (`via`).
- Before scoring any model, both references rendered as proposals with declared arrows must recover all flows
  (Bank of Anthos 41/41, 21 with writes and 20 without, Linkding 28/28, 19 and 9). Only for this self-check,
  use the files in the published tree plus the manifests named by the reference. The Linkding tree lists the
  documentation folder alone, while the reference names its package manifest. Score real proposals only on
  captured files. A missing, reversed, stale or refused branch must fail the structure
  check. No path and no complete structure means no credit.
- For each profile, recommend keeping automatic mapping only if **both** projects recover at least half the
  reference nodes with at least two thirds node precision and at least one directed path to a reference
  store write, with zero wrong model-generated links. Otherwise recommend on-demand use. Compare integer counts
  before rounding. Pending link judgements or missing runs leave the decision open. Report structure separately
  from this minimum evidence. No profile setting changes in the benchmark.

The [22 December scores](#two-references-on-one-day) predate this rule. They remain historical results.

**Review and replay.** For every session the driver retains the links where
[`edge_view.generators`](../../daodan/core/edge_view.py) includes `model`, even outside the final map.
On a review copy of the output, check each `model_edges` item against the pinned source. Add `verdict`
(`correct` or `wrong`) and a `citation` with the file and line that confirm or contradict the link.
An unreviewed link stays pending even if Daodan marked it confirmed. No edge list means no measurement.
Score both sessions with the original file list and the frozen reference, for example
`python benchmarks/blind-discovery/score_blind.py --run reviewed.json examples/linkding/system.json`.
Keep incomplete maps visible with their state. A timeout or failed final engine call is a gap.

For the combined result run
`python benchmarks/blind-discovery/score_blind.py --compare bank.json examples/bank-of-anthos/system.json linkding.json examples/linkding/system.json`.
Each profile gets one total and its two subtotals. Sum counts before division so that each action weighs the
same. A missing project leaves the total unavailable for that profile. The recommendation applies the cutoffs
to each project separately. It stays pending until the link review is complete.

### Store reads beside a directed path

The separate offline check uses the flows in `examples/*/system.json`. Count a candidate only when the entries
and effects are disjoint, all endpoints lie on directed entry-to-effect paths, those paths form one connected
component ignoring direction, and every remaining node only supplies reads to those paths. Keep each arrow's
direction. Count separately the candidates where every such source names a `store:` member.

Adopt a change to the map check only if that narrower set occurs in at least two projects. A reference records
intent. In a real map each read still needs precise evidence for the source and reader. A shared input must
never join separate paths or prove a store effect. Keep the discovery score and the event-card rules fixed.

**Result, 23 December 2026.** The exploratory count found 347 of 6,204 flows in 131 of 238 projects.
Applying the store-member condition above left 148 flows in 64 projects, including five in Bank of Anthos
and two in Linkding. These counts describe the references. They say nothing about how many links the
engine has proved. Reproduce both counts from the repository root with
`PYTHONPATH=. python benchmarks/blind-discovery/read_inputs.py` using Daodan's Python environment.

## Result

### Two references on one day

D20.3, 22 December 2026: one run on each of two projects, prepared again with Daodan at `56a03e4e`, both with
`openrouter-mistral-5-nano` and Mukade 0.1.22. The preparation ran on Modal, the sessions in the cloud session itself
through a loopback relay that kept the tokens and the cost of each request.

| | Bank of Anthos | Linkding |
| --- | --- | --- |
| Result file | [`bank-of-anthos-mistral-5-nano.json`](results/bank-of-anthos-mistral-5-nano.json) | [`linkding-mistral-5-nano.json`](results/linkding-mistral-5-nano.json) |
| Preparation | 773.5 s, 415 files, no error, 45 gaps | 1,488.1 s, 398 files, no error, 61 gaps |
| Session 1, link rules | 130.0 s, 52 rules, 2 stores, 15 of 21 offered routes called and linked, 32 gaps | 225.6 s, 124 rules, 0 stores, 1 of 52 offered routes called and none linked, 35 gaps |
| Session 2, map | 1,004.9 s, `incomplete`: 106 entries answered, 10 accepted, 96 `unresolved` | 1,196.2 s, `incomplete`: 155 entries answered, none accepted, 154 `unresolved`, 1 excluded |
| Nodes found | 11 of 47 (depth 0-1: 11 of 20) | 0 of 55 |
| Node precision | 12 of 20 (0.6) | no node proposed |
| Flows found | 0 of 26, with 9 recorded | 0 of 26, none recorded |
| Effects of the reference reached | 0 of 40; the 2 writes the links know are both reached | 0 of 48; the links know no write |
| Requests, tokens, cost | 235, 5.65 M in and 0.16 M out, $0.09 | 279, 3.97 M in and 0.15 M out, $0.08 |

Nothing stopped either run: no request was refused and no phase ran out of time.

**Against the earlier runs of Bank of Anthos.** Runs 1 to 8 gave 0 of 47 nodes and 0 of 26 flows, run 9 gave 12 and 0.
This run used another profile, a larger context window and a new preparation, so 11 against 12 compares nothing.

**The empty map of Linkding is Daodan's, not the model's.** With every entry `unresolved` the App never asked for the
system's parts. It now asks for them after the entries, whatever they proved. These two runs came before that change and
were not repeated.

#### What the two runs lost

Found on copies of the recorded runs, with no model. A second, independent replay of the runs confirmed points 1, 2 and
4 on Bank of Anthos. The first three are now corrected, the fourth is not: see
[what the corrections change](#what-the-corrections-change).

1. **A link rule that matches no call says nothing.** On Linkding the model wrote rules for the ORM's writes with `|`
   between whole callees (`*.*.update|*.*.delete`). Daodan splits a callee at its dots first, so the rule matched no
   call, and the answer did not say so. One rule for each alternative gives 23 writes in place of 0. On Bank of Anthos
   6 of the 9 store rules matched no call, for this reason or the next one.
2. **`in` written as a text is read letter by letter** (`flows._under`): with no dot in it the path matches no file, with
   one it matches every file. The rules for the ledger's writes were lost this way. Read as one path, they give 4 writes
   in place of 2. In run 9 the same defect gave one of its 2 writes by accident.
3. **One route read twice is two entries**, when Noir and the syntax reader both see it: 39 of the 106 entries of Bank
   of Anthos and 29 of the 155 of Linkding. The model is asked twice and may give two names to one path: the 9 flows
   are 6 paths, and the 4 of run 9 are 2.
4. **Nobody asks the model for the flows of the reference.** The entry questions accept only a path that ends in a write
   to a store (`flow_paths._effect`), and the last question asks for the product and its parts, not for the journeys
   across them. In the reference 13 of the 26 flows of Bank of Anthos and 11 of the 26 of Linkding reach no store. On Bank
   of Anthos only 6 of the 67 entry functions reach a write, and 8 if all four stores were linked: correcting the first
   three points does not raise the flows.

<a id="what-the-corrections-change"></a>**What the corrections change.** The recorded rules, applied again to the same
two preparations with no model (`replay_rules.py`, with the handoff unpacked in `/work`). The two maps were not drawn again, so nothing here says how a map would score.

| | Bank of Anthos, before | after | Linkding, before | after |
| --- | --- | --- | --- | --- |
| Entries, on 67 and 101 functions | 106 | 67 | 155 | 126 |
| Rules the answer gives back as matching nothing | not said | 10 of 22 | not said | 5 of 6 |
| Places that write a store | 2 | 4 | 0 | 0, and 23 with one rule for each callee |
| Entry functions that reach a write | 6 | 8 | 0 | 0, and 9 with one rule for each callee |

On Linkding the gain depends on the model: it now reads which rules were lost and has to write them again. Of the 10
rules of Bank of Anthos, 6 are for `GetMapping` and `PostMapping`, annotations no spelling can match: the answer
says «correct it or drop it». The entries left over on Linkding are functions with more than one entry, mostly
one view that answers `GET` and `POST`.

The score had a defect too. Daodan names a function written inside another `create_app.login`, the reference writes
`login`, and the two did not meet. Scored again, the recorded map of Bank of Anthos has **12 nodes of 47** in place of
11, with a precision of 13 of 20 (0.65). The Docker run has 10 in place of 9, run 9 stays at 12 and Linkding at 0. The
tables of this page and the result files keep the scores of their day.

The score adds a limit of its own. A perfect set of such paths, beside perfect parts, scores 0 of 26 on both projects,
and the reference scored against itself gets 18 of 26 on Bank of Anthos and 13 of 26 on Linkding, because its flows
omit the return arrows. No good flow was missed for this: the best one recorded on Bank of Anthos covers half of a
reference flow.

**Example.** A bookmarks project saves with `bookmark.save()`. The model writes the rule `*.create|*.save`, which
Daodan reads as a callee of three parts, so nothing matches. The answer now gives the rule back in `unmet_rules`, and
the model can write it as `*.create|save`. The person still sees only «no entry can be followed to a store».

**Example.** A person signs in and gets a session cookie. The reference records that journey. Daodan accepts only paths
that end in a write to a store, so it refuses this one whatever the model answers.

### Linkding evidence available to the model

**Example.** A shop records a payment in a database. The recorder places the write in the function
that made it. A model can propose a checkout flow from that evidence. An access elsewhere in the
same file gives a lead to inspect, without establishing the step.

The [23 December summary](results/linkding-dd19e9b-replay-summary.json) transcribes the owner's
report of replaying the saved `d4e1a21b0` preparation with `rules=[]` and no model. The original JSON
and archive were unavailable for independent replay. These are reported graph measurements.

| Daodan | Store keys | Tables matching by unique suffix | Entry functions reaching a write | Precise internal arrows on the unmodified reference |
| --- | ---: | ---: | ---: | ---: |
| `da98aa101` | 0 | 0/10 | 0/28 | 20/105 |
| `d4e1a21b0` | 33 | 3/10 | 1/28 | 19/105 |
| `dd19e9b26` | 47 | 9/10 | 13/28 | 25/105 |

Of 47 keys, 19 were SQL. The 11 additional same-file matches (`_beside`) stay separate.
Replacing `database/*` with `sql/*` by suffix produced 30 precise arrows in a diagnostic copy.
The reference stays unchanged. Neither the suffix match nor a shared file proves ownership.
The archive predates Python's 4,096-event limit. A fresh capture is needed to measure it.

**Reference check.** The [earlier](https://github.com/acaprino/daodan/blob/d4e1a21b03ad192e9eb0cae76fd8fd81d569ecab/examples/linkding/system.json)
and [later](https://github.com/acaprino/daodan/blob/dd19e9b26f407c2fdbf59498bd14611a55dae7dd/examples/linkding/system.json)
references have 26 and 28 flows respectively at the same Linkding revision. Count an arrow once per
occurrence when both nodes are internal. Group by flow, source and destination, retaining multiplicity.
Both contain the same 105 occurrences across 104 distinct triples. Other fields changed on 21 arrows.
Pin the same reference for both sides of any new comparison. The 28 entry functions above and the
28 flows in the later reference count different things.

**Step 8 control.** The separate in-pipeline requests for link rules and the map looked up formatted
text in the raw brief. Require both requests to include masked snapshot facts within their existing
budgets on both npm and FastAPI fixtures. The [first run](https://modal.com/apps/alfio-caprino/main/ap-GJvnINdmymeQJUzWL5x0nX)
found zero brief characters in all four requests. [After rendering](https://modal.com/apps/alfio-caprino/main/ap-I8D84SX2bo4WMCdFEsXNJA),
both tasks received the counts and directories. A third fixture checks that the map sees a shared
store after validating link rules. These [tests](../../tests/test_ai_consolidation.py) use a simulated
engine. The earlier App sessions read the brief via MCP.

The wider Modal run passed 210 tests. All seven failures also reproduced on
[`8b51a965c` before the change](https://modal.com/apps/alfio-caprino/main/ap-UJPw0zKZ9GYnIneTCN7Zv5).

**Observation checks, 23 December.** In the [diagnostic run](https://modal.com/apps/alfio-caprino/main/ap-oXfiess4XPUrqZwRsEMhdW)
the default SQLGlot grammar rejected a backtick-quoted INSERT even after masking its values.
The SQLite grammar accepted it. The recorder dropped project writes when the checkout itself
was under `/tmp`. The backup write was already in the graph, but its proposed owner contained
only an uninventoried `.keep`. The [tests](../../tests/test_codebase_map_dynamic_protocol_stores.py)
now check an inventoried directory, a missing one, absolute and relative paths, and an actual
scratch directory under the project. See the [examples](../../docs/concepts/flows-and-links.md#how-a-link-is-assembled-from-two-ends).

The [extended run](https://modal.com/apps/alfio-caprino/main/ap-ajdLM7LQIwNrQr7fLrE9XT) passed 231 of
232 tests, including the three observation checks, the Java indexer and pre-map fixtures, and the
tool-name check. It includes the [memory and PL/SQL cases previously failing on the base commit](https://modal.com/apps/alfio-caprino/main/ap-tbpdsjTMzpkL4Utct8EyRd).
The [regular-expression count](../../tests/test_codebase_map_patterns.py) still exceeded its limits
in eight other files. After simplifying the directory filter, the [targeted run](https://modal.com/apps/alfio-caprino/main/ap-ekp9Lv3e89haXaUDzrczSr)
passed all 153 tests and 31 subtests. These checks used no live model and did not update either project score.

**Next comparison.** On each fixed preparation, record which writes have a site, which paths the model
actually received and which flows the verifier accepted. Include unresolved paths and lost proofs.
Keep the reference, scores and this summary outside the model input. Compare a context change on
Linkding and Bank of Anthos with the same model, rules and budget per pair. Count a gain only for
newly verified flows and report any lost flow or unsupported attribution separately.

### The nine runs before

Nine runs from a cloud session on `bank-of-anthos` at `db35fea9`. Six used `openrouter-qwen4-35b`
(`qwen/qwen4-35b-a3b`): five on 2026-12-19, on one preparation, and one on 2026-12-21 on a preparation of its own. The
last three, on 2026-12-22, used the Janura model on the preparation of run 6. The two models are not compared.

**Run 9 is the first whose map records something: 12 of 47 nodes and 0 of 26 flows of the reference.** What changed
is Mukade, which now keeps the answers of the tools within the model's context (0.1.22).

- Run 1: Daodan at `9c5341ae`, Modal run `ap-RGedOn8MdIoq1OqlOUdCIC`, VM `sb-01MA5SN7YC59RDWJ3ZQ7HGPMRW`, sessions
  sandbox `sb-01MA5TBGV5HNEV28SAA76WC6G3`; file [`results/bank-of-anthos-qwen4.json`](results/bank-of-anthos-qwen4.json).
- Run 2, the sessions again on run 1's kept preparation (`--handoff`, no VM), with each phase's last answer kept: Daodan
  at `65ccf3d2`, Modal run `ap-jKZF6aY3driaZZysKrMaq2`, sessions sandbox `sb-01MA6J28BGXWJSXR4B4RXDC08P`; file
  [`results/bank-of-anthos-qwen4-sessions2.json`](results/bank-of-anthos-qwen4-sessions2.json).
- Run 3, the sessions again on the same preparation, after the trace question said the form the App takes (one JSON
  object with no code fence and no text around it, a reason of 1 to `flow_paths.REASON_LIMIT`, 400, characters):
  Daodan at `8bd7b4f6`, Modal run `ap-BofpbJILOV3vYNb036skbo`, sessions sandbox `sb-01MA6JP4F88QEGBZJQTZFKQA9W`; file
  [`results/bank-of-anthos-qwen4-sessions3.json`](results/bank-of-anthos-qwen4-sessions3.json).
- Run 4, the sessions again on the same preparation, after the App learned to ask a refused question once more with
  the cause (`Review._again`) and the shape question said that nothing may surround the object: Daodan at `f7a48b3c`,
  Modal run `ap-760CvFwAxVsG4bTwhyxdYE`, sessions sandbox `sb-01MA6NTJBRWMGANA8ZP1H8GFCR`; file
  [`results/bank-of-anthos-qwen4-sessions4.json`](results/bank-of-anthos-qwen4-sessions4.json).
- Run 5, the sessions again on the same preparation, after a reason over the limit was refused with its length and
  the limit (`flow_paths.review_reason`): Daodan at `3680e770`, Modal run `ap-EWn8hc28OR1qelXjv9W9xy`, sessions
  sandbox `sb-01MA6PJS1HA8WEEM5Y8XGGQEYX`; file
  [`results/bank-of-anthos-qwen4-sessions5.json`](results/bank-of-anthos-qwen4-sessions5.json).
- Run 6, prepared again in a VM after D20.2, each session with 5,400 seconds: Daodan at `d57eba73`, Modal run
  `ap-vDQw9Ti6rBr8NB4ZdAdnE8`, VM `sb-01MADDZ91YS19JYJQWVRN0HEVC`, sessions sandbox `sb-01MADEJS1D8KAKQYMMP640R4YB`;
  file [`results/bank-of-anthos-qwen4-sessions6.json`](results/bank-of-anthos-qwen4-sessions6.json).
- Run 7, the sessions again on run 6's kept preparation, with its receipts, on `janura-bench`: Daodan at `7bbe7bcf`,
  Modal run `ap-86aa5G6Vd461Cy7OTah5jI`, sessions sandbox `sb-01MAEA641SR5WAZNEDMHK5W9PJ`; file
  [`results/bank-of-anthos-janura-sessions7.json`](results/bank-of-anthos-janura-sessions7.json). The same sessions
  had been started on OpenRouter by mistake (`ap-BFPX2OafPK2HxWwJk35La9`) and were stopped after 31 minutes, with no
  result.
- Runs 8 and 9, the same sessions on the same preparation and Daodan, in the cloud session itself with every request to
  the model recorded, at no cost on Modal: run 8 with Mukade 0.1.20, run 9 with the change released in 0.1.22
  (`blind_driver.py sessions`, 1,800 seconds each). File of run 9:
  [`results/bank-of-anthos-janura-sessions9.json`](results/bank-of-anthos-janura-sessions9.json).

**In run 7 the link session ended with HTTP 400, and the map had no store to reach.** The error came after 85.6 seconds
and the App went on, saying so. The map then asked about all 101 entries. Every answer was taken, none ended the map,
and all 101 are `unresolved`: with no store rule there is no write a flow could end at.

**Runs 8 and 9 give the cause and the correction.** In run 8 the link session ended with the same error at its 14th
request, which carried 143,320 tokens in a window of 131,072: each tool answer went back to the model whole, whatever
the earlier ones had taken. In run 9 an answer that does not fit is replaced by a note that asks for less. The link
session ended by itself, its largest request carried 107,521 tokens, and the provider accepted all 204 requests of the
two sessions.

| Part | Run 8 | Run 9 |
| --- | --- | --- |
| Session 1, link rules | 332.6 s, `done` with the cause «the provider answered HTTP 400»; 35 rules, 1 of 22 offered routes called and linked, 0 stores, 41 gaps | 369.1 s, `done`; 46 rules, 10 of 21 offered routes called and linked, 2 stores, 32 gaps; 31 tool calls counted (24 `flows`, 5 `read`, 2 `search`) |
| Session 2, map | 1,062.0 s, `incomplete`: 132 entries answered, 130 `unresolved` and 2 excluded | 1,151.5 s, `incomplete`: 108 entries answered, 4 accepted, 1 excluded and 103 `unresolved`; both writes of the links are reached. Then it asked for the parts and ended at the 24 tool rounds of one task |
| Nodes found | 0 of 47 | 12 of 47 (depth 0-1: 10 of 20; depth 2: 2 of 27) |
| Node precision | 0 of 0 | 13 of 23 (0.565) |
| Flows found | 0 of 26 | 0 of 26; 4 accepted, each proved from its route to the store |

The four flows of run 9 are two, each recorded twice under two names: `addTransaction` of the ledger writer and of
the ledger monolith, up to the transactions they save. The reference draws such a submission over four parts,
from the page to the transaction.

**Run 6 says nothing about the model's map: the benchmark stopped it.** The link session worked for 704.3 seconds and
wrote 51 rules, then the App closed it as `failed` and started no map: «premap.json is stale: snapshot or sources
changed since the pre-map. restart the analysis at find_modules (step 4)». Nothing had changed. A record of the
project's technologies counts only with its receipt, kept in the user's cache, and the handoff did not carry the
receipts to the sessions' sandbox. Since `7a9f3dee` the pre-map's digest covers the decisions taken from that record,
so there the pre-map read as stale. Runs 1 to 5 left the receipts behind too, before Daodan looked. Two changes
followed:

- the handoff carries the receipts (`blind_driver.RECEIPTS`), and with them the kept preparation of run 6 reads `fresh`
  on another machine;
- the App asks no engine on an analysis that has gone stale. In run 6 the whole link session was spent on one
  (`test_map_refused_answers.py`).

The rules of run 6, applied afterwards without a model to the same preparation, give 110 entries and no write: the
store rules name no literal key. As in run 5, no path would have reached an effect.

**In runs 1 to 5 the map recorded nothing. Up to run 8 the score is an empty map's: 0 of 47 nodes, 0 of 26 flows.** In runs
1 to 4 the App ended the map at one of its first answers, which it could not take. In run 5 the map went through 105
of 131 entries and proved no flow, because the link session had written no store rule. The App takes an answer only as one bare JSON object (`json.loads` of the whole text,
`Review.advance`) and a decision's reason only up to 400 characters (`flow_paths.review_reason`). In runs 1 to 3 it
ended the map at the first answer it could not take; from run 4 it asked that question once more with the cause and
ended the map at a second refusal.

Since D20.2 a second refusal leaves its question open and the map goes on
([decision](../../docs/adr/2026-12-21-leave-a-refused-answer-open-and-go-on-with-the-map.md)).
[`tests/test_map_refused_answers.py`](../../tests/test_map_refused_answers.py) gives the kept answers of runs 2 to 5,
and one written from run 1's cause, to the App again without a model. These five runs were not repeated.
The kept session of run 5 also says why it wrote no store rule: its engine had failed after 24 tool rounds, while the
App reported the links as `done` with no cause. The App now keeps that cause while it runs, and the map repeats it.

Up to D20.3 the App asked for the system's parts only when no entry was left unresolved or a flow was accepted
(`App.map`). With no write to reach, as in runs 5 to 8, it never asked: the nodes stayed at 0 even where the model could
name the services.

- Runs 1 and 2 ended at the first trace question, which then said neither that nothing may surround the object nor how
  long a reason may be. In run 2 Qwen 4 wrote its decision inside a ```` ```json ```` fence followed by a note, with a
  673-character reason: the text is not JSON, and the map ended with «the current entry is still unanswered». In run 1
  it ended with «a disposition is excluded or unresolved and requires a short reason» (no reason of 1 to 400
  characters, or a disposition other than `excluded` or `unresolved`); that answer was not kept.
- In run 3 the 29 link rules left code shapes unclassified, so the App asked about the shapes first (`Review.prompt`)
  and never reached the corrected trace question. After 22 engine turns, with 9 shapes still to classify, Qwen 4
  answered `{"kind":"nessun ingresso"}`, an allowed kind, followed by a paragraph of explanation; the shape question
  already says `Answer only with {"kind":"..."}`. The text is not JSON, and the map ended with «entry form still
  unanswered».
- In run 4 the 48 link rules left no shape to classify, and the map went to the first trace question. Both answers to
  it were refused with «a disposition is excluded or unresolved and requires a short reason». The second, the one
  kept, is a bare JSON object with `unresolved` and a reason of 429 characters, 29 over the limit the question states;
  the cause sent with the second attempt names neither the limit nor the length it found. The first answer was not
  kept.
- In run 5 the link session ended `done` with an empty answer and 9 `offre` rules: no store, no route called. The map
  then asked 138 engine turns: the 28 shapes, each classified (`ingresso` rules with `source: modello`), and 105 of
  the 131 entries, of which 104 `unresolved`, 1 `excluded` and none accepted. With no store rule no write exists
  (`effect_coverage`: 0 writes), so no path reaches an effect and no flow can be proved. The map ended at the next
  entry, where the second answer's reason was 453 characters after the App had asked again; 26 entries were left.
  That answer also says that source reads failed with «a manifest fingerprint mismatch»; no run log was kept to
  check it.

| Part | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Run 6 | Run 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Preparation, on `daodan-kiri@0.3.2` | 725.8 s with Kiri's first install and start, the checkout and the pipeline; 410 files in the snapshot, 0 pipeline errors, 39 gaps. `stylesheet`, `scip-java@0.14.2` and `scip-typescript@0.6.2` `fresh`; `scip-python@0.6.8` `partial`: `sqlalchemy==1.4.54` has no wheel for the container's Python 3.14.6. No app start was observed (6 `app_not_started`, 5 `image_port_missing`), and the assembly is `partial`: 18 Java and 5 Python files with calls ran in no test, Python's graph is partial and the 3 SQL files have no analyzer. | the same | the same | the same | the same | 635.7 s; 411 files in the snapshot, 0 pipeline errors, 45 gaps. Java, JavaScript and `stylesheet` `fresh`, Python `partial` for the same wheel. The recorders of the JVM and of two Python services ran; none of the 11 app starts was kept (6 `app_not_started`, 5 `image_port_missing`) | run 6's |
| Network | 14 public hosts, each answered «once» by the flag: the Maven repositories, Docker Hub, GHCR, Alpine, the Microsoft and Google package hosts, `api.github.com` (renovate) and `clients3.google.com` | the same | the same | the same | the same | 14 public hosts, the same answer | run 6's |
| Session 1, link rules | 547.2 s, `done`, 67 rules; 28 of 60 offered routes called and linked, 6 stores, 29 gaps; 31 tool calls counted (19 `flows`, 7 `read`, 5 `search`) | 240.8 s, `done`, 50 rules; none of the 60 routes linked (its answer says the frontend's URLs come from its configuration, so it wrote no rule for them), 2 stores, 21 gaps; 18 tool calls counted (10 `flows`, 5 `read`, 3 `search`) | 260.8 s, `done`, 29 rules; 10 of 21 offered routes called and linked, 5 stores, 21 gaps; 15 tool calls counted (8 `flows`, 5 `read`, 2 `search`) | 503.1 s, `done`, 48 rules; none of 21 offered routes called or linked, 9 stores, 21 gaps; 25 tool calls counted (12 `flows`, 8 `read`, 5 `search`) | 156.2 s, `done`, 9 rules, all `offre`; none of 39 offered routes called or linked, 0 stores, 9 gaps; no tool call counted | 704.3 s, `failed` at its end on the stale pre-map; 51 rules, 30 of them shapes; 28 tool calls counted (12 `flows`, 8 `read`, 4 `modules`, 3 `stack`, 1 `search`) | 85.6 s, `done` with the cause «the provider answered HTTP 400»; no link rule kept, none of 21 offered routes called or linked, 0 stores, 32 gaps; no tool call counted |
| Session 2, map | 6.0 s, `incomplete` at the first of 186 entries; no tool call counted | 17.5 s, `incomplete` at the first of 131 entries; 2 tool calls counted (1 `flows`, 1 `read`) | 345.0 s, `incomplete` after 22 engine turns on code shapes, 9 still to classify; 152 tool calls counted (56 `flows`, 45 `read`, 41 `modules`, 6 `search`, 3 `stack`, 1 `graph`) | 20.0 s, `incomplete` at the first of 123 entries, after 2 engine turns; 4 tool calls counted (2 `flows`, 2 `read`) | 1,923.3 s, `incomplete` with 26 of 131 entries left, after 138 engine turns; 28 shapes classified; 638 tool calls counted (272 `read`, 154 `flows`, 89 `modules`, 78 `search`, 44 `graph`, 1 `stack`) | not started | 673.7 s, `incomplete`: 30 shapes classified and all 101 entries answered, every one `unresolved`; 101 engine turns, 24 tool calls counted (21 `flows`, 3 `read`) |
| Sessions | 566.2 s | 268.4 s | 615.6 s | 532.5 s | 2,094.2 s | 707.8 s | 762.3 s |

The offered routes include those the session's own rules offer (`link: "offre"`, `flows.py`), so their number changes
from one run to the next.

## Earlier result, on Docker

Measured before the benchmark moved onto Kiri and the App, with `@google/gemini-cli` as its own engine and the
benchmark's own prompts (`llm_orchestrator.SYSTEM` before `LINKS`, the role file
`plugins/codebase-map/roles/system-mapper.md` before `MAP`); the figures describe a run the product cannot make.

Provenance: `bank-of-anthos` at `db35fea9`, model `gemini-4-hydrogen`, Docker 29.10.0, pipeline started
2026-12-01; file [`results/bank-of-anthos-hydrogen.json`](results/bank-of-anthos-hydrogen.json). The Modal run id
`ap-53UFwiMDqGTlpn1wDpGen5` is not in that file. The file does not record Daodan's commit.

| Part | Figures |
| --- | --- |
| Pipeline | 387.3 s, 402 files in the snapshot, 0 pipeline errors; `scip-java@0.14.2`, `scip-python@0.6.8`, `scip-typescript@0.6.2` and `stylesheet@964d8a304562` all `fresh`; Java: 1,865 sites, no holes, 0 uncertain |
| Session 1, link rules | 960.8 s, `success`, 275 tool calls (203 `read`, 43 `flows`, 12 `search`), 14.92 M tokens (1.68 M cached); 50 rules recorded: 30 `ingresso` (entry), 12 `legge` (reads), 4 `scrive` (writes), 3 `rotta` (route), 1 `attiva` (triggers) |
| Session 2, map | 670.8 s, `success`, 272 tool calls (239 `flows`, 23 `read`, 8 `search`, 2 `modules`), 8.79 M tokens (5.06 M cached); 38 nodes, 10 flows, 27 arrows; 4 flows with `reachability` `verified` |
| Whole run | 2,020.8 s |

| Score against `examples/bank-of-anthos/system.json` | `gemini-4-hydrogen` |
| --- | --- |
| Nodes found | 9 of 47 (depth 0-1: 0 of 20; depth 2: 9 of 27) |
| Nodes outside the register (`apart`) | 4 of 8 |
| Node precision | 13 of 38 (0.342) |
| Parts of depth 0-1 reached (`reach`) | 11 of 20 |
| Right node type | 7 of 13 (0.538) |
| `inside` hierarchy kept | 0 of 0 found (39 expected) |
| Flows found, directed and by nodes | 0 of 26 and 0 of 26 |
| Mean flow likeness at depth 1 (`flows_depth_1`) | 0.299 |
| Arrows proved, declared, refused | 7, 20, 0 (`proved_share` 0.259) |

## Limits

- Two cases, and one run of Linkding: no figure says how the score varies from run to run. The runs of Bank of Anthos
  are of three models on different versions of Daodan: no figure compares the models.
- Mukade reports the tokens of each task (`usage`), and on a failed task its tool calls too, but `MukadeRemote`
  (`engines._ask_outcome`) passes on only the tool calls of a task that ends `ok`: a run records no tokens, and a task
  that fails (past `--max-tool-rounds 24`, for one), runs out of time or is cancelled adds no calls to `tools`. The
  tokens and the cost of D20.3 come from the relay. The
  counts are therefore a floor, not comparable with the Docker run's, which gemini-cli counted.
- The reference map is hand-written; a node the model cuts differently (a few files of a service in place of its
  folder) scores as not found.
