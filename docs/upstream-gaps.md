# Version support and upstream gaps

[← Gap kinds](reference/gap-kinds.md) · [L4 · Tools and catalogs](README.md#tools-and-catalogs) · [Tool playbook →](reference/tool-playbook.md)

[Next.js](#nextjs) · [Frameworks and libraries](#frameworks-and-libraries) · [Toolchains and build tools](#toolchains-and-build-tools) · [Maintenance](#maintaining-version-support) · [Forks and gaps](#register-of-forks-and-gaps)

## Version support

**Example.** The shop runs Next.js `16.5.3` with Yarn 4 and no `node_modules`. Daodan recognizes Next.js, but the
operation that lists its pages has no way to load it there. You see a gap for that folder. The number of pages in the
shop remains unknown.

Look up **the operation and the version together**. A [coverage score](technology-support.md) describes the
features Daodan has. The [tool cards](reference/build-tools/README.md#capability-matrix) and
[internal pins](reference/languages.md#tools) say how it picks a binary. This [register](adr/2026-12-26-record-version-support-by-operation.md)
records which results have evidence.

| Evidence | What you can conclude |
| --- | --- |
| **Benchmark** | A retained run records the result for this operation and combination. |
| **Reader test** | A test uses recorded output from the actual tool. The claim covers reading that output. Installation and execution on a new project remain unverified. |
| **Source** | The official interface or the adapter establishes a requirement or limitation. A command's presence alone leaves the result unverified. |
| **Unverified** | There is no version-specific result here. This includes every unlisted version, operation or combination in the [catalog](reference/stack-catalog.md), even for a technology marked `full`. |

**Review of existing evidence · 26 December 2026 · [Daodan `bd4ca203c`](https://github.com/acaprino/daodan/tree/bd4ca203c11a8a0f64ca4ae10d4ba02c57461daa).**
This date applies to the tables in this section, except the rows that name a later run. The linked records retain their
original runs and revisions where known. A version from a fixture lockfile identifies that fixture. Only an execution
record can confirm what ran.

For Node.js, npm, pnpm, Yarn, Bun, TypeScript and Next.js the cases to measure, with their expected results and the ones
still without proof, are in [`version-cases.json`](../benchmarks/tool-coverage/version-cases.json). The other technologies
are in the [inventory](../benchmarks/tool-coverage/version-support.md).

### Calling a public host behind Kiri

**Example.** A payment client opens TLS asynchronously. The project line appears on a
socket event that lacks the requested host. The analysis retains the contact and leaves
the caller unknown.

**1 January 2027 · Daodan `827f6027e` · [Windows Kiri 0.3.2](https://github.com/acaprino/daodan/actions/runs/53137893677).**
The [benchmark](../benchmarks/connection-sites/README.md) declares no project version or
package resolution. It reads the executed versions from Python in the preparation image
and Daodan's Node distribution. Direct HTTPS, a callback and a library supplied both facts.

| Executed runtime and interface | Requested host, port and first project line in one event | Decision |
|---|---|---|
| Python 3.12.3, `sys.addaudithook` | 3/4. Async TLS resolves in another thread and connects to the gateway IP. | Keep an origin gap. |
| Node 24.22.3, `diagnostics_channel` | 3/4. Async TLS gives a socket without host or port. | Keep an origin gap. |

Neither qualifies for an observer or a version rule. Other releases remain unverified.
Repeat the four cases per runtime before changing this decision. These probes introduce
no package dependency or change to the inventory, version comparison or advisory sources.

### Static addresses in settings and source strings

**1 January 2027 · Daodan `781037862`.** [Mercury, sites=all](https://github.com/acaprino/daodan/actions/runs/53137775780)
on Python 3.13 tests catalog suffixes and masked contexts with the snapshot readers below.
Without an index two of four unresolved sites lack annotated lines. The recorded
`scip-typescript@0.6.2` and `scip-python@0.6.8` fixture indices preserve seven and five HTTP
edges respectively. Requests 2.32.3 is the indexed dependency. Client execution and runtime
versions remain unverified. See the [comparison](../benchmarks/service-hosts/README.md#lexical-replay--1-january-2027).


**Example.** A shop lists its payment host in a YAML file and a Vue template. Daodan finds the two
locations. The result gives no evidence that the running shop contacted the host.

**31 December 2026 · Daodan `884b0db42` · Python 3.13 runner.** These are Daodan reader versions.
The [synthetic benchmark](https://github.com/acaprino/daodan/actions/runs/52924716807) exercises
the formats below. Project toolchains, runtime versions and untested syntax remain unverified.

| Operation | Internal reader and limits | Evidence |
|---|---|---|
| Read Dart, Elixir, PHP, Ruby and Swift strings and Vue attributes | Tree-sitter 0.26.0 with language pack 1.13.5. Syntax locations only where symbols are unavailable. | [Fixtures and query compilation](https://github.com/acaprino/daodan/actions/runs/52923988142) at `8298007a2`, then the benchmark above |
| Read JSON and YAML values | Python JSON validation for JSON and PyYAML node marks for both. PyYAML ≥6 declared, exact installed version unverified. Alias nodes count once. | [Reader tests](https://github.com/acaprino/daodan/actions/runs/52924714196) |
| Read public environment examples | python-dotenv 1.2.2, pinned for `parser.parse_stream` and assignment locations. No environment expansion or active profile selection. | [Reader tests](https://github.com/acaprino/daodan/actions/runs/52924714196) |

Repeat with `sites=unit:test_address_readers` and `sites=test_replacement_coverage` in Stack Analyzer.

**Static deployment and caller bindings · 31 December 2026.** The Python fixture supplies
SCIP symbols for Python stdlib 3.12 `os.getenv` and Requests 2.32.3 `get`. The TypeScript fixture
supplies method and parameter symbols. Both use the snapshot's Tree-sitter readers above.
The [configuration and wrapper checks](https://github.com/acaprino/daodan/actions/runs/52932208942)
at `7c776370c` use the Compose reader's image starts and profile facts from fixture data.
The [method check](https://github.com/acaprino/daodan/actions/runs/52932937118) at `3e028294d`
requires an indexed receiver. Run `sites=unit:test_address_bindings` to repeat these reader tests.
Execution of Compose, the indexers and the application is unverified by these fixtures.

**Static arguments · 31 December 2026.** The [targeted Step 8 regression](https://github.com/acaprino/daodan/actions/runs/53007611992)
at `0497b98b1` used Kiri 0.3.2, `scip-python@0.6.8` and `scip-typescript@0.6.2`
with `@types/node@26.6.12` on pinned files. All 17 previously missing caller pairs matched.
The [reader suite](https://github.com/acaprino/daodan/actions/runs/53008901941) at `44af66186`
uses Python 3.13's `inspect.Signature.bind` for Python argument matching. The project runtime
versions and actual traffic remain unverified. See the [limits and replay selectors](../benchmarks/service-hosts/README.md#general-binding-rules).

**Node environment keys · 31 December 2026.** The [JavaScript replay](https://github.com/acaprino/daodan/actions/runs/53008897426)
at `44af66186` used `scip-typescript@0.6.2` with `@types/node@26.6.12`. The index establishes
the merged global and the reader identifies the key. Node 22.19.8 type declarations are
represented by synthetic symbols only. No Node runtime value or deployment was verified.

**Python environment mapping · 31 December 2026.** On Windows with Python 3.13,
Tree-sitter Python 0.25.0 and Kiri 0.3.2, `scip-python@0.6.8` indexed the mapping as
`python python-stdlib 3.11 os/environ.environ.` in the [symbol check](https://github.com/acaprino/daodan/actions/runs/53032209386).
The version in that symbol describes the index. The project's runtime version is unknown.
At `5e506dc2b` the [real replay](https://github.com/acaprino/daodan/actions/runs/53032648585)
passed `benchmarks/service-hosts/indexed.py::test_mapping_index` and
`benchmarks/service-hosts/blind30.py::test_blind30[6]` on **Real containers on Windows**.
Direct and aliased subscriptions and `.get` yield public literal keys. Dynamic keys,
shadowed receivers and defaults supply no destination. The [reader suite](https://github.com/acaprino/daodan/actions/runs/53032648661)
uses `sites=unit`. See the [whole repository checks](../benchmarks/service-hosts/repositories.md)
for the separate question of deployment and caller evidence.

**Cross-file bindings, Compose sequence/nested contexts and independent 30-repo validation · 31 December 2026 – 1 January 2027.**
On Daodan `7a66b788a` (Windows `windows-2025`, Python `3.13.17`, Tree-sitter Python `0.25.0`, Kiri `0.3.2`,
`scip-python@0.6.8`, `scip-typescript@0.6.2`, `scip-go`, `scip-java`, `rust-analyzer`):
- **Reader & regression evidence:** [Mercury `sites=all`](https://github.com/acaprino/daodan/actions/runs/53053279479)
  passed (`372` unit tests + `128` subtests, `113` registry/stack tests, `47/47` labelled/synthetic sites).
  [Holdout + indexed](https://github.com/acaprino/daodan/actions/runs/53047141677) passed `12/12` holdout and `5/5` indexed.
  On the [9-repository regression](../benchmarks/service-hosts/repositories.md#regression-after-step-8-cross-file-consolidation--31-december-2026)
  ([run 53047144872](https://github.com/acaprino/daodan/actions/runs/53047144872),
  [run 53047409045](https://github.com/acaprino/daodan/actions/runs/53047409045),
  [run 53053279934](https://github.com/acaprino/daodan/actions/runs/53053279934)),
  all `5/5` fresh-index repositories (`0/3 -> 3/3` cross-file imports) and `3/3` partial-index diagnostics
  completed with `0` wrong attributions.
- **Independent 30-repository validation (frozen product `7a66b788a`, 4,935 files, 8 languages):**
  [`benchmarks/service-hosts/validation30.md`](../benchmarks/service-hosts/validation30.md)
  ([runs 53055251684–53055284950 & 53059641405](https://github.com/acaprino/daodan/actions/runs/53055251684))
  measured `17` fresh/syntax-only (`15` complete, `2` incomplete), `11` partial-index kept separate
  (`10` complete, `1` incomplete), `2` unmeasured infra, and **`0` false positives** across all 30.
- **Observed limits (unchanged in frozen product):**
  1. Wildcard Python imports (`from .settings import *`) mark module scope unresolved (`#16 django-helpdesk`).
  2. Anonymous callback callers (`test(..., async () => ...)`) produce direct edges on `<module>` but are not yet matched in `address_bindings._arguments` (`#19 nostr-tools`).
  3. Explicit `import * as process from 'node:process'` namespace imports are not yet recognized as Node's env global (`#14 lobehub`, compounded by npm `ERESOLVE`).
  4. Structural SCIP limits: binary `index.scip` withheld by container `.env` scrubbing when a committed `.env` holds common ASCII tokens (`FSDS` `.env:POSTGRES_USER`); upstream dependency `restore_failed` (`10/30`); Rust `proc_macro_not_built` (`1/30`); GOPATH Go without `go.mod` (`scip-go` unavailable) and buildless Java (`scip-java` unavailable).
  Project runtime versions and live network traffic remain **unverified**.
- **Step 8 follow-up rules · 1 January 2027 (Daodan `2b51871de` / `108b465cb`):**
  Closed the three general Step 8 false negatives observed above without weakening secret controls
  (`container.py`'s `protected` `.env` withholding on `FSDS` remains intentionally strict):
  - **Reader & parity tests:** [Mercury `sites=all`](https://github.com/acaprino/daodan/actions/runs/53120496056)
    passed (`375` unit tests + `128` subtests, `113` registry/stack, `47/47` labelled/synthetic sites).
  - **Real Windows Kiri replays:**
    [validation30 `#14`, `#16`, `#19` + `test_protocol`](https://github.com/acaprino/daodan/actions/runs/53120093229)
    passed `4/4` (`#14` `node:process`, `#16` Python post-star-import binding, `#19` anonymous callback caller
    all `incomplete -> complete`, `0` false positives);
    [`indexed.py` + `holdout.py`](https://github.com/acaprino/daodan/actions/runs/53120097193)
    passed `18/18` (`0` regressions).
  - **Remaining limits:** `container.py` withholding of binary `index.scip` for flagged `.env` files,
    upstream dependency `restore_failed`, GOPATH Go without `go.mod`, buildless Java, project runtime
    versions and live network traffic remain **unverified** / structurally bounded.

**Example.** A Python store uses a library name as a private setting. A symbol in its
index contains the same bytes. Daodan withholds the original index, keeps unaffected
records only after another complete byte check and reports partial coverage.

On 1 January 2027, Kiri 0.3.2 and `scip-python@0.6.8` at `41d9feaec` recovered the
[FSDS read and profile](https://github.com/acaprino/daodan/actions/runs/53126088532)
with `scip_records_withheld` and `restore_failed`. With `scip-typescript@0.6.2` at
`1bda41fe6` the same safeguard retained a [TypeScript key](https://github.com/acaprino/daodan/actions/runs/53127513613)
in case 8, without resolving the deployment. The [record boundary](adr/2027-01-01-keep-only-complete-safe-scip-records.md)
withholds the entire matching output if recovery is unsafe, malformed or over budget.
The adapters use the existing
Python and npm ecosystems. Recovery supplies no additional package identities, versions,
inventory fields or advisory sources. See the [independent measurements](../benchmarks/service-hosts/evidence30.md).

### Next.js

**Example.** The shop on `14.2.3` has `app/account/page.tsx`. Daodan lists `/account` for that file and says that
Next.js `14.2.3` ran on Node.js `26.15.1`. If the shop also had `pages/account.tsx`, Next.js would refuse the pair, and
Daodan would show a gap with the two files.

**Reviewed on 26 December 2026** with the reader `next@daodan/premap/v5`, which asks the installed `next` for the list
its own `next build` starts from ([decision](adr/2026-12-26-list-nextjs-routes-with-the-functions-its-build-uses.md)).
Each run restores a project in Kiri, lists its routes, builds it and compares the list with the manifests the build
wrote, where it wrote them. Unless the row says otherwise, Node.js was `26.15.1` with npm `11.21.3`. The [method and the
results](../benchmarks/tool-coverage/version-support.md#nextjs-14-15-and-16) name the Daodan revision of each run.

| Project version | Operation | Result and evidence |
| --- | --- | --- |
| `14.0.4`, `14.1.4`, `14.2.35` · `15.0.8`, `15.1.12`, `15.2.9`, `15.3.9`, `15.4.11`, `15.5.0`, `15.5.31` · `16.0.11`, `16.1.7`, `16.2.12`, `16.3.8`, `16.4.6`, `16.5.3` | List pages, API routes and route handlers of both routers, with address and file | **Benchmark · supported** for the last patch of each minor line, `15.5.0` included. The [same shop](../tests/test_next_versions.py) gives the same eleven entries on every version, and its build serves the same addresses. |
| `14.2.3` declared, locked, installed and executed | Discover the known pages of a real project | **Benchmark · supported.** [Next Subscriptions](../benchmarks/minimum-product/w2.md#entries-d062) at `bdd081320`: `/`, `/account`, `/signin`, `/signin/[id]` and three route handlers, each bound to its function. They equal the [reference](../examples/next-subscriptions/graph.json). The build stops for missing keys after writing its manifests, which serve the same addresses. |
| `14.2.15`, `16.4.6` | The same on two other projects | **Benchmark · supported.** [`js-nextjs`](../tests/fixtures/benchmarks/project-model/fixtures/js-nextjs/package.json) and the [control shop](../tests/fixtures/benchmarks/system-map/real-paths/next-shop/package.json), without its layout. The build of `js-nextjs` stops for want of a database, after writing the same addresses. |
| `14.2.35`, `16.5.3` | Node.js of the lower bound (`18.17.0`, `20.9.0`) and a custom `distDir` | **Benchmark · supported.** |
| `16.5.3` | Packages installed by pnpm `11.29.1`, Yarn Classic `1.22.22`, Bun `1.4.5` | **Benchmark · supported.** |
| `16.5.3` with Yarn `4.19.0` | Plug'n'Play, without `node_modules` | **Benchmark · not supported.** No route is listed and the folder has a gap. |
| `14.2.35` beside `16.5.3` | Two versions in one npm workspace | **Benchmark · supported.** Each folder is read by its own `next`. A third one, whose configuration throws, is a gap. Only the `16.5.3` folder was compared with a build. |
| `14.2.35`, `16.5.3` | A page in `app/` and one in `pages/` for one address | **Benchmark · refused, as `next build` does.** Neither file is a row. One gap names both. |
| Other releases of 14, 15 and 16 | List the routes | **Unverified.** The functions are internal to Next.js and can move in a patch. Where one is missing Daodan falls back to `next typegen`, which exists from [`15.5.0`](https://github.com/vercel/next.js/blob/v15.5.0/packages/next/src/bin/next.ts#L387), and says so in a gap. |
| 13 and earlier | List the routes | **Unverified.** Up to 13.4 the functions take other arguments: no route is listed, and the gap says so. |

What the list leaves out, on every version: metadata routes such as `sitemap.ts`, the prefixes of `i18n`, and the
addresses that `rewrites`, `redirects` or the middleware add. A `basePath` is told by a gap, and the addresses stay
without it. A page that intercepts another has the address of the page it covers.

The [build worker rule](#register-of-forks-and-gaps) changes at `16.5.0`. It affects CPU sizing independently
of route discovery. The [step 6 contract](architecture/steps/06-find-entry-points.md#route-sources) also allows
other sources to report entries.

### Frameworks and libraries

The [reader catalog](../daodan/core/registry_build.py) identifies dedicated integrations. Versions separated
by commas are individual cases. A dependency can also appear in the inventory without a dedicated reader.

| Technology | Versions and conditions | Operation and evidence |
| --- | --- | --- |
| Nuxt and `@nuxt/kit` | [3.21.11 and 4.6.4](../tests/fixtures/benchmarks/nuxt-routes/fixture/) | **Reader test.** [Nitro server routes and resolved pages](../tests/test_codebase_map_premap_nuxt.py) in the two layouts. |
| Nuxt 3.21.11, step 5 | `nuxt prepare` on Daodan's Node, for a project whose `tsconfig.json` extends `.nuxt/tsconfig.json` and whose scripts never prepare it | **Real container · supported** (1 January 2027, on `87bbcbeb`, Kiri 0.3.2 on `windows-2025`: [run 53159003230](https://github.com/acaprino/daodan/actions/runs/53159003230)): [the pages, the configuration and the server routes are in the index](../tests/test_codebase_map_indexers_ts_py.py). |
| React Router and `@react-router/dev` | [7.18.6](../tests/fixtures/benchmarks/react-router-routes/fixture/framework/package-lock.json) | **Reader test.** [Route tree, files and exports](../tests/test_codebase_map_premap_react_router.py). A custom app directory leaves a gap. |
| Remix `@remix-run/dev` | [2.17.5](../tests/fixtures/benchmarks/react-router-routes/fixture/remix/package-lock.json) | **Reader test.** [Classic and Vite routes](../tests/test_codebase_map_premap_react_router.py), including one added by configuration. |
| SvelteKit | [2.0.0, 2.15.0, 2.40.0, 2.70.4](../tests/fixtures/benchmarks/sveltekit-routes/fixture/) | **Reader test.** [Route files from `svelte-kit sync`](../tests/test_codebase_map_premap_sveltekit.py) yield the same rows on these fixtures. |
| Angular compiler and compiler CLI | [20.3.35, 22.3.0](../tests/fixtures/premap/angular/) | **Reader test.** [Template events and handler bindings](../tests/test_codebase_map_premap_angular.py) agree. Angular CLI builds are a separate operation. |
| Astro 5.18.2 | `@astrojs/compiler` 2.13.1 on Node 20.20.2 or 24.22.3 | **Reader test.** [Template events](../tests/test_codebase_map_premap_astro.py) agree across the [two Node releases](../tests/fixtures/premap/astro/). |
| Astro 6.4.8 | `@astrojs/compiler` 4.0.0 on Node 24.22.3 | **Reader test.** [Template events](../tests/fixtures/premap/astro/astro6.json). [Handler resolution can still fail](../tests/test_codebase_map_premap_astro.py). |
| Astro 7.4.13 | `@astrojs/compiler-rs` 0.5.3 on Node 24.22.3 | **Reader test.** [Template events](../tests/fixtures/premap/astro/astro7.json) with the Rust compiler. |
| NumPy with the fork of scip-python 0.6.8, step 5 | 1.26.4, 2.0.2, 2.1.3, 2.2.6, 2.3.5, 2.4.6, 2.5.5, 2.6.0 | **Real container · supported** (1 January 2027, on `b840eb15`, Kiri 0.3.2 on `windows-2025`: [run 53191097417](https://github.com/acaprino/daodan/actions/runs/53191097417)). [Small programs end at the first run](../benchmarks/scip-indexing/README.md#python-the-types-that-never-end) and name numpy's functions. |
| SciPy 1.18.1 with the fork of scip-python 0.6.8, step 5 | NumPy 2.5.5 and 2.6.0, Python 3.13 | **Real container · supported** with NumPy 2.5.5, **partial** with 2.6.0 (1 January 2027, on `b840eb15`, Kiri 0.3.2 on `windows-2025`: [run 53191097417](https://github.com/acaprino/daodan/actions/runs/53191097417)). With 2.6.0 the first run [overflows the stack](#register-of-forks-and-gaps). The second, without the packages' stubs, ends and names the packages' functions. |
| Vue, Svelte | Project releases **unverified** | **Source.** The style readers use [Daodan's own compiler versions](../daodan/core/indexers/css_engines/package.json). These pins identify the parsers only. |
| Tailwind CSS | 3.x configuration and 4.x CSS entries | **Source.** [Two paths to look up utilities](../daodan/core/indexers/css_tailwind.js). Exact project releases remain **unverified** by the [simulated answers](../tests/test_codebase_map_css_graph.py). |
| Native libraries | Conan package zlib 1.3.1, vcpkg packages cxxopts `3.3.1#1`, fmt 12.2.1, range-v3 `0.12.0#5` | **Benchmark.** [Restore and identify dependencies for CMake](../benchmarks/tool-coverage/compiled-languages.md#result). These are package revisions, independent of the package managers' releases. |

### Toolchains and build tools

**Example.** The shop declares Go `1.22` in `go.mod`. The saved command reports Go `1.27.3`.
The map preserves the project's minimum and the recording shows which tool produced the module data.
This case leaves execution with Go `1.22` unverified.

| Tool or combination | Version | Operation and evidence |
| --- | --- | --- |
| Node.js with pnpm | Node 20.19.0 with pnpm 8.15.9, Node 22.14.0 with pnpm 9.15.9 | **Benchmark.** [Each folder kept its own pair](../benchmarks/module-runtime/README.md#the-ci-shell-in-the-module-environment) from CI preparation through tests. |
| Node.js with npm and pnpm | Node 24.24.0, npm 11.21.3, pnpm 11.15.1 | **Benchmark.** [Paperless UI](../benchmarks/minimum-product/results/pilot-2026-12-25-dr-d28.jsonl) started and all three UI suites passed on Daodan `7644a8117`. |
| Python with hiredis | Python 3.15.3, hiredis 3.3.0 | **Benchmark · blocked.** [Package build failed](../benchmarks/minimum-product/pilot.md#pilot-on-24-december-2026) before test collection on Daodan `6b2966fe0`. |
| Python | 3.14.6 | **Benchmark · partial.** [Paperless backend](../benchmarks/minimum-product/results/pilot-2026-12-25-dr-d28.jsonl) on Daodan `7644a8117` ran with 3,996 tests passing, 141 failing and 13 skipped. |
| Rust selection for Cargo metadata, step 4 | `rust-version` minima 1.68, 1.75, 1.77.2 and 1.85, edition 2024, lock formats 3 and 4, a provisional Mercury `.44` that was never published | **Real container · supported** (2 January 2027, on the trial build `61c6e5a4`, Kiri 0.3.2 on `windows-2025`: [run 53305817985](https://github.com/acaprino/daodan/actions/runs/53305817985), [run 53305833698](https://github.com/acaprino/daodan/actions/runs/53305833698)). A minimum never chooses the Rust. [Hoppscotch](../benchmarks/mercury-kiri/README.md#cargo-minimum-and-workspace-discovery) gets Cargo 1.101.0 and keeps 2,840 associations. Axum keeps its own `nightly-2026-05-04` and its 874 associations. A missing lock still leaves one partial model. [Policy tests](../tests/test_toolchain_defaults.py) cover explicit rustup pins and channels. |
| Cargo metadata beside `Cargo.lock`, step 4 | Cargo 1.97.0-nightly (1 May 2026), 1.97.1, 1.98.0, 1.100.1, 1.101.0; lock formats 3 and 4 | **Real container · supported** (2 January 2027, the two runs above). On ten public projects [Cargo selects nothing that the lock lacks](../benchmarks/mercury-kiri/README.md#cargo-minimum-and-workspace-discovery). It refuses two of 22 locks by its own rules, with its reason in the gap. A crate that `[patch]` or `[replace]` takes from a folder is **unverified** in Kiri: the [tests](../tests/test_cargo_resolution.py) use answers written by hand, in the form that Cargo 1.100.1 gives on minimal projects. Cargo reads lock format 4 [from 1.78](https://doc.rust-lang.org/cargo/CHANGELOG.html). Up to 1.69 it copies the whole index of crates.io, which took 155 s with 1.68.2. Run one again with `benchmarks/mercury-kiri/native/test_go_cargo.py -k "test_cargo_project and lapce"`. |
| Go modules and workspaces, step 4 | Go 1.24.13, 1.26.0, 1.26.12, 1.27.3, 1.27.4, 1.27.5 | **Real container · supported** (2 January 2027, on `61c6e5a4` with a provisional Mercury `.44` that was never published, Kiri 0.3.2 on `windows-2025`: [run 53305798865](https://github.com/acaprino/daodan/actions/runs/53305798865), [run 53305808670](https://github.com/acaprino/daodan/actions/runs/53305808670)). Eight invented workspaces, of the fourteen there are now, and twelve public projects: members beside and above `go.work`, a missing member, modules of one name in two workspaces, replacements by folder, by version and by a published fork. [Go and Mercury give the same indirect requests](../benchmarks/mercury-kiri/README.md#go-indirect-requirements) in every file that both read. The selected graph is **unverified**. Run one again with `-k "test_go_project and dex"`. |
| Rust and Cargo | Both 1.91.0 | **Benchmark · partial.** [LLDAP on Daodan `7644a8117`](../benchmarks/minimum-product/results/pilot-2026-12-25-dr-d28.jsonl) recorded 170 passes and five failures under Callgrind. The source label `cargo@1.99.1` identifies the metadata reader. |
| Rust and Cargo with Callgrind | Both 1.91.0, Valgrind 3.22.0, elfutils 0.194 | **Benchmark · supported.** [LLDAP on Daodan `4dbf0ff8`](../benchmarks/recording-time/README.md#result), 26 December 2026: the five failures above were timeouts of the recorder. Each of the five ran once more at normal speed and passed. The recorded totals stay 170 passes and five failures, with the gap `recorder_timeouts` in place of `tests_failed`. Run it again with `tests/test_recording_time.py -k "costs and lldap and recorded"`. |
| Rust and Cargo with Callgrind | Both 1.101.0, Valgrind 3.22.0, elfutils 0.194 | **Benchmark · supported.** [ripgrep, Bottom, Axum and Indicatif on Daodan `4dbf0ff8`](../benchmarks/recording-time/README.md#result), 26 December 2026. ripgrep, Axum and Indicatif keep the same calls on `067bfc3a`, which gives Valgrind the symbols of the dynamic linker (glibc 2.39). What the library does when a doctest calls it is [not observed](../benchmarks/module-runtime/priorities.md#open-after-later-runs). Bottom's tests kill the program they start: about half of its 73 programs end before their whole trace is written, and their other calls are not observed. Run it again with `-k "costs and axum and recorded"`, or another name. |
| rustdoc under Cargo's runner | rustc and Cargo 1.101.0 | **Benchmark.** Axum's documentation examples start under Callgrind too, on Daodan `4dbf0ff8`: [since 1.89](https://doc.rust-lang.org/cargo/CHANGELOG.html#cargo-189-2025-08-07) Cargo gives rustdoc the runner of the tests. An example that needs more time is not run again. Versions before 1.89 are not verified. |
| CTest with Callgrind | CMake 4.5.2, Valgrind 3.22.0, GCC 13.3.0 | **Benchmark · supported.** [TinyXML2 and zlib on Daodan `067bfc3a`](../benchmarks/recording-time/README.md#calls-to-a-projects-own-shared-library), 26 December 2026: the calls to a shared library of the project reach its functions, and no callee is without an object. Run it again with `tests/test_recording_time.py -k "costs and zlib and recorded"`. No project of the panel has a test that CTest stops for time: the second run is proven in [`tests/test_callgrind_run.py`](../tests/test_callgrind_run.py), with a stand-in for Valgrind and the CTest of the machine that runs the test. That was 3.28.3 on 26 December 2026. Verify runs it with the one of its Ubuntu image. |
| Rust and Cargo | Both 1.100.1 | **Benchmark.** [Alacritty on Daodan `fa44b825f`](../benchmarks/minimum-product/results/pilot-2026-12-24-candidate.jsonl) passed 267 workspace tests in release mode. |
| Go | 1.27.3 | **Reader test.** [Nested modules](../tests/fixtures/premap/outputs/go_nested.json), local dependency and ignored file in the [module reader](../tests/test_codebase_map_premap.py). |
| Go and Node.js, the names a CI gives them | `stable` for `actions/setup-go`; `node`, `stable`, `current` and `lts/*` for `actions/setup-node` and nvm; mise 2026.11.8 | **Docker + unit test** (27 December 2026, on Daodan `5b721ccd`). mise takes none of them, and [Daodan gives it its own name for each](../tests/test_codebase_map_preparation.py): `go@latest` installed Go 1.27.5. **Real container · supported** (27 December 2026, on `5b721ccd`, Kiri 0.3.2 on `windows-2025`: [run 52114083599](https://github.com/acaprino/daodan/actions/runs/52114083599)): Fyne, whose CI says `stable`, was built and opened its window. **Not supported:** `oldstable`, a gap with its cause: mise's name for it does not work without the network. |
| Node.js, a long-term support line in `.nvmrc` | `lts/*` and `lts/<name>`, as [nvm](https://github.com/nvm-sh/nvm#long-term-support) writes them; mise 2026.11.8 | **Unit test** (2 January 2027, Mercury `1.27.6-daodan.45`, Daodan `327edcd4`). [Mercury's scan](../mercury/src/inventory.test.ts) and [the facts of the map](../tests/test_mercury_manifests.py) keep the line. Any other version with a slash stays refused. **Real container · supported** (2 January 2027, on the trial build `391d43ea`, Kiri 0.3.2 on `windows-2025`: [run 53322685866](https://github.com/acaprino/daodan/actions/runs/53322685866)). The map of `caprine` holds `lts/hydrogen` and that of `elk` `lts/*`. `elk` restores the `docs` folder that names the line, 1,280 packages. In `caprine` the workflows ask for Node 20, which [wins over the line](reference/build-tools/families/node.md#node-choice-and-pin): npm installs 1,377 packages. In this run no folder gets its Node from a line asked by name, such as `lts/iron`. |
| Cargo | 1.99.1 | **Reader test.** [Binary targets](../tests/fixtures/premap/outputs/rust_bin.json) become two start commands in the [reader](../tests/test_codebase_map_premap.py). Test tracing has separate requirements. |
| cargo-nextest | `.config/nextest.toml` and the command line of 0.9.154, read in its source; the project's release **unverified**. In its place Cargo and rustc 1.101.0, and the nightly of 18 October 2026 that Neovide declares | **Real run · supported** (27 December 2026, on Daodan `96b5a97e`). [Profiles, CI suites with the packages, steps, services and variables of their job, and the `cargo test` command that runs the same tests](../tests/test_cargo_nextest.py), on the steps of Halloy and Neovide and the shapes of Atuin, LLDAP and ratatui (`premap/nextest.py`, `premap/mercury_ci.py`, `dynamic/rust.py`). Daodan never starts nextest. Two whole analyses ran such a suite in Kiri as `cargo test` under Callgrind. [An invented shop](https://github.com/acaprino/daodan/actions/runs/52087441568): 5 tests of 5, with the package and the variable of its job and `test-threads = 1` of its profile. [Neovide](https://github.com/acaprino/daodan/actions/runs/52087443932): 234 tests of 237 and 2,531 call sites observed. The other three start `nvim`, which an action of the job installs and Daodan does not run. Run them again with `tests/test_cargo_nextest.py -k "real_suite and shop"`, or `neovide`. Halloy's suite in Kiri, and what the other settings of a profile change, remain **unverified**. |
| npm | 11.19.1 | **Reader test.** [Workspace members and entry files](../tests/fixtures/premap/outputs/npm_workspace.json) in the [module reader](../tests/test_codebase_map_premap.py). |
| pnpm | 11.15.1, 11.28.0 | **Benchmark.** [Reuse the install under CI](../benchmarks/minimum-product/pilot.md#why-pnpm-installed-again) with matching `CI` settings. The [upstream defect](#register-of-forks-and-gaps) spans 11.5.3 through 11.28.0. |
| pnpm with a lockfile in format 6.0 | 9.15.9, 12.31.0 | **Benchmark · supported with 9.15.9.** Next Subscriptions declares no pnpm: Daodan `72b719cdd` chooses 9.15.9 and [restores it](../benchmarks/tool-coverage/results/next-versions.jsonl). 12.31.0, chosen before by `476c4f3db`, **refuses the file** with `ERR_PNPM_BROKEN_LOCKFILE`. Both on Node.js 26.15.1, 26 December 2026. |
| pnpm registries in `pnpm-workspace.yaml` | `registries` by scope, read in the published 10.34.11; `registry`, read by 11.22.0 and ignored by 10.34.11 (the releases between were not read); `registries` by address from 11.23.0, as `registrySettings.js` of `@pnpm/config.reader` 1102.4.1 reads them | **Source + unit test · supported** (2 January 2027, Daodan `327edcd4`). [Each form](reference/build-tools/pnpm.md#in-the-pipeline) gives a package its origin, so a private one takes no advisory of a public package with the same name ([`tests/test_security_sources.py`](../tests/test_security_sources.py), `-k pnpm`). pnpm 10 ignores `registry` there and Daodan follows it all the same: those packages are shown as not checked. A `prefix` is [not read](architecture/services/security.md#packages-from-another-source). In Kiri **unverified**: no reference project declares a registry in this file. |
| Yarn Classic | 1.22.22 | **Benchmark.** [Lockfile restore and Jest](../benchmarks/tool-coverage/javascript-and-python.md#result). Berry uses [different commands](reference/build-tools/yarn.md). |
| Bun | 1.3.2, 1.4.5 | **Benchmark.** [CI preparation and tests](../benchmarks/module-runtime/README.md#the-ci-shell-in-the-module-environment) on QBit and ConvertX respectively. Both still skipped lifecycle scripts. |
| Bun | 1.4.4 | **Benchmark.** [Start the development server](../benchmarks/tool-coverage/javascript-and-python.md#result). |
| TypeScript | 6.0.3 | **Reader test.** [Config references and aliases](../tests/fixtures/premap/outputs/tsc_alias.json), including a failed configuration in the [reader test](../tests/test_codebase_map_premap.py). |
| TypeScript | 7.0.2 | **Benchmark.** [Project-local compiler](../benchmarks/tool-coverage/results/lotto2-turbo-tsc-bun.json) reports three configs and a compile node. |
| uv | 0.11.28 | **Reader test.** [Workspace members and dependency](../tests/fixtures/premap/outputs/uv_workspace.json). The [pip path](reference/build-tools/pip.md) uses uv, so this gives no pip CLI version. |
| Git, on the host | 2.38.1, 2.40.1, 2.43.0 (Debian's, and Ubuntu's 2.43.0-1ubuntu7.5), 2.45.1, 2.55.0 and 2.98.0. Daodan brings none: it uses the one of the machine | **Unit test on real programs** (2 January 2027, Daodan `54a5a0c7`, Linux). [A partial clone that names a program for its fetch, and a hook in the configuration](../tests/test_codebase_map_host_git.py), leave no mark on any of the seven. `GIT_NO_LAZY_FETCH` exists since 2.45.0 and in 2.39.4, 2.40.2, 2.41.1, 2.42.2, 2.43.4 and 2.44.1: on 2.38.1, 2.40.1 and Debian's 2.43.0 it does nothing, and `GIT_ALLOW_PROTOCOL` alone stops the fetch. An empty `GIT_ALLOW_PROTOCOL` still allows the transport without a name (`::x`). Since Daodan `75b4e4cc` it holds a random word, and the same test closes that way too, with `GIT_NO_LAZY_FETCH` taken away as an older Git ignores it. On 2.40.1 the fetch still ran the credential helper of the configuration for the certificate of `fetch.bundleURI`, before it looked at a transport. Since Daodan `aa90f814` that fetch ends when it reads its settings (`fetch.parallel=-1`, from Git 2.29): no mark on 2.20.1, 2.30.2, 2.40.1 and 2.43.0. Since Daodan `5276a41a`, on the same four, no mark either for a filter called `unspecified` or `unset`, for a `core.worktree` that names another or a wider work tree, for a repository kept among the project's files and for the list of branches asked from a folder with a credential helper ([that file](../tests/test_codebase_map_host_git.py) and [the one of the host's programs](../tests/test_codebase_map_host_programs.py): 35 passed and 5 skipped on the first two, which make no sparse index, 37 and 3 on the others). `safe.bareRepository` exists since 2.38. Where a sparse partial clone lacks an ignore file, 2.40.1 and 2.43.0 answer nothing and the copy is a gap; 2.30.2 passes over the file in silence, as every release before 2.39. **Unverified**: those last cases on 2.45 and later, and everything on Windows and on macOS. |
| GitHub Actions, composite actions of the project | `runs.using: composite` in `action.yml` or `action.yaml`, called with `./` or `$/`. Rules read in GitHub's documentation and in the source of `actions/runner` on 2 January 2027 | **Unit test + corpus** (2 January 2027, Daodan `327edcd4`, evaluator of Mercury rebuilt). [The cases](../tests/test_findings_ci_conditions.py) cover inputs, defaults, conditions, a job on Windows and nested actions. On the 418 workflows of 31 public projects ten projects gain the version of Python, Node.js, Java or pnpm, and no fact is lost. **Not verified:** the run in Kiri, `benchmarks/mercury-kiri/native/test_06_copertura.py -k "normcap or karakeep"`. **Not supported:** an action of another repository. |
| mise, tools from a package registry | mise 2026.11.8, backends `npm:`, `pypi:` (`pipx:`), `cargo:`, `gem:`, `dotnet:` | **Unit test** (2 January 2027, Daodan `327edcd4`). [The facts](../tests/test_mercury_manifests.py) are packages of npm, PyPI, crates.io, RubyGems and NuGet, no module depends on them, and [the security step checks an exact version](../tests/test_security.py). Names and versions come from the file: what mise installs is **not verified**. **Not supported:** [the other backends and private registries](reference/build-tools/mise.md#limits-and-known-gaps). |
| Earthly, EarthBuild: the images of an `Earthfile` | `Earthfile` of Earthly 0.8.16 and EarthBuild 0.8.20, grammar [tree-sitter-earthfile](https://github.com/glehmann/tree-sitter-earthfile) `5baef887` (MIT) of the pinned pack 1.13.5 | **Unit test** (2 January 2027, Daodan `327edcd4`). [The images of `FROM` and `--pull`](../tests/test_mercury_manifests.py) and the runtime of their tag. The grammar reads 376 of the 396 files in the source of Earthly and 377 of the 396 of EarthBuild. The others give a gap and no image. **Not verified:** the run in Kiri, `benchmarks/mercury-kiri/native/test_06_copertura.py -k owncast`. **Not supported:** the value of an `ARG`, the targets and their commands. |
| pip requirements files | `pip-requirements-parser` 32.0.1, Mercury `1.27.6-daodan.43` and `.45`. No version of pip declared, and none run by Daodan outside the proof | **Reader test** (2 January 2027, Daodan `1b4cda5f`). [A tracked file in a dot folder, a name from `#egg=` and a file that the commands show is only a limit](../tests/test_codebase_map_premap_python_manifests.py). The ten declarations of `tqdm` reach steps 4 and 9. **Real container · supported** (2 January 2027, Kiri 0.3.2 on `windows-2025`), against uv 0.11.28 and [pip's own installation report](../benchmarks/mercury-kiri/native/test_03_python.py), pip 26.3.1: the two files of `tqdm` ([run 53312517325](https://github.com/acaprino/daodan/actions/runs/53312517325), on the trial build `391ba7b9`) and a file with its constraints ([run 53307893284](https://github.com/acaprino/daodan/actions/runs/53307893284), on `d7495be0`). **Reader test** (2 January 2027, Daodan `4c4bcb17`), on the examples of pip's guide and of pip-tools' layered files: a request has the versions of every line that limits it, and [a file that something may install stays a request](../tests/test_codebase_map_premap_python_manifests.py). **Reader test** (2 January 2027, Daodan `3be350fd`): [a file in UTF-16, or with a byte order mark, gives the packages of one in UTF-8](../tests/test_codebase_map_premap_python_manifests.py), and [a line with more text after its versions gives none](../mercury/src/rules/spec/python/lockfile.test.ts), as in `packaging` 26.4 and pip's own parser. The case with constraints ran on a shop with no command, and is **to run again** with one. |
| pip, options on a line of a requirements file | `--config-settings` since pip 23.1, for `-e` since 24.0; rule read in pip 24.0 and 25.3 (`break_args_options`). Daodan's own tool: `pip-requirements-parser` 32.0.1 | **Unit test** (2 January 2027, from Daodan `4c744fda`). Mercury ends the requirement where pip does ([`lockfile.test.ts`](../mercury/src/rules/spec/python/lockfile.test.ts)). **Limit:** the step 4 reader says that pip rejects the line, because the library does not know the option. No project of the corpus uses it. |
| Poetry | 2.5.0 | **Benchmark.** [Lockfile restore and wheel build](../benchmarks/tool-coverage/javascript-and-python.md#result). |
| Ant | 1.10.18 | **Benchmark.** [Read the model and build `ant.jar`](../benchmarks/tool-coverage/jvm-and-dotnet.md#result). |
| Gradle, Maven | Gradle 9.9.1, Maven 3.10.0 | **Benchmark.** [Module discovery and tests on separate projects](../benchmarks/tool-coverage/results/jvm-real-graph.json). The exact JDK combinations remain unverified. |
| Java with pinned Gradle | JDK 17 when Java is unspecified | **Source.** [Initial JDK selection](../daodan/core/preparation/jvm.py) can change on a plugin request. Check the [Gradle compatibility matrix](https://docs.gradle.org/current/userguide/compatibility.html#java_runtime) for the actual pair. |
| sbt | 1.13.1 | **Benchmark.** [Module discovery](../benchmarks/tool-coverage/results/jvm-real-graph.json) and [one test class under the JVM agent](../benchmarks/tool-coverage/jvm-and-dotnet.md#result). |
| .NET SDK | 10.0.404 | **Benchmark.** [MSBuild, restore and launch](../benchmarks/tool-coverage/jvm-and-dotnet.md#result) of a .NET 7 sample with `DOTNET_ROLL_FORWARD=Major`. |
| .NET SDK, C# calls through scip-dotnet 0.2.16 from the fork (`6dda376aa17f`), step 5 | SDK 10.0.404 builds the tool; the project's own SDK loads it | **Unverified** in Daodan's container at this commit. [The fork's tests](https://github.com/acaprino/scip-dotnet/actions/runs/53293706692) pass on net8.0, net9.0 and net10.0 with the SDKs 8.0.428, 9.0.321 and 10.0.405 (2 January 2027), and the [reader's tests](../tests/test_codebase_map_indexers_csharp.py) on a written index. |
| MSBuild project SDKs and `msbuild-sdks` | The grammar of MSBuild `vs18.0` and NuGet.Client `dev`, read in their source on 2 January 2027; versions of the .NET SDK before 10 **unverified** | **Source + unit test** (2 January 2027, Mercury `1.27.6-daodan.45`, Daodan `327edcd4`). [The three forms, `global.json`, conditions and properties](../mercury/src/rules/spec/nuget/component.test.ts), and [the SDK from its declaration to step 9](../tests/test_nuget_project_sdks.py). On eight projects of the corpus the ten NuGet names lost by Mercury `1.27.6-daodan.43` are declared again. An SDK is [no dependency of its module](../tests/test_nuget_project_sdks.py), and a `global.json` with a syntax error gives no version, where NuGet stops reading after `msbuild-sdks`. **Real container · supported** (2 January 2027, on the trial builds `61c6e5a4` and `d7495be0`, .NET SDK 10.0.404, Kiri 0.3.2 on `windows-2025`): MSBuild imports seven of the nine SDKs at the version and in the projects of the map ([cases and runs](../benchmarks/mercury-kiri/README.md#nuget-project-sdks)). **Unverified** for the other two: no project of DevToys uses its SDK, and MSBuild stops on the project of WinUI Gallery (MSB4019). **Unverified** too for a version written for an SDK that the .NET SDK carries. |
| NuGet `GlobalPackageReference`, and versions that an MSBuild expression, a condition or another file gives | .NET SDK 10.0.404 as the evaluator; NuGet.targets of NuGet.Client `dev` | **Source + unit test** (2 January 2027, Daodan `327edcd4`), on [answers written by hand](../tests/test_codebase_map_premap_dotnet.py) after NuGet.targets and the recorded ones. **Source + unit test** (2 January 2027, Daodan `327edcd4`) for versions with a condition, `Update`, `Remove` and projects with several target frameworks, on [answers written by hand](../tests/test_codebase_map_premap_dotnet.py) after the recorded ones and MSBuild's `Evaluator.cs`. **Unverified** with the real tools. **Real container · supported** for the global package (2 January 2027, on the trial build `61c6e5a4`, Kiri 0.3.2 on `windows-2025`: [run 53305890073](https://github.com/acaprino/daodan/actions/runs/53305890073)): the restore of one project of ILSpy selects `TomsToolbox.Composition.Analyzer`, which the map gives to 16 projects. **Unverified** for the versions: that proof compares them with the evaluation that step 4 reads, not with the releases that NuGet selects. No run had a version that changes with the target framework or with a condition ([what the runs do not prove](../benchmarks/mercury-kiri/README.md#nuget-project-sdks)). |
| .NET SDK, programs with a window | 10.0.404 | **Reader test** (27 December 2026, from Daodan `011d10b7`). [MSBuild's `WinExe`, the target framework and the choice among several](../tests/test_codebase_map_premap_dotnet.py), on recorded answers for eight projects. A program for Windows alone is on the `windows` surface, which no step runs. One on .NET Core 3.1 or earlier has no start. |
| .NET SDK, a GTK 4 window through GirCore | 10.0.404; GirCore 0.8.1; Ubuntu 24.04's GTK 4.14.5 | **Reader test** (27 December 2026, from Daodan `82a46845`). [The surface](../tests/test_codebase_map_premap_dotnet.py), on recorded answers for three projects, and [the libraries it asks for](../tests/test_preparation_libraries.py). The restore and the installation ran by hand in Daodan's image, without a build: they bring `libgtk-4.so.1`. **Real container · supported** (27 December 2026, on `4dd0959a`, Kiri 0.3.2 on `windows-2025`: [run 52113139762](https://github.com/acaprino/daodan/actions/runs/52113139762)): a small [program](../tests/test_desktop_languages.py) (`gircore`) opened its window and AT-SPI read its three controls. **Real container · failed** with DevToys, whose build order only its solution states ([limit](reference/build-tools/dotnet.md#programs-with-a-window)): [run 52113079335](https://github.com/acaprino/daodan/actions/runs/52113079335). |
| .NET SDK, windows of real projects | 11.0.100 for ILSpy, as its `global.json` asks. The runs of the others did not record the SDK that Daodan chose. Avalonia; Kiri 0.3.2 on `windows-2025` | **Real container · supported** (27 December 2026, on `4dd0959a`): ShareX's image editor, with 39 controls ([run 52113121842](https://github.com/acaprino/daodan/actions/runs/52113121842)), and YoutubeDownloader ([run 52113135206](https://github.com/acaprino/daodan/actions/runs/52113135206)). Subtitle Edit, with 53 controls (on `2585b279`: [run 52118648996](https://github.com/acaprino/daodan/actions/runs/52118648996)), after two corrections. Its compilation alone passed the 90 seconds of the wait ([run 52113126117](https://github.com/acaprino/daodan/actions/runs/52113126117)), and a start is now [built first](../tests/test_codebase_map_premap_dotnet.py). It leaves out Avalonia's software renderer, and Avalonia refuses `llvmpipe` through GLX, so it ended without a window ([run 52116543025](https://github.com/acaprino/daodan/actions/runs/52116543025)) until the container had [`libegl1`](../tests/test_preparation_libraries.py). **Real container · failed:** ILSpy, whose build runs PowerShell, which the container does not have ([run 52113099109](https://github.com/acaprino/daodan/actions/runs/52113099109)): a limit. |
| .NET SDK, a window opened | SDK 11.0.1, chosen by Daodan; `net10.0`; Avalonia 11.2.3 | **Real container · failed** (27 December 2026, on `fcd1248d`, Kiri 0.3.2 on `windows-2025`: [run 52081712394](https://github.com/acaprino/daodan/actions/runs/52081712394)): the program ended with code 150, because the SDK has no runtime 10. Every run now has `DOTNET_ROLL_FORWARD=Major` ([decision](adr/2026-12-27-meet-a-projects-minimum-with-the-latest-release-and-the-tools-own-switch.md)). **Real container · supported** (27 December 2026, on `ec3a6521`, Kiri 0.3.2 on `windows-2025`: [run 52098371828](https://github.com/acaprino/daodan/actions/runs/52098371828)), after the change: the window opened in 17 seconds, with its title. **Real container · supported** with Uno.Sdk 7.0.22 on SDK 11.0.101 (27 December 2026, on `82a46845`, same machine: [run 52106647272](https://github.com/acaprino/daodan/actions/runs/52106647272)): the `desktop` head opened its window in 28 seconds, with its title. AT-SPI gives no control of it. |
| Go, programs with a window | Go 1.27.3; Fyne v2 and Gio by the import path of their application package | **Source + unit test** (27 December 2026, from Daodan `011d10b7`). [The surface from `go list`'s `Deps` and the compilation before the start](../tests/test_codebase_map_premap.py). `Deps` and `Target` were read from Go 1.27.5. **Real container · supported** with Fyne 2.7.1 and Gio 0.10.3 (27 December 2026, on `fcd1248d`, Kiri 0.3.2 on `windows-2025`: [run 52081712394](https://github.com/acaprino/daodan/actions/runs/52081712394)): both windows opened, each with its title. **Real container · supported** (27 December 2026, on `5b721ccd`: [run 52114083599](https://github.com/acaprino/daodan/actions/runs/52114083599)): the program `hello` of Fyne's own repository. **Benchmark · supported** (27 December 2026, from Daodan `3c164ba5` with this change): `go list` names the C libraries that [ten real programs](../benchmarks/window-starts/README.md#the-libraries-a-program-is-compiled-with) are compiled with, mpv for Supersonic, and the preparation installs their packages, but for chapar's own library. **Real container · supported** (27 December 2026, on `b4255c1f`: [run 52128863694](https://github.com/acaprino/daodan/actions/runs/52128863694)): Supersonic got `libmpv-dev`, was built and opened its window. |
| Gradle, programs with a window | Gradle 8.14.9 with `org.jetbrains.compose` and `org.openjfx.javafxplugin`, versions **unverified** | **Source + unit test** (27 December 2026, from Daodan `011d10b7`). [The plugins and Compose's `run` task in the model](../tests/test_codebase_map_premap.py). The packages come from the libraries of JavaFX 21.0.5 and Skiko 0.9.22. **Real container · partial** (27 December 2026, on `fcd1248d`, Kiri 0.3.2 on `windows-2025`: [run 52081712394](https://github.com/acaprino/daodan/actions/runs/52081712394)), on the latest JDK, 27: the window of JavaFX 21.0.5 (plugin 0.1.0) opened. Compose 1.9.0 with Kotlin 2.2.20 did not compile, because Java and Kotlin wrote for two versions of the JVM. The plugin now gives a warning ([decision](adr/2026-12-27-meet-a-projects-minimum-with-the-latest-release-and-the-tools-own-switch.md)). **Real container · supported** (27 December 2026, on `ec3a6521`, Kiri 0.3.2 on `windows-2025`: [run 52098371828](https://github.com/acaprino/daodan/actions/runs/52098371828)): the windows of JavaFX and of Compose opened, each with its title. **Real container · supported** (27 December 2026, on `4dd0959a`): Compose in two real projects, KotlinConf ([run 52113103809](https://github.com/acaprino/daodan/actions/runs/52113103809)) and PeopleInSpace ([run 52113117138](https://github.com/acaprino/daodan/actions/runs/52113117138)). |
| Gradle, dependencies written in scripts | `tree-sitter-groovy` and `tree-sitter-kotlin` of Daodan's requirements, no Gradle version involved | **Unit test** (2 January 2027, on Daodan `327edcd4`): [statements, loops, conditions, applied scripts and source sets](../tests/test_codebase_map_premap_packages.py). Read on 22 public projects: no package lost, 3 names and 14 gaps more, each one checked against its script. A script that Groovy's grammar does not read and that declares nothing has no gap, and a method in the block of a plugin names no package (Daodan `9a09af40`). Gradle did not run: whether a conditional dependency applies is **unverified**. |
| Maven, imported BOMs and build extensions | Model read in `maven-model`, `maven-model-builder` and `maven-core` 3.10.0, `maven-help-plugin` 3.5.1 | **Source + unit test** (2 January 2027, on Daodan `327edcd4`). [Site, role, expression and release of an import](../tests/test_codebase_map_premap_maven.py): an entry of type `pom` and scope `import`, interpolated before it is imported, the first BOM first. The effective POM shows none: the site comes from the POM, and Maven is a source of its release only where [its model proves it](reference/build-tools/maven.md#imported-boms). Where the marks show another release, a gap gives both: **executed** with Maven 3.10.0, outside a container (2 January 2027, Daodan `6bcdaf7b`), on Quarkus's BOM at 3.39.0 in the POM and a `-D` for 3.40.1, with 2,176 marks of 3.40.1. **Real container:** @@MAVEN_RUN@@. [The proof](../benchmarks/mercury-kiri/native/test_04_maven.py) wants Maven among the sources of the 13 imports of two projects, each at its line and release, and a mark of every one but `spring-cloud-dependencies`. |
| Maven, the marks of an imported BOM when the build loads an extension | `-Dmaven.defaultProjectBuilder.disableGlobalModelCache=true`, which step 4 always gives | **Executed** on an invented project with an extension (2 January 2027, official archives, OpenJDK 21.0.13, outside a container). Managed entries that keep their mark, without and with the option: 0 and 2,176 on 3.9.0, 3.9.11, 3.10.0 and 3.10.1. 2,176 and 2,176 on 3.6.3, 3.8.8, 3.10.2 and 3.10.3. 2,176 and 2,176 on 4.0.0-rc-7, which ignores it without a word. On 3.5.4 and 3.6.0 step 4 stops at `-ntp` with or without the option, and on 3.6.1 at the help plugin, which wants a newer Maven. Other releases **unverified**. |
| Maven, programs with a window | `javafx-maven-plugin` 0.0.8 | **Source + unit test** (27 December 2026, from Daodan `011d10b7`). [The goal `run` and its `mainClass`](../tests/test_codebase_map_premap_maven.py), read from the plugin's own descriptor. **Real container · supported** with JavaFX 21.0.5 (27 December 2026, on `fcd1248d`, Kiri 0.3.2 on `windows-2025`: [run 52081712394](https://github.com/acaprino/daodan/actions/runs/52081712394)): the window opened, with its title. |
| Rust and Cargo, programs with a window | Cargo 1.99.1 (Daodan's metadata reader); the toolkits of nine projects, each at the version of its lockfile | **Benchmark · partial** (27 December 2026, from Daodan `7131fb48`). [61 of 62 programs with a window recognized](../benchmarks/window-starts/README.md#result), none of the 15 others. **Real container · supported** with eframe 0.31.1 (27 December 2026, on `fcd1248d`, Kiri 0.3.2 on `windows-2025`: [run 52081712394](https://github.com/acaprino/daodan/actions/runs/52081712394)): the window opened, with its title. **Real container · supported** (27 December 2026, on `4dd0959a`, Kiri 0.3.2 on `windows-2025`): Alacritty ([run 52113068528](https://github.com/acaprino/daodan/actions/runs/52113068528)) and iced's `counter` ([run 52113094353](https://github.com/acaprino/daodan/actions/runs/52113094353)), each with its title. **Real container · partial:** Neovide opened a window that says Neovim is missing, a program the container does not have ([run 52113108306](https://github.com/acaprino/daodan/actions/runs/52113108306)). **Unit test** (27 December 2026, from Daodan `3c164ba5` with this change): [the build scripts name the system libraries before the build](../tests/test_preparation_native_libraries.py), with recorded answers of Cargo. **Real container** (27 December 2026, Kiri 0.3.2 on `windows-2025`): Alacritty opens as before on `b4255c1f` ([run 52128885515](https://github.com/acaprino/daodan/actions/runs/52128885515)); Lapce opened its window on `da6823fc` ([run 52133439144](https://github.com/acaprino/daodan/actions/runs/52133439144)). **Real container · partial:** Halloy got ALSA's development files, which no crate declares, and did not compile in the 15 minutes of a build ([run 52128852597](https://github.com/acaprino/daodan/actions/runs/52128852597)). With a Cargo older than 1.74, which has no `--keep-going`, the question names nothing. **Real container · partial** for Czkawka 12.0.2 (27 December 2026, on `4dd0959a`: [52113074148](https://github.com/acaprino/daodan/actions/runs/52113074148)). Its program in GTK 4 (gtk4-rs 0.11.5) opened its window: its libraries come from system-deps' tables in `cargo metadata` ([test](../tests/test_codebase_map_premap.py)), which name six Ubuntu packages, `libgtk-4-dev` among them. Its program in Slint did not compile in the 15 minutes of a build, on three CPUs. |
| CMake and Meson, programs with a window | CMake 4.4.5, Meson 1.12.1 | **Benchmark · partial** (27 December 2026, from Daodan `7131fb48`). [Seven programs with a window of seven, in six projects](../benchmarks/window-starts/README.md#result), none of the others, and [recorded answers](../tests/test_codebase_map_premap_linked_windows.py) with GTK 4.8.3. SDL 3 and GLFW by the name of their library. **Real container · failed** (27 December 2026, on `fcd1248d`, Kiri 0.3.2 on `windows-2025`: [run 52081712394](https://github.com/acaprino/daodan/actions/runs/52081712394)): Daodan installed CMake 3.10, the minimum of the project, which has no `cmake -S . -B`. It now takes the latest release ([decision](adr/2026-12-27-meet-a-projects-minimum-with-the-latest-release-and-the-tools-own-switch.md)). **Real container · supported** (27 December 2026, on `ec3a6521`, Kiri 0.3.2 on `windows-2025`: [run 52098371828](https://github.com/acaprino/daodan/actions/runs/52098371828)) for a C program of CMake with X11 and a desktop entry. **Real container · supported** (27 December 2026, on `5466ae46`, Kiri 0.3.2 on `windows-2025`: [run 52098754985](https://github.com/acaprino/daodan/actions/runs/52098754985)) for Qt 6 with CMake and GTK 4 with Meson: each window opened in a second, with its title. |
| Meson and CMake, programs installed before they start | Meson 1.13.1, Ninja 1.13.2, on Ubuntu 24.04 with GTK 4.14.5 and GJS 1.80 | **Reader test + Docker** (27 December 2026, from Daodan `a545bec8` with this change). [The installed programs that a desktop entry opens](../tests/test_codebase_map_premap_meson.py), on recorded answers. [A GTK 4 program in Python and one in JavaScript](../tests/test_desktop_languages.py) opened their window with Daodan's commands and image in Docker. **Real container · supported** (27 December 2026, on `82a46845`, Kiri 0.3.2 on `windows-2025`: [run 52106647272](https://github.com/acaprino/daodan/actions/runs/52106647272)): these two and a GTK and a Qt program, which read what only their installation puts in place, opened their window with its title within two seconds. |
| CMake and Meson, system packages of the configure | CMake 4.4.5, Meson 1.12.1, on Ubuntu 24.04 | **Benchmark · partial** (27 December 2026, on Daodan `fcd1248d` with this change). [Of 48 programs of Ubuntu with a window, 1 configures on Daodan's image and 36 with the packages the tool says it lacks](../benchmarks/configure-packages/README.md#result). CMake's log has the searches only from 4.1: under an older CMake only pkg-config's modules are found. Libraries of `find_library` are not installed. **Benchmark · partial** (27 December 2026, on Daodan `a6690150`). [Of 72 programs, 55 configure](../benchmarks/configure-packages/README.md#the-programs-of-the-menu), and one of them gets windows that its configure had left out. Transmission 4.2.0 gets both of its own, and both windows opened in Kiri (27 December 2026, on `3c164ba5`: [run 52127103252](https://github.com/acaprino/daodan/actions/runs/52127103252)). Qt 6.4.2's private headers and its `qmake` are there for a project that asks for them: NotepadNext configures, and its window opened in Kiri (27 December 2026, on `2585b279`: [run 52118650934](https://github.com/acaprino/daodan/actions/runs/52118650934)). **Real container · supported** (27 December 2026, on `5466ae46`, Kiri 0.3.2 on `windows-2025`: [run 52098754985](https://github.com/acaprino/daodan/actions/runs/52098754985)): Daodan installed Qt 6 and GTK 4, and both programs opened their window. |
| Desktop Entry | [Specification 1.5](https://specifications.freedesktop.org/desktop-entry-spec/1.5/) | **Source + unit test** (27 December 2026, from Daodan `011d10b7`). [`Type`, `Exec`, `Terminal`, `Hidden`, `NoDisplay`](../tests/test_codebase_map_premap_desktop_entries.py) of entries and templates give a start its window. |
| APT and dpkg | dpkg and dpkg-dev 1.22.6 on Ubuntu 24.04 | **Reader test.** [Check that a requested package is installed](../tests/test_ci_prerequisites.py), a renamed one through its provider, with the real programs on a database of three packages (26 December 2026, on `ec64a5723`). An installation in Kiri after this change is **unverified**. |
| CMake, Meson | CMake 4.4.5, Meson 1.13.1 | **Reader test.** Separate [CMake File API](../tests/test_codebase_map_premap_cmake.py) and [Meson introspection](../tests/test_codebase_map_premap_meson.py) results. |
| Bazel, GNU Make | Bazel 9.3.1, Make 4.3 | **Reader test.** [Bazel targets and modules](../tests/test_codebase_map_premap_bazel.py) and [Make goals](../tests/test_codebase_map_premap_make.py) on separate fixtures. |
| Zig | 0.16.0 | **Benchmark.** [Build step discovery](../benchmarks/tool-coverage/zig-build-steps.md#result) passed on both projects. One full test suite had permission failures. |
| Just, Task | Just 1.59.0, Task 3.55.0 | **Benchmark.** [Start a server with each runner](../benchmarks/tool-coverage/task-runners-and-containers.md#result). |
| Poe the Poet (`poethepoet`) | `[tool.poe.tasks]` and `poe_tasks.{toml,yaml,json}` config schema; project CLI release **unverified** | **Source + unit test** (26 December 2026, on Daodan `3efdb69c5`). [Static task reading and CI task-chain unwrapping](../tests/test_poe_and_sourcehut.py) (`cmd`, `shell`, `ref`, `sequence`, `deps`, `cwd`, `env`, `include`) bind APT packages and variables to underlying suites (`premap/poe.py`, `premap/mercury_ci.py`). Live execution in Kiri remains **unverified** until a pilot run logs the project's resolved `poethepoet` version. |
| Hatch (`hatch`) | `[tool.hatch.envs.*.scripts]` (`pyproject.toml`) and `[envs.*.scripts]` (`hatch.toml`) schema; project CLI release **unverified** | **Source + unit test** (26 December 2026, from Daodan `9ed046893`). [Static script nodes, environment inheritance (`template`, `default`, `detached`), `env-vars`, `matrix`, `{args}`/`{env:...}` formatting, `hatch.toml` dependency declarations and CI expansion](../tests/test_python_script_runners.py) (`hatch run`, `hatch env run`, `hatch test` in `premap/python_scripts.py`, `premap/mercury_ci.py`), keeping unresolved CI matrix expressions (`${{ matrix.env }}`) conditional (`examples/locust`). Live execution and native Hatch environment creation in Kiri remain **unverified**. |
| PDM (`pdm`) | `[tool.pdm.scripts]` (`pyproject.toml`) and `pdm.lock` detection; project CLI release **unverified** | **Source + unit test** (26 December 2026, from Daodan `9ed046893`). [Static script nodes and CI `pdm run` unwrapping](../tests/test_python_script_runners.py) (`cmd`, `shell`, `composite`, `pre_*`/`post_*`, `--skip`, shared `_`, `env`, `working_dir`, static `env_file` gap, and non-shell `{call}` guard on `examples/pdm` shapes; `premap/python_scripts.py`, `premap/mercury_ci.py`). The [lockfile readers](#lockfile-readers) take the releases of `pdm.lock`. Native resolution and live `pdm` execution in Kiri remain **unverified**. |
| Taskipy (`taskipy`) | `[tool.taskipy.tasks]`, `variables` and `settings` (`pyproject.toml`); project CLI release **unverified** | **Source + unit test** (26 December 2026, from Daodan `9ed046893`). [Static task nodes, cycle-guarded variable substitution, `runner`/`cwd` settings, `pre_*`/`post_*` hooks, CI `task` / `python -m taskipy.cli` unwrapping and Go Task (`Taskfile.*`) isolation](../tests/test_python_script_runners.py) (`premap/python_scripts.py`, `preparation/python.py`, `preparation/task.py`). Live execution in Kiri remains **unverified**. |
| Pipenv (`pipenv`) | `Pipfile` `[scripts]` and `[packages]`/`[dev-packages]` schema (`Pipfile.lock` inventoried); project CLI release **unverified** | **Source + unit test** (26 December 2026, from Daodan `9ed046893`). [Static `Pipfile` script nodes and build-unit dependencies, literal `unittest` discovery and CI `pipenv run` unwrapping (including `coverage run manage.py test`)](../tests/test_python_script_runners.py) (`premap/python_scripts.py`, `premap/python_tests.py`, `premap/mercury_ci.py`, `build_units.py`). The [lockfile readers](#lockfile-readers) take the releases of `Pipfile.lock`. Native resolution and live `pipenv` execution in Kiri remain **unverified**. |
| SourceHut Builds | `.build.yml` and `.builds/*.{yml,yaml}` manifest schema (`man.sr.ht/builds.sr.ht`) | **Source + unit test** (26 December 2026, on Daodan `3efdb69c5`). [`/home/build/<clone>` folder mapping, Ubuntu `packages:` APT binding, *BSD exclusion and Linux suite/env extraction](../tests/test_poe_and_sourcehut.py) (`premap/mercury_ci.py`). Non-Ubuntu distro `packages:` (`archlinux`, `alpine/*`) emit an explicit gap; live Kiri execution remains **unverified**. |
| Forgejo Actions, Gitea Actions | `.forgejo/workflows/*.{yml,yaml}` and `.gitea/workflows/*.{yml,yaml}`; semantics read in the sources of Forgejo 17.0.5, Forgejo Runner 13.3.0, Gitea 28.5.0 and Gitea Runner 6.2.1. Daodan's own tools: `yaml` 2.9.1 and `@actions/expressions` 0.3.62, both in Mercury's archive | **Source + unit test** (27 December 2026, from Daodan `fcd1248d`). [Services, suites, matrix, APT packages, runner labels, links and unread folders](../tests/test_forgejo_gitea_actions.py), through the shell command the container runs, with those two libraries on a GitHub Actions runner. **Unverified:** the same reading in Kiri, and any workflow run by a Forgejo or Gitea runner. **Limits:** an administrator can map `ubuntu-latest` to an image that is not Ubuntu; workflows in subfolders are not read; Forgejo makes an `include` entry without a key of the matrix a separate job. |
| Wireit, `npm-run-all` / `npm-run-all2`, Concurrently | `package.json#wireit` schema, `run-s`/`run-p`/`npm-run-all` `:`-segment globbing, `concurrently` `<pm>:<script>` shorthands and `(!...)` exclusions; project CLI releases **unverified** | **Source + unit test** (27 December 2026, from Daodan `3fb8c4abe`). [Static script wrapper expansion across `command_nodes`, `npm-tests@daodan/premap/v10`, `npm-start@daodan/premap/v9` and CI matching](../tests/test_npm_script_wrappers.py) (`premap/npm_wrappers.py`), verified on Blueprint and Bootzooka reference patterns. Live execution in Kiri remains **unverified**. |
| Composer Scripts (`composer.json#scripts`) | Composer schema v2 `scripts`; project Composer and PHP releases **unverified** in Kiri | **Source + unit test** (27 December 2026, from Daodan `3fb8c4abe`). [`composer-scripts@daodan/premap/v1`](../daodan/core/premap/composer_scripts.py) reads user-callable scripts (`@php`, `@composer`, `@putenv`, `@<script>` chains), binds PHPUnit/Pest suites (`@php artisan test` and direct CI `vendor/bin/phpunit` included) to CI steps and services, extracts `dev`/`serve`/`start` servers while excluding all 26 Composer installer/lifecycle hooks and static PHP callbacks (`Vendor\Class::method`, `Composer\Config::disableProcessTimeout`), and keeps `phpunit`/`pest` in `UNOBSERVED_RUNNERS` so step 7 reports `runner_not_observed` without polyglot hijacking ([`tests/test_composer_scripts.py`](../tests/test_composer_scripts.py)). Live PHP restore and observation in Kiri remain **unverified**. |
| Procfile (`Foreman`, `Honcho`, `Overmind`) | `Procfile` and `Procfile.dev` process declaration format; runner releases **unverified** in Kiri | **Source + unit test** (27 December 2026, from Daodan `3fb8c4abe`). [`procfile@daodan/premap/v4`](../daodan/core/premap/procfile.py) inventories `Procfile` and `Procfile.dev` without false `no_analyzer` gaps, promotes `web:` to `starts` (literal port from Bash AST, `None` on `$PORT`), and keeps `release:` and auxiliary/asset watcher processes (`worker:`, `webpack:`, `js:`, `css:`) as distinct `command_nodes`, and leaves a credential that a command sets to the person ([`tests/test_procfile.py`](../tests/test_procfile.py), Bakerydemo and DocuSeal patterns). Live Kiri execution remains **unverified**. |
| Dev Containers (`devcontainer.json`) | [JSON reference](https://containers.dev/implementors/json_reference/) of the specification as read on 27 December 2026. On 2 January 2027, the `version` option of the [official Features](https://github.com/devcontainers/features/tree/0eba3ba986dfe43c13cf9adb780f8c9d74055bae/src) of 15 December 2026 and [its short form](https://github.com/devcontainers/spec/blob/c95ffeed1d059abfe9ffbe79762dc2fa4e7c2421/docs/specs/devcontainer-features.md). `@devcontainers/cli` and the Features themselves **unverified**, never run | **Source + unit test** (27 December 2026, from Daodan `fcd1248d`; the language release that a Feature installs on 2 January 2027, from `53b6792e`). [`devcontainer@daodan/premap/v5`](../daodan/core/premap/devcontainer.py) reads JSONC at the three places of the specification, keeps each lifecycle command as a `command_node` with its line, and gives a `starts` entry only to a `postStartCommand` or `postAttachCommand` that serves ([`tests/test_devcontainers.py`](../tests/test_devcontainers.py), with Symfony Demo's file). The value of a credential that a command sets is left to the person, and one taken from `${localEnv:…}` stays as written (`-k credential`, 2 January 2027, from `7d91d25b6`). The `version` of an official Feature for .NET, Go, Java, Node, PHP, Python, Ruby or Rust is a toolchain (`-k test_an_official_feature`), also under the [names the CLI still takes](https://github.com/devcontainers/cli/blob/2e62051db877ec9fb151f836e25fa685c0283c29/src/spec-configuration/containerFeaturesConfiguration.ts) (`golang`, `node`). It is chosen for a folder only where no other file of that folder, or of one that holds it, names a release of the tool (`-k test_what_the_project_states`, and from `4da4ff5c9` `-k test_a_version_of_another_folder`). Limits: the version in `.devcontainer/devcontainer.json` reaches the module but [not most installations](reference/tool-playbook.md#ci-evaluation--apt-prerequisites), a word (`lts`, `latest`, `none`, `os-provided`) gives no release, a credential given as an option (`mysql -p…`) stays in the command, a Feature of another author stays a package without a toolchain, servers behind shell scripts, `make` and `node <file>` stay nodes, Compose files under `.devcontainer/` are read as text only, open `${localEnv:…}` values are gaps, `extends` and the metadata of images and Features are not merged. Live Kiri execution remains **unverified**. |
| Docker Compose, what a service runs | 5.6.1 | **Source + unit test** (28 December 2026, from Daodan `3a1f768f`). [The image, build, entrypoint and command of each service](../tests/test_box_compose_services.py), from an answer written in the form of `config --format json`. The same reading in Kiri is **unverified**. |
| Images of a Dockerfile, and the runtimes their tags name | `dockerfile-ast` 0.7.1 on the host; BuildKit v0.35.1 in the container, its rules read in `instructions`, `shell`, `parser` and `dockerfile2llb` | **Source + unit test** (2 January 2027, Mercury `1.27.6-daodan.45`, Daodan `327edcd4`). [What is a Dockerfile, its bases, copies, mounts, arguments and quotes](../mercury/src/rules/spec/docker/dockerfile.test.ts), [one row for an image and its digest](../tests/test_mercury_manifests.py) and [what BuildKit expands](../tests/test_codebase_map_premap_dockerfile.py). The expected values are the answers of BuildKit's frontend, and for an argument inside the default of another its own cases (`shell/envVarTest`, Daodan `414cfae1`). The proof in the container has that form since the same commit, so the run below does not cover it. [Runtimes of the corpus](#mercury). **Limits** of the fast scan: a tag that takes a shell to read (`${GO%.*}`), a form without the colon (`${NAME-word}`), an argument without a value, a platform argument. The image stays, without its version. An instruction that BuildKit does not know leaves the file accepted. **Real container · supported** (2 January 2027, on the trial build `757f4d6e`: [run 53309781475](https://github.com/acaprino/daodan/actions/runs/53309781475)) for the images of `beszel`, `full-stack-fastapi`, `litestar-fullstack` and `opengist` and the Python 3.14 that a tag names. BuildKit gives the same images in `full-stack-fastapi` and `opengist`, and [stops on a flagged `.env`](reference/build-tools/buildkit.md#limits-and-known-gaps) in `litestar-fullstack`. |
| Tell an image from a registry with its user and its password | `digestPat` of distribution/reference v0.6.0, which BuildKit v0.35.1 links | **Source + unit test** (2 January 2027, Mercury `1.27.6-daodan.45`, Daodan `327edcd4`). [Valid and refused references](../tests/test_image_registries.py), in Compose, Kubernetes, Skaffold, GitHub and GitLab, and [in Mercury](../mercury/src/common/packageIdentity.test.ts). **Limits:** the base of a stage and the text of a `RUN` in `docker_builds` are as BuildKit gives them, and `user:password@${REGISTRY}` with no path can still be a tag and a digest. The answers of Compose and Skaffold are recorded, not from a container |
| The tags of Compose's merge, `!reset` and `!override` | YAML 2.9.1 (`customTags` for `!reset`), the [Compose specification](https://github.com/compose-spec/compose-spec/blob/main/13-merge.md) | **Source + unit test** (2 January 2027, Mercury `1.27.6-daodan.45`, Daodan `327edcd4`). [An image that an override file takes away or puts in place](../mercury/src/rules/spec/docker/component.test.ts). Real case: `openfga/docker-compose.override.yaml` |
| Helm, Kustomize, Skaffold | Helm 4.3.2, Kustomize 5.8.3, Skaffold 2.25.0 | **Benchmark.** [Render offline profiles and link workloads to modules](../benchmarks/project-model/kubernetes-profiles.md#result). |

The remaining [build tool cards](reference/build-tools/README.md#capability-matrix) describe capabilities with
**unverified project versions** in this register. This includes [Angular CLI, Nx, Lerna, Turborepo and tox](../benchmarks/tool-coverage/javascript-and-python.md#result),
[Autotools, Conan and vcpkg](../benchmarks/tool-coverage/compiled-languages.md#result),
[Clojure CLI](../benchmarks/tool-coverage/jvm-and-dotnet.md#result) and
[mise, Compose and BuildKit](../benchmarks/tool-coverage/task-runners-and-containers.md#result).
The [selection tests](../tests/test_toolchain_defaults.py) exercise version requests independently of installation.
For these gaps, capture the tool's version in the same folder and run as the measured operation, then link the result.

### Google Antigravity catalog subagents

**1 January 2027 · Daodan base `501d4885c` · source evidence.** The four [maintenance profiles](development.md#local-agents)
target the [workspace subagent format](https://antigravity.google/docs/subagents/) documented for
[Antigravity CLI 1.6.7 and App 2.43.1](https://antigravity.google/docs/changelog/) in a trusted checkout.
Run `pytest tests/test_secrets_agents.py -k antigravity` on Linux to check the declared tool limits and sandbox
policy. Discovery, delegation and permission enforcement in the actual clients remain **unverified**.
Repeat the [delegation example](development.md#local-agents) in each client and record its version,
the selected agent and the returned report.

### Maintaining version support

**Example.** A new Next.js release changes how build workers are counted. Review the build rule
and its measurements. Keep the route evidence tied to the releases and routers it covers.

Review is manual today. The [proposal](specs/proposed/compatibilita-versioni.md) and
[implementation plan](plans/compatibilita-versioni.md) cover per-module results and automatic
detection of releases to review. The [catalog census](../benchmarks/tool-coverage/version-support.md)
gives the starting scope for that work.

The person changing a tool, framework, library, runtime, toolchain, build tool, reader or launcher updates the
affected rows **in the same change**, including successful cases. Also review at each upstream release, at least
monthly and before a Daodan release. Include changes to defaults, dependencies, flags, output formats and regressions.

1. Identify the operation, project version or bounded range, relevant companion versions and platform. Keep
   declarations, locks, actual versions and Daodan's own pins separate. Use the official resolver or the tool's
   version output. Record an unknown explicitly when the run lacks it.
2. Read the upstream interface and compare releases on both sides of a change, including patch changes. Split
   rows where behavior differs. A range needs documented boundaries and evidence at the edges. A list of
   passing versions establishes only those cases. Keep supported older cases when a new release appears.
3. Link the retained positive and negative tests or benchmark, the Daodan revision, the result, limitations
   and review date. Follow the [tool playbook](reference/tool-playbook.md#when-a-tool-releases-a-new-version).
   Date an individual row when it changes. Preserve the last run date separately. Where evidence is missing
   or stale, mark the affected operation **unverified** and state what a new run must establish.
4. Update the [support guide](technology-support.md), affected cards and the [gap or workaround](#register-of-forks-and-gaps)
   where applicable. Review the [catalog](reference/stack-catalog.md), [tools](reference/languages.md#tools) and
   [build matrix](reference/build-tools/README.md#capability-matrix) for newly covered operations. A check of the
   source alone cannot renew a run. [Specialist version rules](#version-rules-how-they-are-maintained) also
   require their own measurement.

For each review, record the date, Daodan revision, scope and outstanding checks next to the rows reviewed.
Keep earlier results tied to their original versions. For example, the Next.js 14 gap was closed by
recovering the three known pages in the [benchmark](../benchmarks/minimum-product/w2.md), retaining the
installed version and testing the failure case when the expected output is missing.

For a new entry, include these details in the relevant table. Give each operation its own outcome.

| Detail | What to record |
| --- | --- |
| Technology and operation | ID or package, role, task and expected output |
| Version evidence | Declared, locked, installed and executed versions, relevant companion versions and platform |
| Result and limits | Evidence kind, observed result, missing result and known cause |
| Reproduction and review | Daodan revision, case and revision, retained test or benchmark, run date, review date and next check |

If a review finds no change in behavior, record its scope and date once for the group of rows.
Keep the original run dates. If a reader changes, identify the affected cases and the evidence
needed to confirm them on the new revision.

### Mercury

**Example.** A workspace links a sibling and requests a package through a pnpm catalog. The link stays
local. The resolved package can be checked against the configured catalog before any installation.

31 December 2026 · Daodan based on `f68e24fc4` · Mercury `1.27.6-daodan.36` · internal Node `22.23.4`, Linux x64.
The following results cover static files and synthetic examples. Builds, real installations and Kiri remain unverified.
The independent CI and Yarn readers were tested on changes based on `8be975ba0` on 31 December 2026.
The Kiri setup specifies Node `24.22.3`. The offline checks used Node `22.23.4`.

**31 December 2026 · Daodan based on `4ce3d4c8b` · Mercury `1.27.6-daodan.37`.**
Daodan no longer installs or launches Renovate. The manager catalog remains an upstream reference.
The following reader tests cover static inputs and recorded model responses. A new Kiri run, full
corpus equivalence and end-to-end speedup remain unverified.

| Operation and upstream input | Result and boundary | Repeat |
| --- | --- | --- |
| Read npm package-lock and shrinkwrap formats 2, 3 and 4 | Mercury exports physical slots. The nearest effective lock wins, shrinkwrap first [until npm 12](#node-override-selectors). Links do not establish registry selections. A v1 lock cannot supply this table. npm 12 writes format 4 for a patched package or for `packageExtensions`. It was read from one synthetic project. The separate preflight still checks the restored bytes. | [Selections](../tests/test_mercury.py), [preflight](../tests/test_security.py) |
| Bind pnpm, Yarn and Bun catalogs, optional requests and npm aliases | Keep consumer groups, registry origin and literal target. A Git URL alone gives no selected release. | [Catalog and origin cases](../tests/test_security_sources.py) |
| Read declared toolchains and image references with Python 3.12.14 and the pinned grammar pack 1.13.5 | Literal Go, Scala, Terraform, Dockerfile and Earthfile syntax, asdf, mise, proto, PEP 621, Poetry, Pipfile and SDK fields. A tag may supply a runtime. Dynamic expressions and actual installed versions remain unverified. Dockerfile images come from Mercury's `dockerfile-ast` reader: the grammar reads them only without a scan, or in a file that the scan leaves out, such as `docs/Dockerfile`, and it rejects some instructions that BuildKit accepts, such as `ARG A B` on one line and `COPY --link`. | [Manifest cases](../tests/test_mercury_manifests.py) and [version cases](../tests/test_codebase_map_premap_versions.py) |
| Preserve roles and sites in Cargo, Maven, Gradle and .NET, distinguish Deno npm and JSR, read Conan references | Manifest formats in the examples only. Parent and imported BOM keep their roles, and a BOM whose group, artifact or version is a property keeps the text of the POM in `expression`. What a BOM manages is no package. A computed recipe requires a model. No additional vulnerability feed. | [Package cases](../tests/test_codebase_map_premap_packages.py), [Maven cases](../tests/test_codebase_map_premap_maven.py), [manifest cases](../tests/test_mercury_manifests.py) |
| Index Renovate 44.239.1 (AGPL-3.0-only) and compare OSV-Scalibr `51620443f66a` (Apache-2.0), the revision that Mercury compiles | 122 manager IDs, 109 automatic candidates, 13 inactive. One digest for the sources of each manager, and one for each of 216 OSV-Scalibr folders: the 194 of `extractor/filesystem` and 22 more that the WebAssembly links. A pin that is not the compiled revision is refused. Recognition does not imply package extraction | [Pinned sources and offline review](../mercury/upstream/README.md), [cases](../tests/test_mercury_upstream.py) |
| Recognize Renovate by its configuration file, with the names of its own list (`configFileNames`, the same in 44.239.1 and 45.61.2) | `renovate` and `.renovaterc` followed by `.json`, `.jsonc` or `.json5`, and `.renovaterc` alone, in any folder that Daodan reads, `.github/` and `.gitlab/` included. `package.json` can hold the configuration too, and its name says nothing. No project of the corpus has one of the three names added on 2 January 2027 | [File cases](../mercury/src/rules/files.test.ts) |
| Select packages using pnpm v9 with `@pnpm/dependency-path` 1001.1.10 and YAML 2.9.1, Yarn Classic and Berry with `@yarnpkg/parsers` 3.1.0, text Bun 0 to 3 with `jsonc-parser` 3.3.1 | Seven additional external name/version pairs in the five examples. Yarn and Bun now share pnpm’s reachability algorithm. A peer of a production package counts as production in Bun, because `bun install --production` of 1.4.5 and 1.5.0 installs it. Binary Bun locks are unsupported, and the lockfile of pnpm in format 13.0 has its releases without what asks for them (`lock_format_unsupported`). pnpm before v9 has [SCALIBR's reader](#lockfile-readers) | [Fixture tests](../tests/test_mercury.py) and [OSV-Scanner 2.8.1 comparison](../benchmarks/dependency-check/lockfiles/README.md) |
| Read CI with YAML 2.9.1 and `@actions/expressions` 0.3.62 | Mercury reads workflows, refs and setup versions independently of Renovate 44.239.1. Mercury reads literal composite references separately from workflow commands. A tool version that only Windows or macOS jobs set up counts where nothing else gives one. A job that GitHub never runs states none. Of the tools of a `with` input, only [the runtime setup actions](reference/tool-playbook.md#ci-evaluation--apt-prerequisites) give a version. The steps of a [composite action of the project](reference/tool-playbook.md#ci-evaluation--apt-prerequisites) are read as steps of the job that calls it, up to ten actions one inside the other, GitHub's own limit. Actions of other repositories are not opened | [Expression cases](../tests/test_findings_ci_conditions.py) and [workflow cases](../tests/test_forgejo_gitea_actions.py), [its rank among the sources](../tests/test_codebase_map_premap.py) |
| Check Yarn Classic and Berry origins and local paths with `@yarnpkg/parsers` 3.1.0 | Compare both lock formats with the stored synthetic replies. An out-of-tree dependency blocks that restore even when the external report fails. A selected version provides no installation evidence | [Offline parser and isolation tests](../tests/test_mercury_readers.py) |
| Preserve the technology IDs that drive secret review | 1,388 rules for both `.35` and `.36`. The 543 synthetic probes give identical results in both versions, including 127 existing misses. Technology recognition alone cannot establish masking coverage | Run [stack_coverage.py](../benchmarks/secret-detection/stack_coverage.py) against both bundled archives with the same mask and review data |
| Match locked npm coordinates at the security step | Existing npm ecosystem, PURL and version engine, existing local OSV npm feed and its terms. No new advisory source or adapter. Evidence includes the lock path, native key and available direct site, group, alias, origin and development scope. Private sources and patches stay outside public matching. No inferred install | [Source and graph tests](../tests/test_mercury.py) and [migration gates](plans/unificazione-stack-analyzer.md) |
| Read the affected ranges of an OSV advisory at the security step, by [the evaluation of its schema](https://ossf.github.io/osv-schema/#evaluation) | From Daodan `327edcd4` (2 January 2027) an empty range and an event said twice are read, and adjacent ranges stay joined in any order: `rustls` 0.23.14 shows RUSTSEC-2024-0399 ([example](architecture/services/security.md#how-to-read-an-alert)). Contradictory events stay uncomparable, also where the schema answers, and so does a bound that is no version | [Range tests](../tests/test_security.py), `-k test_osv` |
| Say whether a Spring Boot test starter brings JUnit Jupiter (Daodan `21ff2364`, 2 January 2027) | `spring-boot-starter-test` brings it from Spring Boot 2.2. Checked on invented projects: 1.5.22 and 2.1.18 without it, 2.2.0 and 3.5.9 with it. In Maven the release is the one that the module states, else the one that the module or its nearest parent in the repository manages, else the one of `spring-boot-starter-parent`, else the one of the imported `spring-boot-dependencies`. In Gradle it is the one of the Spring Boot plugin, also in the root build with `apply false`. The test starters of single modules, such as `spring-boot-starter-webmvc-test`, always bring it: Spring Boot 4.0.0 is the first release to have them. No claim when the release stays unknown, and no gap says it. In Gradle that is `buildscript`, `pluginManagement`, `platform(...)` and `mavenBom`. In Maven it is a parent outside the repository or in a file with another name, a version range for the parent, and a BOM that the same repository builds. No build was run | [Reader cases](../mercury/src/rules/spec/jvm/component.test.ts) and [cases through Daodan](../tests/test_corpus_backend_rules.py) |

**Example.** The shop's module `orders` asks for `spring-boot-starter-test` without a version, and the root `pom.xml`
is on Spring Boot 2.1.18, whose starter brings JUnit 4. The map does not show JUnit Jupiter for `orders`. With Spring
Boot 2.2.0 it does. If `orders` were a Gradle module that takes 2.2.0 from `platform(...)`, the map would not show it
and would not say why.

**Example.** The shop's Dockerfile says `FROM node:22.1.0`, then `ARG TARGETOS TARGETARCH`. Docker builds it, and Daodan
shows the image and Node 22.1.0. On 2 January 2027 the previous reader refused 31 of the 316 Dockerfiles of the corpus and
lost 18 runtime versions. BuildKit's own parser finds 204 runtimes in these files, and the map now has 197. A
version is missing where the scan leaves the folder out, the tag is `latest` or whoever builds the image chooses it.

**Renovate 45.61.2, read on 2 January 2027 and not taken.** `elm` and `rebar` are new managers, `puppet` also takes
`metadata.json`, and the sources of 42 of the 122 managers changed.

**Requirements files · 2 January 2027 · Daodan `1b4cda5f` · Mercury `1.27.6-daodan.45`.** The Python reader opens every
name of the `pip_requirements` manager, those with `_` included (`requirements_testing.txt`, in `netbox` and `pdm`), and
names a URL by its `egg` fragment ([examples](reference/build-tools/pip.md#in-the-pipeline)). Mercury lists the packages of
a constraints file as declarations. The map marks them as limits where the commands of the project show that nothing
installs the file, and no module has them as its libraries. Mercury does not read `.in` files, which the `requirements`
source reads.

## Daodan's stack recognizer

Checked in this repository on **2 January 2027**. Daodan maintains
[`daodan-mercury` version `1.27.6-daodan.45`](../mercury/package.json)
as an internal package under the [14 December decision](adr/2026-12-14-recognize-the-stack-from-the-inventory-with-daodans-internal-package.md).
The Specfy rows below record differences measured against the original 1.27.6 release.
They do not enumerate the internal package's changes or promise convergence with
upstream. Each upstream comparison retains its actual check date.

**File-name rules through the inventory · 30 December 2026 · release `1.27.6-daodan.32`.** A rule that names a file
fires only on a file the inventory records.

| Operation | Result | Evidence |
| --- | --- | --- |
| Recognize a technology from a file name or an extension its rule gives (221 names, 99 extensions) | Every one gives a declared sign on that file | **Test with the release**: `test_the_real_tool_finds_the_technology_of_every_file_its_rules_name` in [`tests/test_codebase_map_stack_recognition.py`](../tests/test_codebase_map_stack_recognition.py), run with `DAODAN_STACK_ANALYSER`. Before the [change](adr/2026-12-30-collect-files-from-one-register-its-consumers-declare.md) 99 of the 321 gave none |
| Recognize a technology from one of the 11 file-name expressions | One sample per expression gives a declared sign on that file. `.codesandbox/ci.json` needed the walk to enter `.codesandbox` | **Test with the release**: `test_the_real_tool_finds_the_technology_of_every_file_name_expression`. Other names an expression matches are unverified |

**Inventory handoff · 30 December 2026 · Daodan `71e1acffe`.** The internal scanner is pinned to and runs
`1.27.6-daodan.33` with Node `22.23.4`. Project package versions in the fixtures are test data. No installation,
resolution or execution of the project is verified.

| Operation | Result | Evidence |
| --- | --- | --- |
| Stage inputs selected by readers and files in folders named by rules | 33 expected files, including 16 folders with one eligible file each. The prior version omitted 26. The direct and staged scanners report the same signs and declarations on the comparison fixture. | [Before](https://github.com/acaprino/daodan/actions/runs/52845364775) and [after with pinned Node](https://github.com/acaprino/daodan/actions/runs/52847228920). Repeat with `gh workflow run mercury.yml --ref develop -f inventory=true`. |
| Place folder signs at step 3, Daodan `b5eb114ea`, 30 December 2026, same scanner and Node | All 16 have a verified site. A name alone is a mention. Tool versions, service calls and CI execution remain unverified. | [0/16](https://github.com/acaprino/daodan/actions/runs/52849180932) to [16/16 including the nested path controls](https://github.com/acaprino/daodan/actions/runs/52850110955). Same inventory command as above. [Corpus comparison](../benchmarks/stack-coverage/README.md#directory-evidence). |

**One register of the collected files · 30 December 2026 · Daodan `5413cb3d` · release `1.27.6-daodan.34`, Node
`22.23.4`.** Each reader of the release says which files it opens, and Daodan's register is written from that answer.
Recognition and output are those of `.33`.

| Operation | Result | Evidence |
| --- | --- | --- |
| Every file a rule names or a reader opens is in the register | Holds, compared with the built CLI and with the shipped one | [Package run](https://github.com/acaprino/daodan/actions/runs/52861575201). Repeat with `gh workflow run mercury.yml --ref develop` |
| The release alone and the release on Daodan's copy, on the controlled fixture | The copy loses two of the signs' files, both left out on purpose: `docs/Dockerfile.dev` and `.other/Dockerfile.dev` | [Inventory run](https://github.com/acaprino/daodan/actions/runs/52862350701). Repeat with `-f inventory=true` |
| The same comparison on the 254 pinned projects | Of 85,693 signs and declarations, none is lost because the register lacks the kind of file. 2,984 are left out on purpose, 314 lie in folders the walk does not enter or without a collected file | [Corpus run](https://github.com/acaprino/daodan/actions/runs/52863539251), [`flame` again](https://github.com/acaprino/daodan/actions/runs/52866272209) and [its reading](../benchmarks/stack-coverage/README.md#what-daodans-copy-loses). Repeat with `-f folders=all` |

**A rule's file before its folder · 31 December 2026 · Daodan `da511f95` · release `1.27.6-daodan.35`, Node
`22.23.4`.** A rule can name a folder and a file, as Terraform's does with `.terraform/` and `main.tf`. For each
directory it lists, the release gives one of the two. When both are there, it is now the file.

| Operation | Result | Evidence |
| --- | --- | --- |
| Declare a technology on a file that stands beside a folder of the same rule | All 10 pairs of the six rules whose file and folder can stand side by side (CircleCI, Jenkins, Nango, SourceHut, Terraform, Vercel) give a declared sign on the file. With `.34` nine gave only the folder, which is a mention | **Test with the release**: `test_the_real_tool_declares_a_file_beside_a_folder_of_the_same_rule` in [`tests/test_codebase_map_stack_recognition.py`](../tests/test_codebase_map_stack_recognition.py), in the [inventory run](https://github.com/acaprino/daodan/actions/runs/52921745609). Repeat with `gh workflow run mercury.yml --ref develop -f inventory=true` |
| Report a folder without such a file beside it | Unchanged: one sign on the folder | **Package test**: `matchAllFiles.test.ts`, in the [package run](https://github.com/acaprino/daodan/actions/runs/52921277884) with Node `22.22.0` |

The scanner still emits the existing ecosystems, names, versions and declaration paths. Step 9 consumes
the same inventory and version engine. A lockfile alone supplies no new installation proof. No technology
IDs, credential types, advisory sources, licences or coverage mappings changed.

### Go module requirements

**Example.** The shop lists `example.org/tool v1.0.0 // indirect` in `go.mod`. The inventory shows
the request, its file and the indirect role. This entry alone identifies neither a technology used
directly by the shop nor the version selected for its build.

**Example.** The shop also has `tool example.org/gen/cmd/gen` and requires `example.org/gen v1.0.0 // indirect`.
Go counts the program among the shop's dependencies, so this request is the shop's own, without the indirect role.

**Example.** The workspace replaces a required module with a local folder. The indirect request
supplies no external package. A replacement with a published fork instead records the fork's name
and requested version and keeps the original module name as an alias.

**Read indirect requirements · 2 January 2027 · Daodan base `2038f676b` with Mercury `1.27.6-daodan.42`.**
The [static reader](../mercury/scalibr/gomod.go) uses `golang.org/x/mod/modfile` v0.42.0 in the
WebAssembly module built with Go 1.27.5 and run under Node 22.23.4. It reads only the supplied
`go.mod` and `go.work` files. A workspace member must be present in the copy to identify its module.
The [Go model](../daodan/core/premap/go.py) uses `go mod edit -json` in Kiri. The
[package tests](../tests/test_stack_package_declarations.py) exercise the static package, the join
and simulated model responses. [In Kiri](../benchmarks/mercury-kiri/README.md#go-indirect-requirements) Go 1.24.13 to
1.27.5 gave the same indirect requests in every file that both readers open.

The [static replay](../benchmarks/mercury-kiri/README.md#go-indirect-requirements) covers 79 manifests.
The declared version is a requirement. The selected graph, installed releases and execution of
these projects are **unverified**. The existing `go` identity has no PURL mapping, Go module version
adapter or enabled advisory source. Step 9 keeps the request as `unsupported_ecosystem`.

**Example.** A workspace lists both the app and `../lib`. The app imports the library by its
published name. The library stays local even if its own directory has no ancestor with that workspace.

**Go workspace membership · 2 January 2027 · Daodan base `38fd3703c` with Mercury `1.27.6-daodan.43`.**
The [reader](../mercury/src/rules/spec/readerEvidence.test.ts) and the [simulated Go model](../tests/test_stack_package_declarations.py)
use the members named by the importing module's workspace. The same 79 manifests retained
all 3,882 requirements. The [native proof](../benchmarks/mercury-kiri/native/test_go_cargo.py) asks the real `go`
command about workspaces.

**Replacements in a workspace · 2 January 2027 · Daodan `327edcd4` with Mercury `1.27.6-daodan.45`.** The full analysis
and Mercury follow [Go's order](https://go.dev/ref/mod#go-work-file-replace), for direct and `// indirect` requirements.
A fork gives one row, with its own name and the path that `go.mod` requires as an alias. Two limits are open
([rules, examples and limits](reference/build-tools/go.md#in-the-pipeline)).

The [cases](../tests/test_go_workspaces.py) run on both readers, with the files as they are written and with every request
written as `// indirect`. In Kiri the real command agreed with the eight cases of `61c6e5a4`. Six are newer: members that
replace one module differently, which line holds in one file and among members, and a `go.mod` without a `module` line.
Their expected values come from Go 1.27.5 on minimal files, outside Kiri. The
[proof](../benchmarks/mercury-kiri/native/test_go_cargo.py) reads the same cases, so its next run asks the real command
about all fourteen.

### Node override selectors

An override changes what a package manager looks for. Alone it proves no dependency. Mercury relates each rule to the
places of the lockfile that answer the requests it changed, as the package manager itself does, or says why it cannot.

**Example.** The shop asks for `paint` 1 and overrides the `color` of `paint` with 2. The lockfile holds `color` 2.1
under `paint` and 1.5 at the root. The rule leads to the copy under `paint` alone, and the map links that release to the shop.

**Example.** An app asks for any `paint`, and the lockfile holds 2. A rule under `paint@1` still applies: npm compares the
key with the request, `*`, and not with the release it chose.

**Example.** The shop moved from Yarn to npm and left its `resolutions`. npm does not read them. The person sees
`override_inactive` with the file to correct, and no release is linked to those rules.

**Relate the rules to a lockfile · 2 January 2027 · Daodan base `10cd33a70` with Mercury `1.27.6-daodan.44`, Node
`22.23.4`.** Static reading of manifests and lockfiles. Nothing is installed, and no project runs.

| Lockfile | Rules it answers for | Reader | Checked against | Limits |
| --- | --- | --- | --- | --- |
| npm 2, 3 and 4 | `overrides` of the root manifest, from npm 8.3 | `@npmcli/arborist` 10.0.5 (ISC) builds [npm's own tree](../mercury/src/rules/spec/nodejs/npmTree.ts) in memory, without its installer | npm's published class on 47 projects of the corpus, on [41 synthetic projects](../mercury/benchmarks/npm-overrides.json), one in format 4, and on random projects: [the same places](../mercury/src/rules/spec/nodejs/npmPairs.test.ts) | The answer is that of npm 12.2.3. On the 41 projects npm 12.0 gives the same, 11.21 on 39, 11.2 on 34, 9.9, 10.9 and 11.1 on 30, 8.19 on 20 ([how](../mercury/benchmarks/README.md#npms-overrides)). Version 1 keeps no rule: `override_unresolved` |
| pnpm 9.0 | The rules that the lockfile lists, whatever file declares them | `@pnpm/parse-overrides` 1001.0.4 (MIT) and pnpm's order: under a parent first | pnpm's own overrider on [74 lockfiles](../mercury/benchmarks/README.md#the-answers-of-pnpm-and-yarn) that pnpm 12.31.0 wrote: 69 the same, 5 without a rule that asks for a folder, a file or an address. No wrong place | The lockfile keeps no original request of an installed package, so a rule with a range is tied only to a request of a manifest. Formats 5 and 6 list their rules without a place |
| `yarn.lock` of Yarn 2 and later | `resolutions` of the root manifest, first match | `@yarnpkg/parsers` 3.1.0 (BSD-2-Clause) | `yarn info` of Yarn 4.19.0 on [63 lockfiles](../mercury/benchmarks/README.md#the-answers-of-pnpm-and-yarn): 55 the same, 8 with releases left out. No wrong release | `packageExtensions` add requests that the lockfile does not show |
| `yarn.lock` of Yarn 1 | `resolutions` of the root manifest, a glob on the names of the parents | The same parser | What Yarn 1.22.22 installed from [44 lockfiles](../mercury/benchmarks/README.md#the-answers-of-pnpm-and-yarn): 43 the same, 1 with a release left out | A project without workspaces keeps its direct requests |
| `bun.lock` 0 to 3 | The rules that the lockfile lists: `overrides`, or `resolutions` without them | `jsonc-parser` 3.3.1 (MIT) and Bun's weights | Nothing that can be run again: **unverified** against Bun. The [cases](../mercury/src/rules/spec/nodejs/overrides.test.ts) follow lockfiles that Bun 1.5.0 wrote | `bun.lockb` is not read |

Two lockfiles in a folder each answer for the fields that their package manager reads. The pre-map keeps the answer of
[the package manager in use](../daodan/core/premap/npm_lock.py). A linked release belongs to the units built from that
manifest, never to a Python or Ruby project that shares the folder
([decision](adr/2027-01-02-relate-overrides-with-the-package-managers-own-readers.md)). Step 9 answers a request of a
manifest with the release at its place only where the rule changed that request.

Each rule without a place has one of two gaps, with its cause and its remedy. [`override_unresolved`](reference/gap-kinds.md)
covers a field that npm refuses, a target that is no release of a registry, such as a Git repository, a lockfile older than
the rules, one that is missing or in a format without the needed data, npm's reading when it takes over 60 seconds for the
whole scan, and the rules, or their npm lockfile, when they do not fit in [the room of all the lockfiles](#lockfile-readers).
The rules of a scan also share 1 MiB of text, about 5,000 plain ones.
[`override_inactive`](reference/gap-kinds.md) covers an npm before 8.3, a field that the package manager does not read and a rule that the lockfile does not list.

**`npm install --legacy-peer-deps`.** With this flag npm installs no peer, and no rule reaches a peer request. The flag can
stand in a command, or in `.npmrc`, which Daodan never collects because it can hold a token. Mercury reads the answer in
the lockfile: npm marks with `peer` what only a peer request needs, and without the flag it installs every required peer.

**Example.** `cart` needs `paint` beside it as a peer. In the lockfile no package has the `peer` mark and `paint` is not
there, so the lockfile was written with the flag. If nothing is missing, Mercury answers as npm does without the flag.

**`npm-shrinkwrap.json`.** npm 12 no longer reads it. Daodan gives an open request npm 11 when the file is there
([register](#register-of-forks-and-gaps)). For a project that asks for npm 12 Daodan reads `package-lock.json`. Without one
the file is a gap.

A dependency can carry the file too. npm 11 installs what it pins there, no rule reaches those packages, and the lockfile
marks the dependency with `hasShrinkwrap`. Under that mark Daodan answers as npm 11. npm 12 reads no such file and writes
no such mark.

**A reference that the project does not declare.** For a target such as `$paint`, npm 11 and 12 look in the `package.json`
of the project, and then in the one of the package that makes the request (`lib/edge.js` of `@npmcli/arborist` 9.9.4 and
10.0.5). Daodan looks in the first alone.

**Example.** The shop overrides `color` with `$paint`, and does not ask for `paint` itself. Its library `brush` asks for
both. npm gives `color` the range that `brush` gives to `paint`. Daodan keeps the `color` of the lockfile without a link
to the rule, and `override_unresolved` names the shop's `package.json`.

**Workspace members.** npm takes the requests of a member from its `package.json`, not from the older copy in the
lockfile, and so does Mercury.

**Repeat.** `npx vitest run src/rules/spec/nodejs` in `mercury/`, `tests/test_mercury.py`, and the
[replay on the corpus](../benchmarks/mercury-kiri/README.md#node-overrides). To ask
[another npm](../mercury/benchmarks/README.md#npms-overrides), pnpm or [Yarn](../mercury/benchmarks/README.md#the-answers-of-pnpm-and-yarn)
run its script.

**In Kiri.** On 2 January 2027 [the 14 projects](../benchmarks/mercury-kiri/README.md#node-overrides-in-kiri) ran with
Daodan `318b3337` and npm's own installation. The units and the places agree with npm, and so does every installed release
that could be compared: 74 of 109 places. The other 35 are **unverified** on an installation.

### Lockfile readers

**Example.** The shop pins `requests` `2.32.5` in `uv.lock`, and Kiri is off. Daodan reads the release from the file and
the dependency check compares it with the advisories of PyPI. The map still says that nothing was installed.

**Read the releases of a lockfile · 1 January 2027 · Mercury `1.27.6-daodan.41`, Node `22.23.4`, OSV-SCALIBR
[`51620443f66a`](https://github.com/google/osv-scalibr/tree/51620443f66a4a5d7fba18d97c7e513e10586fec).** The operation
gives the name and the version of each package, the groups that the file writes, and where the package comes from.
[Mercury's own readers](#mercury) come first: npm 2, 3 and 4, pnpm 9, Yarn and Bun. SCALIBR's take what those refuse and
every other file of the table. A test holds one written sample of each file. The release of the package manager that wrote
a project's file is **unverified**. The versions of each format are in a table of their own,
[below](#versions-of-each-format).

| Lockfile | Format in the sample | Groups it gives | Known limits |
| --- | --- | --- | --- |
| `package-lock.json`, `npm-shrinkwrap.json` | 1 | `prod`, `dev`, `optional` | Mercury's own reader reads formats 2 to 4, and [step 4](../daodan/core/premap/npm_lock.py) their groups |
| `pnpm-lock.yaml` | 5.0–5.4, 6.0 and 6.1 (pnpm 8), 9.0 and 9.1, and the two documents of pnpm 11 | `prod`, `dev` | Only pnpm 8.6.0 and 8.6.1 write 6.1, with the keys of 6.0: read in their source, **unverified** on a lock that they wrote. An optional package comes out as `prod`. Mercury reads 9.x directly. Step 4 joins the importers of formats 5 and 6 to SCALIBR releases |
| `yarn.lock` | 1 and 8 | `prod`, `dev` | Exact descriptors and corresponding package.json sections. Classic workspace members absent from the lock remain unverified |
| `bun.lock` | 0 to 3 | `prod`, `dev` | Workspace roots and nested package slots. `bun.lockb` is not read |
| `uv.lock` | 1 | `prod`, `dev` | Dependency markers for the recorded Python index target, including explicit extras. Ambiguous forks, separate deployment and test targets, and extras selected only at invocation remain unverified |
| `poetry.lock` | With `groups`, as Poetry 2 writes it, and with `category`, as before 1.5 | `prod`, `optional`, or the name of the group | A file of Poetry 1.5 to 1.8 says only `optional`. A package of an extra that another group needs too comes out as `prod` |
| `pdm.lock` | With `groups` | `prod`, `dev` | Another group has no meaning without `pyproject.toml`, and is not given |
| `Pipfile.lock` | `default` and `develop` | `prod`, `dev` | The packages of the project's own categories are neither listed nor counted. Of a package of a repository or a folder only the origin is kept. An address that the file writes with a variable, such as `$PIP_INDEX_URL`, has the origin `file:` too |
| `pylock.toml`, `pylock.*.toml` | 1.0 | None | The groups and the extras in `marker` are not read |
| `Cargo.lock` | 4 | `prod`, `dev`, `build-dependencies` | Needs a local lock entry and matching Cargo.toml declaration. Target conditions, activated features and dependency kinds within external crates are unverified |
| `Gemfile.lock`, `gems.locked` | Bundler's text | `prod`, `dev` | Literal Gemfile or gems.rb groups. No evaluation of environment variables, custom groups or ambiguous platform variants. No RubyGems advisories |
| `composer.lock` | `packages` and `packages-dev` | `prod`, `dev` | |
| `pubspec.lock` | `packages` | `dev`, for the direct ones | `dev` says that `pubspec.yaml` asks for the package there. Production can need it too |
| `mix.lock`, `rebar.lock` | Elixir's map, Rebar's `1.2.0` | None | `mix.lock` gives the name of the application, which can differ from the package's. An entry of three or four elements, and one on the line of `%{`, are not listed |
| `Package.resolved` | 3 | None | Format 1 gives nothing. The names are addresses, while `Package.swift` gives identities |
| `Podfile.lock` | `PODS` | None | |
| `packages.config`, `packages.lock.json`, `paket.lock` | `packages.lock.json` 1 | None | `developmentDependency` and Paket's `GROUP` are not passed on |
| `gradle.lockfile`, `buildscript-gradle.lockfile` | Gradle's text | None | The file names the configurations, SCALIBR does not pass them on |
| `cabal.project.freeze`, `stack.yaml.lock` | Text, YAML | None | |
| `renv.lock` | `Packages` | None | Only the packages of CRAN |
| `Manifest.toml` | 2.0 | None | Format 1 gives nothing |
| `conan.lock` | 0.5 | `requires`, `build-requires`, `python-requires` | Formats up to 0.4 (`graph_lock`) give the releases without groups |

**Example.** A Yarn application and its test runner both require the same locked version of a library. The advisory
shows both uses. A release present only in the lock has no group.

**Transitive groups · 31 December 2026 · [Daodan #304](https://github.com/acaprino/daodan/pull/304),
Mercury `1.27.6-daodan.39` at `041b90fe0`.** [Mercury](../mercury/src/inventory.ts) returns roots and edges.
[Step 4](../daodan/core/mercury.py) follows them within one lock. Repeat with Node 22.23.4 and the shipped CLI in
`DAODAN_STACK_ANALYSER` using `python -B -m pytest -q tests/test_mercury.py`. See the [five reader cases](../tests/test_mercury.py).
The [offline comparison](../benchmarks/dependency-check/lockfiles/README.md#mercury-inventory-on-31-december-2026)
preserves every locked pair in eight inputs. It finds 168 development-only pairs in the larger Bun file, and found 238 until
Mercury `.43`, which left out the peers of a production package.
Native installation and runtime use remain unverified.
Roll back readers, archive, pins, generated data and the Python bridge together.

**Direct Yarn requests · 31 December 2026 · Daodan `9d70af34d`, Mercury `1.27.6-daodan.39`, Node `22.23.4`.**
The [inventory](../daodan/security/inventory.py) uses the Classic v1 or Berry v8 descriptor within a manifest
and dependency section. The [tests](../tests/test_mercury.py) distinguish compatible releases, private aliases,
missing descriptors, old member locks and installed evidence. Repeat with the packaged CLI in
`DAODAN_STACK_ANALYSER` and `python -B -m pytest -q tests/test_mercury.py -k yarn`.
Classic workspace members absent from the lock remain unverified. No manager ran.

**Direct pnpm requests · 31 December 2026 · Daodan `c93494163`, Mercury `1.27.6-daodan.39`, Node `22.23.4`.**
The [pre-map](../daodan/core/premap/npm_lock.py) keeps the importer's own manifest, section, alias and full
package key. [Written fixtures](../tests/test_mercury.py) cover format 5.0 through 5.4 with separate
`specifiers` and 6.0 with inline specifiers, including two compatible releases, peers, private origins,
stale requests and independent member locks. Repeat with the packaged CLI in `DAODAN_STACK_ANALYSER`
and `python -B -m pytest -q tests/test_mercury.py -k pnpm`. Links and patches supply no direct registry
selection. Older formats and the producing pnpm binaries are unverified. No package manager ran.

**Explicit uv extras · 31 December 2026 · Daodan `037bfb027`, Mercury `1.27.6-daodan.40`, Node `22.23.4`.**
[uv's lockfile format](https://github.com/astral-sh/uv/blob/26bb5c78b06c26b55bf29f766eeb5ab703ad0f1d/crates/uv-lock/src/lock/mod.rs#L9881)
records the requested extras on each dependency. SCALIBR `51620443f66a` supplies the releases.
[Mercury](../mercury/scalibr/graph.go) joins the request to its selected package's optional table in
the same decoded TOML. [The group tests](../tests/test_mercury.py) cover shared and cyclic paths, local
members, version forks, markers and an advisory. Run `python -B -m pytest -q tests/test_mercury.py -k uv`
with the [packaged CLI](https://github.com/acaprino/daodan/actions/runs/53045351875) in `DAODAN_STACK_ANALYSER`.
The change preserves the existing PyPI identifiers, registry origins and advisory feed. No uv command ran.
Roll back the graph reader, Python bridge, archive, pins and generated data together.

**uv dependency markers · 1 January 2027 · Daodan `e98fdacc3`, Mercury `1.27.6-daodan.41`, Node `22.23.4`.**
The [reader](../mercury/scalibr/graph.go) retains the dependency marker from the same uv format as above.
The [indexer](../daodan/core/indexers/python_prep.py) asks the selected interpreter in isolation for
its environment. [PyPA packaging 26.4](https://packaging.pypa.io/en/stable/markers.html) supplies
`prepare_environment` and `Marker.evaluate_prepared` (BSD-2-Clause or Apache-2.0). Both are required.
Missing fields, invalid expressions and withheld markers remain uncertain. With no recorded target the
ordinary groups span all platforms. PyPI identity, origin, version comparison and advisory feeds stay unchanged.

Use the [packaged CLI](https://github.com/acaprino/daodan/actions/runs/53049970925) in `DAODAN_STACK_ANALYSER`
and run `python -B -m pytest -q tests/test_mercury.py tests/test_codebase_map_indexers_ts_py.py tests/test_security.py -k "uv or inactive_python or bound_index"`.
The written cases cover Linux, Windows, version forks, nested conditions and missing targets.
The container results are simulated. The producing uv binary, real Kiri and separate test and production
interpreters are unverified. Roll back the reader, archive, generated data, index adapter and consumer together.

**Packages of another source.** From the npm, Python and Cargo files Daodan reads where each package comes from, and it
compares one that the public registry does not give with no advisory. From the other formats it does not. SCALIBR says
that some of their entries come from a repository, and Daodan counts those as `ignored`. It lists as the others a branch,
a folder and a private server of Composer, a folder and a private server of Bundler and Pub, a repository and a folder of
CocoaPods and Julia, a private organisation of Hex and a private source of Paket. SCALIBR passes over the `file:` packages
of `pnpm-lock.yaml` 9, those of `renv.lock` outside CRAN, the `GIT` and `HTTP` parts of `paket.lock` and the repositories of
`stack.yaml.lock`, so they are neither listed nor counted.

**Evidence.** **Reader test**: `reads $name as $type` in
[`lockfiles.test.ts`](../mercury/src/lockfiles.test.ts) has a sample for each file name, and
[`test_real_lockfiles_answer_the_requests_and_say_what_needs_each_release`](../tests/test_stack_package_declarations.py)
follows npm format 1, Yarn and uv from the shipped release to the dependency check. Repeat the first with
`gh workflow run mercury.yml --ref develop`
([run](https://github.com/acaprino/daodan/actions/runs/52995660856)), the second in a cloud session with
`DAODAN_STACK_ANALYSER`. **Real projects**: the
[lockfiles of the 254 pinned projects](../benchmarks/stack-coverage/README.md#releases-of-the-lockfiles), repeated with
`-f folders=all`. Next check: with the [monthly review](#updating-the-lockfile-readers-from-osv-scalibr).

**Time and size.** SCALIBR does not read a file over 4 MiB, or a `Pipfile.lock` over 1 MiB: it is a gap (`too-large`).
Mercury reads by itself npm from format 2, pnpm 9, Yarn and Bun, up to the
[20 MB of any file](architecture/steps/01-list-files.md). SCALIBR looks for the line of each package from the top of some
files, so their time grows with the square of the packages. The table has the seconds of a whole scan with one ordinary
file, in a cloud session on 31 December 2026.

| Lockfile | 1 MiB | 2 MiB | 4 MiB |
| --- | --- | --- | --- |
| `Pipfile.lock` | 7.1 | 27.8, over the limit | 116.7, over the limit |
| `bun.lock`, of a version that Mercury does not read | 3.8 | 12.0 | 46.1 (17,035 packages) |
| `package-lock.json`, format 1 | 2.6 | 6.9 | 27.2 (10,503 packages) |
| `pubspec.lock` | 1.5 | 3.6 | 10.3 |
| `pnpm-lock.yaml` | 0.7 at 0.86 MiB | not measured | 4.7 at 3.43 MiB |
| `composer.lock` | 0.7 | 1.7 | 5.2 |
| The others | | | up to 2.9 |

One MiB of the shortest rows that a reader accepts takes from 35 to 137 seconds. A whole scan has 300 seconds, so
a project built to slow it, or with several `bun.lock` of such a version near the limit, can lose the scan
(`checker_failed`). Mercury's own reader takes 0.5 s of CPU for a `bun.lock` of 4.1 MiB with 15,577 packages (2 January
2027, formats 1 and 3).

The module takes at most 200 MiB for an ordinary file. A file of 40 KB with one key of 20,000 parts would take 3 GB: over
512 MiB the reader stops, in about two seconds. A file nested deeply enough ends the module too. The gap of both says
`parser`, and the next lockfile gets a new module.

**Many lockfiles together.** All the lockfiles of a project share 200,000 rows and 12 MiB
([what a row is, with an example](architecture/steps/03-recognize-stack.md#the-scanner)). The table was measured on 2 January 2027
in a cloud session, with Node 22.24.0. The projects are written for the test, and each `Cargo.lock` and `uv.lock` has 1,200
packages and 3,600 links. «Refused» means that Daodan had no technology and no package of the project.

| Lockfiles in the project | Before `a4c4734cd` | Now | CPU and memory of the scan |
| --- | --- | --- | --- |
| 30 `Cargo.lock` | Refused | All read | 5.6 s, 223 MiB |
| 60 `Cargo.lock` | Refused | 41 read, 19 `too-large` | 10.1 s, 231 MiB |
| 30 `uv.lock` | Refused | All read | 7.4 s, 218 MiB |
| 22 `pnpm-lock.yaml` | Refused | All read | 3.8 s, 173 MiB |
| The 344 of 167 public projects, as one project | Refused, at 39 MiB | 111 read, 233 `too-large` | 23.3 s, 394 MiB |

The first four rows were measured when the room was 8 MiB. With 12 MiB the 60 `Cargo.lock` give the same answer, because
there the rows end first. With 8 MiB the last row had 84 read.

None of the 167 projects reaches the limit by itself. Two larger public repositories, each read as one project with 12 MiB
on 2 January 2027, and accepted by Daodan:

| Repository | Lockfiles | `too-large` | Answer, and its lockfiles | CPU and memory of the scan |
| --- | ---: | ---: | --- | --- |
| `vercel/turborepo` | 209 | 0, and 117 with 8 MiB | 11.19 MiB, 9.52 | 16.8 s, 360 MiB |
| `vercel/examples` | 161 | 32 | 12.96 MiB, 12.00 | 16.8 s, 373 MiB |

Daodan refuses an answer over 16 MiB, so the lockfiles leave 4 MiB for everything else. That took 1.67 MiB at most here. A
project over both limits would still lose its scan: none was found.

**Who is left without room.** The lockfiles take it in the order in which they are read. Those of Yarn come after all the
others, because their reader needs the manifests, and the rules of `overrides` come last. Step 4 reads an npm lockfile by
itself, so one of format 2 or later gives its releases even when it does not fit, and the gap names it all the same.

**Example.** Each of the 60 services of the shop has a `Cargo.lock` of 1,200 packages and 3,600 links. The site at the top
has a `yarn.lock` of 1,000 packages and 3,000 links. The services take nearly all the rows, so `lockfile_unreadable` also
names the `yarn.lock`, and the map has no release of the packages of the site.

#### Versions of each format

**Example.** The shop's `pnpm-lock.yaml` says `lockfileVersion: '10.0'`, which no reader here knows. Daodan lists the
releases that it could read and names the file in a gap. Nothing says which packages are only for development. At `'9.1'`
nothing is missing: pnpm compares the major version alone, and so does Daodan.

**Source + unit test · 2 January 2027 · Daodan `defaefd27`, Mercury `1.27.6-daodan.45`.** The table is
[`lockfileFormats.ts`](../mercury/src/lockfileFormats.ts). Each row follows the published source of the tool. No tool was
run.

| Lockfile | Versions read | Without a version | Another version, in its own tool | Source |
| --- | --- | --- | --- | --- |
| `package-lock.json`, `npm-shrinkwrap.json` | 1 to 4 | Read, as older | npm refuses a later one | `maxLockfileVersion` and its check, `lib/shrinkwrap.js`, `@npmcli/arborist` 10.0.5 |
| `pnpm-lock.yaml` | 5.x, 6.x, 9.x | Gap | pnpm compares the major version, and refuses the file or ignores it | `isCompatibleLockfileVersion`, `lib/read.js`, `@pnpm/lockfile.fs` 1100.2.20 |
| `bun.lock` | 0 to 3 | Gap | Bun refuses it | `Version`, `src/install/lockfile/bun.lock.rs`, Bun 1.5.0 |
| `uv.lock` | 1, at any `revision` | Gap | uv refuses it | `VERSION`, `crates/uv-lock/src/lock/mod.rs`, uv 0.14.0 |
| `poetry.lock` | 1.x, 2.x | Gap | Poetry refuses it | `_READ_VERSION_RANGE`, `poetry/packages/locker.py`, Poetry 2.5.4 |
| `pdm.lock` | 4.0 to 4.6 | Gap | PDM does not use one of another major version, or of a later minor one | `PDMLock.compatibility`, `pdm/project/lockfile/pdmlock.py`, PDM 2.30.1 |
| `pylock.toml`, `pylock.*.toml` | 1.x | Gap | «If a tool doesn't support a major version, it MUST raise an error» | The [specification](https://packaging.python.org/en/latest/specifications/pylock-toml/), and `_from_dict`, `packaging/pylock.py`, packaging 26.4 |
| `Cargo.lock` | 3, 4 | Read, as 1 or 2 | Cargo refuses it. 5 needs the nightly `-Znext-lockfile-bump` | `into_resolve`, `src/resolver/encode.rs`, `cargo` 0.102.0 |
| `packages.lock.json` | 1, 2 | Gap | NuGet also reads 3, where each framework is at the top | `ReadLockFile`, `PackagesLockFileFormat.cs`, NuGet.Client `c818110d3e29` |
| `Package.resolved` | 2, 3 | Gap | SwiftPM also reads 1, and refuses any other | `load`, `Sources/PackageGraph/ResolvedPackagesStore.swift`, SwiftPM `899df27cf122` |
| `Manifest.toml` | 2.x | Gap, if it lists packages | Julia also reads 1. It warns of any other and goes on | `parse_manifest`, `src/manifest.jl`, Pkg.jl `ef0e2036e00f` |
| `conan.lock` | 0.4, 0.5 | Read | Conan 1 refuses what is not 0.4, Conan 2 what is not 0.5 | `GraphLockFile._loads`, Conan 1.66, and `Lockfile.deserialize`, Conan 2.36.0 |
| `rebar.lock` | 1.1.0, 1.2.0 | Read, as older | Rebar warns that something can be lost, and goes on | `SUPPORTED_CONFIG_VERSIONS`, `apps/rebar/src/rebar.hrl`, Rebar3 `db3bb9f63e67` |
| `yarn.lock` | Any | Read | Yarn 2 and later refuses none: it writes an older one again and reads any later one. Yarn 1 has one alone | `setupResolutions`, `Project.ts`, `@yarnpkg/core`, Yarn 4.17.1 |
| `Pipfile.lock` | Any | Read | Pipenv writes `pipfile-spec` 6 and never checks it | Pipenv 2027.0.7 |

The other lockfiles say no version. What a version adds and Daodan does not say: the packages that npm patched (4) and the
hashes of Bun (2).

A version has to be written as its tool writes it. In an npm lockfile `"3"` as text, `0`, `null` and `3.5` are a gap
(`model_partial`), and the releases stay. npm 11 refuses no version, and npm 12 only a number over 4. No real file like
these was seen.

**Evidence.** Two known and one or two unknown versions for each format in
[`lockfiles.test.ts`](../mercury/src/lockfiles.test.ts) and [`inventory.test.ts`](../mercury/src/inventory.test.ts), and uv
and pnpm up to the gap in [`test_mercury.py`](../tests/test_mercury.py). Repeat with
`gh workflow run mercury.yml --ref develop`. On the 344 lockfiles of 167 public projects no gap is new, and none is
missing. No project of the corpus has a lockfile of Conan, Rebar, Julia or Pipenv. Next check: with the
[monthly review](#updating-the-lockfile-readers-from-osv-scalibr).

## Register of forks and gaps

One row for each difference between the official tool and what Daodan runs. Every row is checked again at each release
of the tool and at least once a month; whoever checks updates the date.

| Tool | What is missing | What Daodan does | Upstream | Last checked | Removed when |
| --- | --- | --- | --- | --- | --- |
| OSV data of npm, PyPI and crates.io | 80 of the 253,347 ranges in the edition of 2 January 2027 have a bound that is no version of its ecosystem: 41 of PyPI, 29 of npm, 10 of crates.io. GHSA-3h52-269p-cp9r says that `next` is affected from `13.0`, and npm has no such version. In 25 more advisories, 23 of PyPI and 2 of npm, the events of one range contradict each other: PYSEC-2024-265 opens it once and ends it at 1.2.0 and at 1.2.1 | Daodan does not guess the missing number or the right end. The release is shown as [impossible to compare](architecture/services/security.md#how-to-read-an-alert) unless the rest of the advisory covers it, never as clean | [The record](https://osv.dev/vulnerability/GHSA-3h52-269p-cp9r), an issue to open with the owner's go-ahead | 2 January 2027 | The records name whole versions and one end for each start |
| CPython through 3.12 | In Kiri, `os.cpu_count()` reports all 20 host CPUs even when affinity allows four. A pool sized from that count can exhaust the container's memory. | Keep affinity and set the native worker limits for uv builds and pytest-xdist auto mode. Pass `PYTHON_CPU_COUNT` to interpreters that support it. Under tox the limits reach the commands through `pass_env` ([tox](reference/build-tools/tox.md#commands-daodan-runs)). Arbitrary pools on older Python can still count the host. | [CPython added the override in 3.13](https://docs.python.org/3/using/cmdline.html#envvar-PYTHON_CPU_COUNT) | 13 December 2026 on CPython 3.12.3, Kiri [module tests](../tests/test_codebase_map_dynamic_app.py) | When all supported project interpreters accept the override |
| Kiri 0.3.2 | Its resolver answers no outside name to a container whose networks are all internal, with `--dns` too, and it refuses `--dns` to a container that joins another's network namespace. The engine's own option therefore cannot give a run's containers the run's proxy as their resolver | The resolver is a file of the run: `name_resolver` writes `nameserver <the proxy's address>` into a volume, and each container that may ask the outside mounts it read-only over `/etc/resolv.conf` (`resolver` and `RESOLVERS` in `daodan/core/container.py`). Declared limit: a step that rewrites `/etc/resolv.conf` fails at that line ([ADR](adr/2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md)) | [Kiri](https://github.com/libracoder/kiri), its test `internal_only_containers_refuse_external_udp_and_tcp_queries_even_with_custom_dns` | 24 December 2026, as `container.py` records it beside `RESOLVERS`; the mount has not run on a real Kiri yet | Kiri gives a container on an internal network, and one that joins another's namespace, the resolver `--dns` names |
| Specfy stack-analyser 1.27.6 | The manifest alone cannot identify Python GUI libraries such as Tkinter | The [Python reader](../mercury/src/rules/spec/python/imports.ts) records syntax tree locations. Measured on IDLE, CustomTkinter and Fluent-M3U8 | [Specfy readers](https://github.com/specfy/stack-analyser/tree/v1.27.6/src/rules/spec/python) | 13 December 2026 | An upstream release recognizes these imports without a manifest and gives their position |
| Specfy stack-analyser 1.27.6 | The [dependency tuple](https://github.com/specfy/stack-analyser/blob/v1.27.6/src/types/index.ts) loses the declaring file and environment marker on merge and can retain private Git URLs | The [payload](../mercury/src/payload/index.ts) records each constraint before resolution. The [pre-map](../benchmarks/box-context/dependency-sources/README.md) consumes the safe `--evidence-only` projection | [Specfy CLI](https://github.com/specfy/stack-analyser/blob/v1.27.6/src/cli.ts) | 13 December 2026 | Upstream preserves file, constraint and condition for declarations outside the catalogue and can omit raw tuples |
| Specfy stack-analyser 1.27.6 | Cargo table, target, alias, inheritance and line are missing. Composer platform packages appear as dependencies | The [Cargo reader](../mercury/src/rules/spec/rust/component.ts) records table and workspace details with TOML locations. The [Composer reader](../mercury/src/rules/spec/php/component.ts) excludes platform packages using Composer's pattern. See the [audit](../benchmarks/box-context/dependency-sources/build-units-audit.md) | [Specfy readers](https://github.com/specfy/stack-analyser/tree/v1.27.6/src/rules/spec) | 13 December 2026 | Upstream exports the same Cargo fields and omits platform packages |
| Specfy stack-analyser 1.27.6 | The CLI has no host projection with source locations | The [host reader](../mercury/src/rules/spec/hosts/) reports parsed HTTP(S) sites, isolated dynamic candidates with unique catalogue matches and bounded reasons. Daodan verifies the catalogue pair, inventory and line. See the [replay](../benchmarks/service-hosts/README.md) | [Specfy CLI](https://github.com/specfy/stack-analyser/blob/v1.27.6/src/cli.ts) | 13 December 2026 | Upstream provides equivalent structured offline sites without exposing URLs |
| Specfy stack-analyser 1.27.6 | The Browserbase and Firecrawl rules declare their npm SDKs (`@browserbasehq/sdk`, `@mendable/firecrawl-js`) as Composer packages. A `package.json` that names them recognizes neither product, and a Composer name has no `@` scope ([schema](https://getcomposer.org/doc/04-schema.md#name)) | The fork declares both as npm packages ([Browserbase](../mercury/src/rules/automation/browerbase.ts), [Firecrawl](../mercury/src/rules/automation/firecrawl.ts)), with [identity cases](../mercury/src/rules/packageIdentities.test.ts) and a [quality test](../mercury/src/rules/quality.test.ts) that refuses a scoped name under php. The shipped CLI 1.27.6-daodan.18 keeps the php entries until the next archive, its version and its pins (steps 2 to 4 below). The identity, quality and snapshot tests, whose snapshots were edited by hand, await the Stack Analyzer workflow's first Vitest run, whose link goes here; its packed CLI comparison fails until that archive | No issue or PR of ours; `main` holds the same entries ([Browserbase](https://github.com/specfy/stack-analyser/blob/main/src/rules/automation/browerbase.ts)) | 18 December 2026 | An upstream release declares both SDKs as npm packages |
| Specfy stack-analyser 1.27.6 | Three Composer entries name no Composer package: `qdrant-ruby` is Qdrant's Ruby gem ([RubyGems](https://rubygems.org/gems/qdrant-ruby)), `DataDomeServiceProvider` the Laravel class that `datadome/fraud-sdk-laravel`, declared beside it, ships ([README](https://github.com/DataDome/fraud-sdk-laravel-package#readme)), and `prestashop_plausible` no package. A Gemfile that names `qdrant-ruby` recognizes no Qdrant; Composer warns on a name in `require` without a vendor and a slash ([`hasPackageNamingError`](https://github.com/composer/composer/blob/2.11.4/src/Composer/Package/Loader/ValidatingArrayLoader.php)), and Packagist holds none of the three | The fork declares `qdrant-ruby` as a gem and drops the other two ([Qdrant](../mercury/src/rules/db/qdrant.ts), [DataDome](../mercury/src/rules/security/datadome.ts), [Plausible](../mercury/src/rules/analytics/plausible.ts)), with an [identity case and a wrong sign](../mercury/src/rules/packageIdentities.test.ts) and a [quality test](../mercury/src/rules/quality.test.ts) that refuses a php name that is neither vendor/package nor a platform package, by Composer's own patterns. The shipped CLI 1.27.6-daodan.18 keeps the three entries until the next archive (steps 2 to 4 below). These tests and the php and Ruby snapshots, edited by hand, await the Stack Analyzer workflow's first Vitest run, whose link goes here | No issue or PR of ours; `main` holds the same entries ([Qdrant](https://github.com/specfy/stack-analyser/blob/main/src/rules/db/qdrant.ts)) | 18 December 2026 | An upstream release declares `qdrant-ruby` as a gem and drops the other two |
| OSV-SCALIBR v0.5.4 | The reader of `pnpm-lock.yaml` 9 does not say which packages only development needs: format 9 has no `dev` field, and the walk over its graph is only on `main` | Daodan builds commit [`51620443f66a`](https://github.com/google/osv-scalibr/blob/51620443f66a4a5d7fba18d97c7e513e10586fec/extractor/filesystem/language/javascript/pnpmlock/pnpmlock.go) ([`go.mod`](../mercury/scalibr/go.mod)) | `collectDevOnlyPackages` in that file | 31 December 2026: v0.5.4 is the latest release | A release contains `collectDevOnlyPackages`: `go.mod` moves to it |
| OSV-SCALIBR `51620443f66a` | Of a package that production and development share it keeps one group: `dev` in `pdm.lock`, production's in `poetry.lock` and `Pipfile.lock`. PDM's other groups become `optional`, and the `category` of Poetry before 1.5 is not read | [`main.go`](../mercury/scalibr/main.go) reads the groups of the three files beside it. PDM's other groups are not given | [`pdmlock.go`](https://github.com/google/osv-scalibr/blob/51620443f66a4a5d7fba18d97c7e513e10586fec/extractor/filesystem/language/python/pdmlock/pdmlock.go), [`poetrylock.go`](https://github.com/google/osv-scalibr/blob/51620443f66a4a5d7fba18d97c7e513e10586fec/extractor/filesystem/language/python/poetrylock/poetrylock.go) and [`pipfilelock.go`](https://github.com/google/osv-scalibr/blob/51620443f66a4a5d7fba18d97c7e513e10586fec/extractor/filesystem/language/python/pipfilelock/pipfilelock.go), an issue to open with the owner's go-ahead | 31 December 2026 | The readers keep each group with its name |
| OSV-SCALIBR `51620443f66a` | The extras of the last package of `uv.lock` are given as groups of the project | `main.go` drops the groups of `uv.lock`. The direct ones come from `pyproject.toml` | [`uvlock.go`](https://github.com/google/osv-scalibr/blob/51620443f66a4a5d7fba18d97c7e513e10586fec/extractor/filesystem/language/python/uvlock/uvlock.go) | 31 December 2026 | The groups come from the project's own package |
| OSV-SCALIBR `51620443f66a` | The address of a package of `Cargo.lock`, `pdm.lock`, `Pipfile.lock`, `pylock.toml` and `pylock.*.toml` is not passed on, so a private package looks like the public one with its name | `main.go` reads it beside SCALIBR, and the package keeps its [origin](../daodan/core/premap/origins.py) | [`cargolock.go`](https://github.com/google/osv-scalibr/blob/51620443f66a4a5d7fba18d97c7e513e10586fec/extractor/filesystem/language/rust/cargolock/cargolock.go) and the readers in [`python/`](https://github.com/google/osv-scalibr/blob/51620443f66a4a5d7fba18d97c7e513e10586fec/extractor/filesystem/language/python) | 31 December 2026 | The packages carry their source |
| OSV-SCALIBR `51620443f66a` | The `replace` field of a package of `Cargo.lock` is not passed on, so a crate that `[replace]` takes out looks like one that the project builds | `main.go` reads it beside SCALIBR and leaves that row out ([test](../mercury/src/lockfiles.test.ts)) | [`cargolock.go`](https://github.com/google/osv-scalibr/blob/51620443f66a4a5d7fba18d97c7e513e10586fec/extractor/filesystem/language/rust/cargolock/cargolock.go) | 2 January 2027 | The packages carry their `replace` field |
| OSV-SCALIBR `51620443f66a` | The reader of `yarn.lock` drops the address of each package, lists a package that is asked by a tag under the tag's name, and loses an entry whose key is longer than 1,024 characters | [Mercury's own reader](../mercury/src/rules/spec/nodejs/lockfiles.ts) reads the file with Yarn's own parser, `@yarnpkg/parsers` | [`yarnlock.go`](https://github.com/google/osv-scalibr/blob/51620443f66a4a5d7fba18d97c7e513e10586fec/extractor/filesystem/language/javascript/yarnlock/yarnlock.go) | 31 December 2026 | Not needed while Yarn publishes its parser |
| OSV-SCALIBR `51620443f66a` | The reader of `pnpm-lock.yaml` takes the document where pnpm 11 puts itself for one of the project, so pnpm comes out as a package that production needs | `lockfiles.ts` hands it the project's document alone, by the rules of pnpm's own reader | [`pnpmlock.go`](https://github.com/google/osv-scalibr/blob/51620443f66a4a5d7fba18d97c7e513e10586fec/extractor/filesystem/language/javascript/pnpmlock/pnpmlock.go) | 31 December 2026 | The reader leaves that document out |
| OSV-SCALIBR `51620443f66a` | The reader of `pnpm-lock.yaml` 6.0 (pnpm 8) cuts the key of a package at each `/` and at the last `@`, so it loses one that was resolved with a scoped package, `/next@13.4.1(@babel/core@7.21.8)`, or with one that has its own inside, `/jest@29.7.0(ts-node@10.9.1(@types/node@20.1.0))` | `lockfiles.ts` writes a `+` in the place of each `/` and `@` in the parentheses | `extractPnpmPackageNameAndVersion` in [`pnpmlock.go`](https://github.com/google/osv-scalibr/blob/51620443f66a4a5d7fba18d97c7e513e10586fec/extractor/filesystem/language/javascript/pnpmlock/pnpmlock.go), an issue to open with the owner's go-ahead | 31 December 2026 | The reader gives `next 13.4.1` and `jest 29.7.0` for those keys |
| `gopkg.in/yaml.v3` v3.0.1, the YAML parser of OSV-SCALIBR `51620443f66a` | A `?` inside braces ends a text without quotes, so `{tarball: https://npm.example.org/ms.tgz?id=1}` is an error and the reader of `pnpm-lock.yaml` refuses the whole file. YAML 1.2 allows it there | `lockfiles.ts` writes a `+` in the place of the `?`. The addresses are not listed: step 4 reads them with its own parser, which takes the `?` | [`scannerc.go`](https://github.com/go-yaml/yaml/blob/v3.0.1/scannerc.go#L2729), an issue to open with the owner's go-ahead | 31 December 2026: v3.0.1 is the latest release | The reader takes the sample with a query in [`lockfiles.test.ts`](../mercury/src/lockfiles.test.ts) as it is |
| OSV-SCALIBR `51620443f66a` | The reader of `mix.lock` gives the name of the application, which can differ from the package's name on Hex (`uuid` for `uuid_erl`) | Nothing: Hex has no advisories here. It must be solved before they are added | [`mixlockutils.go`](https://github.com/google/osv-scalibr/blob/51620443f66a4a5d7fba18d97c7e513e10586fec/extractor/filesystem/language/erlang/mixlock/mixlockutils/mixlockutils.go), an issue to open with the owner's go-ahead | 31 December 2026 | The reader gives the package's name, as the one of `rebar.lock` does |
| OSV-SCALIBR `51620443f66a` | In the formats of Composer, Bundler, Pub, CocoaPods, Hex, Paket and Julia, a package of a folder, a repository or a private server is not told from the others ([list](#lockfile-readers)) | They are listed without an origin. These ecosystems have no advisories, so no alert is wrong. It must be solved before they have some | The readers of each format | 31 December 2026 | The packages carry their source |
| OSV-SCALIBR `51620443f66a` | Yarn, Bun, uv, Cargo, Bundler, NuGet, Gradle and others get no group, and an optional package of pnpm looks like one of production | The [bridge](../daodan/core/mercury.py) follows the graphs of Yarn, Bun, uv, Cargo and Bundler. NuGet and Gradle transitive groups remain unknown | The readers of each format | 31 December 2026 | The readers walk the graph that these files hold, as pnpm's does |
| OSV-SCALIBR `51620443f66a` | A TOML file nested deeply enough takes much more memory than its size: 10 KB of `a.a.a… = 1` in `pdm.lock` take over 500 MiB. A WebAssembly module never gives back what it took | `lockfiles.ts` ends the module over 512 MiB, with the reason `parser`, and starts a new one after a lockfile that took more than 64 MiB. The scan of the other files goes on | The TOML parser that the readers use, [`BurntSushi/toml`](https://github.com/BurntSushi/toml) | 31 December 2026 | The parser bounds the depth of a key |
| OSV-SCALIBR `51620443f66a` | No reader says that a file has a version that it does not know: it reads the file as if it were of one that it knows | [`lockfileFormats.ts`](../mercury/src/lockfileFormats.ts) asks the file itself ([table](#versions-of-each-format)) | The readers of every format with a version | 2 January 2027 | The readers refuse an unknown version, or pass it on |
| OSV-SCALIBR `51620443f66a` | It finds no package in a `Package.resolved` of version 1, which SwiftPM still reads: they are under `object` | The file is a `model_partial` gap. SwiftLint 0.47.0 has one | The reader `swift/packageresolved` | 2 January 2027 | The reader lists them |
| OSV-SCALIBR `51620443f66a` | It finds no package in a `packages.lock.json` of version 3, which NuGet writes when a framework has an alias: each framework is at the top | The file is a `model_partial` gap | The reader `dotnet/packageslockjson` | 2 January 2027 | The reader lists them |
| OSV-SCALIBR `51620443f66a` | It finds no package in a `Manifest.toml` of version 1, which Julia still reads: each package is at the top | The file is a `model_partial` gap | The reader `julia/manifesttoml` | 2 January 2027 | The reader lists them |
| OSV-SCALIBR `51620443f66a` | Built for a browser or Node (`GOOS=js`), `github.com/diskfs/go-diskfs`, which every reader brings in, does not compile | [`build.sh`](../mercury/scalibr/build.sh) builds for WASI (`GOOS=wasip1`), which Node runs with `node:wasi` | The readers' shared packages | 31 December 2026 | Not needed while WASI works |
| Node 22.23.4 (`node:wasi`) | A WebAssembly module that calls Node's own WASI functions can end the process with SIGSEGV. V8 makes such a call directly, and when the memory outside its heap is over the limit it collects the garbage inside the call, where it cannot walk the stack. Step 3 then loses its whole answer. It is rare: it takes a full memory at that moment | `lockfiles.ts` gives the module functions of its own, which call Node's | [`node-wasi-crash.mjs`](../mercury/benchmarks/node-wasi-crash.mjs) shows both ways: `node benchmarks/node-wasi-crash.mjs` in `mercury/` | 31 December 2026: Node 22.23.4 crashes, 24.24.0 does not | Daodan's pinned Node ends the direct way well: the functions stay, since they also bound the memory |
| [scip-clang v0.4.1](#scip-clang) | Symbols declared in an `extern "C"` block | Declared gap (`EXTERN_C` in `daodan/core/indexers/clang.py`) | Issue [#544](https://github.com/sourcegraph/scip-clang/issues/544); PR [#548](https://github.com/sourcegraph/scip-clang/pull/548) by a third party, open, with a comment of ours | 9 December 2026: not merged, absent from v0.4.3 | A release contains #548 |
| Valgrind 3.22.0 | Callgrind skips the linkage stubs of the section `.plt` alone (`--skip-plt`). Those of `.plt.sec`, where GCC puts them on Ubuntu, are for it functions with no object and an address for a name, so a call to a shared library's function is written as two | The reader gives the call to the function the stub jumps to (`_through` in `daodan/core/dynamic/callgrind_sites.py`, [rule](../benchmarks/recording-time/README.md#calls-through-a-linkage-table)). It needs the name of the dynamic linker's resolver, from Ubuntu's `libc6-dbg` (`LOADER` in `daodan/core/dynamic/callgrind.py`). Declared limit: where a package of the project's CI brings another C library without its symbols, the calls bound as the program runs have no function, and the gap `recorder_messages` counts them | A [patch of 2021](https://sourceforge.net/p/valgrind/mailman/message/37257615/) on the developers' list, not merged. No report found in [KDE's tracker](https://bugs.kde.org/buglist.cgi?product=valgrind&quicksearch=plt.sec) | 26 December 2026: `coregrind/m_debuginfo/readelf.c` of the development branch names no `.plt.sec` | A release skips the stubs of `.plt.sec` as those of `.plt` |
| scip-typescript 0.6.2 | A configuration with any error counts as none, and no file is indexed (`loadConfigFile` in `dist/src/main.js`). `tsc` reports the error and reads on. Measured on [case 13 of `evidence30`](../benchmarks/scip-indexing/README.md), whose `tsconfig.json` extends a file Nuxt writes | `typescript_config.js` writes the configuration as TypeScript could read it and prints each error, which is a gap (`_unread` in `daodan/core/indexers/typescript.py`). Tests: [`test_typescript_config.py`](../tests/test_typescript_config.py) | No issue of ours opened | 1 January 2027: 0.6.2 is the version in use | A release indexes what TypeScript reads and reports the errors |
| scip-python 0.6.8 | Its Pyright is older than 1.1.317. Comparing `numpy.ndarray` with a recursive protocol never ends with numpy 2.6.0 (one `np.mean(x)`), and overflows the stack with scipy 1.18.1 (`scipy.signal`, `scipy.cluster`), with numpy 2.5.5 too | The owner's [fork](https://github.com/acaprino/scip-python/tree/daodan-0.6.8), branch `daodan-0.6.8` at `0b3effba`: release 0.6.8 and the commit of PR #260 ([ADR](adr/2027-01-01-install-scip-python-from-the-owners-fork.md)). scipy 1.18.1 with numpy 2.6.0 still overflows there. After an error, or 180 silent seconds, the project is read again without the packages' type stubs, and Python is `partial` (`STILL` and `BOX` in `daodan/core/indexers/python.py`, [ADR](adr/2027-01-01-index-python-again-without-package-stubs-when-scip-python-does-not-end.md), [measurements](../benchmarks/scip-indexing/README.md#python-the-types-that-never-end)) | Pyright repaired it in 1.1.317. On scip-python the same change is PR [#260](https://github.com/sourcegraph/scip-python/pull/260) by a third party, open. Issue [#258](https://github.com/sourcegraph/scip-python/issues/258) has the overflow. No issue of ours opened | 1 January 2027: 0.6.8 is the latest release | Leave the fork when a release contains the change of #260. Drop the second run when a release also ends scipy 1.18 with numpy 2.6 |
| scip-clang v0.4.1 | The kind of a symbol: `SymbolInformation.kind` is always 0 | Worked around: the kind is read from the suffix of the SCIP descriptor (`code_graph.node_kind`), and a type defined only in C files is a value (`classify` in `daodan/core/indexers/clang.py`). A C++ `typedef` used in a cast stays callable | No issue and no PR found (searches "kind SymbolInformation", "symbol kind", "UnspecifiedKind"); no issue of ours opened | 9 December 2026: on `main` neither `indexer/Indexer.cc` nor `SymbolFormatter.cc` writes the `kind`; the latest release is v0.4.3 | A release writes the `kind`: Daodan reads that |
| [scip-dotnet 0.2.16](#scip-dotnet) | Names with type arguments | The owner's fork: branch `daodan-0.2.16` of `acaprino/scip-dotnet`, commit `6dda376aa17f` (`COMMIT` in `daodan/core/indexers/csharp.py`) | PR [#138](https://github.com/sourcegraph/scip-dotnet/pull/138) by a third party, open, with two comments of ours | 2 January 2027: not merged, no review. A second user [confirms it on .NET 10](https://github.com/sourcegraph/scip-dotnet/pull/138#issuecomment-8304422767) | A release contains #138 and #140 |
| [scip-dotnet 0.2.16](#scip-dotnet) | The overload of a reduced extension call or of a constructed generic call: always the first | The same commit of the fork. The reader no longer marks those calls `uncertain` | The same PR #138 | 2 January 2027: as above | As above |
| [scip-dotnet 0.2.16](#scip-dotnet) | Method groups passed as `Delegate` | The same commit of the fork | PR [#140](https://github.com/sourcegraph/scip-dotnet/pull/140) by the owner, from branch `method-group-candidate` of `acaprino/scip-dotnet` | 2 January 2027: open, no review; its tests wait for a maintainer to start them | As above |
| MSBuild `vs18.0` | `-getItem` and `-getProperty` do not name the SDKs that a project imports. Only `-preprocess` and a binary log do | Step 4 takes them from the project files ([project SDKs](reference/build-tools/dotnet.md#project-sdks)). One that an imported file names is missing | MSBuild | 2 January 2027 | MSBuild names the resolved SDKs in an item or a property |
| [Noir 1.5.0](#noir) | The prefix of an Express router mounted with `app.use("/api", apiRouter)`, when the routes are registered by a function in another file that receives the router as an argument: 312 routes of `anything-llm` without `/api` | Nothing: the route keeps Noir's path. No patch and no gap in the product ([ADR](adr/2026-12-09-leave-noirs-lost-express-mount-prefixes-to-an-upstream-release.md)) | No issue of ours. On `main`, after v1.5.0, unreleased fixes near this case (among them PR [#3587](https://github.com/owasp-noir/noir/pull/3587) and [#3612](https://github.com/owasp-noir/noir/pull/3612)); not tested whether they cover it | 9 December 2026: v1.5.0 is the latest release | A Noir release gives the prefix on `anything-llm`; if it still does not, the issue is opened upstream |
| pnpm 11.5.3 to 11.28.0 | Before `pnpm run`, `verifyDepsBeforeRun` takes the `enableGlobalVirtualStore` that `CI` turns off for a changed setting when the install ran without `CI`, and installs again. In Daodan's container that second install ends with EPERM on the lockfile. Measured on Paperless-ngx (11.15.1), whose start and two test scripts never ran | The restore runs with the `CI=true` of the commands that follow ([pnpm](reference/build-tools/pnpm.md#commands-daodan-runs)), at every version | [Issue 12337](https://github.com/pnpm/pnpm/issues/12337), fixed in [11.28.1](https://github.com/pnpm/pnpm/releases/tag/v11.28.1) | 22 December 2026, on 11.0.0 to 12.30.1 | No project of the corpus pins a version of the range |
| npm 12 and later | `npm-shrinkwrap.json`: npm [no longer reads or writes it](https://github.com/npm/cli/blob/v12.2.3/docs/lib/content/configuring-npm/package-lock-json.md), and `npm ci` stops in a folder that has no other lockfile. Measured on a synthetic project with 12.2.3 and 11.21.3 | A folder with the file and no npm of its own, neither declared nor brought by a declared Node, gets npm below 12 (`NPM_LINES` in `daodan/core/preparation/node.py`). For one that asks for npm 12 Daodan reads `package-lock.json`. The gap `lock_format_unsupported` appears when that file is missing | A choice of npm 12 | 2 January 2027: 12.2.3 is the latest release | Never expected. Remove the line when npm 11 no longer installs on the supported Nodes |
| npm 12.2.3 (`@npmcli/arborist` 10.0.5) | No published function says which request an `overrides` rule changed without reading the folder and bringing the installer. Two rules that lead a package back to itself can end npm with a full stack, and an edge can keep an old error after its rule changed. While it reads the manifest of a workspace member npm hides such an error, and its answer then changes with the size of the stack | Mercury builds npm's tree from the text of the lockfile with Arborist's internal classes, asks each edge again (`satisfiedBy`), and gives a full stack the gap of a refused field, also in a member ([`npmTree.ts`](../mercury/src/rules/spec/nodejs/npmTree.ts)) | [`override-set.js`](https://github.com/npm/cli/blob/v12.2.3/workspaces/arborist/lib/override-set.js) and [`edge.js`](https://github.com/npm/cli/blob/v12.2.3/workspaces/arborist/lib/edge.js), an issue to open with the owner's go-ahead | 2 January 2027 | npm publishes the relation without a folder |
| pnpm lockfile 9.0 | The request of an installed package that an override changed is not recorded, so a rule with a range cannot be tied to a transitive package | The gap `override_unresolved` names the file and `pnpm why` ([table](#node-override-selectors)) | `createVersionsOverrider` in [`@pnpm/hooks.read-package-hook`](https://www.npmjs.com/package/@pnpm/hooks.read-package-hook) | 2 January 2027: pnpm 12.31.0 | The lockfile holds the original request |
| pnpm 13 | It writes the format 13.0, a JSON document with `projects` in place of `importers` (read on 2 January 2027 in the lockfile of pnpm's own repository, at `13.0.0-alpha.1`). No reader here knows it. OSV-SCALIBR takes it for 9.0 and says `prod` of every package | The releases stay without their groups, beside the gap `lock_format_unsupported` | Not out yet | 2 January 2027 | pnpm 13 is released and Mercury's reader of `pnpm-lock.yaml` knows the format |
| pnpm 10 and later | A lockfile in format 6.0, which pnpm 8 wrote by default: the restore ends with `ERR_PNPM_BROKEN_LOCKFILE`. Measured on Next Subscriptions with 12.31.0, whose Next.js was not installed | A folder that declares no pnpm gets pnpm 9, the last that installs the format, and its lockfile is not written (`PNPM_LINES` in `daodan/core/preparation/node.py`, [ADR](adr/2026-12-26-let-the-lockfile-format-bound-an-undeclared-pnpm.md)). Formats 5.x and 6.1 stay a restore gap | The [changelog of 10.0.0](https://github.com/pnpm/pnpm/blob/v10.0.0/pnpm/CHANGELOG.md) removes the conversion on purpose and names pnpm 9 for it. pnpm [no longer supports](https://github.com/pnpm/pnpm/security/policy) the 9 line, whose last release is 9.15.9, of March 2025 | 26 December 2026: 12.31.0 is the latest release | Never expected. Check each major release for a format it drops: format 9.0 would be the next line |
| py-tree-sitter 0.26.0 | `Point.row` and `Point.column` give back the number that the tuple holds without a reference of its own (`PyTuple_GetItem`). Each read frees a number above 256, and the process ends later with a segmentation fault | Daodan reads the point by index (`node.start_point[0]`). Three benchmarks still read the attribute: `benchmarks/box-context/score.py`, `benchmarks/stack-coverage/audit.py` and `benchmarks/start-discovery/trees.py` | [`point_get_row` in 0.26.1](https://github.com/tree-sitter/py-tree-sitter/blob/v0.26.1/tree_sitter/binding/point.c), released on 9 November 2026 | 2 January 2027 | The pin is 0.26.1 or later in `pyproject.toml`, `daodan/core/requirements.txt` and `uv.lock`. The [test](../tests/test_findings_ci.py) stays |
| dockerfile-ast 0.7.1 | It reads any text as a Dockerfile, a guide or the imports of a program too. `getExpandedArguments()` leaves `${NAME:-word}` as written, does not expand a default that names another argument, and writes the value where `${NAME:+word}` asks for the word. A variable ends at the first brace, so the word of `${X:-${Y}}` is cut. The flags of a `COPY` and a `RUN` end at any space, also inside quotes, an option keeps the quote in its name, and `Copy.getFromFlag()` gives nothing when the `COPY` has a second flag, such as `--link` | [`dockerfile.ts`](../mercury/src/rules/spec/docker/dockerfile.ts) asks BuildKit's rule of what is a Dockerfile, gives the arguments their values in the order of the file, and reads the flags with the library's own words of an `ARG`, which know quotes. It reads the innermost variable whole, so `${X:-${Y}}` is read from the inside out. The forms of the shell stay without a version on a fast scan, and BuildKit gives it in the container | [`copy.ts`](https://github.com/rcjsuen/dockerfile-ast/blob/v0.7.1/src/instructions/copy.ts), [`instruction.ts`](https://github.com/rcjsuen/dockerfile-ast/blob/v0.7.1/src/instruction.ts) and BuildKit's [`envVarTest`](https://github.com/moby/buildkit/blob/v0.35.1/frontend/dockerfile/shell/envVarTest), [`parse.go`](https://github.com/moby/buildkit/blob/v0.35.1/frontend/dockerfile/instructions/parse.go) and [`split_command.go`](https://github.com/moby/buildkit/blob/v0.35.1/frontend/dockerfile/parser/split_command.go) | 2 January 2027 | The library refuses what BuildKit refuses and expands the arguments as BuildKit does |
| EarthBuild 0.8.20 | No other program can use its parser: the Go package is `internal/earthfile`, and the command that prints the tree, `earth debug ast`, is hidden and has no documented form. Earthly 0.8.16, which is no longer maintained, is the same | The host reads an `Earthfile` with the tree-sitter grammar of the pack (`mercury_manifests._images`). A file the grammar refuses is a gap | [The command](https://github.com/EarthBuild/earthbuild/blob/v0.8.20/cmd/earth/subcmd/debug_cmds.go) | 2 January 2027 | EarthBuild publishes its parser, or a documented command that prints the images |
| Mercury's file dictionary | Two names are known and nothing reads them: `*.sqlproj` (SQL Server projects) and `pixi.toml`. From `*.tofu` (OpenTofu) Daodan takes only `required_version`. **Example.** The shop describes its servers in `main.tofu`. The map can show the Terraform version the file asks for, and not the Terraform technology, which the same text in `main.tf` shows | No reader is added without a case to prove it. [`readerInputs.test.ts`](../mercury/src/readerInputs.test.ts) compares the names of each manager that has a reader with the ones its reader opens, and lists the managers without one. A manager without any reader is a candidate as a whole | Formats of OpenTofu, MSBuild and pixi | 2 January 2027 | A reader opens the name, and the test refuses the reason that is left |
| Renovate 44.239.1, historical | Its Poetry reader could hide PEP 621 `requires-python`. | Mercury reads both TOML fields directly. See the [declaration tests](../tests/test_codebase_map_premap.py). |
| npm query (the npm bundled with Node) | npm cannot resolve another manager's workspace protocol. | [Use the selected manager](reference/build-tools/families/node.md#model-step-4) and retain a gap for unresolved links. | Keep the local declaration even if the manager fails. | 21 December 2026 | Read the workspace graph with the project's manager. |
| npm pack (10.9.4 to 12.2.3) | The files of a bundled package depend on when `npm pack` runs. Right after `npm ci` npm trusts `node_modules/.package-lock.json`, which has no `files` list, and packs what the package excludes. After anything writes in `node_modules` it reads each `package.json` and leaves those files out. Measured on Mercury: 1,649 files against 1,625 | [`verify-package.mjs`](../mercury/benchmarks/verify-package.mjs) removes that file before packing, so npm always reads the folders. The same commit then gives the same SHA-256 before and after the tests | `pacote` calls `loadActual()` without `forceActual` ([issue 1689](https://github.com/npm/cli/issues/1689), and the same remedy in [lerna-lite 1469](https://github.com/lerna-lite/lerna-lite/pull/1469)) | 2 January 2027: measured on 10.9.4 and 10.9.9, same code in 12.2.3, the latest release | An npm release packs the same files in both cases |
| Next.js < 16.5.0 | The number of build processes follows `os.cpus()`, the CPUs of the machine, not those given to the step (`experimental.cpus` in `dist/server/config-shared.js`): 19 processes in 10 GB for the chakra-ui site, killed by the kernel (measured 10 December 2026, Modal run `48664368662`, in [`benchmarks/module-runtime`](../benchmarks/module-runtime/README.md)) | A version rule of the Node specialist (`VERSION_RULES` in `daodan/core/preparation/node.py`): for a module whose `next` is in that range the step sets `CIRCLE_NODE_TOTAL` to the CPUs given plus one, the variable the same file reads before `os.cpus()` ([ADR](adr/2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md)) | Fixed upstream: from 16.5.0 Next.js counts `os.availableParallelism()`. No issue of ours | 11 December 2026: read the published packages 14.0.0, 15.0.0, 16.0.0, 16.4.6 (`os.cpus()`), 16.5.0 and 16.5.1 (`availableParallelism`) | Never: the range is closed and holds for projects pinned to those versions. The check is that a new major does not go back to `os.cpus()` |
| Secretlint 14.1.0 | The private key rule does not read a PEM key encoded in base64, as a Kubernetes `Secret` holds it (`bank-of-anthos`) | The engine that masks decodes each run of base64 and reads the decoded text with the same rules, as gitleaks, Betterleaks, Kingfisher and TruffleHog do (`decode` in `daodan/secrets/engine.py`, `tests/test_secrets_adversarial.py`); measured in [`benchmarks/secret-detection`](../benchmarks/secret-detection/README.md) | An issue to open (rule 1 of the benchmark) | 17 December 2026: v14.1.0 is the latest release | A release reads the base64 block; the decoding stays, for every other rule's secret in base64 |
| Secretlint 14.1.0 | The GitLab rule misses a token right after an escaped line break (`"…\nglpat-…"`, `atuin`): its lookbehind `(?<!\p{L})` reads the `n` as a letter | Masked by Betterleaks's `gitlab-pat` (2.0.3, unchanged since 1.10.1), which has no lookbehind (`tests/test_secrets_catalog.py`) | An issue to open (rule 1 of the benchmark) | 15 December 2026: v14.1.0 is the latest release | A release finds the token there: Daodan moves to it |
| Betterleaks 2.0.3 | `flyio-access-token` reads a Fly.io token only with its `FlyV1 ` prefix, as `fly tokens create` writes it ([Fly.io](https://fly.io/docs/security/tokens/)); a bare `fm2_` or `fo1_` token, which `flyctl -t` also takes, is not masked. gitleaks 8.30.1's rule reads it, but also masks its own placeholder negative (`fo1_` and a run of `x`) | Gitleaks's rule is taken beside it under `flyio.access-token` (rule 31 of the benchmark: its placeholder negative is no harm, the owner's choice of 17 December 2026) | An issue to open | 17 December 2026: v2.0.3 is the latest release and still requires `FlyV1` | A Betterleaks release reads the bare forms |
| Betterleaks 2.0.3, gitleaks 8.30.1 | Their generators close every token with `secretSuffix` (Betterleaks's `internal/rulebuilder/regex.go`, gitleaks's `cmd/generate/config/utils/generate.go`): a quote, a space, `;`, an escaped line break or the end (and `)` in Betterleaks since 2.0). A token followed by `<` (a property list, XML, Android strings: `kotlinconf`'s `GoogleService-Info.plist`), `&` (a URL query), `,`, `]`, `}` or `>` is not masked: 316 variants of the 1.10.1 catalog in the adversarial oracle | `patterns.engine_rule` widens the suffix to `<>&,)]}` and `:[{#@` in the unique-token form (`\b(` and the secret), 150 Betterleaks rules; the name-bound form keeps it, since `,` is one of its assignments and its value has no prefix (rules 25, 26 and 41 of [the benchmark](../benchmarks/secret-detection/README.md#where-a-token-ends-17-december-2026), `SUFFIXES` and `test_every_generated_token_ends_at_markup`). `\|` and `(` stay out: Vault's legacy `s.` token then reads a property or a method call of a minified bundle (8 `not_secret` in two Yarn releases); `!?*%$^`, a backslash and a no-break space are not measured. `gcp.api-key` also runs Titus's `np.google.5` | A pull request to open: `secretSuffix` ends a unique token at `<>&,)]}:[{#@` | 17 December 2026: Betterleaks v2.0.3 adds `)` alone | A release ends the token there: `SUFFIXES` is emptied, and `np.google.5` stays only if it still masks a key Betterleaks misses |
| Betterleaks 1.10.1 and 2.0.3, gitleaks 8.30.1 | A fixed-length token rule (`ghp_` and 36 characters, `glpat-` and 20: 20 formats of the adversarial oracle) has no end: in a longer run of its alphabet it masks the token's length and leaves the rest in clear (40 of 52 characters). On the corpora: one digit after a GitHub placeholder of `atuin`, and 9 characters of Azurite's public emulator key after an Azure storage key rule's 86 | Declared gap (rule 44 of [the benchmark](../benchmarks/secret-detection/README.md#placeholders-tails-extents-and-public-values-17-december-2026)): an end boundary would leave a token followed by a letter or a digit wholly in clear (`FIXED_LENGTH` in `tests/test_secrets_adversarial.py`) | An issue to open: take the whole run of the token's alphabet, which a masker hides whole | 17 December 2026: v2.0.3 and v8.30.1 are the latest releases | A release takes the whole run |
| Secretlint 14.1.0 (`database-connection-string`) | The URI runs to the next whitespace: a closing quote, `,`, `]` or `}` after it is masked with it, in 26 of the rule's 190 findings on the 80 corpus projects (6 of 21 on the extra corpus) | Parity: Daodan's port masks the same text (rule 45 of [the benchmark](../benchmarks/secret-detection/README.md#placeholders-tails-extents-and-public-values-17-december-2026), `OVER_URI` in `tests/test_secrets_adversarial.py`) | An issue to open: end the URI at a character RFC 3986 does not allow in it (`"`, `<`, `>`, `\`, `^`, `` ` ``, `{`, `\|`, `}`) | 17 December 2026: v14.1.0 is the latest release | A release ends the URI there |
| Betterleaks 1.10.1 and 2.0.3 (`jwt`) | The class of the payload and the signature holds `\`, so the backslash of an escaped closing quote (`\"` in a JSON string held in another string) is masked with the token; none of the rule's 31 findings on the corpora ends in one | Parity (rule 45 of [the benchmark](../benchmarks/secret-detection/README.md#placeholders-tails-extents-and-public-values-17-december-2026), `OVER_ESCAPE` in `tests/test_secrets_adversarial.py`) | An issue to open: take `\` out of the class, since a JWT is base64url (RFC 7515) | 17 December 2026: v2.0.3 is the latest release | A release leaves the backslash out |
| Betterleaks 2.0.3, gitleaks 8.30.1 | `aws-amazon-bedrock-api-key-short-lived` matches only the fixed prefix `bedrock-api-key-YmVkcm9jay5hbWF6b25hd3MuY29t`: enough to report a key, but the mask stops after 44 characters and leaves the presigned URL and its signature readable | Daodan's own `aws-bedrock-short-lived-api-key` takes the whole key as [AWS's token generator](https://github.com/aws/aws-bedrock-token-generator-python/blob/228eec2bfcf209d53dc776c902e00d9e6548e508/aws_bedrock_token_generator/token_generator.py) writes it (`tests/test_secrets_own_rules.py`) | An issue to open: take the base64 after the prefix | 17 December 2026: gitleaks 8.30.1 is the latest release; Betterleaks v2.0.3 (16 December) is, and its rule still reads only the prefix | Both rules take the whole key: Daodan drops its own rule |
| Titus 1.3.1 (`np.mapbox.2`) | The token's alphabet lacks `_`. Mapbox tokens are base64url (the sample `pk.eyJ…In0.sbihZCZJ56-fsFNKHXF8YQ` of the [Tokens API](https://docs.mapbox.com/api/accounts/tokens/) holds its `-`): a secret `sk.` token with `_` is not masked, 9 to 11 of 20 generated tokens in the review's coverage matrix | Masked by Betterleaks 2.0.3's `mapbox-secret-token`, which reads a token of Mapbox's own shape in base64url (`sk.eyJ1Ijoi…`, a 16-byte signature: 22 characters ending in `A`, `Q`, `g` or `w`) wherever it is (`test_a_mapbox_secret_token_with_an_underscore_is_masked_whole` in `tests/test_secrets_catalog.py`); a token of another shape with `_` stays readable | An issue to open: `[a-z0-9_\-+/=]` | 17 December 2026: v1.3.1 is the latest release; Betterleaks v2.0.3 reads `_` | A release reads `_`: Daodan moves to it |
| Betterleaks 2.0.3 (`box-api-access-token`) | No boundary before `box`: any name ending in `box` (TypeBox, Mapbox, CodeSandbox, NetBox, Dropbox, `BRAINTREE_SANDBOX_PRIVATE_KEY`, a Vue identifier after `Inbox,` in one project of the review's extra corpus) and a Vagrant `config.vm.box_download_checksum` takes the Box label. The rule also masks a public `BOX_CLIENT_ID`, which has a token's shape, and does not read Box's own JSON configuration (`clientSecret` under `boxAppSettings`, `developerToken`), whose names hold no `box` | Declared gap, held by the strict xfail `test_a_name_that_only_ends_in_box_is_not_box` (`tests/test_secrets_catalog.py`). The client ID stays masked: a public value in a token's shape hides no text a reader of Daodan uses (rule 36). An override cannot add a boundary, and a rule of Daodan's own needs a Box token seen in 2 projects (rule 11), none of 105 holds one; hits read as diagnostics ([stack coverage](../benchmarks/secret-detection/README.md#follow-up-on-named-configuration-settings)) | An issue to open: a word boundary or `_` before `box`, as the rule for `dropbox` writes it; measured by rule 34 of [the benchmark](../benchmarks/secret-detection/README.md#provider-formats-of-the-review-17-december-2026), it loses no Box token and drops the `Inbox,` mask and 6 of the 7 names (a `.` stays a boundary) | 17 December 2026: v2.0.3 (16 December) is the latest release and still has no boundary | A release bounds the keyword: Daodan moves to it |
| Titus 1.3.1 (`kingfisher.dotnet.connstring.1`) | The password class stops at `$`, `%`, `*` and `{`: an ADO.NET or ODBC password holding one is masked only up to it, and the rest stays readable. It also takes Python keyword arguments (`server=…, password=…`) for a connection string: 2 `not_secret` of the review's extra corpus | Daodan's own `connection-string-password` takes its place (rules 35 and 37 of [the benchmark](../benchmarks/secret-detection/README.md#provider-formats-of-the-review-17-december-2026)): a `Password` or `Pwd` pair after a `;`, within Titus's 200 characters of a `Data Source` or `Server` value and after any number of pairs, the value whole to the `;`, quote or space that ends it. A value that starts with a letter or a digit is taken past `$`, `%`, `*` and `{`; one that starts with another character and holds one of them among its first four characters is left, as Titus's rule leaves it: there a reference or a template opens (`$env:…`, `%…%`, `#{…}`, `<%=…%>`, `[[${…}]]`, `tests/test_secrets_own_rules.py`). It leaves what Titus's rule left (more than 200 characters before the password, a pair on a line of its own, a password before the server, Npgsql's `Host=`, a quoted value, the words after a space in a value) and, unlike it, pairs separated by a space or a comma (strict xfails of `test_what_the_connection_string_reader_leaves`) and a keyword that only ends in `Server` or `Password` (`ProxyServer=`, one of Kingfisher's negative examples, and `NewPassword=`). `PWD={…}` is read by Kingfisher's `connection-string.password.odbc-braced` | An issue to open: read the value to `;` or the closing quote, as [the connection string syntax](https://learn.microsoft.com/en-us/dotnet/framework/data/adonet/connection-string-syntax) writes it, and only in `;` pairs | 17 December 2026: v1.3.1 is the latest release | A release reads the whole value and only connection strings: Daodan drops its own rule and moves to it |
| Betterleaks 2.0.3 (`curl-auth-header`, `ibm-cloud-user-api-key`) | Each rule leaves a value to its filter, which the engine does not run (the owner's choice of 16 December, rule 22 of the benchmark): `curl-auth-header`, which since 2.0 also reads a header without quotes, would mask the scheme `AWS4-HMAC-SHA256`, and `ibm-cloud-user-api-key`, whose value since 2.0 also ends at `)`, a macro argument after `,` (`USB_DEVICE_ID_IBM_…`), both Betterleaks's own negative examples | Both under `except` (rule 27 of the benchmark): Gitleaks's `curl-auth-header` keeps the quoted headers and Titus's `kingfisher.ibm.1` the IBM Cloud key where `ibm`, `ibmcloud` or `bx` starts a word and `key`, `token`, `secret`, `access` or `private` follows. A curl header without quotes is not masked (8 of Betterleaks's examples, none on the corpus), nor an IBM Cloud key after a name 1.10.1's rule read and Titus's does not (`APP_IBM_API_KEY=`, `export TF_VAR_ibmcloud_api_key=`; the 85 of 150 values sampled from 1.10.1's rule that the rule itself finds, all lost: rule 29 of the benchmark; strict `xfail`s in `tests/test_secrets_catalog.py`) | None upstream: the filters are there | 18 December 2026: v2.0.3 is the latest release | The owner runs those filters, or a release reads the values without them, or the owner takes `ibm-cloud-user-api-key` back at the cost of its negative example (rule 29) |
| gitleaks 8.30.1 (`adobe-client-id`, `lob-pub-api-key`) | Its generator closes a token at a quote without the backslash Betterleaks's takes before it (`` \\?['"`] ``): a value followed by an escaped quote, a string inside a string, is not masked. Since Betterleaks 2.0 dropped both rules (Lob's key is a public one upstream), Gitleaks's hold the identities: 6 and 14 of 150 values sampled from Betterleaks 1.10.1's rules are lost (rule 29 of the benchmark) | Declared gap; Titus's `kingfisher.lob.2` would keep Lob's at no cost measured, the owner's choice | An issue to open: `\\?` before the closing quote, as Betterleaks writes it | 18 December 2026: 8.30.1 is the latest release | A release reads the escaped quote, or the owner takes the Titus rule |
| Titus 1.3.1 (`kingfisher.posthog.1`) | It reads `phc_` and exactly 43 characters: a PostHog project key of 44 (`atuin`'s) keeps its last character, and one of 41 or 42 is not masked at all. Betterleaks's rule, which read 41 to 44, is gone since 2.0: upstream lists the key, `phc_` and 41 to 44 characters, among the public ones its generic rule leaves (`rules/generic/filter.go`) | Declared gap (strict `xfail`s in `tests/test_secrets_catalog.py`; rule 29 of the benchmark: 146 of 150 values sampled from 1.10.1's rule lost, 7 in part) | An issue to open: `{41,44}`, as Betterleaks's filter reads the key | 18 December 2026: v1.3.1 is the latest release | A release reads 41 to 44 characters, or the owner retires the identity as a public key |
| Betterleaks 2.0.3 (`cohere-api-token`, `pinecone-api-key`, `endorlabs-api-key`, `endorlabs-api-secret`) | 2.0's grammar reads the provider's name in an assignment more narrowly than 1.10.1: `CO_API_KEY` and `PINECONE_API_KEY` only as whole names (not `CO_API_KEY_PROD=` or `PINECONE_API_KEY_DEV=`), Endor Labs's only with `key` or `secret` after `endor` (not `ENDOR_TOKEN=`). Of 150 values sampled from each of 1.10.1's rules, 30, 129, 73 and 71 are lost (rule 29 of the benchmark) | Declared gap (strict `xfail`s in `tests/test_secrets_catalog.py`); Gitleaks's `cohere-api-token`, under `except` by rule 23, would keep Cohere's at no cost measured, the owner's choice; Pinecone's and Endor Labs's only generic rules, which mask code (rules 8 and 9), and of Endor Labs's sampled values none | An issue to open: a name that goes on after the provider's, and Endor Labs's `endr+` key under any name | 18 December 2026: v2.0.3 is the latest release | A release reads those names: the strict `xfail`s pass, and go |
| Kingfisher 2.22.0 (`connection-string.password.odbc-braced`) | A C# interpolated string's `Pwd={password}` is read as a braced password (its `ignore_if_contains` lists `${`, `$(`, `#{` and `{{`, not a name in braces): one `not_secret` of the review's extra corpus. Titus's `np.odbc.1` is out for the same mask (rule 9) | Kept by rule 36 of [the benchmark](../benchmarks/secret-detection/README.md#provider-formats-of-the-review-17-december-2026): it is the only rule that reads a braced ODBC password (`PWD={…}`, the Stack Analyzer probe) | An issue to open: a name in braces inside an interpolated string (`$"…Pwd={password};"`) is no password | 17 December 2026: v2.22.0 is the pinned release | A release leaves the interpolation: Daodan moves to it |
| Titus 1.3.1 (`kingfisher.jdbc.1`) | The user name of `jdbc:<sub>://user:password@host` ends at the first `:` and the password at the next `@`, and the password may hold `;` and `=`. A SQL Server URL with a port and `user=name@server` among its properties, as Microsoft documents the user of Azure SQL Database ([JDBC driver](https://learn.microsoft.com/en-us/sql/connect/jdbc/connecting-to-an-azure-sql-database)), is masked from `jdbc:` to the server after `@`, the port, database and user name included, also when a placeholder stands after `password=`; the password itself is masked by `kingfisher.jdbc.3` (rule 48) | Declared gap; the case is a reviewed diagnostic of the [stack probes](../benchmarks/secret-detection/README.md#coverage-claims-and-their-proof-18-december-2026) (`known_other_rules`, `known_placeholder_masks`) | An issue to open: keep `;` and `=` out of the authority's user name and password | 18 December 2026: v1.3.1 is the latest release and `main` (46fc9913) has the same expression | A release reads only the authority: Daodan moves to it |
| Secretlint 14.1.0 | The pattern rule finds no keyword in an expression with a scoped flag (`(?i:…)`, `(?-i:…)`): `extractKeywords` (`packages/@secretlint/core/src/helper/extract-keywords.ts`) gives up at «a group with modifiers», though its keywords are matched in any case. Such an entry runs on every file: 27 of Kingfisher's rules keep the secret's case under `i` that way | The catalogues' rules no longer run in the pattern rule: Daodan's engine finds each rule's keywords with the same algorithm (`translate.keywords` in `daodan/secrets/translate.py`, [ADR](adr/2026-12-16-mask-with-one-catalogue-of-pinned-rule-sources-run-in-daodans-own-engine.md)) | A pull request to open: read a group with modifiers as a group | 16 December 2026: v14.1.0 is the latest release | Secretlint leaves Daodan with the port of its own rules, and the row with it |
| Microsoft security-utilities 1.21.0 | Its scanner checks what its expressions only shape (`GetMatchIdAndName` of each class in `src/Microsoft.Security.Utilities.Core/PreciselyClassifiedSecurityKeys/`): an identifiable key's Marvin32 checksum, NuGet's single case, and for `SEC101/200` a provider none of those it names (`LegacyCaskProviderSignatures.cs`). The checksum's seed is also what tells Search's query key from its admin key, and IoT Hub's three keys and API Management's four apart: their expressions are the same | The owner's choice of 16 December runs no filter of a catalogue (rule 22 of the benchmark): a key of the right shape with a wrong checksum, or a NuGet key of mixed case (its negative example), is masked, rule 10's sample key; one expression has one label (a Search admin key is `azure.search-query-key`) (rule 30) | None upstream: the checks are there | 18 December 2026: 1.21.0 (commit `a164cb75`) is the latest package | The owner runs those checks |
| Microsoft security-utilities 1.21.0 (the legacy common annotated patterns that name a provider) | Their group `refine` leaves out the last four characters of a key's long form (88 characters, two and `==`), which `SEC101/200`'s takes: a provider's long-form key has two labels, the provider's on 84 characters and `azure.common-annotated-security-key` on 88, since `prefer_over` drops a label only on the same interval | Declared gap: all 88 characters are masked (the strict `xfail` `test_the_long_form_of_a_providers_key_has_its_providers_label_alone` in `tests/test_secrets_security_utilities.py`; rule 30 of the benchmark) | An issue to open: the optional tail inside `refine`, as `SEC101/200` writes it | 18 December 2026: 1.21.0 (commit `a164cb75`) is the latest package | A release takes the tail in `refine`: the strict `xfail` passes, and goes |
| Titus 1.3.1 (`np.redis.1`) | Its optional user name needs a character before the `:`, and its password class has no `:`: a Redis URL with an empty user (`redis://:…@host`, as redis-py and Celery write it) is not read, the rule's own fourth example included. A literal stands in that form in 3 of the benchmark's 105 projects | Declared gap: Betterleaks's `generic-credential-uri` reads it but stays under `except`, since it masks references split at `${VAR:-default}` (rule 48 of [the benchmark](../benchmarks/secret-detection/README.md#named-settings-beyond-environment-files-18-december-2026), `test_database_urls_left_to_the_owner_or_under_except_are_a_known_gap`) | An issue to open: let the user name be empty (`{0,}`) | 18 December 2026: v1.3.1 is the latest release (the Go module proxy) | A release reads its own example: Daodan runs it there |

**How a row is checked.** Read the state of the pull requests and the notes of the latest release. To know whether a fix
is in the code without trusting the notes: for scip-clang, `LinkageSpecDecl` is absent from the list of unhandled cases
in `indexer/SymbolFormatter.cc`; for scip-dotnet, `ScipDotnet/ScipCSharpSyntaxWalker.cs` has `VisitGenericName` and
reads `CandidateSymbols`, and `ScipDotnet/ScipDocumentIndexer.cs` reads `OriginalDefinition`; for scip-python, `packages/pyright-internal/src/analyzer/types.ts` has
`protocolCompatibility`. For Noir, run the `anything-llm` measurement again with the new release and count the routes
that start with `/api`.

**How Daodan moves to the official release.** scip-clang: raise `VERSION` in `clang.py` to the release with the fix and
remove `EXTERN_C` with its test. scip-dotnet: set `VERSION`, `COMMIT` and the address and hash of `SOURCE` in
`csharp.py` to the official release (`sourcegraph/scip-dotnet`) and delete the fork's branch; if the release holds only
one of the two fixes, the fork restarts from that release with the other alone. In both cases the proof is the
measurement named in the notes below (tinyxml2, eShop): the same numbers without Daodan's fix. It ran on Modal and
waits for its [conversion](backlog.md#8-prove-che-aspettano-la-conversione-da-modal). scip-python: in `python.py` put the
npm package and its `VERSION` back in place of `COMMIT` and `PACKAGE`, and delete the fork's branch. The proof is
`benchmarks/scip-indexing/packages.py`: every case ends as it does with the fork.

## Updating the stack recognizer from Specfy

Daodan owns the [Node package](../mercury/), its [tests](../mercury/src/cli.test.ts) and its
[MIT licence](../mercury/LICENSE). The first import preserves the full history through
[`4b78036b`](https://github.com/acaprino/daodan/commit/4b78036b1189604d7572662242ae41774a66ff9e)
(`1.27.6-daodan.17`). Work in Daodan alone. The product and the tests install the same archive,
`daodan/data/mercury.tgz`, through the [launcher](../daodan/core/stack_analyser.py).

The upstream stays Specfy's official repository: Daodan's copy is a branch of it, and Specfy's commits are
ancestors of the import (`14b97f27` is in this repository's history), so a later Specfy commit merges into
`mercury/` as a normal three-way merge.

**Last upstream review, 30 December 2026.** [Specfy v1.27.6](https://github.com/specfy/stack-analyser/releases/tag/v1.27.6)
(`14b97f27855679ec02bfae28ed8aa2af03704547`) was the base of the import and still the latest release, and
Specfy's `main` pointed at the same commit (`git ls-remote https://github.com/specfy/stack-analyser HEAD`).
There were no newer changes to port. The [D03.2a comparison](../benchmarks/stack-coverage/modules.md)
records the local changes to uv, Compose, MkDocs and Zensical, their evidence and the rollback set.
The [D03.2d comparison](../benchmarks/stack-coverage/build-tools.md) at the same upstream revision
extends pip evidence and adds Xcode, MSBuild, Nix and SwiftPM as distinct tools. The four IDs
are new. Existing IDs and the Specfy MIT attribution are preserved.
The [first D03.2f group](../benchmarks/stack-coverage/recurring-1.md) uses the same upstream
commit on 21 December 2026. Recheck the public exports of the npm package `radix-ui` when
updating the dependency list. Keep the existing identity for FFmpeg from the CNCF Landscape.
For the [second group](../benchmarks/stack-coverage/recurring-2.md) at the same revision,
check the npm, PyPI and crates.io identities, CocoaPods Core's lockfile version field and
both Google Fonts CSS endpoints on each update. Retain the controls for adjacent manifests,
unrelated HTTP clients and preconnect hints when replacing local rules with upstream support.

For [groups 3–8](../benchmarks/stack-coverage/recurring-rest.md), HEAD and v1.27.6 still pointed
to `14b97f27855679ec02bfae28ed8aa2af03704547` on 21 December 2026. Preserve the package,
configuration and host distinctions and the ten `catalogueOnly` identifiers. Recheck the
bundled Xcode and Java properties parsers, license files and the packed CLI on each update.

1. **Compare Specfy releases and `main`** on each [new release](https://github.com/specfy/stack-analyser/releases) and
   at least monthly. In [Compare](https://github.com/specfy/stack-analyser/compare) choose the last reviewed
   upstream commit as the base and the new upstream tag as the target, then `main` as the target: an unreleased
   fix on `main` is read too, and taken only once a release contains it unless the register above says otherwise.
   Review the rules, manifest readers, CLI, dependencies, tests and licence. Record the date, tag, commit of
   `main` and changes taken or skipped here. From the Daodan root the same list is

   ```sh
   git fetch https://github.com/specfy/stack-analyser main
   git log --oneline <last reviewed commit>..FETCH_HEAD
   ```
2. **Port the relevant changes and their tests** under `mercury/`. Keep the [Step 3 contract](architecture/steps/03-recognize-stack.md)
   and the [source notices](../daodan/data/REGISTRY-NOTICES.md). The module reports declarations with their
   sites. [Daodan's version engine](../daodan/core/versions.py) interprets them. Retire a local rule only
   when the corresponding case above passes without it. For a runtime change, increment the module version
   in `package.json` and `package-lock.json` together.
3. **Build in GitHub Actions** on a short branch from `develop` with a pull request into `develop`. The owner or the
   session that started the `stack-catalog` agent pushes the branch and opens the pull request from the commits the
   agent hands over (`AGENTS.md`, «Agenti locali per i cataloghi»).
   [Stack Analyzer](../.github/workflows/mercury.yml) runs Vitest and checks the packed CLI offline.
   It uploads the `mercury` artifact before comparing it with the shipped runtime, `node_modules` included. If the
   CLI changed, expect the comparison to fail until the next step. Use only a reviewed build with all prior checks green.
4. **Update the archive and pins in the same pull request.** Download `mercury.tgz` from that artifact,
   verify its SHA-256 against the job log and replace `daodan/data/mercury.tgz`. Never ship an archive packed
   elsewhere, even from the same commit. Set `VERSION` and
   `SHA256` in `daodan/core/stack_analyser.py`. Write the scanner's part of the register of step 1 again with
   `python -m daodan formats criteria --catalogue inventory.json`, the file beside the archive in the artifact.
   Regenerate the registry and `viewer/pipeline/data.ts` from
   the Daodan root in a cloud session or with the [manual inventory and refresh inputs](reference/service-registry.md#refreshing-the-registry).
   Review the resulting catalogue and include the generated page.

   ```sh
   python -m daodan.core.registry_build build --out daodan/data/service-registry.json
   python -m daodan.core.registry_build check daodan/data/service-registry.json
   python -m daodan.core.pipeline_tree build
   ```

5. **Verify the final revision.** Require the runtime comparison to pass. Then, in a cloud session, run
   `python -B -m pytest <files> -q` with the following files. Give `DAODAN_STACK_ANALYSER` the path that
   `python -B -c "from daodan.core.stack_analyser import cli; print(cli())"` prints: without it the tests of the
   real recognition are skipped. The proof of a fresh install and its isolation ran only on Modal and waits for its
   [conversion](backlog.md#8-prove-che-aspettano-la-conversione-da-modal). Record the runs and update the affected rows
   above. Roll back the module, archive, pins and generated files together if needed.

   ```text
   tests/test_daodan_package.py tests/test_file_criteria.py tests/test_codebase_map_stack_recognition.py tests/test_stack_package_declarations.py tests/test_codebase_map_service_registry.py tests/test_codebase_map_pipeline_tree.py tests/test_versions.py tests/test_resolved_dependency_view.py tests/test_security.py
   ```

The separate repository and its releases were removed on 15 December 2026.
[Daodan v0.0.1](https://github.com/acaprino/daodan/blob/v0.0.1/daodan/core/stack_analyser.py) and
[v0.0.3](https://github.com/acaprino/daodan/blob/v0.0.3/daodan/core/stack_analyser.py) can no longer download
the recognizer on first use. For a fresh installation, use a Daodan build that includes `daodan/data/mercury.tgz`.

## Updating the lockfile readers from OSV-SCALIBR

[OSV-SCALIBR](https://github.com/google/osv-scalibr) (Apache-2.0) is the second source of Mercury. Daodan compiles
25 of its readers without changing them: the [Go module](../mercury/scalibr/go.mod) pins the revision, and
[`main.go`](../mercury/scalibr/main.go) names the readers and corrects the cases of the register above. The [upstream
matrix](../mercury/upstream/README.md#review-an-update) pins the same revision, and its comparison refuses any other.

**Last upstream review, 31 December 2026.** The latest release was
[v0.5.4](https://github.com/google/osv-scalibr/releases/tag/v0.5.4) (`249c1139e7460666f74ef942ced01eb9d522f382`). Daodan
is on `main` at `51620443f66a4a5d7fba18d97c7e513e10586fec`, for the pnpm reader. It moves to the first release that has
`collectDevOnlyPackages`, and from then on follows releases only.

**Check of 2 January 2027.** v0.5.4 is still the latest release, and `main` is still at the compiled revision. The
comparison had watched another one, `49ec7913b240`, which OSV-Scanner 2.8.1 uses. The 194 reader folders are the same in
both. Two of the 22 other packages that Mercury links differ, `binary/proto/scan_result_go_proto` and
`extractor/standalone/windows/common/metadata`, and neither opens a lockfile. The pin is now the compiled revision.
Building `scalibr/` again with Go 1.27.5 gives the shipped bytes. Nothing was taken.

1. **Compare the releases and `main`** at each [new release](https://github.com/google/osv-scalibr/releases) and at least
   monthly, from the last reviewed commit. In `extractor/filesystem/language/` look for new lockfile readers, new groups
   and the cases of the register above. Record the date, the tag, the commit of `main` and what was taken or skipped here.

   ```sh
   git fetch https://github.com/google/osv-scalibr main
   git log --oneline <last reviewed commit>..FETCH_HEAD -- extractor/filesystem/language
   ```

   Read again the source that [`lockfileFormats.ts`](../mercury/src/lockfileFormats.ts) names beside each format
   ([table](#versions-of-each-format)). Add a version when a reader here reads it, with a sample of it in
   `lockfiles.test.ts`.
2. **Take the revision.** Change it in `go.mod` and `go.sum` (`go get github.com/google/osv-scalibr@<tag>`, then
   `go mod tidy`). Write the same revision, with the digest of its archive, in
   [`sources.json`](../mercury/upstream/sources.json), and record the new fingerprints with
   [`refresh.py --write`](../mercury/upstream/README.md#review-an-update). For a new reader add its constructor to
   `main.go`, its file name to [`lockfiles.ts`](../mercury/src/lockfiles.ts) and a sample to its test, which fails for a
   name without one. Add the name to `LOCKFILES` in [`stack_recognition.py`](../daodan/core/stack_recognition.py) and, when the file can answer
   the requests of a manifest, to `ANSWERS` in [`inventory.py`](../daodan/security/inventory.py). A new type of package
   needs its namespace in [`ecosystems.py`](../daodan/core/ecosystems.py) and its row in the
   [coverage plan](plans/copertura-dipendenze.md). Drop a correction from `main.go` or `lockfiles.ts` when its test passes
   without it.
3. **Check the licences.** [`build.sh`](../mercury/scalibr/build.sh) fails for a linked Go module without a licence
   and writes all of them in `LICENSES.txt`, which the archive ships. Read the ones that are new: only permissive licences
   enter.
4. **Build, ship and verify** with steps 3 to 5 of the [protocol above](#updating-the-stack-recognizer-from-specfy): the
   workflow compiles the readers before the tests and compares the shipped `scalibr/` folder with the one it built.
5. **Compare on real projects.** `gh workflow run mercury.yml --ref develop -f folders=all` reads the lockfiles of
   the 254 pinned projects. Compare its counts with the
   [last ones](../benchmarks/stack-coverage/README.md#releases-of-the-lockfiles) and explain each difference. Then update
   both tables, there and [here](#lockfile-readers).

## Maintaining the Daodan secret catalog

The [secret-catalog agent](../.claude/agents/secret-catalog.md) follows the
[shared maintenance procedure](../daodan/secrets/README.md#maintenance) for every source and custom rule.
Source-specific notes below supplement it. Every admitted origin needs an explicit identity. Record
reviewed upstream revisions separately from changes to the runtime catalog.

**17 December 2026, named settings.** The [Stack Analyzer review](../benchmarks/secret-detection/README.md#follow-up-on-named-configuration-settings)
measured 114 misses across named settings and file contexts. Daodan added 26 scoped variants,
including eight extensions to existing identities. No source pins or upstream exclusions changed.
Review the exact ranges again when a supplier adds support. A supplier match on the same text under
a different variable or path does not replace the scoped variant. Retire a local origin only after
the replacement passes its cases, including placeholders and adjacent settings. Roll back the
register, generated file, local checks and benchmark expectations together.

**17 December 2026, attribution and additional formats.** Keep the Titus `kingfisher.paystack.1`
exclusion. Its bare token pattern also fits Stripe. Daodan uses an explicit
[Paystack](https://paystack.com/docs/api/authentication/) setting. Review that context and the
Clerk, WorkOS and Magic variants against Stripe on each refresh. Check the Upstash Kafka password
against the Redis matcher and the Yandex API key against the X matcher. The
[`prefer_over` policy](../daodan/secrets/README.md#intake) only affects identical spans.
Inspect both origins before retiring a preference. Preserve the Browserbase placeholder regression
when revisiting Kingfisher's filter. New settings, HTTP headers and the mnemonic shape are original
patterns. The [matrix](../benchmarks/secret-detection/README.md#attribution-and-remaining-technologies)
tracks the credential forms and open evidence. Source versions and exclusions stayed fixed.

**18 December 2026, named settings beyond environment files.** Each `dotenv` pattern also reads its names in YAML
through two variants, `<id>#yaml` and `<id>#yaml-item`, which `READERS["daodan"]` adds at build time: a pattern added
or retired brings or takes both refs in its identity and its overrides
(`test_every_named_setting_brings_its_yaml_forms_with_its_identity_and_overrides`). `MARIADB_ROOT_PASSWORD`,
`MARIADB_PASSWORD` and `MYSQL_PASSWORD` joined `dotenv-password-env`, and Daodan's `sqlalchemy-url-password` reads
SQLAlchemy's `dialect+driver://` URL, under rule 49 of the
[benchmark](../benchmarks/secret-detection/README.md#named-settings-beyond-environment-files-18-december-2026).
Titus's `kingfisher.jdbc.3` left `except` with `take: password` (rule 48); `kingfisher.jdbc.2` stays there for the
owner and Betterleaks's `generic-credential-uri` for its harm. Source versions stayed fixed.

## Following Gitleaks upstream

On each release and monthly compare [Gitleaks](https://github.com/gitleaks/gitleaks) tags and HEAD,
especially `config/gitleaks.toml`, the capture policy and license. Update `GITLEAKS` and
`SOURCES["gitleaks"]` together. Review matching IDs against Betterleaks. Compare actual matchers,
keyword selection, paths and masks before adding an origin to `identities`. Reassess divergent candidates
from the Actions intake report on the benchmark. Keep the second-opinion tool pin in `measure.py` aligned.

**Comparison of the 155, 17 December 2026.** v8.30.1 is still the latest tag and `master` (`5f6ec56c`) has the same
`config/gitleaks.toml`; MIT. Each pending rule was compared with the variants Daodan ships: the expression and
keywords, a containment check (150 values generated from the Gitleaks expression with `hypothesis.from_regex`), Gitleaks's
own `tps` and `fps`, and the 80 corpus projects. 135 rules mask nothing the catalog leaves; 127 of them differ from
their Betterleaks counterpart only by a narrower suffix and a lazy prefix. Taken: `authress-service-client-access-key`,
whose value ends at its delimiter, where Betterleaks's ends at `\b` and leaves a trailing `=` or `-` unmasked.
The other 154 are under `except` with their reasons: harm on the corpus or on the negatives (`vault-service-token`,
`flyio-access-token` on its own `fo1_` placeholder, `sourcegraph-access-token` on commit hashes), a public identifier
(Twilio's `SK` SID, Alibaba's AccessKey ID, Etsy's keystring alone), a shape the provider does not document
(`codecov-access-token`, `atlassian-api-token`), or nothing that the catalog misses. No candidate is pending. Decision
rule 23 of the [benchmark](../benchmarks/secret-detection/README.md#pending-rules-and-exclusions-17-december-2026)
records the test. Later the same day rule 31 took `flyio-access-token` (its `fo1_` placeholder is no harm, the owner's
choice), and rule 27, which moved Betterleaks to 2.0.3, took `adobe-client-id` and `lob-pub-api-key`, whose
Betterleaks rules 2.0 dropped (below): 151 stay under `except`.

**Initial intake on 17 December 2026.** The pinned v8.30.1 TOML supplies 222 candidates. Of those, 62 share
an approved matcher, 155 await comparison, four have measured exclusions and one is path-only.
TruffleHog contributes detector-level evidence through the benchmark with verification disabled.
Use provider documentation and synthetic cases for any independent implementation.

## Following Secretlint upstream

Daodan reads Secretlint's rules from its npm package `@secretlint/core` at a pinned release (`SOURCES["secretlint"]` in
[`patterns.py`](../daodan/secrets/patterns.py): the version and the tarball's address with its sha256), the
recommended preset and, by id, the rules of the canary preset that [the measure](../benchmarks/secret-detection/README.md)
let in ([`secret-rules.json`](../daodan/secrets/data/secret-rules.json) names them). `daodan.secrets.secretlint` reads
each rule's expressions from `src/builtin/rules/*/index.ts` with tree-sitter, and `checks.py` holds what its `report`
checks, ported; Daodan's engine runs them with the catalogues' rules
([ADR](adr/2026-12-16-mask-with-one-catalogue-of-pinned-rule-sources-run-in-daodans-own-engine.md)). No executable runs: it masked until
16 December 2026. Each ported rule's `index.ts` is pinned by its sha256 (`PORTS` in
[`secretlint.py`](../daodan/secrets/secretlint.py)), so a rule that changes upstream stops `build` until it is ported
again. Since v14 the rules are built into `@secretlint/core`: a new rule enters the canary preset first and the
recommended preset at a major release.

**Upstream review, 17 December 2026.** v14.1.0 is still the latest release on npm, and `main` is still `1ef7689b`.

**Last upstream review, 15 December 2026.** Daodan pinned v14.0.1 and moves to v14.1.0. The latest release is
[v14.1.0](https://github.com/secretlint/secretlint/releases/tag/v14.1.0) (commit `1ef7689b`), and `main` points at
the same commit. Between the two releases the recommended preset is unchanged: ten rules entered the canary preset
(DigitalOcean, Doppler, Nuntiq, Postman, PyPI, Replicate, RubyGems, Sentry, Supabase, Telegram), with tooling and
dependency updates. Taken: the ten rules enter `secret-rules.json` by id, after the measure found no `not_secret` among
their findings on 80 projects.

1. **Compare Secretlint releases and `main`** on each [new release](https://github.com/secretlint/secretlint/releases)
   and at least monthly, from the last reviewed commit (`git log --oneline <commit>..FETCH_HEAD -- packages/@secretlint/core/src/builtin`
   after `git fetch https://github.com/secretlint/secretlint main`). Read what changes in the recommended preset, in
   the canary preset and in each rule's `index.ts`: its expressions and what its `report` checks. Record the date,
   tag, commit and what was taken or skipped here.
2. **Move to a release** by setting `VERSION`, `URL` and `SHA256` in `secretlint.py` from the npm registry
   (`npm view @secretlint/core@<version> dist.tarball dist.integrity`), on a short branch from `develop`. For each
   rule whose `index.ts` changed, port the change (an expression the reader reads, a check in `checks.py`) and set its
   sha256 in `PORTS`. A rule moves from canary into `secret-rules.json` only by its id and only with a measurement on
   the benchmark projects behind it; then `daodan secrets build`.
3. **Verify** the port against the release's own executable on its snapshot inputs and on the corpus
   (`benchmarks/secret-detection/compare_secretlint.py`: the same ranges with the same rules, and no more time), and
   with `tests/test_secrets_secretlint.py`, then update the date above.

## Following Betterleaks upstream

Daodan takes the rules of [Betterleaks](https://github.com/betterleaks/betterleaks) as data: `daodan secrets build`
reads its `config/betterleaks.toml` at a pinned version (`SOURCES["betterleaks"]` in
[`patterns.py`](../daodan/secrets/patterns.py): the version and the file's address with its sha256) and writes every rule RE2 compiles, but those
[`secret-rules.json`](../daodan/secrets/data/secret-rules.json) leaves out with their harm, into
[`secret-patterns.json`](../daodan/data/secret-patterns.json), where Daodan's engine runs them
([ADR](adr/2026-12-16-mask-with-one-catalogue-of-pinned-rule-sources-run-in-daodans-own-engine.md)). It runs no
Betterleaks executable and has no fork. A harm that keeps a rule out is measured by
[the measure](../benchmarks/secret-detection/README.md#the-catalogues-rules-in-daodans-engine). Betterleaks
continues gitleaks (the first source, v8.30.1, which receives security fixes only).

**Last upstream review, 15 December 2026.** The latest release is
[v1.10.1](https://github.com/betterleaks/betterleaks/releases/tag/v1.10.1) (commit `39d5bdcf`). `main`, at
`91147c08`, is the 2.0 line, tagged `v2.0.0-rc.23`: a release candidate with a stricter schema of the catalogue and a
token suffix that also takes `)` (`[\s;)]` in `cmd/generate/config/utils/generate.go`). Not taken until 2.0 is
released.

**Upstream review, 17 December 2026.** 2.0 is released: v2.0.1 (15 December), v2.0.2 and
[v2.0.3](https://github.com/betterleaks/betterleaks/releases/tag/v2.0.3) (16 December), which `main` (`8d9832e8`)
points at; `config/betterleaks.toml` has sha256 `6c675adc…` and the licence is still MIT. Against 1.10.1: 506 rules
instead of 466, 48 added and 8 removed (`adobe-client-id`, `bittrex-secret-key`, `cloudflare-api-key`,
`devcycle-client-sdk-key`, `devcycle-mobile-sdk-key`, `flutterwave-public-key`, `lob-pub-api-key`,
`posthog-project-api-key`); 337 expressions changed, 206 only by `)` in the suffix and 106 by a new assignment form.
Each rule's secret group is now `valueGroup` (`secretGroup` in 1.x), and rules gain `analyze`, `revoke` and `tags`;
the top-level `betterleaksMinVersion` is gone. Not taken: the pin stays at 1.10.1. Since this review each reader
lists the keys it takes and those it knowingly leaves (`RULE_KEYS` in `patterns.py`), and `build` stops at any other
key: read as 1.x, 2.0's `valueGroup` would be skipped and `sonar-api-token` would mask the word before its token,
`azure-app-configuration-connection-string` its endpoint and `discord-webhook-url` its ID. A dry run of the move with
the reader adapted stopped at `missing candidate betterleaks:adobe-client-id`, left the catalog in place, and, once the
mapping was reconciled in a copy (each new rule under an identity of its own), kept every override, `prefer_over`, Daodan rule and placeholder: 40 identities
added, 5 removed, 315 changed. Moving needs the reader to take `valueGroup`, the 40 eligible new rules mapped or
reviewed, the 8 removed ones reconciled and the measure run again.

**Moved to v2.0.3, 17 December 2026.** Tags newer than 1.10.1: `v2.0.0-rc.1` to `v2.0.0-rc.23`, `v2.0.0`, `v2.0.1`,
`v2.0.2` and `v2.0.3` (commit `bc75d2b1`), the newest release. `main`, at `dc012bc9`, is 11 commits ahead and
unreleased (`searchapi-api-key`, two `-identifier` parts, validation for seven rules): not taken. The reader takes
`valueGroup` as the scanner does (`config/rule.go`, `captureSpan` in `scan/spans.go`: the group it names, no value
when that group does not take part, else the first group that matched with some text, else the whole match) and
refuses 1.x's `secretGroup`. Of the 48 rules added, 8 are parts (`skipReport`); of the 40 reported, 30 make 26
identities and 10 are of a credential an identity holds: 7 join it (`cloudflare-api-key.1`, `discord-webhook-url`,
`dropbox-short-lived-api-token.2`, `jina-ai-api-key`, `mapbox-secret-token`, `tavily-api-key`, `zhipu-api-key`) and
`cypress-record-key`, `firecrawl-api-key` and `infura-api-key`, which mask nothing the rest leaves, are under `except`.
So are two changed rules, `curl-auth-header` and `ibm-cloud-user-api-key` (a row above). Of the 8 removed,
`bittrex-secret-key`, `cloudflare-api-key` and `flutterwave-public-key` leave identities that keep other origins;
`adobe-client-id` and `lob-pub-api-key` give way to Gitleaks's rules of the same name and `posthog-project-api-key` to
Titus's `kingfisher.posthog.1` (a row above), which the register had left out because Betterleaks's covered them;
DevCycle's client and mobile SDK keys, with no other origin, are retired. What the move loses against 1.10.1, sampled from every changed rule, is rule 29's result, identity by identity, with the rule that would keep it and its cost. `mapbox-secret-token` reads a token by its
own shape in base64url (`sk.eyJ1Ijoi…`, a signature of 22 characters ending in `A`, `Q`, `g` or `w`): a secret token of
that shape with `_` is masked whatever `np.mapbox.2` reads (`tests/test_secrets_catalog.py`). The measure is rule 27 of
[the benchmark](../benchmarks/secret-detection/README.md#betterleaks-203-and-two-translations-17-december-2026).

1. **Compare Betterleaks releases and `main`** on each [new release](https://github.com/betterleaks/betterleaks/releases)
   and at least monthly. Fetch `config/betterleaks.toml` at the new tag and at `main`, and compare it with the pinned
   one: new rules, removed rules, and changed `regex`, `keywords`, `skipReport` or `filter`, and the catalogue's own
   `filter`, whose placeholders inform the reviewed Daodan policy (`patterns._placeholders` refuses a filter of another
   form: read it and adapt the reader). Also read `config/rule.go` and `captureSpan` in `scan/spans.go`, whose choice
   of the value among the groups the engine follows (`valueGroup`, else the first group that matched with some text,
   else the whole match: `take: "first"` in `daodan/secrets/engine.py`), and the generator's `secretSuffix` in
   `internal/rulebuilder/regex.go` (`patterns.SUFFIXES`). Record the date, tag, commit and what was taken or skipped
   here.
2. **Move to a release** by setting the version, the address and the sha256 of `SOURCES["betterleaks"]` (the sha256
   of the raw `config/betterleaks.toml` at the tag) and running `daodan secrets build`, on a short branch from `develop`. Map new rules and inspect changed expressions or keywords. Move `TOOLS["betterleaks"]` in
   `benchmarks/secret-detection/measure.py` to the same release (the archive and its sha256: the bare tool of rule 8)
   and repeat the measure with `benchmarks/secret-detection/run.sh` in a cloud session; a rule with a harm goes under `except`. A rule under `except`
   that the release no longer has makes `build` fail: remove it from `except`.
3. **Verify** with `daodan secrets check` (all of `secret-patterns.json` but which Betterleaks rules it holds and
   their expressions and keywords, which only the catalogue gives), `tests/test_secrets_module.py` and
   `tests/test_secrets_engine.py`. On the pull request, [Secret catalog](../.github/workflows/secret-catalog.yml)
   compares the file with what `build` writes from the pinned catalogues. Move `BETTERLEAKS_MODULE` in `benchmarks/secret-detection/false_positives.py` to the same tag
   (its rules' tests that expect no finding) and run it: a change of `results/false-positives.json` is read by the README's rule
   22, and the same workflow compares that file too. Then update the date above.

## Following Kingfisher upstream

Daodan takes the rules [Kingfisher](https://github.com/mongodb/kingfisher) carries built in as data, as it takes
Betterleaks's: `daodan secrets build` reads `crates/kingfisher-rules/generated/rules/kingfisher.yml` (Kingfisher's
own rules) and `veles.yml` (those it adapted from OSV-SCALIBR) at a pinned version (`SOURCES["kingfisher"]` in
[`patterns.py`](../daodan/secrets/patterns.py)) and writes every rule RE2 compiles, but those
[`secret-rules.json`](../daodan/secrets/data/secret-rules.json) leaves out with their harm. It runs no Kingfisher
executable in the product and has no fork; the third file there, `betterleaks.yml`, is Kingfisher's copy of
Betterleaks's catalogue and is not read. A harm that keeps a rule out is measured by
[the measure](../benchmarks/secret-detection/README.md#the-catalogues-rules-in-daodans-engine), where Kingfisher's
own executable is the reference.

**Last upstream review, 15 December 2026.** The latest release is
[v2.22.0](https://github.com/mongodb/kingfisher/releases/tag/v2.22.0) (commit `6ca99998`), the pinned one.

**Upstream review, 17 December 2026.** v2.22.0 is still the latest release; at `main` (`a4f0ac25`) `kingfisher.yml`
and `veles.yml` are unchanged (only `betterleaks.yml`, which Daodan does not read, differs). Apache-2.0, with a
`NOTICE` that names Betterleaks and Veles as sources of the catalogue. `connection-string.password.single-quoted` stays out:
the placeholders keep `${DB_PASSWORD}` since 16 December, but it still masks code and references between single
quotes (`'$Password'`, a C# or PHP concatenation). `connection-string.password.double-quoted` stays out by rule 31 of
the [benchmark](../benchmarks/secret-detection/README.md#the-exclusions-measured-again-17-december-2026): the two
placeholders of Kingfisher's negatives it masks are no harm, but it masks the same code and references between double
quotes (a C# or PHP concatenation, `{pw}`, `#{pw}`, `$Password`).

1. **Compare Kingfisher releases** on each [new release](https://github.com/mongodb/kingfisher/releases) and at
   least monthly. Fetch the two files at the new tag and compare them with the pinned ones: new rules, removed
   rules, and changed `pattern`, `path`, `visible` or `betterleaks_secret_group`. Read
   `crates/kingfisher-scanner/src/primitives.rs` (`find_secret_capture`, `find_secret_capture_with_group`), whose
   choice of the secret among the groups `_kingfisher` in `patterns.py` follows, and
   `crates/kingfisher-rules/src/rule.rs` (`build_regex`): the expressions are read as Rust's `regex` without
   Unicode, and a release that compiles them otherwise changes what `translate.re2` must write. Read
   `src/matcher/filter.rs` too: the measure turns the entropy filter off with `min_entropy: -1` and counts the
   lines `Skipping match: safe-list match` of `--verbose`, the one filter no option turns off. A rule that moves from
   these files into Betterleaks's catalogue is taken from Betterleaks. Record the date, tag, commit and what was
   taken or skipped here.
2. **Move to a release** by setting the version, the two addresses and their sha256 in `SOURCES["kingfisher"]`, and
   the release and sha256 of the executable in `TOOLS` of `benchmarks/secret-detection/measure.py`, then
   `daodan secrets build`, on a short branch from `develop`. The measure runs again in a cloud session
   (`benchmarks/secret-detection/run.sh`), and a rule with a harm goes under `except`.
3. **Verify** as for [Betterleaks](#following-betterleaks-upstream): `daodan secrets check`,
   the engine's tests, and the comparison of the workflow on the pull request; run
   `benchmarks/secret-detection/false_positives.py` (the rules' `negative_examples`, rule 22). Then update the date
   above.

## Following Titus upstream

Daodan takes the rules [Titus](https://github.com/praetorian-inc/titus) carries built in as data, as it takes
Kingfisher's: `daodan secrets build` reads Titus's Go module as the module proxy keeps it
(`https://proxy.golang.org/github.com/praetorian-inc/titus/@v/<version>.zip`, which never changes for a version,
`SOURCES["titus"]` in [`patterns.py`](../daodan/secrets/patterns.py)): the rules of `pkg/rule/rules/*.yml` that its
`rulesets/default.yml` lists and that are neither `noisy` nor hidden, but those
[`secret-rules.json`](../daodan/secrets/data/secret-rules.json) leaves out with their harm. It runs no Titus executable
in the product and has no fork. Nosey Parker, which Titus replaces, is retired. A harm that keeps a rule out is
measured by [the measure](../benchmarks/secret-detection/README.md#the-catalogues-rules-in-daodans-engine), where
Titus's own release executable is the reference.

**Last upstream review, 15 December 2026.** The latest release is v1.3.1 (commit `98fe664e`, 3 December 2026), the
pinned one; the rules at `main` (`73b41d8b`) are the same.

**Upstream review, 17 December 2026.** v1.3.1 is still the latest release; at `main` (`38e15dfc`) the 321 rule files
are the same and only `pkg/validator` changed. Apache-2.0 with a `NOTICE` (Nosey Parker, Kingfisher). Taken:
`np.google.5`, under `gcp.api-key`. Rule 17 had left it out because Daodan's configuration masks every example Titus
gives it, but on the corpus it alone masks a labelled Google API key closed by `<` (kotlinconf,
`GoogleService-Info.plist`); rule 24 of the
[benchmark](../benchmarks/secret-detection/README.md#pending-rules-and-exclusions-17-december-2026) has rule 17 read
the corpus too. `np.youtube.1` stays out: there it masks only the same
key. `np.generic.3` stays out by rule 31 of the
[benchmark](../benchmarks/secret-detection/README.md#the-exclusions-measured-again-17-december-2026): the harms it was
left out for no longer reproduce, and the test passwords and the sample password of Titus's negatives it would add are
no harm (rule 10), but after a quoted user name it masks code and the text of a form between quotes (`#{pw}`,
`%(password)s`, `getpass()`, `Password`). Measured again with rule 32, rule 17 leaves `np.google.5` out
(Betterleaks's `gcp-api-key` masks kotlinconf's key since rule 26), and it stays: it ends a key at any character a key
does not hold. Rule 33 of the
[benchmark](../benchmarks/secret-detection/README.md#provider-formats-of-the-review-17-december-2026) has rule 17 read
the oracle's documented formats too (`tests/secret_formats.py`) and takes five rules it had left out, each masking a
format where the catalog left it: `kingfisher.plaid.4`, `kingfisher.airtable.1`, `kingfisher.algolia.1`,
`np.mailchimp.1` and `np.dynatrace.1`. `np.azure.7` stays out: it has no boundary of its own.
`kingfisher.dotnet.connstring.1` gives way to Daodan's `connection-string-password` (rules 35 and 37).

1. **Compare Titus releases** on each [new release](https://github.com/praetorian-inc/titus/releases) and at least
   monthly. Fetch the module of the new tag and compare its rule files and `rulesets/default.yml` with the pinned
   ones: new rules, removed rules, and changed `pattern`, `secret_group`, `noisy` or `visible`. Read
   `pkg/matcher/postfilter.go` (`SecretCapture`, the choice of the secret `_participating_secret` in `engine.py` follows),
   `pkg/matcher/regexp_portable.go` (how an expression is compiled: regexp2 with `RE2` and `Multiline`, the dialect
   `regexp2` of `translate.re2`) and `pkg/matcher/crossrule.go` (the deduplication rule 15 of the measure works around).
   Record the date, tag, commit and what was taken or skipped here.
2. **Move to a release** by setting the version, the module's address and its sha256 in `SOURCES["titus"]`, and the
   release and sha256 of the executable in `TOOLS` of `benchmarks/secret-detection/measure.py`, then
   `daodan secrets build`, on a short branch from `develop`. The measure and its timing (`measure_rules.py --times`) run again in a cloud session
   (`benchmarks/secret-detection/run.sh`), and a rule with a harm goes under `except`.
3. **Verify** as for [Betterleaks](#following-betterleaks-upstream), with
   `benchmarks/secret-detection/false_positives.py` (the rules' `negative_examples`, rule 22). Then update the date
   above.

## Following Microsoft security-utilities upstream

Daodan takes the patterns [security-utilities](https://github.com/microsoft/security-utilities) exports as data:
`daodan secrets build` reads `GeneratedRegexPatterns/PreciselyClassifiedSecurityKeys.json` at the commit and sha256 of
`SOURCES["security-utilities"]` in [`patterns.py`](../daodan/secrets/patterns.py), the file upstream's own command
writes from its high-confidence models (`src/Microsoft.Security.Utilities.Cli/ExportDetectionsCommand.cs`), in RE2's
syntax. It reads the patterns whose `DetectionMetadata` holds `FixedSignature`
(`src/Microsoft.Security.Utilities.Core/DetectionMetadata.cs`, where `Identifiable` holds it too), but those
[`secret-rules.json`](../daodan/secrets/data/secret-rules.json) leaves out with their reason; the secret is the group
`refine` (`RegexPattern.cs`), the keywords its `Signatures`. It runs no code of security-utilities and has no fork.
Rule 30 of [the benchmark](../benchmarks/secret-detection/README.md#microsoft-security-utilities-18-december-2026)
measured what it adds.

**Upstream review, 18 December 2026.** The latest release is 1.21.0 (the NuGet package
`Microsoft.Security.Utilities.Core`, 15 October 2025), whose `.nuspec` names commit `a164cb75` of the branch
`release/v1.21.0`, the pinned one; `main` holds the same file. The git tags stop at v1.4.22: a release is a NuGet
package and a branch. MIT. Taken: 72 of the 74 patterns with a fixed signature, under 26 identities (19 new).
`SEC101/050` (npm, which adds nothing) and `SEC101/565` (a sample token) are under `except`; the intake report lists
the five patterns without a fixed signature with their flags. The Id `SEC101/199` names two patterns, so an origin is
`<Id>.<Name>`. The four other files the command exports hold no pattern with a fixed signature that this one lacks:
`HighConfidenceSecurityModels.json` has 75 patterns, the 74 with one all here, and `MediumConfidenceSecurityModels.json`
(5), `LowConfidenceSecurityModels.json` (5) and `UnclassifiedPotentialSecurityKeys.json` (9) have none.

1. **Compare releases** on each new version of the NuGet package
   (`https://api.nuget.org/v3-flatcontainer/microsoft.security.utilities.core/index.json`) and at least monthly. Read
   the commit its `.nuspec` names (`repository commit`), fetch the file at that commit and compare it with the pinned
   one: patterns added or removed, and changed `Pattern`, `Signatures` or `DetectionMetadata`; check that the other
   exported files still add no pattern with a fixed signature. A flag the reader does not know stops the build: read
   `DetectionMetadata.cs` and extend `FLAGS` in `patterns.py`. Read too what upstream's scanner checks beyond the
   expressions (`GetMatchIdAndName` of the classes in `PreciselyClassifiedSecurityKeys/`,
   `LegacyCaskProviderSignatures.cs`), which Daodan does not run (the register above). Record the date, version, commit
   and what was taken or skipped here.
2. **Move to a release** by setting the version, the file's address (its commit) and its sha256 in
   `SOURCES["security-utilities"]`, then `daodan secrets build`, on a short branch from `develop`. Map a new pattern to
   the identity whose variants mask the same characters, or to a new one; the credentials one expression reads alike
   share one (the «Identities» of rule 30's result). A pattern that names a provider's common annotated key prefers its
   identity over `azure.common-annotated-security-key`. Measure as rule 30 did: the values sampled from each new
   expression (`containment.py`), the keys upstream's generators write (`GenerateTruePositiveExamples` of each class
   in `PreciselyClassifiedSecurityKeys/`, with its Marvin32 checksum), the corpus and the negatives; a pattern that adds
   nothing or masks a negative goes under `except`.
3. **Verify** as for [Betterleaks](#following-betterleaks-upstream), with `tests/test_secrets_security_utilities.py`
   (keys rebuilt at run time). Then update the date above.

## Manifest coverage

These gaps concern the models and grammars available to the pre-map. They require no tool fork.

| Manifest | What is missing | What Daodan does | Upstream | Last checked | Removed when |
| --- | --- | --- | --- | --- | --- |
| `*.cabal` | Package name and build dependencies (`name`, each component's `build-depends`, conditionals included) | A unit without a name and a `manifest_partial` gap (`_cabal` in `daodan/core/build_units.py`). The official reader is the Cabal library (`cabal`), which needs GHC in the container and is no pre-map source; tree-sitter-language-pack 1.13.5 has `haskell` and no Cabal grammar | None: a coverage limit of Daodan | 12 December 2026: `_supported_languages.py` of tree-sitter-language-pack 1.13.5 | A Cabal model runs in the container, or the pinned pack carries a Cabal grammar |
| `dune-project` | Project name (the top-level `name` stanza) | A unit without a name and a `manifest_partial` gap (`_dune` in `daodan/core/build_units.py`). The official reader is `dune describe`, which needs OCaml and Dune in the container and is no pre-map source; the pack has no Dune grammar, and its S-expression grammars (`scheme`, `commonlisp`, `racket`) lex other languages, not Dune's atoms, `%{…}` forms and comments | None: a coverage limit of Daodan | 12 December 2026: as above | A Dune model runs in the container, or the pinned pack carries a Dune grammar |
| `deno.json`, `deno.jsonc` | The package and version of an `npm:`, `jsr:` or URL import specifier | JSON and JSONC give the name, the workspace members, the aliases and local import maps; each `npm:`, `jsr:` and URL import is a `deno_specifier_unread` gap and no package (`_deno` in `daodan/core/build_units.py`). Deno's own reading (`deno info --json`) runs Deno and resolves the specifiers over the network, and is no pre-map source | None: a coverage limit of Daodan | 12 December 2026 | A Deno model in the container reports the package and version of each alias |

## Version rules: how they are maintained

A specialist (a module of `daodan/core/preparation/`) or a launcher runs a tool inside a container. When one is created,
or the tool it runs changes, the first step is to measure in the real container what the tool sees: the CPUs given to
the step or those of the machine, the memory of the container or that of the machine. The test for Python and Node is
`test_real_kiri_says_a_test_the_kernel_killed_at_the_memory_the_person_set` (`tests/test_codebase_map_dynamic_app.py`),
and the numbers are in [`benchmarks/module-runtime`](../benchmarks/module-runtime/README.md). The result is written in
the specialist's file; a tool that counts the machine gets its parameter through a version rule, or a row of the
register as a gap.

A version rule is a row of `VERSION_RULES` in the specialist: `(package, range, variable, value)`. A module whose
package is in the range runs with the variable set. Each rule has a row in the register above. At each release of the
tool, and at least once a month:

1. Read the release notes and, in the published package, the file the row names: is the behaviour still the row's?
2. If a release fixes it, close the rule's range at that release (`<16.5.0`); if a new version falls back, add a row
   with its own range.
3. If the parameter the rule sets changes name or meaning within a range, split the row: never a parameter the version
   does not read.
4. Run again the measurement the row's benchmark declares ([Real proofs](development.md#real-proofs)), and write the
   result there.
5. Update the "Last checked" date. A rule is removed only when the register says so.

The whole update of a tool, from its card to the tests to run, is in
[When a tool releases a new version](reference/tool-playbook.md#when-a-tool-releases-a-new-version).

The [planner cards](reference/planner-cards.md) follow the same calendar with their own register. A difference
between releases found while rechecking a card becomes a row here, never a condition in the card.

<a id="scip-clang"></a>

## scip-clang: names declared in `extern "C"`

**Measurement:** 16 November 2026, scip-clang v0.4.1; occurrences measured on Modal (`tests/modal_pytest.py`).

- In C++, scip-clang v0.4.1 writes no occurrence for what is declared in an `extern "C"` block: the functions of the C
  library (`printf`, `fopen`, `strlen`: glibc declares them in `__BEGIN_DECLS`) and the project's own C.
  `SymbolFormatter::getContextSymbol` does not handle `LinkageSpecDecl` ("Pending: LinkageSpecDecl") and returns
  `nullopt`. On tinyxml2 these are 91 calls.
- Upstream: issue [#544](https://github.com/sourcegraph/scip-clang/issues/544), fixed by PR
  [#548](https://github.com/sourcegraph/scip-clang/pull/548) (open), a change of four lines: a `LinkageSpecDecl` is a
  transparent context.
- Daodan does not build a patched scip-clang, and the gap stays declared (`EXTERN_C` in
  `daodan/core/indexers/clang.py`): see the
  [ADR](adr/2026-11-16-declare-the-scip-clang-extern-c-gap-instead-of-building-a-patched-indexer.md).
- Checked on 9 December 2026: the issue and the PR are open, the PR has no review, and its branch merges into `main`
  without conflicts. On `main`, `getContextSymbol` lists `LinkageSpecDecl` among the unhandled cases. The latest
  release is v0.4.3, and its notes do not name the fix.

<a id="scip-dotnet"></a>

## scip-dotnet: names with type arguments and method groups

**Measurement:** 16 November 2026, scip-dotnet 0.2.16 (tag `v0.2.16`) with Roslyn 5.3.0; Roslyn's answers and the
occurrences measured on Modal (`tests/modal_pytest.py`) on eShop at commit `913acea`.

- `ScipCSharpSyntaxWalker` writes an occurrence for each `IdentifierNameSyntax` and reads only
  `GetSymbolInfo(node).Symbol`. Two cases get no occurrence: names with type arguments (`GenericNameSyntax`:
  `new List<Order>()`, `AddSingleton<A, B>()`), and method groups converted to `System.Delegate`
  (`app.MapGet("/items", GetItems)`), where Roslyn gives no symbol and the method as the only candidate.
- On eShop, the C# references that resolve go from 84.7% to 92.1% with the fix: of the 966 names with type arguments
  without an occurrence 55 remain, and of the other 997 names 911 remain.
- Daodan builds scip-dotnet from the source of the owner's fork: see [The fix in the fork](#the-fix-in-the-fork) and
  the [ADR](adr/2026-12-10-build-scip-dotnet-from-the-owners-fork-at-a-pinned-commit.md).
- Upstream, PR [#138](https://github.com/sourcegraph/scip-dotnet/pull/138) adds `VisitGenericName` and brings a
  constructed or reduced method back to its definition (`ReducedFrom`, `OriginalDefinition`). It covers the first case,
  and a third defect: `MethodDisambiguator` compares the symbol with the members of its type, a constructed method
  equals none, and the call receives the symbol of the first overload. It does not read the candidates: method groups
  passed as `Delegate` stay without an occurrence, which PR
  [#140](https://github.com/sourcegraph/scip-dotnet/pull/140) covers. A generic one (`Map("/orders", Handle<Order>)`)
  needs both.
- Checked on 9 December 2026: no scip-dotnet issue treats the two cases, and no release note touches them. On `main`
  Roslyn is 5.6.0, on which method groups are not measured.

**Example.** The shop declares `Twice(this Order order)` and `Twice(this Order order, int times)`, and the till calls
`order.Twice(3)`. The release of scip-dotnet names the first method. Daodan's build names the second, and the map has one
arrow to it, without «uncertain».

### The fix in the fork

The fix is two changed files, at commit `6dda376aa17f` of branch `daodan-0.2.16` of `acaprino/scip-dotnet`, on top of the
commit of release 0.2.16: `ScipDotnet/ScipCSharpSyntaxWalker.cs` holds the two cases without an occurrence, and
`ScipDotnet/ScipDocumentIndexer.cs` the overloads. Upstream it corresponds to PR #138 plus PR #140. `csharp.py` takes the
archive of that commit, pinned by sha256 (`COMMIT`, `SOURCE`); the branch stays as long as Daodan uses it.

The branch keeps its proof in the tool's own snapshot tests: `GenericNames.cs`, the input of PR #138, and
`MethodGroups.cs`, with a generic method group. On 2 January 2027
[they passed](https://github.com/acaprino/scip-dotnet/actions/runs/53293706692) for net8.0, net9.0 and net10.0. Between the
fork's earlier commit, `35d118a0e6d3`, and this source the net10.0 snapshots differ only in overload numbers and in the
ids of locals. The eShop numbers above are of the earlier commit: not measured again, and neither is the build in
Daodan's container.

<a id="noir"></a>

## Noir: the Express mount prefix

**Measurement:** 9 December 2026, Noir 1.5.0 in Daodan's container on Modal, `anything-llm` at commit `593c0943`.

- `server/index.js` creates `apiRouter`, mounts it with `app.use("/api", apiRouter)` and passes it to one function per
  file (`systemEndpoints(apiRouter)` and the others). In `server/endpoints/system.js` the function is
  `function systemEndpoints(app)`, exported by name (`module.exports = { systemEndpoints }`), and registers the routes
  on its parameter: `app.get("/ping", …)`.
- Noir 1.5.0 finds these routes and Daodan binds each to its function, but the path lacks `/api` on 312 routes. It is
  not measured whether this prevents joining the route to a client call that uses the served path.
- Seen on one project. On Hono (`documenso`) the same measurement does not say which of the two paths is right.
- Upstream `main` has unreleased fixes for Express prefixes after v1.5.0, among them "carry a mount prefix through an
  aggregator factory that hands on the router" (PR #3587, issue #3575) and "mark unread router mount prefixes as
  unresolved" (PR #3612). The first follows a router passed to a function; as read in the code it seems to resolve only
  the default export, and here the export is by name. Not tested with a Noir built from `main`.
- Why there is no patch and no gap: the
  [ADR](adr/2026-12-09-leave-noirs-lost-express-mount-prefixes-to-an-upstream-release.md).

<a id="contributo"></a>

## Upstream contributions

The texts of the contributions that support the rows above. A pull request with generic names alone would duplicate
#138: the contribution supports it with the measurement and proposes the part it lacks.

**1. Comment on PR [sourcegraph/scip-dotnet#138](https://github.com/sourcegraph/scip-dotnet/pull/138)**

> We run scip-dotnet 0.2.16 with a local patch that adds the same `VisitGenericName`, so here is a measurement in support of this PR. On dotnet/eShop (commit 913acea), 966 names written with type arguments have no occurrence with 0.2.16 (`new List<Order>()`, `services.AddSingleton<IFoo, Foo>()`, `typeof(Handler<,>)`); with the override, plus a single-candidate fallback, 911 of them get one. With the whole patch, C# references that resolve go from 84.7% to 92.1% on that repository.
>
> One case this PR does not cover: a method group converted to `System.Delegate` (`app.MapGet("/items", GetItems)`) has no `SymbolInfo.Symbol`, only the method as its single candidate. I am opening a small separate PR for it; the same helper would serve `VisitGenericName` for a generic method group.

The [answer of 2 January 2027](https://github.com/sourcegraph/scip-dotnet/pull/138#issuecomment-8306149180) to the user
who tested #138:

> Thanks for testing this. Our local patch already uses the #140 helper in `VisitGenericName`, so it should cover `Handle<Order>` as well. Whichever of the two PRs goes in second, I'm happy to do the merge: if #138 lands first, I'll rebase #140 and add the generic method group with a snapshot case.

**2. PR [sourcegraph/scip-dotnet#140](https://github.com/sourcegraph/scip-dotnet/pull/140): method groups**

Title: `Index method groups converted to System.Delegate`

> A method group converted to `System.Delegate` through its natural type, the way ASP.NET Core minimal APIs take handlers (`app.MapGet("/items", GetItems)`), gets no occurrence: `SemanticModel.GetSymbolInfo` returns no `Symbol`, but `CandidateReason.OverloadResolutionFailure` with the method as the only candidate, although the code compiles. `VisitIdentifierName` passes `GetSymbolInfo(node).Symbol`, and `ScipDocumentIndexer.VisitOccurrence` drops a null symbol.
>
> This PR takes the bound symbol or, where binding picks none and names exactly one candidate, that candidate. Roslyn's IDE takes a candidate too (`SymbolInfoExtensions.GetAnySymbol`: `info.Symbol ?? info.CandidateSymbols.FirstOrDefault()`); taking it only when it is the only one leaves an ambiguous name without an occurrence.
>
> Measured on dotnet/eShop (commit 913acea) with scip-dotnet 0.2.16 and Roslyn 5.3.0: 86 names gain an occurrence, most of them minimal-API handlers such as `CatalogApi.GetAllItemsV1` and `OrdersApi.CancelOrderAsync`. Not re-measured on the Roslyn 5.6.0 that `main` uses now.
>
> Independent of #138 (names with type arguments): either can go in first. #138 alone still leaves a generic method passed as a `Delegate` (`Map("/orders", Handle<Order>)`) without an occurrence, as [noted there](https://github.com/sourcegraph/scip-dotnet/pull/138#issuecomment-8304422767). The helper takes a `SimpleNameSyntax`, so `VisitGenericName` can use it too: with both changes on top of 0.2.16, that name gets its reference on net8.0, net9.0 and net10.0 ([run](https://github.com/acaprino/scip-dotnet/actions/runs/53293706692), [snapshot](https://github.com/acaprino/scip-dotnet/blob/6dda376aa17f9d09584777abcb44a6fd0e462bef/snapshots/output-net10.0/syntax/Main/MethodGroups.cs)). Both PRs add code right after `VisitIdentifierName`, so whichever goes in second needs a small merge.
>
> The snapshot input has a new case in `Expressions.cs`; the expected outputs are regenerated with `SCIP_UPDATE_SNAPSHOTS=true dotnet test` for net8.0, net9.0 and net10.0.

```diff
--- a/ScipDotnet/ScipCSharpSyntaxWalker.cs
+++ b/ScipDotnet/ScipCSharpSyntaxWalker.cs
@@ -22,12 +22,21 @@ public class ScipCSharpSyntaxWalker : CSharpSyntaxWalker
     {
         if (!node.IsVar)
         {
-            _scipDocumentIndexer.VisitOccurrence(_semanticModel.GetSymbolInfo(node).Symbol, node.GetLocation(), false);
+            _scipDocumentIndexer.VisitOccurrence(Referenced(node), node.GetLocation(), false);
         }
 
         base.VisitIdentifierName(node);
     }
 
+    // The symbol a name binds to or, where binding picks none and names exactly one candidate, that candidate:
+    // a method group converted to `System.Delegate` (`app.MapGet("/items", GetItems)`) has no symbol, and its
+    // method as the only candidate (CandidateReason.OverloadResolutionFailure), although the code compiles.
+    private ISymbol? Referenced(SimpleNameSyntax node)
+    {
+        var info = _semanticModel.GetSymbolInfo(node);
+        return info.Symbol ?? (info.CandidateSymbols.Length == 1 ? info.CandidateSymbols[0] : null);
+    }
+
     public override void VisitClassDeclaration(ClassDeclarationSyntax node)
     {
         _scipDocumentIndexer.VisitOccurrence(_semanticModel.GetDeclaredSymbol(node), node.Identifier.GetLocation(), true);
--- a/snapshots/input/syntax/Main/Expressions.cs
+++ b/snapshots/input/syntax/Main/Expressions.cs
@@ -337,4 +337,18 @@ public class Expressions
         var a = s is int.MaxValue;
         var d = s is nameof(a);
     }
+
+    void MethodGroupAsDelegate()
+    {
+        TakeDelegate(MethodGroupTarget);
+    }
+
+    void TakeDelegate(Delegate handler)
+    {
+    }
+
+    int MethodGroupTarget(int page)
+    {
+        return page;
+    }
 }
```

The expected outputs of `Expressions.cs` are regenerated for net8.0, net9.0 and net10.0: the method group receives the
reference to `Main/Expressions#MethodGroupTarget().`. One snapshot test, `Snapshot("snapshots/input/syntax")` on
`Packages.cs` and `Packages.vb` (the references to DiffPlex are missing), fails in the same way on the unmodified
upstream `main`: it is not caused by the fix.

**3. Comment on PR [sourcegraph/scip-clang#548](https://github.com/sourcegraph/scip-clang/pull/548)**

> We hit #544 in a downstream tool that indexes C++ with scip-clang: on leethomason/tinyxml2, 91 call sites of functions declared inside `extern "C"` get no occurrence with v0.4.1 (the C library functions that glibc declares in `__BEGIN_DECLS`: `printf`, `fopen`, `strlen`). On `main` at f348afe (2026-12-07) `getContextSymbol` still lists `LinkageSpecDecl` among the unhandled contexts, and this branch still merges into `main` without conflicts. Is anything blocking a review?
