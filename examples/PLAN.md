# Daodan Corpus Expansion Plan: 101 → 151 Command-Training Cases

> **Goal:** Add **50 diverse, zero-overlap real-world repositories** (any licence) under `D:/Projects/daodan/examples/` to grow the verified corpus from **101 to 151 cases** (currently **117 / 151 `.daodan` done**, **16 / 50** in this expansion), optimized as high-signal training data for identifying and synthesizing startup, prepare, build, test, and debug commands across modules, UI/GUI surfaces, workers, daemons, and backend services.

## 1. Resume Procedure for a New Session

Run this read-only check first to sync with live disk state (parses this `examples/PLAN.md` tracker directly, no dependency on external session files):

```powershell
@'
import pathlib, re

plan_text = pathlib.Path(r'D:\Projects\daodan\examples\PLAN.md').read_text(encoding='utf-8')
rows = re.findall(r'^\| (\d+) \| `([^`]+)` \| `([^`]+)` \| `([0-9a-f]{40})` \|', plan_text, re.M)
ex = pathlib.Path(r'D:\Projects\daodan\examples')
chk = pathlib.Path(r'D:\Projects\daodan-cases')

done = [s for _, s, _, _ in rows if (ex / s / f'{s}.daodan').is_file()]
print(f'Done in PLAN.md: {len(done)} / {len(rows)} (Corpus .daodan: {len(list(ex.glob("*/*.daodan")))} / 151)')
for num, s, full, commit in rows:
    if (ex / s / f'{s}.daodan').is_file():
        continue
    files = sorted(f.name for f in (ex / s).iterdir()) if (ex / s).is_dir() else []
    c = (chk / f'{s}-{commit[:8]}-git').is_dir()
    print(f'{int(num):2}. {s:26} cloned={str(c):5} files={len(files)} {files} ({full} @ {commit[:8]})')
'@ | & D:\Projects\daodan\.venv\Scripts\python.exe -
```

- **Cases with `files=5` (`commands/expected/graph/source/system.json`) and no `.daodan`:** ensure checkout is cloned, run the 3 checkers, run an independent second reading (`case-reviewer`) if not yet audited, then pack `.daodan` and delete the checkout.
- **Cases with `files=1..4`:** ensure checkout is cloned, finish authoring the missing JSON files (`case-author`), run the 3 checkers, run independent second reading (`case-reviewer`), pack `.daodan`, and delete checkout.
- **Cases with `cloned=False`:** clone safely in batches of 5, author, independently review, pack `.daodan`, and delete each checkout immediately after verifying `project_file.open_project`.

## 2. Reference Files & Environment

- **Workspace:** `D:/Projects/daodan`
- **Python interpreter:** `D:/Projects/daodan/.venv/Scripts/python.exe` (Python 3.14)
- **Temporary checkouts dir:** `D:/Projects/daodan-cases/<slug>-<commit[:8]>-git` (delete every checkout immediately after `.daodan` verification)
- **Repository briefs & docs:** inspect `tests/references/reference.py`, `tests/references/real_references.py`, `tests/references/project_files.py`, `tests/references/case_pages.py`, `tests/fixtures/benchmarks/project-model/score.py`, `daodan/data/service-registry.json`, and completed cases in `examples/` (e.g., `examples/postal/`, `examples/dokploy/`, `examples/teslamate/`) — or the session briefs in `C:/Users/alfio/.gemini/antigravity/brain/eb1aef45-3d4e-432c-b62b-5c43ecd7c92c/scratch/` (`case-brief.md`, `commands-brief.md`, `reference-brief.md`, `expected-schema.md`, `roster50.json`) if running on the same machine.

## 3. Hard Rules & Critical Schema Invariants

1. **NEVER execute any analyzed project's code on the host** (`D:/Projects/daodan/AGENTS.md`): no builds, installs, tests, scripts, package managers, dev servers, or interpreters on any checkout. Inspection is strictly read-only.
2. **NEVER compile, build, lint, or run local build-requiring tests on this machine.** Only run pure-Python Daodan reference validators/writers (`score.py`, `reference.py`, `real_references.py`, `project_files.py`, `case_pages.py`, `project_file.open_project`).
3. **NEVER read or copy real secret values** (mask secret-bearing lines; never open non-template `.env`, `.pem`, `.key`, `.keystore`, `secrets.json`).
4. **NEVER modify files outside `examples/<new-slug>/`, `examples/PLAN.md`, and `docs/real-cases/`.**

### Critical Schema Invariants (enforce on every author & reviewer)
1. **`source.json`**: exact 4 keys `{"repo", "commit", "licence", "why"}`; 40-char `commit`; exact licence verified from `LICENSE*`/manifests (never leave `NOASSERTION` — use exact SPDX or exact source-available name from `LICENSE*`, or `"NONE"` if genuinely unlicensed).
2. **`system.json`**: `"case": "<slug>"`, `"root": "<slug>"`, `"scope": "sistema"`, `"commit": "<40-char>"`, `"made": "2026-12-02"`; every external node with `"registry"` MUST have `"name"` starting with the exact display `"name"` in `daodan/data/service-registry.json`; every `legge` arrow points `source -> reader`; zero `simbolo` nodes.
3. **`graph.json`**: `"schema": "daodan/real-graph-expected/v1"`; `"stores"` MUST be a JSON object/dict (`{"key": {...}}`), **never a list**; no duplicate `(name, root)` in `"modules"`; **every entry in `"module_edges"` MUST include `"kind"`** (`project_files.py:306` raises `KeyError` without it); **every entry in `"routes"` MUST include `"method"` and `"path"`** (`INVOKE` for Tauri/Electron/Wails IPC, `RPC` for JSON-RPC/gRPC).
4. **`commands.json`**: `"schema": "daodan/real-commands-expected/v1"`; valid `surface` values are `('web', 'webview', 'desktop', 'tui', 'android', 'ios', 'windows')` — set on UI/GUI/TUI/mobile commands, **omit on pure BE/worker/daemon/CLI targets**. Capture all `starts`, `prepares`, `builds`, `tests`, `debug`, `whole_system`, `before`, `needs.services`, `port`, `environment`, `logins`, and `proposal` (`rests_on`) faithfully for command-model training.
5. **Encoding**: all 5 JSON files MUST be valid **UTF-8 without BOM**.
6. **Subagent stability**: define `case-author` and `case-reviewer` subagents, keep concurrency to **6–7 active agents**, and instruct every subagent to keep tool calls to `<=2` per turn.

