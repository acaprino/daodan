# Bandwhich (`bandwhich`)

Written by `python tests/references/case_pages.py` from the references in `examples/bandwhich/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/imsnif/bandwhich |
| commit | 1899870cea8bb377948f05cfea64733ec6ea2cd6 |
| licence | MIT |
| why | Single-crate Rust terminal bandwidth utilization monitor (ratatui + crossterm TUI and --raw CLI mode) with multi-platform OS packet sniffing (libpnet, /proc, lsof, netstat2/sysinfo), background Tokio/Hickory reverse DNS, a build.rs generating shell completions/man page and fetching the Windows Npcap SDK, and feature-gated UI snapshot tests. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 22 |
| flows | 9 |
| flow steps | 43 |
| modules | 1 |
| entry points | 15 |
| routes joined to callers | 0 |
| external calls | 7 |
| stores | 7 |
| declared commands | 13 |
| proposed commands | 2 |
| environment variables | 9 |
| of which secret | 3 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Bandwhich | altro |  |  |  | Cross-platform terminal bandwidth utilization monitor written in Rust: sniffs network packets per interface, maps sockets to OS processes, resolves remote IPs via reverse DNS, renders a responsive ratatui TUI or raw text stream, and ships with a build script, snapshot test suite, and GitHub Actions CI/release workflows. | src, build.rs, Cargo.toml, Cargo.lock, Cross.toml, rustfmt.toml, .github | `[{"at": "Cargo.toml:2", "has": "name = \"bandwhich\""}, {"at": "Cargo.toml:21", "has": "Display current network utilization by process, connection and remote IP/hostname"}]` |  |  |  |  |  |
| Bandwhich application | applicazione |  | Bandwhich | Terminal, Host machine | The bandwhich binary: parses CLI flags, opens OS packet-capture channels and socket tables, spawns sniffer, reverse-DNS, terminal-event, and display threads, and renders either an interactive TUI or timestamped raw output. | src/main.rs, src/cli.rs, src/display, src/network, src/os | `[{"at": "src/main.rs:41", "has": "fn main() -> eyre::Result<()>"}, {"at": "src/main.rs:94", "has": "pub fn start<B>(terminal_backend: B, os_input: OsInputOutput, opts: Opt)"}]` |  |  |  |  |  |
| Build script | altro |  | Bandwhich |  | Cargo build script that compiles src/cli.rs via include!() to generate shell completions and bandwhich.1 man page, and on Windows downloads and extracts Packet.lib from the Npcap SDK archive. | build.rs, Cargo.toml, Cross.toml | `[{"at": "build.rs:8", "has": "fn main()"}, {"at": "build.rs:15", "has": "include!(\"src/cli.rs\")"}]` |  |  |  |  |  |
| Test suite | altro |  | Bandwhich |  | Automated tests using fake packet frames, fake DNS/socket providers, TestBackend, rstest, and insta snapshots covering raw text output, bandwidth formatting, lsof parsing, and feature-gated (ui_test) TUI rendering. | src/tests, src/display/components/snapshots | `[{"at": "src/main.rs:7", "has": "#[cfg(test)]"}, {"at": "src/tests/cases/mod.rs:3", "has": "#[cfg(feature = \"ui_test\")]"}]` |  |  |  |  |  |
| CI and release workflows | altro |  | Bandwhich | Github Actions | GitHub Actions workflows for rustfmt, clippy, and cross-target tests, tagged draft GitHub releases with generated manpage/completion archives, crates.io publishing, PR changelog checks, and Dependabot updates. | .github | `[{"at": ".github/workflows/ci.yaml:1", "has": "name: ci"}, {"at": ".github/workflows/release.yaml:17", "has": "name: release"}]` |  |  |  |  |  |
| CLI and orchestrator | funzionalità |  | Bandwhich application |  | Defines the clap CLI options, initializes optional file logging and the SIGINT handler, switches between raw and interactive TUI mode, and coordinates the display, terminal-event, and per-interface sniffer threads. | src/cli.rs, src/main.rs | `[{"at": "src/cli.rs:10", "has": "pub struct Opt"}, {"at": "src/main.rs:127", "has": "let display_handler = thread::Builder::new()"}]` |  |  |  |  |  |
| Utilization dashboard | schermata |  | Bandwhich application | Terminal | Interactive ratatui TUI showing header totals/rate and elapsed time, responsive Processes, Remote Addresses, and Connections tables over a 5-second rolling window or cumulative totals, and footer hints (Space pause/resume, Tab rearrange tables, DNS visibility), with q to quit. | src/display/mod.rs, src/display/ui.rs, src/display/ui_state.rs, src/display/components | `[{"at": "src/display/ui.rs:130", "has": "pub fn draw(&mut self, paused: bool, elapsed_time: Duration, table_cycle_offset: usize)"}, {"at": "src/display/ui_state.rs:82", "has": "pub struct UIState"}]` |  |  |  |  |  |
| Raw text output | funzionalità |  | Bandwhich application | Terminal | Non-interactive --raw output path using a no-op RawTerminalBackend so stdout stays line-oriented while emitting timestamped process, connection, and remote-address bandwidth records every second. | src/display/raw_terminal_backend.rs, src/display/ui.rs::output_text | `[{"at": "src/display/raw_terminal_backend.rs:20", "has": "pub struct RawTerminalBackend"}, {"at": "src/display/ui.rs:49", "has": "pub fn output_text(&mut self"}]` |  |  |  |  |  |
| Packet sniffer and utilization tracker | funzionalità |  | Bandwhich application |  | Parses raw Ethernet/IPv4/IPv6 frames into TCP and UDP Segments (optionally hiding port 53 DNS traffic), determines upload/download direction from interface IPs, and aggregates byte counts per Connection in Utilization. | src/network/mod.rs, src/network/sniffer.rs, src/network/connection.rs, src/network/utilization.rs | `[{"at": "src/network/sniffer.rs:93", "has": "pub struct Sniffer"}, {"at": "src/network/utilization.rs:13", "has": "pub struct Utilization"}]` |  |  |  |  |  |
| Reverse DNS client | funzionalità |  | Bandwhich application |  | Background Tokio resolver thread wrapping hickory-resolver to perform asynchronous reverse PTR lookups for unresolved remote IPs and cache hostname mappings in an in-memory IpTable. | src/network/dns | `[{"at": "src/network/dns/client.rs:19", "has": "pub struct Client"}, {"at": "src/network/dns/resolver.rs:17", "has": "pub struct Resolver(TokioResolver)"}]` |  |  |  |  |  |
| OS network and socket layer | funzionalità |  | Bandwhich application | Host machine | Discovers active interfaces and opens libpnet datalink channels, polls crossterm terminal events, writes stdout with BrokenPipe handling, and maps open local sockets to processes via /proc (Linux/Android), lsof (macOS/FreeBSD), or netstat2 and sysinfo (Windows). | src/os | `[{"at": "src/os/shared.rs:108", "has": "pub fn get_input("}, {"at": "src/os/linux.rs:11", "has": "pub(crate) fn get_open_sockets() -> OpenSockets"}]` |  |  |  |  |  |
| Log file | filesystem |  | Bandwhich application |  | Optional debug log file created with create_new at the path given to --log-to and written by simplelog::WriteLogger. | src/main.rs::main | `[{"at": "src/main.rs:45", "has": "if let Some(ref log_path) = opts.log_to"}, {"at": "src/main.rs:50", "has": "WriteLogger::init("}]` |  |  |  |  |  |
| Generated man page and completions | filesystem |  | Build script |  | Shell completion scripts and bandwhich.1 man page generated by build.rs into BANDWHICH_GEN_DIR or Cargo OUT_DIR. | build.rs::build_completion_manpage | `[{"at": "build.rs:28", "has": "clap_complete::generate_to(shell, &mut cmd, \"bandwhich\", &gen_dir)"}, {"at": "build.rs:32", "has": "File::create(gen_dir.join(\"bandwhich.1\"))"}]` |  |  |  |  |  |
| Npcap SDK cache | filesystem |  | Build script |  | Windows-only cached archive target/npcap-sdk-1.13.zip and extracted OUT_DIR/npcap_sdk/Packet.lib passed to rustc as a native link search path. | build.rs::download_windows_npcap_sdk | `[{"at": "build.rs:56", "has": "let npcap_sdk_cache_path = cache_dir.join(NPCAP_SDK)"}, {"at": "build.rs:96", "has": "let lib_path = lib_dir.join(\"Packet.lib\")"}]` |  |  |  |  |  |
| User | attore | external |  |  | The person invoking bandwhich in a terminal, controlling the TUI with Space, Tab, and q, or consuming --raw output. |  | `[{"at": "src/main.rs:42", "has": "let opts = Opt::parse()"}]` | src/main.rs:42, src/main.rs:216 |  |  |  |  |
| Terminal | dispositivo | external |  |  | The terminal emulator or TTY hosting bandwhich's alternate-screen TUI, keyboard and resize events, and stdout stream. |  | `[{"at": "src/main.rs:62", "has": "terminal::enable_raw_mode()"}]` | src/main.rs:62, src/main.rs:70, src/os/shared.rs:53 |  |  |  |  |
| Host machine | dispositivo | external |  |  | The Linux, Android, macOS, FreeBSD, or Windows machine providing network interfaces for raw packet capture, OS socket-to-process tables, and SIGINT signals. |  | `[{"at": "src/os/shared.rs:69", "has": "datalink::channel(interface, config)"}]` | src/os/shared.rs:69, src/os/linux.rs:15, src/os/lsof_utils.rs:152, src/os/windows.rs:20 |  |  |  |  |
| DNS server | servizio o API | external |  |  | The system default DNS resolver or the custom IPv4 nameserver specified with --dns-server. |  | `[{"at": "src/network/dns/resolver.rs:41", "has": "self.0.reverse_lookup(ip)"}]` | src/network/dns/resolver.rs:30, src/network/dns/resolver.rs:33, src/network/dns/resolver.rs:41 | provider | reverse DNS lookup server | asynchronous UDP and TCP PTR queries via hickory-resolver |  |
| Npcap distribution server | servizio o API | external |  |  | Hosts the Npcap SDK zip archive downloaded by build.rs on Windows targets to obtain Packet.lib. |  | `[{"at": "build.rs:54", "has": "https://npcap.com/dist/{NPCAP_SDK}"}]` | build.rs:54, build.rs:70 | provider | Windows Npcap SDK archive host | HTTPS GET download of npcap-sdk-1.13.zip during Windows builds |  |
| GitHub | servizio o API | external |  |  | Hosts the imsnif/bandwhich repository, PR metadata, and draft release archives. |  | `[{"at": ".github/workflows/release.yaml:33", "has": "actions/create-release@v1"}]` | .github/workflows/release.yaml:33, .github/workflows/release.yaml:150, .github/workflows/require-changelog-for-PRs.yml:20 | provider | source repository, PR API, and release asset host | repository events, Releases API via GitHub Actions, and PR metadata HTTP GET via curl | github |
| Github Actions | servizio o API | external |  |  | Executes the CI matrix, release builds, PR changelog checks, and crates.io publishing on Ubuntu, macOS, and Windows runners. |  | `[{"at": ".github/workflows/ci.yaml:2", "has": "on:"}]` | .github/workflows/ci.yaml:11, .github/workflows/release.yaml:27 | provider | CI, cross-compilation, release, and crate-publishing runner | workflow YAML triggered on push, pull request, version tags, and GitHub releases | github.actions |
| crates.io | servizio o API | external |  |  | Publishes released versions of the bandwhich crate for installation via cargo install. |  | `[{"at": ".github/workflows/publish-crate.yaml:28", "has": "katyo/publish-crates@v2"}]` | .github/workflows/publish-crate.yaml:28 | provider | Rust crate package registry | cargo publish via katyo/publish-crates@v2 on GitHub release | crates-io |

## 4. Flows

### Live TUI bandwidth monitoring

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | User, CLI and orchestrator, OS network and socket layer, Host machine, Packet sniffer and utilization tracker, Utilization dashboard, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | User | bandwhich started in a terminal without --raw |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Terminal | live bandwidth tables refreshed every second |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | CLI and orchestrator | CLI options and launch command | attiva | src/main.rs:42 | let opts = Opt::parse() |
| 2 | CLI and orchestrator | OS network and socket layer | selected interface and DNS options | chiama | src/main.rs:57 | os::get_input( |
| 3 | Host machine | OS network and socket layer | raw datalink packet frames | legge | src/os/shared.rs:69 | datalink::channel(interface, config) |
| 4 | OS network and socket layer | Packet sniffer and utilization tracker | per-interface frame receivers | trasferisce | src/main.rs:292 | Sniffer::new(iface, frames, show_dns) |
| 5 | Packet sniffer and utilization tracker | CLI and orchestrator | parsed TCP/UDP traffic segments | scrive | src/main.rs:296 | network_utilization.lock().unwrap().ingest(segment) |
| 6 | Host machine | OS network and socket layer | open sockets and owning process metadata | legge | src/os/linux.rs:15 | procfs::process::all_processes() |
| 7 | OS network and socket layer | CLI and orchestrator | LocalSocket to ProcessInfo table | legge | src/main.rs:143 | get_open_sockets() |
| 8 | CLI and orchestrator | Utilization dashboard | 1-second utilization snapshot, socket map, and hostnames | chiama | src/main.rs:160 | ui.update_state(sockets_to_procs, utilization, ip_to_host) |
| 9 | CLI and orchestrator | Utilization dashboard | render request with pause state and table offset | chiama | src/main.rs:171 | ui.draw(paused, elapsed_time, table_cycle_offset) |
| 10 | Utilization dashboard | Terminal | rendered ratatui frame with header, tables, and footer | scrive | src/display/ui.rs:144 | .draw(\|frame\| layout.render(frame, frame.area(), table_cycle_offset)) |

### Background reverse DNS resolution

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico, operativo |
| nodes | CLI and orchestrator, Reverse DNS client, DNS server, Utilization dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | CLI and orchestrator | unresolved remote IPs detected on a display tick when --no-resolve is off |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Utilization dashboard | remote IPs replaced by resolved hostnames on subsequent ticks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI and orchestrator | Reverse DNS client | unresolved remote IP addresses | chiama | src/main.rs:153 | dns_client.resolve(unresolved_ips) |
| 2 | Reverse DNS client | DNS server | asynchronous reverse PTR lookup | chiama | src/network/dns/resolver.rs:41 | self.0.reverse_lookup(ip) |
| 3 | DNS server | Reverse DNS client | resolved hostname answer | trasferisce | src/network/dns/resolver.rs:43 | lookup.answers().first() |
| 4 | Reverse DNS client | CLI and orchestrator | cached IpTable hostname map | legge | src/main.rs:146 | ip_to_host = dns_client.cache() |
| 5 | CLI and orchestrator | Utilization dashboard | resolved remote hostnames for table display | chiama | src/main.rs:160 | ui.update_state(sockets_to_procs, utilization, ip_to_host) |

### Interactive TUI controls and resize

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Terminal, OS network and socket layer, CLI and orchestrator, Utilization dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | user presses Space to pause/resume, Tab to rotate tables, or resizes the terminal |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Terminal | paused banner, rotated table layout, or responsive layout redrawn |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Terminal | Space, Tab, q keypress or window resize | attiva | src/os/shared.rs:54 | Ok(true) => read().ok() |
| 2 | Terminal | OS network and socket layer | polled crossterm Event | legge | src/os/shared.rs:53 | match poll(POLL_TIMEOUT) |
| 3 | OS network and socket layer | CLI and orchestrator | next terminal event | legge | src/main.rs:196 | terminal_events.next() |
| 4 | CLI and orchestrator | Utilization dashboard | redraw with paused state, cycled table offset, or new terminal size | chiama | src/main.rs:268 | ui.draw(paused, elapsed_time, new) |
| 5 | Utilization dashboard | Terminal | updated TUI frame | scrive | src/display/ui.rs:144 | .draw(\|frame\| layout.render(frame, frame.area(), table_cycle_offset)) |

### Raw text output mode

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, CLI and orchestrator, Raw text output, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | User | bandwhich --raw |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Terminal | machine-readable utilization records printed to stdout each second |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | CLI and orchestrator | bandwhich --raw invocation | attiva | src/main.rs:58 | if opts.raw |
| 2 | CLI and orchestrator | Raw text output | aggregated utilization state and stdout writer | chiama | src/main.rs:169 | ui.output_text(&mut write_to_stdout) |
| 3 | Raw text output | Terminal | timestamped process, connection, and remote_address lines | scrive | src/os/shared.rs:96 | writeln!(stdout, "{output}") |

### Optional file debug logging

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | User, CLI and orchestrator, Log file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | User | bandwhich --log-to <path> [-v] |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Log file | new debug log file created and populated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | CLI and orchestrator | --log-to file path and verbosity flags | attiva | src/main.rs:45 | if let Some(ref log_path) = opts.log_to |
| 2 | CLI and orchestrator | Log file | formatted log records via WriteLogger | scrive | src/main.rs:50 | WriteLogger::init( |

### Graceful shutdown on quit or SIGINT

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Host machine, CLI and orchestrator, Utilization dashboard, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Host machine | SIGINT delivered to bandwhich (or user presses q) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Terminal | cursor restored, alternate screen left, and worker threads joined |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Host machine | CLI and orchestrator | SIGINT signal setting running flag to false | attiva | src/main.rs:109 | ctrlc::set_handler(move \|\| |
| 2 | CLI and orchestrator | Utilization dashboard | restore cursor on display thread exit | chiama | src/main.rs:181 | ui.end() |
| 3 | CLI and orchestrator | Terminal | disable raw mode and leave alternate screen | scrive | src/main.rs:76 | terminal::disable_raw_mode() |

### Build-time completions, man page, and Windows Npcap SDK setup

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Build script, Generated man page and completions, Npcap distribution server, Npcap SDK cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Build script | Cargo invokes build.rs before compiling bandwhich |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Generated man page and completions | shell completions and bandwhich.1 written to BANDWHICH_GEN_DIR or OUT_DIR |
| state change | Npcap SDK cache | Packet.lib extracted and linked on Windows targets |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Build script | Generated man page and completions | generated shell completion scripts | scrive | build.rs:28 | clap_complete::generate_to(shell, &mut cmd, "bandwhich", &gen_dir) |
| 2 | Build script | Generated man page and completions | rendered bandwhich.1 man page | scrive | build.rs:34 | manpage.render(&mut manpage_out) |
| 3 | Build script | Npcap distribution server | HTTPS GET for npcap-sdk-1.13.zip (Windows) | chiama | build.rs:70 | request::get(npcap_sdk_download_url, &mut zip_data) |
| 4 | Npcap distribution server | Build script | npcap-sdk-1.13.zip archive bytes | trasferisce | build.rs:70 | request::get(npcap_sdk_download_url, &mut zip_data) |
| 5 | Build script | Npcap SDK cache | cached zip archive in target/ | scrive | build.rs:75 | cache.write_all(&zip_data) |
| 6 | Npcap SDK cache | Build script | cached npcap-sdk-1.13.zip on rebuilds | legge | build.rs:58 | fs::read(&npcap_sdk_cache_path) |
| 7 | Build script | Npcap SDK cache | extracted architecture-specific Packet.lib | scrive | build.rs:99 | io::copy(&mut npcap_lib, &mut lib_file) |

### Continuous integration across targets

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, CI and release workflows, Bandwhich application, Test suite |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push to main, pull request, or manual dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CI and release workflows | format, build, clippy, and test results plus debug binary artifacts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | CI and release workflows | pull request or push to main | attiva | .github/workflows/ci.yaml:3 | pull_request: |
| 2 | CI and release workflows | Bandwhich application | rustfmt, debug build, and clippy across 10 targets and 3 Rust channels | chiama | .github/workflows/ci.yaml:144 | build --verbose --target |
| 3 | CI and release workflows | Test suite | cargo or cross test --all-targets | chiama | .github/workflows/ci.yaml:181 | test --all-targets --target |

### Tagged release packaging and crates.io publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, CI and release workflows, Bandwhich application, Generated man page and completions, crates.io |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | tag vX.Y.Z pushed, then draft release published |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | draft GitHub release populated with 10 platform archives |
| state change | crates.io | new bandwhich crate version published on crates.io |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | CI and release workflows | vX.Y.Z tag push or published release event | attiva | .github/workflows/release.yaml:21 | "v[0-9]+.[0-9]+.[0-9]+" |
| 2 | CI and release workflows | Bandwhich application | stripped release builds for 10 targets | chiama | .github/workflows/release.yaml:128 | build --verbose --release --target |
| 3 | Generated man page and completions | CI and release workflows | generated completions and bandwhich.1 from BANDWHICH_GEN_DIR | legge | .github/workflows/release.yaml:137 | mv "$BANDWHICH_GEN_DIR" "$PKGDIR" |
| 4 | CI and release workflows | GitHub | tar.gz and zip release archives uploaded to draft release | scrive | .github/workflows/release.yaml:150 | actions/upload-release-asset@v1 |
| 5 | CI and release workflows | crates.io | published bandwhich crate package | scrive | .github/workflows/publish-crate.yaml:28 | katyo/publish-crates@v2 |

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

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bandwhich | module | app | tui | yes | . | cargo | Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.88.0", "declared_in": "Cargo.toml:20"}, {"tool": "rust-edition", "version": "2021", "declared_in": "Cargo.toml:13"}]` | rust, cargo, cargo-features, build-script, ratatui, crossterm, clap, clap-verbosity-flag, clap_complete, clap_mangen, tokio, hickory-resolver, pnet, procfs, lsof, netstat2, sysinfo, ctrlc, chrono, simplelog, log, eyre, thiserror, itertools, once_cell, derive_more, strum, unicode-width, regex, http_req, zip, insta, rstest, packet-builder, cargo-test, cross, github.actions | Terminal bandwidth utilization monitor that shows current network use by process, connection and remote host, in a Ratatui interface or a raw text mode. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | url | used_by | registry |
| --- | --- | --- | --- | --- | --- |
| DNS server | servizio o API | src/network/dns/resolver.rs:30, src/network/dns/resolver.rs:33 |  | src/network/dns/resolver.rs::Resolver |  |
| Npcap distribution server | servizio o API | build.rs:54 | https://npcap.com/dist/npcap-sdk-1.13.zip | build.rs::download_windows_npcap_sdk |  |
|  | servizio o API | .github/workflows/release.yaml:33, .github/workflows/release.yaml:150, .github/workflows/require-changelog-for-PRs.yml:20 | https://api.github.com/repos/imsnif/bandwhich/pulls | .github/workflows/release.yaml, .github/workflows/require-changelog-for-PRs.yml | github |
| GitHub (packet-builder git dev-dependency) | servizio o API | Cargo.toml:63, Cargo.lock | https://github.com/cyqsimon/packet_builder.git | Cargo.toml | github |
|  | servizio o API | .github/workflows/ci.yaml:1, .github/workflows/release.yaml:17, .github/workflows/publish-crate.yaml:7, .github/workflows/require-changelog-for-PRs.yml:1 |  | .github/workflows/ci.yaml, .github/workflows/release.yaml, .github/workflows/publish-crate.yaml, .github/workflows/require-changelog-for-PRs.yml | github.actions |
|  | servizio o API | .github/workflows/publish-crate.yaml:28 |  | .github/workflows/publish-crate.yaml | crates-io |
| Terminal | dispositivo | src/main.rs:62, src/os/shared.rs:53 |  | src/main.rs::main, src/display/ui.rs::Ui, src/os/shared.rs::TerminalEvents |  |
| Host machine | dispositivo | src/os/shared.rs:69, src/os/linux.rs:15, src/os/lsof_utils.rs:152, src/os/windows.rs:20 |  | src/os/shared.rs::get_datalink_channel, src/os/linux.rs::get_open_sockets, src/os/lsof_utils.rs::run, src/os/windows.rs::get_open_sockets |  |

