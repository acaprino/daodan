# Step 8 · independent check after the SCIP review

## Decisions before implementation and selection

**Example.** A shop and its courier share one checkout. One document in the
index contains a protected value. Discard that entire document and any
affected external records. A remaining unchanged shop document can provide
local evidence on a partial index. Withhold everything if the new output
still contains any protected bytes, lacks usable documents or fails decoding.
No string substitutions in symbols, no exceptions for short values.

**Example.** A shop reuses a configuration dictionary through two names.
Writing through either name invalidates the original host. A function
calling the same URL helper twice can supply a different host on each line.
Require the matching call site for each attribution. Count an unknown answer
only when both the call and its address were reached.

Review the synthetic counterexamples and replay the affected existing
cases on GitHub Actions before testing new projects. Keep prior scores unchanged.

Select 30 new public, non-fork GitHub repositories with different owners.
Target eight explicit service environment assignments, six imported settings,
six caller cases, five dynamic constructions and five negative controls.
Review the source, dependencies between files and the expected evidence manually.
Prefer smaller trees for reproducibility. Exclude known prior projects using
local search records, Git history and previous cohorts. This cannot exclude
unrecorded visits or prove that copies do not exist. Keep one reviewed site
per checkout, verify full commit, file count and reviewed blobs. Exclude
ambiguous ground truth and private values. Freeze reader, scorer and expectations
in Git before measuring. Do not select by reader output or replace cases.

Run on hosted Windows with Kiri, no model, no application commands or Step 7.
Report fresh, syntax-only, partial and unavailable indices separately. Require
the Step 6 candidate and the published Step 8 row. Keep wrong attribution,
missing evidence and unmeasured cases distinct. Only repeat an individual
infrastructure failure at the frozen revision. Report positive deployment
links separately from correct abstentions. No result establishes traffic.

## Review and scope