## 4. Per-Case Workflow & Commands

### Safe Clone (never runs hooks/filters/project code)
```python
for cmd in [
    ["git", "init", "-q"],
    ["git", "config", "core.hooksPath", "NUL"],
    ["git", "config", "core.fsmonitor", "false"],
    ["git", "config", "core.symlinks", "false"],
    ["git", "remote", "add", "origin", repo_url],
]:
    subprocess.run(cmd, cwd=dst, check=True)
res = subprocess.run(["git", "fetch", "--depth", "1", "origin", commit], cwd=dst)
if res.returncode != 0:
    subprocess.run(["git", "fetch", "--filter=blob:none", "--no-checkout", "origin", commit], cwd=dst, check=True)
subprocess.run(["git", "checkout", "-q", "FETCH_HEAD"], cwd=dst, check=True)
```

### Mandatory 3 Checkers (run by both `case-author` and `case-reviewer`)
```powershell
$py = 'D:\Projects\daodan\.venv\Scripts\python.exe'
& $py -c "import json, sys; sys.path.insert(0, 'tests/fixtures/benchmarks/project-model'); import score; p = score.check_expected(json.loads(open('examples/<slug>/expected.json', encoding='utf-8').read()), r'D:\Projects\daodan-cases\<slug>-<short>-git'); print(p or 'expected ok'); sys.exit(1 if [x for x in p if not x.startswith('warning:')] else 0)"
& $py D:\Projects\daodan\tests\references\reference.py check D:\Projects\daodan\examples\<slug>\system.json D:\Projects\daodan-cases\<slug>-<short>-git
& $py D:\Projects\daodan\tests\references\real_references.py <slug> D:\Projects\daodan-cases\<slug>-<short>-git
```

### Pack `.daodan`, Verify `open_project`, and Delete Checkout
```powershell
$ErrorActionPreference = 'Stop'
$py = 'D:\Projects\daodan\.venv\Scripts\python.exe'
& $py D:\Projects\daodan\tests\references\project_files.py <slug>
if ($LASTEXITCODE -ne 0) { throw "project_files failed" }
@'
import pathlib, sys
sys.path.insert(0, '.')
from daodan.core import project_file
p = pathlib.Path(r'D:\Projects\daodan\examples\<slug>\<slug>.daodan')
db = project_file.open_project(p)
st = project_file.state(db)
nodes = [v for v in st.values() if v.get('kind') == 'node']
simboli = [v for v in nodes if v.get('fields', {}).get('species') == 'simbolo']
flows = [v for v in st.values() if v.get('kind') == 'flow']
db.close()
print(f'VERIFIED {p.name}: {p.stat().st_size//1024} KB, objects={len(st)}, nodes={len(nodes)}, simboli={len(simboli)}, flows={len(flows)}')
assert len(nodes) > 0 and len(simboli) == 0 and len(flows) > 0
'@ | & $py -
if ($LASTEXITCODE -ne 0) { throw "verify failed" }
Remove-Item -Recurse -Force 'D:\Projects\daodan-cases\<slug>-<short>-git'
```

## 5. 50-Project Batch Tracker (Snapshot: 2026-12-02 17:54 — 117 / 151 `.daodan` Done)

### Batch 8 — Multi-Process BE + Workers + `Procfile` / Mix (5/5 Done)
| # | Slug | Repo | Commit | Licence | Training Focus | Status |
|---|---|---|---|---|---|---|
| 1 | `postal` | `postalserver/postal` | `7cd8bf8f2def2bca6cb857b41cb5ec39cd855dfc` | `MIT` | Ruby Rails + SMTP/Worker + MySQL + Web UI | Done (`1,176 KB`, verified) |
| 2 | `huginn` | `huginn/huginn` | `c769b539642887c6d7b4ac13e474a402d0a925f5` | `MIT` | Ruby Rails + Procfile workers/scheduler + MySQL/PG | Done (`1,072 KB`, verified) |
| 3 | `linkding` | `sissbruecker/linkding` | `27b7303baf41bb28babc610ac8eaa486e1ddfab5` | `MIT` | Django+uWSGI+Rollup+SQLite/PG | Done (`996 KB`, verified) |
| 4 | `litestar-fullstack` | `litestar-org/litestar-fullstack` | `1e88da3c6709c2290831f8a4657b9cb012bd72c3` | `MIT` | Python Litestar + Vite/React + SAQ worker | Done (`980 KB`, verified) |
| 5 | `teslamate` | `teslamate-org/teslamate` | `4f4cbfe291d7e85c03fceb02743daeb38d9f7757` | `AGPL-3.0-or-later` | Elixir Phoenix + Postgres + MQTT + Grafana | Done (`888 KB`, verified) |

