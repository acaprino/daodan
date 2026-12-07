# spotify_player (`spotify-player`)

Written by `python tests/references/case_pages.py` from the references in `examples/spotify-player/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/aome510/spotify-player |
| commit | 8d17edec9bceb568e23aed290202bc64c9f05eb3 |
| licence | MIT |
| why | Single-binary Rust Cargo workspace for a terminal Spotify client (ratatui TUI, CLI subcommands over a loopback UDP socket, optional daemon, librespot Connect streaming, OS media controls) whose build changes with Cargo features, plus a lyric_finder crate outside the workspace. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 44 |
| flows | 16 |
| flow steps | 110 |
| modules | 2 |
| entry points | 36 |
| routes joined to callers | 2 |
| external calls | 16 |
| stores | 9 |
| declared commands | 31 |
| proposed commands | 1 |
| environment variables | 21 |
| of which secret | 3 |
| logins | 2 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| spotify_player | altro |  |  |  | Terminal Spotify client in Rust: a ratatui TUI, CLI subcommands served over a loopback UDP socket, an optional daemon, an optional integrated librespot Connect player, OS media controls and desktop notifications, plus the separate lyric_finder library crate. | . | `[{"at": "Cargo.toml:2", "has": "members = [\"spotify_player\"]"}, {"at": "spotify_player/Cargo.toml:7", "has": "A Spotify player in the terminal with full feature parity"}]` |  |  |  |  |  |
| Listener | attore | external |  |  | Person with a Spotify account who drives the player from the TUI, the CLI subcommands or the media keys. |  | `[{"at": "spotify_player/src/event/mod.rs:38", "has": "while let Ok(event) = crossterm::event::read() {"}, {"at": "spotify_player/src/cli/handlers.rs:183", "has": "pub fn handle_cli_subcommand"}]` | spotify_player/src/event/mod.rs:38, spotify_player/src/cli/handlers.rs:183 |  |  |  |  |
| Developer | attore | external |  |  | Contributor or maintainer who pushes changes, tags releases and publishes the crates. |  | `[{"at": ".github/workflows/ci.yml:4", "has": "pull_request:"}, {"at": "scripts/publish:11", "has": "cargo publish"}]` | .github/workflows/ci.yml:4, scripts/publish:11 |  |  |  |  |
| Terminal | dispositivo | external |  |  | Terminal emulator that shows the TUI in raw mode on the alternate screen and delivers key, mouse and resize events. |  | `[{"at": "spotify_player/src/ui/mod.rs:80", "has": "crossterm::terminal::enable_raw_mode()?;"}]` | spotify_player/src/ui/mod.rs:80, spotify_player/src/event/mod.rs:38 |  |  |  |  |
| Web browser | dispositivo | external |  |  | The user's browser, opened on the Spotify authorization page during login. |  | `[{"at": "spotify_player/src/auth.rs:228", "has": "open::that_in_background(auth_url);"}]` | spotify_player/src/auth.rs:228 |  |  |  |  |
| Audio output device | dispositivo | external |  |  | Sound output reached through the librespot audio backend chosen by the Cargo feature (rodio, ALSA, PulseAudio, PortAudio, JACK, SDL, GStreamer). |  | `[{"at": "spotify_player/src/streaming.rs:184", "has": "audio_backend::find(None)"}, {"at": "spotify_player/Cargo.toml:95", "has": "rodio-backend = [\"streaming\", \"librespot-playback/rodio-backend\"]"}]` | spotify_player/src/streaming.rs:184 |  |  |  |  |
| Terminal client | applicazione |  | spotify_player | Terminal | The spotify_player binary started without a subcommand: it loads the configuration, opens the Spotify session, spawns the client, socket and watcher tasks and, unless run as a daemon, the terminal event handler and the UI render loop. | spotify_player/src/main.rs, spotify_player/src/ui/mod.rs, spotify_player/src/ui/utils.rs, spotify_player/src/ui/cover_image.rs, spotify_player/src/log_layer.rs, spotify_player/src/utils.rs, spotify_player/src/key.rs, spotify_player/src/command.rs, spotify_player/src/playlist_folders.rs | `[{"at": "spotify_player/src/main.rs:227", "has": "fn main() -> Result<()> {"}, {"at": "spotify_player/src/main.rs:168", "has": "if !state.is_daemon {"}, {"at": "spotify_player/src/ui/mod.rs:38", "has": "pub fn run(state: &SharedState, mut terminal: Terminal) -> Result<()> {"}]` |  |  |  |  |  |
| Library screen | schermata |  | Terminal client | Terminal | Page listing the user's playlists and playlist folders, saved albums and followed artists. | spotify_player/src/ui/page.rs::render_library_page | `[{"at": "spotify_player/src/ui/page.rs:436", "has": "pub fn render_library_page("}, {"at": "spotify_player/src/ui/page.rs:497", "has": "folder_playlists_items(playlist_folder_id)"}]` |  |  |  |  |  |
| Search screen | schermata |  | Terminal client | Terminal | Page with a query input and result lists of tracks, artists, albums, playlists, shows and episodes. | spotify_player/src/ui/page.rs::render_search_page | `[{"at": "spotify_player/src/ui/page.rs:37", "has": "pub fn render_search_page("}, {"at": "spotify_player/src/ui/page.rs:64", "has": "data.caches.search_results(current_query)"}]` |  |  |  |  |  |
| Context screen | schermata |  | Terminal client | Terminal | Page with the tracks or episodes of a playlist, album, artist, show or the liked tracks. | spotify_player/src/ui/page.rs::render_context_page | `[{"at": "spotify_player/src/ui/page.rs:304", "has": "pub fn render_context_page("}, {"at": "spotify_player/src/ui/page.rs:340", "has": "match data.caches.context.get(&id.uri()) {"}]` |  |  |  |  |  |
| Browse screen | schermata |  | Terminal client | Terminal | Page with Spotify browse categories and the playlists of a category. | spotify_player/src/ui/page.rs::render_browse_page | `[{"at": "spotify_player/src/ui/page.rs:580", "has": "pub fn render_browse_page("}, {"at": "spotify_player/src/ui/page.rs:602", "has": "data.browse.categories.as_deref()"}]` |  |  |  |  |  |
| Lyrics screen | schermata |  | Terminal client | Terminal | Page with the lyrics of the playing track. | spotify_player/src/ui/page.rs::render_lyrics_page | `[{"at": "spotify_player/src/ui/page.rs:648", "has": "pub fn render_lyrics_page("}, {"at": "spotify_player/src/ui/page.rs:677", "has": "data.caches.lyrics.get(track_uri)"}]` |  |  |  |  |  |
| Queue screen | schermata |  | Terminal client | Terminal | Page with the playback queue. | spotify_player/src/ui/page.rs::render_queue_page | `[{"at": "spotify_player/src/ui/page.rs:799", "has": "pub fn render_queue_page("}, {"at": "spotify_player/src/ui/page.rs:835", "has": "let queue = match player.queue {"}]` |  |  |  |  |  |
| Command help screen | schermata |  | Terminal client | Terminal | Page listing the commands and actions with their configured key bindings. | spotify_player/src/ui/page.rs::render_commands_help_page | `[{"at": "spotify_player/src/ui/page.rs:729", "has": "pub fn render_commands_help_page("}, {"at": "spotify_player/src/ui/mod.rs:170", "has": "render_commands_help_page"}]` |  |  |  |  |  |
| Logs screen | schermata |  | Terminal client | Terminal | Page with the last log lines kept in memory by the log buffer layer. | spotify_player/src/ui/page.rs::render_logs_page | `[{"at": "spotify_player/src/ui/page.rs:1311", "has": "pub fn render_logs_page("}, {"at": "spotify_player/src/ui/page.rs:1314", "has": "let logs = state.logs.lock();"}]` |  |  |  |  |  |
| Playback bar | schermata |  | Terminal client | Terminal | Window with the playing item, progress bar, volume, cover image (image feature) and audio visualization (streaming). | spotify_player/src/ui/playback.rs | `[{"at": "spotify_player/src/ui/playback.rs:19", "has": "pub fn render_playback_window("}, {"at": "spotify_player/src/ui/playback.rs:28", "has": "let player = state.player.read();"}]` |  |  |  |  |  |
| Popup dialogs | schermata |  | Terminal client | Terminal | Overlays for the device list, playlist choice, playlist creation, action lists, themes, confirmations and in-page search. | spotify_player/src/ui/popup.rs, spotify_player/src/ui/single_line_input.rs | `[{"at": "spotify_player/src/ui/popup.rs:18", "has": "pub fn render_popup("}, {"at": "spotify_player/src/ui/popup.rs:90", "has": "PopupState::DeviceList { .. } => {"}]` |  |  |  |  |  |
| Terminal event handler | funzionalità |  | Terminal client |  | Reads terminal key and mouse events, matches them against the keymap and turns commands and actions into page changes and client requests; also reads the clipboard for Spotify links. | spotify_player/src/event | `[{"at": "spotify_player/src/event/mod.rs:37", "has": "pub fn start_event_handler("}, {"at": "spotify_player/src/event/mod.rs:121", "has": "fn handle_key_event("}]` |  |  |  |  |  |
| Client request handler | funzionalità |  | spotify_player |  | AppClient: receives ClientRequest messages on a channel, calls the Spotify Web API and the librespot session, and writes results into the application state and the file caches. | spotify_player/src/client/mod.rs, spotify_player/src/client/request.rs | `[{"at": "spotify_player/src/client/mod.rs:72", "has": "pub struct AppClient"}, {"at": "spotify_player/src/client/mod.rs:471", "has": "handle_request"}]` |  |  |  |  |  |
| Background watchers | funzionalità |  | spotify_player |  | Tasks that dispatch client requests, check the session every second and watch playback and page changes to request fresh playback, context, queue and lyrics data. | spotify_player/src/client/handlers.rs | `[{"at": "spotify_player/src/client/handlers.rs:50", "has": "pub async fn start_session_watcher(state: SharedState, client: super::AppClient) {"}, {"at": "spotify_player/src/client/handlers.rs:221", "has": "pub fn start_player_event_watcher("}]` |  |  |  |  |  |
| Web API client | funzionalità |  | spotify_player |  | rspotify clients with a rate-limit and GET-deduplication middleware; a request that fails with a client error on the user's client id is retried with the fallback identity, and some GET endpoints always use it. | spotify_player/src/client/spotify.rs, spotify_player/src/client/middleware.rs | `[{"at": "spotify_player/src/client/spotify.rs:206", "has": "pub struct WebApiClient {"}, {"at": "spotify_player/src/client/spotify.rs:305", "has": "match self.primary.api_get(url, payload).await {"}]` |  |  |  |  |  |
| Spotify authorization | autenticazione |  | spotify_player |  | OAuth authorization code with PKCE for the Web API identities and for the librespot streaming login, with a loopback callback listener, token caches and login5 token refresh from the librespot session. | spotify_player/src/auth.rs, spotify_player/src/token.rs | `[{"at": "spotify_player/src/auth.rs:137", "has": "pub async fn prompt_for_user_token("}, {"at": "spotify_player/src/auth.rs:247", "has": "TcpListener::bind(addr)"}, {"at": "spotify_player/src/token.rs:15", "has": "session.login5()"}]` |  |  |  |  |  |
| Integrated streaming player | funzionalità |  | spotify_player |  | librespot Connect device built with the streaming feature: plays audio through the chosen backend, runs the player event hook command and feeds the audio visualization. | spotify_player/src/streaming.rs, spotify_player/src/ui/streaming.rs | `[{"at": "spotify_player/src/streaming.rs:151", "has": "pub async fn new_connection("}, {"at": "spotify_player/src/streaming.rs:311", "has": "Spirc::new(connect_config, session, creds, player, mixer)"}, {"at": "spotify_player/Cargo.toml:101", "has": "streaming = [\"librespot-playback\", \"librespot-connect\", \"rustfft\"]"}]` |  |  |  |  |  |
| Media control | funzionalità |  | spotify_player |  | media-control feature: registers the player with the OS media controls through souvlaki, maps media key events to player requests and publishes the playing track's metadata. | spotify_player/src/media_control.rs | `[{"at": "spotify_player/src/media_control.rs:78", "has": "pub fn start_event_watcher("}, {"at": "spotify_player/Cargo.toml:102", "has": "media-control = [\"souvlaki\", \"winit\", \"windows\"]"}]` |  |  |  |  |  |
| CLI command client | funzionalità |  | spotify_player | Terminal | spotify_player run with a subcommand (get, playback, connect, like, playlist, search, lyrics, authenticate, generate, features): sends a JSON request to the running client's socket, or starts a client of its own when none answers, and prints the response. | spotify_player/src/cli/handlers.rs, spotify_player/src/cli/commands.rs, spotify_player/src/cli/mod.rs | `[{"at": "spotify_player/src/cli/mod.rs:164", "has": "pub fn init_cli()"}, {"at": "spotify_player/src/cli/handlers.rs:215", "has": "let socket = UdpSocket::bind(\"127.0.0.1:0\")?;"}]` |  |  |  |  |  |
| CLI socket server | servizio o API |  | spotify_player |  | UDP socket on 127.0.0.1:client_port (default 8080) that answers CLI requests: playback, devices, likes, playlists with import, fork and sync, search and lyrics. | spotify_player/src/cli/client.rs | `[{"at": "spotify_player/src/cli/client.rs:45", "has": "tokio::net::UdpSocket::bind((\"127.0.0.1\", port))"}, {"at": "spotify_player/src/config/mod.rs:315", "has": "client_port: 8080"}]` |  |  |  |  |  |
| Configuration loader | funzionalità |  | spotify_player |  | Reads app.toml, keymap.toml and theme.toml, applies -o KEY=VALUE overrides, writes a default app.toml when missing and runs configured commands (client_id_command, player event hook). | spotify_player/src/config | `[{"at": "spotify_player/src/config/mod.rs:39", "has": "impl Configs {"}, {"at": "spotify_player/src/config/mod.rs:6", "has": "app.toml"}]` |  |  |  |  |  |
| Application state | altro |  | spotify_player |  | Shared in-memory state: user library data, TTL caches of contexts, searches, lyrics, genres and images, browse data, player state with devices and queue, UI state and the log buffer. | spotify_player/src/state | `[{"at": "spotify_player/src/state/data.rs:30", "has": "pub struct AppData {"}, {"at": "spotify_player/src/state/data.rs:56", "has": "pub struct MemoryCaches {"}]` |  |  |  |  |  |
| Configuration folder | filesystem |  | spotify_player |  | ~/.config/spotify-player (or -c): app.toml, keymap.toml and theme.toml; examples/ ships sample files. | spotify_player/src/config/mod.rs::get_config_folder_path, examples | `[{"at": "spotify_player/src/config/mod.rs:4", "has": ".config/spotify-player"}, {"at": "spotify_player/src/config/mod.rs:470", "has": "std::fs::read_to_string(file_path)"}]` |  |  |  |  |  |
| Cache folder | filesystem |  | spotify_player |  | ~/.cache/spotify-player (or -C): <key>_cache.json library caches, Web API token caches, librespot credentials and audio cache, cover images under image/, playlist import snapshots under imports/. | spotify_player/src/config/mod.rs::get_cache_folder_path, spotify_player/src/state/data.rs::store_data_into_file_cache, spotify_player/src/state/data.rs::load_data_from_file_cache | `[{"at": "spotify_player/src/config/mod.rs:5", "has": ".cache/spotify-player"}, {"at": "spotify_player/src/state/data.rs:260", "has": "_cache.json"}]` |  |  |  |  |  |
| Log folder | filesystem |  | spotify_player |  | log_folder from app.toml, by default the cache folder: one spotify-player-<time>.log and one .backtrace file per run. | spotify_player/src/main.rs::init_logging | `[{"at": "spotify_player/src/main.rs:49", "has": "std::fs::File::create(log_folder.join(format!(\"{log_prefix}.log\")))"}, {"at": "spotify_player/src/main.rs:65", "has": ".backtrace"}]` |  |  |  |  |  |
| Build and release pipeline | altro |  | spotify_player |  | GitHub Actions workflows (CI checks, release binaries, Docker image, Nix build), the cross-compilation image, the Dockerfile, the Nix package and the crate publish script. | .github/workflows, ci, Dockerfile, Cross.toml, default.nix, flake.nix, flake.lock, scripts/publish | `[{"at": ".github/workflows/ci.yml:54", "has": "cargo test --no-default-features --features ${{ env.RUST_FEATURES }}"}, {"at": ".github/workflows/cd.yml:49", "has": "build --locked --release --target ${{ matrix.target }}"}, {"at": "default.nix:49", "has": "rustPlatform.buildRustPackage"}]` |  |  |  |  |  |
| Spotify Web API | servizio o API | external |  |  | Spotify's public REST API used for every catalog, library and playback-control operation. |  | `[{"at": "spotify_player/src/client/mod.rs:1661", "has": "self.api_client.api_get(\"me/player\", &params)"}, {"at": "spotify_player/Cargo.toml:27", "has": "rspotify"}]` | spotify_player/src/client/mod.rs:1661, spotify_player/src/client/spotify.rs:305 | spotify | provider | user library, playlists, search, browse, devices and playback control | HTTPS REST calls through rspotify with OAuth bearer tokens |
| Spotify accounts service | autenticazione | external |  |  | accounts.spotify.com authorize and token endpoints. |  | `[{"at": "spotify_player/src/auth.rs:18", "has": "SPOTIFY_AUTHORIZE_URL"}, {"at": "spotify_player/src/auth.rs:374", "has": ".post(SPOTIFY_TOKEN_URL)"}]` | spotify_player/src/auth.rs:18, spotify_player/src/auth.rs:374 | spotify | provider | Spotify login and OAuth tokens | browser authorization with PKCE and token endpoint calls |
| Spotify Connect streaming service | servizio o API | external |  |  | Spotify's streaming back end reached by librespot: session connect, Spirc Connect, encrypted audio, lyrics and the autoplay radio query. |  | `[{"at": "spotify_player/src/client/mod.rs:291", "has": ".connect(creds, true)"}, {"at": "spotify_player/src/client/mod.rs:1076", "has": "hm://autoplay-enabled/query"}]` | spotify_player/src/client/mod.rs:291, spotify_player/src/streaming.rs:311, spotify_player/src/client/mod.rs:739 | spotify | provider | streaming session, Connect device control, audio, lyrics, radio and login5 tokens | librespot session over Spotify's access points |
| Spotify image CDN | servizio o API | external |  |  | Image host of the cover URLs, fetched for the cover image and notifications. |  | `[{"at": "spotify_player/src/client/mod.rs:1992", "has": ".get(url)"}]` | spotify_player/src/client/mod.rs:1992 | spotify | provider | album and episode cover images | HTTPS GET of the image URLs returned by the Web API |
| OS media control service | servizio o API | external |  |  | Operating-system media control interface. |  | `[{"at": "spotify_player/src/media_control.rs:95", "has": "dbus_name: \"spotify_player\""}, {"at": "spotify_player/src/media_control.rs:99", "has": "MediaControls::new(config)"}]` | spotify_player/src/media_control.rs:99 |  | provider | system media keys and now-playing display (MPRIS over D-Bus, macOS and Windows media controls) | souvlaki MediaControls attached by the program |
| Desktop notification service | servizio o API | external |  |  | Operating-system notification service, used with the notify feature. |  | `[{"at": "spotify_player/src/client/mod.rs:1897", "has": "notify_rust::Notification::new()"}, {"at": "spotify_player/Cargo.toml:106", "has": "notify = [\"notify-rust\"]"}]` | spotify_player/src/client/mod.rs:1897 |  | provider | desktop notification on track change | notify-rust notification shown by the program |
| Clipboard tool | servizio o API | external |  |  | Clipboard program found on the PATH. |  | `[{"at": "spotify_player/src/event/clipboard.rs:82", "has": "binary_exists(\"pbcopy\")"}, {"at": "spotify_player/src/event/clipboard.rs:27", "has": "std::process::Command::new(&self.paste_command.command)"}]` | spotify_player/src/event/clipboard.rs:27, spotify_player/src/event/clipboard.rs:81 |  | provider | system clipboard | pbpaste, wl-paste, xclip or xsel run as a child process, or the Windows clipboard API |
| Player event hook command | servizio o API | external |  |  | Program configured as player_event_hook_command in app.toml. |  | `[{"at": "spotify_player/src/streaming.rs:295", "has": "player_event_hook_command"}, {"at": "spotify_player/src/config/mod.rs:199", "has": "std::process::Command::new(&self.command)"}]` | spotify_player/src/streaming.rs:295, spotify_player/src/config/mod.rs:199 |  | piattaforma di integrazione | user script told about player events | child process run with the event name and ids as arguments |
| Github Actions | servizio o API | external |  |  | Runs the CI, CD, Docker and Nix workflows. |  | `[{"at": ".github/workflows/ci.yml:23", "has": "runs-on: ${{ matrix.os }}"}]` | .github/workflows/ci.yml:23, .github/workflows/cd.yml:11 | github.actions | provider | continuous integration and release runner | workflows of the repository |
| GitHub | servizio o API | external |  |  | Hosts the repository and the release archives. |  | `[{"at": ".github/workflows/cd.yml:67", "has": "softprops/action-gh-release@v1"}]` | .github/workflows/cd.yml:67 | github | provider | code host and release downloads | release upload from CI |
| Docker Hub | servizio o API | external |  |  | Image registry the Docker workflow pushes to. |  | `[{"at": ".github/workflows/docker.yml:17", "has": "docker/login-action@v3"}, {"at": ".github/workflows/docker.yml:28", "has": "docker/build-push-action@v5"}]` | .github/workflows/docker.yml:28 | docker-hub | provider | registry of the spotify_player image | image push from CI |
| crates.io | servizio o API | external |  |  | Rust package registry where spotify_player and lyric_finder are published. |  | `[{"at": "scripts/publish:11", "has": "cargo publish"}]` | scripts/publish:11 | crates-io | provider | crate registry for publishing and dependencies | cargo publish from the maintainer's machine |

## 4. Flows

### Spotify account authorization

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, tecnico |
| nodes | Listener, CLI command client, Client request handler, Spotify authorization, Web browser, Spotify accounts service, Cache folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI command client | spotify_player authenticate |
| avvio di un processo | Client request handler | first start of the client without a cached Web API token |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cache folder | Web API token caches written; librespot credentials stored at the client's session connect (the authenticate command drops the ones it obtains, cli/handlers.rs:196-197) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | CLI command client | spotify_player authenticate | attiva | spotify_player/src/cli/handlers.rs:188 | "authenticate" => { |
| 2 | CLI command client | Spotify authorization | forced PKCE login of every Web API identity | chiama | spotify_player/src/cli/handlers.rs:192 | crate::auth::prompt_for_user_token(&mut api_client, true) |
| 3 | Client request handler | Spotify authorization | cached token or interactive login when the client is built | chiama | spotify_player/src/client/mod.rs:172 | prompt_for_user_token(&mut api_client, false) |
| 4 | Cache folder | Spotify authorization | cached Web API token | legge | spotify_player/src/auth.rs:155 | client.read_token_cache(true) |
| 5 | Spotify authorization | Web browser | authorization URL with the PKCE challenge | attiva | spotify_player/src/auth.rs:228 | open::that_in_background(auth_url); |
| 6 | Web browser | Spotify authorization | authorization code on the loopback redirect URI | trasferisce | spotify_player/src/auth.rs:247 | TcpListener::bind(addr) |
| 7 | Spotify authorization | Spotify accounts service | authorization code exchanged for a Web API token | chiama | spotify_player/src/auth.rs:206 | .request_token(&code) |
| 8 | Spotify authorization | Cache folder | Web API token cache file | scrive | spotify_player/src/auth.rs:176 | .write_token_cache() |
| 9 | CLI command client | Spotify authorization | re-login of the librespot streaming client | chiama | spotify_player/src/cli/handlers.rs:196 | crate::auth::get_creds(&auth_config, true, false)?; |
| 10 | Spotify authorization | Spotify accounts service | authorization code exchanged at the token endpoint for the librespot login | chiama | spotify_player/src/auth.rs:374 | .post(SPOTIFY_TOKEN_URL) |
| 11 | Cache folder | Spotify authorization | cached librespot credentials | legge | spotify_player/src/auth.rs:100 | auth_config.cache.credentials() |
| 12 | Client request handler | Cache folder | librespot credentials stored when the session connects | scrive | spotify_player/src/client/mod.rs:291 | .connect(creds, true) |

### Startup and library load

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Listener, Terminal client, Configuration loader, Configuration folder, Log folder, Cache folder, Application state, Client request handler, Spotify Connect streaming service, Spotify Web API, Library screen, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Terminal client | spotify_player started from a terminal without a subcommand |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Library screen | library page with playlists, albums and artists |
| state change | Cache folder | library caches refreshed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | Terminal client | spotify_player command line | attiva | spotify_player/src/main.rs:235 | cli::init_cli()?.get_matches() |
| 2 | Terminal client | Configuration loader | config and cache folder paths | chiama | spotify_player/src/main.rs:261 | config::Configs::new(&config_folder, &cache_folder)? |
| 3 | Configuration folder | Configuration loader | app.toml | legge | spotify_player/src/config/mod.rs:470 | std::fs::read_to_string(file_path) |
| 4 | Configuration folder | Configuration loader | keymap.toml | legge | spotify_player/src/config/keymap.rs:351 | std::fs::read_to_string(&file_path) |
| 5 | Configuration folder | Configuration loader | theme.toml | legge | spotify_player/src/config/theme.rs:168 | std::fs::read_to_string(&file_path) |
| 6 | Configuration loader | Configuration folder | default app.toml when the file is missing | scrive | spotify_player/src/config/mod.rs:483 | std::fs::write(path.join(APP_CONFIG_FILE), content) |
| 7 | Terminal client | Log folder | log file of the run | scrive | spotify_player/src/main.rs:49 | std::fs::File::create(log_folder.join(format!("{log_prefix}.log"))) |
| 8 | Cache folder | Application state | cached playlists, folders, artists, shows, albums and liked tracks | legge | spotify_player/src/state/data.rs:273 | std::fs::File::open(path) |
| 9 | Terminal client | Client request handler | new Spotify session | chiama | spotify_player/src/main.rs:115 | .new_session(Some(state), true) |
| 10 | Client request handler | Spotify Connect streaming service | librespot session connect with the cached credentials | chiama | spotify_player/src/client/mod.rs:291 | .connect(creds, true) |
| 11 | Terminal client | Client request handler | current user, playlists, artists, albums, liked tracks and shows requests | chiama | spotify_player/src/main.rs:121 | client::ClientRequest::GetUserPlaylists |
| 12 | Client request handler | Spotify Web API | paged GET me/playlists | chiama | spotify_player/src/client/mod.rs:948 | "me/playlists", |
| 13 | Client request handler | Cache folder | Playlists_cache.json | scrive | spotify_player/src/client/mod.rs:548 | store_data_into_file_cache( |
| 14 | Client request handler | Application state | user playlists grouped in folders | scrive | spotify_player/src/client/mod.rs:554 | state.data.write().user_data.playlists = playlists; |
| 15 | Application state | Library screen | playlists, saved albums and followed artists | legge | spotify_player/src/ui/page.rs:497 | folder_playlists_items(playlist_folder_id) |
| 16 | Terminal client | Terminal | frame drawn on the alternate screen | trasferisce | spotify_player/src/ui/mod.rs:62 | terminal.draw(\|frame\| { |

### Playback control

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal, Terminal event handler, Client request handler, Background watchers, Web API client, Spotify Web API, Application state, Playback bar |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Terminal event handler | play/pause, next, seek or volume key, or a click on the progress bar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Playback bar | playing item, progress and volume |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal | Terminal event handler | key press or mouse event | trasferisce | spotify_player/src/event/mod.rs:38 | crossterm::event::read() |
| 2 | Terminal event handler | Client request handler | ResumePause player request | chiama | spotify_player/src/event/mod.rs:591 | PlayerRequest::ResumePause |
| 3 | Terminal event handler | Client request handler | SeekTrack from a click on the progress bar | chiama | spotify_player/src/event/mod.rs:109 | PlayerRequest::SeekTrack( |
| 4 | Client request handler | Spotify Web API | start playback of a context on a device | chiama | spotify_player/src/client/mod.rs:1033 | self.start_context_playback(PlayContextId::from(id), device_id, offset, None) |
| 5 | Background watchers | Client request handler | periodic GetCurrentPlayback request | chiama | spotify_player/src/client/handlers.rs:240 | .send(ClientRequest::GetCurrentPlayback) |
| 6 | Client request handler | Web API client | GET me/player with track and episode types | chiama | spotify_player/src/client/mod.rs:1661 | self.api_client.api_get("me/player", &params) |
| 7 | Web API client | Spotify Web API | request on the primary client, retried with the fallback identity on a client error | chiama | spotify_player/src/client/spotify.rs:305 | match self.primary.api_get(url, payload).await { |
| 8 | Client request handler | Application state | current playback context | scrive | spotify_player/src/client/mod.rs:1684 | player.playback = playback; |
| 9 | Application state | Playback bar | playing item, progress and volume | legge | spotify_player/src/ui/playback.rs:28 | let player = state.player.read(); |

### Catalog search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal, Terminal event handler, Application state, Client request handler, Spotify Web API, Search screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Terminal event handler | Enter in the search input |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Search screen | result lists for the query |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal | Terminal event handler | query typed in the search input and Enter | trasferisce | spotify_player/src/event/page.rs:216 | KeyCode::Enter |
| 2 | Terminal event handler | Application state | search marked as loading | scrive | spotify_player/src/event/page.rs:221 | caches.begin_search(&query) |
| 3 | Terminal event handler | Client request handler | Search request with the query | chiama | spotify_player/src/event/page.rs:222 | ClientRequest::Search(query.clone()) |
| 4 | Client request handler | Spotify Web API | search of tracks, artists, albums, playlists, shows and episodes | chiama | spotify_player/src/client/mod.rs:1140 | .search_multiple( |
| 5 | Client request handler | Application state | search results cached for an hour | scrive | spotify_player/src/client/mod.rs:644 | caches.complete_search(query, results) |
| 6 | Application state | Search screen | search results | legge | spotify_player/src/ui/page.rs:64 | data.caches.search_results(current_query) |

### Library and playlist editing

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Terminal event handler, Popup dialogs, Application state, Client request handler, Spotify Web API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Terminal event handler | like, add to playlist or create playlist action |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Spotify Web API | track saved, playlist changed or created in the user's account |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal event handler | Client request handler | AddToLibrary of a track | chiama | spotify_player/src/event/mod.rs:252 | ClientRequest::AddToLibrary(Item::Track(track)) |
| 2 | Client request handler | Spotify Web API | track saved in the library | chiama | spotify_player/src/client/mod.rs:1318 | self.library_add([LibraryId::Track(track.id.as_ref())]) |
| 3 | Client request handler | Application state | saved track added to the in-memory library | scrive | spotify_player/src/client/mod.rs:1326 | .insert(track.id.uri(), track); |
| 4 | Application state | Popup dialogs | playlists the user can modify | legge | spotify_player/src/ui/popup.rs:141 | modifiable_playlist_items(Some(*folder_id)) |
| 5 | Terminal event handler | Client request handler | AddPlayableToPlaylist with the chosen playlist | chiama | spotify_player/src/event/popup.rs:179 | ClientRequest::AddPlayableToPlaylist( |
| 6 | Client request handler | Spotify Web API | item added to the playlist after removing earlier occurrences | chiama | spotify_player/src/client/mod.rs:1231 | self.playlist_add_items(playlist_id.as_ref(), [playable_id.as_ref()], None) |
| 7 | Client request handler | Application state | cached playlist context dropped for a refetch | scrive | spotify_player/src/client/mod.rs:1235 | state.data.write().caches.context.remove(&playlist_id.uri()); |
| 8 | Terminal event handler | Client request handler | CreatePlaylist with name and description | chiama | spotify_player/src/event/popup.rs:336 | ClientRequest::CreatePlaylist { |
| 9 | Client request handler | Spotify Web API | new playlist of the user | chiama | spotify_player/src/client/mod.rs:1868 | .user_playlist_create( |
| 10 | Client request handler | Application state | new playlist at the top of the library | scrive | spotify_player/src/client/mod.rs:1887 | .insert(0, PlaylistFolderItem::Playlist(playlist)); |

### Lyrics display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal event handler, Background watchers, Client request handler, Spotify Connect streaming service, Application state, Lyrics screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Terminal event handler | lyrics page command |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Lyrics screen | lyrics of the playing track |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal event handler | Client request handler | GetLyrics for the playing track | chiama | spotify_player/src/event/mod.rs:826 | ClientRequest::GetLyrics { |
| 2 | Background watchers | Client request handler | GetLyrics when the playing track changes | chiama | spotify_player/src/client/handlers.rs:194 | ClientRequest::GetLyrics { |
| 3 | Client request handler | Spotify Connect streaming service | lyrics request over the librespot session | chiama | spotify_player/src/client/mod.rs:739 | librespot_metadata::Lyrics::get(&session, &id) |
| 4 | Client request handler | Application state | lyrics cached by track URI | scrive | spotify_player/src/client/mod.rs:501 | .insert(uri, lyrics, *TTL_CACHE_DURATION); |
| 5 | Application state | Lyrics screen | lyrics lines | legge | spotify_player/src/ui/page.rs:677 | data.caches.lyrics.get(track_uri) |

### Playback device switching

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal event handler, Client request handler, Spotify Web API, Application state, Popup dialogs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Terminal event handler | switch device command |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Spotify Web API | playback moved to the chosen Connect device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal event handler | Client request handler | GetDevices with the device list popup open | chiama | spotify_player/src/event/mod.rs:834 | client_pub.send(ClientRequest::GetDevices)?; |
| 2 | Client request handler | Spotify Web API | available Connect devices | chiama | spotify_player/src/client/mod.rs:524 | .available_devices() |
| 3 | Client request handler | Application state | device list | scrive | spotify_player/src/client/mod.rs:535 | state.player.write().devices = devices; |
| 4 | Application state | Popup dialogs | devices and the active device | legge | spotify_player/src/ui/popup.rs:91 | let player = state.player.read(); |
| 5 | Terminal event handler | Client request handler | TransferPlayback to the chosen device | chiama | spotify_player/src/event/popup.rs:305 | PlayerRequest::TransferPlayback( |
| 6 | Client request handler | Spotify Web API | playback transfer | chiama | spotify_player/src/client/mod.rs:372 | self.transfer_playback(&device_id, Some(force_play)) |

### Integrated Connect streaming

| field | value |
| --- | --- |
| area | funzioni principali |
| types | hardware, tecnico |
| nodes | Client request handler, Integrated streaming player, Spotify Connect streaming service, Audio output device, Player event hook command, Playback bar |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Client request handler | session started with streaming enabled (streaming feature) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Audio output device | track audio played locally |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client request handler | Integrated streaming player | new streaming connection with session and credentials | chiama | spotify_player/src/client/mod.rs:331 | crate::streaming::new_connection(self.clone(), state, session, creds) |
| 2 | Integrated streaming player | Spotify Connect streaming service | Spirc Connect device registration and remote control | chiama | spotify_player/src/streaming.rs:311 | Spirc::new(connect_config, session, creds, player, mixer) |
| 3 | Spotify Connect streaming service | Integrated streaming player | audio of the playing track | trasferisce | spotify_player/src/streaming.rs:204 | player::Player::new( |
| 4 | Integrated streaming player | Audio output device | decoded audio through the backend sink | trasferisce | spotify_player/src/streaming.rs:184 | audio_backend::find(None) |
| 5 | Integrated streaming player | Player event hook command | player event name and ids as arguments | attiva | spotify_player/src/streaming.rs:145 | cmd.execute(Some(event.args()))?; |
| 6 | Integrated streaming player | Playback bar | audio visualization bands | legge | spotify_player/src/ui/playback.rs:140 | render_audio_visualization |

### Media key control

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Terminal client, Media control, OS media control service, Client request handler, Application state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Media control | media key or now-playing control pressed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | OS media control service | track title, album and playback state in the OS media controls |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal client | Media control | watcher started when enable_media_control is set | attiva | spotify_player/src/main.rs:199 | media_control::start_event_watcher(&state, client_pub) |
| 2 | Media control | OS media control service | registration as Spotify Player | chiama | spotify_player/src/media_control.rs:99 | MediaControls::new(config) |
| 3 | OS media control service | Media control | play, pause, next, previous, seek and volume events | attiva | spotify_player/src/media_control.rs:101 | controls.attach(move \|e\| { |
| 4 | Media control | Client request handler | player requests from the media keys | chiama | spotify_player/src/media_control.rs:106 | PlayerRequest::Resume |
| 5 | Application state | Media control | playing track and progress | legge | spotify_player/src/media_control.rs:22 | let player = state.player.read(); |
| 6 | Media control | OS media control service | track metadata and playback state | trasferisce | spotify_player/src/media_control.rs:43 | controls.set_metadata(MediaMetadata { |

### Cover art and track notification

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Client request handler, Cache folder, Spotify image CDN, Desktop notification service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Client request handler | a new track starts playing |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Desktop notification service | notification with track, artists and cover (notify feature) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cache folder | Client request handler | cover image saved earlier | legge | spotify_player/src/client/mod.rs:1985 | std::fs::read(path) |
| 2 | Client request handler | Spotify image CDN | cover image download | chiama | spotify_player/src/client/mod.rs:1992 | .get(url) |
| 3 | Client request handler | Cache folder | cover image file under image/ | scrive | spotify_player/src/client/mod.rs:2001 | std::fs::File::create(path)? |
| 4 | Client request handler | Desktop notification service | notification with track, artists and cover | chiama | spotify_player/src/client/mod.rs:1970 | n.show()?; |

### CLI command through the client socket

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Listener, Terminal client, CLI command client, CLI socket server, Client request handler, Spotify Web API, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI command client | spotify_player playback, get, like, connect, search, playlist or lyrics |
| avvio di un processo | Terminal client | spotify_player -d starts the headless daemon (daemon feature) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Terminal | JSON or text response printed by the CLI |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | Terminal client | spotify_player -d | attiva | spotify_player/src/main.rs:300 | is_daemon = args.get_flag("daemon"); |
| 2 | Terminal client | CLI socket server | socket task started with the app or the daemon | attiva | spotify_player/src/main.rs:134 | cli::start_socket(&client, Some(&state), None) |
| 3 | Listener | CLI command client | playback subcommand | attiva | spotify_player/src/cli/handlers.rs:221 | "playback" => handle_playback_subcommand(args)?, |
| 4 | CLI command client | CLI socket server | connection probe to 127.0.0.1:client_port | chiama | spotify_player/src/cli/handlers.rs:148 | socket.connect(("127.0.0.1", port))?; |
| 5 | CLI command client | Client request handler | own client and session when no instance answers | chiama | spotify_player/src/cli/handlers.rs:161 | .block_on(client::AppClient::new()) |
| 6 | CLI command client | CLI socket server | JSON request datagram | trasferisce | spotify_player/src/cli/handlers.rs:242 | socket.send(&request_buf)?; |
| 7 | CLI socket server | Spotify Web API | like, unlike, playback and search calls | chiama | spotify_player/src/cli/client.rs:181 | client.library_remove([LibraryId::Track(id)]) |
| 8 | CLI socket server | CLI command client | JSON response chunks | trasferisce | spotify_player/src/cli/handlers.rs:245 | match receive_response(&socket)? { |
| 9 | CLI command client | Terminal | response printed on stdout | trasferisce | spotify_player/src/cli/handlers.rs:251 | String::from_utf8_lossy(&data) |

### Playlist import and sync

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Listener, CLI command client, CLI socket server, Cache folder, Spotify Web API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI command client | spotify_player playlist import, fork or sync |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Spotify Web API | new tracks of the source playlist added to the target playlist |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | CLI command client | playlist import of one playlist into another | attiva | spotify_player/src/cli/handlers.rs:291 | "import" => { |
| 2 | CLI command client | CLI socket server | Playlist Import request | trasferisce | spotify_player/src/cli/handlers.rs:242 | socket.send(&request_buf)?; |
| 3 | Cache folder | CLI socket server | track ids of the previous import | legge | spotify_player/src/cli/client.rs:783 | std::fs::read(&from_file) |
| 4 | CLI socket server | Spotify Web API | new tracks added to the target playlist | chiama | spotify_player/src/cli/client.rs:839 | .playlist_add_items(import_to.as_ref(), track_buff, None) |
| 5 | CLI socket server | Cache folder | import snapshot under imports/<to>/<from> | scrive | spotify_player/src/cli/client.rs:854 | std::fs::OpenOptions::new() |

### Session watch and token refresh

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Background watchers, Client request handler, Spotify Connect streaming service, Web API client, Spotify authorization |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Background watchers | session check every second |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Client request handler | invalid librespot session replaced and Web API token refreshed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Background watchers | Client request handler | session validity check | chiama | spotify_player/src/client/handlers.rs:58 | client.check_valid_session(&state) |
| 2 | Client request handler | Spotify Connect streaming service | new librespot session connect | chiama | spotify_player/src/client/mod.rs:291 | .connect(creds, true) |
| 3 | Web API client | Spotify authorization | token refetch for the Web API | chiama | spotify_player/src/client/spotify.rs:96 | token::get_token_rspotify(&session) |
| 4 | Spotify authorization | Spotify Connect streaming service | login5 access token request | chiama | spotify_player/src/token.rs:15 | session.login5().auth_token() |

### Spotify link from the clipboard

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal event handler, Clipboard tool, Client request handler, Background watchers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Terminal event handler | open Spotify link from clipboard command |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Client request handler | linked track played or linked context page loaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal event handler | Clipboard tool | paste command | chiama | spotify_player/src/event/clipboard.rs:27 | std::process::Command::new(&self.paste_command.command) |
| 2 | Clipboard tool | Terminal event handler | clipboard text with an open.spotify.com link | trasferisce | spotify_player/src/event/mod.rs:763 | get_clipboard_content() |
| 3 | Terminal event handler | Client request handler | StartPlayback of the linked track | chiama | spotify_player/src/event/mod.rs:778 | PlayerRequest::StartPlayback( |
| 4 | Background watchers | Client request handler | GetContext for the linked playlist, album or artist page | chiama | spotify_player/src/client/handlers.rs:174 | ClientRequest::GetContext(id.clone()) |

### Continuous integration

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Build and release pipeline, Github Actions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Build and release pipeline | pull request or push to master |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Github Actions | check results of fmt, test, clippy, machete and typos |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Build and release pipeline | pull request or push to master | attiva | .github/workflows/ci.yml:4 | pull_request: |
| 2 | Build and release pipeline | Github Actions | fmt, test and clippy jobs on macOS, Windows and Ubuntu with RUST_FEATURES | usa | .github/workflows/ci.yml:23 | runs-on: ${{ matrix.os }} |

### Release publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Build and release pipeline, Github Actions, GitHub, Docker Hub, crates.io |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Build and release pipeline | version tag push or push to master |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | release archives published |
| state change | Docker Hub | image pushed |
| state change | crates.io | crate version published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Build and release pipeline | version tag v*.*.* | attiva | .github/workflows/cd.yml:6 | "v*.*.*" |
| 2 | Build and release pipeline | Github Actions | release builds for five targets, cross for aarch64 Linux | usa | .github/workflows/cd.yml:49 | build --locked --release --target ${{ matrix.target }} |
| 3 | Build and release pipeline | GitHub | archives and sha256 files attached to the release | trasferisce | .github/workflows/cd.yml:67 | softprops/action-gh-release@v1 |
| 4 | Build and release pipeline | Docker Hub | image built from the Dockerfile on push to master | trasferisce | .github/workflows/docker.yml:28 | docker/build-push-action@v5 |
| 5 | Developer | Build and release pipeline | scripts/publish run by the maintainer | attiva | scripts/publish:9 | git checkout master |
| 6 | Build and release pipeline | crates.io | cargo publish of the crate | trasferisce | scripts/publish:11 | cargo publish |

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
| cargo-crate | spotify_player | spotify_player/Cargo.toml |
| cargo-crate | lyric_finder | lyric_finder/Cargo.toml |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| spotify_player | spotify_player | cargo | spotify_player/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:21"}, {"tool": "rust", "version": "stable", "declared_in": ".github/workflows/cd.yml:40"}]` | cargo, clap, clap_complete, crossterm, librespot, ratatui, ratatui-image, image, reqwest, reqwest-middleware, rspotify, rust, rustls, tokio, serde, serde_json, toml, config_parser2, tracing, tracing-subscriber, souvlaki, winit, windows, clipboard-win, notify-rust, daemonize, rustfft, fuzzy-matcher, flume, parking_lot, ttl_cache, chrono, regex, anyhow, wiremock, docker, nix, cross, github-actions | `{"command": "cargo test --no-default-features --features ${{ env.RUST_FEATURES }}", "declared_in": ".github/workflows/ci.yml:54", "runner": "cargo test", "source": "ci"}` |
| lyric_finder | lyric_finder | cargo | lyric_finder/Cargo.toml |  | rust |  | cargo, html5ever, markup5ever_rcdom, reqwest, rust, serde, anyhow, log, tokio, env_logger |  |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | servizio o API | spotify_player/Cargo.toml:27, spotify_player/Cargo.toml:19, spotify_player/src/auth.rs:18, spotify_player/src/auth.rs:19 | spotify | spotify_player/src/client/mod.rs::AppClient, spotify_player/src/client/spotify.rs::WebApiClient, spotify_player/src/auth.rs::exchange_code_for_token, spotify_player/src/streaming.rs::new_connection, spotify_player/src/token.rs::get_token_rspotify |
| Genius | servizio o API | lyric_finder/src/lib.rs:31 |  | lyric_finder/src/lib.rs::search_songs, lyric_finder/src/lib.rs::retrieve_lyric |
| OS media control service | servizio o API | spotify_player/Cargo.toml:50 |  | spotify_player/src/media_control.rs::start_event_watcher |
| Desktop notification service | servizio o API | spotify_player/Cargo.toml:52 |  | spotify_player/src/client/mod.rs::notify_new_playback |
|  | servizio o API | .github/workflows/ci.yml:23, .github/workflows/cd.yml:11, .github/workflows/docker.yml:11, .github/workflows/nix.yml:16 | github.actions | .github/workflows/ci.yml, .github/workflows/cd.yml, .github/workflows/docker.yml, .github/workflows/nix.yml |
|  | servizio o API | .github/workflows/cd.yml:67, spotify_player/Cargo.toml:121 | github | .github/workflows/cd.yml |
|  | servizio o API | .github/workflows/docker.yml:17, .github/workflows/docker.yml:28 | docker-hub | .github/workflows/docker.yml |
|  | servizio o API | scripts/publish:11 | crates-io | scripts/publish |

