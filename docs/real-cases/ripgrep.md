# ripgrep (`ripgrep`)

Written by `python tests/references/case_pages.py` from the references in `examples/ripgrep/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/BurntSushi/ripgrep |
| commit | 3e85c6c148fdce38a99ceeb9d2780dc7b03b4a4f |
| licence | Unlicense OR MIT |
| why | 10-crate Rust Cargo workspace (root package ripgrep producing the rg binary plus 9 library crates: globset, ignore, grep, grep-cli, grep-matcher, grep-pcre2, grep-printer, grep-regex, grep-searcher) and a separate nested cargo-fuzz workspace (fuzz) with custom [[bin]] path crates/core/main.rs, build.rs git-hash and Windows-manifest script, target-specific dependencies, optional PCRE2 feature, and symlink HomebrewFormula. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 30 |
| flows | 9 |
| flow steps | 56 |
| modules | 11 |
| entry points | 26 |
| routes joined to callers | 0 |
| external calls | 10 |
| stores | 6 |
| declared commands | 31 |
| proposed commands | 0 |
| environment variables | 23 |
| of which secret | 2 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ripgrep | altro |  |  |  | Line-oriented recursive regex search CLI (rg) and reusable Rust search library ecosystem (globset, ignore, grep, grep-cli, grep-matcher, grep-regex, grep-pcre2, grep-searcher, grep-printer). | . | `[{"at": "Cargo.toml:2", "has": "name = \"ripgrep\""}, {"at": "Cargo.toml:30", "has": "path = \"crates/core/main.rs\""}]` |  |  |  |  |  |
| rg CLI | applicazione |  | ripgrep | Terminal | Executable command-line application (rg) that parses flags and config, walks directories, searches files or stdin, prints matches or JSON, and generates help, man pages, and shell completions. | Cargo.toml, Cargo.lock, build.rs, .cargo, pkg, HomebrewFormula, crates/core | `[{"at": "Cargo.toml:31", "has": "name = \"rg\""}, {"at": "crates/core/main.rs:43", "has": "fn main() -> ExitCode"}]` |  |  |  |  |  |
| CLI flag and config parser | altro |  | rg CLI |  | Command-line interface parser that merges RIPGREP_CONFIG_PATH rc arguments with argv via lexopt, loads -f pattern files, and builds high-level search, walker, matcher, and printer configurations. | crates/core/flags/mod.rs, crates/core/flags/parse.rs, crates/core/flags/config.rs, crates/core/flags/defs.rs, crates/core/flags/lowargs.rs, crates/core/flags/hiargs.rs | `[{"at": "crates/core/flags/parse.rs:49", "has": "pub(crate) fn parse() -> ParseResult<HiArgs>"}, {"at": "crates/core/flags/hiargs.rs:117", "has": "pub(crate) fn from_low_args(mut low: LowArgs)"}]` |  |  |  |  |  |
| Search orchestrator | altro |  | rg CLI |  | Core runtime dispatcher for single-threaded and parallel search, file listing, type listing, stdin reading, decompression/preprocessor delegation, and summary statistics. | crates/core/main.rs, crates/core/search.rs, crates/core/haystack.rs, crates/core/logger.rs, crates/core/messages.rs | `[{"at": "crates/core/main.rs:77", "has": "fn run(result: crate::flags::ParseResult<HiArgs>)"}, {"at": "crates/core/search.rs:245", "has": "pub(crate) fn search("}]` |  |  |  |  |  |
| Help, man page and completion generator | altro |  | rg CLI |  | Generates short and long --help text, --version / --pcre2-version banners, roff man pages, and shell completion scripts for bash, zsh, fish, nushell, and PowerShell. | crates/core/flags/doc, crates/core/flags/complete | `[{"at": "crates/core/main.rs:367", "has": "fn generate(mode: crate::flags::GenerateMode)"}, {"at": "crates/core/flags/doc/man.rs:27", "has": "pub(crate) fn generate() -> String"}]` |  |  |  |  |  |
| Build script and packaging | altro |  | rg CLI |  | Cargo build script injecting git revision hash and Windows MSVC long-path/UTF-8 manifest, static CRT linker config, Homebrew formula, and Debian packaging metadata. | build.rs, .cargo/config.toml, pkg, HomebrewFormula | `[{"at": "build.rs:1", "has": "fn main()"}, {"at": "pkg/windows/Manifest.xml:25", "has": "<ws2:longPathAware>true</ws2:longPathAware>"}]` |  |  |  |  |  |
| Directory walker and ignore engine | altro |  | ripgrep |  | Recursive single-threaded and parallel directory traversal with gitignore, .ignore, .rgignore, file-type, and glob filtering. | crates/ignore, crates/globset | `[{"at": "crates/ignore/Cargo.toml:2", "has": "name = \"ignore\""}, {"at": "crates/globset/Cargo.toml:2", "has": "name = \"globset\""}]` |  |  |  |  |  |
| Ignore and directory walker | altro |  | Directory walker and ignore engine |  | Workspace crate ignore implementing parallel work-stealing directory walks, hierarchical .gitignore/.ignore/.rgignore/.git/info/exclude matching, global git config parsing, and file type filters. | crates/ignore | `[{"at": "crates/ignore/src/walk.rs:510", "has": "pub struct WalkBuilder"}, {"at": "crates/ignore/src/dir.rs:454", "has": "\".gitignore\""}]` |  |  |  |  |  |
| Glob matcher | altro |  | Directory walker and ignore engine |  | Workspace crate globset compiling sets of shell-style globs into fast regex and literal matchers for ignore rules, overrides, file types, and decompression globs. | crates/globset | `[{"at": "crates/globset/src/lib.rs:320", "has": "pub struct GlobSet"}, {"at": "crates/globset/src/lib.rs:597", "has": "pub struct GlobSetBuilder"}]` |  |  |  |  |  |
| Grep search library | altro |  | ripgrep |  | Composable Rust library suite providing pattern matching traits, Rust regex and optional PCRE2 engines, line-oriented file/stream searching, output printers, and CLI process helpers. | crates/grep, crates/cli, crates/matcher, crates/regex, crates/pcre2, crates/searcher, crates/printer | `[{"at": "crates/grep/Cargo.toml:2", "has": "name = \"grep\""}, {"at": "crates/grep/src/lib.rs:15", "has": "pub extern crate grep_cli as cli;"}]` |  |  |  |  |  |
| Grep facade | altro |  | Grep search library |  | High-level re-export crate exposing grep-cli, grep-matcher, grep-regex, optional grep-pcre2, grep-searcher, and grep-printer under a single namespace. | crates/grep | `[{"at": "crates/grep/src/lib.rs:15", "has": "pub extern crate grep_cli as cli;"}, {"at": "crates/grep/src/lib.rs:21", "has": "pub extern crate grep_searcher as searcher;"}]` |  |  |  |  |  |
| Matcher abstraction | altro |  | Grep search library |  | Workspace crate grep-matcher defining the Matcher and Captures traits and replacement string interpolation shared by regex engines, searcher, and printer. | crates/matcher | `[{"at": "crates/matcher/src/lib.rs:546", "has": "pub trait Matcher"}, {"at": "crates/matcher/src/lib.rs:379", "has": "pub trait Captures"}]` |  |  |  |  |  |
| Rust regex engine | altro |  | Grep search library |  | Workspace crate grep-regex implementing Matcher over regex-automata with literal extraction, line-terminator handling, and multi-line support. | crates/regex | `[{"at": "crates/regex/src/matcher.rs:24", "has": "pub struct RegexMatcherBuilder"}, {"at": "crates/regex/src/matcher.rs:367", "has": "pub struct RegexMatcher"}]` |  |  |  |  |  |
| PCRE2 regex engine | altro |  | Grep search library |  | Optional workspace crate grep-pcre2 implementing Matcher via PCRE2 for look-around assertions, backreferences, and JIT compilation. | crates/pcre2 | `[{"at": "crates/pcre2/src/matcher.rs:12", "has": "pub struct RegexMatcherBuilder"}, {"at": "crates/pcre2/src/matcher.rs:302", "has": "pub struct RegexMatcher"}]` |  |  |  |  |  |
| Line searcher | altro |  | Grep search library |  | Workspace crate grep-searcher performing line-oriented and multi-line searching over memory-mapped files, buffered readers, and slices with encoding transcoding and binary detection. | crates/searcher | `[{"at": "crates/searcher/src/searcher/mod.rs:612", "has": "pub struct Searcher"}, {"at": "crates/searcher/src/searcher/mod.rs:658", "has": "pub fn search_path"}]` |  |  |  |  |  |
| Result printer | altro |  | Grep search library |  | Workspace crate grep-printer implementing Sink for standard human/colored output with terminal hyperlinks, JSON event streams, and summary/count reports. | crates/printer | `[{"at": "crates/printer/src/standard.rs:488", "has": "pub struct Standard<W>"}, {"at": "crates/printer/src/json.rs:488", "has": "pub struct JSON<W>"}]` |  |  |  |  |  |
| CLI I/O and process helpers | altro |  | Grep search library |  | Workspace crate grep-cli handling PATH binary resolution, streaming child-process decompression and preprocessing, pattern-file loading, platform hostname lookup, and colorized stdout writers. | crates/cli | `[{"at": "crates/cli/src/decompress.rs:223", "has": "pub struct DecompressionReaderBuilder"}, {"at": "crates/cli/src/process.rs:171", "has": "pub struct CommandReader"}]` |  |  |  |  |  |
| Test, benchmark and fuzz suites | altro |  | ripgrep |  | End-to-end integration test suite for rg (including compressed binary test fixtures), standalone cargo-fuzz target for globset, and Python benchmark comparison suite. | tests, fuzz, benchsuite | `[{"at": "tests/tests.rs:14", "has": "mod feature;"}, {"at": "fuzz/fuzz_targets/fuzz_glob.rs:7", "has": "libfuzzer_sys::fuzz_target!"}]` |  |  |  |  |  |
| CI and release automation | altro |  | ripgrep |  | GitHub Actions workflows and helper scripts for cross-platform CI testing, zsh completion verification, release tarball/zip/deb packaging, crates.io publishing, and cookbook example copying. | .github/workflows, ci, scripts | `[{"at": ".github/workflows/ci.yml:1", "has": "name: ci"}, {"at": ".github/workflows/release.yml:1", "has": "name: release"}]` |  |  |  |  |  |
| User | attore | external |  |  | Developer or terminal user invoking rg to search files, inspect file lists, or generate documentation and shell completions. |  | `[{"at": "crates/core/flags/parse.rs:72", "has": "std::env::args_os().skip(1)"}]` | crates/core/main.rs:43, README.md:464 |  |  |  |  |
| Maintainer | attore | external |  |  | Project maintainer building releases, pushing semver tags, dispatching crates.io publications, and updating Homebrew checksums. |  | `[{"at": ".github/workflows/release.yml:8", "has": "workflow_dispatch:"}]` | RELEASE-CHECKLIST.md:1, .github/workflows/publish.yml:3 |  |  |  |  |
| Terminal | dispositivo | external |  |  | Local terminal or shell environment on Linux, macOS, or Windows providing argv, stdin, stdout, stderr, TTY detection, and ANSI color/hyperlink rendering. |  | `[{"at": "crates/core/flags/hiargs.rs:159", "has": "is_terminal_stdout"}, {"at": "crates/cli/src/wtr.rs:23", "has": "pub fn stdout(color_choice: termcolor::ColorChoice)"}]` | crates/core/flags/hiargs.rs:159, crates/cli/src/wtr.rs:23 |  |  |  |  |
| Target files and directories | filesystem | external |  |  | Local files and directory trees traversed and searched by ripgrep. |  | `[{"at": "crates/core/flags/hiargs.rs:897", "has": "ignore::WalkBuilder::new"}, {"at": "crates/searcher/src/searcher/mod.rs:658", "has": "pub fn search_path"}]` | crates/core/flags/hiargs.rs:897, crates/searcher/src/searcher/mod.rs:658 |  |  |  |  |
| Ignore and git config files | filesystem | external |  |  | Local .gitignore, .ignore, .rgignore, .git/info/exclude, global/system git config files, and custom --ignore-file files read to filter traversal. |  | `[{"at": "crates/ignore/src/dir.rs:440", "has": "\".ignore\""}, {"at": "crates/ignore/src/gitignore.rs:663", "has": "GIT_CONFIG_GLOBAL"}]` | crates/ignore/src/dir.rs:454, crates/ignore/src/gitignore.rs:663 |  |  |  |  |
| Ripgrep config and pattern files | filesystem | external |  |  | User configuration file pointed to by RIPGREP_CONFIG_PATH and pattern files passed via -f/--file. |  | `[{"at": "crates/core/flags/config.rs:17", "has": "RIPGREP_CONFIG_PATH"}, {"at": "crates/cli/src/pattern.rs:84", "has": "std::fs::File::open(path)"}]` | crates/core/flags/config.rs:17, crates/cli/src/pattern.rs:84 |  |  |  |  |
| External decompression and preprocessor tools | altro | external |  |  | Host CLI utilities (gzip, bzip2, xz, lz4, brotli, zstd, uncompress, user --pre binary, and --hostname-bin) spawned as child processes when requested. |  | `[{"at": "crates/cli/src/decompress.rs:597", "has": "ARGS_GZIP"}, {"at": "crates/core/search.rs:305", "has": "std::process::Command::new(bin)"}]` | crates/cli/src/decompress.rs:597, crates/core/search.rs:305, crates/core/flags/hiargs.rs:1515 | provider | out-of-process decompression, file preprocessing, and custom hostname lookup | local subprocess spawn with piped stdout and stderr |  |
| Local Git CLI | altro | external |  |  | Local git executable invoked during Cargo compilation to embed the short HEAD revision hash into rg --version. |  | `[{"at": "build.rs:37", "has": "Command::new(\"git\").args(args).output()"}]` | build.rs:37 | provider | build-time commit hash retrieval | subprocess invocation of git rev-parse from build.rs |  |
| Github Actions | servizio o API | external |  |  | GitHub Actions runners executing Linux, macOS, Windows, cross-compiled, wasm, rustfmt, rustdoc, benchmark, fuzz, release, and crates.io publish jobs. |  | `[{"at": ".github/workflows/ci.yml:8", "has": "cron: '00 01 * * *'"}, {"at": ".github/workflows/release.yml:7", "has": "[0-9]+.[0-9]+.[0-9]+"}]` | .github/workflows/ci.yml:1, .github/workflows/release.yml:1, .github/workflows/publish.yml:1 | provider | continuous integration, cross-platform release builds, and crate publishing | hosted CI workflows triggered on push, pull request, schedule, tags, and manual dispatch | github.actions |
| GitHub Releases | servizio o API | external |  |  | GitHub Releases hosting prebuilt cross-platform rg archives, Debian packages, build provenance attestations, and SHA256 checksums. |  | `[{"at": ".github/workflows/release.yml:48", "has": "gh release create $VERSION"}, {"at": ".github/workflows/release.yml:303", "has": "gh release upload"}]` | .github/workflows/release.yml:48, .github/workflows/release.yml:303, pkg/brew/ripgrep-bin.rb:7 | provider | release archive, checksum, and Debian package hosting | gh CLI release creation and asset upload plus curl checksum verification | github |
| crates.io | servizio o API | external |  |  | Official Rust package registry receiving published versions of globset, ignore, grep-*, grep, and ripgrep. |  | `[{"at": ".github/workflows/publish.yml:14", "has": "rust-lang/crates-io-auth-action@v1"}, {"at": ".github/workflows/publish.yml:19", "has": "cargo publish -p $crate"}]` | .github/workflows/publish.yml:14, .github/workflows/publish.yml:19 | provider | Rust crate registry for publishing ripgrep and workspace libraries | OIDC trusted publishing via rust-lang/crates-io-auth-action and cargo publish | crates-io |

## 4. Flows

### Search files with regex

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, CLI flag and config parser, Ripgrep config and pattern files, Search orchestrator, Ignore and directory walker, Ignore and git config files, Glob matcher, Target files and directories, Grep facade, Rust regex engine, Line searcher, Matcher abstraction, Result printer, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI flag and config parser | User invokes rg with pattern and optional paths or flags |

**Effects**

| node | what |
| --- | --- |
| Terminal | Matched lines, context, counts, or JSON records written to stdout with exit code 0, 1, or 2 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | CLI flag and config parser | command-line flags, regex pattern, and target paths | attiva | crates/core/main.rs:44 | match run(flags::parse()) |
| 2 | Ripgrep config and pattern files | CLI flag and config parser | default CLI flags from RIPGREP_CONFIG_PATH and line-separated patterns from -f files | legge | crates/core/flags/config.rs:17 | std::env::var_os("RIPGREP_CONFIG_PATH") |
| 3 | CLI flag and config parser | Search orchestrator | validated HiArgs configuration and SearchMode | chiama | crates/core/main.rs:87 | search(&args, mode) |
| 4 | Search orchestrator | Ignore and directory walker | root paths, thread count, file-type rules, and ignore options | chiama | crates/core/main.rs:179 | args.walk_builder()?.build_parallel() |
| 5 | Ignore and git config files | Ignore and directory walker | ignore rules from .gitignore, .ignore, .rgignore, .git/info/exclude, and global git config | legge | crates/ignore/src/dir.rs:454 | ".gitignore" |
| 6 | Ignore and directory walker | Glob matcher | glob patterns compiled for ignore files, overrides, and file-type filters | chiama | crates/ignore/src/gitignore.rs:384 | builder: GlobSetBuilder::new(), |
| 7 | Target files and directories | Ignore and directory walker | directory entries and file metadata | legge | crates/ignore/src/walk.rs:723 | pub fn build_parallel(&self) |
| 8 | Search orchestrator | Grep facade | builder calls for matcher, searcher, and printer via grep crate re-exports | chiama | crates/core/flags/hiargs.rs:480 | grep::regex::RegexMatcherBuilder::new() |
| 9 | Grep facade | Rust regex engine | pattern string and regex configuration options | chiama | crates/grep/src/lib.rs:20 | pub extern crate grep_regex as regex; |
| 10 | Search orchestrator | Line searcher | file path, compiled matcher, and printer sink | chiama | crates/core/search.rs:414 | fn search_path<M: Matcher, W: WriteColor> |
| 11 | Target files and directories | Line searcher | raw file bytes via memory map or buffered file read | legge | crates/searcher/src/searcher/mod.rs:658 | pub fn search_path |
| 12 | Line searcher | Matcher abstraction | byte slices tested through the Matcher trait | chiama | crates/matcher/src/lib.rs:546 | pub trait Matcher |
| 13 | Line searcher | Result printer | matched lines, context lines, byte offsets, and search stats via Sink | chiama | crates/printer/src/standard.rs:772 | Sink for StandardSink |
| 14 | Result printer | Terminal | formatted, colored, hyperlinked, or JSON-encoded match output on stdout | scrive | crates/core/flags/hiargs.rs:351 | termcolor::BufferWriter::stdout |

### Search with PCRE2 engine

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, CLI flag and config parser, Grep facade, PCRE2 regex engine, Matcher abstraction, Search orchestrator, Line searcher, Target files and directories, Result printer, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI flag and config parser | User runs rg with -P/--pcre2 or --engine=auto when pattern requires PCRE2 |

**Effects**

| node | what |
| --- | --- |
| Terminal | PCRE2-matched lines printed to stdout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | CLI flag and config parser | PCRE2 engine flag and regex pattern with look-around or backreferences | attiva | crates/core/flags/hiargs.rs:394 | EngineChoice::PCRE2 => Ok(self.matcher_pcre2()?) |
| 2 | CLI flag and config parser | Grep facade | PCRE2 matcher construction request | chiama | crates/core/flags/hiargs.rs:432 | grep::pcre2::RegexMatcherBuilder::new() |
| 3 | Grep facade | PCRE2 regex engine | pattern, UTF, JIT, and case options | chiama | crates/grep/src/lib.rs:18 | pub extern crate grep_pcre2 as pcre2; |
| 4 | PCRE2 regex engine | Matcher abstraction | PCRE2-backed Matcher trait implementation | chiama | crates/pcre2/src/matcher.rs:302 | pub struct RegexMatcher |
| 5 | CLI flag and config parser | Search orchestrator | PatternMatcher::PCRE2 wrapped in SearchWorker | chiama | crates/core/flags/hiargs.rs:465 | Ok(PatternMatcher::PCRE2(m)) |
| 6 | Search orchestrator | Line searcher | PCRE2 matcher and target file path | chiama | crates/core/search.rs:376 | fn search_path(&mut self, path: &Path) |
| 7 | Target files and directories | Line searcher | file contents read for PCRE2 matching | legge | crates/searcher/src/searcher/mod.rs:658 | pub fn search_path |
| 8 | Line searcher | Result printer | matched lines and spans | chiama | crates/printer/src/standard.rs:488 | pub struct Standard<W> |
| 9 | Result printer | Terminal | formatted search results written to stdout | scrive | crates/core/flags/hiargs.rs:853 | pub(crate) fn stdout(&self) |

### Search compressed or preprocessed files

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, CLI flag and config parser, Search orchestrator, CLI I/O and process helpers, Target files and directories, External decompression and preprocessor tools, Line searcher, Result printer, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI flag and config parser | User runs rg with -z/--search-zip or --pre <command> |

**Effects**

| node | what |
| --- | --- |
| Terminal | Matches from decompressed or preprocessed output printed to stdout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | CLI flag and config parser | -z/--search-zip or --pre binary and glob flags | attiva | crates/core/flags/hiargs.rs:723 | .preprocessor(self.pre.clone())? |
| 2 | CLI flag and config parser | Search orchestrator | SearchWorker configured with DecompressionReaderBuilder or preprocessor binary | chiama | crates/core/search.rs:73 | grep::cli::DecompressionReaderBuilder::new() |
| 3 | Search orchestrator | CLI I/O and process helpers | target file path for glob/magic-header decompression or CommandReader creation | chiama | crates/core/search.rs:335 | decomp_builder.build(path)? |
| 4 | Target files and directories | CLI I/O and process helpers | compressed file header bytes or input file handle | legge | crates/cli/src/decompress.rs:289 | let mut file = File::open(path)?; |
| 5 | CLI I/O and process helpers | External decompression and preprocessor tools | spawned decompressor (gzip, bzip2, xz, lz4, brotli, zstd, uncompress) or --pre command | chiama | crates/cli/src/decompress.rs:189 | Command::new(&decomp_cmd.bin) |
| 6 | External decompression and preprocessor tools | Line searcher | streaming decompressed or preprocessed stdout byte stream via CommandReader | trasferisce | crates/core/search.rs:336 | self.search_reader(path, &mut rdr) |
| 7 | Line searcher | Result printer | matched lines from decoded stream | chiama | crates/searcher/src/searcher/mod.rs:756 | pub fn search_reader |
| 8 | Result printer | Terminal | formatted matches written to stdout | scrive | crates/cli/src/wtr.rs:23 | pub fn stdout(color_choice: termcolor::ColorChoice) |

### Search standard input

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Terminal, Search orchestrator, Line searcher, Result printer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal | User pipes data to rg on standard input or passes explicit '-' path |

**Effects**

| node | what |
| --- | --- |
| Terminal | Matched lines from stdin written to stdout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Terminal | piped text stream into rg stdin | attiva | crates/core/haystack.rs:117 | pub(crate) fn is_stdin(&self) -> bool |
| 2 | Terminal | Search orchestrator | standard input byte stream | legge | crates/core/search.rs:259 | io::stdin().lock() |
| 3 | Search orchestrator | Line searcher | stdin reader and pattern matcher | chiama | crates/core/search.rs:450 | fn search_reader<M: Matcher, R: io::Read, W: WriteColor> |
| 4 | Line searcher | Result printer | matched stdin lines and context | chiama | crates/searcher/src/searcher/mod.rs:756 | pub fn search_reader |
| 5 | Result printer | Terminal | formatted or JSON search output written to stdout | scrive | crates/core/flags/hiargs.rs:618 | grep::printer::JSONBuilder::new() |

### List searchable files and file types

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, CLI flag and config parser, Search orchestrator, Ignore and directory walker, Ignore and git config files, Target files and directories, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI flag and config parser | User runs rg --files or rg --type-list |

**Effects**

| node | what |
| --- | --- |
| Terminal | Filtered file paths or built-in/custom file type glob definitions written to stdout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | CLI flag and config parser | --files or --type-list flag with optional filter overrides | attiva | crates/core/main.rs:89 | Mode::Files |
| 2 | CLI flag and config parser | Search orchestrator | Mode::Files or Mode::Types dispatch | chiama | crates/core/main.rs:91 | Mode::Types => return types(&args) |
| 3 | Search orchestrator | Ignore and directory walker | directory traversal or type definition query | chiama | crates/core/main.rs:307 | args.walk_builder()?.build_parallel() |
| 4 | Ignore and git config files | Ignore and directory walker | ignore rules filtering candidate file paths | legge | crates/core/flags/hiargs.rs:927 | builder.add_custom_ignore_filename(".rgignore") |
| 5 | Target files and directories | Ignore and directory walker | unignored file paths | legge | crates/ignore/src/walk.rs:615 | pub fn build(&self) -> Walk |
| 6 | Search orchestrator | Terminal | file paths or file type definitions on stdout | scrive | crates/core/main.rs:303 | path_printer.write(haystack.path())? |

### Generate help, man page and shell completions

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, CLI flag and config parser, Help, man page and completion generator, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI flag and config parser | User runs rg -h, --help, --version, --pcre2-version, or --generate <kind> |

**Effects**

| node | what |
| --- | --- |
| Terminal | Rendered help, version banner, roff man page, or shell completion script written to stdout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | CLI flag and config parser | help, version, or --generate flag | attiva | crates/core/main.rs:82 | ParseResult::Special(mode) => return special(mode) |
| 2 | CLI flag and config parser | Help, man page and completion generator | SpecialMode or GenerateMode selection | chiama | crates/core/main.rs:92 | Mode::Generate(mode) => return generate(mode) |
| 3 | Help, man page and completion generator | Terminal | rendered documentation, version info, man page, or shell completion script | scrive | crates/core/main.rs:380 | writeln!(std::io::stdout(), "{}", output.trim_end())? |

### Embed build-time git hash and Windows manifest

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Build script and packaging, Local Git CLI, Help, man page and completion generator |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Build script and packaging | Cargo executes build.rs before compiling the rg binary |

**Effects**

| node | what |
| --- | --- |
| Help, man page and completion generator | Compiled rg binary embeds RIPGREP_BUILD_GIT_HASH and on Windows MSVC links pkg/windows/Manifest.xml |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Build script and packaging | Cargo build invocation for ripgrep | attiva | Cargo.toml:23 | build = "build.rs" |
| 2 | Build script and packaging | Local Git CLI | git rev-parse --short=10 HEAD request | chiama | build.rs:37 | Command::new("git").args(args).output() |
| 3 | Build script and packaging | Help, man page and completion generator | compile-time RIPGREP_BUILD_GIT_HASH environment variable read by version banner | scrive | build.rs:49 | println!("cargo:rustc-env=RIPGREP_BUILD_GIT_HASH={rev}") |

### Run continuous integration tests and checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, CI and release automation, rg CLI, Test, benchmark and fuzz suites |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Push to master, pull request, or daily 01:00 UTC schedule triggers ci.yml |

**Effects**

| node | what |
| --- | --- |
| Github Actions | Workspace build, unit/integration test, completion check, wasm build, rustfmt, rustdoc, benchmark, and fuzz check status reported |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CI and release automation | workflow run across OS, Rust toolchain, and cross-compilation matrix | attiva | .github/workflows/ci.yml:31 | test: |
| 2 | CI and release automation | rg CLI | workspace builds with and without pcre2, wasm build, zsh completion check, rustfmt, and rustdoc | chiama | .github/workflows/ci.yml:168 | build --verbose --workspace --features pcre2 |
| 3 | CI and release automation | Test, benchmark and fuzz suites | workspace integration tests, nightly ignore benchmark tests, and fuzz cargo check | chiama | .github/workflows/ci.yml:186 | test --verbose --workspace --features pcre2 |

### Package release archives and publish crates

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, CI and release automation, rg CLI, GitHub Releases, crates.io |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Maintainer pushes a semver tag or dispatches release.yml or publish.yml |

**Effects**

| node | what |
| --- | --- |
| GitHub Releases | Draft GitHub release populated with cross-platform archives, deb package, SHA256 sums, and attestations |
| crates.io | Workspace library crates and ripgrep published in dependency order |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | semver tag push or manual workflow dispatch | attiva | .github/workflows/release.yml:6 | tags: |
| 2 | Github Actions | CI and release automation | release build matrix, Debian package job, and crate publishing loop | attiva | .github/workflows/release.yml:57 | build-release: |
| 3 | CI and release automation | rg CLI | release-lto and deb builds plus rg --generate man and shell completions | chiama | .github/workflows/release.yml:201 | --profile release-lto --features pcre2 |
| 4 | CI and release automation | GitHub Releases | draft release creation and tar.gz, zip, deb, and sha256 asset uploads | scrive | .github/workflows/release.yml:303 | gh release upload |
| 5 | CI and release automation | crates.io | published crates via cargo publish authenticated with OIDC token | scrive | .github/workflows/publish.yml:19 | cargo publish -p $crate |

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
| cargo-crate | crates/cli | crates/cli/Cargo.toml |
| cargo-crate | crates/globset | crates/globset/Cargo.toml |
| cargo-crate | crates/grep | crates/grep/Cargo.toml |
| cargo-crate | crates/ignore | crates/ignore/Cargo.toml |
| cargo-crate | crates/matcher | crates/matcher/Cargo.toml |
| cargo-crate | crates/pcre2 | crates/pcre2/Cargo.toml |
| cargo-crate | crates/printer | crates/printer/Cargo.toml |
| cargo-crate | crates/regex | crates/regex/Cargo.toml |
| cargo-crate | crates/searcher | crates/searcher/Cargo.toml |
| cargo-crate | fuzz | fuzz/Cargo.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ripgrep | module | cli |  | yes | . | cargo | Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.96", "declared_in": "Cargo.toml:52"}]` | cargo, cargo-deb, lexopt, pcre2, rust, serde, serde_json, termcolor, tikv-jemallocator | Line-oriented search tool (the rg binary) that recursively searches directories for a regex pattern while respecting gitignore rules. |
| grep-cli | module | library |  | no | crates/cli | cargo | crates/cli/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.96", "declared_in": "Cargo.toml:52"}]` | cargo, rust, termcolor | Utilities for search-oriented command line applications (output coloring, decompression, hostname, stdin and pattern handling). |
| globset | module | library |  | no | crates/globset | cargo | crates/globset/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.88", "declared_in": "crates/globset/Cargo.toml:16"}]` | aho-corasick, cargo, regex-automata, regex-syntax, rust, serde | Cross-platform glob matching that matches a path against many globs at once. |
| grep | module | library |  | no | crates/grep | cargo | crates/grep/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.96", "declared_in": "Cargo.toml:52"}]` | cargo, pcre2, rust | Facade crate re-exporting ripgrep's search libraries (matcher, regex, pcre2, searcher, printer, cli). |
| ignore | module | library |  | no | crates/ignore | cargo | crates/ignore/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.88", "declared_in": "crates/ignore/Cargo.toml:15"}]` | cargo, crossbeam-deque, regex-automata, rust, walkdir | Fast recursive directory iterator that respects gitignore, ignore files and file type filters. |
| grep-matcher | module | library |  | no | crates/matcher | cargo | crates/matcher/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.96", "declared_in": "Cargo.toml:52"}]` | cargo, memchr, rust | Trait interface for regular expression matchers used by the search libraries. |
| grep-pcre2 | module | library |  | no | crates/pcre2 | cargo | crates/pcre2/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.96", "declared_in": "Cargo.toml:52"}]` | cargo, pcre2, rust | PCRE2 implementation of the grep-matcher interface. |
| grep-printer | module | library |  | no | crates/printer | cargo | crates/printer/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.96", "declared_in": "Cargo.toml:52"}]` | cargo, rust, serde, serde_json, termcolor | Printers of search results in standard grep-like, summary and JSON formats. |
| grep-regex | module | library |  | no | crates/regex | cargo | crates/regex/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.96", "declared_in": "Cargo.toml:52"}]` | cargo, regex-automata, regex-syntax, rust | Rust regex-based implementation of the grep-matcher interface. |
| grep-searcher | module | library |  | no | crates/searcher | cargo | crates/searcher/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.96", "declared_in": "Cargo.toml:52"}]` | cargo, encoding_rs, memchr, memmap2, rust | Line-oriented searcher that runs a matcher over files, memory maps or readers and reports matches to a sink. |
| fuzz | support | test |  | no | fuzz | cargo | fuzz/Cargo.toml | fuzz/Cargo.lock | rust |  | cargo, cargo-fuzz, libfuzzer-sys, rust | cargo-fuzz harness with a libFuzzer target exercising globset's glob parsing and matching. |

