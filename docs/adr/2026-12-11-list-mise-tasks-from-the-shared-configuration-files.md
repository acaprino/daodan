# List mise tasks from the shared configuration files only

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

A project's mise tasks become command nodes of the commands boxes (`command_files`) and can run at
`run_and_observe`. mise reads several configuration files in a folder, and a project may hold them in any
subfolder. `find_modules` must know which files declare tasks and in which folder each file's tasks run.

## Decision

- The task files are the shared project configurations mise documents ("Config file locations"),
  `command_nodes.MISEFILES`: `mise.toml`, `.mise.toml`, `mise/config.toml`, `.mise/config.toml`,
  `.config/mise.toml`, `.config/mise/mise.toml`, `.config/mise/config.toml`. Their tasks run in the folder the
  configuration belongs to: the one that holds the file, or the one that holds its `mise/`, `.mise/` or `.config/`
  folder (`command_nodes.folder`).
- Each file is a list of its own, so several configurations in one folder give no duplicate tasks. The model source
  (`task_commands.mise`) runs `mise tasks ls --json --hidden` in the container; global tasks and tasks whose source is
  outside the project are discarded. Without the container, `command_nodes._mise` reads `[tasks]` from the file.
- Left out: the personal `*.local.toml` (kept out of version control), the `conf.d/*.toml` fragments and the
  `mise.<env>.toml` of an environment Daodan does not select.
- `.config` and `.mise` are among the dot folders the snapshot reads (`READ_DOT_DIRECTORIES`), so these files are in
  the inventory.

## Alternatives considered

- `mise config ls`: evaluated and not used; it lists the files in use for its working folder and the folders above,
  never a project's subfolders, so it cannot find them.

## Consequences

- A task defined only in a local, environment-specific or `conf.d` file is not offered.

## Evidence

- [Mise](../reference/build-tools/mise.md), «Limits and known gaps»
- [Task runners and containers on real projects](../../benchmarks/tool-coverage/task-runners-and-containers.md), Mise rows
- [`tests/test_command_nodes.py`](../../tests/test_command_nodes.py)

## Related

- [Install the most specific version of each declared toolchain, with mise, in the container](2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)
