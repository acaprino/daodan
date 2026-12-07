# clap (`clap`)

Written by `python tests/references/case_pages.py` from the references in `examples/clap/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/clap-rs/clap |
| commit | 275db34ea9ac56b0f07bba784ab77a535bb492cc |
| licence | MIT OR Apache-2.0 |
| why | A Rust command-line argument parser in a Cargo workspace whose root is both the workspace and the facade package clap, with a builder crate, a proc-macro derive crate, a lexer, shell-completion and man-page generator crates and 58 feature-gated example CLIs verified by trycmd; the case proves a library map with runnable examples, a lockfile, feature-set Makefile pattern targets driven by a CI matrix, and release and template-sync devops flows. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 61 |
| flows | 16 |
| flow steps | 68 |
| modules | 8 |
| entry points | 126 |
| routes joined to callers | 0 |
| external calls | 15 |
| stores | 2 |
| declared commands | 35 |
| proposed commands | 7 |
| environment variables | 25 |
| of which secret | 1 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clap | altro |  |  |  | Rust command-line argument parser: a facade crate over a builder library, derive macros and a lexer, with shell-completion and man-page generators, example CLIs, test suites, benchmarks and CI automation. | . | `[{"at": "Cargo.toml:130", "has": "name = \"clap\""}, {"at": "Cargo.toml:132", "has": "Command Line Argument Parser"}]` |  |  |  |  |  |
| Facade crate | funzionalità |  | clap |  | The published clap package: re-exports the builder library and, with the derive feature, the derive macros, and declares the features and the 58 example targets. | src/lib.rs, Cargo.toml | `[{"at": "src/lib.rs:90", "has": "pub use clap_builder::*;"}, {"at": "src/lib.rs:93", "has": "pub use clap_derive::{self, Args, Parser, Subcommand, ValueEnum};"}]` |  |  |  |  |  |
| Builder library | altro |  | clap |  | The clap_builder crate: command definition, argument parsing, validation, help and error output. | clap_builder | `[{"at": "clap_builder/Cargo.toml:2", "has": "name = \"clap_builder\""}]` |  |  |  |  |  |
| Derive macros | funzionalità |  | clap |  | The clap_derive proc-macro crate: derives Parser, Args, Subcommand and ValueEnum, generating builder calls and the code that reads the matches back into the user's types. | clap_derive | `[{"at": "clap_derive/src/lib.rs:54", "has": "#[proc_macro_derive(Parser"}, {"at": "clap_derive/Cargo.toml:29", "has": "proc-macro = true"}]` |  |  |  |  |  |
| Argument lexer | funzionalità |  | clap |  | The clap_lex crate: splits raw OS-string arguments into long flags, short flag clusters, values and the -- escape, with a cursor the parser moves. | clap_lex | `[{"at": "clap_lex/src/lib.rs:129", "has": "pub struct RawArgs"}]` |  |  |  |  |  |
| Shell completion | altro |  | clap |  | The clap_complete crate: generates completion scripts for bash, zsh, fish, elvish and PowerShell, and (unstable-dynamic) answers completion requests at run time. | clap_complete | `[{"at": "clap_complete/Cargo.toml:2", "has": "name = \"clap_complete\""}]` |  |  |  |  |  |
| Nushell completion | altro |  | clap |  | The clap_complete_nushell crate: a clap_complete generator that writes Nushell extern definitions. | clap_complete_nushell | `[{"at": "clap_complete_nushell/Cargo.toml:2", "has": "name = \"clap_complete_nushell\""}]` |  |  |  |  |  |
| Man page generator | altro |  | clap |  | The clap_mangen crate: renders a command as ROFF manual pages. | clap_mangen | `[{"at": "clap_mangen/Cargo.toml:2", "has": "name = \"clap_mangen\""}]` |  |  |  |  |  |
| Benchmarks | altro |  | clap |  | The unpublished clap_bench crate: divan benchmarks that build and parse empty, simple, complex, rustup-like and ripgrep-like commands. | clap_bench | `[{"at": "clap_bench/Cargo.toml:5", "has": "publish = false"}, {"at": "clap_bench/benches/simple.rs:27", "has": "get_matches_from(vec![\"myprog\", \"-f\"])"}]` |  |  |  |  |  |
| Example programs | altro |  | clap |  | Runnable example CLIs of the clap package (cookbook, builder and derive tutorials, derive reference), each with a .md transcript that trycmd verifies. | examples | `[{"at": "examples/README.md:15", "has": "verified using [trycmd]"}]` |  |  |  |  |  |
| API documentation | altro |  | clap | docs.rs | Crate documentation, tutorials, cookbook, FAQ and feature list, compiled only with the unstable-doc feature that docs.rs enables. | src/lib.rs, src/_concepts.rs, src/_cookbook, src/_derive, src/_faq.rs, src/_features.rs, src/_tutorial.rs | `[{"at": "src/lib.rs:95", "has": "#[cfg(feature = \"unstable-doc\")]"}, {"at": "Cargo.toml:148", "has": "features = [\"unstable-doc\"]"}]` |  |  |  |  |  |
| Test suites | altro |  | clap |  | Integration tests of the clap package: builder and derive behaviour, compile-fail derive diagnostics, and trycmd runs of the examples and of a stdio fixture binary. | tests, src/bin/stdio-fixture.rs | `[{"at": "tests/builder/main.rs:5", "has": "automod::dir!(\"tests/builder\")"}]` |  |  |  |  |  |
| Build and CI automation | altro |  | clap |  | Makefile of feature-set targets, GitHub Actions workflows, release, audit, lint and dependency-update configuration. | .github, Makefile, release.toml, deny.toml, .pre-commit-config.yaml, typos.toml, committed.toml, .clippy.toml, .cargo/config.toml | `[{"at": "Makefile:1", "has": "# CI Steps"}, {"at": ".github/workflows/ci.yml:1", "has": "name: CI"}]` |  |  |  |  |  |
| Command builder API | funzionalità |  | Builder library |  | Command, Arg, ArgGroup, value parsers and styles: the model a program builds, with get_matches entry points that start parsing. | clap_builder/src/builder, clap_builder/src/macros.rs, clap_builder/src/mkeymap.rs | `[{"at": "clap_builder/src/builder/command.rs:133", "has": "pub fn new(name: impl Into<Str>) -> Self"}, {"at": "clap_builder/src/builder/command.rs:663", "has": "pub fn get_matches(self) -> ArgMatches"}]` |  |  |  |  |  |
| Argument parser | funzionalità |  | Builder library |  | Walks the lexed arguments against the command, fills ArgMatches, validates conflicts and requirements, and suggests near names. | clap_builder/src/parser | `[{"at": "clap_builder/src/parser/parser.rs:49", "has": "pub(crate) fn get_matches_with("}, {"at": "clap_builder/src/parser/validator.rs:24", "has": "pub(crate) fn validate(&mut self, matcher: &mut ArgMatcher)"}]` |  |  |  |  |  |
| Help and usage output | funzionalità |  | Builder library |  | Renders help, usage lines and wrapped text, and writes styled output to stdout or stderr. | clap_builder/src/output | `[{"at": "clap_builder/src/output/help.rs:9", "has": "pub(crate) fn write_help("}, {"at": "clap_builder/src/output/fmt.rs:36", "has": "pub(crate) fn print(&self)"}]` |  |  |  |  |  |
| Errors | funzionalità |  | Builder library |  | Error kinds with context, their formatting, and the exit with status 0 (help, version) or 2 (usage error). | clap_builder/src/error | `[{"at": "clap_builder/src/error/mod.rs:245", "has": "pub fn exit(&self) -> !"}]` |  |  |  |  |  |
| Derive traits | funzionalità |  | Builder library |  | Parser, CommandFactory, FromArgMatches, Args, Subcommand and ValueEnum traits that derived types implement. | clap_builder/src/derive.rs | `[{"at": "clap_builder/src/derive.rs:29", "has": "pub trait Parser: FromArgMatches + CommandFactory + Sized"}]` |  |  |  |  |  |
| Lexer tests | altro |  | Argument lexer |  | Test suite of clap_lex for long, short and parsed arguments. | clap_lex/tests | `[{"at": "clap_lex/tests/testsuite/main.rs:1", "has": "automod::dir!(\"tests/testsuite\")"}]` |  |  |  |  |  |
| Static completion generators | funzionalità |  | Shell completion |  | The Generator trait, generate and generate_to, and the bash, zsh, fish, elvish and PowerShell script writers. | clap_complete/src/aot | `[{"at": "clap_complete/src/aot/generator/mod.rs:14", "has": "pub trait Generator"}, {"at": "clap_complete/src/aot/shells/shell.rs:15", "has": "pub enum Shell"}]` |  |  |  |  |  |
| Dynamic completion engine | funzionalità |  | Shell completion |  | Computes completion candidates for the word under the cursor from the command, including custom completers. | clap_complete/src/engine | `[{"at": "clap_complete/src/engine/complete.rs:15", "has": "pub fn complete("}]` |  |  |  |  |  |
| Completion environment registration | funzionalità |  | Shell completion |  | CompleteEnv: when the COMPLETE variable names a shell, prints that shell's registration script or the candidates and exits, otherwise lets the program run. | clap_complete/src/env | `[{"at": "clap_complete/src/env/mod.rs:98", "has": "pub struct CompleteEnv"}, {"at": "clap_complete/src/env/mod.rs:215", "has": "std::env::var_os(self.var)"}]` |  |  |  |  |  |
| Completion examples | applicazione |  | Shell completion | Terminal | Example CLIs completion, completion-derive, dynamic and exhaustive that print completion scripts or answer dynamic completion. | clap_complete/examples | `[{"at": "clap_complete/examples/completion.rs:5", "has": "cargo run --example completion -- --generate=zsh"}, {"at": "clap_complete/examples/dynamic.rs:19", "has": "CompleteEnv::with_factory(command).complete()"}]` |  |  |  |  |  |
| Completion tests | altro |  | Shell completion |  | Snapshot tests of the generated scripts and, with unstable-shell-tests, completion run in real shells through completest. | clap_complete/tests | `[{"at": "clap_complete/tests/testsuite/common.rs:401", "has": "pub(crate) fn load_runtime"}]` |  |  |  |  |  |
| Nushell generator | funzionalità |  | Nushell completion |  | Implements Generator for Nushell, writing extern declarations for the command tree. | clap_complete_nushell/src | `[{"at": "clap_complete_nushell/src/lib.rs:33", "has": "impl Generator for Nushell"}]` |  |  |  |  |  |
| Nushell completion examples | applicazione |  | Nushell completion | Terminal | Example CLIs that print Nushell completions for small command trees. | clap_complete_nushell/examples | `[{"at": "clap_complete_nushell/examples/nushell_completion.rs:11", "has": "generate(Nushell, &mut cmd, \"myapp\", &mut io::stdout())"}]` |  |  |  |  |  |
| Nushell completion tests | altro |  | Nushell completion |  | Snapshot tests of the Nushell output and, with unstable-shell-tests, completion run in Nushell. | clap_complete_nushell/tests | `[{"at": "clap_complete_nushell/tests/completion.rs:10", "has": "fn register_completion()"}]` |  |  |  |  |  |
| Man page renderer | funzionalità |  | Man page generator |  | Man: builds the command, renders title, name, synopsis, options, subcommands and other sections as ROFF, and writes one page per subcommand with generate_to. | clap_mangen/src | `[{"at": "clap_mangen/src/lib.rs:151", "has": "pub fn render(&self, w: &mut dyn Write)"}]` |  |  |  |  |  |
| Man page example | applicazione |  | Man page generator | Terminal | Example program that prints the man page of a sample myapp command. | clap_mangen/examples | `[{"at": "clap_mangen/examples/man.rs:5", "has": "cargo run --example man \| man -l -"}]` |  |  |  |  |  |
| Man page tests | altro |  | Man page generator |  | Snapshot tests of the ROFF output. | clap_mangen/tests | `[{"at": "clap_mangen/tests/testsuite/main.rs:1", "has": "automod::dir!(\"tests/testsuite\")"}]` |  |  |  |  |  |
| Cookbook examples | applicazione |  | Example programs | Terminal | How-to CLIs (demo, git, pacman, busybox and hostname multicall, find, repl, typed values), in builder and derive style. | examples/cargo-example.rs, examples/cargo-example-derive.rs, examples/demo.rs, examples/escaped-positional.rs, examples/escaped-positional-derive.rs, examples/find.rs, examples/git.rs, examples/git-derive.rs, examples/multicall-busybox.rs, examples/multicall-hostname.rs, examples/pacman.rs, examples/repl.rs, examples/repl-derive.rs, examples/typed-derive, examples/snapshots | `[{"at": "examples/pacman.rs:4", "has": "Command::new(\"pacman\")"}, {"at": "examples/demo.rs:4", "has": "#[derive(Parser, Debug)]"}]` |  |  |  |  |  |
| Builder tutorial | applicazione |  | Example programs | Terminal | Step-by-step tutorial CLIs written with the builder API. | examples/tutorial_builder | `[{"at": "examples/tutorial_builder/01_quick.rs:6", "has": "command!()"}]` |  |  |  |  |  |
| Derive tutorial | applicazione |  | Example programs | Terminal | Step-by-step tutorial CLIs written with the derive API. | examples/tutorial_derive | `[{"at": "examples/tutorial_derive/01_quick.rs:5", "has": "#[derive(Parser)]"}]` |  |  |  |  |  |
| Derive reference examples | applicazione |  | Example programs | Terminal | Interop examples mixing derived and hand-built arguments and subcommands. | examples/derive_ref | `[{"at": "examples/derive_ref/augment_args.rs:12", "has": "DerivedArgs::augment_args(cli)"}]` |  |  |  |  |  |
| Builder API tests | altro |  | Test suites |  | Integration tests of commands, arguments, groups, help, errors and environment values built with the builder API. | tests/builder, tests/macros.rs | `[{"at": "tests/builder/main.rs:5", "has": "automod::dir!(\"tests/builder\")"}]` |  |  |  |  |  |
| Derive tests | altro |  | Test suites |  | Integration tests of the derive API, with terminal SVG snapshots of markdown help. | tests/derive | `[{"at": "tests/derive/main.rs:5", "has": "automod::dir!(\"tests/derive\")"}]` |  |  |  |  |  |
| Derive compile-fail tests | altro |  | Test suites |  | trybuild cases whose expected compiler diagnostics are pinned to stable 1.100. | tests/derive_ui, tests/derive_ui.rs | `[{"at": "tests/derive_ui.rs:15", "has": "t.compile_fail(\"tests/derive_ui/*.rs\")"}]` |  |  |  |  |  |
| Example and UI snapshot tests | altro |  | Test suites |  | trycmd runs that compile every example and the stdio-fixture binary and compare their output with the .md and .toml transcripts. | tests/examples.rs, tests/ui.rs, tests/ui, src/bin/stdio-fixture.rs | `[{"at": "tests/examples.rs:40", "has": "t.case(\"examples/**/*.md\")"}, {"at": "tests/ui.rs:41", "has": "t.case(\"tests/ui/*.toml\")"}]` |  |  |  |  |  |
| Makefile targets | altro |  | Build and CI automation |  | Pattern targets check-%, build-%, test-%, clippy-%, test-ui-% and doc over named feature sets (minimal, default, wasm, full, next, debug, release). | Makefile | `[{"at": "Makefile:33", "has": "test-%:"}, {"at": "Makefile:15", "has": "_FEATURES = minimal default wasm full debug release"}]` |  |  |  |  |  |
| CI workflow | altro |  | Build and CI automation | Github Actions | Pull-request and main-branch CI: test matrix over operating systems and feature sets, shell integration, check (MSRV, wasm, debug, release), UI tests, minimal versions, lockfile, docs, rustfmt, clippy, coverage and CITATION validation. | .github/workflows/ci.yml | `[{"at": ".github/workflows/ci.yml:82", "has": "make test-${{matrix.features}}"}]` |  |  |  |  |  |
| Monthly Rust toolchain check | lavoro a orario |  | Build and CI automation | Github Actions | Monthly run of the test matrix on stable, beta and nightly, and of the full tests after cargo update to the latest dependencies. | .github/workflows/rust-next.yml | `[{"at": ".github/workflows/rust-next.yml:8", "has": "cron: '3 3 3 * *'"}]` |  |  |  |  |  |
| Audit workflow | altro |  | Build and CI automation | Github Actions | cargo-deny checks of advisories, bans, licences and sources, and a zizmor scan of the workflows. | .github/workflows/audit.yml, deny.toml | `[{"at": ".github/workflows/audit.yml:50", "has": "EmbarkStudios/cargo-deny-action"}]` |  |  |  |  |  |
| Release workflow | altro |  | Build and CI automation | Github Actions | On a v* tag, extracts the release notes from CHANGELOG.md and creates, then publishes, the GitHub release. | .github/workflows/post-release.yml, .github/workflows/release-notes.py | `[{"at": ".github/workflows/post-release.yml:33", "has": "release-notes.py --tag ${TAG}"}, {"at": ".github/workflows/release-notes.py:14", "has": "default=\"CHANGELOG.md\""}]` |  |  |  |  |  |
| Template update job | lavoro a orario |  | Build and CI automation | Github Actions | Monthly merge of the upstream Rust project template into a template-update branch with an auto-merged pull request. | .github/workflows/template.yml | `[{"at": ".github/workflows/template.yml:8", "has": "cron: '1 1 1 * *'"}]` |  |  |  |  |  |
| Pull request checks | altro |  | Build and CI automation | Github Actions | pre-commit hooks through prek, conventional-commit linting with committed and spell checking with typos. | .github/workflows/pre-commit.yml, .github/workflows/committed.yml, .github/workflows/spelling.yml, .pre-commit-config.yaml, typos.toml, committed.toml | `[{"at": ".github/workflows/pre-commit.yml:30", "has": "j178/prek-action"}, {"at": ".github/workflows/spelling.yml:27", "has": "crate-ci/typos"}]` |  |  |  |  |  |
| Release configuration | altro |  | Build and CI automation |  | cargo-release settings: crates.io owners, allowed branches, shared versions, the v{{version}} tag and the CHANGELOG and CITATION replacements. | release.toml, Cargo.toml | `[{"at": "release.toml:1", "has": "owners = ["}, {"at": "Cargo.toml:154", "has": "[package.metadata.release]"}]` |  |  |  |  |  |
| Dependency update settings | altro |  | Build and CI automation |  | Renovate configuration: monthly schedule, pinned action digests, pre-commit updates. | .github/renovate.json5 | `[{"at": ".github/renovate.json5:2", "has": "helpers:pinGitHubActionDigests"}]` |  |  |  |  |  |
| Repository settings | altro |  | Build and CI automation |  | Repository description, topics and merge options synced to GitHub by the Probot settings app. | .github/settings.yml | `[{"at": ".github/settings.yml:1", "has": "probot.github.io/apps/settings"}]` |  |  |  |  |  |
| Developer | attore | external |  |  | A contributor or maintainer who verifies changes, runs benchmarks and cuts releases. |  | `[{"at": "CONTRIBUTING.md:81", "has": "$ make test-full"}]` | CONTRIBUTING.md:81, release.toml:3 |  |  |  |  |
| CLI user | attore | external |  |  | A person who runs a clap-based program in a terminal, asks for help or completes words in a shell. |  | `[{"at": "examples/demo.md:2", "has": "$ demo --help"}]` | examples/demo.md:2, clap_mangen/examples/man.rs:5 |  |  |  |  |
| Caller application | applicazione | external |  |  | Any program outside the repository that adds clap and its companion crates as dependencies. |  | `[{"at": "README.md:18", "has": "$ cargo add clap"}]` | README.md:18, clap_complete/src/aot/generator/mod.rs:229, clap_mangen/src/lib.rs:128 | piattaforma di integrazione | Rust program that depends on clap to parse its command line and to ship completions and man pages | in-process Rust API calls, derive macros at compile time, build scripts calling generate_to |  |
| Terminal | dispositivo | external |  |  | The terminal where a clap program reads its arguments and prints help, errors and generated scripts; its width drives help wrapping. |  | `[{"at": "clap_builder/Cargo.toml:66", "has": "terminal_size"}, {"at": "clap_builder/src/output/fmt.rs:51", "has": "std::io::stdout().lock()"}]` | clap_builder/Cargo.toml:66, clap_builder/src/output/fmt.rs:51 |  |  |  |  |
| User shell | applicazione | external |  |  | The shell of the person using a clap program. |  | `[{"at": "clap_complete/src/env/mod.rs:38", "has": "source <(COMPLETE=bash your_program)"}]` | clap_complete/src/aot/shells/shell.rs:15, clap_complete/src/env/mod.rs:38 | piattaforma di integrazione | the user's interactive shell (bash, zsh, fish, elvish, PowerShell or Nushell) that offers completions | sources a generated completion script, or calls the program back with COMPLETE set for dynamic candidates |  |
| Generated completion scripts | filesystem | external |  |  | Completion script files written into a caller-chosen directory (often OUT_DIR of a build script). |  | `[{"at": "clap_complete/src/aot/generator/mod.rs:246", "has": "File::create(&path)"}]` | clap_complete/src/aot/generator/mod.rs:246 |  |  |  |  |
| Generated man pages | filesystem | external |  |  | ROFF man page files, one per visible subcommand, written into a caller-chosen directory. |  | `[{"at": "clap_mangen/src/lib.rs:120", "has": "std::fs::File::create(&filepath)"}]` | clap_mangen/src/lib.rs:120 |  |  |  |  |
| GitHub | servizio o API | external |  |  | Hosts clap-rs/clap, its tags, releases and pull requests, and triggers the workflows. |  | `[{"at": "Cargo.toml:14", "has": "repository = \"https://github.com/clap-rs/clap\""}]` | Cargo.toml:14, .github/workflows/post-release.yml:38 | provider | source repository, pull requests, tags and releases | git pushes and pull requests; gh CLI calls from workflows | github |
| Github Actions | servizio o API | external |  |  | Runs the nine workflows of .github/workflows on Linux, Windows and macOS runners. |  | `[{"at": ".github/workflows/ci.yml:66", "has": "runs-on: ${{ matrix.os }}"}]` | .github/workflows/ci.yml:29 | provider | CI runner for tests, checks, audits, releases and scheduled jobs | workflow YAML run on pull requests, pushes, tags and schedules | github.actions |
| crates.io | servizio o API | external |  |  | Serves the dependencies pinned in Cargo.lock and receives the published clap crates. |  | `[{"at": "Cargo.lock:444", "has": "registry+https://github.com/rust-lang/crates.io-index"}]` | Cargo.lock:444, release.toml:1, README.md:5 | provider | Rust package registry: source of dependencies and destination of published crates | cargo dependency resolution and cargo-release publication | crates-io |
| docs.rs | servizio o API | external |  |  | Builds and serves the clap documentation, tutorial and cookbook. |  | `[{"at": "Cargo.toml:147", "has": "[package.metadata.docs.rs]"}]` | Cargo.toml:147, README.md:26 | provider | hosted API documentation of each published version | builds rustdoc of the published crate with the features in package.metadata.docs.rs |  |
| Renovate | servizio o API | external |  |  | Opens dependency update pull requests on the monthly schedule. |  | `[{"at": ".github/renovate.json5:3", "has": "schedule: ["}]` | .github/renovate.json5 | provider | automated dependency and action update bot | repository configuration file read by the bot, which opens pull requests | renovate |
| Rust project template | altro | external |  |  | The epage/_rust template repository. |  | `[{"at": ".github/workflows/template.yml:15", "has": "TEMPLATE_URL: \"https://github.com/epage/_rust.git\""}]` | .github/workflows/template.yml:15 | piattaforma di integrazione | upstream project template whose CI and lint setup is merged in monthly | git fetch and merge of its main branch from the template workflow |  |

## 4. Flows

### Argument parsing with the builder API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CLI user, Cookbook examples, Command builder API, Argument lexer, Argument parser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI user | runs pacman with its arguments |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Cookbook examples | typed argument values the program acts on |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI user | Cookbook examples | command line typed by the user | attiva | examples/pacman.rs:72 | cli().get_matches() |
| 2 | Cookbook examples | Command builder API | command definition with arguments and subcommands | chiama | examples/pacman.rs:4 | Command::new("pacman") |
| 3 | Command builder API | Argument lexer | raw OS-string arguments | chiama | clap_builder/src/builder/command.rs:866 | clap_lex::RawArgs::new(itr) |
| 4 | Command builder API | Argument parser | built command and argument cursor | chiama | clap_builder/src/builder/command.rs:4360 | Parser::new(self) |
| 5 | Argument parser | Argument lexer | next lexed argument (long, short cluster, value or escape) | chiama | clap_builder/src/parser/parser.rs:106 | raw_args.next(&mut args_cursor) |
| 6 | Argument parser | Cookbook examples | validated argument matches (ArgMatches) | legge | examples/pacman.rs:78 | .get_many::<String>("search") |

### Help, usage and error display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CLI user, Argument parser, Help and usage output, Errors, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI user | asks for help or version, or types a wrong argument |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Terminal | help, version or error message |
| state change | Errors | process exits with status 0 for help and version, 2 for a usage error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI user | Argument parser | --help, --version or an invalid argument | attiva | clap_builder/src/parser/parser.rs:1621 | fn help_err(&self, use_long: bool) |
| 2 | Argument parser | Help and usage output | command and the arguments already used, for the usage line | chiama | clap_builder/src/parser/parser.rs:182 | Usage::new(self.cmd).create_usage_with_title(&[]) |
| 3 | Argument parser | Errors | rendered help, or the error kind with its context and suggestions | chiama | clap_builder/src/parser/parser.rs:1623 | ClapError::display_help(self.cmd, styled) |
| 4 | Errors | Help and usage output | styled message, stream and color choice | chiama | clap_builder/src/error/mod.rs:278 | Colorizer::new(self.stream(), color_when) |
| 5 | Help and usage output | Terminal | colored help, usage or error text on stdout or stderr | scrive | clap_builder/src/output/fmt.rs:47 | std::io::stderr().lock() |

### Argument parsing with the derive API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Cookbook examples, Facade crate, Derive macros, Derive traits, Command builder API, Argument parser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Cookbook examples | demo starts and calls Args::parse() |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Cookbook examples | Args struct filled from the command line |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cookbook examples | Facade crate | derive(Parser) attribute imported from clap | usa | examples/demo.rs:1 | use clap::Parser; |
| 2 | Facade crate | Derive macros | re-exported derive macros | usa | src/lib.rs:93 | pub use clap_derive::{self, Args, Parser, Subcommand, ValueEnum}; |
| 3 | Derive macros | Derive traits | generated CommandFactory and FromArgMatches implementations | usa | clap_derive/src/derives/into_app.rs:53 | clap::CommandFactory for #item_name |
| 4 | Cookbook examples | Derive traits | parse request | chiama | examples/demo.rs:17 | Args::parse() |
| 5 | Derive traits | Command builder API | generated command, then get_matches | chiama | clap_builder/src/derive.rs:32 | <Self as CommandFactory>::command().get_matches() |
| 6 | Command builder API | Argument parser | built command and arguments | chiama | clap_builder/src/builder/command.rs:4360 | Parser::new(self) |
| 7 | Argument parser | Derive macros | matched values taken out by the generated code | legge | clap_derive/src/derives/args.rs:674 | remove_one::<#convert_type> |
| 8 | Derive traits | Cookbook examples | typed arguments struct | legge | examples/demo.rs:19 | for _ in 0..args.count |

### Completion script generation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Caller application, Completion examples, Nushell completion examples, Static completion generators, Command builder API, Nushell generator, Generated completion scripts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Caller application | a build script or a subcommand calls generate_to or generate |
| comando | Completion examples | cargo run --example completion -- --generate=<shell> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Generated completion scripts | completion script written to a file or to stdout for redirection |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Caller application | Static completion generators | shell, command, binary name and output directory | chiama | clap_complete/src/aot/generator/mod.rs:229 | pub fn generate_to<G, S, T>( |
| 2 | Completion examples | Static completion generators | chosen shell and command | chiama | clap_complete/examples/completion.rs:98 | generate(generator, cmd, cmd.get_name().to_owned(), &mut io::stdout()) |
| 3 | Nushell completion examples | Static completion generators | Nushell generator and command | chiama | clap_complete_nushell/examples/nushell_completion.rs:11 | generate(Nushell, &mut cmd |
| 4 | Static completion generators | Command builder API | build of the command tree | chiama | clap_complete/src/aot/generator/mod.rs:294 | cmd.build(); |
| 5 | Static completion generators | Nushell generator | built command and output buffer | chiama | clap_complete/src/aot/generator/mod.rs:295 | generator.generate(cmd, buf); |
| 6 | Static completion generators | Generated completion scripts | bash, zsh, fish, elvish or PowerShell completion script | scrive | clap_complete/src/aot/generator/mod.rs:246 | File::create(&path) |
| 7 | Nushell generator | Generated completion scripts | Nushell extern declarations | scrive | clap_complete_nushell/src/lib.rs:38 | fn generate(&self, cmd: &Command, buf: &mut dyn std::io::Write) |

### Dynamic shell completion

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User shell, Completion examples, Completion environment registration, Dynamic completion engine, Argument lexer, Command builder API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User shell | TAB pressed, or the shell startup sourcing the registration |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | User shell | completion candidates offered, or completion registered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User shell | Completion examples | program call with COMPLETE=<shell> and the words being completed | chiama | clap_complete/examples/dynamic.rs:19 | CompleteEnv::with_factory(command).complete() |
| 2 | Completion examples | Completion environment registration | command factory and process arguments | chiama | clap_complete/src/env/mod.rs:185 | pub fn complete(self) |
| 3 | Completion environment registration | Dynamic completion engine | command, words and cursor index | chiama | clap_complete/src/env/shells.rs:91 | crate::engine::complete(cmd, args, index, current_dir) |
| 4 | Dynamic completion engine | Command builder API | build of the command tree | chiama | clap_complete/src/engine/complete.rs:22 | cmd.build(); |
| 5 | Dynamic completion engine | Argument lexer | words already typed | chiama | clap_complete/src/engine/complete.rs:24 | clap_lex::RawArgs::new(args) |
| 6 | Completion environment registration | User shell | registration script, or completion candidates | trasferisce | clap_complete/src/env/mod.rs:251 | std::io::stdout().write_all(&buf) |

### Man page generation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CLI user, Man page example, Caller application, Man page renderer, Command builder API, Terminal, Generated man pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI user | cargo run --example man \| man -l - |
| comando | Caller application | clap_mangen::generate_to from a build script or xtask |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Terminal | manual page displayed by man |
| state change | Generated man pages | man page files written |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI user | Man page example | run of the example piped into man | attiva | clap_mangen/examples/man.rs:5 | cargo run --example man \| man -l - |
| 2 | Man page example | Man page renderer | command definition | chiama | clap_mangen/examples/man.rs:37 | Man::new(cmd).render(&mut io::stdout()) |
| 3 | Caller application | Man page renderer | command and output directory | chiama | clap_mangen/src/lib.rs:128 | pub fn generate_to( |
| 4 | Man page renderer | Command builder API | command build and metadata reads | chiama | clap_mangen/src/lib.rs:31 | cmd.build(); |
| 5 | Man page renderer | Terminal | ROFF manual page on stdout | scrive | clap_mangen/src/lib.rs:151 | pub fn render(&self, w: &mut dyn Write) |
| 6 | Man page renderer | Generated man pages | one ROFF page per visible subcommand | scrive | clap_mangen/src/lib.rs:120 | std::fs::File::create(&filepath) |

### Pull request test matrix

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, CI workflow, Makefile targets, Builder API tests, Derive tests, Derive compile-fail tests, Example and UI snapshot tests, Cookbook examples, Lexer tests, Man page tests, Completion tests, Nushell completion tests, User shell |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | pull request, or push to a *main branch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | CI workflow | CI job passes or fails |
| state change | GitHub | coverage report uploaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | CI workflow | pull request or push to a main branch | attiva | .github/workflows/ci.yml:7 | pull_request: |
| 2 | CI workflow | Makefile targets | make build-<features>, test-<features> and test-ui-<features> | chiama | .github/workflows/ci.yml:82 | make test-${{matrix.features}} |
| 3 | Makefile targets | Builder API tests | cargo test with the feature set over the workspace | chiama | Makefile:34 | cargo test ${_FEATURES_${@:test-%=%}} ${ARGS} |
| 4 | Makefile targets | Derive tests | cargo test with the feature set over the workspace | chiama | Makefile:34 | cargo test ${_FEATURES_${@:test-%=%}} ${ARGS} |
| 5 | Makefile targets | Example and UI snapshot tests | cargo test with the feature set over the workspace | chiama | Makefile:34 | cargo test ${_FEATURES_${@:test-%=%}} ${ARGS} |
| 6 | Makefile targets | Lexer tests | cargo test --workspace | chiama | Makefile:7 | ARGS?=--workspace |
| 7 | Makefile targets | Man page tests | cargo test --workspace | chiama | Makefile:7 | ARGS?=--workspace |
| 8 | Makefile targets | Derive compile-fail tests | cargo +1.100 test --test derive_ui | chiama | Makefile:40 | --test derive_ui --features derive,unstable-derive-ui-tests |
| 9 | Example and UI snapshot tests | Cookbook examples | compiled example binaries run against their .md transcripts | chiama | tests/examples.rs:39 | trycmd::cargo::compile_examples |
| 10 | CI workflow | Completion tests | cargo test -p clap_complete with unstable-dynamic and unstable-shell-tests | chiama | .github/workflows/ci.yml:106 | cargo test -p clap_complete -F unstable-dynamic -F unstable-shell-tests |
| 11 | Completion tests | User shell | completion requests typed into bash, zsh, fish or elvish in a pseudo-terminal | chiama | clap_complete/tests/testsuite/common.rs:401 | pub(crate) fn load_runtime |
| 12 | CI workflow | Nushell completion tests | cargo test -p clap_complete_nushell with unstable-shell-tests | chiama | .github/workflows/ci.yml:120 | cargo test -p clap_complete_nushell -F unstable-shell-tests |
| 13 | CI workflow | GitHub | Cobertura coverage report from cargo tarpaulin | scrive | .github/workflows/ci.yml:288 | actions/upload-code-coverage |

### Monthly toolchain and latest-dependency check

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Monthly Rust toolchain check, Makefile targets, Builder API tests, crates.io |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Monthly Rust toolchain check | cron 3 3 3 * * (03:03 on the 3rd of each month) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Monthly Rust toolchain check | job passes or fails |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | crates.io | Monthly Rust toolchain check | latest compatible dependency versions | legge | .github/workflows/rust-next.yml:117 | run: cargo update |
| 2 | Monthly Rust toolchain check | Makefile targets | make build-<features> and test-<features> on stable, beta and nightly | chiama | .github/workflows/rust-next.yml:79 | make test-${{matrix.features}} |
| 3 | Makefile targets | Builder API tests | cargo test with the feature set | chiama | Makefile:34 | cargo test ${_FEATURES_${@:test-%=%}} ${ARGS} |

### Crate release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Release configuration, crates.io, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | runs cargo-release (the command itself is not written in the repository) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | crates.io | new crate versions published |
| state change | GitHub | release tag pushed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Release configuration | release run on an allowed branch | attiva | release.toml:3 | allow-branch = ["main", "v*-main"] |
| 2 | Release configuration | crates.io | published crate versions with their owners | trasferisce | release.toml:1 | owners = ["github:clap-rs:Admins" |
| 3 | Release configuration | GitHub | version tag v{{version}} | trasferisce | Cargo.toml:156 | tag-name = "v{{version}}" |

### GitHub release creation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Release workflow |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push of a v* tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | GitHub release published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Release workflow | pushed v* tag | attiva | .github/workflows/post-release.yml:9 | - "v*" |
| 2 | Release workflow | GitHub | draft release with notes from CHANGELOG.md, then published | chiama | .github/workflows/post-release.yml:38 | gh release create $TAG --verify-tag --draft |

### Dependency and workflow audit

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Audit workflow |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | pull request, or push to main |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | advisory issue or failed check |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Audit workflow | pull request or push to main | attiva | .github/workflows/audit.yml:7 | pull_request: |
| 2 | Audit workflow | GitHub | advisory issues and check results | scrive | .github/workflows/audit.yml:35 | issues: write |

### Template synchronisation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Template update job, Rust project template, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Template update job | cron 1 1 1 * * or manual dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | template merge pull request opened and set to auto-merge |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Rust project template | Template update job | template branch commits | legge | .github/workflows/template.yml:40 | git fetch template |
| 2 | Template update job | GitHub | template-update branch and auto-merged pull request | chiama | .github/workflows/template.yml:53 | gh pr create --head template-update |

### Dependency update pull requests

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Dependency update settings, Renovate |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Renovate | before 5am on the first day of the month |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Renovate | dependency update pull requests opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependency update settings | Renovate | schedule, pinning and pre-commit update rules | legge | .github/renovate.json5:3 | schedule: [ |

### API documentation build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | API documentation, docs.rs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | docs.rs | a new version published on crates.io |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | docs.rs | documentation pages for the version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API documentation | docs.rs | crate docs, tutorials and cookbook built with unstable-doc | legge | src/lib.rs:84 | #![cfg_attr(docsrs, feature(doc_cfg))] |

### Parser benchmarks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Benchmarks, Command builder API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | runs the divan benchmarks of clap_bench |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Benchmarks | timings per benchmark |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Benchmarks | benchmark run | attiva | clap_bench/Cargo.toml:20 | [[bench]] |
| 2 | Benchmarks | Command builder API | command builds and parses of sample argument lists | chiama | clap_bench/benches/simple.rs:27 | create_app!().get_matches_from(vec!["myprog", "-f"]) |

### Pull request lint checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Pull request checks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Pull request checks | hooks, commit messages and spelling pass or fail |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Pull request checks | pull request or push to main | attiva | .github/workflows/pre-commit.yml:6 | pull_request: |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| cargo-crate | . | Cargo.toml |
| cargo-crate | clap_builder | clap_builder/Cargo.toml |
| cargo-crate | clap_derive | clap_derive/Cargo.toml |
| cargo-crate | clap_lex | clap_lex/Cargo.toml |
| cargo-crate | clap_complete | clap_complete/Cargo.toml |
| cargo-crate | clap_complete_nushell | clap_complete_nushell/Cargo.toml |
| cargo-crate | clap_mangen | clap_mangen/Cargo.toml |
| cargo-crate | clap_bench | clap_bench/Cargo.toml |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | build | test | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clap | library | . | cargo | Cargo.toml | Cargo.lock | rust, markdown, toml, makefile, yaml, python | `[{"tool": "rust", "version": "1.85", "declared_in": "Cargo.toml:17"}, {"tool": "rust", "version": "1.100", "declared_in": ".github/workflows/ci.yml:17"}, {"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:43"}, {"tool": "rust", "version": "1.85", "declared_in": ".github/workflows/ci.yml:130"}, {"tool": "rust", "version": "nightly", "declared_in": ".github/workflows/ci.yml:194"}, {"tool": "rust", "version": "1.100", "declared_in": "Makefile:13"}, {"tool": "rust", "version": "beta", "declared_in": ".github/workflows/rust-next.yml:33"}, {"tool": "rust", "version": "nightly", "declared_in": ".github/workflows/rust-next.yml:45"}, {"tool": "prek", "version": "v0.5.12", "declared_in": ".github/workflows/pre-commit.yml:32"}]` | rust, cargo, make, trycmd, trybuild, snapbox, rustversion, jiff, shlex, automod, clap-cargo, semver, github-actions, rust-cache, cargo-release, cargo-deny, cargo-tarpaulin, zizmor, prek, pre-commit, typos, committed, cffconvert, renovate, docs.rs, python | `{"command": "make build-${{matrix.features}}", "declared_in": ".github/workflows/ci.yml:80"}` | `{"command": "make test-${{matrix.features}}", "declared_in": ".github/workflows/ci.yml:82", "runner": "cargo test", "source": "ci"}` | no | A simple to use, efficient and full-featured command line argument parser: the facade crate, with its example programs and tutorials. |
| clap_builder | library | clap_builder | cargo | clap_builder/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.85", "declared_in": "Cargo.toml:17"}]` | rust, anstyle, anstream, strsim, unicase, terminal_size, backtrace, unicode-width, snapbox, static_assertions, unic-emoji-char, color-print |  |  | no | The builder API and parser behind clap. |
| clap_derive | library | clap_derive | cargo | clap_derive/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.85", "declared_in": "Cargo.toml:17"}]` | rust, proc-macro, syn, quote, proc-macro2, heck, pulldown-cmark, anstyle |  |  | no | Proc-macro crate that derives Parser, Args, Subcommand and ValueEnum from a struct or enum. |
| clap_lex | library | clap_lex | cargo | clap_lex/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.85", "declared_in": "Cargo.toml:17"}]` | rust, automod |  |  | no | Minimal, flexible command line lexer used by the parser. |
| clap_complete | library | clap_complete | cargo | clap_complete/Cargo.toml | Cargo.lock | rust, shell, fish, powershell, elvish | `[{"tool": "rust", "version": "1.85", "declared_in": "Cargo.toml:17"}]` | rust, bash, zsh, fish, elvish, powershell, is_executable, shlex, completest, completest-pty, snapbox, trycmd, automod |  | `{"command": "cargo test -p clap_complete -F unstable-dynamic -F unstable-shell-tests", "declared_in": ".github/workflows/ci.yml:106", "runner": "cargo test", "source": "ci"}` | no | Generates shell completion scripts for a clap Command. |
| clap_complete_nushell | library | clap_complete_nushell | cargo | clap_complete_nushell/Cargo.toml | Cargo.lock | rust, nushell | `[{"tool": "rust", "version": "1.85", "declared_in": "Cargo.toml:17"}]` | rust, nushell, completest, completest-nu, snapbox |  | `{"command": "cargo test -p clap_complete_nushell -F unstable-shell-tests", "declared_in": ".github/workflows/ci.yml:120", "runner": "cargo test", "source": "ci"}` | no | Generator of Nushell completion scripts, used with clap_complete. |
| clap_mangen | library | clap_mangen | cargo | clap_mangen/Cargo.toml | Cargo.lock | rust, roff | `[{"tool": "rust", "version": "1.85", "declared_in": "Cargo.toml:17"}]` | rust, roff, snapbox, automod |  |  | no | Generates man pages (roff) for a clap Command. |
| clap_bench |  | clap_bench | cargo | clap_bench/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.85", "declared_in": "Cargo.toml:17"}]` | rust, divan, lazy_static |  |  | no | Divan benchmarks for clap, over an empty library. |