### Batch 9 — Orchestrators & Multi-Runtime Workers (5/5 Done)
| # | Slug | Repo | Commit | Licence | Training Focus | Status |
|---|---|---|---|---|---|---|
| 6 | `tilt-example-microservices` | `tilt-dev/tilt-avatars` | `2223f74df7c7c2a62fe0f0dcdfd24e1d93d47894` | `NONE` | Tiltfile + Go/Python/React multi-service dev | Done (`360 KB`, verified) |
| 7 | `dokploy` | `Dokploy/dokploy` | `6e37e1a4d4fb99df7f5d87dc7158f7d4dc54b1b5` | `Apache-2.0 AND Dokploy Source Available License (DSAL) 1.0 (for /proprietary); apps/monitoring is MIT` | Turborepo + Next + Drizzle + Traefik/Docker | Done (`1,340 KB`, verified) |
| 8 | `linkwarden` | `linkwarden/linkwarden` | `7edc0198daf4f3647f3070de251fff132346c172` | `AGPL-3.0` | Next.js + Prisma + Playwright worker + Postgres | Done (`1,196 KB`, verified) |
| 9 | `anything-llm` | `Mintplex-Labs/anything-llm` | `b01447009150507ae0cfd1304e3492fcaf2a92d8` | `MIT` | Express BE + React/Vite FE + Python collector | Done (`1,024 KB`, verified) |
| 10 | `karakeep` | `karakeep-app/karakeep` | `c95ec8a7264289e7fd021a286f4ffb109bf689fd` | `AGPL-3.0` | Turborepo + Next + Workers + Meilisearch + Chrome | Done (`1,156 KB`, verified) |

### Batch 10 — Go BE + Embedded/SPA Web UIs + `Procfile.dev` / Makefile (5/5 Done)
| # | Slug | Repo | Commit | Licence | Training Focus | Status |
|---|---|---|---|---|---|---|
| 11 | `gotify` | `gotify/server` | `03dfc3d7cbb4c1f5a99f28ad560bf05a42445f3d` | `MIT AND CC-BY-4.0` | Go BE + React UI + WebSockets + Makefile | Done (`788 KB`, verified) |
| 12 | `beszel` | `henrygd/beszel` | `4c8b62b42ead4f6440a16eaca4c0d97d13ebf0a2` | `MIT` | Go PocketBase hub + agent daemon + React UI | Done (`980 KB`, verified) |
| 13 | `asynqmon` | `hibiken/asynqmon` | `d1b889456de3c98c22de24642b6f836a29da3140` | `MIT` | Go Redis queue monitor BE + React UI | Done (`764 KB`, verified) |
| 14 | `navidrome` | `navidrome/navidrome` | `498fb5e14acff9122c723e3791c24ff2784e704a` | `GPL-3.0` | Go BE + React UI + Makefile + reflex | Done (`964 KB`, verified) |
| 15 | `pocket-id` | `pocket-id/pocket-id` | `6f00a50bc603812d68d9e44ceed7ccd17fae9028` | `BSD-2-Clause` | Go BE + SvelteKit FE + OIDC/Passkeys | Done (`1,092 KB`, verified) |

### Batch 11 — Pure BE Services, Daemons, gRPC/HTTP/Haskell/Rust (1/5 Done)
| # | Slug | Repo | Commit | Licence | Training Focus | Status |
|---|---|---|---|---|---|---|
| 16 | `mediamtx` | `bluenviron/mediamtx` | `a84d3ac0123bdeb898d59ddd306b1f13c33d2746` | `MIT` | Go RTSP/WebRTC/HLS media server daemon + API | Done (`660 KB`, verified) |
| 17 | `dex` | `dexidp/dex` | `5bd1b03ab2efb3ec20607df2b0541d7344ec86fe` | `Apache-2.0` | Go OIDC IdP BE + gRPC + HTTP + SQL | Pending clone |
| 18 | `openfga` | `openfga/openfga` | `a6d23adba6a686d94d337958816559acb191f4c1` | `Apache-2.0` | Go gRPC+HTTP AuthZ BE + Playground UI | Pending clone |
| 19 | `postgrest` | `PostgREST/postgrest` | `ad0180282780070d4f8affe1fe3f557a3ca19c5a` | `MIT` | Haskell Cabal/Nix + Postgres REST BE | Pending clone |
| 20 | `vaultwarden` | `dani-garcia/vaultwarden` | `2b31cea14776d398dffe37056c27d22393a31eb9` | `AGPL-3.0` | Rust Rocket BE + SQLite/PG/MySQL + Web Vault | Pending clone |

### Batch 12 — Rust Web/WASM, Tauri v2, TUIs (0/5 Done)
| # | Slug | Repo | Commit | Licence | Training Focus | Status |
|---|---|---|---|---|---|---|
| 21 | `microbin` | `szabodanika/microbin` | `5268924116f87139dc83459893457d8f02ad1149` | `BSD-3-Clause` | Rust Actix-web pastebin BE + Web UI + Docker | Pending clone |
| 22 | `leptos-start-axum` | `leptos-rs/start-axum` | `6de10e4e89c80fea5121a95ed163a2b7da1b51dd` | `Unlicense` | Rust Leptos SSR+WASM + Axum + cargo-leptos | Pending clone |
| 23 | `yaak` | `mountain-loop/yaak` | `6196bf2a21ecac4f8ba3e3c8d4a2d1e7496ab452` | `MIT` | Tauri v2 + React + Rust + gRPC/HTTP client | Pending clone |
| 24 | `spotify-player` | `aome510/spotify-player` | `8d17edec9bceb568e23aed290202bc64c9f05eb3` | `MIT` | Rust TUI + daemon + media controls | Pending clone |
| 25 | `kdash` | `kdash-rs/kdash` | `975b0f4221e2488638ae614a2ab9b383f33474fc` | `MIT` | Rust Kubernetes TUI | Pending clone |

