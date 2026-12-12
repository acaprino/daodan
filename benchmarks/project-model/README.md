# Project model benchmarks

These benchmarks measure how Daodan turns a repository into a project model it can start and explore: the start
command of an app, the exploration of the started app, and the deployment profiles a project declares. Each question
has its own page with the same parts: question, component, method, decision rule, result, limits.

## Shared corpus and reproduction

- **Real projects:** the public repositories of [`examples/`](../../examples/), each pinned to a commit in its
  `source.json`.
- **Synthetic fixtures:** `tests/fixtures/benchmarks/project-model/fixtures/` and
  `tests/fixtures/benchmarks/project-model/explore-fixtures/`.
- **Where it runs:** on Modal, with a real Docker engine inside a Modal Sandbox VM. Nothing of an analysed project
  runs on the host ([ADR](../../docs/adr/2026-12-11-run-project-code-only-in-daodans-container.md)).
- **Drivers:** [`modal_engine.py`](modal_engine.py) with [`engine_explore_driver.py`](engine_explore_driver.py) (the
  whole pipeline and the exploration of the app); [`modal_profiles.py`](modal_profiles.py) with
  [`profile_tools_driver.py`](profile_tools_driver.py) (profile mechanisms and profile tools).
- **Results:** [`results/`](results/). A results file holds the pinned commit, the commands, the exit codes and the
  evidence. The Modal run id of a measure is written on its page: the results files do not carry it.

## Questions

| Question | Page | Component | Decision rule | Current result |
| --- | --- | --- | --- | --- |
| Does the exploration of a started app reach the graph as observed edges? | [app-exploration.md](app-exploration.md) | `daodan/core/dynamic/app.py`, `daodan/core/dynamic/explore.cjs` | The chain from the declared start to an `observed` edge in the app view holds on one real project | Holds on `sveltekit-realworld` at `ce36ca4f4c`: 3 pages, 16 controls pressed, 2 observed route edges |
| Does an Electron app inside a workspace start? | [electron-workspace.md](electron-workspace.md) | `daodan/core/premap/npm_start.py`, `daodan/core/dynamic/app.py` | The app reaches a window; a failure is a gap with its cause, and one project alone changes no code | `actual`: `not_started`, gap `build_failed` |
| How does a Tauri app start? | [tauri-start.md](tauri-start.md) | `daodan/core/premap/npm_start.py` (`_tauri`, `_tauri_targets`) | Not written | Not measured in this folder |
| How many projects of the corpus start? | [corpus-starts.md](corpus-starts.md) | `daodan/core/dynamic/app.py` | Not written | Not measured |
| Which profile mechanisms do real projects declare? | [profile-mechanisms.md](profile-mechanisms.md) | `daodan/core/premap/profiles.py`, `daodan/core/premap/compose.py` | Kubernetes, Kustomize and Skaffold always enter; any other mechanism enters with at least 3 real projects | Compose files and profiles, Kubernetes manifests and Helm enter; `*.tfvars` and CMake presets stay declared gaps |
| Do the official profile tools run offline in the container? | [profile-tools.md](profile-tools.md) | `daodan/core/container_runner.py` (`TOOLS["compose"]`, `TOOLS["profiles"]`) | Static binary, no network, at most 60 s and 1 GB, structured output with workloads, images and configuration | All four tools adopted: 20 of 24 probes exit 0, the other 4 fail with a readable cause |
| Do the rendered profiles reach the modules? | [kubernetes-profiles.md](kubernetes-profiles.md) | `daodan/core/premap/profiles.py` | Five tests on four public projects pass | 5 of 5 pass |