## 7. Edges between modules

| kind | from | to | declared_in | optional |
| --- | --- | --- | --- | --- |
| path_dependency | clap | clap_builder | Cargo.toml:208 |  |
| path_dependency | clap | clap_derive | Cargo.toml:209 | yes |
| path_dependency | clap_builder | clap_lex | clap_builder/Cargo.toml:61 |  |
| path_dependency | clap_complete | clap | clap_complete/Cargo.toml:36 |  |
| path_dependency | clap_complete | clap_lex | clap_complete/Cargo.toml:37 | yes |
| dev_path_dependency | clap_complete | clap | clap_complete/Cargo.toml:47 |  |
| path_dependency | clap_complete_nushell | clap | clap_complete_nushell/Cargo.toml:35 |  |
| path_dependency | clap_complete_nushell | clap_complete | clap_complete_nushell/Cargo.toml:36 |  |
| dev_path_dependency | clap_complete_nushell | clap | clap_complete_nushell/Cargo.toml:42 |  |
| path_dependency | clap_mangen | clap | clap_mangen/Cargo.toml:42 |  |
| dev_path_dependency | clap_mangen | clap | clap_mangen/Cargo.toml:46 |  |
| dev_path_dependency | clap_bench | clap | clap_bench/Cargo.toml:16 |  |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url | note |
| --- | --- | --- | --- | --- | --- | --- |
|  | servizio o API | Cargo.toml:14, .github/settings.yml:3 | github | .github/workflows/post-release.yml:38, .github/workflows/template.yml:53 |  |  |
|  | servizio o API | .github/workflows/ci.yml:29 | github.actions | .github/workflows/ci.yml, .github/workflows/rust-next.yml, .github/workflows/audit.yml, .github/workflows/post-release.yml, .github/workflows/template.yml, .github/workflows/pre-commit.yml, .github/workflows/committed.yml, .github/workflows/spelling.yml |  |  |
| crates.io | servizio o API | Cargo.lock:444, release.toml:1 | crates-io | .github/workflows/rust-next.yml:117, .github/workflows/ci.yml:211 |  |  |
| docs.rs | servizio o API | Cargo.toml:147, clap_builder/Cargo.toml:19 |  | src/lib.rs:84 |  |  |
|  | servizio o API | .github/renovate.json5:2 | renovate | .github/renovate.json5 |  |  |
| Rust project template | altro | .github/workflows/template.yml:15 |  | .github/workflows/template.yml:40 | https://github.com/epage/_rust.git |  |
| User shell | applicazione | clap_complete/src/aot/shells/shell.rs:15, clap_complete/src/env/mod.rs:38 |  | clap_complete/src/env/mod.rs:215, clap_complete/tests/testsuite/common.rs:401, clap_complete_nushell/tests/common.rs:394 |  | bash, zsh, fish, elvish and PowerShell (clap_complete) and Nushell (clap_complete_nushell); CI installs elvish, fish and zsh (.github/workflows/ci.yml:104) |