### Batch 13 — Native Desktop GUIs (GTK4/Meson, Qt/CMake, Swift/macOS, Rust Floem) (0/5 Done)
| # | Slug | Repo | Commit | Licence | Training Focus | Status |
|---|---|---|---|---|---|---|
| 26 | `dialect` | `dialect-app/dialect` | `d237666bec2f364ba341c54fb27d9798204897ad` | `GPL-3.0` | Python + GTK4 + Meson/Flatpak GUI | Pending clone |
| 27 | `workbench-gtk` | `sonnyp/Workbench` | `f5832a0e651adba409f442ba5179a0fa7d7373cb` | `GPL-3.0` | GJS/JS + GTK4 + Meson GUI | Pending clone |
| 28 | `notepad-next` | `dail8859/NotepadNext` | `594670bc397a7319cded5e95114105576b095af3` | `GPL-3.0` | C++/Qt/CMake/qmake desktop editor GUI | Pending clone |
| 29 | `monitorcontrol` | `MonitorControl/MonitorControl` | `7cfe64500d19cbbcbf82121a91c826f658a403bd` | `MIT` | Swift macOS menu-bar GUI | Pending clone |
| 30 | `lapce` | `lapce/lapce` | `fbd06b35ba353d19e09a211509d902a2eb3ca294` | `Apache-2.0` | Rust Floem native desktop code editor GUI | Pending clone |

### Batch 14 — Mobile, Windows & Multi-Surface GUIs (0/5 Done)
| # | Slug | Repo | Commit | Licence | Training Focus | Status |
|---|---|---|---|---|---|---|
| 31 | `seal-android` | `JunkFood02/Seal` | `5a4f5fb920e668424b4ffffa321d36f269c2e019` | `GPL-3.0` | Android Jetpack Compose + yt-dlp GUI | Pending clone |
| 32 | `devtoys` | `DevToys-app/DevToys` | `2dbbc8aa594978d11165a0e8112243c96a277dbc` | `MIT` | C# .NET Blazor Hybrid + WinUI/macOS/Linux GUI | Pending clone |
| 33 | `rn-template-obytes` | `obytes/react-native-template-obytes` | `fd9b358ed11913d2a49fd9ffa6582fe03ba130e7` | `MIT` | Expo React Native iOS/Android/Web + pnpm | Pending clone |
| 34 | `netnewswire` | `Ranchero-Software/NetNewsWire` | `43964754dcabd6b5eeaae9ea68ab20bd6bb2c8ce` | `MIT` | Swift macOS + iOS RSS reader | Pending clone |
| 35 | `transmission` | `transmission/transmission` | `1a3c942d1eb589763cf42eaee36977c4cd328402` | Verify from `LICENSE*` | C++/CMake + Qt + GTK + macOS + Web UI + daemon | Pending clone |

### Batch 15 — .NET Aspire, Java/Maven, Go/Wire, Python Celery (0/5 Done)
| # | Slug | Repo | Commit | Licence | Training Focus | Status |
|---|---|---|---|---|---|---|
| 36 | `eshop-support` | `dotnet/eShopSupport` | `1a772ff84f750167c020fc8b678b7433290ba783` | `MIT` | .NET Aspire AppHost + Python/C# BE + Blazor UI | Pending clone |
| 37 | `vaadin-crm` | `vaadin/flow-crm-tutorial` | `801f66514e12a946219b0b9de158166a0f74b307` | `Unlicense` | Java Maven + Vaadin Flow full-stack UI | Pending clone |
| 38 | `spring-boot-admin` | `codecentric/spring-boot-admin` | `af1e29efb90ca3fbbcfefc773add48f714d2cbab` | `Apache-2.0` | Java Maven Spring Boot BE + Vue 3 UI | Pending clone |
| 39 | `apache-answer` | `apache/answer` | `9e6ca4a01d2462491323dbe04cd14ec34303e503` | `Apache-2.0` | Go BE + React/pnpm FE + Wire + Makefile | Pending clone |
| 40 | `flower` | `mher/flower` | `15d22672a3a71415fffc868d0f1befb936baed6d` | Verify from `LICENSE*` | Python Tornado/Celery monitor Web UI + REST API | Pending clone |

### Batch 16 — Python BE/UI/TUI, Node/Vue, Nx Monorepo (0/5 Done)
| # | Slug | Repo | Commit | Licence | Training Focus | Status |
|---|---|---|---|---|---|---|
| 41 | `locust` | `locustio/locust` | `e390185d51d815bc2443967c329b96cd78b60b14` | `MIT` | Python load-test BE + React/Vite Web UI | Pending clone |
| 42 | `glances` | `nicolargo/glances` | `9c8548e8f14c91d928784b2c1897e11c6ff47cf5` | Verify from `LICENSE*` | Python TUI + FastAPI Web UI + XML-RPC + Docker | Pending clone |
| 43 | `radicale` | `Kozea/Radicale` | `72332c3028691934ac87d23e5db6222349854dea` | `GPL-3.0` | Python CalDAV/CardDAV server BE + Web UI | Pending clone |
| 44 | `uptime-kuma` | `louislam/uptime-kuma` | `e24ab8732dc395234c8824c47a57465f86f9ecd1` | `MIT` | Node/Express/Socket.io + Vue/Vite + SQLite | Pending clone |
| 45 | `nx-examples` | `nrwl/nx-examples` | `5be502c280a451cf73b790da688442cf755cd372` | Verify from `LICENSE*` | Nx monorepo orchestrator + apps/libs | Pending clone |

