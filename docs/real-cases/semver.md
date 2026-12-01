# semver (`semver`)

Written by `python tests/references/case_pages.py` from the references in `examples/semver/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/dtolnay/semver.git |
| commit | 280ebcb6edac3aa4cdc545dbff8a26c5ac4861fe |
| licence | MIT OR Apache-2.0 |
| why | a pure Rust no_std library crate with a build.rs script, renamed and cfg-gated dependencies (serde_core, cfg(any()), cfg(not(miri))), shared integration-test modules, an optional Node.js cross-check cfg, an independent nested cargo-fuzz workspace (fuzz/), no Cargo.lock, and a multi-toolchain CI matrix |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 22 |
| flows | 12 |
| flow steps | 45 |
| modules | 2 |
| entry points | 28 |
| routes joined to callers | 0 |
| external calls | 8 |
| stores | 0 |
| declared commands | 14 |
| proposed commands | 0 |
| environment variables | 4 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | where |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| semver | altro |  |  |  | Rust library crate implementing Cargo's flavor of Semantic Versioning parsing, ordering, requirement evaluation, and optional Serde codecs, together with its integration tests, Criterion benchmarks, standalone fuzzing crate, and GitHub Actions CI. | Cargo.toml, build.rs, src, tests, benches, fuzz, .github | `[{"at": "Cargo.toml:2", "has": "name = \"semver\""}, {"at": "Cargo.toml:6", "has": "Parser and evaluator for Cargo's flavor of Semantic Versioning"}]` |  |  |  |  |  |  |
| Library | altro |  | semver |  | The semver Cargo library crate (no_std with alloc), exposing SemVer types, parsing, evaluation, compact identifier storage, optional Serde integration, and its build script. | Cargo.toml, build.rs, src | `[{"at": "Cargo.toml:2", "has": "name = \"semver\""}, {"at": "src/lib.rs:65", "has": "no_std"}]` |  |  |  |  |  |  |
| Test suite | altro |  | semver |  | Integration tests for Version, VersionReq, Comparator, Identifier storage, and Send + Sync auto traits, plus an optional Node.js semver cross-check adapter. | tests | `[{"at": "tests/test_version.rs:14", "has": "fn test_parse()"}, {"at": "tests/test_version_req.rs:38", "has": "fn test_basic()"}]` |  |  |  |  |  |  |
| Benchmarks | altro |  | semver |  | Criterion benchmark target measuring parsing throughput for Prerelease, Version, and VersionReq. | benches | `[{"at": "Cargo.toml:29", "has": "[[bench]]"}, {"at": "benches/parse.rs:5", "has": "fn bench(c: &mut Criterion)"}]` |  |  |  |  |  |  |
| Fuzzing crate | altro |  | semver |  | Standalone Cargo workspace (semver-fuzz, publish = false) containing three libfuzzer-sys fuzz targets exercising round-trip parsing and ordering transitivity against the root semver crate. | fuzz | `[{"at": "fuzz/Cargo.toml:2", "has": "name = \"semver-fuzz\""}, {"at": "fuzz/Cargo.toml:15", "has": "[workspace]"}]` |  |  |  |  |  |  |
| Repository automation | altro |  | semver |  | GitHub Actions CI workflow and GitHub Sponsors funding configuration. | .github | `[{"at": ".github/workflows/ci.yml:1", "has": "name: CI"}, {"at": ".github/FUNDING.yml:1", "has": "github: dtolnay"}]` |  |  |  |  |  |  |
| Public API | servizio o API |  | Library |  | Public Rust types (Version, VersionReq, Comparator, Op, Prerelease, BuildMetadata, Error) and facade methods for constructing, parsing, comparing, and matching semantic versions. | src/lib.rs | `[{"at": "src/lib.rs:158", "has": "pub struct Version"}, {"at": "src/lib.rs:184", "has": "pub struct VersionReq"}]` |  |  |  |  |  |  |
| Parser | funzionalità |  | Library |  | Recursive-descent SemVer parser implementing FromStr for Version, VersionReq, Comparator, Prerelease, and BuildMetadata, with structured parse errors. | src/parse.rs, src/error.rs | `[{"at": "src/parse.rs:25", "has": "impl FromStr for Version"}, {"at": "src/error.rs:4", "has": "pub(crate) enum ErrorKind"}]` |  |  |  |  |  |  |
| Requirement evaluator | funzionalità |  | Library |  | Matching engine evaluating VersionReq and Comparator rules across all eight comparison operators with Cargo's pre-release compatibility rule. | src/eval.rs | `[{"at": "src/eval.rs:3", "has": "fn matches_req"}, {"at": "src/eval.rs:26", "has": "fn matches_comparator"}]` |  |  |  |  |  |  |
| Identifier storage | funzionalità |  | Library |  | Short-string-optimized 8-byte ASCII identifier storage keeping up to 8 bytes inline and longer strings on a 2-byte-aligned varint-prefixed heap allocation, backing Prerelease and BuildMetadata. | src/identifier.rs | `[{"at": "src/identifier.rs:84", "has": "pub(crate) struct Identifier"}, {"at": "src/identifier.rs:104", "has": "unsafe fn new_unchecked"}]` |  |  |  |  |  |  |
| Ordering and formatting | funzionalità |  | Library |  | SemVer precedence ordering for Prerelease and BuildMetadata, Deref/Hash/FromIterator traits, and Display (with width/alignment padding) and Debug formatting. | src/impls.rs, src/display.rs | `[{"at": "src/impls.rs:50", "has": "impl Ord for Prerelease"}, {"at": "src/display.rs:4", "has": "impl Display for Version"}]` |  |  |  |  |  |  |
| Serde integration | funzionalità |  | Library |  | Optional string-based Serialize and Deserialize implementations for Version, VersionReq, and Comparator enabled by the serde feature via serde_core. | src/serde.rs | `[{"at": "src/lib.rs:98", "has": "#[cfg(feature = \"serde\")]"}, {"at": "src/serde.rs:6", "has": "impl Serialize for Version"}]` |  |  |  |  |  |  |
| Build script | funzionalità |  | Library |  | Cargo build script inspecting $RUSTC --version to emit cargo:rustc-check-cfg=cfg(test_node_semver) on Rust 1.80 and newer; excluded from published crates. | build.rs | `[{"at": "build.rs:5", "has": "fn main()"}, {"at": "build.rs:13", "has": "cargo:rustc-check-cfg=cfg(test_node_semver)"}]` |  |  |  |  |  |  |
| Integration tests | altro |  | Test suite |  | Four Cargo integration test crates and shared helper module exercising parsing, error formatting, SemVer ordering, requirement matching, Identifier allocation, and Send + Sync auto traits. | tests/test_autotrait.rs, tests/test_identifier.rs, tests/test_version.rs, tests/test_version_req.rs, tests/util/mod.rs | `[{"at": "tests/test_autotrait.rs:6", "has": "fn test()"}, {"at": "tests/util/mod.rs:7", "has": "fn version(text: &str)"}]` |  |  |  |  |  |  |
| Node cross-check adapter | funzionalità |  | Test suite |  | Conditional (cfg(test_node_semver)) test wrapper replacing semver::VersionReq::matches in test_version_req with subprocess calls to node and npm's semver package. | tests/node/mod.rs | `[{"at": "tests/node/mod.rs:1", "has": "#![cfg(test_node_semver)]"}, {"at": "tests/node/mod.rs:14", "has": "Command::new(\"node\")"}]` |  |  |  |  |  |  |
| CI workflow | lavoro a orario |  | Repository automation | Github Actions | Multi-job GitHub Actions workflow running matrix tests and feature checks, Node.js cross-checks, minimal-version resolution, docs.rs verification, Clippy, multi-target Miri, cargo-fuzz check, and outdated dependency checks. | .github/workflows/ci.yml | `[{"at": ".github/workflows/ci.yml:7", "has": "40 1 * * *"}, {"at": ".github/workflows/ci.yml:27", "has": "rust: [nightly, beta, stable, 1.86.0, 1.68.0]"}]` |  |  |  |  |  |  |
| Developer | attore | external |  |  | The developer who integrates semver into a Rust project, runs tests, benchmarks, or fuzz targets locally, or triggers CI via repository events. |  | `[{"at": "README.md:27", "has": "fn main()"}, {"at": ".github/workflows/ci.yml:4", "has": "push:"}]` | README.md:27, src/lib.rs:22, .github/workflows/ci.yml:4 |  |  |  |  |  |
| Github Actions | servizio o API | external |  |  | Executes the CI workflow jobs on ubuntu-latest runners and stores the nightly Cargo.lock artifact. |  | `[{"at": ".github/workflows/ci.yml:23", "has": "runs-on: ubuntu-latest"}, {"at": ".github/workflows/ci.yml:42", "has": "actions/upload-artifact@v7"}]` | .github/workflows/ci.yml | github.actions | provider | CI workflow runner and artifact storage | workflow YAML triggered by push, pull request, manual dispatch, and daily cron schedule |  |
| Pre-CI reusable workflow | altro | unseen |  |  | External reusable GitHub Actions workflow invoked by pre_ci whose continue output gates the test, node, minimal, doc, miri, and fuzz jobs. |  | `[{"at": ".github/workflows/ci.yml:17", "has": "dtolnay/.github/.github/workflows/pre_ci.yml@master"}]` | .github/workflows/ci.yml:17 |  |  |  |  | GitHub repository dtolnay/.github at .github/workflows/pre_ci.yml@master |
| crates.io | servizio o API | external |  |  | Package registry publishing semver and serving the index queried by Cargo during builds, minimal-version resolution, and cargo-outdated. |  | `[{"at": "README.md:5", "has": "https://crates.io/crates/semver"}, {"at": ".github/workflows/ci.yml:140", "has": "cargo outdated --workspace --exit-code 1"}]` | README.md:5, src/lib.rs:1, .github/workflows/ci.yml:72, .github/workflows/ci.yml:140 | crates-io | provider | Rust crate registry and dependency index | Cargo dependency resolution, minimal-version lockfile generation, and outdated dependency checks in CI |  |
| npm | servizio o API | external |  |  | JavaScript package registry from which the Node CI job installs npm's semver package for cross-checking requirement matching. |  | `[{"at": ".github/workflows/ci.yml:58", "has": "npm install semver"}]` | .github/workflows/ci.yml:58 | npm | provider | source of the JavaScript semver reference package | package installation by npm install in the Node CI job |  |
| docs.rs | servizio o API | external |  |  | Rust documentation hosting service configured via [package.metadata.docs.rs] and mirrored in CI with cargo docs-rs. |  | `[{"at": "Cargo.toml:33", "has": "[package.metadata.docs.rs]"}, {"at": "Cargo.toml:7", "has": "https://docs.rs/semver"}]` | Cargo.toml:7, Cargo.toml:33, src/lib.rs:63, .github/workflows/ci.yml:87 |  | provider | hosted Rust API documentation builder | Cargo package metadata declaration read when the crate is published |  |

## 4. Flows

### Parsing of SemVer versions and requirements

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Public API, Parser, Identifier storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Public API | Version::parse, VersionReq::parse, Comparator::parse, Prerelease::new, BuildMetadata::new, or FromStr::from_str |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Public API | Ok with parsed value or Err(Error) describing syntax, overflow, leading-zero, or comparator-limit failure |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Public API | version, requirement, comparator, pre-release, or build metadata string | attiva | README.md:28 | VersionReq::parse |
| 2 | Public API | Parser | input text delegated to FromStr | chiama | src/lib.rs:423 | Version::from_str(text) |
| 3 | Parser | Identifier storage | validated ASCII pre-release and build metadata slices | chiama | src/parse.rs:210 | Identifier::new_unchecked(string) |
| 4 | Public API | Developer | parsed Version, VersionReq, Comparator, Prerelease, BuildMetadata, or Error | trasferisce | src/lib.rs:422 | Result<Self, Error> |

### Evaluation of version requirements

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Public API, Requirement evaluator, Ordering and formatting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Public API | VersionReq::matches or Comparator::matches |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Public API | true when all comparators match and pre-release compatibility holds, false otherwise |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Public API | VersionReq or Comparator and candidate Version | attiva | README.md:38 | req.matches(&version) |
| 2 | Public API | Requirement evaluator | requirement or comparator and candidate version | chiama | src/lib.rs:514 | eval::matches_req(self, version) |
| 3 | Requirement evaluator | Ordering and formatting | pre-release tag precedence comparisons | chiama | src/eval.rs:85 | ver.pre > cmp.pre |
| 4 | Public API | Developer | boolean match result | trasferisce | src/lib.rs:513 | pub fn matches(&self, version: &Version) -> bool |

### Precedence comparison of versions

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Public API, Ordering and formatting, Identifier storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Public API | Version::cmp_precedence or Ord/PartialOrd comparison on Version, Prerelease, and BuildMetadata |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Public API | total Ordering or SemVer precedence Ordering ignoring build metadata |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Public API | two Version values to order | attiva | src/lib.rs:447 | Version::cmp_precedence |
| 2 | Public API | Ordering and formatting | pre-release values for SemVer precedence comparison and build metadata for total ordering | chiama | src/lib.rs:467 | Ord::cmp( |
| 3 | Ordering and formatting | Identifier storage | pointer equality fast path and underlying ASCII string slice | chiama | src/impls.rs:52 | self.identifier.ptr_eq(&rhs.identifier) |
| 4 | Public API | Developer | Ordering result (Less, Equal, or Greater) | trasferisce | src/lib.rs:466 | pub fn cmp_precedence(&self, other: &Self) -> Ordering |

### Formatting of versions and requirements

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Ordering and formatting, Public API, Identifier storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Ordering and formatting | Display::fmt or Debug::fmt on public SemVer types |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Ordering and formatting | formatted SemVer text (with width/alignment padding on Version) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Ordering and formatting | Version, VersionReq, Comparator, Prerelease, or BuildMetadata to format with optional width and alignment | attiva | src/display.rs:4 | impl Display for Version |
| 2 | Ordering and formatting | Public API | string slice access on Prerelease and BuildMetadata | chiama | src/display.rs:81 | formatter.write_str(self.as_str()) |
| 3 | Public API | Identifier storage | inline or heap ASCII bytes read as &str | chiama | src/lib.rs:545 | self.identifier.as_str() |
| 4 | Ordering and formatting | Developer | formatted SemVer string written to fmt::Formatter | trasferisce | src/display.rs:7 | write!(formatter, "{}.{}.{}" |

### Serde serialization of versions and requirements

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Serde integration, Ordering and formatting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Serde integration | Serialize::serialize on Version, VersionReq, or Comparator when the serde feature is enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Serde integration | serialized string emitted to the Serde Serializer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Serde integration | Version, VersionReq, or Comparator and Serde Serializer | attiva | src/serde.rs:6 | impl Serialize for Version |
| 2 | Serde integration | Ordering and formatting | value formatted via Display inside serializer.collect_str | chiama | src/serde.rs:11 | serializer.collect_str(self) |
| 3 | Serde integration | Developer | serialized SemVer string output | trasferisce | src/serde.rs:7 | Result<S::Ok, S::Error> |

### Serde deserialization of versions and requirements

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Serde integration, Parser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Serde integration | Deserialize::deserialize on Version, VersionReq, or Comparator when the serde feature is enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Serde integration | deserialized SemVer value or custom Serde parse error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Serde integration | Serde Deserializer input | attiva | src/serde.rs:33 | impl<'de> Deserialize<'de> for Version |
| 2 | Serde integration | Parser | visited string parsed via FromStr | chiama | src/serde.rs:51 | string.parse().map_err(Error::custom) |
| 3 | Serde integration | Developer | deserialized Version, VersionReq, or Comparator, or serde::de::Error | trasferisce | src/serde.rs:55 | deserializer.deserialize_str(VersionVisitor) |

### Build script cfg detection

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, tecnico |
| nodes | Developer, Build script, Library |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Build script | Cargo executes build.rs before compiling semver |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Library | custom cfg(test_node_semver) registered with rustc check-cfg on Rust 1.80+ |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Build script | Cargo build invoking build.rs with RUSTC environment variable | attiva | build.rs:18 | env::var_os("RUSTC") |
| 2 | Build script | Library | cargo:rerun-if-changed and cargo:rustc-check-cfg=cfg(test_node_semver) directives on Rust 1.80+ | trasferisce | build.rs:13 | cargo:rustc-check-cfg=cfg(test_node_semver) |

### Integration testing and Node cross-validation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Integration tests, Public API, Node cross-check adapter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Integration tests | cargo test (standard and cfg(test_node_semver) runs) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Integration tests | pass or fail status of the four integration test targets and doc tests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Integration tests | cargo test invocation, optionally with RUSTFLAGS='--cfg test_node_semver' | attiva | .github/workflows/ci.yml:37 | cargo test |
| 2 | Integration tests | Public API | test cases exercising parsing, ordering, matching, identifier allocation, and Send + Sync bounds | chiama | tests/util/mod.rs:8 | Version::parse(text) |
| 3 | Integration tests | Node cross-check adapter | VersionReq matching assertions when cfg(test_node_semver) is set | chiama | tests/test_version_req.rs:17 | use node::{req, VersionReq}; |
| 4 | Node cross-check adapter | Public API | VersionReq parsed and formatted via semver before invoking node | chiama | tests/node/mod.rs:42 | VersionReq(crate::util::req(text)) |

### Parsing performance benchmarking

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Benchmarks, Public API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Benchmarks | Criterion benchmark harness in benches/parse.rs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Benchmarks | parsing throughput measurements for Prerelease, Version, and VersionReq |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Benchmarks | cargo bench invocation | attiva | Cargo.toml:29 | [[bench]] |
| 2 | Benchmarks | Public API | repeated Prerelease, Version, and VersionReq parse calls under Criterion | chiama | benches/parse.rs:12 | parse::<Version>() |

### Fuzz testing of parsing and ordering

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Fuzzing crate, Public API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Fuzzing crate | libfuzzer-sys targets parse_version, parse_version_req, and sort_version |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Fuzzing crate | panic on round-trip mismatch or non-transitive Version ordering |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Fuzzing crate | cargo fuzz check or fuzz target invocation | attiva | .github/workflows/ci.yml:129 | cargo fuzz check |
| 2 | Fuzzing crate | Public API | arbitrary UTF-8 byte inputs checking parse/Display round-trips and ordering transitivity | chiama | fuzz/parse_version.rs:9 | Version::parse(string) |

### Continuous integration verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Developer, Github Actions, Pre-CI reusable workflow, CI workflow, Library, Integration tests, Node cross-check adapter, Benchmarks, Fuzzing crate, crates.io, npm |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflow | push, pull_request, or workflow_dispatch |
| orario | CI workflow | 01:40 UTC daily (cron 40 1 * * *) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CI workflow | pass or fail status of the test, node, minimal, doc, clippy, miri, fuzz, and outdated jobs |
| state change | Github Actions | Cargo.lock artifact stored on nightly runs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push, pull request, or manual workflow dispatch | attiva | .github/workflows/ci.yml:4 | push: |
| 2 | Github Actions | Pre-CI reusable workflow | pre_ci gating workflow invocation | chiama | .github/workflows/ci.yml:17 | pre_ci.yml@master |
| 3 | Pre-CI reusable workflow | CI workflow | continue gate output controlling test, node, minimal, doc, miri, and fuzz jobs | attiva | .github/workflows/ci.yml:22 | needs.pre_ci.outputs.continue |
| 4 | Github Actions | CI workflow | daily schedule at 01:40 UTC and non-PR triggers for clippy and outdated jobs | attiva | .github/workflows/ci.yml:7 | 40 1 * * * |
| 5 | CI workflow | Library | cargo check across feature combinations, minimal-version check, Clippy lints, and cargo docs-rs | attiva | .github/workflows/ci.yml:39 | cargo check --no-default-features |
| 6 | CI workflow | Integration tests | cargo test across matrix toolchains and cargo miri test on four endianness and word-size targets | attiva | .github/workflows/ci.yml:111 | cargo miri test --target x86_64-unknown-linux-gnu |
| 7 | CI workflow | Benchmarks | Clippy lint check over benchmark targets | attiva | .github/workflows/ci.yml:97 | cargo clippy --tests --benches |
| 8 | CI workflow | npm | download of the JavaScript semver package | usa | .github/workflows/ci.yml:58 | npm install semver |
| 9 | CI workflow | Node cross-check adapter | cargo test with RUSTFLAGS='--cfg test_node_semver' | attiva | .github/workflows/ci.yml:61 | RUSTFLAGS: --cfg test_node_semver |
| 10 | CI workflow | Fuzzing crate | cargo fuzz check and cargo outdated on fuzz/Cargo.toml | attiva | .github/workflows/ci.yml:129 | cargo fuzz check |
| 11 | CI workflow | crates.io | minimal-version lockfile resolution and outdated dependency queries | usa | .github/workflows/ci.yml:140 | cargo outdated --workspace --exit-code 1 |
| 12 | CI workflow | Github Actions | upload of generated Cargo.lock artifact on nightly | scrive | .github/workflows/ci.yml:42 | actions/upload-artifact@v7 |

### Hosted documentation build on docs.rs

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Library, docs.rs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | docs.rs | crate release publication to crates.io |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | docs.rs | published API documentation at https://docs.rs/semver |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Library | docs.rs | package metadata (serde feature, x86_64 Linux target, rustdoc arguments, and html_root_url) | legge | Cargo.toml:33 | [package.metadata.docs.rs] |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| cargo-crate | . | Cargo.toml |
| cargo-crate | fuzz | fuzz/Cargo.toml |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | features | build_script | start | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| semver | . | cargo | Cargo.toml |  | rust | `[{"tool": "rust", "version": "1.68", "declared_in": "Cargo.toml:13"}, {"tool": "rust", "version": "nightly", "declared_in": ".github/workflows/ci.yml:27"}, {"tool": "rust", "version": "beta", "declared_in": ".github/workflows/ci.yml:27"}, {"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:27"}, {"tool": "rust", "version": "1.86.0", "declared_in": ".github/workflows/ci.yml:27"}, {"tool": "rust", "version": "1.68.0", "declared_in": ".github/workflows/ci.yml:27"}, {"tool": "rust", "version": "clippy", "declared_in": ".github/workflows/ci.yml:96"}, {"tool": "rust", "version": "miri", "declared_in": ".github/workflows/ci.yml:109"}, {"tool": "nodejs", "version": null, "declared_in": ".github/workflows/ci.yml:58"}]` | rust, cargo, no-std, serde_core, serde, criterion, rustdoc, cargo-docs-rs, clippy, miri, cargo-outdated, nodejs, npm, github-actions | `{"default": ["std"], "serde": ["dep:serde"], "std": []}` | build.rs |  | `{"command": "cargo test", "declared_in": ".github/workflows/ci.yml:37", "runner": "cargo test", "source": "ci"}` |
| semver-fuzz | fuzz | cargo | fuzz/Cargo.toml |  | rust | `[{"tool": "rust", "version": "nightly", "declared_in": ".github/workflows/ci.yml:127"}]` | rust, cargo, cargo-fuzz, libfuzzer-sys, cargo-outdated, github-actions |  |  |  |  |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| path_dependency | semver-fuzz | semver | fuzz/Cargo.toml:13 |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | servizio o API | .github/workflows/ci.yml:1 | github.actions | .github/workflows/ci.yml |  |
| Pre-CI reusable workflow | altro | .github/workflows/ci.yml:17 |  | .github/workflows/ci.yml | https://github.com/dtolnay/.github/blob/master/.github/workflows/pre_ci.yml |
|  | servizio o API | README.md:5, src/lib.rs:1, .github/workflows/ci.yml:72, .github/workflows/ci.yml:140, .github/workflows/ci.yml:141 | crates-io | Cargo.toml, fuzz/Cargo.toml, .github/workflows/ci.yml | https://crates.io/crates/semver |
|  | servizio o API | .github/workflows/ci.yml:58 | npm | .github/workflows/ci.yml, tests/node/mod.rs::VersionReq.matches |  |
| docs.rs | servizio o API | Cargo.toml:7, Cargo.toml:33, src/lib.rs:63, .github/workflows/ci.yml:87 |  | Cargo.toml, src/lib.rs, .github/workflows/ci.yml | https://docs.rs/semver |
| doc.rust-lang.org | servizio o API | Cargo.toml:39, Cargo.toml:40, Cargo.toml:41 |  | Cargo.toml | https://doc.rust-lang.org |
|  | servizio o API | Cargo.toml:12, .github/FUNDING.yml:1, .github/workflows/ci.yml:31, .github/workflows/ci.yml:86 | github | .github/workflows/ci.yml, .github/FUNDING.yml | https://github.com/dtolnay/semver |

## 9. Entry points

### public_api

| module | what | symbol | at |
| --- | --- | --- | --- |
| semver | Constructs a Version with empty pre-release and build metadata | src/lib.rs::Version.new | src/lib.rs:389 |
| semver | Parses a SemVer version string via FromStr | src/lib.rs::Version.parse | src/lib.rs:422 |
| semver | Compares two Versions by SemVer precedence ignoring build metadata | src/lib.rs::Version.cmp_precedence | src/lib.rs:466 |
| semver | Parses a comma-separated or wildcard SemVer version requirement | src/lib.rs::VersionReq.parse | src/lib.rs:507 |
| semver | Evaluates whether a Version satisfies all comparators and pre-release rules of a VersionReq | src/lib.rs::VersionReq.matches | src/lib.rs:513 |
| semver | Parses a single SemVer comparator | src/lib.rs::Comparator.parse | src/lib.rs:526 |
| semver | Evaluates whether a Version matches a single Comparator | src/lib.rs::Comparator.matches | src/lib.rs:530 |
| semver | Parses and stores a pre-release identifier | src/lib.rs::Prerelease.new | src/lib.rs:540 |
| semver | Parses and stores a build metadata identifier | src/lib.rs::BuildMetadata.new | src/lib.rs:558 |
| semver | Structured parse error re-exported from src/lib.rs:106; implements std::error::Error when feature std is enabled | src/parse.rs::Error | src/parse.rs:21 |
| semver | FromStr implementations for Version, VersionReq, Comparator, Prerelease, and BuildMetadata | src/parse.rs::from_str | src/parse.rs:28 |
| semver | Ord/PartialOrd implementations for Prerelease (SemVer precedence) and BuildMetadata (total ordering), plus Deref and FromIterator<Comparator> | src/impls.rs::cmp | src/impls.rs:51 |
| semver | Display (with width/alignment padding on Version) and Debug implementations | src/display.rs::fmt | src/display.rs:5 |
| semver | Optional (feature = serde) Serialize implementations for Version, VersionReq, and Comparator | src/serde.rs::serialize | src/serde.rs:7 |
| semver | Optional (feature = serde) Deserialize implementations for Version, VersionReq, and Comparator | src/serde.rs::deserialize | src/serde.rs:34 |

### build_script

| module | what | symbol | at |
| --- | --- | --- | --- |
| semver | Queries $RUSTC --version and emits cargo:rustc-check-cfg=cfg(test_node_semver) on Rust 1.80+ | build.rs::main | build.rs:5 |

### test

| name | module | what | at | count | uses |
| --- | --- | --- | --- | --- | --- |
| test_autotrait | semver | Verifies Send + Sync auto traits on all 7 public types | tests/test_autotrait.rs:6 | 1 |  |
| test_identifier | semver | Tests inline and heap Identifier creation, equality, cloning, and invalid characters (shortened under cfg(miri)) | tests/test_identifier.rs:14 | 3 | tests/util/mod.rs |
| test_version | semver | Tests Version parsing, error messages, equality, ordering, display, and alignment formatting | tests/test_version.rs:14 | 10 | tests/util/mod.rs |
| test_version_req | semver | Tests VersionReq and Comparator parsing, matching, hashing, and error messages; delegates matching to tests/node/mod.rs under cfg(test_node_semver) | tests/test_version_req.rs:38 | 20 | tests/util/mod.rs, tests/node/mod.rs |
| doctests (src/lib.rs) | semver | Rustdoc examples for crate usage (src/lib.rs:19), Version::new (src/lib.rs:376), and Version::cmp_precedence (src/lib.rs:433) | src/lib.rs:19 | 3 |  |
| doctests (src/parse.rs) | semver | Rustdoc example for parse Error formatting | src/parse.rs:11 | 1 |  |

### benchmark

| name | module | declared_in | what | at | symbol |
| --- | --- | --- | --- | --- | --- |
| parse | semver | Cargo.toml:29 | Criterion benchmark measuring parse throughput for Prerelease, Version, and VersionReq | benches/parse.rs:5 | benches/parse.rs::bench |

### fuzz

| name | module | declared_in | what | at |
| --- | --- | --- | --- | --- |
| parse_version | semver-fuzz | fuzz/Cargo.toml:17 | libfuzzer-sys target checking Version parse -> Display -> parse round-trip equality | fuzz/parse_version.rs:7 |
| parse_version_req | semver-fuzz | fuzz/Cargo.toml:23 | libfuzzer-sys target checking VersionReq parse -> Display -> parse round-trip equality | fuzz/parse_version_req.rs:7 |
| sort_version | semver-fuzz | fuzz/Cargo.toml:29 | libfuzzer-sys target checking transitivity of Version ordering across three versions | fuzz/sort_version.rs:7 |

### scheduled

| name | module | what | at | schedule |
| --- | --- | --- | --- | --- |
| CI daily schedule | semver | Runs the full CI workflow (test, node, minimal, doc, clippy, miri, fuzz, outdated) daily at 01:40 UTC | .github/workflows/ci.yml:7 | 40 1 * * * |

### event

| name | module | what | at | triggers |
| --- | --- | --- | --- | --- |
| CI repository triggers | semver | Runs CI jobs on push, pull request (excluding clippy and outdated), and manual workflow dispatch | .github/workflows/ci.yml:3 | push, pull_request, workflow_dispatch |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller | used_by |
| --- | --- | --- | --- |
| Pre-CI reusable workflow | invokes dtolnay/.github/.github/workflows/pre_ci.yml@master to decide whether downstream CI jobs run | .github/workflows/ci.yml:17 |  |
| github.actions | uploads generated Cargo.lock artifact on nightly runs via actions/upload-artifact@v7 | .github/workflows/ci.yml:42 |  |
| npm | installs npm's JavaScript semver package before running Node cross-check tests | .github/workflows/ci.yml:58 |  |
| npm | spawns local node subprocess calling require('semver').satisfies to cross-check requirement matching under cfg(test_node_semver) | tests/node/mod.rs:14 | tests/test_version_req.rs:25, tests/test_version_req.rs:33 |
| crates-io | generates Cargo.lock with -Z minimal-versions against the crates.io index | .github/workflows/ci.yml:72 |  |
| crates-io | checks root semver crate dependencies against crates.io via cargo outdated --workspace --exit-code 1 | .github/workflows/ci.yml:140 |  |
| crates-io | checks fuzz/Cargo.toml dependencies against crates.io via cargo outdated --manifest-path fuzz/Cargo.toml --exit-code 1 | .github/workflows/ci.yml:141 |  |
| github | fetches dtolnay/rust-toolchain and dtolnay/install GitHub Actions (also lines 57, 71, 85, 86, 96, 109, 127, 128, 138, 139) | .github/workflows/ci.yml:31 |  |

## 12. Stores

None.

## 13. Configuration

| kind | declared_in | key | reads | value |
| --- | --- | --- | --- | --- |
| build-script environment variable supplied by Cargo | build.rs:18 | RUSTC | build.rs:18 |  |
| compiler flags environment variable | .github/workflows/ci.yml:13, .github/workflows/ci.yml:35, .github/workflows/ci.yml:61 | RUSTFLAGS | .github/workflows/ci.yml:35, .github/workflows/ci.yml:61 |  |
| rustdoc flags environment variable | .github/workflows/ci.yml:82 | RUSTDOCFLAGS | .github/workflows/ci.yml:87 |  |
| Miri flags environment variable | .github/workflows/ci.yml:105 | MIRIFLAGS | .github/workflows/ci.yml:111, .github/workflows/ci.yml:113, .github/workflows/ci.yml:115, .github/workflows/ci.yml:117 |  |
| Cargo default feature | Cargo.toml:16, Cargo.toml:18 | feature:std | src/lib.rs:65, src/error.rs:28 |  |
| Cargo optional feature enabling dep:serde (package serde_core) | Cargo.toml:17, Cargo.toml:21 | feature:serde | src/lib.rs:98 |  |
| custom rustc cfg registered by build.rs on Rust 1.80+ | build.rs:13, .github/workflows/ci.yml:61 | cfg(test_node_semver) | tests/node/mod.rs:1, tests/test_version_req.rs:16, tests/test_version_req.rs:18 |  |
| docs.rs rustdoc cfg enabling feature(doc_cfg) | src/lib.rs:64 | cfg(docsrs) | src/lib.rs:64, src/error.rs:29 |  |
| Miri interpreter cfg excluding criterion and shrinking identifier test loop | Cargo.toml:26 | cfg(miri) | Cargo.toml:26, tests/test_identifier.rs:24, tests/test_identifier.rs:30 |  |
| target endianness cfg selecting leading_zeros vs trailing_zeros | src/identifier.rs:323, src/identifier.rs:325 | cfg(target_endian) | src/identifier.rs:323, src/identifier.rs:325 |  |
| literal constant | src/parse.rs:393 | MAX_COMPARATORS | src/parse.rs:394 | 32 |
| Cargo docs.rs metadata | Cargo.toml:33 | package.metadata.docs.rs | .github/workflows/ci.yml:87 |  |
| Cargo Rust Playground metadata | Cargo.toml:44 | package.metadata.playground |  |  |
| Cargo publish exclude list | Cargo.toml:9 | package.exclude |  | build.rs |
| cargo-fuzz crate marker | fuzz/Cargo.toml:9 | package.metadata.cargo-fuzz | .github/workflows/ci.yml:129 | yes |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | env | runner | scope | needs | note | in_daodan | before | configured_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | semver | . | cargo, test | ci | dichiarato | .github/workflows/ci.yml:37 | cargo test | Runs the four integration test targets and four doc tests of semver across nightly, beta, stable, and 1.86.0 toolchains. | `{"RUSTFLAGS": "-Dwarnings"}` | cargo test | unit | `{"tools": [{"name": "rust", "at": ".github/workflows/ci.yml:31"}], "env": [{"name": "RUSTFLAGS", "at": ".github/workflows/ci.yml:13"}]}` | Skipped on Rust 1.68.0 (.github/workflows/ci.yml:38). On nightly, .github/workflows/ci.yml:35 appends -Zrandomize-layout to RUSTFLAGS via $GITHUB_ENV. Cargo executes build.rs before compiling. | not measured |  |  |
| tests | semver | . | cargo, test | ci | dichiarato | .github/workflows/ci.yml:59 | cargo test | Runs the test suite with cfg(test_node_semver) enabled so test_version_req cross-checks requirement matching against node and npm's semver package. | `{"RUSTFLAGS": "--cfg test_node_semver ${{env.RUSTFLAGS}}"}` | cargo test | integration | `{"tools": [{"name": "rust (stable)", "at": ".github/workflows/ci.yml:57"}, {"name": "nodejs", "at": "tests/node/mod.rs:14"}], "commands": [{"name": "npm install semver", "at": ".github/workflows/ci.yml:58"}], "env": [{"name": "RUSTFLAGS", "at": ".github/workflows/ci.yml:61"}]}` | ${{env.RUSTFLAGS}} expands to -Dwarnings from .github/workflows/ci.yml:13. | not measured | `[{"root": ".", "argv": ["npm", "install", "semver"], "declared_in": ".github/workflows/ci.yml:58"}]` |  |
| tests | semver | . | cargo, miri, test, --target, x86_64-unknown-linux-gnu | ci | dichiarato | .github/workflows/ci.yml:111 | cargo miri test --target x86_64-unknown-linux-gnu | Runs the test suite under Miri with strict provenance checking targeting 64-bit little-endian Linux. | `{"MIRIFLAGS": "-Zmiri-strict-provenance", "RUSTFLAGS": "-Dwarnings"}` | cargo miri test | unit | `{"tools": [{"name": "rust (miri)", "at": ".github/workflows/ci.yml:109"}], "env": [{"name": "MIRIFLAGS", "at": ".github/workflows/ci.yml:105"}, {"name": "RUSTFLAGS", "at": ".github/workflows/ci.yml:13"}]}` |  | not measured |  |  |
| tests | semver | . | cargo, miri, test, --target, powerpc64-unknown-linux-gnu | ci | dichiarato | .github/workflows/ci.yml:113 | cargo miri test --target powerpc64-unknown-linux-gnu | Runs the test suite under Miri with strict provenance checking targeting 64-bit big-endian Linux. | `{"MIRIFLAGS": "-Zmiri-strict-provenance", "RUSTFLAGS": "-Dwarnings"}` | cargo miri test | unit | `{"tools": [{"name": "rust (miri)", "at": ".github/workflows/ci.yml:109"}], "env": [{"name": "MIRIFLAGS", "at": ".github/workflows/ci.yml:105"}, {"name": "RUSTFLAGS", "at": ".github/workflows/ci.yml:13"}]}` |  | not measured |  |  |
| tests | semver | . | cargo, miri, test, --target, i686-unknown-linux-gnu | ci | dichiarato | .github/workflows/ci.yml:115 | cargo miri test --target i686-unknown-linux-gnu | Runs the test suite under Miri with strict provenance checking targeting 32-bit little-endian Linux. | `{"MIRIFLAGS": "-Zmiri-strict-provenance", "RUSTFLAGS": "-Dwarnings"}` | cargo miri test | unit | `{"tools": [{"name": "rust (miri)", "at": ".github/workflows/ci.yml:109"}], "env": [{"name": "MIRIFLAGS", "at": ".github/workflows/ci.yml:105"}, {"name": "RUSTFLAGS", "at": ".github/workflows/ci.yml:13"}]}` |  | not measured |  |  |
| tests | semver | . | cargo, miri, test, --target, mips-unknown-linux-gnu | ci | dichiarato | .github/workflows/ci.yml:117 | cargo miri test --target mips-unknown-linux-gnu | Runs the test suite under Miri with strict provenance checking targeting 32-bit big-endian Linux. | `{"MIRIFLAGS": "-Zmiri-strict-provenance", "RUSTFLAGS": "-Dwarnings"}` | cargo miri test | unit | `{"tools": [{"name": "rust (miri)", "at": ".github/workflows/ci.yml:109"}], "env": [{"name": "MIRIFLAGS", "at": ".github/workflows/ci.yml:105"}, {"name": "RUSTFLAGS", "at": ".github/workflows/ci.yml:13"}]}` |  | not measured |  |  |
| prepares | semver | . | npm, install, semver | ci | dichiarato | .github/workflows/ci.yml:58 | npm install semver | Installs npm's JavaScript semver package into node_modules for the Node.js cross-check tests. |  |  |  | `{"tools": [{"name": "npm", "at": ".github/workflows/ci.yml:58"}]}` |  | not measured |  |  |
| prepares | semver | . | cargo, generate-lockfile, -Z, minimal-versions | ci | dichiarato | .github/workflows/ci.yml:72 | cargo generate-lockfile -Z minimal-versions | Generates a Cargo.lock resolved to the minimal declared versions of all dependencies. |  |  |  | `{"tools": [{"name": "rust (nightly)", "at": ".github/workflows/ci.yml:71"}]}` |  | not measured |  |  |
| builds | semver | . | cargo, check, --no-default-features | ci | dichiarato | .github/workflows/ci.yml:39 | cargo check --no-default-features | Type-checks semver in no_std mode without the default std feature across all matrix Rust versions. | `{"RUSTFLAGS": "-Dwarnings"}` |  |  | `{"tools": [{"name": "rust", "at": ".github/workflows/ci.yml:31"}], "env": [{"name": "RUSTFLAGS", "at": ".github/workflows/ci.yml:13"}]}` | On nightly, .github/workflows/ci.yml:35 appends -Zrandomize-layout to RUSTFLAGS. | not measured |  |  |
| builds | semver | . | cargo, check, --features, serde | ci | dichiarato | .github/workflows/ci.yml:40 | cargo check --features serde | Type-checks semver with default std and optional serde (serde_core) features enabled across all matrix Rust versions. | `{"RUSTFLAGS": "-Dwarnings"}` |  |  | `{"tools": [{"name": "rust", "at": ".github/workflows/ci.yml:31"}], "env": [{"name": "RUSTFLAGS", "at": ".github/workflows/ci.yml:13"}]}` | On nightly, .github/workflows/ci.yml:35 appends -Zrandomize-layout to RUSTFLAGS. | not measured |  |  |
| builds | semver | . | cargo, check, --no-default-features, --features, serde | ci | dichiarato | .github/workflows/ci.yml:41 | cargo check --no-default-features --features serde | Type-checks semver in no_std mode with the optional serde feature enabled across all matrix Rust versions. | `{"RUSTFLAGS": "-Dwarnings"}` |  |  | `{"tools": [{"name": "rust", "at": ".github/workflows/ci.yml:31"}], "env": [{"name": "RUSTFLAGS", "at": ".github/workflows/ci.yml:13"}]}` | On nightly, .github/workflows/ci.yml:35 appends -Zrandomize-layout to RUSTFLAGS. | not measured |  |  |
| builds | semver | . | cargo, check, --locked, --features, serde | ci | dichiarato | .github/workflows/ci.yml:73 | cargo check --locked --features serde | Type-checks semver with serde enabled against the minimal-versions Cargo.lock. | `{"RUSTFLAGS": "-Dwarnings"}` |  |  | `{"tools": [{"name": "rust (nightly)", "at": ".github/workflows/ci.yml:71"}], "commands": [{"name": "cargo generate-lockfile -Z minimal-versions", "at": ".github/workflows/ci.yml:72"}], "env": [{"name": "RUSTFLAGS", "at": ".github/workflows/ci.yml:13"}]}` |  | not measured | `[{"root": ".", "argv": ["cargo", "generate-lockfile", "-Z", "minimal-versions"], "declared_in": ".github/workflows/ci.yml:72"}]` |  |
| builds | semver | . | cargo, docs-rs | ci | dichiarato | .github/workflows/ci.yml:87 | cargo docs-rs | Builds the API documentation using [package.metadata.docs.rs] settings and denies rustdoc warnings. | `{"RUSTDOCFLAGS": "-Dwarnings", "RUSTFLAGS": "-Dwarnings"}` |  |  | `{"tools": [{"name": "rust (nightly)", "at": ".github/workflows/ci.yml:85"}, {"name": "cargo-docs-rs", "at": ".github/workflows/ci.yml:86"}], "env": [{"name": "RUSTDOCFLAGS", "at": ".github/workflows/ci.yml:82"}, {"name": "RUSTFLAGS", "at": ".github/workflows/ci.yml:13"}]}` |  | not measured |  | Cargo.toml:33 |
| builds | semver-fuzz | . | cargo, fuzz, check | ci | dichiarato | .github/workflows/ci.yml:129 | cargo fuzz check | Checks compilation of all three libfuzzer-sys binaries in fuzz/ using cargo-fuzz. | `{"RUSTFLAGS": "-Dwarnings"}` |  |  | `{"tools": [{"name": "rust (nightly)", "at": ".github/workflows/ci.yml:127"}, {"name": "cargo-fuzz", "at": ".github/workflows/ci.yml:128"}], "env": [{"name": "RUSTFLAGS", "at": ".github/workflows/ci.yml:13"}]}` |  | not measured |  | fuzz/Cargo.toml:9 |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RUSTC | Path to the rustc compiler supplied automatically by Cargo and queried by build.rs to detect Rust 1.80+. | no | semver | builds, tests | build.rs:18 | no | rustc >= 1.80 check-cfg emission for cfg(test_node_semver) |  |  |
| RUSTFLAGS | Compiler flags passed to rustc; CI sets -Dwarnings globally, appends -Zrandomize-layout on nightly, and prepends --cfg test_node_semver in the Node job. | no | semver, semver-fuzz | tests, builds | .github/workflows/ci.yml:35, .github/workflows/ci.yml:61 | no | warning denial, nightly layout randomization, and cfg(test_node_semver) Node.js cross-check |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:13", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:35", "how": "reference"}, {"where": "ci", "at": ".github/workflows/ci.yml:61", "how": "reference"}]` |
| RUSTDOCFLAGS | Flags passed to rustdoc; CI sets -Dwarnings for the cargo docs-rs job. | no | semver | builds | .github/workflows/ci.yml:87 | no | denying rustdoc warnings during docs.rs verification |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:82", "how": "literal"}]` |
| MIRIFLAGS | Flags passed to Miri; CI sets -Zmiri-strict-provenance for all four target test runs. | no | semver | tests | .github/workflows/ci.yml:111, .github/workflows/ci.yml:113, .github/workflows/ci.yml:115, .github/workflows/ci.yml:117 | no | strict pointer provenance checking under Miri |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:105", "how": "literal"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| README.md, LICENSE-APACHE, LICENSE-MIT, .gitignore, and fuzz/.gitignore have no node of their own. | Documentation, dual-license texts, and Git ignore rules rather than executable parts of the system. |
| .github/FUNDING.yml has no node of its own. | It belongs to Repository automation and only declares the GitHub Sponsors handle (dtolnay). |
| Rust Playground ([package.metadata.playground], Cargo.toml:44) and doc.rust-lang.org (--extern-html-root-url, Cargo.toml:39-41) are not nodes. | Static Cargo metadata for third-party playground feature selection and generated rustdoc hyperlinks; no code invokes them. |
| The gating rules of Pre-CI reusable workflow are not visible in this checkout. | dtolnay/.github/.github/workflows/pre_ci.yml@master lives in an external repository. |
| The toolchain and binary-install actions (dtolnay/rust-toolchain and dtolnay/install) are not separate nodes. | They are GitHub Actions invoked inside Github Actions jobs to provision rustc, clippy, miri, cargo-docs-rs, cargo-fuzz, and cargo-outdated from outside this repository. |
| The Serde integration (src/serde.rs) has no runtime test caller in tests/. | CI compile-checks --features serde, --no-default-features --features serde, and --locked --features serde, and builds docs with serde enabled, but no integration test exercises Serialize or Deserialize at runtime. |
| Public Rust library API calls use entry kind 'comando'. | Daodan's closed ENTRY_KINDS list has no library-function-call kind; 'comando' is the closest representation for downstream crate invocations. |

