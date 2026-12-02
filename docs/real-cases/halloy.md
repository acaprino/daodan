# Halloy (`halloy`)

Written by `python tests/references/case_pages.py` from the references in `examples/halloy/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/squidowl/halloy |
| commit | 72450be0f53b91ba87ca2eba360539bd4b251ae4 |
| licence | GPL-3.0-or-later |
| why | Cross-platform native desktop IRC client in Rust (Iced GUI) built as a five-crate Cargo workspace with an embedded SQLite FTS5 history store, local IPC, OS keyring integration, IRCv3/TLS/WebSocket/Tor networking, filehost uploads, link previews, and a Bun/VitePress documentation site. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 54 |
| flows | 23 |
| flow steps | 132 |
| modules | 6 |
| entry points | 61 |
| routes joined to callers | 0 |
| external calls | 19 |
| stores | 21 |
| declared commands | 32 |
| proposed commands | 1 |
| environment variables | 28 |
| of which secret | 6 |
| logins | 3 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Halloy | altro |  |  |  | Cross-platform native desktop IRC client written in Rust with Iced, including its embedded SQLite history database, VitePress documentation site, packaging scripts, and GitHub Actions automation. | . | `[{"at": "Cargo.toml:2", "has": "name = \"halloy\""}, {"at": "README.md:1", "has": "Halloy - IRC Client"}]` |  |  |  |  |  |
| Desktop client | applicazione |  | Halloy | Desktop computer | Native multi-window Iced IRC desktop application supporting IRCv3, TLS/WebSocket/proxy/Tor connections, SASL/NickServ authentication, DCC file transfers, filehost uploads, link previews, local IPC, and notifications. | src, data, ipc, irc, build.rs, config.toml, fonts, sounds, Cargo.toml, Cargo.lock, VERSION, NIGHTLY | `[{"at": "src/main.rs:142", "has": "iced::daemon("}, {"at": "Cargo.toml:16", "has": "members = [\"data\", \"ipc\", \"irc\", \"irc/proto\"]"}]` |  |  |  |  |  |
| History database | database |  | Halloy | SQLite, Desktop computer | Embedded SQLite database (history.sqlite3) in WAL mode with FTS5 full-text search, background writer/reader workers, and automatic migration from legacy compressed JSON history archives. | data/src/history/database.rs, data/src/history/storage.rs, data/src/history/storage, data/src/history/legacy.rs, data/src/history/search.rs, data/src/history/model.rs, data/src/history/metadata.rs, data/src/history/filter.rs, data/src/history/reroute.rs | `[{"at": "data/src/history/database.rs:16", "has": "history.sqlite3"}, {"at": "data/src/history/storage/worker.rs:243", "has": "Connection::open(path.join(database::FILE_NAME))"}]` |  |  |  |  |  |
| Documentation site | applicazione |  | Halloy | Browser, Github Pages | Static VitePress documentation website built with Bun covering installation, TOML configuration, IRC commands, and user guides for halloy.chat and nightly.halloy.chat. | docs | `[{"at": "docs/package.json:6", "has": "\"vitepress\""}, {"at": "docs/.vitepress/config.mts:132", "has": "title: \"Halloy\""}]` |  |  |  |  |  |
| Packaging and installers | altro |  | Halloy |  | Platform build and packaging scripts, Inno Setup Windows installer definition, Flatpak manifest, desktop entry, macOS app bundle template, and app icon/theme assets. | scripts, inno, assets, build.rs, data/build.rs | `[{"at": "scripts/package-linux.sh:31", "has": "package() {"}, {"at": "scripts/build-macos.sh:28", "has": "cargo build --profile $PROFILE"}, {"at": "scripts/build-windows-installer.sh:4", "has": "inno/halloy.iss"}]` |  |  |  |  |  |
| Repository automation | altro |  | Halloy | Github Actions | GitHub Actions CI, documentation check/deploy, nightly/release packaging and signing, checksum generation, daily RustSec audit, spell check, changelog check, and Dependabot configuration. | .github, .config | `[{"at": ".github/workflows/build.yml:1", "has": "name: Build"}, {"at": ".github/workflows/release.yml:1", "has": "name: \"Release\""}]` |  |  |  |  |  |
| Welcome screen | schermata |  | Desktop client | Desktop computer | First-run onboarding screen shown when config.toml is absent; creates an initial config.toml with a random nickname and offers buttons to open the config folder, docs website, or reload config. | src/screen/welcome.rs | `[{"at": "src/screen/welcome.rs:29", "has": "Config::create_initial_config()"}, {"at": "src/screen/welcome.rs:90", "has": "Welcome to Halloy!"}]` |  |  |  |  |  |
| Help screen | schermata |  | Desktop client | Desktop computer | Startup error recovery screen shown when config.toml cannot be parsed or loaded, displaying the error details with buttons to open the config folder, open docs, or retry loading. | src/screen/help.rs | `[{"at": "src/screen/help.rs:85", "has": "Error reading configuration file"}, {"at": "src/main.rs:385", "has": "Screen::Help(screen::Help::new(error))"}]` |  |  |  |  |  |
| Dashboard | schermata |  | Desktop client | Desktop computer | Main multi-pane and multi-window workspace hosting the server/channel sidebar, split pane grid, pop-out windows, command bar palette, reaction picker, and message redaction dialog. | src/screen/dashboard.rs, src/screen/dashboard/sidebar.rs, src/screen/dashboard/sidebar/collapse.rs, src/screen/dashboard/pane.rs, src/screen/dashboard/command_bar.rs, src/screen/dashboard/modal.rs, src/screen/dashboard/modal/reaction.rs, src/screen/dashboard/modal/redaction.rs, src/buffer.rs, src/buffer/empty.rs, src/buffer/context_menu.rs | `[{"at": "src/screen/dashboard.rs:56", "has": "pub struct Dashboard"}, {"at": "src/screen/dashboard/sidebar.rs:105", "has": "pub struct Sidebar"}]` |  |  |  |  |  |
| Chat buffers | schermata |  | Dashboard | Desktop computer | Channel, direct-message query, and server status panes showing IRC message feeds, topic bars, nicklists, typing indicators, inline link/image previews, slash command input, and /exec shell integration. | src/buffer/channel.rs, src/buffer/channel/topic.rs, src/buffer/query.rs, src/buffer/server.rs, src/buffer/input_view.rs, src/buffer/input_view/completion.rs, src/buffer/input_view/exec.rs, src/buffer/scroll_view.rs, src/buffer/message_view.rs, src/buffer/message_focus.rs, src/buffer/typing.rs | `[{"at": "src/buffer/channel.rs:284", "has": "pub struct Channel"}, {"at": "src/buffer/query.rs:209", "has": "pub struct Query"}, {"at": "src/buffer/server.rs:387", "has": "pub struct Server"}]` |  |  |  |  |  |
| Message search | schermata |  | Dashboard | Desktop computer | Internal buffer for querying persisted IRC chat history via SQLite FTS5 and jumping directly to matching messages. | src/buffer/search.rs | `[{"at": "src/buffer/search.rs:62", "has": "pub struct Search"}, {"at": "src/buffer/search.rs:529", "has": "Search messages"}]` |  |  |  |  |  |
| File transfers view | schermata |  | Dashboard | Desktop computer | Internal buffer listing incoming and outgoing DCC file transfers with controls to choose a save path, approve, cancel, and clear transfers. | src/buffer/file_transfers.rs | `[{"at": "src/buffer/file_transfers.rs:66", "has": "pub struct FileTransfers"}, {"at": "src/screen/dashboard/pane.rs:152", "has": "File Transfers"}]` |  |  |  |  |  |
| Channel discovery | schermata |  | Dashboard | Desktop computer | Internal buffer displaying IRC server channel lists fetched via LIST with live filtering and click-to-join actions. | src/buffer/channel_discovery.rs, data/src/channel_discovery.rs | `[{"at": "src/buffer/channel_discovery.rs:37", "has": "pub struct ChannelDiscovery"}, {"at": "src/buffer/channel_discovery.rs:410", "has": "Fetch Channels"}]` |  |  |  |  |  |
| Config editor | schermata |  | Dashboard | Desktop computer | Built-in TOML configuration editor pane that reads and saves config.toml directly and triggers live configuration reload. | src/buffer/config_editor.rs | `[{"at": "src/buffer/config_editor.rs:68", "has": "pub struct ConfigEditor"}, {"at": "src/buffer/config_editor.rs:215", "has": "tokio::fs::write(Config::path(), contents)"}]` |  |  |  |  |  |
| Logs and feeds | schermata |  | Dashboard | Desktop computer | Internal buffers presenting application log records, aggregated Highlights, and Channel Monitor message feeds. | src/buffer/logs.rs, src/buffer/message_feed.rs | `[{"at": "src/buffer/logs.rs:122", "has": "pub struct Logs"}, {"at": "src/buffer/message_feed.rs:434", "has": "pub struct MessageFeed"}]` |  |  |  |  |  |
| Theme editor | schermata |  | Dashboard | Desktop computer | Secondary desktop window for live-previewing and editing Halloy theme colors and font styles, saving TOML theme files, copying halloy:///theme URLs, and submitting themes to themes.halloy.chat. | src/screen/dashboard/theme_editor.rs | `[{"at": "src/screen/dashboard/theme_editor.rs:48", "has": "pub struct ThemeEditor"}, {"at": "src/main.rs:630", "has": "\"Theme Editor\""}]` |  |  |  |  |  |
| App modals | schermata |  | Desktop client | Desktop computer | Application-level overlay dialogs for missing keyring password input, external IRC URL connection confirmation, untrusted filehost upload confirmation, full-size image preview/save, URL opening confirmation, About diagnostics, and config reload errors. | src/modal.rs, src/modal/about.rs, src/modal/confirm_file_upload.rs, src/modal/connect_to_server.rs, src/modal/image_preview.rs, src/modal/keyring_password.rs, src/modal/prompt_before_open_url.rs, src/modal/reload_configuration_error.rs | `[{"at": "src/modal.rs:19", "has": "pub enum Modal"}, {"at": "src/modal/keyring_password.rs:11", "has": "pub struct KeyringPassword"}]` |  |  |  |  |  |
| Application shell | funzionalità |  | Desktop client |  | Main Iced daemon controller managing single-instance locking, window and dashboard persistence, startup update check, OS sleep/resume, network interface watching, Unix signals, system color-scheme tracking, and log dispatch. | src/main.rs, src/window.rs, src/event.rs, src/appearance.rs, src/appearance/theme.rs, src/font.rs, src/icon.rs, src/emoji.rs, src/image_animation.rs, src/open_url.rs, src/platform_specific.rs, src/widget.rs, src/widget, src/unix_signal.rs, src/system.rs, src/system, src/logger.rs, data/src/environment.rs, data/src/version.rs, data/src/log.rs, data/src/time.rs, data/src/time, data/src/window.rs, data/src/dashboard.rs, data/src/compression.rs | `[{"at": "src/main.rs:59", "has": "pub fn main()"}, {"at": "src/main.rs:1906", "has": "fn subscription(&self)"}]` |  |  |  |  |  |
| IRC connection and protocol engine | funzionalità |  | Desktop client |  | Per-server async stream and IRCv3 state machine handling TCP/TLS/WebSocket/proxy/Tor connections, wire parsing, capability negotiation, SASL/NickServ/PASS auth, chathistory, markread, reactions, redactions, bouncer networks, reconnect backoff, and optional raw protocol logs. | src/stream.rs, data/src/stream.rs, data/src/client.rs, data/src/client, data/src/capabilities.rs, data/src/isupport.rs, data/src/bouncer.rs, data/src/command.rs, data/src/command/alias.rs, data/src/input.rs, data/src/message.rs, data/src/message, data/src/mode.rs, data/src/reaction.rs, data/src/redaction.rs, data/src/metadata.rs, data/src/rate_limit.rs, data/src/server.rs, data/src/target.rs, data/src/user.rs, data/src/ctcp.rs, irc, irc/proto | `[{"at": "data/src/stream.rs:135", "has": "pub fn run("}, {"at": "irc/src/connection.rs:71", "has": "pub async fn new("}, {"at": "data/src/client.rs:339", "has": "command!(\"CAP\", \"LS\", \"302\")"}]` |  |  |  |  |  |
| Configuration and credentials loader | autenticazione |  | Desktop client |  | Loads and validates config.toml and theme TOML files, resolving IRC server, NickServ, SASL PLAIN, channel key, filehost, and proxy passwords from OS keyring entries, files, or external commands. | data/src/config.rs, data/src/config, data/src/appearance.rs, data/src/appearance/theme.rs, data/src/shortcut.rs | `[{"at": "data/src/config.rs:549", "has": "fs::read_to_string(path)"}, {"at": "data/src/config/keyring.rs:91", "has": "pub async fn get_password"}]` |  |  |  |  |  |
| File transfer engine | funzionalità |  | Desktop client |  | Manages incoming and outgoing DCC SEND and Reverse DCC peer-to-peer TCP file transfers, port allocation, SHA-256 checksums, and progress updates. | data/src/file_transfer.rs, data/src/file_transfer, data/src/dcc.rs | `[{"at": "data/src/file_transfer/task.rs:287", "has": "Connection::new("}, {"at": "data/src/file_transfer/task.rs:277", "has": "Connection::listen_and_accept("}]` |  |  |  |  |  |
| Filehost uploader | funzionalità |  | Desktop client |  | Verifies trusted IRCv3 filehost endpoints against known_filehosts, streams files via HTTP POST with optional Basic or mTLS client-certificate auth, and returns uploaded URLs. | src/filehost.rs, data/src/fileupload.rs, data/src/known_filehosts.rs | `[{"at": "src/filehost.rs:71", "has": "pub fn upload("}, {"at": "data/src/fileupload.rs:155", "has": ".post(base.clone())"}]` |  |  |  |  |  |
| Preview and icon fetcher | funzionalità |  | Desktop client |  | Downloads linked web pages, OpenGraph metadata cards, inline images, user avatars, and server network icons over HTTP/HTTPS with dimension guards and SHA-256 content-addressed disk caching. | data/src/preview.rs, data/src/preview/card.rs, data/src/server_icon.rs, data/src/cache.rs, data/src/cache/trim.rs, data/src/image.rs, data/src/image/animation.rs | `[{"at": "data/src/preview.rs:255", "has": "pub async fn load("}, {"at": "data/src/server_icon.rs:213", "has": "http_client.get(url.clone())"}]` |  |  |  |  |  |
| Desktop notifications and audio | funzionalità |  | Desktop client |  | Rate-limits and emits OS desktop toast notifications (with click-to-focus on Linux), window attention requests, and built-in or user-supplied OGG audio alerts. | src/notification.rs, src/notification/toast.rs, src/audio.rs, data/src/notification.rs, data/src/audio.rs | `[{"at": "src/notification.rs:565", "has": "Toast::new("}, {"at": "src/audio.rs:17", "has": "DeviceSinkBuilder::open_default_sink()"}]` |  |  |  |  |  |
| Local IPC URL handler | servizio o API |  | Desktop client |  | Local socket (urlserver.sock on Unix, named pipe via ipc.txt on Windows) and macOS platform event listener forwarding irc://, ircs://, ws://, wss://, and halloy:///theme URLs to the active instance. | ipc, src/url.rs, data/src/url.rs | `[{"at": "ipc/src/server.rs:55", "has": "pub fn listen()"}, {"at": "ipc/src/client.rs:22", "has": "pub fn connect_and_send("}, {"at": "src/url.rs:55", "has": "pub fn listen()"}]` |  |  |  |  |  |
| Config and theme files | filesystem |  | Desktop client | Desktop computer | User configuration directory (or HALLOY_PORTABLE_DIR) holding config.toml, custom themes/*.toml, custom sounds/*, and referenced password or TLS certificate files. | config.toml, assets/themes/ferra.toml, data/src/config.rs, data/src/appearance/theme.rs, data/src/audio.rs | `[{"at": "data/src/environment.rs:23", "has": "pub fn config_dir()"}, {"at": "data/src/config.rs:676", "has": "fs::read_dir(Self::themes_dir())"}]` |  |  |  |  |  |
| App state and lock files | filesystem |  | Desktop client | Desktop computer | Halloy data directory files storing history.lock, dashboard.json.gz, window.json, drafts.json, known_filehosts, targets/*.json chathistory timestamps, urlserver.sock or ipc.txt, and legacy history/*.json.gz archives. | data/src/dashboard.rs, data/src/window.rs, data/src/input.rs, data/src/known_filehosts.rs, src/main.rs::main, ipc/src/server.rs | `[{"at": "data/src/dashboard.rs:141", "has": "dashboard.json.gz"}, {"at": "data/src/window.rs:85", "has": "window.json"}, {"at": "data/src/input.rs:511", "has": "drafts.json"}, {"at": "src/main.rs:83", "has": "history.lock"}]` |  |  |  |  |  |
| Log files | filesystem |  | Desktop client | Desktop computer | Rotating Halloy application log files (logs/halloy.<timestamp>.log) and optional per-server raw IRC protocol log files (irc_protocol_logs/) on disk. | data/src/log.rs, data/src/stream.rs | `[{"at": "data/src/log.rs:33", "has": "environment::data_dir().join(\"logs\")"}, {"at": "data/src/stream.rs:907", "has": "irc_protocol_logs"}]` |  |  |  |  |  |
| Media cache files | filesystem |  | Desktop client | Desktop computer | Halloy cache directory (previews/ and server_icons/) storing JSON fetch-state files and SHA-256 content-addressed image blobs with automatic size trimming. | data/src/cache.rs, data/src/cache/trim.rs | `[{"at": "src/screen/dashboard.rs:5445", "has": "environment::cache_dir().join(\"previews\")"}, {"at": "data/src/server_icon.rs:145", "has": "environment::cache_dir().join(\"server_icons\")"}]` |  |  |  |  |  |
| Chat history | entità |  | History database | History database | Per-buffer history metadata (read markers, latest timestamps, chathistory references) and stored IRC/log messages including reactions, replies, redactions, and hidden preview URLs. | data/src/history/model.rs, data/src/history/metadata.rs, data/src/message.rs, store:history.sqlite3/history, store:history.sqlite3/message | `[{"at": "data/src/history/database.rs:224", "has": "CREATE TABLE history"}, {"at": "data/src/history/database.rs:236", "has": "CREATE TABLE message"}]` |  |  |  |  |  |
| Message search index | entità |  | History database | History database | SQLite FTS5 contentless full-text index over message sender nicknames and text, paired with incremental indexing cursor and pending update queue. | data/src/history/search.rs, store:history.sqlite3/message_search, store:history.sqlite3/search_state, store:history.sqlite3/search_pending | `[{"at": "data/src/history/database.rs:251", "has": "CREATE VIRTUAL TABLE message_search USING fts5"}, {"at": "data/src/history/database.rs:258", "has": "CREATE TABLE search_pending"}]` |  |  |  |  |  |
| CI and quality workflows | altro |  | Repository automation | Github Actions | Pull request and main-branch workflows running rustfmt, clippy, cargo-nextest across macOS/Windows/Linux, docs link checks and build, spell check, and changelog verification. | .github/workflows/build.yml, .github/workflows/docs.yml, .github/workflows/spell-check.yml, .github/workflows/changelog.yml, .github/linux-deps.txt, .config/nextest.toml, .config/lychee-internal.toml, .config/lychee-external.toml | `[{"at": ".github/workflows/build.yml:97", "has": "cargo nextest run"}, {"at": ".github/workflows/docs.yml:56", "has": "bun run docs:build"}]` |  |  |  |  |  |
| Release and nightly workflows | altro |  | Repository automation | Github Actions | Workflows building, signing, packaging, and publishing stable and nightly desktop installers to GitHub Releases, generating SHA-256 checksums, and deploying docs to GitHub Pages. | .github/workflows/release.yml, .github/workflows/nightly.yml, .github/workflows/checksum.yml, .github/workflows/pages.yml | `[{"at": ".github/workflows/release.yml:88", "has": "signpath/github-action-submit-signing-request"}, {"at": ".github/workflows/pages.yml:69", "has": "actions/deploy-pages"}]` |  |  |  |  |  |
| Security audit schedule | lavoro a orario |  | Repository automation | Github Actions | Scheduled daily cron (04:25 UTC) and dependency-change workflow scanning Cargo.lock against the RustSec advisory database. | .github/workflows/security.yml | `[{"at": ".github/workflows/security.yml:20", "has": "cron: \"25 4 * * *\""}, {"at": ".github/workflows/security.yml:34", "has": "rustsec/audit-check"}]` |  |  |  |  |  |
| Dependabot settings | altro |  | Repository automation |  | Automated monthly Cargo dependency and weekly GitHub Actions update schedule. | .github/dependabot.yml | `[{"at": ".github/dependabot.yml:3", "has": "package-ecosystem: \"cargo\""}]` |  |  |  |  |  |
| IRC user | attore | external |  |  | Person using the Halloy desktop client to connect to IRC networks, chat, transfer files, search history, and customize configuration or themes. |  | `[{"at": "src/screen/welcome.rs:90", "has": "Welcome to Halloy!"}]` | src/screen/welcome.rs:90, src/buffer/input_view.rs:214 |  |  |  |  |
| Maintainer | attore | external |  |  | Developer or contributor building, testing, formatting, updating documentation, and triggering signed releases. |  | `[{"at": ".github/workflows/release.yml:4", "has": "workflow_dispatch:"}]` | scripts/release.sh:1, .github/workflows/release.yml:4 |  |  |  |  |
| Desktop computer | dispositivo | external |  |  | Linux, macOS, or Windows computer running Halloy's native Iced GUI, local filesystem, audio output, notifications, OS keyring, and power/network subsystems. |  | `[{"at": "Cargo.toml:143", "has": "target_os = \"macos\""}, {"at": "Cargo.toml:157", "has": "target_os = \"linux\""}]` | Cargo.toml:132, Cargo.toml:143, Cargo.toml:157 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser displaying the Halloy documentation website and opening external HTTP links or theme submissions triggered from the desktop client. |  | `[{"at": "src/open_url.rs:26", "has": "open::that_detached(target)"}]` | docs/.vitepress/config.mts:131, src/open_url.rs:26 |  |  |  |  |
| SQLite | database | external |  |  | Bundled SQLite engine powering persistent chat history tables and FTS5 message search. |  | `[{"at": "data/Cargo.toml:49", "has": "rusqlite = { version = \"0.40\", features = [\"bundled\"] }"}]` | data/Cargo.toml:49, data/src/history/database.rs:8 | sqlite | provider | embedded relational and FTS5 database engine | statically bundled rusqlite library accessing history.sqlite3 on local disk |
| OS keyring | autenticazione | external |  |  | Operating system credential vault storing Halloy secrets under service name chat.halloy. |  | `[{"at": "data/src/config/keyring.rs:5", "has": "const SERVICE: &str = \"chat.halloy\";"}]` | data/src/config/keyring.rs:5, data/src/config/keyring.rs:176, data/src/config/keyring.rs:184, data/src/config/keyring.rs:192 |  | provider | platform secret storage for IRC, proxy, and filehost passwords | native macOS Keychain, Linux Secret Service D-Bus, and Windows Credential Manager APIs |
| IRC server | servizio o API | external |  |  | User-configured IRC server or bouncer handling authentication, channels, direct messages, chathistory, and IRCv3 extensions. |  | `[{"at": "irc/src/connection.rs:74", "has": "TcpStream::connect((config.server, config.port))"}]` | irc/src/connection.rs:74, irc/src/connection/websocket.rs:13, config.toml:8 |  | piattaforma di integrazione | remote IRC network or bouncer (such as soju or ZNC) relaying messages and IRCv3 state | persistent TCP, TLS, or WebSocket stream, optionally through an HTTP/SOCKS5 proxy or Tor |
| DCC peer | servizio o API | external |  |  | Remote peer participating in a DCC SEND or Reverse DCC file transfer. |  | `[{"at": "data/src/file_transfer/task.rs:287", "has": "Connection::new("}]` | data/src/file_transfer/task.rs:277, data/src/file_transfer/task.rs:287 |  | piattaforma di integrazione | remote IRC client exchanging files directly over TCP | direct or reverse TCP byte stream negotiated over IRC CTCP DCC messages |
| IRC filehost | servizio o API | external |  |  | External file hosting service that accepts uploaded attachments and returns public URLs via the HTTP Location header. |  | `[{"at": "data/src/fileupload.rs:155", "has": ".post(base.clone())"}]` | data/src/fileupload.rs:80, data/src/fileupload.rs:155 |  | piattaforma di integrazione | HTTP upload endpoint advertised via soju.im/filehost or server config | HTTP/HTTPS POST file upload with optional Basic or TLS client-certificate authentication |
| Remote web hosts | servizio o API | external |  |  | Arbitrary HTTP/HTTPS hosts fetched to render link preview cards, inline image previews, user avatars, and IRC network icons. |  | `[{"at": "data/src/preview.rs:452", "has": ".get(url.clone())"}, {"at": "data/src/server_icon.rs:213", "has": "http_client.get(url.clone())"}]` | data/src/preview.rs:452, data/src/server_icon.rs:213 |  | piattaforma di integrazione | source of linked web pages, OpenGraph cards, inline images, avatars, and server network icons | HTTP/HTTPS GET requests via reqwest |
| GitHub | servizio o API | external |  |  | Hosts the squidowl/halloy repository, release binaries, and the releases/latest JSON API queried on app startup. |  | `[{"at": "data/src/version.rs:5", "has": "https://api.github.com/repos/squidowl/halloy/releases/latest"}]` | data/src/version.rs:5, .github/workflows/release.yml:201 | github | provider | latest release version check API and release artifact hosting | HTTPS GET to GitHub Releases API and CLI release uploads |
| Halloy Themes | servizio o API | external |  |  | External Halloy themes website accepting submitted theme definitions encoded in the query string. |  | `[{"at": "data/src/url.rs:50", "has": "https://themes.halloy.chat/submit?e={}"}]` | data/src/url.rs:50, src/screen/dashboard/theme_editor.rs:210 |  | piattaforma di integrazione | community gallery for browsing and submitting Halloy themes | browser open to themes.halloy.chat/submit with base64-encoded theme data |
| Tor network | servizio o API | external |  |  | Tor anonymity network accessed via arti-client when Halloy is compiled with --features tor and proxy.tor is configured. |  | `[{"at": "irc/src/connection/proxy.rs:140", "has": "TorClient::create_bootstrapped"}]` | irc/Cargo.toml:20, irc/src/connection/proxy.rs:135 |  | provider | optional anonymizing network transport for IRC servers | embedded Arti Tor client behind the optional tor Cargo feature |
| Github Actions | servizio o API | external |  |  | Runs formatting, Clippy, nextest, RustSec audit, VitePress docs deployment, and cross-platform builds. |  | `[{"at": ".github/workflows/build.yml:32", "has": "runs-on: ubuntu-latest"}]` | .github/workflows/build.yml:1, .github/workflows/release.yml:1 | github.actions | provider | CI, security audit, docs deployment, and release automation runner | workflow YAML executed on repository events, cron schedule, and manual dispatch |
| Github Pages | servizio o API | external |  |  | Hosts the built VitePress documentation pages for Halloy. |  | `[{"at": ".github/workflows/pages.yml:69", "has": "uses: actions/deploy-pages@v5"}]` | .github/workflows/pages.yml:69, docs/public/CNAME:1 | github.pages | provider | static hosting for the Halloy documentation site | artifact deployment from pages.yml workflow |
| SignPath | servizio o API | external |  |  | External code-signing service that signs halloy.exe and halloy-installer.exe before GitHub Release upload. |  | `[{"at": ".github/workflows/release.yml:88", "has": "signpath/github-action-submit-signing-request"}]` | .github/workflows/release.yml:88, .github/workflows/release.yml:134 |  | provider | Windows binary and installer code signing | GitHub Action signing request submission during stable releases |
| Apple | servizio o API | external |  |  | Notarizes the signed universal macOS Halloy.app bundle for distribution. |  | `[{"at": "scripts/sign-macos.sh:9", "has": "MACOS_NOTARIZATION_APPLE_ID"}]` | scripts/sign-macos.sh:9, .github/workflows/release.yml:164 | apple | provider | macOS Developer ID notarization service | Apple notarization tooling invoked by scripts/sign-macos.sh during release workflows |
| Dependabot | servizio o API | external |  |  | Proposes grouped monthly Rust crate updates and weekly GitHub Actions updates. |  | `[{"at": ".github/dependabot.yml:2", "has": "updates:"}]` | .github/dependabot.yml:1 | dependabot | provider | automated Cargo and GitHub Actions dependency updates | settings file read by GitHub Dependabot |
| Flathub | servizio o API | external |  |  | Provides the Freedesktop runtime and Rust SDK extension used to build the Halloy Flatpak. |  | `[{"at": "scripts/flatpak.sh:4", "has": "https://flathub.org/repo/flathub.flatpakrepo"}]` | scripts/flatpak.sh:4, assets/flatpak/org.squidowl.halloy.json:3 |  | provider | Flatpak runtime/SDK repository and Linux package distribution | flatpak remote install and build commands in scripts/flatpak.sh |

## 4. Flows

### Application startup and onboarding

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale, tecnico |
| nodes | IRC user, Application shell, App state and lock files, Config and theme files, Configuration and credentials loader, Log files, Welcome screen, Help screen, Dashboard, App modals |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Application shell | halloy binary launch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | App state and lock files | history.lock held for the lifetime of the instance |
| shown value | Dashboard | restored workspace on valid config |
| shown value | Welcome screen | first-run onboarding screen and newly created config.toml when config is absent |
| shown value | Help screen | configuration error details when config fails to load |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | IRC user | Application shell | process launch | attiva | src/main.rs:59 | pub fn main() |
| 2 | Application shell | App state and lock files | exclusive single-instance lock on history.lock | scrive | src/main.rs:83 | history.lock |
| 3 | Application shell | Log files | rotating startup and runtime log records | scrive | src/main.rs:105 | logger::setup(logs_config) |
| 4 | Application shell | Configuration and credentials loader | startup config load request | chiama | src/main.rs:112 | Config::load().await |
| 5 | Config and theme files | Configuration and credentials loader | config.toml and custom themes/*.toml | legge | data/src/config.rs:549 | fs::read_to_string(path) |
| 6 | App state and lock files | Application shell | saved window geometry (window.json) and pane layout (dashboard.json.gz) | legge | src/main.rs:113 | data::Window::load().await |
| 7 | Application shell | Welcome screen | missing config state | chiama | src/main.rs:364 | Screen::Welcome(screen::Welcome::default()) |
| 8 | Welcome screen | Config and theme files | initial config.toml template with random nickname | scrive | src/screen/welcome.rs:29 | Config::create_initial_config() |
| 9 | Application shell | Help screen | config parse or load error | chiama | src/main.rs:385 | Screen::Help(screen::Help::new(error)) |
| 10 | Application shell | App modals | missing keyring password prompt | chiama | src/main.rs:297 | modal_for_missing_keyring_password |
| 11 | Application shell | Dashboard | restored panes, servers, and storage manager | chiama | src/main.rs:348 | Screen::Dashboard(screen) |

### IRC server authentication and keyring unlock

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | IRC user, Configuration and credentials loader, Config and theme files, OS keyring, App modals, Application shell, IRC connection and protocol engine, IRC server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Configuration and credentials loader | Config::load resolving server credentials |
| controllo dell'interfaccia | App modals | Save button in KeyringPassword modal |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | OS keyring | missing password persisted in platform keyring |
| state change | IRC connection and protocol engine | authenticated IRC session established or stopped on auth failure |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Config and theme files | Configuration and credentials loader | server credentials config, password file, or TLS client certificate | legge | data/src/config/server.rs:595 | fs::read_to_string(&*pass_file) |
| 2 | OS keyring | Configuration and credentials loader | stored server, NickServ, SASL, channel key, filehost, or proxy password | legge | data/src/config/server.rs:577 | config::keyring::get_password(&key) |
| 3 | IRC user | App modals | password entered for missing keyring key | attiva | src/modal/keyring_password.rs:103 | text_input("Password" |
| 4 | App modals | OS keyring | saved credential entry under service chat.halloy | scrive | src/modal/keyring_password.rs:60 | config::keyring::set_password(&key, &password) |
| 5 | App modals | Application shell | keyring password stored event triggering config reload | chiama | src/main.rs:1269 | modal::Event::KeyringPasswordStored |
| 6 | Application shell | Configuration and credentials loader | config reload after storing keyring password | chiama | src/main.rs:1280 | Config::load() |
| 7 | Application shell | IRC connection and protocol engine | resolved server configuration with credentials | chiama | src/main.rs:1912 | stream::run(entry, self.config.proxy.clone()) |
| 8 | IRC connection and protocol engine | IRC server | CAP LS 302, PASS, SASL PLAIN/EXTERNAL AUTHENTICATE, and NickServ IDENTIFY | chiama | data/src/client.rs:1884 | command!("AUTHENTICATE", param) |
| 9 | IRC server | IRC connection and protocol engine | SASL acknowledgment, welcome numerics, and ISUPPORT parameters | trasferisce | data/src/client.rs:1795 | Command::CAP(_, sub, a, b) if sub == "ACK" |

### Channel and direct message sending

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | IRC user, Chat buffers, IRC connection and protocol engine, IRC server, History database, Chat history, Log files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Chat buffers | text input submission in channel, query, or server buffer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | IRC server | message delivered to target channel or user |
| state change | Chat history | sent message appended to SQLite history |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | IRC user | Chat buffers | message text, slash command, or /exec shell command | attiva | src/buffer/input_view.rs:987 | Message::Send => |
| 2 | Chat buffers | IRC connection and protocol engine | encoded IRC PRIVMSG, NOTICE, TAGMSG, or command | chiama | src/buffer/input_view.rs:2376 | clients.send_from_buffer( |
| 3 | IRC connection and protocol engine | IRC server | rate-limited IRCv3 wire line over TCP/TLS/WebSocket | trasferisce | data/src/stream.rs:837 | Connection::new(config.connection(proxy) |
| 4 | IRC connection and protocol engine | Log files | optional raw IRC protocol log line | scrive | data/src/stream.rs:953 | LogWriter::format(message, now, config) |
| 5 | Chat buffers | History database | sent message storage update | chiama | src/buffer/input_view.rs:2390 | storage.write( |
| 6 | History database | Chat history | persisted message row and updated latest metadata | scrive | data/src/history/database.rs:1491 | INSERT INTO message( |

### Incoming IRC message reception and display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | IRC server, IRC connection and protocol engine, Application shell, History database, Chat history, Message search index, Chat buffers, Logs and feeds |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | IRC connection and protocol engine | incoming IRC wire frame from connected server |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Chat history | new messages and metadata persisted in history.sqlite3 |
| state change | Message search index | new messages indexed in FTS5 message_search |
| shown value | Chat buffers | live messages rendered in open panes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | IRC server | IRC connection and protocol engine | incoming IRCv3 messages, reactions, redactions, and server events | trasferisce | data/src/stream.rs:65 | MessagesReceived(Server, Vec<message::Encoded>) |
| 2 | IRC connection and protocol engine | Application shell | batched encoded messages via Iced stream subscription | chiama | src/main.rs:2140 | self.clients.receive( |
| 3 | Application shell | History database | messages, broadcasts, read markers, reactions, and redactions | chiama | src/main.rs:2382 | storage.write( |
| 4 | History database | Chat history | appended message rows and updated read markers | scrive | data/src/history/database.rs:1491 | INSERT INTO message( |
| 5 | History database | Message search index | incremental FTS5 index entries for searchable messages | scrive | data/src/history/database.rs:348 | INSERT OR REPLACE INTO message_search |
| 6 | Chat history | Chat buffers | windowed message slices for visible channels, queries, and server buffers | legge | src/buffer.rs:127 | Channel::new( |
| 7 | Chat history | Logs and feeds | filtered Highlights and Channel Monitor message feeds | legge | src/buffer.rs:145 | Highlights::new( |

### Desktop notification and audio alert delivery

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale, hardware |
| nodes | IRC connection and protocol engine, Application shell, Dashboard, Desktop notifications and audio, Config and theme files, Desktop computer, IRC user |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Desktop notifications and audio | Notifications::notify triggered by incoming IRC or DCC event |
| evento del sistema operativo | Desktop notifications and audio | user response to desktop toast notification |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Desktop computer | OS toast displayed and alert sound played |
| state change | Dashboard | target buffer focused on notification click |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | IRC connection and protocol engine | Application shell | highlight, direct message, reply, reaction, monitored user, or DCC event | chiama | src/main.rs:2275 | Event::MonitoredOnline(users) => |
| 2 | Application shell | Desktop notifications and audio | notification payload and target buffer | chiama | src/main.rs:2282 | notifications.notify( |
| 3 | Config and theme files | Desktop notifications and audio | optional custom sound files from sounds directory | legge | data/src/audio.rs:95 | fn find_external_sound( |
| 4 | Desktop notifications and audio | Desktop computer | OS desktop toast notification and rodio audio output | chiama | src/notification.rs:565 | Toast::new( |
| 5 | Desktop computer | IRC user | visible notification banner, window attention, and sound alert | trasferisce | src/audio.rs:17 | DeviceSinkBuilder::open_default_sink() |
| 6 | IRC user | Desktop notifications and audio | click on Linux notification action | attiva | src/notification/toast.rs:115 | Toast::handle_response( |
| 7 | Desktop notifications and audio | Application shell | notification click response event | chiama | src/notification.rs:583 | Event::NotificationResponse { |
| 8 | Application shell | Dashboard | focus target buffer request | chiama | src/main.rs:1624 | handle_notification_event( |

### Full-text message history search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | IRC user, Message search, History database, Message search index, Chat history, Chat buffers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Message search | search query submission in Search buffer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Message search | matching messages listed with pagination |
| shown value | Chat buffers | target buffer scrolled to selected message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | IRC user | Message search | search query string and filter terms | attiva | src/buffer/search.rs:529 | Search messages |
| 2 | Message search | History database | parsed search query and result range | chiama | src/buffer/search.rs:262 | storage.search( |
| 3 | Message search index | History database | FTS5 matching message row IDs | legge | data/src/history/storage/searcher.rs:117 | Connection::open_with_flags( |
| 4 | Chat history | History database | full stored message rows for matched IDs | legge | data/src/history/storage/searcher.rs:76 | pub fn search( |
| 5 | History database | Message search | paginated matching messages | trasferisce | src/buffer/search.rs:262 | storage.search( |
| 6 | Message search | Chat buffers | jump-to-message navigation request | chiama | src/buffer.rs:670 | search::Event::GoToMessage( |

### Server channel discovery and joining

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | IRC user, Channel discovery, Dashboard, IRC connection and protocol engine, IRC server, Chat buffers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Channel discovery | server selection or Fetch Channels button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Channel discovery | filterable list of server channels |
| state change | Chat buffers | chosen channel joined and opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | IRC user | Channel discovery | server selection or Fetch Channels click | attiva | src/buffer/channel_discovery.rs:410 | Fetch Channels |
| 2 | Channel discovery | Dashboard | server channel list request | chiama | src/buffer.rs:621 | channel_discovery::Event::SelectedServer |
| 3 | Dashboard | IRC connection and protocol engine | IRC LIST command | chiama | src/screen/dashboard.rs:3226 | clients.send(server, encoded, TokenPriority::User) |
| 4 | IRC connection and protocol engine | IRC server | LIST command over IRC connection | chiama | data/src/client.rs:902 | self.handle.try_send(message.into()) |
| 5 | IRC server | IRC connection and protocol engine | RPL_LIST channel names, user counts, and topics | trasferisce | data/src/client.rs:1899 | Command::Numeric(RPL_LIST, args) => |
| 6 | IRC connection and protocol engine | Channel discovery | discovered channel list entries | trasferisce | data/src/client.rs:1904 | self.channel_discovery_manager |
| 7 | Channel discovery | Chat buffers | selected channel open and join request | chiama | src/buffer.rs:630 | OpenChannelForServer( |

### DCC peer-to-peer file transfer

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | IRC server, IRC connection and protocol engine, Dashboard, File transfer engine, File transfers view, IRC user, DCC peer, Desktop computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | IRC connection and protocol engine | incoming CTCP DCC SEND message |
| controllo dell'interfaccia | File transfers view | Approve button on pending transfer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Desktop computer | received file saved to disk with SHA-256 verification |
| shown value | File transfers view | transfer progress and completion status |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | IRC server | IRC connection and protocol engine | CTCP DCC SEND request | trasferisce | data/src/client.rs:2000 | Event::FileTransferRequest( |
| 2 | IRC connection and protocol engine | Dashboard | incoming file transfer offer | chiama | src/main.rs:2255 | dashboard.receive_file_transfer( |
| 3 | Dashboard | File transfer engine | queued receive transfer task | chiama | src/screen/dashboard.rs:4248 | self.file_transfers.receive( |
| 4 | IRC user | File transfers view | approve transfer and select save path | attiva | src/buffer/file_transfers.rs:81 | file_transfers.get(&id) |
| 5 | File transfers view | File transfer engine | approval with destination file path | chiama | src/buffer.rs:610 | state.update(message, file_transfers, config) |
| 6 | File transfer engine | DCC peer | direct or reverse TCP connection and byte acknowledgments | chiama | data/src/file_transfer/task.rs:287 | Connection::new( |
| 7 | DCC peer | File transfer engine | streamed file bytes | trasferisce | data/src/file_transfer/task.rs:311 | if let Some(bytes) = connection.next().await |
| 8 | File transfer engine | Desktop computer | received file written to user-selected path | scrive | data/src/file_transfer/task.rs:300 | File::create(&save_to).await? |

### IRCv3 filehost upload

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | IRC user, Chat buffers, Dashboard, Filehost uploader, App state and lock files, App modals, Desktop computer, IRC filehost |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Chat buffers | file picker or drag-and-drop onto chat pane |
| controllo dell'interfaccia | App modals | Upload button in ConfirmFileUpload modal |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | IRC filehost | file stored remotely and URL issued |
| state change | App state and lock files | trusted filehost URL persisted in known_filehosts |
| shown value | Chat buffers | uploaded file URL inserted into draft input |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | IRC user | Chat buffers | file selection dialog or drag-and-drop onto pane | attiva | src/buffer/input_view.rs:1388 | rfd::AsyncFileDialog::new() |
| 2 | Chat buffers | Dashboard | FilehostUpload event with local file paths | chiama | src/buffer/input_view.rs:1430 | Event::FilehostUpload |
| 3 | Dashboard | Filehost uploader | pending upload batch and server filehost URL | chiama | src/screen/dashboard.rs:2689 | self.filehost.upload( |
| 4 | App state and lock files | Filehost uploader | known_filehosts trust list | legge | data/src/known_filehosts.rs:20 | pub fn load() -> Self |
| 5 | Filehost uploader | App modals | confirmation prompt for previously unseen filehost URL | chiama | src/filehost.rs:118 | Event::PromptBeforeUpload |
| 6 | IRC user | App modals | click on Upload confirmation button | attiva | src/modal/confirm_file_upload.rs:35 | button(text("Upload")) |
| 7 | App modals | Filehost uploader | confirmed upload trigger | chiama | src/screen/dashboard.rs:1582 | .proceed(clients, self.http_client.clone() |
| 8 | Filehost uploader | App state and lock files | newly trusted filehost URL appended to known_filehosts | scrive | data/src/known_filehosts.rs:52 | pub async fn save(&self) |
| 9 | Desktop computer | Filehost uploader | local file stream and inferred MIME type | legge | data/src/fileupload.rs:123 | tokio::fs::File::open(path).await? |
| 10 | Filehost uploader | IRC filehost | HTTP POST file payload with optional Basic or mTLS auth | chiama | data/src/fileupload.rs:155 | .post(base.clone()) |
| 11 | IRC filehost | Filehost uploader | HTTP 201 response with public Location URL | trasferisce | data/src/fileupload.rs:176 | get(header::LOCATION) |
| 12 | Filehost uploader | Dashboard | UploadDone result with uploaded URL | chiama | src/filehost.rs:247 | Message::UploadDone { |
| 13 | Dashboard | Chat buffers | uploaded file URL inserted into message input | trasferisce | src/screen/dashboard.rs:2739 | buffer::channel::Message::FilehostUploadDone { |

### Link preview, avatar, and server icon loading

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Dashboard, Preview and icon fetcher, Media cache files, Remote web hosts, Chat buffers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Dashboard | visible message URLs, metadata avatar, or ISUPPORT ICON update |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Media cache files | preview and icon blobs cached under cache_dir/halloy |
| shown value | Chat buffers | inline previews, avatars, and sidebar server icons rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dashboard | Preview and icon fetcher | visible link URLs, user avatar URLs, and server icon URLs | chiama | src/screen/dashboard.rs:2528 | data::preview::load( |
| 2 | Media cache files | Preview and icon fetcher | cached JSON state and SHA-256 verified image blobs | legge | data/src/preview.rs:298 | cache.load(&cache_key_url).await |
| 3 | Preview and icon fetcher | Remote web hosts | rate-limited HTTP GET for HTML metadata or image bytes | chiama | data/src/preview.rs:452 | .get(url.clone()) |
| 4 | Remote web hosts | Preview and icon fetcher | OpenGraph HTML tags or raster/SVG image payload | trasferisce | data/src/server_icon.rs:213 | http_client.get(url.clone()) |
| 5 | Preview and icon fetcher | Media cache files | saved preview/icon state and content-addressed blobs | scrive | data/src/preview.rs:322 | .save(&cache_key_url, &CacheState::Ok(preview.clone())) |
| 6 | Preview and icon fetcher | Chat buffers | loaded preview card, inline image, or avatar | trasferisce | src/screen/dashboard.rs:1543 | Message::LoadPreview((url, Ok(preview))) => |

### External URL scheme handoff over IPC

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, operativo |
| nodes | Browser, Local IPC URL handler, App state and lock files, Application shell, App modals, Theme editor, IRC connection and protocol engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Local IPC URL handler | secondary halloy invocation with URL argument |
| evento del sistema operativo | Local IPC URL handler | macOS ReceivedUrl platform event |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | App modals | Connect to server confirmation dialog |
| shown value | Theme editor | Theme Editor opened with live theme preview |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Local IPC URL handler | irc://, ircs://, ws://, wss://, or halloy:///theme URL | attiva | src/main.rs:71 | data::Url::find_in(std::env::args()) |
| 2 | App state and lock files | Local IPC URL handler | socket path urlserver.sock or Windows named-pipe pointer ipc.txt | legge | ipc/src/client.rs:17 | std::fs::read_to_string(register_path) |
| 3 | Local IPC URL handler | Application shell | forwarded URL route over local socket or macOS URL event | chiama | src/main.rs:1917 | url::listen().map(Message::RouteReceived) |
| 4 | Application shell | App modals | ConnectToServer confirmation modal for IRC/WebSocket URL | chiama | src/main.rs:595 | Modal::ServerConnect |
| 5 | App modals | IRC connection and protocol engine | accepted server configuration and channels to connect/join | chiama | src/main.rs:1287 | modal::Event::AcceptNewServer |
| 6 | Application shell | Theme editor | decoded base64 theme preview from halloy:///theme URL | chiama | src/main.rs:603 | return dashboard |

### Configuration editing and live reload

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | IRC user, Config editor, Config and theme files, Application shell, Configuration and credentials loader, IRC connection and protocol engine, Dashboard, App modals |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Config editor | Save action in Config Editor buffer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Config and theme files | config.toml updated on disk |
| state change | IRC connection and protocol engine | active server configurations updated without restart |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Config and theme files | Config editor | current config.toml text | legge | src/buffer/config_editor.rs:251 | std::fs::read_to_string(Config::path()) |
| 2 | IRC user | Config editor | TOML edits and Save action | attiva | src/buffer/config_editor.rs:208 | Message::Save => |
| 3 | Config editor | Config and theme files | updated config.toml contents | scrive | src/buffer/config_editor.rs:215 | tokio::fs::write(Config::path(), contents) |
| 4 | Config editor | Dashboard | ConfigSaved event triggering reload | chiama | src/buffer/config_editor.rs:239 | Some(Event::ConfigSaved) |
| 5 | Dashboard | Configuration and credentials loader | config reload request | chiama | src/screen/dashboard.rs:4932 | Task::perform(Config::load(), Message::ConfigReloaded) |
| 6 | Configuration and credentials loader | Dashboard | reloaded config result | trasferisce | src/screen/dashboard.rs:1513 | Message::ConfigReloaded(config_result) => |
| 7 | Dashboard | Application shell | ConfigReloaded event forwarded to app shell | chiama | src/screen/dashboard.rs:1522 | Some(Event::ConfigReloaded(config_result)) |
| 8 | Application shell | IRC connection and protocol engine | updated server configs and disconnect removed servers | chiama | src/main.rs:2044 | self.controllers.update_config( |
| 9 | Application shell | Dashboard | refreshed cache limits, channel monitor, and visible previews | chiama | src/main.rs:2092 | dashboard.refresh_cache_limits(&self.config) |
| 10 | Application shell | App modals | ReloadConfigurationError or KeyringPassword modal on invalid config | chiama | src/main.rs:2125 | Modal::ReloadConfigurationError(error) |

### Custom theme editing and sharing

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | IRC user, Theme editor, Config and theme files, Browser, Halloy Themes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Theme editor | Save or Share button in Theme Editor window |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Config and theme files | custom theme .toml written to disk |
| shown value | Halloy Themes | theme submission form opened in user's browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | IRC user | Theme editor | color and font style edits, Save, or Share click | attiva | src/screen/dashboard/theme_editor.rs:142 | Message::Save => |
| 2 | Theme editor | Config and theme files | serialized custom theme TOML file in themes directory | scrive | data/src/appearance/theme.rs:76 | fs::write(path, &content).await? |
| 3 | Theme editor | Browser | themes.halloy.chat/submit URL with base64 theme payload | chiama | src/screen/dashboard/theme_editor.rs:210 | url::theme_submit(theme.styles()) |
| 4 | Browser | Halloy Themes | encoded theme submission page request | chiama | data/src/url.rs:50 | https://themes.halloy.chat/submit?e={} |

### Legacy history migration and IRCv3 synchronization

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati, tecnico |
| nodes | App state and lock files, History database, Chat history, IRC connection and protocol engine, IRC server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | History database | lazy buffer history initialization and legacy archive migration |
| messaggio | IRC connection and protocol engine | IRCv3 CHATHISTORY and MARKREAD synchronization with connected server |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Chat history | legacy JSON history migrated and server backlog synced into history.sqlite3 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | App state and lock files | History database | legacy history/*.json.gz and metadata JSON files | legge | data/src/history/storage/worker.rs:298 | legacy::load(&path, &kind, &server_messages_config) |
| 2 | History database | Chat history | imported messages and read-marker metadata | scrive | data/src/history/storage/worker.rs:323 | transaction.import(&kind, &messages, &metadata)?; |
| 3 | IRC connection and protocol engine | IRC server | IRCv3 CHATHISTORY and MARKREAD synchronization commands | chiama | data/src/client.rs:4836 | "CHATHISTORY" |
| 4 | IRC server | Chat history | server message history and read markers kept in sync with local SQLite rows | stessa informazione | data/src/client.rs:3459 | Command::MARKREAD(target, Some(timestamp)) |

### Startup release update check

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo, tecnico |
| nodes | Application shell, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Application shell | startup task when check_for_update_on_launch is enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Application shell | remote version recorded so sidebar/command bar can advertise updates |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application shell | GitHub | HTTPS GET to squidowl/halloy releases/latest API | chiama | src/main.rs:576 | version::latest_remote_version(proxy_config) |
| 2 | GitHub | Application shell | latest release tag_name compared against embedded VERSION | trasferisce | data/src/version.rs:53 | .get(LATEST_REMOTE_RELEASE_URL) |

### OS power, network, signal, and graceful shutdown events

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Desktop computer, Application shell, IRC connection and protocol engine, History database, App state and lock files, Configuration and credentials loader |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Application shell | D-Bus PrepareForSleep, macOS power event, netwatcher update, color scheme, or Unix signal |
| controllo dell'interfaccia | Application shell | window close or Quit command |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | App state and lock files | window.json and dashboard.json.gz flushed to disk |
| state change | History database | read markers written and SQLite cleanly checkpointed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop computer | Application shell | sleep/resume (logind/macOS), network interface change, OS color scheme, and SIGUSR1/SIGTERM/SIGINT signals | attiva | src/main.rs:1921 | system::events().map(Message::System) |
| 2 | Application shell | Configuration and credentials loader | config reload on SIGUSR1 | chiama | src/main.rs:1613 | Task::perform(Config::load(), Message::ConfigReloaded) |
| 3 | Application shell | IRC connection and protocol engine | resume/network probe or graceful QUIT on exit | chiama | src/main.rs:1677 | self.controllers.exit( |
| 4 | Application shell | History database | mark-as-read on exit and SQLite WAL checkpoint/vacuum shutdown | chiama | src/main.rs:1689 | self.storage.exit(&self.config) |
| 5 | Application shell | App state and lock files | saved window.json and dashboard.json.gz on exit | scrive | src/main.rs:508 | data::Window::from(main_window).save() |

### Optional Tor IRC transport

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | IRC connection and protocol engine, Tor network, IRC server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | IRC connection and protocol engine | server connection with proxy.tor enabled (tor feature) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | IRC server | IRC session routed anonymously over Tor |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | IRC connection and protocol engine | Tor network | bootstrapped Arti Tor circuit connection | chiama | irc/src/connection/proxy.rs:135 | pub async fn connect_tor( |
| 2 | Tor network | IRC server | proxied TCP/TLS IRC stream | trasferisce | irc/src/connection/proxy.rs:142 | tor_client.connect((target_server, target_port)) |

### Continuous integration build, lint, and test

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, CI and quality workflows |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and quality workflows | pull_request, push to main, or merge_group |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Github Actions | pass/fail CI status across macOS, Windows, and Linux |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | push to main, pull request, or merge group | attiva | .github/workflows/build.yml:3 | on: |
| 2 | Github Actions | CI and quality workflows | rustfmt, Clippy, cargo-nextest, lychee link check, docs build, typos, and changelog checks | chiama | .github/workflows/build.yml:97 | cargo nextest run --locked --profile ci --workspace --all-targets |

### Cross-platform release packaging and signing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Release and nightly workflows, Packaging and installers, SignPath, Apple, GitHub, Flathub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Release and nightly workflows | workflow_dispatch on release.yml or workflow_run on nightly.yml |
| comando | Packaging and installers | scripts/flatpak.sh local packaging invocation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | signed macOS DMG, Windows installer, Linux archive, and checksums published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | workflow_dispatch tag or completed Build run on main | attiva | .github/workflows/release.yml:4 | workflow_dispatch: |
| 2 | Github Actions | Release and nightly workflows | release or nightly pipeline execution | chiama | .github/workflows/release.yml:70 | run: ${{ matrix.target.make }} |
| 3 | Release and nightly workflows | Packaging and installers | Linux tarball, macOS universal .app/.dmg, and Windows .exe/Inno Setup build scripts | chiama | .github/workflows/release.yml:74 | bash scripts/build-windows.sh |
| 4 | Release and nightly workflows | SignPath | unsigned halloy.exe and halloy-installer.exe signing requests | chiama | .github/workflows/release.yml:88 | signpath/github-action-submit-signing-request |
| 5 | Packaging and installers | Apple | signed macOS Halloy.app notarization submission | chiama | scripts/sign-macos.sh:9 | MACOS_NOTARIZATION_APPLE_ID |
| 6 | Release and nightly workflows | GitHub | draft or nightly release and uploaded platform installers/checksums | scrive | .github/workflows/release.yml:249 | gh release upload |
| 7 | Packaging and installers | Flathub | Freedesktop runtime and Rust SDK install for local Flatpak builds | usa | scripts/flatpak.sh:5 | flatpak install --noninteractive --user flathub |

### Documentation site deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Release and nightly workflows, Documentation site, Github Pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Release and nightly workflows | workflow_run completion of Docs Check on main |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Github Pages | updated VitePress docs published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Release and nightly workflows | Docs Check completion on main | attiva | .github/workflows/pages.yml:4 | workflow_run: |
| 2 | Release and nightly workflows | Documentation site | bun install and VitePress static build | chiama | .github/workflows/pages.yml:50 | bun run docs:build |
| 3 | Release and nightly workflows | Github Pages | uploaded docs/.vitepress/dist site artifact | scrive | .github/workflows/pages.yml:69 | uses: actions/deploy-pages@v5 |

### Documentation website access

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | IRC user, Welcome screen, Browser, Documentation site, Github Pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Welcome screen | Open Documentation Website button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Documentation site | Halloy documentation rendered in the user's browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | IRC user | Welcome screen | click on Open Documentation Website | attiva | src/screen/welcome.rs:67 | Open Documentation Website |
| 2 | Welcome screen | Browser | halloy.chat URL opened via OS launcher | chiama | src/screen/welcome.rs:46 | open_url::open(WIKI_WEBSITE) |
| 3 | Browser | Github Pages | HTTPS page request for halloy.chat | chiama | docs/public/CNAME:1 | halloy.chat |
| 4 | Github Pages | Documentation site | served static VitePress documentation pages | trasferisce | docs/.vitepress/config.mts:132 | title: "Halloy" |

### Scheduled dependency security audit

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, devops |
| nodes | Github Actions, Security audit schedule |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Security audit schedule | daily cron 25 4 * * * in security.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Security audit schedule | RustSec cargo-audit check and GitHub issue report |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Security audit schedule | daily 04:25 UTC cron schedule or Cargo.lock change | attiva | .github/workflows/security.yml:20 | cron: "25 4 * * *" |

### Automated dependency updates

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, devops |
| nodes | Dependabot settings, Dependabot |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependabot settings | monthly Cargo and weekly GitHub Actions Dependabot schedule |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Dependabot | grouped dependency update pull requests opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependabot settings | Dependabot | monthly Cargo and weekly GitHub Actions update rules | legge | .github/dependabot.yml:6 | interval: "monthly" |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| cargo-crate | . | Cargo.toml |
| cargo-crate | data | data/Cargo.toml |
| cargo-crate | ipc | ipc/Cargo.toml |
| cargo-crate | irc | irc/Cargo.toml |
| cargo-crate | irc/proto | irc/proto/Cargo.toml |
| npm-package | docs | docs/package.json |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| halloy | . | cargo | Cargo.toml | Cargo.lock | rust, shell, inno-setup, toml, yaml | `[{"tool": "rust", "version": "edition 2024", "declared_in": "Cargo.toml:22"}, {"tool": "rust", "version": "nightly", "declared_in": ".github/workflows/build.yml:38"}, {"tool": "rust", "version": "stable minus 3 releases", "declared_in": ".github/workflows/build.yml:74"}, {"tool": "rust", "version": "stable", "declared_in": ".github/workflows/release.yml:38"}]` | rust, cargo, iced, tokio, reqwest, rustls, fern, notify-rust, rodio, rfd, open, signal-hook, netwatcher, mundy, zbus, objc2, embed-resource, windows-exe-info, inno-setup, flatpak, github-actions, cargo-nextest, clippy, rustfmt, typos, cargo-audit | `{"command": "cargo run --release", "declared_in": "docs/installation.md:86", "port": null}` | `{"command": "cargo nextest run --locked --profile ci --workspace --all-targets", "declared_in": ".github/workflows/build.yml:97", "runner": "cargo-nextest", "source": "ci"}` |
| data | data | cargo | data/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "edition 2024", "declared_in": "Cargo.toml:22"}]` | rust, cargo, tokio, iced, rusqlite, sqlite, fts5, reqwest, serde, toml, serde-json, keyring-core, apple-native-keyring-store, zbus-secret-service-keyring-store, windows-native-keyring-store, nom, fancy-regex, image, gif, flate2, jiff, icu4x, nucleo-matcher, display-info, xdg, dirs |  | `{"command": "cargo nextest run --locked --profile ci --workspace --all-targets", "declared_in": ".github/workflows/build.yml:97", "runner": "cargo-nextest", "source": "ci"}` |
| ipc | ipc | cargo | ipc/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "edition 2024", "declared_in": "Cargo.toml:22"}]` | rust, cargo, tokio, interprocess |  |  |
| irc | irc | cargo | irc/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "edition 2024", "declared_in": "Cargo.toml:22"}]` | rust, cargo, tokio, tokio-util, tokio-rustls, rustls-platform-verifier, tokio-tungstenite, async-http-proxy, fast-socks5, arti-client, serde |  | `{"command": "cargo nextest run --locked --profile ci --workspace --all-targets", "declared_in": ".github/workflows/build.yml:97", "runner": "cargo-nextest", "source": "ci"}` |
| irc_proto | irc/proto | cargo | irc/proto/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "edition 2024", "declared_in": "Cargo.toml:22"}]` | rust, cargo, nom, ecow, itertools, thiserror |  | `{"command": "cargo nextest run --locked --profile ci --workspace --all-targets", "declared_in": ".github/workflows/build.yml:97", "runner": "cargo-nextest", "source": "ci"}` |
|  | docs | bun | docs/package.json | docs/bun.lock | typescript, css, markdown, json | `[{"tool": "bun", "version": "latest", "declared_in": ".github/workflows/docs.yml:35"}, {"tool": "bun", "version": "latest", "declared_in": ".github/workflows/pages.yml:42"}]` | bun, vitepress, typescript, markdown-it-footnote, minisearch, lychee, github-pages | `{"command": "bun run docs:dev", "declared_in": "docs/package.json:9", "port": null}` |  |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| workspace_dependency | halloy | data | Cargo.toml:97 |
| workspace_dependency | halloy | ipc | Cargo.toml:98 |
| workspace_dependency | halloy | irc | Cargo.toml:99 |
| workspace_dependency | ipc | data | ipc/Cargo.toml:15 |
| workspace_dependency | data | irc | data/Cargo.toml:105 |
| workspace_dependency | irc | irc_proto | irc/Cargo.toml:41 |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | data/Cargo.toml:49 | sqlite | data/src/history/database.rs::Database, data/src/history/storage/worker.rs::open, data/src/history/storage/searcher.rs::search |  |
| OS keyring | autenticazione | data/Cargo.toml:48, data/Cargo.toml:86, data/Cargo.toml:93, data/Cargo.toml:98 |  | data/src/config/keyring.rs::get_password, data/src/config/keyring.rs::set_password |  |
| IRC server | servizio o API | config.toml:8, irc/src/connection.rs:74 |  | irc/src/connection.rs::new, irc/src/connection/tls.rs::connect, irc/src/connection/websocket.rs::connect, data/src/stream.rs::connect, data/src/client.rs::new |  |
| DCC peer | servizio o API | data/src/file_transfer/task.rs:287, data/src/file_transfer/task.rs:277 |  | data/src/file_transfer/task.rs::Task, irc/src/connection.rs::listen_and_accept |  |
| IRC filehost | servizio o API | data/src/fileupload.rs:80, data/src/client.rs:5486 |  | data/src/fileupload.rs::upload, src/filehost.rs::upload |  |
| Remote web hosts | servizio o API | data/src/preview.rs:452, data/src/server_icon.rs:213 |  | data/src/preview.rs::fetch, data/src/server_icon.rs::fetch |  |
|  | servizio o API | data/src/version.rs:5, .github/workflows/release.yml:249 | github | data/src/version.rs::latest_remote_version, src/main.rs:576 | https://api.github.com/repos/squidowl/halloy/releases/latest |
| Halloy Themes | servizio o API | data/src/environment.rs:9, data/src/url.rs:50 |  | data/src/url.rs::theme_submit, src/screen/dashboard/theme_editor.rs:210 | https://themes.halloy.chat |
| Tor network | servizio o API | irc/Cargo.toml:20, irc/src/connection/proxy.rs:135 |  | irc/src/connection/proxy.rs::connect_tor |  |
|  | servizio o API | .github/workflows/build.yml:1, .github/workflows/release.yml:1, .github/workflows/security.yml:1 | github.actions | .github/workflows/build.yml, .github/workflows/docs.yml, .github/workflows/pages.yml, .github/workflows/nightly.yml, .github/workflows/release.yml, .github/workflows/security.yml, .github/workflows/checksum.yml, .github/workflows/changelog.yml, .github/workflows/spell-check.yml |  |
|  | servizio o API | .github/workflows/pages.yml:69, docs/public/CNAME:1 | github.pages | .github/workflows/pages.yml |  |
| SignPath | servizio o API | .github/workflows/release.yml:88, .github/workflows/release.yml:134 |  | .github/workflows/release.yml |  |
|  | servizio o API | scripts/sign-macos.sh:9, .github/workflows/release.yml:164 | apple | scripts/sign-macos.sh |  |
|  | servizio o API | .github/dependabot.yml:2 | dependabot | .github/dependabot.yml |  |
| Flathub | servizio o API | scripts/flatpak.sh:4, assets/flatpak/org.squidowl.halloy.json:3 |  | scripts/flatpak.sh | https://flathub.org/repo/flathub.flatpakrepo |

## 9. Entry points

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| halloy | src/main.rs::main | src/main.rs:59 | Desktop application entry point: handles --version, IPC URL forwarding, single-instance lock, config/window load, and iced::daemon |
| halloy | build.rs::main | build.rs:1 | Cargo build script compiling Windows resource metadata from assets/windows/halloy.rc |
| data | data/build.rs::main | data/build.rs:6 | Cargo build script embedding VERSION and GIT_HASH at compile time |

### screen

| name | module | symbol | at |
| --- | --- | --- | --- |
| Welcome | halloy | src/screen/welcome.rs::Welcome | src/screen/welcome.rs:22 |
| Help | halloy | src/screen/help.rs::Help | src/screen/help.rs:22 |
| Dashboard | halloy | src/screen/dashboard.rs::Dashboard | src/screen/dashboard.rs:56 |
| Sidebar | halloy | src/screen/dashboard/sidebar.rs::Sidebar | src/screen/dashboard/sidebar.rs:105 |
| Command Bar | halloy | src/screen/dashboard/command_bar.rs::CommandBar | src/screen/dashboard/command_bar.rs:10 |
| Theme Editor | halloy | src/screen/dashboard/theme_editor.rs::ThemeEditor | src/screen/dashboard/theme_editor.rs:48 |
| Channel buffer | halloy | src/buffer/channel.rs::Channel | src/buffer/channel.rs:284 |
| Query buffer | halloy | src/buffer/query.rs::Query | src/buffer/query.rs:209 |
| Server buffer | halloy | src/buffer/server.rs::Server | src/buffer/server.rs:387 |
| Logs buffer | halloy | src/buffer/logs.rs::Logs | src/buffer/logs.rs:122 |
| Highlights / Channel Monitor feed | halloy | src/buffer/message_feed.rs::MessageFeed | src/buffer/message_feed.rs:434 |
| Search buffer | halloy | src/buffer/search.rs::Search | src/buffer/search.rs:62 |
| File Transfers buffer | halloy | src/buffer/file_transfers.rs::FileTransfers | src/buffer/file_transfers.rs:66 |
| Channel Discovery buffer | halloy | src/buffer/channel_discovery.rs::ChannelDiscovery | src/buffer/channel_discovery.rs:37 |
| Config Editor buffer | halloy | src/buffer/config_editor.rs::ConfigEditor | src/buffer/config_editor.rs:68 |
| About modal | halloy | src/modal/about.rs::About | src/modal/about.rs:35 |
| ConfirmFileUpload modal | halloy | src/modal/confirm_file_upload.rs::view | src/modal/confirm_file_upload.rs:8 |
| ServerConnect modal | halloy | src/modal/connect_to_server.rs::view | src/modal/connect_to_server.rs:10 |
| ImagePreview modal | halloy | src/modal/image_preview.rs::view | src/modal/image_preview.rs:12 |
| KeyringPassword modal | halloy | src/modal/keyring_password.rs::KeyringPassword | src/modal/keyring_password.rs:11 |
| PromptBeforeOpenUrl modal | halloy | src/modal/prompt_before_open_url.rs::view | src/modal/prompt_before_open_url.rs:9 |
| ReloadConfigurationError modal | halloy | src/modal/reload_configuration_error.rs::view | src/modal/reload_configuration_error.rs:10 |
| Reaction modal | halloy | src/screen/dashboard/modal/reaction.rs::State | src/screen/dashboard/modal/reaction.rs:18 |
| Redaction modal | halloy | src/screen/dashboard/modal/redaction.rs::State | src/screen/dashboard/modal/redaction.rs:9 |

### subscription

| module | what | symbol | at |
| --- | --- | --- | --- |
| halloy | Per-server IRC connection stream subscription | src/stream.rs::run | src/stream.rs:35 |
| halloy | External URL scheme IPC socket/pipe (or macOS event) subscription | src/url.rs::listen | src/url.rs:55 |
| halloy | Global Iced keyboard, mouse, and file-drop events | src/event.rs::events | src/event.rs:15 |
| halloy | Window resize, move, focus, and close events | src/window.rs::events | src/window.rs:186 |
| halloy | OS suspend/resume (logind/macOS) and netwatcher interface change subscription | src/system.rs::events | src/system.rs:36 |
| halloy | Unix SIGUSR1 (reload config), SIGTERM, and SIGINT subscription | src/unix_signal.rs::subscription | src/unix_signal.rs:57 |
| halloy | OS dark/light color-scheme change subscription via mundy | src/appearance.rs::subscription | src/appearance.rs:68 |
| ipc | Local socket / named pipe listener accepting forwarded URLs | ipc/src/server.rs::listen | ipc/src/server.rs:55 |

### url_scheme

| module | path | schemes | handler | at |
| --- | --- | --- | --- | --- |
| data |  | irc, irc+insecure, ircs, ws, ws+insecure, wss | data/src/url.rs::parse | data/src/url.rs:87 |
| data | /theme | halloy | data/src/url.rs::parse | data/src/url.rs:98 |

### page

| module | template | route | at |
| --- | --- | --- | --- |
| docs | docs/index.md | / | docs/index.md:1 |
| docs | docs/installation.md | /installation | docs/installation.md:1 |
| docs | docs/getting-started.md | /getting-started | docs/getting-started.md:1 |
| docs | docs/configuration.md | /configuration | docs/configuration.md:1 |
| docs | docs/commands.md | /commands | docs/commands.md:1 |
| docs | docs/uninstallation.md | /uninstallation | docs/uninstallation.md:1 |
| docs | docs/contributing.md | /contributing | docs/contributing.md:1 |
| docs | docs/get-in-touch.md | /get-in-touch | docs/get-in-touch.md:1 |

### scheduled

| module | what | schedule | at |
| --- | --- | --- | --- |
| halloy | Daily RustSec cargo-audit vulnerability scan | 25 4 * * * | .github/workflows/security.yml:20 |
| halloy | Dependabot Cargo dependency updates | monthly | .github/dependabot.yml:6 |
| halloy | Dependabot GitHub Actions updates | weekly | .github/dependabot.yml:15 |

### test

| module | symbol | at | count |
| --- | --- | --- | --- |
| halloy | src/buffer/input_view.rs::tests | src/buffer/input_view.rs:3174 | 11 |
| halloy | src/buffer/input_view/exec.rs::tests | src/buffer/input_view/exec.rs:70 | 3 |
| halloy | src/widget/reaction_row.rs::tests | src/widget/reaction_row.rs:306 | 6 |
| data | data/src/history/database.rs::tests | data/src/history/database.rs:1822 | 7 |
| data | data/src/config/keyring.rs::tests | data/src/config/keyring.rs:223 | 14 |
| data | data/src/command/alias.rs::tests | data/src/command/alias.rs:274 | 32 |
| data | data/src/url.rs::tests | data/src/url.rs:312 | 15 |
| data | data/src/fileupload.rs::tests | data/src/fileupload.rs:256 | 7 |
| data | data/src/preview.rs::tests | data/src/preview.rs:716 | 8 |
| irc | irc/src/codec.rs::iso_8859_1_fallback | irc/src/codec.rs:125 | 4 |
| irc_proto | irc/proto/src/parse.rs::tests | irc/proto/src/parse.rs:204 | 4 |
| irc_proto | irc/proto/src/format.rs::tests | irc/proto/src/format.rs:87 | 2 |
| irc_proto | irc/proto/src/lib.rs::tests | irc/proto/src/lib.rs:139 | 4 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | method | to | what | caller | at | url |
| --- | --- | --- | --- | --- | --- | --- |
| tcp |  | IRC server | Direct TCP connection to configured IRC server | irc/src/connection.rs::new | irc/src/connection.rs:74 |  |
| tls |  | IRC server | TLS handshake over IRC stream with platform verifier or custom root/client certs | irc/src/connection/tls.rs::connect | irc/src/connection/tls.rs:15 |  |
| websocket |  | IRC server | IRCv3 WebSocket (ws/wss) transport handshake and framing | irc/src/connection/websocket.rs::connect | irc/src/connection/websocket.rs:40 |  |
| http-proxy |  | IRC server | HTTP CONNECT proxy tunnel for IRC connections | irc/src/connection/proxy.rs::connect_http | irc/src/connection/proxy.rs:77 |  |
| socks5-proxy |  | IRC server | SOCKS5 proxy tunnel for IRC connections | irc/src/connection/proxy.rs::connect_socks5 | irc/src/connection/proxy.rs:101 |  |
| tor |  | Tor network | Embedded Arti Tor client circuit when compiled with --features tor | irc/src/connection/proxy.rs::connect_tor | irc/src/connection/proxy.rs:135 |  |
| tcp |  | DCC peer | Outbound TCP connection to DCC peer for file transfer | data/src/file_transfer/task.rs::Task | data/src/file_transfer/task.rs:287 |  |
| tcp-listen |  | DCC peer | Listening TCP socket accepting Reverse DCC or outgoing DCC peer connection | irc/src/connection.rs::listen_and_accept | irc/src/connection.rs:124 |  |
| http | POST | IRC filehost | Streams local file via HTTP POST with optional Basic or TLS client-cert auth | data/src/fileupload.rs::upload | data/src/fileupload.rs:155 |  |
| http | GET | Remote web hosts | Fetches web pages for OpenGraph cards and inline/avatar images | data/src/preview.rs::fetch | data/src/preview.rs:452 |  |
| http | GET | Remote web hosts | Fetches IRC server network icon images | data/src/server_icon.rs::fetch | data/src/server_icon.rs:213 |  |
| http | GET | GitHub | Queries latest Halloy release tag on application startup | data/src/version.rs::latest_remote_version | data/src/version.rs:53 | https://api.github.com/repos/squidowl/halloy/releases/latest |
| os-api |  | OS keyring | Reads stored password from platform keyring under service chat.halloy | data/src/config/keyring.rs::get_password | data/src/config/keyring.rs:120 |  |
| os-api |  | OS keyring | Writes password into platform keyring under service chat.halloy | data/src/config/keyring.rs::set_password | data/src/config/keyring.rs:136 |  |
| browser-open |  | Halloy Themes | Opens external browser to submit base64-encoded theme | src/screen/dashboard/theme_editor.rs::ThemeEditor | src/screen/dashboard/theme_editor.rs:211 | https://themes.halloy.chat/submit?e={} |
| browser-open |  | Github Pages | Opens Halloy documentation website in external browser | src/screen/welcome.rs::Welcome | src/screen/welcome.rs:46 | https://halloy.chat |
| ci-action |  | SignPath | Submits Windows binary and installer signing requests | .github/workflows/release.yml | .github/workflows/release.yml:88 |  |
| cli |  | Apple | Signs and notarizes Halloy.app with Apple Developer ID | scripts/sign-macos.sh | scripts/sign-macos.sh:9 |  |
| cli |  | Flathub | Installs Freedesktop Flatpak runtime and Rust SDK | scripts/flatpak.sh | scripts/flatpak.sh:5 |  |

## 12. Stores

| store | kind | defined_in | reads | writes |
| --- | --- | --- | --- | --- |
| history.sqlite3/history | sqlite-table | data/src/history/database.rs:224 | data/src/history/database.rs::is_imported, data/src/history/database.rs::metadata, data/src/history/database.rs::read_metadata | data/src/history/database.rs::import, data/src/history/database.rs::mark_as_read, data/src/history/database.rs::clear, data/src/history/database.rs::metadata |
| history.sqlite3/message | sqlite-table | data/src/history/database.rs:236 | data/src/history/database.rs::window, data/src/history/database.rs::monitor_window, data/src/history/database.rs::read_window, data/src/history/database.rs::message, data/src/history/storage/searcher.rs::search | data/src/history/database.rs::insert_normalized, data/src/history/database.rs::reaction, data/src/history/database.rs::redaction, data/src/history/database.rs::preview, data/src/history/database.rs::remove, data/src/history/database.rs::import, data/src/history/database.rs::clear |
| history.sqlite3/message_search | sqlite-fts5 | data/src/history/database.rs:251 | data/src/history/database.rs::search, data/src/history/storage/searcher.rs::search | data/src/history/database.rs::index |
| history.sqlite3/search_state | sqlite-table | data/src/history/database.rs:256 | data/src/history/database.rs:267 | data/src/history/database.rs:374 |
| history.sqlite3/search_pending | sqlite-table | data/src/history/database.rs:258 | data/src/history/database.rs:304 | data/src/history/database.rs:319, data/src/history/database.rs:1142, data/src/history/database.rs:1338, data/src/history/database.rs:1516 |
| drafts.json | filesystem | data/src/input.rs:511 | data/src/input.rs:551 | data/src/input.rs:544, data/src/input.rs:503 |
| targets/*.json (fallback msdb/*-targets.json) | filesystem | data/src/history/storage.rs:2064 | data/src/history/storage.rs:740 | data/src/history/storage.rs:2022 |
| config.toml | filesystem | data/src/config.rs:542 | data/src/config.rs:549, data/src/config.rs:734, data/src/config.rs:749, src/buffer/config_editor.rs:251 | data/src/config.rs:776, src/buffer/config_editor.rs:215 |
| themes/*.toml | filesystem | data/src/config.rs:676 | data/src/config.rs:659 | data/src/appearance/theme.rs:76 |
| sounds/* | filesystem | data/src/audio.rs:96 | data/src/audio.rs:25 |  |
| dashboard.json.gz | filesystem | data/src/dashboard.rs:141 | data/src/dashboard.rs:118 | data/src/dashboard.rs:128 |
| window.json | filesystem | data/src/window.rs:85 | data/src/window.rs:47 | data/src/window.rs:72 |
| history.lock | filesystem | src/main.rs:83 |  | src/main.rs:83 |
| known_filehosts | filesystem | data/src/known_filehosts.rs:67 | data/src/known_filehosts.rs:33 | data/src/known_filehosts.rs:57 |
| logs/halloy.*.log | filesystem | data/src/log.rs:20 |  | data/src/log.rs:24, data/src/log.rs:59 |
| irc_protocol_logs/* | filesystem | data/src/stream.rs:907 |  | data/src/stream.rs:953 |
| history/*.json.gz (legacy) | filesystem | data/src/history/legacy.rs:18 | data/src/history/legacy.rs:64, data/src/history/legacy.rs:71 |  |
| cache_dir/halloy/previews | filesystem | src/screen/dashboard.rs:5445 | data/src/cache.rs:63 | data/src/cache.rs:87, data/src/cache.rs:105 |
| cache_dir/halloy/server_icons | filesystem | data/src/server_icon.rs:145 | data/src/cache.rs:63 | data/src/cache.rs:87, data/src/server_icon.rs:295 |
| urlserver.sock / ipc.txt | ipc-socket | ipc/src/server.rs:33 | ipc/src/client.rs:17, ipc/src/server.rs:74 | ipc/src/server.rs:41, ipc/src/server.rs:51, ipc/src/client.rs:24 |
| OS keyring (chat.halloy) | os-keyring | data/src/config/keyring.rs:5 | data/src/config/keyring.rs:120 | data/src/config/keyring.rs:136 |

## 13. Configuration

| what |
| --- |
| files |
| env_vars |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | whole_system | runner | scope | configured_in | before | needs | in_daodan | evidence | note | shell | also_in | from_docs | port | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests |  |  |  | . | cargo, nextest, run, --locked, --profile, ci, --workspace, --all-targets | ci | dichiarato | .github/workflows/build.yml:97 | cargo nextest run --locked --profile ci --workspace --all-targets | Runs all 215 workspace unit tests across halloy, data, irc, and irc_proto using cargo-nextest in CI. | yes | cargo-nextest | unit | .config/nextest.toml:1 | `[{"root": ".", "argv": ["sudo", "apt", "install", "$(cat .github/linux-deps.txt)", "git", "mold", "clang"], "declared_in": ".github/workflows/build.yml:70"}]` | `{"files": [{"name": "Cargo.lock", "at": ".github/workflows/build.yml:97"}, {"name": ".config/nextest.toml", "at": ".config/nextest.toml:1"}], "tools": [{"name": "rust", "at": ".github/workflows/build.yml:72"}, {"name": "cargo-nextest", "at": ".github/workflows/build.yml:95"}]}` | not measured |  |  |  |  |  |  |  |
| tests | halloy |  |  | . | cargo, test, -p, halloy | convention | dichiarato | Cargo.toml:2 | name = "halloy" | Runs the 20 unit tests in the halloy binary crate. |  | cargo test | unit |  |  | `{"tools": [{"name": "cargo", "at": "Cargo.toml:1"}]}` | not measured | src/buffer/input_view.rs:3174, src/buffer/input_view/exec.rs:70, src/widget/reaction_row.rs:306 |  |  |  |  |  |  |
| tests | data |  |  | . | cargo, test, -p, data | convention | dichiarato | data/Cargo.toml:2 | name = "data" | Runs the 181 unit tests in the data library crate. |  | cargo test | unit |  |  | `{"tools": [{"name": "cargo", "at": "data/Cargo.toml:1"}]}` | not measured | data/src/history/database.rs:1822, data/src/config/keyring.rs:223, data/src/command/alias.rs:274 | data/src/history/legacy.rs:384 loads fixture data/tests/message/f525f6a90ec5667c6e9b6692ec03da4ce57dbc72.json as an ungated unit test; data/Cargo.toml:14 declares a message_tests feature that is currently unused by #[cfg] gates. |  |  |  |  |  |
| tests | irc |  |  | . | cargo, test, -p, irc | convention | dichiarato | irc/Cargo.toml:2 | name = "irc" | Runs the 4 codec unit tests in the irc library crate. |  | cargo test | unit |  |  | `{"tools": [{"name": "cargo", "at": "irc/Cargo.toml:1"}]}` | not measured | irc/src/codec.rs:124 |  |  |  |  |  |  |
| tests | irc_proto |  |  | . | cargo, test, -p, irc_proto | convention | dichiarato | irc/proto/Cargo.toml:2 | name = "irc_proto" | Runs the 10 IRCv3 parser and formatter unit tests in the irc_proto library crate. |  | cargo test | unit |  |  | `{"tools": [{"name": "cargo", "at": "irc/proto/Cargo.toml:1"}]}` | not measured | irc/proto/src/parse.rs:204, irc/proto/src/format.rs:87, irc/proto/src/lib.rs:139 |  |  |  |  |  |  |
| prepares | halloy |  |  | . | sudo, apt, install, $(cat .github/linux-deps.txt), git, mold, clang | ci | dichiarato | .github/workflows/build.yml:70 | sudo apt install $(cat .github/linux-deps.txt) git mold clang | Installs Linux native build libraries (D-Bus, udev, xkbcommon, fontconfig, ALSA, XCB) plus mold and clang for CI builds. |  |  |  |  |  | `{"files": [{"name": ".github/linux-deps.txt", "at": ".github/workflows/build.yml:70"}]}` | not measured |  |  | yes |  |  |  |  |
| prepares | halloy |  |  | . | sudo, apt, install, $(cat .github/linux-deps.txt), git | ci | dichiarato | .github/workflows/release.yml:44 | sudo apt install $(cat .github/linux-deps.txt) git | Installs Linux native system libraries required for release packaging builds. |  |  |  |  |  | `{"files": [{"name": ".github/linux-deps.txt", "at": ".github/workflows/release.yml:44"}]}` | not measured |  |  | yes | .github/workflows/nightly.yml:59 |  |  |  |
| prepares | halloy |  |  | . | choco, install, innosetup, --no-progress, --yes | ci | dichiarato | .github/workflows/release.yml:66 | choco install innosetup --no-progress --yes | Installs Inno Setup on Windows CI runners before packaging the Windows installer. |  |  |  |  |  | `{"tools": [{"name": "chocolatey", "at": ".github/workflows/release.yml:66"}]}` | not measured |  |  |  | .github/workflows/nightly.yml:81 |  |  |  |
| prepares | halloy |  | assets/flatpak/org.squidowl.halloy.json | . | cargo, --offline, fetch, --manifest-path, Cargo.toml, --verbose | project | dichiarato | assets/flatpak/org.squidowl.halloy.json:33 | cargo --offline fetch --manifest-path Cargo.toml --verbose | Pre-fetches Cargo crates from vendored Flatpak sources before offline compilation. |  |  |  |  |  | `{"env": [{"name": "CARGO_HOME", "at": "assets/flatpak/org.squidowl.halloy.json:29"}]}` | not measured |  |  |  |  |  |  |  |
| prepares | docs |  |  | docs | bun, install, --frozen-lockfile | ci | dichiarato | .github/workflows/docs.yml:38 | bun install --frozen-lockfile | Installs VitePress and documentation dev dependencies with Bun using the locked lockfile. |  |  |  |  |  | `{"files": [{"name": "docs/package.json", "at": "docs/package.json:1"}, {"name": "docs/bun.lock", "at": "docs/bun.lock:1"}], "tools": [{"name": "bun", "at": ".github/workflows/docs.yml:33"}]}` | not measured |  |  |  | .github/workflows/pages.yml:46 |  |  |  |
| builds | halloy |  |  | . | cargo, build, --release | project | dichiarato | docs/installation.md:85 | cargo build --release | Compiles the Halloy desktop client in release mode from source. |  |  |  |  |  | `{"tools": [{"name": "cargo", "at": "Cargo.toml:1"}]}` | not measured |  |  |  |  | yes |  |  |
| builds | halloy |  |  | . | cargo, build, --features, tor | project | dichiarato | docs/guides/optional-features.md:11 | cargo build --features tor | Compiles Halloy with optional embedded Tor (arti-client) transport enabled. |  |  |  |  |  | `{"tools": [{"name": "cargo", "at": "Cargo.toml:1"}]}` | not measured |  |  |  |  | yes |  |  |
| builds | halloy |  |  | . | cargo, build, --release, --features, tor | project | dichiarato | docs/guides/optional-features.md:14 | cargo build --release --features tor | Compiles Halloy in release mode with optional Tor transport enabled. |  |  |  |  |  | `{"tools": [{"name": "cargo", "at": "Cargo.toml:1"}]}` | not measured |  |  |  |  | yes |  |  |
| builds | halloy |  |  | . | bash, scripts/build-macos.sh | ci | dichiarato | .github/workflows/release.yml:21 | bash scripts/build-macos.sh | Builds a universal x86_64/aarch64 macOS Halloy.app bundle using the packaging profile. |  |  |  |  |  | `{"tools": [{"name": "rust", "at": ".github/workflows/release.yml:36"}]}` | not measured |  |  |  | .github/workflows/nightly.yml:30 |  |  |  |
| builds | halloy |  | scripts/build-macos.sh | . | cargo, build, --profile, $PROFILE, --locked, --target=x86_64-apple-darwin | project | dichiarato | scripts/build-macos.sh:28 | cargo build --profile $PROFILE --locked --target=x86_64-apple-darwin | Compiles the Intel macOS slice of the universal Halloy binary. |  |  |  |  |  | `{"env": [{"name": "MACOSX_DEPLOYMENT_TARGET", "at": "scripts/build-macos.sh:25"}]}` | not measured |  |  | yes |  |  |  |  |
| builds | halloy |  | scripts/build-macos.sh | . | cargo, build, --profile, $PROFILE, --locked, --target=aarch64-apple-darwin | project | dichiarato | scripts/build-macos.sh:29 | cargo build --profile $PROFILE --locked --target=aarch64-apple-darwin | Compiles the Apple Silicon slice of the universal Halloy binary. |  |  |  |  |  | `{"env": [{"name": "MACOSX_DEPLOYMENT_TARGET", "at": "scripts/build-macos.sh:25"}]}` | not measured |  |  | yes |  |  |  |  |
| builds | halloy |  |  | . | bash, scripts/package-macos.sh | ci | dichiarato | .github/workflows/release.yml:178 | bash scripts/package-macos.sh | Packages the built Halloy.app bundle into a compressed macOS DMG disk image. |  |  |  |  | `[{"root": ".", "argv": ["bash", "scripts/build-macos.sh"], "declared_in": ".github/workflows/release.yml:21"}]` |  | not measured |  |  |  | .github/workflows/nightly.yml:109 |  |  |  |
| builds | halloy |  |  | . | bash, scripts/build-windows.sh | ci | dichiarato | .github/workflows/release.yml:74 | bash scripts/build-windows.sh | Sets the package version from VERSION and compiles target/packaging/halloy.exe for x86_64 Windows. |  |  |  |  |  | `{"tools": [{"name": "cargo-edit", "at": ".github/workflows/release.yml:62"}]}` | not measured |  |  |  | .github/workflows/nightly.yml:89 |  |  |  |
| builds | halloy |  | scripts/build-windows.sh | . | cargo, build, --profile, $PROFILE, --locked, --target=$TARGET | project | dichiarato | scripts/build-windows.sh:20 | cargo build --profile $PROFILE --locked --target=$TARGET | Compiles the Windows x86_64-pc-windows-msvc executable with the packaging profile. |  |  |  |  |  |  | not measured |  |  | yes |  |  |  |  |
| builds | halloy |  |  | . | bash, scripts/build-windows-installer.sh | ci | dichiarato | .github/workflows/release.yml:120 | bash scripts/build-windows-installer.sh | Builds the stable Windows Inno Setup installer executable. |  |  |  |  | `[{"root": ".", "argv": ["choco", "install", "innosetup", "--no-progress", "--yes"], "declared_in": ".github/workflows/release.yml:66"}, {"root": ".", "argv": ["bash", "scripts/build-windows.sh"], "declared_in": ".github/workflows/release.yml:74"}]` | `{"files": [{"name": "inno/halloy.iss", "at": "scripts/build-windows-installer.sh:4"}]}` | not measured |  |  |  |  |  |  |  |
| builds | halloy |  |  | . | bash, scripts/build-windows-installer.sh, --nightly | ci | dichiarato | .github/workflows/nightly.yml:93 | bash scripts/build-windows-installer.sh --nightly | Builds the nightly Windows Inno Setup installer executable. |  |  |  |  | `[{"root": ".", "argv": ["choco", "install", "innosetup", "--no-progress", "--yes"], "declared_in": ".github/workflows/nightly.yml:81"}, {"root": ".", "argv": ["bash", "scripts/build-windows.sh"], "declared_in": ".github/workflows/nightly.yml:89"}]` |  | not measured |  |  |  |  |  |  |  |
| builds | halloy |  |  | . | bash, scripts/package-linux.sh, package | ci | dichiarato | .github/workflows/release.yml:30 | bash scripts/package-linux.sh package | Builds Halloy for Linux and packages binary, desktop entry, appdata, and icons into a tar.gz archive. |  |  |  |  | `[{"root": ".", "argv": ["sudo", "apt", "install", "$(cat .github/linux-deps.txt)", "git"], "declared_in": ".github/workflows/release.yml:44"}]` |  | not measured |  |  |  | .github/workflows/nightly.yml:39 |  |  |  |
| builds | halloy |  | scripts/package-linux.sh | . | cargo, build, --locked, --profile, $PROFILE | project | dichiarato | scripts/package-linux.sh:20 | cargo build --locked --profile $PROFILE | Compiles the Linux Halloy binary under the packaging profile inside package-linux.sh. |  |  |  |  |  |  | not measured |  |  | yes |  |  |  |  |
| builds | halloy |  | assets/flatpak/org.squidowl.halloy.json | . | cargo, --offline, build, --profile, packaging, --verbose | project | dichiarato | assets/flatpak/org.squidowl.halloy.json:34 | cargo --offline build --profile packaging --verbose | Compiles Halloy offline inside the Flatpak sandbox. |  |  |  |  |  | `{"env": [{"name": "CARGO_HOME", "at": "assets/flatpak/org.squidowl.halloy.json:29"}]}` | not measured |  |  |  |  |  |  |  |
| builds | halloy |  |  | . | bash, scripts/flatpak.sh | project | dichiarato | scripts/flatpak.sh:1 | #!/bin/bash | Generates Flatpak Cargo sources and builds/installs the org.squidowl.halloy Flatpak locally. |  |  |  |  |  | `{"files": [{"name": "assets/flatpak/org.squidowl.halloy.json", "at": "scripts/flatpak.sh:26"}], "tools": [{"name": "flatpak-builder", "at": "scripts/flatpak.sh:21"}]}` | not measured |  |  |  |  |  |  |  |
| builds | halloy |  |  | . | bash, scripts/install-linux.sh | project | dichiarato | scripts/install-linux.sh:26 | cargo install --locked --force --path | Builds and installs Halloy together with its Linux desktop entry, icons, and appdata into ~/.local (or --prefix). |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |
| builds | docs |  |  | docs | bun, run, docs:build | ci | dichiarato | .github/workflows/docs.yml:56 | bun run docs:build | Builds the static VitePress documentation site into docs/.vitepress/dist in CI. |  |  |  |  | `[{"root": "docs", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/docs.yml:38"}]` |  | not measured |  |  |  | .github/workflows/pages.yml:50 |  |  |  |
| builds | docs |  |  | docs | bun, run, docs:build | project | dichiarato | docs/package.json:10 | "docs:build": "vitepress build" | Builds the static VitePress documentation website locally. |  |  |  |  | `[{"root": "docs", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/docs.yml:38"}]` |  | not measured |  |  |  |  |  |  |  |
| starts | halloy | Desktop client |  | . | cargo, run, --release | project | dichiarato | docs/installation.md:86 | cargo run --release | Compiles and launches the native Iced Halloy desktop IRC client in release mode. |  |  |  |  |  | `{"tools": [{"name": "cargo", "at": "Cargo.toml:1"}]}` | not measured |  | Desktop GUI application; listens on no TCP port (uses a local Unix socket urlserver.sock or Windows named pipe for single-instance URL handoff). |  |  | yes |  | desktop |
| starts | halloy | Desktop client |  | . | cargo, run | convention | dichiarato | Cargo.toml:2 | name = "halloy" | Compiles and launches the Halloy desktop IRC client in dev mode via Cargo convention. |  |  |  |  |  | `{"tools": [{"name": "cargo", "at": "Cargo.toml:1"}]}` | not measured |  |  |  |  |  |  | desktop |
| starts | docs | Documentation site |  | docs | bun, run, docs:dev | project | dichiarato | docs/package.json:9 | "docs:dev": "vitepress dev" | Starts the VitePress development server for the Halloy documentation site. |  |  |  |  | `[{"root": "docs", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/docs.yml:38"}]` |  | not measured |  |  |  |  |  |  | web |
| starts | docs | Documentation site |  | docs | bun, run, docs:preview | project | dichiarato | docs/package.json:11 | "docs:preview": "vitepress preview" | Serves the built static VitePress documentation bundle locally for preview. |  |  |  |  | `[{"root": "docs", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/docs.yml:38"}, {"root": "docs", "argv": ["bun", "run", "docs:build"], "declared_in": "docs/package.json:10"}]` |  | not measured |  |  |  |  |  |  | web |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | port | surface | before | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Desktop client | . | cargo, run | proposal | proposto | Starts the VitePress documentation site and the Halloy desktop client together. | All five Rust workspace crates compile into the single halloy binary; no root script launches both the desktop client and the VitePress docs server together, so installing/starting docs:dev in docs/ alongside cargo run in the workspace root starts both parts locally. | yes |  | desktop | `[{"root": "docs", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/docs.yml:38"}, {"root": "docs", "argv": ["bun", "run", "docs:dev"], "declared_in": "docs/package.json:9"}]` | Cargo.toml:2, src/main.rs:59, docs/package.json:9 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HALLOY_PORTABLE_DIR | Directory override used for both config_dir and data_dir when running Halloy in portable mode. | no | data, halloy | starts | data/src/environment.rs:41 | no | portable mode config and data directory |  |  |
| RUST_LOG | Overrides the file and log-pane log level filter configured in config.toml. | no | halloy | starts | src/logger.rs:16 | no | override log verbosity level |  |  |
| LC_ALL | Highest-precedence POSIX locale variable used to format message timestamps on Unix. | no | data | starts | data/src/time/unix.rs:8 | no | Unix timestamp locale formatting |  |  |
| LC_TIME | POSIX time locale variable used to format message timestamps on Unix. | no | data | starts | data/src/time/unix.rs:8 | no | Unix timestamp locale formatting |  |  |
| LANG | Fallback POSIX locale variable used for timestamp formatting on Unix. | no | data | starts | data/src/time/unix.rs:8 | no | fallback Unix timestamp locale formatting |  |  |
| GITHUB_SHA | Git commit hash read by data/build.rs to set compile-time GIT_HASH before falling back to local git describe. | no | data | builds, release | data/build.rs:53 | no | embedded commit hash when git metadata is absent | data/build.rs:60 |  |
| CARGO_TERM_COLOR | Enables colored Cargo terminal output in CI logs. | no | halloy | tests, builds | .github/workflows/build.yml:23 | no |  |  | `[{"where": "ci", "at": ".github/workflows/build.yml:23", "how": "literal"}]` |
| RUSTFLAGS | Extra rustc compiler flags passed by CI (selects clang and mold linker on Ubuntu runners). | no | halloy | tests, builds | .github/workflows/build.yml:62 | no | clang/mold linker flags on Linux CI |  | `[{"where": "ci", "at": ".github/workflows/build.yml:58", "how": "literal"}]` |
| MACOSX_DEPLOYMENT_TARGET | Minimum macOS deployment target (11.0) exported when building the universal macOS binary. | no | halloy | builds, release | scripts/build-macos.sh:25 | no |  | scripts/build-macos.sh:25 | `[{"where": "script", "at": "scripts/build-macos.sh:25", "how": "literal"}]` |
| ISCC | Optional explicit path to ISCC.exe for compiling inno/halloy.iss when not on PATH. | no | halloy | builds, release | scripts/build-windows-installer.sh:10 | no | custom path to Inno Setup compiler | scripts/build-windows-installer.sh:12 |  |
| HALLOY_VERSION | Halloy version string read by Inno Setup when compiling inno/halloy.iss. | no | halloy | builds, release | inno/halloy.iss:5 | yes |  |  | `[{"where": "script", "at": "scripts/build-windows-installer.sh:36", "how": "reference"}]` |
| HALLOY_SOURCE_DIR | Repository source directory passed to Inno Setup for locating packaged assets and binaries. | no | halloy | builds, release | inno/halloy.iss:6 | yes |  |  | `[{"where": "script", "at": "scripts/build-windows-installer.sh:37", "how": "reference"}]` |
| HALLOY_OUTPUT_DIR | Output directory where Inno Setup writes the Windows installer executable. | no | halloy | builds, release | inno/halloy.iss:7 | yes |  |  | `[{"where": "script", "at": "scripts/build-windows-installer.sh:38", "how": "reference"}]` |
| HALLOY_OUTPUT_BASE_FILENAME | Base filename for the generated Windows Inno Setup installer executable. | no | halloy | builds, release | scripts/build-windows-installer.sh:45, inno/halloy.iss:8 | no |  | scripts/build-windows-installer.sh:43 | `[{"where": "script", "at": "scripts/build-windows-installer.sh:45", "how": "reference"}]` |
| CARGO_HOME | Cargo cache/home directory used inside the Flatpak build sandbox. | no | halloy | prepares, builds | assets/flatpak/org.squidowl.halloy.json:29 | no |  |  | `[{"where": "deployment", "at": "assets/flatpak/org.squidowl.halloy.json:29", "how": "literal"}]` |
| DOCS_VERSION | Release version label shown in the documentation navigation menu. | no | docs | starts, builds, release | docs/.vitepress/config.mts:4 | no | custom release label in VitePress navigation | docs/.vitepress/config.mts:4 |  |
| DOCS_CHANNEL | Selects between release and nightly channel links in the VitePress documentation site. | no | docs | starts, builds, release | docs/.vitepress/config.mts:6 | no | nightly documentation channel badge and links |  | `[{"where": "ci", "at": ".github/workflows/pages.yml:28", "how": "literal"}]` |
| DOCS_SHA | Commit hash truncated into the Nightly badge of the VitePress site. | no | docs | builds, release | docs/.vitepress/config.mts:7 | no | commit SHA in nightly docs badge |  | `[{"where": "ci", "at": ".github/workflows/pages.yml:29", "how": "reference"}]` |
| DOCS_BASE | Base URL path configured for the VitePress static build. | no | docs | starts, builds, release | docs/.vitepress/config.mts:135 | no |  | docs/.vitepress/config.mts:135 | `[{"where": "ci", "at": ".github/workflows/pages.yml:30", "how": "literal"}]` |
| MACOS_CERTIFICATE | Base64-encoded Apple Developer ID PKCS#12 signing certificate for macOS releases. | yes | halloy | release | scripts/sign-macos.sh:9 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:167", "how": "secret"}, {"where": "ci", "at": ".github/workflows/nightly.yml:98", "how": "secret"}]` |
| MACOS_CERTIFICATE_PWD | Password unlocking the macOS signing certificate. | yes | halloy | release | scripts/sign-macos.sh:9 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:168", "how": "secret"}, {"where": "ci", "at": ".github/workflows/nightly.yml:99", "how": "secret"}]` |
| MACOS_CERTIFICATE_NAME | Code-signing identity name passed to codesign on macOS CI. | no | halloy | release | scripts/sign-macos.sh:9 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:169", "how": "secret"}, {"where": "ci", "at": ".github/workflows/nightly.yml:100", "how": "secret"}]` |
| MACOS_CI_KEYCHAIN_PWD | Temporary macOS CI keychain password created during app signing. | yes | halloy | release | scripts/sign-macos.sh:9 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:170", "how": "secret"}, {"where": "ci", "at": ".github/workflows/nightly.yml:101", "how": "secret"}]` |
| MACOS_NOTARIZATION_APPLE_ID | Apple ID submitted to Apple notarization tooling. | no | halloy | release | scripts/sign-macos.sh:9 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:171", "how": "secret"}, {"where": "ci", "at": ".github/workflows/nightly.yml:102", "how": "secret"}]` |
| MACOS_NOTARIZATION_TEAM_ID | Apple Developer Team ID used for macOS notarization. | no | halloy | release | scripts/sign-macos.sh:9 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:172", "how": "secret"}, {"where": "ci", "at": ".github/workflows/nightly.yml:103", "how": "secret"}]` |
| MACOS_NOTARIZATION_PWD | App-specific password for Apple notarization. | yes | halloy | release | scripts/sign-macos.sh:9 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:173", "how": "secret"}, {"where": "ci", "at": ".github/workflows/nightly.yml:104", "how": "secret"}]` |
| GITHUB_TOKEN | GitHub Actions token used to create releases and upload release assets. | yes |  | release | .github/workflows/release.yml:196, .github/workflows/release.yml:233, .github/workflows/nightly.yml:128, .github/workflows/nightly.yml:174 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:196", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:233", "how": "secret"}, {"where": "ci", "at": ".github/workflows/nightly.yml:128", "how": "secret"}, {"where": "ci", "at": ".github/workflows/nightly.yml:174", "how": "secret"}]` |
| GH_TOKEN | GitHub CLI token used to delete temporary unsigned Windows release artifacts. | yes |  | release | .github/workflows/release.yml:115, .github/workflows/release.yml:161 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:115", "how": "reference"}]` |