### Batch 17 — Polyglot & Enterprise PHP/Rust (0/5 Done)
| # | Slug | Repo | Commit | Licence | Training Focus | Status |
|---|---|---|---|---|---|---|
| 46 | `gleam-packages` | `gleam-lang/packages` | `3d4e28c3cd7212436651df9e5b9e307dd0ec6d44` | `Apache-2.0` | Gleam + PostgreSQL + Mist/Wisp web app | Pending clone |
| 47 | `invidious` | `iv-org/invidious` | `c517dac09d116404b01a6fcb568a04fa1cb5825d` | `AGPL-3.0` | Crystal + Kemal + PostgreSQL + shards | Pending clone |
| 48 | `shlink` | `shlinkio/shlink` | `80599b89ff9b4ae0f9d19e849e6b747a94dde99c` | `MIT` | PHP Mezzio + RoadRunner/Swoole + Docker | Pending clone |
| 49 | `pixelfed` | `pixelfed/pixelfed` | `665d9f9cc4fc63c842f7c89aa938befe212581ee` | `AGPL-3.0` | PHP Laravel + Horizon + Redis + Vue | Pending clone |
| 50 | `garage` | `deuxfleurs-org/garage` | `d77b9e3517413c56cb895ea5780ab53e602f8e1a` | `AGPL-3.0` | Rust S3-compatible distributed object store BE | Pending clone |

## 6. Final 151-Case Verification Checklist

Once all 50 new cases have verified `.daodan` files (151 total) and `D:/Projects/daodan-cases` is empty/deleted:

1. Regenerate all 151 case pages and README:
   ```powershell
   & D:\Projects\daodan\.venv\Scripts\python.exe D:\Projects\daodan\tests\references\case_pages.py
   ```
2. Run global reference validation across all 151 cases:
   ```powershell
   & D:\Projects\daodan\.venv\Scripts\python.exe D:\Projects\daodan\tests\references\real_references.py
   ```
3. Run global Python audit across all 151 cases verifying:
   - Exact count = `151` cases (`examples/<case>/{source,expected,system,graph,commands}.json` + `<case>.daodan` + `docs/real-cases/<case>.md`).
   - Exact 4-key `source.json`, 40-char `commit`, zero `NOASSERTION` licences.
   - Zero UTF-8 BOMs across all 755 JSON files.
   - `graph.json["stores"]` is `dict`, every `routes` entry has `method`+`path`, every `module_edges` entry has `kind`, no duplicate `(name, root)` in new cases.
   - All 151 `.daodan` open cleanly with `project_file.open_project`, non-empty nodes & flows, **zero `simbolo` nodes**.
   - `D:/Projects/daodan-cases` removed/empty.
4. Commit and push to `develop` (where GitHub Actions runs `references.yml`).

## 7. Curated-92 Tracker (`datasets/ui/curated.json`, request of 2026-12-02)

The 92 projects of `datasets/ui/curated.json` that had no case. Slug = the dataset `id`, `commit` = the dataset record's commit (not the repository's latest). Order: test (1-14), val (15-32), train (33-92). Written in a cloud session with the same `case-author` / `case-reviewer` method, checkers and packing as sections 3-4.

### Split `test` (14/14 Done)
| # | Slug | Repo | Commit | Split | Status |
|---|---|---|---|---|---|
| 1 | `chakra-ui` | `chakra-ui/chakra-ui` | `d8d067df7c3796f7570f201e2056dfa813dafd0a` | test | Done (`836 KB`, reviewed, verified) |
| 2 | `cjson` | `DaveGamble/cJSON` | `6d9f2443ab071f86e5d9b43025a40929ec41c46c` | test | Done (`476 KB`, reviewed, verified) |
| 3 | `echo` | `labstack/echo` | `59aacddc4a13904b8a80a76f1ec838c495b5feca` | test | Done (`504 KB`, reviewed, verified) |
| 4 | `elia` | `darrenburns/elia` | `3236532d20370317819d7023b832e9064c0e6eb0` | test | Done (`440 KB`, reviewed, verified) |
| 5 | `express` | `expressjs/express` | `43fca52d28a422c8be48fd489cbd4f2d6152bab6` | test | Done (`648 KB`, reviewed, verified) |
| 6 | `frogmouth` | `Textualize/frogmouth` | `15c3e85a6e84b2e4a6845723acf12beb54c81eb2` | test | Done (`464 KB`, reviewed, verified) |
| 7 | `gin` | `gin-gonic/gin` | `eb4d4b52e5a0cf794e915ac2a62f0b0e3c631fa8` | test | Done (`504 KB`, reviewed, verified) |
| 8 | `hono` | `honojs/hono` | `717dc17cb80bff270ddc557614fe3c3e1b916a1f` | test | Done (`956 KB`, reviewed, verified) |
| 9 | `nowinandroid` | `android/nowinandroid` | `2982e63cb691ad49cd009aab43dc206fee6699c2` | test | Done (`964 KB`, reviewed, verified) |
| 10 | `pake` | `tw93/Pake` | `ba67529c1b3e8fa2de0ebde7b65fb107c8a9b8fd` | test | Done (`632 KB`, reviewed, verified) |
| 11 | `posting` | `darrenburns/posting` | `32c45669032342cf9b95d5758af47a0d93de0ad7` | test | Done (`672 KB`, reviewed, verified) |
| 12 | `rich` | `Textualize/rich` | `3a109ccdffe5b2d0e30684a304fbd388e99ce57b` | test | Done (`564 KB`, reviewed, verified) |
| 13 | `supersonic` | `dweymouth/supersonic` | `f28980f8d79d0c6b43d43b512c99d84a66632e47` | test | Done (`680 KB`, reviewed, verified) |
| 14 | `tiny-rdm` | `tiny-craft/tiny-rdm` | `c46b9934ff52cb82bc31bdd3738e77832520f1ea` | test | Done (`948 KB`, reviewed, verified) |