## 9. Entry points

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| bandwhich | src/main.rs::main | src/main.rs:41 | the bandwhich binary; parses Opt, sets up optional file logging and OS packet capture, and runs either RawTerminalBackend or CrosstermBackend TUI |

### build_script

| module | what | symbol | at |
| --- | --- | --- | --- |
| bandwhich | generates shell completions and bandwhich.1 man page from src/cli.rs into BANDWHICH_GEN_DIR or OUT_DIR, and on Windows downloads/extracts npcap-sdk-1.13.zip Packet.lib | build.rs::main | build.rs:8 |

### cli

| module | command | role | handler | at |
| --- | --- | --- | --- | --- |
| bandwhich | bandwhich | monitor network bandwidth utilization by process, connection, and remote address in interactive TUI or --raw text mode | src/main.rs::main | src/cli.rs:10 |

### screen

| name | module | title | at |
| --- | --- | --- | --- |
| Utilization dashboard | bandwhich | bandwhich | src/display/ui.rs:130 |

### event

| name | kind | module | handler | at |
| --- | --- | --- | --- | --- |
| SIGINT | signal | bandwhich | src/main.rs::start | src/main.rs:109 |
| crossterm keyboard (q, Space, Tab) and terminal Resize events | terminal_event | bandwhich | src/main.rs::start | src/main.rs:201 |
| per-interface libpnet datalink frame capture | packet_capture | bandwhich | src/network/sniffer.rs::next | src/main.rs:295 |