## 9. Entry points

### public_api

| module | what | symbol | at |
| --- | --- | --- | --- |
| clap_builder | Command definition with get_matches, try_get_matches_from and help rendering | clap_builder/src/builder/command.rs::Command | clap_builder/src/builder/command.rs:74 |
| clap_builder | Argument definition (flags, options, positionals, env fallback) | clap_builder/src/builder/arg.rs::Arg | clap_builder/src/builder/arg.rs:60 |
| clap_builder | Group of arguments with exclusion and requirement rules | clap_builder/src/builder/arg_group.rs::ArgGroup | clap_builder/src/builder/arg_group.rs:68 |
| clap_builder | Parsed values read with get_one, get_many, get_flag and remove_one | clap_builder/src/parser/matches/arg_matches.rs::ArgMatches | clap_builder/src/parser/matches/arg_matches.rs:67 |
| clap_builder | Parse error with kind, context, print and exit | clap_builder/src/error/mod.rs::Error | clap_builder/src/error/mod.rs:60 |
| clap_builder | command! macro filling name, version, authors and about from Cargo variables (cargo feature) | clap_builder/src/macros.rs::command | clap_builder/src/macros.rs:131 |
| clap_builder | arg! macro building an Arg from a usage string | clap_builder/src/macros.rs::arg | clap_builder/src/macros.rs:530 |
| clap_builder | value_parser! macro selecting a typed value parser | clap_builder/src/builder/value_parser.rs::value_parser | clap_builder/src/builder/value_parser.rs:2623 |
| clap_builder | Parser trait (parse, try_parse, parse_from, update_from) | clap_builder/src/derive.rs::Parser | clap_builder/src/derive.rs:29 |
| clap_builder | CommandFactory trait building the Command of a derived type | clap_builder/src/derive.rs::CommandFactory | clap_builder/src/derive.rs:116 |
| clap_builder | FromArgMatches trait filling a type from ArgMatches | clap_builder/src/derive.rs::FromArgMatches | clap_builder/src/derive.rs:130 |
| clap_builder | Args trait for flattened argument groups | clap_builder/src/derive.rs::Args | clap_builder/src/derive.rs:227 |
| clap_builder | Subcommand trait for subcommand enums | clap_builder/src/derive.rs::Subcommand | clap_builder/src/derive.rs:262 |
| clap_builder | ValueEnum trait for enumerated values | clap_builder/src/derive.rs::ValueEnum | clap_builder/src/derive.rs:293 |
| clap | Facade re-export of the whole clap_builder API | src/lib.rs::clap_builder | src/lib.rs:90 |
| clap | Facade re-export of the derive macros under the derive feature | src/lib.rs::clap_derive | src/lib.rs:93 |
| clap_derive | #[derive(ValueEnum)] | clap_derive/src/lib.rs::value_enum | clap_derive/src/lib.rs:38 |
| clap_derive | #[derive(Parser)] | clap_derive/src/lib.rs::parser | clap_derive/src/lib.rs:55 |
| clap_derive | #[derive(Subcommand)] | clap_derive/src/lib.rs::subcommand | clap_derive/src/lib.rs:87 |
| clap_derive | #[derive(Args)] | clap_derive/src/lib.rs::args | clap_derive/src/lib.rs:99 |
| clap_lex | Lexer over OS-string arguments with a cursor | clap_lex/src/lib.rs::RawArgs | clap_lex/src/lib.rs:129 |
| clap_complete | Generator trait implemented by each shell | clap_complete/src/aot/generator/mod.rs::Generator | clap_complete/src/aot/generator/mod.rs:14 |
| clap_complete | Writes a completion script file into a directory | clap_complete/src/aot/generator/mod.rs::generate_to | clap_complete/src/aot/generator/mod.rs:229 |
| clap_complete | Writes a completion script to any writer | clap_complete/src/aot/generator/mod.rs::generate | clap_complete/src/aot/generator/mod.rs:284 |
| clap_complete | Bash, Elvish, Fish, PowerShell and Zsh, with from_env reading SHELL | clap_complete/src/aot/shells/shell.rs::Shell | clap_complete/src/aot/shells/shell.rs:15 |
| clap_complete | Dynamic completion through the COMPLETE environment variable (unstable-dynamic) | clap_complete/src/env/mod.rs::CompleteEnv | clap_complete/src/env/mod.rs:98 |
| clap_complete | Completion candidates for a word of a command line | clap_complete/src/engine/complete.rs::complete | clap_complete/src/engine/complete.rs:15 |
| clap_complete_nushell | Nushell completion generator | clap_complete_nushell/src/lib.rs::Nushell | clap_complete_nushell/src/lib.rs:31 |
| clap_mangen | Man page model with render and per-section renderers | clap_mangen/src/lib.rs::Man | clap_mangen/src/lib.rs:18 |
| clap_mangen | Writes a man page per visible subcommand into a directory | clap_mangen/src/lib.rs::generate_to | clap_mangen/src/lib.rs:128 |

