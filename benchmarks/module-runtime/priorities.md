# Priorities of the full run

Source: run `48579102463` at `117b77a4` (10 December 2026), 234 projects measured, 51 with a ready app. The original
ranking (30 classes, P0 to P2) was not saved; this one was rebuilt on 11 December from the run's JSON, counting for
each gap the projects that show it and those where it is the first obstacle in the order preparation, build, test,
start. Between the run and `develop` there are 86 commits: each class says whether a later commit already corrects
it. The figures are measured again with a full run at `develop`.

## Corrected after the run

| Class | Projects | Commit |
| --- | --- | --- |
| Files left out of the copy for their name (`secrets.rs`, `credentials.ts`, `*.pem`, `.npmrc`) | 65 | `89a0a521` |
| Xvfb not installed for Electron apps: the Ubuntu archives were closed | 7 | `75cca8d0` |
| mise without execute permission (Java), Node `24.x` against `node@24`, the proxy in npm, yarn and turbo scripts | | `266e7026` |
| Citations of the model's commands, gateway down | 91 / 77 | `d610d02d` |
| A start held by a test, with no gap | 18 | `13fbb8ac` |
| System libraries of a Python desktop start | 1 | `6e421450` |
| An image built from a Dockerfile no one builds, in a context that lacks a `COPY` source (P1 no. 1) | 25 (40 builds) | `c41ef009` |
| System packages of a build: a gap names the `-dev` package of each module pkg-config lacks; installing them in a run again did not pass its rule (P1 no. 2, README «Result») | 12 | this change |

## P1, open, in working order

| # | Class | Projects | Side | Official source to use |
| --- | --- | --- | --- | --- |
| 3 | Hosts refused at port 80: DigiCert and Symantec CRL and OCSP (NuGet signatures), Ubuntu archives in Node runs | 31 | to verify | |
| 4 | Toolchain: two versions of one tool in one run (Go `1.19.3` against `1.25.0`), an image tag read as a version (`go alpine`) | 9 + 3 | Daodan | `go.mod` (`go`, `toolchain`) as Go reads it; mise. |
| 5 | A workspace member not installed («no workspace above names this folder») | 8 | Daodan | The workspace's manager (pnpm, yarn, npm). |
| 6 | Port: an image without `EXPOSE`, a start without a declared port | 15 + 15 | to verify | |
| 7 | Command-line and TUI programs started as servers: they exit with 0 or ask for a terminal (`fd`, `glow`, `gum`, `yazi`, ratatui's examples) | 11 | Daodan | (decision rule to write first) |
| 8 | Declared tests not resolved, tests that need the image's runner | 13 + 11 | to verify | |
| 9 | `bun` without an exact version in the pre-map | 5 | Daodan | mise, the version of `packageManager`. |

## P2: the project's or the platform's

- No start (33): libraries (`chalk`, `express`, `gin`, `requests`), macOS, iOS, Android or Windows apps. Correct.
- The project's own failing tests (25 as the first obstacle), broken or stale lockfiles (`--frozen-lockfile`,
  `--locked`), warnings treated as errors (NuGet `NU1902`), Windows apps on Linux (`NETSDK1100`).
- Model errors (112 projects): provider timeout (42), connection failed (28), output limit (27). With
  `openrouter-sonnet` they do not appear (runs `48852140626`, `48853784847`).

## Open after later runs

Source: the native run of 100 corpus projects on 24 December 2026 and the `D28.6` candidate run, as the
[tool playbook](../../docs/reference/tool-playbook.md) recorded them through `601849ce`. The counts are the ones
written then, not measured again. A class leaves this section in the pull request that corrects it, which writes the
problem and the rule that holds in the playbook.