## 7. Edges between modules

| kind | from | to | declared_in | via |
| --- | --- | --- | --- | --- |
| dependency | ripgrep | grep | Cargo.toml:57 | cargo-dependency |
| dependency | ripgrep | ignore | Cargo.toml:58 | cargo-dependency |
| dependency | grep-cli | globset | crates/cli/Cargo.toml | cargo-dependency |
| dependency | grep | grep-cli | crates/grep/Cargo.toml | cargo-dependency |
| dependency | grep | grep-matcher | crates/grep/Cargo.toml | cargo-dependency |
| dependency | grep | grep-pcre2 | crates/grep/Cargo.toml | cargo-optional-dependency |
| dependency | grep | grep-printer | crates/grep/Cargo.toml | cargo-dependency |
| dependency | grep | grep-regex | crates/grep/Cargo.toml | cargo-dependency |
| dependency | grep | grep-searcher | crates/grep/Cargo.toml | cargo-dependency |
| dependency | ignore | globset | crates/ignore/Cargo.toml | cargo-dependency |
| dependency | grep-pcre2 | grep-matcher | crates/pcre2/Cargo.toml | cargo-dependency |
| dependency | grep-printer | grep-matcher | crates/printer/Cargo.toml | cargo-dependency |
| dependency | grep-printer | grep-searcher | crates/printer/Cargo.toml | cargo-dependency |
| dev-dependency | grep-printer | grep-regex | crates/printer/Cargo.toml | cargo-dev-dependency |
| dependency | grep-regex | grep-matcher | crates/regex/Cargo.toml | cargo-dependency |
| dependency | grep-searcher | grep-matcher | crates/searcher/Cargo.toml | cargo-dependency |
| dev-dependency | grep-searcher | grep-regex | crates/searcher/Cargo.toml | cargo-dev-dependency |
| dependency | fuzz | globset | fuzz/Cargo.toml:12 | cargo-dependency |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | servizio o API | .github/workflows/ci.yml:1, .github/workflows/release.yml:1, .github/workflows/publish.yml:1 | github.actions | .github/workflows/ci.yml:31, .github/workflows/release.yml:57, .github/workflows/publish.yml:5 |  |
|  | servizio o API | .github/workflows/release.yml:48, pkg/brew/ripgrep-bin.rb:7, ci/sha256-releases:14 | github | .github/workflows/release.yml:48, .github/workflows/release.yml:303, .github/workflows/release.yml:392, ci/sha256-releases:15 | https://github.com/BurntSushi/ripgrep |
|  | servizio o API | .github/workflows/publish.yml:14, .github/workflows/publish.yml:19 | crates-io | .github/workflows/publish.yml:19 |  |
| External decompression and preprocessor tools | altro | crates/cli/src/decompress.rs:597, crates/core/search.rs:305, crates/core/flags/hiargs.rs:1515 |  | crates/cli/src/decompress.rs::command, crates/cli/src/decompress.rs::command_by_magic, crates/core/search.rs::search_preprocessor, crates/core/flags/hiargs.rs::hostname |  |
| Local Git CLI | altro | build.rs:37 |  | build.rs::set_git_revision_hash |  |

