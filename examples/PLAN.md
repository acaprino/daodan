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
