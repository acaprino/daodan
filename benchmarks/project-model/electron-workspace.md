# Electron on a workspace

## Question

Does an Electron app that lives in one package of a workspace start, so that its window can be explored?

## Component

- `daodan/core/premap/npm_start.py` gives the start of a package with a `main` and the `electron` dependency: on the
  `webview` surface, with the `electron` pilot, with `needs_build` when the snapshot does not hold the `main` file.
- `daodan/core/dynamic/app.py` builds before the start with the build entry of the same folder (`builds.get(root)`)
  and launches the pilot.

## Method

- **Project:** `actual` (`examples/actual`), app in `packages/desktop-electron`.
- **Run:** [`modal_engine.py`](modal_engine.py) in fixture mode, which runs the pre-map and `dynamic.app.observe`
  on the folder, with a real Docker engine in a Modal Sandbox VM.
- **Rerun:**

  ```sh
  modal run benchmarks/project-model/modal_engine.py --fixture examples/actual --pilot electron \
      --out benchmarks/project-model/results/explore/engine-electron-actual.json
  ```

- **Parameters:** `--fixture`, `--pilot`.

## Decision rule

The app passes when it reaches the state of a started app with a window. When it does not, the result must be a gap
with the cause. One project alone changes no code: a correction enters only when the same cause is measured on
several projects ([corpus-starts.md](corpus-starts.md)).

## Result

Modal run `ap-PZJYM78YGb6i2VjulvhNxk`, measured on 2026-12-05 (the date is not in the results file), 426.3 s,
[`results/explore/engine-electron-actual.json`](results/explore/engine-electron-actual.json).

- The app of `packages/desktop-electron` (`declared_in: packages/desktop-electron/package.json#main`) is
  `not_started`.
- The gap is `build_failed`: `yarn run build` in `packages/desktop-electron` exits with code 1,
  `index.ts(15,38): error TS6305`. The types of `packages/loot-core` are not built.
- The other 8 gaps of the run are 3 `ci_step_not_run`, 1 `ci_step_incomplete`, 3 `toolchain_unavailable`
  (Node `24.22.1`) and 1 `file_withheld`.

## Limits

- The exploration builds only the folder of the start. It does not build the workspace packages that folder depends
  on.
- The measure is one project. How many projects share the cause is not measured.