## 9. Entry points

### main

| kind | module | binary | symbol | at |
| --- | --- | --- | --- | --- |
| cli | ripgrep | rg | crates/core/main.rs::main | crates/core/main.rs:43 |
| fuzzer | fuzz | fuzz_glob | fuzz/fuzz_targets/fuzz_glob.rs::fuzz_target | fuzz/fuzz_targets/fuzz_glob.rs:7 |
| example | grep | simplegrep | crates/grep/examples/simplegrep.rs::main | crates/grep/examples/simplegrep.rs:14 |
| example | ignore | walk | crates/ignore/examples/walk.rs::main | crates/ignore/examples/walk.rs:5 |
| example | grep-searcher | search-stdin | crates/searcher/examples/search-stdin.rs::main | crates/searcher/examples/search-stdin.rs:10 |

### cli_mode

| name | module | symbol | at |
| --- | --- | --- | --- |
| Mode::Search (single-threaded) | ripgrep | crates/core/main.rs::search | crates/core/main.rs:107 |
| Mode::Search (parallel) | ripgrep | crates/core/main.rs::search_parallel | crates/core/main.rs:164 |
| Mode::Files (single-threaded) | ripgrep | crates/core/main.rs::files | crates/core/main.rs:247 |
| Mode::Files (parallel) | ripgrep | crates/core/main.rs::files_parallel | crates/core/main.rs:283 |
| Mode::Types (--type-list) | ripgrep | crates/core/main.rs::types | crates/core/main.rs:341 |
| Mode::Generate (--generate man/completions) | ripgrep | crates/core/main.rs::generate | crates/core/main.rs:367 |
| SpecialMode (--help/--version/--pcre2-version) | ripgrep | crates/core/main.rs::special | crates/core/main.rs:396 |

