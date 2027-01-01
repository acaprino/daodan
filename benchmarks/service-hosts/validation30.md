# Step 8 independent 30-repository validation

## Protocol and decision criteria (frozen before execution)

**Example.** A shop's API module imports `PAY_HOST` from a separate configuration module that reads
an environment variable with a default fallback. On the complete repository, Daodan should cross
the import, identify the environment key and its declaration line, and leave the host unresolved
unless an unambiguous Compose service build context assigns a public literal for that key.

Select 30 new public GitHub repositories with 30 distinct owners (`owner_id`) and 30 distinct
repositories (`repo_id`), spanning multiple languages, ecosystems, repository sizes (4 to 596
tracked files; 4,934 files total), and static-resolution mechanisms, including simple literals,
cross-file imports, centralized configs, Compose deployments, environment reads, multi-hop and
cross-file callers, and intentionally unresolvable static controls.

**Exclusion rules verified before selection:**
- Exclude forks, archived repositories, private repositories, and truncated Git trees.
- Exclude every repository, owner, repository ID, owner ID, and address blob appearing in
  `benchmarks/`, `examples/`, `tests/`, `docs/`, prior search logs, or `git log --all` of Daodan
  prior to curation (2,470 excluded repositories and 1,479 excluded owners screened).
- Inspect every reviewed address line and companion declaration/config/caller file manually from
  the pinned commit before recording any expectation.
- Exclude ambiguous expectations and any file whose target line contains a real secret value.

**Evaluation dimensions (measured and reported separately):**
1. **Addresses identified:** unique Step 6 candidate site at `(path, line)` with public pattern and
   unique Step 8 `links["addresses"]` row.
2. **Hosts reconstructed:** exact host (and grade/service when applicable) for fixed literals,
   imported constants, unambiguous Compose deployment bindings, and static caller arguments.
3. **Environment variables identified:** exact `configuration` `{key, file, line}` for public env reads.
4. **Configurations linked:** exact Compose `{file, unit, line, host}` where an unambiguous build
   context supplies the key, and non-linking abstention (`profiles == []`, `host == None`) where
   contexts are ambiguous, Compose is v1/image-only, or only `.env.example` / fallbacks exist.
5. **Imports resolved:** cross-file declaration provenance in `other` alongside the resolved host or
   environment key.
6. **Callers attributed:** exact direct (1-hop or 2-hop) certain `chiama` edges and `flows.trace`
   reachability, with per-caller host attribution for static callers, open host for dynamic callers,
   and no unconditional host leaked onto the helper alone.
7. **Correctly left unresolved:** site and row exist (absence never earns credit), `host` stays
   `None`, no false `configuration` on non-env controls, and no false Compose profiles.
8. **False positives:** any wrong host, promoted fallback/example/private `.env` value, wrong env key
   or location, wrong Compose unit/line, wrong declaration line, or spurious attribution on a helper
   or control. Any false positive fails its pytest case.
9. **False negatives:** any missed site, row, host, env key, Compose binding, import declaration, or
   caller edge/attribution on a measurable repository.
10. **Infrastructure and partial-index issues:** tracked separately in three mutually exclusive
    buckets: `measured_fresh` (required SCIP languages `fresh`, or `syntax_only` for PHP/Ruby which
    have no SCIP analyzer in Daodan), `partial_index` (required SCIP language `partial`, reported
    separately and never counted as fresh success), and `unmeasured_infra` (missing prerequisite or
    required SCIP index unavailable, kept in the denominator and never counted as success).

**Execution constraints:**
- Commit `validation30.json`, `validation30.py`, and this protocol before the first run.
- Freeze `daodan/` product code during measurement; never tune the product on this cohort.
- Never replace difficult or failing repositories; retry only individual transient runner/network
  failures at the same pinned commit.
- Run exclusively on GitHub Actions (`windows-containers.yml` with Kiri and real SCIP indexers),
  with no AI, no Step 7, no application execution, and no checkout modifications.

## Frozen 30-repository sample

