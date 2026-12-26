# Which technologies need a version review, and which cases have proof?

[Tool coverage](README.md#questions) · [Version register](../../docs/upstream-gaps.md#version-support) · [Review plan](../../docs/plans/compatibilita-versioni.md)

## Question

**Example.** The shop uses Next.js 14.2.3. The catalog counts Next.js once, whatever the release. Its row in the
inventory says that npm's readers resolve the version, that `nextjs.py` lists the routes, and which releases have
been measured.

1. Which of the technologies Daodan recognizes, reads, installs or runs need a review by version, and why are the
   others left out?
2. For the first group (Node.js, npm, pnpm, Yarn, Bun, TypeScript, Next.js), which cases must be measured, with
   which expected result, and which ones have proof?

## Component

- The [service registry](../../daodan/data/service-registry.json), the
  [build tool mappings](../../daodan/data/build-tools.json) and the rules of the bundled Stack Analyzer.
- Every integration a checkout registers, as [`catalog.py`](catalog.py) finds them: manifests, readers, preparation,
  restores, indexers, observers and launchers.
- [`version-cases.json`](version-cases.json): the operations and the cases of the first group.

## Method

```sh
python benchmarks/tool-coverage/version_inventory.py --out benchmarks/tool-coverage/results/version-inventory.json
```

[`version_inventory.py`](version_inventory.py) runs no project and reads no network. It gives every ID one
destination: `review`, one row each, or `excluded` with the reason. A row says what kind of technology it is, what Daodan
does with it and which readers resolve its version. An integration with no ID stays in `additional` with the reason.

The cases are written by hand before the proof. Each operation names its owner in the code, the expected result, the
negative case and the criterion of success. Each case names the exact versions, and `evidence` points to the retained
proof. An empty `evidence` is a case still to run. There is no second list of states: the state is read from the evidence.

**Example.** npm `12.2.3` is the latest stable release, and restoring a project with it has no proof here. Its case has an
empty `evidence`. When a run restores a project with that release, the case gets the link to the run.

## Decision rule

- **Inventory.** It holds when every ID has one destination and every integration has an ID or a reason. A new
  integration without one ends the script with exit 1 and its name
  ([test](../../tests/test_version_inventory.py), run by Verify at every push to `develop`).
- **Cases.** A combination counts as proven only when the retained proof meets the criterion of its operation on those
  exact versions. A test of a reader proves the reading of that file and nothing on the tool that wrote it. A run that
  used those versions for something else is named in `why`, and `evidence` stays empty.

## Result

On 26 December 2026, with Stack Analyzer `1.27.6-daodan.27`, the [inventory](results/version-inventory.json) has a
destination for all the 2,714 IDs.

| Destination | IDs |
| --- | ---: |
| **To review by version** | **1,209** |
| · frameworks | 213 |
| · libraries | 226 |
| · tools | 201 |
| · clients and SDKs of a service | 569 |
| **Left out** | **1,505** |
| · no rule recognizes it: the catalogue holds its name and mark | 1,339 |
| · a service with no package in a module: its version is not in the project | 156 |
| · a name kept to read older maps | 10 |

The first three rows are the 639 IDs of the first count, by explicit category, and Poe the Poet, added since. The
clients of the services were left out of that count.

- **19 integrations have no ID.** 12 are tools, reviewed all the same: Lerna, Conan and vcpkg among them. The other
  seven are Daodan's own parts, or readers of technologies reviewed under their IDs.
- **50 IDs are only recognized**: no reader, no package, no preparation.
- **131 IDs have no reader that resolves their release.** 67 are Ruby, PHP, Dart, Elixir or Deno packages: Renovate
  still gives the range the manifest declares. The other 64 have no package in the rules: languages, and programs of
  the machine such as Make.
- **22 pairs of IDs share a package**: `spring-data-redis` counts for Redis too. Neither is an alias of the other.

First group. The numbers count the cases of `version-cases.json`:

| Technology | Latest stable, 26 December 2026 | Operations | Cases | With proof |
| --- | --- | --- | ---: | ---: |
| Node.js | 26.15.1 | choose the runtime, record the calls | 10 | 7 |
| npm | 12.2.3 | restore, read the lockfile | 7 | 3 |
| pnpm | 12.31.0 | restore, run a script, read the lockfile | 10 | 6 |
| Yarn | 4.19.0 | restore, read the lockfile | 4 | 2 |
| Bun | 1.5.0 | restore, read the lockfile, record the calls | 7 | 4 |
| TypeScript | 7.1.2 | read the configuration | 4 | 2 |
| Next.js | 16.5.3 | list the routes, size the build workers | 33 | 32 |

The [register](../../docs/upstream-gaps.md#version-support) gives the results by operation in words. The file has every case.

**Example.** The shop on Node.js 18.17.0 was installed by npm 9.6.7, and Next.js listed its pages. That proves the listing.
The shop has no lockfile, so the case «npm 9.6.7 installs the releases of the lockfile» still has no proof.

### Next.js 14, 15 and 16

**Question.** Does Daodan find every page, API route and route handler, with its address and its file, whatever the
release of Next.js? Next Subscriptions, on `14.2.3`, had lost its three known pages: Daodan asked `next typegen`, a
command that exists from `15.5.0`.

**Component.** [`nextjs.py`](../../daodan/core/entry_points/nextjs.py) and
[`next_routes.mjs`](../../daodan/core/entry_points/next_routes.mjs), which asks the installed `next` for the list its own
`next build` starts from ([decision](../../docs/adr/2026-12-26-list-nextjs-routes-with-the-functions-its-build-uses.md)).

**Method.** Each case of `list-routes` in [`version-cases.json`](version-cases.json) was written before its run. The
[test](../../tests/test_next_versions.py) restores the project in Daodan's own Kiri, lists the routes, and in the same
container runs the project's `next build`. The manifests of the build say which addresses it serves, with no part of
Daodan in between. The test runs on GitHub Actions, by hand ([real proofs](../../docs/development.md#real-proofs)).

**Decision rule.** A version holds when the rows are the expected ones, none is there twice, the build serves the same
addresses, and the version that listed them is the one installed. A negative case holds when it gives its gap and no
false row.

**Result, 26 December 2026.** All 31 cases hold. The [32 lines](results/next-versions.jsonl) keep, for each run, the
Daodan revision, the four versions, Node.js, the manager, the rows, the gaps, the build and the hosts allowed once.

| Case | Versions | Outcome |
| --- | --- | --- |
| A shop with both routers, in TypeScript and JavaScript | The last patch of each minor line from 14.0 to 16.5, and `15.5.0` | The same 11 entries on all 16 releases, and the addresses of the build |
| The same shop on the lowest Node.js Next.js declares | `14.2.35` on Node.js 18.17.0, `16.5.3` on 20.9.0 | The same 11 entries |
| The same shop with its own `distDir` | `14.2.35`, `16.5.3` | The same 11 entries |
| The same shop installed by another manager | `16.5.3` with pnpm 11.29.1, Yarn 1.22.22, Bun 1.4.5 | The same 11 entries |
| Next Subscriptions at `bdd081320` | `14.2.3` with pnpm 9.15.9 | `/`, `/account`, `/signin`, `/signin/[id]` and three route handlers, each bound to its function |
| The control shop, from its lockfile | `16.4.6` | Three pages and one API route, without the layout |
| `js-nextjs` | `14.2.15` | One page and one route handler |
| Two versions in one workspace, and a folder whose configuration throws | `16.5.3` beside `14.2.35` | Two pages each. The third folder has a gap |
| Negative: a page in `app/` and one in `pages/` for one address | `14.2.35`, `16.5.3` | `next build` refuses them. One gap, no row for either |
| Negative: Yarn Plug'n'Play | `16.5.3` with Yarn 4.19.0 | No row, and the gap says that `next` is not installed there |
| Negative: a release that does not exist | `14.2.999` | No row, and the restore and both commands have a gap |

**Example.** The shop has `pages/legacy/[slug].tsx`. `next typegen` writes a block for that file and no address in it.
The list of `next build` gives `/legacy/[slug]`, the manifest of the build serves it, and the row has both.

What the runs also showed:

- **Next Subscriptions had two causes.** With the new reader it still gave no page: it declares no pnpm, Daodan took the
  latest, `12.31.0`, and that one refuses its lockfile in format 6.0. Nothing was installed. The first of its two lines
  keeps that run. pnpm 9 reads the format
  ([decision](../../docs/adr/2026-12-26-let-the-lockfile-format-bound-an-undeclared-pnpm.md)), and the second line names
  `9.15.9`, taken from the file pnpm leaves in `node_modules`.
- **The builds of two real projects end with exit 1**, as expected: Next Subscriptions and `js-nextjs` ask for keys or a
  database. Next.js had already written its manifests, and they serve the listed addresses. A
  [test](../../tests/test_next_versions.py) repeats that comparison on every retained line that has manifests.
- **The version of Bun is empty in its line.** The probe looked for it outside the folder of the restore. The restore
  checks `bun --version` against the declared `1.4.5` before it installs, and fails otherwise.
- The runs went at `476c4f3db`, `fe0099c78` and `72b719cdd`. The reader is the same in the three. Between them changed
  the choice of pnpm, the expected file of the conflict and the way the test reads the version of pnpm.

## Limits

- The inventory measures the scope. It establishes no compatibility.
- `kind` follows the category of the catalogue. An ID with a wrong category there is wrong here too.
- For Next.js, only the listed releases are measured. The functions are internal to Next.js, so a patch between two of
  them can move one. The gap then names the missing function, and from `15.5.0` `next typegen` still gives the TypeScript pages of
  the App Router.
- `vue` (the npm package) and `vuejs` (the rule for `.vue` files) are one component on two rows. The release is the one
  of `vue`. The inventory joins the aliases of the integrations, not two IDs of the catalogue.
- The runs read Next.js alone. How its API routes join the methods Noir finds is tested on written Noir answers
  ([test](../../tests/test_codebase_map_flows_declared_routes.py)), not on a real scan.
- In the workspace the build compared is the one of the `16.5.3` folder.
- The Next.js runs cover no metadata route, `i18n`, `rewrites`, `redirects` or middleware.
- The technologies outside the first group have no cases yet: [the order of the groups](../../docs/plans/compatibilita-versioni.md#4-estensione-per-gruppi).
- The versions of Daodan's own programs (indexers, recorders, Noir) stay in
  [the list of tools](../../docs/reference/languages.md#tools). Here they are under `internal`, by name.
- The [older adapter inventory](tool-inventory.md) has its own snapshot and classification.