### build_script

| module | symbol | at |
| --- | --- | --- |
| ripgrep | build.rs::main | build.rs:1 |

### scheduled

| module | what | schedule | at |
| --- | --- | --- | --- |
|  | Daily CI test run across OS, Rust toolchain, and cross-compilation matrix | 00 01 * * * | .github/workflows/ci.yml:8 |

### test

| kind | module | at |
| --- | --- | --- |
| integration | ripgrep | tests/tests.rs:11 |
| unit | ripgrep | crates/core/flags/config.rs:115 |
| integration | ripgrep | ci/test-complete:19 |
| unit | grep-cli | crates/cli/src/decompress.rs:647 |
| unit | globset | crates/globset/src/lib.rs:1172 |
| integration | ignore | crates/ignore/tests/gitignore_matched_path_or_any_parents_tests.rs:15 |
| integration | ignore | crates/ignore/tests/gitignore_skip_bom.rs:9 |
| integration | grep-matcher | crates/matcher/tests/test_matcher.rs:20 |
| unit | grep-pcre2 | crates/pcre2/src/matcher.rs:434 |
| unit | grep-printer | crates/printer/src/json.rs:941 |
| unit | grep-regex | crates/regex/src/ast.rs:18 |
| unit | grep-searcher | crates/searcher/src/lines.rs:217 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller | used_by |
| --- | --- | --- | --- |
| Local Git CLI | Runs git rev-parse --short=10 HEAD to embed RIPGREP_BUILD_GIT_HASH at compile time | build.rs:37 | build.rs::main |
| External decompression and preprocessor tools | Spawns decompression binary matched by file extension (gzip, bzip2, xz, lz4, brotli, zstd, uncompress) | crates/cli/src/decompress.rs:189 | crates/core/search.rs::search_decompress |
| External decompression and preprocessor tools | Spawns decompression binary matched by file magic header bytes | crates/cli/src/decompress.rs:212 | crates/core/search.rs::search_decompress_by_magic |
| External decompression and preprocessor tools | Spawns user-configured --pre preprocessor command with file path argument and file on stdin | crates/core/search.rs:305 | crates/core/search.rs::search_preprocessor |
| External decompression and preprocessor tools | Spawns user-configured --hostname-bin command to resolve hostname for terminal hyperlinks | crates/core/flags/hiargs.rs:1515 | crates/core/flags/hiargs.rs::hostname |
| github | Creates draft GitHub release via gh release create | .github/workflows/release.yml:48 | .github/workflows/release.yml:25 |
| github | Uploads cross-platform release archives and SHA256 checksums via gh release upload | .github/workflows/release.yml:303 | .github/workflows/release.yml:57 |
| github | Uploads Debian .deb release package and SHA256 checksum via gh release upload | .github/workflows/release.yml:392 | .github/workflows/release.yml:305 |
| github | Downloads published GitHub release tarballs via curl to compute SHA256 sums for Homebrew formula | ci/sha256-releases:15 | ci/sha256-releases:14 |
| crates-io | Publishes all 10 workspace crates in dependency order via cargo publish | .github/workflows/publish.yml:19 | .github/workflows/publish.yml:5 |

