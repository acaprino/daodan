# Project model benchmarks

## Status

Historical measurements of app starts, browser exploration and deployment profiles. The Docker and Modal
launchers are retired. For new evidence use [Real proofs](../../docs/development.md#real-proofs) on
GitHub Actions with [Kiri](../../docs/adr/2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md).
The original records establish results only for the engine, inputs and versions measured.
Revision `c3f116eca` preserves the old launchers and the two unmeasured proposals.

## Shared corpus and reproduction

- **Real projects:** the public repositories of [`examples/`](../../examples/), each pinned to a commit in its
  `source.json`.
- **Synthetic fixtures:** `tests/fixtures/benchmarks/project-model/fixtures/` and
  `tests/fixtures/benchmarks/project-model/explore-fixtures/`.
- **Drivers:** [App exploration](engine_explore_driver.py) and [profile tools](profile_tools_driver.py).
- **Results:** [Recorded outputs](results/). Each page gives the run ID and the original parameters.

## Questions

| Question | Page | Component | Historical decision rule | Recorded result |
| --- | --- | --- | --- | --- |
| Does the exploration of a started app reach the graph as observed edges? | [app-exploration.md](app-exploration.md) | `daodan/core/dynamic/app.py`, `daodan/core/dynamic/explore.cjs` | The chain from the declared start to an `observed` edge in the app view holds on one real project | Holds on `sveltekit-realworld` at `ce36ca4f4c`: 3 pages, 16 controls pressed, 2 observed route edges |
| Does an Electron app inside a workspace start? | [electron-workspace.md](electron-workspace.md) | `daodan/core/premap/npm_start.py`, `daodan/core/dynamic/app.py` | Opening the window passes. A failed start must explain why. | `actual`: `not_started`, gap `build_failed` |
| Which profile mechanisms do real projects declare? | [profile-mechanisms.md](profile-mechanisms.md) | `daodan/core/premap/profiles.py`, `daodan/core/premap/compose.py` | Kubernetes, Kustomize and Skaffold always enter; any other mechanism enters with at least 3 real projects | Compose files and profiles, Kubernetes manifests and Helm enter; `*.tfvars` and CMake presets stay declared gaps |
| Do the official profile tools run offline in the container? | [profile-tools.md](profile-tools.md) | `daodan/core/container_runner.py` (`TOOLS["compose"]`, `TOOLS["profiles"]`) | Static binary, no network, at most 60 s and 1 GB, structured output with workloads, images and configuration | All four tools adopted: 20 of 24 probes exit 0, the other 4 fail with a readable cause |
| Do the rendered profiles reach the modules? | [kubernetes-profiles.md](kubernetes-profiles.md) | `daodan/core/premap/profiles.py` | Five tests on four public projects pass | 5 of 5 pass |

## Unmeasured proposals

- **Tauri starts.** [The npm reader](../../daodan/core/premap/npm_start.py) recognises the CLI start and mobile
  targets. The [reader fixtures](../../tests/test_codebase_map_premap_npm_start.py) and
  [app tests](../../tests/test_codebase_map_dynamic_app.py) cover page and window selection and deferred mobile
  targets. The [workspace run](electron-workspace.md) covered Electron only.
- **Corpus starts.** The proposed run on every project had no decision rule and never took place. For later
  measurements see [Module runtime](../module-runtime/README.md) and the [five-project pilot](../minimum-product/pilot.md).
