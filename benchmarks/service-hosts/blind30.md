# Step 8 · thirty new projects

## Protocol before labelling

**Example.** A shop uses a fixed payment host in one file. Another shop chooses its region
from an incoming request. A third has a helper called from three locations. Each shop gets
one primary result, even if a single helper accounts for several caller pairs.

Freeze Daodan at `206b4056b75f5c539984904980b67fff56cdc8e3`. Use the same single-file
snapshot and official indexers as the [previous sample](README.md#independent-step-8-sample).
This measures address evidence in that context. Full repository coverage, deployment
configuration outside the file, network activity and population accuracy are outside its scope.

- Use 30 public non-fork GitHub repositories with distinct owners. Take ten Python,
  ten TypeScript and ten JavaScript files, 350–20,000 bytes. Pin one unmodified source file
  by commit and Git blob per repository. Record the repository ID as well as its name.
- In each language take two sites in each category below. Use GitHub code search with
  `https` and terms for hosts, region, language, domains and environment reads. Select by
  source inspection alone. This is a purposive challenge set. Include syntax variants
  even where current support is doubtful. Avoid generated or vendored files, tests, copies,
  credentials, multiple addresses on the reviewed line and ambiguous ground truth.
- Exclude repositories already named in Daodan's versioned examples, tests, documentation
  and benchmarks, including earlier samples. Exclude source blobs already in local Git
  history. This does not cover unrecorded experiments or all repository renames.
- Record one primary expression per repository with its line and a short justification.
  For caller-dependent expressions enumerate every direct call in the file, including
  unknown inputs. Require distinct call lines. Only accept URL expressions with a fixed
  `://` and a public reviewable authority. Include variables in the path.
- Publish labels and the scorer in Git before the first measurement. During measurement
  freeze source, labels, scoring and reader. Never replace a project or tune on the results.
  Only infrastructure failures can be retried, individually, on the same revision.

| Category | Required evidence at the reviewed site |
|---|---|
| Literal | Exact written host and mention grade |
| Constant | Exact inferred host and location of its declaration |
| Environment | Public key and read location, no unconditional host |
| Caller | No unconditional host, exact conditional hosts for the specified direct calls, no answer on unknown inputs |
| Open | A real graph row without a fixed host when the input is unknown |

Use the Windows container workflow on GitHub Actions, with the model disabled, no
project commands and no Step 7. Require a verified blob, a fresh index in Kiri and a
readable cached Step 8 assembly. Score only the published graph and its traces.
One readable candidate and one graph row must agree on file, line and column.
If either is absent or ambiguous, count the project as missed even for a negative control.
An unavailable source, index or assembly is unmeasured and remains in the denominator of 30.
Report missing evidence, wrong host or provenance, unexpected attributions and correct
abstentions separately. Absence of a host alone cannot prove understanding of its cause.
Report every case, counts by language and category, and caller pairs separately.
Require all expected evidence and no wrong or extra answers for a complete match.
Keep the safety verdict (no false attribution) separate from the completeness score.

## Frozen inputs and replay

The [labels](blind30.json) list the expression, public proof and source rationale for
each project. The GitHub search used the recorded query, `language` and `size:350..20000`.
Rank is the one-based position in the retrieved page of 100 at selection time. Rankings
can change. `size_kib` is GitHub's repository size at selection, separate from the size of
the single file supplied to Daodan. Repository names were checked against the base tree
and historical changes in benchmarks, examples, tests and docs. Source blob IDs were
checked against `git rev-list --all --objects` before the labels entered the repository.

Use `windows-containers.yml` with `host_context=off`, `stack_case=off` and space-separated
pytest selectors under `tests`. For example, `benchmarks/service-hosts/blind30.py::test_blind30[17]`
selects one file. Include `benchmarks/service-hosts/blind30.py::test_protocol` and
`benchmarks/service-hosts/holdout.py::test_scoring` once for the controls.
Read `INDEX`, `ASSEMBLY` and `BLIND30` lines for every selector. The runner fails on
unsafe attributions. An incomplete result can still pass. The scorer logs grades and
coordinates. Kiri logs the hosts of its own downloads separately.

## Results on 31 December 2026

**29 of 30 matched all criteria.** Of the 24 projects requiring positive evidence,
23 matched. In the other six the correct result was to leave the host unknown.
Every reviewed expression reached the graph. No wrong host, wrong attribution or
extra caller was reported at those expressions. No case was omitted, replaced or retried.

The [protocol](https://github.com/acaprino/daodan/commit/764281ecb5bc9457fb986de9ad2619efa150e92e)
and [labels](https://github.com/acaprino/daodan/commit/9feab72e9c94b2afd027acc2a752f82b5d39847b)
preceded the [measurement commit](https://github.com/acaprino/daodan/commit/a7e5aa4e99f27c2b6d4655c2b1302703be060124).
All six runs used that same commit with the product unchanged. Each cell below counts
fully matched projects. The linked jobs give the raw results for the indicated case numbers.

| Language and runs | Literal | Constant | Environment | Caller | Open | Total |
|---|---:|---:|---:|---:|---:|---:|
| Python [1–5](https://github.com/acaprino/daodan/actions/runs/53023047722) · [6–10](https://github.com/acaprino/daodan/actions/runs/53023052102) | 2/2 | 2/2 | 1/2 | 2/2 | 2/2 | 9/10 |
| TypeScript [11–15](https://github.com/acaprino/daodan/actions/runs/53023056440) · [16–20](https://github.com/acaprino/daodan/actions/runs/53023060263) | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 10/10 |
| JavaScript [21–25](https://github.com/acaprino/daodan/actions/runs/53023063871) · [26–30](https://github.com/acaprino/daodan/actions/runs/53023067399) | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 10/10 |
| All | 6/6 | 6/6 | 5/6 | 6/6 | 6/6 | 29/30 |

**Example.** In case 17 one call specifies both the service and its region. Another
call takes the region from the input. The first trace recovered the expected host.
The second left it open. Neither supplies a universal host for the helper.

All 12 positive caller pairs matched. The two unknown inputs at 9 and 17 produced no
fixed host. Cases 27 and 28 account for seven of the 12 positives, including three
reserved `.invalid` names. Count these as address constructions only. Absence of a
wrong host on an unknown input could also reflect a missing binding.

**The omission.** Case 6 indexes Python's `os.environ` with the public key `AUTH0_DOMAIN`.
Its row correctly had no host but lacked the read and key. The [standard reader](../../daodan/core/flows.py#L687)
handles indexed calls such as `os.getenv` in case 5. A Python subscript has no such call.
The [property reader](../../daodan/core/address_links.py#L48) covers Node. This remains a
measured gap. Future changes should treat these 30 projects as regression data.

All 30 index runs were fresh in Kiri 0.3.2 using `scip-python@0.6.8` or
`scip-typescript@0.6.2` with `@types/node@26.6.12`. Index coverage was complete for
case 21 and lower-bound for the other 29. All assemblies were partial with
`model_not_run` and `not-observed`. Cases 12, 22 and 27 also reported `routes-not-joined`.
Both scoring controls passed. No project ran. The checks cannot establish whether
any connection took place or measure accuracy beyond the reviewed expressions.

### Results by project

| Case | Pinned file and reviewed line | Evidence in the graph or trace |
|---:|---|---|
| 1 | [AbdulRehman-18/m.o.n.d.a.y · 168](https://github.com/AbdulRehman-18/m.o.n.d.a.y/blob/6de643aa067e6c73494e6f690a1d58ea246dbcdb/web.py#L168) | Written host matched |
| 2 | [prosenjitkm/CSC510_M8 · 19](https://github.com/prosenjitkm/CSC510_M8/blob/de2976cda1fb8f3804864b43ab1534f6022ad1b6/geocoding.py#L19) | Written host matched |
| 3 | [kai648846760/xiaomiwallet · 168](https://github.com/kai648846760/xiaomiwallet/blob/bdaa61b443a0743fc031e8875e6f26a1c4a9a5e1/main.py#L168) | Host and declaration at 31 matched |
| 4 | [rririanto/shopee-inventory-bot · 31](https://github.com/rririanto/shopee-inventory-bot/blob/a62c3c0abb23ac2eeb6409d43de2e03a0153f927/start_bot.py#L31) | Host and declaration at 30 matched |
| 5 | [scaleapi/llm-engine · 24](https://github.com/scaleapi/llm-engine/blob/4254789b68af39b8d15aacf34641323cffbcc38e/model-engine/model_engine_server/common/io.py#L24) | Key and read at 24 matched |
| 6 | [nebari-dev/nebari · 21](https://github.com/nebari-dev/nebari/blob/1179c82c16f4e24983eeab349da4833d4fc6c181/src/_nebari/provider/oauth/auth0.py#L21) | **Missing key** at 21, no host assigned |
| 7 | [SpaceAbyss888/WISe · 35](https://github.com/SpaceAbyss888/WISe/blob/ea2e49025c4db2a8af409c2857d5146885b1af67/WISe.py#L35) | Exact at 79 |
| 8 | [Crown-Commercial-Service/digitalmarketplace-utils · 21](https://github.com/Crown-Commercial-Service/digitalmarketplace-utils/blob/0f38aca87f652a0d45adc9bf91da51d28a293a97/dmutils/env_helpers.py#L21) | Exact at 45 |
| 9 | [kiuyha/cloud-keep-alive · 10](https://github.com/kiuyha/cloud-keep-alive/blob/9e365b8303ed5d5e167bda3fc657bf5111a2138d/hf.py#L10) | No fixed host, no claim at 21 |
| 10 | [nabil-ak/mcfit-utilization-bot · 110](https://github.com/nabil-ak/mcfit-utilization-bot/blob/c02cc662c7e13f21d9ce3923e96e5aa17b28b21d/bot.py#L110) | No fixed host |
| 11 | [bokub/linky · 4](https://github.com/bokub/linky/blob/9d6bdbe817e717cbb0ebace0dec7f5df1321833a/lib/index.ts#L4) | Written host matched |
| 12 | [cixzhang/hush · 169](https://github.com/cixzhang/hush/blob/de71e0311f12b7dcd8b1e8db1b10e7953dfc86dd/src/tools.ts#L169) | Written host matched |
| 13 | [getmatterapp/obsidian-matter · 4](https://github.com/getmatterapp/obsidian-matter/blob/0636ae2166d9e77ac214fb8535980536db517b75/src/api.ts#L4) | Host and declaration at 3 matched |
| 14 | [andrewlwn77/google-trends-mcp · 152](https://github.com/andrewlwn77/google-trends-mcp/blob/fc8d2000cab478e5fdc0ddb2682d5c1454f2c567/src/index.ts#L152) | Host and declaration at 31 matched |
| 15 | [izwi-ai/izwi · 6](https://github.com/izwi-ai/izwi/blob/2196584edd8d4d3d46f1c36fffe46da33cfa1f56/vercel.ts#L6) | Key and read at 6 matched |
| 16 | [contentstack/compass-starter-app · 9](https://github.com/contentstack/compass-starter-app/blob/fed10d91d6b06e2fd221052bf9c5e09a0bb364c9/middleware.ts#L9) | Key and read at 9 matched |
| 17 | [nanobrowser/nanobrowser · 64](https://github.com/nanobrowser/nanobrowser/blob/9d0e02435cc1d309b4b94f126704d4693eff8af0/src/llm/providers.ts#L64) | Exact at 196, no claim at 208 |
| 18 | [metorial/metorial · 31](https://github.com/metorial/metorial/blob/a2795f7a8bb553dc0df2cf46e43479af1c4751c9/integrations/workato/src/lib/urls.ts#L31) | Exact at 35, 37 |
| 19 | [justjavac/openai-proxy · 9](https://github.com/justjavac/openai-proxy/blob/5c94e8ad661381ad235550bd620d84cc5779f5db/cloudflare.ts#L9) | No fixed host |
| 20 | [NewOrbit/targetprocess-rest-api · 150](https://github.com/NewOrbit/targetprocess-rest-api/blob/37b1ee3824eed0244487d220392384c1a8321327/index.ts#L150) | No fixed host |
| 21 | [bigcommerce/stencil-cli · 11](https://github.com/bigcommerce/stencil-cli/blob/517f5c22a7c1382486afa61182787a4f1b78118c/constants.js#L11) | Written host matched |
| 22 | [kenzic/mcp-ui-weather-widget · 3](https://github.com/kenzic/mcp-ui-weather-widget/blob/b698a6898baabc72c57b900d092476a1483efcae/utils.js#L3) | Written host matched |
| 23 | [avaturn/avaturn-threejs-example · 174](https://github.com/avaturn/avaturn-threejs-example/blob/07f646391a200be497d6bd453763b3ca07b32848/main.js#L174) | Host and declaration at 173 matched |
| 24 | [tencentyun/wafer-client-demo · 15](https://github.com/tencentyun/wafer-client-demo/blob/6b8207970ec8b124437d591e5ce3d9e2a00bf1ad/config.js#L15) | Host and declaration at 6 matched |
| 25 | [8bitkick/BBCMicroBot · 12](https://github.com/8bitkick/BBCMicroBot/blob/a74a25010f55aac98a87504d7fc1fb2bc0b3f818/hashtag.js#L12) | Key and read at 12 matched |
| 26 | [goca-se/Zendesk-Form-Integration · 134](https://github.com/goca-se/Zendesk-Form-Integration/blob/f527dfd3bebbe459b5635436848373d613c186a3/app.js#L134) | Key and read at 19 matched |
| 27 | [Kymie131/openportsgames · 128](https://github.com/Kymie131/openportsgames/blob/e1cf9b6c08bc96de96c1dde49d5ce2c9b18d2f48/scripts/import/enrich-games-pass2.cjs#L128) | Exact at 190, 191, 200, 209 |
| 28 | [tribgames/mixdog · 17](https://github.com/tribgames/mixdog/blob/2c5c37df48f1f13374839c52021732ec97599d27/apps/desktop/src/shared/core-src/runtime/shared/connector-catalog.mjs#L17) | Exact at 33, 41, 46 |
| 29 | [xsolla/buy-button-widget · 10](https://github.com/xsolla/buy-button-widget/blob/c61175698db70afb66ae83f702a0210b4db6bbdd/src/api.js#L10) | No fixed host |
| 30 | [tuanna-hsp/hexo-tag-wikipedia · 17](https://github.com/tuanna-hsp/hexo-tag-wikipedia/blob/08ce44eb36d7b13c87a54d99fd8aa526d6fd1546/index.js#L17) | No fixed host |