## 12. Stores

| store | kind | declared_in | node_type | reads | writes |
| --- | --- | --- | --- | --- | --- |
| target_files | Local directory trees and target files searched by rg | crates/core/flags/hiargs.rs:897, crates/searcher/src/searcher/mod.rs:658 | filesystem | crates/ignore/src/walk.rs::build, crates/ignore/src/walk.rs::build_parallel, crates/searcher/src/searcher/mod.rs::search_path, crates/cli/src/decompress.rs::build_by_magic |  |
| ripgrep_config | Line-delimited CLI arguments file pointed to by RIPGREP_CONFIG_PATH | crates/core/flags/config.rs:17 | filesystem | crates/core/flags/config.rs::args |  |
| pattern_files | Line-delimited regex pattern files passed via -f/--file | crates/cli/src/pattern.rs:84, crates/core/flags/hiargs.rs:1229 | filesystem | crates/cli/src/pattern.rs::patterns_from_path, crates/core/flags/hiargs.rs:1229 |  |
| ignore_files | Hierarchical .gitignore, .ignore, .rgignore, .git/info/exclude, and --ignore-file rule files | crates/ignore/src/dir.rs:440, crates/ignore/src/dir.rs:454, crates/core/flags/hiargs.rs:927 | filesystem | crates/ignore/src/dir.rs:440, crates/ignore/src/dir.rs:454, crates/ignore/src/dir.rs:471 |  |
| git_global_config | Global and system git config and excludes files (~/.gitconfig, /etc/gitconfig, $XDG_CONFIG_HOME/git/config, $XDG_CONFIG_HOME/git/ignore) | crates/ignore/src/gitignore.rs:663, crates/ignore/src/gitignore.rs:676, crates/ignore/src/gitignore.rs:697 | filesystem | crates/ignore/src/gitignore.rs::gitconfig_global_env_contents, crates/ignore/src/gitignore.rs::gitconfig_system_contents, crates/ignore/src/gitignore.rs::gitconfig_home_contents, crates/ignore/src/gitignore.rs::gitconfig_xdg_contents |  |
| windows_manifest | Windows application manifest XML embedded at link time on MSVC targets | build.rs:13, pkg/windows/Manifest.xml:1 | filesystem | build.rs::set_windows_exe_options |  |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| crates/core/flags/config.rs:17 | RIPGREP_CONFIG_PATH | crates/core/flags/config.rs:17 |
| crates/core/flags/hiargs.rs:1376 | RIPGREP_THREADS | crates/core/flags/hiargs.rs:1376 |
| crates/core/flags/defs.rs:727 | NO_COLOR | crates/core/flags/hiargs.rs:351, crates/cli/src/wtr.rs:23 |
| crates/core/flags/defs.rs:724 | TERM | crates/core/flags/hiargs.rs:351, crates/cli/src/wtr.rs:23 |
| crates/core/flags/hiargs.rs:1584 | WSL_DISTRO_NAME | crates/core/flags/hiargs.rs:1584 |
| crates/core/flags/hiargs.rs:1481 | PWD | crates/core/flags/hiargs.rs:1481 |
| crates/cli/src/decompress.rs:568 | PATH | crates/cli/src/decompress.rs:568 |
| crates/ignore/src/gitignore.rs:663 | GIT_CONFIG_GLOBAL | crates/ignore/src/gitignore.rs:663 |
| crates/ignore/src/gitignore.rs:676 | GIT_CONFIG_SYSTEM | crates/ignore/src/gitignore.rs:676 |
| crates/ignore/src/gitignore.rs:697 | XDG_CONFIG_HOME | crates/ignore/src/gitignore.rs:697, crates/ignore/src/gitignore.rs:711 |
| build.rs:49 | RIPGREP_BUILD_GIT_HASH | crates/core/flags/doc/version.rs:15 |
| build.rs:15 | CARGO_CFG_TARGET_OS | build.rs:15 |
| build.rs:16 | CARGO_CFG_TARGET_ENV | build.rs:16 |
| crates/core/flags/doc/version.rs:14 | CARGO_PKG_VERSION | crates/core/flags/doc/version.rs:14 |
| tests/util.rs:174 | CARGO_BIN_EXE_rg | tests/util.rs:174 |
| tests/util.rs:488 | CROSS_RUNNER | tests/util.rs:488, tests/util.rs:508 |
| .github/workflows/release.yml:76, README.md:489 | PCRE2_SYS_STATIC | .github/workflows/release.yml:76, .github/workflows/release.yml:315 |
| .github/workflows/ci.yml:48 | RUST_BACKTRACE | .github/workflows/ci.yml:48, .github/workflows/release.yml:74 |
| .github/workflows/ci.yml:252 | RUSTDOCFLAGS | .github/workflows/ci.yml:252 |
| ci/test-complete:21 | TARGET_DIR | ci/test-complete:21 |
| ci/test-complete:16 | _RG_COMPLETE_LIST_ARGS | crates/core/flags/complete/rg.zsh:29, crates/core/flags/complete/rg.zsh:371 |
| .github/workflows/publish.yml:22 | CARGO_REGISTRY_TOKEN | .github/workflows/publish.yml:22 |
| .github/workflows/release.yml:46 | GITHUB_TOKEN | .github/workflows/release.yml:46, .github/workflows/release.yml:51, .github/workflows/release.yml:299, .github/workflows/release.yml:387 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | whole_system | also_in | in_daodan | before | env | from_docs | runner | scope | targets | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  |  | . | ci/ubuntu-install-packages | ci | dichiarato | .github/workflows/ci.yml:125 | ci/ubuntu-install-packages | Install Ubuntu system packages required for full CI test and release coverage (zsh, xz-utils, lz4, musl-tools, brotli, zstd, g++). | yes | .github/workflows/release.yml:162, .github/workflows/release.yml:324 | not measured |  |  |  |  |  |  |  |
| prepares | ripgrep |  | . | rustup, target, add, wasm32-wasip1 | ci | dichiarato | .github/workflows/ci.yml:224 | rustup target add wasm32-wasip1 | Add the wasm32-wasip1 Rust compilation target for the Wasm CI build job. |  |  | not measured |  |  |  |  |  |  |  |
| prepares | ripgrep |  | . | cargo, install, cargo-deb, --version, 3.8.0 | ci | dichiarato | .github/workflows/release.yml:335 | cargo install cargo-deb --version 3.8.0 | Install cargo-deb 3.8.0 before packaging the Debian release archive. |  |  | not measured |  |  |  |  |  |  |  |
| prepares | fuzz |  | fuzz | cargo, install, cargo-fuzz | ci | dichiarato | .github/workflows/ci.yml:286 | cargo install cargo-fuzz | Install the cargo-fuzz subcommand required to run fuzz targets in fuzz/. |  | fuzz/README.md:20 | not measured |  |  |  |  |  |  |  |
| builds |  |  | . | cargo, build, --verbose, --workspace | ci | dichiarato | .github/workflows/ci.yml:165 | build --verbose --workspace | Build the ripgrep binary and all 9 workspace library crates in debug mode without PCRE2. | yes |  | not measured |  |  |  |  |  |  |  |
| builds |  |  | . | cargo, build, --verbose, --workspace, --features, pcre2 | ci | dichiarato | .github/workflows/ci.yml:168 | build --verbose --workspace --features pcre2 | Build ripgrep and all workspace crates with optional PCRE2 support enabled. | yes |  | not measured |  |  |  |  |  |  |  |
| builds | ripgrep |  | . | cargo, build, --verbose | ci | dichiarato | .github/workflows/ci.yml:226 | cargo build --verbose | Build the root ripgrep package in the CI wasm job. |  |  | not measured | `[{"root": ".", "argv": ["rustup", "target", "add", "wasm32-wasip1"], "declared_in": ".github/workflows/ci.yml:224"}]` |  |  |  |  |  |  |
| builds | ripgrep |  | . | cargo, build, --verbose, --profile, release-lto, --features, pcre2 | ci | dichiarato | .github/workflows/release.yml:201 | --profile release-lto --features pcre2 | Build the stripped fat-LTO release rg binary with statically linked PCRE2. |  |  | not measured |  | `{"PCRE2_SYS_STATIC": "1", "RUST_BACKTRACE": "1"}` |  |  |  |  |  |
| builds | ripgrep |  | . | cargo, deb, --profile, deb, --target, x86_64-unknown-linux-musl | ci | dichiarato | .github/workflows/release.yml:372 | cargo deb --profile deb --target | Build the static musl Debian .deb package containing rg, man page, and shell completions. |  |  | not measured | `[{"root": ".", "argv": ["cargo", "install", "cargo-deb", "--version", "3.8.0"], "declared_in": ".github/workflows/release.yml:335"}, {"root": ".", "argv": ["cargo", "build", "--target", "x86_64-unknown-linux-musl"], "declared_in": ".github/workflows/release.yml:345"}]` | `{"PCRE2_SYS_STATIC": "1", "RUST_BACKTRACE": "1"}` |  |  |  |  |  |
| builds | ripgrep |  | . | cargo, build, --release | project | dichiarato | README.md:463 | cargo build --release | Build an optimized release rg binary from source without PCRE2. |  |  | not measured |  |  | yes |  |  |  |  |
| builds | ripgrep |  | . | cargo, build, --release, --features, pcre2 | project | dichiarato | README.md:480 | cargo build --release --features 'pcre2' | Build an optimized release rg binary with PCRE2 support enabled. |  |  | not measured |  |  | yes |  |  |  |  |
| builds | fuzz |  | fuzz | cargo, check | ci | dichiarato | .github/workflows/ci.yml:290 | cargo check | Verify that the nested fuzz workspace and fuzz_glob target compile. |  |  | not measured | `[{"root": "fuzz", "argv": ["cargo", "install", "cargo-fuzz"], "declared_in": ".github/workflows/ci.yml:286"}]` |  |  |  |  |  |  |
| tests |  |  | . | cargo, test, --verbose, --workspace, --features, pcre2 | ci | dichiarato | .github/workflows/ci.yml:186 | test --verbose --workspace --features pcre2 | Run all unit and integration tests across the workspace with both default regex and PCRE2 engines. | yes |  | not measured |  | `{"RUST_BACKTRACE": "1"}` |  | cargo test | integration | ripgrep, grep-cli, globset, ignore, grep-matcher, grep-pcre2, grep-printer, grep-regex, grep-searcher |  |
| tests |  |  | . | cargo, test, --verbose, --workspace | ci | dichiarato | .github/workflows/ci.yml:194 | test --verbose --workspace | Run all unit and integration tests across the workspace without PCRE2 (used in cross-compilation CI builds). | yes |  | not measured |  | `{"RUST_BACKTRACE": "1"}` |  | cargo test | integration | ripgrep, grep-cli, globset, ignore, grep-matcher, grep-pcre2, grep-printer, grep-regex, grep-searcher |  |
| tests |  |  | . | cargo, test, --all | project | dichiarato | README.md:513 | cargo test --all | Run the documented full workspace test suite locally. | yes |  | not measured |  |  | yes | cargo test | integration | ripgrep, grep-cli, globset, ignore, grep-matcher, grep-pcre2, grep-printer, grep-regex, grep-searcher |  |
| tests | ripgrep |  | . | ci/test-complete | ci | dichiarato | .github/workflows/ci.yml:203 | ci/test-complete | Verify that zsh completion options in crates/core/flags/complete/rg.zsh match rg --help output. |  |  | not measured | `[{"root": ".", "argv": ["cargo", "build", "--verbose", "--workspace"], "declared_in": ".github/workflows/ci.yml:165"}]` |  |  | zsh | integration |  |  |
| tests | ripgrep |  | . | cargo, test, --bin, rg, flags::defs::tests::available_shorts, --, --nocapture | ci | dichiarato | .github/workflows/ci.yml:211 | flags::defs::tests::available_shorts | Run the rg binary unit test that prints remaining unused short CLI flags. |  |  | not measured |  |  |  | cargo test | unit |  |  |
| tests | grep-cli |  | . | cargo, test, --manifest-path, crates/cli/Cargo.toml, --lib, print_hostname, --, --nocapture | ci | dichiarato | .github/workflows/ci.yml:207 | --manifest-path crates/cli/Cargo.toml | Run the grep-cli hostname detection unit test and print the detected hostname. |  |  | not measured |  |  |  | cargo test | unit |  |  |
| tests | grep-cli |  | crates/cli | cargo, test | convention | dichiarato | crates/cli/Cargo.toml:2 | name = "grep-cli" | Run all unit tests of the grep-cli crate. |  |  | not measured |  |  |  | cargo test | unit |  | crates/cli/src/decompress.rs:647 |
| tests | globset |  | crates/globset | cargo, test | convention | dichiarato | crates/globset/Cargo.toml:2 | name = "globset" | Run all unit tests of the globset crate. |  |  | not measured |  |  |  | cargo test | unit |  | crates/globset/src/lib.rs:1172 |
| tests | ignore |  | . | cargo, +nightly, test, -p, ignore, --benches | ci | dichiarato | .github/workflows/ci.yml:266 | cargo +nightly test -p ignore --benches | Compile and test the ignore crate benchmark harness on nightly Rust. |  |  | not measured |  |  |  | cargo test | unit |  |  |
| tests | ignore |  | crates/ignore | cargo, test | convention | dichiarato | crates/ignore/Cargo.toml:2 | name = "ignore" | Run all unit and integration tests of the ignore crate. |  |  | not measured |  |  |  | cargo test | integration |  | crates/ignore/tests/gitignore_skip_bom.rs:9 |
| tests | grep-matcher |  | crates/matcher | cargo, test | convention | dichiarato | crates/matcher/Cargo.toml:2 | name = "grep-matcher" | Run all unit and integration tests of the grep-matcher crate. |  |  | not measured |  |  |  | cargo test | integration |  | crates/matcher/tests/test_matcher.rs:20 |
| tests | grep-pcre2 |  | crates/pcre2 | cargo, test | convention | dichiarato | crates/pcre2/Cargo.toml:2 | name = "grep-pcre2" | Run all unit tests of the grep-pcre2 crate. |  |  | not measured |  |  |  | cargo test | unit |  | crates/pcre2/src/matcher.rs:434 |
| tests | grep-printer |  | crates/printer | cargo, test | convention | dichiarato | crates/printer/Cargo.toml:2 | name = "grep-printer" | Run all unit tests of the grep-printer crate. |  |  | not measured |  |  |  | cargo test | unit |  | crates/printer/src/json.rs:941 |
| tests | grep-regex |  | crates/regex | cargo, test | convention | dichiarato | crates/regex/Cargo.toml:2 | name = "grep-regex" | Run all unit tests of the grep-regex crate. |  |  | not measured |  |  |  | cargo test | unit |  | crates/regex/src/ast.rs:18 |
| tests | grep-searcher |  | crates/searcher | cargo, test | convention | dichiarato | crates/searcher/Cargo.toml:2 | name = "grep-searcher" | Run all unit tests of the grep-searcher crate. |  |  | not measured |  |  |  | cargo test | unit |  | crates/searcher/src/lines.rs:217 |
| tests | fuzz |  | fuzz | cargo, fuzz, run, fuzz_glob, --, -max_total_time=5 | project | dichiarato | fuzz/README.md:46 | cargo fuzz run <target> -- -max_total_time=5 | Run the globset libFuzzer target (fuzz_glob, declared with test = false in fuzz/Cargo.toml) for a bounded 5-second fuzzing pass. |  |  | not measured | `[{"root": "fuzz", "argv": ["cargo", "install", "cargo-fuzz"], "declared_in": "fuzz/README.md:20"}]` |  | yes | cargo-fuzz | unit | globset |  |
| starts | ripgrep | rg CLI | . | ./target/release/rg, --version | project | dichiarato | README.md:464 | ./target/release/rg --version | Run the compiled release rg binary to verify version and feature availability. |  |  | not measured | `[{"root": ".", "argv": ["cargo", "build", "--release"], "declared_in": "README.md:463"}]` |  | yes |  |  |  |  |
| starts | ripgrep |  | . | cargo, run | convention | dichiarato | Cargo.toml:31 | name = "rg" | Runs the rg binary from source. |  |  | not measured |  |  |  |  |  |  |  |
| builds | grep |  | crates/grep | cargo, build | convention | dichiarato | crates/grep/Cargo.toml:2 | name = "grep" | Compiles the grep facade crate. |  |  | not measured |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RIPGREP_CONFIG_PATH | File path to a ripgrep rc file whose non-comment lines are prepended to CLI arguments unless --no-config is passed. | no | ripgrep | starts, tests | crates/core/flags/config.rs:17 | no | user default CLI arguments file |  | `[{"where": "docs", "at": "FAQ.md:458", "how": "literal"}]` |
| RIPGREP_THREADS | Default number of search threads used when -j/--threads is not explicitly specified. | no | ripgrep | starts, tests | crates/core/flags/hiargs.rs:1376 | no | default worker thread count | crates/core/flags/hiargs.rs:1367 |  |
| NO_COLOR | When set to any value, disables automatic terminal colors via the termcolor library. | no | ripgrep, grep-cli | starts | crates/core/flags/defs.rs:727, crates/core/flags/hiargs.rs:351, crates/cli/src/wtr.rs:23 | no | disable ANSI color output |  | `[{"where": "docs", "at": "crates/core/flags/defs.rs:3113", "how": "literal"}]` |
| TERM | Terminal type checked by termcolor; unset or TERM=dumb disables automatic color output. | no | ripgrep, grep-cli | starts | crates/core/flags/defs.rs:724, crates/core/flags/hiargs.rs:351, crates/cli/src/wtr.rs:23 | no | terminal color capability detection |  | `[{"where": "docs", "at": "crates/core/flags/defs.rs:3113", "how": "literal"}]` |
| WSL_DISTRO_NAME | WSL distribution name used on Unix to populate the {wslprefix} variable in terminal hyperlink formats. | no | ripgrep | starts | crates/core/flags/hiargs.rs:1584 | no | WSL hyperlink prefix expansion |  |  |
| PWD | Fallback current working directory read if std::env::current_dir fails. | no | ripgrep | starts | crates/core/flags/hiargs.rs:1481 | no | fallback current working directory | crates/core/flags/hiargs.rs:1477 |  |
| PATH | System executable search path inspected to resolve decompression, --pre, and --hostname-bin binaries safely. | no | grep-cli | starts, tests | crates/cli/src/decompress.rs:568 | no | decompressor, preprocessor, and hostname binary resolution |  |  |
| GIT_CONFIG_GLOBAL | Overrides the path to the global git configuration file checked for core.excludesfile. | no | ignore | starts, tests | crates/ignore/src/gitignore.rs:663 | no | custom global git config excludesFile lookup | crates/ignore/src/gitignore.rs:688 |  |
| GIT_CONFIG_SYSTEM | Overrides /etc/gitconfig when searching for a system-level core.excludesfile. | no | ignore | starts, tests | crates/ignore/src/gitignore.rs:676 | no | custom system git config excludesFile lookup | crates/ignore/src/gitignore.rs:679 |  |
| XDG_CONFIG_HOME | Base config directory checked for git/config and default git/ignore when resolving global gitignore rules. | no | ignore | starts, tests | crates/ignore/src/gitignore.rs:697, crates/ignore/src/gitignore.rs:711 | no | XDG global git config and ignore file location | crates/ignore/src/gitignore.rs:700 |  |
| RIPGREP_BUILD_GIT_HASH | Compile-time environment variable emitted by build.rs to include the short git revision in rg --version output. | no | ripgrep | builds, starts | crates/core/flags/doc/version.rs:15 | no | git commit revision in rg --version |  | `[{"where": "script", "at": "build.rs:49", "how": "reference"}]` |
| CARGO_CFG_TARGET_OS | Cargo build-script variable checked by build.rs to detect Windows targets. | no | ripgrep | builds | build.rs:15 | no | Windows MSVC manifest embedding |  |  |
| CARGO_CFG_TARGET_ENV | Cargo build-script variable checked by build.rs to detect MSVC targets. | no | ripgrep | builds | build.rs:16 | no | Windows MSVC manifest embedding |  |  |
| CARGO_PKG_VERSION | Package version injected by Cargo and embedded in rg version strings. | no | ripgrep | builds, starts | crates/core/flags/doc/version.rs:14 | no | version string in rg --version | crates/core/flags/doc/version.rs:14 |  |
| CARGO_BIN_EXE_rg | Path to the compiled rg binary supplied by cargo test to the integration test harness. | no | ripgrep | tests | tests/util.rs:174 | no | compiled rg binary path for integration tests | tests/util.rs:176 |  |
| CROSS_RUNNER | Detects execution under cross/QEMU in integration tests so host-dependent tests adjust behavior. | no | ripgrep | tests | tests/util.rs:488, tests/util.rs:508 | no | cross-compilation QEMU test adjustment |  |  |
| PCRE2_SYS_STATIC | Forces pcre2-sys to build and statically link PCRE2 instead of dynamically linking a system library. | no | grep-pcre2, ripgrep | builds, release | .github/workflows/release.yml:76, .github/workflows/release.yml:315 | no | static PCRE2 C library linking |  | `[{"where": "ci", "at": ".github/workflows/release.yml:76", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release.yml:315", "how": "literal"}, {"where": "docs", "at": "README.md:489", "how": "literal"}]` |
| RUST_BACKTRACE | Enables Rust panic backtraces during CI test and release builds. | no | ripgrep | tests, builds, release | .github/workflows/ci.yml:48, .github/workflows/release.yml:74 | no | Rust panic backtraces in CI |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:48", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release.yml:74", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release.yml:312", "how": "literal"}]` |
| RUSTDOCFLAGS | Passes -D warnings to rustdoc in the CI documentation check job. | no | ripgrep | builds | .github/workflows/ci.yml:252 | no | strict rustdoc warnings in CI |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:252", "how": "literal"}]` |
| TARGET_DIR | Cargo target directory located by ci/test-complete and CI workflows. | no | ripgrep | tests, builds, release | ci/test-complete:21 | no | custom Cargo target directory for zsh completion check | ci/test-complete:21 | `[{"where": "ci", "at": ".github/workflows/ci.yml:42", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release.yml:68", "how": "literal"}]` |
| _RG_COMPLETE_LIST_ARGS | Internal flag instructing crates/core/flags/complete/rg.zsh to list its _arguments specs for ci/test-complete. | no | ripgrep | tests | crates/core/flags/complete/rg.zsh:29, crates/core/flags/complete/rg.zsh:371 | no | zsh completion argument dump mode |  | `[{"where": "script", "at": "ci/test-complete:16", "how": "literal"}]` |
| CARGO_REGISTRY_TOKEN | Short-lived OIDC token minted by rust-lang/crates-io-auth-action to publish crates to crates.io. | yes |  | release | .github/workflows/publish.yml:22 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/publish.yml:22", "how": "reference"}]` |
| GITHUB_TOKEN | GitHub Actions token used by gh CLI to create draft releases and upload release archives and Debian packages. | yes |  | release | .github/workflows/release.yml:46, .github/workflows/release.yml:51, .github/workflows/release.yml:299, .github/workflows/release.yml:387 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:46", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:51", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:299", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:387", "how": "secret"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Root documentation, license, and developer configuration files (README.md, GUIDE.md, FAQ.md, CHANGELOG.md, CONTRIBUTING.md, AI_POLICY.md, RELEASE-CHECKLIST.md, COPYING, LICENSE-MIT, UNLICENSE, .gitignore, .ignore, .nvim.lua, cliff.toml, rustfmt.toml) and .github/FUNDING.yml and .github/ISSUE_TEMPLATE/ | Documentation, legal notices, changelog/formatter/editor configs, and GitHub issue/funding templates rather than runtime components. |
| NO_COLOR and TERM environment variable handling inside termcolor | ripgrep documents NO_COLOR and TERM in crates/core/flags/defs.rs:724-727, while the actual environment variable reads occur inside the external termcolor dependency rather than in ripgrep source code. |