## 9. Entry points

### main

| kind | module | binary | symbol | at |
| --- | --- | --- | --- | --- |
| tui | spotify_player | spotify_player | spotify_player/src/main.rs::main | spotify_player/src/main.rs:227 |
| daemon | spotify_player | spotify_player | spotify_player/src/main.rs::main | spotify_player/src/main.rs:300 |
| example | lyric_finder | lyric-finder | lyric_finder/examples/lyric-finder.rs::main | lyric_finder/examples/lyric-finder.rs:4 |

### cli_subcommand

| module | command | at | handler |
| --- | --- | --- | --- |
| spotify_player | spotify_player get | spotify_player/src/cli/commands.rs:13 | spotify_player/src/cli/handlers.rs:220 |
| spotify_player | spotify_player playback | spotify_player/src/cli/commands.rs:98 | spotify_player/src/cli/handlers.rs:221 |
| spotify_player | spotify_player playlist | spotify_player/src/cli/commands.rs:169 | spotify_player/src/cli/handlers.rs:222 |
| spotify_player | spotify_player connect | spotify_player/src/cli/commands.rs:9 | spotify_player/src/cli/handlers.rs:223 |
| spotify_player | spotify_player like | spotify_player/src/cli/commands.rs:142 | spotify_player/src/cli/handlers.rs:224 |
| spotify_player | spotify_player search | spotify_player/src/cli/commands.rs:136 | spotify_player/src/cli/handlers.rs:227 |
| spotify_player | spotify_player lyrics | spotify_player/src/cli/commands.rs:248 | spotify_player/src/cli/handlers.rs:233 |
| spotify_player | spotify_player authenticate | spotify_player/src/cli/commands.rs:154 | spotify_player/src/cli/handlers.rs:188 |
| spotify_player | spotify_player generate | spotify_player/src/cli/commands.rs:158 | spotify_player/src/cli/handlers.rs:199 |
| spotify_player | spotify_player features | spotify_player/src/cli/commands.rs:243 | spotify_player/src/cli/handlers.rs:208 |

