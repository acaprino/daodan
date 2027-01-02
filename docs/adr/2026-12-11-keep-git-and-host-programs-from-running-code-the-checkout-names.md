# Keep Git and host programs from running code the checkout names

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

The file inventory and the container copy run Git on the host, inside the analysed project. A work tree's configuration,
and what it includes, can name programs Git runs: `core.fsmonitor` wherever Git reads the index, the hooks under
`core.hooksPath` (`post-index-change` where a command writes the index), and the clean and smudge filters
`.gitattributes` assigns to files, which `git status` runs on a changed file. On Windows, process creation and
`shutil.which` search the working directory before `PATH`, and a server's working directory is the analysed project, so
a bare `git`, `docker` or `uv` could start the project's own. Each would run project code on the host, which [Run the
analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md) forbids.
On 2026-12-09 the same rule was extended to the model engines' CLIs ([Accept hardening gaps inside the container
perimeter, never at the host
boundary](2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md)).

Since 2 January 2027 two more ways are known. A partial clone fetches an object that its store lacks for any command that
needs it, and its configuration names what the transport starts (`core.sshCommand`, an upload-pack, an `ext::` address, a
proxy, a credential helper). Since Git 2.54 a hook can be in the configuration itself (`hook.<name>.command`), out of
reach of `core.hooksPath`. Two ways went past the question about filters. `git check-attr` answers `unspecified` and
`unset` for a file without a filter, and also for one whose filter has that name. A `core.worktree` can send the question
to one repository and `git status` to another. The first needs no folder prepared by somebody else. A project can keep a
whole Git repository among its files, configuration included, and a plain clone brings it.

**Example.** The shop keeps a sample repository in `fixtures/sample.git`, whose `config` names a program for the filter
`unspecified`. A person clones the shop and analyzes that folder. Git would take it for the project's own repository and
start that program. With Daodan's options it starts nothing.

## Decision

- Every Git command on the host starts in `tree_scope.run_git`. Its options (`tree_scope.GIT_OPTIONS`) win over every
  configuration file, and Git passes them on to the commands it starts, a submodule's included. They leave no monitor of
  the files (`core.fsmonitor=`, empty because `false` is the name of a program before Git 2.36), no folder of hooks, no
  bundle to fetch, no program for a filter called `unspecified` or `unset`, and since Git 2.38 no repository that the
  project keeps among its files (`safe.bareRepository=explicit`).
- The fetch that Git starts by itself for a missing object ends at its first step. A question of Daodan names no
  transport, and it carries `-c fetch.parallel=-1`, a number which that fetch refuses when it reads its settings (since
  Git 2.29). Before, with a client certificate and `fetch.bundleURI`, it ran the configuration's credential helper before
  it looked at any transport.
- What no option closes is in the environment of that command: `GIT_NO_LAZY_FETCH=1`, `GIT_OPTIONAL_LOCKS=0`, so that no
  question writes the index, and `GIT_ALLOW_PROTOCOL`, which names the transports of the app's own clones or else a random
  word. The last is the one that holds on a Git that does not know the first.
  - It is never empty. An empty value allows the transport without a name (`::x`): Git runs `git remote-` for it, and an
    alias of the project's configuration can answer with a program. A fixed word would only move the hole to that word.
  - `-c protocol.allow=never` does not replace it: a project's own `protocol.ssh.allow` goes before it.
- Daodan runs no Git command that reads a file's content through a filter. Before `git status`,
  `source_files.git_info` asks `git check-attr filter`, which reads attributes and runs nothing; where a tracked file
  declares a filter, or Git does not answer, `status` does not run and `dirty` is `None` with `dirty_unknown` saying
  why (`FILTERED`, `UNASKED`). The question and `status` are both asked at the top of the work tree, and only where Git
  finds there the repository of the analyzed folder (`rev-parse --show-toplevel --absolute-git-dir`): elsewhere `dirty` is
  `UNASKED`. `status` asks no submodule and writes no index. The container copy reads Git's index
  (`ls-files --stage`) and packs the files itself (`container.tracked`, `copy_perimeter`), never through a checkout.
- The app lists and downloads a repository from its own work folder, never from the folder it was started in, whose
  configuration could name a credential helper (`repository._git`).
- Host programs resolve only from absolute `PATH` entries (`tree_scope.program`, and `engines._program` for the model
  engines), never from a bare name or the working directory. Engine CLIs start by default in an empty temporary folder.
- Each of these paths has a test on a project whose configuration, if run, leaves a mark.

## Alternatives considered

- `shutil.which` or a bare program name: both search the working directory first on Windows.

## Consequences

- A project whose tracked files declare a Git filter (Git LFS, for one) has no `dirty` flag; it is metadata, and
  nothing in the diff depends on it.
- A project with a `.git` needs a Git that answers for it: otherwise the copy is a gap (`container.work_tree_git`),
  since without Git it would carry what Git ignores.
- A program reachable only through a relative `PATH` entry is not found.
- In a partial clone, a question that needs an object that is not there goes without an answer, on every Git. Daodan
  never fetches it. Up to 0.2.1 Git did, by itself. The object can be the `.gitignore` of a folder outside a sparse
  checkout: then Git cannot say what it ignores, the manifest says so (`git_ignore` is `unavailable`) and the copy is a
  gap (`Perimeter.unanswered`). The person who trusts the folder runs `git status` in it once, and Git downloads the file.
  Git before 2.39 passes over that file instead: its rules do not count, and nothing says so.

## Evidence

- [Step 01 · `list_files`](../architecture/steps/01-list-files.md), «Mechanics»
- [Isolation gaps and limits](../architecture/services/container-and-egress.md#isolation-gaps-and-limits)
- [`tests/test_codebase_map_file_formats.py`](../../tests/test_codebase_map_file_formats.py) (a `.git/config` with
  `core.fsmonitor`, a filter and `core.hooksPath` that would leave a mark),
  [`tests/test_codebase_map_host_git.py`](../../tests/test_codebase_map_host_git.py) (every question of Daodan, on a
  project that names a program for each of these ways),
  [`tests/test_codebase_map_host_programs.py`](../../tests/test_codebase_map_host_programs.py) (planted binaries)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Accept hardening gaps inside the container perimeter, never at the host boundary](2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md)
- [Detect generated files only from `.gitattributes`](2026-11-27-detect-generated-files-only-from-gitattributes.md)