### main

| name | kind | interface | module | declared_in | what | symbol | at | required_features | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| stdio-fixture | bin |  | clap |  | auto-discovered binary used as a fixture by tests/ui.rs | src/bin/stdio-fixture.rs::main | src/bin/stdio-fixture.rs:3 |  |  |
| demo | example | Cookbook examples | clap | Cargo.toml:224 |  | examples/demo.rs::main | examples/demo.rs:16 | derive |  |
| cargo-example | example | Cookbook examples | clap | Cargo.toml:229 |  | examples/cargo-example.rs::main | examples/cargo-example.rs:1 | cargo, color |  |
| cargo-example-derive | example | Cookbook examples | clap | Cargo.toml:234 |  | examples/cargo-example-derive.rs::main | examples/cargo-example-derive.rs:28 | derive, color |  |
| escaped-positional | example | Cookbook examples | clap | Cargo.toml:239 |  | examples/escaped-positional.rs::main | examples/escaped-positional.rs:3 | cargo |  |
| escaped-positional-derive | example | Cookbook examples | clap | Cargo.toml:244 |  | examples/escaped-positional-derive.rs::main | examples/escaped-positional-derive.rs:16 | derive |  |
| find | example | Cookbook examples | clap | Cargo.toml:249 |  | examples/find.rs::main | examples/find.rs:5 | cargo |  |
| git | example | Cookbook examples | clap | Cargo.toml:254 |  | examples/git.rs::main | examples/git.rs:109 |  |  |
| git-derive | example | Cookbook examples | clap | Cargo.toml:258 |  | examples/git-derive.rs::main | examples/git-derive.rs:142 | derive |  |
| typed-derive | example | Cookbook examples | clap | Cargo.toml:263 |  | examples/typed-derive/main.rs::main | examples/typed-derive/main.rs:19 | derive |  |
| busybox | example | Cookbook examples | clap | Cargo.toml:268 |  | examples/multicall-busybox.rs::main | examples/multicall-busybox.rs:13 |  |  |
| hostname | example | Cookbook examples | clap | Cargo.toml:273 |  | examples/multicall-hostname.rs::main | examples/multicall-hostname.rs:3 |  |  |
| pacman | example | Cookbook examples | clap | Cargo.toml:278 |  | examples/pacman.rs::main | examples/pacman.rs:71 |  | test = true: also built and run as a test target |
| repl | example | Cookbook examples | clap | Cargo.toml:283 |  | examples/repl.rs::main | examples/repl.rs:5 | help |  |
| repl-derive | example | Cookbook examples | clap | Cargo.toml:289 |  | examples/repl-derive.rs::main | examples/repl-derive.rs:5 | derive |  |
| 01_quick | example | Builder tutorial | clap | Cargo.toml:295 |  | examples/tutorial_builder/01_quick.rs::main | examples/tutorial_builder/01_quick.rs:5 | cargo |  |
| 02_apps | example | Builder tutorial | clap | Cargo.toml:301 |  | examples/tutorial_builder/02_apps.rs::main | examples/tutorial_builder/02_apps.rs:3 |  |  |
| 02_crate | example | Builder tutorial | clap | Cargo.toml:306 |  | examples/tutorial_builder/02_crate.rs::main | examples/tutorial_builder/02_crate.rs:3 | cargo |  |
| 02_app_settings | example | Builder tutorial | clap | Cargo.toml:312 |  | examples/tutorial_builder/02_app_settings.rs::main | examples/tutorial_builder/02_app_settings.rs:3 | cargo |  |
| 03_01_flag_bool | example | Builder tutorial | clap | Cargo.toml:318 |  | examples/tutorial_builder/03_01_flag_bool.rs::main | examples/tutorial_builder/03_01_flag_bool.rs:3 | cargo |  |
| 03_01_flag_count | example | Builder tutorial | clap | Cargo.toml:324 |  | examples/tutorial_builder/03_01_flag_count.rs::main | examples/tutorial_builder/03_01_flag_count.rs:3 | cargo |  |
| 03_02_option | example | Builder tutorial | clap | Cargo.toml:330 |  | examples/tutorial_builder/03_02_option.rs::main | examples/tutorial_builder/03_02_option.rs:3 | cargo |  |
| 03_02_option_mult | example | Builder tutorial | clap | Cargo.toml:336 |  | examples/tutorial_builder/03_02_option_mult.rs::main | examples/tutorial_builder/03_02_option_mult.rs:3 | cargo |  |
| 03_03_positional | example | Builder tutorial | clap | Cargo.toml:342 |  | examples/tutorial_builder/03_03_positional.rs::main | examples/tutorial_builder/03_03_positional.rs:3 | cargo |  |
| 03_03_positional_mult | example | Builder tutorial | clap | Cargo.toml:348 |  | examples/tutorial_builder/03_03_positional_mult.rs::main | examples/tutorial_builder/03_03_positional_mult.rs:3 | cargo |  |
| 03_04_subcommands | example | Builder tutorial | clap | Cargo.toml:354 |  | examples/tutorial_builder/03_04_subcommands.rs::main | examples/tutorial_builder/03_04_subcommands.rs:3 | cargo |  |
| 03_05_default_values | example | Builder tutorial | clap | Cargo.toml:360 |  | examples/tutorial_builder/03_05_default_values.rs::main | examples/tutorial_builder/03_05_default_values.rs:3 | cargo |  |
| 03_06_required | example | Builder tutorial | clap | Cargo.toml:366 |  | examples/tutorial_builder/03_06_required.rs::main | examples/tutorial_builder/03_06_required.rs:3 | cargo |  |
| 04_01_possible | example | Builder tutorial | clap | Cargo.toml:372 |  | examples/tutorial_builder/04_01_possible.rs::main | examples/tutorial_builder/04_01_possible.rs:3 | cargo |  |
| 04_01_enum | example | Builder tutorial | clap | Cargo.toml:378 |  | examples/tutorial_builder/04_01_enum.rs::main | examples/tutorial_builder/04_01_enum.rs:45 | cargo |  |
| 04_02_parse | example | Builder tutorial | clap | Cargo.toml:384 |  | examples/tutorial_builder/04_02_parse.rs::main | examples/tutorial_builder/04_02_parse.rs:3 | cargo |  |
| 04_02_validate | example | Builder tutorial | clap | Cargo.toml:390 |  | examples/tutorial_builder/04_02_validate.rs::main | examples/tutorial_builder/04_02_validate.rs:5 | cargo |  |
| 04_03_relations | example | Builder tutorial | clap | Cargo.toml:396 |  | examples/tutorial_builder/04_03_relations.rs::main | examples/tutorial_builder/04_03_relations.rs:5 | cargo |  |
| 04_04_custom | example | Builder tutorial | clap | Cargo.toml:402 |  | examples/tutorial_builder/04_04_custom.rs::main | examples/tutorial_builder/04_04_custom.rs:6 | cargo |  |
| 05_01_assert | example | Builder tutorial | clap | Cargo.toml:408 |  | examples/tutorial_builder/05_01_assert.rs::main | examples/tutorial_builder/05_01_assert.rs:3 | cargo | test = true |
| 01_quick_derive | example | Derive tutorial | clap | Cargo.toml:415 |  | examples/tutorial_derive/01_quick.rs::main | examples/tutorial_derive/01_quick.rs:33 | derive |  |
| 02_apps_derive | example | Derive tutorial | clap | Cargo.toml:421 |  | examples/tutorial_derive/02_apps.rs::main | examples/tutorial_derive/02_apps.rs:14 | derive |  |
| 02_crate_derive | example | Derive tutorial | clap | Cargo.toml:427 |  | examples/tutorial_derive/02_crate.rs::main | examples/tutorial_derive/02_crate.rs:12 | derive |  |
| 02_app_settings_derive | example | Derive tutorial | clap | Cargo.toml:433 |  | examples/tutorial_derive/02_app_settings.rs::main | examples/tutorial_derive/02_app_settings.rs:13 | derive |  |
| 03_01_flag_bool_derive | example | Derive tutorial | clap | Cargo.toml:439 |  | examples/tutorial_derive/03_01_flag_bool.rs::main | examples/tutorial_derive/03_01_flag_bool.rs:10 | derive |  |
| 03_01_flag_count_derive | example | Derive tutorial | clap | Cargo.toml:445 |  | examples/tutorial_derive/03_01_flag_count.rs::main | examples/tutorial_derive/03_01_flag_count.rs:10 | derive |  |
| 03_02_option_derive | example | Derive tutorial | clap | Cargo.toml:451 |  | examples/tutorial_derive/03_02_option.rs::main | examples/tutorial_derive/03_02_option.rs:10 | derive |  |
| 03_02_option_mult_derive | example | Derive tutorial | clap | Cargo.toml:457 |  | examples/tutorial_derive/03_02_option_mult.rs::main | examples/tutorial_derive/03_02_option_mult.rs:10 | derive |  |
| 03_03_positional_derive | example | Derive tutorial | clap | Cargo.toml:463 |  | examples/tutorial_derive/03_03_positional.rs::main | examples/tutorial_derive/03_03_positional.rs:9 | derive |  |
| 03_03_positional_mult_derive | example | Derive tutorial | clap | Cargo.toml:469 |  | examples/tutorial_derive/03_03_positional_mult.rs::main | examples/tutorial_derive/03_03_positional_mult.rs:9 | derive |  |
| 03_04_subcommands_derive | example | Derive tutorial | clap | Cargo.toml:475 |  | examples/tutorial_derive/03_04_subcommands.rs::main | examples/tutorial_derive/03_04_subcommands.rs:17 | derive |  |
| 03_04_subcommands_alt_derive | example | Derive tutorial | clap | Cargo.toml:481 |  | examples/tutorial_derive/03_04_subcommands_alt.rs::main | examples/tutorial_derive/03_04_subcommands_alt.rs:22 | derive | no .md transcript |
| 03_05_default_values_derive | example | Derive tutorial | clap | Cargo.toml:487 |  | examples/tutorial_derive/03_05_default_values.rs::main | examples/tutorial_derive/03_05_default_values.rs:10 | derive |  |
| 03_06_optional_derive | example | Derive tutorial | clap | Cargo.toml:493 |  | examples/tutorial_derive/03_06_optional.rs::main | examples/tutorial_derive/03_06_optional.rs:9 | derive |  |
| 04_01_enum_derive | example | Derive tutorial | clap | Cargo.toml:499 |  | examples/tutorial_derive/04_01_enum.rs::main | examples/tutorial_derive/04_01_enum.rs:21 | derive |  |
| 04_02_parse_derive | example | Derive tutorial | clap | Cargo.toml:505 |  | examples/tutorial_derive/04_02_parse.rs::main | examples/tutorial_derive/04_02_parse.rs:11 | derive |  |
| 04_02_validate_derive | example | Derive tutorial | clap | Cargo.toml:511 |  | examples/tutorial_derive/04_02_validate.rs::main | examples/tutorial_derive/04_02_validate.rs:13 | derive |  |
| 04_03_relations_derive | example | Derive tutorial | clap | Cargo.toml:517 |  | examples/tutorial_derive/04_03_relations.rs::main | examples/tutorial_derive/04_03_relations.rs:41 | derive |  |
| 04_04_custom_derive | example | Derive tutorial | clap | Cargo.toml:523 |  | examples/tutorial_derive/04_04_custom.rs::main | examples/tutorial_derive/04_04_custom.rs:34 | derive |  |
| 05_01_assert_derive | example | Derive tutorial | clap | Cargo.toml:529 |  | examples/tutorial_derive/05_01_assert.rs::main | examples/tutorial_derive/05_01_assert.rs:10 | derive | test = true |
| interop_augment_args | example | Derive reference examples | clap | Cargo.toml:536 |  | examples/derive_ref/augment_args.rs::main | examples/derive_ref/augment_args.rs:9 | derive |  |
| interop_augment_subcommands | example | Derive reference examples | clap | Cargo.toml:542 |  | examples/derive_ref/augment_subcommands.rs::main | examples/derive_ref/augment_subcommands.rs:11 | derive |  |
| interop_hand_subcommand | example | Derive reference examples | clap | Cargo.toml:548 |  | examples/derive_ref/hand_subcommand.rs::main | examples/derive_ref/hand_subcommand.rs:77 | derive |  |
| interop_flatten_hand_args | example | Derive reference examples | clap | Cargo.toml:554 |  | examples/derive_ref/flatten_hand_args.rs::main | examples/derive_ref/flatten_hand_args.rs:88 | derive |  |
| completion | example | Completion examples | clap_complete |  |  | clap_complete/examples/completion.rs::main | clap_complete/examples/completion.rs:101 |  |  |
| completion-derive | example | Completion examples | clap_complete |  |  | clap_complete/examples/completion-derive.rs::main | clap_complete/examples/completion-derive.rs:73 |  |  |
| dynamic | example | Completion examples | clap_complete | clap_complete/Cargo.toml:51 |  | clap_complete/examples/dynamic.rs::main | clap_complete/examples/dynamic.rs:18 | unstable-dynamic |  |
| exhaustive | example | Completion examples | clap_complete |  |  | clap_complete/examples/exhaustive.rs::main | clap_complete/examples/exhaustive.rs:4 |  | compiled by the completion tests as the binary the shells complete |
| nushell_completion | example | Nushell completion examples | clap_complete_nushell |  |  | clap_complete_nushell/examples/nushell_completion.rs::main | clap_complete_nushell/examples/nushell_completion.rs:6 |  |  |
| sub_subcommands | example | Nushell completion examples | clap_complete_nushell |  |  | clap_complete_nushell/examples/sub_subcommands.rs::main | clap_complete_nushell/examples/sub_subcommands.rs:6 |  |  |
| test | example | Nushell completion examples | clap_complete_nushell |  |  | clap_complete_nushell/examples/test.rs::main | clap_complete_nushell/examples/test.rs:4 |  |  |
| man | example | Man page example | clap_mangen | clap_mangen/Cargo.toml:36 |  | clap_mangen/examples/man.rs::main | clap_mangen/examples/man.rs:7 | env |  |

