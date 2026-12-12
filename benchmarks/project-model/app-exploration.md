# Exploration of the started app

## Question

When Daodan starts a real web app and explores it in a browser, does what it observes reach the graph and the app
view as observed edges, through the whole pipeline?

## Component

- `daodan/core/dynamic/app.py` (`observe`) starts the app from the `starts` of the pre-map and drives the exploration.
- `daodan/core/dynamic/explore.cjs` visits the pages with Playwright and presses the controls.
- `daodan/core/premap/npm_start.py` gives the start command; `daodan/core/visual.py` (`build_envelope`,
  `validate_envelope`) and `daodan/core/app_view.py` (`graph`) carry the observed edges to the map.

The exploration is described in [step 7](../../docs/architecture/steps/07-run-and-observe.md). The decisions it
follows are in the ADRs: [explore programmatically first](../../docs/adr/2026-12-09-explore-programmatically-first-and-let-a-model-act-only-on-the-gaps.md),
[run project commands only when the person asks](../../docs/adr/2026-11-28-run-project-commands-for-observation-only-when-the-person-asks.md),
[approve other hosts only in the app](../../docs/adr/2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md).

## Method

- **Project:** `sveltekit-realworld` (`https://github.com/sveltejs/realworld`), at two commits: the one pinned in
  `examples/sveltekit-realworld/source.json` (`df79670804`) and `ce36ca4f4c`, the last commit whose `pnpm-lock.yaml`
  parses.
- **Run:** [`modal_engine.py`](modal_engine.py) clones the project in a Modal Sandbox VM with a real Docker engine
  and [`engine_explore_driver.py`](engine_explore_driver.py) runs `snapshot.read_project`, then steps 3 to 8 with
  `pipeline.run(..., run_commands="preselected")` and `container.find_engine()`, then `visual.build_envelope`,
  `visual.validate_envelope` and `app_view.graph`.
- **Network:** the hosts of toolchains and installations (`github.com`, `codeload.github.com`,
  `objects.githubusercontent.com`, `release-assets.githubusercontent.com`) are answered `once` through the app
  protocol (`DAODAN_ANSWERS=app`); the hosts the app itself asks for are answered `no`, so they appear as gaps.
- **Rerun:**

  ```sh
  modal run benchmarks/project-model/modal_engine.py --case sveltekit-realworld \
      --out benchmarks/project-model/results/explore/sveltekit-realworld.json

  modal run benchmarks/project-model/modal_engine.py --case sveltekit-realworld \
      --commit ce36ca4f4c2484781514393de06d12502c4afd71 \
      --out benchmarks/project-model/results/explore/sveltekit-realworld-ce36ca4f.json
  ```

- **Parameters:** `--case`, `--commit`.

## Decision rule

The chain holds when, on one real project and with no step skipped: the pre-map declares the start command; the
framework's own tool gives the routes; the app answers on its port; the browser presses at least one control that
sends a request to a declared route; `assemble_graph` counts that request under `routes.observed`; the envelope
passes `visual.validate_envelope`; and `app_view.graph` draws an edge with `status: "observed"`. A step that fails
must leave a gap that names the cause.

## Result

Measured on 2026-12-01 (`started_at` in the results files), pnpm `10.20.0`, Node `20.20.2`, scip-typescript `0.6.2`
with svelte2tsx `0.7.64`, Noir `1.5.0`.

| | Pinned commit `df79670804` | Commit `ce36ca4f4c` |
| --- | --- | --- |
| Results file | [`sveltekit-realworld.json`](results/explore/sveltekit-realworld.json) | [`sveltekit-realworld-ce36ca4f.json`](results/explore/sveltekit-realworld-ce36ca4f.json) |
| Modal run | `ap-wR4UreMwWuSZMSrJ9vKBR7` | `ap-eiV5LEHWAkpq5PLEXXrQ53` |
| Duration | 119.7 s | 150.8 s |
| Start | `pnpm run dev` (`package.json#scripts.dev`) | the same |
| Routes | Noir 17; SvelteKit `model_failed` | Noir 17; SvelteKit 12 (`svelte-kit sync`) |
| Pages and controls | 0 and 0 | 3 pages (`/`, `/login`, `/register`); 16 of 21 controls pressed, 5 skipped, 0 failed |
| `assemble_graph` `routes.observed` | 0 | 2 (`* POST /login`, `* POST /register`) |
| Envelope | valid: 352 entities, 337 relations, 0 flows | valid: 120 entities, 107 relations, 10 flows |
| Observed edges in the app view | 0 | 2 (`directory:src/routes` to `directory:src/routes/login` and to `directory:src/routes/register`) |
| Main gaps | `restore_failed` (`ERR_PNPM_BROKEN_LOCKFILE`, duplicated mapping key at `656:3`), `app_not_started` (`vite: not found`), `file_withheld` (`.npmrc`) | `approval_required` (`code.ionicframework.com:80`, `fonts.googleapis.com:80`, `demo.productionready.io:80`), `login_not_passed` (2 of 3 pages), `calls_unmapped` (7 scripts), `file_withheld` (`.npmrc`) |

On `ce36ca4f4c` the chain holds:

1. `recognize_stack` and `find_modules`: 9 technologies, 5 tools (`nodejs`, `pnpm`, `prettier`, `typescript`, `vite`),
   1 unit, toolchains Node `20` (`.nvmrc`) and pnpm `10.20.0` (`package.json`), start `["pnpm", "run", "dev"]`.
2. `find_entry_points` and `link_calls`: 12 SvelteKit routes beside the 17 of Noir; the stylesheet analyzer indexes
   43 of 43 files, scip-typescript 18 of 18 JavaScript files and 24 of 24 Svelte files.
3. `run_and_observe`: the app answers on `http://localhost:5173/`; the browser presses `Sign in` (`POST /login`) and
   `Sign up` (`POST /register`).
4. `assemble_graph`: `routes` is `{"offered": 0, "called": 0, "linked": 0, "observed": 2}`. Both edges carry
   `origin: "osservato"` (observed), `confidence: "observed"` and `grades: ["observed"]`, with the control and the
   request.

A third file, [`sveltekit-realworld-clean-lockfile.json`](results/explore/sveltekit-realworld-clean-lockfile.json),
holds the same figures for commit `e80873cac4`; this page does not use it.

## Limits

- **One project.** The result is the chain on one SvelteKit app, not a rate over the corpus
  ([corpus-starts.md](corpus-starts.md)).
- **The pinned commit does not install.** Its `pnpm-lock.yaml` has a duplicated key; Daodan keeps the frozen lockfile
  and reports `restore_failed` with pnpm's own message.
- **The source of the press is the error page.** Vite's development server gives 7 `.svelte` scripts without a source
  map (`calls_unmapped`). The first mapped file that runs in the press is `src/routes/+error.svelte`, which becomes
  the `from` end of both observed edges.
- **No server-side sites.** Every pressed control has `server_sites: 0`.
- **The external API is closed.** The app's requests to `api.realworld.show` fail (`TypeError: fetch failed` at
  `src/lib/api.js:17`), so what the app shows after a login is not explored.
- **The engine is Docker.** The measure ran on Docker in the VM (`"engine": "docker"`), not on Daodan's own engine
  ([ADR](../../docs/adr/2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)).