| Class | Projects | What settles it | Test to add |
| --- | --- | --- | --- |
| Toolchain: `_requests` still flags identical or equivalent pins against themselves (`go 1.27.4` against `1.27.4`, `1.25` against `1.25.0`, `1.23` against `1.23.6`, `java 8` against `1.8`), and Docker image tags reach it. Same area as no. 4 above | `pocket-id`, `apache-answer`, `lazydocker`, `robot-shop` | Normalize equivalent pins and filter image-tag tokens in `daodan/core/preparation/__init__.py` | Version equivalence and Docker tag filtering (`tests/test_toolchain_defaults.py`): forbid self-conflicts and reject Docker variant tags (`lts-alpine`, `bullseye`, `stable`) |
| Python: an unconstrained default lands on `3.14` or `3.15`, where old pinned C-extension packages (`sqlalchemy==1.4.54`, `uwsgi`, `psycopg2-binary`, `MarkupSafe==2.1.3`) have no prebuilt wheel | 15+ (`microblog`, `bank-of-anthos`, `robot-shop`, `mealie`, `linkding`, `full-stack-fastapi`, `glances`) | A policy or a fallback for wheel-only Python defaults | |
| Python: `_runner_args` in `daodan/core/dynamic/python.py` strips `coverage run` for `pytest` and `unittest`, not for `django test` | `healthchecks` (exit 127 when its CI targets `ubuntu-26.04`) | Extend `_runner_args` to `django test` | |
| Maven: a reactor module started with `-pl` without a prior `install` or `-am`. `mvn -f .. -pl mall-admin spring-boot:run` fails with `DependencyResolutionException` on sibling `-SNAPSHOT` modules | `mall` (4 modules) | | |
| Starts: `unverified_listener`, the check that the listening socket belongs to the start. 7 Spring Boot services of `petclinic-microservices` fail it on port `8761` | 11 starts in 3 (`petclinic-microservices`, `pocket-id`, `qbitwebui`) | Diagnose the socket-to-session ownership of `app.cjs` and `daodan/core/dynamic/runner.py` across JVM, Go and Node | Port ownership (`tests/test_app_readiness.py` and a Kiri smoke test): reproduce and fix the listener ownership |
| Android: `cmdline-tools 15859902` fails to install, and `sdkmanager` fails after it | `kotlinconf` | | |
| Build order and runtime: `//go:embed` fails before the UI build (`gotify`, `pocket-id`); Rust and Go TUIs need a PTY (`bubbletea-lib`, `lazydocker`, `bottom`; same class as no. 7 above); Rust `winit` GUIs need `DISPLAY` (`iced-lib`); `microbin` hits `Unsafe output path`; .NET projects hit `NU1903` as an error (`ardalis`), `MSB1011` and `pwsh` (`ilspy`) and a macOS workload (`devtoys`) | as named | | TUI and GUI runtime signals (`tests/test_codebase_map_dynamic_app.py`): tell a TUI that needs a PTY from a `winit` GUI that needs `DISPLAY` |
| Images: an unrendered Cookiecutter path `{{cookiecutter.project_name}}/Dockerfile` (`fastapi-forge`); unset `ARG`s that make the invalid base tag `rust:-alpine` (`lapce`); `redis:8.4` and its `setpriv` cap (`bakerydemo`); `EADDRINUSE` in a pod on shared ports (`robot-shop`); `gpg --recv-keys` over `hkp` (`lldap`); a BuildKit `RUN` sees the host's CPUs and its OOM surfaces as `image_build_failed` | as named | | Cookiecutter Dockerfile guard (`tests/test_codebase_map_premap_dockerfile.py`): skip unrendered template paths such as `{{cookiecutter.*}}/Dockerfile` |
| This benchmark: one limit of 1800 s (`LIMIT` in `modal_corpus.py`) covers a project's whole visit, and a project that reaches it loses its partial results | 13 | Separate timers for the start phase and for the uncovered test phase, so that completed starts persist | |
| Not run on a real Kiri: the resolver of a container that joins a pod, and a secret from the vault or the dialogue | | `test_a_pod_joiner_resolves_its_service_and_reaches_an_allowed_host_through_the_gateway` and one start that needs a secret (`lldap`), on Modal | |
| No offline check of the pilot's static plan: the test file does not exist yet | 5 pilot projects | | Offline static guard of the pilot plan (`tests/test_pilot_plan_guard.py`, under 2 s in Verify): catches dropped portable suites and wrong Python versions before Modal minutes are spent |

Open as well, and written where they belong:

- `R-0017` to `R-0023` of the cycle's register, in the
  [findings](../minimum-product/findings.md#inventory-and-status-of-the-24-december-deep-review-findings-criterion-5):
  the pre-map that installs `java@latest` (JDK 27, `2987079d2`) and breaks the Maven and Gradle models of `actual`,
  `klaxon` and `javapoet`, the `lldap` timeout, the Paperless-ngx backend on the Python of its lockfile (to try again
  with `--only paperless-ngx`), stale fixtures, the `F8` host-review loop, `KeyError: 'prodotto'` in `system_map.py`
  and four unit failures. Test to add for the first: a pre-map JVM pin guard in
  `tests/test_codebase_map_container_runner.py`, which locks Maven and Gradle to Temurin 17 or to the JDK the project
  declares.
- The tests known to be red: [findings](../minimum-product/findings.md#tests-known-to-be-red).
- Plain HTTP at port 80 (no. 3 above): whether it stays closed for good is the owner's decision
  ([gateway decision](../../docs/adr/2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md#consequences)).
