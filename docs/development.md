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
| [stack-catalog](../.claude/agents/stack-catalog.md) | Compare Specfy with Daodan's Mercury and flag changes to [service IDs](reference/service-registry.md), or check OSV-SCALIBR's lockfile readers against the [pinned revision](upstream-gaps.md#updating-the-lockfile-readers-from-osv-scalibr). |
| [secret-catalog](../.claude/agents/secret-catalog.md) | Check new Gitleaks rules against the [secret catalog](../daodan/secrets/README.md#maintenance) and report duplicates. |
| [startup-skills](../.claude/agents/startup-skills.md) | Compare `run-this-repo` and `repo-runner` with the revisions in the [startup skill register](reference/startup-skills.md). Report changes without editing files. |
| [planner-cards](../.claude/agents/planner-cards.md) | Recheck Daodan's [pytest card](reference/planner-cards.md) against the official pytest documentation. |
| [reference-intake](../.claude/agents/reference-intake.md) | Review a [reference case](reference/reference-corpus.md) against its pinned project commit. |

The first four have profiles in Claude Code, Codex and Google Antigravity. The [Codex profiles](../.codex/agents)
and [Antigravity subagents](../.agents/agents) use the instructions after the YAML header in
[.claude/agents](../.claude/agents). `reference-intake` has a Claude profile only.
For direct maintenance, follow the relevant [catalog brief](../AGENTS.md#agenti-locali-per-i-cataloghi).
For corpus work, follow the [reference intake rules](../AGENTS.md#corpus-di-riferimento-examples).

**Example.** Open Daodan in a trusted Google Antigravity workspace and ask “Delegate a read-only review of
Renovate and OSV-SCALIBR to `stack-catalog`.” In the CLI, open `/agents` to see the delegated task.
The parent receives the report and handles any publication.

Codex inherits the session's permissions in a trusted project. Antigravity [discovers](https://antigravity.google/docs/customization-discovery/)
the four profiles as [subagents](https://antigravity.google/docs/subagents/) only. They request sandboxed
commands and list the tools they need explicitly. The parent session sets the permission limits.
Claude's command hooks apply only in Claude Code.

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

Verify stays small on purpose: a proof with the real tools starts by hand ([Real proofs](#real-proofs)), and builds and
browser tests run in the release.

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

## Real proofs

A test that needs the real thing (a tool in a container, WSL 2, Daodan's window) runs on GitHub Actions, in a workflow
started by hand. It starts only when the owner asks for it, in that request
([rule](../AGENTS.md#prove-vere-su-github-actions-mai-su-modal-la-regola-del-proprietario-2026-12-26)). It costs
nothing: the repository is public and the runners are the standard ones.

| Proof | Command |
| --- | --- |
| [Mercury with the inventory and the folder comparison](../benchmarks/stack-coverage/README.md#directory-evidence) | `gh workflow run mercury.yml --ref develop -f inventory=true` for the integration tests. Use `-f inventory_filter=folder_evidence` to narrow them. For the corpus use `-f folders=all` alone, or `-f folders=atuin` for one case. |
| Real containers on Windows: how far each of 17 tools is, «Avvia» and «Spegni» | `gh workflow run windows-containers.yml --ref develop` |
| [Compare three contexts for the same 20 service hosts](../benchmarks/service-hosts/README.md#which-lines-should-accompany-a-call) on Windows with Janura, without running project code | `gh workflow run windows-containers.yml --ref develop -f host_context=compare` |
| [Compare the same sites with and without configuration values](../benchmarks/service-hosts/README.md#what-does-the-configuration-value-add) on Windows with Janura | `gh workflow run windows-containers.yml --ref develop -f host_context=configuration` |
| [Capture stack questions in Kiri and compare on Janura](../benchmarks/step4-value/README.md#which-technology-questions-does-the-evidence-support) | `gh workflow run windows-containers.yml --ref develop -f stack_case=all` and add `-f stack_run=CAPTURE_RUN_ID` for replay |
| One of those tools | `gh workflow run windows-containers.yml --ref develop -f 'tests=tests/test_tool_progress.py -k "real_container and maven"'` |
| Next.js routes, one version ([all the cases](../benchmarks/tool-coverage/version-cases.json)) | `gh workflow run windows-containers.yml --ref develop -f 'tests=tests/test_next_versions.py -k "routers-14.2.35"'` |
| The windows of Rust, .NET (Avalonia, Uno and GirCore), Go, Gradle, Maven, Qt with CMake, GTK with Meson in C, Python and JavaScript, and a desktop entry ([decision](adr/2026-12-27-read-the-window-of-a-start-from-its-build-tool-and-its-desktop-entry.md)) | `gh workflow run windows-containers.yml --ref develop -f 'tests=tests/test_desktop_languages.py -k real_window'` |
| The window of one real project of the corpus ([README](../benchmarks/window-starts/README.md#real-projects-from-the-source-to-the-window)) | `gh workflow run windows-containers.yml --ref develop -f 'tests=tests/test_real_windows.py -k alacritty'` |
| Daodan's own container engine | `gh workflow run windows-containers.yml --ref develop -f 'tests=tests/test_codebase_map_container.py -k RealEngineSmokeTest'` |
| A suite of cargo-nextest, through the whole analysis: an invented shop, or Neovide ([decision](adr/2026-12-27-observe-nextest-suites-with-cargo-test-under-callgrind.md)) | `gh workflow run windows-containers.yml --ref develop -f 'tests=tests/test_cargo_nextest.py -k "real_suite and shop"'` |
| What Callgrind costs, by phase, on one project ([README](../benchmarks/recording-time/README.md)) | `gh workflow run windows-containers.yml --ref develop -f 'tests=tests/test_recording_time.py -k "lldap and recorded"'` |
| What step 4 finds with no model, one case or one of 32 shards of the corpus ([README](../benchmarks/step4-baseline/README.md#in-kiri-on-github-actions)) | `gh workflow run windows-containers.yml --ref develop -f 'tests=benchmarks/step4-baseline/test_baseline.py -k "container and s07-linkding"'` |
| `.35` against the reviewed Mercury candidate, steps 1 to 4, one pair or a list ([README](../benchmarks/mercury-kiri/README.md#compare-a-reviewed-candidate-with-35)) | `gh workflow run windows-containers.yml --ref develop -f 'tests=benchmarks/mercury-kiri/candidate.py::test_pair[ab-commerce]'` |
| Which project SDKs MSBuild imports and what a restore selects, on one of eight .NET projects ([README](../benchmarks/mercury-kiri/README.md#nuget-project-sdks)) | `gh workflow run windows-containers.yml --ref develop -f 'tests=benchmarks/mercury-kiri/native/test_05_nuget.py::test_real_case[zlib]'` |
| What Maven itself says of the BOMs, the profiles and the versions of a project, on two projects and on invented ones | `gh workflow run windows-containers.yml --ref develop -f 'tests=benchmarks/mercury-kiri/native/test_04_maven.py'` |
| The images, the runtimes and the sources that did not end, on one of nineteen projects ([README](../benchmarks/mercury-kiri/README.md#names-and-toolchains-by-rule)) | `gh workflow run windows-containers.yml --ref develop -f 'tests=benchmarks/mercury-kiri/native/test_06_copertura.py::test_real_case[caprine]'` |
| What Go and Cargo select in a workspace, beside what Daodan reads | `gh workflow run windows-containers.yml --ref develop -f 'tests=benchmarks/mercury-kiri/native/test_go_cargo.py -k "navidrome"'` |
| That BuildKit and Compose name the same images as a scan without a container, on an invented shop | `gh workflow run windows-containers.yml --ref develop -f 'tests=benchmarks/mercury-kiri/native/test_14_docker.py'` |
| Where step 5 spends its time on one of 30 projects, phase by phase, and where a program that does not end is ([README](../benchmarks/scip-indexing/README.md)) | `gh workflow run windows-containers.yml --ref develop -f 'tests=benchmarks/scip-indexing/replay.py::test_replay[3]'`, or `test_where[3]` for the second |
| Daodan's window on a real project ([README](../benchmarks/app-on-windows/README.md)) | `gh workflow run windows-app.yml --ref develop -f version=<release>` |
| A version to try ([Release](#release)) | `gh workflow run release.yml --ref develop` |

**Example.** The reader of Maven's progress changes, and the owner asks for the proof. The second command turns
Daodan's Linux machine on, runs Maven on a project of four tests in a real container and prints
`COUNTS maven [[('tests', 0, 4), ('tests', 1, 4), ('tests', 2, 4), ('tests', 3, 4)], []]`. If the count stood still at 0,
the run would fail.

- `tests` is pytest's own command line: files, `-k`, `-m`. The run keeps for 14 days the logs a test writes under
  pytest's `tmp_path`.
- `<release>` is the tag of one of the [releases](https://github.com/acaprino/daodan/releases). Only the ten newest `dev-*` stay:
  `release.yml` makes a new one.
- The same start by REST, for a cloud session, is
  `gh api -X POST repos/acaprino/daodan/actions/workflows/windows-containers.yml/dispatches -f ref=develop -f 'inputs[tests]=<files> -k <names>'`.
- A test that waits for a variable `DAODAN_<NAME>_SMOKE` is skipped without it, and the run is green all the same. The
  workflow sets every one. Started elsewhere, read what was skipped (`-rs`).
- A suite that needs no real tool runs in a cloud session: `python -B -m pytest <files> -q`. It needs
  `daodan/core/requirements.txt` plus `pytest`, `keyring`, `tree-sitter-python`, `mcp`, `hypothesis` and `pillow`.
  `test_planner_context.py`, `test_module_commands.py` and `test_module_runtime_report.py` also need `modal`: they
  import a benchmark's launcher, and importing it starts nothing.
- Many of the other container suites are partly red there: nobody answers their requests for the network
  ([tests known to be red](../benchmarks/minimum-product/findings.md#tests-known-to-be-red)).
- Some proofs exist only as a script for Modal, which is not used any more. They wait for their
  [conversion](backlog.md#8-prove-che-aspettano-la-conversione-da-modal), and their `modal run` is not started.

### Checking projection through hidden nodes

1. To test the current checkout, run
   `python -B -m pytest tests/test_map_contraction.py tests/test_graph_algorithms.py tests/test_projection_semantics.py -q`.
   The three suites cover cycles, refusals, evidence, profiles and conditions.
2. The [NetworkX comparison](../benchmarks/codebase-explorer/README.md#paired-projection-benchmark) keeps its
   [recorded result](../benchmarks/codebase-explorer/results/projection.json). Its script waits for the same conversion.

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
- `python tests/llm_gateway.py setup` downloads the `mukade` program on Windows. No release has one for Linux: the run
  there waits for its [conversion](backlog.md#8-prove-che-aspettano-la-conversione-da-modal).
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

[`libraries.yml`](../.github/workflows/libraries.yml) does the same weekly for `daodan/data/system-libraries.tsv`,
`daodan/data/system-pkgconfig.tsv` and `daodan/data/system-cmake.tsv`, the tables of Ubuntu's system libraries, pkg-config
modules and CMake packages, rebuilt with `python3 -m daodan.core.preparation.libraries`.
