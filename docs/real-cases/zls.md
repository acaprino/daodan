# ZLS (`zls`)

Written by `python tests/references/case_pages.py` from the references in `examples/zls/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/zigtools/zls |
| commit | 37a0d59803419dda5f97133cbc8fe6c68098386d |
| licence | MIT |
| why | Zig Language Server (ZLS) built with build.zig and build.zig.zon, serving JSON-RPC Language Server Protocol (LSP) requests over stdio without a GUI, featuring build-time code generation, Zig Build System Protocol integration, Nix flake packaging, and native plus WASI test suites. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 32 |
| flows | 15 |
| flow steps | 97 |
| modules | 1 |
| entry points | 47 |
| routes joined to callers | 27 |
| external calls | 23 |
| stores | 10 |
| declared commands | 14 |
| proposed commands | 2 |
| environment variables | 11 |
| of which secret | 5 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ZLS | altro |  |  |  | Zig Language Server (ZLS): a local Language Server Protocol server for Zig over stdio, with Zig build-system integration, code-generation tools, test suites, Nix packaging, and CI/release automation. | src, tests, build.zig, build.zig.zon, schema.json, flake.nix, flake.lock, deps.nix, codecov.yml, .github | `[{"at": "build.zig.zon:2", "has": ".name = .zls"}, {"at": "src/main.zig:12", "has": "ZLS - A non-official language server for Zig"}]` |  |  |  |  |  |  |
| Language server | servizio o API |  | ZLS | Developer workstation | The Zig LSP server binary and library implementing JSON-RPC document sync, static analysis, editor intelligence features, diagnostics, and Zig Build System Protocol integration. | src/main.zig, src/zls.zig, src/Server.zig, src/Config.zig, src/configuration.zig, src/BuildAssociatedConfig.zig, src/DocumentStore.zig, src/DocumentScope.zig, src/TrigramStore.zig, src/DiagnosticsCollection.zig, src/bsp.zig, src/analysis.zig, src/ast.zig, src/diff.zig, src/offsets.zig, src/snippets.zig, src/Uri.zig, src/tracy.zig, src/testing.zig, src/print_ast.zig, src/analyser, src/features | `[{"at": "build.zig:211", "has": "const exe = b.addExecutable(.{"}, {"at": "src/Server.zig:1420", "has": "pub fn loop(server: *Server)"}]` |  |  |  |  |  |  |
| Build and generation tools | altro |  | ZLS |  | Zig build graph, package manifest, Nix flake packaging, and the build-time generator producing Config.zig, schema.json, and builtin metadata. | build.zig, build.zig.zon, schema.json, src/tools, flake.nix, flake.lock, deps.nix | `[{"at": "build.zig:31", "has": "pub fn build(b: *Build) !void"}, {"at": "src/tools/config_gen.zig:972", "has": "pub fn main("}]` |  |  |  |  |  |  |
| Test suite | altro |  | ZLS |  | LSP feature, lifecycle, utility, and annotation-based semantic analysis test suites driven by zig build test and zig build test-analysis. | tests | `[{"at": "tests/tests.zig:1", "has": "comptime {"}, {"at": "tests/analysis_check.zig:28", "has": "pub fn main("}]` |  |  |  |  |  |  |
| Repository automation | altro |  | ZLS |  | GitHub Actions workflows for native and WASI CI, kcov coverage reporting, nightly/tagged release publishing, and repository templates. | .github, codecov.yml | `[{"at": ".github/workflows/main.yml:1", "has": "name: CI"}, {"at": ".github/workflows/artifacts.yml:1", "has": "name: Deploy release artifacts"}]` |  |  |  |  |  |  |
| CLI and process launcher | servizio o API |  | Language server | Developer workstation | Parses help, version, env, and logging/config flags, opens the log file, loads zls.json, initializes stdio JSON-RPC transport, and runs the server loop. | src/main.zig, src/zls.zig | `[{"at": "src/main.zig:515", "has": "pub fn main("}, {"at": "src/main.zig:559", "has": "zls.lsp.Transport.Stdio"}]` |  |  |  |  |  |  |
| LSP protocol dispatcher | servizio o API |  | Language server |  | Reads JSON-RPC frames, enforces LSP lifecycle state, syncs documents and workspaces, handles formatting and autofix save hooks, and schedules async request workers. | src/Server.zig, src/diff.zig, src/offsets.zig, src/Uri.zig, src/tracy.zig | `[{"at": "src/Server.zig:1250", "has": "const HandledRequestParams = union(enum)"}, {"at": "src/Server.zig:1460", "has": "pub fn sendRequestSync("}]` | RPC initialize, RPC initialized, RPC shutdown, RPC exit, RPC textDocument/didOpen, RPC textDocument/didChange, RPC textDocument/didSave, RPC textDocument/didClose, RPC textDocument/willSaveWaitUntil, RPC textDocument/formatting, RPC workspace/didChangeWatchedFiles, RPC workspace/didChangeWorkspaceFolders, RPC workspace/didChangeConfiguration |  |  |  |  |  |
| Configuration manager | funzionalità |  | Language server |  | Merges frontend, initialization, and workspace settings, discovers zig on PATH, queries zig env, generates cached builtin.zig, and validates filesystem paths. | src/configuration.zig, src/Config.zig, src/BuildAssociatedConfig.zig | `[{"at": "src/configuration.zig:10", "has": "pub const Manager = struct"}, {"at": "src/configuration.zig:128", "has": "pub fn resolveConfiguration("}]` |  |  |  |  |  |  |
| Document store and workspace index | funzionalità |  | Language server |  | Thread-safe in-memory store of parsed Zig/ZON ASTs, declaration scopes, trigram symbol indexes, and build.zig configurations with optional zls.build.json overrides. | src/DocumentStore.zig, src/DocumentScope.zig, src/TrigramStore.zig, store:memory/documents, store:memory/build_files, store:memory/trigram_index | `[{"at": "src/DocumentStore.zig:26", "has": "handles: Uri.ArrayHashMap(*Handle.Future)"}, {"at": "src/TrigramStore.zig:33", "has": "pub fn init("}]` |  |  |  |  |  |  |
| Build system protocol client | funzionalità |  | Language server |  | Spawns zig build --listen=- over Zig's Build System Protocol to extract package module graphs and run continuous or save-triggered Build-On-Save checks. | src/bsp.zig | `[{"at": "src/bsp.zig:59", "has": "pub fn loadBuildConfiguration("}, {"at": "src/bsp.zig:715", "has": "pub const BuildOnSave = struct"}]` |  |  |  |  |  |  |
| Diagnostics publisher | funzionalità |  | Language server |  | Aggregates parse errors, zig ast-check/AstGen/ZonGen errors, style/auto-discard hints, and Build-On-Save error bundles and publishes LSP diagnostics notifications. | src/DiagnosticsCollection.zig, src/features/diagnostics.zig, store:memory/diagnostics | `[{"at": "src/features/diagnostics.zig:21", "has": "pub fn generateDiagnostics("}, {"at": "src/DiagnosticsCollection.zig:264", "has": "pub fn publishDiagnostics("}]` |  |  |  |  |  |  |
| Semantic analysis engine | funzionalità |  | Language server |  | Resolves Zig types, containers, generics, imports, doc comments, and comptime values backed by InternPool and generated Zig builtin metadata. | src/analysis.zig, src/ast.zig, src/analyser, src/print_ast.zig, src/testing.zig, store:memory/intern_pool | `[{"at": "src/analysis.zig:48", "has": "pub fn init("}, {"at": "src/analyser/InternPool.zig:1", "has": "Based on src/InternPool.zig"}]` |  |  |  |  |  |  |
| Navigation and lookup features | servizio o API |  | Language server |  | LSP handlers for go-to definition/declaration/type-definition, hover documentation, cross-file references/highlights/rename, document outlines, and workspace symbol search. | src/features/goto.zig, src/features/references.zig, src/features/hover.zig, src/features/document_symbol.zig, src/features/workspace_symbols.zig | `[{"at": "src/features/goto.zig:21", "has": "pub fn @\"textDocument/definition\""}, {"at": "src/features/references.zig:18", "has": "pub fn @\"textDocument/rename\""}, {"at": "src/features/workspace_symbols.zig:15", "has": "pub fn @\"workspace/symbol\""}]` | RPC textDocument/definition, RPC textDocument/declaration, RPC textDocument/typeDefinition, RPC textDocument/references, RPC textDocument/documentHighlight, RPC textDocument/rename, RPC textDocument/prepareRename, RPC textDocument/hover, RPC textDocument/documentSymbol, RPC workspace/symbol |  |  |  |  |  |
| Editing assistance features | servizio o API |  | Language server |  | LSP handlers for completions with snippets, signature help, code actions and autofix edits, inlay hints, semantic token highlighting, folding ranges, and selection ranges. | src/features/completions.zig, src/features/signature_help.zig, src/features/code_actions.zig, src/features/inlay_hints.zig, src/features/semantic_tokens.zig, src/features/folding_range.zig, src/features/selection_range.zig, src/snippets.zig | `[{"at": "src/features/completions.zig:1044", "has": "pub fn @\"textDocument/completion\""}, {"at": "src/features/code_actions.zig:30", "has": "pub fn @\"textDocument/codeAction\""}, {"at": "src/features/semantic_tokens.zig:86", "has": "pub fn @\"textDocument/semanticTokens/full\""}]` | RPC textDocument/completion, RPC textDocument/signatureHelp, RPC textDocument/codeAction, RPC textDocument/inlayHint, RPC textDocument/semanticTokens/full, RPC textDocument/semanticTokens/range, RPC textDocument/foldingRange, RPC textDocument/selectionRange |  |  |  |  |  |
| Configuration and metadata generator | altro |  | Build and generation tools |  | Host executable zls_gen that generates src/Config.zig, schema.json, VS Code config definitions, and the build-time version_data.zig builtin reference module. | src/tools/config_gen.zig, src/tools/config.json, src/tools/langref.html.in, schema.json | `[{"at": "build.zig:90", "has": "const gen_exe = b.addExecutable(.{"}, {"at": "src/tools/config_gen.zig:1044", "has": "@embedFile(\"config.json\")"}]` |  |  |  |  |  |  |
| Build and packaging definitions | altro |  | Build and generation tools |  | Declares compilation targets, test steps, release archive packaging and signing, Zig package dependencies, and the Nix flake derivation. | build.zig, build.zig.zon, flake.nix, flake.lock, deps.nix | `[{"at": "build.zig:256", "has": "b.step(\"test\""}, {"at": "flake.nix:48", "has": "zls = pkgs.stdenvNoCC.mkDerivation"}]` |  |  |  |  |  |  |
| CI workflow | altro |  | Repository automation | Github Actions | Checks formatting with zig fmt and runs zig build check test across Linux, macOS, Windows, and wasm32-wasi via Wasmtime. | .github/workflows/main.yml | `[{"at": ".github/workflows/main.yml:33", "has": "zig build check test --summary all"}, {"at": ".github/workflows/main.yml:46", "has": "-Dtarget=wasm32-wasi -fwasmtime"}]` |  |  |  |  |  |  |
| Coverage workflow | altro |  | Repository automation | Github Actions | Installs kcov, runs zig build test -Dcoverage -Duse-llvm, and uploads merged coverage reports to Codecov. | .github/workflows/coverage.yml, codecov.yml | `[{"at": ".github/workflows/coverage.yml:36", "has": "zig build test -Dcoverage -Duse-llvm --summary all"}, {"at": ".github/workflows/coverage.yml:39", "has": "codecov/codecov-action"}]` |  |  |  |  |  |  |
| Release workflow | lavoro a orario |  | Repository automation | Github Actions | Nightly and tag-triggered workflow that cross-compiles and signs release archives, uploads them to Cloudflare R2, and publishes release metadata. | .github/workflows/artifacts.yml, .github/workflows/prepare_release_payload.zig | `[{"at": ".github/workflows/artifacts.yml:5", "has": "cron: \"0 0 * * *\""}, {"at": ".github/workflows/artifacts.yml:68", "has": "zig build release -Drelease-minisign"}]` |  |  |  |  |  |  |
| Developer | attore | external |  |  | The Zig programmer using ZLS through an editor or building, testing, and regenerating configuration files from the repository. |  | `[{"at": "README.md:8", "has": "provides developers with IDE"}]` |  | README.md:8, src/main.zig:14, CONTRIBUTING.md:13 |  |  |  |  |
| Developer workstation | dispositivo | external |  |  | The local Linux, macOS, Windows, or WASI host running the editor, ZLS process, local filesystem, and Zig compiler. |  | `[{"at": "build.zig:11", "has": "const release_targets"}]` |  | build.zig:11, src/main.zig:559 |  |  |  |  |
| LSP editor client | servizio o API | external |  | Developer workstation | An external LSP-capable editor (such as VS Code, Neovim, Sublime Text, or Emacs) that spawns ZLS, sends document/workspace events and queries, and displays results. |  | `[{"at": "src/Server.zig:336", "has": "Visual Studio Code"}, {"at": "src/Server.zig:1424", "has": "readJsonMessage"}]` |  | src/main.zig:559, src/Server.zig:333, src/Server.zig:1424 | piattaforma di integrazione | host code editor communicating over LSP | JSON-RPC 2.0 messages over stdin and stdout |  |
| Zig compiler toolchain | servizio o API | external |  | Developer workstation | The locally installed zig executable invoked for zig env, builtin.zig generation, zig ast-check, and zig build --listen=-. |  | `[{"at": "src/configuration.zig:540", "has": "zig_exe_path, \"env\""}, {"at": "src/bsp.zig:88", "has": "\"build\","}]` |  | src/configuration.zig:540, src/configuration.zig:272, src/features/diagnostics.zig:342, src/bsp.zig:86, src/bsp.zig:829 | provider | compiler, standard library, AST checker, and build system server | local child processes over stdin/stdout pipes and Zig Build System Protocol |  |
| User configuration file (zls.json) | filesystem | external |  | Developer workstation | Optional local, global, or --config-path JSON configuration file read when ZLS starts or executes zls env. |  | `[{"at": "src/main.zig:356", "has": "\"zls.json\""}]` |  | src/main.zig:356, src/main.zig:288 |  |  |  |  |
| Log file (zls.log) | filesystem | external |  | Developer workstation | Runtime log file created and appended under the user cache directory or --log-file. |  | `[{"at": "src/main.zig:131", "has": "\"zls.log\""}]` |  | src/main.zig:131, src/main.zig:153, src/main.zig:114 |  |  |  |  |
| Global cache directory | filesystem | external |  | Developer workstation | User cache directory (<cache>/zls) where ZLS writes generated builtin.zig output from zig build-exe --show-builtin. |  | `[{"at": "src/configuration.zig:298", "has": ".sub_path = \"builtin.zig\""}]` |  | src/main.zig:418, src/configuration.zig:298 |  |  |  |  |
| Workspace source tree | filesystem | external |  | Developer workstation | The developer's Zig project files (.zig, .zon, build.zig, optional zls.build.json) and the Zig standard library directory read from disk. |  | `[{"at": "src/DocumentStore.zig:1288", "has": "\"zls.build.json\""}, {"at": "src/DocumentStore.zig:1314", "has": "\"build.zig\""}]` |  | src/DocumentStore.zig:941, src/DocumentStore.zig:724, src/DocumentStore.zig:1288, src/DocumentStore.zig:1314 |  |  |  |  |
| Github Actions | servizio o API | external |  |  | Executes the CI, Code Coverage, and Deploy release artifacts workflows and stores release secrets. |  | `[{"at": ".github/workflows/main.yml:19", "has": "runs-on: ${{ matrix.os }}"}]` |  | .github/workflows/main.yml:1, .github/workflows/coverage.yml:1, .github/workflows/artifacts.yml:1 | provider | CI, coverage, and release runner | workflow files triggered by repository events and a daily schedule | github.actions |
| GitHub | servizio o API | external |  |  | Hosts dependency tarballs in build.zig.zon/deps.nix, release tarballs for Wasmtime/kcov/Minisign, and the Actions API queried by the release workflow. |  | `[{"at": "build.zig.zon:18", "has": "https://github.com/ziglibs/known-folders"}, {"at": ".github/workflows/artifacts.yml:28", "has": "https://api.github.com"}]` |  | build.zig.zon:18, .github/workflows/artifacts.yml:28, .github/workflows/main.yml:39, .github/workflows/coverage.yml:29 | provider | source host, workflow runs API, and package/tool archive host | HTTPS REST API and archive downloads | github |
| Codecov | servizio o API | external |  |  | Receives merged kcov coverage reports from the Coverage workflow. |  | `[{"at": ".github/workflows/coverage.yml:39", "has": "codecov/codecov-action"}]` |  | .github/workflows/coverage.yml:39, codecov.yml:1 | provider | test coverage reporting | GitHub Action upload of merged kcov coverage files | codecov |
| Cloudflare R2 | database | external |  |  | Stores published cross-compiled ZLS release tarballs, zip archives, and minisign signature files. |  | `[{"at": ".github/workflows/artifacts.yml:76", "has": "r2.cloudflarestorage.com"}]` |  | .github/workflows/artifacts.yml:76 | provider | object storage for release archives and signatures | S3-compatible recursive upload via s3cmd | cloudflare.r2 |
| Zigtools Releases API | servizio o API | external |  |  | Accepts published release version metadata, archive SHA-256 checksums, and sizes at releases.zigtools.org/v1/zls/publish. |  | `[{"at": ".github/workflows/artifacts.yml:87", "has": "https://releases.zigtools.org/v1/zls/publish"}]` |  | .github/workflows/artifacts.yml:87, .github/workflows/prepare_release_payload.zig:18 | piattaforma di integrazione | release index publishing endpoint | HTTPS POST of JSON artifact metadata with HTTP Basic authentication |  |

## 4. Flows

### Server startup and LSP handshake

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | LSP editor client, CLI and process launcher, User configuration file (zls.json), Log file (zls.log), Configuration manager, LSP protocol dispatcher, Zig compiler toolchain, Global cache directory, Workspace source tree, Document store and workspace index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | CLI and process launcher | editor starts zls executable over stdio |
| rotta | LSP protocol dispatcher | RPC initialize and initialized handshake |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | LSP editor client | advertised LSP server capabilities and dynamic registrations |
| state change | Log file (zls.log) | log file created or opened for runtime logging |
| state change | Global cache directory | builtin.zig written for @import("builtin") resolution |
| state change | Document store and workspace index | workspace Zig files preloaded into handles |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | LSP editor client | CLI and process launcher | process start with CLI options and stdio pipes | attiva | src/main.zig:515 | pub fn main( |
| 2 | CLI and process launcher | Log file (zls.log) | created or opened log file handle | scrive | src/main.zig:153 | createFile(io, log_file_path |
| 3 | User configuration file (zls.json) | CLI and process launcher | frontend JSON configuration options | legge | src/main.zig:288 | readFileAlloc(io, file_path |
| 4 | CLI and process launcher | Configuration manager | loaded frontend configuration and default cache path | chiama | src/main.zig:421 | setConfiguration2(.frontend |
| 5 | CLI and process launcher | LSP protocol dispatcher | initialized server instance entering main message loop | chiama | src/main.zig:596 | try server.loop() |
| 6 | LSP editor client | LSP protocol dispatcher | initialize request, workspaceFolders, and initialized notification | chiama | src/Server.zig:1470 | server.initializeHandler |
| 7 | LSP protocol dispatcher | LSP editor client | server capabilities, dynamic capability registrations, and workspace/configuration request | trasferisce | src/Server.zig:664 | "workspace/configuration" |
| 8 | LSP protocol dispatcher | Configuration manager | merged initializationOptions and workspace/configuration settings to resolve | chiama | src/Server.zig:962 | config_manager.resolveConfiguration |
| 9 | Configuration manager | Zig compiler toolchain | zig env and zig build-exe --show-builtin invocations | chiama | src/configuration.zig:540 | zig_exe_path, "env" |
| 10 | Configuration manager | Global cache directory | generated builtin.zig module source | scrive | src/configuration.zig:297 | writeFile(io, .{ |
| 11 | Workspace source tree | Document store and workspace index | recursive scan of workspace .zig source files | legge | src/DocumentStore.zig:941 | openDir(store.io, sub_path |
| 12 | LSP protocol dispatcher | Document store and workspace index | workspace folder URI for initial indexing | chiama | src/Server.zig:856 | loadDirectoryRecursive(uri) |

### Environment inspection command

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, CLI and process launcher, User configuration file (zls.json) |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI and process launcher | zls env CLI subcommand |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Developer | JSON environment diagnostics printed to stdout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CLI and process launcher | zls env command invocation | attiva | src/main.zig:467 | std.mem.eql(u8, arg, "env") |
| 2 | User configuration file (zls.json) | CLI and process launcher | resolved config file path and validity check | legge | src/main.zig:213 | loadConfigFromSystem |
| 3 | CLI and process launcher | Developer | JSON object with version, cache, config, and log file paths on stdout | trasferisce | src/main.zig:243 | std.json.Stringify.value(env |

### Document editing and diagnostics publication

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Developer, LSP editor client, LSP protocol dispatcher, Document store and workspace index, Diagnostics publisher, Editing assistance features, Zig compiler toolchain, Semantic analysis engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | LSP protocol dispatcher | RPC textDocument/didOpen and textDocument/didChange |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Document store and workspace index | LSP-synced document AST and imports updated |
| shown value | LSP editor client | diagnostics squiggles and messages published for the document |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | LSP editor client | open or edit Zig/ZON buffer | attiva | src/Server.zig:1118 | fn openDocumentHandler( |
| 2 | LSP editor client | LSP protocol dispatcher | textDocument/didOpen or textDocument/didChange notification | chiama | src/Server.zig:1508 | server.openDocumentHandler |
| 3 | LSP protocol dispatcher | Document store and workspace index | updated buffer text parsed into AST handle | scrive | src/Server.zig:1156 | refreshLspSyncedDocument |
| 4 | LSP protocol dispatcher | Diagnostics publisher | async diagnostic generation request for handle | chiama | src/Server.zig:321 | diagnostics_gen.generateDiagnostics |
| 5 | Document store and workspace index | Diagnostics publisher | parsed AST, source text, and parse errors | legge | src/features/diagnostics.zig:30 | handle.tree.errors.len == 0 |
| 6 | Diagnostics publisher | Zig compiler toolchain | source code piped to zig ast-check --color off | chiama | src/features/diagnostics.zig:342 | "ast-check" |
| 7 | Diagnostics publisher | Editing assistance features | handle and analyser for auto-discard unused-variable diagnostics | chiama | src/features/diagnostics.zig:68 | collectAutoDiscardDiagnostics |
| 8 | Editing assistance features | Semantic analysis engine | symbol declaration lookup for autofix discard comments | chiama | src/features/code_actions.zig:327 | analyser.lookupSymbolGlobal |
| 9 | Diagnostics publisher | LSP editor client | textDocument/publishDiagnostics notification with merged diagnostics | trasferisce | src/DiagnosticsCollection.zig:286 | "textDocument/publishDiagnostics" |

### Code completion and signature help

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, LSP editor client, LSP protocol dispatcher, Editing assistance features, Document store and workspace index, Semantic analysis engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | LSP protocol dispatcher | RPC textDocument/completion and textDocument/signatureHelp |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | LSP editor client | completion candidates or function signature help |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | LSP editor client | cursor trigger for completion or call signature | attiva | src/features/completions.zig:1044 | pub fn @"textDocument/completion" |
| 2 | LSP editor client | LSP protocol dispatcher | textDocument/completion or textDocument/signatureHelp request | chiama | src/Server.zig:1476 | features/completions.zig |
| 3 | LSP protocol dispatcher | Editing assistance features | document URI and cursor position | chiama | src/Server.zig:1477 | features/signature_help.zig |
| 4 | Document store and workspace index | Editing assistance features | target document handle and AST | legge | src/features/completions.zig:1049 | document_store.getHandle |
| 5 | Editing assistance features | Semantic analysis engine | scope, field-access, or call expression resolution request | chiama | src/features/completions.zig:1054 | server.initAnalyser |
| 6 | Document store and workspace index | Semantic analysis engine | imported module handles and document scopes | legge | src/analysis.zig:4853 | analyser.store.getOrLoadHandle |
| 7 | Editing assistance features | LSP editor client | completion items with snippets or signature help information | trasferisce | src/Server.zig:1540 | sendToClientResponse(request.id, result) |

### Symbol navigation and hover inspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, LSP editor client, LSP protocol dispatcher, Navigation and lookup features, Document store and workspace index, Semantic analysis engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | LSP protocol dispatcher | RPC textDocument/definition, declaration, typeDefinition, hover, and documentSymbol |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | LSP editor client | jump target location, hover documentation, or symbol outline |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | LSP editor client | go-to-definition, declaration, type-definition, or hover action | attiva | src/features/goto.zig:21 | pub fn @"textDocument/definition" |
| 2 | LSP editor client | LSP protocol dispatcher | definition, declaration, typeDefinition, hover, or documentSymbol request | chiama | src/Server.zig:1478 | features/goto.zig |
| 3 | LSP protocol dispatcher | Navigation and lookup features | document URI and cursor position | chiama | src/Server.zig:1481 | features/hover.zig |
| 4 | Document store and workspace index | Navigation and lookup features | document handle, AST, and resolved import URI | legge | src/features/goto.zig:313 | document_store.getHandle |
| 5 | Navigation and lookup features | Semantic analysis engine | symbol declaration, type, and doc-comment lookup | chiama | src/features/hover.zig:529 | server.initAnalyser |
| 6 | Document store and workspace index | Semantic analysis engine | imported dependency handles and declaration scopes | legge | src/analysis.zig:4717 | handle.getDocumentScope() |
| 7 | Navigation and lookup features | LSP editor client | target locations, Markdown hover contents, or document symbol tree | trasferisce | src/Server.zig:1540 | sendToClientResponse(request.id, result) |

### Workspace symbol search and cross-file refactoring

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, LSP editor client, LSP protocol dispatcher, Navigation and lookup features, Document store and workspace index, Semantic analysis engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | LSP protocol dispatcher | RPC workspace/symbol, textDocument/references, documentHighlight, prepareRename, and rename |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | LSP editor client | symbol search results, reference locations, or rename edits |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | LSP editor client | workspace symbol query, find references, highlight, or rename request | attiva | src/features/references.zig:18 | pub fn @"textDocument/rename" |
| 2 | LSP editor client | LSP protocol dispatcher | workspace/symbol, references, documentHighlight, prepareRename, or rename request | chiama | src/Server.zig:1484 | features/references.zig |
| 3 | LSP protocol dispatcher | Navigation and lookup features | symbol query or cursor target and replacement name | chiama | src/Server.zig:1491 | features/workspace_symbols.zig |
| 4 | Document store and workspace index | Navigation and lookup features | trigram symbol index and loaded workspace document handles | legge | src/features/workspace_symbols.zig:29 | loadTrigramStores |
| 5 | Navigation and lookup features | Semantic analysis engine | declaration resolution and cross-file reference matching | chiama | src/features/references.zig:774 | server.initAnalyser |
| 6 | Navigation and lookup features | LSP editor client | matching workspace symbols, reference locations, highlights, or WorkspaceEdit | trasferisce | src/Server.zig:1540 | sendToClientResponse(request.id, result) |

### Code actions, autofix, and document formatting

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, LSP editor client, LSP protocol dispatcher, Document store and workspace index, Editing assistance features, Diagnostics publisher, Semantic analysis engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | LSP protocol dispatcher | RPC textDocument/formatting, codeAction, willSaveWaitUntil, and didSave |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | LSP editor client | formatting edits, code actions, or applied autofix workspace edits |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | LSP editor client | format document, invoke code action, or save file | attiva | src/Server.zig:1233 | fn formattingHandler( |
| 2 | LSP editor client | LSP protocol dispatcher | formatting, codeAction, willSaveWaitUntil, or didSave message | chiama | src/Server.zig:1488 | features/code_actions.zig |
| 3 | Document store and workspace index | LSP protocol dispatcher | document AST rendered via Zig formatter and diffed into TextEdits | legge | src/Server.zig:1238 | document_store.getHandle |
| 4 | LSP protocol dispatcher | Editing assistance features | code action or autofix request for document handle | chiama | src/Server.zig:308 | builder.generateCodeAction |
| 5 | Editing assistance features | Diagnostics publisher | ast-check error bundle query for fixable diagnostics | chiama | src/features/code_actions.zig:41 | getAstCheckDiagnostics |
| 6 | Editing assistance features | Semantic analysis engine | symbol context for quick-fix and source.fixAll code actions | chiama | src/features/code_actions.zig:44 | server.initAnalyser |
| 7 | Editing assistance features | LSP editor client | code actions list returned for textDocument/codeAction | trasferisce | src/Server.zig:1540 | sendToClientResponse(request.id, result) |
| 8 | LSP protocol dispatcher | LSP editor client | formatted TextEdits or workspace/applyEdit autofix request | trasferisce | src/Server.zig:1179 | "workspace/applyEdit" |

### Semantic highlighting and inlay hints

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | LSP editor client, LSP protocol dispatcher, Editing assistance features, Document store and workspace index, Semantic analysis engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | LSP protocol dispatcher | RPC semanticTokens/full, semanticTokens/range, inlayHint, foldingRange, and selectionRange |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | LSP editor client | semantic highlighting, inline type/parameter hints, and structural ranges |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | LSP editor client | LSP protocol dispatcher | semanticTokens, inlayHint, foldingRange, or selectionRange request | chiama | src/Server.zig:1473 | features/semantic_tokens.zig |
| 2 | LSP protocol dispatcher | Editing assistance features | document URI and viewport range | chiama | src/Server.zig:1475 | features/inlay_hints.zig |
| 3 | Document store and workspace index | Editing assistance features | parsed AST and source offsets | legge | src/features/inlay_hints.zig:162 | document_store.getHandle |
| 4 | Editing assistance features | Semantic analysis engine | type, parameter-name, and semantic token classification queries | chiama | src/features/semantic_tokens.zig:1214 | server.initAnalyser |
| 5 | Editing assistance features | LSP editor client | encoded semantic tokens, inlay hints, folding ranges, or selection ranges | trasferisce | src/Server.zig:1540 | sendToClientResponse(request.id, result) |

### Build graph resolution over Zig Build System Protocol

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo, tecnico |
| nodes | LSP protocol dispatcher, Document store and workspace index, Workspace source tree, Build system protocol client, Zig compiler toolchain, Diagnostics publisher, LSP editor client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | LSP protocol dispatcher | RPC textDocument/didSave on build.zig or lazy module import resolution |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Document store and workspace index | cached BuildConfig module import table updated |
| state change | Diagnostics publisher | build.zig configuration errors recorded or cleared |
| shown value | LSP editor client | progress notifications and semantic token/inlay hint refresh requests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | LSP protocol dispatcher | Document store and workspace index | build.zig open, save, or config change invalidation | chiama | src/Server.zig:1167 | invalidateBuildFile(document_uri) |
| 2 | Workspace source tree | Document store and workspace index | per-project zls.build.json build options and build.zig discovery | legge | src/DocumentStore.zig:1291 | readFileAlloc( |
| 3 | Document store and workspace index | LSP editor client | window/workDoneProgress/create and $/progress start/end notifications | trasferisce | src/DocumentStore.zig:1074 | "window/workDoneProgress/create" |
| 4 | Document store and workspace index | Build system protocol client | build.zig URI, Zig paths, and build options | chiama | src/DocumentStore.zig:1190 | bsp.loadBuildConfiguration( |
| 5 | Build system protocol client | Zig compiler toolchain | zig build --listen=- BSP handshake and generated-file step requests | chiama | src/bsp.zig:116 | std.process.spawn(io |
| 6 | Workspace source tree | Zig compiler toolchain | project build.zig and build.zig.zon evaluated by Zig build runner in build_root | legge | src/bsp.zig:118 | .cwd = .{ .dir = build_root.handle } |
| 7 | Zig compiler toolchain | Build system protocol client | BSP configuration path, generated file paths, and step error bundles | trasferisce | src/bsp.zig:252 | .bsp_configuration => |
| 8 | Workspace source tree | Build system protocol client | emitted BSP configuration file loaded from build_root | legge | src/bsp.zig:254 | openFile(io, configuration_file_path |
| 9 | Build system protocol client | Diagnostics publisher | build configuration or step ErrorBundle diagnostics | scrive | src/bsp.zig:282 | diagnostics.pushErrorBundle( |
| 10 | Build system protocol client | Document store and workspace index | resolved BuildConfig module import tables and compilation units | scrive | src/DocumentStore.zig:1214 | build_file.impl.config = build_config |
| 11 | Document store and workspace index | LSP editor client | workspace/semanticTokens/refresh and workspace/inlayHint/refresh requests | chiama | src/DocumentStore.zig:1241 | "workspace/semanticTokens/refresh" |

### Build-On-Save continuous compilation diagnostics

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo, funzionale |
| nodes | LSP protocol dispatcher, Build system protocol client, Zig compiler toolchain, Workspace source tree, Diagnostics publisher, LSP editor client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | LSP protocol dispatcher | workspace activation or RPC textDocument/didSave |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Diagnostics publisher | build-step ErrorBundle stored per step tag |
| shown value | LSP editor client | full compiler diagnostics published across the workspace |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | LSP protocol dispatcher | Build system protocol client | workspace BuildOnSave start and manual save trigger on textDocument/didSave | chiama | src/Server.zig:818 | BuildOnSave.init( |
| 2 | Build system protocol client | Zig compiler toolchain | long-lived zig build --listen=- with check or default step in watch or manual mode | chiama | src/bsp.zig:856 | std.process.spawn(io |
| 3 | Workspace source tree | Zig compiler toolchain | saved workspace Zig files watched or recompiled by Zig build runner in build_root | legge | src/bsp.zig:858 | .cwd = .{ .dir = options.build_root.handle } |
| 4 | Workspace source tree | Build system protocol client | emitted BSP configuration file loaded from build_root | legge | src/bsp.zig:1050 | openFile(io, configuration_file_path |
| 5 | Zig compiler toolchain | Build system protocol client | streamed bsp_configuration and bsp_step_completed error bundles | trasferisce | src/bsp.zig:1169 | .bsp_step_completed => |
| 6 | Build system protocol client | Diagnostics publisher | per-step ErrorBundle diagnostics from bsp_step_completed messages | scrive | src/bsp.zig:1197 | diagnostics.pushErrorBundle( |
| 7 | Diagnostics publisher | LSP editor client | textDocument/publishDiagnostics for all affected workspace files | trasferisce | src/bsp.zig:1204 | diagnostics.publishDiagnostics() |

### Runtime logging

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | LSP protocol dispatcher, CLI and process launcher, Log file (zls.log), LSP editor client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | LSP protocol dispatcher | server runtime events logged via std.log |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Log file (zls.log) | log output persisted on disk |
| shown value | LSP editor client | LSP log messages displayed in editor output channel |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | LSP protocol dispatcher | CLI and process launcher | scoped std.log diagnostic events routed to logFn | chiama | src/main.zig:39 | .logFn = logFn |
| 2 | CLI and process launcher | Log file (zls.log) | formatted log lines appended with file locking | scrive | src/main.zig:114 | writePositionalAll(io |
| 3 | CLI and process launcher | LSP editor client | window/logMessage JSON-RPC notifications unless disabled | trasferisce | src/main.zig:71 | bufPrintLogMessage |

### Configuration and builtin metadata code generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Build and packaging definitions, Configuration and metadata generator, Configuration manager, Semantic analysis engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Build and packaging definitions | zig build and zig build gen steps |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Configuration manager | src/Config.zig and schema.json synchronized with src/tools/config.json |
| state change | Semantic analysis engine | version_data.zig compiled into ZLS module |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Build and packaging definitions | zig build or zig build gen command | attiva | build.zig:114 | b.step("gen" |
| 2 | Build and packaging definitions | Configuration and metadata generator | zls_gen execution over src/tools/config.json and src/tools/langref.html.in | chiama | build.zig:100 | b.addRunArtifact(gen_exe) |
| 3 | Configuration and metadata generator | Configuration manager | regenerated src/Config.zig struct definitions | scrive | build.zig:121 | "src/Config.zig" |
| 4 | Configuration and metadata generator | Semantic analysis engine | generated build-time version_data.zig builtin documentation module | scrive | build.zig:108 | "version_data.zig" |

### Continuous integration and WASI verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI workflow, GitHub, Build and packaging definitions, Test suite |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflow | push to master, pull_request, or workflow_dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Test suite | pass/fail CI status across native OSes and wasm32-wasi |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push to master, pull request, or workflow dispatch | attiva | .github/workflows/main.yml:3 | on: |
| 2 | Github Actions | CI workflow | matrix job launch on Ubuntu, macOS, and Windows | attiva | .github/workflows/main.yml:18 | os: [ubuntu-latest, macos-latest, windows-latest] |
| 3 | CI workflow | GitHub | download of Zig package archives and Wasmtime release tarball | chiama | .github/workflows/main.yml:39 | github.com/bytecodealliance/wasmtime |
| 4 | CI workflow | Build and packaging definitions | zig fmt --check, native zig build check test, and wasm32-wasi build | chiama | .github/workflows/main.yml:33 | zig build check test --summary all |
| 5 | Build and packaging definitions | Test suite | execution of src tests, LSP feature tests, and analysis_check cases | chiama | build.zig:271 | test_step.dependOn(&run_tests.step) |

### Code coverage collection and upload

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Coverage workflow, GitHub, Build and packaging definitions, Test suite, Codecov |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Coverage workflow | push to master or pull_request in zigtools repository |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Codecov | updated coverage report uploaded for commit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Coverage workflow | push to master or pull request trigger | attiva | .github/workflows/coverage.yml:14 | coverage: |
| 2 | Coverage workflow | GitHub | download of kcov v42 release archive | chiama | .github/workflows/coverage.yml:29 | SimonKagstrom/kcov/releases |
| 3 | Coverage workflow | Build and packaging definitions | zig build test -Dcoverage -Duse-llvm invocation | chiama | .github/workflows/coverage.yml:36 | zig build test -Dcoverage -Duse-llvm |
| 4 | Build and packaging definitions | Test suite | test binaries wrapped under kcov --collect-only and merged | chiama | build.zig:285 | b.findProgramLazy(.{ .names = &.{"kcov"} }) |
| 5 | Coverage workflow | Codecov | merged kcov coverage directory zig-out/coverage/kcov-merged | scrive | .github/workflows/coverage.yml:41 | zig-out/coverage/kcov-merged |

### Nightly and tagged release publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Github Actions, Release workflow, GitHub, Build and packaging definitions, Cloudflare R2, Zigtools Releases API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Release workflow | daily 00:00 UTC schedule (cron: 0 0 * * *) |
| evento del repository | Release workflow | tag push (*) or manual workflow_dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cloudflare R2 | release archives and signatures stored immutably in R2 bucket |
| state change | Zigtools Releases API | release metadata published to the ZLS release index |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Release workflow | daily midnight cron, tag push, or manual workflow dispatch | attiva | .github/workflows/artifacts.yml:5 | cron: "0 0 * * *" |
| 2 | GitHub | Release workflow | latest successful workflow run commit SHA and Minisign release archive | legge | .github/workflows/artifacts.yml:28 | https://api.github.com |
| 3 | Release workflow | Build and packaging definitions | zig build release -Drelease-minisign -Doptimize=ReleaseSafe | chiama | .github/workflows/artifacts.yml:68 | zig build release -Drelease-minisign |
| 4 | Release workflow | Cloudflare R2 | cross-compiled release archives and .minisig signatures via s3cmd | scrive | .github/workflows/artifacts.yml:76 | put ./zig-out/artifacts/ |
| 5 | Release workflow | Zigtools Releases API | JSON payload of version metadata, SHA-256 checksums, and archive sizes | scrive | .github/workflows/artifacts.yml:87 | https://releases.zigtools.org/v1/zls/publish |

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
| zig-package | . | build.zig.zon |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| zls | module | service |  | yes | . | zig | build.zig.zon |  | zig, nix, json, html, yaml, markdown, svg | `[{"tool": "zig", "version": "0.18.0-dev.1260+833623422", "declared_in": "build.zig.zon:13"}, {"tool": "zig", "version": "0.18.0-dev.897+117fd40fb", "declared_in": "build.zig:9"}, {"tool": "zig", "version": "master", "declared_in": ".github/workflows/main.yml:26"}, {"tool": "zig", "version": "master", "declared_in": ".github/workflows/coverage.yml:23"}, {"tool": "wasmtime", "version": "v50.0.2", "declared_in": ".github/workflows/main.yml:38"}, {"tool": "kcov", "version": "v42", "declared_in": ".github/workflows/coverage.yml:29"}, {"tool": "minisign", "version": "0.12", "declared_in": ".github/workflows/artifacts.yml:58"}]` | zig, lsp, lsp-kit, known-folders, diffz, tracy, nix, wasmtime, kcov, minisign, s3cmd, github.actions, codecov, cloudflare-r2 | `{"command": "./zig-out/bin/zls", "declared_in": "src/main.zig:515", "port": null}` | `{"command": "zig build test", "declared_in": "build.zig:256", "runner": "zig test", "source": "project"}` | The Zig Language Server, which answers Language Server Protocol requests from editors over stdio. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | used_by | registry | url |
| --- | --- | --- | --- | --- | --- |
| LSP editor client | servizio o API | src/main.zig:559, src/Server.zig:1424 | src/main.zig::main, src/main.zig::logFn, src/Server.zig::loop, src/Server.zig::showMessage, src/Server.zig::registerCapability, src/Server.zig::requestConfiguration, src/Server.zig::saveDocumentHandler, src/DiagnosticsCollection.zig::publishDiagnostics, src/DocumentStore.zig::notifyBuildStart, src/DocumentStore.zig::notifyBuildEnd, src/DocumentStore.zig::invalidateBuildFileWorker |  |  |
| Zig compiler toolchain | servizio o API | src/configuration.zig:540, src/configuration.zig:272, src/features/diagnostics.zig:342, src/bsp.zig:86, src/bsp.zig:829 | src/configuration.zig::getZigEnv, src/configuration.zig::resolveConfiguration, src/features/diagnostics.zig::getErrorBundleFromAstCheck, src/bsp.zig::loadBuildConfiguration, src/bsp.zig::BuildOnSave |  |  |
|  | servizio o API | .github/workflows/main.yml:1, .github/workflows/coverage.yml:1, .github/workflows/artifacts.yml:1 | .github/workflows/main.yml, .github/workflows/coverage.yml, .github/workflows/artifacts.yml | github.actions |  |
|  | servizio o API | build.zig.zon:18, .github/workflows/main.yml:39, .github/workflows/coverage.yml:29, .github/workflows/artifacts.yml:28, .github/workflows/artifacts.yml:59 | build.zig.zon, deps.nix, flake.nix, .github/workflows/main.yml, .github/workflows/coverage.yml, .github/workflows/artifacts.yml | github |  |
|  | servizio o API | .github/workflows/coverage.yml:39, codecov.yml:1 | .github/workflows/coverage.yml | codecov |  |
|  | database | .github/workflows/artifacts.yml:76 | .github/workflows/artifacts.yml | cloudflare.r2 |  |
| Zigtools Releases API | servizio o API | .github/workflows/artifacts.yml:87, .github/workflows/prepare_release_payload.zig:18 | .github/workflows/artifacts.yml, .github/workflows/prepare_release_payload.zig::main |  | https://releases.zigtools.org/v1/zls/publish |
| Tracy profiler | servizio o API | build.zig.zon:29, build.zig:78, src/tracy.zig:1 | src/tracy.zig::trace |  |  |

## 9. Entry points

### route

| kind | module | method | path | handler | at |
| --- | --- | --- | --- | --- | --- |
| lsp request | zls | RPC | initialize | src/Server.zig::initializeHandler | src/Server.zig:1470 |
| lsp request | zls | RPC | shutdown | src/Server.zig::shutdownHandler | src/Server.zig:1471 |
| lsp request | zls | RPC | textDocument/willSaveWaitUntil | src/Server.zig::willSaveWaitUntilHandler | src/Server.zig:1472 |
| lsp request | zls | RPC | textDocument/semanticTokens/full | src/features/semantic_tokens.zig::@"textDocument/semanticTokens/full" | src/Server.zig:1473 |
| lsp request | zls | RPC | textDocument/semanticTokens/range | src/features/semantic_tokens.zig::@"textDocument/semanticTokens/range" | src/Server.zig:1474 |
| lsp request | zls | RPC | textDocument/inlayHint | src/features/inlay_hints.zig::@"textDocument/inlayHint" | src/Server.zig:1475 |
| lsp request | zls | RPC | textDocument/completion | src/features/completions.zig::@"textDocument/completion" | src/Server.zig:1476 |
| lsp request | zls | RPC | textDocument/signatureHelp | src/features/signature_help.zig::@"textDocument/signatureHelp" | src/Server.zig:1477 |
| lsp request | zls | RPC | textDocument/definition | src/features/goto.zig::@"textDocument/definition" | src/Server.zig:1478 |
| lsp request | zls | RPC | textDocument/typeDefinition | src/features/goto.zig::@"textDocument/typeDefinition" | src/Server.zig:1479 |
| lsp request | zls | RPC | textDocument/declaration | src/features/goto.zig::@"textDocument/declaration" | src/Server.zig:1480 |
| lsp request | zls | RPC | textDocument/hover | src/features/hover.zig::@"textDocument/hover" | src/Server.zig:1481 |
| lsp request | zls | RPC | textDocument/documentSymbol | src/features/document_symbol.zig::@"textDocument/documentSymbol" | src/Server.zig:1482 |
| lsp request | zls | RPC | textDocument/formatting | src/Server.zig::formattingHandler | src/Server.zig:1483 |
| lsp request | zls | RPC | textDocument/rename | src/features/references.zig::@"textDocument/rename" | src/Server.zig:1484 |
| lsp request | zls | RPC | textDocument/prepareRename | src/features/references.zig::@"textDocument/prepareRename" | src/Server.zig:1485 |
| lsp request | zls | RPC | textDocument/references | src/features/references.zig::@"textDocument/references" | src/Server.zig:1486 |
| lsp request | zls | RPC | textDocument/documentHighlight | src/features/references.zig::@"textDocument/documentHighlight" | src/Server.zig:1487 |
| lsp request | zls | RPC | textDocument/codeAction | src/features/code_actions.zig::@"textDocument/codeAction" | src/Server.zig:1488 |
| lsp request | zls | RPC | textDocument/foldingRange | src/features/folding_range.zig::@"textDocument/foldingRange" | src/Server.zig:1489 |
| lsp request | zls | RPC | textDocument/selectionRange | src/features/selection_range.zig::@"textDocument/selectionRange" | src/Server.zig:1490 |
| lsp request | zls | RPC | workspace/symbol | src/features/workspace_symbols.zig::@"workspace/symbol" | src/Server.zig:1491 |
| lsp notification | zls | RPC | initialized | src/Server.zig::initializedHandler | src/Server.zig:1506 |
| lsp notification | zls | RPC | exit | src/Server.zig::exitHandler | src/Server.zig:1507 |
| lsp notification | zls | RPC | textDocument/didOpen | src/Server.zig::openDocumentHandler | src/Server.zig:1508 |
| lsp notification | zls | RPC | textDocument/didChange | src/Server.zig::changeDocumentHandler | src/Server.zig:1509 |
| lsp notification | zls | RPC | textDocument/didSave | src/Server.zig::saveDocumentHandler | src/Server.zig:1510 |
| lsp notification | zls | RPC | textDocument/didClose | src/Server.zig::closeDocumentHandler | src/Server.zig:1511 |
| lsp notification | zls | RPC | workspace/didChangeWatchedFiles | src/Server.zig::didChangeWatchedFilesHandler | src/Server.zig:1512 |
| lsp notification | zls | RPC | workspace/didChangeWorkspaceFolders | src/Server.zig::didChangeWorkspaceFoldersHandler | src/Server.zig:1513 |
| lsp notification | zls | RPC | workspace/didChangeConfiguration | src/Server.zig::didChangeConfigurationHandler | src/Server.zig:1514 |

### main

| module | symbol | at | role |
| --- | --- | --- | --- |
| zls | src/main.zig::main | src/main.zig:515 | ZLS language server and CLI executable |
| zls | src/tools/config_gen.zig::main | src/tools/config_gen.zig:972 | build-time generator for Config.zig, schema.json, VS Code config, and version_data.zig |
| zls | tests/analysis_check.zig::main | tests/analysis_check.zig:28 | standalone executable evaluating annotation-based tests under tests/analysis/ |
| zls | src/print_ast.zig::main | src/print_ast.zig:844 | standalone Zig/ZON AST pretty-printer CLI |
| zls | .github/workflows/prepare_release_payload.zig::main | .github/workflows/prepare_release_payload.zig:11 | CI script building JSON artifact checksum payload for release publication |

### cli

| module | command | aliases | at | handler |
| --- | --- | --- | --- | --- |
| zls | help | -h, --help | src/main.zig:458 |  |
| zls | version | --version | src/main.zig:464 |  |
| zls | env |  | src/main.zig:467 | src/main.zig:190 |

### scheduled

| name | module | schedule | at |
| --- | --- | --- | --- |
| Deploy release artifacts | zls | 0 0 * * * | .github/workflows/artifacts.yml:5 |

### event

| name | module | trigger | at | handler |
| --- | --- | --- | --- | --- |
| CI workflow | zls | push (master), pull_request, workflow_dispatch | .github/workflows/main.yml:3 |  |
| Code Coverage workflow | zls | push (master), pull_request | .github/workflows/coverage.yml:3 |  |
| Tagged or manual release deploy | zls | push tags (*), workflow_dispatch | .github/workflows/artifacts.yml:6 |  |
| Build-On-Save file watch or manual save trigger | zls |  | src/bsp.zig:905 | src/bsp.zig::BuildOnSave |

### test

| name | module | declared_in | at |
| --- | --- | --- | --- |
| LSP and utility test suite | zls | build.zig:232 | tests/tests.zig:1 |
| src inline unit tests | zls | build.zig:248 | src/zls.zig:37 |
| analysis annotation cases | zls | build.zig:636 | tests/analysis_check.zig:28 |

## 10. Routes and their callers

| kind | module | method | path | caller | handler |
| --- | --- | --- | --- | --- | --- |
| test harness | zls | RPC | initialize | tests/context.zig:69 | src/Server.zig::initializeHandler |
| test harness | zls | RPC | initialize | tests/lifecycle.zig:38 | src/Server.zig::initializeHandler |
| test harness | zls | RPC | initialized | tests/context.zig:70 | src/Server.zig::initializedHandler |
| test harness | zls | RPC | initialized | tests/lifecycle.zig:40 | src/Server.zig::initializedHandler |
| test harness | zls | RPC | shutdown | tests/context.zig:76 | src/Server.zig::shutdownHandler |
| test harness | zls | RPC | shutdown | tests/lifecycle.zig:42 | src/Server.zig::shutdownHandler |
| test harness | zls | RPC | exit | tests/context.zig:77 | src/Server.zig::exitHandler |
| test harness | zls | RPC | exit | tests/lifecycle.zig:44 | src/Server.zig::exitHandler |
| test harness | zls | RPC | textDocument/didOpen | tests/context.zig:105 | src/Server.zig::openDocumentHandler |
| test harness | zls | RPC | workspace/didChangeWorkspaceFolders | tests/context.zig:115 | src/Server.zig::didChangeWorkspaceFoldersHandler |
| test harness | zls | RPC | textDocument/codeAction | tests/lsp_features/code_actions.zig:1009 | src/features/code_actions.zig::@"textDocument/codeAction" |
| test harness | zls | RPC | textDocument/codeAction | tests/lsp_features/code_actions.zig:1064 | src/features/code_actions.zig::@"textDocument/codeAction" |
| test harness | zls | RPC | textDocument/completion | tests/lsp_features/completion.zig:4985 | src/features/completions.zig::@"textDocument/completion" |
| test harness | zls | RPC | textDocument/completion | tests/lsp_features/completion.zig:5273 | src/features/completions.zig::@"textDocument/completion" |
| test harness | zls | RPC | textDocument/declaration | tests/lsp_features/definition.zig:466 | src/features/goto.zig::@"textDocument/declaration" |
| test harness | zls | RPC | textDocument/definition | tests/lsp_features/definition.zig:467 | src/features/goto.zig::@"textDocument/definition" |
| test harness | zls | RPC | textDocument/typeDefinition | tests/lsp_features/definition.zig:468 | src/features/goto.zig::@"textDocument/typeDefinition" |
| test harness | zls | RPC | textDocument/documentSymbol | tests/lsp_features/document_symbol.zig:212 | src/features/document_symbol.zig::@"textDocument/documentSymbol" |
| test harness | zls | RPC | textDocument/foldingRange | tests/lsp_features/folding_range.zig:506 | src/features/folding_range.zig::@"textDocument/foldingRange" |
| test harness | zls | RPC | textDocument/inlayHint | tests/lsp_features/inlay_hints.zig:639 | src/features/inlay_hints.zig::@"textDocument/inlayHint" |
| test harness | zls | RPC | textDocument/references | tests/lsp_features/references.zig:926 | src/features/references.zig::@"textDocument/references" |
| test harness | zls | RPC | textDocument/documentHighlight | tests/lsp_features/references.zig:933 | src/features/references.zig::@"textDocument/documentHighlight" |
| test harness | zls | RPC | textDocument/rename | tests/lsp_features/references.zig:944 | src/features/references.zig::@"textDocument/rename" |
| test harness | zls | RPC | textDocument/selectionRange | tests/lsp_features/selection_range.zig:74 | src/features/selection_range.zig::@"textDocument/selectionRange" |
| test harness | zls | RPC | textDocument/semanticTokens/full | tests/lsp_features/semantic_tokens.zig:2190 | src/features/semantic_tokens.zig::@"textDocument/semanticTokens/full" |
| test harness | zls | RPC | textDocument/signatureHelp | tests/lsp_features/signature_help.zig:389 | src/features/signature_help.zig::@"textDocument/signatureHelp" |
| test harness | zls | RPC | workspace/symbol | tests/lsp_features/workspace_symbols.zig:75 | src/features/workspace_symbols.zig::@"workspace/symbol" |

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
| RPC | window/logMessage | LSP editor client | sends server log messages over stdio transport | src/main.zig:72 |  |
| RPC | window/showMessage | LSP editor client | sends user-visible warning, error, and info notifications | src/Server.zig:249 | src/Server.zig:483 |
| RPC | client/registerCapability | LSP editor client | dynamically registers didChangeConfiguration and didChangeWatchedFiles | src/Server.zig:641 | src/Server.zig:586, src/Server.zig:599 |
| RPC | workspace/configuration | LSP editor client | pulls zls workspace settings from the editor | src/Server.zig:664 | src/Server.zig:604, src/Server.zig:930, src/Server.zig:939 |
| RPC | workspace/applyEdit | LSP editor client | applies on-save autofix text edits when force_autofix workaround is active | src/Server.zig:1179 |  |
| RPC | textDocument/publishDiagnostics | LSP editor client | publishes aggregated parse, ast-check, style, and Build-On-Save diagnostics | src/DiagnosticsCollection.zig:286 | src/features/diagnostics.zig:87, src/bsp.zig:289, src/bsp.zig:564, src/bsp.zig:1130, src/bsp.zig:1204, src/Server.zig:1204 |
| RPC | window/workDoneProgress/create | LSP editor client | creates work-done progress token when loading build.zig configuration | src/DocumentStore.zig:1074 |  |
| RPC | $/progress | LSP editor client | reports start and completion of background build.zig loading | src/DocumentStore.zig:1098 | src/DocumentStore.zig:1140 |
| RPC | workspace/semanticTokens/refresh | LSP editor client | requests semantic token refresh after build configuration finishes loading | src/DocumentStore.zig:1241 |  |
| RPC | workspace/inlayHint/refresh | LSP editor client | requests inlay hint refresh after build configuration finishes loading | src/DocumentStore.zig:1255 |  |
|  |  | Zig compiler toolchain | runs `zig env` to resolve zig_exe, lib_dir, std_dir, global_cache_dir, and version | src/configuration.zig:537 | src/configuration.zig:175 |
|  |  | Zig compiler toolchain | runs `zig build-exe --show-builtin` to generate cached builtin.zig | src/configuration.zig:278 |  |
|  |  | Zig compiler toolchain | spawns `zig ast-check --color off` and pipes document source on stdin | src/features/diagnostics.zig:341 | src/features/diagnostics.zig:292 |
|  |  | Zig compiler toolchain | spawns `zig build --listen=-` over Zig Build System Protocol to extract modules and compilations | src/bsp.zig:116 | src/DocumentStore.zig:1190 |
|  |  | Zig compiler toolchain | spawns persistent `zig build --listen=-` process for Build-On-Save diagnostics | src/bsp.zig:856 | src/Server.zig:818 |
|  |  | github | fetches known_folders, diffz, lsp_kit, and optional tracy archives at build time | build.zig.zon:18 |  |
|  |  | github | downloads Wasmtime v50.0.2 tarball for wasm32-wasi CI tests | .github/workflows/main.yml:39 |  |
|  |  | github | downloads kcov v42 release tarball for coverage CI | .github/workflows/coverage.yml:29 |  |
|  |  | codecov | uploads merged kcov coverage output to Codecov | .github/workflows/coverage.yml:39 |  |
| GET | /repos/zigtools/zls/actions/workflows/artifacts.yml/runs | github | queries latest successful nightly deploy commit SHA | .github/workflows/artifacts.yml:28 |  |
|  |  | github | downloads Minisign 0.12 release tarball for artifact signing | .github/workflows/artifacts.yml:59 |  |
|  |  | cloudflare.r2 | uploads ./zig-out/artifacts/ archives and signatures via s3cmd | .github/workflows/artifacts.yml:76 |  |
| POST | /v1/zls/publish | Zigtools Releases API | posts release version metadata, archive SHA-256 sums, and sizes with HTTP Basic auth | .github/workflows/artifacts.yml:87 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| memory/documents | in-memory document AST and scope map (DocumentStore.handles) | src/DocumentStore.zig:26, src/DocumentStore.zig:157 | entità | src/DocumentStore.zig::openLspSyncedDocument, src/DocumentStore.zig::refreshLspSyncedDocument, src/DocumentStore.zig::closeLspSyncedDocument, src/DocumentStore.zig::refreshDocumentFromFileSystem, src/DocumentStore.zig::getOrLoadHandle, src/DocumentStore.zig::loadDirectoryRecursive | src/DocumentStore.zig::getHandle, src/DocumentStore.zig::getOrLoadHandle, src/features/completions.zig::@"textDocument/completion", src/features/hover.zig::@"textDocument/hover", src/features/goto.zig::@"textDocument/definition", src/features/references.zig::@"textDocument/references", src/features/code_actions.zig::@"textDocument/codeAction", src/features/diagnostics.zig::generateDiagnostics, src/features/semantic_tokens.zig::@"textDocument/semanticTokens/full", src/features/inlay_hints.zig::@"textDocument/inlayHint", src/features/signature_help.zig::@"textDocument/signatureHelp", src/features/document_symbol.zig::@"textDocument/documentSymbol", src/features/folding_range.zig::@"textDocument/foldingRange", src/features/selection_range.zig::@"textDocument/selectionRange", src/Server.zig::formattingHandler |
| memory/build_files | in-memory map of build.zig BuildFile and BuildConfig records (DocumentStore.build_files) | src/DocumentStore.zig:27, src/DocumentStore.zig:53 | entità | src/DocumentStore.zig::getOrLoadBuildFile, src/DocumentStore.zig::invalidateBuildFileWorker | src/DocumentStore.zig::getBuildFile, src/DocumentStore.zig::uriFromImportStr |
| memory/trigram_index | per-handle lazy TrigramStore workspace symbol index | src/DocumentStore.zig:167, src/TrigramStore.zig:33 | entità | src/DocumentStore.zig::loadTrigramStores | src/features/workspace_symbols.zig::@"workspace/symbol", src/TrigramStore.zig::declarationsForQuery |
| memory/diagnostics | tagged per-document and ErrorBundle diagnostics store (DiagnosticsCollection) | src/DiagnosticsCollection.zig:12 | entità | src/DiagnosticsCollection.zig::pushSingleDocumentDiagnostics, src/DiagnosticsCollection.zig::pushErrorBundle, src/DiagnosticsCollection.zig::clearErrorBundle, src/DiagnosticsCollection.zig::clearSingleDocumentDiagnostics | src/DiagnosticsCollection.zig::publishDiagnostics |
| memory/intern_pool | in-memory interned Zig type and comptime value table (Server.ip) | src/Server.zig:44, src/analyser/InternPool.zig:1 | entità | src/Server.zig::create, src/analysis.zig:1285 | src/analysis.zig:887, src/analysis.zig:1086 |
| files/zls.json | user JSON configuration file in local/global known config directory or --config-path | src/main.zig:356, schema.json:1 | filesystem |  | src/main.zig::loadConfigFromFile, src/main.zig::loadConfigFromSystem |
| files/zls.log | runtime log file in user cache directory (<cache>/zls/zls.log) or --log-file | src/main.zig:131, src/main.zig:153 | filesystem | src/main.zig::createLogFile, src/main.zig::logFn |  |
| files/builtin.zig | cached compiler builtin source written to <global_cache_dir>/builtin.zig | src/configuration.zig:298 | filesystem | src/configuration.zig::resolveConfiguration | src/DocumentStore.zig::uriFromImportStr, src/DocumentStore.zig::readFile, src/analysis.zig:4853 |
| files/workspace_sources | workspace .zig and .zon files, build.zig, optional zls.build.json, and Zig standard library | src/DocumentStore.zig:724, src/DocumentStore.zig:1288, src/DocumentStore.zig:1314 | filesystem |  | src/DocumentStore.zig::readFile, src/DocumentStore.zig::loadDirectoryRecursive, src/DocumentStore.zig::loadBuildAssociatedConfiguration, src/analysis.zig:4953, src/bsp.zig::loadBuildConfiguration, src/bsp.zig::BuildOnSave |
| files/release_artifacts | zig-out/artifacts/ compressed binaries and .minisig files plus zig-out/release.json | build.zig:595, build.zig:632 | filesystem | build.zig::release | .github/workflows/prepare_release_payload.zig::main, .github/workflows/artifacts.yml:76 |

## 13. Configuration

| kind | declared_in | key | reads | note |
| --- | --- | --- | --- | --- |
| environment variable | src/configuration.zig:657 | PATH | src/configuration.zig:657 | searched to locate the zig executable when zig_exe_path is unset |
| environment variable | src/configuration.zig:658 | PATHEXT | src/configuration.zig:658 | Windows executable suffix list used alongside PATH when searching for zig |
| environment variable | src/bsp.zig:305 | ZIG_LOCAL_CACHE_DIR | src/bsp.zig:305 | overrides default .zig-cache path when resolving BSP lazy paths |
| environment variable | flake.nix:68 | ZIG_GLOBAL_CACHE_DIR |  | exported in Nix flake configurePhase for zig build |
| child process environment variable | src/bsp.zig:106, src/bsp.zig:846 | ZIG_DEBUG_CMD |  | set to 1 on spawned zig build --listen=- child processes |
| child process environment variable | src/bsp.zig:107, src/bsp.zig:847 | ZIG_LIB_DIR |  | set to resolved zig_lib_dir on spawned zig build --listen=- child processes |
| child process environment variable | build.zig:572 | XZ_OPT |  | set to -9 on tar child processes during zig build release |
| user JSON configuration file | src/tools/config.json:1, src/Config.zig:1, schema.json:1 | zls.json | src/main.zig:288, src/main.zig:356 |  |
| per-project build-associated JSON file | src/BuildAssociatedConfig.zig:1 | zls.build.json | src/DocumentStore.zig:1288 |  |
| CI workflow secret | .github/workflows/artifacts.yml:44 | GH_TOKEN | .github/workflows/artifacts.yml:28 |  |
| CI workflow secret | .github/workflows/artifacts.yml:71 | MINISIGN_SECRET_FILE | .github/workflows/artifacts.yml:67 |  |
| CI workflow secret | .github/workflows/artifacts.yml:78 | AWS_ACCESS_KEY_ID | .github/workflows/artifacts.yml:76 |  |
| CI workflow secret | .github/workflows/artifacts.yml:79 | AWS_SECRET_ACCESS_KEY | .github/workflows/artifacts.yml:76 |  |
| CI workflow secret | .github/workflows/artifacts.yml:80 | R2_ACCOUNT_ID | .github/workflows/artifacts.yml:76 |  |
| CI workflow secret | .github/workflows/artifacts.yml:81 | R2_BUCKET | .github/workflows/artifacts.yml:76 |  |
| CI workflow secret | .github/workflows/artifacts.yml:89 | ZLS_WORKER_API_TOKEN | .github/workflows/artifacts.yml:87 |  |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | runner | scope | needs | before | in_daodan | also_in | note | shell | from_docs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | zls | . | zig, build, check, test, --summary, all | ci | dichiarato | .github/workflows/main.yml:33 | zig build check test --summary all | Checks compilation and runs all native ZLS unit, LSP feature, and analysis tests across Linux, macOS, and Windows in CI. | zig test | integration | `{"tools": [{"name": "zig", "at": ".github/workflows/main.yml:24"}]}` | `[{"root": ".", "argv": ["zig", "fmt", "--check", "."], "declared_in": ".github/workflows/main.yml:30"}]` | not measured |  |  |  |  |
| tests | zls | . | zig, build, check, test, -Dtarget=wasm32-wasi, -fwasmtime, --summary, all | ci | dichiarato | .github/workflows/main.yml:46 | zig build check test -Dtarget=wasm32-wasi -fwasmtime --summary all | Cross-compiles and runs the ZLS test suite for wasm32-wasi under Wasmtime on Ubuntu in CI. | zig test | integration | `{"tools": [{"name": "zig", "at": ".github/workflows/main.yml:24"}, {"name": "wasmtime", "at": ".github/workflows/main.yml:38"}]}` |  | not measured |  |  |  |  |
| tests | zls | . | zig, build, test, -Dcoverage, -Duse-llvm, --summary, all | ci | dichiarato | .github/workflows/coverage.yml:36 | zig build test -Dcoverage -Duse-llvm --summary all | Runs the ZLS test suite under kcov with LLVM backend enabled to produce merged coverage data. | zig test | integration | `{"tools": [{"name": "zig", "at": ".github/workflows/coverage.yml:21"}, {"name": "kcov", "at": ".github/workflows/coverage.yml:29"}]}` |  | not measured |  |  |  |  |
| tests | zls | . | zig, build, test | project | dichiarato | build.zig:256 | b.step("test", "Run all the tests") | Runs inline src unit tests, tests/tests.zig LSP and utility tests, and the 25 annotation-based analysis cases. | zig test | integration | `{"tools": [{"name": "zig", "at": "build.zig.zon:13"}]}` |  | not measured | CONTRIBUTING.md:21 | Accepts -Dtest-filter=<substr> to filter tests (build.zig:38, CONTRIBUTING.md:27). |  |  |
| tests | zls | . | zig, build, test-analysis | project | dichiarato | build.zig:257 | b.step("test-analysis", "Run all the analysis tests") | Compiles tests/analysis_check.zig and runs it against every .zig case file under tests/analysis/. | analysis_check | unit | `{"tools": [{"name": "zig", "at": "build.zig.zon:13"}]}` |  | not measured |  |  |  |  |
| tests | zls | . | zig, build, test, --system, $PACKAGE_DIR, -Dtarget=${target}, -Dversion-string=${zlsVersionFull}, --color, off | project | dichiarato | flake.nix:75 | zig build test --system $PACKAGE_DIR | Runs ZLS tests offline during the Nix flake checkPhase using deps.nix packages. | zig test | integration | `{"tools": [{"name": "zig", "at": "flake.nix:64"}, {"name": "nix", "at": "flake.nix:48"}], "env": [{"name": "ZIG_GLOBAL_CACHE_DIR", "at": "flake.nix:68"}]}` |  | not measured |  |  | yes |  |
| prepares | zls | . | zig, build, gen | project | dichiarato | build.zig:114 | b.step("gen", "Regenerate config files") | Regenerates src/Config.zig and schema.json from src/tools/config.json using src/tools/config_gen.zig. |  |  | `{"tools": [{"name": "zig", "at": "build.zig.zon:13"}], "files": [{"name": "src/tools/config.json", "at": "src/tools/config_gen.zig:1044"}]}` |  | not measured |  |  |  |  |
| prepares | zls | . | zig, build, config-gen | project | dichiarato | build.zig:127 | b.step("config-gen", "Run src/tools/config_gen.zig") | Runs src/tools/config_gen.zig directly with pass-through arguments such as --generate-vscode-config. |  |  | `{"tools": [{"name": "zig", "at": "build.zig.zon:13"}]}` |  | not measured |  |  |  |  |
| builds | zls | . | zig, build | project | dichiarato | build.zig:210 | // zig build | Compiles and installs the zls executable to zig-out/bin/zls. |  |  | `{"tools": [{"name": "zig", "at": "build.zig.zon:13"}]}` |  | not measured | CONTRIBUTING.md:13 |  |  |  |
| builds | zls | . | zig, build, -Doptimize=ReleaseSafe | project | dichiarato | README.md:21 | zig build -Doptimize=ReleaseSafe | Compiles and installs an optimized ReleaseSafe zls binary from source. |  |  | `{"tools": [{"name": "zig", "at": "build.zig.zon:13"}]}` |  | not measured |  |  |  | yes |
| builds | zls | . | zig, build, check | project | dichiarato | build.zig:226 | b.step("check", "Check if ZLS compiles") | Checks whether ZLS compiles without emitting an executable binary. |  |  | `{"tools": [{"name": "zig", "at": "build.zig.zon:13"}]}` |  | not measured | CONTRIBUTING.md:14 |  |  |  |
| builds | zls | . | zig, build, release | project | dichiarato | build.zig:522 | b.step("release", "Build all release artifacts. | Cross-compiles ZLS for all release targets, compresses .tar.xz/.tar.gz/.zip archives, and writes zig-out/release.json. |  |  | `{"tools": [{"name": "zig", "at": "build.zig.zon:13"}, {"name": "tar", "at": "build.zig:573"}, {"name": "7z", "at": "build.zig:562"}]}` |  | not measured |  |  |  |  |
| builds | zls | . | zig, build, release, -Drelease-minisign, -Doptimize=ReleaseSafe, --summary, all | ci | dichiarato | .github/workflows/artifacts.yml:68 | zig build release -Drelease-minisign -Doptimize=ReleaseSafe --summary all | Builds optimized multi-target release archives and signs them with Minisign in the release workflow. |  |  | `{"tools": [{"name": "zig", "at": ".github/workflows/artifacts.yml:46"}, {"name": "tar", "at": ".github/workflows/artifacts.yml:53"}, {"name": "7zip", "at": ".github/workflows/artifacts.yml:53"}, {"name": "minisign", "at": ".github/workflows/artifacts.yml:58"}], "env": [{"name": "MINISIGN_SECRET_FILE", "at": ".github/workflows/artifacts.yml:71"}]}` |  | not measured |  |  |  |  |
| builds | zls | . | zig, build, install, --system, $PACKAGE_DIR, -Dtarget=${target}, -Doptimize=ReleaseSafe, -Dversion-string=${zlsVersionFull}, --color, off, --prefix, $out | project | dichiarato | flake.nix:72 | zig build install --system $PACKAGE_DIR | Builds and installs ZLS offline inside the Nix flake derivation using deps.nix. |  |  | `{"tools": [{"name": "zig", "at": "flake.nix:64"}, {"name": "nix", "at": "flake.nix:48"}], "env": [{"name": "ZIG_GLOBAL_CACHE_DIR", "at": "flake.nix:68"}]}` |  | not measured |  |  | yes |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | before | needs | rests_on | note | in_daodan | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | zls | Language server | . | ./zig-out/bin/zls | proposal | proposto | Starts the ZLS language server over stdin/stdout for an LSP editor client. | build.zig installs the zls binary to zig-out/bin/zls without defining a run step, and src/main.zig serves JSON-RPC Language Server Protocol messages over stdin and stdout. |  | `[{"root": ".", "argv": ["zig", "build"], "declared_in": "build.zig:210"}]` | `{"tools": [{"name": "zig", "at": "src/configuration.zig:657"}]}` | src/main.zig:515, src/main.zig:559, build.zig:217, CONTRIBUTING.md:31 | ZLS disables networking (src/main.zig:40) and binds no port; pass `env`, `--version`, or `--help` for one-shot CLI queries. | not measured |  |
| starts |  | Language server | . | ./zig-out/bin/zls | proposal | proposto | Builds and starts the whole ZLS language server process over stdio. | ZLS is a single local executable; building and launching ./zig-out/bin/zls starts the whole language server. |  | `[{"root": ".", "argv": ["zig", "build"], "declared_in": "build.zig:210"}]` | `{"tools": [{"name": "zig", "at": "src/configuration.zig:657"}]}` | src/main.zig:515, src/main.zig:559, build.zig:217, CONTRIBUTING.md:31 |  | not measured | yes |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PATH | Executable search path scanned for `zig` when zig_exe_path is not configured. | no | zls | starts | src/configuration.zig:657 | no | automatic discovery of the zig compiler executable |  |  |
| PATHEXT | Windows executable filename extensions checked alongside PATH when searching for `zig`. | no | zls | starts | src/configuration.zig:658 | no | automatic discovery of the zig compiler executable on Windows |  |  |
| ZIG_LOCAL_CACHE_DIR | Overrides the project-local .zig-cache directory used when resolving generated lazy paths from `zig build --listen=-`. | no | zls | starts | src/bsp.zig:305 | no | custom local Zig cache path during Build System Protocol resolution | src/bsp.zig:316 |  |
| ZIG_GLOBAL_CACHE_DIR | Directs Zig's global build cache to a writable temporary directory during Nix builds and checks. | no | zls | builds, tests | flake.nix:68 | no | isolated Zig cache inside Nix sandbox builds |  | `[{"where": "script", "at": "flake.nix:68", "how": "reference"}]` |
| GH_TOKEN | GitHub Actions token used to query the latest successful nightly release workflow run. | yes |  | release | .github/workflows/artifacts.yml:28 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/artifacts.yml:44", "how": "secret"}]` |
| MINISIGN_SECRET_FILE | Minisign private key contents written temporarily to minisign.key to sign release archives. | yes |  | builds, release | .github/workflows/artifacts.yml:67 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/artifacts.yml:71", "how": "secret"}]` |
| AWS_ACCESS_KEY_ID | Cloudflare R2 S3-compatible access key ID passed to s3cmd for uploading release artifacts. | yes |  | release | .github/workflows/artifacts.yml:76 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/artifacts.yml:78", "how": "secret"}]` |
| AWS_SECRET_ACCESS_KEY | Cloudflare R2 S3-compatible secret access key passed to s3cmd for uploading release artifacts. | yes |  | release | .github/workflows/artifacts.yml:76 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/artifacts.yml:79", "how": "secret"}]` |
| R2_ACCOUNT_ID | Cloudflare account ID forming the R2 endpoint hostname for s3cmd. | no |  | release | .github/workflows/artifacts.yml:76 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/artifacts.yml:80", "how": "secret"}]` |
| R2_BUCKET | Target Cloudflare R2 bucket name receiving ./zig-out/artifacts/. | no |  | release | .github/workflows/artifacts.yml:76 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/artifacts.yml:81", "how": "secret"}]` |
| ZLS_WORKER_API_TOKEN | API token used with HTTP Basic auth when posting release metadata to https://releases.zigtools.org/v1/zls/publish. | yes |  | release | .github/workflows/artifacts.yml:87 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/artifacts.yml:89", "how": "secret"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Root documentation and repository metadata files (README.md, CONTRIBUTING.md, LICENSE, .gitignore, .gitattributes) | Documentation, licence, and Git configuration files rather than executable system parts. |
| Optional Tracy profiler integration (src/tracy.zig and lazy dependency tracy in build.zig.zon) | Disabled by default (build.zig:78); only compiles TracyClient.cpp and streams telemetry to an external Tracy profiler when built with -Denable-tracy. |
| WASI target runtime path | When compiled for wasm32-wasi, std.process.can_spawn is false so Zig compiler toolchain subprocesses (zig env, zig ast-check, BSP, Build-On-Save) are disabled and /lib and /cache WASI preopens are used instead (src/configuration.zig:146, src/DocumentStore.zig:37). |
| Experimental analyser modules under src/analyser/ | src/analyser/README.md notes that most of src/analyser/ is future work; InternPool, error_msg, string_pool, and segmented_list are used by src/analysis.zig (and src/Server.zig), src/analyser/completions.zig is used by src/features/completions.zig, while src/analyser/degibberish.zig is only re-exported and tested in src/analyser/analyser.zig. |
| Standalone AST pretty-printer CLI in src/print_ast.zig | Defines pub fn main at src/print_ast.zig:844 for ad-hoc AST inspection via zig run, but is not declared as an executable artifact in build.zig. |