### tui_screen

| name | module | at | rendered_by |
| --- | --- | --- | --- |
| Library | spotify_player | spotify_player/src/ui/page.rs:436 | spotify_player/src/ui/mod.rs:164 |
| Search | spotify_player | spotify_player/src/ui/page.rs:37 | spotify_player/src/ui/mod.rs:165 |
| Context | spotify_player | spotify_player/src/ui/page.rs:304 | spotify_player/src/ui/mod.rs:166 |
| Browse | spotify_player | spotify_player/src/ui/page.rs:580 | spotify_player/src/ui/mod.rs:167 |
| Lyrics | spotify_player | spotify_player/src/ui/page.rs:648 | spotify_player/src/ui/mod.rs:168 |
| Queue | spotify_player | spotify_player/src/ui/page.rs:799 | spotify_player/src/ui/mod.rs:169 |
| Command help | spotify_player | spotify_player/src/ui/page.rs:729 | spotify_player/src/ui/mod.rs:170 |
| Logs | spotify_player | spotify_player/src/ui/page.rs:1311 | spotify_player/src/ui/mod.rs:171 |
| Playback window | spotify_player | spotify_player/src/ui/playback.rs:19 | spotify_player/src/ui/mod.rs:145 |
| Popups | spotify_player | spotify_player/src/ui/popup.rs:18 | spotify_player/src/ui/mod.rs:149 |