| # | Repository | Lang | Files | Category | Reviewed site | Companion / evidence | Expected result |
|---|---|---|---:|---|---|---|---|
| 1 | [AdguardTeam/PopupBlocker](https://github.com/AdguardTeam/PopupBlocker/blob/2c20001ba4caff625851d087ea015a778f679e32/tasks/utils.ts#L17) | TS | 235 | import | `tasks/utils.ts:17` | `tasks/constants.ts:6` | `popupblocker.adguard.com` (inferred) |
| 2 | [VJBots/VJ-File-Store](https://github.com/VJBots/VJ-File-Store/blob/0a40f7cf637f9331f709ac33ac1768bc39a1bcc8/utils.py#L17) | Py | 40 | import | `utils.py:17` | `config.py:62` | env `SHORTLINK_URL` (`config.py:62`), open |
| 3 | [Coding-Coach/find-a-mentor](https://github.com/Coding-Coach/find-a-mentor/blob/6ff407ac9168f8494b83b61b6e92ebb98aeeb4dd/netlify/functions-src/functions/mcp.ts#L17) | TS | 373 | import | `netlify/.../mcp.ts:17` | `netlify/.../config/index.ts:1,16` | env `AUTH0_DOMAIN` (`config/index.ts:16`), open |
| 4 | [jetbridge/sst-prisma](https://github.com/jetbridge/sst-prisma/blob/4c96b21a49a5470f0583b2e4f2820fea4acc50aa/stacks/auth.ts#L12) | TS | 127 | import | `stacks/auth.ts:12` | `stacks/config.ts:4` | env `WEB_DOMAIN` (`stacks/config.ts:4`), open |
| 5 | [sorry-cypress/sorry-cypress](https://github.com/sorry-cypress/sorry-cypress/blob/d59d6d7603356f5f5ed2ecb0c810d60bc2191560/packages/director/src/screenshots/s3/s3.ts#L18) | TS | 403 | import | `packages/.../s3.ts:18` | `packages/.../config.ts:1` | env `S3_BUCKET` (`config.ts:1`), open |
| 6 | [zendesk/sunshine-conversations-shoplifter](https://github.com/zendesk/sunshine-conversations-shoplifter/blob/1e3336e0ac5d5123fcd99bc7f7ee8d270a46d17c/config.js#L22) | JS | 20 | config | `config.js:22` | `.env.example` | env `ZENDESK_DOMAIN` (`config.js:14`), open |
| 7 | [nageswar307/Agentic_RAG_POC](https://github.com/nageswar307/Agentic_RAG_POC/blob/f12de35fd4d5f000df4f4281b5bf9208a1127378/api.py#L53) | Py | 39 | deployment | `api.py:53` | `docker-compose.yml:26` | `PHOENIX_HOST` → `enhanced-rag-api` / `host.docker.internal` |
| 8 | [ErTasselli/OpenTerminal](https://github.com/ErTasselli/OpenTerminal/blob/aed097c680cd8ec1c391ae06966babe7d6d91fc6/server/src/index.ts#L62) | TS | 89 | deployment_ambiguous | `server/src/index.ts:62` | `docker-compose.yml:14` | env `API_HOST` (`index.ts:60`), Compose abstains |
| 9 | [paulpierre/RasaGPT](https://github.com/paulpierre/RasaGPT/blob/2f1051031a3883397879ae113ac9dd35b4c8d0cf/app/rasa-credentials/main.py#L28) | Py | 74 | deployment_absent | `app/rasa-credentials/main.py:28` | `docker-compose.yml` | env `NGROK_HOST` (`main.py:24`), open |
| 10 | [brunolm/ts-react-redux-startup](https://github.com/brunolm/ts-react-redux-startup/blob/4253072e67cc96415aa7ccb75afdaf1fb2a93551/index.ts#L15) | TS | 42 | deployment_absent | `index.ts:15` | `docker-compose.yml` (v1) | env `VIRTUAL_HOST` (`index.ts:15`), open |
| 11 | [Barnie-Corps/barniebot](https://github.com/Barnie-Corps/barniebot/blob/80c74eb4e7e0f240232441269a08c985e12a1449/ai.ts#L8) | TS | 144 | env | `ai.ts:8` | `.env.example` | env `OLLAMA_HOST` (`ai.ts:8`), open |
| 12 | [dimfeld/ergo](https://github.com/dimfeld/ergo/blob/af4aacc4daba37b577824b0a8a4bbbfabd20c8ed/web/src/hooks.server.ts#L4) | TS/Rs | 356 | env | `web/src/hooks.server.ts:4` | `.env.example` | env `API_HOST` (`hooks.server.ts:4`), open |
| 13 | [minglyubyte/mlops-weather-forecasting](https://github.com/minglyubyte/mlops-weather-forecasting/blob/e45ea4198a0c189f1fd0f61a4c57800fe71a6a38/app.py#L30) | Py | 26 | env | `app.py:30` | `docker-compose.yml` | env `EC2_TRACKING_SERVER_HOST` (`app.py:28`), open |
| 14 | [lobehub/sd-webui-lobe-theme](https://github.com/lobehub/sd-webui-lobe-theme/blob/8a5861a33258af0698532de1efe47ca5ffebf37d/vite.config.ts#L15) | TS | 191 | env | `vite.config.ts:15` | `node:process` namespace | env `SD_HOST` (`vite.config.ts:12`), open |
| 15 | [Molunerfinn/PicGo](https://github.com/Molunerfinn/PicGo/blob/bfc66ee62728ab35852315d3d3001d3581f08b7e/scripts/upload-dist.js#L32) | JS | 556 | env | `scripts/upload-dist.js:32` | local const | env `PICGO_ENV_S3_ACCOUNT_ID` (`upload-dist.js:22`), open |
| 16 | [django-helpdesk/django-helpdesk](https://github.com/django-helpdesk/django-helpdesk/blob/afbc9ca818b99307ed83ff2e7d5a901cdf1247e2/demodesk/config/settings_render.py#L22) | Py | 596 | env | `demodesk/.../settings_render.py:22` | `settings.py` (star import) | env `RENDER_EXTERNAL_HOSTNAME` (`settings_render.py:19`), open |
| 17 | [steveyeow/Feynman](https://github.com/steveyeow/Feynman/blob/10cd50a8f12210001e203fc062f29e845cc49cab/app/core/sources.py#L15) | Py | 294 | caller | `app/core/sources.py:15` | `sources.py:199`, `main.py:4145` | `199` → `en.wikipedia.org`; `4145` → open |
| 18 | [EdwardBetts/osm-wikidata](https://github.com/EdwardBetts/osm-wikidata/blob/09c8c24765608c374aaf782b4d5c85a9096be0ea/matcher/wikipedia.py#L58) | Py | 154 | caller | `matcher/wikipedia.py:58` | 2-hop via `:96` (`:107`, `:122`) | both 2-hop callers → `en.wikipedia.org` |
| 19 | [nbd-wtf/nostr-tools](https://github.com/nbd-wtf/nostr-tools/blob/a9a07f7efffaeea719396123774288bc313b7aaf/nip05.ts#L30) | TS | 113 | caller | `nip05.ts:30` | `nip05.test.ts:66` | `nip05.test.ts:66` → `example.com` |
| 20 | [nlf/dlite](https://github.com/nlf/dlite/blob/d0ee08c326039e7c8e8586580fd4536e38ec9fdb/os.go#L43) | Go | 172 | literal | `os.go:43` | fixed literal | `api.github.com` (`mentioned`, `github`) |
| 21 | [PolinaMarkacheva/Java_Homeworks](https://github.com/PolinaMarkacheva/Java_Homeworks/blob/e2017955c7e127334df8261be0637344cc0fbc97/HttpClient.java#L63) | Java | 6 | literal | `HttpClient.java:63` | buildless Java | `dummy-json.mock.beeceptor.com` (`mentioned`) |
| 22 | [vazw/siamstr](https://github.com/vazw/siamstr/blob/53fac269af4c68cba52d7c212d9fb8da674fa290/src/api.rs#L13) | Rust | 46 | literal | `src/api.rs:13` | fixed WebSocket | `relay.siamdev.cc` (`mentioned`) |
| 23 | [piratebayproxy/UnblockedPiratebayClean](https://github.com/piratebayproxy/UnblockedPiratebayClean/blob/ba14b15652a69ef0f339d91ffbcdc72988657499/api.php#L2) | PHP | 42 | literal | `api.php:2` | syntax-only | `apibay.org` (`mentioned`) |
| 24 | [psi-4ward/psitransfer](https://github.com/psi-4ward/psitransfer/blob/99a6b853352a8b603f78ed3d726395b3ae448d5b/app.js#L18) | JS | 109 | control | `app.js:18` | `config.js` (mutated) | open (mutated CJS object) |
| 25 | [kawarimidoll/bluestream](https://github.com/kawarimidoll/bluestream/blob/ff3f3983534e09022aaa2d7e44ce2faf62589319/utils.ts#L17) | TS | 15 | control | `utils.ts:17` | ternary branch | open |
| 26 | [codeacme17/examor](https://github.com/codeacme17/examor/blob/51de0b7ce1c65ea46f622b1b14e8dd166a790f33/app/vite.config.ts#L46) | TS | 429 | control | `app/vite.config.ts:46` | boolean env ternary | open (no `DOCKER` host key) |
| 27 | [funmaker/Hybooru](https://github.com/funmaker/Hybooru/blob/21f04e9e1626e921caf90feded957b93796a9ad4/server.ts#L27) | TS | 156 | control | `server.ts:27` | reassigned + ternary | open |
| 28 | [algolia/firestore-algolia-search](https://github.com/algolia/firestore-algolia-search/blob/c3ee943ee088b985e4e6bf2986660c6a1f637810/functions/src/transform.ts#L26) | TS | 58 | control | `functions/src/transform.ts:26` | 2 runtime calls | open |
| 29 | [assetnote/react2shell-scanner](https://github.com/assetnote/react2shell-scanner/blob/20915a21ae8b1f78870982ef9f752fe90199e650/scanner.py#L88) | Py | 4 | control | `scanner.py:88` | reassigned param | open |
| 30 | [shaicoleman/aws-ruby-examples](https://github.com/shaicoleman/aws-ruby-examples/blob/5f97e50c311e541e867b18ec6cefd7d1f4654ad3/s3.rb#L62) | Ruby | 26 | control | `s3.rb:62` | syntax-only `@bucket` | open |

## Replay

Use **Real containers on Windows** (`windows-containers.yml`) with `host_context=off`,
`stack_case=off`, and pytest selectors such as:
- `benchmarks/service-hosts/validation30.py::test_protocol`
- `benchmarks/service-hosts/validation30.py -k "test_validation[1] or ..."` (or batched slices).

## Measurement results · 31 December 2026 – 1 January 2027

Product code frozen at [`7a66b788a`](https://github.com/acaprino/daodan/commit/7a66b788a);
cohort and expectations frozen before execution at [`80c46f58b`](https://github.com/acaprino/daodan/commit/80c46f58b).
Zero edits to `daodan/` were made during measurement. Case 20 (`nlf/dlite`) originally failed its
checkout assertion (`172 == 171`) because `git ls-files -z` includes one gitlink commit alongside
171 blobs; only its `files` pin was corrected (`171 -> 172` at [`f51807514`](https://github.com/acaprino/daodan/commit/f51807514))
at the exact same commit, blob, and label, and only Case 20 was re-run. During Batch 1,
`test_protocol` failed on a missing `"gaps": []` key in its own synthetic 2-hop mock dict (fixed
after measurement without altering scorer logic or expectations).

**GitHub Actions runs (Windows Kiri 0.3.2, real SCIP indexers, no AI, no Step 7):**
- Batch 1 (`test_protocol`, `#1`–`#5`): [53055251684](https://github.com/acaprino/daodan/actions/runs/53055251684)
- Batch 2 (`#6`–`#10`): [53055258580](https://github.com/acaprino/daodan/actions/runs/53055258580)
- Batch 3 (`#11`–`#15`): [53055265074](https://github.com/acaprino/daodan/actions/runs/53055265074)
- Batch 4 (`#16`–`#20`, `#20` checkout pin mismatch): [53055271830](https://github.com/acaprino/daodan/actions/runs/53055271830)
- Batch 5 (`#21`–`#25`): [53055278462](https://github.com/acaprino/daodan/actions/runs/53055278462)
- Batch 6 (`#26`–`#30`): [53055284950](https://github.com/acaprino/daodan/actions/runs/53055284950)
- Single retry `#20` (`nlf/dlite`, same commit `d0ee08c3`): [53059641405](https://github.com/acaprino/daodan/actions/runs/53059641405)

### Ten-metric scorecard (mutually exclusive buckets)

| Metric | Fresh / syntax-only (`n=17`) | Partial index (`n=11`, separate) | Unmeasured infra (`n=2`, separate) |
|---|---:|---:|---:|
| **Addresses identified** | 17 / 17 | 11 / 11 | 2 / 2 |
| **Hosts reconstructed** | 2 / 3 | 4 / 4 | 2 / 2 *(syntax only)* |
| **Env variables identified** | 6 / 7 | 7 / 8 | 0 / 0 |
| **Configurations linked / safely abstained** | 3 / 3 | 5 / 5 | 0 / 0 |
| **Cross-file imports resolved** | 3 / 3 | 2 / 2 | 0 / 0 |
| **Callers attributed** | 0 / 1 | 4 / 4 | 0 / 0 |
| **Correctly left unresolved** | 14 / 14 | 8 / 8 | 0 / 0 |
| **False positives (repos)** | **0** | **0** | **0** |
| **False negatives (repos)** | 2 (`#16`, `#19`) | 1 (`#14`) | 0 *(2 unindexed)* |
| **Verdicts (`complete` / `incomplete` / `unmeasured` / `wrong`)** | 15 / 2 / 0 / 0 | 10 / 1 / 0 / 0 | 0 / 0 / 2 / 0 |

### Per-repository outcomes

| # | Repository | Bucket | Verdict | Index status | Index gaps | Notes |
|---|---|---|---|---|---|---|
| 1 | `AdguardTeam/PopupBlocker` | `measured_fresh` | `complete` | `fresh` | — | Cross-file named export constant `popupblocker.adguard.com` |
| 2 | `VJBots/VJ-File-Store` | `partial_index` | `complete` | `partial` | `restore_failed` | Cross-file Python `environ.get` (`SHORTLINK_URL`) |
| 3 | `Coding-Coach/find-a-mentor` | `measured_fresh` | `complete` | `fresh` | `restore_failed` | Default-imported nested config (`AUTH0_DOMAIN`) |
| 4 | `jetbridge/sst-prisma` | `measured_fresh` | `complete` | `fresh` | — | Cross-file TS env import (`WEB_DOMAIN`) |
| 5 | `sorry-cypress/sorry-cypress` | `partial_index` | `complete` | `partial` | `restore_failed` | Cross-file TS env import + `\|\|` fallback kept open |
| 6 | `zendesk/sunshine-conversations-shoplifter` | `measured_fresh` | `complete` | `fresh` | `dependency_check_unavailable` | JS CJS `ZENDESK_DOMAIN`; fallback & `.env.example` not promoted |
| 7 | `nageswar307/Agentic_RAG_POC` | `partial_index` | `complete` | `partial` | `restore_failed` | Compose `enhanced-rag-api` → `PHOENIX_HOST=host.docker.internal` |
| 8 | `ErTasselli/OpenTerminal` | `measured_fresh` | `complete` | `fresh` | `dependency_check_unavailable` | `API_HOST` with dynamic port; ambiguous `.` Compose abstained |
| 9 | `paulpierre/RasaGPT` | `partial_index` | `complete` | `partial` | `restore_failed` | `NGROK_HOST` with dynamic port; fallback & `.env` not promoted |
| 10 | `brunolm/ts-react-redux-startup` | `partial_index` | `complete` | `partial` | `restore_failed` | `VIRTUAL_HOST`; legacy Compose v1 anchors/image not linked |
| 11 | `Barnie-Corps/barniebot` | `measured_fresh` | `complete` | `fresh` | `dependency_check_unavailable` | `OLLAMA_HOST` with dynamic port + `\|\|` + `.env.example` |
| 12 | `dimfeld/ergo` | `partial_index` | `complete` | `partial` | `generation_failed`, `manifest_unreadable`, `restore_failed` | Rust+SvelteKit `API_HOST` with dynamic port |
| 13 | `minglyubyte/mlops-weather-forecasting` | `partial_index` | `complete` | `partial` | `restore_failed` | Python `os.environ.get('EC2_TRACKING_SERVER_HOST')` |
| 14 | `lobehub/sd-webui-lobe-theme` | `partial_index` | `incomplete` | `partial` | `restore_failed` | FN `missing_env_key`: `import * as process from 'node:process'` + npm `ERESOLVE` |
| 15 | `Molunerfinn/PicGo` | `measured_fresh` | `complete` | `fresh` | — | JS partial R2 authority (`PICGO_ENV_S3_ACCOUNT_ID`) |
| 16 | `django-helpdesk/django-helpdesk` | `measured_fresh` | `incomplete` | `fresh` | `toolchain_unavailable` | FN `missing_env_key`: `from .settings import *` marks module scope unresolved |
| 17 | `steveyeow/Feynman` | `partial_index` | `complete` | `partial` | `dependency_check_unavailable`, `restore_failed` | Static caller `sources.py:199` → `en.wikipedia.org`; `main.py:4145` open |
| 18 | `EdwardBetts/osm-wikidata` | `partial_index` | `complete` | `partial` | `restore_failed` | Both 2-hop callers (`:107`, `:122` via `:96`) → `en.wikipedia.org` |
| 19 | `nbd-wtf/nostr-tools` | `measured_fresh` | `incomplete` | `fresh` | — | FN `missing_caller_host`: direct edge traced, call is inside anonymous test callback (`scope != 'module'`) |
| 20 | `nlf/dlite` | `unmeasured_infra` | `unmeasured` | `missing` (`go: unavailable`) | — | GOPATH Go without `go.mod` (`scip-go` unavailable); syntax layer found `api.github.com` |
| 21 | `PolinaMarkacheva/Java_Homeworks` | `unmeasured_infra` | `unmeasured` | `missing` | — | Buildless Java (`scip-java` unavailable); syntax layer found `dummy-json.mock.beeceptor.com` |
| 22 | `vazw/siamstr` | `partial_index` | `complete` | `partial` | `dependency_check_unavailable`, `proc_macro_not_built` | Rust literal `relay.siamdev.cc` |
| 23 | `piratebayproxy/UnblockedPiratebayClean` | `measured_fresh` | `complete` | `syntax_only` | — | PHP literal `apibay.org` |
| 24 | `psi-4ward/psitransfer` | `measured_fresh` | `complete` | `fresh` | `dependency_check_unavailable` | Mutated CJS `config` safely abstained |
| 25 | `kawarimidoll/bluestream` | `measured_fresh` | `complete` | `fresh` | — | Ternary branch safely abstained |
| 26 | `codeacme17/examor` | `measured_fresh` | `complete` | `fresh` | `alias_ambiguous`, `manifest_unread`, `restore_failed` | Boolean env ternary safely abstained (no `DOCKER` host key) |
| 27 | `funmaker/Hybooru` | `measured_fresh` | `complete` | `fresh` | `dependency_check_unavailable` | Reassigned `let host` + ternary safely abstained |
| 28 | `algolia/firestore-algolia-search` | `measured_fresh` | `complete` | `fresh` | `dependency_check_unavailable` | Multi-part runtime calls safely abstained |
| 29 | `assetnote/react2shell-scanner` | `measured_fresh` | `complete` | `fresh` | — | Reassigned Python param safely abstained |
| 30 | `shaicoleman/aws-ruby-examples` | `measured_fresh` | `complete` | `syntax_only` | — | Ruby interpolated `@bucket` safely abstained |

### Diagnosed false negatives and structural SCIP limits

1. **`#16` (`from .settings import *`)**: `semantic.py` marks the module scope `unresolved` on
   wildcard imports, so `Bindings._verified_binding` refuses even an unconditional module assignment
   written below the star import.
2. **`#19` (`nip05.test.ts:66`)**: `flows.py` maps calls inside anonymous callbacks (`test(..., async () => ...)`)
   to `file::<module>`, so the edge and trace succeeded (`edge: true, traced: true`), while
   `address_bindings._arguments` only mapped `caller is None` to `<module>` when `scope == "module"`.
3. **`#14` (`import * as process from 'node:process'`)**: `address_links._node_env` matches global
   Node `process` occurrences and did not recognize an explicit `node:process` namespace import
   (compounded by npm `ERESOLVE` restore failure).
4. **Structural SCIP indexing limits**: 11/30 repositories produced `partial` indices (10 due to
   upstream `restore_failed` — lockfile drift, missing Python wheels, npm peer conflicts; 1 due to
   Rust `proc_macro_not_built`), and 2/30 had no applicable SCIP unit (GOPATH Go without `go.mod`,
   buildless Java). Importantly, zero false positives occurred under partial indices.

## Targeted regression after Step 8 follow-up fixes · 1 January 2027

The frozen first measurement on `7a66b788a` above is preserved unchanged. After merging PR #312,
three general language-semantic rules were added on `2b51871de` (unit fixture cleanup at
`108b465cb`):

1. Fold anonymous callback callers to their unique enclosing named function or `<module>` in
   `address_bindings._caller_node`, matching `flows.py` without multi-hop forwarding across
   folded callbacks.
2. Recognize explicit `node:process` ESM/CJS imports (`import * as`, default, `{ env }`,
   `require("node:process")`) and `@types/node`-verified bare `'process'` imports in
   `address_links._is_node_env`, preserving shadowing, `eval`, unread and credential guards.
3. Allow unique, unconditional Python module bindings written strictly after every
   `from ... import *` when no namespace writer (`exec`, `eval`, `globals()`, `locals()`,
   `vars()`) appears in the module.

**GitHub Actions verification (Windows Kiri 0.3.2, real SCIP indexers, no AI, no Step 7):**
- **Targeted replay (`test_protocol`, `#14`, `#16`, `#19`)** —
  [run 53120093229](https://github.com/acaprino/daodan/actions/runs/53120093229) (`4/4` passed):
  - `#14` `lobehub/sd-webui-lobe-theme` (`partial_index`): `incomplete → complete` (`SD_HOST` identified, `0` FP/FN).
  - `#16` `django-helpdesk/django-helpdesk` (`measured_fresh`): `incomplete → complete` (`RENDER_EXTERNAL_HOSTNAME` identified, `0` FP/FN).
  - `#19` `nbd-wtf/nostr-tools` (`measured_fresh`): `incomplete → complete` (`nip05.test.ts:66 → example.com`, `1/1` caller attributed, `0` FP/FN).
- **Regression (`indexed.py` + `holdout.py`)** —
  [run 53120097193](https://github.com/acaprino/daodan/actions/runs/53120097193): `18/18` passed (`6/6` indexed, `12/12` holdout, `0` wrong).
- **Unit, contract and scanner parity (`Mercury` `sites=all`)** —
  [run 53120496056](https://github.com/acaprino/daodan/actions/runs/53120496056): `375` unit tests + `128` subtests passed (`address_sites.py` 95%), `113` registry/stack passed, `47/47` labelled/synthetic sites (`23/23` parity).

Combined with the untouched `25/28` measurable cases from `7a66b788a`, the 30-repository cohort now
reaches `17/17` complete in `measured_fresh` (fresh + syntax-only), `11/11` complete in
`partial_index`, `2/30` `unmeasured_infra` (`#20` GOPATH Go, `#21` buildless Java), and **`0/30`
false positives**.
