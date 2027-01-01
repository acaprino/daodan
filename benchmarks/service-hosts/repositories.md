# Step 8 with complete repositories

## Decision before selection

**Example.** A Compose file declares a public host for the shop. The checkout service
reads the key in another file. A trace from the checkout handler should show the read,
the right service and the host, with both source locations. A caller in another module
can also pass a region to a helper. An input-dependent region leaves the host open.

Select nine new public GitHub repositories with different owners. Take three cases
per mechanism, covering Python and the JavaScript family. Search by API syntax and
configuration names, then review the source manually. Prefer small repositories with
one main language and simple dependency graphs. Keep whole pinned Git checkouts.
Exclude forks, copies, submodules, links, vendored examples, ambiguous expectations,
secret values and repositories named in the previous search results available here
or in Daodan's versioned examples, documentation, tests or benchmarks. This cannot
rule out unrecorded trials or all renames. This is a challenge set, not a random sample.

1. **Deployment.** Require the public key in source, a corresponding explicit
   service environment assignment in Compose and a fixed host for that service.
   Record the read, configuration file, line and unit. Do not select a deployment
   based only on a matching name.
2. **Imported configuration.** Require the original declaration or environment
   read in a separate module. A public key alone supplies no host. A fixed domain
   must match the value and the declaration's location.
3. **Cross-file calls.** Require the exact direct edge from the reviewed caller
   and the address in the trace, with the supplied host, or no fixed answer for
   dynamic input. Include both known and unknown arguments across the group.
   Check that the helper has no unconditional host.

Commit expectations, pins, scorer and product before the first full-project run.
Use GitHub Actions and Kiri only, without AI, application commands or Step 7.
No prepared answers in the graph and no edits to a checkout. Count each repository
once. Require a verified revision, an index and the published Step 8 cache.
An unavailable prerequisite is unmeasured and remains in the denominator.
Count missing candidates, links and proof separately from wrong hosts or provenance.
An absent address or edge cannot earn credit for abstaining. Report partial evidence.
Freeze the cohort and reader during measurement, with no case replacement.
Retry only individual infrastructure failures at the same revision. Report the first
measurement independently of later regression checks. No static result proves traffic.

## Frozen sample