### ipc_message

| kind | module | channel | at | handler |
| --- | --- | --- | --- | --- |
| server | spotify_player | UDP 127.0.0.1:client_port | spotify_player/src/cli/client.rs:45 | spotify_player/src/cli/client.rs:132 |
| client | spotify_player | UDP 127.0.0.1:client_port | spotify_player/src/cli/handlers.rs:242 | spotify_player/src/cli/handlers.rs:245 |

### event

| name | module | at |
| --- | --- | --- |
| Terminal event handler | spotify_player | spotify_player/src/event/mod.rs:37 |
| Client request handler | spotify_player | spotify_player/src/client/handlers.rs:24 |
| Session watcher | spotify_player | spotify_player/src/client/handlers.rs:50 |
| Player event watcher | spotify_player | spotify_player/src/client/handlers.rs:221 |
| Media control events | spotify_player | spotify_player/src/media_control.rs:101 |

### test

| kind | module | at | runner |
| --- | --- | --- | --- |
| unit | spotify_player | spotify_player/src/auth.rs:414 | cargo test |
| unit | spotify_player | spotify_player/src/client/middleware.rs:386 | cargo test |
| unit | spotify_player | spotify_player/src/client/mod.rs:2047 | cargo test |
| unit | spotify_player | spotify_player/src/client/spotify.rs:368 | cargo test |
| unit | spotify_player | spotify_player/src/state/data.rs:289 | cargo test |
| unit | spotify_player | spotify_player/src/state/queue.rs:400 | cargo test |