### Of the graph

| what | class |
| --- | --- |
| routes is empty because ripgrep is a local command-line search tool and Rust library workspace with no HTTP server or web frontend. | no_http_routes |
| Standalone Python and shell scripts (benchsuite/benchsuite, scripts/copy-examples, ci/sha256-releases, ci/test-complete, ci/ubuntu-install-packages, ci/utils.sh) and Homebrew formula (pkg/brew/ripgrep-bin.rb) live outside Cargo modules. | non_module_scripts |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | ripgrep has no user login or application authentication | rg is a local command-line search tool and Rust library ecosystem with no accounts, sessions, or interactive authentication flows. | no_login |
| grep | No unit or integration tests in crates/grep | crates/grep is a thin facade crate that only re-exports grep-cli, grep-matcher, grep-pcre2, grep-printer, grep-regex, and grep-searcher plus one example binary (crates/grep/examples/simplegrep.rs). | no_tests |
| ripgrep | No debug launcher or IDE debug configuration is declared for rg | The repository contains no .vscode/launch.json or native debugger script; debugging a compiled Rust CLI requires an external debugger such as rust-gdb or rust-lldb rather than a runtime attach flag. | no_debug |
| ripgrep | Formatting, rustdoc, release publishing, release packaging, checksum, benchmark, and helper scripts outside the 5 command kinds: cargo fmt --all --check (.github/workflows/ci.yml:239), cargo doc --no-deps --document-private-items --workspace (.github/workflows/ci.yml:253), cargo publish -p $crate (.github/workflows/publish.yml:19), gh release create/upload (.github/workflows/release.yml:48,303,392), ci/sha256-releases, benchsuite/benchsuite, and scripts/copy-examples | Formatting checks, API doc generation, release publishing/upload, benchmark comparison harnesses, and documentation example extraction fall outside tests, starts, builds, prepares, and debug. | other_kind |
| fuzz | Fuzz target listing command: cargo fuzz list (fuzz/README.md:28) | Listing available libFuzzer targets is an inspection utility outside the five command kinds. | other_kind |
