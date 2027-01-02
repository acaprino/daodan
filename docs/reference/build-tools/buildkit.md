# BuildKit (Dockerfile)

BuildKit is Docker's build engine and the official parser of Dockerfiles. Family:
[Kubernetes profiles](families/kubernetes-profiles.md#docker-compose-and-buildkit), from which it differs: it
reads build stages, and step 7 builds images.

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | base images and build stages from the container model in step 4; command nodes (`build:<service>`); step 5 index of a C++ or Go unit only its Dockerfile builds; step 7 build and start of images, and build of the stage a CI names. No restore |
| Official site | [docs.docker.com/build/buildkit](https://docs.docker.com/build/buildkit/) · [github.com/moby/buildkit](https://github.com/moby/buildkit) |
| Pinned version | reading: Go modules `github.com/moby/buildkit` `v0.35.1` and `github.com/docker/buildx` `v0.39.1` (`VERSION`, `BUILDX` in `daodan/core/premap/dockerfile.py`, locked by `go.mod` and `go.sum` beside it). Building: the rootless image pinned by digest, `BUILDKIT_IMAGE` in `daodan/core/container.py` |
| Trigger files | every file Linguist calls a Dockerfile (`Dockerfile`, `Containerfile`, `*.Dockerfile`, `*.containerfile`); the Dockerfile of each `build:` of a Compose file; a `docker` build command or a `docker/build-push-action` step in a GitHub workflow |
| `build-tools.json` gate | none: the source runs on every project |

## In the pipeline

Images follow BuildKit’s expanded stages: the ones a stage starts from, the ones a `COPY --from` copies from and the ones
a `RUN --mount` mounts. Each external repository is a package, at the line of the first stage that starts from it, else of
the first instruction that copies from it or mounts it. A stage, its position and `scratch` supply no package. The tag
that BuildKit expands also gives a runtime, so `ARG GO=1.27` with `FROM golang:${GO}` states Go 1.27. An image that a
build only copies from or mounts gives a runtime where no base of that file gives one of the same tool. A CI target that
inherits the first stage has `base_stage` equal to zero. An unresolved base produces a `model_partial` gap. A fast scan
takes the images that Mercury read, with the defaults of the arguments above the first `FROM` and without the values a
build receives ([example](../tool-playbook.md#images-compose-and-kubernetes)).

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | container, `phase: "execute"`, tool `daodan-dockerfile` | BuildKit's frontend parses each Dockerfile (stages, instructions with their lines, words expanded with `ARG` and `ENV`, the ignore file); Buildx's `build` command reads a CI step's `docker` command. No instruction runs | `docker_builds`; `starts` with `mode: "image"` (port from the first TCP `EXPOSE` of the target stage and its parents, expanded as BuildKit expands it when it dispatches the instruction); `tests` with runner `buildkit` for a CI build that names a stage (`--target`); `command_files` with `build:<service>` nodes |
| 5 `link_calls` | container | `docker_build.plan` reproduces a stage's instructions in the preparation, on the stage's base image by digest, where CMake or Go builds only inside a Dockerfile; the indexer then runs on what it leaves (`indexers/clang.py`, `indexers/go.py`; [ADR](../../adr/2026-12-06-widen-dockerfile-stage-replay-only-with-an-indexer-that-reads-it.md)) | the index of that unit, with `docker` provenance |
| 7 `run_and_observe` | container: a rootless `buildkitd` and a `buildctl` client on the run's internal network, behind its proxy | builds each `mode: "image"` start and loads the image, which then starts as a service in the pod ([Docker Compose](docker-compose.md)); builds the stage a CI names, whose `RUN` instructions are the check ([ADR](../../adr/2026-12-06-build-the-dockerfile-stage-a-ci-names-as-a-test-read-with-buildx.md)) | image `daodan-app-<token>`, removed with the run; `dynamic-runs/stages/stages.json` with each stage `passed`, `failed` (with the line) or `not_started` |

The daemon runs as user `1000:1000` with all capabilities dropped but `SETUID` and `SETGID`, seccomp and AppArmor
unconfined, and not privileged (`BUILDKIT_FLAGS`;
[ADR](../../adr/2026-11-30-run-the-rootless-buildkit-daemon-unconfined-as-a-documented-exception.md)). The client
runs with Daodan's unprivileged flags.

## Commands Daodan runs

- **Step 4, building the helper.** Go `1.27.3`, with no network: Daodan downloads the helper's Go modules on the
  host (`preparation/go_modules.py`) and carries them in as one archive, and Go checks each against `go.sum`.

  ```sh
  mkdir -p /daodan/state/dockerfile /daodan/state/dockerfile-modules \
    && tar -xf /daodan/state/in/go-modules.tar -C /daodan/state/dockerfile-modules \
    && rm -f /daodan/state/in/go-modules.tar \
    && cp /daodan/state/in/dockerfile_stages.go /daodan/state/dockerfile/main.go \
    && cp /daodan/state/in/go.mod /daodan/state/in/go.sum /daodan/state/dockerfile/ \
    && cd /daodan/state/dockerfile \
    && CGO_ENABLED=0 GOFLAGS=-mod=readonly GOTOOLCHAIN=local GOPROXY=file:///daodan/state/dockerfile-modules \
       go build -o /daodan/state/tools/bin/daodan-dockerfile . \
    && rm -rf /daodan/state/dockerfile-modules
  ```

- **Step 4, reading.** The builds of a Compose file, with every profile's services and no service's `env_file`
  read (the helper runs `docker-compose --profile '*' config --format json --no-env-resolution`: a build reads none,
  and no copy of an example is needed), and of each secondary Compose file for the services it adds; a CI step's
  command in the step's folder; then a Dockerfile alone (its folder the context, no argument), only where no Compose
  file and no CI step builds it:

  ```sh
  cd <folder> && exec daodan-dockerfile --compose <compose file>...
  daodan-dockerfile --cli <the step's docker words>
  daodan-dockerfile <Dockerfile> '{}'
  ```

  Compose can keep `build.args` as a list in the model read with `--no-interpolate`.
  The helper uses [Compose's own mapping](https://github.com/compose-spec/compose-go/blob/v2.16.1/types/mapping.go)
  to match entries with the resolved model. A bare name, an empty value and a value containing
  `=` stay distinct. Tracked environment values stay symbolic. A name that depends on a tracked
  variable leaves a gap for that service. See the [two project checks](../../../benchmarks/tool-coverage/task-runners-and-containers.md#compose-build-arguments).

  A service only a profile starts is a build and no start of its own: its `profiles` fact holds it, as in
  [Docker Compose](docker-compose.md). A CI build that names no stage is an image start with the step's context and
  arguments, once where two steps build it. The helper reads a context's ignore file once for all the services that
  build it.

- **Step 7, building.** The daemon, then the client, whose output is piped into the engine's `load`:

  ```sh
  buildkitd --addr tcp://0.0.0.0:1234 --oci-worker-no-process-sandbox
  buildctl --addr tcp://<daemon>:1234 build --progress=plain --frontend dockerfile.v0 \
    --local context=<context> --local dockerfile=<folder> --opt filename=<name> \
    [--opt target=<stage>] [--opt build-arg:<name>=<value>]... \
    --output type=docker,name=<tag>
  ```

  Both containers mount the run's resolver over `/etc/resolv.conf`
  ([the run's firewall](../../architecture/services/container-and-egress.md#one-run-run_once)), and the build gets
  no proxy argument. BuildKit gives each `RUN` the nameservers of the daemon's `resolv.conf` that are not loopback
  addresses, so a `RUN` and a base-image pull ask the run's proxy. `<daemon>` is the daemon's address: the run's
  resolver answers no name of one label.

## Progress

[`undocumented`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool).

[`--progress=rawjson`](https://docs.docker.com/reference/cli/docker/buildx/build/) is meant for programs and carries the
steps completed and the bytes of each layer. No page describes its fields, which are only in BuildKit's source, and the
number of steps can grow while the build is solved. Daodan builds with `--progress=plain` and reads its output at the end.

## Code

- [`daodan/core/premap/dockerfile.py`](../../../daodan/core/premap/dockerfile.py) and
  [`dockerfile_stages.go`](../../../daodan/core/premap/dockerfile_stages.go): the `buildkit` source and its
  helper.
- [`daodan/core/premap/mercury_ci.py`](../../../daodan/core/premap/mercury_ci.py): `_ci_builds`, the `ci_builds`
  facet.
- [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py): `TOOLS["daodan-dockerfile"]`,
  `DOCKERFILE`.
- [`daodan/core/docker_build.py`](../../../daodan/core/docker_build.py): the stage replay of step 5.
- [`daodan/core/container.py`](../../../daodan/core/container.py): `build_image`, `BUILDKIT_IMAGE`,
  `BUILDKIT_FLAGS`, `BUILDKIT_ARGS`, `remove_image`.
- [`daodan/core/dynamic/runner.py`](../../../daodan/core/dynamic/runner.py) (`_build_images`, `image_service`,
  `stage_tests`) and [`dynamic/app.py`](../../../daodan/core/dynamic/app.py).

## Limits and known gaps

- **`model_failed`.** A Dockerfile BuildKit does not read, a Compose file Compose does not read (with the
  variables found unset), or a CI build Buildx does not read.
- **`model_partial`, base image unresolved.** A `FROM` whose name uses an argument with no value (an `ARG` without
  a default, or a platform argument such as `TARGETARCH`, which depends on the machine that builds) and is then no
  image reference: the gap names the arguments. Where the repository depends on them, the helper leaves the stage's
  `base` empty, so no reader takes what is left (`/app:1`, `build-`) for an image: the stage gives no package, no
  image to the stack and no base image in the system brief. Where the tag alone lacks its value (`node:${V}`), the
  helper finds the same repository with the arguments given two different words, by BuildKit's lexer and the
  reference parser, and keeps the base. BuildKit lists unset variables even where a shell default supplies
  their value. The helper probes each lookup separately with BuildKit's lexer. Only an insertion that leaves
  the rest of the expansion unchanged counts as a missing value. For `${REGISTRY:-docker.io}/library/node:${V}`
  the base stays `docker.io/library/node:`, the package is `node`, and the gap names only `V`.
  BuildKit's `SkipUnsetEnv` preserves the operator for each lookup. The helper asks compose-go
  whether that lookup applied an empty default. Both `${PREFIX:-}node:$V` and
  `${PREFIX-}node:$V` keep `node` and report only `V`.
  Where empty defaults are the only lookups left, as in `node:${TAG:-}`, the gap names them.
  If expansion fails on a required argument, the gap keeps the unset names BuildKit reported.
- **The helper's own test** (`dockerfile_stages_test.go`) runs only in the container, beside the helper's build,
  in the smoke run of `tests/test_codebase_map_premap_dockerfile.py` (`DAODAN_PREMAP_SMOKE=1`).
- **CI commands not read.** A `docker` command of a CI step is read past the variables set before it and the
  wrappers `sudo`, `env`, `exec`, `command`, `time` and `nohup` with their options (`compose.programs`); with
  `-v` or `-V`, `command` looks Docker up and runs nothing, and nothing is read. Compose's `up` behind a wrapper's
  options is not read: it is a `compose_not_read` gap ([Docker Compose](docker-compose.md)). A build with a word
  the shell or the CI computes (`$`, a backtick, `${{ }}`), or with no whole syntax tree (an open quote), is read
  as written where Buildx reads it and places no computed word in what BuildKit
  reads: a computed tag changes nothing. Where Buildx fails on its words, or places a computed word in the target or
  an argument, or where the step runs in a folder the CI computes or outside the checkout, it is a `model_partial` gap
  naming the step's line: what it builds is not written, so it is not read, and the Dockerfile Buildx finds for it is
  not read alone either. A `docker` command that Buildx says is no build states nothing.
- **Values of environment files.** The helper alone sees the true values, kept beside the copy
  (`TOOLS["daodan-dockerfile"]` `values`); it uses them to resolve a context or Dockerfile path, and facts keep
  `${NAME}` with the file in `dotenv`. Compose's `compose-go` library identifies variable names in the
  uninterpolated build settings, including nested defaults. Escaped dollars stay literal.
  During the build, private files keep placeholders. A declared build argument can receive its own value
  through `prepare_dotenv`. A start's private inputs stay out of the build. A BuildKit test stage rejects
  [private test settings](../configuration.md#project-settings-in-kiri) at selection.
- **A `.env` with a secret hides the helper's answer (open).** When the secret check finds something in a tracked `.env`,
  the run hides each of its values in what the helper says, a `0` too ([rule](../../architecture/services/secrets-and-masking.md#container-environment-protection-and-output-masking)).
  The folder `results/0` then counts as an unsafe path (`output_withheld`), nothing of the answer is kept, and the source
  says that the helper's setup failed: no answer. Four projects of the corpus lose every Dockerfile this way
  ([measure](../../../benchmarks/mercury-kiri/README.md#the-eleven-pairs-with-a-source-that-did-not-end)). Which values to
  hide there is [the owner's decision](../../backlog.md#5-scelte-aperte-non-bloccanti).

  **Example.** The shop tracks a `.env` with a token and `BACKUPS=0`. The map has none of its image builds. Without the
  token it has them: a `0` that other tracked files hold too is no secret.
- **`not_reproduced`** (step 5). The replay refuses, naming the Dockerfile's line: a build argument without a
  value (in a `FROM`, a base BuildKit left unresolved, which no registry is asked for), a `RUN` mount other than a cache or a tmpfs, a heredoc, an insecure `RUN`, a `COPY` or `ADD` from another
  stage or image, of a remote source or an archive, or with `--parents`, `--exclude`, `--checksum`, `--chown` or
  `--chmod`, a `USER` other than root, `FROM scratch`, and a last `RUN` that does not run the indexer's build.
- **`image_build_failed`, `image_port_missing`.** The image did not build (with the Dockerfile's line where
  BuildKit gives one), or neither Compose `ports` nor `EXPOSE` declares a port.
- **`module_tests_need_image_runner`.** The image cannot run the module's required tests: it is started without
  them, and the module is `not_verified`.
- **`tests_failed`, `tests_not_started`** (stage a CI names). A `RUN` of the stage failed, at its line; or the
  build could not start. The stage runs with no recorder: it gives an outcome and no observed call.
- **Egress.** Base image registries and the hosts a build reaches go through the run's proxy and its approvals,
  whatever program of a `RUN` asks: none needs a proxy setting
  ([example](../../architecture/services/container-and-egress.md#forwarding-rules)). A `RUN` that downloads over
  plain HTTP anything but an apt archive's file is refused (`403`), also from an allowed host. One that asks for
  another port than 443 and 80, or rewrites `/etc/resolv.conf`, fails at its line
  ([what does not pass](../../architecture/services/container-and-egress.md#what-does-not-pass)). A base-image
  pull and a `RUN` that installs with apt and pip have run through the proxy on a real Kiri
  ([ADR](../../adr/2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md#evidence)).

### CPU and memory

- **Step 4.** As the [family](families/kubernetes-profiles.md#cpu-and-memory-in-the-container): 2 GB least,
  raised to what the host gives; no CPU limit.
- **Step 7.** The `buildkitd` container gets the memory of the project's containers (`runner.memory`: the
  person's setting, else `container.shape` of the free memory; never raised, `memory_exact`) and 1024 processes.
  It has no CPU limit and no parameter receives the shape's CPUs: the Dockerfile's `RUN` instructions see the
  machine's CPUs. An app image has `BUILD` (900 seconds), a stage `STAGE_LIMIT` (3600 seconds).
- **Not enough free memory.** The build does not start and is a gap that says the free memory and the limit; for
  a stage, `tests_not_started`.
- **A process killed for memory during a build.** The `RUN` fails, so the cause reaches the person as
  `image_build_failed` or `tests_failed` with BuildKit's last lines and the instruction's line. No
  `memory_limit_reached` gap is written for a build.

## Tests

- [`tests/test_codebase_map_premap_dockerfile.py`](../../../tests/test_codebase_map_premap_dockerfile.py),
  [`tests/test_codebase_map_docker_build.py`](../../../tests/test_codebase_map_docker_build.py),
  [`tests/test_codebase_map_container.py`](../../../tests/test_codebase_map_container.py),
  [`tests/test_real_native_task_tools.py`](../../../tests/test_real_native_task_tools.py).
- Real-project measures: [`benchmarks/tool-coverage/`](../../../benchmarks/tool-coverage/task-runners-and-containers.md), results
  [`buildkit-containerfile.json`](../../../benchmarks/tool-coverage/results/buildkit-containerfile.json),
  [`buildkit-ci-stages.json`](../../../benchmarks/tool-coverage/results/buildkit-ci-stages.json) and
  [`buildkit-test-stages.json`](../../../benchmarks/tool-coverage/results/buildkit-test-stages.json).
