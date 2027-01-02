# Tool playbook

[← Upstream gaps](../upstream-gaps.md) · [L4 · Tools and catalogs](../README.md#tools-and-catalogs) · [Languages and tools →](languages.md)

This page is the unified guide and institutional memory for every tool Daodan recognizes, prepares, starts, indexes,
observes or relies on. It explains **how each tool is composed inside Daodan**, **how a project's files become running
commands**, **all edge cases and worked examples**, **what went wrong in past runs (with pull requests)**, **the rule
that holds today**, **what to check when a tool releases a new version**, and **which reference tests to run** from free
to paid.

Collected on **24–25 December 2026** from pull requests `#1` to `#231`, working conversations, architectural decisions,
the 775 tool/runtime commits, the five-project pilot, the `D28.6` candidate run and the 100-project native run (synced
through `601849ce`).

Exact command strings, version pins and limits keep one owner each; this page explains the mechanisms, edge cases and
lessons and links them:

| To know | Read |
| --- | --- |
| Which project versions have evidence for a particular operation | the [version register](../upstream-gaps.md#version-support) |
| The exact commands, version selection and limits of a tool | its [card](build-tools/README.md) |
| A defect of an official tool and when its workaround goes away | the [register of upstream gaps](../upstream-gaps.md#register-of-forks-and-gaps) |
| How a build, a test run and a start are ordered and judged | [module preparation and start](../specs/module-preparation-and-start.md) |
| What passes the network and what does not | [container and egress](../architecture/services/container-and-egress.md#forwarding-rules) |
| Which interface a new integration implements | [analysis playbook](../architecture/analysis-playbook.md) |
| What several tools of one family share | the [family pages](build-tools/README.md) |
| The analyzers, recorders and versions Daodan pins for its own tools | [languages and tools](languages.md#tools) |
| What the planner is told about a technology | the [planner cards](planner-cards.md) |
| Why a rule was decided, and what was rejected | the [decision records](../adr/README.md#build-tools) |
| How Verify and the real proofs are set up | [development](../development.md#real-proofs) |
| How far a tool tells a program it is, and how to return it | the `Progress` section of its [card](build-tools/README.md) and the [contract](../architecture/analysis-playbook.md#report-the-progress-of-a-tool) |
| What is still open for a tool, and the tests still to write | the [priorities of the full run](../../benchmarks/module-runtime/priorities.md#open-after-later-runs) and the [cycle's findings](../../benchmarks/minimum-product/findings.md) |
| What the five pilot projects pass today, and the tests known to be red | [`pilot.md`](../../benchmarks/minimum-product/pilot.md) and the [findings](../../benchmarks/minimum-product/findings.md#tests-known-to-be-red) |

In the tables below a tool's name links to the commands in its card. *Started with* names the mechanism; the card
holds the string, its flags and the pin.

**When to open it.** When learning how an ecosystem works in Daodan, before changing an integration, before raising a
pin, and whenever a project fails in a way that looks familiar. If a new problem costs a wrong run or a wrong fix,
[add it](#add-to-this-page) in the same change.

**Contents:** [Anatomy & lifecycle](#how-a-tool-is-composed-in-daodan) · [Commands & AI boundary](#from-files-to-running-commands-four-sources-and-the-ai-boundary) · [Versions & toolchains](#how-versions-and-toolchains-are-resolved) · [Rules from mistakes](#rules-that-came-from-mistakes) · [Container, network, resources, secrets & start recipe](#network) · [Node & JS monorepos](#node-and-its-package-managers) · [Python & GUI](#python) · [JVM](#jvm) · [Rust, Go, .NET & Zig](#rust-go-net-and-zig) · [C, C++ & Bazel](#c-and-c) · [Images, Compose & Kubernetes](#images-compose-and-kubernetes) · [CI, apt & task runners](#ci-steps-apt-and-task-runners) · [Desktop, Electron & Tauri](#desktop-windows-electron-and-tauri) · [Manifest-only tools](#manifest-only-tools) · [Tools Daodan relies on](#the-tools-daodan-relies-on) · [Never again](#anti-patterns-permanently-rejected) · [Upgrades](#when-a-tool-releases-a-new-version) · [Reference tests](#reference-tests-from-the-quickest-to-the-longest)

---

## Mercury dependency inventory

**Example.** A Git-hosted package links to a library that is also a development dependency.
Dropping the Git vertex makes the shared library look like a test-only package. Keep the vertex
opaque, walk both paths and report the unsupported Git identity separately.

- Review [all sources](../../mercury/upstream/README.md) with `stack-catalog` and rerun the
  [offline comparison](../../benchmarks/dependency-check/lockfiles/README.md#mercury-inventory-on-31-december-2026).
  Check pair sets and development groups. A patch can retain a version and still disallow public matching.
- Read pnpm peer suffixes with the pinned pnpm parser. Preserve patch keys. An unsupported graph edge
  prevents an exclusive development claim. Use `tests/test_mercury.py` and `mercury/src/inventory.test.ts`.
- Treat YAML diagnostics as potential project data. Parser warnings about an unrecognized tag can print a
  URL from the file. The CLI test with a tagged pubspec URL checks the combined logs and result.
- Stage the checked Mercury archive for the CI and Yarn helpers. Verify `tests/test_findings_ci_conditions.py`
  and `tests/test_forgejo_gitea_actions.py` before changing YAML or expressions. Mercury supplies the
  [manifest facts](../../daodan/core/premap/mercury_manifests.py) directly. Check that a disabled bot
  or a private preset cannot suppress extraction, invoke npm or open a host.
- With npm locks, check the selected root, link exclusions and member paths in `tests/test_mercury.py`.
  The independent check in `preparation/node.py` reads the effective lock again before restoration.
  A catalog entry can have many consumers with different scopes. Exercise the security report with
  `tests/test_security_sources.py` and keep the origin of each consumer.
- A limit has to count the same things where it is set and where it is checked. Mercury's room for lockfiles counted
  packages, the launcher counted edges too, so ordinary lockfiles together lost the whole scan. Both now count every row.
  Try a change to either with files whose packages depend on each other: lockfiles without dependencies hide the difference.
- Give a list that a file of the project decides to `append` of `mercury/src/common/helpers.ts`, never to `push(...list)`.
  V8 throws at about 120,000 arguments, and a `RangeError` outside a file's own `try` ends the whole scan.
  **Example.** One `package.json` of the shop has 130,000 rules in `overrides`. Its rules are a gap, and everything else is
  read. Before, the shop lost every technology and package.
- Add a version of a lockfile's format to `mercury/src/lockfileFormats.ts` only once a reader reads it, with the line of the
  tool's source that accepts it. Then count the gaps on the lockfiles of the corpus before and after: a new one on a file
  that its tool accepts is an error of the table.
- Test a limit by what it bounds. The test of the memory limit asked for ten seconds on the clock, and failed at 10.3 on
  GitHub while the reader stopped where it should. It now asks how much memory the module took.
- Ship only the archive that the `package` job of `mercury.yml` uploads. `npm pack` takes the bundled packages
  from `node_modules/.package-lock.json` while no folder is newer, and that file has no `files` list, so files the
  packages exclude go in ([register](../upstream-gaps.md#register-of-forks-and-gaps)). `verify-package.mjs` removes
  it before packing. The job compares the whole `node_modules` with the shipped archive: a difference there is a
  different package, never noise to exclude.
  **Example.** The same commit is packed twice. Right after `npm ci` the archive has 22 source maps more than
  after the tests, which write in `node_modules` and make npm read each `package.json`. The CI comparison names
  the 22 files and the release waits for the archive of the job.
- Review the OSV-Scalibr that Mercury compiles. The pin once watched another revision, and the comparison answered that
  nothing had changed while two linked packages differed. [`refresh.py`](../../mercury/upstream/README.md#review-an-update)
  now refuses that, and a copy that a `replace` puts in its place. It asks `go list -deps` which packages are linked.
- Compare two readers by what each name stands for, never by how many there are. Of the 970 Docker names that Renovate
  alone gave, 927 were Debian and Alpine packages of a `RUN`. Of its 838 GitHub Actions names, 286 were labels of
  `runs-on` and 379 tools of a `with` input. Seventeen images were really lost, and all of them are read again, the
  last two from an `Earthfile`. Follow a name from the line of its file to the code that uses it before you call it a
  loss, and look for it in the map before you call it kept: of 123 of those 379 tools the map does not have the version
  that the CI asks for ([counts by rule](../../benchmarks/mercury-kiri/README.md#names-and-toolchains-by-rule)).

  **Example.** The old reader listed `curl` among the shop's images, because the Dockerfile runs `apt-get install curl`. The
  new one does not. Nothing is lost: `curl` was never an image.

## How a tool is composed in Daodan

A fully supported tool (level `5/5`) is not a single monolith. It is assembled from up to seven small, separated parts
across two execution zones — **the host**, where Daodan reads files strictly as inert text, and **Kiri**, Daodan's
isolated container engine, where project tools and code run.

```mermaid
flowchart LR
    subgraph Host["Host (read-only data, never runs project code)"]
        S1["1-2 · File inventory & AST"] --> S3["3 · Mercury"]
        S3 --> S4H["4a · Static manifest readers"]
    end
    subgraph Kiri["Kiri container (isolated copy + transparent gateway)"]
        S4H --> S4C["4b · Official tool models"]
        S4C --> S5["5 · SCIP indexers"]
        S5 --> S6["6 · Entry points (framework tools + Noir)"]
        S6 --> S7["7 · Prepare, build, observe tests & start app"]
    end
    subgraph Out["Verified records on host"]
        S7 --> S8["8 · Graph, flows & system map"]
        S4C --> S9["9 · Dependency advisory check"]
    end
```

**Example.** The shop's `web/` folder holds a `package.json` and a `pnpm-lock.yaml`. On the host, Stack Analyzer sees
`pnpm` (step 3) and opens the Node static readers (step 4a), which list scripts and lockfile origins without running
anything. Inside Kiri, pnpm lists its workspace (step 4b), restores dependencies with scripts off then rebuilds them
(preparation), `scip-typescript` links calls (step 5), Next.js lists routes (step 6), and step 7 verifies tests and
starts the server on its port. Step 9 compares the recorded package versions against advisories without touching the
repository again.

| Part | Where it lives | What it owns |
| --- | --- | --- |
| 1 · Recognition (step 3) | `mercury/` + [`daodan/data/build-tools.json`](../../daodan/data/build-tools.json) | Identifies technologies from the file inventory on the host. Where a tool has a gate in `build-tools.json`, only a recognized name enables its step 4 sources; ungated sources look for their trigger files in every project. |
| 2 · Static readers (step 4 host) | `daodan/core/build_units.py`, `premap/*_lock.py`, `*_tests.py`, `*_start.py`, `command_nodes.py` | Fast scan on the host: parses manifests, lockfiles and shell scripts with tree-sitter or stdlib parsers, records `package_origins` for step 9, and never executes project code. |
| 3 · Native model (step 4 container) | `daodan/core/premap/<tool>.py` + `container_runner.py` (`TOOLS`) | Runs the official tool in Kiri (`npm query`, `cargo metadata`, `gradle help`, `cmake` File API, `make -pnk`) and writes `premap.json`. **Only step 4 may write `premap.json`** (#137). |
| 4 · Preparation specialist | `daodan/core/preparation/<tech>.py` (`TECHNOLOGIES`, 20 modules) | Knows how to pick and install toolchains (`mise`, Corepack, wrappers), restore dependencies (`RESTORES`), cap CPU/memory (`WORKERS`, `WORKER_OVERRIDES`, `VERSION_RULES`), and supply planner guidance (`PLANNING`). |
| 5 · Indexer (step 5) | `daodan/core/indexers/<lang>.py` | Runs the SCIP compiler/analyzer (`scip-typescript`, `scip-python`, `scip-java`, `scip-kotlin`, `scip-rust`, `scip-go`, `scip-dotnet`, `scip-clang`, `stylesheet`) lightest-first. Step 5 runs *before* step 6 (#50) so desktop/entry extractors can walk the call graph. |
| 6 · Entry-point extractor (step 6) | `daodan/core/entry_points/` | Asks framework tools (`next`, `nuxt`, `sveltekit`, `react-router`, `angular`, `astro`) and OWASP Noir for routes/templates, and finds desktop handlers over the step 5 graph. |
| 7 · Observer & runner (step 7) | `daodan/core/dynamic/` (`recipe.py`, `runner.py`, `app.cjs`, `module_runtime.py`, 7 recorders) | Predicts readiness ([start recipe](../specs/module-preparation-and-start.md#the-start-recipe)), runs builds and tests under exact call recorders, starts the app, verifies readiness and explores its UI. |

Step 9 (`daodan/security/`) never scans files, parses manifests or runs build tools: it consumes the inventory recorded by
steps 3–7 and compares versions exclusively through `daodan/core/versions.py` (#41).

---

## From files to running commands: four sources and the AI boundary

**Example.** The shop contains a `scripts/seed.sh` shell script, an `api/manage.py` with `if __name__ == "__main__":`,
and a `README.md` saying *"run `python manage.py runserver`"*. Without AI, Daodan records `seed.sh` and `manage.py` as
command nodes and starts neither automatically (so it never runs a seed or installer script by accident). With AI on,
the planner reads those command nodes alongside the README, proposes `python manage.py runserver` citing both lines, and
shows it as *proposed* until the person approves it.

### The four programmatic sources (without AI)

Under the [18 December 2026 decision](../adr/2026-12-18-take-programmatic-commands-from-four-sources.md) (#99),
commands discovered without a model come **only** from:

1. **Build tools, package managers, toolchains and manifests** (e.g. `package.json` scripts, `Makefile`/`justfile`/`Taskfile` targets, `Cargo.toml` binaries, `Gradle`/`Maven` apps, `Go` `main` packages, Compose services, Dockerfiles).
2. **Launch files (`.sh`, `.bash`)**: parsed with tree-sitter Bash (`shell.run_lines`, skipping function bodies) into **command nodes** (`bash <path>`), **never** automatic starts. Windows `.bat`/`.cmd`/`.ps1` and suffixless scripts are intentionally unread on Ubuntu Kiri.
3. **Source code (narrow exception)**: top-level Python `if __name__ == "__main__":` (`python <file>`) and `__main__.py` (`python -m <pkg>`) as command nodes, plus Python desktop starts whose reachable call graph imports a GUI toolkit (#48, #49).
4. **CI definitions** (GitHub, Forgejo and Gitea Actions, GitLab CI and SourceHut Builds): runnable Ubuntu jobs, test steps, services and APT installations. A runnable CI job with no recognized test is marked `tests: false` (`untested`) so the planner sees it without flooding gaps.

It is expected that Daodan finds fewer starts without AI (15 of 100 corpus projects returned `no_start_command` in the
24 December native run). Never add project-shaped filename heuristics (such as guessing `run.sh` or `start.sh`) to raise
native counts.

### What stays deterministic vs what belongs to AI

- **Always deterministic (never delegated to AI):** steps 1–2 (file inventory, AST), step 5 (static SCIP graph), step 9
  (CVE/version matching), **all toolchain version discovery and selection** (even in correction rounds), container/display/PTY/network mechanics, and verification of every AI citation.
- **Where AI assists (under mechanical checks):** undocumented build/test/start commands (`module_commands` planner with
  its 56 [planner cards](planner-cards.md), on by default via `skills=both`), distinguishing utility Dockerfiles
  (`ui-tests`, `loadgenerator`) from served apps, judging candidate service host call sites, consolidating system maps
  and functional flows, and semantic UI exploration.
- **Planner invariants & correction loop (#37, #71, #82, #108, #194):**
  - The planner emits one closed, ordered plan per unit across 9 item types (`toolchain`, `packages`, `restore`, `ci_step`, `service`, `env`, `command`, `test`, `start`). Every item's citation (`has`, `rests_on`, node ID) is checked mechanically; an installation can **never** become a `command`, `test` or `start`; overflow launch files are listed by node ID (`app/build.sh:build.sh`, fixed in planner v15, #108).
  - Proposed starts stay `proposto` and never replace a native start automatically unless the same unit explicitly cites its ID in `set_aside` with a reason (and no other unit confirms it).
  - In correction rounds (`KIRI_CORRECT=3`), Daodan sends per-voice outcomes (`voices`) plus a masked failure tail (`log_withheld` if masking fails). Runs blocked by `host_denied` or `approval_required` never enter correction. To avoid infinite retries (#194), unchanged plans are detected by ordered item IDs (`_runs`, ignoring `why` prose), repeated failures normalize digits/hex to `#` (`_steady`), start exit codes are preserved, and `SO FAR` echoes each start's `surface`.
  - Malformed model responses retry once with the exact schema violation, then stay open in `discovery.unanswered`; 3 consecutive refusals abort review (#160).

---

## How versions and toolchains are resolved

**Example.** The shop pins Node `22.14.0` in `checkout/.nvmrc` and leaves `catalog/` unconstrained. Daodan installs
`22.14.0` in `checkout/`'s own `bin/` scope and asks `mise latest node` for `catalog/`'s scope. If `checkout/` says
nothing about `npm`, it keeps the `npm` shipped with Node `22.14.0` instead of installing `npm@latest` on top of it.

Every project toolchain follows the [23 December 2026 decision](../adr/2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)
(`preparation/__init__.py:_requests`, `versions.tool_request`):

1. **Nearest declaration wins (`nearest_toolchains`):** per folder, the closest declaration at or above it applies; at the same depth, a native file (`.nvmrc`, `.python-version`, `rust-toolchain.toml`, `global.json`, `go.mod`) beats the image of a `Dockerfile` or of a Compose file, whatever its name (`compose.dev.yaml`, `docker-compose.override.yml`). A step of a pipeline that works in `web` states its version for `web`, not for the root (`base.stated_for`). A Dev Container's version counts only where no other file of that folder, or of one that holds it, names a release of the tool (`base.project_first`). The version a module shows follows the same order (`module_derive.attach_toolchains`): of the files one module answers for, its own folder's come before those below it, and in one folder what names no release to take comes last: a tag such as `alpine`, or the oldest release that a manifest admits (`rust-version`). **Example.** The shop has `v24` in `.nvmrc` and `FROM node:lts-alpine` in its `Dockerfile`: the module shows Node v24. On 2 January 2027, once Daodan read more Dockerfiles, four projects of the corpus showed the image's version instead (navidrome, epic-stack, dex, litestar-fullstack). **Open:** in one folder the version that a CI job sets up still goes before the project's own file. **Example.** With 22 in `.nvmrc` and an Ubuntu job on Node 20 Daodan takes 20, and a gap names the 22 ([backlog](../backlog.md), «La CI prima del file del progetto»).
2. **Specificity order (`pin > name > range > minimum > default`):**
   - **Exact or partial pin (`24.3.1`, `24`, `24.3`):** wins over names and ranges. Two compatible pins (`24` and `24.21.0`) merge to the narrower one (`_fuzzy`). Of two incompatible pins or names in one run, the first is installed and the other fails with `toolchain_unavailable` (*one version per tool per run*). A container image's version comes after every version the project states itself, whichever reader found it first: with Node 18 in `.devcontainer/devcontainer.json` and Node 20 in a workflow, the run gets Node 20.
   - **Channel name (`lts`, `lts/iron`, `latest`, `stable`, `nightly`):** passed to `mise` (`2026.11.8`, SHA-256 verified), translating the aliases of nvm and of GitHub's setup actions that `mise` does not accept on the CLI (`preparation.CHANNELS`): `node`/`stable`/`current` -> `latest` and `lts/*` -> `lts` for Node, `stable` -> `latest` for Go. The same word is not the same alias for each tool: `rust@stable` goes as it is. On 27 December 2026 the word `stable` in a CI left Fyne and Supersonic without a Go, and so without a build and a window, and Fyne without a model too. A long-term support line keeps its slash from the file to mise. Mercury first refused a version with a slash, so until 2 January 2027 the `.nvmrc` of `caprine` (`lts/hydrogen`) and of `elk` (`lts/*`) said nothing. Beside a number the name loses, and since the same day [the check before a restore](build-tools/families/node.md#node-choice-and-pin) no longer asks for it: it had refused the Node that Daodan chose, and `caprine` got no package. **Example.** The shop's `.nvmrc` says `lts/jod`. Kiri installs the newest Node 22, also when a newer Node exists.
   - **Docker image variant tag (`alpine`, `lts-alpine`, `bullseye`):** names a variant, not a release -> `toolchain_unavailable`, never silently rewritten to `latest`.
   - **Range (`>=20`, `^1.1`, `20.x`, `1.24.x`, `11.0.x`, `>=3.10,<3.13`):** resolved inside Kiri by the ecosystem's own resolver (`preparation.RESOLVERS`): npm's `semver` over `mise ls-remote <tool>` for `node`, `npm`, `bun`, `deno`, `go` and `dotnet` (`SEMVER_TOOLS`, `601849ce`), and pinned `uv python list --only-downloads --offline` for `python`. A pin alongside a range must satisfy it (`versions.constrain_tool`).
   - **Minimum (`MINIMUMS`):** `go.mod` / `go.work` specify a minimum Go release; Daodan's bundled Go (`1.27.3`) satisfies it if already `>=`, or it composes with a CI range (e.g. `1.24.x`) as `>=<min>` (`601849ce`).
   - **Rust's minimum.** The [Cargo manifest](https://doc.rust-lang.org/cargo/reference/rust-version.html) gives the oldest Rust a package supports. Keep `rust-version` in the inventory. Exclude it from installation requests before choosing the toolchain. An explicit toolchain still wins, otherwise mise selects the latest stable Rust. A module shows the minimum only where its folder states no other Rust, and the minimum does not silence the one of a Dev Container.
   - **CMake's minimum (`cmake_minimum_required`):** says which release is too old, not which one to install: the tool counts as unconstrained, and the latest release keeps the minimum's policies ([decision](../adr/2026-12-27-meet-a-projects-minimum-with-the-latest-release-and-the-tools-own-switch.md)).
   - **Unconstrained tool:** Kiri runs `mise latest <tool>`, admitting **only numeric stable releases** (never RC/preview/empty; failure -> `toolchain_unavailable`).
3. **Coupled tools & incompatible lockfile generations (24 December 2026, `603b86fc`):**
   - When a project constrains a parent runtime (Node 14/16/18) and does **not** declare its bundled manager (`npm`), keep the bundled manager instead of installing `@latest`.
   - A lockfile format never sets a minor/patch version, **except** where two major generations are mutually incompatible (`yarn.lock` carrying `# yarn lockfile v1` without `.yarnrc.yml` uses `yarn@1`, never Berry `yarn@latest`; a `pnpm-lock.yaml` in format 6.0 with no exact pnpm declared uses `pnpm@9`, because pnpm 10 and later refuse it: `PNPM_LINES`, [ADR](../adr/2026-12-26-let-the-lockfile-format-bound-an-undeclared-pnpm.md)).
4. **Daodan's internal tools stay separate from project tools:** Daodan's pinned Node (`24.22.3` in Kiri, `22.23.4` on host), `uv` (`0.11.28`), Temurin JDK (`17.0.21+9`), Go (`1.27.3`) and Rust (`1.99.1`) run Daodan's helpers and indexers without colliding with project scopes.
5. **Version-specific tool bugs (`VERSION_RULES`):** the single declared exception to anti-overfitting (`AGENTS.md`, 11 December 2026). A row `(package, range, variable, value)` enters a specialist only with all four: version read by the official tool, documented parameter read from published upstream source, real benchmark measurement, and a test + row in [`docs/upstream-gaps.md`](../upstream-gaps.md).

---

## Rules that came from mistakes

Each rule cost at least one wrong run or broken release. They hold for every tool.

| # | Rule | What happened |
| --- | --- | --- |
| 1 | Fix the shared mechanism, never one client at a time | Java, Yarn, npm, Electron, apt and BusyBox `wget` each got bespoke proxy hacks, and the next client (`gpg`, `localhost` healthcheck) failed again (#219). The [transparent gateway](#network) replaced all of them (#221, #225) |
| 2 | Honor the project's version and never overwrite bundled tools with `@latest` | Paperless-ngx locked Python `>=3.11` with uv and got 3.15.3, breaking `hiredis` (#220). `npm@12.2.3` broke Node 14 (`robot-shop`), Node 16 (`transmission`) and Node 18 (`caprine`) (`603b86fc`). `java@latest` (JDK 27) broke Maven/Gradle pre-map on 3 projects (`D28.6`) |
| 3 | Restore and run with the same environment, and isolate cross-phase vars | pnpm saw `CI=true` in run and not in restore, re-installed and died with `EPERM` (#170). `UV_FROZEN=1` broke `uv sync --locked` (W3 C6). Cargo recorder env leaked into child test processes ([ADR 26/12](../adr/2026-12-26-run-a-test-that-timed-out-under-callgrind-once-at-normal-speed.md)). CI test-step vars leaked into app starts |
| 4 | A failed test does not stop the start of its module | Starts in Healthchecks, NormCap and Paperless were lost because a suite was red. The start is always attempted (only failed `environment` or `build` stops it) and marked `not_verified` (#101, #171) |
| 5 | An open port is not an answer; track sessions, not process groups | Bank of Anthos (`gunicorn`) opened port 8080 before loading the app (#214); `sveltekit-realworld` returned HTTP 500 on `/` and timed out (#71); `pnpm >= 12.6` spawned its own process group (`astro-paper`, #71). Readiness requires two HTTP responses (any status except 502/503/504) from a process in the `setsid` session |
| 6 | A gap with a cause, never silence — and a run closes nothing static | Unread CI steps disappeared (#39, #42); dynamic observations falsely flipped incomplete static graphs to `complete=True` (W2 C1, W4 C1); failed network/env runs poisoned caches (W3 C3) |
| 7 | Size every tool by its container (and WSL 2 VM), never by the machine | Next.js `<16.5.0` spawned 19 workers in 10 GB (`chakra-ui`); `scip-python` fixed its Node heap at 1536 MB in a 10 GB container (#181); Windows containers exceeded the WSL 2 VM's RAM (#189); shell wrappers exiting `0` hid cgroup OOM kills (W3 C2) |
| 8 | Deliver real authorized `.env` values in Kiri and mask *before* truncating | Placeholder `.env` broke SQLAlchemy/Pydantic on `microblog` and `full-stack-fastapi`; truncating before masking cut passwords in half; masking short values (`0`, `PORT`) corrupted `app-0.json` and start URLs (#214, #217, #229, W3 C1) |
| 9 | Keep host binaries strictly confined off the analyzed checkout | Windows `shutil.which` + `cwd=repo` could execute a planted `rg.exe`/`claude.bat` (#78, #170); Windows 8.3 `TEMP` paths (`RUNNER~1`) tripped symlink confinement (#177). Every host tool needs a trap test (`test_codebase_map_host_programs.py`) |
| 10 | Write the decision rule before the measurement, and remove what fails it | Auto-installing `pkg-config` `-dev` packages helped 3–4 of 12 projects against a rule of 8 (+42% time, 3 timeouts) and was reverted (#80). Regex review triggers (#184) and browser layout-shift timing (#196) were likewise removed |
| 11 | Never regenerate `premap.json` on read, and never mix static/dynamic ownership | Steps 5–7 and the App silently overwrote build models with fast scans (#137). Stack Analyzer stays static-only (hosts/connections live in Daodan, [ADR 13/12](../adr/2026-12-13-find-addresses-and-connections-in-daodan-not-in-the-stack-recognizer.md)). Step 9 stays inventory-only (#41) |
| 12 | Parse code with tree-sitter and guard untrusted YAML/JSON | Hand-written readers broke Cargo/CMake/.NET (#38, #111); YAML alias expansion turned 501 bytes into 1 GB RAM (#176); `re` usage is capped per module (`test_codebase_map_patterns.py`, #213) |
| 13 | Inspect the static plan and run non-Verify suites you touched before merging | `Verify` on `develop` is intentionally minimal. PRs #146, #221 and `D28.6` uncovered 17+ red non-Verify tests and regressions (`alacritty_terminal`, `paperless-ngx` Python 3.15.3) visible offline before any real run |
| 14 | Start a [real proof](../development.md#real-proofs) only when the owner asks, one case before many, and repeat only the lost case | `modal.yml` paid GitHub runners to idle-wait for Modal (#102). Modal is no longer used (26 December 2026): the proofs run on GitHub's own runners, started by hand |
| 15 | Keep PRs small and scoped per wave; never combine unrelated waves | Mega-commit `e7bbd476e` (169 files across W2–W4) introduced circular imports, exceeded TS regex cap and added 4 untested failing tests |
| 16 | The files a reader needs are declared beside its code (`PROJECT_FILES`, or `files`, `extensions` and `reads` in the scanner), never in a second list, and a test compares the two | The inventory chose its files from Daodan's format register alone, so 99 of the 321 file names and extensions the rules of Stack Analyzer `1.27.6-daodan.32` give never reached the scanner (`nginx.conf`, `Rakefile`, `.hs`): the technology was missing and no gap said why. The same defect was inside Daodan: the CI reader looked for `gradlew`, which no list collected, so `./gradlew test` was dropped without a gap. Since 30 December 2026 `daodan formats criteria` writes one register from both sources, the scanner's suite records every file a reader opens, and the manual inventory test names what a scan of the copy loses ([ADR](../adr/2026-12-30-collect-files-from-one-register-its-consumers-declare.md)) |
| 17 | Read the position of a syntax node by index (`node.start_point[0]`), never with `.row` or `.column` | In tree-sitter 0.26.0 the two attributes lend the number without a reference. Python shares one copy of the numbers up to 256, so a short file is safe, and a command past line 257 frees memory still in use. The process ends later, at an unrelated line, with a segmentation fault and no Python error: 3 runs out of 8 on one workflow of `primer-react`. Repeat with `PYTHONMALLOC=debug`, which makes it certain (`tests/test_findings_ci.py -k leaves_the_memory_whole`). [Corrected upstream in 0.26.1](../upstream-gaps.md#register-of-forks-and-gaps) |

**Example.** The shop stores an HTTPS URL with a password in JSON. The secret check can hide the
entire URL. The settings reader removes credentials and paths, then checks the origin again before
publishing it. A YAML alias of a password field stays hidden even under a public key.

For rule 12, visit YAML nodes once in source order, including withheld subtrees. Read only scalar
values. Run the [address reader checks](https://github.com/acaprino/daodan/actions/runs/52924714196)
with `sites=unit:test_address_readers` when changing the parser or secret handling.

**Example.** The shop writes a token and its host as two strings, `"https://canary" + "@git.example.org"`. Read alone,
the first names a site called `canary`.

Inside a text, a part of a password or a second address can read as a host. Before changing the pattern of an address in
`address_sites.py`, add to its tests a password cut in each place and a list without blanks. Read the same invented
addresses with the old code and the new one: what the old one withheld stays withheld. Then count the hosts that real
projects gain and lose, and repeat `sites=unit:test_address_sites` and `sites=test_flow_addresses,test_replacement_coverage`.

Time the pattern too. Where it can read one part in two ways, each part doubles the time, and a line with a few dozen
tags (`https://shop.<b>.<b>.<b>…`) never ends. `test_the_time_to_read_grows_with_the_length_of_a_text_and_of_a_list`
holds such a line. After any change to `address_sites.py`, the addresses of a project already analysed are read again,
because the reader digest covers the file.

**Example.** Two functions pass different hosts to one payment helper. A trace that starts at
the helper cannot choose a caller. A selected profile can also remove one of those calls.

For Step 8 keep caller arguments on the resolved call and intersect them with traversed edges.
Check the full source file before retaining a literal argument. Repeat `sites=unit:test_address_bindings`
after changing the wrapper, deployment, secret or profile readers. Include the saved map because the
same set of functions can carry different addresses across profiles.

**Example.** A shop reads `process.env.PAY_HOST` in one file and `process.env["PAY_HOST"]`
in another. Both should identify the key. A function parameter called `process` gives no such proof.

For Node, check the exact root occurrence. A read of the whole `process.env` expression can
start at the same column and carry the symbol of `env`. Combining both symbols as candidates
for `process` loses the bracketed key. [TypeScript declaration merging](https://www.typescriptlang.org/docs/handbook/declaration-merging.html)
can also give the same global several occurrences. [The real index](https://github.com/acaprino/daodan/actions/runs/53008368728)
gave two terms and a namespace at the root. Require a value and agreement across every
root occurrence. Repeat `sites=unit:test_node_property_needs_the_index`.

**Example.** A Python shop imports `environ` as `settings` and reads `settings.get("PAY_HOST")`.
The method can belong to a generic mapping. Check the indexed receiver at its own position.

With `scip-python@0.6.8` the [real index](https://github.com/acaprino/daodan/actions/runs/53032209386)
identified both direct and aliased receivers as `python python-stdlib 3.11 os/environ.environ.`.
An earlier fixture used `os/environ.` and passed [simulated index checks](https://github.com/acaprino/daodan/actions/runs/53030870289) while the
[pinned replay](https://github.com/acaprino/daodan/actions/runs/53030873825) reported `missing-key`.
Check the grade inside the log. Repeat `benchmarks/service-hosts/indexed.py::test_mapping_index`
on **Real containers on Windows** when updating the indexer or its symbol table.

**Example.** A Python shop commits a `.env` file with `POSTGRES_USER=postgres`. `scip-python`
exits `0` and writes `out/index.scip`, whose protobuf strings contain `postgres` from third-party
symbols. Container scrubbing withholds the original binary. A separately rechecked partial
index can retain evidence from unaffected documents.

In `daodan/core/indexers/runtime.py`, `outcome()` must receive the indexer's top-level `gaps`
list (for `python.py`, `typescript.py`, `go.py`, and `rust.py`) because `python._outcome()` pops
`run["gaps"]` before calling `runtime.outcome()`. Without passing `gaps`, a withheld index was
misreported as `"scip-python wrote no index (exit code 0)"` (seen on `hungnguyen0508/FSDS` in
[run 53047144872](https://github.com/acaprino/daodan/actions/runs/53047144872), fixed in `7a66b788a`
and verified in [run 53053279934](https://github.com/acaprino/daodan/actions/runs/53053279934)).
Surface `output_withheld` directly in `reason` when recovery fails. For Python and TypeScript,
exercise [whole-record exclusion](../adr/2027-01-01-keep-only-complete-safe-scip-records.md)
with `repositories.py::test_partial_index[1]`. Require `scip_records_withheld`, a partial
index and the actual environment read and conditional profile in the diagnostic.
For Compose environment matching in Step 8 (`address_settings.py` + `address_bindings.py`), cover
both mapping and `- KEY=VALUE` sequence syntax (never bare `- KEY`), select only a unique nearest
build context with no conflicting declaration for that key in a broader enclosing context, and
include `address_settings.py` source text in `address_sites._reader_digest()`. Repeat
`sites=unit:test_address_bindings` after any change.

**Example.** The shop's tests fail because a courier sandbox is offline. Rule 4 applies: Daodan still starts the shop,
shows the page that answered and marks the module `not_verified`, with the failed test beside it.

**Example.** The shop serves its pages through `docker/nginx.conf`, a file nothing of Daodan's reads. Rule 16 applies:
the name `nginx.conf` comes from the export of the Stack Analyzer release, so the inventory records the file, the
scanner receives it and the person sees nginx. A rule added to the scanner without `daodan formats criteria` fails its
workflow, and a reader of Daodan that looks for an undeclared file name fails `tests/test_file_criteria.py`.

**Example.** The shop's `.github/workflows/shop.yml` gives the scanner a `.github` directory. The scanner
reports directories as `file`, so comparing that path only to file names lost all 16 directory rules.
Check the [placed mentions](../architecture/steps/03-recognize-stack.md#signs) as well as raw scanner output
with `test_the_real_scanner_reads_the_same_files_through_the_inventory`.

---

## Network

**Recognized by.** Nothing: every program in a container run passes through the gateway with no proxy configuration of
its own.

```mermaid
flowchart LR
    Proc["Any process in Kiri\n(npm, uv, mvn, cargo, BuildKit, wget...)"]
    Proc -->|"UDP :53 (RO /etc/resolv.conf)"| DNS["Gateway DNS\n>=2 labels -> gateway IP\n1 label -> NXDOMAIN (uses pod /etc/hosts)"]
    Proc -->|"TCP :443 (normal TLS)"| SNI["Gateway SNI Relay\nblind TCP relay, zero MITM"]
    Proc -->|"TCP :80"| APT["Gateway HTTP :80\nONLY apt dists/ & pool/ GET/HEAD\n1 req/conn · all else -> 403"]
    SNI -->|"In package-managers.json\nor user-approved"| Pub["Public internet only\n(private/LAN IPs blocked)"]
    SNI -->|"Unknown host"| Hold["Hold up to 10 min/host\nAsk person in App"]
```

**Correct today.** The run's proxy is the
[transparent gateway](../adr/2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md) (`egress_proxy.py`,
stdlib-only, `uid 65532`, 128 MiB, `MAX_CONNECTIONS=256`, `net.ipv4.ip_unprivileged_port_start=0`). Because Kiri `0.3.2`
refuses `--dns` on internal networks and pod joiners, `container.py` mounts a per-run `resolv.conf` volume read-only
over `/etc/resolv.conf` (declared limit: a step rewriting `/etc/resolv.conf` fails on that line). No tool receives
`HTTP_PROXY`, `HTTPS_PROXY`, Maven `settings.xml` proxy blocks, Yarn/npm proxy configs, `NODE_USE_ENV_PROXY` or
`--proxy-server`. If you are about to add one, the defect is in the gateway.

| Traffic | Result |
| --- | --- |
| TLS on port 443 to a canonical registry (`daodan/data/package-managers.json`) or approved host | passes (global public IPs only; private/LAN IPs refused as `host_denied`) |
| TLS on port 443 to an unknown host | held up to 10 minutes *per host* (#166) while the App asks the person (`always`/`block` in local approvals; `once`/`no` per analysis) |
| Plain HTTP on port 80 | immediate `403` without asking, except single-request `GET`/`HEAD` on `dists/` or `pool/` of an allowed `http://` apt archive |
| `gpg --recv-keys` over `hkp`, NuGet CRL/OCSP over HTTP | `403` (`host_denied`). Over `hkps` (443) `gpg` passes |
| Port 3128 (`CONNECT <host>:443`) | reserved exclusively for Daodan's passive OWASP ZAP route |
| Any other port, SSH, UDP/QUIC, literal IP, TLS without SNI | no route; fails silently and never prompts |
| Upstream `OSError` on an allowed host | logged as `@@daodan-unreached` (`MARK_UNREACHED`), **never** `@@daodan-refused` (#225), preventing false `host_denied` and Node seed cache invalidation |
| Upstream socket established | [One contact per connection](../architecture/services/container-and-egress.md#wire-protocol), without an application call site |

**Example.** A Python indexer needs a public download. If Kiri asks for the host and preparation stops
pending an answer, the result is an unmeasured site. In the [index comparison](../../benchmarks/service-hosts/README.md#can-step-5-resolve-the-four-remaining-sites)
the analysis answers once for public requests, records each decision and forgets it on exit.
Keep the product's list of preapproved hosts unchanged.

**Problems met.**

- The initial port-80 relay checked only the first `Host` header, allowing HTTP/1.1 keep-alive/`Upgrade` smuggling across
  shared CDNs. Fixed to gateway-fetched single-request apt files only (#221).
- Half-pool `hold()` overflow previously logged `MARK_REFUSED`, and `premap.egress_state` synthesized `http://` prefixes
  for port 80 that never matched `egress.requests` (#225).
- A single shared approval deadline made late hosts time out in seconds (#166); fixed to independent 10-minute deadlines.
- `secret_env` holding a private hostname leaked that hostname in clear inside approval prompts (Codex 15/12); prompts
  that would disclose a private value now stay closed with a cause.
- Tests on real projects without a host answer wasted 20 minutes on timeouts. Automated runs use `--dangerously-allow-all-hosts`
  (`KIRI_AUTO_APPROVE=1`: answers *allow once* per public host for that analysis only, *no* for private IPs, never edits
  preapproved lists).
- **Measured on 24 December 2026 across 100 real corpus projects:** **0 gateway errors** across 663 one-time approvals
  on 124 unique hosts; all 33 `host_denied` across 5 projects were expected port-80 refusals (NuGet CRL/OCSP,
  `metadata.google.internal`, synthetic test domain). 31 of 234 corpus projects still ask for plain HTTP downloads, which
  stay closed: an [open limit of the decision](../adr/2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md#consequences).

**Not yet measured.** The [decision's evidence](../adr/2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md#evidence) lists what has not run on a real Kiri, and what has
not run anywhere.

**Example.** The shop's Dockerfile downloads a font with `wget https://fonts.example.org/a.zip`. The build pauses, the
App asks for `fonts.example.org`, and the person allows it once. Written with `http://`, the same line fails at once
with `403`, and allowing the host does not change that.

**Example.** An async TLS call reaches the gateway and the client opens a socket.
Matching that socket to a separate DNS lookup by order could assign the wrong caller.
Keep the origin unknown. Repeat the [single-event controls](../../benchmarks/connection-sites/README.md)
before enabling any observer on a new Python or Node version. A phase describes when
the transport opened, even when a background process opened it.

**Reference tests.** `tests/test_egress_proxy.py`, `tests/test_codebase_map_egress.py`, the
[local trial](../../benchmarks/transparent-gateway/README.md) and `RealEngineSmokeTest` in
`tests/test_codebase_map_container.py` (gate `CONTAINER`).

### Container sizing, CPU/memory, secrets and the start recipe

- **Sizing (`container.shape`):** up to 4 CPUs and 16 GiB (or as many CPUs as free RAM fits at 2.5 GiB/CPU), capped on
  Windows to the running WSL 2 VM's real memory and proportional CPUs (#179, #189; `scip-rust` keeps its 8 GiB floor).
  Every preparation/execution shell pins affinity with `taskset -cp`, computes `DAODAN_CPUS` with
  `env -u OMP_NUM_THREADS -u OMP_THREAD_LIMIT nproc` (so GNU `nproc` ignores OpenMP overrides), and exports each
  specialist's `WORKERS`/`WORKER_OVERRIDES`. OOM kills are checked via `/sys/fs/cgroup/memory.events` `oom_kill` even
  when a wrapper exits `0` (W3 C2).
- **Real `.env` files, encrypted vault and masking-before-truncation (#217, #218, #228, #229):**
  - Every `.env*` file (including `.env.example` and `docker-compose.env`) is scanned by `daodan.secrets.engine` before
    slicing, caching or defaulting.
  - Authorized values and mounted files live in the portable encrypted vault (`secrets.daodan-vault`, `scrypt` + `Fernet`)
    and reach only the authorized container/phase via `file_env` or an in-memory file (never CLI argv), preserving file vs
    process precedence (`tests/test_kiri_dotenv.py`).
  - Output pipeline order: capture internal markers (`DAODAN-CODE`, `oom_kill`, planned start port, bounded
    `@@daodan-step-<token>` / `@@daodan-apt-<token>` marks) -> scan full output for missing env var names -> replace
    all known private values (including short PINs/booleans and trimmed forms, preserving JSON keys and exempting
    Daodan's closed fixed `/daodan/out` filenames `_DAODAN_OUTPUT_PATH` from path rejection while still scrubbing their
    contents and blocking project-created private paths) -> truncate -> re-scan with `daodan.secrets.engine`
    (failure -> `output_withheld`). Verified across all 12 channels by `tests/test_secrets_channels.py` (`D16.4`) and
    short-`.env` path/marker regression in `tests/test_codebase_map_container.py`.
- **Start recipe & readiness (`recipe.py`, `app.cjs`, #202–#206, #214):** before building, `recipe.Needs` gathers
  command, port, variables (`VARIABLE_SOURCES`: CI with services -> `.env.example` -> K8s manifests -> person), mounted
  files and companion services once, predicts `ready`, `to_verify` or `incomplete` (previewed statelessly in the App via
  `POST /api/app/foresee`), and logs prediction + outcome in `dynamic-runs/app/attempts.jsonl` (never values/args/output).
  Every start runs in its own `setsid` session; web readiness needs two HTTP responses >=1 s apart (any status except
  502/503/504) from an owned listening socket (`app.cjs` `members()` walks both session and `ppid` closure so detached
  `setsid` children stay owned and stopped, and `waitReady()` prefers the start's own listener over unowned outbound
  URLs printed in logs such as Eureka `8761` or an upstream service); untargeted CLI/worker commands report `completed`
  (exit 0) or `running` (alive at deadline), never *"Avvio non riuscito"* (#171).

---

## Node and its package managers

Cards: [Node family](build-tools/families/node.md) · [npm](build-tools/npm.md) · [pnpm](build-tools/pnpm.md) ·
[Yarn](build-tools/yarn.md) · [Bun](build-tools/bun.md) · [TypeScript](build-tools/tsc.md) ·
[Angular CLI](build-tools/angular-cli.md) · [monorepos](build-tools/families/js-monorepos.md)

### How Node projects are composed and prepared

1. **Manager choice (`npm_start.runner`, `node_prepare`):** nearest lockfile (`pnpm-lock.yaml` > `yarn.lock` >
   `bun.lock`/`bun.lockb` > `npm-shrinkwrap.json`, unless the folder asks for npm 12 > `package-lock.json`), then `pnpm-workspace.yaml`, then nearest
   `packageManager`, else `npm`. A restore root is a folder with `package.json` having no ancestor `package.json`, or
   having its own lockfile, unless an ancestor workspace lists it. A folder with `dependencies` covered by neither
   workspace nor restore emits `restore_failed` (*"no workspace above names this folder"* — seen on `graphiql`,
   `uptime-kuma`, `simplenote-electron`). Local `file:`/`link:`/`portal:` escaping `/work` emits `local_dependency_refused`.
2. **Script reading (`npm-start`, `npm-tests`):** parses Bash with tree-sitter (`premap/shell.py`). Takes ports only
   from literals (`--port N`, `-p N`, `PORT=N`; wrappers like `cross-env` hide port and `needs_build`). Sets
   `needs_build` for `next start`, `nuxt start`, `vite preview`, `astro preview`, or `node <unbuilt file>`. Excludes
   test/lint scripts from starts (`NOT_STARTS`) and only explicit watch flags (`--watch`, `--watchAll`, `-w`, `--ui`,
   `--inspect-brk`) from tests (`vitest` and `react-scripts test` run once under `CI=true`, #111). `npm-tests` follows
   chained scripts up to 3 levels.
3. **Two-phase restore + shared seed volumes (`node_preparation.py`):** phase `node-restore` installs with
   `--ignore-scripts` (for npm, after malware-only `npm_refusal`, [ADR 19/12](../adr/2026-12-19-refuse-known-malicious-releases-through-the-producer-before-dependency-code-runs.md), #132); phase `node-generate` runs the
   manager's `rebuild` under `timeout 600` (`generation_failed` if exceeded). The first consumer creates shared seed
   volumes (`clone-node`) reused offline by step 4 (`tsc`, `angular-workspace`, `nx`, `lerna`, `turbo`), step 6 (`next`,
   `react-router`, `nuxt`, `sveltekit`, `angular`, `astro`), step 5 (`scip-typescript`), and step 7 (bypassed for Bun or
   runs with CI variables/services).
4. **Recording & indexing:** step 5 runs `@sourcegraph/scip-typescript@0.6.2` on Daodan's Node (`24.22.3`, heap 4/5 RAM,
   generates root `tsconfig.json` extending `tsconfig.project.json`, `@vue/language-core@3.3.14` fallback,
   `typescript_unbound.js` capped at 4 regexes #213). Step 7 preloads `NODE_OPTIONS="--require .../javascript_record.js"`
   (`@babel/core@7.29.7`, without breaking serialized `page.evaluate` functions W3 C5) and runs every recorded script with
   the **restore manager** ([ADR 22/12](../adr/2026-12-22-run-recorded-package-tests-with-the-restore-manager.md)). A
   script of Vitest, Jest, Playwright or Node's test runner also gets the
   [reader of its count](languages.md#progress-of-the-tools-without-a-card).

| Tool | Recognized by | Started with | Correct today |
| --- | --- | --- | --- |
| [Node](build-tools/families/node.md#node-choice-and-pin) | `.nvmrc`, `.node-version`, `engines.node`, image tags | a `mise` scope of its own per folder, else the latest stable release | Ranges use npm's `semver` over `mise ls-remote`; `NVM` maps `node`/`stable`/`lts/*`; each CI step/module gets its exact folder scope |
| [npm](build-tools/npm.md#commands-daodan-runs) | `package.json`, `package-lock.json`, `npm-shrinkwrap.json` | one model call per workspace root (npm's own `loadLocalPrefix` and `npm query`); a clean install with scripts off, then a rebuild | Keep the npm shipped with a constrained Node (`603b86fc`). Resolve npm separately only for `packageManager`, `engines.npm` or unconstrained Node. A folder with `npm-shrinkwrap.json` and no npm of its own gets npm 11: npm 12 does not read the file (`NPM_LINES`). Public lock malware check blocks before install (#132) |
| [pnpm](build-tools/pnpm.md#commands-daodan-runs) | `pnpm-lock.yaml`, `pnpm-workspace.yaml`, `packageManager` | Corepack, with one home per pnpm version; pnpm's recursive project list; a frozen install with scripts off | `CI=true` in restore as in run (#170). Version from `packageManager`, then exact `engines.pnpm`, then the newest pnpm that reads the lockfile: pnpm 9 for format 6.0, else the latest. C YAML loader with alias-bomb guard (#176) |
| [Yarn](build-tools/yarn.md#commands-daodan-runs) | `yarn.lock`, `.yarnrc.yml`, `packageManager` | Corepack; Yarn's own workspace listing; a locked install without builds, then a rebuild, each in its Classic or its Berry form | Without nearest `packageManager` naming Yarn: exact `engines.yarn`, then `yarn@1` for `# yarn lockfile v1` without `.yarnrc.yml`, else `yarn@latest` (`603b86fc`). Nested Yarn under another ancestor manager uses isolated `COREPACK_HOME` + `COREPACK_ENABLE_STRICT=0`. PnP lays out `node_modules` for step 5 only (`build_edited`) |
| [Bun](build-tools/bun.md#commands-daodan-runs) | `bun.lock`, `bun.lockb`, `packageManager`, `bun test` | a frozen install with scripts off and no rebuild (`lifecycle_scripts_not_run`); a JSC inspector shim for `bun test` | Excluded from shared seed volumes; starts not wrapped by JS recorder; shim steps aside on `--parallel` or custom inspector |
| [TypeScript (`tsc`)](build-tools/tsc.md#commands-daodan-runs) | `tsconfig*.json` (gate `typescript`) | the project's own `tsc` through `TSC_WRAPPER` (Daodan's pinned one as fallback); `tsc`'s resolved configuration and `getPathsBasePath` (#111); a build-mode compile that installs nothing | Runs `svelte-kit sync` or `nuxt prepare` before step 5 when extending `.svelte-kit/*` or `.nuxt/*`; `.d.ts` beside `.ts`/`.tsx` gets no doc |
| [Angular CLI](build-tools/angular-cli.md#commands-daodan-runs) | `angular.json`, `.angular.json` | `daodan-angular-workspace` (resolved through `@angular/cli` under pnpm) and `daodan-angular` (`@angular/compiler`); the project's own `ng` for serve, build and test | Never defaults port to 4200; fails on Yarn PnP (`no node_modules/.bin`) |
| [Nx](build-tools/nx.md#commands-daodan-runs), [Turborepo](build-tools/turborepo.md#commands-daodan-runs), [Lerna](build-tools/lerna.md#commands-daodan-runs) | `nx.json`/`project.json`, root `turbo.json[c]`, `lerna.json` | the project's own binary (Nx's project graph, Turborepo's dry run, Lerna's package list); tests run live with each tool's cache off | `tests_run_elsewhere` deduplicates covered package `test` scripts except Playwright/Bun (#111). Lerna `<7` runs `lerna bootstrap --ignore-scripts`; `>=7` has no bootstrap |

**Problems met.**

- **npm on an old Node (`603b86fc`).** `npm@12.2.3` failed with `EBADENGINE` on Node 14 (`robot-shop`), `(0, U.tracingChannel) is not a function` on Node 16 (`transmission`) and `ERR_REQUIRE_ESM` on Node 18 (`caprine`).
- **Vue's tool on the project's old Node (1 January 2027).** Case 13 of `evidence30` states Node 16. npm installed
  `@vue/language-core` after that Node was first on the path and failed with the same `tracingChannel` error, so no Vue
  component was indexed. Daodan installs its own tools on its own Node before the project's comes first.
- **One error in a tsconfig, no TypeScript index (1 January 2027).** The same project extends `.nuxt/tsconfig.json`, which
  Nuxt writes and git does not hold. scip-typescript stops at any configuration error and wrote no index at all.
  `nuxt prepare` now writes the file, and `typescript_config.js` gives scip-typescript what TypeScript could read
  ([tsc](build-tools/tsc.md)). Tests: `tests/test_typescript_config.py`.
- **Yarn Classic opened with Berry (`603b86fc`).** `bootzooka`, `gotify` and `asynqmon` hit auto-migration (`YN0087`) and aborted under `--immutable` (`YN0028`).
- **Nested folder with another manager (`603b86fc`).** `beekeeper-studio` (`apps/ui-kit/examples/*` Yarn under root `pnpm`) failed Corepack strict mode until given isolated `COREPACK_HOME` + `COREPACK_ENABLE_STRICT=0`.
- **pnpm 11.5.3–11.28.0 `CI` mismatch (#170).** Re-installed before `pnpm run` and hit `EPERM` (`paperless-ngx`).
- **pnpm 12 on a lockfile in format 6.0 (26 December 2026).** `next-subscriptions` declares no pnpm. The latest one refused
  its file (`ERR_PNPM_BROKEN_LOCKFILE`), Next.js was not installed and no page could be listed. pnpm 9 is the last that
  reads the format (`PNPM_LINES`).
- **pnpm 12.6+ process group escape (#71).** `astro-paper` and 8 other repos put scripts in a new PGID; fixed via `/proc/<pid>/stat` session ID.
- **Workspaces, catalogs & provenance (#42, #155, #169, #173, #174, #176).** Owning workspace manager runs its own model; parent `.npmrc` never applies to nested npm/Bun lockfiles; `catalog:` entries and aliases read from `node_modules`/catalog files; YAML alias bomb blocked.
- **Overrides joined by hand (2 January 2027).** The first join walked the lockfile with rules written here. It missed a
  request by tag, by Git range or by folder and a rule under a range that the chosen parent does not meet, and gave
  wrong places on random projects, all with green tests. npm's own classes now
  [build the tree](../upstream-gaps.md#node-override-selectors). Never match a rule again in Python. Attribute a place to
  the units built from the manifest that holds the rule, not to each unit of the folder. After a change run
  `npx vitest run src/rules/spec/nodejs` in `mercury/`, `tests/test_mercury.py` and the
  [Node replay](../../benchmarks/mercury-kiri/README.md#node-overrides).
- **Arborist's old errors.** An edge of Arborist keeps the error it had before its rule changed: ask `satisfiedBy` again.
  Two rules that lead a package back to itself fill the stack of npm 12.2.3 itself, which is a refused field and not a
  broken lockfile.
- **A setting that never arrives (2 January 2027).** Mercury's command read `legacy-peer-deps` from `.npmrc` and all its tests
  were green. In Daodan the file never reached it, because the inventory leaves out what holds credentials. Try a new
  input through `stack_recognition.ensure`, not through the command alone. The lockfile now says it
  ([how](../upstream-gaps.md#node-override-selectors)).
- **A replay that agreed with itself (2 January 2027).** The first check of the 82 lost associations built a graph with the
  npm unit alone, so no other unit could ever receive one, and compared Mercury with Mercury's own digest. Take the
  units from a recorded run and the expected answer from the package manager.
- **A private folder in the restored home stops the next container (2 January 2027, open).** The restore leaves folders
  that only its user opens: `.config` in `navidrome`, `.cache/swc-native-65532` in `bootzooka` and `plausible`, `.nx` in
  `nx-examples`. `clone-node` copies them as they are. `own` then runs `chown -R` as root with `CHOWN` alone, which
  cannot read them, and the run ends (`own.log`). The four projects get neither `tsc` nor the installed packages of npm.
- **Turborepo `< 2.1.0`** ignores `TURBO_ENV_MODE=loose` (`nothing_recorded`). **Lerna `< 7`** previously overwrote `owners[root]` (fixed W3 C6; legacy bootstrap can still bypass `MAL` refusal, #132).
- **Electron as `root` (`601849ce`).** `npm exec electron .` / `pnpm exec electron .` crashed with `SIGTRAP`
  (`Running as root without --no-sandbox is not supported`) on `caprine` and `beekeeper-studio` when started without
  browser exploration; fixed by exporting `ELECTRON_DISABLE_SANDBOX=1` and probing the window on `DISPLAY=:99` (see
  [Desktop windows, Electron and Tauri](#desktop-windows-electron-and-tauri)).
- **A reporter of Daodan's in Vitest and Jest (26 December 2026).** Vitest 3.0.9 with Vite 6 gave a reporter in a plain
  folder to the project's Vite, which refused a file outside the project, and no test ran. From a folder named
  `node_modules` Vitest loads it as it is. Their option takes the place of the configuration's reporters, so the reader
  names those again. With one worker Jest runs the tests in its own process, where they saw the added words in
  `process.argv`: the reader takes them away.
- **A reporter of Daodan's in Node's test runner (26 December 2026).** Node reads `--test-reporter` before it loads any
  file, and one in `NODE_OPTIONS` stopped each script that names its own: Node wants a destination for each. So the
  reader starts the same process over with `process.execve`. A second process would have needed the signals passed on. A
  reporter written as an asynchronous generator lost the last lines of a stopped run, and a `Transform` does not.

**Example.** The shop pins Node 18 and says nothing about npm. Daodan installs Node 18 and keeps the npm it ships with.
Its legacy `ui/` folder has a Yarn 1 lockfile without `.yarnrc.yml`, so Yarn 1 restores it with `--frozen-lockfile` in
an isolated `COREPACK_HOME` and the lockfile stays untouched.

**When it changes.** For npm, check the oldest Node it supports (`test_toolchain_defaults.py`), the lockfiles it stops
reading (`NPM_LINES`) and [Arborist's classes](../../mercury/upstream/README.md#the-parsers-of-the-package-managers).
For pnpm, check `verifyDepsBeforeRun`, process-group handling, the lockfile formats its changelog drops (`PNPM_LINES`)
and the forms of `registries` in `pnpm-workspace.yaml` (`registrySettings.js` of `@pnpm/config.reader`). For Yarn, check
`@yarnpkg/parsers` (`3.1.0` in Mercury `1.27.6-daodan.36`), Classic v1 detection and Corepack strict mode. For `tsc`,
re-record `tests/fixtures/premap/outputs/tsc_alias.json` in a container. For Bun, check lockfile format and JSC
inspector. For Vitest, Jest and Playwright, run `tests/test_tool_progress.py -k node` with `DAODAN_TRY_NODE` on a folder
where the new version is installed. For Node's test runner, run it with the new Node first on the `PATH`.

**Reference tests.** `tests/test_toolchain_defaults.py`, `tests/test_codebase_map_preparation.py`,
`tests/test_codebase_map_shared_node.py`, `tests/test_security_sources.py`,
`test_verified_web_module_follows_its_processes_into_a_process_group_of_their_own` in
`tests/test_codebase_map_dynamic_app.py`, `tests/test_real_package_build_tools.py`,
`tests/test_real_monorepo_build_tools.py` (gate `BUILD_TOOLS`), `tests/test_tool_progress.py` (with `DAODAN_TRY_NODE`,
and gate `CONTAINER`), `benchmarks/mercury-kiri/native/test_01_npm.py` (gate `NPM_OVERRIDES`), and
[`pnpm-version`](../../benchmarks/pnpm-version/README.md).

### Next.js, web frameworks and stylesheets

- **Next.js route discovery.** `next typegen` exists since `15.5.0` and gives a page of the Pages Router no address, so
  the list comes from the functions `next build` starts from
  ([decision](../adr/2026-12-26-list-nextjs-routes-with-the-functions-its-build-uses.md)). They are not documented and
  modules move: `isInterceptionRouteAppPath` has had three places since `14.0.4`. At each new minor, add its case to
  [`version-cases.json`](../../benchmarks/tool-coverage/version-cases.json) and run `tests/test_next_versions.py` on it. Exit 4
  names the function that is missing.
- **`next typegen` is not the test of a page.** It names a JavaScript page in no block and gives a layout one of its own.
  The addresses to compare with are the ones in the build's `app-path-routes-manifest.json` and `pages-manifest.json`.
- **Next.js build workers.** Below `16.5.0` the build counts host CPUs (`os.cpus()`, 19 workers in 10 GB
  on `chakra-ui`). `VERSION_RULES` sets `CIRCLE_NODE_TOTAL=$(( DAODAN_CPUS + 1 ))`.
- **SvelteKit / SSR HTTP 500:** `sveltekit-realworld` returned 500 on `/` without a backend -> now `ready` under RFC 9110 (#71).
- **Vendored JS/CSS & `stylesheet` analyzer:** Linguist-vendored files stay in the snapshot so `TSX -> CSS -> @import`
  chains survive (#147); 7 CSS/SFC parsers run together in one container run (min 1.5 GiB, #24).

---

## Python

Cards: [Python family](build-tools/families/python.md) · [uv](build-tools/uv.md) · [pip](build-tools/pip.md) ·
[Poetry](build-tools/poetry.md) · [tox](build-tools/tox.md)

### How Python projects are composed and prepared

1. **Always `uv`, never `pip` CLI ([ADR 28/11](../adr/2026-11-28-install-python-environments-with-pinned-uv-and-never-run-pip.md)):** Daodan's pinned `uv` (`0.11.28`, SHA-256) creates every environment,
   resolves PEP 440 Python ranges offline (`uv python list --only-downloads`), parses newer Python syntax on the host
   (`-I -S`, step 2), builds wheel-only index envs (step 5), and installs plain `requirements.txt` (step 7).
2. **Static manifest reading (`python_build.py`, `requirements.py`):** reads `pyproject.toml`, `setup.cfg` (handling
   `ConfigParser`'s `:` delimiter for extras markers, #49) and literal `setup()` calls via AST without ever running
   `setup.py` (files without a `setup()` call emit no unit, #142). Entry-point precedence: `[project.scripts]` /
   `tool.setuptools.dynamic` > `setup()` > `setup.cfg`. Follows `-r` includes to the last, as pip reads them.
3. **Interpreter & environment sharing (#166, #220, [ADR 23/12](../adr/2026-12-23-share-the-prepared-python-environment-within-each-module.md)):** picks `.python-version` if present, else the newest
   release in the intersection of folder ranges (including `uv.lock`'s workspace range); conflicting ranges ->
   `python_unavailable`; suites needing different Python versions run in separate containers. Within one module, checks,
   linked CI steps and starts share one venv (`/daodan/state/venvs/<16hex>`).
4. **Indexing & recording:** step 5 (`scip-python` 0.6.8 from the owner's fork + `pyright@1.1.414`, min 2 GiB, Node heap **4/5 of container
   memory** #181) installs wheels only (`--only-binary :all:`) and neutralizes `.pth`/`sitecustomize`/`usercustomize`
   (`_inert`). Step 7 (`dynamic-record-python`) uses `sys.monitoring` via `PYTHONPATH` `sitecustomize.py` (requires
   Python `>= 3.12`; brings `pytest 9.1.1` if absent -> `runner_brought`). `WORKERS` sets `PYTHON_CPU_COUNT`,
   `PYTEST_XDIST_AUTO_NUM_WORKERS` and `UV_CONCURRENT_BUILDS` (CPython `<= 3.12` ignores `PYTHON_CPU_COUNT`).

| Tool | Recognized by | Started with | Correct today |
| --- | --- | --- | --- |
| [Python](build-tools/families/python.md#which-interpreter) | `.python-version`, `requires-python`, `uv.lock` range, tox `base_python` | an interpreter from `mise` or `uv` | Explicit version file, else intersection of all folder ranges (including `uv.lock`). Suites with distinct versions get separate containers (#166) |
| [uv](build-tools/uv.md#commands-daodan-runs) | `uv.lock` beside `pyproject.toml` | `uv export` and `uv tree` on the frozen lock; a locked `uv sync` of every workspace package, without installing the project | Must unset `UV_FROZEN` so `--locked` succeeds (W3 C6). Preserves local edges without locked version (#142). VCS retry drops failing Git packages (`vcs_not_installed`) |
| [pip](build-tools/pip.md#commands-daodan-runs) | `*requirements*.{txt,in}` and `requirements/*`, in a dot folder those Git tracks; `pyproject.toml`, `setup.py` | Daodan's pinned `uv`: `uv pip compile` with index annotations (step 4) and `uv pip install` (step 7) | Installs non-standard filenames (`requirements/base.txt`, `requirements-dev.txt`); if combined install fails, retries root alone (`DAODAN-ALONE`) with a gap (#166). VCS retry via `--overrides without-vcs.txt` |
| [Poetry](build-tools/poetry.md#commands-daodan-runs) | `poetry.lock` beside `pyproject.toml` | `poetry show` as JSON (every locked package and what requires it, then the top level); an install without the project itself | Lockfile format does not set Poetry version. Mercury reads PEP 621 `requires-python` alongside the Poetry constraint (#49). No VCS retry |
| [tox](build-tools/tox.md#commands-daodan-runs) | `tox.toml` > `tox.ini` > `[tool.tox]` > `[tox:tox]` | `tox list` and `tox config` of every environment; environments created without running tests in the preparation; a run that skips the package install and passes the worker caps through `TOX_OVERRIDE` | Prefers direct `pytest`/`unittest` unless tox substitutions/factors or explicit user selection. Env `< 3.12` -> `python_too_old`. Custom `pass_env` or `tox.toml` can drop worker caps |
| [pytest, unittest, Django](build-tools/families/python.md#tests-and-apps-step-7) | config, CI step, test files | the project's own command under `python_record.py`. For unittest and Django it names [the reader that counts the tests](languages.md#progress-of-the-tools-without-a-card) | Exit 5 or exit 0 with only skipped/deselected summaries (pure pytest log) -> `no_tests` (#39). Wrapper failing before tests -> `tests_not_started` ([ADR 22/12](../adr/2026-12-22-separate-process-outcomes-from-observation-coverage.md)) |

**Problems met.**

- **Wrong interpreter on `uv` (#220).** Dropping `uv.lock`'s range installed Python `3.15.3` and broke `hiredis` in
  `paperless-ngx`.
- **Platform groups in `uv.lock` (#311).** Using `Marker.evaluate` fills absent facts from the host.
  Pass the isolated target to `evaluate_prepared` in `versions.py`. Check the advisory too, since an
  inactive manifest declaration can otherwise restore its group. Run `tests/test_mercury.py -k uv`,
  `tests/test_codebase_map_indexers_ts_py.py -k uv` and `tests/test_security.py -k inactive_python`.
- **`UV_FROZEN=1` (W3 C6)** conflicted with `--locked` on `uv 0.11.28`; fixed by `/usr/bin/env -u UV_FROZEN`.
- **Trailing-folder `.in` matching (#173 -> reverted #174).** Matching compiled `requirements.txt` to `.in` files by
  trailing directory name risked cross-project provenance errors; uses explicit `-o`/`--output-file` headers only.
- **Requirements in a hidden folder.** `tqdm` installs `.meta/requirements-build.txt` and `.meta/requirements-test.txt`.
  Step 1 left the folder out, so ten declarations never reached Mercury, the map or step 9. Neither name that folder in a
  criterion nor [open every dot folder](../adr/2026-12-30-collect-files-from-one-register-its-consumers-declare.md#alternatives-considered).
  Run `tests/test_findings_perimeter.py` and
  `tests/test_codebase_map_premap_python_manifests.py -k "dot_folder or constraint or limit or url"`.
- **A file on disk outside the perimeter.** The `requirements` source reads an included `.in` from disk, and read files
  that Git ignores. It now asks `Inventory.perimeter` first.
- **`-c` does not say that nobody installs the file (2 January 2027).** A package that only a `-c` file names first reached
  step 9 as one the project asks for. Then every file cited with `-c` became a list of limits, and lists that an image, a
  pipeline or pip-tools' layers install lost their packages with no gap. `pip_commands.installed` now asks the commands,
  and a file with no answer stays a list of requests. Run
  `tests/test_codebase_map_premap_python_manifests.py -k "limit or constraint or layer or own_also"`.
- **A hidden requirements file is no mark of a project (2 January 2027).** Once step 1 read `.ops/requirements.txt`, it took
  the place of the environment of `app/`, gave a JavaScript project a pytest suite and hid a `unittest` command of the
  Makefile. It now only gives its packages to a suite that something else declares. Run
  `tests/test_codebase_map_python_environments.py`, `tests/test_codebase_map_premap_python_tests.py` and
  `tests/test_codebase_map_dynamic_python.py`.
- **A password in the words of a gap (2 January 2027).** pip's parser does not look at the disk, so every line with a `/`
  that it cannot read passed for a local path, `pip.conf` lines with an address included, and the gap repeated it. Gaps of
  a requirements file now give the number of the line. Mercury took any sign after a name for a constraint and gave
  `password = ...` as a package, and took the rest of `acme==1.0 password=...` for a version. An address written in the
  place of a version, in the manifest of any language, gives none: one rule holds where the rows of every source are
  joined (`_is_address`). Run `tests/test_codebase_map_premap_python_manifests.py`,
  `tests/test_codebase_map_premap_packages.py -k address` and Mercury's `src/rules/spec/python/lockfile.test.ts`.
  **Open:** the secret check, which reads each gap before it is written, does not know the password of a `git+ssh://`
  address. A gap that quotes the text of a manifest can show it: name the file and the line instead.
- **One constraint, two spellings (2 January 2027).** `>=4,<8`, `<8,>=4` and PEP 508's `(>=4,<8)` are one constraint. The
  join compared the text and kept a conflict, or a second row where two groups ask for the package. Compare with
  `versions.library_request`, and add no spelling rule elsewhere. Run `tests/test_versions.py` and
  `tests/test_codebase_map_premap_packages.py -k "spelling or spells"`.
- **`PyGObject` and `pycairo` (#49).** Need `SOURCE_BUILDS` `-dev` packages before restore and Ubuntu `girepository-1.0`
  typelib lookup from AST `gi.require_version()` (enabled `gtimelog`).
- **Recorder perf & signal wakeup (#45, #53).** Caching installed distribution metadata once per process (`PACKAGES`)
  cut Qt mark latency from 1.5–2 s to 0.01 s; `signal.set_wakeup_fd` wakes `SIGUSR2` inside C event loops.
- **`coverage run` wrapping `django test`.** `coverage run ... manage.py test` (e.g. `healthchecks` when its CI
  targets `ubuntu-26.04`) previously ran as a raw script and exited 127 when `coverage` was absent. `python_tests.unwrap_coverage_django`,
  `dynamic/python.py` and `module_runtime.py` now strip `coverage run` (and outer env runners) while preserving
  `manage.py test` or `-m django test`.
- **`scip-python` looked stuck while it installed libraries (25 December 2026).** On `minimind` step 5 stayed on one line
  while `uv` downloaded `torch` with its CUDA libraries, and the person stopped it. Nothing was added for `uv` or for
  Python: the step under way now shows [what its container does](../architecture/services/container-and-egress.md#how-a-long-step-goes),
  the same for every tool. A tool's own count enters only through
  [the contract](../architecture/analysis-playbook.md#report-the-progress-of-a-tool), and `uv` gives none.
- **`scip-python` that never ended, and one that overflowed (1 January 2027).** Three projects of `evidence30` spent
  over half an hour in one file's types and had no Python index. They got numpy 2.6.0, four days old, because their
  version is open or has no wheel: the old Pyright inside scip-python 0.6.8 compares its array types without an end.
  With scipy 1.18.1 it overflows its stack instead. A longer limit changes nothing. Daodan installs
  [a fork with the repair](../adr/2027-01-01-install-scip-python-from-the-owners-fork.md). A run that is still silent for three
  minutes, or ends with an error (scipy with numpy 2.6.0), is followed by
  [one without the packages' stubs](build-tools/families/python.md#the-index-step-5).
  To find such a file, `benchmarks/scip-indexing/replay.py::test_where` asks the stuck Node process what it is
  evaluating. At each release of scip-python, or of numpy and scipy, run `benchmarks/scip-indexing/packages.py`.
- **A pytest plugin that stopped the tests it counts (25 December 2026).** Named in `PYTEST_PLUGINS`, it made pytest fail
  wherever the project's command drops `PYTHONPATH`. It is now an installed plugin on that path: without the path pytest
  does not see it, and only the count is missing. A retry ends the same test twice, so it counts names. Under
  `pytest --cov` with no source named, coverage.py measured the plugin with the project, whose threshold failed.
  `pragma: no cover` is not enough, because a project's own `exclude_lines` takes its place: the reader runs under a name
  no file has, which coverage.py never measures.
- **A count that would have stopped a project's `test` command (26 December 2026).** To count Django's tests Daodan adds
  `--testrunner`, once the changed command has answered for its help. A `test` command of the project's own, with no such
  option, answered too: `argparse` prints the help before it refuses an argument it does not know. Its tests would have
  ended with «unrecognized arguments». Daodan now looks for the option in the help, and where it is not there it starts
  the command as it was.
- **Still open** for these tools: the
  [priorities of the full run](../../benchmarks/module-runtime/priorities.md#open-after-later-runs).

**Example.** The shop's `api` has a `uv.lock` saying `>=3.11`, and the newest Python is 3.15. Pinned `uv` lists 3.14 as
the newest release it carries in that range; Daodan installs 3.14 and every locked package has ready builds.

**When it changes.** A new `uv` brings a newer built-in CPython list, which moves open-range projects overnight. Run the
`uv` suite plus one project with compiled extensions before raising `UV`. For a new pytest, Python or Django run
`tests/test_tool_progress.py -k "pytest or unittest or django"` with `DAODAN_TRY_PYTHON` on a Python that has it.

**Reference tests.** `tests/test_codebase_map_python_environments.py`, `tests/test_codebase_map_premap_python_tests.py`,
`tests/test_codebase_map_premap_python_manifests.py`, `tests/test_codebase_map_premap_poetry.py`,
`tests/test_codebase_map_premap_tox.py`,
`tests/test_codebase_map_dynamic_python.py`, `tests/test_tool_progress.py` (with `DAODAN_TRY_PYTHON`, and gate
`CONTAINER`), `tests/test_kiri_dotenv.py` (gate `DOTENV`),
`tests/test_uv_local_paths.py` (gate `UV_PATHS`), `tests/test_dynamic_workers.py` (gate `WORKERS`),
`benchmarks/mercury-kiri/native/test_03_python.py` (gate `PIP_REQUIREMENTS`), and
`tests/test_real_package_build_tools.py` (gate `BUILD_TOOLS`).

---

## JVM

Cards: [JVM family](build-tools/families/jvm.md) · [Maven](build-tools/maven.md) · [Gradle](build-tools/gradle.md) ·
[sbt](build-tools/sbt.md) · [Ant](build-tools/ant.md) · [Clojure CLI](build-tools/clojure-cli.md)

### How JVM projects are composed and prepared

1. **Base JDK & `JAVA_USER_HOME`:** the image packs Temurin `17.0.21+9` (`UNPACK_JDK`). Because the JVM reads
   `user.home` from `/etc/passwd` (where `uid 65532` has no entry) and ignores `HOME`, Daodan always sets
   `JAVA_TOOL_OPTIONS="${JAVA_TOOL_OPTIONS:-} -Duser.home=$HOME"` so `.m2` and `.gradle` live inside `/daodan/state/home`.
   Container CPU/RAM sizing uses `-XX:MaxRAMPercentage=80.0 -XX:+UseContainerSupport -XX:ActiveProcessorCount=$DAODAN_CPUS`
   and `-Dorg.gradle.workers.max=$DAODAN_CPUS`, with `PIDS=4096`.
2. **Verified wrappers:** Daodan never executes untrusted `gradlew`/`mvnw` download logic directly. It validates
   `distributionUrl` against official hosts (`services.gradle.org`, `repo.maven.apache.org`, `repo1.maven.org`) and
   checksums on the host, then replaces the wrapper in Kiri with a 2-line shim. A build error naming a newer JDK/vendor
   retries once (`jdk_from_build_error`). Zero proxy flags or Maven `settings.xml` proxy files since #221.
3. **Indexing & recording:** `scip-java 0.14.2` + `scip-kotlin` (`KotlinAsk.kt`, min 5 GB) cover **Maven and Gradle
   only** (requires `javac >= 17`; older targets retry once on 17 with `jdk_unsupported`/`build_edited`). Step 7
   attaches Daodan's ASM `9.11.1` agent via `JAVA_TOOL_OPTIONS=-javaagent:...` for Maven, Gradle, Ant and sbt (not
   Clojure); if Surefire or Gradle `Test.environment` wipes env vars, the run emits `not_observed`.

| Tool | Recognized by | Started with | Correct today |
| --- | --- | --- | --- |
| [Maven](build-tools/maven.md#commands-daodan-runs) | `pom.xml`, `maven-wrapper.properties` (gate `maven`) | the effective POM from `maven-help-plugin`; `go-offline` of `maven-dependency-plugin`; tests offline, failing at the end; a start by `spring-boot:run` or `exec:java` | Verified wrapper governs version (else declared or latest). Each aggregator owns only its direct members (#142). Inactive profile POMs stay declared as gaps (`efd467bfc`). Prep resolves Surefire provider with dummy `-Djvm` so no test runs during prep |
| [Gradle](build-tools/gradle.md#commands-daodan-runs) | `settings.gradle(.kts)`, `build.gradle(.kts)`, `gradle-wrapper.properties`, `libs.versions.toml` (gate `gradle`) | Gradle's `help` task under Daodan's init script (`gradle_model.gradle`), with no daemon; `dependencies`; the Test tasks offline; a start by `bootRun` or `run` | One run per nested build; disables Configure on Demand (`4bd85822a`); skips TestKit fixture projects in resources (#111). Missing daemon JVM properties stays `toolchain_undeclared` until model answers |
| [sbt](build-tools/sbt.md#commands-daodan-runs) | `build.sbt`, `project/build.properties` | sbt in batch mode: `projects`, then `show thisProject` of each by its build URI; `update` and `Test/compile` in the preparation; `test` | Encoded build URI avoids cross-build ID collisions; keeps earlier projects when a later `show` fails (`model_partial`, #111). No step 5 index |
| [Ant](build-tools/ant.md#commands-daodan-runs) | `build.xml` | `AntModel.java` (Ant's own `ProjectHelper.configureProject`); `ant` with the chosen target | Picks first target in declaration order containing direct `junit`/`junitlauncher` (`dd2427345`); omits `-*` and empty targets. No restore, no step 5 |
| [Clojure CLI](build-tools/clojure-cli.md#commands-daodan-runs) | `deps.edn` | tools.deps' own `create-edn-maps` on the project's EDN alone; a restore that downloads the aliases' dependencies and runs nothing; an alias invoked with `-M` or `-X` | No step 5 index and no step 7 test observer |

**Problems met.**

- **Late test hosts.** Surefire and Foojay toolchains contact `archive.apache.org` / `api.foojay.io` at test time; both
  pass once approved.
- **Properties edge cases (#111).** Fixed multiline `\` continuations and non-property lines in wrapper `.properties`.
- **Multi-module Maven reactor `-pl` without prior `install`.** Running `mvn -f .. -pl mall-admin spring-boot:run`
  failed with `DependencyResolutionException` on sibling `-SNAPSHOT` modules (`mall`, 4 modules) when
  `APP_COMPILE["maven"]` only ran `mvn -B test-compile`. App preparation now runs `mvn -B -DskipTests install` so
  sibling reactor JARs land in `$HOME/.m2` before the module starts.
- **Pinned Gradle wrappers under `java@latest` (`R-0017`).** Running `mise latest java` (JDK 27, class file major
  version `71`) on Gradle wrappers without an explicit `java` toolchain broke `actual` (Gradle `9.5.0`) in Step 4 and
  `klaxon` (Gradle `7.3`) in Step 5 (`restore_failed`), because Gradle `< 9.8.0` does not support running on JDK 27.
  `container_runner.plan` now uses `wanted_jdk` for JVM pre-map tools and `preparation.jvm.default_java` keeps bundled
  Temurin JDK 17 whenever a `gradle` version is pinned (`for_tool` excludes `gradle` pins from Maven; plugins needing
  JDK `> 17` still retry upward via `gradle.asked_jdk` / `_newer`).
- **Gradle's total under the configuration cache (25 December 2026).** `taskGraph.whenReady` is not called when the tasks
  come from the cache, so a total kept in the init script is missing from the second run on. It is now a parameter of the
  build service that hears the tasks end, which the cache keeps. Gradle 6 does not import `GradleVersion` in an init
  script: the full class name holds in every version.
- **Gradle's listener hears more builds than one (25 December 2026).** It hears the tasks of `buildSrc` and of every build
  taken in with `includeBuild`, which are not in the total: the count went past it and stayed at 100%. Only the tasks of
  the main build's own graph count now. Gradle 6.1 fails such a build as soon as the listener is there, and 6.9.4 does not:
  the count starts from 6.9.4.
- **A listener beside Gradle's own JUnit launcher leaves tests out (26 December 2026).** Before Gradle 9, tests on the JUnit
  Platform run also without `junit-platform-launcher` in the project: Gradle brings one, whose class loader does not see
  the project's classes. With Daodan's listener on the class path a run then reported 1 of its 18 tests, and passed. The
  listener goes there only beside the project's own launcher.
- **Under the configuration cache a `doFirst` cannot change the class path of the tests (26 December 2026).** Gradle fixes it
  before the task runs and ignores the change without a word. The listener is added when the task graph is ready, as a
  provider: read at that moment, the class path could ask for the jar of a project not built yet.
- **Surefire makes a plan for each class of JUnit 3 and 4 (26 December 2026).** So it is since 3.6.1, to keep less in memory
  (`JUnitPlatformProvider.runsOneClassAtATime`). On JavaPoet the page went from «42 di 122 test, 34%» back to «4 di 16 test,
  25%»: the totals of single classes, in a run of 389 tests. A plan of one such class now has no total, and from the second
  plan of a JVM the count goes on without one. Surefire tries the failed tests again with another launcher: what the JVM has
  counted is kept in a static field.
- **The `mvn` on the path is not always in Maven's home (26 December 2026).** Where mise installed Maven, it is a wrapper
  that Daodan wrote in `/daodan/state/tools/bin`. The `lib/ext` for the extension comes from the home that `mvn --version`
  says.
- **The latest JDK is ahead of the project's Kotlin plugin (27 December 2026).** On JDK 27, Kotlin 2.2.20 writes for the
  JVM 24 and Java for 27, and the plugin stops with «Inconsistent JVM-target compatibility». Ask it for a warning in the
  `gradle.properties` of the run's Gradle home (`kotlin.jvm.target.validation.mode`). Do not use the variable
  `ORG_GRADLE_PROJECT_<name>`: a shell drops a variable whose name has dots.
- **Maven's effective POM never shows an import (2 January 2027).** `DefaultModelBuilder` interpolates the POM, takes each
  entry of type `pom` and scope `import` out of `dependencyManagement` and puts the BOM's entries in. The `verbose`
  comments name the model that wrote each version, and they are the only proof of the release. Two things take them
  away. A plugin loaded as an extension makes Maven 3.9.0 to 3.10.1 read its POM first, without the lines, and the
  project gets that BOM from the cache of models: the eight POMs of `quarkus-super-heroes` had 2,176 entries each and
  no mark. Maven's own property `maven.defaultProjectBuilder.disableGlobalModelCache` gives the marks back. Maven 3.10.2
  keeps the two models apart, and 4 ignores the property. A BOM that only imports others, as
  `spring-cloud-dependencies`, never has a mark: the release that the POM writes stands only where no `-D` of `.mvn`
  names its property and no other import of the same BOM is in the POM. Never compare a release with itself: with no
  mark the first version of this reader called it proven.
- **A mark has the version as the POM writes it (2 January 2027).** `ModelProblemUtils.toId` reads it before a property has
  its value: in a project at `${revision}` the marks say `com.acme:shop:${revision}`. Compare the release only where it
  is a literal.
- **A name in the reactor is not enough (2 January 2027).** Maven joins two projects at the exact release of the
  dependency, or for a range (`ProjectSorter.addEdge`), and imports a BOM the same way. A module that asks for the published
  0.9 of a project at 1.0 gets it from a registry. Daodan compared `groupId:artifactId` alone: it drew an edge to the module
  and lost the package.
- **A changed command leaves the recorded answers behind (2 January 2027).** A replay finds an answer by its whole
  command. One option more made five recordings of the corpus `model_not_run`, and only the whole suite saw it.
  `test_every_recorded_answer_of_maven_is_to_the_command_the_source_asks_today` reads them all. Change the key alone only
  where the answer cannot change: those five have every mark and load no extension.
- **A node of a chain of calls holds the whole chain before it (2 January 2027).** In the Kotlin grammar the name of the
  last link of `a.b().c()` is the text from `a`. A reader that took it for each link, or went back to the parents of
  each node, needed 48 s for a script of 31 KB, and now 0.6 s.
- **The Groovy grammar ends a command at its line (2 January 2027).** `implementation 'a:b:1',` with the next argument on
  the line below is two commands. The reader joins them where the first one ends with a comma.
- **The project's own POMs among the external packages (2 January 2027).** Mercury gives every `dependency` and `parent` of
  a POM. A module that asks for a sibling, or names the parent beside it, became an external package: 156 rows in four
  projects. `module_graph.external_packages` takes out a row of a POM whose coordinate another POM of its reactor
  builds, in that version or without a version that can be read. A parent that someone else publishes stays, with the
  role `parent`. Run `tests/test_codebase_map_premap_packages.py -k maven_modules`.
- **A POM that nothing ties to the one that asks is another project (2 January 2027).** The rule above compared the
  requests with every `pom.xml` of the snapshot. With a POM that a test reads, `src/test/resources/fixture/pom.xml`, named
  `com.google.guava:guava`, the `guava` that the program asks for was not on the map and the dependency check did not see
  it. `jvm_files.projects` now groups the POMs by `<module>` and by the parent's `relativePath`. On the 11 Maven projects
  of the corpus the same 168 requests leave. Run `tests/test_codebase_map_premap_packages.py -k neither_a_module`.
- **One Gradle plugin, two names (2 January 2027).** The step 4 reader named a plugin by its id and Mercury by the artifact
  that Gradle publishes for it, `<id>:<id>.gradle.plugin`
  ([Plugin Marker Artifacts](https://docs.gradle.org/current/userguide/plugins.html#sec:plugin_markers)), so each plugin was
  two packages. Both now give the artifact. A plugin of the distribution (`java`, `application`, `org.gradle.*`) has none
  and is no package. Run `tests/test_codebase_map_premap_packages.py -k gradle_plugin`.
- **Still open** for these tools: the
  [priorities of the full run](../../benchmarks/module-runtime/priorities.md#open-after-later-runs).

**Example.** The shop's `billing` service has a Gradle wrapper and a nested build in `tools/`. Daodan verifies the
wrapper, runs Gradle once per build (skipping TestKit fixtures), and shows two modules. When tests ask for an unapproved
host, the App pauses and asks.

**When it changes.** Re-record `tests/fixtures/premap/versions/gradle/record.py --all`,
`tests/fixtures/premap/maven/record.py`, and `tests/fixtures/premap/sbt/record.py` in a container. Verify pinned Maven
plugins (`help 3.5.1`, `dependency 3.8.1`) and `scip-java` still run on the new release. After a change of Maven's
command also look at `tests/fixtures/benchmarks/project-model/results/premap-runs/`:
`test_every_recorded_answer_of_maven_is_to_the_command_the_source_asks_today` names the archives with an older one.

**Reference tests.** `tests/test_codebase_map_premap_maven.py`, `benchmarks/mercury-kiri/native/test_04_maven.py` (gate
`BUILD_TOOLS`), `tests/test_codebase_map_premap_versions.py`,
`tests/test_codebase_map_premap_sbt.py`, `tests/test_codebase_map_dynamic_jvm.py`,
`tests/test_codebase_map_indexers_jvm.py` (gate `JVM`), `tests/test_tool_progress.py` (with a Gradle on the `PATH`, with
`DAODAN_TRY_JVM=1` for Maven and the JUnit Platform, and gate `CONTAINER`), `tests/test_real_jvm_build_tools.py`,
`tests/test_clojure_aliases.py` (gate `BUILD_TOOLS`) and `tests/test_ant_command_nodes.py` (gate `PREMAP`).

---

## Rust, Go, .NET and Zig

Cards: [Cargo](build-tools/cargo.md) · [Go](build-tools/go.md) · [.NET](build-tools/dotnet.md) · [Zig](build-tools/zig.md)

| Tool | Recognized by | Started with | Correct today |
| --- | --- | --- | --- |
| [Cargo](build-tools/cargo.md#commands-daodan-runs) (5/5) | `Cargo.toml`, `Cargo.lock`, `rust-toolchain(.toml)`, `*.service` (gate `cargo`); `.config/nextest.toml` for the profiles of cargo-nextest | `cargo locate-project` for the workspace root; one locked `cargo metadata` per workspace; `cargo fetch`; `cargo test`, also in place of a `cargo nextest run` suite; `cargo run` of the named binary, with the subcommand a `.service` file gives | Dep tables come from Stack Analyzer (#38). Refused lock keeps `--no-deps` with cause. Agreed systemd `.service` adds higher-priority subcommand start (#219). `scip-rust` needs **8 GB** min. Cargo's runner variable is removed before a test program starts, and a test runs once more at normal speed when the error it ended with holds a timeout's words ([ADR 26/12](../adr/2026-12-26-run-a-test-that-timed-out-under-callgrind-once-at-normal-speed.md)). `WORKERS=("RUST_TEST_THREADS",)`, `WORKER_OVERRIDES=("CARGO_BUILD_JOBS",)` |
| [Go](build-tools/go.md#commands-daodan-runs) (5/5) | `go.mod` (nested too), `go.work` (gate `golang`) | `go env`; `go work edit` and `go mod edit` as JSON; `go list` of modules and packages; `go mod download`; `go test` with vet off; `go run` | `GOFLAGS=-mod=readonly GOTOOLCHAIN=local GOTELEMETRY=off`. `go` line is a minimum (`MINIMUMS`). `scip-go` runs up to 8 `GOOS`/`GOARCH`/tag configs + Bear for cgo (`go↔c` `not-joined`). AST rewriter (`go_record.go`) streams TSV so partial calls survive OOM. `WORKERS=("GOMAXPROCS",)` |
| [.NET](build-tools/dotnet.md#commands-daodan-runs) (5/5 C#) | `.sln`, `.slnx`, `.csproj`, `.fsproj`, `.vbproj`, `nuget.config`, `global.json` | `dotnet msbuild` property and item queries (plus **inner builds** per `TargetFrameworks`, #111); `dotnet sln list`; `dotnet nuget list source`; `dotnet restore`; `dotnet test` without a rebuild; `dotnet run`; `dotnet list package` for a program with a window | `scip-dotnet 0.2.16` builds from owner's fork `daodan-0.2.16` (`6dda376aa17f`: PRs `#138` + `#140`; at `35d118a0e6d3`, before the overload fix, eShop resolution went 84.7% -> 92.1%). IL rewriter uses `Mono.Cecil 0.11.6` + `DOTNET_STARTUP_HOOKS` (`PIDS=4096`). Aspire/Testcontainers skipped (`tests_need_container_engine`). `WORKERS=("DOTNET_PROCESSOR_COUNT",)` |
| [Zig](build-tools/zig.md#commands-daodan-runs) (4/5) | `build.zig`, `build.zig.zon` | `zig version`; the step list of `zig build` (min 4 GB); `zig build` of a step | Parses 28-column step table (`model_partial` on ambiguous row). No step 5 indexer, no step 7 call observer. No `-j`/`--maxrss` passed: Zig `0.16.0` reads host RAM via `sysinfo` (documented shortcut) |

**Problems met.**

- **LLDAP printed its usage and exited (#219).** Nothing in `Cargo.toml` says `run`; reading the project's systemd
  `.service` file supplied `cargo run --bin lldap -- run`, exposing the missing `LLDAP_JWT_SECRET` for the App dialogue.
- **Cargo tables read by hand (#38)** mislabeled two local crates as external; replaced by Stack Analyzer `.17+`.
- **Missing `pkg-config` libraries (#80).** Auto-reinstalling `-dev` packages in retries failed its decision rule and
  was reverted; `system_package_unavailable` names the Ubuntu `-dev` package (seen on 6 Rust/Go repos: `alsa`, `gtk-3`,
  `pango`, `gl`, X11). A Rust program with a window gets the libraries its crates declare before the build, with no retry
  (`cargo._system_packages`).
- **A program with a window that stopped for a library nothing seemed to declare.** Halloy stopped at `alsa.pc` and
  Supersonic at `mpv/client.h` after minutes of build. Each tool knew before: `go list` prints the `#cgo` lines of every
  package, and Cargo's build scripts link or ask pkg-config. Ask the tool first (`preparation/native_libraries.py`), and
  try a rule for Go with [`go_libraries.py`](../../benchmarks/window-starts/go_libraries.py) on ten real programs.
  The tool runs as another user than the preparation's root, which has no `CAP_KILL`: put `timeout` after `setpriv`, or it
  stops nothing and the whole preparation is lost. That user must also read the crates: Cargo unpacks each file with the
  permissions of its package, and the `lib.rs` of `fnv` 1.0.7 is `rw-r-----`. Lapce's question failed there twice, and
  the log had no reason until Cargo printed the compiler's messages (`--message-format=json-render-diagnostics`).
- **One crate can lower the Rust version for the whole run.** With Mercury 1.27.6-daodan.37 a `rust-version` chose the
  Rust of every workspace: 1.77.2 on Hoppscotch, 1.75 on Axum, 1.68 on `semver`. Cargo reads lock format 4
  [from 1.78](https://doc.rust-lang.org/cargo/CHANGELOG.html), so the first two lost their graphs, and the lockfile
  inventory hid it because it still held the releases. Up to 1.69 Cargo copies the whole index of crates.io: 782 MiB and
  155 s on `semver`, in every run. Test both input orders and an explicit rustup pin in
  [test_toolchain_defaults.py](../../tests/test_toolchain_defaults.py).
- **A crate of the workspace hid the advisories of a published one.** Ratatui has an example crate called `tracing` and
  takes `tracing` 0.1.44 from crates.io. Origins go by name, the folder's was kept, and step 9 did not compare the
  published release. Only a name that the lock holds from a folder alone keeps the folder
  ([tests](../../tests/test_cargo_resolution.py)).
- **`[replace]` leaves in the lock a crate that Cargo does not build (2 January 2027).** Once the published namesake of a
  folder's crate was compared with the advisories, `widget` 1.5.0 of crates.io had a confirmed alert where Cargo builds
  `vendor/widget`. The row has a `replace` field, and the two rows have the same name and version, so the published one goes
  out of SCALIBR's list too (`mercury/scalibr/main.go`, [test](../../tests/test_stack_package_declarations.py)). After a
  change there, build the readers again with `mercury/scalibr/build.sh`.
- **`[patch]` to a folder keeps the registry in the request (2 January 2027).** `cargo metadata` gives the registry as the
  `source` of the request, and only `resolve.nodes[].deps[].pkg` names the crate of the folder. Without that link the map
  had no edge, and step 9 asked to check a request that the project answers itself
  ([tests](../../tests/test_cargo_resolution.py)). A simulated answer needs one for the patched folder too: Cargo refuses
  `--locked` there and answers `--no-deps`.
- **Go requirements after removing the external reader.** Filtering indirect requirements out of both
  Mercury and the Go model dropped 2,444 project and module pairs. Preserve the parser's indirect flag
  [as declaration evidence](../upstream-gaps.md#go-module-requirements). Exercise workspaces, path and
  version replacements, and the join of both readers in [Mercury](../../mercury/src/rules/spec/readerEvidence.test.ts)
  and [the package tests](../../tests/test_stack_package_declarations.py). Check that neither a checksum
  in `go.sum` nor a replacement on its own produces a release. Include a sibling named by
  `use ../lib`. Only the importing module needs to discover that `go.work` through its ancestors.
  A replacement in one member holds for every member, and a member is never replaced. One missing folder makes Go refuse
  the whole workspace: read its modules with `GOWORK=off`. Two members that replace one module differently make Go
  refuse it too, and there `go list -m` can succeed while `go list ./...` fails. For that module each member then follows
  its own `go.mod`. `go mod edit -json` reads a `go.mod` without a `module` line and prints an empty path: no module is
  there. Only where that command fails is the path unknown, and the edges wait. Write each case with direct and with
  `// indirect` requests: cases with only the second form hid that Mercury listed a member of the workspace as a published
  package. When a rule of Go changes, ask the real command in Kiri
  with [this proof](../../benchmarks/mercury-kiri/native/test_go_cargo.py) and `-k test_go_workspace`. It takes about
  three minutes.
- **Go: a module that asks only for local ones still downloads (2 January 2027).** `go build` compiles the local modules
  too. A module with C code that asked no registry for anything itself was prepared without the download, and its
  compilation database stopped at the first missing module. The registries of a module come from every local module that
  its requirements lead to, `// indirect` ones too (`builds_on` in `premap/go.py`,
  [test](../../tests/test_go_workspaces.py)).
- **Go and .NET SemVer ranges (`601849ce`).** `11.0.x`, `9.0.x`, `1.24.x` and `^1` failed with `no resolver wired`
  (`ardalis-cleanarchitecture`, `ilspy`, `beszel`, `lazydocker`, `bubbletea-lib`) until `go` and `dotnet` joined
  `RESOLVERS` (`node.newest` over `mise ls-remote`, `SEMVER_TOOLS` in `versions.py`), with `go.mod` minimums composing
  as `>=version`.
- **Container-file toolchain leaks, CI expressions and version self-conflicts.** `go.toolchains` and
  `dotnet.toolchains` previously pulled every entry in the repo (including `vendor/` and sibling `Dockerfile`s),
  `nearest_toolchains` did not demote Compose/devcontainer/non-standard `dockerfile_*` files (`base.imaged`, letting
  `docker-compose.yml` `node 8.16.1` override `.nvmrc` in `simplenote-electron` or `internal/dockerfile_agent` leak
  `alpine`/`bookworm` in `beszel`), Renovate's `github-actions` `uses-with` emitted unexpanded `${{ ... }}` expressions
  (poisoning Python `3.12` in `healthchecks` and appearing in 6 other repos), and `_requests` flagged pins already
  satisfied after a `go.mod` minimum (`go 1.27.4` vs `1.27.4` in `pocket-id`, `1.25` vs `1.25.0` in `apache-answer`,
  `1.23` vs `1.23.6` in `lazydocker`, `java 8` vs `1.8` in `robot-shop`). Now `mercury_ci.py` skips `${{ ... }}`
  expressions (already recorded as `model_partial` by `_setup_tools`), `preparation._requests` rejects any cached
  `${{ ... }}` expression cleanly without poisoning sibling pins, `base.imaged` covers `Dockerfile*`/`Containerfile*`,
  `nearest_toolchains` scopes Go/.NET/Node per folder honoring `root` and the workflow folders, and `_compatible_pin`
  drops satisfied second pins.
- **Alacritty** loads `libXcursor.so.1` dynamically at startup.
- **Callgrind slows server tests until they time out (LLDAP).** Read the error the failed test ended with, not its name,
  its seconds or what it logged before: reqwest says `TimedOut` or `Status(408)`, Tokio `Elapsed(())`. Such a test runs
  again alone, without Callgrind. End what the first run left running before that: LLDAP's server stays up when its test
  fails, and holds its ports. In the recorded run itself the next server then failed with `Address already in use`
  ([rule](../../benchmarks/recording-time/README.md#decision-rule)).
- **A program that ends with 101 can be right (Axum).** Since 1.89 Cargo gives its runner to rustdoc too, and the
  program of a `should_panic` doctest ends with 101. So a program's exit code counts only where the program writes to
  the run's log. Where rustdoc reads the output, rustdoc's own lines say which example failed.
- **Optimizing the dependencies is no default (Axum).** With `opt-level = 1` compiling, testing and reading together
  take a quarter to two fifths less on LLDAP, ripgrep and Bottom. On Axum they take over half as long again, on
  Indicatif more than twice as long, and some calls change package
  ([measures](../../benchmarks/recording-time/README.md#result)).
- **`--profile` means two things (Halloy).** In `cargo nextest run` it names a profile of `.config/nextest.toml`, in
  `cargo test` one of `Cargo.toml`. Halloy has a `ci` in both, and Cargo's has `debug = false`: passed on, the tests
  would have no line tables and Callgrind no call site. `test_runners.as_cargo_test` leaves nextest's profile out and
  gives Cargo only `--cargo-profile`.
- **`-j 1`, `--no-capture` and `test-threads = 1` are kept.** They hold back tests that share a port or a database.
  libtest runs those of a program together, and they fail for no fault of the project. The command gets
  `RUST_TEST_THREADS=1`, never `--test-threads=1`: Cargo hands that option to every test program, and Criterion's refuse
  it.
- **nextest writes no `test result:` line** and starts one process for each test. Started as it is, the container answers
  `no such command: nextest`, or the observer would read `0 passed`. Daodan runs `cargo test` in its place
  ([decision](../adr/2026-12-27-observe-nextest-suites-with-cargo-test-under-callgrind.md)).
- **An SDK of .NET brings one runtime (27 December 2026).** Without a `global.json` Daodan installs the latest SDK, 11, and
  a program for `net10.0` ended with code 150, «The following frameworks were found». Every run has
  `DOTNET_ROLL_FORWARD=Major`, which takes the next major version only where the one asked for is missing.
- **A project SDK is a package only with a version (2 January 2027).** `<Project Sdk="Microsoft.NET.Sdk">` is carried by the
  .NET SDK. `<Project Sdk="Shop.Testing/4.0.2">`, or the same name pinned under `msbuild-sdks`, is downloaded by NuGet. Tell
  them apart by the version, never by a list of names. The one exception is a version written for an SDK that the .NET SDK
  carries ([limits](build-tools/dotnet.md#limits-and-known-gaps)).
- **What MSBuild adds is defined outside the project.** NuGet's targets make a `PackageReference` and a `PackageVersion` of each
  `GlobalPackageReference`. Their `DefiningProjectFullPath` is NuGet.targets, so a reader that keeps the project's files alone
  drops them. Ask for the item that the project writes.
- **A reference without a version is not always central (2 January 2027).** `PackageReference Update` in a file that every
  project imports gives the version to the project's own item. The item's `DefiningProjectFullPath` stays the project file, and
  nothing names the other file.
- **NuGet's audit can stop a restore (2 January 2027).** `dotnet restore` warns of the advisories of the day (NU1901 to
  NU1904), and a project that treats warnings as errors does not restore. It happened to two cases of the NuGet proof, and
  before to [an analysis](../../benchmarks/app-on-windows/README.md). A proof that only asks which packages are selected
  passes `-p:NuGetAudit=false`. Daodan's own restore does not yet
  ([PRB-98](../plans/analisi-motore-sca/05-lacune-e-problemi.md)).
- **A condition of MSBuild goes with every package below it (2 January 2027).** One `<Choose>` with 150,000 empty branches took
  Mercury 216 seconds, because each branch carried the conditions before it. With a package in each, 10,000 branches filled the
  memory of both readers. A row now has the condition that its element writes, no longer than 512 characters. After a change to a
  reader, or to the join of their rows in `daodan/core/premap/__init__.py`, measure 10,000, 20,000 and 40,000 elements: the
  time doubles each time, and no more. The tests are «a large file of an untrusted repository» in `component.test.ts` and its
  twins in `tests/test_codebase_map_premap_packages.py`.
- **MSBuild's outer build has no version of a project with several target frameworks (2 January 2027).** It evaluates
  `'$(TargetFramework)' == ''`, a condition that no restored build has. The answer looks like any other: read
  `IsCrossTargetingBuild` before a version.
- **Compare a version with the item that states it, never with the text of the file (2 January 2027).** `1.0` is also in the XML
  declaration, and `3.1.0` in the project's own `<Version>`.
- **A command with recorded answers is a contract.** `tests/fixtures/premap/dotnet/` finds an answer by the whole command.
  An item is added to `ITEMS` together with new recordings, or asked only where a file needs it.
- **Still open** for these tools: the
  [priorities of the full run](../../benchmarks/module-runtime/priorities.md#open-after-later-runs).

**Example.** The shop's `inventory` server is a Cargo binary whose `.service` file writes
`ExecStart=/usr/bin/inventory serve`. Daodan starts `cargo run --bin inventory -- serve` instead of running the bare
binary and stopping at its usage text.

**When it changes.** For Rust, raise Rust (`preparation/rust.py`) and `rust-analyzer` (`engine_tools.py`) together. For
.NET, check upstream PRs `#138` and `#140` on `sourcegraph/scip-dotnet` ([register](../upstream-gaps.md#scip-dotnet)).
For Zig, check whether `--maxrss` now reads cgroup memory.

**Reference tests.** `tests/test_cargo_resolution.py`, `tests/test_cargo_nextest.py` (gate `NEXTEST`),
`tests/test_codebase_map_dynamic_rust.py` (gate `CARGO_RUNNER`),
`tests/test_callgrind_run.py`, `tests/test_recording_time.py` (gate `RECORDING_TIME`),
`tests/test_codebase_map_indexers_rust.py`, `tests/test_codebase_map_indexers_go.py`,
`tests/test_codebase_map_dynamic_go.py`, `tests/test_codebase_map_premap_dotnet.py`, `tests/test_nuget_project_sdks.py`,
`benchmarks/mercury-kiri/native/test_05_nuget.py` (gate `NUGET_SDKS`), `benchmarks/mercury-kiri/native/test_go_cargo.py` (gate `GO_CARGO`),
`tests/test_codebase_map_indexers_csharp.py`, `tests/test_codebase_map_dynamic_dotnet.py`,
`tests/test_preparation_pkgconfig.py`, `tests/test_preparation_native_libraries.py`, `tests/test_zig_build_steps.py` (gates `BUILD_TOOLS` and `ZIG`),
`tests/test_toolchain_defaults.py`, `tests/test_tool_progress.py` (gate `CONTAINER`) and
`tests/test_real_compiled_build_tools.py`.

---

## C and C++

Cards: [C and C++ family](build-tools/families/c-cpp.md) · [CMake](build-tools/cmake.md) · [Meson](build-tools/meson.md) ·
[Make](build-tools/make.md) · [Autotools](build-tools/autotools.md) · [Bazel](build-tools/bazel.md) ·
[Conan](build-tools/conan.md) · [vcpkg](build-tools/vcpkg.md)

All C/C++ build systems converge on one shared artifact — **`compile_commands.json`** — which feeds **`scip-clang
v0.4.1`** (Clang `21.1.8` builtin headers, min 2 GiB; known upstream gaps: `extern "C"` `#544`/`#548` and
`SymbolInformation.kind == 0`) and **`dynamic-callgrind-clang`** (Valgrind `3.22.0` + elfutils `0.194`, min 6 GiB).
CMake, Meson, Autotools and Bazel are built for debugging. Make and a project's own script keep their flags, with `-g`
only in the environment.

| Tool | Recognized by | Model & preparation | Correct today & traps |
| --- | --- | --- | --- |
| [CMake](build-tools/cmake.md#commands-daodan-runs) (5/5) | `CMakeLists.txt`, `CMakePresets.json` | CMake's configure presets; its File API (`codemodel-v2`, `cache-v2` and `configureLog-v1`); CTest's test list as JSON | Conan/vcpkg pass `-C init.cmake` (vcpkg wins with `choice` gap if both exist). Step 5 disconnects `FetchContent` with `provider.cmake` (fallback Dockerfile replay). `WORKERS=("CMAKE_BUILD_PARALLEL_LEVEL",)`. Multi-executable targets fixed (W2 C4). Only `arm-none-eabi-*` cross-compiler supported (Arm GitLab SHA-256). Note: step 4 and step 5 can use different CMake releases — check both |
| [Meson](build-tools/meson.md#commands-daodan-runs) (5/5) | `meson.build`, cross files (`[host_machine]`) | `meson setup` with wrap downloads off; `meson introspect` of targets, project info, tests, build files and installed files | **Never downloads wraps** ([ADR 11/12](../adr/2026-12-11-configure-meson-without-downloading-wraps.md)). Uses Ninja (`1.13.2`). Failed setup falls back to plain introspection (`model_partial`). Multi-executable targets fixed (W2 C4) |
| [Autotools](build-tools/autotools.md#commands-daodan-runs) (5/5) | `configure.ac`/`configure.in`, `Makefile.am` | `autoconf` traces; `autoreconf`; an out-of-tree `configure` (exit status preserved, W2); Make's printed database | Uses Bear `3.1.3` (SHA-256 `.deb`) in step 5. Symlinked/unreadable `configure.ac` emits per-file gap (#111). System-interpreter tests under `/usr/*` are skipped by Callgrind |
| [Conan](build-tools/conan.md#commands-daodan-runs) (5/5) | `conanfile.{txt,py}`, `conan.lock`, `profiles/*` | Mercury's manifest reader reads it; the CMake preparation detects a profile, runs `conan install` without user presets and reads `conan graph info` as JSON | Restores **only beside `CMakeLists.txt`** ([ADR 11/12](../adr/2026-12-11-restore-conan-and-vcpkg-dependencies-only-for-cmake-consumers.md)). Registry `center2.conan.io`. Step 7 passes `-s "&:build_type=Debug"` so the app builds Debug against Release deps |
| [vcpkg](build-tools/vcpkg.md#commands-daodan-runs) (5/5) | `vcpkg.json` | a host JSON reader (`premap/vcpkg.py`); the CMake preparation runs `vcpkg install` for the `x64-linux` triplet, `vcpkg list` and `x-package-info` | Restores **only beside `CMakeLists.txt`** (`VCPKG_MANIFEST_INSTALL=OFF`). `vcpkg-glibc` SHA-256 verified from GitHub release (`native_tools.py`); registry baseline is not the program version. Needs GitHub host approval |
| [Bazel](build-tools/bazel.md#commands-daodan-runs) (5/5 C/C++) | top `MODULE.bazel`, `WORKSPACE(.bazel)` | `bazel query` of the library, binary and test rules as streamed JSON, going on past errors; `bazel mod graph` as JSON (min 3 GB, `USER=daodan`, one output root for preparation and execution) | `package_graphs` schema & `@@//` confinement fixed (W2 C3). Step 5 uses `aquery` for C/C++ compdb; non-C/C++ targets stop at step 4. BCR/GitHub hosts require approval |

**Problems met.** A target that links a library by its plain name (`target_link_libraries(till m)`) has a
`linkLibraries` entry with `fragment` and no `id` in the file API since CMake 4.2 (codemodel 2.9). Daodan read `id` alone,
and the whole CMake model of such a project was lost (corrected 27 December 2026). A recording made only of projects that
link targets does not show it. The first call of a backtrace can be in a file of the tool: Qt's `qt_add_executable` calls `add_executable` in
`Qt6CoreMacros.cmake`. Follow `parent` to the first file of the project (corrected 27 December 2026). Malformed `CMakePresets.json` previously aborted CMake; multi-executable CMake/Meson/Autotools files
dropped every binary after the first (W2 C4); `scip-clang` pinned to 1 CPU (W2 A15); parallel compilers killed together
by the kernel surface as `tests_killed`.

**Versions and system packages (27 December 2026).**

- A CMake as old as the project's minimum does not know today's options: 3.10 has no `cmake -S . -B`. Never install the
  minimum.
- CMake 4 refuses a project whose minimum is below 3.5. `CMAKE_POLICY_VERSION_MINIMUM` in the environment is its remedy
  for whoever runs the project. Pass it to each CMake of a run, those of steps 5 and 7 too.
- Read what a configure lacks from CMake's log, never from its messages. Ask the File API where the log is
  (`configureLog-v1`): its place can change. The log has one event for each search, from CMake 4.1. Only the programs of
  the last call that failed can have stopped it.
- What Daodan installs for its own use in the project's container must go away before the project's code runs. Otherwise the
  configure finds it there, passes, and stops in the next container.
- Meson says all the names of one `find_program('sassc', 'sass')` on one line. They are alternatives, not one name.
- A configure stops at the first thing it lacks, so it takes many rounds. Six were too few for several GNOME programs.
- Two packages can ship the same file. Ubuntu's own dependencies tell which one its programs are built with
  (`qtbase5-dev` over `qtbase5-gles-dev`). `valac-bin` ships the program `valac` without its bindings: a package with the
  program's own name that depends on it is the whole one.
- A configure that passes can have left the window out: Transmission builds its GTK and Qt programs only where it finds
  the toolkits, and says nothing of it. Compare the programs it builds with those that the project's menu entries open.
  Install only toolkits for such a program: every other optional library would change the build for no reason.
- Steps 5 and 7 configure again in containers of their own. What step 4 installed has to reach them as a fact. A suite and
  a start with no saved variables take other paths there: check both (`dynamic._test_context`, `recipe.Needs.of`)
  ([decision](../adr/2026-12-27-install-the-ubuntu-packages-the-configure-of-a-c-or-cpp-project-lacks.md)).

**Reading Callgrind's traces.**

- Keep `--dump-line=no --compress-pos=no` in `callgrind.OPTIONS`: `callgrind_sites.py` reads whole addresses alone and
  refuses any other trace, whose calls it would otherwise lose without an error.
- Use the addresses as they are. Callgrind has already taken away where the process had the object mapped, a
  position-independent program included (`callgrind/dump.c`, `get_debug_pos`).
- Compare two measures only in containers with the same CPUs and memory (`commands.set_memory_gb`). What a run gets follows
  the memory that is free as it starts, so the second of two runs on one machine had fewer CPUs. And compare them inside
  one job: each job of GitHub Actions gets another machine, and the same tests took 1.6 times as long on one of them.
- Take elfutils from Ubuntu 26.04's archive. Version 0.190, the one of the image's Ubuntu 24.04, finds no line in an object
  without `.debug_aranges`, which clang does not write ([0.191's NEWS](https://sourceware.org/git/?p=elfutils.git;a=blob;f=NEWS)).
- Pass `--debuginfo-path=` empty to `eu-addr2line`: it then reads the object alone. Otherwise the C library's functions
  would have a line in the projects whose image has its debug package, and none in the others.
- A callee with an address for a name and `???` for its object is most often a stub of `.plt.sec`, where GCC on Ubuntu puts
  the jumps to shared libraries. Callgrind skips the section `.plt` alone. Give the call to the function the stub jumps
  to only where the trace shows that the code does nothing else: code made as the program runs looks the same at first
  ([rule](../../benchmarks/recording-time/README.md#calls-through-a-linkage-table)).
- Raise `LOADER_VERSION` in `callgrind.py` with the image (`IMAGE`). It is the version of the image's `libc6`, and gives
  Callgrind the name of the dynamic linker's resolver. Without it the first call of each function of a shared library
  goes to the resolver, and the calls through that stub have no function: `recorder_messages` counts them. A package of
  the project's CI can bring a later C library too. `valgrind` brings its symbols with it, `gcc-multilib` does not.
- Never make a missing help of the recorder a `DAODAN-MISSING`. It becomes `toolchain_unavailable`, a gap that the next
  analysis tries again: the tests would run under Callgrind each time, with the same result.
- Do not set `LD_BIND_NOW` to keep the resolver out of the traces. It changes what the program does: a plugin that needs
  a function nobody defines, and never calls it, stops loading.
- A trace without `totals:` at its end was cut short. One such trace made Bottom lose every call until 26 December 2026.
- Name what only Unix has (`fcntl`, `resource`, `signal.SIGHUP`) inside the function that uses it. `callgrind_run.py` runs in
  the container, but the host loads it with every other module of `daodan/core/dynamic/`. On 26 December 2026 one such name
  at its top stopped the dynamic step on Windows.

**Example.** The shop's label printer has a `CMakeLists.txt` and a `vcpkg.json`. vcpkg restores the libraries into
`init.cmake`, CMake writes `compile_commands.json`, `scip-clang` links its calls, and `ctest` runs under Callgrind in
Debug mode.

**Reference tests.** `tests/test_real_compiled_build_tools.py` (gate `BUILD_TOOLS`), `tests/test_codebase_map_premap_cmake.py`,
`tests/test_codebase_map_premap_meson.py`, `tests/test_codebase_map_premap_autotools.py`,
`tests/test_codebase_map_premap_vcpkg.py`, `tests/test_codebase_map_premap_bazel.py`,
`tests/test_preparation_configure_packages.py`, `tests/test_preparation_installed_programs.py`,
`tests/test_preparation_libraries.py`,
`tests/test_codebase_map_indexers_clang.py` (gate `CLANG`), `tests/test_codebase_map_dynamic_clang.py` (gate `LINKAGE`),
`tests/test_callgrind_run.py` and `tests/test_tool_progress.py` (gate `CONTAINER`). Re-record models with `tests/fixtures/premap/cmake/record.py` or
`meson/record.py`.

---

## Images, Compose and Kubernetes

Cards: [BuildKit](build-tools/buildkit.md) · [Docker Compose](build-tools/docker-compose.md) ·
[Kubernetes profiles](build-tools/families/kubernetes-profiles.md) · [Helm](build-tools/helm.md) ·
[Kustomize](build-tools/kustomize.md) · [Skaffold](build-tools/skaffold.md)

| Tool | Recognized by | Started with | Correct today |
| --- | --- | --- | --- |
| [BuildKit](build-tools/buildkit.md#commands-daodan-runs) (5/5) | any Linguist Dockerfile / `Containerfile`, Compose `build:`, CI `docker build` | the offline Go helper `daodan-dockerfile` (built on BuildKit's and Buildx's Go modules); a rootless `buildkitd` without process sandbox ([ADR 30/11](../adr/2026-11-30-run-the-rootless-buildkit-daemon-unconfined-as-a-documented-exception.md)) and `buildctl`, through the transparent gateway | Unreferenced Dockerfile becomes a start **only** if its folder contains every `COPY`/`ADD` source; else `image_build_unstated` (#28). Image starts have `argv: None` (#130). Failed image start appends masked log tail (#214). Step 7 test stages reject private settings and have no recorder |
| [Compose](build-tools/docker-compose.md#commands-daodan-runs) (5/5) | `compose*.{yml,yaml}`, `docker-compose*.{yml,yaml}`, CI/npm `docker compose up` | `docker-compose config` as JSON with the overrides merged (fallback: the service names, not interpolated); one pod whose hosts file gives each service name `127.0.0.1`; the services in `depends_on` order, each waited for up to `SERVICE_WAIT` | Isolates broken `.env.example` files by bisection + empty-file control (#29). Keeps empty/bool/<=5-digit placeholders in step 4; real values enter only in step 7 (`container.filled`). Missing values stay asked or gaps |
| [Helm](build-tools/helm.md#commands-daodan-runs) (5/5), [Kustomize](build-tools/kustomize.md#commands-daodan-runs) (5/5), [Skaffold](build-tools/skaffold.md#commands-daodan-runs) (5/5) | `Chart.yaml`, `kustomization.{yml,yaml}`, `skaffold*.{yml,yaml}` | an offline render in Kiri: `helm template` and `kustomize build` (each capped, Kustomize overlays first), `skaffold render` and `skaffold diagnose` | **Exact image-name link** from K8s manifests to Skaffold/Compose supplies missing port, non-secret env vars (3rd source after CI and `.env.example`), and vault-supplied mounted files (`deployment_file_missing`, #207, #210). Secrets stay manual per key (never dropping all ConfigMaps) |

**Problems met.**

- **40 failing image builds in 25 projects (#28):** guessing build context for unreferenced Dockerfiles was replaced by
  the local `COPY`/`ADD` check (`image_build_unstated`).
- **Empty-default `FROM` `ARG` (#29):** `FROM node:${TAG:-}` kept base package + gap naming `TAG`.
- **ConfigMap withholding cascade (#204 -> #207):** one password URL in a ConfigMap previously withheld every ConfigMap
  in `bank-of-anthos`; fixed by per-key classification.
- **Hidden failure output & masked start port (#214):** failing image starts now include stdout/stderr tail, and a
  start's own address keeps its planned port even when another service's tracked `.env` holds that number.
- **Remote URL Compose build context (`601849ce`).** A Compose `build.context` set to a remote URL (`https://...`,
  `git://...`, `git@...`, e.g. `lazydocker`) was mangled by `posixpath.normpath` and sent to BuildKit as `/work/https:`.
  Remote contexts are now kept verbatim (`container.remote_context`), predicted `incomplete` (`image_outside_project`)
  and refused before build.
- **Unrendered Cookiecutter/Jinja template Dockerfiles & Compose files.** Paths containing `{{...}}` or `{%...%}`
  segments (`paths.is_template_path`, e.g. `fastapi_forge/template/{{cookiecutter.project_name}}/Dockerfile` and
  `docker-compose.yaml`) are skipped by `premap/dockerfile.py`, `premap/compose.py` and `premap/module_graph.py` so
  template repositories do not emit failing image builds or Compose parse errors.
- **One Dockerfile, one reader on the host (2 January 2027).** Mercury read the images with `dockerfile-ast`, step 4 read
  the same file with the tree-sitter grammar and refused it whole at the first construct the grammar lacks (`ARG A B` on
  one line, `COPY --link`). In the corpus it refused 30 valid files and lost 18 runtime versions. Accepting the partial
  tree is not a fix: the stages after the error disappear. The images of a Dockerfile are now Mercury's rows alone, and
  step 4 follows the scan on what is a Dockerfile and which runtimes its images name. The grammar reads a file only
  without a scan, or where the scan leaves it out (`docs/Dockerfile`). Check with `tests/test_mercury_manifests.py`.
- **The content says what is a Dockerfile (2 January 2027).** Docker takes any file name. Mercury opens each one that
  begins with `Dockerfile` or `Containerfile` or has one of them as its extension (`dockerfileNames`, the names of
  Renovate's `dockerfile` manager). BuildKit's rule decides (`instructions.Parse`, `parseFrom`): an `ARG` or a `FROM`
  comes first, and each `FROM` has an image alone, or an image, `AS` and a name. A file that breaks it gives no image and
  no tool, and a `manifest_unreadable` gap names it. A page, a program or data, such as `Dockerfile.md` or
  `dockerfile.py`, is a file about a Dockerfile: it leaves no gap, and it counts as one only if each of its instructions
  is BuildKit's. In a Dockerfile an instruction BuildKit does not know is accepted, because a frontend named by
  `# syntax=` can have its own.

  **Example.** The shop has `Dockerfile-py3.12`, and its guide `Dockerfile.md` holds the line `FROM node:22.1.0`. Daodan
  shows the image and the Python of the first. Node 22.1.0 is nowhere in the map, and the guide leaves no gap.
- **An image that a build only copies from or mounts (2 January 2027).** `COPY --from` and `RUN --mount=from=` name a
  stage, also one further down the file, and otherwise an image that BuildKit downloads. Reading the images of `FROM`
  alone had lost twelve of them in ten projects. `dockerfile.external_images` and Mercury's `dockerfile.ts` follow
  BuildKit's own rule (`toCommand`, `detectRunMount` in `dockerfile2llb`, `extractBuilderFlags` for the quotes of a flag).
  A number is the position of a stage and a variable there stops the build, so neither is an image. No part of the project
  runs on such an image. It can show a tool and never a service, and it gives a runtime only where no base of the file
  gives one of that tool (`image_toolchains`): two versions of Node had stopped the installation of the project.

  **Example.** The shop's Dockerfile says `FROM node:22.1.0`, `COPY --from=node:16 /usr/local/bin/node /opt/node16` and
  `COPY --from=redis:7 /usr/local/bin/redis-cli /usr/local/bin/`. Daodan lists the three images. The project uses Node
  22.1.0, and Redis is not among its services.
- **The arguments of a base image have the values of a plain build (2 January 2027).** An argument above the first `FROM`
  has its default, which can name the ones above it, and `${NAME:-word}` and `${NAME:+word}` give their word, which can
  hold another argument (`${IMAGE:-${BASE}}`). Four cases keep the image without its version on a fast scan: a form that
  takes a shell to read (`${GO%.*}`, `${GO#go}`, `${PY/_/.}`), a form without the colon (`${NAME-word}`), an argument
  without a value, and a platform argument such as `TARGETARCH`. BuildKit reads the first two in the container.

  **Example.** The shop writes `ARG PYTHON=3.13`, `ARG BASE=python:${PYTHON}-slim`, then `FROM ${BASE}`. The scan alone
  says Python 3.13. With `FROM golang:${GO%.*}` it lists `golang` without a version, and the full analysis has the version.
- **An image has its tag and its digest in two fields (2 January 2027).** Mercury wrote `22-alpine@sha256:…` as the version
  and a second reader wrote the two apart. Each such image had two rows, or one row with a conflict: 95 in the corpus.
  `stack_packages` now divides them by the one rule of `module_graph.tag_and_digest`, and nobody signs what it copies from
  Mercury. The security step writes the two together again, as Docker does.

  **Example.** The shop's Dockerfile says `FROM node:22-alpine@sha256:…`. The map has one row for it: version `22-alpine`,
  with the digest beside it. An image with its digest alone has the digest as its version too.
- **Only a digest follows the `@` of an image (2 January 2027).** In `user:password@registry.example.com/shop/web` a
  registry follows it. Docker refuses the reference, and its text took the password into the map. `module_graph.is_image`
  and Mercury's `imageReference` take a digest, by distribution/reference's own pattern, or a variable for one. Each reader
  of images asks it: Compose, Kubernetes, Skaffold, the services of a CI job.

  **Example.** The shop's `compose.yaml` says `image: user:password@registry.example.com/shop/web:1`. The service `web` is
  in the map without an image, and a `model_partial` gap gives the line and never its text. `docker login` is the place of
  that password.
- **Compose takes away what follows `!reset` (2 January 2027).** The YAML library gives the text after a tag it does not
  know, so `image: !reset null` was an image called `null`. Mercury now tells the library that nothing stays of a value
  with that tag, an option or a whole service. What follows `!override` is the value, which the library gives by itself.

  **Example.** The shop's `compose.override.yaml` says `image: !reset null` for `db`, which the override builds. Daodan
  lists no image for it there. With `image: !override postgres:17` it lists `postgres` 17.
- **`latest` names no version (2 January 2027).** The tag moves, so it does not say what the image holds. Mercury gives the
  image without a version, and a fast scan states no runtime for it.

  **Example.** The shop's Dockerfile says `FROM rust:latest` and its `rust-toolchain.toml` says 1.90. Daodan lists the image
  `rust` without a version and uses Rust 1.90. Without that file it installs the newest stable Rust, which `latest` asks for.
- **An `Earthfile` names images too (2 January 2027).** Mercury opens none, so the host reads it with the tree-sitter grammar
  `earthfile` of the pinned pack, like a Compose file (`mercury_manifests._images`). The images are the words after `FROM` and
  after `--pull` of `WITH DOCKER`. By Earthly's own rule (`Converter.From`) a word with a `+` is a target: `+deps`,
  `./web+dist`, `github.com/acme/shop:v2+image`. The old reader had listed four of them as images. Earthly's parser does not
  serve here: its Go package is internal, and the hidden `earth debug ast` takes the whole program in a container.

  **Example.** The shop's `Earthfile` has a target that starts `FROM golang:1.24.2-alpine` and another that starts
  `FROM +deps`. The map has the image `golang` `1.24.2-alpine` and Go 1.24.2, and nothing called `deps`. With
  `FROM rust:$RELEASE` it has the image `rust` without a version.

  **Open:** the value of an `ARG`, which each target has of its own and its callers can set: with `ARG BASE=node:22`
  and `FROM $BASE` the map has no image, and no gap says it. A file with a form the grammar lacks, such as `LET a = b`
  with spaces or `HEALTHCHECK CMD`, is a `manifest_unreadable` gap. Check with
  `tests/test_mercury_manifests.py -k earthfile`.
- **The container engine socket is never mounted,** not even for Testcontainers (#227).
- **Still open** for these tools: the
  [priorities of the full run](../../benchmarks/module-runtime/priorities.md#open-after-later-runs), and a tracked `.env`
  with a secret, which takes [every Dockerfile](build-tools/buildkit.md#limits-and-known-gaps) away. A helper that says
  `setup failed: no answer` beside an `output_withheld` gap is that case, not a broken helper.

**Example.** The shop has `deploy/Dockerfile` copying `package.json` from the root, with no Compose or CI build naming
its context: Daodan skips the build with `image_build_unstated`. Separately, its Skaffold-linked frontend mounts
`/keys/public.pem` from a Secret: the App marks it `to_verify`, stores the user's file in the vault, mounts it only into
that container, and the frontend answers HTTP 200 on port 8080.

**Reference tests.** `mercury/src/rules/spec/docker/dockerfile.test.ts`, `tests/test_codebase_map_premap_dockerfile.py`
(gate `PREMAP`), `benchmarks/mercury-kiri/native/test_06_copertura.py` (gate `COVERAGE`),
`tests/test_codebase_map_docker_build.py` (gate `MODULE_RUNTIME`), `tests/test_codebase_map_dynamic_services.py` (gate
`COMPOSE`), `tests/test_premap_compose_syntax.py`, `tests/test_kubernetes_start.py`, `tests/test_real_native_task_tools.py`,
`tests/test_real_k8s_profiles.py` (gate `BUILD_TOOLS`), [`kubernetes-starts`](../../benchmarks/kubernetes-starts/README.md)
and [`start-recipe`](../../benchmarks/start-recipe/README.md).

---

## CI steps, apt and task runners

Cards: [task runners](build-tools/families/task-runners.md) · [Make](build-tools/make.md) · [Just](build-tools/just.md) ·
[Task](build-tools/task.md) · [mise](build-tools/mise.md)

### Why task runners run in the container

Even *listing* targets executes project code in `Make` (`$(shell ...)`, `$(MAKE)`), `Just` (backticks) and `Task`
(`sh:` dynamic vars). Daodan therefore keeps a host static fallback (`command_nodes.py` via tree-sitter `make`/`just`/`toml`
and alias-guarded `yaml.compose`) for fast scan, while the authoritative model always runs in Kiri:
- **[Make](build-tools/make.md#commands-daodan-runs):** prints its rule database in a dry run that goes on past errors
  (after `./configure` if `own_configure`; handles `!=` and `define`, #111).
- **[Just](build-tools/just.md#commands-daodan-runs):** dumps the justfile as JSON; a breadth-first walk of the static
  imports supplies the line numbers.
- **[Task](build-tools/task.md#commands-daodan-runs):** lists every task as JSON.
- **[mise](build-tools/mise.md#commands-daodan-runs):** lists the tasks as JSON, hidden ones included, with only
  the configuration under `/work` trusted; step 7 always sets **`MISE_TASK_RUN_AUTO_INSTALL=false`** so tasks never
  silently download tools during execution.

### CI evaluation & APT prerequisites

**Example.** A repository extends a preset on an unavailable host. Its workflow still supplies the test command
and a Yarn lock can still block a restore outside the project. Verify both operations independently when updating Mercury.

- **Preparation.** The `mercury` tool unpacks pinned Node and the verified Mercury archive in Kiri.
  Run `tests/test_mercury_readers.py` for the offline parser comparison and isolated failure cases.
  The `mercury-ci-files` reader uses the snapshot for unsupported pipeline names and collects Compose calls
  from npm test scripts. Rebuild the file criteria when changing those paths.

- **Recognized by:** the workflows of GitHub, Forgejo and Gitea Actions (`mercury_ci_files.WORKFLOW_FOLDERS`), GitLab
  CI files and SourceHut Builds manifests (`.build.yml`, `.builds/*.yml`, `.builds/*.yaml`) in `premap/mercury_ci.py`
  (`workflow_linux.mjs` evaluates the workflows' `${{ }}` guards). Only jobs proved non-Linux (Windows/macOS-only
  matrix, or SourceHut `freebsd/*`, `openbsd/*`, `netbsd/*` images) and jobs that GitHub never runs (`if: false`) are
  excluded from Linux tests; unresolved conditions, non-Ubuntu SourceHut Linux images (`archlinux`, `alpine/*`) and
  matrix alternatives stay visible (#158). On SourceHut Builds every task starts in `/home/build`, so Daodan maps
  leading `cd <clone>[/<sub>]` against the single repository URL in `sources:` (`cd <clone>` -> `.`).
- **A reusable workflow has the event of its caller (2 January 2027).** GitHub gives a called workflow the `github` context
  of the workflow that calls it, so `workflow_call` is never the value of `github.event_name`. The evaluator leaves the name
  unknown there, as it does beside other events (`workflow_linux.mjs`, [test](../../tests/test_findings_ci_conditions.py)).

  **Example.** The shop's `check.yml` has `on: workflow_call` and a job with `if: github.event_name == 'push'` that sets up
  Node 20. Daodan keeps Node 20, because a push can call that workflow. Before, the job counted as one that never runs.
- **The version that only a Windows or macOS job sets up counts last (2 January 2027).** A runner's system does not change
  the version a project builds with, so that version stays where it is the one statement there is. A job that Daodan can run
  goes before it, also when it takes the version from a file, computes it or leaves the default (`mercury_ci._workflows`).
  So does a version that a file or an image of the project states, in any folder (`premap._ranked`). Windows and macOS jobs
  that name different versions name none, and no gap says so.

  **Example.** The shop builds its Windows app on `windows-latest` with `actions/setup-dotnet` at 10.0.x, and nothing else
  names a .NET version. Daodan takes 10.0.x. With a `global.json` at 9.0.304, or a job on Ubuntu that sets up 9.0.x, that
  one alone counts.

  **Example.** The shop's iOS job builds `mobile/` with Node 24, and the one other version of Node is the 26.12.1 of
  `site/Dockerfile`. The map keeps 26.12.1 alone, and `mobile/` gets the newest Node.
- **A job or a step that GitHub never runs states no version (2 January 2027).** `if: false`, or a condition that is false on
  every runner of the job, leaves it out, whatever its system. A condition that Daodan cannot resolve is not a false one.
  The evaluator tells the two apart: `daodanElsewhere` marks a step that only Windows or macOS runs (`workflow_linux.mjs`).

  **Example.** The shop keeps an old job with `if: false` that sets Node 16 up. Daodan does not see that version. With
  `if: github.ref == 'refs/heads/main'` it counts.
- **An absolute folder is none of the checkout, on Windows too.** A drive, a share and a path from the root give no version.

  **Example.** A Windows job of the shop works in `D:\a\shop` and sets .NET up. Daodan takes no version from it. With
  `src\app` it takes the version for the folder `src/app`.
- **A composite action of the project runs in the job that calls it (2 January 2027).** GitHub runs its steps there
  ([metadata syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/metadata-syntax)), so the
  version one of them sets up is a version of the job. `workflow_linux.mjs` opens `./folder` and `$/folder`, the two
  names of an action of this repository, and adds its steps to the one that calls it (`daodanSteps`). They follow the
  rules of the job: its system, its folder, its conditions. An input has the value the caller writes, else its default.
  It is a text, so `if: inputs.legacy` is false only where that text is empty. The version is stated by the file that
  writes it: the action, or the workflow for a value it passes. A value that the CI computes is a gap, on the step of
  the workflow. An action that no job calls states no version.

  **Example.** The shop's `.github/actions/prepare/action.yml` sets up Python 3.13, and the test job on Ubuntu says
  `uses: ./.github/actions/prepare`. The map has Python 3.13, stated by the action. When the action takes the version
  from an input and the job writes 3.12 in `with`, the map has 3.12, stated by the workflow. An action in
  `tooling/setup` whose step runs at the root gives its version to the whole shop, not to `tooling` alone.

  **Open:** an action of another repository is not opened. `./` is taken for this checkout at the root of the workspace, as
  in a job that checks the project out without `path`. Check with `tests/test_findings_ci_conditions.py -k composite`.
- **Only the setup actions of a runtime give a version (open).** `_setup_tools` reads `actions/setup-*`,
  `oven-sh/setup-bun`, `pnpm/action-setup` and `ruby/setup-ruby` (`SETUP_INPUTS`), in workflows and in the composite
  actions of the project that they call. The version of any other tool in a `with` input is read by nothing, and no gap
  says so. A runtime that another action sets up is not read either, and the map then shows the version of another
  file.

  **Example.** The shop's workflow runs `golangci/golangci-lint-action` with `version: v2.11`. The map lists the action
  and not the tool.

  **Example.** The shop's workflow sets Rust up with `dtolnay/rust-toolchain@stable`, and its `Cargo.toml` says
  `rust-version = "1.90"`. The map shows 1.90 alone.
- **Forgejo Actions and Gitea Actions (27 December 2026):** the same reader as GitHub's, on `.forgejo/workflows/*.{yml,yaml}`
  and `.gitea/workflows/*.{yml,yaml}`. Read in the sources of Forgejo 17.0.5, Forgejo Runner 13.3.0, Gitea 28.5.0 and
  Gitea Runner 6.2.1:
  - Forgejo runs the first folder that exists among `.forgejo`, `.gitea` and `.github`, Gitea the first of `.gitea` and
    `.github`. Daodan reads them all, so a checkout with two of them can show a workflow its server never runs.
  - Both also run the workflows in subfolders. Daodan does not read those: they get `ci_not_read`.
  - `runs-on` names a label, and the administrator maps it to an image (Forgejo's default is
    `docker:docker://data.forgejo.org/oci/node:lts`, a Debian). Gitea's own `ubuntu-*` labels are Ubuntu. Forgejo has
    none by default, and its guide maps `ubuntu-latest` to an Ubuntu 22.04 image in one example and to `node:lts` in
    another. Daodan takes the plain label for Ubuntu, and one with `:` for unknown.
  - The context `github` is also `gitea` on Gitea, `forgejo` and `forge` on Forgejo: the evaluator gets all the names.
  - An `include` entry that shares no key with the matrix is a job of its own on Forgejo, and joins every row on Gitea
    and GitHub. Daodan follows GitHub's rule.
  - `uses` can be an address (`https://code.forgejo.org/actions/checkout@v6`): `mercury_ci._action` reads its path.
- **Matrix in the interpreter's name:** `php${{ matrix.php }} vendor/bin/phpunit` is one suite when every row runs the
  same one (`mercury_ci._in_every_row`). The rows' texts come from the evaluator (`daodanRuns`) and are only read. Rows
  that run different suites declare only what stands before the expression (`shell.before_expression`), and no row's value reaches the plan: a variable that changes with the row is
  `computed`. A job that runs the same suite with no expression in its command prepares it first (`_literal_suites`).
- **Poe the Poet task unwrapping (`premap/poe.py`):** CI commands invoking `poe`, `poethepoet`, `uv run poe`,
  `poetry run poe` or `python -m poethepoet` are expanded across `[tool.poe.tasks]` (`pyproject.toml`) and standalone
  `poe_tasks.{toml,yaml,json}` (`cmd`, `shell`, `ref`, `sequence`, `deps`, `cwd`, `env`, `include`) so preceding APT
  installs and job/task variables bind to the underlying test suite (e.g. `uv run poe cicd-check` -> `pytest` on
  `normcap`).
- **Hatch, PDM, Taskipy and Pipenv script unwrapping (`premap/python_scripts.py`):** CI steps invoking
  `hatch run` / `hatch -e <env> run` / `hatch env run` / `hatch test` (`[tool.hatch.envs.*.scripts]` and `hatch.toml`,
  with `template` / `default` inheritance, `detached`, `env-vars`, `matrix` and `{args}` / `{env:...}` placeholders),
  `pdm run` (`[tool.pdm.scripts]`: `cmd`, `shell`, `composite`, `pre_*` / `post_*`, `--skip`, `env`, `working_dir`,
  with `env_file` reported as a static gap and `{call = "mod:fn"}` kept non-shell), `task` / `python -m taskipy.cli`
  (`[tool.taskipy.*]`, yielding to Go Task whenever a folder declares `Taskfile.*` without `[tool.taskipy.tasks]`),
  and `pipenv run` (`Pipfile` `[scripts]`) expand to their underlying `pytest`, `unittest`, `manage.py test` or
  `coverage run` commands (including inside `uv run`, `poetry run`, `pdm run` and `pipenv run`). Unresolved CI matrix
  expressions (such as `${{ matrix.env }}` on `locust`) keep `model_partial` and `computed` alternatives instead of
  fabricating an unconditional test binding.
- **cargo-nextest (`premap/mercury_ci.py`, `premap/nextest.py`):** `cargo nextest run` in a job is a suite with the words
  the project wrote, so what the job installs before it, its services and its variables bind to it. `archive`, `list`,
  `show-config`, `self` and `run --no-run` run no test and are no suite. Those commands and the installation of nextest
  are left out of every step (`mercury_ci._without_nextest` writes `:` in their place): Daodan does not start nextest, and
  `cargo install cargo-nextest` compiles it for minutes. A step with nothing else is no step.
- **What stands before an APT install (Neovide).** `cargo --version` before the install held its packages back, as any
  other command does. A program asked for its version alone changes nothing (`system_packages.idle`).
- **A matrix of objects (Halloy).** `runs-on: ${{ matrix.target.os }}` and `if: matrix.target.target == 'linux'` read the
  fields of the objects a matrix lists (`workflow_linux.mjs`). Before, the job had no verdict and its suite no packages.
- **One text for every reader.** What declares a suite and what binds its job to it must follow the same folders. The
  text without nextest's own commands is made once, for the whole document of the pipeline (`_workflows`). Made in one
  reader alone, a `cd backend` after `cargo install cargo-nextest` gave two folders, and the suite lost its variables.
  Only the sites of `ci_jobs` come from the text as the project wrote it, as they are places in that text.
- **A GitHub expression later in the step (Neovide).** Of a step that holds `${{ }}`, Daodan reads the statements before
  the one with the expression (`shell.before_expression`), for every runner. The expression's text can change how the
  shell reads what follows it, never what came before. What follows counts only where every row of a matrix runs the
  same suites («Matrix in the interpreter's name», above).
- **Suites written out come first (cargo-nextest beside a matrix, 27 December 2026).** The suites of the rows are
  declared after those of every job's plain text. Read together, a matrix job in `crates/core` took the place of the
  workspace suite that a later job writes out, and that suite was lost without a gap.
- **npm script wrappers (`premap/npm_wrappers.py`), Composer scripts (`premap/composer_scripts.py`) & Procfiles (`premap/procfile.py`):**
  - `package.json` `"wireit"` (`command`, `dependencies`, `service`), `npm-run-all`/`run-s`/`run-p` (`:`-segment globs and forwarded flags) and `concurrently` (`<pm>:<pattern>` with `(!...)` exclusions and shell strings) are expanded statically across `command_nodes`, `npm_tests`, `npm_start` and CI matching so served dev servers (e.g. `vite` beside `yarn watch:openapi`) and test suites behind wrappers are distinguished from watchers and checkers.
  - `composer.json` `"scripts"` are parsed on the host via tree-sitter JSON and Bash (`@php`, `@composer`, `@putenv`, `@<script>` chains), linking `composer test` / `./vendor/bin/phpunit` / `php artisan test` / `vendor/bin/pest` to PHPUnit/Pest suites and CI setup while excluding all 26 Composer installer/lifecycle hooks (`post-autoload-dump`, `post-install-cmd`, etc.), plugin maps (`auto-scripts`) and PHP static callbacks (`Vendor\Class::method`, `Composer\Config::disableProcessTimeout`); `"phpunit"` and `"pest"` stay in `test_runners.UNOBSERVED_RUNNERS` so polyglot roots with `package.json` or `pyproject.toml` never hijack PHP suites or starts.
  - `Procfile` and `Procfile.dev` enter the snapshot (`MANIFEST_LANGUAGES = {"Procfile"}` suppresses a false Linguist `no_analyzer` gap): only `web:` becomes a `starts` entry (literal port from Bash AST, `None` when `$PORT` is platform-supplied), while `release:` and asset/background processes (`worker:`, `webpack:`, `js:`, `css:`) remain distinct `command_nodes`.
    A command does not carry the value of a credential that it sets before a program, after `env`, `export` or `cross-env`,
    or in the script of `sh -c`: `secret_mask.credential` judges each assignment, and the variable itself takes the place
    of the value. The name decides by its last word, so `SORT_KEY=name` is left to the person too. An option, an argument,
    a name such as `SECRET_KEY_BASE`, `eval` and `bash -c --` are not read and keep what they hold. A line whose process
    type is not valid is a gap that does not repeat it.

    **Example.** The shop's `Procfile` says `web: API_KEY=s3cr3t gunicorn shop:app`. The start is
    `API_KEY="$API_KEY" gunicorn shop:app`, and `API_KEY` is among the variables that the command leaves to the person. A
    password given as an option (`--password s3cr3t`) stays in the command: Daodan cannot tell it from any other value.
- **Dev Containers (`premap/devcontainer.py`):** tests `tests/test_devcontainers.py`.

  **Example.** The shop's `.devcontainer/devcontainer.json` has `"postCreateCommand": ["composer", "install"]`,
  `"postStartCommand": "symfony server:start"` and `"initializeCommand": "make certs"`. The map shows the three commands
  with their lines and one start, the server's, with no port because none is written. Among its `features` it has
  `"ghcr.io/devcontainers/features/node:2": {"version": "22"}`, so Node 22 is a tool of that file.

  **Example.** The shop's `pom.xml` asks for Java 17 and its Dev Container installs Java 21 for the editor. The module
  shows 17 and Maven builds on 17. The 21 stays in the map with its file.

  **Example.** Another shop has Java 21 in its Dev Container and states no Java at the root. Only `demo/pom.xml` asks for
  one, Java 8. The root shows 21 and is built on 21, and `demo` on 8: a file says nothing of the folders above its own.

  - Read as JSONC at the specification's three places. `devcontainer read-configuration` is not run: it needs Docker,
    downloads the Features and gives no lines.
  - A version is chosen through `preparation.base.project_first`: what the files of `.devcontainer` state counts for a
    folder only where no other file of that folder, or of one that holds it, states the same tool. An image's tag that
    names no release (`FROM node:alpine`) states none. On 2 January 2027 the module of three projects of the corpus
    showed the container's version in place of the project's (spring-petclinic 21 for 17). Ask for a version together
    with its folder: until `4da4ff5c9` a demo on Java 8 silenced the container's 21 at the root too, and the root was
    built on Daodan's own 17.
  - **The map shows the version, and most installations do not follow it (2 January 2027, open).** `stated_for` in
    `preparation/base.py` takes a file to speak of its own folder. For `.devcontainer/devcontainer.json`, the usual place,
    that is `.devcontainer`, while the module goes up to the folder that holds it (`module_derive.py`). So the version
    does not reach the restore, the starts and the tests of Node, the starts of Go and .NET, and the starts and the tests
    of Python. They take the one that Daodan chooses by itself. It reaches the tests and the index of Go and .NET, the index
    of TypeScript, and the build and the index of the Java module in the folder that holds `.devcontainer`. A
    `.devcontainer.json` at the top reaches them all. uv and Rust follow neither, only files of their own.

    **Example.** The shop has Node 22 in `.devcontainer/devcontainer.json`, and no other file names Node. The module shows
    22, and npm installs the packages on the latest stable Node. With the same text in `.devcontainer.json` it installs
    them on 22.

    33 projects of the corpus have the file in the folder, none at the top. The repair alone would harm two of them. In
    `hoppscotch` the container says Node 18, and two of its packages ask for 22 or later. In `streamlit-llm-examples` it
    says Python 3.11, and the recorder of the tests needs 3.12 or later. It waits for a choice that also reads the
    `engines` of the packages below ([backlog](../backlog.md#5-scelte-aperte-non-bloccanti)).
  - The `version` option is read as written. Only Java's loses what follows the first `-`, which is the vendor
    (`21-oracle`): `10.0-preview` of .NET is a channel, and `10.0` is another release.
  - A string is Bash, a list is the arguments as they are, an object names parallel commands. `needs` follows
    `onCreateCommand`, `updateContentCommand`, `postCreateCommand`, `postStartCommand`, `postAttachCommand`.
    `initializeCommand` belongs to the developer's machine: a node that says so, outside that chain, never run.
  - Only `postStartCommand` and `postAttachCommand` give `starts`, and only for a program known to serve or a package
    script named `dev`, `serve` or `start`. A shell script, `make` or `node server.js` stays a node. A server that a
    nested shell (`bash -c 'npm run dev &'`) or its own option (`symfony serve -d`) leaves in the background is a gap:
    that command ends at once.
  - Such a start is the last default of its folder, after an image: `rails server` there expects the environment of the
    Dev Container, and Daodan can already build the application's own Dockerfile. The person can still choose it.
  - `forwardPorts`, `appPort` and `portsAttributes` never make a start. One declared port goes to the file's one start when
    its command states none. With two ports, two starts, a Compose file or an unresolved variable the port stays empty:
    in `[8000, 5432]` nothing says which one is the server's.
  - `${localEnv:…}` and the other variables of the specification are replaced before the shell reads the text. They are
    listed in the node's `open`, and a server whose command holds one is a gap, not a start.
  - A command does not carry the value of a credential that it sets, in the forms read in a `Procfile`. A value taken from
    a variable stays as written. The default written after its name is a value, and it is left out only in an assignment:
    `--token ${localEnv:API_KEY:<default>}` keeps it.

    **Example.** The shop's `postStartCommand` is `API_KEY=s3cr3t npm run dev`. The start is `API_KEY="$API_KEY" npm run dev`,
    and the person gives the value. With `API_KEY=${localEnv:SHOP_KEY}` the command is unchanged and
    `${localEnv:SHOP_KEY}` is open. A password given as an option (`mysql -p…`) stays in the command.
  - A Dockerfile under `.devcontainer/` keeps its image and packages and gives no `starts`, also when a CI step builds
    it: it is the developer's workspace. BuildKit reads it with the literal `build.args` of `devcontainer.json`.
  - A Compose file there is read as text for its images, without its build arguments. `docker compose config` does not
    run on it, because it is often a layer that is invalid without the application's file.
  - The toolchain in an official image's tag comes from `image_toolchain` in `mercury_manifests.py` alone. Beside it,
    `feature_toolchain` reads the `version` of the eight official Features that install a language, also when a plain
    string stands in place of the options. A word such as `lts` gives no release, and the options of another author's
    Feature mean what that author says. Both versions come
    [after every one that the project states itself](#how-versions-and-toolchains-are-resolved).
- **APT installs (#39, #166):** literal Ubuntu `apt-get` installs (`sudo -E`, `DEBIAN_FRONTEND=...`, `-qqy`, `g++`,
  recommended packages, plus top-level SourceHut `packages:` on `ubuntu/24.04`, `ubuntu/noble` and `ubuntu/lts`) are
  verified on the image and attached to the suite they precede, one step at a time. A refused package fails only
  its step as `ci_step_failed`. `dpkg-query` checks the exact name and `dpkg-checkbuilddeps` (from `dpkg-dev`)
  checks whether an installed package provides it. An install depending on an earlier shell
  setup is not moved ahead of it. Unreadable installs, non-Ubuntu SourceHut `packages:` (`archlinux`, `alpine/*`) or
  exports emit explicit gaps.
- **A job on another release or APT image (26 December 2026):** `runs-on: ubuntu-22.04`, `ubuntu-26.04`, a GitLab
  `image: debian:12` or a SourceHut `image: ubuntu/22.04` installs on Daodan's Ubuntu 24.04 image like any other job,
  and the step keeps its other commands.
  The step's name ends with «the CI installs on `<image>`, Daodan on Ubuntu 24.04» (`mercury_ci._apt_target`,
  `_install_step`), so a name the image lacks fails beside the job's image. The sentence «APT targets `<image>`»
  (`_apt_platform`) stays beside the names Daodan does not install: those only offered (another job's, those after the
  suite's first test step, those under a condition) and those held back after another command.
- **Known limits & problems met:**
  - Daodan runs no action. One whose name says `setup` and a tool that Daodan prepares (`mercury_ci.PREPARED`:
    `actions/setup-node`, `pnpm/action-setup`) gives no gap. Any other but the checkout gives `ci_step_not_run`. Until
    27 December 2026 the word `setup` was enough. Neovide's job installs Neovim with `rhysd/action-setup-vim`: three of
    its tests failed for the missing `nvim`, and no gap named that step
    ([run](https://github.com/acaprino/daodan/actions/runs/52087443932)).
  - Only the action's name is read. `dtolnay/rust-toolchain` and `coursier/setup-action` give a gap although Daodan
    prepares Rust and sbt. `actions/setup-node` before `go test` gives none, although the container of a Go suite has
    no Node: tests that start `node` fail there without a cause.
  - `GITHUB_ENV`, `GITHUB_PATH` and `GITHUB_OUTPUT` only work on the CI's own runner -> writing them emits `ci_step_incomplete`.
  - GitLab jobs with `tags` get no verdict and only offer installs.
  - `healthchecks` targets `ubuntu-26.04`: until 26 December 2026 the whole step was held back (`ci_step_not_run`)
    for its release, and its `pip install coverage` with it. The runs of 23 and 24 December exited 127 for it. Since
    25 December `coverage run` is stripped ([Python](#python)). Holding a step back for its
    release loses its other commands: the check of each name is what protects from a wrong one.
  - Ubuntu 24.04 renamed libraries to `...t64` (`libssl3`, `libcups2`, `libgtk-3-0`). APT installs the new package for the
    old name, and `dpkg-query` alone called it missing. dpkg's dependency check accepts the provider. `libasound2` has
    two providers there, so APT refuses the old name and the step fails.
  - One name without a candidate makes APT install none of the step's names. The gap lists them all.
  - A change to what the reader derives needs a new `CACHE_KEYS` entry in `mercury_ci.py`. Without it a project already
    analysed keeps its old CI steps.
  - A name both releases have installs Ubuntu 24.04's version, not the job's: nothing compares the versions.
  - `alacritty` lost a Linux-passing suite declared only inside a Windows/macOS job (kept on purpose).
  - Task runners pass no `-j`/concurrency flag (`mise` defaults to 8, `task`/`just [parallel]` unbounded); only `taskset`
    and container RAM bound them.

**Example.** The shop's CI runs `sudo apt-get install -qqy libvips-dev` before `uv run poe verify`, where `verify`
sequences `lint` and `test = "pytest"`. Daodan unwraps `poe verify` to `pytest`, verifies and installs `libvips-dev`
before that suite. On a SourceHut `.builds/linux.yml` with `image: archlinux`, `packages: [libvips]` and `cd shop/api`
followed by `cargo test --features=wayland`, Daodan maps `cd shop/api` to `api`, discovers the `wayland` suite with its
variables, and reports an explicit gap on `packages` instead of passing Arch package names to Ubuntu APT.

**Example.** The shop's `.forgejo/workflows/test.yml` runs on the label `docker` in a PHP image, starts MySQL with
`systemctl` and runs `php${{ matrix.php }} ./vendor/bin/phpunit`. Daodan lists the PHPUnit suite and runs none of the
job's steps, because the image is not its Ubuntu. Without that image, with `runs-on: ubuntu-24.04` and MySQL under
`services:`, the same suite would come with its database, its APT packages and `TEST_DATABASE_URL`.

**Example.** The shop's job runs on `ubuntu-22.04`, and one step installs `libssl-dev` with APT and `coverage` with pip.
Daodan installs `libssl-dev` on Ubuntu 24.04, checks it and runs the pip line. Had the step also asked for
`libasound2`, which Ubuntu 24.04 lacks, APT would install neither. The person would see that step failed, with both
names and the job's release, and the pip line and the tests would still run.

**Example.** The shop declares `[tool.pdm.scripts]` with `test = "pytest"` and `complete = { call = "shop.cli:done" }`,
while its `go-gateway/` subfolder has a `Taskfile.yml`. In CI, `pdm run test` binds preceding APT packages and shared
`_` `env` variables to `pytest`, `pdm run complete` stays a Python callable node rather than a shell command, and
`task test` inside `go-gateway/` stays with Go Task instead of matching a root `[tool.taskipy.tasks]`.

**Example.** The shop's job installs `libasound2-dev`, runs `cargo binstall cargo-nextest` and then
`cargo nextest run --locked --profile ci`, and its last line renames the report with `${{ matrix.os }}`. The App shows
the nextest command as the suite. Daodan installs `libasound2-dev`, skips the installation of nextest and runs
`cargo test --locked --tests --no-fail-fast` under Callgrind.

**Example.** The shop's job runs `actions/setup-node@v4` and `example/setup-printer@v1` before its tests. Daodan prepares
Node itself and does not run the second action, so the tests that print a receipt fail. The person sees those failures
and a gap that names the step of the printer.

**Example.** The shop's matrix lists `{ name: linux, os: ubuntu-latest }` and `{ name: windows, os: windows-latest }` under
`target`. One step runs `cargo --version`, and the next installs `libasound2-dev` if `matrix.target.name == 'linux'`.
Daodan takes the Linux row, and the suite of that job gets `libasound2-dev`.

**Reference tests.** `tests/test_findings_system_packages.py`, `tests/test_findings_ci.py` (gate `MODULE_RUNTIME`),
`tests/test_ci_prerequisites.py` (gates `CI_PACKAGES`, `NORMCAP`, `NORMCAP_DBUS`),
`tests/test_findings_ci_conditions.py`, `tests/test_command_nodes.py`, `tests/test_poe_and_sourcehut.py`,
`tests/test_forgejo_gitea_actions.py`, `tests/test_cargo_nextest.py`,
`tests/test_python_script_runners.py`, `tests/test_native_command_nodes.py` and
`tests/test_real_native_task_tools.py` (gate `BUILD_TOOLS`).

---

## Desktop windows, Electron and Tauri

Page: [desktop windows](../architecture/services/desktop-windows.md)

- **Recognized by** reachable toolkit imports on the step 5 SCIP call graph (Tk, PyQt, PySide, wxPython, GTK — never by
  script filename, #48, #49), by Electron/Tauri packages, or in step 4 by what the build tool states (MSBuild `WinExe`,
  Fyne and Gio among Go's `Deps`, Compose, JavaFX) and by the project's `.desktop` entries
  ([decision](../adr/2026-12-27-read-the-window-of-a-start-from-its-build-tool-and-its-desktop-entry.md)).
- **Started with** a private X11 screen (`xvfb-run`), private D-Bus session (`dbus-run-session`), and `ldd` +
  `desktop_wheels.py` system library resolution (`daodan/data/system-libraries.tsv`).
- **Control readers (`app.cjs` `readWindow`):**
  1. **Tk `send` (`window_tk.py`):** tried first (`winfo interps` + `send`, zero injected code, respects modal grabs).
  2. **AT-SPI (`window_reader.py`):** via system PyGObject `libatspi`, using pre-action event listener + app main-loop
     roundtrip (up to 2 s; replaced fixed 400 ms sleep that broke GTK 4 handlers running after action return, #133).
  3. **Electron / Tauri:** Playwright `_electron` (`--host-resolver-rules=MAP *.gvt1.com ~NOTFOUND`, #225) and WebKitGTK
     Web Inspector (`webkit.cjs`, fixed `response.url()` crash W3 C4).
- **Web exploration & login walls (`explore.cjs`, #217, #229):** up to 25 pages / 300 presses / 900 s / depth 3. Types
  user/password only into a single-password non-registration form or HTTP auth, and counts sign-in only when a previously
  gated page opens (`login_not_passed` distinguishes `typed`, `signed_in`, `unanswered`, `unverified`, `answerable`).
- **Problems met & limits:**
  - `signal.set_wakeup_fd` wakes `python_record.py` inside C loops (#45, #53); caching `PACKAGES` cut Qt mark time 2 s -> 0.01 s.
  - A second window stops native presses (`window_not_explored`) because ownership of the original window can no longer be proved.
  - Custom-drawn toolkits (`customtkinter`, Kivy, Dear PyGui, Alacritty canvas) expose no accessibility controls; NormCap
    tests need a screenshot desktop portal absent in the container.
  - Static handler bindings + press overlap alone is not proof (timers/loggers fire inside press intervals, #62, #69).
  - **Guided presses (D22.2).** A recorder can stop before dispatch, or the target may change while it opens.
    In `ui_buttons.cjs` check the target again inside the interval. In `ui_window.cjs` only an explicit
    `not_delivered` from the reader rules out delivery after that check. See the [adapter tests](../../tests/ui_gestures.test.cjs).
  - **Electron without browser exploration (`601849ce`).** Starting Electron with `explore=False` crashed as `root` in
    Kiri without `--no-sandbox` and then had no port to wait for (`caprine`, `beekeeper-studio`). Electron modules now
    export `ELECTRON_DISABLE_SANDBOX=1` (read in `electron_main_delegate.cc` before the `getuid() == 0` check), install
    `python3-xlib` and confirm readiness on `DISPLAY=:99` via `window_probe.py`.
  - **Windows of the other languages (27 December 2026).**
    - A `.desktop` file was not in the snapshot: a new kind of file is declared first in the `PROJECT_FILES` of its reader.
    - The tree-sitter reader of shell commands fails on a template's `Exec=@bindir@/shop`; `shlex.split` reads it.
    - `dotnet run` refuses a project with several target frameworks: name one the container can run.
    - .NET Core 3.1 and earlier evaluate as `Windows` (`TargetPlatformIdentifier`), by MSBuild's default.
    - The scan with `ldd` reads neither the libraries inside a jar nor those a program loads by name: the family's
      packages (`display.DESKTOP`) name them. One wrong name fails the whole installation, so check it with
      `apt-get install -s` on the image.
    - The first `go run` of Fyne or Gio compiles C code past the 90 s of a start: it is built before. So is a .NET start.
    - Avalonia draws with GLX, EGL or its own software renderer, in the order the program gives. GLX refuses Mesa's `llvmpipe`,
      the only one in the container. A program that leaves the software one out, as Subtitle Edit does, ended with code 1 and
      no word until `libegl1` was there. EGL works on the private screen (`eglinfo -B -p x11`: OpenGL 4.5, `llvmpipe`).
    - In a real container five windows of eight opened at the first try: Fyne, Gio, egui, and JavaFX with Gradle and with
      Maven ([run 52081712394](https://github.com/acaprino/daodan/actions/runs/52081712394)). The other three
      stopped before the program, at the version of .NET, of CMake and of the JDK, and opened after
      [one correction](../adr/2026-12-27-meet-a-projects-minimum-with-the-latest-release-and-the-tools-own-switch.md)
      ([run 52098371828](https://github.com/acaprino/daodan/actions/runs/52098371828)). The readers found no control in the first five.
    - A program with a window looks for its settings and data where the installation puts them. GLib ends one whose
      GSettings schema is not installed. `gnome.post_install` checks its tools at the setup and says nothing: without one of
      them `meson install` runs none of the scripts. Install `desktop-file-utils`, `gtk-update-icon-cache` and
      `shared-mime-info` before the setup.
    - Meson's own prefix, `/usr/local`, is not on the path of Ubuntu's Python. `find_installation()` takes the Python that
      runs Meson, which with mise has no `gi`: a machine file names Ubuntu's.
    - `libgjs-dev` does not bring the interpreter `gjs`. GNOME Builder's templates name GTK in the sources alone, not in
      `meson.build`.
  - **Still open** for windows and terminals: the
    [priorities of the full run](../../benchmarks/module-runtime/priorities.md#open-after-later-runs).

**Example.** The shop's `till` program opens a Tk window. Daodan discovers it from the step 5 call graph, launches it on
a private screen, presses *Print receipt* via Tk `send`, and links the button to the recorded Python functions.

**When it changes.** For Electron and Playwright, run Electron visits first. For GTK or Qt, verify accessibility role
names (GTK 3 reports `button` where others report `push button`).

**Reference tests.** `test_real_kiri_starts_a_tkinter_script_without_a_manifest` in `tests/test_codebase_map_dynamic_app.py`
(gate `MODULE_RUNTIME`), `tests/test_codebase_map_premap_desktop_entries.py`, `tests/test_w3_high_fixes.py`, [`gui-python`](../../benchmarks/gui-python/README.md) and
[`gui-atspi`](../../benchmarks/gui-atspi/README.md) (gate `SEQUENCE`).

---

## Manifest-only tools

`daodan/core/build_units.py` reads these 12 ecosystems on the host for module structure and (where covered) step 9
provenance, without a container CLI or preparation specialist:

| Tool | Manifests | Current boundary / declared gap |
| --- | --- | --- |
| Composer (PHP) | `composer.json` | Platform packages (`php`, `ext-*`) excluded by Stack Analyzer `.17+`; quality test rejects non-`vendor/package` names (#88); a package in both `require` and `require-dev` is one row with a conflict |
| Bundler / RubyGems | `Gemfile`, `*.gemspec` | `.rb` included in stack inventory; `.gemspec` deps attributed to own file |
| Pub / Melos (Dart/Flutter) | `pubspec.yaml`, `melos.yaml` | `flutter: {sdk: flutter}` treated as toolchain; Dart root preserved; the `ref` of a Git dependency is no version |
| SwiftPM | `Package.swift` | `// swift-tools-version:` and imports read (Stack Analyzer `.23`); the requirement keeps its kind (`from 2.14.2`, `exact 2.1.3`), a branch or a revision is none |
| Deno | `deno.json`, `deno.jsonc` | `npm:`, `jsr:` and URL specifiers emit `deno_specifier_unread`. A task gives only the package that its `deno run`, `install` or `add` names: `deno run npm:vite@5.4.0` gives Vite. The command and its other words, which can hold a password, are never stored |
| Cabal & Stack (Haskell) | `*.cabal`, `stack.yaml` | `manifest_partial` (no Cabal grammar in pinned pack; no GHC model) |
| Dune (OCaml) | `dune-project` | `manifest_partial` (no Dune grammar; no `dune describe` model) |
| MSBuild C++ | `*.vcxproj`, `*.vcproj` | Recognized (Stack Analyzer `.23`), no `compile_commands.json` -> no step 5 |
| Terraform | `*.tf`, `*.tf.json` | Literal sources via `tree-sitter-hcl`; `*.tfvars*` quarantined as `secret_file` and `profile_mechanism_not_supported` |
| Mix, Julia, Buf | `mix.exs`, `Project.toml`, `buf.yaml` | Static unit only; the `tag`, `branch` or `ref` of a Mix Git dependency is no version |

**Example.** The shop's `composer.json` asks for `acme/receipt` `^2.1` in `require` and `^3.0` in `require-dev`. The map shows
one row with `^2.1` and keeps `^3.0` under its conflicts. Composer takes `^3.0` in development and warns that this "can lead
to unexpected behavior" (`ConfigValidator`, 2.8.12). None of the 6 `composer.json` files of the corpus does it.

---

## The tools Daodan relies on

| Tool | What went wrong | Correct today | Where to check |
| --- | --- | --- | --- |
| Kiri (`0.3.2`) | Two engines on one folder; container larger than WSL 2 VM; socket given to project; `/mnt/wsl/kiri` stolen from user | Single `engine.lock`; `KIRI_WSL_DIR=/run/daodan/wsl`; Windows containers capped to WSL VM RAM (#179, #189); `gateway_mode_ipv4=isolated` (`>=0.3.0`); no socket; requires Linux cgroup v2 | `tests/test_codebase_map_kiri_linux.py`, `tests/test_codebase_map_container.py` (gate `CONTAINER`), [`kiri-everywhere`](../../benchmarks/kiri-everywhere/README.md) |
| Playwright (`1.64.1`) & Chromium | `*.gvt1.com` calls prompted the person; layout-shift timing exceeded 10% overhead (#196) | `--host-resolver-rules=MAP *.gvt1.com ~NOTFOUND` on browser and Electron (#225); only observer prepares browsers | `tests/test_w3_high_fixes.py`, `tests/test_codebase_map_dynamic_app.py` (gate `MODULE_RUNTIME`) |
| OWASP ZAP | Active scan would mutate app data | Passive only, over gateway port 3128; version verified in report | `tests/test_codebase_map_zap.py`, `tests/test_zap_launcher_pairs.py` (gate `MODULE_RUNTIME`), [`zap-proxy`](../../benchmarks/zap-proxy/README.md) |
| OWASP Noir (`1.5.0`) | Express mount prefixes via external router factories lost (`anything-llm`) | Sole route source for Express/Hono/Django/FastAPI/Flask ([ADR 09/12](../adr/2026-12-09-take-express-hono-django-fastapi-and-flask-routes-from-noir-only.md)); prefix gap left to upstream; `flows._read_once` deduplicates pathless hits (#188) | `tests/test_codebase_map_premap_noir.py`, `tests/test_codebase_map_flows_noir_binding.py` |
| SCIP indexers | Fixed Node heaps; upstream defects (`scip-dotnet`, `scip-clang`); OOM ignored on exit 0; the graph of a bundle (one line of 100 KB and more) never ended after the indexers had (`evidence30` case 22) | Node heap `4/5` of container RAM (`node.heap_mb`, #181); lightest-first stop on OOM; fork only at pinned commit with register row; a line is read once for all its columns (`code_graph._wide`) | `tests/test_codebase_map_indexers_*.py` (gates `INDEXER`, `JVM`, `CLANG`), `tests/test_codebase_map_code_graph.py`, [`scip-indexing`](../../benchmarks/scip-indexing/README.md) |
| Mercury (`1.27.6-daodan.45`) | Node 24 spiked 15 WASM grammars to 3.3 GiB vs 344 MiB on Node `22.23.4`; Windows 8.3 `TEMP` broke confinement (#177); YAML stderr leaked URL creds; a rule's folder (`.terraform/`) hid the file beside it (`main.tf`), and Terraform became a mention; OSV-SCALIBR loses who needs a package of `pdm.lock` and the registry of `Cargo.lock`, and a file nested 100,000 deep ends its WebAssembly module; Node `22.23.4` crashed in its own WASI functions when a module called them | Internal MIT package (`daodan/data/mercury.tgz` SHA-256), runs on host Node `22.23.4`, `Path.resolve()` temp dirs, `logLevel: 'error'`; sees only inventoried files, and the register of step 1 takes the files of its rules and readers from `--inventory` (`daodan formats criteria`, rule 16); reads lockfiles with [OSV-SCALIBR](../upstream-gaps.md#lockfile-readers) built for WASI where it has no reader of its own, `scalibr/main.go` and `src/lockfiles.ts` correct the readings that the register lists, and a module that ended is started again for the next file; reads npm's overrides with Arborist inside the same process, stopped after 60 seconds for a whole scan (`timed` in [`npmTree.ts`](../../mercury/src/rules/spec/nodejs/npmTree.ts)), with the gap `override_unresolved`, and takes 62 to 99 MiB on the corpus; updated via [stack-catalog agent](../../.claude/agents/stack-catalog.md) | `tests/test_codebase_map_stack_analyser.py`, `tests/test_codebase_map_stack_recognition.py`, `tests/test_stack_package_declarations.py`, `mercury/src/lockfiles.test.ts`, `mercury/src/rules/spec/nodejs/npmPairs.test.ts` (on Actions) |
| Secrets engine (`daodan/secrets/`) | External Secretlint CLI slow (206 s) and disabled by repo `secretlint-disable`; missing base64/UTF-16; short secrets broke JSON | In-process `google-re2` + `pyahocorasick` (70 s on 80 repos), unifies Secretlint `14.1.0`, Betterleaks `2.0.3`, Kingfisher `2.22.0`, Titus `1.3.1`, MS `security-utilities 1.21.0`; updated via [secret-catalog agent](../../.claude/agents/secret-catalog.md) | `tests/test_secrets_*.py`, `tests/test_secrets_channels.py` |
| Vago & Mukade CLI | Pin drifted across 3 files (#117, #164); disappeared release broke desktop build (#154); direct HTTP bypassed Mukade | Every outgoing AI call (including local `llama-server`/Ollama) goes through Mukade CLI; `MUKADE_VERSION` (`engines.py`), `MUKADE_TAG` (`tests/llm_gateway.py`) and `MUKADE_REF` (`tests/modal_live_llm.py`) move together | `tests/test_llm_gateway.py` |
| GitHub's hosted Windows (`windows-2025`) | The list `wsl --install` reads answered 503; `upload-artifact` left out the hidden folder `.daodan`; an empty input of a run started by hand became its default, and no test was selected | WSL is tried five times; `include-hidden-files: true`; one input that is pytest's own command line | [Real proofs](../development.md#real-proofs) (`windows-containers.yml`, `windows-app.yml`) |
| WSL 2, for a long run started by hand | An idle distribution is shut down [after 15 seconds](https://learn.microsoft.com/windows/wsl/wsl-config#general-wsl-settings) (`instanceIdleTimeout`), and [a service does not keep it alive](https://devblogs.microsoft.com/commandline/systemd-support-is-now-available-in-wsl/) | The run keeps a hidden `wsl.exe` of its own: `Start-Process -WindowStyle Hidden wsl.exe '-u root -e bash SCRIPT'` | [`wsl.sh`](../../benchmarks/mercury-kiri/README.md#on-the-aws-machine) |
| The Janura model | Runs outside business hours looked like network failures | Active Mon–Fri 08:30–19:00 Italian time; never name the served model in docs; date every run | `tests/test_llm_gateway.py` with `DAODAN_LIVE_LLM=1` |

**Example.** A live test on the shop fails at 20:10 with a connection refusal. Check the clock before debugging: the
Janura gateway closes at 19:00 Italian time, and the same test passes at 08:30 the next morning.

**Example.** You start forty pairs in WSL from a terminal and close it. No `wsl.exe` is left, so the distribution stops
15 seconds later and the pairs with it. Started with a hidden `wsl.exe`, they go on.

---

## Anti-patterns permanently rejected

Keep this list handy so rejected detours are never rebuilt:

- **Env-var proxies & per-tool proxy hacks (#219 -> #221)** and **OpenSnitch** (requires root/`CAP_NET_ADMIN`/eBPF and
  filters post-DNS): always fix the transparent gateway.
- **OpenTelemetry for runtime frontiers ([ADR 01/12](../adr/2026-12-01-reject-opentelemetry-for-runtime-frontiers.md)):** 0/50 spans mapped to `file:line`, broke `python_record.py` and
  `javascript_record.js`. Use exact recorders or `frontiers_not_observed`.
- **Auto-reinstalling missing `pkg-config` `-dev` packages in retries (#80):** +42% time, failed decision rule.
- **Dynamic service hosts in Stack Analyzer ([ADR 13/12](../adr/2026-12-13-find-addresses-and-connections-in-daodan-not-in-the-stack-recognizer.md)):** Stack Analyzer is strictly static dependency/technology recognition.
- **Placeholder-only `.env` inside Kiri (Codex 15/12):** breaks real loaders (`microblog`, `full-stack-fastapi`). Use
  selective `file_env` + masking before truncation.
- **Keyword/regex triggers in Senior Review (#175 -> reverted #184)** and **browser layout-shift measurement (#196)**.
- **Core Python reading Markdown files (`support_table.py`, deleted `d736df8be`)** and **blocking user-selected harnesses
  like Codex CLI (`72cb979ca`)**.

---

## When a tool releases a new version

Use the [manual review procedure and entry layout](../upstream-gaps.md#maintaining-version-support)
for every affected operation. The [Next.js comparison](../plans/compatibilita-versioni.md#2-prima-misura-con-nextjs)
shows how to plan cases across a command change. Automatic release detection is proposed.

1. **Read** the tool's card, its section here, its [version evidence](../upstream-gaps.md#version-support)
   and its [gaps](../upstream-gaps.md#register-of-forks-and-gaps).
   Then read the release notes, and the published upstream source where a row names a file.
2. **Check the four recurring upgrade hazards:**
   - *CPU/memory accounting:* does the new release still follow container affinity/cgroup or regress to `os.cpus()`/`sysinfo`?
   - *Environment & process lifecycle:* any new cache/strictness/process-group behavior (`CI=true`, `UV_FROZEN`, `process_group`)?
   - *Backward compatibility:* does the new default break older constrained runtimes (`npm 12` on Node 18, JDK 27 on Maven/Gradle, Python 3.15 wheels)?
   - *New network hosts:* does it contact a new registry or metadata endpoint?

   Then check its [progress](../architecture/analysis-playbook.md#report-the-progress-of-a-tool): has a form appeared,
   changed or been documented?
3. **For a pin change**, move the pin and SHA-256 together in every place the card names. Split the version
   evidence where behavior changes. For an expert's version-specific parameter, follow the
   [`VERSION_RULES` protocol](../upstream-gaps.md#version-rules-how-they-are-maintained).
4. **Re-record fixtures** inside a container whenever command words or tool output changed (`tsc`, `gradle`, `maven`,
   `sbt`, `cmake`, `meson`). The image with these tools waits for its
   [conversion](../backlog.md#8-prove-che-aspettano-la-conversione-da-modal).
5. **Test** in the ladder below, stopping at the first failing level. [Record the outcome by version](../upstream-gaps.md#maintaining-version-support)
   even when the update passes or a run is pending. Update the affected [planner card](planner-cards.md),
   tool card and guidance here in the same pull request.

**Example.** pnpm releases a new major. You check `verifyDepsBeforeRun` and process-group handling, move the pin, pass
the free tests, and one real project surfaces a new host: you allow it once and document it in the pull request.

---

## Reference tests, from the quickest to the longest

| Level | Where | Command |
| --- | --- | --- |
| 0 · Minimal `Verify` | GitHub Actions, on every push to `develop` | `.github/verify.json` (`viewer/`, `tests/references/`, `test_w3_*`, `test_secrets_channels.py`, `test_security_sources.py`, `test_protected_copy.py`, Windows `cargo fmt/clippy`) |
| 1 · Pure tests of what you touched | a cloud session | `pytest <files> -q` |
| 2 · The gateway with real clients | a cloud session, as root | `sudo python benchmarks/transparent-gateway/trial.py --out results.json` |
| 3 · One tool on a real Kiri `0.3.2` | GitHub Actions, by hand | `gh workflow run windows-containers.yml --ref develop -f 'tests=<file> -k <name>'` |
| 4 · Daodan's window on one project | GitHub Actions, by hand | `gh workflow run windows-app.yml --ref develop -f version=<release> -f url=<project> -f branch=<branch>` |

- Levels 3 and 4 start only when the owner asks ([Real proofs](../development.md#real-proofs)).
- The five pilot projects and the corpus have only a launcher for Modal: they wait for its
  [conversion](../backlog.md#8-prove-che-aspettano-la-conversione-da-modal) and are not started.
- **Check `skipped` on level 3:** a gate named in the tables above is the variable `DAODAN_<GATE>_SMOKE`. Without it the
  tests on a real Kiri are skipped and pytest still reports green. The workflow sets every one.
- A real run that asks for hosts needs an answer before you start it: `egress.analysis(name, allow_all_hosts=True)`, as
  in `tests/test_tool_progress.py`, or `egress.reply` with `once`. Without one the preparation fails on `github.com`.
- Level 1 needs the packages [Real proofs](../development.md#real-proofs) names.
- Before blaming your change for a red test, compare it with the
  [tests known to be red](../../benchmarks/minimum-product/findings.md#tests-known-to-be-red).

**Example.** You change how Cargo's targets are read. The pure tests of level 1 pass. You ask the owner for one run of
level 3 with `tests=tests/test_codebase_map_container_runner.py -k "smoke and cargo"`. The window of level 4 is not
needed, because no start changed.

### The five pilot projects

Shared reference for tests and starts. What each one passes today is in the latest section of
[`pilot.md`](../../benchmarks/minimum-product/pilot.md).

| Project | What it proves |
| --- | --- |
| Paperless-ngx | pnpm, Angular, Playwright, uv with an open range |
| Alacritty | Cargo, native window |
| LLDAP | Cargo server, systemd subcommand, Dockerfile with `gpg` |
| Healthchecks | Django, Compose, apt packages in CI |
| NormCap | Qt, D-Bus, Python window |

---

## Add to this page

Add a problem whenever it cost a wrong run or a wrong fix and can happen again. Write what happened, the pull request
or commit, and the rule that holds today. Keep exact commands and pins in the tool's card and upstream tool defects in
the register. If a rule here stops being true, update it in the same pull request that changes the code. Give every new
check or edge case an **Example.** using the shop.

A problem that is still open goes, with what would settle it and the test to write, in the
[priorities of the full run](../../benchmarks/module-runtime/priorities.md#open-after-later-runs). It enters this
page, with the rule that holds, in the pull request that corrects it.