### Of the graph

| what | class |
| --- | --- |
| All 31 LSP methods are invoked at runtime by an external LSP editor client over stdio JSON-RPC rather than an in-repository client; the 27 entries in routes join methods to their in-repository test harness callers, while 10 methods (textDocument/didChange, textDocument/didSave, textDocument/didClose, textDocument/willSaveWaitUntil, textDocument/formatting, textDocument/hover, textDocument/prepareRename, textDocument/semanticTokens/range, workspace/didChangeWatchedFiles, workspace/didChangeConfiguration) have no sendRequestSync/sendNotificationSync caller in tests/ (hover tests call zls.hover.hover directly at tests/lsp_features/hover.zig:1474) | no_caller_in_repository |
| The version_data module imported by src/analysis.zig, src/features/completions.zig, src/features/hover.zig, src/features/inlay_hints.zig, and src/features/signature_help.zig does not exist on disk in the checkout; build.zig compiles and runs src/tools/config_gen.zig on src/tools/langref.html.in at build time to synthesize version_data.zig | build_generated_module |
| build.zig.zon has no separate lockfile because Zig pins tarball URLs and package hashes inline; flake.lock locks only Nix flake inputs (nixpkgs and zig-flake) and deps.nix manually mirrors the three non-lazy Zig dependencies | note |
| Tracy profiling (src/tracy.zig) and C++ client compilation (build.zig:496) are guarded by the lazy tracy dependency and -Denable-tracy=false default | optional_feature |
| On wasm32-wasi builds, std.process.can_spawn is false so Zig compiler toolchain subprocesses (zig env, zig ast-check, BSP, Build-On-Save) are excluded at comptime | build_variant |
| Server.processMessage dispatches LSP requests and notifications generically via Zig comptime inline switch over HandledRequestParams and HandledNotificationParams tags (src/Server.zig:1538, src/Server.zig:1545) | dynamic_dispatch |
| Platform configuration and cache directory env vars (XDG_CONFIG_HOME, XDG_CACHE_HOME, HOME, APPDATA, LOCALAPPDATA) are read inside the external known-folders package rather than ZLS source | dependency_internal |
| src/print_ast.zig::main is a standalone AST inspection tool not wired into build.zig | no_caller_in_repository |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| zls | ZLS has no runtime login, account, or authentication mechanism | ZLS is a local stdio Language Server Protocol server with networking disabled (src/main.zig:40); only CI release publishing authenticates with external release endpoints. | no_login |
| zls | no debug command or launch configuration is declared for zls | no debugger configuration exists in the repository, and native Zig binaries use external debuggers (lldb/gdb) rather than a runtime attach flag convention. | no_debug |
| zls | zig fmt --check . (.github/workflows/main.yml:30), s3cmd upload (.github/workflows/artifacts.yml:76), zig run .github/workflows/prepare_release_payload.zig piped to curl (.github/workflows/artifacts.yml:87), nix flake update --commit-lock-file (build.zig.zon:10), zig build check --watch -fincremental (CONTRIBUTING.md:15), zls help/version/env (src/main.zig:15-17), and standalone AST printer src/print_ast.zig:844 | formatting checks, release uploads, lockfile maintenance, watch checks, and diagnostic/utility subcommands are outside the five command kinds. | other_kind |
|  | publishing releases (.github/workflows/artifacts.yml) and uploading coverage (.github/workflows/coverage.yml) | requires external Cloudflare R2 credentials, a Minisign private key, a Zigtools Releases API token, and a Codecov repository integration. | external_account_required |
| zls | OS config and cache directory environment variables (XDG_CONFIG_HOME, XDG_CACHE_HOME, HOME, APPDATA, LOCALAPPDATA) | read inside the external known-folders dependency called from src/main.zig:129 and src/main.zig:353, whose source lives outside this checkout. | not_established |
| zls | network port of Language server | ZLS does not open a TCP or UDP socket; it communicates over JSON-RPC on stdin and stdout (src/main.zig:559), so port is null rather than undeclared. | not_established |