## 17. Logins

| unit | interface | method | has | what | external | at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Desktop client | basic | command!("AUTHENTICATE", param) | Authenticates to a user-configured IRC server via SASL PLAIN, server PASS, or NickServ IDENTIFY using credentials from config.toml, a password file, a command, or the OS keyring (prompted via the KeyringPassword modal when missing). | IRC server | data/src/client.rs:1884 | `{"from": "external", "env": [], "documented_in": "docs/configuration/servers.md:1"}` | IRC server authentication and keyring unlock, Channel and direct message sending |
|  | Desktop client | certificate | External { | Authenticates to an IRC server (and optionally its filehost) with a PEM X.509 client certificate and private key via SASL EXTERNAL over TLS. | IRC server | data/src/config/server.rs:497 | `{"from": "external", "env": [], "documented_in": "docs/configuration/servers.md:1"}` | IRC server authentication and keyring unlock, IRCv3 filehost upload |
|  | Desktop client | basic | Some(Auth::Basic { username, password }) | Authenticates HTTP POST uploads to a server-advertised or overridden IRCv3 filehost using HTTP Basic credentials. | IRC filehost | data/src/fileupload.rs:145 | `{"from": "external", "env": [], "documented_in": "docs/guides/filehost.md:1"}` | IRCv3 filehost upload |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level repository documentation and metadata files (README.md, CHANGELOG.md, LICENSE, PRIVACY.md, SECURITY.md, CODE_SIGNING_POLICY.md, .gitignore, rustfmt.toml) | Repository documentation and tooling metadata rather than runtime code; owned only at the root Halloy node |
| Halloy Themes website backend (https://themes.halloy.chat) | Lives outside this repository; Halloy only opens its /submit URL in the system browser |
| Remote IRC servers, bouncers (soju/ZNC), IRCv3 filehosts, and arbitrary preview target hosts | User-configured external services outside this repository; exact endpoints depend on config.toml at runtime |
| Operating system notification daemons, audio backends, display servers (X11/Wayland/AppKit/Win32), and OS keyring stores | Platform runtime services provided by the host desktop OS outside this repository |
| Flatpak generated-sources.json referenced in assets/flatpak/org.squidowl.halloy.json | Generated dynamically by scripts/flatpak.sh via flatpak-cargo-generator.py and not committed to the repository |
| Optional /exec user-supplied shell commands and password_command external commands | Arbitrary host shell commands configured by the user at runtime in config.toml or chat input |

### Of the graph

| what | why |
| --- | --- |
| Non-enumerated Rust unit test functions | The workspace contains 215 unit tests across 37 files (20 in halloy/3 files, 181 in data/30 files, 0 in ipc, 4 in irc/1 file, 10 in irc_proto/3 files); entry_points.test lists representative test modules per crate rather than all 215 individual test functions |
| Non-enumerated nested VitePress documentation pages | docs/ holds 60 markdown pages total (8 top-level listed in entry_points.page, plus 28 under docs/configuration/ and 24 under docs/guides/) |
| Non-enumerated Iced widget message variants and slash commands | UI interactions flow through Iced Message enums and IRC slash commands across 40+ screen, buffer, modal, and widget modules rather than HTTP routes; routes is empty because Halloy exposes no HTTP server |
| External user-configured IRC servers, filehosts, proxies, and shell commands | Concrete server hosts, filehost URLs, proxy endpoints, /exec shell commands, and password_command scripts are supplied by the user in config.toml or chat input at runtime |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| ipc | ipc crate has no unit or integration tests | ipc/src contains only client.rs, lib.rs, and server.rs with no #[test] functions or tests/ directory | no_tests |
| docs | docs VitePress package has no unit tests | docs/package.json defines only docs:dev, docs:build, and docs:preview; CI runs Lychee link checks and docs:build | no_tests |
| halloy | Desktop client has no automated UI/GUI tests | all 20 tests in src/ are unit tests for input parsing, /exec line parsing, and reaction rows | no_ui_tests |
| docs | Documentation site has no browser UI tests | no Playwright, Cypress, or browser test runner is configured in docs/ | no_ui_tests |
| data | data crate is not started standalone | library crate compiled into the halloy desktop binary | not_started |
| ipc | ipc crate is not started standalone | library crate compiled into the halloy desktop binary | not_started |
| irc | irc crate is not started standalone | library crate compiled into the halloy desktop binary | not_started |
| irc_proto | irc_proto crate is not started standalone | library crate compiled into the halloy desktop binary | not_started |
| halloy | no debug launcher declared or standard runtime attach flag | no .vscode/launch.json exists and Rust native binaries have no built-in attach flag; Cargo.toml:129 only enables iced's dev-dependency debug devtools feature | no_debug |
| data | data crate has no debug command | library crate not started on its own | no_debug |
| ipc | ipc crate has no debug command | library crate not started on its own | no_debug |
| irc | irc crate has no debug command | library crate not started on its own | no_debug |
| irc_proto | irc_proto crate has no debug command | library crate not started on its own | no_debug |
| docs | docs package has no debug command | static VitePress documentation site with no debug configuration declared | no_debug |
| docs | port of bun run docs:dev and bun run docs:preview | neither docs/package.json nor docs/.vitepress/config.mts declares a port; VitePress uses its own default | port_not_declared |
| halloy | IRC SASL/NickServ, IRCv3 filehost, SignPath, and Apple notarization accounts | authenticated IRC/filehost flows require user-owned external IRC credentials or certificates in config.toml/OS keyring, and CI release signing requires external SignPath and Apple Developer secrets | external_account_required |
| halloy | cargo +nightly fmt --all (--check) (.github/workflows/build.yml:41, scripts/format.sh:3), cargo clippy --locked --profile ci --workspace --all-targets -- -D warnings (.github/workflows/build.yml:88,91), typos (.github/workflows/spell-check.yml:17), rustsec/audit-check (.github/workflows/security.yml:34), changelog check (.github/workflows/changelog.yml:16), scripts/sign-macos.sh, scripts/release.sh, scripts/generate-{linux-icons,macos-icns,windows-ico}.sh, gh release upload (.github/workflows/release.yml:249, .github/workflows/nightly.yml:193), and checksum.yml | formatting, linting, security auditing, icon asset generation, signing, and release publishing are outside the five command kinds | other_kind |
| docs | lychee internal and external markdown link checks (.github/workflows/docs.yml:42,49) and GitHub Pages deployment (.github/workflows/pages.yml:69) | link verification and static site deployment are outside the five command kinds | other_kind |