### Split `val` (18/18 Done)
| # | Slug | Repo | Commit | Split | Status |
|---|---|---|---|---|---|
| 15 | `alacritty` | `alacritty/alacritty` | `791efff6d74c66bee390c259e322626ca93aadb6` | val | Done (`496 KB`, reviewed, verified) |
| 16 | `auto-dark-mode` | `AutoDarkMode/Windows-Auto-Night-Mode` | `a199a26bdb9c4a2ad0c957248ccd3761909cf5e9` | val | Done (`680 KB`, reviewed, verified) |
| 17 | `blueprint` | `palantir/blueprint` | `1cb05f067987edbb730617f2400fa0f1b721a782` | val | Done (`680 KB`, reviewed, verified) |
| 18 | `bluesky-social-app` | `bluesky-social/social-app` | `b742690c4f83873a75f46b8f44c007ffae50ae61` | val | Done (`804 KB`, reviewed, verified) |
| 19 | `chalk` | `chalk/chalk` | `72110019e147683f60e13fa0ff5c14a0c27cd9fe` | val | Done (`308 KB`, reviewed, verified) |
| 20 | `clap` | `clap-rs/clap` | `275db34ea9ac56b0f07bba784ab77a535bb492cc` | val | Done (`556 KB`, reviewed, verified) |
| 21 | `ctk-theme-builder` | `avalon60/ctk_theme_builder` | `c33cbaaf18b0d37b244c278d5f3583d79ad9cc5b` | val | Done (`660 KB`, reviewed, verified) |
| 22 | `got` | `sindresorhus/got` | `c196ad006b5c5c21717bafb93a384e68d2f33998` | val | Done (`584 KB`, reviewed, verified) |
| 23 | `graphiql` | `graphql/graphiql` | `7a6311da0c617e7d2759b59036442c6ef26ced3d` | val | Done (`856 KB`, reviewed, verified) |
| 24 | `heroui` | `heroui-inc/heroui` | `9adb9c89305ed814ff160a7368b7e8575a50f790` | val | Done (`852 KB`, reviewed, verified) |
| 25 | `icecubesapp` | `Dimillian/IceCubesApp` | `98098b9c4b5928f89f338203193c2bf40ab7f38c` | val | Done (`720 KB`, reviewed, verified) |
| 26 | `mitmproxy` | `mitmproxy/mitmproxy` | `046618526875cad96d23043bef78b3ffd422b033` | val | Done (`696 KB`, reviewed, verified) |
| 27 | `mremoteng` | `mRemoteNG/mRemoteNG` | `647e51342c41d7c8f609f5fef50ef5238ab1e9ff` | val | Done (`772 KB`, reviewed, verified) |
| 28 | `ora` | `sindresorhus/ora` | `413994cb92cc3e895203ac02dae7aa7b75c01e76` | val | Done (`292 KB`, reviewed, verified) |
| 29 | `pywebview-lib` | `r0x0r/pywebview` | `dbc7ad94f3985ed689771bdf9a3c69f3a07e5316` | val | Done (`488 KB`, reviewed, verified) |
| 30 | `reflex-chat` | `reflex-dev/reflex-chat` | `b5c02280292a5e9550974cc242a3096ba67099b0` | val | Done (`284 KB`, reviewed, verified) |
| 31 | `ripgrep` | `BurntSushi/ripgrep` | `3e85c6c148fdce38a99ceeb9d2780dc7b03b4a4f` | val | Done (`452 KB`, reviewed, verified) |
| 32 | `streamlit-uber-pickups` | `streamlit/demo-uber-nyc-pickups` | `62fa70f59da265450b97429e9bfae99b85bcacdd` | val | Done (`272 KB`, reviewed, verified) |