### Of the graph

| what | class |
| --- | --- |
| Cargo.toml:21 renames the optional dependency serde_core to serde (serde = { package = "serde_core", ... }); reading the TOML key without the package field misidentifies the dependency name | renamed_dependency |
| Cargo.toml:23-24 declares [target.'cfg(any())'.dependencies] serde = ...; cfg(any()) is never true, so this dependency never builds and only exposes serde in the published manifest | unreachable_cfg_dependency |
| Cargo.toml:26-27 scopes dev-dependency criterion to [target.'cfg(not(miri))'.dev-dependencies] so Miri runs skip building Criterion | conditional_dependency |
| Neither . nor fuzz/ commits a Cargo.lock (.gitignore:5, fuzz/.gitignore:4), so resolved dependency versions are not fixed in the checkout | no_lockfile |
| fuzz/Cargo.toml:15 declares an empty [workspace] table, making semver-fuzz an independent Cargo workspace root rather than a workspace member of the root crate | independent_nested_workspace |
| tests/util/mod.rs is not a standalone crate; tests/test_identifier.rs:8, tests/test_version.rs:8, and tests/test_version_req.rs:10 each compile it via mod util; | shared_test_module |
| tests/node/mod.rs:1 (#![cfg(test_node_semver)]) compiles only when RUSTFLAGS carries --cfg test_node_semver, swapping semver::VersionReq in tests/test_version_req.rs:16-19 for a wrapper that shells out to node and npm's semver | conditional_test_backend |
| build.rs is project code compiled and executed by Cargo at build time (invoking $RUSTC --version to emit check-cfg for Rust >= 1.80) and is excluded from published crates (Cargo.toml:9) | build_script_execution |
| src/serde.rs (gated by feature = "serde") has no runtime test caller in tests/; CI only verifies compilation with --features serde and --no-default-features --features serde | no_caller_in_repository |
| src/identifier.rs uses unsafe pointer bit-rotation, raw alloc/dealloc, mem::transmute, and target_endian branching verified by Miri across four targets in CI | unsafe_memory_layout |
| .github/workflows/ci.yml:17 delegates CI gating to an external reusable workflow (dtolnay/.github/.github/workflows/pre_ci.yml@master) and installs tools via dtolnay/rust-toolchain and dtolnay/install outside this checkout | outside_repository |
| semver is a pure in-memory no_std+alloc library crate with no HTTP routes, UI screens, databases, queues, or runtime filesystem stores | note |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| semver | semver is not a started program | It is a Rust library crate with no binary target or network listener. | not_started |
| semver-fuzz | semver-fuzz is not a started program | Its three #![no_main] binaries are libfuzzer-sys fuzz targets (publish = false), not a standalone application or service. | not_started |
| semver-fuzz | semver-fuzz has no test targets | All three [[bin]] entries in fuzz/Cargo.toml:20,26,32 set test = false and doc = false; CI only runs cargo fuzz check. | no_tests |
| semver | no debug command for semver | No debug configuration is declared and the crate is a library with no started process. | no_debug |
| semver-fuzz | no debug command for semver-fuzz | No debug configuration is declared and the crate has no started process. | no_debug |
| semver | cargo clippy --tests --benches -- -Dclippy::all -Dclippy::pedantic (.github/workflows/ci.yml:97), cargo outdated --workspace --exit-code 1 (.github/workflows/ci.yml:140), and benchmarking benches/parse.rs (Cargo.toml:29) | Linting, dependency-freshness checking, and Criterion benchmarking are none of the five command kinds. | other_kind |
| semver-fuzz | cargo outdated --manifest-path fuzz/Cargo.toml --exit-code 1 (.github/workflows/ci.yml:141) and interactive fuzzing runs of parse_version, parse_version_req, and sort_version (fuzz/Cargo.toml:9) | Dependency-freshness checking and continuous libFuzzer runs are none of the five command kinds. | other_kind |
|  | the system has no login | semver is a pure Rust library crate with no UI, endpoints, users, or authentication. | no_login |
| semver | the pre_ci gating workflow (.github/workflows/ci.yml:17) and the dtolnay/rust-toolchain and dtolnay/install actions | They live in external GitHub repositories outside this checkout, so their internal steps and gating logic cannot be inspected here. | outside_repository |
| semver | no test command exercises the optional serde feature at runtime | CI checks compilation with --features serde and --no-default-features --features serde, and builds docs with serde enabled, but tests/ contains no serde serialization or deserialization tests. | not_established |
