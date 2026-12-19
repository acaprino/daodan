# Development

How a change to Daodan is checked, released and tested. The rules themselves are the owner's, in
[`AGENTS.md`](../AGENTS.md); this page describes the workflows and files that carry them.

For a new language, native tool, recorder or graph service, follow the
[analysis service playbook](architecture/analysis-playbook.md). It covers adapter selection, data contracts,
the Python API, AI calls and conformance tests.

## Local agents

Choose a profile by the source you want to maintain. Name it in your request and say whether you
want a report or an update. These profiles run on request. They do not schedule upstream checks.

| Profile | Example request |
| --- | --- |
| [stack-catalog](../.claude/agents/stack-catalog.md) | Compare Specfy with Daodan's Stack Analyzer and flag changes to [service IDs](reference/service-registry.md). |
| [secret-catalog](../.claude/agents/secret-catalog.md) | Check new Gitleaks rules against the [secret catalog](../daodan/secrets/README.md#maintenance) and report duplicates. |
| [startup-skills](../.claude/agents/startup-skills.md) | Compare `run-this-repo` and `repo-runner` with the revisions in the [startup skill register](reference/startup-skills.md). Report changes without editing files. |
| [planner-cards](../.claude/agents/planner-cards.md) | Recheck Daodan's [pytest card](reference/planner-cards.md) against the official pytest documentation. |
| [reference-intake](../.claude/agents/reference-intake.md) | Review a [reference case](reference/reference-corpus.md) against its pinned project commit. |

The first four have profiles in both Claude Code and Codex. The instructions live in
[.claude/agents](../.claude/agents). Each [Codex profile](../.codex/agents) points to the same brief
and inherits the session's permissions in a trusted project. `reference-intake` has a Claude profile only.
For direct maintenance, follow the relevant [catalog brief](../AGENTS.md#agenti-locali-per-i-cataloghi).
For corpus work, follow the [reference intake rules](../AGENTS.md#corpus-di-riferimento-examples).

## Nothing is built on the developer's machine

No build, lint or test that needs a build runs locally: no `cargo`, `tsc`, bundler, `npm run build` or `npm test`.
GitHub Actions does all of it. A change is pushed to `develop` and the result is read from the run (`gh run watch`,
`gh run view --log-failed`). A program needed locally is taken from a release or a workflow artifact, never built.
Documentation in Markdown has no automated check: it is reviewed by reading.

## Branches

| Branch | Role | Workflows that run on it |
| --- | --- | --- |
| `develop` | Integration: all work lands here | Verify on every push and pull request; a dev pre-release when started by hand |
| `main` | What is released | The release, on the merge of the pull request from `develop` |

A pull request into `main` is accepted only from `develop` (the check "version and changelog", below).

## Verify: the checks of `develop`

[`verify.yml`](../.github/workflows/verify.yml) runs on every push to `develop`, on every pull request into `develop`
and by hand. It reads its jobs from [`.github/verify.json`](../.github/verify.json) and runs them side by side. In a
job, the `prepare` commands stop at the first failure; every `checks` command runs even after one fails, and the job
fails when any did.

| Job | Runner | Prepare | Checks |
| --- | --- | --- | --- |
| `linux` | `ubuntu-latest` | `npm ci` in `viewer/` and a Python environment with pytest, NetworkX and the dependencies in [`verify.json`](../.github/verify.json) | Viewer type checks, tests, and `sigrid-check` on `src`, `app`, `start` and `pipeline`. Python checks cover module taxonomy, the reference corpus, security and versions, excluding `security_integration`. |
| `windows` | `windows-latest` (the default) | Creates `apps\desktop\start` | In `apps\desktop\src-tauri`: `cargo fmt --check` and `cargo clippy --locked --all-targets -- -D warnings` |

Verify stays small on purpose: the Python suites that need real tools run on Modal, and builds and browser tests run
in the release.

## Reference corpus tests

`tests/references/` holds the checkers of the reference corpus: the cases in `examples/<case>/`, each a project at a
pinned commit with the system map a person who knows it would draw. The checkers open files and run nothing. Their
tests are the Python part of Verify. The corpus and its layers are described in
[Reference corpus](reference/reference-corpus.md); the list of cases is [Real cases](real-cases/README.md), written by
`python tests/references/case_pages.py`.

## Release

[`release.yml`](../.github/workflows/release.yml) has three modes, decided by
[`release-plan.yml`](../.github/workflows/release-plan.yml) from the event and the branch. What is specific to Daodan
is in [`.github/release.json`](../.github/release.json), read by
[`.github/scripts/release.mjs`](../.github/scripts/release.mjs).

| Mode | Trigger | Result |
| --- | --- | --- |
| `develop` | Started by hand on `develop`: `gh workflow run release.yml --ref develop` | The pre-release `dev-<commit>`, with the version the files hold. A push to `develop` builds nothing |
| `pull-request` | A pull request into `main` | Only the check "version and changelog"; nothing is built |
| `main` | The merge into `main` | The release `v<version>`, with the section of `CHANGELOG.md` as its notes |

### What a release builds

- **The wheel** (job `wheel`, on Ubuntu, through `release-desktop.yml`), with the commands of `release.json`:
  1. `prepare`: `npm ci` and `npm run build` in `viewer/`; a check that the built pages in `daodan/assets` and
     `docs/pipeline` are the committed ones; Playwright's Chromium and `npm run test:ui`.
  2. `build`: `uv build --wheel --out-dir release`.
  3. `checks`: `tests/test_daodan_package.py` on the wheel, then an install of the wheel in a fresh environment and
     `daodan snapshot --help`.
- **The Windows window** (job `desktop`, on `windows-latest`): `Daodan.exe` beside a private Python 3.13 runtime that
  carries the wheel of the same checkout, tested with `tests/test_daodan_desktop.py` and zipped as
  `Daodan-<version>-windows-x64.zip`.

[`release-publish.yml`](../.github/workflows/release-publish.yml) makes one GitHub Release with the files of both jobs.
Nothing is published when a build fails. A release of `main` is published once: an existing tag of a stable version is
refused. Of the `dev-*` pre-releases the ten newest are kept.

### Raising the version

On `develop`, before the pull request into `main`:

1. `node .github/scripts/release.mjs bump <patch|minor|major>` writes the next version in `pyproject.toml` and in the
   entry of `daodan` in `uv.lock` (`files`, `locks` and `crates` of `release.json`).
2. `CHANGELOG.md` gets a section `## <version>`.

The check "version and changelog" refuses a pull request into `main` when it does not come from `develop`, has no
body, has a version that is not above the latest release, names a version that is already a tag, or has no non-empty
`## <version>` section in `CHANGELOG.md`.

## Modal: tests that need the real tools

Tests that install or run real tools (indexers, the stack-analyser release, a container engine, real projects) run in
Modal's Linux containers, not on the developer's machine and not in Verify.

- `python tests/modal_pytest.py <pytest arguments>` starts `modal run` on the same file. The container holds the
  checkout as it is on disk (`daodan`, `plugins`, `tests`, `examples`, `benchmarks`, `docs`), runs
  `python -B -m pytest` in it, streams the output and ends with pytest's exit code.
- `--shards N` splits the whole suite into N groups of about the same time (pytest-split, by the seconds in
  `tests/.test_durations`), each in a container of its own.
- `--command` runs one command in the same image instead of pytest, and `--fetch` brings back a file it wrote.
- Behind a proxy the launcher does not work, because it drops the proxy variables: install
  `modal[api-proxy-support]` and call `modal run tests/modal_pytest.py --args "<tests> -q"`.

A run starts from a cloud session or the owner's computer, with `MODAL_TOKEN_ID` and `MODAL_TOKEN_SECRET` in the
environment, and never from GitHub Actions: a hosted runner that starts Modal and waits for it is paid by the minute
to do nothing (AGENTS.md, «Modal si lancia da qui»). A run costs money and starts only when the owner asks for it.

| Run | Command |
| --- | --- |
| Every suite | `python tests/modal_pytest.py --shards 32 -q -n 2` |
| The proof: the real install of stack-analyser, with nothing of the project executed | `python tests/modal_pytest.py tests/test_codebase_map_host_programs.py tests/test_codebase_map_stack_analyser.py -q -rw` |
| Named test files | `python tests/modal_pytest.py <files> -q` |
| The `test_real_kiri_` tests, in a VM | `modal run tests/modal_engine_pytest.py --smoke MODULE_RUNTIME --args "tests/test_codebase_map_dynamic_app.py -k test_real_kiri_ -q"` |
| The measure of the UI edges and the accesses | `modal run benchmarks/ui-flows-auth/modal_measure.py --only <projects>` ([README](../benchmarks/ui-flows-auth/README.md#rerun)) |
| The Kiri corpus, in shards, and its report | `python benchmarks/module-runtime/corpus.py --out <folder>` ([README](../benchmarks/module-runtime/README.md#rerun)) |
| The five-project pilot | `python benchmarks/module-runtime/pilot.py --out <folder>` |
| The report alone, from the shards of a run | `python benchmarks/module-runtime/summarize.py --inputs <folder> --out <folder> --partial` |

### Checking projection through hidden nodes

1. To test the current checkout, run the [projection suites on Modal](../benchmarks/codebase-explorer/README.md#bounded-cycle-checks-on-modal-14-december-2026).
   They cover cycles, refusals, evidence, profiles and conditions.
2. To reproduce the [NetworkX comparison](../benchmarks/codebase-explorer/README.md#paired-projection-benchmark),
   run `modal run benchmarks/codebase-explorer/modal_projection.py` from the repository root.
   The launcher reads the two commits in `REVISIONS` from local Git history. Uncommitted changes
   to the projection modules do not enter this comparison. Omit `--out` to print the new measurements
   without overwriting the [recorded result](../benchmarks/codebase-explorer/results/projection.json).

## Live model tests through the internal gateway

Tests that call a real model are opt-in and go through Mukade, the suite's model gateway client
([ADR](adr/2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md)).

- [`.mukade/endpoints.json`](../.mukade/endpoints.json) holds three endpoint profiles for the internal gateway:
  `janura` (general runs), `janura-fast` (live smoke tests) and `janura-bench` (benchmarks). Each reads its key from
  the environment variable `JANURA_LLM_API_KEY`. No key is committed.
- [`tests/llm_gateway.py`](../tests/llm_gateway.py) reads the profiles, stages them into a `MUKADE_DATA_DIR` outside
  the repository and builds the test engines. Its commands `setup`, `check`, `models` and `ask` try the gateway by
  hand.
- A live test is marked `@pytest.mark.live_llm` (declared in `pyproject.toml`) and uses the fixtures `live_llm_env` or
  `live_llm_engine` of `tests/conftest.py`. It is skipped unless `DAODAN_LIVE_LLM=1` and `JANURA_LLM_API_KEY` are set.
- On Modal: `python tests/modal_pytest.py --live-llm` runs `tests/modal_live_llm.py`, an app and image of its own, with
  the key from the Modal secret `daodan-llm`.
- Nothing under `daodan/` names this folder or the gateway: the product ships with no endpoint configured.

## Suite update

[`suite.yml`](../.github/workflows/suite.yml) keeps the pins of Sigrid (the suite's design system and desktop
application shell) at its latest release. It runs every day, on demand (`gh workflow run suite.yml`) and on
a `repository_dispatch` of type `suite-release`. Driven by [`.github/suite.json`](../.github/suite.json), it:

1. moves the pins in `viewer/package.json`, `viewer/package-lock.json` and the `Cargo.toml` and `Cargo.lock` of
   `apps/desktop/src-tauri` (`.github/scripts/suite.mjs`);
2. when they changed, runs the `after` commands (`npm ci` and `npm run build` in `viewer/`), which rebuild the
   committed pages in `daodan/assets` and `docs/pipeline`;
3. commits to `develop` and starts `verify.yml` there, because a push made by a workflow starts none by itself.

[`libraries.yml`](../.github/workflows/libraries.yml) does the same weekly for `daodan/data/system-libraries.tsv` and
`daodan/data/system-pkgconfig.tsv`, the tables of Ubuntu's system libraries and pkg-config modules, rebuilt with
`python3 -m daodan.core.preparation.libraries`.