### test

| name | module | what | at | runner | tests | symbol |
| --- | --- | --- | --- | --- | --- | --- |
| builder | clap | builder API integration tests (automod over tests/builder) | tests/builder/main.rs:5 | cargo test | 979 |  |
| derive | clap | derive API integration tests (automod over tests/derive) | tests/derive/main.rs:5 | cargo test | 254 |  |
| macros | clap | arg! and related macro tests | tests/macros.rs:2 | cargo test | 21 |  |
| examples | clap | compiles every example and checks examples/**/*.md transcripts | tests/examples.rs:5 | trycmd | 1 | tests/examples.rs::example_tests |
| ui | clap | runs stdio-fixture against tests/ui/*.toml | tests/ui.rs:6 | trycmd | 1 | tests/ui.rs::ui_tests |
| derive_ui | clap | 36 compile-fail cases in tests/derive_ui; needs the unstable-derive-ui-tests feature and stable 1.100 | tests/derive_ui.rs:13 | trybuild | 1 | tests/derive_ui.rs::ui |
| example tests | clap | pacman, 05_01_assert and 05_01_assert_derive are built with test = true and hold #[test] functions | Cargo.toml:279 | cargo test | 3 |  |
| unit tests | clap_builder | #[test] functions inside clap_builder/src (a doc comment at builder/command.rs:611 also writes #[test]) | clap_builder/src/builder/tests.rs:1 | cargo test | 111 |  |
| testsuite | clap_lex |  | clap_lex/tests/testsuite/main.rs:1 | cargo test | 31 |  |
| testsuite | clap_complete | snapshot tests per shell and engine tests; shell runs need unstable-shell-tests | clap_complete/tests/testsuite/main.rs:1 | cargo test | 151 |  |
| examples | clap_complete | trycmd over clap_complete/examples/**/*.md, a pattern that matches no tracked file | clap_complete/tests/examples.rs:2 | trycmd | 1 | clap_complete/tests/examples.rs::example_tests |
| unit tests | clap_complete | #[test] functions inside clap_complete/src | clap_complete/src/lib.rs:1 | cargo test | 14 |  |
| completion | clap_complete_nushell |  | clap_complete_nushell/tests/completion.rs:10 | cargo test | 4 |  |
| nushell | clap_complete_nushell |  | clap_complete_nushell/tests/nushell.rs:4 | cargo test | 9 |  |
| common | clap_complete_nushell | helper module included by completion.rs and nushell.rs, also auto-discovered as a test target of its own | clap_complete_nushell/tests/common.rs:499 | cargo test | 0 |  |
| testsuite | clap_mangen |  | clap_mangen/tests/testsuite/main.rs:1 | cargo test | 31 |  |

### benchmark

| name | module | declared_in | at | runner |
| --- | --- | --- | --- | --- |
| empty | clap_bench | clap_bench/Cargo.toml:22 | clap_bench/benches/empty.rs:31 | divan |
| simple | clap_bench | clap_bench/Cargo.toml:26 | clap_bench/benches/simple.rs:52 | divan |
| complex | clap_bench | clap_bench/Cargo.toml:30 | clap_bench/benches/complex.rs:136 | divan |
| rustup | clap_bench | clap_bench/Cargo.toml:34 | clap_bench/benches/rustup.rs:442 | divan |
| ripgrep | clap_bench | clap_bench/Cargo.toml:38 | clap_bench/benches/ripgrep.rs:926 | divan |

### event

| name | module | what | at | triggers |
| --- | --- | --- | --- | --- |
| CI | clap | test matrix, shell integration, checks, UI tests, minimal versions, lockfile, docs, rustfmt, clippy, coverage, cffconvert | .github/workflows/ci.yml:6 | pull_request, push to *main |
| Audit | clap | cargo-deny and zizmor | .github/workflows/audit.yml:6 | pull_request, push to main |
| pre-commit | clap | prek hooks | .github/workflows/pre-commit.yml:5 | pull_request, push to main |
| Lint Commits | clap | committed conventional-commit check | .github/workflows/committed.yml:4 | pull_request |
| Spelling | clap | typos | .github/workflows/spelling.yml:6 | pull_request |
| post-release | clap | GitHub release from CHANGELOG notes | .github/workflows/post-release.yml:9 | push of a v* tag |

### scheduled

| name | module | what | at | schedule |
| --- | --- | --- | --- | --- |
| rust-next | clap | test matrix on stable, beta and nightly, and with the latest dependencies | .github/workflows/rust-next.yml:8 | 3 3 3 * * |
| Template Update | clap | merge of the epage/_rust template, also on workflow_dispatch | .github/workflows/template.yml:8 | 1 1 1 * * |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| github | actions/checkout of the repository in every CI job | .github/workflows/ci.yml:72 |
| Rust toolchain distribution | rustup update of the matrix toolchain | .github/workflows/ci.yml:76 |
| Ubuntu package archive | apt-get install of elvish, fish and zsh for the shell integration tests | .github/workflows/ci.yml:104 |
| crates.io | cargo +nightly generate-lockfile -Z minimal-versions resolves the minimal versions | .github/workflows/ci.yml:196 |
| crates.io | cargo update --workspace --locked checks the lockfile is current | .github/workflows/ci.yml:211 |
| github | uploads the Cobertura coverage report | .github/workflows/ci.yml:288 |
| crates.io | cargo update to the latest dependencies | .github/workflows/rust-next.yml:117 |
| RustSec advisory database | cargo-deny check advisories | .github/workflows/audit.yml:50 |
| github | gh release create of a draft release with the notes | .github/workflows/post-release.yml:38 |
| github | gh release edit --draft=false publishes the release | .github/workflows/post-release.yml:55 |
| Rust project template | git fetch of the template branch | .github/workflows/template.yml:40 |
| github | git push of the template-update branch | .github/workflows/template.yml:49 |
| github | gh pr create, then gh pr merge --auto | .github/workflows/template.yml:53 |
| User shell | completest runtimes drive bash, zsh, fish and elvish in a pseudo-terminal | clap_complete/tests/testsuite/common.rs:401 |
| User shell | completest-nu runtime drives Nushell | clap_complete_nushell/tests/common.rs:394 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| filesystem/completion-scripts | completion script files written into a caller-supplied directory | clap_complete/src/aot/generator/mod.rs:246 | filesystem | clap_complete/src/aot/generator/mod.rs::generate_to |  |
| filesystem/man-pages | ROFF man page files written into a caller-supplied directory, one per visible subcommand | clap_mangen/src/lib.rs:120, clap_mangen/src/lib.rs:128 | filesystem | clap_mangen/src/lib.rs::generate_to |  |

