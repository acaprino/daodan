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

## Measurement results

*Pending execution on the frozen product commit.*
