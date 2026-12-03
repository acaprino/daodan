# GPG TUI app (`gpg-tui`)

Written by `python tests/references/case_pages.py` from the references in `examples/gpg-tui/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/orhun/gpg-tui |
| commit | 575dfc59b962a9965acff594637725a61bc9fd61 |
| licence | MIT |
| why | Rust Ratatui/Crossterm interface for local GnuPG key metadata via GPGME, with TOML settings, optional terminal and GPG integration tests, a separate shell-completion binary, and a native Linux build plus Docker distribution path. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 9 |
| flows | 3 |
| flow steps | 9 |
| modules | 1 |
| entry points | 4 |
| routes joined to callers | 0 |
| external calls | 1 |
| stores | 1 |
| declared commands | 13 |
| proposed commands | 1 |
| environment variables | 4 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | what | members | proof | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GPG TUI app | applicazione |  | Terminal event loop and rendered key metadata lists. | src/main.rs, src/args.rs, src/app, src/term, src/widget | `[{"at": "src/main.rs:76", "has": "tui.draw(&mut app)"}]` |  |  |  |  |
| Configuration loader | funzionalità |  | Loads TOML settings and merges them into the CLI arguments. | src/config.rs, config | `[{"at": "src/config.rs:193", "has": "toml::from_str"}]` |  |  |  |  |
| GPGME adapter | funzionalità |  | Creates an OpenPGP context and maps local results into display metadata. | src/gpg | `[{"at": "src/gpg/context.rs:39", "has": "Context::from_protocol(Protocol::OpenPgp)"}]` |  |  |  |  |
| Build and test automation | altro |  | Builds native and container artifacts and runs enabled test suites with a dedicated fixture environment. | .github/workflows, Cargo.toml, prepare-test-env.sh, Dockerfile, src/bin/completions.rs | `[{"at": ".github/workflows/ci.yml:72", "has": "cargo tarpaulin"}]` |  |  |  |  |
| Terminal user | attore | external | Starts the app and uses its terminal interface. |  | `[{"at": "README.md:290", "has": "gpg-tui [OPTIONS]"}]` |  |  |  |  |
| Terminal device | dispositivo | external | Shows the Ratatui-rendered output. |  | `[{"at": "src/main.rs:68", "has": "CrosstermBackend::new"}]` |  |  |  |  |
| GnuPG local runtime | servizio o API | external | The OS-installed OpenPGP engine serving queries through GPGME. |  | `[{"at": "README.md:109", "has": "gpgme>=1.12.0"}]` | piattaforma di integrazione | Local OpenPGP metadata operations | GPGME native library |  |
| User configuration files | filesystem | external | Holds the optional TOML configuration. |  | `[{"at": "src/config.rs:192", "has": "read_to_string"}]` |  |  |  |  |
| Github Actions | servizio o API | external | Runs builds, tests and packaging workflows. |  | `[{"at": ".github/workflows/ci.yml:1", "has": "name: Continuous Integration"}]` | provider | CI and distribution automation | GitHub Actions workflow | github.actions |

## 4. Flows

### Terminal startup and settings

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal user, GPG TUI app, Configuration loader, User configuration files, Terminal device |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal user | Start gpg-tui |

**Effects**

| node | what |
| --- | --- |
| Terminal device | Terminal interface displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | GPG TUI app | Launch from a terminal | attiva | src/main.rs:22 | Args::parse() |
| 2 | GPG TUI app | Configuration loader | Resolve and load TOML launch options | chiama | src/main.rs:37 | Config::parse_config |
| 3 | User configuration files | Configuration loader | Read selected configuration text | legge | src/config.rs:192 | read_to_string(file) |
| 4 | GPG TUI app | Terminal device | Render the UI through Ratatui | scrive | src/term/tui.rs:102 | renderer::render(app, frame) |

### Local OpenPGP metadata listing

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | GPG TUI app, GPGME adapter, GnuPG local runtime, Terminal device |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | GPG TUI app | Initialize the local GPGME view |

**Effects**

| node | what |
| --- | --- |
| Terminal device | Local key metadata is displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GPG TUI app | GPGME adapter | Load metadata for rendering | chiama | src/app/launcher.rs:78 | gpgme.get_all_keys |
| 2 | GPGME adapter | GnuPG local runtime | Query local public key metadata | chiama | src/gpg/context.rs:109 | self.inner.find_keys |
| 3 | GPG TUI app | Terminal device | Draw the application key list | scrive | src/main.rs:76 | tui.draw(&mut app) |

### CI check and test coverage

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Build and test automation, GPG TUI app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Run CI |

**Effects**

| node | what |
| --- | --- |
| Build and test automation | Coverage report recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Build and test automation | Run CI on eligible repository events | attiva | .github/workflows/ci.yml:4 | push: |
| 2 | Build and test automation | GPG TUI app | Run tests through Tarpaulin after fixture preparation | chiama | .github/workflows/ci.yml:72 | cargo tarpaulin |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| cargo-crate | . | Cargo.toml |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | technologies |
| --- | --- | --- | --- | --- | --- | --- |
| gpg-tui | . | cargo | Cargo.toml | Cargo.lock | rust | rust, cargo, ratatui, crossterm, gpgme |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | used_by | registry |
| --- | --- | --- | --- |
| GnuPG local runtime | servizio o API | src/gpg/context.rs:39 |  |
| Github Actions | servizio o API | .github/workflows/ci.yml:1 | github.actions |

## 9. Entry points

### main

| name | module | at | symbol |
| --- | --- | --- | --- |
|  | gpg-tui | src/main.rs:20 | src/main.rs::main |
| Shell completions | gpg-tui | src/bin/completions.rs:10 | src/bin/completions.rs::main |

### test

| module | at |
| --- | --- |
| gpg-tui | src/config.rs:274 |
| gpg-tui | src/term/tui.rs:128 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | to | caller | operation |
| --- | --- | --- | --- |
| native binding | GnuPG local runtime | src/gpg/context.rs:109 | Find local public key metadata |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| config | TOML | src/config.rs:175 | src/config.rs:192 |  |

## 13. Configuration

| name | at |
| --- | --- |
| Rust MSRV | Cargo.toml:25 |
| Optional test feature flags | Cargo.toml:32 |
| TOML configuration path override | README.md:319 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | needs | note | surface | before | from_docs | runner | scope | env |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | gpg-tui |  | . | cargo, install, gpg-tui | project | dichiarato | README.md:135 | cargo install gpg-tui | Install the published crate version selected by Cargo. | not measured | `{"tools": [{"name": "Rust 1.87.0 or newer", "at": "README.md:108"}, {"name": "GnuPG, GPGME development libraries, and libgpg-error", "at": "README.md:109"}, {"name": "Platform XCB development libraries", "at": "README.md:110"}]}` |  |  |  |  |  |  |  |
| prepares | gpg-tui |  | . | bash, -c, cargo install --root "$HOME/.cargo" --path . | project | dichiarato | README.md:280 | cargo install --root | Install the pinned source checkout into the local Cargo bin directory. | not measured | `{"tools": [{"name": "Rust 1.87.0 or newer", "at": "README.md:108"}, {"name": "GnuPG, GPGME development libraries, and libgpg-error", "at": "README.md:109"}, {"name": "Platform XCB development libraries", "at": "README.md:110"}]}` |  |  |  |  |  |  |  |
| prepares | gpg-tui |  | . | ./prepare-test-env.sh | ci | dichiarato | .github/workflows/ci.yml:66 | ./prepare-test-env.sh | Prepare the dedicated GnuPG integration test fixtures. | not measured | `{"tools": [{"name": "GnuPG and OpenSSL for fixture generation", "at": "prepare-test-env.sh:11"}, {"name": "curl for the public test fixture", "at": "prepare-test-env.sh:15"}], "services": [{"name": "Public test-fixture service", "at": "prepare-test-env.sh:15"}]}` | The test preparation uses synthetic fixtures under the cache directory and imports a public test fixture. |  |  |  |  |  |  |
| builds | gpg-tui |  | . | cargo, build | project | dichiarato | CONTRIBUTING.md:23 | cargo build | Compile the local terminal application and companion binary. | not measured | `{"tools": [{"name": "Rust 1.87.0 or newer", "at": "README.md:108"}, {"name": "GnuPG, GPGME development libraries, and libgpg-error", "at": "README.md:109"}, {"name": "Platform XCB development libraries", "at": "README.md:110"}]}` |  | tui |  |  |  |  |  |
| builds | gpg-tui |  | . | cargo, check, --locked, --verbose | ci | dichiarato | .github/workflows/ci.yml:55 | command: check | Run the CI compile check with the pinned lockfile. | not measured | `{"tools": [{"name": "Rust 1.87.0 or newer", "at": "README.md:108"}, {"name": "GnuPG, GPGME development libraries, and libgpg-error", "at": "README.md:109"}, {"name": "Platform XCB development libraries", "at": "README.md:110"}]}` | The CI launcher uses actions-rs/cargo with command=check and args from line 56. This step does not emit a final executable. | tui |  |  |  |  |  |
| builds | gpg-tui |  | . | cargo, build, --release, --locked, --target, x86_64-unknown-linux-gnu | ci | dichiarato | .github/workflows/cd.yml:32 | cargo build --release --locked | Build the release binary for the only target in the pinned release matrix. | not measured | `{"tools": [{"name": "Rust 1.87.0 or newer", "at": "README.md:108"}, {"name": "GnuPG, GPGME development libraries, and libgpg-error", "at": "README.md:109"}, {"name": "Platform XCB development libraries", "at": "README.md:110"}, {"name": "Rust x86_64-unknown-linux-gnu target", "at": ".github/workflows/cd.yml:30"}]}` |  | tui |  |  |  |  |  |
| builds | gpg-tui |  | . | docker, build, -t, gpg-tui, . | project | dichiarato | README.md:221 | docker build -t gpg-tui | Build the local release image using the pinned Dockerfile. | not measured | `{"tools": [{"name": "Docker", "at": "README.md:214"}]}` |  | tui |  |  |  |  |  |
| starts | gpg-tui | GPG TUI app | . | docker, run, -it, gpg-tui | project | dichiarato | README.md:224 | docker run -it gpg-tui | Start the TUI in the locally built image using the container filesystem. | not measured |  |  | tui | `[{"root": ".", "argv": ["docker", "build", "-t", "gpg-tui", "."], "declared_in": "README.md:221"}]` |  |  |  |  |
| starts | gpg-tui | GPG TUI app | . | gpg-tui | project | dichiarato | README.md:290 | gpg-tui [OPTIONS] | Start the installed terminal application. | not measured | `{"tools": [{"name": "Rust 1.87.0 or newer", "at": "README.md:108"}, {"name": "GnuPG, GPGME development libraries, and libgpg-error", "at": "README.md:109"}, {"name": "Platform XCB development libraries", "at": "README.md:110"}]}` |  | tui | `[{"root": ".", "argv": ["bash", "-c", "cargo install --root \"$HOME/.cargo\" --path ."], "declared_in": "README.md:280"}]` | yes |  |  |  |
| tests | gpg-tui |  | . | cargo, test | project | dichiarato | CONTRIBUTING.md:31 | cargo test | Run the ordinary Cargo tests with default features. | not measured | `{"tools": [{"name": "Rust 1.87.0 or newer", "at": "README.md:108"}, {"name": "GnuPG, GPGME development libraries, and libgpg-error", "at": "README.md:109"}, {"name": "Platform XCB development libraries", "at": "README.md:110"}]}` |  |  |  |  | cargo test | unit |  |
| tests | gpg-tui |  | . | cargo, test, --features, tui-tests,gpg-tests | project | dichiarato | CONTRIBUTING.md:33 | cargo test --features tui-tests,gpg-tests | Run terminal and GnuPG integration feature suites in addition to the base tests. | not measured | `{"tools": [{"name": "Rust 1.87.0 or newer", "at": "README.md:108"}, {"name": "GnuPG, GPGME development libraries, and libgpg-error", "at": "README.md:109"}, {"name": "Platform XCB development libraries", "at": "README.md:110"}]}` |  | tui | `[{"root": ".", "argv": ["./prepare-test-env.sh"], "declared_in": ".github/workflows/ci.yml:66"}]` |  | cargo test |  |  |
| tests | gpg-tui |  | . | cargo, tarpaulin, --out, xml, --verbose, --features, gpg-tests | ci | dichiarato | .github/workflows/ci.yml:72 | cargo tarpaulin | Run enabled GnuPG integration tests and emit XML coverage in CI. | not measured | `{"tools": [{"name": "Rust 1.87.0 or newer", "at": "README.md:108"}, {"name": "GnuPG, GPGME development libraries, and libgpg-error", "at": "README.md:109"}, {"name": "Platform XCB development libraries", "at": "README.md:110"}, {"name": "cargo-tarpaulin", "at": ".github/workflows/ci.yml:69"}]}` |  |  | `[{"root": ".", "argv": ["./prepare-test-env.sh"], "declared_in": ".github/workflows/ci.yml:66"}]` |  | cargo tarpaulin |  |  |
| prepares | gpg-tui |  | . | cargo, run, --release, --bin, gpg-tui-completions | ci | dichiarato | .github/workflows/cd.yml:39 | cargo run --release --bin gpg-tui-completions | Generate shell completion assets for release. | not measured | `{"tools": [{"name": "Rust 1.87.0 or newer", "at": "README.md:108"}, {"name": "GnuPG, GPGME development libraries, and libgpg-error", "at": "README.md:109"}, {"name": "Platform XCB development libraries", "at": "README.md:110"}], "env": [{"name": "OUT_DIR", "at": "src/bin/completions.rs:11"}]}` |  |  | `[{"root": ".", "argv": ["mkdir", "-p", "release/man", "release/completions"], "declared_in": ".github/workflows/cd.yml:35"}]` |  |  |  | `{"OUT_DIR": "release/completions/"}` |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | surface | needs | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | gpg-tui | GPG TUI app | . | cargo, run, --locked | proposal | proposto | Compile and launch the pinned local main binary in a terminal. | The package designates gpg-tui as its default binary. This uses the pinned local dependency lock. | Cargo.toml:24, CONTRIBUTING.md:23, src/main.rs:20 | tui | `{"tools": [{"name": "Rust 1.87.0 or newer", "at": "README.md:108"}, {"name": "GnuPG, GPGME development libraries, and libgpg-error", "at": "README.md:109"}, {"name": "Platform XCB development libraries", "at": "README.md:110"}]}` | not measured |

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units | used_for |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GPG_TUI_CONFIG | Optional path to the user TOML configuration. | no | no | src/args.rs:38 |  | gpg-tui | starts |
| RUST_LOG | Optional log level, defaulting to Trace. | no | no | src/main.rs:24 | src/main.rs:27 | gpg-tui | starts, debug |
| OUT_DIR | Required for the shell-completion generator only. CI sets the output directory explicitly. | no | yes | src/bin/completions.rs:11 |  | gpg-tui | prepares |
| GNUPGHOME | Overrides the GnuPG home directory. Integration fixture preparation uses a separate directory. | no | no | src/args.rs:46 |  | gpg-tui | starts, tests |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Key modification, remote operations, and release signing | This case represents local metadata browsing and the developer build/test lifecycle. It does not expand beyond that scope. |

### Of the graph

| what | why |
| --- | --- |
| No inbound application routes | The terminal app calls local GPGME rather than serving an HTTP or network API. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| gpg-tui | No debugger launcher is declared. | The checkout documents Cargo build and tests and offers configurable logging. | no_debug |
| gpg-tui | Release signing and external distribution are separate from local lifecycle commands. | CI publishes coverage and bundles artifacts after their build and test steps. | other_kind |
| gpg-tui | No independent application account is required for the local TUI. | The terminal calls the installed GnuPG engine for local metadata. | no_login |