### test

| module | at | symbol | runner | tests | note |
| --- | --- | --- | --- | --- | --- |
| bandwhich | src/display/components/display_bandwidth.rs:96 | src/display/components/display_bandwidth.rs::tests | cargo test | 1 | insta snapshot test for DisplayBandwidth across all four UnitFamily variants |
| bandwhich | src/os/lsof_utils.rs:180 | src/os/lsof_utils.rs::tests | cargo test | 10 | compiled only on macOS and FreeBSD (src/os/mod.rs:7) |
| bandwhich | src/tests/cases/raw_mode.rs:50 | src/tests/cases/raw_mode.rs::one_ip_packet_of_traffic | cargo test | 13 | end-to-end --raw mode snapshot tests with synthetic packets and fake OS input |
| bandwhich | src/tests/cases/ui.rs:29 | src/tests/cases/ui.rs::basic_startup | cargo test | 30 | ratatui TUI snapshot tests (16 #[test] and 14 #[rstest], with layout expanding 5 #[case] variants) gated behind --features ui_test (src/tests/cases/mod.rs:3) |

### workflow

| module | what | at |
| --- | --- | --- |
| bandwhich | CI on push to main, pull requests, and workflow_dispatch: get MSRV, rustfmt check, and build/clippy/test matrix across 10 targets and 3 Rust channels | .github/workflows/ci.yaml:2 |
| bandwhich | draft GitHub release on vX.Y.Z tags: builds stripped binaries plus completions and man page across 10 targets and uploads archives | .github/workflows/release.yaml:18 |
| bandwhich | publishes bandwhich to crates.io when a GitHub release is published | .github/workflows/publish-crate.yaml:8 |
| bandwhich | checks non-Dependabot pull requests for a matching CHANGELOG.md entry referencing the PR number and submitter | .github/workflows/require-changelog-for-PRs.yml:3 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | method | to | url | caller | at | note |
| --- | --- | --- | --- | --- | --- | --- |
| dns |  | DNS server |  | src/network/dns/resolver.rs::Resolver | src/network/dns/resolver.rs:41 | asynchronous reverse PTR lookup using system resolver or --dns-server |
| process_spawn |  | Host machine |  | src/os/lsof_utils.rs::run | src/os/lsof_utils.rs:152 | macOS and FreeBSD only: runs lsof -n -P -i4 -i6 +c 0 to map open TCP/UDP sockets to processes |
| http | GET | Npcap distribution server | https://npcap.com/dist/npcap-sdk-1.13.zip | build.rs::download_windows_npcap_sdk | build.rs:70 | Windows build-time download when target/npcap-sdk-1.13.zip is not yet cached |
| http | GET | GitHub | https://api.github.com/repos/imsnif/bandwhich/pulls/${PR_NUMBER} | .github/workflows/require-changelog-for-PRs.yml | .github/workflows/require-changelog-for-PRs.yml:20 | fetches the PR author login for changelog validation |
| http | POST | GitHub | https://api.github.com/repos/imsnif/bandwhich/releases | .github/workflows/release.yaml | .github/workflows/release.yaml:33 | creates a draft GitHub release via actions/create-release@v1 |
| http | POST | GitHub | ${{ needs.create-release.outputs.upload_url }} | .github/workflows/release.yaml | .github/workflows/release.yaml:150 | uploads platform tar.gz and zip archives via actions/upload-release-asset@v1 |
| http | PUT | crates.io | https://crates.io/api/v1/crates/new | .github/workflows/publish-crate.yaml | .github/workflows/publish-crate.yaml:28 | publishes the bandwhich crate via katyo/publish-crates@v2 |

## 12. Stores

| store | kind | declared_in | path_note | writes | reads |
| --- | --- | --- | --- | --- | --- |
| Debug log file | filesystem | src/main.rs:45 | user-specified path passed via --log-to <LOG_TO>, opened with create_new(true) | src/main.rs:50 |  |
| Network utilization buffer | memory | src/main.rs:124 | Arc<Mutex<Utilization>> written by per-interface sniffer threads and cloned/reset every second by display_handler | src/main.rs:296, src/main.rs:142 | src/main.rs:142 |
| Reverse DNS cache | memory | src/network/dns/client.rs:31 | Arc<Mutex<IpTable>> inside dns::Client caching resolved IP-to-hostname entries | src/network/dns/client.rs:51 | src/network/dns/client.rs:84 |
| UI rolling history | memory | src/display/ui_state.rs:93 | VecDeque<UtilizationData> of up to RECALL_LENGTH=5 seconds (or cumulative totals with --total-utilization) inside UIState | src/display/ui_state.rs:107 | src/display/ui_state.rs:121 |
| Generated man page and completions | filesystem | build.rs:21 | shell completion files and bandwhich.1 written by build.rs into BANDWHICH_GEN_DIR (fallback OUT_DIR) | build.rs:28, build.rs:34 | .github/workflows/release.yaml:137 |
| Windows Npcap SDK cache | filesystem | build.rs:56 | target/npcap-sdk-1.13.zip cache and extracted OUT_DIR/npcap_sdk/Packet.lib on Windows builds | build.rs:75, build.rs:99 | build.rs:58 |
| Insta snapshot baselines | filesystem | src/tests/cases/raw_mode.rs:64 | 73 committed .snap files under src/display/components/snapshots/ and src/tests/cases/snapshots/ compared by insta::assert_snapshot! |  | src/display/components/display_bandwidth.rs:127, src/tests/cases/raw_mode.rs:64, src/tests/cases/ui.rs:40 |

## 13. Configuration

| name | at | keys |
| --- | --- | --- |
| Cargo features | Cargo.toml:23 | default, ui_test |
| Release profile | Cargo.toml:81 | codegen-units, opt-level, lto, panic, strip |
| Cross environment passthrough | Cross.toml:1 | passthrough |
| CLI options | src/cli.rs:10 | interface, raw, no_resolve, show_dns, dns_server, log_to, verbosity, processes, connections, addresses, unit_family, total_utilization |
| Build-time output directory override | build.rs:21 | BANDWHICH_GEN_DIR |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | shell | env | runner | scope | before | needs | note | in_daodan | from_docs | configured_in | surface | interactive | port |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | bandwhich |  | . | ${{ matrix.cargo }}, test, --all-targets, --target, ${{ matrix.target }} | ci | dichiarato | .github/workflows/ci.yaml:181 | test --all-targets --target | Runs the default Cargo test suite across the 10-target CI matrix using cargo or cross. | yes | `{"INSTA_UPDATE": "new"}` | cargo test | unit | `[{"root": ".", "argv": ["${{ matrix.cargo }}", "build", "--verbose", "--target", "${{ matrix.target }}"], "declared_in": ".github/workflows/ci.yaml:144"}, {"root": ".", "argv": ["${{ matrix.cargo }}", "clippy", "--all-targets", "--target", "${{ matrix.target }}", "--", "-D", "warnings"], "declared_in": ".github/workflows/ci.yaml:160"}]` | `{"env": [{"name": "RUST_BACKTRACE", "at": ".github/workflows/ci.yaml:59"}, {"name": "SCCACHE_GHA_ENABLED", "at": ".github/workflows/ci.yaml:56"}, {"name": "RUSTC_WRAPPER", "at": ".github/workflows/ci.yaml:57"}], "tools": [{"name": "Rust toolchain (MSRV 1.88.0, stable, or nightly)", "at": ".github/workflows/ci.yaml:117"}, {"name": "cross (for Android and Linux aarch64/armv7 targets)", "at": ".github/workflows/ci.yaml:136"}, {"name": "Npcap (on Windows runners)", "at": ".github/workflows/ci.yaml:168"}]}` | Runs display_bandwidth (1), raw_mode (13), and on macOS/FreeBSD lsof_utils (10); does not enable --features ui_test. On Windows, CI first installs Npcap OEM silently. | not measured |  |  |  |  |  |
| tests | bandwhich |  | . | cargo, test | project | dichiarato | CONTRIBUTING.md:7 | To run tests: `cargo test` | Runs the default unit and raw-mode snapshot tests locally. |  |  | cargo test | unit |  | `{"tools": [{"name": "Rust toolchain with Cargo (rust-version 1.88.0)", "at": "Cargo.toml:20"}]}` | UI snapshot tests in src/tests/cases/ui.rs are disabled unless --features ui_test is passed (Cargo.toml:26). | not measured | yes | Cargo.toml:61 |  |  |  |
| starts | bandwhich | Utilization dashboard | . | cargo, run | project | dichiarato | CONTRIBUTING.md:5 | `cargo run` | Compiles and launches the interactive bandwhich TUI monitoring network utilization across active interfaces. |  |  |  |  |  | `{"tools": [{"name": "Rust toolchain with Cargo (rust-version 1.88.0)", "at": "Cargo.toml:20"}, {"name": "elevated packet-capture privileges (sudo/capabilities on Linux, sudo on macOS/FreeBSD, Administrator + Npcap on Windows)", "at": "README.md:124"}]}` | Terminal TUI application listening on no port; CONTRIBUTING.md:5 also notes passing -- -i <interface> and running with sudo when needed. | not measured | yes | Cargo.toml:2 | tui | yes |  |
| starts | bandwhich | Utilization dashboard | . | sudo, bandwhich | project | dichiarato | README.md:151 | sudo bandwhich | Starts the installed bandwhich TUI with root privileges to sniff packets and inspect all process sockets. |  |  |  |  |  | `{"commands": [{"name": "cargo build --release", "at": "README.md:99"}], "tools": [{"name": "sudo", "at": "README.md:151"}]}` | Terminal TUI listening on no port; README.md:161-162 note preserving PATH or passing $(command -v bandwhich) when installed in a user home directory. | not measured | yes |  | tui | yes |  |
| starts | bandwhich | Utilization dashboard | . | bandwhich | project | dichiarato | README.md:138 | bandwhich | Starts the bandwhich TUI as an unprivileged user after assigning Linux capabilities with setcap. |  |  |  |  | `[{"root": ".", "argv": ["sudo", "setcap", "cap_sys_ptrace,cap_dac_read_search,cap_net_raw,cap_net_admin+ep", "$(command -v bandwhich)"], "declared_in": "README.md:136"}]` | `{"commands": [{"name": "cargo build --release", "at": "README.md:99"}]}` | Terminal TUI listening on no port. | not measured | yes |  | tui | yes |  |
| builds | bandwhich |  | . | ${{ matrix.cargo }}, build, --verbose, --target, ${{ matrix.target }} | ci | dichiarato | .github/workflows/ci.yaml:144 | build --verbose --target | Builds the debug bandwhich binary and runs build.rs across the 10-target CI matrix. | yes |  |  |  |  | `{"env": [{"name": "RUST_BACKTRACE", "at": ".github/workflows/ci.yaml:59"}, {"name": "SCCACHE_GHA_ENABLED", "at": ".github/workflows/ci.yaml:56"}, {"name": "RUSTC_WRAPPER", "at": ".github/workflows/ci.yaml:57"}], "tools": [{"name": "Rust toolchain (MSRV 1.88.0, stable, or nightly)", "at": ".github/workflows/ci.yaml:117"}, {"name": "cross (for Android and Linux aarch64/armv7 targets)", "at": ".github/workflows/ci.yaml:136"}]}` |  | not measured |  |  |  |  |  |
| builds | bandwhich |  | . | ${{ matrix.cargo }}, build, --verbose, --release, --target, ${{ matrix.target }} | ci | dichiarato | .github/workflows/release.yaml:128 | build --verbose --release --target | Builds the stripped release binary and generates shell completions and bandwhich.1 into BANDWHICH_GEN_DIR for release packaging. | yes | `{"RUSTFLAGS": "-C strip=symbols"}` |  |  | `[{"root": ".", "argv": ["mkdir", "-p", "\"$BANDWHICH_GEN_DIR\""], "declared_in": ".github/workflows/release.yaml:127"}]` | `{"env": [{"name": "BANDWHICH_GEN_DIR", "at": ".github/workflows/release.yaml:50"}, {"name": "RUST_BACKTRACE", "at": ".github/workflows/release.yaml:49"}], "tools": [{"name": "Rust stable toolchain", "at": ".github/workflows/release.yaml:104"}, {"name": "cross (for Android and Linux aarch64/armv7 targets)", "at": ".github/workflows/release.yaml:116"}]}` |  | not measured |  |  |  |  |  |
| builds | bandwhich |  | . | cargo, build, --release | project | dichiarato | README.md:99 | cargo build --release | Builds the optimized release binary target/release/bandwhich(.exe) and runs build.rs. |  |  |  |  |  | `{"tools": [{"name": "Rust toolchain with Cargo (rust-version 1.88.0)", "at": "Cargo.toml:20"}]}` |  | not measured | yes | Cargo.toml:81 |  |  |  |
| builds | bandwhich |  | . | cross, build, --release, --target, aarch64-linux-android | project | dichiarato | README.md:119 | cross build --release --target aarch64-linux-android | Cross-compiles the release binary for aarch64 Android using cross. |  |  |  |  | `[{"root": ".", "argv": ["cargo", "install", "--git", "https://github.com/cross-rs/cross.git", "cross"], "declared_in": "README.md:118"}]` | `{"tools": [{"name": "cross", "at": "README.md:118"}]}` |  | not measured | yes | Cross.toml:1 |  |  |  |
| prepares | bandwhich |  | . | Invoke-WebRequest, -Uri, $env:NPCAP_OEM_URL, -OutFile, $env:TEMP/npcap-oem.exe | ci | dichiarato | .github/workflows/ci.yaml:168 | Invoke-WebRequest -Uri | Downloads the Npcap OEM installer on Windows CI runners. |  |  |  |  |  | `{"env": [{"name": "NPCAP_OEM_URL", "at": ".github/workflows/ci.yaml:166"}]}` | The silent install line is .github/workflows/ci.yaml:171; skipped on forked pull requests that lack the repository secret. | not measured |  |  |  |  |  |
| prepares | bandwhich |  | . | cargo, install, --git, https://github.com/cross-rs/cross.git, cross | project | dichiarato | README.md:118 | cargo install --git https://github.com/cross-rs/cross.git cross | Installs cross from git HEAD for cross-compiling targets such as aarch64-linux-android. |  |  |  |  |  | `{"tools": [{"name": "Rust toolchain with Cargo", "at": "Cargo.toml:20"}]}` |  | not measured | yes |  |  |  |  |
| prepares | bandwhich |  | . | sudo, setcap, cap_sys_ptrace,cap_dac_read_search,cap_net_raw,cap_net_admin+ep, $(command -v bandwhich) | project | dichiarato | README.md:136 | sudo setcap cap_sys_ptrace,cap_dac_read_search,cap_net_raw,cap_net_admin+ep | Assigns Linux capabilities to the installed bandwhich binary so unprivileged users can sniff packets and read /proc sockets. | yes |  |  |  |  | `{"commands": [{"name": "cargo build --release", "at": "README.md:99"}], "tools": [{"name": "setcap and sudo on Linux", "at": "README.md:136"}]}` |  | not measured | yes |  |  |  |  |
| prepares | bandwhich |  | . | $env:TEMP/npcap-oem.exe, /S | ci | dichiarato | .github/workflows/ci.yaml:171 | npcap-oem.exe" /S | Silently installs Npcap OEM on Windows CI runners. |  |  |  |  | `[{"root": ".", "argv": ["Invoke-WebRequest", "-Uri", "$env:NPCAP_OEM_URL", "-OutFile", "$env:TEMP/npcap-oem.exe"], "declared_in": ".github/workflows/ci.yaml:168"}]` |  |  | not measured |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | runner | scope | rests_on | needs | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | bandwhich | Utilization dashboard | . | cargo, test, --features, ui_test | proposal | proposto | Runs the 30 ratatui TUI snapshot tests against TestBackend alongside the default test suite. | The 30 ratatui TUI snapshot tests in src/tests/cases/ui.rs are gated behind the opt-in ui_test Cargo feature and no CI workflow or doc command enables it. | tui | cargo test | ui | Cargo.toml:26, src/tests/cases/mod.rs:3, src/tests/cases/ui.rs:29 | `{"tools": [{"name": "Rust toolchain with Cargo (rust-version 1.88.0)", "at": "Cargo.toml:20"}]}` | not measured |
| starts | bandwhich | Raw text output | . | cargo, run, --, --raw | proposal | proposto | Runs bandwhich in non-interactive --raw mode printing timestamped process, connection, and remote-address bandwidth lines to stdout. | CONTRIBUTING.md documents cargo run for development and src/cli.rs:17 defines --raw for non-interactive pipeable output, but no file writes the combined invocation. |  |  |  | src/cli.rs:17, src/main.rs:58, CONTRIBUTING.md:5 | `{"tools": [{"name": "Rust toolchain with Cargo (rust-version 1.88.0)", "at": "Cargo.toml:20"}, {"name": "elevated packet-capture privileges", "at": "README.md:124"}]}` | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BANDWHICH_GEN_DIR | Directory where build.rs writes generated shell completions and bandwhich.1 instead of Cargo OUT_DIR. | no | bandwhich | builds, release | build.rs:21, Cross.toml:2, .github/workflows/release.yaml:127 | no | build.rs:22 | `[{"where": "ci", "at": ".github/workflows/release.yaml:50", "how": "literal"}]` | custom output directory for generated shell completions and bandwhich.1 man page |
| INSTA_UPDATE | Configures insta to emit .snap.new files for failed snapshot tests so CI can upload them as artifacts. | no | bandwhich | tests | .github/workflows/ci.yaml:180 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:180", "how": "literal"}]` | writing .snap.new files on snapshot mismatch in CI |
| RUST_BACKTRACE | Enables Rust stack backtraces on panics in CI test and release jobs. | no | bandwhich | tests, builds, release | .github/workflows/ci.yaml:59, .github/workflows/release.yaml:49 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:59", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release.yaml:49", "how": "literal"}]` | panic backtraces in CI logs |
| RUSTFLAGS | Passes -C strip=symbols to rustc during release builds. | no | bandwhich | builds, release | .github/workflows/release.yaml:125 | no |  | `[{"where": "ci", "at": ".github/workflows/release.yaml:125", "how": "literal"}]` | stripping debug symbols in release builds |
| SCCACHE_GHA_ENABLED | Enables sccache GitHub Actions caching on native cargo CI jobs. | no |  | tests, builds | .github/workflows/ci.yaml:56 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:56", "how": "literal"}]` | GitHub Actions sccache backend |
| RUSTC_WRAPPER | Sets sccache as Cargo's rustc wrapper on non-cross CI jobs. | no |  | tests, builds | .github/workflows/ci.yaml:57 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:57", "how": "literal"}]` | sccache build caching in CI |
| NPCAP_OEM_URL | Secret URL of the silent-installable Npcap OEM executable required to run tests on Windows CI runners. | yes |  | prepares, tests | .github/workflows/ci.yaml:168 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:166", "how": "secret"}]` | unattended Npcap installation on Windows CI runners |
| GITHUB_TOKEN | GitHub token used by release.yaml to create draft GitHub releases and upload release archives. | yes |  | release | .github/workflows/release.yaml:35, .github/workflows/release.yaml:152 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yaml:35", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yaml:152", "how": "secret"}]` |  |
| CARGO_REGISTRY_TOKEN | crates.io API token passed as registry-token to katyo/publish-crates@v2 when publishing a release. | yes |  | release | .github/workflows/publish-crate.yaml:30 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-crate.yaml:30", "how": "secret"}]` |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| res/ is not owned by a node | project logos (res/bandwhich.svg, res/bandwhich-inkscape.svg) and README demo animation (res/demo.gif), not embedded in or read by the binary |
| top-level Markdown files and .gitignore are not owned by a node | documentation, licence, changelog, and git metadata (README.md, INSTALL.md, CONTRIBUTING.md, CHANGELOG.md, CODE_OF_CONDUCT.md, LICENSE.md, .gitignore) |
| macOS/FreeBSD lsof and Windows netstat2/sysinfo socket lookups are not drawn as separate flows | src/os/lsof.rs (spawning lsof in src/os/lsof_utils.rs:152) and src/os/windows.rs (calling netstat2::get_sockets_info at line 20) implement the same get_open_sockets contract as src/os/linux.rs behind cfg gates (src/os/mod.rs:1-11) |
| PR changelog enforcement and Dependabot automation are not drawn as separate flows | .github/workflows/require-changelog-for-PRs.yml and .github/dependabot.yml are repository housekeeping inside CI and release workflows |

