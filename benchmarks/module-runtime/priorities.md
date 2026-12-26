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
| 3 | Hosts refused at port 80: DigiCert and Symantec CRL and OCSP (NuGet signatures), Ubuntu archives in Node runs | 31 | accepted security limit (owner decision, 25 Dec 2026) | |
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

Source: the native run of 100 corpus projects on 24 December 2026 and the `D28.6` candidate run, as the [tool
playbook](../../docs/reference/tool-playbook.md) recorded them through `601849ce`. Their counts are the ones written
then, not measured again. The rows on step 7 come from the [cost of recording](../recording-time/README.md) and from a
review, both of 26 December 2026. The other later rows carry their own date. A class leaves this section in the pull
request that corrects it, which writes the problem and the rule that holds in the playbook.

| Class | Projects | What settles it | Test to add |
| --- | --- | --- | --- |
| Python: an unconstrained default lands on `3.14` or `3.15`, where old pinned C-extension packages (`sqlalchemy==1.4.54`, `uwsgi`, `psycopg2-binary`, `MarkupSafe==2.1.3`) have no prebuilt wheel | 15+ (`microblog`, `bank-of-anthos`, `robot-shop`, `mealie`, `linkding`, `full-stack-fastapi`, `glances`) | A policy or a fallback for wheel-only Python defaults | |
| Android: `cmdline-tools 15859902` fails to install, and `sdkmanager` fails after it | `kotlinconf` | | |
| Build order and runtime: `//go:embed` fails before the UI build (`gotify`, `pocket-id`); Rust and Go TUIs need a PTY (`bubbletea-lib`, `lazydocker`, `bottom`; same class as no. 7 above); Rust `winit` GUIs need `DISPLAY` (`iced-lib`); .NET projects hit `NU1903` as an error (`ardalis`), `MSB1011` and `pwsh` (`ilspy`) and a macOS workload (`devtoys`) | as named | | TUI and GUI runtime signals (`tests/test_codebase_map_dynamic_app.py`): tell a TUI that needs a PTY from a `winit` GUI that needs `DISPLAY` |
| Images: unset `ARG`s that make the invalid base tag `rust:-alpine` (`lapce`); `redis:8.4` and its `setpriv` cap (`bakerydemo`); `EADDRINUSE` in a pod on shared ports (`robot-shop`); `gpg --recv-keys` over `hkp` (`lldap`); a BuildKit `RUN` sees the host's CPUs and its OOM surfaces as `image_build_failed` | as named | | |
| Step 5: `scip-python` installs `torch` with its CUDA libraries, a long download that a static index may not need; and the one `uv pip install -r` failed, so the libraries were installed one at a time | `minimind` (seen on 25 December 2026) | The cause in the command's output, and an official way to choose the CPU build | |
| Windows: a script over the 32,767 characters of a command line. The shared Node restore (`node-restore` and `node-generate` in `daodan/core/node_preparation.py`) and the lifecycle scripts of a preparation (`generate` in `container.run_once`) are not staged, and grow by about 1,000 characters for each Node folder with its own lockfile | none yet: at 28 folders the restore of step 5 has a command line of 33,071 characters (counted on 26 December 2026, not run on Windows) | `container.staged` for these scripts too, with one restore still shared by all who ask for it: the key of the seed hashes the copy, dates included | these phases in `test_no_script_of_a_run_is_longer_than_a_command_line_takes` |
| Step 7, C and C++: a call that goes through a stub of GCC's linkage table (`.plt.sec`) has an address in place of the callee's name and `???` as its package. So the calls from a test to the project's own shared library are external, with no gap | zlib (195 of its 319 calls), TinyXML2 (92 of 2,115), 26 December 2026: `tests/test_recording_time.py -k "costs and zlib and recorded"`, `calls.log` | In `callgrind_sites.py`, follow the calls the same trace has from the stub, without the dynamic linker's resolver | A trace with a `.plt.sec` stub, in `tests/test_codebase_map_dynamic_clang.py` |
| Step 7, Rust, C and C++: the traces are read once, after the last run. A later run that builds another program at the same path gives the first one's calls other lines, and a run stopped at its limit is read while Valgrind may still write | none yet: found by a review on 26 December 2026 | Read the traces of each run before the next one starts, once Valgrind's processes have ended | Two runs with one program path and two line tables |
| Step 7, Rust, C and C++: the calls of a program with no line table (`cargo test --release`, a Makefile without `-g`) are counted as `made outside the project`, with no gap | none yet: the same review | A cause of its own for a program in the copy, and `CARGO_PROFILE_RELEASE_DEBUG=line-tables-only`, measured on the build's time | A trace whose program is in the copy and whose files are `???` |
| Step 7, Rust: what the library does when a doctest calls it is not observed, since rustdoc deletes the doctest's program. The gap `recorder_messages` counts them | Axum (108 programs), Indicatif (10), ripgrep (5) | Keep a hard link of each program until the traces are read, and measure what reading them costs | |
| Step 7, Rust: with the dependencies optimized three projects take a quarter to two fifths less. Two take longer, because their compilation grows by more than their tests save: one over half as long again, the other more than twice as long | LLDAP, ripgrep and Bottom against Axum and Indicatif, 26 December 2026 ([measures](../recording-time/README.md#result)) | A way to know before the run how much the compilation grows and how much the tests save, and calls that keep their package | |

Verified on 25 December 2026 (closed from the open list above):

- Offline static guard of the pilot plan (`tests/test_pilot_plan_guard.py`, wired in `.github/verify.json`): verifies the 5 pilot pin/label mappings, `base-1` non-LLM flags, portable Cargo member suites, `uv.lock` Python ranges (`R-0019`), Django `coverage run` unwrapping (`32bf9b06f`), and Temurin 17 JVM pre-map/Gradle wrapper pinning (`R-0017`).
- Pod joiner transparent gateway resolver (`tests/test_codebase_map_container.py::RealEngineSmokeTest::test_a_pod_joiner_resolves_its_service_and_reaches_an_allowed_host_through_the_gateway`): **1 passed in 11.55 s** ([`ap-Fnq0oTpjY0xPWVSOgB4VLV`](https://modal.com/apps/alfio-caprino/main/ap-Fnq0oTpjY0xPWVSOgB4VLV)).
- Encrypted vault + start dialogue round-trip on real Kiri (`tests/test_kiri_dotenv.py::test_start_dialogue_vault_secret_reaches_kiri_start_without_leaking`): **1 passed in 52.22 s** ([`ap-TCY0uCSUeiDD8WYO3WqrRd`](https://modal.com/apps/alfio-caprino/main/ap-TCY0uCSUeiDD8WYO3WqrRd), 3 phases `ready`, zero plaintext leaks).
- Real `lldap` start with temporary secrets behind the transparent gateway (`selected_command.py lldap app 18 --pilot --execute --fresh LLDAP_JWT_SECRET --fresh LLDAP_KEY_SEED --fresh LLDAP_LDAP_USER_PASS`): **`state: ready`, HTTP `200` on port `17170` in `90 s`** ([`ap-oBlP7bIR0BaGwmoAnuXrnz`](https://modal.com/apps/alfio-caprino/main/ap-oBlP7bIR0BaGwmoAnuXrnz), `248.8 s` total).

Open as well, and written where they belong:

- `R-0017` to `R-0023` of the cycle's register were closed under `DR-D28` in PR #236 (`0be3b798f`) and PR #237
  (`b01b7dc80`, recorded in PR #238).
- The tests known to be red: [findings](../minimum-product/findings.md#tests-known-to-be-red) (all historical 24 Dec rows resolved in PR #236/#237).
- Plain HTTP at port 80 (no. 3 above): **decided on 25 December 2026** — stays permanently closed (except APT archive
  `dists/` and `pool/`), with the 31/234 projects recorded as an accepted security limit
  ([gateway decision](../../docs/adr/2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md#consequences)).