## 13. Configuration

| kind | declared_in | key | reads | value |
| --- | --- | --- | --- | --- |
| environment variable naming the shell for dynamic completion (name configurable with CompleteEnv::var) | clap_complete/src/env/mod.rs:144 | COMPLETE | clap_complete/src/env/mod.rs:215 |  |
| environment variable set by the registration scripts: index of the word to complete | clap_complete/src/env/shells.rs:79 | _CLAP_COMPLETE_INDEX | clap_complete/src/env/shells.rs:79, clap_complete/src/env/shells.rs:180, clap_complete/src/env/shells.rs:474 |  |
| environment variable set by the registration scripts: separator of the candidates | clap_complete/src/env/shells.rs:90 | _CLAP_IFS | clap_complete/src/env/shells.rs:90, clap_complete/src/env/shells.rs:184, clap_complete/src/env/shells.rs:478 |  |
| environment variable read by Shell::from_env | clap_complete/src/aot/shells/shell.rs:140 | SHELL | clap_complete/src/aot/shells/shell.rs:140 |  |
| environment variable: terminal width fallback for wrap_help | clap_builder/src/output/help_template.rs:1126 | COLUMNS | clap_builder/src/output/help_template.rs:1131 |  |
| per-argument environment variable fallback chosen by the calling program (env feature) | clap_builder/src/builder/arg.rs:2205 | Arg::env | clap_builder/src/builder/arg.rs:2207 |  |
| Cargo compile-time variables read by crate_version!, crate_authors!, crate_description!, crate_name! and command! (cargo feature) | clap_builder/src/macros.rs:18 | CARGO_PKG_VERSION | clap_builder/src/macros.rs:18, clap_builder/src/macros.rs:56, clap_builder/src/macros.rs:76, clap_builder/src/macros.rs:105 |  |
| Cargo features of the facade, forwarded to clap_builder and clap_derive | Cargo.toml:168 | features | Makefile:15 |  |
| Makefile variables naming the feature sets minimal, default, wasm, full, next, debug, release | Makefile:15 | _FEATURES_<set> | Makefile:25, Makefile:28, Makefile:31, Makefile:34, Makefile:37, Makefile:40 |  |
| Makefile variable, --workspace by default, overridden by CI | Makefile:7 | ARGS | Makefile:34, .github/workflows/ci.yml:84 |  |
| Makefile variable adding --target, set by the CI check job | Makefile:8 | TOOLCHAIN_TARGET | Makefile:10, .github/workflows/ci.yml:161 |  |
| Makefile variable: toolchain of the derive UI tests | Makefile:13 | STABLE | Makefile:40 | 1.100 |
| CI environment variable | .github/workflows/ci.yml:17 | RUST_TOOLCHAIN_STABLE | .github/workflows/ci.yml:99, .github/workflows/ci.yml:155 | 1.100 |
| CI environment variable of the docs job | .github/workflows/ci.yml:226 | CARGO_BUILD_WARNINGS |  | deny |
| CI environment variable of the latest-dependencies job | .github/workflows/rust-next.yml:99 | CARGO_RESOLVER_INCOMPATIBLE_RUST_VERSIONS |  | allow |
| Cargo configuration | .cargo/config.toml:2 | resolver.incompatible-rust-versions |  | fallback |
| docs.rs build configuration | Cargo.toml:147 | package.metadata.docs.rs |  | features = ["unstable-doc"] |
| cargo-release configuration | Cargo.toml:154, release.toml:1 | package.metadata.release |  |  |
| secret CI environment variable for gh in the release and template workflows | .github/workflows/post-release.yml:37, .github/workflows/template.yml:47 | GH_TOKEN | .github/workflows/post-release.yml:38, .github/workflows/template.yml:53 |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | whole_system | shell | also_in | before | needs | note | in_daodan | runner | scope | targets | from_docs | configured_in | evidence | port |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| builds |  |  |  | . | make, build-${{matrix.features}} | ci | dichiarato | .github/workflows/ci.yml:80 | make build-${{matrix.features}} | Compiles every target of the workspace (tests, examples, benches) with one feature set without running them. | yes | yes | .github/workflows/rust-next.yml:77, .github/workflows/rust-next.yml:119 | `[{"root": ".", "argv": ["rustup", "update", "--no-self-update", "${{ matrix.rust }}", "&&", "rustup", "default", "${{ matrix.rust }}"], "declared_in": ".github/workflows/ci.yml:76"}]` | `{"tools": [{"name": "rust", "at": ".github/workflows/ci.yml:76"}, {"name": "make", "at": "Makefile:30"}], "env": [{"name": "CARGO_PROFILE_DEV_DEBUG", "at": ".github/workflows/ci.yml:69"}]}` | matrix.features is minimal, default or next on Linux and full on Windows and macOS (.github/workflows/ci.yml:39-64); the target expands to cargo test <features> --all-targets --no-run --workspace (Makefile:30-31). | not measured |  |  |  |  |  |  |  |
| tests |  |  |  | . | make, test-${{matrix.features}} | ci | dichiarato | .github/workflows/ci.yml:82 | make test-${{matrix.features}} | Runs the tests of every workspace crate (unit, integration, trycmd example transcripts and UI cases) with one feature set. | yes | yes | .github/workflows/rust-next.yml:79, .github/workflows/rust-next.yml:121 | `[{"root": ".", "argv": ["rustup", "update", "--no-self-update", "${{ matrix.rust }}", "&&", "rustup", "default", "${{ matrix.rust }}"], "declared_in": ".github/workflows/ci.yml:76"}, {"root": ".", "argv": ["make", "build-${{matrix.features}}"], "declared_in": ".github/workflows/ci.yml:80"}]` | `{"tools": [{"name": "rust", "at": ".github/workflows/ci.yml:76"}, {"name": "make", "at": "Makefile:33"}], "env": [{"name": "CARGO_PROFILE_DEV_DEBUG", "at": ".github/workflows/ci.yml:69"}]}` | Expands to cargo test <features> --workspace (Makefile:7, Makefile:33-34). On Linux the default and next builds have no elvish, fish or zsh in this job; the shell-run completion tests are behind unstable-shell-tests. | not measured | cargo test | unit |  |  |  |  |  |
| tests |  |  |  | . | make, test-${{matrix.features}}, ARGS='--workspace --benches' | ci | dichiarato | .github/workflows/ci.yml:84 | ARGS='--workspace --benches' | Runs the divan benchmarks of clap_bench once in test mode, with the feature set. | yes | yes | .github/workflows/rust-next.yml:81, .github/workflows/rust-next.yml:123 |  | `{"tools": [{"name": "rust", "at": ".github/workflows/ci.yml:76"}, {"name": "make", "at": "Makefile:33"}]}` |  | not measured | cargo test | unit | clap_bench |  |  |  |  |
| tests | clap |  |  | . | make, test-minimal, ARGS='--manifest-path Cargo.toml' | ci | dichiarato | .github/workflows/ci.yml:87 | make test-minimal ARGS='--manifest-path Cargo.toml' | Tests only the root package clap with --no-default-features --features std. |  | yes | .github/workflows/rust-next.yml:84, .github/workflows/rust-next.yml:126 |  | `{"tools": [{"name": "rust", "at": ".github/workflows/ci.yml:76"}, {"name": "make", "at": "Makefile:33"}]}` | Runs only on the minimal matrix build (.github/workflows/ci.yml:86). | not measured | cargo test | unit |  |  |  |  |  |
| tests | clap_complete |  |  | . | cargo, test, -p, clap_complete, -F, unstable-dynamic | ci | dichiarato | .github/workflows/ci.yml:89 | cargo test -p clap_complete -F unstable-dynamic | Tests clap_complete with the dynamic completion engine and CompleteEnv enabled. |  |  | .github/workflows/rust-next.yml:86, .github/workflows/rust-next.yml:128 |  | `{"tools": [{"name": "rust", "at": ".github/workflows/ci.yml:76"}]}` |  | not measured | cargo test | unit |  |  |  |  |  |
| tests | clap_complete | Completion examples |  | . | cargo, test, -p, clap_complete, -F, unstable-dynamic, -F, unstable-shell-tests | ci | dichiarato | .github/workflows/ci.yml:106 | cargo test -p clap_complete -F unstable-dynamic -F unstable-shell-tests | Compiles the exhaustive example and drives real bash, zsh, fish and elvish sessions in a pseudo-terminal through completest, comparing completions with snapshots. |  |  |  | `[{"root": ".", "argv": ["rustup", "update", "--no-self-update", "$RUST_TOOLCHAIN_STABLE", "&&", "rustup", "default", "$RUST_TOOLCHAIN_STABLE"], "declared_in": ".github/workflows/ci.yml:99"}, {"root": ".", "argv": ["sudo", "apt-get", "install", "-y", "elvish", "fish", "zsh"], "declared_in": ".github/workflows/ci.yml:104"}]` | `{"tools": [{"name": "rust", "at": ".github/workflows/ci.yml:99"}, {"name": "bash", "at": "clap_complete/tests/testsuite/bash.rs:1"}, {"name": "elvish", "at": ".github/workflows/ci.yml:104"}, {"name": "fish", "at": ".github/workflows/ci.yml:104"}, {"name": "zsh", "at": ".github/workflows/ci.yml:104"}], "env": [{"name": "RUST_TOOLCHAIN_STABLE", "at": ".github/workflows/ci.yml:17"}, {"name": "CI", "at": "clap_complete/tests/testsuite/common.rs:518"}]}` |  | not measured | cargo test | ui |  |  |  |  |  |
| tests | clap_complete_nushell | Nushell completion examples |  | . | cargo, test, -p, clap_complete_nushell, -F, unstable-shell-tests | ci | dichiarato | .github/workflows/ci.yml:120 | cargo test -p clap_complete_nushell -F unstable-shell-tests | Tests the Nushell generator and drives the test example in an embedded Nushell runtime (completest-nu). |  |  |  | `[{"root": ".", "argv": ["rustup", "update", "--no-self-update", "$RUST_TOOLCHAIN_STABLE", "&&", "rustup", "default", "$RUST_TOOLCHAIN_STABLE"], "declared_in": ".github/workflows/ci.yml:116"}]` | `{"tools": [{"name": "rust", "at": ".github/workflows/ci.yml:116"}], "env": [{"name": "RUST_TOOLCHAIN_STABLE", "at": ".github/workflows/ci.yml:17"}]}` | Scope integration: completest-nu runs Nushell's engine inside the test process (nu-cli, reedline in Cargo.lock); no terminal drives the interface, unlike the pseudo-terminal shells of completest-pty in the clap_complete shell tests. | not measured | cargo test | integration |  |  |  |  |  |
| builds |  |  |  | . | make, check-${{ matrix.features }} | ci | dichiarato | .github/workflows/ci.yml:159 | make check-${{ matrix.features }} | Type-checks the workspace for the msrv, wasm32-unknown-unknown, wasm32-wasip2, debug and release builds. | yes | yes |  | `[{"root": ".", "argv": ["rustup", "toolchain", "install", "$RUST_TOOLCHAIN_STABLE", "--target", "${{ matrix.target }}", "&&", "rustup", "default", "$RUST_TOOLCHAIN_STABLE"], "declared_in": ".github/workflows/ci.yml:155"}]` | `{"tools": [{"name": "rust", "at": ".github/workflows/ci.yml:155"}, {"name": "make", "at": "Makefile:27"}], "env": [{"name": "TOOLCHAIN_TARGET", "at": ".github/workflows/ci.yml:161"}, {"name": "RUST_TOOLCHAIN_STABLE", "at": ".github/workflows/ci.yml:17"}]}` | check-wasm (Makefile:24-25) omits --all-targets; the other sets use check-% (Makefile:27-28). The msrv row names rust 1.85 (.github/workflows/ci.yml:130) but the step installs $RUST_TOOLCHAIN_STABLE. | not measured |  |  |  |  |  |  |  |
| tests | clap |  |  | . | make, test-ui-${{ matrix.features }} | ci | dichiarato | .github/workflows/ci.yml:179 | make test-ui-${{ matrix.features }} | Runs the derive compile-fail cases of tests/derive_ui with the default or next feature set and compares the compiler diagnostics. |  | yes |  | `[{"root": ".", "argv": ["rustup", "update", "--no-self-update", "$RUST_TOOLCHAIN_STABLE", "&&", "rustup", "default", "$RUST_TOOLCHAIN_STABLE"], "declared_in": ".github/workflows/ci.yml:175"}]` | `{"tools": [{"name": "rust 1.100", "at": "Makefile:13"}, {"name": "make", "at": "Makefile:39"}], "env": [{"name": "RUST_TOOLCHAIN_STABLE", "at": ".github/workflows/ci.yml:17"}]}` |  | not measured | trybuild | unit |  |  |  |  |  |
| prepares |  |  |  | . | cargo, +nightly, generate-lockfile, -Z, minimal-versions | ci | dichiarato | .github/workflows/ci.yml:196 | cargo +nightly generate-lockfile -Z minimal-versions | Rewrites Cargo.lock with the lowest versions the manifests allow. | yes |  |  |  | `{"tools": [{"name": "rust nightly", "at": ".github/workflows/ci.yml:194"}]}` |  | not measured |  |  |  |  |  |  |  |
| builds |  |  |  | . | cargo, +stable, check, --workspace, --all-features, --locked, --exclude, clap_complete_nushell, --exclude, clap_bench | ci | dichiarato | .github/workflows/ci.yml:198 | cargo +stable check --workspace --all-features --locked | Type-checks the workspace against the minimal dependency versions, without the Nushell crate and the benchmarks. | yes |  |  | `[{"root": ".", "argv": ["cargo", "+nightly", "generate-lockfile", "-Z", "minimal-versions"], "declared_in": ".github/workflows/ci.yml:196"}]` | `{"tools": [{"name": "rust stable", "at": ".github/workflows/ci.yml:192"}, {"name": "rust nightly", "at": ".github/workflows/ci.yml:194"}]}` |  | not measured |  |  |  |  |  |  |  |
| builds |  |  |  | . | make, doc | ci | dichiarato | .github/workflows/ci.yml:227 | make doc | Builds the documentation of every crate with all features and private items, warnings denied. | yes |  |  |  | `{"tools": [{"name": "rust", "at": ".github/workflows/ci.yml:221"}, {"name": "make", "at": "Makefile:42"}], "env": [{"name": "CARGO_BUILD_WARNINGS", "at": ".github/workflows/ci.yml:226"}]}` |  | not measured |  |  |  |  |  |  |  |
| tests |  |  |  | . | cargo, tarpaulin, --out, xml, --timeout, 120 | ci | dichiarato | .github/workflows/ci.yml:285 | cargo tarpaulin --out xml --timeout 120 | Runs the default-feature tests under coverage and writes cobertura.xml. | yes |  |  |  | `{"tools": [{"name": "rust stable", "at": ".github/workflows/ci.yml:277"}, {"name": "cargo-tarpaulin", "at": ".github/workflows/ci.yml:283"}]}` | The coverage job is not among the jobs the CI summary job waits for (.github/workflows/ci.yml:28). | not measured | cargo tarpaulin | unit |  |  |  |  |  |
| prepares |  |  |  | . | cargo, update | ci | dichiarato | .github/workflows/rust-next.yml:117 | run: cargo update | Updates Cargo.lock to the latest compatible versions before the monthly latest-dependencies build and tests. | yes |  |  |  | `{"tools": [{"name": "rust stable", "at": ".github/workflows/rust-next.yml:106"}], "env": [{"name": "CARGO_RESOLVER_INCOMPATIBLE_RUST_VERSIONS", "at": ".github/workflows/rust-next.yml:99"}]}` |  | not measured |  |  |  |  |  |  |  |
| tests |  |  | Makefile:33 | . | cargo, test, ${_FEATURES_${@:test-%=%}}, ${ARGS} | project | dichiarato | Makefile:34 | cargo test ${_FEATURES_${@:test-%=%}} ${ARGS} | Recipe of the test-% targets: cargo test with the named feature set over the workspace. | yes | yes |  |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}, {"name": "make", "at": "Makefile:33"}]}` | Make variables: ARGS (Makefile:7, default --workspace, plus --target when TOOLCHAIN_TARGET is set, Makefile:8-11) and _FEATURES_<set> (Makefile:15-22). | not measured | cargo test | unit |  |  |  |  |  |
| builds |  |  | Makefile:30 | . | cargo, test, ${_FEATURES_${@:build-%=%}}, --all-targets, --no-run, ${ARGS} | project | dichiarato | Makefile:31 | --all-targets --no-run ${ARGS} | Recipe of the build-% targets: compiles all targets with the feature set without running them. | yes | yes |  |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}, {"name": "make", "at": "Makefile:30"}]}` | Make variables defined at Makefile:7-22. | not measured |  |  |  |  |  |  |  |
| builds |  |  | Makefile:27 | . | cargo, check, ${_FEATURES_${@:check-%=%}}, --all-targets, ${ARGS} | project | dichiarato | Makefile:28 | cargo check ${_FEATURES_${@:check-%=%}} --all-targets ${ARGS} | Recipe of the check-% targets: type-checks all targets with the feature set. | yes | yes |  |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}, {"name": "make", "at": "Makefile:27"}]}` | Make variables defined at Makefile:7-22. | not measured |  |  |  |  |  |  |  |
| builds |  |  | Makefile:24 | . | cargo, check, ${_FEATURES_${@:check-%=%}}, ${ARGS} | project | dichiarato | Makefile:25 | cargo check ${_FEATURES_${@:check-%=%}} ${ARGS} | Recipe of check-wasm: type-checks the library targets with the wasm feature set (no --all-targets). | yes | yes |  |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}, {"name": "make", "at": "Makefile:24"}]}` | _FEATURES_wasm at Makefile:18; CI adds --target wasm32-unknown-unknown or wasm32-wasip2 through TOOLCHAIN_TARGET. | not measured |  |  |  |  |  |  |  |
| tests | clap |  | Makefile:39 | . | cargo, +${STABLE}, test, --test, derive_ui, --features, derive,unstable-derive-ui-tests, ${_FEATURES_${@:test-ui-%=%}} | project | dichiarato | Makefile:40 | --test derive_ui --features derive,unstable-derive-ui-tests | Recipe of the test-ui-% targets: the trybuild compile-fail tests on the pinned stable toolchain. |  | yes |  |  | `{"tools": [{"name": "rust 1.100", "at": "Makefile:13"}, {"name": "make", "at": "Makefile:39"}]}` | STABLE is 1.100 (Makefile:13); tests/derive_ui.rs:11 ignores the test on any other toolchain. | not measured | trybuild | unit |  |  |  |  |  |
| builds |  |  | Makefile:42 | . | cargo, doc, --workspace, --all-features, --no-deps, --document-private-items | project | dichiarato | Makefile:43 | cargo doc --workspace --all-features --no-deps --document-private-items | Recipe of the doc target: rustdoc for every crate with all features. | yes |  |  |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}]}` |  | not measured |  |  |  |  |  |  |  |
| builds |  |  |  | . | make, doc | project | dichiarato | Makefile:42 | doc: | Builds the workspace documentation. | yes |  |  |  | `{"tools": [{"name": "make", "at": "Makefile:42"}, {"name": "rust", "at": "Cargo.toml:17"}]}` | Also written in CONTRIBUTING.md:83. | not measured |  |  |  |  |  |  |  |
| tests |  |  |  | . | make, test-full | project | dichiarato | CONTRIBUTING.md:81 | $ make test-full | Runs the workspace tests with the full feature set (deprecated derive cargo env unicode string wrap_help unstable-ext). | yes |  |  |  | `{"tools": [{"name": "make", "at": "Makefile:33"}, {"name": "rust", "at": "Cargo.toml:17"}]}` | _FEATURES_full at Makefile:19. | not measured | cargo test | unit |  | yes | Makefile:33 |  |  |
| tests | clap |  |  | . | cargo, test | convention | dichiarato | Cargo.toml:129 | [package] | Runs the tests of the root package clap with default features: builder, derive, macros and the example transcripts (tests/examples.rs). |  |  |  |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}]}` | In this non-virtual workspace a bare cargo test at the root tests only the package clap; CONTRIBUTING.md:104 lists cargo test among the PR checks. tests/ui.rs needs the env feature (tests/ui.rs:46) and tests/derive_ui.rs the unstable-derive-ui-tests feature, so neither runs with default features. | not measured | cargo test | unit |  |  |  | tests/builder/main.rs |  |
| tests | clap |  |  | . | cargo, test, --features, debug | project | dichiarato | CONTRIBUTING.md:94 | $ cargo test --features debug | Runs the tests with clap's debug feature, which prints the parser's debug messages. |  |  |  |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}]}` | A test run, not a debugger: the debug feature (Cargo.toml:177) only turns on clap's debug messages. CONTRIBUTING.md:97 also gives cargo test --test <test_name> --features debug for one test target. | not measured | cargo test | unit |  | yes | Cargo.toml:177 |  |  |
| tests | clap_builder |  |  | clap_builder | cargo, test | convention | dichiarato | clap_builder/Cargo.toml:1 | [package] | Runs the unit tests and doctests inside clap_builder. |  |  |  |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}]}` |  | not measured | cargo test | unit |  |  |  | clap_builder/src/builder/tests.rs |  |
| tests | clap_lex |  |  | clap_lex | cargo, test | convention | dichiarato | clap_lex/Cargo.toml:1 | [package] | Runs the clap_lex test suite and doctests. |  |  |  |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}]}` |  | not measured | cargo test | unit |  |  |  | clap_lex/tests/testsuite/main.rs |  |
| tests | clap_complete |  |  | clap_complete | cargo, test | convention | dichiarato | clap_complete/Cargo.toml:1 | [package] | Runs the clap_complete snapshot tests for the static generators with default features. |  |  |  |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}]}` |  | not measured | cargo test | unit |  |  |  | clap_complete/tests/testsuite/main.rs |  |
| tests | clap_complete_nushell |  |  | clap_complete_nushell | cargo, test | convention | dichiarato | clap_complete_nushell/Cargo.toml:1 | [package] | Runs the Nushell snapshot tests; completion.rs is compiled out without unstable-shell-tests. |  |  |  |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}]}` |  | not measured | cargo test | unit |  |  |  | clap_complete_nushell/tests/nushell.rs |  |
| tests | clap_mangen |  |  | clap_mangen | cargo, test | convention | dichiarato | clap_mangen/Cargo.toml:1 | [package] | Runs the ROFF snapshot tests of clap_mangen. |  |  |  |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}]}` |  | not measured | cargo test | unit |  |  |  | clap_mangen/tests/testsuite/main.rs |  |
| starts | clap_complete | Completion examples |  | clap_complete | cargo, run, --example, completion, --, --generate=zsh, >, /usr/local/share/zsh/site-functions/_completion$ | project | dichiarato | clap_complete/examples/completion.rs:5 | cargo run --example completion -- --generate=zsh | Builds the completion example and writes its zsh completion script into the system site-functions folder. |  | yes |  |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}, {"name": "zsh", "at": "clap_complete/examples/completion.rs:3"}]}` | Written in the example's doc comment; the target path ends in $ as written and needs write access to /usr/local. Run from clap_complete so cargo selects that package. | not measured |  |  |  | yes | clap_complete/examples/completion.rs:101 |  |  |
| starts | clap_complete | Completion examples |  | clap_complete | cargo, run, --example, completion, --, --generate=fish, >, completion.fish | project | dichiarato | clap_complete/examples/completion.rs:11 | cargo run --example completion -- --generate=fish > completion.fish | Builds the completion example and writes its fish completion script to completion.fish. |  | yes |  |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}, {"name": "fish", "at": "clap_complete/examples/completion.rs:9"}]}` |  | not measured |  |  |  | yes | clap_complete/examples/completion.rs:101 |  |  |
| starts | clap_complete | Completion examples |  | clap_complete | cargo, run, --example, completion-derive, --, --generate=zsh, >, /usr/local/share/zsh/site-functions/_completion_derive | project | dichiarato | clap_complete/examples/completion-derive.rs:5 | cargo run --example completion-derive -- --generate=zsh | Builds the derive-based completion example and writes its zsh completion script. |  | yes |  |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}]}` |  | not measured |  |  |  | yes | clap_complete/examples/completion-derive.rs:73 |  |  |
| starts | clap_complete | Completion examples |  | clap_complete | cargo, run, --example, completion-derive, --, --generate=fish, >, completion_derive.fish | project | dichiarato | clap_complete/examples/completion-derive.rs:11 | cargo run --example completion-derive -- --generate=fish > completion_derive.fish | Builds the derive-based completion example and writes its fish completion script. |  | yes |  |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}]}` |  | not measured |  |  |  | yes | clap_complete/examples/completion-derive.rs:73 |  |  |
| builds | clap_derive |  |  | clap_derive | cargo, build | convention | dichiarato | clap_derive/Cargo.toml:2 | name = "clap_derive" | Compiles the proc-macro crate; it has no tests of its own. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |
| builds | clap_bench |  |  | clap_bench | cargo, build | convention | dichiarato | clap_bench/Cargo.toml:2 | name = "clap_bench" | Compiles the crate; it has only benchmark targets and no tests. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | port | needs | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | clap | Cookbook examples | . | cargo, run, --example, demo, --features, derive, --, --help | proposal | proposto | Builds and runs the demo CLI and prints its help. | demo is an example target that requires the derive feature, and its transcript starts with demo --help. | Cargo.toml:224, Cargo.toml:225, examples/demo.md:2 |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}]}` | Every cookbook example starts the same way with its own target name and required-features (Cargo.toml:223-292). | not measured |
| starts | clap | Builder tutorial | . | cargo, run, --example, 01_quick, --features, cargo, --, --help | proposal | proposto | Builds and runs the first builder tutorial CLI and prints its help. | 01_quick is the first builder tutorial target and requires the cargo feature. | Cargo.toml:295, Cargo.toml:297, examples/tutorial_builder/01_quick.md:2 |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}]}` |  | not measured |
| starts | clap | Derive tutorial | . | cargo, run, --example, 01_quick_derive, --features, derive, --, --help | proposal | proposto | Builds and runs the first derive tutorial CLI and prints its help. | 01_quick_derive is the first derive tutorial target and requires the derive feature. | Cargo.toml:415, Cargo.toml:417, examples/tutorial_derive/01_quick.md:2 |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}]}` |  | not measured |
| starts | clap | Derive reference examples | . | cargo, run, --example, interop_augment_args, --features, derive, --, --help | proposal | proposto | Builds and runs an interop example mixing derived and hand-built arguments. | interop_augment_args is an example target of examples/derive_ref that requires the derive feature. | Cargo.toml:536, Cargo.toml:538, examples/derive_ref/augment_args.rs:9 |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}]}` |  | not measured |
| starts | clap_complete | Completion examples | clap_complete | cargo, run, --example, dynamic, --features, unstable-dynamic, --, --help | proposal | proposto | Builds and runs the dynamic completion example as a plain CLI. | The dynamic example requires the unstable-dynamic feature; without COMPLETE set it runs as a normal CLI. | clap_complete/Cargo.toml:51, clap_complete/Cargo.toml:52, clap_complete/examples/dynamic.rs:19 |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}]}` | With COMPLETE=bash (or another shell) in the environment it prints the shell registration script instead (clap_complete/src/env/mod.rs:38). | not measured |
| starts | clap_complete_nushell | Nushell completion examples | clap_complete_nushell | cargo, run, --example, nushell_completion | proposal | proposto | Prints the Nushell extern declarations of the sample myapp command. | The example has a main that prints the Nushell completions of a sample command; no file of the project writes the command. | clap_complete_nushell/examples/nushell_completion.rs:6, clap_complete_nushell/examples/nushell_completion.rs:11 |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}]}` |  | not measured |
| starts | clap_mangen | Man page example | clap_mangen | cargo, run, --example, man, --features, env | proposal | proposto | Builds the man example and prints the manual page of the sample myapp command. | The documented cargo run --example man omits the env feature that the man target requires; with it the example prints the ROFF page, to be piped into man -l -. | clap_mangen/Cargo.toml:36, clap_mangen/Cargo.toml:37, clap_mangen/examples/man.rs:5 |  | `{"tools": [{"name": "rust", "at": "Cargo.toml:17"}]}` |  | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RUST_BACKTRACE | Prints backtraces of panics in the CI jobs. | no |  | tests, builds | .github/workflows/ci.yml:13 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:13", "how": "literal"}, {"where": "ci", "at": ".github/workflows/rust-next.yml:11", "how": "literal"}]` |  |
| CARGO_TERM_COLOR | Forces colored cargo output in CI. | no |  | tests, builds | .github/workflows/ci.yml:14 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:14", "how": "literal"}]` |  |
| CLICOLOR | Enables colored output of tools that honour CLICOLOR in CI. | no |  | tests, builds | .github/workflows/ci.yml:15 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:15", "how": "literal"}]` |  |
| CARGO_INCREMENTAL | Turns off incremental compilation in CI. | no |  | tests, builds | .github/workflows/ci.yml:16 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:16", "how": "literal"}]` |  |
| RUST_TOOLCHAIN_STABLE | Pinned stable toolchain (1.100) that the shell, check, UI, docs, rustfmt and clippy jobs install. | no |  | tests, builds | .github/workflows/ci.yml:99, .github/workflows/ci.yml:155 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:17", "how": "literal"}]` |  |
| CARGO_PROFILE_DEV_DEBUG | Limits debug info to line tables in the test jobs to shrink the cache. | no |  | tests, builds | .github/workflows/ci.yml:69 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:69", "how": "literal"}, {"where": "ci", "at": ".github/workflows/rust-next.yml:63", "how": "literal"}]` |  |
| TOOLCHAIN_TARGET | Target triple that the Makefile adds as --target to cargo. | no |  | builds | Makefile:9 | no | Makefile:8 | `[{"where": "ci", "at": ".github/workflows/ci.yml:161", "how": "variable"}]` |  |
| CARGO_BUILD_WARNINGS | Turns warnings into errors for the documentation build. | no |  | builds | .github/workflows/ci.yml:226 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:226", "how": "literal"}]` |  |
| CARGO_RESOLVER_INCOMPATIBLE_RUST_VERSIONS | Lets cargo update pick dependency versions newer than the MSRV allows (overrides fallback in .cargo/config.toml). | no |  | prepares, tests | .github/workflows/rust-next.yml:99 | no | .cargo/config.toml:2 | `[{"where": "ci", "at": ".github/workflows/rust-next.yml:99", "how": "literal"}]` |  |
| CI | Read at compile time (option_env!) by the shell tests: on a Linux CI runner a missing shell fails the test instead of skipping it. | no | clap_complete, clap_complete_nushell | tests | clap_complete/tests/testsuite/common.rs:518, clap_complete_nushell/tests/common.rs:503 | no |  |  |  |
| TF_BUILD | Azure Pipelines marker read at compile time with CI by the shell tests: on Linux a missing shell then fails the test. | no | clap_complete, clap_complete_nushell | tests | clap_complete/tests/testsuite/common.rs:518, clap_complete_nushell/tests/common.rs:503 | no |  |  |  |
| SNAPSHOTS | SNAPSHOTS=overwrite makes snapbox and trycmd rewrite the expected outputs. | no | clap | tests | examples/pacman.md:94 | no |  | `[{"where": "docs", "at": "examples/pacman.md:94", "how": "literal"}]` | overwriting snapshot files |
| ENV_ARG | Environment fallback of an argument of the stdio-fixture binary used by the UI tests. | no | clap | tests | src/bin/stdio-fixture.rs:89 | no |  |  |  |
| COMPLETE | Names the shell when a CompleteEnv program such as the dynamic example is called for completion. | no | clap_complete | starts, tests | clap_complete/src/env/mod.rs:215 | no |  | `[{"where": "docs", "at": "clap_complete/src/env/mod.rs:38", "how": "literal"}, {"where": "script", "at": "clap_complete/tests/testsuite/common.rs:379", "how": "variable"}]` | dynamic shell completion |
| _CLAP_COMPLETE_INDEX | Index of the word to complete, set by the registration script when the shell calls a CompleteEnv program back. | no | clap_complete | starts, tests | clap_complete/src/env/shells.rs:79 | no |  |  | dynamic shell completion |
| _CLAP_COMPLETE_COMP_TYPE | Bash completion type, set by the bash registration script. | no | clap_complete | starts, tests | clap_complete/src/env/shells.rs:83 | no |  |  | dynamic shell completion |
| _CLAP_COMPLETE_SPACE | Whether bash appends a space, set by the bash registration script. | no | clap_complete | starts, tests | clap_complete/src/env/shells.rs:87 | no |  |  | dynamic shell completion |
| _CLAP_IFS | Separator of the printed candidates, set by the registration script. | no | clap_complete | starts, tests | clap_complete/src/env/shells.rs:90 | no |  |  | dynamic shell completion |
| CONFIG_FILE | Environment fallback of the --config option of the man example, shown in the generated page. | no | clap_mangen | starts | clap_mangen/examples/man.rs:23 | no | clap_mangen/examples/man.rs:22 |  |  |
| DEBUG_ON | Hidden environment fallback of the --debug flag of the man example. | no | clap_mangen | starts | clap_mangen/examples/man.rs:28 | no |  |  |  |
| COLUMNS | Terminal width fallback for help wrapping (wrap_help feature). | no | clap_builder | starts, tests | clap_builder/src/output/help_template.rs:1126 | no |  |  | help wrapping width when the terminal size is unknown |
| LINES | Terminal height fallback read with COLUMNS (wrap_help feature); its value is not used (help_template.rs:127). | no | clap_builder | starts, tests | clap_builder/src/output/help_template.rs:1126 | no |  |  |  |
| GH_TOKEN | GitHub token the gh CLI uses to create and publish the release, and to open and auto-merge the template pull request. | yes |  | release | .github/workflows/post-release.yml:38, .github/workflows/post-release.yml:55, .github/workflows/template.yml:53, .github/workflows/template.yml:57 | yes |  | `[{"where": "ci", "at": ".github/workflows/post-release.yml:37", "how": "secret"}, {"where": "ci", "at": ".github/workflows/post-release.yml:53", "how": "secret"}, {"where": "ci", "at": ".github/workflows/template.yml:55", "how": "secret"}, {"where": "ci", "at": ".github/workflows/template.yml:59", "how": "secret"}]` |  |
| TAG | Release tag, taken from GITHUB_REF_NAME, passed to release-notes.py and gh release create. | no |  | release | .github/workflows/post-release.yml:33, .github/workflows/post-release.yml:38 | yes |  | `[{"where": "ci", "at": ".github/workflows/post-release.yml:27", "how": "reference"}]` |  |
| NEEDS_CREATE_RELEASE_OUTPUTS_TAG | Tag output of the create-release job, used to publish the draft release. | no |  | release | .github/workflows/post-release.yml:55 | yes |  | `[{"where": "ci", "at": ".github/workflows/post-release.yml:54", "how": "reference"}]` |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| README.md, CHANGELOG.md, CONTRIBUTING.md, AI_POLICY.md, CITATION.cff, LICENSE-APACHE, LICENSE-MIT, assets/clap.png, .gitignore, Cargo.lock and the README, CHANGELOG, CONTRIBUTING and LICENSE files of each crate have no node of their own. | Documentation, licences, the logo, git settings and the lockfile; CITATION.cff and CHANGELOG.md are only rewritten by the release configuration. |
| .github/ISSUE_TEMPLATE, .github/PULL_REQUEST_TEMPLATE.md and .github/FUNDING.yml are owned only by the Build and CI automation folder node. | GitHub issue and pull request templates and funding links: repository metadata, not part of any flow. |
| The cargo release command that reads release.toml and [package.metadata.release], and the publication to crates.io, are not written in the repository. | Only the cargo-release configuration is committed; the Crate release flow rests on that configuration, and no workflow publishes to crates.io. |
| How docs.rs is triggered and the Probot settings app that reads .github/settings.yml are not modelled as flows from the repository. | Both run outside the repository; only the configuration they read is committed. |
| The process environment read by Arg::env (builder/arg.rs) and by CompleteEnv (COMPLETE, _CLAP_COMPLETE_INDEX, _CLAP_IFS) is not a node. | These are variables of the calling program's process, chosen by the program that uses clap; they are part of the parser and completion flows, not a store of the project. |
| The RustSec advisory database read by cargo-deny, the zizmor scanner, prek, typos and committed are not external nodes. | They are tools and data fetched by GitHub Actions marketplace actions, not systems the clap code calls. |
| The derive flow shows code generation (Derive macros -> Derive traits) and runtime reads (Argument parser -> Derive macros) on the same node. | The proc macro runs at compile time in the caller's crate; the code it emits runs at parse time, and both are members of clap_derive. |