### Of the graph

| what | why |
| --- | --- |
| no HTTP routes | bandwhich is a native terminal utility; its entry points are the CLI, crossterm keyboard/resize events, SIGINT, and libpnet datalink packet streams |
| UI snapshot tests are excluded by default | src/tests/cases/mod.rs:3 gates pub mod ui behind #[cfg(feature = "ui_test")], which is not enabled in Cargo.toml default features |
| individual #[test] and #[rstest] functions are counted per module | 54 tests across 4 modules (1 display_bandwidth, 10 macOS/FreeBSD lsof_utils, 13 raw_mode, 30 ui_test) |
| OS socket-lookup modules are mutually exclusive by target OS | src/os/mod.rs:1-11 compiles linux.rs on Linux/Android, lsof.rs and lsof_utils.rs on macOS/FreeBSD, and windows.rs on Windows |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | bandwhich has no user login or authentication | A local terminal network monitor; elevated OS privileges (sudo, Linux capabilities, or Administrator rights) are needed for packet capture, and credentials exist only as CI workflow secrets. | no_login |
| bandwhich | no debug command or configuration | No .vscode or debugger launch configuration exists, and Rust has no runtime attach convention like node --inspect; --log-to with -v only writes log files. | no_debug |
| bandwhich | format, lint, crate release, PR changelog check, and downstream install commands | cargo fmt --all -- --check (.github/workflows/ci.yaml:47) and cargo fmt -- --check (CONTRIBUTING.md:9) check formatting; ${{ matrix.cargo }} clippy --all-targets --target ${{ matrix.target }} -- -D warnings (.github/workflows/ci.yaml:160) runs lint; katyo/publish-crates@v2 (.github/workflows/publish-crate.yaml:28) publishes to crates.io; .github/workflows/require-changelog-for-PRs.yml validates CHANGELOG.md; INSTALL.md lists downstream package-manager installs (pacman, cave, nix-env, xbps-install, dnf, brew, port, pkg, cargo install bandwhich). | other_kind |
|  | no separate whole-system start beyond the bandwhich crate | The system is a single Rust binary; starting bandwhich (cargo run, sudo bandwhich, or bandwhich) starts the whole system. | not_established |
| bandwhich | Cargo-supplied build variables and OS TEMP are omitted from environment | OUT_DIR (build.rs:22, build.rs:95), CARGO_MANIFEST_DIR (build.rs:55), and Windows TEMP (.github/workflows/ci.yaml:168) are provided by Cargo or the OS rather than set by a user. | not_established |
