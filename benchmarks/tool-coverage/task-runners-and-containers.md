# Task runners and containers on real projects

## Question

On public projects, do Make, Just, Mise, Task, Docker Compose, BuildKit and Zig give Daodan their commands, and does
step 7 build, start and test with them in the container?

## Component

- Models: `daodan/core/premap/make.py`, `task_commands.py` (Just, Mise, Task), `compose.py`, `dockerfile.py`,
  `zig.py`.
- Runs: `daodan/core/dynamic/runner.py` (the runner families and `stage_tests`), `daodan/core/dynamic/app.py`,
  `daodan/core/container.py` (the services beside a run).
- Cards: [task runners](../../docs/reference/build-tools/families/task-runners.md),
  [Docker Compose](../../docs/reference/build-tools/docker-compose.md),
  [BuildKit](../../docs/reference/build-tools/buildkit.md), [Zig](../../docs/reference/build-tools/zig.md).

Decisions: [Model Makefiles with Make's own database](../../docs/adr/2026-12-11-model-makefiles-with-makes-own-database-in-the-container.md),
[List Mise tasks from the shared configuration files](../../docs/adr/2026-12-11-list-mise-tasks-from-the-shared-configuration-files.md),
[Start Compose services from the resolved model](../../docs/adr/2026-12-22-run-ci-and-compose-services-with-their-consuming-modules.md),
[Build the Dockerfile stage a CI names as a test](../../docs/adr/2026-12-06-build-the-dockerfile-stage-a-ci-names-as-a-test-read-with-buildx.md),
[Name environment files with one rule](../../docs/adr/2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md).

## Method

Tests of [`tests/test_real_native_task_tools.py`](../../tests/test_real_native_task_tools.py) and
[`tests/test_zig_build_steps.py`](../../tests/test_zig_build_steps.py), on Modal with Daodan's engine, on public
repositories at pinned commits. A host outside the default policy is approved once, for that checkout only.
[replay-and-scope.md](replay-and-scope.md) has the commands that replay the folder.

## Decision rule

A row passes when the tool's own model names the command at its file (and line where the tool gives one), and the
run in the container ends with what the case checks: an executable, an imported image, a test result or a port that
answers. A failure the project causes must be a gap with its cause, not a pass.

## Result

| Tool | Project | Result | Provenance |
| --- | --- | --- | --- |
| GNU Make | `antirez/kilo` | The model names `kilo` at `Makefile:3`; `make kilo` produces the executable. | [`native-real.json`](results/native-real.json), Modal `ap-0vKoWnnQNSzWdzBbNSx4d4` |
| GNU Make, step 7 | `cesanta/mongoose`, `madler/zlib` | `mongoose`: built with `make example`, started with `make all`, port 8000 answers. `zlib`, whose `configure` writes the Makefile: `check` cited at `Makefile.in:80`, no `command_origin_missing`; `./configure` then `make check` under Callgrind exits with 0 and gives 309 call sites. | [`task-runners.json`](results/task-runners.json), Modal `ap-gDVXyRJ3yACQIioNW2r8rS` |
| Just | `casey/just` | The model names `quine` at `justfile:140`; `just quine` compiles and compares the output with the original. | [`native-real.json`](results/native-real.json) |
| Just, step 7 and imports | `pivoshenko/catppuccin-startpage`, `thechangelog/pipely` | `just run-dev-server` (Just 1.59.0): port 8000 answers. The 16 recipes a justfile of `pipely` imports from `../../just/fly.just` are cited in that file; 2 recipes of `flyctl.just` and `op.just` have no line. | [`task-runners.json`](results/task-runners.json) |
| Mise | `alexrios/uuid` | The model names `test` at `.mise.toml:9`; `mise run test` runs the project's Zig tests. | [`native-real.json`](results/native-real.json) |
| Mise, step 7 | `atomfinger/brunost`, `NeckBeardPrince/nes-outage-status-checker` | The preparation installs Zig 0.16.0 and Python with Mise; `demo:start` answers on port 8765. The second project answers on port 8000 with `serve`. | [`task-runners.json`](results/task-runners.json) |
| Task | `go-task/task`, `CircleCI-Public/chunk-cli` | The CLI resolves `sleepit:run` (`Taskfile.yml:126`); Daodan builds and runs `sleepit version`. `task build` of the second project produces `dist/chunk`. | [`native-real.json`](results/native-real.json), [`native-verified-task.json`](results/native-verified-task.json) |
| Task, step 7 and names | `RemyVim/ink-if-story-template`, `koaning/arxiv-frontpage` | `task serve` (Task 3.55.0): port 8000 answers. The lower-case `taskfile.yml` is listed by Task (`index` at line 4). | [`task-runners.json`](results/task-runners.json) |
| Docker Compose | `docker/awesome-compose` (`flask`) | The CLI resolves the model; Daodan keeps the command of the service `web`, the image is built and imported, and the service answers on port 8000. | [`compose-runtime.json`](results/compose-runtime.json), Modal `ap-cM7Tz1H8wtDcInLMxexVpk` |
| Docker Compose, environment | `open-telemetry/opentelemetry-demo`, `sissbruecker/linkding`, `chrisvel/tududi` | `otel-demo` resolves whole. `linkding` resolves with the example `.env.sample` in place of the missing `.env`. `tududi` asks for `DB_PASSWORD`: Daodan falls back to the list of services, with partial nodes and the gap of the configuration. | [`compose-runtime.json`](results/compose-runtime.json) |
| Docker Compose and BuildKit, one module | `open-telemetry/opentelemetry-demo`, `cart` | The Dockerfile `src/cart/src/Dockerfile` belongs to the module `cart`, with the build context at the root. `docker compose up cart` starts after `flagd` (`service_started`), `otel-collector` (`service_started`) and `valkey-cart` (`service_healthy`). The image is built; the service answers `SERVING` over gRPC with `flagd` and `valkey-cart` ready and `otel-collector` failed. The .NET tests of the module pass 3 of 3. | [`compose-runtime.json`](results/compose-runtime.json) |
| BuildKit | `docker/awesome-compose` (`flask`) | Daodan reads the Dockerfile, builds and imports the image. | [`native-real.json`](results/native-real.json) |
| BuildKit, Containerfile | `jelmer/xandikos` | A `Containerfile` alone is read as `docker build -f Containerfile .`, built, imported and started; port 8000 answers. | [`buildkit-containerfile.json`](results/buildkit-containerfile.json) |
| BuildKit, test stage a CI step builds | `mrc-ide/covid-sim`, `BretFisher/docker-ci-automation` | The stage `test` a workflow step builds by name is read as Buildx reads the step and built by step 7; its `RUN` instructions pass on both. | [`buildkit-ci-stages.json`](results/buildkit-ci-stages.json), Modal `ap-CcXxRNK3cWfect0BLP5KoZ` |
| Zig | `mitchellh/libxev`, `ziglibs/ini` | See [zig-build-steps.md](zig-build-steps.md). | |

How many projects declare their test stage as a build target (7 of 10, rule written before the measure on
2026-12-06) is in [`buildkit-test-stages.json`](results/buildkit-test-stages.json). The copy of example `.env` files
is measured in [`../box-context/results/compose-env.json`](../box-context/results/compose-env.json). Helm, Kustomize
and Skaffold are in [`../project-model/kubernetes-profiles.md`](../project-model/kubernetes-profiles.md).

The other results files record no date.

## Compose build arguments

**Question.** Can step 4 recover a service build when Compose keeps `build.args` as a
list in the model read with `--no-interpolate`? For example, Cedar's browser service
sets `MODE=preview` in an override. The API service uses a map. Losing the browser
argument used to discard both builds.

**Rule fixed before replay.** Require the same JSON type error on two pinned projects.
After the change, require the correct Dockerfile, argument and BuildKit stages on each.
Preserve existing maps, bare names, empty values, embedded equals signs and protection
of tracked environment values. This checks build discovery only.

On 23 December 2026 the [unmodified reader](https://modal.com/apps/alfio-caprino/main/ap-xcuNQiLHica1GX6qHo83Sx)
failed both checks at `171abe9d9`. The [same two tests](https://modal.com/apps/alfio-caprino/main/ap-hrLwY126KLJ1EwD5GugGbp)
passed with Compose Go's [NewMappingWithEquals](https://github.com/compose-spec/compose-go/blob/v2.16.1/types/mapping.go).
The [BuildKit helper](../../daodan/core/premap/dockerfile_stages.go) still uses Compose for
merging and interpolation. A tracked variable in an argument name leaves a gap for that
service. The pre-map refreshes the BuildKit facts once using cache key v10.

| Checkout | Service | Recovered Dockerfile | Build argument | Stages |
| --- | --- | --- | --- | ---: |
| [Full Stack FastAPI](https://github.com/fastapi/full-stack-fastapi-template/blob/aabb90126964a164e02aff39e7c385bb0598236d/compose.override.yml) | playwright | `frontend/Dockerfile.playwright` | `NODE_ENV=production` | 1 |
| [Pocket ID](https://github.com/pocket-id/pocket-id/blob/6f00a50bc603812d68d9e44ceed7ccd17fae9028/packages/tests/setup/docker-compose.yml) | pocket-id | `docker/Dockerfile` | `BUILD_TAGS=e2etest` | 3 |

```sh
modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args 'tests/test_real_native_task_tools.py::test_real_compose_list_args_reach_buildkit -q' --report benchmarks/tool-coverage/results/compose-build-args.json
modal run tests/modal_engine_pytest.py --smoke PREMAP --args 'tests/test_codebase_map_premap_dockerfile.py -q'
```

The [two receipts](results/compose-build-args.json) contain the public arguments.
The [helper and Docker tests](https://modal.com/apps/alfio-caprino/main/ap-k7LMPlaoFqaclladv6x3Xa)
ran Go vet and the Go tests in Kiri, compared the three existing stage fixtures and
checked redaction with a tracked `.env`. Of 59 Python checks, 57 passed in that VM.
[Image pinning](https://modal.com/apps/alfio-caprino/main/ap-RqqORR7g1LXdKiVWo21N8b) required
the module runtime flag and [Alpine output collection](https://modal.com/apps/alfio-caprino/main/ap-VKHCW94gzztf3npRXJcEEq)
required the Modal client. Both passed in their respective environments.

## Limits

- The count of 207 Taskfiles among which the CLI resolves `sleepit:run` is in no results file.
- The grammar Daodan reads Just with gives no line for a recipe under `[private]` on a variable (the 2 uncited
  recipes of `pipely`).
- `otel-collector` fails in the measure: it has no Docker socket and no `/hostfs`. `cart` does not wait for it.
- [`compose-env-fallback.json`](results/compose-env-fallback.json), [`compose-env-native.json`](results/compose-env-native.json),
  [`otel-cart.json`](results/otel-cart.json) and [`otel-cart-tests.json`](results/otel-cart-tests.json) hold earlier
  measures of the same cases; the rows above do not use them.
