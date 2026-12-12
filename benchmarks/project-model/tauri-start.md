# Start of a Tauri app

## Status

Not measured in this folder. No run on a real Tauri project and no results file exist here.

## Question

Can Daodan start a Tauri app without reading Tauri's configuration itself, and show the page the app serves as well
as its window?

## Component

`daodan/core/premap/npm_start.py`:

- `_tauri` gives a start when a package has a `tauri` script that is Tauri's own CLI with no subcommand, beside a
  `src-tauri` folder with a `Cargo.toml` and one of the configurations the CLI reads (`TAURI`: `tauri.conf.json`,
  `tauri.conf.json5`, `Tauri.toml`). The start is `<runner> run tauri dev --no-watch` (with `--` for npm), on the
  `webview` surface with the `tauri` pilot.
- `_tauri_targets` gives a `targets` entry for each mobile platform a `src-tauri` folder declares (`TAURI_MOBILE`:
  the platform configuration files, or `gen/android` and `gen/apple`). `daodan/core/dynamic/app.py` turns each into
  an `ui_execution_deferred` gap and still explores the desktop window and the web page.

## The configuration and the page

Daodan does not read the Tauri configuration: the CLI does. The pre-map checks only that the configuration file is
in the snapshot. A package that also serves a page (`dev` or `start` script) starts with that script, and the window
is the other choice. A package that serves no page starts with the window alone.

## Method

The behaviour is covered by tests on written fixtures, with no real project:

- `tests/test_codebase_map_premap_npm_start.py`: the start by the CLI's script, the order of page and window, the
  mobile targets.
- `tests/test_codebase_map_dynamic_app.py`: what the container needs to compile the window, and the deferred gaps
  of the mobile targets.

A measure on a real project would run as [electron-workspace.md](electron-workspace.md) does, with `--pilot tauri`.

## Decision rule

Not written.

## Result

None.