### Of the graph

| what | class |
| --- | --- |
| the eight crates are libraries (clap_derive a proc macro); what runs is the 58 examples of the root package, 8 examples of clap_complete, clap_complete_nushell and clap_mangen, the stdio-fixture binary and the divan benchmarks | library_without_runtime_entry |
| no HTTP, RPC or IPC routes: the interfaces are command lines on a terminal and the shell completion protocol (COMPLETE and _CLAP_* variables) | no_routes |
| entry_points.test lists test targets with counts of #[test] functions (979 in tests/builder, 254 in tests/derive, 151 in clap_complete/tests/testsuite, 111 in clap_builder/src) rather than every function | grouped_test_entries |
| Rust toolchain distribution (rustup), Ubuntu package archive and RustSec advisory database are named in external_calls but not in externals: they are reached only through CI steps and actions | external_tools_not_in_registry |
| cargo-release is configured (release.toml, [package.metadata.release]) but no file runs it, and no workflow publishes to crates.io | release_command_outside_repository |
| clap_complete/tests/examples.rs:10 runs trycmd over examples/**/*.md, and clap_complete/examples holds no .md file at this commit | example_test_glob_without_files |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | the system has no user or client login | clap is a set of in-process Rust libraries with example CLIs; nothing signs in. | no_login |
|  | the workspace as a whole is not started | It is a library workspace; only its example programs run, each on its own. | not_started |
| clap_builder | clap_builder is a library with no binary or example of its own | Its code runs inside the programs and examples of the clap package. | not_started |
| clap_derive | clap_derive is a proc-macro library | It runs inside the compiler when a crate derives Parser, Args, Subcommand or ValueEnum. | not_started |
| clap_lex | clap_lex is a library with no binary or example | It is called by clap_builder and clap_complete. | not_started |
| clap_bench | clap_bench has only benchmark targets and an empty library | Benchmarks are not a start; no file writes cargo bench, and CI runs them once in test mode (.github/workflows/ci.yml:84). | not_started |
| clap_derive | clap_derive has no test of its own | Its derives are tested from the root package (tests/derive, tests/derive_ui). | no_tests |
| clap_bench | clap_bench has no #[test] | Only divan benchmarks, executed in test mode by make test-<features> ARGS='--workspace --benches'. | no_tests |
| clap_mangen | the Man page example has no test that runs it | clap_mangen/tests snapshot the renderer with their own commands, not the man example. | no_ui_tests |
| clap | Cookbook examples, Builder tutorial, Derive tutorial and Derive reference examples have no test that drives them in a terminal | Their .md transcripts are run by trycmd from tests/examples.rs:40 inside cargo test (convention entry, make test-<features>, CI): argv in, output compared, no terminal, so those runs are integration tests of the declared commands, not interface tests. | no_ui_tests |
| clap_complete_nushell | the Nushell completion examples have no test that drives them in a terminal | The shell tests (.github/workflows/ci.yml:120) complete through completest-nu, Nushell's engine embedded in the test process. | no_ui_tests |
| clap | no debug command for the example programs of clap | No launch configuration; attaching a debugger is not a documented convention of the Rust runtime, and cargo test --features debug (CONTRIBUTING.md:94) only prints clap's debug messages. | no_debug |
| clap_complete | no debug command for the completion examples | No launch configuration; attaching a debugger is not a documented convention of the Rust runtime. | no_debug |
| clap_complete_nushell | no debug command for the Nushell examples | No launch configuration; attaching a debugger is not a documented convention of the Rust runtime. | no_debug |
| clap_mangen | no debug command for the man example | No launch configuration; the debug feature of clap_mangen (clap_mangen/Cargo.toml:52) only forwards clap's debug messages. | no_debug |
| clap | lint and release commands: make clippy-minimal, clippy-full, clippy-release (.github/workflows/ci.yml:259-265, Makefile:37), cargo fmt --check (.github/workflows/ci.yml:243), cargo update --workspace --locked lockfile check (.github/workflows/ci.yml:211), cffconvert --validate (.github/workflows/ci.yml:301), cargo-deny checks and zizmor (.github/workflows/audit.yml:50, 70, 87), prek, committed and typos (pre-commit.yml:30, committed.yml:30, spelling.yml:27), make clippy-full (CONTRIBUTING.md:82), release-notes.py and gh release create/edit (.github/workflows/post-release.yml:33, 38, 55), template merge with git and gh (.github/workflows/template.yml:40-57) | Lint, format, audit, release and repository-maintenance steps are none of the five kinds. | other_kind |
|  | GitHub Actions marketplace actions (Swatinem/rust-cache, taiki-e/install-action, EmbarkStudios/cargo-deny-action, zizmorcore/zizmor-action, j178/prek-action, crate-ci/committed, crate-ci/typos, citation-file-format/cffconvert-github-action, actions/upload-code-coverage), the epage/_rust template (.github/workflows/template.yml:15) and the cargo-release tool configured by release.toml | Their code and the cargo release command live outside the checkout. | outside_repository |
| clap_mangen | the documented start cargo run --example man \| man -l - (clap_mangen/examples/man.rs:5) | The man target requires the env feature (clap_mangen/Cargo.toml:37) and the command does not enable it, so cargo refuses to run it at this commit; the proposal adds --features env. | not_established |
|  | the MSRV check on rust 1.85 | The check matrix names rust 1.85 for msrv (.github/workflows/ci.yml:130) but the step installs $RUST_TOOLCHAIN_STABLE (.github/workflows/ci.yml:155), so no declared command builds on 1.85. | not_established |