The [criteria](https://github.com/acaprino/daodan/commit/be3456d75) precede the
[labels](https://github.com/acaprino/daodan/commit/119b5be32). The [manifest](repositories.json)
records GitHub repository and owner IDs, full commits, two blob IDs per project, the number
of regular files and the reason for each judgement. We screened names against prior searches,
the tree at `b93f2fdaa` and its history in benchmarks, examples, tests and docs. We checked
the nine address blobs against local Git history. Code search and manual review favour small
public projects with visible patterns. The numbers below concern the reviewed sites only.

| # | Address and line | Other file and lines | Files | Expected evidence |
|---|---|---|---:|---|
| 1 | [hungnguyen0508/FSDS · 6](https://github.com/hungnguyen0508/FSDS/blob/44c4b3bb088b339cd13d26448bd4db307683de03/frontend/fe_team.py#L6) | [docker-compose.yml · 44](https://github.com/hungnguyen0508/FSDS/blob/44c4b3bb088b339cd13d26448bd4db307683de03/docker-compose.yml#L44) | 76 | `backend_host` → frontend / backend |
| 2 | [Camillox2/Prova-DevOps · 18](https://github.com/Camillox2/Prova-DevOps/blob/21f1cb4c5b7fa0139cb2228b6fde3fbb99f5b485/orders/app.py#L18) | [docker-compose.yml · 21](https://github.com/Camillox2/Prova-DevOps/blob/21f1cb4c5b7fa0139cb2228b6fde3fbb99f5b485/docker-compose.yml#L21) | 11 | `PRODUCTS_API_HOST` → orders / products |
| 3 | [sahtiwk/Task-App · 13](https://github.com/sahtiwk/Task-App/blob/4c6b6e1e3794488eb206298fc30ad4bcfd68ac3f/frontend/vite.config.ts#L13) | [docker-compose.yml · 30](https://github.com/sahtiwk/Task-App/blob/4c6b6e1e3794488eb206298fc30ad4bcfd68ac3f/docker-compose.yml#L30) | 58 | `BACKEND_HOST` → ui / backend |
| 4 | [mattsroufe/esp32_rc_cars · 36](https://github.com/mattsroufe/esp32_rc_cars/blob/cb953b081f9b259d63b6efb554615b8a5a15cdae/web_socket_server/app.py#L36) | [web_socket_server/config.py · 5](https://github.com/mattsroufe/esp32_rc_cars/blob/cb953b081f9b259d63b6efb554615b8a5a15cdae/web_socket_server/config.py#L5) | 27 | `HOST` → open |
| 5 | [viduycheung/ticktick-obsidian · 19](https://github.com/viduycheung/ticktick-obsidian/blob/d39c652532b31effc296e51a51fe2ea75436dac4/main.ts#L19) | [config.ts · 1](https://github.com/viduycheung/ticktick-obsidian/blob/d39c652532b31effc296e51a51fe2ea75436dac4/config.ts#L1) | 18 | ticktick.com |
| 6 | [doinel1a/astro-vanilla-ts · 11](https://github.com/doinel1a/astro-vanilla-ts/blob/8257c8918216844c0af5f71c317b5569f7875efd/astro.config.mjs#L11) | [_config.ts · 1](https://github.com/doinel1a/astro-vanilla-ts/blob/8257c8918216844c0af5f71c317b5569f7875efd/_config.ts#L1) | 43 | astro-vanilla-ts.d1a.app |
| 7 | [Touiku411/wikigame · 31](https://github.com/Touiku411/wikigame/blob/b28bbe8f9e79d91d8bf3c5f4b8ec3ac392c292e6/server/crawler.py#L31) | [server/server.py · 88, 89, 124, 125](https://github.com/Touiku411/wikigame/blob/b28bbe8f9e79d91d8bf3c5f4b8ec3ac392c292e6/server/server.py#L88) | 12 | en.wikipedia.org |
| 8 | [boyney123/eventbridge-lens · 6](https://github.com/boyney123/eventbridge-lens/blob/146abafff7a9634177420b69ea3e63e378c42cec/src/utilities/aws/url-generator.ts#L6) | [src/commands/explorer-aws-open-in-console.ts · 15](https://github.com/boyney123/eventbridge-lens/blob/146abafff7a9634177420b69ea3e63e378c42cec/src/commands/explorer-aws-open-in-console.ts#L15) | 144 | open |
| 9 | [kernel-community/services · 13](https://github.com/kernel-community/services/blob/12e3f9f2367386635143711de7f098431c8e7a78/packages/common/src/utils/urls.js#L13) | [packages/wallet/src/views/Portal.jsx · 27](https://github.com/kernel-community/services/blob/12e3f9f2367386635143711de7f098431c8e7a78/packages/wallet/src/views/Portal.jsx#L27) | 490 | open |

In 2, the default equals the deployment value. Require the exact service and assignment.
In 3, column 43 (zero-based bytes) identifies the first template on a line with a fallback.
In 4, the address appears in a startup message. In 7, two handlers each call the same
helper twice. In 8 a parsed region depends on the argument. In 9 the caller fixes one
part of the name but a deployment setting controls the prefix.

## Replay

Use **Real containers on Windows** with `host_context=off`, `stack_case=off` and a single
pytest selector such as `benchmarks/service-hosts/repositories.py::test_repository[4]`.
For the scoring controls use `benchmarks/service-hosts/repositories.py::test_scoring`.
Every checkout starts detached with hooks disabled and LFS smudging off. Check the revision,
tracked file count, two Git objects and final checkout status. Use the regular reader and
module discovery, index the whole snapshot and require fresh indices for the labelled source
languages. Keep unrelated language failures visible. Check the inventory digest and read
the published cache. The address and graph steps run in fast mode. Skip Step 7 entirely.
The scorer consults the expected labels only after assembly.

`TREE` reports the pin and file count. `INDEX` and `ASSEMBLY` report analysis coverage.
`COVER` reports the inventory digest and site counts. `WHOLE` is the result for that case.
A green job can still have an incomplete answer. Missing evidence is a measured gap.
An incorrect attribution fails the job. A missing prerequisite leaves the project unmeasured.

### Separate diagnostic for partial indices

The original prerequisite blocked Step 8 in case 8. The engine can still publish a
usable partial index. For a blocked case only, explicitly select a single
`benchmarks/service-hosts/repositories.py::test_partial_index[8]` (substitute its number).
Require a published index, permit `partial` and record gap kinds. Reuse the frozen labels,
reader, checkout, scoring and trace checks. `DIAGNOSTIC` results never contribute to
`WHOLE`, even if a subsequent restore succeeds. Keep the original result in the denominator.

After two missing stores in case 1, check the fallback separately with
`benchmarks/service-hosts/repositories.py::test_without_index[1]`. Step 8 accepts
missing edges. On a new checkout omit Step 5, run discovery and assembly, and check
whether the address survives without inventing a key or host. The `NO_INDEX` control
uses the branch after the Mercury update in `289a1a3b6`. It cannot earn credit.

## First measurement · 31 December 2026

The six Windows runs at [`5e506dc2b`](https://github.com/acaprino/daodan/commit/5e506dc2b)
checked 879 tracked files across nine commits. The file count is the size of the input.
Daodan still applies its own inventory criteria and reports uncovered formats. The
[scorer checks](https://github.com/acaprino/daodan/actions/runs/53032209386) passed
before the first run. That job also found a bug in the Python reader on a separate fixture,
corrected before this measurement. All assembled graphs have gaps. No project was started,
no model supplied evidence and no traffic was observed.

| # | Run | First result | Evidence at the reviewed site |
|---|---|---|---|
| 1 | [FSDS](https://github.com/acaprino/daodan/actions/runs/53033196506) | Unmeasured | Python index missing from the store despite the indexer's success message and exit code 0. |
| 2 | [Prova-DevOps](https://github.com/acaprino/daodan/actions/runs/53033196506) | Complete | Key read and one exact assignment including the unit, host and line. |
| 3 | [Task-App](https://github.com/acaprino/daodan/actions/runs/53033185115) | Unmeasured | Partial TypeScript index. |
| 4 | [esp32_rc_cars](https://github.com/acaprino/daodan/actions/runs/53033201870) | Incomplete | Host open. No key or declaration from the other module. |
| 5 | [ticktick-obsidian](https://github.com/acaprino/daodan/actions/runs/53033207209) | Incomplete | Neither imported declaration nor domain recovered. |
| 6 | [astro-vanilla-ts](https://github.com/acaprino/daodan/actions/runs/53033207209) | Incomplete | Named export and domain missing. |
| 7 | [wikigame](https://github.com/acaprino/daodan/actions/runs/53033201870) | Complete | All four direct edges, traces and conditional hosts matched. The helper has no fixed host. |
| 8 | [eventbridge-lens](https://github.com/acaprino/daodan/actions/runs/53033213055) | Unmeasured | Partial TypeScript index. |
| 9 | [services](https://github.com/acaprino/daodan/actions/runs/53033190816) | Unmeasured | Partial JavaScript index. |

**Two of nine complete, three incomplete, four unmeasured.** All five measured sites
had an address row. None had a wrong host or provenance at the reviewed locations.
The three imported settings were all missed, including the public environment key.
The only measured caller project supplied four calls to the same helper. Those calls
are correlated. These counts cannot estimate the success rate on arbitrary repositories.

### Additional evidence

No reader, labels, pins or scoring rules changed in these checks. The diagnostic
selector was added at `2f1d2d44b` after the first run of case 8 stopped before assembly.

- [1 · FSDS, individual retry](https://github.com/acaprino/daodan/actions/runs/53034633341)
  at the original `5e506dc2b` again ended with `missing_store`. The indexer reported a
  successful write and exit code 0. No usable Python index reached Step 8. The log also
  reports missing wheels. A causal connection is unproven. In the
  [separate unindexed control](https://github.com/acaprino/daodan/actions/runs/53035548596)
  at `ab76f00ac`, the published graph retained the address. It supplied no key, deployment
  or fixed destination.
- [3 · Task-App](https://github.com/acaprino/daodan/actions/runs/53034709073) reported
  restore and dependency check gaps. The address survived, without a key or deployment.
- [8 · eventbridge-lens](https://github.com/acaprino/daodan/actions/runs/53034251782)
  retained an incomplete index with toolchain and dependency check gaps. The one direct edge
  and trace were present. The host correctly remained open for a runtime ARN.
- [9 · services](https://github.com/acaprino/daodan/actions/runs/53035122005) reported a
  restore gap. The trace followed the direct call while the environment-dependent prefix
  left the host unresolved.

Across the five original measurements and four separate controls, each reviewed
address appeared in a published graph. This establishes string coverage at nine sites.
It does not establish that the address was used or that all addresses in a tree were
read. The next independent check should target imported bindings, especially aliasing,
re-exports, multiple possible declarations and shadowing. Keep these nine cases for
regression checks only.

## Regression after Step 8 cross-file consolidation · 31 December 2026

At [`f38dcef96`](https://github.com/acaprino/daodan/commit/f38dcef96) and
[`7a66b788a`](https://github.com/acaprino/daodan/commit/7a66b788a) (frozen labels, pins and scorer unchanged):

- **Main run (`WHOLE`, 9 repositories):** [53047144872](https://github.com/acaprino/daodan/actions/runs/53047144872) —
  **5 of 5 measurable complete** (up from 2 of 5), **0 incomplete**, **0 wrong attributions**, **4 unmeasured** (same 4 upstream/index blocks).
  All three imported configuration cases (`#4 esp32_rc_cars`, `#5 ticktick-obsidian`, `#6 astro-vanilla-ts`) moved from `incomplete` to `complete` (`3/3`, up from `0/3`), while `#2 Prova-DevOps` and `#7 wikigame` stayed `complete`.
- **Partial-index diagnostics (`DIAGNOSTIC`, `#3`, `#8`, `#9`):**
  [53047409045](https://github.com/acaprino/daodan/actions/runs/53047409045) moved `#3 Task-App` from
  `{'read': False, 'profiles': 0}` to `{'read': True, 'profiles': 0}` (dynamic port + Compose list syntax) and kept `#8` and `#9` `complete`.
  After adding unique nearest Compose build-context specificity with an ancestor-conflict guard (`7a66b788a`),
  [53053279934](https://github.com/acaprino/daodan/actions/runs/53053279934) verified **`DIAGNOSTIC 3 complete {'read': True, 'profiles': 1}`** (`3/3` partial-index controls complete) and surfaced the exact root cause of `#1 FSDS`:
  `scip-python output withheld: out/index.scip holds the value of .env:POSTGRES_USER, which Daodan keeps nowhere: the output is not kept`.
- **Independent 30-repository validation cohort:** recorded separately in [`validation30.md`](validation30.md).