[PR 312](https://github.com/acaprino/daodan/pull/312) introduced the previous
[validation cohort](validation30.md). Its three missing resolutions received
specific regression coverage in [PR 313](https://github.com/acaprino/daodan/pull/313).
Those replays and FSDS are development evidence. None is a new test project.

- A mutation through a second name could leave a stale object member usable.
  The new check walks possible aliases backwards from writes within one tree.
  It does not attempt interprocedural alias analysis. Unknown computed members
  and invalid numeric ports must also leave the answer open.
- A trace from one function can contain both of its calls to a helper.
  The scorer checks each labelled position separately, including both direct
  edges on a two-hop route. Synthetic controls swap a host and remove a call.
- [FSDS](https://github.com/acaprino/daodan/actions/runs/53126088532) on
  `41d9feaec` yielded six sites and six rows, the expected environment read and
  one matching conditional profile. Both `restore_failed` and
  `scip_records_withheld` remain. The original index was discarded. See the
  [SCIP decision](../../docs/adr/2027-01-01-keep-only-complete-safe-scip-records.md).
- [Mercury](https://github.com/acaprino/daodan/actions/runs/53126287171) on
  `f8a9d5018` passed 377 tests plus 128 subtests, 113 registry checks and
  47 site checks. The [isolated scrub tests](https://github.com/acaprino/daodan/actions/runs/53126088645)
  also passed.
- [Case 14, the scorer and four port controls](https://github.com/acaprino/daodan/actions/runs/53126703849/attempts/3)
  and [cases 16 and 19](https://github.com/acaprino/daodan/actions/runs/53126703683)
  passed at `5bcf77c51`. The three prior labels were complete, with partial
  coverage for 14 and fresh indices for the labelled languages in 16 and 19.
  Two WSL setup attempts were cancelled before any test started in the first job.

## Reproduction

The [labels](evidence30.json) and [runner](evidence30.py) were frozen at
[`1bda41fe6`](https://github.com/acaprino/daodan/commit/1bda41fe6) before the
first measurement. Select `benchmarks/service-hosts/evidence30.py::test_protocol`
or `benchmarks/service-hosts/evidence30.py::test_evidence[N]` on **Real containers
on Windows**, with `host_context=off` and `stack_case=off`. Use the same revision
for an isolated infrastructure retry. The tests verify full checkouts before
analysis and clean working trees afterwards. Only the scorer receives the
expected claims. Kiri can download analysis tools and dependencies. Model
settings are removed and the runner checks that model records are absent or
stubs. No application start or Step 7 is requested.

The 30 active public repositories have 30 owners and 4,869 tracked files.
The selection used GitHub code search for URL templates and manual review of
the corresponding declarations, Compose services and callers. We checked
prior search records, tracked blobs and repository mentions in the history
of benchmarks, examples, tests and docs through `860ecefc9`. This purposive
sample favors small projects, GitHub-indexed strings and three languages.
The observations concern one labelled address per tree. They cannot estimate
recall on arbitrary projects or even on the remaining addresses in these trees.

The [protocol check](https://github.com/acaprino/daodan/actions/runs/53127286572)
passed. The cases all require an index for the labelled language. A fresh
index for that language can coexist with gaps in another language or in
dependency checks. It does not imply that the entire graph is complete.

### Interrupted runs

The 40-minute per-test timeout expired in `engine_pass._launch` for
[3](https://github.com/acaprino/daodan/actions/runs/53127501955),
[21](https://github.com/acaprino/daodan/actions/runs/53127560917),
[22](https://github.com/acaprino/daodan/actions/runs/53127566131) and
[24](https://github.com/acaprino/daodan/actions/runs/53127571526).
These attempts reached the module graph and produced no scored observations.
Each received an individual retry. Cases 4, 25, 27 and 28 were next in their
respective jobs and never started there. They ran separately.

Case 13 was the only scored tree with a second attempt due to an unavailable
toolchain. The [first run](https://github.com/acaprino/daodan/actions/runs/53127536280)
and [individual retry](https://github.com/acaprino/daodan/actions/runs/53129465337)
both found the labelled import and host but lacked the required TypeScript
index. The checked-in tsconfig extends `.nuxt/tsconfig.json`, absent at the
pin. The logs show `config_not_generated` and `toolchain_unavailable`.
Count the project once as unmeasured. Compare commits, counts and reviewed
blobs across runners. The inventory digest binds each individual snapshot
and includes its temporary root, so it can differ between machines.

## Findings

**Example.** A shop reads a host from a setting. The graph identifies the
read, but two services have the same build root. This counts as a found
address and a found key, with the expected deployment still missing.

| Required language | Trees | Complete labels | Incomplete labels | Wrong attribution | Unmeasured |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fresh | 14 | 13 | 1 | 0 | 0 |
| Partial | 11 | 6 | 5 | 0 | 0 |
| Syntax only | 0 | 0 | 0 | 0 | 0 |
| Missing index | 1 | — | — | — | 1 |
| Timed out before graph assembly | 4 | — | — | — | 4 |
| Total | 30 | 19 | 6 | 0 observed | 5 |

Of the 25 trees with a usable required index, **19 met every expectation**.
Across all 30 pins there are 19 demonstrated complete labels. Each measured
case had both its Step 6 candidate and its Step 8 address row. A complete
label does not imply a complete graph. All assembled graphs were partial,
including the intentionally absent model and runtime observations.

| Claim in a measured case | Evidence | Missing |
| --- | ---: | --- |
| Labelled address and published row | 25/25 | None |
| Environment key with exact source line | 9/10 | 5 |
| Positive Compose profile with host, unit and location | 4/7 | 2, 5, 8 |
| Imported setting with its declaration | 4/5 | 10 |
| Direct caller edges and trace, including the two-hop path | 11/11 | None |
| Call-specific outcome, including open arguments | 8/11 | Two calls in 15, one in 16 |
| All expected fixed hosts for a tree, including conditional and caller-specific ones | 8/14 | 2, 5, 8, 10, 15, 16 |
| Open hosts where required | 12/12 trees | None |
| Dedicated negative controls | 5/5 | None |

These dimensions overlap. In case 16 the dynamic caller stays open and the
other caller lacks its expected literal host. The five negative controls
only test the specified sites. There is no estimate of the false-positive
rate on unseen inputs.

### What the six incomplete labels show

- **Deployments.** 2 finds the setting but lacks the build-file profile.
  5 lacks the key inside a conditional expression and its profile. 8 finds
  the key but lacks the profile in a two-service root build. The last index
  has both `restore_failed` and `scip_records_withheld`. The logs do not
  establish that either gap caused the miss.
- **Imports.** 10 lacks both the Python host and the required declaration.
  The partial index reports `restore_failed`.
- **Callers.** The two JavaScript callback calls in 15 and the second Python
  callback call in 16 reach the helper but fail to supply the expected host.
  The index in 16 is fresh. This is a reason to investigate call binding
  independently of restore failures.

No label or product rule was adjusted after seeing these results.
[PR 314](https://github.com/acaprino/daodan/pull/314) was integrated separately
after freezing the cohort. Its diagnostic for a wholly withheld output is
outside the measured revision.

### The five unmeasured cases after the repair of step 5

Cases 3, 13, 21, 22 and 24 were the development cases of
[the work on step 5](../scip-indexing/README.md). Run again on 1 January 2027, each alone, with these same labels and
time limits, they all end and meet every expectation: 13 with a fresh index, the others with a partial one. They were
studied to make the repair, so they say that it works and add nothing to the independent score above, which stays.

### Per-project evidence

[Structured observations](evidence30-results.json) retain the original
inventory digests and case-level metrics. The duplicate observation for 13
is a retry. Each source link opens the labelled line in the pinned checkout.
The job links include the unmeasured attempts.

| # | Labelled source | Index | Verdict | Evidence | Windows run |
| ---: | --- | --- | --- | --- | --- |
| 1 | [Urichh/tcpdumpet-test](https://github.com/Urichh/tcpdumpet-test/blob/862441bd7c44aa0e559b1b9fa2227225a4d59aa5/web/server.py#L56) | partial | complete | Key, profile | [53127495881](https://github.com/acaprino/daodan/actions/runs/53127495881) |
| 2 | [alexgarnett/GFreeBeerMe](https://github.com/alexgarnett/GFreeBeerMe/blob/af340e26fe09b862c0a21bc638f531d048694787/src/app/main.py#L15) | partial | incomplete | Key, profile missing | [53127495881](https://github.com/acaprino/daodan/actions/runs/53127495881) |
| 3 | [LeandroOrdonez/yazzoom-tech-test](https://github.com/LeandroOrdonez/yazzoom-tech-test/blob/900d409cbfa969541cfbc62727a0bb5a3e449b87/yz_streamlit/app.py#L13) | timeout | unmeasured | Step 5 timed out twice | [53132026606](https://github.com/acaprino/daodan/actions/runs/53132026606) |
| 4 | [calbear47/medicare-chatbot](https://github.com/calbear47/medicare-chatbot/blob/f0b6dae9fd83fd37b312bcd63965ec441aeb6bde/pdf_processor/rag_chain.py#L23) | partial | complete | Key, profile | [53132032447](https://github.com/acaprino/daodan/actions/runs/53132032447) |
| 5 | [RoboticsClubIITJ/web-portal](https://github.com/RoboticsClubIITJ/web-portal/blob/31ed053fdcbbf78b90332ff3aa627e7338bc41cc/frontend/vue.config.js#L5) | partial | incomplete | Key missing, profile missing | [53127507871](https://github.com/acaprino/daodan/actions/runs/53127507871) |
| 6 | [mbchoa/presence](https://github.com/mbchoa/presence/blob/690f319f631630ef10fdec91ffd08b5d8acdb88b/client/webpack.dev.js#L19) | partial | complete | Key, profile | [53127507871](https://github.com/acaprino/daodan/actions/runs/53127507871) |
| 7 | [RisingStack/webinar-kubernetes-api-gateway](https://github.com/RisingStack/webinar-kubernetes-api-gateway/blob/6383d52f7a088eb83e5fed44a65421d99e2f5780/services/api-gateway/api/controllers/userController.js#L12) | fresh | complete | Key, profile | [53127513613](https://github.com/acaprino/daodan/actions/runs/53127513613) |
| 8 | [Chanikya5793/cpp-converter](https://github.com/Chanikya5793/cpp-converter/blob/2dceb451cc381f5d26df5b58aa23cce4c563b5a3/middleware.ts#L32) | partial | incomplete | Key, profile missing | [53127513613](https://github.com/acaprino/daodan/actions/runs/53127513613) |
| 9 | [humbejeff2116/sell-out-frontend](https://github.com/humbejeff2116/sell-out-frontend/blob/d73ebb1c2d929c04ab3cb195f700a123027ec48e/src/Utils/http.services.js#L4) | fresh | complete | Import and declaration, host | [53127519410](https://github.com/acaprino/daodan/actions/runs/53127519410) |
| 10 | [GaiZhenbiao/ChuanhuChatGPT](https://github.com/GaiZhenbiao/ChuanhuChatGPT/blob/2c7d5304c215520dbc6077f185fc45d8e0c8d919/modules/shared.py#L46) | partial | incomplete | Import incomplete, host missing | [53127525050](https://github.com/acaprino/daodan/actions/runs/53127525050) |
| 11 | [musbabaff/musbabaff.com](https://github.com/musbabaff/musbabaff.com/blob/e92f1cc20c057516717493fe9fb1bfaa7742765a/src/app/api/discussions/create/route.ts#L150) | fresh | complete | Key, Import and declaration, open | [53127530884](https://github.com/acaprino/daodan/actions/runs/53127530884) |
| 12 | [MateusSantos14/GenericRAG](https://github.com/MateusSantos14/GenericRAG/blob/58d68120369d13ac265abfc223e469d8760c45b8/app.py#L7) | partial | complete | Import and declaration, host | [53127525050](https://github.com/acaprino/daodan/actions/runs/53127525050) |
| 13 | [fruitsbat/radio](https://github.com/fruitsbat/radio/blob/4ad50480eddcd7e81ced873dc7dc5acf48aa29d5/scripts/audioPlayer.ts#L19) | missing | unmeasured | Required index missing | [53127536280](https://github.com/acaprino/daodan/actions/runs/53127536280) |
| 14 | [Juno-Agency/juno-website](https://github.com/Juno-Agency/juno-website/blob/2e13cbab6dcc18d5d44603adc024eda05762adac/frontend/src/app/seo/seo.ts#L3) | partial | complete | Import and declaration, host | [53127536280](https://github.com/acaprino/daodan/actions/runs/53127536280) |
| 15 | [elearningplugins/briansjobsearch-mcp](https://github.com/elearningplugins/briansjobsearch-mcp/blob/743955d29245bd413e213444014face64d846277/scripts/bench-missed-jobs-v2.mjs#L103) | partial | incomplete | 0/2 calls | [53127541993](https://github.com/acaprino/daodan/actions/runs/53127541993) |
| 16 | [joeseesun/qiaomu-ppt](https://github.com/joeseesun/qiaomu-ppt/blob/b9b3c1729ba2eb3cc578b499fabafa9235e43045/scripts/topic_research.py#L170) | fresh | incomplete | 1/2 calls | [53127548840](https://github.com/acaprino/daodan/actions/runs/53127548840) |
| 17 | [jphacks/os_2519](https://github.com/jphacks/os_2519/blob/8a81eda6dd385b551b1bce9e8d27eb4972ab6841/createcontents.py#L42) | fresh | complete | 1/1 calls | [53127555665](https://github.com/acaprino/daodan/actions/runs/53127555665) |
| 18 | [Vyenkor/Wiki2Markdown](https://github.com/Vyenkor/Wiki2Markdown/blob/332c3c0704cce1c5189ac18086042d1ac21aca8a/wiki2markdown.py#L138) | fresh | complete | 2/2 calls | [53127548840](https://github.com/acaprino/daodan/actions/runs/53127548840) |
| 19 | [azaky/wikigame](https://github.com/azaky/wikigame/blob/3fa24b67f63e92dc5b8646b26cbff2e33e802c65/extension/src/content_script/util.js#L94) | fresh | complete | 1/1 calls | [53127519410](https://github.com/acaprino/daodan/actions/runs/53127519410) |
| 20 | [jandiorio/restconf_python_demo](https://github.com/jandiorio/restconf_python_demo/blob/1fbc143156ea19d6fdc6ef2ee0f97b01be2b3458/restconf_api.py#L74) | fresh | complete | 3/3 calls | [53127555665](https://github.com/acaprino/daodan/actions/runs/53127555665) |
| 21 | [Vanatoa23/SecondBrain](https://github.com/Vanatoa23/SecondBrain/blob/e0983f6d29a348cfa88392be7c796e9ba50061ee/pipeline/github_import.py#L42) | timeout | unmeasured | Step 5 timed out twice | [53132064889](https://github.com/acaprino/daodan/actions/runs/53132064889) |
| 22 | [trotto/go-links](https://github.com/trotto/go-links/blob/e25bc6a542674692c4b5eb2f276aba081b8fb672/frontend/hooks/trotto.ts#L18) | timeout | unmeasured | Step 5 timed out twice | [53132038257](https://github.com/acaprino/daodan/actions/runs/53132038257) |
| 23 | [Adriz1611/Game-Essentials-main](https://github.com/Adriz1611/Game-Essentials-main/blob/a954cd8d78c4d23d99e4e5dc2e3153f4d6c818c0/src/lib/apollo-client.js#L19) | fresh | complete | Key, open | [53127541993](https://github.com/acaprino/daodan/actions/runs/53127541993) |
| 24 | [TorstenChandler/capstone_project](https://github.com/TorstenChandler/capstone_project/blob/1242919c81d7ae2e58b920a1a0dc4224cd0be0cb/actions/app/dependencies.py#L21) | timeout | unmeasured | Step 5 timed out twice | [53132075633](https://github.com/acaprino/daodan/actions/runs/53132075633) |
| 25 | [PaleBloodq/test_QA_1](https://github.com/PaleBloodq/test_QA_1/blob/eb029679780f6d4b551fd2a17e65f28d00254c0f/tg_bot/bootstrap.py#L48) | partial | complete | Key, open | [53132070339](https://github.com/acaprino/daodan/actions/runs/53132070339) |
| 26 | [dtonon/oracolo](https://github.com/dtonon/oracolo/blob/e3b5af69c03972b3d6b70d635acec3f3734ad92d/src/utils.ts#L108) | fresh | complete | open | [53127530884](https://github.com/acaprino/daodan/actions/runs/53127530884) |
| 27 | [defnull/fediwall](https://github.com/defnull/fediwall/blob/b55d81c56a3c0f2e2cc44206f3a0d7cd139d646a/src/sources.ts#L167) | fresh | complete | open | [53132043897](https://github.com/acaprino/daodan/actions/runs/53132043897) |
| 28 | [TextsHQ/platform-meta](https://github.com/TextsHQ/platform-meta/blob/ae9c68e380becd06b58081c9e39abf353bc36fc7/src/socket.ts#L77) | fresh | complete | open | [53132081176](https://github.com/acaprino/daodan/actions/runs/53132081176) |
| 29 | [tiged/tiged](https://github.com/tiged/tiged/blob/6a74f374f47e38138139bd55fbfc9a8da1cfd1f4/src/utils.ts#L601) | fresh | complete | open | [53127576900](https://github.com/acaprino/daodan/actions/runs/53127576900) |
| 30 | [FreeFeed/freefeed-react-client](https://github.com/FreeFeed/freefeed-react-client/blob/5747ca8dabf9ea00c1cd3a34b88c1a0c2de6c952/src/components/link-preview/wikipedia.jsx#L33) | fresh | complete | open | [53127576900](https://github.com/acaprino/daodan/actions/runs/53127576900) |