### Split `train` (60/60 Done)
| # | Slug | Repo | Commit | Split | Status |
|---|---|---|---|---|---|
| 33 | `antennapod` | `AntennaPod/AntennaPod` | `08d5fba29907fdbe2f39e27afaa5b7b5873604a9` | train | Done (`960 KB`, reviewed, verified) |
| 34 | `axum` | `tokio-rs/axum` | `216d1aebdd00e94fcd0ca0af8561dcdc42a899de` | train | Done (`384 KB`, reviewed, verified) |
| 35 | `bandwhich` | `imsnif/bandwhich` | `1899870cea8bb377948f05cfea64733ec6ea2cd6` | train | Done (`360 KB`, reviewed, verified) |
| 36 | `beekeeper-studio` | `beekeeper-studio/beekeeper-studio` | `ec4c91edbf5ae8dd22be572a5e748fceba35498f` | train | Done (`632 KB`, reviewed, verified) |
| 37 | `bottom` | `ClementTsang/bottom` | `7f0faeb32da8b77de15c0e26680fb7ab20bc9485` | train | Done (`492 KB`, reviewed, verified) |
| 38 | `bruno` | `usebruno/bruno` | `ad05959d45893743d618b2c3c73b05a8d18566db` | train | Done (`612 KB`, reviewed, verified) |
| 39 | `bubbletea-lib` | `charmbracelet/bubbletea` | `61462ec8dab90dc853fcbe9de2c1316db4b1e8dc` | train | Done (`360 KB`, reviewed, verified) |
| 40 | `clash-verge-rev` | `clash-verge-rev/clash-verge-rev` | `186ec116fa93ed3fb55f97ffab1e63bb6ff43cd4` | train | Done (`352 KB`, reviewed, verified) |
| 41 | `clsx` | `lukeed/clsx` | `925494cf31bcd97d3337aacd34e659e80cae7fe2` | train | Done (`276 KB`, reviewed, verified) |
| 42 | `customtkinter-lib` | `TomSchimansky/CustomTkinter` | `33a77cb1dbe40a7d869d7d13567090e21e8846af` | train | Done (`304 KB`, reviewed, verified) |
| 43 | `eartrumpet` | `File-New-Project/EarTrumpet` | `e6d957f75bdba105cf580d379d5f5e2591af652d` | train | Done (`276 KB`, reviewed, verified) |
| 44 | `ecopaste` | `ayangweb/EcoPaste` | `5139d30b0f4c1309356a9b308c05092f1038bc9b` | train | Done (`336 KB`, reviewed, verified) |
| 45 | `electron-fiddle` | `electron/fiddle` | `3d6d12b2ee55b8e61a108d731adf25cde013d54f` | train | Done (`276 KB`, reviewed, verified) |
| 46 | `fd` | `sharkdp/fd` | `c74413f5015d0f99006592321321e96521e5168b` | train | Done (`232 KB`, reviewed, verified) |
| 47 | `files-winui` | `files-community/Files` | `0876258a61b1fbb96bf29543b4327e50195352e6` | train | Done (`316 KB`, reviewed, verified) |
| 48 | `flow-launcher` | `Flow-Launcher/Flow.Launcher` | `282500d336abd0b349175ecc52d09f38110bc0f0` | train | Done (`412 KB`, reviewed, verified) |
| 49 | `fyne-lib` | `fyne-io/fyne` | `da3b739741cbf523c7583af356340f5aaade68bc` | train | Done (`232 KB`, reviewed, verified) |
| 50 | `gh-dash` | `dlvhdr/gh-dash` | `38fca36ba753805ad2df3598e68ea5f0790425b7` | train | Done (`284 KB`, reviewed, verified) |
| 51 | `git-tui` | `ArthurSonzogni/git-tui` | `43e954de171444168ab1b896200491506487ff4f` | train | Done (`284 KB`, reviewed, verified) |
| 52 | `gitui` | `extrawurst/gitui` | `d7214eccb3cac52ce3f8d9ca18f218671821eeee` | train | Done (`276 KB`, reviewed, verified) |
| 53 | `glow` | `charmbracelet/glow` | `6ede681f674bf55802295860dd53cd43cdbfb50e` | train | Done (`268 KB`, reviewed, verified) |
| 54 | `gorm` | `go-gorm/gorm` | `ead4e04ba7c6a49654649131e587133b1d9f3eca` | train | Done (`320 KB`, reviewed, verified) |
| 55 | `gpg-tui` | `orhun/gpg-tui` | `575dfc59b962a9965acff594637725a61bc9fd61` | train | Done (`232 KB`, reviewed, verified) |
| 56 | `gui-for-singbox` | `GUI-for-Cores/GUI.for.SingBox` | `4e457a9f8ec26f51be896fb3067c59e668a684e7` | train | Done (`284 KB`, reviewed, verified) |
| 57 | `gum` | `charmbracelet/gum` | `b4a8eceee6552a61d683934ff736b998e3d4c80b` | train | Done (`224 KB`, reviewed, verified) |
| 58 | `iced-lib` | `iced-rs/iced` | `280cd8f8a6e6478417872597800131e8cbd2bfa6` | train | Done (`560 KB`, reviewed, verified) |
| 59 | `ilspy` | `icsharpcode/ILSpy` | `4008485e638a9554c7b913fb61af462d69cc718b` | train | Done (`404 KB`, reviewed, verified) |
| 60 | `indicatif` | `console-rs/indicatif` | `e42a8031e837efa55642c410b20be83738d9f304` | train | Done (`224 KB`, reviewed, verified) |
| 61 | `ink-lib` | `vadimdemedes/ink` | `011b1d1eea07ef16cfd0c2c8e1e8ef45ef03f098` | train | Done (`288 KB`, reviewed, verified) |
| 62 | `ionic-react-conference` | `ionic-team/ionic-react-conference-app` | `695f3e039d75fcd29026112e101d89e32a9fe731` | train | Done (`284 KB`, reviewed, verified) |
| 63 | `k9s` | `derailed/k9s` | `a54dd89573168e82e0746048ffbce06221941f49` | train | Done (`280 KB`, reviewed, verified) |
| 64 | `koa` | `koajs/koa` | `22eb9fa6262c33a2083d64b5de0271aa6948bb92` | train | Done (`232 KB`, reviewed, verified) |
| 65 | `kotaemon` | `Cinnamon/kotaemon` | `9ad3e4e49aa35b8acddd235918a5d9753c1cfdf9` | train | Done (`276 KB`, reviewed, verified) |
| 66 | `ladle` | `tajo/ladle` | `592a3fc3bb83a2fe945cb0d8ab2c3ef35d19bc3e` | train | Done (`384 KB`, reviewed, verified) |
| 67 | `lazydocker` | `jesseduffield/lazydocker` | `596fd59df6b088bb1e38c5bb08cd4fbf28b3ebfb` | train | Done (`288 KB`, reviewed, verified) |
| 68 | `lazygit` | `jesseduffield/lazygit` | `509975043a0ac3965d1e72235a569063033e5703` | train | Done (`216 KB`, reviewed, verified) |
| 69 | `lipgloss-lib` | `charmbracelet/lipgloss` | `22b09d7f356617c2ed6f9fa8a4bdd697c04effef` | train | Done (`224 KB`, reviewed, verified) |
| 70 | `lively` | `rocksdanister/lively` | `25a0a5f4ed1988ff42117d3a17feb321062237fe` | train | Done (`400 KB`, reviewed, verified) |
| 71 | `mantine` | `mantinedev/mantine` | `49e2bcbfe10f2b231370cd7761d7e777dcca5f16` | train | Done (`580 KB`, reviewed, verified) |
| 72 | `neovide` | `neovide/neovide` | `89ef6d59254cd546e7f12ddf7ef75fe74575d095` | train | Done (`224 KB`, reviewed, verified) |
| 73 | `nicegui-fastapi-template` | `jaehyeon-kim/nicegui-fastapi-template` | `2fad9e80bd714dd44acbde2641f32e0ad6eb4612` | train | Done (`236 KB`, reviewed, verified) |
| 74 | `normcap` | `dynobo/normcap` | `acaccb7604d548a56d80a91209647026ec1a9165` | train | Done (`224 KB`, reviewed, verified) |
| 75 | `pot-desktop` | `pot-app/pot-desktop` | `594d32ede96acd106b0256deaa8bb440ffcdff40` | train | Done (`244 KB`, reviewed, verified) |
| 76 | `primer-react` | `primer/react` | `ed62894b21a6aec190ce2feb390efc3a0cb853e6` | train | Done (`360 KB`, reviewed, verified) |
| 77 | `pyfa` | `pyfa-org/Pyfa` | `dd627f7988f7469086be9d2c3f8c841a1e6f61b3` | train | Done (`308 KB`, reviewed, verified) |
| 78 | `radix-themes` | `radix-ui/themes` | `1faff10ac26ae17f09944d418c6949b93fc6b566` | train | Done (`232 KB`, reviewed, verified) |
| 79 | `ratatui-lib` | `ratatui/ratatui` | `9ecdde77b658b899a447c076c264f9011df2d8a6` | train | Done (`396 KB`, reviewed, verified) |
| 80 | `react-email` | `resend/react-email` | `02cbb444c3a8ba1d338ea20ad82fdfada0852b46` | train | Done (`276 KB`, reviewed, verified) |
| 81 | `requests` | `psf/requests` | `3c7baaa05ab4aa49cc819ce3a819d260de19c157` | train | Done (`224 KB`, reviewed, verified) |
| 82 | `responsively-app` | `responsively-org/responsively-app` | `048d018de294791dab42e628269844dfb6471a0a` | train | Done (`224 KB`, reviewed, verified) |
| 83 | `sharex` | `ShareX/ShareX` | `9a806cad31da045b8d474f406a2ddc20280a86df` | train | Done (`392 KB`, reviewed, verified) |
| 84 | `sqlmodel` | `fastapi/sqlmodel` | `8debceb2d5bf1574b92c0d86199767d5efe7028c` | train | Done (`236 KB`, reviewed, verified) |
| 85 | `subtitleedit` | `SubtitleEdit/subtitleedit` | `65e74c985991acec4bbb6813c72f39dc7807b7ca` | train | Done (`336 KB`, reviewed, verified) |
| 86 | `superfile` | `yorukot/superfile` | `59e64c57384bdef070a90323f5b2678a54790e6f` | train | Done (`224 KB`, reviewed, verified) |
| 87 | `tailwind-merge` | `dcastil/tailwind-merge` | `583baa23a75e6ccd6bc3982379657bdf41668e53` | train | Done (`256 KB`, reviewed, verified) |
| 88 | `tqdm` | `tqdm/tqdm` | `9cf5a12b1f955468a17f0ba3c59092b23e4258ac` | train | Done (`224 KB`, reviewed, verified) |
| 89 | `typer` | `fastapi/typer` | `6d6383fca42f7f451cc04c49b7bf828e18245a53` | train | Done (`208 KB`, reviewed, verified) |
| 90 | `wikipedia-ios` | `wikimedia/wikipedia-ios` | `13a5863a501f800b07c2d511a3688a55817f7f83` | train | Done (`316 KB`, reviewed, verified) |
| 91 | `winui-gallery` | `microsoft/WinUI-Gallery` | `6da9e3ab57e4bdfd00082d47b151ac96b5d7ce9a` | train | Done (`248 KB`, reviewed, verified) |
| 92 | `zustand` | `pmndrs/zustand` | `5d66d53be80363b94491868b41325ea058fd16bb` | train | Done (`224 KB`, reviewed, verified) |
