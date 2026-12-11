# JavaScript and Python on real projects

## Question

On public projects, do the JavaScript package managers and build tools (npm, pnpm, Yarn, Bun, TypeScript, Vite,
Webpack, Angular CLI, Lerna, Nx, Turborepo) and the Python ones (uv, pip, Poetry, tox) give Daodan their model, and
does step 7 build, start, test and record calls with them in the container?

## Component

- Models: `daodan/core/premap/npm.py`, `npm_start.py`, `tsc.py`, `angular_workspace.py`, `lerna.py`, `nx.py`,
  `turbo.py`, `uv.py`, `uv_pip.py`, `poetry.py`, `tox.py`.
- Preparation: `daodan/core/preparation/node.py`, `python.py`, `tox.py`.
- Runs and recorders: `daodan/core/dynamic/javascript.py`, `python.py`, `app.py`.
- Cards: [Node family](../../docs/reference/build-tools/families/node.md),
  [JavaScript monorepos](../../docs/reference/build-tools/families/js-monorepos.md),
  [Python family](../../docs/reference/build-tools/families/python.md).

Decisions: [Install Node packages without lifecycle scripts, then rebuild](../../docs/adr/2026-11-28-install-node-packages-without-lifecycle-scripts-then-rebuild.md),
[Install Python environments with pinned uv and never run pip](../../docs/adr/2026-11-28-install-python-environments-with-pinned-uv-and-never-run-pip.md),
[Model monorepo tasks with the project's own Nx and Turborepo](../../docs/adr/2026-12-11-model-monorepo-tasks-with-the-projects-own-nx-and-turborepo.md),
[Run recorded monorepo tests live, never from the runner's cache](../../docs/adr/2026-12-11-run-recorded-monorepo-tests-live-never-from-the-runners-cache.md).

## Method

Tests of [`tests/test_real_package_build_tools.py`](../../tests/test_real_package_build_tools.py),
[`tests/test_real_extra_build_tools.py`](../../tests/test_real_extra_build_tools.py) and
[`tests/test_real_monorepo_build_tools.py`](../../tests/test_real_monorepo_build_tools.py), on Modal with Daodan's
engine, on public repositories at pinned commits. [replay-and-scope.md](replay-and-scope.md) has the commands that
replay the folder.

## Decision rule

A row passes when the tool or the manifest gives the commands of the module, and the run in the container ends with
what the case checks: an artifact, a test result, a port that answers or recorded call sites. A failure the project
causes must be a gap with its cause.

## Result

| Tool | Project | Result | Provenance |
| --- | --- | --- | --- |
| npm and Webpack | `nicolargo/glances`, `glances/outputs/static` | npm gives the build and the start of the module. Webpack compiles and the start answers on port 61209. | [`packages-real.json`](results/packages-real.json), Modal `ap-odAZsRjOVolH13p01bj5YU` |
| pnpm and TypeScript | `pmndrs/zustand` | 289 Vitest tests pass with pnpm; `tsc --noEmit` succeeds. | [`packages-managers.json`](results/packages-managers.json), Modal `ap-FAcGcOglrKGBmaxy0cghfr` |
| TypeScript, the project's own | `PallabDev/Monorepo-Setup` | Daodan runs the `tsc` the project installs (`Version 7.0.2`), reads the three `tsconfig.json` and gives the node `compile`. | [`lotto2-turbo-tsc-bun.json`](results/lotto2-turbo-tsc-bun.json), Modal `ap-1cXZLLmd3pudrTrCxdNcUV` |
| Yarn 1.22.22 | `yarnpkg/example-yarn-package` | The restore from the lockfile and the Jest test succeed. | [`packages-managers.json`](results/packages-managers.json) |
| Bun | `elysiajs/elysia`, fixture `bun-dev` | `bun run build` writes 120 files under `dist/`. With Bun `1.4.4` pinned, `bun run dev` is ready on port 3000. Recorded tests are in [bun-inspector.md](bun-inspector.md). | [`lotto2-turbo-tsc-bun.json`](results/lotto2-turbo-tsc-bun.json) |
| Vite | `mutoe/vue3-realworld-example-app` | The build script succeeds; the start through pnpm answers on port 4173. | [`extra-real-remediated.json`](results/extra-real-remediated.json), Modal `ap-KgHdteJh6Dx3BUZhWpdLiE` |
| Angular CLI | `gothinkster/angular-realworld-example-app` | The model gives the project `angular-conduit`. The build produces the bundle and `ng serve` answers on port 4200. | [`angular-runtime.json`](results/angular-runtime.json), Modal `ap-h1288qfi6aO6WkPHmkhYEN` |
| Angular CLI, targets and tests | `ionic-team/ionic-conference-app` | 9 command nodes, the build, `ng serve` on port 4200, and `ng test --watch=false` with 1,817 sites in 36 files ([vitest-source-maps.md](vitest-source-maps.md)). | [`vitest-standard-tests.json`](results/vitest-standard-tests.json), Modal `ap-7nIxgHbn1NPtd7qtyObEn8` |
| Lerna | `lerna/getting-started-example`, `bitflower/stencil-lerna` | The model gives 3 members and `remixapp` depending on `footer` and `header`. The legacy bootstrap links the local packages; the Jest test of `packages/header` is recorded with 5 sites; the second project builds a non-empty `lib/index.js`. | [`nx-lerna-real.json`](results/nx-lerna-real.json), Modal `ap-PX5mhuAMnNLo1IjDpfFeWE`; [`extra-real-remediated.json`](results/extra-real-remediated.json) |
| Nx | `nrwl/nx-recipes` (`npm-workspaces`, `react-monorepo`) | 7 units, 2 starts, 5 tests and the Vite targets Nx infers. `vite:build` of `npm-workspaces` builds; a Vitest target of `react-monorepo` is recorded with 6 sites. | [`nx-lerna-real.json`](results/nx-lerna-real.json) |
| Turborepo | `vercel/turborepo` (`examples/with-vitest`), `PallabDev/Monorepo-Setup` | The dry run gives builds, starts and tests. `@minurl/api#build` builds its dependency and the API (2 successful). `docs#test` is recorded with 6 sites. | [`lotto2-turbo-tsc-bun.json`](results/lotto2-turbo-tsc-bun.json) |
| uv | `python-semver/python-semver` | The model gives the project; `uv build --wheel` produces `semver-3.1.1-py3-none-any.whl`. | [`packages-real.json`](results/packages-real.json) |
| pip | `pypa/sampleproject` | The restore from `pyproject.toml` runs through `uv pip`. The project imports `peppercorn` and passes its test. | [`pip-graph.json`](results/pip-graph.json), Modal `ap-Zuscrj8R6ugPre1fLmZOvY` |
| pip, requirements graph | `pallets/flask` | Three requirements files are resolved; `requirements/dev.txt` gives 53 packages and 107 edges. | the same |
| Poetry 2.5.0 | `python-poetry/poetry` | The restore from the lock and the build succeed: `poetry-2.6.0.dev0-py3-none-any.whl`. The lock gives 77 packages, 32 required by the project, and 112 edges. | [`poetry-graph.json`](results/poetry-graph.json), Modal `ap-0lj73PLSqcV7ThPB31j1U3` |
| tox | `python-semver/python-semver` | The model gives 13 environments and the test `tox run -e py313`. Step 7 records 1,555 call sites. | [`tox-real.json`](results/tox-real.json), Modal `ap-OZ67bDD3ax0z2pDJrDxeZK` |

The build log of `vitest-standard-tests.json` is dated 2026-12-07; the other results files record no date.
`packages-real.json` records a failed run (`returncode` 1): its `tsc` check of `zustand` fails, and the row above is
from `packages-managers.json`.

## Limits

- The production build of the Angular RealWorld app asks for Google Fonts and stops at the proxy; the measure builds
  the `development` configuration, which compiles offline
  ([workspace configuration](https://angular.dev/reference/configs/workspace-config#optimization-configuration)).
- The fixtures inside the Poetry repository whose lock is out of date stay `model_failed` gaps.
- The Lerna restore of `getting-started-example` reports a failing native build of one dependency as a gap.
- SvelteKit is measured in [`../project-model/app-exploration.md`](../project-model/app-exploration.md).
- [`angular-real.json`](results/angular-real.json), [`angular-test.json`](results/angular-test.json),
  [`bun-pipeline.json`](results/bun-pipeline.json), [`extra-real.json`](results/extra-real.json),
  [`extra-real-reviewed.json`](results/extra-real-reviewed.json), [`frontend-real.json`](results/frontend-real.json),
  [`monorepo-real.json`](results/monorepo-real.json), [`nx-direct.json`](results/nx-direct.json),
  [`packages-frontend.json`](results/packages-frontend.json) and [`packages-python.json`](results/packages-python.json)
  hold earlier measures of the same cases; the rows above do not use them.