## 10. Routes and their callers

| module | method | path | at | handler | note |
| --- | --- | --- | --- | --- | --- |
| spotify_player | GET | /login | spotify_player/src/config/mod.rs:317 | spotify_player/src/auth.rs::listen_for_auth_code | one-shot OAuth callback on the loopback address of login_redirect_uri (default http://127.0.0.1:8989/login), served only during authorization; used by the librespot login (auth.rs:114) and by a user-configured Web API client id (client/mod.rs:141) |
| spotify_player | GET | /ncspot_login | spotify_player/src/auth.rs:16 | spotify_player/src/auth.rs::listen_for_auth_code | one-shot OAuth callback on 127.0.0.1:8989 for the ncspot Web API client id, the default client and the fallback identity (client/mod.rs:127, :156); the listener takes any request target that carries a code (auth.rs:267) |

## 11. Calls to external services

| to | what | caller | used_by |
| --- | --- | --- | --- |
| spotify | GET me/player through the Web API client | spotify_player/src/client/mod.rs:1661 | spotify_player/src/client/mod.rs:1673 |
| spotify | paged GET me/playlists | spotify_player/src/client/mod.rs:948 | spotify_player/src/client/mod.rs:538 |
| spotify | search across six item types | spotify_player/src/client/mod.rs:1140 | spotify_player/src/client/mod.rs:643 |
| spotify | Web API GET on the primary client, retried on the fallback identity after a client error | spotify_player/src/client/spotify.rs:305 | spotify_player/src/client/mod.rs:1594 |
| spotify | librespot session connect | spotify_player/src/client/mod.rs:291 | spotify_player/src/client/mod.rs:257 |
| spotify | lyrics over the librespot session | spotify_player/src/client/mod.rs:739 | spotify_player/src/client/mod.rs:495 |
| spotify | autoplay radio query over mercury | spotify_player/src/client/mod.rs:1079 | spotify_player/src/client/mod.rs:627 |
| spotify | Spirc Connect device for the integrated player | spotify_player/src/streaming.rs:311 | spotify_player/src/client/mod.rs:331 |
| spotify | Web API token request with the authorization code | spotify_player/src/auth.rs:206 | spotify_player/src/auth.rs:137 |
| spotify | token endpoint exchange for the librespot login | spotify_player/src/auth.rs:374 | spotify_player/src/auth.rs:112 |
| spotify | login5 access token from the librespot session | spotify_player/src/token.rs:15 | spotify_player/src/client/spotify.rs:96 |
| spotify | cover image download from the image URL | spotify_player/src/client/mod.rs:1992 | spotify_player/src/client/mod.rs:1977 |
| Genius | song search on the Genius API | lyric_finder/src/lib.rs:69 | lyric_finder/src/lib.rs:118 |
| Genius | song page HTML fetch | lyric_finder/src/lib.rs:98 | lyric_finder/src/lib.rs:116 |
| OS media control service | media controls registration | spotify_player/src/media_control.rs:99 | spotify_player/src/main.rs:199 |
| Desktop notification service | track change notification | spotify_player/src/client/mod.rs:1970 | spotify_player/src/client/mod.rs:1846 |

## 12. Stores

| store | kind | declared_in | node_type | reads | writes |
| --- | --- | --- | --- | --- | --- |
| cache/<key>_cache.json | JSON caches of the user's playlists, playlist folders, followed artists, saved shows, albums and tracks in the cache folder | spotify_player/src/state/data.rs:260 | filesystem | spotify_player/src/state/data.rs:273 | spotify_player/src/state/data.rs:261, spotify_player/src/client/mod.rs:548 |
| cache/<client id>_token.json | rspotify Web API token cache, one file per client identity | spotify_player/src/client/mod.rs:116 | filesystem | spotify_player/src/auth.rs:155 | spotify_player/src/auth.rs:176 |
| cache (librespot) | librespot cache of credentials and audio files in the cache folder | spotify_player/src/auth.rs:78 | filesystem | spotify_player/src/auth.rs:100 | spotify_player/src/client/mod.rs:291 |
| cache/image | cover image files | spotify_player/src/main.rs:254, spotify_player/src/client/mod.rs:1811 | filesystem | spotify_player/src/client/mod.rs:1985 | spotify_player/src/client/mod.rs:2001 |
| cache/imports | playlist import snapshots, one file per target and source playlist | spotify_player/src/cli/client.rs:757 | filesystem | spotify_player/src/cli/client.rs:783, spotify_player/src/cli/client.rs:579 | spotify_player/src/cli/client.rs:854, spotify_player/src/cli/client.rs:787 |
| config/app.toml | TOML application configuration | spotify_player/src/config/mod.rs:6 | filesystem | spotify_player/src/config/mod.rs:470 | spotify_player/src/config/mod.rs:483 |
| config/keymap.toml | TOML keymap overrides | spotify_player/src/config/mod.rs:8 | filesystem | spotify_player/src/config/keymap.rs:351 |  |
| config/theme.toml | TOML themes | spotify_player/src/config/mod.rs:7 | filesystem | spotify_player/src/config/theme.rs:168 |  |
| log folder | per-run log and backtrace files | spotify_player/src/main.rs:49, spotify_player/src/main.rs:65 | filesystem |  | spotify_player/src/main.rs:49, spotify_player/src/main.rs:65 |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| spotify_player/src/main.rs:31 | RUST_LOG | spotify_player/src/main.rs:31, spotify_player/src/main.rs:42, spotify_player/src/main.rs:59 |
| spotify_player/src/main.rs:86 | PULSE_PROP_application.name | spotify_player/src/main.rs:86 |
| spotify_player/src/main.rs:89 | PULSE_PROP_application.icon_name | spotify_player/src/main.rs:89 |
| spotify_player/src/main.rs:92 | PULSE_PROP_stream.description | spotify_player/src/main.rs:92 |
| spotify_player/src/main.rs:102 | PULSE_PROP_media.software | spotify_player/src/main.rs:102 |
| spotify_player/src/main.rs:105 | PULSE_PROP_media.role | spotify_player/src/main.rs:105 |
| spotify_player/src/ui/mod.rs:122 | TERM_PROGRAM | spotify_player/src/ui/mod.rs:122 |
| spotify_player/src/ui/mod.rs:123 | LC_TERMINAL | spotify_player/src/ui/mod.rs:123 |
| spotify_player/src/event/clipboard.rs:87 | WAYLAND_DISPLAY | spotify_player/src/event/clipboard.rs:87 |
| spotify_player/src/event/clipboard.rs:95 | DISPLAY | spotify_player/src/event/clipboard.rs:95, spotify_player/src/event/clipboard.rs:100 |
| spotify_player/src/config/mod.rs:55 | app.toml client_id | spotify_player/src/config/mod.rs:508 |
| spotify_player/src/config/mod.rs:56 | app.toml client_id_command | spotify_player/src/config/mod.rs:508 |
| spotify_player/src/config/mod.rs:59 | app.toml client_port | spotify_player/src/cli/handlers.rs:147 |
| spotify_player/src/config/mod.rs:61 | app.toml login_redirect_uri | spotify_player/src/auth.rs:114 |
| spotify_player/src/config/mod.rs:63 | app.toml log_folder | spotify_player/src/main.rs:262 |
| spotify_player/src/config/mod.rs:65 | app.toml player_event_hook_command | spotify_player/src/streaming.rs:295 |
| spotify_player/src/config/mod.rs:81 | app.toml proxy | spotify_player/src/config/mod.rs:489 |
| spotify_player/src/config/mod.rs:82 | app.toml ap_port | spotify_player/src/config/mod.rs:500 |
| spotify_player/src/config/mod.rs:116 | app.toml enable_media_control | spotify_player/src/main.rs:192 |
| spotify_player/src/config/mod.rs:118 | app.toml enable_streaming | spotify_player/src/state/mod.rs:75 |
| spotify_player/src/config/mod.rs:124 | app.toml enable_notify | spotify_player/src/client/mod.rs:1843, spotify_player/src/client/mod.rs:1850 |
| spotify_player/src/cli/mod.rs:190, spotify_player/src/cli/mod.rs:198, spotify_player/src/cli/mod.rs:206 | --config-folder / --cache-folder / --config-override | spotify_player/src/main.rs:239, spotify_player/src/main.rs:247, spotify_player/src/main.rs:266 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | shell | runner | scope | before | needs | note | in_daodan | from_docs | interactive | port | port_in | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | spotify_player |  | . | cargo, test, --no-default-features, --features, ${{ env.RUST_FEATURES }} | ci | dichiarato | .github/workflows/ci.yml:54 | cargo test --no-default-features --features ${{ env.RUST_FEATURES }} | Runs the unit tests of spotify_player with the CI feature set rodio-backend, media-control, image, notify and fzf, on macOS, Windows and Ubuntu with the stable toolchain. | yes | cargo test | unit | `[{"root": ".", "argv": ["sudo", "apt-get", "update", "&&", "sudo", "apt-get", "install", "libssl-dev", "libasound2-dev", "libdbus-1-dev", "libxcb-shape0-dev", "libxcb-xfixes0-dev"], "shell": true, "declared_in": ".github/workflows/ci.yml:27"}]` | `{"tools": [{"name": "cargo", "at": ".github/workflows/ci.yml:54"}], "env": [{"name": "RUST_FEATURES", "at": ".github/workflows/ci.yml:12"}]}` | The apt step runs on Linux only (ci.yml:28); the matrix is at ci.yml:20-21. | not measured |  |  |  |  |  |
| tests | spotify_player |  | . | cargo, test, --no-default-features, --features, rodio-backend,media-control,image,notify,fzf | project | dichiarato | AGENTS.md:74 | cargo test --no-default-features --features rodio-backend,media-control,image,notify,fzf | The same unit tests with the feature set written out, as the contributor guide gives them. |  | cargo test | unit |  | `{"tools": [{"name": "cargo", "at": "AGENTS.md:74"}]}` |  | not measured | yes |  |  |  |  |
| prepares | spotify_player |  | . | sudo, apt-get, update, &&, sudo, apt-get, install, libssl-dev, libasound2-dev, libdbus-1-dev, libxcb-shape0-dev, libxcb-xfixes0-dev | ci | dichiarato | .github/workflows/ci.yml:27 | sudo apt-get install libssl-dev libasound2-dev libdbus-1-dev libxcb-shape0-dev libxcb-xfixes0-dev | Installs the OpenSSL, ALSA, D-Bus and XCB development libraries that spotify_player's dependencies link against on Linux. | yes |  |  |  | `{"tools": [{"name": "apt-get", "at": ".github/workflows/ci.yml:27"}]}` | Runs on the Linux runner of the CI matrix only (ci.yml:28). | not measured |  |  |  |  |  |
| prepares | spotify_player |  | . | sudo, apt-get, update, &&, sudo, apt-get, install, -y, ${{ matrix.dependencies }} | ci | dichiarato | .github/workflows/cd.yml:37 | sudo apt-get update && sudo apt-get install -y ${{ matrix.dependencies }} | Installs the Linux build libraries of the release job. | yes |  |  |  | `{"tools": [{"name": "apt-get", "at": ".github/workflows/cd.yml:37"}]}` | Runs only where the matrix sets dependencies (cd.yml:36): x86_64-unknown-linux-gnu with libssl-dev libasound2-dev libdbus-1-dev libxcb-shape0-dev libxcb-xfixes0-dev (cd.yml:24). | not measured |  |  |  |  |  |
| prepares | spotify_player |  | . | sudo, apt, install, libssl-dev, libasound2-dev, libdbus-1-dev | project | dichiarato | README.md:76 | sudo apt install libssl-dev libasound2-dev libdbus-1-dev | Installs the OpenSSL, ALSA and D-Bus development libraries on Debian-based systems before a build. |  |  |  |  |  |  | not measured | yes |  |  |  |  |
| prepares | spotify_player |  | . | sudo, dnf, install, openssl-devel, alsa-lib-devel, dbus-devel | project | dichiarato | README.md:82 | sudo dnf install openssl-devel alsa-lib-devel dbus-devel | Installs the same build libraries on RHEL or Fedora with dnf. |  |  |  |  |  |  | not measured | yes |  |  |  |  |
| prepares | spotify_player |  | . | sudo, yum, install, openssl-devel, alsa-lib-devel, dbus-devel | project | dichiarato | README.md:88 | sudo yum install openssl-devel alsa-lib-devel dbus-devel | Installs the same build libraries on RHEL or Fedora with yum. |  |  |  |  |  |  | not measured | yes |  |  |  |  |
| prepares | spotify_player |  | . | pkg, install, rust, openssl, pulseaudio | project | dichiarato | README.md:100 | pkg install rust openssl pulseaudio | Installs Rust, OpenSSL and PulseAudio on Termux before the Termux build variant (README.md:101). |  |  |  |  |  |  | not measured | yes |  |  |  |  |
| prepares | spotify_player |  | . | nix-shell | project | dichiarato | README.md:181 | run `nix-shell` in the root of the source checkout | Opens a Nix shell with the build prerequisites in the checkout. |  |  |  |  |  | README.md:181 says a provided shell.nix installs the prerequisites, but no shell.nix is tracked at this commit; flake.nix:22 declares a devShell instead. | not measured | yes | yes |  |  |  |
| prepares | spotify_player |  | . | docker, pull, aome510/spotify_player:latest | project | dichiarato | README.md:190 | docker pull aome510/spotify_player:latest | Downloads the published Docker image before the documented docker run. |  |  |  |  | `{"tools": [{"name": "docker", "at": "README.md:190"}]}` |  | not measured | yes |  |  |  |  |
| prepares | spotify_player |  | . | cargo, install, cross, --git, https://github.com/cross-rs/cross | ci | dichiarato | .github/workflows/cd.yml:46 | cargo install cross --git https://github.com/cross-rs/cross | Installs cross for the aarch64-unknown-linux-gnu release build. |  |  |  |  | `{"tools": [{"name": "cargo", "at": ".github/workflows/cd.yml:46"}]}` |  | not measured |  |  |  |  |  |
| prepares | spotify_player |  | ci | dpkg, --add-architecture, $CROSS_DEB_ARCH, &&, apt-get, update, &&, apt-get, install, -y, libssl-dev:$CROSS_DEB_ARCH, libasound2-dev:$CROSS_DEB_ARCH, libdbus-1-dev:$CROSS_DEB_ARCH, libxcb-shape0-dev:$CROSS_DEB_ARCH, libxcb-xfixes0-dev:$CROSS_DEB_ARCH | project | dichiarato | ci/Dockerfile-cross:5 | dpkg --add-architecture $CROSS_DEB_ARCH | Adds the target architecture's libraries to the cross image used for aarch64 Linux (Cross.toml:8). | yes |  |  |  | `{"env": [{"name": "CROSS_BASE_IMAGE", "at": "ci/Dockerfile-cross:1"}, {"name": "CROSS_DEB_ARCH", "at": "ci/Dockerfile-cross:4"}]}` | RUN step of ci/Dockerfile-cross, built by cross from $CROSS_BASE_IMAGE. | not measured |  |  |  |  |  |
| prepares | spotify_player | CLI command client | . | spotify_player, authenticate | project | dichiarato | README.md:418 | spotify_player authenticate | Runs every Spotify login flow (Web API identities, then librespot) before first use; opens the browser and waits for the loopback callback. |  |  |  |  |  |  | not measured | yes | yes |  |  |  |
| builds | spotify_player |  | . | cargo, build, --locked, --release, --target, ${{ matrix.target }} | ci | dichiarato | .github/workflows/cd.yml:49 | build --locked --release --target ${{ matrix.target }} | Release build with the default features for x86_64 and aarch64 macOS, x86_64 Linux and Windows on a v*.*.* tag. | yes |  |  | `[{"root": ".", "argv": ["sudo", "apt-get", "update", "&&", "sudo", "apt-get", "install", "-y", "${{ matrix.dependencies }}"], "shell": true, "declared_in": ".github/workflows/cd.yml:37"}]` | `{"tools": [{"name": "cargo", "at": ".github/workflows/cd.yml:40"}]}` | The line writes ${{ matrix.cross_arch && 'cross' \|\| 'cargo' }}: cargo for every target except aarch64-unknown-linux-gnu (cd.yml:26-27), which takes the cross entry. The apt step runs only for x86_64-unknown-linux-gnu (cd.yml:24, :36). | not measured |  |  |  |  |  |
| builds | spotify_player |  | . | cross, build, --locked, --release, --target, ${{ matrix.target }} | ci | dichiarato | .github/workflows/cd.yml:49 | build --locked --release --target ${{ matrix.target }} | Release build for aarch64-unknown-linux-gnu inside the cross image built from ci/Dockerfile-cross. | yes |  |  | `[{"root": ".", "argv": ["cargo", "install", "cross", "--git", "https://github.com/cross-rs/cross"], "declared_in": ".github/workflows/cd.yml:46"}]` | `{"tools": [{"name": "cross", "at": ".github/workflows/cd.yml:46"}, {"name": "docker", "at": "Cross.toml:8"}], "env": [{"name": "CROSS_DEBUG", "at": "Cross.toml:3"}, {"name": "RUST_BACKTRACE", "at": "Cross.toml:4"}]}` | Only where matrix.cross_arch is set (cd.yml:26-27); Cross.toml:7-8 points the target at ./ci/Dockerfile-cross. | not measured |  |  |  |  |  |
| builds | spotify_player |  | . | cargo, build, --release, --bin, spotify_player, --no-default-features | project | dichiarato | Dockerfile:4 | cargo build --release --bin spotify_player --no-default-features | Builds the binary for the Docker image without default features: no streaming, no media control, no rustls-tls. |  |  |  |  |  | Builder stage FROM rust with WORKDIR app (Dockerfile:2); docker.yml builds and pushes this Dockerfile. | not measured |  |  |  |  |  |
| builds | spotify_player |  | . | nix, build, . | ci | dichiarato | .github/workflows/nix.yml:23 | nix build . | Builds the flake's default package (default.nix) when a pull request or a push to master changes spotify_player/Cargo.lock (.github/workflows/nix.yml:7, :12), a path that does not exist at this commit: the lockfile is at the root. |  |  |  |  | `{"tools": [{"name": "nix", "at": ".github/workflows/nix.yml:20"}]}` | default.nix builds with buildNoDefaultFeatures (default.nix:99) and buildFeatures from withStreaming, withDaemon, withAudioBackend rodio, withMediaControl, withImage, withNotify, withSixel and withFuzzy (default.nix:101). | not measured |  |  |  |  |  |
| builds | spotify_player |  | . | cargo, install, spotify_player, --locked | project | dichiarato | README.md:129 | cargo install spotify_player --locked | Installs the published crate with the default features rodio-backend, media-control and rustls-tls. |  |  |  |  |  | cargo install builds the crate from crates.io, not this checkout. | not measured | yes |  |  |  |  |
| builds | spotify_player |  | . | cargo, install, spotify_player, --no-default-features, --features, pulseaudio-backend,media-control,native-tls | project | dichiarato | README.md:101 | cargo install spotify_player --no-default-features --features pulseaudio-backend,media-control,native-tls | Termux build variant: PulseAudio backend and native TLS. |  |  |  |  |  |  | not measured | yes |  |  |  |  |
| builds | spotify_player |  | . | cargo, install, spotify_player, --no-default-features, --features, pulseaudio-backend | project | dichiarato | README.md:288 | cargo install spotify_player --no-default-features --features pulseaudio-backend | Build variant with the PulseAudio audio backend instead of rodio. |  |  |  |  |  |  | not measured | yes |  |  |  |  |
| builds | spotify_player |  | . | cargo, install, spotify_player, --no-default-features | project | dichiarato | README.md:299 | cargo install spotify_player --no-default-features | Build variant without streaming (no audio backend). |  |  |  |  |  |  | not measured | yes |  |  |  |  |
| builds | spotify_player |  | . | cargo, install, spotify_player, --features, image | project | dichiarato | README.md:321 | cargo install spotify_player --features image | Build variant with cover images in the terminal. |  |  |  |  |  |  | not measured | yes |  |  |  |  |
| builds | spotify_player |  | . | cargo, install, spotify_player, --features, pixelate | project | dichiarato | README.md:353 | cargo install spotify_player --features pixelate | Build variant with pixelated cover images. |  |  |  |  |  |  | not measured | yes |  |  |  |  |
| builds | spotify_player |  | . | cargo, install, spotify_player, --features, notify | project | dichiarato | README.md:369 | cargo install spotify_player --features notify | Build variant with desktop notifications. |  |  |  |  |  |  | not measured | yes |  |  |  |  |
| builds | spotify_player |  | . | cargo, install, spotify_player, --features, daemon | project | dichiarato | README.md:383 | cargo install spotify_player --features daemon | Build variant with the daemon mode. |  |  |  |  |  |  | not measured | yes |  |  |  |  |
| builds | spotify_player |  | . | cargo, install, spotify_player, --no-default-features, --features, daemon,rodio-backend | project | dichiarato | README.md:395 | cargo install spotify_player --no-default-features --features daemon,rodio-backend | Daemon build for macOS without media control. |  |  |  |  |  |  | not measured | yes |  |  |  |  |
| starts | spotify_player | Terminal client | . | ./spotify_player, -c, ./config, -C, ./cache | project | dichiarato | Dockerfile:13 | CMD ["./spotify_player", "-c", "./config", "-C", "./cache"] | Starts the TUI in the Docker image with the config and cache folders of the image. |  |  |  |  |  | Runs in /app of the distroless image (Dockerfile:11). Port 8080 is the UDP loopback socket for CLI commands (client_port), not an HTTP port. | not measured |  | yes | 8080 | spotify_player/src/config/mod.rs:315 | tui |
| starts | spotify_player | Terminal client | . | docker, run, --rm, -it, aome510/spotify_player:latest | project | dichiarato | README.md:196 | docker run --rm -it aome510/spotify_player:latest | Runs the published Docker image interactively with the image's own config and cache folders. |  |  |  |  | `{"commands": [{"name": "docker pull aome510/spotify_player:latest", "at": "README.md:190"}], "tools": [{"name": "docker", "at": "README.md:196"}]}` | Port 8080 is the client_port UDP loopback socket inside the container; the command publishes no port. | not measured | yes | yes | 8080 | spotify_player/src/config/mod.rs:315 | tui |
| starts | spotify_player | Terminal client | . | docker, run, --rm, -v, $APP_CONFIG_FOLDER:/app/config/, -v, $APP_CACHE_FOLDER:/app/cache/, -it, aome510/spotify_player:latest | project | dichiarato | README.md:202 | docker run --rm \ | Runs the published Docker image with the local config and cache folders mounted on /app/config and /app/cache. |  |  |  |  | `{"env": [{"name": "APP_CONFIG_FOLDER", "at": "README.md:203"}, {"name": "APP_CACHE_FOLDER", "at": "README.md:204"}], "tools": [{"name": "docker", "at": "README.md:202"}]}` | The command spans README.md:202-205. | not measured | yes | yes | 8080 | spotify_player/src/config/mod.rs:315 | tui |
| starts | spotify_player |  | . | spotify_player, -d | project | dichiarato | README.md:386 | spotify_player -d | Starts the headless daemon that keeps the session and the integrated player and serves CLI commands, without the terminal UI (spotify_player/src/main.rs:168). |  |  |  |  |  | Needs a binary built with the daemon feature (spotify_player/Cargo.toml:107), which is not in the default set (spotify_player/Cargo.toml:118). Port 8080 is the UDP loopback socket for CLI commands. Not supported on Windows (README.md:390). | not measured | yes | no | 8080 | spotify_player/src/config/mod.rs:315 |  |
| starts | spotify_player | CLI command client | . | spotify_player, playback, start, track, --id, $(spotify_player search "$query" \| jq '.tracks.[0].id' \| xargs) | project | dichiarato | README.md:429 | spotify_player playback start track --id | CLI subcommand example: searches and starts playback of the first track through the running client's socket, or a client of its own. | yes |  |  |  |  |  | not measured | yes |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | interactive | port | port_in | surface | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Terminal client | . | cargo, run, --bin, spotify_player | proposal | proposto | Runs the TUI from the checkout with the default features; the one process holds the whole system (client, CLI socket, watchers and, with streaming, the integrated player). | The project declares no local run command; the only workspace member is the spotify_player package, whose binary starts the TUI when no subcommand is given. | yes | yes | 8080 | spotify_player/src/config/mod.rs:315 | tui | Cargo.toml:2, spotify_player/Cargo.toml:2, spotify_player/src/main.rs:227 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RUST_LOG | Log filter; off disables log files; set to spotify_player=info,librespot=info when unset. | no | spotify_player | starts, debug | spotify_player/src/main.rs:31 | no | spotify_player/src/main.rs:44 | `[{"where": "docs", "at": "README.md:557", "how": "reference"}]` |  |
| PULSE_PROP_application.name | PulseAudio application name; the program sets it when absent. | no | spotify_player | starts | spotify_player/src/main.rs:86 | no | spotify_player/src/main.rs:87 |  | pulseaudio-backend |
| PULSE_PROP_application.icon_name | PulseAudio icon name; the program sets it when absent. | no | spotify_player | starts | spotify_player/src/main.rs:89 | no | spotify_player/src/main.rs:90 |  | pulseaudio-backend |
| PULSE_PROP_stream.description | PulseAudio stream description; defaults to the Connect device name. | no | spotify_player | starts | spotify_player/src/main.rs:92 | no | spotify_player/src/main.rs:94 |  | pulseaudio-backend |
| PULSE_PROP_media.software | PulseAudio media software property; the program sets it when absent. | no | spotify_player | starts | spotify_player/src/main.rs:102 | no | spotify_player/src/main.rs:103 |  | pulseaudio-backend |
| PULSE_PROP_media.role | PulseAudio media role; the program sets it to music when absent. | no | spotify_player | starts | spotify_player/src/main.rs:105 | no | spotify_player/src/main.rs:106 |  | pulseaudio-backend |
| TERM_PROGRAM | Terminal program name; iTerm.app selects the native iTerm2 image protocol. | no | spotify_player | starts | spotify_player/src/ui/mod.rs:122 | no |  |  | image |
| LC_TERMINAL | Terminal name forwarded over SSH; iTerm2 selects the native iTerm2 image protocol. | no | spotify_player | starts | spotify_player/src/ui/mod.rs:123 | no |  |  | image |
| WAYLAND_DISPLAY | When set, wl-copy and wl-paste are used for the clipboard. | no | spotify_player | starts | spotify_player/src/event/clipboard.rs:87 | no |  |  |  |
| DISPLAY | When set, xclip or xsel is used for the clipboard. | no | spotify_player | starts | spotify_player/src/event/clipboard.rs:95 | no |  |  |  |
| APP_CONFIG_FOLDER | Host folder mounted as /app/config in the documented docker run. | no | spotify_player | starts | README.md:203 | no |  | `[{"where": "docs", "at": "README.md:203", "how": "reference"}]` |  |
| APP_CACHE_FOLDER | Host folder mounted as /app/cache in the documented docker run. | no | spotify_player | starts | README.md:204 | no |  | `[{"where": "docs", "at": "README.md:204", "how": "reference"}]` |  |
| CARGO_TERM_COLOR | Colours cargo output in CI. | no |  | tests | .github/workflows/ci.yml:10 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:10", "how": "literal"}]` |  |
| RUST_BACKTRACE | Backtraces in CI; Cross.toml:4 also passes it into the cross container. | no |  | tests, builds | .github/workflows/ci.yml:11 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:11", "how": "literal"}]` |  |
| RUST_FEATURES | Feature list of the CI test and clippy runs: rodio-backend,media-control,image,notify,fzf. | no | spotify_player | tests | .github/workflows/ci.yml:54 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:12", "how": "literal"}]` |  |
| DOCKERHUB_USERNAME | Docker Hub account for the login and the image tag of the Docker workflow. | yes |  | release | .github/workflows/docker.yml:19 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker.yml:19", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker.yml:31", "how": "secret"}]` |  |
| DOCKERHUB_PASSWORD | Docker Hub credential for the image push. | yes |  | release | .github/workflows/docker.yml:20 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker.yml:20", "how": "secret"}]` |  |
| GITHUB_TOKEN | Workflow token for the release upload and for the Nix installer's GitHub access. | yes |  | release, builds | .github/workflows/cd.yml:71 | yes |  | `[{"where": "ci", "at": ".github/workflows/cd.yml:71", "how": "secret"}, {"where": "ci", "at": ".github/workflows/nix.yml:22", "how": "secret"}]` |  |
| CROSS_DEBUG | Passed through by cross into the build container. | no |  | builds | Cross.toml:3 | no |  |  |  |
| CROSS_BASE_IMAGE | Base image of the cross target, supplied by cross as a build argument. | no |  | builds | ci/Dockerfile-cross:2 | yes |  |  |  |
| CROSS_DEB_ARCH | Debian architecture of the cross target, supplied by cross as a build argument. | no |  | builds | ci/Dockerfile-cross:5 | yes |  |  |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | external | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| spotify_player | Terminal client | external provider | fn obtain_auth_code | OAuth authorization code with PKCE in the browser for each Web API identity, with the code received on the loopback redirect URI; the token is cached in the cache folder. | spotify_player/src/auth.rs:227 | spotify_player/src/auth.rs:206 | `{"from": "external", "env": [], "at": "README.md:61"}` | Spotify accounts service | Spotify account authorization, Startup and library load, Playback control, Catalog search, Library and playlist editing, Playback device switching, CLI command through the client socket, Playlist import and sync |
| spotify_player | Terminal client | external provider | get_oauth_access_token( | Browser login for the librespot session; librespot stores the credentials in the cache folder when the session connects (spotify_player/src/client/mod.rs:291). | spotify_player/src/auth.rs:112 | spotify_player/src/auth.rs:374 | `{"from": "external", "env": [], "at": "README.md:61"}` | Spotify accounts service | Startup and library load, Integrated Connect streaming, Lyrics display, Session watch and token refresh |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| docs/ (config.md), README.md, THEMES.md, AGENTS.md, checklist.md, LICENSE and .github/ISSUE_TEMPLATE | Documentation and issue templates, not runtime or build parts; covered only by the root system node. |
| scripts/theme_parse | Developer script that converts iTerm2 colour schemes into theme.toml entries; not part of the running system or of the build. |
| .vscode, .dir-locals.el, .typos.toml, .dockerignore, .gitignore and rustfmt.toml files | Editor and lint settings; no runtime or build behaviour of their own. |
| Daemon mode | spotify_player -d (daemon feature) is the same Terminal client with the terminal event handler and UI skipped (main.rs:168) and daemonize started (main.rs:310); it has no node of its own. |
| Hard-coded Spotify client ids | auth.rs:14 and auth.rs:15 hold the public PKCE client ids of spotify-player and ncspot used by default; their values are deliberately not copied here. |
| Nix build workflow (.github/workflows/nix.yml) has no arrow | Its pull_request and push path filters name spotify_player/Cargo.lock (nix.yml:7, :12), which is not tracked (the lockfile is Cargo.lock at the root), so the nix build . job (nix.yml:23) does not fire at this commit. |
| lyric_finder/ is an unbuilt folder: no node, no flow, no Genius node | The lyric_finder crate (a Genius lyrics scraper, lyric_finder/src/lib.rs:31) is not a member of the root workspace (Cargo.toml:2), not in Cargo.lock, not a dependency in spotify_player/Cargo.toml and not called from spotify_player/src, and it inherits [lints] from the workspace (lyric_finder/Cargo.toml:27-28), so it cannot be built in place; the program's lyrics come from librespot (spotify_player/src/client/mod.rs:739). |

### Of the graph

| what | class |
| --- | --- |
| routes holds only the one-shot OAuth loopback callback; the CLI talks to the running client with JSON datagrams on a loopback UDP socket, listed under entry_points.ipc_message, not as routes | no_http_routes |
| streaming, daemon, media-control, image, notify, fzf and the audio-backend features (spotify_player/Cargo.toml:92-118) decide which modules and dependencies are compiled; the map covers all of them, so a given build holds less | feature_gated_code |
| lyric_finder is not a workspace member (Cargo.toml:2), not in Cargo.lock and not a dependency of spotify_player; it has no edge | unlinked_crate |
| Cargo.toml at the root is a virtual workspace manifest with one member and no package; it is not a module | virtual_root |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| lyric_finder | lyric_finder has no tests | The crate has only src/lib.rs and an example; no #[test] and no CI step builds or tests it. | no_tests |
| spotify_player | No tests of the TUI, the event handling or the CLI | The 45 tests are unit tests of auth, client, middleware, state data and queue; nothing drives a terminal. | no_ui_tests |
| spotify_player | No debug configuration | There is no launch.json or other debugger configuration; .vscode/settings.json and .dir-locals.el only configure rust-analyzer features and the clippy check. | no_debug |
| lyric_finder | lyric_finder is a library that is not started | Its only runnable target is the lyric-finder example (lyric_finder/Cargo.toml:23-25), but the crate is not a member of the root workspace (Cargo.toml:2) and inherits [lints] from it (lyric_finder/Cargo.toml:27-28), so it cannot be built in place at this commit without changing a manifest; nothing in spotify_player uses it and it is not in Cargo.lock. | not_started |
|  | The root Cargo.toml is a virtual workspace | It declares members = ["spotify_player"] (Cargo.toml:2) and no package, so it has nothing to build or start of its own. | not_started |
| spotify_player | The Nix workflow never fires at this commit | Its pull_request and push path filters name spotify_player/Cargo.lock (.github/workflows/nix.yml:7, :12), which is not tracked; the lockfile is Cargo.lock at the root. | not_established |
| spotify_player | Format and lint: cargo fmt --all -- --check (.github/workflows/ci.yml:51), cargo clippy with and without RUST_FEATURES (.github/workflows/ci.yml:57, :60), cargo-machete (.github/workflows/ci.yml:69), typos (.github/workflows/ci.yml:81), the same fmt and clippy in AGENTS.md:73-76 | Checks, not tests, builds or starts. | other_kind |
| spotify_player | Release steps: 7z, sha256sum, tar and shasum packaging (.github/workflows/cd.yml:57-62), softprops/action-gh-release (.github/workflows/cd.yml:67), docker/build-push-action push (.github/workflows/docker.yml:28) and cargo publish (scripts/publish:11) | Packaging and publishing, not a build the project runs to use it. | other_kind |
|  | scripts/theme_parse converts an iTerm2 colour scheme into theme entries | Developer tool, not part of building, testing or running the project. | other_kind |
| spotify_player | A Spotify Premium account | README.md:61 says a Premium account is required; every start needs the Spotify login. | external_account_required |
| spotify_player | No test account or fixture login | Logins go only to Spotify's accounts service; the repository has no seed or test user. | no_test_account |
| spotify_player | spotify_player/src/auth.rs:14 and spotify_player/src/auth.rs:15 | Hard-coded default Spotify client ids (public PKCE clients, no client secret); the values are deliberately not copied here. | secret_in_source |
| spotify_player | player_event_hook_command and client_id_command of app.toml | User programs run by the client (spotify_player/src/config/mod.rs:199); nothing in the repository supplies them. | outside_repository |
