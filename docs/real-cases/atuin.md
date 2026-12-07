# Atuin (`atuin`)

Written by `python tests/references/case_pages.py` from the references in `examples/atuin/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/atuinsh/atuin |
| commit | fd95859eb5caf78850914493641c56f1f7481312 |
| licence | MIT |
| why | Cargo workspace of thirteen crates with a TUI client, an Axum sync server and gRPC daemons, frameworks attributed per crate through workspace dependencies |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 111 |
| flows | 68 |
| flow steps | 295 |
| modules | 16 |
| entry points | 152 |
| routes joined to callers | 51 |
| external calls | 31 |
| stores | 31 |
| declared commands | 74 |
| proposed commands | 8 |
| environment variables | 149 |
| of which secret | 18 |
| logins | 8 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Atuin | altro |  |  |  | Shell history kept in a local database, searched from a terminal interface, synced encrypted through a server, with a background daemon, an AI assistant and capture of coding agents' threads. | . | `[{"at": "Cargo.toml:3", "has": "members = [\"crates/*\"]"}]` |  |  |  |  |  |  |
| CLI | applicazione |  | Atuin | Terminal | The atuin terminal program: one binary whose subcommands record, search, sync and manage the history. | crates/atuin | `[{"at": "crates/atuin/src/main.rs:43", "has": "struct Atuin"}, {"at": "crates/atuin/src/command/client.rs:63", "has": "pub enum Cmd"}]` |  |  |  |  |  |  |
| Search | schermata |  | CLI | Terminal | The interactive history search (atuin search -i): an input box and the list of matching commands, first tab of the search interface. | crates/atuin/src/command/client/search.rs, crates/atuin/src/command/client/search/interactive.rs, crates/atuin/src/command/client/search/engines.rs, crates/atuin/src/command/client/search/engines, crates/atuin/src/command/client/search/history_list.rs, crates/atuin/src/command/client/search/keybindings, crates/atuin/src/command/client/search/syntax.rs, crates/atuin/src/command/client/search/whats_new.rs | `[{"at": "crates/atuin/src/command/client/search/interactive.rs:54", "has": "TAB_TITLES: [&str; 2] = [\"Search\", \"Inspect\"]"}, {"at": "crates/atuin/src/command/client/search.rs:228", "has": "interactive::history("}]` |  |  |  |  |  |  |
| Inspect | schermata |  | CLI | Terminal | The second tab of the search interface: details, statistics and captured output of the selected history entry. | crates/atuin/src/command/client/search/inspector.rs, crates/atuin/src/command/client/search/inspector | `[{"at": "crates/atuin/src/command/client/search/interactive.rs:54", "has": "\"Inspect\""}, {"at": "crates/atuin/src/command/client/search/interactive.rs:1199", "has": "super::inspector::draw("}]` |  |  |  |  |  |  |
| Setup | schermata |  | CLI | Terminal | The setup wizard (atuin setup): what to turn on (shell hooks, sync, agents' hooks, MCP server and threads, Atuin for Teams), the sign-in, and the offer to import the shell history and threads found here. | crates/atuin/src/command/client/setup.rs, crates/atuin/src/command/client/setup | `[{"at": "crates/atuin/src/command/client.rs:92", "has": "Setup(setup::Cmd)"}, {"at": "crates/atuin/src/command/client/setup/view.rs:42", "has": "ratatui::try_init_with_options"}]` |  |  |  |  |  |  |
| Shell integration | funzionalità |  | CLI |  | The init scripts atuin init prints for bash, zsh, fish, nushell, xonsh and PowerShell: hooks before and after each command and the key bindings that open the search. | crates/atuin/src/shell, crates/atuin/src/shell.rs, crates/atuin/src/command/client/init.rs, crates/atuin/src/command/client/init, atuin.plugin.zsh, vendor/bash-preexec | `[{"at": "crates/atuin/src/shell/atuin.zsh:280", "has": "add-zsh-hook preexec _atuin_preexec"}, {"at": "crates/atuin/src/command/client/init/zsh.rs:16", "has": "crate::shell::ZSH"}]` |  |  |  |  |  |  |
| History commands | funzionalità |  | CLI |  | atuin history: start and end of an entry (called by the shell hooks), list, last, tail, prune, dedup and init-store. | crates/atuin/src/command/client/history.rs | `[{"at": "crates/atuin/src/command/client.rs:88", "has": "History(history::Cmd)"}, {"at": "crates/atuin/src/command/client/history.rs:48", "has": "pub enum Cmd"}]` |  |  |  |  |  |  |
| Sync commands | funzionalità |  | CLI |  | atuin sync, status and key: upload and download of the record store and rebuild of the local databases from it. | crates/atuin/src/command/client/sync.rs, crates/atuin/src/command/client/sync, crates/atuin/src/sync.rs | `[{"at": "crates/atuin/src/command/client/sync.rs:68", "has": "Self::Sync { force } => run(settings, force, db, store)"}]` |  |  |  |  |  |  |
| Account commands | autenticazione |  | CLI |  | atuin register, login, logout and atuin account (link, change-password, delete): the sync account and the session saved on this machine. | crates/atuin/src/command/client/account.rs, crates/atuin/src/command/client/account | `[{"at": "crates/atuin/src/command/client.rs:84", "has": "Account(account::Cmd)"}, {"at": "crates/atuin/src/command/client/account/login.rs:172", "has": "client.login(&username, &password, None)"}]` |  |  |  |  |  |  |
| History import | funzionalità |  | CLI |  | atuin import: reads the history files of bash, zsh, fish, nushell, xonsh, PowerShell, resh and replxx into the history database. | crates/atuin/src/command/client/import.rs, crates/atuin-client/src/import | `[{"at": "crates/atuin/src/command/client/import.rs:128", "has": "Self::Bash => import::<Bash>(db)"}]` |  |  |  |  |  |  |
| Statistics | funzionalità |  | CLI |  | atuin stats and atuin wrapped: most used commands and a yearly recap, computed from the history database. | crates/atuin/src/command/client/stats.rs, crates/atuin/src/command/client/wrapped.rs, crates/atuin-history | `[{"at": "crates/atuin/src/command/client.rs:75", "has": "Stats(stats::Cmd)"}, {"at": "crates/atuin-history/Cargo.toml:2", "has": "name = \"atuin-history\""}]` |  |  |  |  |  |  |
| Store commands | funzionalità |  | CLI |  | atuin store: status, push, pull, purge, rebuild, rekey and verify of the record store. | crates/atuin/src/command/client/store.rs, crates/atuin/src/command/client/store | `[{"at": "crates/atuin/src/command/client.rs:120", "has": "Store(store::Cmd)"}]` |  |  |  |  |  |  |
| Configuration commands | funzionalità |  | CLI |  | atuin config, default-config, doctor and info: reading and editing config.toml and diagnosing the installation. | crates/atuin/src/command/client/config.rs, crates/atuin/src/command/client/config, crates/atuin/src/command/client/default_config.rs, crates/atuin/src/command/client/doctor.rs, crates/atuin/src/command/client/info.rs | `[{"at": "crates/atuin/src/command/client.rs:174", "has": "Config(config::Cmd)"}, {"at": "crates/atuin/src/command/client.rs:105", "has": "Doctor"}]` |  |  |  |  |  |  |
| Agent hooks | funzionalità |  | CLI |  | atuin hook: installs a hook in a coding agent's configuration and records the commands the agent runs as history entries authored by it. | crates/atuin/src/command/client/hook.rs, crates/atuin/src/command/client/hook | `[{"at": "crates/atuin/src/command/client.rs:134", "has": "Hook(hook::Cmd)"}, {"at": "crates/atuin/src/command/client/hook.rs:163", "has": "history::start_history_entry("}]` |  |  |  |  |  |  |
| Output commands | funzionalità |  | CLI |  | atuin output search: full-text search of the output the daemon captured for past commands. | crates/atuin/src/command/client/output | `[{"at": "crates/atuin/src/command/client.rs:72", "has": "Output(output::Cmd)"}]` |  |  |  |  |  |  |
| Self-update | funzionalità |  | CLI |  | atuin update, compiled only with the self-update feature of the official installer builds. | crates/atuin/src/command/client/update.rs | `[{"at": "crates/atuin/src/command/client.rs:110", "has": "Update(update::Cmd)"}, {"at": "crates/atuin/Cargo.toml:84", "has": "self-update = [\"dep:axoupdater\"]"}]` |  |  |  |  |  |  |
| Daemon | servizio o API |  | Atuin | Daemon socket | The background process (atuin daemon): gRPC services on a local socket for history, search, threads and messages, with the background sync, the capture of command output and of agents' threads. | crates/atuin-daemon, crates/atuin/src/command/client/daemon.rs | `[{"at": "crates/atuin-daemon/src/lib.rs:63", "has": "pub async fn boot("}, {"at": "crates/atuin-daemon/src/server.rs:55", "has": ".add_service(history_service)"}]` |  |  |  |  |  |  |
| History service | servizio o API |  | Daemon |  | The gRPC service History: start, end, cancel, delete, rebuild, import and tail of history entries, and the register and read of a command's output. | crates/atuin-daemon/src/grpc/history, crates/atuin-daemon/proto/history.proto, crates/atuin-daemon/src/history_journal.rs | `[{"at": "crates/atuin-daemon/proto/history.proto:244", "has": "service History {"}, {"at": "crates/atuin-daemon/src/grpc/history/mod.rs:112", "has": "async fn start_history("}]` |  |  |  |  |  |  |
| Search service | servizio o API |  | Daemon |  | The gRPC service Search over an in-memory fuzzy index of the history, with the search of captured command output. | crates/atuin-daemon/src/components, crates/atuin-daemon/src/search, crates/atuin-daemon/proto/search.proto | `[{"at": "crates/atuin-daemon/proto/search.proto:84", "has": "service Search {"}, {"at": "crates/atuin-daemon/src/server.rs:56", "has": ".add_service(search_service)"}]` |  |  |  |  |  |  |
| Threads service | servizio o API |  | Daemon |  | The gRPC service AiSession: list, read, search, tail, import, push and rebuild of the captured threads of coding agents. | crates/atuin-daemon/src/grpc/ai, crates/atuin-daemon/proto/ai | `[{"at": "crates/atuin-daemon/proto/ai/session.proto:179", "has": "service AiSession {"}, {"at": "crates/atuin-daemon/src/server.rs:57", "has": ".add_service(ai_session_service)"}]` |  |  |  |  |  |  |
| User messages service | servizio o API |  | Daemon |  | The gRPC service UserIo: streams to a client the messages the daemon has for the user while it serves that client's request. | crates/atuin-daemon/src/grpc/userio, crates/atuin-daemon/proto/userio.proto | `[{"at": "crates/atuin-daemon/proto/userio.proto:27", "has": "service UserIo {"}, {"at": "crates/atuin-daemon/src/server.rs:58", "has": ".add_service(userio_service)"}]` |  |  |  |  |  |  |
| Output cleanup | lavoro a orario |  | Daemon |  | Every minute removes captured outputs when the store nears its disk budget; every fifteen minutes reconciles the blobs with their index. | crates/atuin-daemon/src/output_capture/engine/gc.rs, crates/atuin-daemon/src/output_capture/engine/reconciler.rs | `[{"at": "crates/atuin-daemon/src/output_capture/engine/gc.rs:19", "has": "const INTERVAL: Duration = Duration::from_mins(1)"}, {"at": "crates/atuin-daemon/src/output_capture/engine/reconciler.rs:17", "has": "Duration::from_mins(15)"}]` |  |  |  |  |  |  |
| Background sync | lavoro a orario |  | Daemon |  | The daemon's sync worker: a sync of the record store every daemon.sync_frequency seconds, 300 by default, or earlier when asked. | crates/atuin-daemon/src/sync | `[{"at": "crates/atuin-daemon/src/sync/engine/worker.rs:170", "has": "settings.daemon.sync_frequency"}, {"at": "crates/atuin-client/src/settings.rs:1725", "has": ".set_default(\"daemon.sync_frequency\", 300)"}]` |  |  |  |  |  |  |
| Thread capture | funzionalità |  | Daemon |  | Follows the session files of the coding agents installed on the machine and stores their messages as threads, when threads.capture is on. | crates/atuin-daemon/src/session_capture | `[{"at": "crates/atuin-daemon/src/session_capture/mod.rs:517", "has": "self.records.push_all(&new)"}, {"at": "crates/atuin-client/src/settings.rs:1947", "has": ".set_default(\"threads.capture\", false)"}]` |  |  |  |  |  |  |
| Command output store | database |  | Daemon | Data directory | The captured output of commands: blobs in a fjall key-value store with a SQLite index, in the output-capture folder of the data directory, within a disk limit. | crates/atuin-daemon/src/output_capture | `[{"at": "crates/atuin-client/src/settings.rs:1287", "has": "self.data_dir.join(\"output-capture\")"}, {"at": "crates/atuin-daemon/src/output_capture/persistence/blob/fjall/mod.rs:340", "has": "OptimisticTxDatabase::builder(path.as_ref()).open()"}]` |  |  |  |  |  |  |
| Service management | funzionalità |  | Daemon |  | How the daemon is started, found and stopped: a subprocess, a launchd agent or a systemd socket, with its socket address, pidfile and startup lock. | crates/atuin-daemon/src/service | `[{"at": "crates/atuin/src/command/client.rs:248", "has": "atuin_daemon::service::Subproc::daemonize()"}]` |  |  |  |  |  |  |
| Daemon client | gateway |  | Daemon |  | The gRPC clients (HistoryClient, SearchClient, AiClient) the CLI, the PTY proxy and the MCP server use to reach the daemon. | crates/atuin-daemon/src/client.rs | `[{"at": "crates/atuin-daemon/src/client.rs:66", "has": "pub struct HistoryClient"}]` |  |  |  |  |  |  |
| Sync server | servizio o API |  | Atuin |  | atuin-server: the self-hosted HTTP server that keeps the accounts and the encrypted records of every user. | crates/atuin-server | `[{"at": "crates/atuin-server/src/bin/main.rs:15", "has": "name = \"atuin-server\""}, {"at": "crates/atuin-server/src/router.rs:118", "has": "pub fn router("}]` |  |  |  |  |  |  |
| Account routes | servizio o API |  | Sync server |  | Registration, login, password change, deletion and lookup of an account. | crates/atuin-server/src/handlers/user.rs | `[{"at": "crates/atuin-server/src/router.rs:128", "has": ".route(\"/register\", post(handlers::user::register))"}]` | GET /user/{username}, DELETE /account, PATCH /account/password, POST /register, POST /login |  |  |  |  |  |
| Record routes | servizio o API |  | Sync server |  | The record store API: upload of encrypted records, the index of what the server holds, pages of records, the account status and the deletion of the whole store. | crates/atuin-server/src/handlers/v0 | `[{"at": "crates/atuin-server/src/router.rs:131", "has": ".route(\"/api/v0/record\", post(handlers::v0::record::post))"}]` | GET /api/v0/me, POST /api/v0/record, GET /api/v0/record, GET /api/v0/record/next, DELETE /api/v0/store |  |  |  |  |  |
| Status routes | servizio o API |  | Sync server |  | The index with the server's version, the health check and the capabilities the server advertises. | crates/atuin-server/src/handlers/mod.rs, crates/atuin-server/src/handlers/health.rs, crates/atuin-domain/src/caps/axum.rs | `[{"at": "crates/atuin-server/src/router.rs:156", "has": ".route(\"/healthz\", get(handlers::health::health_check))"}, {"at": "crates/atuin-server/src/router.rs:138", "has": "\"/api/v0/capabilities\""}]` | GET /, GET /healthz, GET /api/v0/capabilities |  |  |  |  |  |
| Token authentication | autenticazione |  | Sync server |  | The extractor that reads the Authorization: Token header and finds the user of that session. | crates/atuin-server/src/router.rs::UserAuth | `[{"at": "crates/atuin-server/src/router.rs:59", "has": "state.database.get_session_user(&token)"}]` |  |  |  |  |  |  |
| Metrics endpoint | servizio o API |  | Sync server |  | Prometheus metrics of the HTTP requests, on a separate listener (127.0.0.1:9001 by default) when metrics.enable is set. | crates/atuin-server/src/metrics.rs, crates/atuin-server/src/lib.rs::launch_metrics_server | `[{"at": "crates/atuin-server/src/lib.rs:97", "has": "\"/metrics\""}, {"at": "crates/atuin-server/src/settings.rs:108", "has": ".set_default(\"metrics.port\", 9001)"}]` | GET /metrics |  |  |  |  |  |
| Admin commands | funzionalità |  | Sync server |  | atuin-server admin user: create a user, set a password, delete a user, straight on the database. | crates/atuin-server/src/admin | `[{"at": "crates/atuin-server/src/admin/user.rs:15", "has": "pub enum UserCmd"}]` |  |  |  |  |  |  |
| Server database | database |  | Atuin | Postgres, Mysql | The server's database, chosen by db_uri: PostgreSQL, SQLite or MySQL, each with its own migrations. | crates/atuin-server/src/db | `[{"at": "crates/atuin-server/src/lib.rs:76", "has": "DbUrl::Postgres(url) => Arc::new(Postgres::connect(url).await?)"}, {"at": "crates/atuin-server/src/db/postgres/mod.rs:44", "has": "db::migrate!(&pool, \"src/db/postgres/migrations\")"}]` |  |  |  |  |  |  |
| User | entità |  | Server database | Server database | An account on the sync server: username, e-mail and password hash. | crates/atuin-server/src/db/models.rs::User, store:server database/users | `[{"at": "crates/atuin-server/src/db/models.rs:19", "has": "pub struct User"}, {"at": "crates/atuin-server/src/db/mod.rs:196", "has": "INSERT INTO users (username, email, password)"}]` |  |  |  |  |  |  |
| Session | entità |  | Server database | Server database, Meta database | The session token a user's client presents to the server, kept by the server and in the client's meta database. | crates/atuin-server/src/db/models.rs::Session, store:server database/sessions, store:meta.db/meta | `[{"at": "crates/atuin-server/src/db/models.rs:27", "has": "pub struct Session"}, {"at": "crates/atuin-server/src/db/mod.rs:190", "has": "INSERT INTO sessions (user_id, token)"}]` |  |  |  |  |  |  |
| Client library | funzionalità |  | Atuin |  | atuin-client: settings, the local databases, encryption of records, the sync protocol and the importers, shared by the CLI, the daemon and the other crates. | crates/atuin-client | `[{"at": "crates/atuin-client/Cargo.toml:2", "has": "name = \"atuin-client\""}]` |  |  |  |  |  |  |
| Sync API client | gateway |  | Client library |  | The HTTP client of the sync server and the sync session that diffs the local and remote record indexes, uploads and downloads. | crates/atuin-client/src/api_client.rs, crates/atuin-client/src/record/sync, crates/atuin-client/src/packfile | `[{"at": "crates/atuin-client/src/api_client.rs:529", "has": "append_path(\"api/v0/record\")"}, {"at": "crates/atuin-client/src/record/sync/mod.rs:729", "has": "pub async fn sync(&self)"}]` |  |  |  |  |  |  |
| Authentication client | autenticazione |  | Client library |  | Login, registration, password change and deletion against a self-hosted server (legacy) or the hosted hub, and the hub's sign-in through the browser. | crates/atuin-client/src/auth.rs, crates/atuin-client/src/hub.rs, crates/atuin-client/src/logout.rs | `[{"at": "crates/atuin-client/src/auth.rs:94", "has": "pub async fn auth_client(settings: &Settings) -> AnyAuthClient"}, {"at": "crates/atuin-client/src/hub.rs:128", "has": "append_path(\"auth/cli\")"}]` |  |  |  |  |  |  |
| Settings | funzionalità |  | Client library |  | The client's configuration: defaults, config.toml, ATUIN_* variables and the per-project .atuin.lua. | crates/atuin-client/src/settings.rs, crates/atuin-client/src/settings, crates/atuin-client/config.toml, crates/atuin-client/src/lua_config | `[{"at": "crates/atuin-client/src/settings.rs:1773", "has": "Environment::with_prefix(\"atuin\")"}]` |  |  |  |  |  |  |
| Meta database | database |  | Client library | Data directory | meta.db: the host id, the session tokens of the sync server and of the hub, and other facts of this installation. | crates/atuin-client/src/meta.rs, crates/atuin-client/meta-migrations | `[{"at": "crates/atuin-client/meta-migrations/20260203030924_create_meta.sql:1", "has": "create table if not exists meta"}, {"at": "crates/atuin-client/src/settings.rs:1608", "has": "data_dir.join(\"meta.db\")"}]` |  |  |  |  |  |  |
| Encryption key | entità |  | Client library | Data directory | The key that encrypts every record before it leaves the machine, kept in the file key of the data directory. | crates/atuin-common/src/encryption, store:data directory/key | `[{"at": "crates/atuin-client/src/settings.rs:1599", "has": "(\"key_path\", path(&data_dir.join(\"key\")))"}]` |  |  |  |  |  |  |
| History database | database |  | Atuin | Data directory | history.db, the SQLite database the search reads: one row per command, materialised from the record store. | crates/atuin-client/src/database.rs, crates/atuin-client/migrations | `[{"at": "crates/atuin-client/migrations/20210422143411_create_history.sql:2", "has": "create table if not exists history"}, {"at": "crates/atuin-client/src/settings.rs:1597", "has": "data_dir.join(\"history.db\")"}]` |  |  |  |  |  |  |
| History entry | entità |  | History database | History database, Record store | One command the user ran: text, directory, session, host, exit code, duration and author. | crates/atuin-client/src/history.rs, store:history.db/history | `[{"at": "crates/atuin-client/src/database.rs:501", "has": "insert or ignore into history("}]` |  |  |  |  |  |  |
| Record store | database |  | Atuin | Data directory | records.db, the source of truth that sync moves: an append-only log of encrypted records per host and tag. | crates/atuin-client/src/record, crates/atuin-client/record-migrations | `[{"at": "crates/atuin-client/record-migrations/20231127090831_create-store.sql:2", "has": "create table if not exists store"}, {"at": "crates/atuin-client/src/settings.rs:1598", "has": "data_dir.join(\"records.db\")"}]` |  |  |  |  |  |  |
| Record | entità |  | Record store | Record store, Server database | One encrypted entry of the log: host, tag, index, version and data, the same on the client and on the server. | crates/atuin-domain/src/record, store:records.db/store, store:server database/store | `[{"at": "crates/atuin-server/src/db/mod.rs:202", "has": "INSERT INTO store (id, client_id, host, idx, timestamp,"}]` |  |  |  |  |  |  |
| Threads database | database |  | Atuin | Data directory | threads.db, the sidecar the daemon projects from the record store: the threads of coding agents and their messages. | crates/atuin-client/src/ai_session | `[{"at": "crates/atuin-client/src/settings.rs:1294", "has": "self.data_dir.join(\"threads.db\")"}, {"at": "crates/atuin-client/src/ai_session/migrations/0001_init.sql:4", "has": "CREATE TABLE sessions"}]` |  |  |  |  |  |  |
| Thread | entità |  | Threads database | Threads database, Record store | A conversation of a coding agent (Claude Code, Codex, opencode and others) with its messages and tool calls. | crates/atuin-client/src/ai_session/model.rs, store:threads.db/sessions, store:threads.db/messages | `[{"at": "crates/atuin-client/src/ai_session/migrations/0001_init.sql:81", "has": "CREATE TABLE messages"}]` |  |  |  |  |  |  |
| AI assistant | funzionalità |  | Atuin |  | atuin-ai: the inline assistant that proposes commands, the threads commands, the thread picker and the MCP server. | crates/atuin-ai | `[{"at": "crates/atuin-ai/src/commands.rs:32", "has": "pub enum Command"}, {"at": "crates/atuin/src/command/client.rs:140", "has": "Ai(atuin_ai::commands::Command)"}]` |  |  |  |  |  |  |
| Inline assistant | schermata |  | AI assistant | Terminal | The small overlay of atuin ai inline: the user describes what they want, the assistant answers and proposes a command to run or insert. | crates/atuin-ai/src/tui, crates/atuin-ai/src/commands/inline.rs, crates/atuin-ai/src/fsm, crates/atuin-ai/src/stream.rs | `[{"at": "crates/atuin-ai/src/commands/inline.rs:370", "has": "eye_declare::driver_tokio::run_with(app, options)"}]` |  |  |  |  |  |  |
| Thread picker | schermata |  | AI assistant | Terminal | The picker of atuin resume: search the captured threads of coding agents and resume one in its agent. | crates/atuin-ai/src/resume_tui, crates/atuin-ai/src/commands/resume.rs | `[{"at": "crates/atuin-ai/src/resume_tui/mod.rs:862", "has": "Terminal::with_options(CrosstermBackend::new(out)"}, {"at": "crates/atuin/src/command/client.rs:151", "has": "Resume(atuin_ai::commands::ResumeCmd)"}]` |  |  |  |  |  |  |
| Threads commands | funzionalità |  | AI assistant |  | atuin threads: list, search, read, import and share the captured threads from the command line. | crates/atuin-ai/src/commands/session.rs | `[{"at": "crates/atuin/src/command/client.rs:146", "has": "Threads(atuin_ai::commands::ThreadsCmd)"}]` |  |  |  |  |  |  |
| MCP server | servizio o API |  | AI assistant |  | atuin mcp: a Model Context Protocol server over stdio that gives a coding agent the tools atuin_history, atuin_output, atuin_output_search and atuin_threads_search, list and read. | crates/atuin-ai/src/mcp.rs, crates/atuin-ai/src/tools, crates/atuin/src/command/client/mcp.rs | `[{"at": "crates/atuin-ai/src/mcp.rs:395", "has": ".serve(rmcp::transport::stdio())"}, {"at": "crates/atuin-ai/src/mcp.rs:496", "has": "\"atuin_history\""}]` |  |  |  |  |  |  |
| AI assistant database | database |  | AI assistant | Data directory | ai_sessions.db: the conversations of the inline assistant, their events and the usage counters. | crates/atuin-ai/src/store.rs, crates/atuin-ai/src/session.rs, crates/atuin-ai/migrations | `[{"at": "crates/atuin-client/src/settings.rs:1609", "has": "data_dir.join(\"ai_sessions.db\")"}, {"at": "crates/atuin-ai/migrations/20260413000000_create_ai_sessions.sql:1", "has": "CREATE TABLE IF NOT EXISTS sessions"}]` |  |  |  |  |  |  |
| PTY proxy | funzionalità |  | Atuin |  | atuin pty-proxy (alias hex): runs the shell inside a pseudo-terminal, reads the marks the shell hooks print around each command and hands the output in between to the daemon. | crates/atuin-pty-proxy | `[{"at": "crates/atuin/src/command/mod.rs:44", "has": "PtyProxy(atuin_pty_proxy::PtyProxy)"}, {"at": "crates/atuin-pty-proxy/src/runtime.rs:220", "has": "pair.slave.spawn_command(cmd)"}]` |  |  |  |  |  |  |
| Atuin for Teams client | gateway |  | Atuin |  | atuin-octavo: uploads the signed-in user's history, command output and threads to the hosted hub over gRPC when teams.enabled is set, and shares threads with the organisations a project's .atuin.lua names. | crates/atuin-octavo, crates/atuin-daemon/src/octavo, crates/atuin/src/command/client/workspace.rs | `[{"at": "crates/atuin-octavo/proto/atuin/api/v1/hub_service.proto:13", "has": "service HubService {"}, {"at": "crates/atuin-client/src/settings.rs:1951", "has": ".set_default(\"teams.enabled\", false)"}]` |  |  |  |  |  |  |
| Upload queue | database |  | Atuin for Teams client | Data directory | octavo.db: what still has to be uploaded or deleted on the hub (history, outputs, thread messages). | crates/atuin-octavo/src/queue, crates/atuin-octavo/migrations | `[{"at": "crates/atuin-client/src/settings.rs:1300", "has": "self.data_dir.join(\"octavo.db\")"}, {"at": "crates/atuin-octavo/migrations/0001_init.sql:1", "has": "CREATE TABLE history_uploads"}]` |  |  |  |  |  |  |
| Scripts | funzionalità |  | Atuin |  | atuin scripts: new, run, list, get, edit and delete of synced shell scripts with template variables. | crates/atuin-scripts, crates/atuin/src/command/client/scripts.rs | `[{"at": "crates/atuin/src/command/client.rs:130", "has": "Scripts(scripts::Cmd)"}, {"at": "crates/atuin/src/command/client/scripts.rs:112", "has": "Run(Run)"}]` |  |  |  |  |  |  |
| Scripts database | database |  | Scripts | Data directory | scripts.db: the scripts and their tags, built from the record store. | crates/atuin-scripts/src/database.rs, crates/atuin-scripts/migrations | `[{"at": "crates/atuin-scripts/migrations/20250326160051_create_scripts.up.sql:2", "has": "CREATE TABLE scripts ("}, {"at": "crates/atuin-client/src/settings.rs:1607", "has": "data_dir.join(\"scripts.db\")"}]` |  |  |  |  |  |  |
| Script | entità |  | Scripts database | Scripts database, Record store | A named script: description, shebang, tags and text. | crates/atuin-scripts/src/store/script.rs, store:scripts.db/scripts | `[{"at": "crates/atuin-scripts/migrations/20250326160051_create_scripts.up.sql:2", "has": "CREATE TABLE scripts ("}]` |  |  |  |  |  |  |
| Key-value store | funzionalità |  | Atuin |  | atuin kv: set, get, list and delete of small synced key-value pairs in namespaces. | crates/atuin-kv, crates/atuin/src/command/client/kv.rs | `[{"at": "crates/atuin/src/command/client.rs:115", "has": "Kv(kv::Cmd)"}, {"at": "crates/atuin-kv/src/store.rs:42", "has": "pub async fn set(&self, namespace: &str, key: &str, value: &str)"}]` |  |  |  |  |  |  |
| Key-value database | database |  | Key-value store | Data directory | kv.db: the current value of every key, built from the record store. | crates/atuin-kv/src/database.rs, crates/atuin-kv/migrations | `[{"at": "crates/atuin-client/src/settings.rs:1606", "has": "data_dir.join(\"kv.db\")"}, {"at": "crates/atuin-kv/migrations/20250501160746_create_kv_db.up.sql:2", "has": "CREATE TABLE"}]` |  |  |  |  |  |  |
| Dotfiles | funzionalità |  | Atuin |  | atuin dotfiles: lists the shell aliases and variables that older versions synced. | crates/atuin-dotfiles, crates/atuin/src/command/client/dotfiles.rs, crates/atuin/src/command/client/dotfiles | `[{"at": "crates/atuin/src/command/client.rs:125", "has": "Dotfiles(dotfiles::Cmd)"}, {"at": "crates/atuin-dotfiles/Cargo.toml:2", "has": "name = \"atuin-dotfiles\""}]` |  |  |  |  |  |  |
| Sync protocol | funzionalità |  | Atuin |  | atuin-domain: the request and response types of the sync API, the record types and the capability negotiation, shared by client and server. | crates/atuin-domain | `[{"at": "crates/atuin-domain/Cargo.toml:2", "has": "name = \"atuin-domain\""}, {"at": "crates/atuin-server/src/router.rs:3", "has": "use atuin_domain::api::{ATUIN_CARGO_VERSION, ATUIN_HEADER_VERSION, ErrorResponse}"}]` |  |  |  |  |  |  |
| Common library | funzionalità |  | Atuin |  | atuin-common: directories, database URLs, encryption, logging, operating-system helpers, redaction of secrets and the readers of coding agents' files. | crates/atuin-common | `[{"at": "crates/atuin-common/Cargo.toml:2", "has": "name = \"atuin-common\""}]` |  |  |  |  |  |  |
| Agent session readers | funzionalità |  | Common library |  | One reader per coding agent (Claude Code, Codex, opencode, Copilot, Amp, Grok, Hermes, Kiro, Pi): where its sessions are, how a message reads, how to install its hook and MCP configuration and how to resume it. | crates/atuin-common/src/harnesstools, crates/atuin-common/res/harnesstools | `[{"at": "crates/atuin-common/src/harnesstools/ccode/session.rs:46", "has": "config_dir().joined(\"projects\")"}]` |  |  |  |  |  |  |
| Secret redaction | funzionalità |  | Common library |  | Patterns that keep credentials out of the history and out of captured output. | crates/atuin-common/src/secrets.rs, crates/atuin-common/src/secrets | `[{"at": "crates/atuin/src/command/mod.rs:148", "has": ".redact_within(output, atuin_common::secrets::REDACT_BUDGET)"}]` |  |  |  |  |  |  |
| Documentation site | applicazione |  | Atuin | Browser, Github Pages | docs.atuin.sh: the MkDocs Material site of guides, configuration and reference, versioned with mike. | docs | `[{"at": "docs/mkdocs.yml:1", "has": "site_name: Atuin Docs"}, {"at": "docs/pyproject.toml:2", "has": "name = \"atuin-cli-docs\""}]` |  |  |  |  |  |  |
| CI pipeline | altro |  | Atuin | Buildkite | The Buildkite pipeline: tests on Linux, macOS and Windows, checks, clippy, format, cargo-deny, packaging, Nix, spelling, shell and prose linters, the installer test and the README demos. | .buildkite, .config/nextest.toml | `[{"at": ".buildkite/pipeline.yml:90", "has": ".buildkite/scripts/build-tests.sh linux --lib --bins --tests"}]` |  |  |  |  |  |  |
| Release tooling | altro |  | Atuin | Github Actions | What turns a version into published artifacts: the GitHub workflows, the cargo-dist configuration, the release script and the installer. | .github, .depot, dist-workspace.toml, scripts/release.sh, cliff.toml, install.sh, crates/atuin/wix | `[{"at": "dist-workspace.toml:11", "has": "ci = \"github\""}]` |  |  |  |  |  |  |
| Release workflow | altro |  | Release tooling |  | The cargo-dist workflow a version tag starts: plan, build per target, installers, GitHub release and the WinGet submission. | .github/workflows/release.yml, .github/workflows/publish-winget.yml, .github/build-setup.yml, dist-workspace.toml | `[{"at": ".github/workflows/release.yml:45", "has": "'**[0-9]+.[0-9]+.[0-9]+*'"}, {"at": ".github/workflows/release.yml:172", "has": "dist build"}]` |  |  |  |  |  |  |
| Beta release | lavoro a orario |  | Release tooling |  | Tuesday to Friday at 8am Pacific: bumps the version, writes the changelog, opens and merges the release pull request and pushes the tag. | .github/workflows/beta-release.yml | `[{"at": ".github/workflows/beta-release.yml:19", "has": "cron: \"0 15 * * 2-5\""}]` |  |  |  |  |  |  |
| Server image build | altro |  | Release tooling |  | Builds the server's container image for amd64 and arm64 on a push to main or a version tag and pushes it to ghcr.io. | .github/workflows/docker.yaml | `[{"at": ".github/workflows/docker.yaml:55", "has": "images: ghcr.io/${{ env.REPO_OWNER }}/atuin"}]` |  |  |  |  |  |  |
| Devcontainer image build | altro |  | Release tooling |  | Builds the development container image on a change to .devcontainer and, outside pull requests, pushes it to ghcr.io. | .github/workflows/devcontainer.yaml | `[{"at": ".github/workflows/devcontainer.yaml:48", "has": "imageName: ghcr.io/${{ env.REPO_OWNER }}/atuin-devcontainer"}]` |  |  |  |  |  |  |
| Release script | altro |  | Release tooling |  | The script a maintainer runs: bumps the version, writes the changelog, opens the pull request, waits for its merge, pushes the tag and publishes the crates of a stable version. | scripts/release.sh, cliff.toml | `[{"at": "scripts/release.sh:442", "has": "git tag \"v$NEW_VERSION\""}, {"at": "scripts/release.sh:488", "has": "cargo publish --no-verify"}]` |  |  |  |  |  |  |
| Docs deployment | altro |  | Release tooling |  | Deploys the documentation with mike: the main version on every push to main, a stable or prerelease version on a tag. | .github/workflows/docs-main.yml, .github/workflows/docs-release.yml, .github/actions | `[{"at": ".github/actions/docs-deploy-main/action.yml:10", "has": "uv run mike deploy --push --title \"main (unreleased)\" main"}]` |  |  |  |  |  |  |
| Nix lockfile update | lavoro a orario |  | Release tooling |  | On the first day of each month: updates flake.lock and opens a pull request. | .github/workflows/update-nix-deps.yml, .depot/workflows/update-nix-deps.yml | `[{"at": ".github/workflows/update-nix-deps.yml:5", "has": "cron: '0 0 1 * *'"}]` |  |  |  |  |  |  |
| Installer | funzionalità |  | Release tooling |  | The script served at setup.atuin.sh: downloads the latest release's installer and offers the shell setup. | install.sh | `[{"at": "install.sh:39", "has": "releases/latest/download/atuin-installer.sh"}]` |  |  |  |  |  |  |
| Server deployment | altro |  | Atuin |  | How the sync server is run: the container image, a Kubernetes manifest with a PostgreSQL container, and a systemd unit. | Dockerfile, k8s/atuin.yaml, k8s/namespaces.yaml, systemd | `[{"at": "Dockerfile:48", "has": "ENTRYPOINT [\"/usr/local/bin/atuin-server\"]"}, {"at": "systemd/atuin-server.service:7", "has": "ExecStart=atuin-server start"}]` |  |  |  |  |  |  |
| Development environment | altro |  | Atuin |  | The devenv shell with CI's tools and a sandboxed Atuin home, the development container and the Nix package. | devenv.nix, devenv.yaml, devenv.lock, .devcontainer, flake.nix, flake.lock, atuin.nix, default.nix | `[{"at": "devenv.nix:202", "has": "services.postgres = {"}]` |  |  |  |  |  |  |
| README demos | altro |  | Atuin |  | Terminal recordings of the search, the history, the threads and the MCP server, rendered by betamax from tape files for the README. | demos | `[{"at": "demos/render.sh:2", "has": "Renders the README demos (demos/*.tape) with betamax"}]` |  |  |  |  |  |  |
| Shell user | attore | external |  |  | The person at the shell: runs commands, searches the history, syncs it between machines. |  | `[{"at": "crates/atuin/src/command/client.rs:67", "has": "Search(search::Cmd)"}]` |  | crates/atuin/src/command/client.rs:67 |  |  |  |  |
| Server operator | attore | external |  |  | Who runs a self-hosted sync server and manages its users by hand. |  | `[{"at": "crates/atuin-server/src/bin/main.rs:33", "has": "Admin(AdminCmd)"}]` |  | crates/atuin-server/src/bin/main.rs:33 |  |  |  |  |
| Maintainer | attore | external |  |  | Who releases a version with the release script. |  | `[{"at": "scripts/release.sh:170", "has": "Suggested next"}]` |  | scripts/release.sh:170 |  |  |  |  |
| Terminal | dispositivo | external |  |  | The terminal emulator the interfaces draw on, through crossterm on /dev/tty. |  | `[{"at": "crates/atuin/Cargo.toml:119", "has": "crossterm = { workspace = true, features = [\"use-dev-tty\"] }"}]` |  | crates/atuin/Cargo.toml:119, crates/atuin-ai/Cargo.toml:33 |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that shows the documentation and the hub's sign-in page. |  | `[{"at": "crates/atuin-client/src/hub.rs:184", "has": "pub fn open_in_browser(&self) -> bool"}]` |  | docs/mkdocs.yml:2, crates/atuin-client/src/hub.rs:184 |  |  |  |  |
| Shell | altro | external |  |  | bash, zsh, fish, nushell, xonsh or PowerShell: it evaluates the init script and calls atuin from its hooks. |  | `[{"at": "crates/atuin/src/shell/atuin.zsh:281", "has": "add-zsh-hook precmd _atuin_precmd"}]` |  | crates/atuin/src/shell/atuin.zsh:280, crates/atuin/src/command/client/init.rs:134 | piattaforma di integrazione | interactive shell whose commands are recorded | init script with hooks around each command and key bindings |  |
| Coding agents | servizio o API | external |  |  | Claude Code, Codex, opencode, Copilot and the other agents installed on the machine. |  | `[{"at": "crates/atuin-common/src/harnesstools/ccode/session.rs:399", "has": "One line of a Claude Code transcript"}]` |  | crates/atuin-common/src/harnesstools/ccode/session.rs:46, crates/atuin-common/src/harnesstools/codex/mod.rs:17, crates/atuin-ai/src/mcp.rs:395 | piattaforma di integrazione | coding agents whose threads and commands are captured | session files read from disk, a hook command, MCP over stdio and their resume command |  |
| Atuin Sync | servizio o API | external |  |  | api.atuin.sh, the hosted service the client syncs with unless sync_address names another server. |  | `[{"at": "crates/atuin-client/src/settings.rs:64", "has": "https://api.atuin.sh"}]` |  | crates/atuin-client/src/settings.rs:64 | provider | hosted sync server, the default sync address | HTTPS API calls with a session token, and gRPC for Atuin for Teams | atuin-sync |
| Atuin Hub | servizio o API | external |  |  | hub.atuin.sh: accounts of the hosted service, the sign-in from the CLI and the chat, models and usage of the AI assistant. |  | `[{"at": "crates/atuin-client/src/settings.rs:68", "has": "https://hub.atuin.sh"}]` |  | crates/atuin-client/src/settings.rs:68, crates/atuin-ai/src/stream.rs:106 | provider | hosted accounts and AI back end | HTTPS API calls, a sign-in page in the browser and a server-sent event stream | atuin-hub |
| Octavo MCP server | servizio o API | external |  |  | mcp.atuin.sh: the tools atuin mcp forwards to when teams.enabled is set, in place of its own thread tools. |  | `[{"at": "crates/atuin/src/command/client/mcp.rs:57", "has": "https://mcp.atuin.sh"}]` |  | crates/atuin/src/command/client/mcp.rs:57, crates/atuin-ai/src/mcp.rs:133 | provider | hosted MCP tools over the threads of Atuin for Teams | MCP over streamable HTTP with the hub token, tool list cached on disk |  |
| Kubernetes | altro | external |  |  | The cluster that runs the server's container beside its PostgreSQL container. |  | `[{"at": "k8s/atuin.yaml:3", "has": "kind: Deployment"}]` |  | k8s/atuin.yaml:2, k8s/namespaces.yaml:1 | provider | orchestrator of a self-hosted server | Deployment manifest with probes on /healthz and on the port | kubernetes |
| Cachix | servizio o API | external |  |  | atuin.cachix.org, filled by the Nix build of the main branch. |  | `[{"at": ".buildkite/scripts/lib.sh:148", "has": "https://atuin.cachix.org"}]` |  | .buildkite/pipeline.yml:418, .buildkite/scripts/lib.sh:148 | provider | binary cache of the Nix builds | cachix watch-exec pushes from main, the Nix installer reads it |  |
| Postgres | database | external |  |  | The PostgreSQL server a deployment gives to atuin-server. |  | `[{"at": "k8s/atuin.yaml:64", "has": "image: postgres:14"}]` |  | k8s/atuin.yaml:64, crates/atuin-server/src/db/postgres/mod.rs:26, .buildkite/scripts/start-postgres.sh:10 | provider | database of the sync server | connection pool from db_uri | postgresql |
| Mysql | database | external |  |  | A MySQL server, accepted by atuin-server when db_uri starts with mysql. |  | `[{"at": "crates/atuin-server/src/db/mysql/mod.rs:28", "has": "MySqlPoolOptions::new().max_connections(100).connect(url.as_str())"}]` |  | crates/atuin-server/src/db/mysql/mod.rs:28 | provider | alternative database of the sync server | connection pool from db_uri | mysql |
| Prometheus | servizio o API | external |  |  | The monitoring system that reads the server's request counters and latencies. |  | `[{"at": "crates/atuin-server/src/metrics.rs:13", "has": "PrometheusBuilder::new()"}]` |  | crates/atuin-server/src/metrics.rs:13, crates/atuin-server/Cargo.toml:48 | piattaforma di integrazione | collector of the server's metrics | scrape of GET /metrics on a separate port | prometheus |
| Discord | servizio o API | external |  |  | The webhook of register_webhook_url, which the server calls when a user registers. |  | `[{"at": "crates/atuin-server/src/handlers/user.rs:23", "has": "Try to send a Discord webhook once"}]` |  | crates/atuin-server/src/handlers/user.rs:23, crates/atuin-server/src/settings.rs:45 | piattaforma di integrazione | channel told of each new registration | one webhook call, never retried | discord |
| Buildkite | altro | external |  |  | Runs the CI pipeline on pushes, pull requests and the nightly schedule. |  | `[{"at": ".buildkite/pipeline.yml:80", "has": "Build tests (Linux)"}]` |  | .buildkite/pipeline.yml:80 | provider | continuous integration | pipeline file read on every build, hosted agents | buildkite |
| Github Actions | servizio o API | external |  |  | Runs the release, beta release, image, documentation and Nix workflows. |  | `[{"at": ".github/workflows/release.yml:16", "has": "name: Release"}]` |  | .github/workflows/release.yml:41, .github/workflows/docker.yaml:3 | provider | release, image and documentation automation | workflows started by tags, pushes and schedules | github.actions |
| GitHub | servizio o API | external |  |  | GitHub Releases and the ghcr.io registry of the repository. |  | `[{"at": ".github/workflows/release.yml:310", "has": "gh release create"}]` |  | .github/workflows/release.yml:310, .github/workflows/docker.yaml:55, install.sh:39 | provider | host of the releases and of the server's container image | gh release create, pushes to ghcr.io and downloads by the installer | github |
| Github Pages | servizio o API | external |  |  | Serves docs.atuin.sh from the gh-pages branch. |  | `[{"at": ".github/actions/docs-deploy-main/action.yml:10", "has": "mike deploy --push"}]` |  | .github/actions/docs-deploy-main/action.yml:10, docs/root-files/CNAME | provider | host of the documentation site | mike pushes the built site to the gh-pages branch | github.pages |
| Cloudflare Pages | servizio o API | external |  |  | The atuin-demos project the README links. |  | `[{"at": ".buildkite/scripts/demos-publish.sh:18", "has": "pages deploy"}]` |  | .buildkite/scripts/demos-publish.sh:18, .buildkite/pipeline.yml:157 | provider | host of the README demos | wrangler pages deploy from the release build | cloudflare.pages |
| Depot | altro | external |  |  | Builds the multi-platform server image and runs some release jobs. |  | `[{"at": ".github/workflows/docker.yaml:69", "has": "depot/build-push-action@v1"}]` |  | .github/workflows/docker.yaml:69, depot.json:1 | provider | builder of the container image | depot/build-push-action in the image workflow | depot |
| crates.io | altro | external |  |  | The Rust package registry. |  | `[{"at": "scripts/release.sh:488", "has": "cargo publish --no-verify"}]` |  | scripts/release.sh:488 | provider | registry the crates are published to | cargo publish from the release script | crates-io |
| Data directory | filesystem | external |  |  | The client's data folder: history.db, records.db, kv.db, scripts.db, meta.db, ai_sessions.db, threads.db, octavo.db, the key, the output-capture folder and the daemon's pidfile. |  | `[{"at": "crates/atuin-client/src/settings.rs:1597", "has": "data_dir.join(\"history.db\")"}]` |  | crates/atuin-client/src/settings.rs:1597 |  |  |  |  |
| Config directory | filesystem | external |  |  | The folder of config.toml, moved by ATUIN_CONFIG_DIR. |  | `[{"at": "crates/atuin-client/src/settings.rs:75", "has": "config_path(\"config.toml\")"}]` |  | crates/atuin-client/src/settings.rs:75 |  |  |  |  |
| Shell history files | filesystem | external |  |  | The history files of the shells and of other history tools, read by the import. |  | `[{"at": "crates/atuin-client/src/import/bash.rs:23", "has": ".bash_history"}]` |  | crates/atuin-client/src/import/bash.rs:23, crates/atuin-client/src/import/zsh.rs:34 |  |  |  |  |
| Agent session files | filesystem | external |  |  | The transcripts each coding agent keeps under its own folder of the home directory. |  | `[{"at": "crates/atuin-common/src/harnesstools/ccode/session.rs:46", "has": "config_dir().joined(\"projects\")"}]` |  | crates/atuin-common/src/harnesstools/ccode/session.rs:46 |  |  |  |  |
| Server config directory | filesystem | external |  |  | The folder of server.toml, written with the example configuration when missing. |  | `[{"at": "crates/atuin-server/src/settings.rs:79", "has": "config_path(\"server.toml\")"}]` |  | crates/atuin-server/src/settings.rs:79 |  |  |  |  |
| Daemon socket | filesystem | external |  |  | The Unix socket file the daemon listens on (a TCP port, 8889 by default, on Windows). |  | `[{"at": "crates/atuin-client/src/settings.rs:1600", "has": "\"daemon.socket_path\""}]` |  | crates/atuin-client/src/settings.rs:1600, crates/atuin-daemon/src/service/address/unix/socket_file.rs |  |  |  |  |

## 4. Flows

### Shell initialisation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Shell, Shell integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Shell integration | atuin init <shell>, evaluated by the shell's startup file |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Shell | the shell calls atuin before and after every command and on Ctrl-R |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell | Shell integration | request for the init script of this shell | chiama | crates/atuin/src/command/client/init/zsh.rs:16 | println!("{}", crate::shell::ZSH) |
| 2 | Shell integration | Shell | hooks, key bindings and the session id | attiva | crates/atuin/src/shell/atuin.zsh:281 | add-zsh-hook precmd _atuin_precmd |

### Command recording

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shell, Shell integration, History commands, History database, Record store, History service, Search service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | History commands | atuin history start --hook, run by the shell's pre-execution hook |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | History database | the command saved with its exit code and duration |
| cambio di stato | Record store | an encrypted record appended for the next sync |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell | Shell integration | the command line about to run | attiva | crates/atuin/src/shell/atuin.zsh:280 | add-zsh-hook preexec _atuin_preexec |
| 2 | Shell integration | History commands | command line, directory and session | chiama | crates/atuin/src/shell/atuin.zsh:84 | atuin history start --hook |
| 3 | History commands | History database | new history entry | scrive | crates/atuin/src/command/client/history.rs:434 | db.save(h) |
| 4 | Shell integration | History commands | history id, exit code and duration | chiama | crates/atuin/src/shell/atuin.zsh:102 | atuin history end --hook |
| 5 | History commands | History database | finished history entry | scrive | crates/atuin/src/command/client/history.rs:484 | db.update(&h) |
| 6 | History commands | Record store | encrypted history record | scrive | crates/atuin/src/command/client/history.rs:485 | history_store.push(h) |
| 7 | History commands | History service | new history entry, instead of the local write, when daemon.enabled is set | chiama | crates/atuin/src/command/client/history.rs:442 | daemon::start_history(settings, h) |
| 8 | History commands | History service | history id, exit code and duration, when daemon.enabled is set | chiama | crates/atuin/src/command/client/history.rs:526 | daemon::end_history(settings, id, duration, exit) |
| 9 | History service | Record store | encrypted history record | scrive | crates/atuin-daemon/src/history_journal.rs:449 | .push(history.clone()) |
| 10 | History service | History database | finished history entry | scrive | crates/atuin-daemon/src/history_journal.rs:471 | self.history_db.save(&history) |
| 11 | History service | Search service | the entry, for the search index in memory | scrive | crates/atuin-daemon/src/history_journal.rs:480 | index_permit.add_history([&history]) |

### Interactive history search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shell user, Shell integration, Search, History database, Search service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shell integration | Ctrl-R or the up arrow at the shell prompt |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Search | the matching commands |
| valore restituito | Shell integration | the chosen command on the shell's command line |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Shell integration | Ctrl-R or the up arrow | attiva | crates/atuin/src/shell/atuin.zsh:284 | zle -N atuin-search _atuin_search |
| 2 | Shell integration | Search | the current command line as the query | chiama | crates/atuin/src/shell/atuin.zsh:184 | atuin search "${search_args[@]}" -i |
| 3 | History database | Search | matching history entries | legge | crates/atuin/src/command/client/search/engines/db.rs:19 | .search(self.0, state.filter_mode |
| 4 | Search | Search service | fuzzy query, in the daemon search mode | chiama | crates/atuin/src/command/client/search/engines/daemon.rs:173 | client.search(search_params) |
| 5 | Search | Shell integration | the chosen command, to edit or to run | trasferisce | crates/atuin/src/shell/atuin.zsh:211 | LBUFFER=$output |

### History entry inspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shell user, Inspect, History database, History service, Command output store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Inspect | the Inspect tab of the search interface |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Inspect | details, statistics and captured output of the entry |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Inspect | the history entry selected in the search | attiva | crates/atuin/src/command/client/search/interactive.rs:1199 | super::inspector::draw( |
| 2 | History database | Inspect | statistics of the command | legge | crates/atuin/src/command/client/search/interactive.rs:2277 | db.stats(selected) |
| 3 | Inspect | History service | request for the captured output of the entry | chiama | crates/atuin/src/command/client/search/inspector/output.rs:85 | client.get_command_output(id |
| 4 | Command output store | History service | the captured output | legge | crates/atuin-daemon/src/history_journal.rs:796 | self.output_capture.get(id) |

### History entry deletion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Shell user, Search, History commands, History service, Search service, Command output store, Record store, History database, Atuin for Teams client, Upload queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Search | the delete key of the search interface |
| comando | Search | atuin search --delete or --delete-it-all |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | History database | the entries are gone |
| cambio di stato | Record store | deletion records that the next sync carries to the other machines |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Search | the entry, or the matches, to delete | attiva | crates/atuin/src/command/client/search/interactive.rs:2114 | InputAction::Delete(index) |
| 2 | Search | History commands | the entries to delete | chiama | crates/atuin/src/command/client/search/interactive.rs:2127 | delete_history_entries( |
| 3 | History commands | Record store | deletion records | scrive | crates/atuin/src/command/client/history.rs:647 | history_store.delete_entries(entries) |
| 4 | History commands | History database | removal of the rows | scrive | crates/atuin/src/command/client/history.rs:648 | history_store.build_all(db, &ids) |
| 5 | History commands | History service | history ids to delete, instead of the local write, when daemon.enabled is set | chiama | crates/atuin/src/command/client/history.rs:639 | daemon::delete_history(settings, ids) |
| 6 | History service | Command output store | removal of the captured output | scrive | crates/atuin-daemon/src/history_journal.rs:569 | self.output_capture.remove( |
| 7 | History service | Record store | deletion records | scrive | crates/atuin-daemon/src/history_journal.rs:608 | .delete_batch( |
| 8 | History service | History database | removal of the rows | scrive | crates/atuin-daemon/src/history_journal.rs:649 | self.history_db.delete_rows( |
| 9 | History service | Atuin for Teams client | history ids to delete from the hosted hub | chiama | crates/atuin-daemon/src/history_journal.rs:639 | self.octavo.delete_history(&to_delete) |
| 10 | History service | Search service | deleted commands to drop from the search index | chiama | crates/atuin-daemon/src/history_journal.rs:677 | .sync_deleted(&self.history_db |
| 11 | History commands | Upload queue | history ids to delete from the hosted hub, when the daemon is off | scrive | crates/atuin/src/command/client/history.rs:651 | queue_octavo_deletions |

### History listing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shell user, History commands, History database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | History commands | atuin history list |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | History commands | the entries on standard output |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | History commands | filters and output format | attiva | crates/atuin/src/command/client.rs:88 | History(history::Cmd) |
| 2 | History database | History commands | history entries | legge | crates/atuin/src/command/client/history.rs:1020 | db.list(filters, &context |

### Live history

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shell user, History commands, History service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | History commands | atuin history tail |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | History commands | the commands as they run, in any shell of this machine |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | History commands | request to follow the history | attiva | crates/atuin/src/command/client/history.rs:87 | Tail |
| 2 | History commands | History service | subscription to the commands that start and end | chiama | crates/atuin/src/command/client/history.rs:973 | client.tail_history() |

### History statistics

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shell user, Statistics, History database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Statistics | atuin stats or atuin wrapped |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Statistics | most used commands and figures of the period |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Statistics | the period | attiva | crates/atuin/src/command/client.rs:75 | Stats(stats::Cmd) |
| 2 | History database | Statistics | the entries of the period | legge | crates/atuin/src/command/client/stats.rs:92 | db.list(filter, &context |
| 3 | History database | Statistics | the entries of the year | legge | crates/atuin/src/command/client/wrapped.rs:313 | db.range(start, end) |

### Search index load

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Shell integration, CLI, Search service, History database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Search service | the daemon starts its search component |
| avvio di un processo | Shell integration | a shell starts and evaluates the init script |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Search service | the in-memory index answers queries of the daemon search mode |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell integration | CLI | request to have the index ready | chiama | crates/atuin/src/shell/atuin.zsh:298 | atuin __internal prepare-search-index |
| 2 | CLI | Search service | the shells whose history to index | chiama | crates/atuin/src/command/client/search/engines/daemon.rs:141 | client.prepare_index(shells) |
| 3 | History database | Search service | the whole history, page by page | legge | crates/atuin-daemon/src/components/search.rs:128 | .fill(handle.history_db()) |

### Automatic sync

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo, tecnico |
| nodes | History commands, Sync API client, Record routes, Atuin Sync, History database, Key-value database, Scripts database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | History commands | atuin history end, when auto_sync is on and the daemon is not enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | History database | the commands of the other machines |
| cambio di stato | Record routes | the server holds this machine's new records |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | History commands | Sync API client | the local store and the encryption key, once sync_frequency has passed | chiama | crates/atuin/src/command/client/history.rs:499 | session.keyed(&history_store.encryption_key).sync() |
| 2 | Sync API client | Record routes | encrypted records to upload and pages to download | chiama | crates/atuin-client/src/record/sync/mod.rs:418 | client.post_records(&page) |
| 3 | Sync API client | Atuin Sync | the same requests, at the default address | chiama | crates/atuin-client/src/settings.rs:1674 | .set_default("sync_address", DEFAULT_SYNC_URL.as_str()) |
| 4 | History commands | History database | history rows built from the downloaded records | scrive | crates/atuin/src/sync.rs:43 | history_store.build_all(db, downloaded) |
| 5 | History commands | Key-value database | current values built from the records | scrive | crates/atuin/src/sync.rs:47 | kv_store.build() |
| 6 | History commands | Scripts database | scripts built from the records | scrive | crates/atuin/src/sync.rs:57 | script_store.build(&script_db) |

### Update check

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Search, Settings, Sync API client, Atuin Sync, Meta database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Search | the search interface opens, with update_check on |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Search | the notice of a newer version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Search | Settings | request for a newer version | chiama | crates/atuin/src/command/client/search/interactive.rs:1986 | settings2.needs_update() |
| 2 | Settings | Sync API client | request for the latest version, at most once an hour | chiama | crates/atuin-client/src/settings.rs:1522 | crate::api_client::latest_version() |
| 3 | Sync API client | Atuin Sync | GET of the hosted server's index | chiama | crates/atuin-client/src/api_client.rs:208 | client.get(url).header(USER_AGENT |
| 4 | Settings | Meta database | latest version and time of the check | scrive | crates/atuin-client/src/settings.rs:1529 | meta.save_latest_version( |

### History import

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shell user, History import, Shell history files, History database, Record store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | History import | atuin import auto, or a shell's name |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | History database | the old history is searchable |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | History import | the shell to import from, or auto | attiva | crates/atuin/src/command/client.rs:101 | Import(import::Cmd) |
| 2 | Shell history files | History import | past commands | legge | crates/atuin-client/src/import/bash.rs:23 | .bash_history |
| 3 | History import | History database | imported history entries | scrive | crates/atuin/src/command/client/import.rs:157 | self.db.save_bulk(&self.buf) |
| 4 | History import | Record store | records for the entries the store lacks | scrive | crates/atuin/src/command/client.rs:370 | history.init_store(&db, &settings) |

### History sync

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, tecnico |
| nodes | Shell user, Sync commands, Sync API client, Record store, Status routes, Record routes, Token authentication, Server database, History database, Key-value database, Scripts database, Meta database, Search service, Threads service, Atuin Sync |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Sync commands | atuin sync |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Server database | the records this machine had and the server lacked |
| cambio di stato | History database | the commands of the other machines |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Sync commands | request to sync | attiva | crates/atuin/src/command/client/sync.rs:30 | Sync { |
| 2 | Sync API client | Status routes | request for the server's capabilities | chiama | crates/atuin-client/src/api_client.rs:311 | append_path("api/v0/capabilities") |
| 3 | Record store | Sync API client | index of the local records | legge | crates/atuin-client/src/record/sync/mod.rs:241 | self.store.status() |
| 4 | Sync commands | Sync API client | the local store and the encryption key | chiama | crates/atuin/src/command/client/sync.rs:108 | session.keyed(&encryption_key).sync() |
| 5 | Sync API client | Record routes | request for the index of remote records | chiama | crates/atuin-client/src/api_client.rs:656 | append_path("api/v0/record") |
| 6 | Sync API client | Record routes | encrypted records to upload | chiama | crates/atuin-client/src/api_client.rs:533 | self.client.post(url).json(records) |
| 7 | Sync API client | Record routes | request for a page of remote records | chiama | crates/atuin-client/src/api_client.rs:435 | append_path("api/v0/record/next") |
| 8 | Record routes | Token authentication | the Authorization header | usa | crates/atuin-server/src/handlers/v0/record.rs:17 | UserAuth(user): UserAuth |
| 9 | Server database | Token authentication | the user of the session | legge | crates/atuin-server/src/router.rs:59 | state.database.get_session_user(&token) |
| 10 | Record routes | Server database | encrypted records | scrive | crates/atuin-server/src/handlers/v0/record.rs:41 | database.add_records(&user, &records) |
| 11 | Server database | Record routes | a page of records | legge | crates/atuin-server/src/handlers/v0/record.rs:91 | database.next_records( |
| 12 | Sync API client | Atuin Sync | the same requests, at the default address | chiama | crates/atuin-client/src/settings.rs:1674 | .set_default("sync_address", DEFAULT_SYNC_URL.as_str()) |
| 13 | Sync API client | Record store | downloaded encrypted records | scrive | crates/atuin-client/src/record/sync/mod.rs:608 | self.session.store.push_batch(page.iter()) |
| 14 | Sync commands | History database | history rows built from the downloaded records | scrive | crates/atuin/src/sync.rs:43 | history_store.build_all(db, downloaded) |
| 15 | Sync commands | Key-value database | current values built from the records | scrive | crates/atuin/src/sync.rs:47 | kv_store.build() |
| 16 | Sync commands | Scripts database | scripts built from the records | scrive | crates/atuin/src/sync.rs:57 | script_store.build(&script_db) |
| 17 | Sync commands | Search service | request to rebuild the search index, when the daemon is enabled | chiama | crates/atuin/src/command/client/sync.rs:162 | daemon::rebuild_search_index(settings) |
| 18 | Sync commands | Threads service | request to project the downloaded threads, when the daemon is enabled | chiama | crates/atuin/src/command/client/sync.rs:165 | daemon::project_synced_ai_sessions(settings) |
| 19 | Sync commands | Meta database | last sync timestamp | scrive | crates/atuin/src/command/client/sync.rs:141 | settings.save_sync_time() |

### Background sync

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo, tecnico |
| nodes | Background sync, Sync API client, Atuin Sync, Record routes, History database, Key-value database, Scripts database, Threads database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Background sync | every daemon.sync_frequency seconds, 300 by default, with auto_sync on and a session saved |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Record routes | the server holds the new records without the user running atuin sync |
| cambio di stato | History database | the commands of the other machines, searchable at once |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Background sync | Sync API client | the local store and the encryption key | chiama | crates/atuin-daemon/src/sync/engine/worker.rs:245 | session.keyed(self.handle.encryption_key()).sync() |
| 2 | Sync API client | Record routes | encrypted records to upload | chiama | crates/atuin-client/src/record/sync/mod.rs:418 | client.post_records(&page) |
| 3 | Sync API client | Atuin Sync | the same requests, at the default address | chiama | crates/atuin-client/src/settings.rs:64 | https://api.atuin.sh |
| 4 | Background sync | History database | history rows built from the downloaded records | scrive | crates/atuin-daemon/src/sync/engine/worker.rs:317 | chunk.commit() |
| 5 | Background sync | Key-value database | current values built from the records | scrive | crates/atuin-daemon/src/sync/engine/rebuild.rs:79 | self.kv.build() |
| 6 | Background sync | Scripts database | scripts built from the records | scrive | crates/atuin-daemon/src/sync/engine/rebuild.rs:92 | self.scripts.build(&self.scripts_db) |
| 7 | Background sync | Threads database | downloaded threads and messages | scrive | crates/atuin-daemon/src/sync/engine/worker.rs:117 | recovery.project_synced(&store, &db) |

### Account registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Shell user, Account commands, Authentication client, Sync API client, Account routes, Server database, Meta database, Encryption key, Atuin Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Account commands | atuin register or atuin account register; for the hosted service without flags it is the sign-in in the browser |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Server database | a user and a session |
| cambio di stato | Meta database | the session token of this machine |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Account commands | username, e-mail and password | attiva | crates/atuin/src/command/client/account/register.rs:119 | prompt-username |
| 2 | Account commands | Sync API client | username, e-mail and password, for a self-hosted server | chiama | crates/atuin/src/command/client/account/register.rs:128 | atuin_client::api_client::register( |
| 3 | Sync API client | Account routes | username, to know whether it is taken | chiama | crates/atuin-client/src/api_client.rs:158 | address.append(["user", username]) |
| 4 | Server database | Account routes | user by name | legge | crates/atuin-server/src/handlers/user.rs:53 | db.get_user(username.as_ref()) |
| 5 | Sync API client | Account routes | username, e-mail and password | chiama | crates/atuin-client/src/api_client.rs:165 | address.append(["register"]) |
| 6 | Account routes | Server database | new user and its session | scrive | crates/atuin-server/src/handlers/user.rs:100 | db.add_user_with_session(&new_user, &token) |
| 7 | Account commands | Authentication client | username, e-mail and password given as flags, for the hosted service | chiama | crates/atuin/src/command/client/account/register.rs:70 | client.register(username, email, password) |
| 8 | Authentication client | Atuin Hub | registration request for the hosted service | chiama | crates/atuin-client/src/auth.rs:352 | append_path("api/v0/register") |
| 9 | Account commands | Meta database | session token | scrive | crates/atuin/src/command/client/account/register.rs:138 | meta.save_session(&session.session) |
| 10 | Account commands | Encryption key | a new key, when the machine has none | scrive | crates/atuin/src/command/client/account/register.rs:140 | Key::try_load_or_generate(&settings.key_path) |

### Sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Shell user, Account commands, Authentication client, Sync API client, Account routes, Server database, Atuin Hub, Browser, Meta database, Encryption key, History service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Account commands | atuin login or atuin account login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Meta database | the session token of this machine, so that sync can run |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Account commands | username, password and encryption key | attiva | crates/atuin/src/command/client/account/login.rs:165 | prompt-username |
| 2 | Account commands | Authentication client | username and password | chiama | crates/atuin/src/command/client/account/login.rs:172 | client.login(&username, &password, None) |
| 3 | Authentication client | Sync API client | login request for a self-hosted server | chiama | crates/atuin-client/src/auth.rs:163 | crate::api_client::login( |
| 4 | Sync API client | Account routes | username and password | chiama | crates/atuin-client/src/api_client.rs:183 | address.append(["login"]) |
| 5 | Server database | Account routes | the user and its session token | legge | crates/atuin-server/src/handlers/user.rs:207 | db.get_user_session(&user) |
| 6 | Account commands | Meta database | session token of the self-hosted server | scrive | crates/atuin/src/command/client/account/login.rs:176 | save_session(&session) |
| 7 | Account commands | Encryption key | the key the user typed | scrive | crates/atuin/src/command/client/account/login.rs:265 | store_key(settings, store, &key) |
| 8 | Account commands | Authentication client | start of the hub's sign-in | chiama | crates/atuin/src/command/client/account/login.rs:191 | HubAuthSession::start(hub_address) |
| 9 | Authentication client | Atuin Hub | request for a sign-in code | chiama | crates/atuin-client/src/hub.rs:376 | append_path("auth/cli/code") |
| 10 | Authentication client | Browser | the sign-in page with the code | attiva | crates/atuin-client/src/hub.rs:191 | std::process::Command::new(program) |
| 11 | Authentication client | Atuin Hub | polling until the sign-in is confirmed | chiama | crates/atuin-client/src/hub.rs:398 | append_path("auth/cli/verify") |
| 12 | Authentication client | Meta database | session token and user id of the hub | scrive | crates/atuin-client/src/hub.rs:280 | .save_hub_session(&session.token |
| 13 | Account commands | Authentication client | username, password and optional two-factor code for headless hub sign-in | chiama | crates/atuin/src/command/client/account/login.rs:111 | client.login(username, &password, totp_code.as_ref()) |
| 14 | Authentication client | Atuin Hub | credentials for headless hub sign-in | chiama | crates/atuin-client/src/auth.rs:301 | append_path("api/v0/login") |
| 15 | Account commands | History service | word that a session was saved, when a daemon runs | chiama | crates/atuin/src/command/client/account/login.rs:79 | tell_daemon_logged_in(settings) |

### Sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Shell user, Account commands, Authentication client, Meta database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Account commands | atuin logout |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Meta database | no session on this machine; the server is not told |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Account commands | request to sign out | attiva | crates/atuin/src/command/client/sync.rs:41 | Logout |
| 2 | Account commands | Authentication client | the settings of this machine | chiama | crates/atuin/src/command/client/account/logout.rs:5 | atuin_client::logout::logout(settings) |
| 3 | Authentication client | Meta database | removal of the saved sessions | scrive | crates/atuin-client/src/logout.rs:10 | meta.delete_session() |

### Account link to the hub

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Shell user, Account commands, Authentication client, Meta database, Atuin Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Account commands | atuin account link |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Atuin Hub | the sync account belongs to the hub's account |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Account commands | request to link the two accounts | attiva | crates/atuin/src/command/client/account.rs:90 | Link |
| 2 | Meta database | Account commands | sync session token | legge | crates/atuin/src/command/client/account/link.rs:10 | meta.session_token() |
| 3 | Account commands | Authentication client | sync session token | chiama | crates/atuin/src/command/client/account/link.rs:49 | atuin_client::hub::link_account(&hub_address, &cli_token, settings) |
| 4 | Authentication client | Atuin Hub | the two tokens | chiama | crates/atuin-client/src/hub.rs:330 | append_path("api/v0/account/link") |

### Account status

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Shell user, Sync commands, Sync API client, Record routes, Token authentication |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Sync commands | atuin status |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Sync commands | version, sync address, username and time of the last sync |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Sync commands | request for the status | attiva | crates/atuin/src/command/client/sync.rs:56 | Status |
| 2 | Sync commands | Sync API client | the saved token | chiama | crates/atuin/src/command/client/sync/status.rs:27 | client.me() |
| 3 | Sync API client | Record routes | the Authorization header | chiama | crates/atuin-client/src/api_client.rs:502 | append_path("api/v0/me") |
| 4 | Record routes | Token authentication | the Authorization header | usa | crates/atuin-server/src/handlers/v0/me.rs:10 | UserAuth(user): UserAuth |

### Password change

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Shell user, Account commands, Authentication client, Account routes, Server database, Atuin Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Account commands | atuin account change-password |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Server database | the user's password hash |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Account commands | current and new password | attiva | crates/atuin/src/command/client/account/change_password.rs:34 | prompt-current-password |
| 2 | Account commands | Authentication client | current and new password | chiama | crates/atuin/src/command/client/account/change_password.rs:51 | .change_password(&current_password, &new_password |
| 3 | Authentication client | Account routes | current and new password | chiama | crates/atuin-client/src/auth.rs:209 | append_path("account/password") |
| 4 | Account routes | Server database | new password hash | scrive | crates/atuin-server/src/handlers/user.rs:175 | db.update_user_password(&user) |
| 5 | Authentication client | Atuin Hub | current and new password, for the hosted service | chiama | crates/atuin-client/src/auth.rs:403 | append_path("api/v0/account/password") |

### Account deletion

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Shell user, Account commands, Authentication client, Account routes, Server database, Meta database, Atuin Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Account commands | atuin account delete |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Server database | the account and everything it synced are gone from the server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Account commands | password | attiva | crates/atuin/src/command/client/account.rs:84 | Delete(delete::Cmd) |
| 2 | Account commands | Authentication client | password | chiama | crates/atuin/src/command/client/account/delete.rs:37 | client.delete_account(&password |
| 3 | Authentication client | Account routes | deletion request | chiama | crates/atuin-client/src/auth.rs:241 | self.address.append(["account"]) |
| 4 | Account routes | Server database | the user, its sessions and its records | scrive | crates/atuin-server/src/handlers/user.rs:145 | db.delete_user(&user) |
| 5 | Authentication client | Atuin Hub | deletion request, for the hosted service | chiama | crates/atuin-client/src/auth.rs:469 | append_path("api/v0/account") |
| 6 | Account commands | Meta database | removal of the saved sync and hub sessions | scrive | crates/atuin/src/command/client/account/delete.rs:50 | meta.delete_session() |

### Registration notice

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Account routes, Discord |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Account routes | POST /register, when register_webhook_url is set |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Discord | a message in the channel of the webhook |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account routes | Discord | the name of the user who signed up | chiama | crates/atuin-server/src/handlers/user.rs:34 | .post(url.clone()) |

### Command output capture

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Shell integration, PTY proxy, History service, Command output store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | PTY proxy | atuin pty-proxy, which wraps the shell |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Command output store | the output of the command, readable from the Inspect tab, atuin output and the MCP tools |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell integration | PTY proxy | marks of the start and end of a command's output, with its history id | trasferisce | crates/atuin/src/shell/atuin.zsh:67 | 18188735;C; |
| 2 | PTY proxy | History service | the redacted output of the command | chiama | crates/atuin/src/command/mod.rs:177 | .register_command_output( |
| 3 | History service | Command output store | the output, head and tail within the size limit | scrive | crates/atuin-daemon/src/history_journal.rs:784 | self.output_capture.capture(id, capture) |

### Captured output search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shell user, Output commands, Search service, Command output store, History database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Output commands | atuin output search |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Output commands | the commands that printed the words, with the lines around |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Output commands | words to look for | attiva | crates/atuin/src/command/client.rs:72 | Output(output::Cmd) |
| 2 | Output commands | Search service | words and lines of context | chiama | crates/atuin/src/command/client/output/search/mod.rs:165 | client.search_command_output( |
| 3 | Command output store | Search service | matching lines of the captured outputs | legge | crates/atuin-daemon/src/components/search.rs:449 | .output_store |
| 4 | History database | Output commands | the command of each match | legge | crates/atuin/src/command/client/output/search/mod.rs:215 | db.load(m.history_id) |

### Captured output eviction

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, operativo |
| nodes | Output cleanup, Command output store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Output cleanup | every minute, when the store is at 95% of output.max_disk_usage |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Command output store | the store is back to 90% of its budget |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Output cleanup | Command output store | removal of the oldest outputs | scrive | crates/atuin-daemon/src/output_capture/engine/gc.rs:54 | backend.remove(&victims) |

### AI assistant chat

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shell user, Inline assistant, Atuin Hub, AI assistant database, Meta database, History database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Inline assistant | atuin ai inline, from the shell's key binding |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Inline assistant | the answer and a proposed command |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Inline assistant | a request in plain words | attiva | crates/atuin-ai/src/commands.rs:34 | Inline { |
| 2 | Inline assistant | Atuin Hub | the conversation and the context of the shell | chiama | crates/atuin-ai/src/stream.rs:106 | hub_address.append_path("api/cli/chat") |
| 3 | Inline assistant | Atuin Hub | request for the models this user can use | chiama | crates/atuin-ai/src/tui/app.rs:494 | crate::models::fetch_models(&endpoint, token.as_ref()) |
| 4 | Inline assistant | Atuin Hub | request for the user's usage | chiama | crates/atuin-ai/src/usage.rs:94 | append_path("api/cli/usage") |
| 5 | Meta database | Inline assistant | hub session token, unless an API token is set | legge | crates/atuin-ai/src/commands/inline.rs:106 | atuin_client::hub::get_session_token(settings) |
| 6 | History database | Inline assistant | past commands, when the model calls the history tool | legge | crates/atuin-ai/src/tools/mod.rs:1145 | db.search(mode, search_mode.into() |
| 7 | Inline assistant | AI assistant database | the conversation's events | scrive | crates/atuin-ai/src/tui/persist.rs:52 | session_mgr.persist_events(&events) |

### Agent thread capture

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Agent session files, Agent session readers, Thread capture, Record store, Threads database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Thread capture | a coding agent writes to one of its session files while threads.capture is on |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Threads database | the thread can be searched, read and resumed |
| cambio di stato | Record store | the thread syncs to the user's other machines |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Thread capture | Agent session readers | request for the sessions of each agent | chiama | crates/atuin-daemon/src/session_capture/engine/mod.rs:62 | harness.sessions(pool) |
| 2 | Agent session files | Agent session readers | new lines of the transcripts | legge | crates/atuin-common/src/harnesstools/ccode/session.rs:46 | config_dir().joined("projects") |
| 3 | Thread capture | Record store | encrypted thread messages | scrive | crates/atuin-daemon/src/session_capture/mod.rs:517 | self.records.push_all(&new) |
| 4 | Thread capture | Threads database | thread messages | scrive | crates/atuin-daemon/src/session_capture/mod.rs:641 | self.sidecar.append_all( |

### Thread search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shell user, Threads commands, Threads service, Threads database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Threads commands | atuin threads search, list or show |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Threads commands | the threads, or the messages of one |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Threads commands | words to look for | attiva | crates/atuin-ai/src/commands/session.rs:64 | Search { |
| 2 | Threads commands | Threads service | words and harness | chiama | crates/atuin-ai/src/commands/session.rs:377 | .search_sessions( |
| 3 | Threads commands | Threads service | request for the list of threads | chiama | crates/atuin-ai/src/commands/session.rs:291 | crate::tools::session::list_sessions(client |
| 4 | Threads database | Threads service | matching threads and messages | legge | crates/atuin-daemon/src/session_capture/mod.rs:1283 | self.sink.sidecar.search(terms, filter, limit) |

### Thread import

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Shell user, Threads commands, Threads service, Thread capture, Record store, Threads database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Threads commands | atuin threads import |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Threads database | every thread the agents have on this machine, also those capture leaves alone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Threads commands | harness to import, or all | attiva | crates/atuin-ai/src/commands/session.rs:95 | Import { |
| 2 | Threads commands | Threads service | harness to import | chiama | crates/atuin-ai/src/commands/session.rs:586 | client.import_sessions(harness) |
| 3 | Threads service | Thread capture | harness to import | chiama | crates/atuin-daemon/src/grpc/ai/session/mod.rs:368 | self.capture.import(harness) |
| 4 | Thread capture | Record store | encrypted thread messages | scrive | crates/atuin-daemon/src/session_capture/mod.rs:517 | self.records.push_all(&new) |
| 5 | Thread capture | Threads database | thread messages | scrive | crates/atuin-daemon/src/session_capture/mod.rs:641 | self.sidecar.append_all( |

### Thread messages push

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Coding agents, Threads commands, Threads service, Thread capture |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Threads commands | atuin threads push, run by an agent's plugin |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Thread capture | the messages are captured as a transcript's lines are |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Coding agents | Threads commands | messages of a thread, one JSON object per line | chiama | crates/atuin-ai/src/commands/session.rs:107 | Push { |
| 2 | Threads commands | Threads service | the lines, in batches | chiama | crates/atuin-ai/src/commands/session.rs:1190 | client.push_messages(handle, batches(lines), Origin::Live) |
| 3 | Threads service | Thread capture | the messages of the thread | chiama | crates/atuin-daemon/src/grpc/ai/session/mod.rs:293 | self.capture.push(session.harness |

### Agent hook installation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Shell user, Agent hooks, Agent session readers, Coding agents |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Agent hooks | atuin hook install <agent> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Coding agents | the agent runs atuin hook around each shell command |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Agent hooks | name of the agent | attiva | crates/atuin/src/command/client/hook.rs:27 | Install { |
| 2 | Agent hooks | Agent session readers | name of the agent | chiama | crates/atuin/src/command/client/hook.rs:88 | harness.install_hooks() |
| 3 | Agent session readers | Coding agents | the hook command, in the agent's configuration file | scrive | crates/atuin-common/src/harnesstools/json_hooks.rs:71 | tokio::fs::write(config_path |

### MCP server registration

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Shell user, MCP server, Agent session readers, Coding agents |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | MCP server | atuin mcp install |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Coding agents | the agent starts atuin mcp with its next session |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | MCP server | name of the agent, or none for every agent found | attiva | crates/atuin/src/command/client/mcp.rs:17 | Install { |
| 2 | MCP server | Agent session readers | name of the agent | chiama | crates/atuin/src/command/client/mcp.rs:142 | harness.install_mcp() |
| 3 | Agent session readers | Coding agents | the atuin mcp entry, in the agent's configuration file | scrive | crates/atuin-common/src/harnesstools/mcp.rs:352 | crate::fs::write_new(path |

### Agent command capture

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Coding agents, Agent hooks, History commands, History database, Record store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Agent hooks | atuin hook <agent>, run by the agent's own hook configuration |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | History database | the agent's command is in the history, marked with its author |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Coding agents | Agent hooks | the hook event of a shell command the agent runs | chiama | crates/atuin-common/src/harnesstools/json_hooks.rs:153 | shlex::try_join([executable_str, "hook", harness]) |
| 2 | Agent hooks | History commands | a history entry authored by the agent | chiama | crates/atuin/src/command/client/hook.rs:163 | history::start_history_entry( |
| 3 | Agent hooks | History commands | exit code and duration | chiama | crates/atuin/src/command/client/hook.rs:190 | history::end_history_entry(settings, history_id, exit, duration) |
| 4 | History commands | History database | the entry, with its author and kind of author | scrive | crates/atuin/src/command/client/history.rs:434 | db.save(h) |
| 5 | History commands | Record store | encrypted history record | scrive | crates/atuin/src/command/client/history.rs:485 | history_store.push(h) |

### Thread resume

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shell user, Shell integration, Thread picker, Threads database, Coding agents |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Thread picker | atuin resume, or atuin threads resume |
| controllo dell'interfaccia | Shell integration | the resume key binding at the shell prompt |

**Effects**

| kind | node | what |
| --- | --- | --- |
| comando a un dispositivo | Coding agents | the agent starts again on the chosen thread |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Shell integration | the resume key binding | attiva | crates/atuin/src/shell/atuin.zsh:290 | zle -N atuin-ai-resume _atuin_ai_resume |
| 2 | Shell integration | Thread picker | the current command line as the query | chiama | crates/atuin/src/shell/atuin.zsh:249 | atuin threads resume --shell-widget |
| 3 | Threads database | Thread picker | threads and their messages | legge | crates/atuin-ai/src/resume_tui/sidecar.rs:39 | AiSessionDatabase::open_read_only(path) |
| 4 | Thread picker | Coding agents | the agent's own resume command for the chosen thread | attiva | crates/atuin-ai/src/commands/resume.rs:810 | command.exec() |

### MCP tool call

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Coding agents, MCP server, History database, History service, Search service, Threads service, Octavo MCP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | MCP server | a tool call (atuin_history, atuin_output, atuin_output_search, atuin_threads_search, atuin_threads_list, atuin_threads_read) from an agent that started atuin mcp |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | MCP server | the history, output or thread text the agent asked for |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Coding agents | MCP server | a tool call over stdio | chiama | crates/atuin-ai/src/mcp.rs:395 | .serve(rmcp::transport::stdio()) |
| 2 | History database | MCP server | matching history entries for atuin_history | legge | crates/atuin-ai/src/tools/mod.rs:1145 | db.search(mode, search_mode.into() |
| 3 | MCP server | History service | request for a command's captured output | chiama | crates/atuin-ai/src/tools/output/get.rs:103 | client.get_command_output(history_id, ranges) |
| 4 | MCP server | Search service | search in captured output | chiama | crates/atuin-ai/src/tools/output/search.rs:72 | .search_command_output( |
| 5 | MCP server | Threads service | request for the list of threads | chiama | crates/atuin-ai/src/tools/session/mod.rs:45 | .list_sessions(&filter) |
| 6 | MCP server | Threads service | words to look for in threads | chiama | crates/atuin-ai/src/tools/session/search.rs:212 | .search_sessions(terms, &filter, limit) |
| 7 | MCP server | Threads service | request for the messages of a thread | chiama | crates/atuin-ai/src/tools/session/read.rs:692 | client.get_session(handle) |
| 8 | MCP server | Octavo MCP server | a call of one of the hosted thread tools, when teams.enabled is set | chiama | crates/atuin-ai/src/mcp.rs:140 | self.peer().await?.call_tool(request) |

### MCP tool list refresh

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico, operativo |
| nodes | MCP server, Octavo MCP server, Data directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | MCP server | every 30 minutes in the daemon, with teams.enabled and a hub session |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Data directory | octavo_mcp_tools.json, from which the next atuin mcp starts without waiting |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | MCP server | Octavo MCP server | request for the list of tools | chiama | crates/atuin-ai/src/mcp.rs:162 | octavo.list_all_tools() |
| 2 | MCP server | Data directory | the list of tools | scrive | crates/atuin-ai/src/mcp.rs:166 | serde_json::to_writer(&mut file, &tools) |

### Team history upload

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | History service, Atuin for Teams client, Upload queue, Atuin Sync |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | History service | History.EndHistory, with teams.enabled and a hub session |
| orario | Atuin for Teams client | the upload engine's pass over the queue, every five minutes or when woken |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Atuin Sync | the entry is in the user's account of Atuin for Teams |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | History service | Atuin for Teams client | the finished history entry | chiama | crates/atuin-daemon/src/history_journal.rs:499 | self.octavo.push_history(&history, history_record_id) |
| 2 | History service | Atuin for Teams client | history id of a captured output | chiama | crates/atuin-daemon/src/history_journal.rs:787 | self.octavo.push_output(id) |
| 3 | Atuin for Teams client | Atuin Sync | the entry, gRPC HubService.InsertHistory at api.atuin.sh | chiama | crates/atuin-octavo/src/hub.rs:295 | insert_history(request) |
| 4 | Atuin for Teams client | Upload queue | history id to retry, when the upload failed for a reason that may pass | scrive | crates/atuin-daemon/src/octavo/client/active/mod.rs:276 | self.queue.push_history(login.user_id(), id, record_id) |
| 5 | Atuin for Teams client | Atuin Sync | the captured output, with teams.upload_output, gRPC HubService.InsertHistoryOutput | chiama | crates/atuin-octavo/src/hub.rs:312 | insert_history_output(request) |

### Team thread upload

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Thread capture, Atuin for Teams client, Upload queue, Atuin Sync |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Thread capture | messages captured from an agent's session, with teams.enabled and a hub session |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Atuin Sync | the thread is in the user's account and, where the project says so, visible to the organisation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Thread capture | Atuin for Teams client | the captured messages | chiama | crates/atuin-daemon/src/session_capture/mod.rs:504 | self.octavo.queue_thread_messages(&new) |
| 2 | Atuin for Teams client | Upload queue | record ids waiting to be uploaded | scrive | crates/atuin-daemon/src/octavo/client/active/mod.rs:320 | self.queue.push_thread_messages( |
| 3 | Atuin for Teams client | Atuin Sync | thread messages, gRPC HubService.InsertThreadMessages | chiama | crates/atuin-octavo/src/hub.rs:339 | .insert_thread_messages(request) |
| 4 | Thread capture | Atuin for Teams client | the thread, to share with the organisations its .atuin.lua names | chiama | crates/atuin-daemon/src/session_capture/mod.rs:561 | self.octavo.consider_sharing( |
| 5 | Atuin for Teams client | Atuin Sync | thread and organisations, gRPC HubService.ShareThreadWithOrgs | chiama | crates/atuin-octavo/src/hub.rs:359 | share_thread_with_orgs(request) |

### Daemon start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Shell user, CLI, Service management, Daemon, Daemon socket |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI | atuin daemon start, or any command that needs the daemon with daemon.autostart |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Daemon socket | the daemon answers on its socket |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | CLI | a command that needs the daemon | attiva | crates/atuin/src/command/client.rs:188 | Daemon(daemon::Cmd) |
| 2 | CLI | Service management | request for a daemon of this build, started when daemon.autostart allows | chiama | crates/atuin/src/command/client/daemon.rs:120 | ActiveService::ready(settings) |
| 3 | Service management | Daemon | start of the daemon as a subprocess | attiva | crates/atuin-daemon/src/service/backend/subproc/mod.rs:81 | Command::new(exe) |
| 4 | CLI | Daemon | listener and databases | chiama | crates/atuin/src/command/client/daemon.rs:401 | atuin_daemon::boot(settings, listener, store, history_db) |
| 5 | Service management | Daemon socket | the socket to listen on | scrive | crates/atuin-daemon/src/service/address/unix/mod.rs:45 | UnixListener::bind(&self.0) |

### Daemon messages

| field | value |
| --- | --- |
| area | comunicazioni |
| types | tecnico |
| nodes | CLI, Daemon client, User messages service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User messages service | UserIo.ListenLogs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | CLI | what the daemon tells the user while it serves the request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI | Daemon client | a request whose messages to show | chiama | crates/atuin/src/command/client/daemon.rs:130 | service.with_logs( |
| 2 | Daemon client | User messages service | subscription to the messages of this request | chiama | crates/atuin-daemon/src/client.rs:687 | .listen_logs(requests) |

### Settings reload

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Config directory, Settings, Daemon, Thread capture |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Settings | config.toml is written while the daemon runs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Daemon | the new settings apply without a restart |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Config directory | Settings | changes of config.toml | legge | crates/atuin-client/src/settings/watcher.rs:128 | RecommendedWatcher::new( |
| 2 | Daemon | Settings | subscription to the new settings | chiama | crates/atuin-daemon/src/lib.rs:194 | global_settings_watcher() |
| 3 | Daemon | Thread capture | whether to capture threads | chiama | crates/atuin-daemon/src/lib.rs:204 | ai_session_capture.set_capture(new_settings.threads.capture) |

### First setup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shell user, Setup, Config directory, Encryption key, Shell, Agent session readers, Authentication client, History service, Threads service, Atuin for Teams client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Setup | atuin setup, also run by the installer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Config directory | config.toml with the choices |
| cambio di stato | Shell | the next shell records its commands |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Setup | what to turn on | attiva | crates/atuin/src/command/client.rs:92 | Setup(setup::Cmd) |
| 2 | Setup | Config directory | the chosen settings | scrive | crates/atuin/src/command/client/setup.rs:718 | tokio::fs::write(config_file, updated) |
| 3 | Setup | Encryption key | a new key, when the machine has none | scrive | crates/atuin/src/command/client/setup.rs:354 | Key::try_load_or_generate(&settings.key_path) |
| 4 | Setup | Shell | the atuin init line, in the startup files | scrive | crates/atuin/src/command/client/setup.rs:1237 | eval \"$(atuin init zsh)\" |
| 5 | Setup | Agent session readers | agents whose hooks to install | chiama | crates/atuin/src/command/client/setup.rs:741 | agent.install_hooks() |
| 6 | Setup | Authentication client | start of the hub's sign-in | chiama | crates/atuin/src/command/client/setup.rs:887 | HubAuthSession::start(&settings.hub_endpoint()) |
| 7 | Setup | History service | request to import the shell's history | chiama | crates/atuin/src/command/client/setup.rs:520 | client.import_history(shell |
| 8 | Setup | Threads service | request to import every agent's threads | chiama | crates/atuin/src/command/client/setup.rs:574 | client.import_sessions_in_background() |
| 9 | Setup | Atuin for Teams client | request to turn Atuin for Teams on | chiama | crates/atuin/src/command/client/setup.rs:408 | teams::enable( |

### Installation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shell user, Installer, GitHub, Setup |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Installer | the script of setup.atuin.sh, piped to a shell |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Setup | the program is installed and the setup starts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Installer | flags for the setup | attiva | install.sh:6 | Everything but --non-interactive is for `atuin setup` |
| 2 | Installer | GitHub | request for the installer of the latest release | chiama | install.sh:39 | releases/latest/download/atuin-installer.sh |
| 3 | Installer | Setup | the flags | attiva | install.sh:61 | "$ATUIN_BIN" setup "$@" |

### Program update

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Shell user, Self-update, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Self-update | atuin update, in a build of the installer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Self-update | the new version is installed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Self-update | version or channel | attiva | crates/atuin/src/command/client.rs:110 | Update(update::Cmd) |
| 2 | Self-update | GitHub | request for the newest version, with --check | chiama | crates/atuin/src/command/client/update.rs:82 | updater.query_new_version() |
| 3 | Self-update | GitHub | download and install of the new release | chiama | crates/atuin/src/command/client/update.rs:101 | updater.run() |

### Configuration change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shell user, Configuration commands, Config directory, Service management |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Configuration commands | atuin config set, enable or disable |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Config directory | the setting is in config.toml |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Configuration commands | setting and value | attiva | crates/atuin/src/command/client.rs:174 | Config(config::Cmd) |
| 2 | Configuration commands | Config directory | config.toml with the new value | scrive | crates/atuin/src/command/client/config.rs:229 | tokio::fs::write(&config_file, &updated) |
| 3 | Configuration commands | Service management | restart of the daemon, for a feature that needs it | chiama | crates/atuin/src/command/client/config.rs:364 | daemon::restart_cmd(&settings, false) |

### Store replacement on the server

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Shell user, Store commands, Sync API client, Record routes, Server database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Store commands | atuin store push --force |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Server database | the server holds this machine's records only |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Store commands | request to overwrite the server's store | attiva | crates/atuin/src/command/client/store.rs:53 | Push(push::Push) |
| 2 | Store commands | Sync API client | request to delete the remote store | chiama | crates/atuin/src/command/client/store/push.rs:62 | client.delete_store() |
| 3 | Sync API client | Record routes | the Authorization header | chiama | crates/atuin-client/src/api_client.rs:518 | append_path("api/v0/store") |
| 4 | Record routes | Server database | removal of the user's records | scrive | crates/atuin-server/src/handlers/v0/store.rs:21 | database.delete_store(&user) |
| 5 | Store commands | Sync API client | every local record to upload | chiama | crates/atuin/src/command/client/store/push.rs:127 | keyed.sync_remote(operations) |

### Store download

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Shell user, Store commands, Sync API client, Record routes, History database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Store commands | atuin store pull |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | History database | the records of the server, in the local databases |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Store commands | request to download the server's store | attiva | crates/atuin/src/command/client/store.rs:57 | Pull(pull::Pull) |
| 2 | Store commands | Sync API client | records to download | chiama | crates/atuin/src/command/client/store/pull.rs:120 | keyed.sync_remote(operations) |
| 3 | Sync API client | Record routes | request for a page of remote records | chiama | crates/atuin-client/src/api_client.rs:435 | append_path("api/v0/record/next") |
| 4 | Store commands | History database | history rows built from the records | scrive | crates/atuin/src/sync.rs:43 | history_store.build_all(db, downloaded) |

### Encryption key change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Shell user, Store commands, Record store, Encryption key |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Store commands | atuin store rekey |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Record store | the local store reads with the new key only |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Store commands | the new key, or none | attiva | crates/atuin/src/command/client/store.rs:40 | Rekey(rekey::Rekey) |
| 2 | Store commands | Record store | every record, encrypted with the new key | scrive | crates/atuin/src/command/client/store/rekey.rs:31 | store.re_encrypt(&current_key, &key) |
| 3 | Store commands | Encryption key | the new key | scrive | crates/atuin/src/command/client/store/rekey.rs:35 | key.overwrite_path(&settings.key_path) |

### Script creation

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Shell user, Scripts, History database, Record store, Scripts database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Scripts | atuin scripts new |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Scripts database | the script can be run by name, also on the other machines after a sync |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Scripts | name, text or number of past commands | attiva | crates/atuin/src/command/client/scripts.rs:579 | Self::handle_new_script( |
| 2 | History database | Scripts | the last commands | legge | crates/atuin/src/command/client/scripts.rs:243 | history_db.list(filters |
| 3 | Scripts | Record store | encrypted script record | scrive | crates/atuin-scripts/src/store.rs:51 | self.store.push(&record.encrypt(&self.encryption_key)) |
| 4 | Scripts | Scripts database | scripts built from the records | scrive | crates/atuin/src/command/client/scripts.rs:291 | script_store.build(&script_db) |

### Script run

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shell user, Scripts, Scripts database, Shell |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Scripts | atuin scripts run <name> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| comando a un dispositivo | Shell | the script runs with the terminal attached |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Scripts | script name and variables | attiva | crates/atuin/src/command/client/scripts.rs:112 | Run(Run) |
| 2 | Scripts database | Scripts | the script by name | legge | crates/atuin/src/command/client/scripts.rs:301 | script_db.get_by_name(&run.name) |
| 3 | Scripts | Shell | the script text, run by the interpreter of its shebang | attiva | crates/atuin-scripts/src/execution.rs:82 | tokio::process::Command::new(program) |

### Key-value write

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Shell user, Key-value store, Record store, Key-value database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Key-value store | atuin kv set |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Key-value database | the value, read back by atuin kv get |
| cambio di stato | Record store | a record for the next sync |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Key-value store | namespace, key and value | attiva | crates/atuin/src/command/client/kv.rs:96 | kv_store.set(namespace, key, &value) |
| 2 | Key-value store | Record store | encrypted key-value record | scrive | crates/atuin-kv/src/store.rs:106 | self.record_store.push(&record.encrypt(&self.encryption_key)) |
| 3 | Key-value store | Key-value database | current value of the key | scrive | crates/atuin-kv/src/store.rs:57 | self.kv_db.save(&kv) |

### Key-value read

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Shell user, Key-value store, Key-value database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Key-value store | atuin kv get |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Key-value store | the value on standard output |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Key-value store | namespace and key | attiva | crates/atuin/src/command/client/kv.rs:102 | kv_store.get(namespace, key) |
| 2 | Key-value database | Key-value store | current value of the key | legge | crates/atuin-kv/src/store.rs:63 | self.kv_db.load(namespace, key) |

### Dotfiles listing

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Shell user, Dotfiles, Record store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Dotfiles | atuin dotfiles alias list or var list |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Dotfiles | the aliases or variables older versions synced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shell user | Dotfiles | aliases or variables, and how to sort them | attiva | crates/atuin/src/command/client.rs:125 | Dotfiles(dotfiles::Cmd) |
| 2 | Record store | Dotfiles | the records of the aliases | legge | crates/atuin/src/command/client/dotfiles/alias.rs:52 | store.aliases() |
| 3 | Record store | Dotfiles | the records of the variables | legge | crates/atuin/src/command/client/dotfiles/var.rs:69 | store.vars() |

### Thread copies

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Thread, Record, Thread capture, Atuin Sync |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Thread capture | an agent writes to one of its session files |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Record | one encrypted copy per message, readable only with the user's key |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Thread capture | Thread | messages read from the agent's files | scrive | crates/atuin-daemon/src/session_capture/mod.rs:641 | self.sidecar.append_all( |
| 2 | Thread | Record | the messages, encrypted with the user's key | stessa informazione | crates/atuin-daemon/src/session_capture/mod.rs:517 | self.records.push_all(&new) |
| 3 | Record | Thread | the thread rebuilt on another machine | stessa informazione | crates/atuin-daemon/src/sync/engine/worker.rs:117 | recovery.project_synced(&store, &db) |
| 4 | Thread | Atuin Sync | the messages, for Atuin for Teams | stessa informazione | crates/atuin-octavo/src/hub.rs:339 | .insert_thread_messages(request) |

### History entry copies

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | History entry, Record, Server database, History commands |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | History commands | a command ends and its entry is saved |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Server database | one encrypted copy per record, readable only with the user's key |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | History commands | History entry | the command that ended | scrive | crates/atuin/src/command/client/history.rs:484 | db.update(&h) |
| 2 | History entry | Record | the entry, encrypted with the user's key | stessa informazione | crates/atuin/src/command/client/history.rs:485 | history_store.push(h) |
| 3 | Record | Server database | the record as the server stores it | stessa informazione | crates/atuin-server/src/db/mod.rs:202 | INSERT INTO store (id, client_id, host, idx, timestamp, |
| 4 | Record | History entry | the entry rebuilt on another machine | stessa informazione | crates/atuin/src/sync.rs:43 | history_store.build_all(db, downloaded) |

### Server user administration

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Server operator, Admin commands, Server database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Admin commands | atuin-server admin user create, set-password or delete |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Server database | the user created, changed or deleted, also when registration is closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server operator | Admin commands | username, e-mail and password | attiva | crates/atuin-server/src/bin/main.rs:33 | Admin(AdminCmd) |
| 2 | Admin commands | Server database | new user | scrive | crates/atuin-server/src/admin/user.rs:65 | db.add_user_with_session(&user |
| 3 | Admin commands | Server database | new password hash | scrive | crates/atuin-server/src/admin/user.rs:76 | db.update_user_password(&user) |
| 4 | Admin commands | Server database | deletion of a user | scrive | crates/atuin-server/src/admin/user.rs:87 | db.delete_user(&user) |

### Request metrics

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Sync server, Metrics endpoint, Prometheus |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Metrics endpoint | GET /metrics on the metrics listener |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Prometheus | counters and latency histograms of the HTTP requests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sync server | Metrics endpoint | method, path, status and latency of each request | scrive | crates/atuin-server/src/router.rs:168 | metrics::track_metrics |
| 2 | Prometheus | Metrics endpoint | scrape request | chiama | crates/atuin-server/src/lib.rs:97 | "/metrics" |

### Server start

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Server operator, Sync server, Server config directory, Server database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Sync server | atuin-server start, from a shell, the systemd unit or the container |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Sync server | the server listens on host:port, 127.0.0.1:8888 by default |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server operator | Sync server | host and port | attiva | crates/atuin-server/src/bin/main.rs:18 | Start { |
| 2 | Sync server | Server config directory | the example server.toml, when there is none | scrive | crates/atuin-server/src/settings.rs:84 | file.write_all(EXAMPLE_CONFIG.as_bytes()) |
| 3 | Sync server | Server database | connection and pending migrations | usa | crates/atuin-server/src/lib.rs:82 | connect(settings.db_settings.connect_url()?) |

### Server health check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Kubernetes, Status routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Status routes | GET /healthz, from the probes of the manifest or the HEALTHCHECK of the image |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Kubernetes | whether the server is alive |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Kubernetes | Status routes | startup and liveness probes | chiama | k8s/atuin.yaml:45 | path: /healthz |

### Development image publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Devcontainer image build, Development environment, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Devcontainer image build | a push to main that changes .devcontainer; on a pull request it builds without pushing |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | GitHub | ghcr.io holds the development image |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Devcontainer image build | a change to .devcontainer | attiva | .github/workflows/devcontainer.yaml:7 | '.devcontainer/**' |
| 2 | Devcontainer image build | Development environment | the devcontainer definition to build | usa | .github/workflows/devcontainer.yaml:46 | devcontainers/ci@v0.3 |
| 3 | Devcontainer image build | GitHub | the image, tagged latest and with the commit | trasferisce | .github/workflows/devcontainer.yaml:48 | imageName: ghcr.io/${{ env.REPO_OWNER }}/atuin-devcontainer |

### Nix lockfile update

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Nix lockfile update, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Nix lockfile update | cron 0 0 1 * *, or by hand |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | GitHub | a pull request labelled dependencies |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Nix lockfile update | GitHub | a pull request with the new flake.lock | scrive | .github/workflows/update-nix-deps.yml:17 | DeterminateSystems/update-flake-lock@v29 |

### Stable release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Release script, GitHub, crates.io |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Release script | scripts/release.sh, run by a maintainer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | GitHub | the tag that starts the release workflow |
| cambio di stato | crates.io | the crates of the version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Release script | the new version | attiva | scripts/release.sh:178 | New version |
| 2 | Release script | GitHub | the release pull request and, once merged, the version tag | scrive | scripts/release.sh:445 | git push --tags |
| 3 | Release script | crates.io | the crates of a stable version | trasferisce | scripts/release.sh:488 | cargo publish --no-verify |

### Continuous integration

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Buildkite, CI pipeline, Postgres, Cachix |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI pipeline | a push, a pull request or the nightly schedule |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Buildkite | the result of tests, checks and linters on the commit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Buildkite | CI pipeline | a build of the pushed commit | attiva | .buildkite/pipeline.yml:80 | Build tests (Linux) |
| 2 | CI pipeline | Postgres | a database container for the server's integration tests | usa | .buildkite/scripts/start-postgres.sh:10 | postgres:18-alpine |
| 3 | CI pipeline | Cachix | the Nix builds of the main branch | trasferisce | .buildkite/pipeline.yml:418 | cachix -- watch-exec atuin |
| 4 | CI pipeline | Buildkite | test results for Test Engine, from main builds | trasferisce | .buildkite/scripts/lib.sh:78 | BUILDKITE_TEST_ENGINE_UPLOAD_RESULTS=true |

### Release build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Release workflow, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Release workflow | a version tag is pushed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | GitHub | a GitHub release that the installer and atuin update download |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Release workflow | the version tag that was pushed | attiva | .github/workflows/release.yml:45 | '**[0-9]+.[0-9]+.[0-9]+*' |
| 2 | Release workflow | GitHub | archives and installers of every target, as a release | trasferisce | .github/workflows/release.yml:310 | gh release create |
| 3 | Release workflow | GitHub | a pull request to microsoft/winget-pkgs, for a stable version | scrive | .github/workflows/publish-winget.yml:61 | ./komac update Atuinsh.Atuin |

### Beta release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Beta release, GitHub, Release workflow |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Beta release | cron 0 15 and 0 16 UTC, Tuesday to Friday; only the run at 8am Pacific goes on |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Release workflow | a new beta version is built and published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Beta release | GitHub | the release pull request and, once merged, the version tag | scrive | .github/workflows/beta-release.yml:188 | git tag "v$NEW_VERSION" FETCH_HEAD |
| 2 | GitHub | Release workflow | the pushed tag | attiva | .github/workflows/release.yml:44 | tags: |

### Server image publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Server image build, Server deployment, Depot, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Server image build | a push to main or a version tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | GitHub | ghcr.io holds the image the Kubernetes manifest names |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Server image build | a push to main or a version tag | attiva | .github/workflows/docker.yaml:5 | branches: [main] |
| 2 | Server image build | Server deployment | the Dockerfile to build | usa | .github/workflows/docker.yaml:73 | file: ./Dockerfile |
| 3 | Server image build | Depot | the multi-platform build | chiama | .github/workflows/docker.yaml:69 | depot/build-push-action@v1 |
| 4 | Server image build | GitHub | the image, tagged with branch, commit or version | trasferisce | .github/workflows/docker.yaml:55 | images: ghcr.io/${{ env.REPO_OWNER }}/atuin |

### Documentation deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Docs deployment, Documentation site, Github Pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Docs deployment | a push to main or a version tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Github Pages | docs.atuin.sh shows the new version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Docs deployment | a push to main or a version tag | attiva | .github/workflows/docs-main.yml:7 | branches: [main] |
| 2 | Docs deployment | Documentation site | the pages to build | usa | .github/actions/docs-deploy-main/action.yml:9 | working-directory: docs |
| 3 | Docs deployment | Github Pages | the built site of this version | trasferisce | .github/actions/docs-deploy-main/action.yml:10 | uv run mike deploy --push |

### Demo rendering

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | CI pipeline, README demos, Cloudflare Pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI pipeline | the release commit lands on the main branch of the pipeline named mono |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Cloudflare Pages | the recordings the README links |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CI pipeline | README demos | the atuin built for the tests | chiama | .buildkite/pipeline.yml:143 | command: .buildkite/scripts/demos.sh |
| 2 | CI pipeline | Cloudflare Pages | the rendered recordings | trasferisce | .buildkite/scripts/demos-publish.sh:18 | pages deploy |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| cargo-workspace | . | Cargo.toml |
| cargo-crate | crates/atuin | crates/atuin/Cargo.toml |
| cargo-crate | crates/atuin-ai | crates/atuin-ai/Cargo.toml |
| cargo-crate | crates/atuin-client | crates/atuin-client/Cargo.toml |
| cargo-crate | crates/atuin-common | crates/atuin-common/Cargo.toml |
| cargo-crate | crates/atuin-daemon | crates/atuin-daemon/Cargo.toml |
| cargo-crate | crates/atuin-domain | crates/atuin-domain/Cargo.toml |
| cargo-crate | crates/atuin-dotfiles | crates/atuin-dotfiles/Cargo.toml |
| cargo-crate | crates/atuin-history | crates/atuin-history/Cargo.toml |
| cargo-crate | crates/atuin-kv | crates/atuin-kv/Cargo.toml |
| cargo-crate | crates/atuin-octavo | crates/atuin-octavo/Cargo.toml |
| cargo-crate | crates/atuin-pty-proxy | crates/atuin-pty-proxy/Cargo.toml |
| cargo-crate | crates/atuin-scripts | crates/atuin-scripts/Cargo.toml |
| cargo-crate | crates/atuin-server | crates/atuin-server/Cargo.toml |
| cargo-crate | vendor/axoasset | vendor/axoasset/Cargo.toml |
| python-package | docs | docs/pyproject.toml |

## 6. Modules

| name | kind | type | root | tool | manifest | lockfile | members | languages | toolchains | technologies | start | test | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | virtual workspace |  | . | cargo | Cargo.toml | Cargo.lock | crates/* | shell, nix, yaml, python | `[{"tool": "rust", "version": "1.98.0", "declared_in": "rust-toolchain.toml"}, {"tool": "rust", "version": "1.95.0 (rust-version of the workspace package)", "declared_in": "Cargo.toml"}, {"tool": "cargo-nextest", "version": "0.9.146", "declared_in": ".buildkite/scripts/toolchain.sh"}, {"tool": "cargo-dist", "version": "0.31.0", "declared_in": "dist-workspace.toml"}]` | cargo, cargo-nextest, cargo-dist, docker, nix, devenv, buildkite, github-actions, kubernetes, systemd, cargo-deny, vale, codespell, shellcheck, git-cliff, cachix, cloudflare-pages, depot |  | `{"command": "cargo nextest run --lib --bins --tests \"$@\"", "declared_in": "devenv.nix"}` | no | Virtual Cargo workspace root: the manifest of the thirteen crates, the CI pipelines, the container and Nix files. |
| atuin |  | tui | crates/atuin | cargo | crates/atuin/Cargo.toml | Cargo.lock |  | rust, shell, powershell, fish, nushell, xonsh | `[{"tool": "rust", "version": "1.98.0", "declared_in": "rust-toolchain.toml"}]` | clap, ratatui, crossterm, serde, tokio, tree-sitter, opentelemetry, i18n-embed, tracing, axoupdater, arboard, frizbee, toml_edit, rust-embed, clap-couture, wix, rstest, proptest | `{"command": "atuin <subcommand>", "declared_in": "crates/atuin/src/main.rs"}` | `{"command": "cargo nextest run -p atuin --test 'e2e_*'", "declared_in": "crates/atuin/tests/README.md"}` | yes | The atuin program: shell history with a Ratatui search interface, sync, daemon and AI subcommands. |
| atuin-ai |  | library | crates/atuin-ai | cargo | crates/atuin-ai/Cargo.toml | Cargo.lock |  | rust, sql, shell | `[{"tool": "rust", "version": "1.98.0", "declared_in": "rust-toolchain.toml"}]` | clap, ratatui, crossterm, eye_declare, rmcp, sqlx, sqlite, serde, reqwest, eventsource-stream, tree-sitter, pulldown-cmark, i18n-embed, tracing, tokio, rstest, proptest |  | `{"command": "cargo test", "declared_in": "crates/atuin-ai/Cargo.toml"}` | no | AI integration for the Atuin CLI: the inline assistant and the thread picker its subcommands open. |
| atuin-client |  | library | crates/atuin-client | cargo | crates/atuin-client/Cargo.toml | Cargo.lock |  | rust, sql, luau | `[{"tool": "rust", "version": "1.98.0", "declared_in": "rust-toolchain.toml"}]` | sqlx, rusqlite, sqlite, sql-builder, serde, clap, prost, reqwest, reqwest-middleware, tokio, config, mlua, rusty_paseto, rusty_paserk, zstd, rmp-serde, notify, i18n-embed, tracing, rstest, proptest, wiremock |  | `{"command": "cargo test", "declared_in": "crates/atuin-client/Cargo.toml"}` | no | Client library of Atuin: settings, the local history database, records and sync. |
| atuin-common |  | library | crates/atuin-common | cargo | crates/atuin-common/Cargo.toml | Cargo.lock |  | rust, typescript, python | `[{"tool": "rust", "version": "1.98.0", "declared_in": "rust-toolchain.toml"}]` | sqlx, sqlite, serde, prost, tokio, i18n-embed, tracing, notify, rusty_paseto, rusty_paserk, crypto_secretbox, zstd, rmp, schemars, rstest, proptest |  | `{"command": "cargo test", "declared_in": "crates/atuin-common/Cargo.toml"}` | no | Common library of Atuin: shared types, records, encryption and helpers. |
| atuin-daemon |  | library | crates/atuin-daemon | cargo | crates/atuin-daemon/Cargo.toml | Cargo.lock |  | rust, protobuf | `[{"tool": "rust", "version": "1.98.0", "declared_in": "rust-toolchain.toml"}]` | tonic, prost, grpc, protobuf, sqlx, sqlite, fjall, serde, tokio, reqwest, tower, hyper-util, frizbee, tracing, daemonix, listenfd, rstest, proptest |  | `{"command": "cargo nextest run -p atuin-daemon --test nightly --run-ignored all", "declared_in": ".buildkite/pipeline.yml"}` | no | The daemon crate of Atuin: the gRPC background service that atuin daemon start runs. |
| atuin-domain |  | library | crates/atuin-domain | cargo | crates/atuin-domain/Cargo.toml | Cargo.lock |  | rust | `[{"tool": "rust", "version": "1.98.0", "declared_in": "rust-toolchain.toml"}]` | axum, sqlx, serde, reqwest, reqwest-middleware, tokio, tower, rstest, proptest, wiremock |  | `{"command": "cargo test", "declared_in": "crates/atuin-domain/Cargo.toml"}` | no | Core domain and API types shared across Atuin's client, daemon and server. |
| atuin-dotfiles |  | library | crates/atuin-dotfiles | cargo | crates/atuin-dotfiles/Cargo.toml | Cargo.lock |  | rust | `[{"tool": "rust", "version": "1.98.0", "declared_in": "rust-toolchain.toml"}]` | serde, tokio, crypto_secretbox, rmp, tracing, rstest |  | `{"command": "cargo test", "declared_in": "crates/atuin-dotfiles/Cargo.toml"}` | no | The dotfiles crate of Atuin: synced shell aliases and variables. |
| atuin-history |  | library | crates/atuin-history | cargo | crates/atuin-history/Cargo.toml | Cargo.lock |  | rust | `[{"tool": "rust", "version": "1.98.0", "declared_in": "rust-toolchain.toml"}]` | serde, crossterm, rstest |  | `{"command": "cargo test", "declared_in": "crates/atuin-history/Cargo.toml"}` | no | The history crate of Atuin: statistics and sorting of the shell history. |
| atuin-kv |  | library | crates/atuin-kv | cargo | crates/atuin-kv/Cargo.toml | Cargo.lock |  | rust, sql | `[{"tool": "rust", "version": "1.98.0", "declared_in": "rust-toolchain.toml"}]` | sqlx, sqlite, tokio, rmp, i18n-embed, tracing, rstest |  | `{"command": "cargo test", "declared_in": "crates/atuin-kv/Cargo.toml"}` | no | The key-value store crate of Atuin. |
| atuin-octavo |  | library | crates/atuin-octavo | cargo | crates/atuin-octavo/Cargo.toml | Cargo.lock |  | rust, protobuf, sql | `[{"tool": "rust", "version": "1.98.0", "declared_in": "rust-toolchain.toml"}]` | tonic, prost, grpc, protobuf, sqlx, sqlite, tokio, hyper-tls, hyper-util, native-tls, tracing, rstest |  | `{"command": "cargo test", "declared_in": "crates/atuin-octavo/Cargo.toml"}` | no | Client for the Atuin hub's gRPC API. |
| atuin-pty-proxy |  | library | crates/atuin-pty-proxy | cargo | crates/atuin-pty-proxy/Cargo.toml | Cargo.lock |  | rust | `[{"tool": "rust", "version": "1.98.0", "declared_in": "rust-toolchain.toml"}]` | clap, portable-pty, crossterm, tokio, atuin-vt100, atuin-vte, i18n-embed, rstest, proptest |  | `{"command": "cargo test", "declared_in": "crates/atuin-pty-proxy/Cargo.toml"}` | no | A PTY proxy for Atuin, run by the atuin pty-proxy subcommand. |
| atuin-scripts |  | library | crates/atuin-scripts | cargo | crates/atuin-scripts/Cargo.toml | Cargo.lock |  | rust, sql | `[{"tool": "rust", "version": "1.98.0", "declared_in": "rust-toolchain.toml"}]` | minijinja, sqlx, sqlite, sql-builder, serde, tokio, rmp, i18n-embed, tracing, rstest |  | `{"command": "cargo test", "declared_in": "crates/atuin-scripts/Cargo.toml"}` | no | The scripts crate of Atuin: stored and templated shell scripts. |
| atuin-server |  | service | crates/atuin-server | cargo | crates/atuin-server/Cargo.toml | Cargo.lock |  | rust, sql | `[{"tool": "rust", "version": "1.98.0", "declared_in": "rust-toolchain.toml"}]` | axum, tower, tower-http, sqlx, postgresql, sqlite, mysql, serde, clap, argon2, reqwest, config, tracing, i18n-embed, metrics, metrics-exporter-prometheus, tokio, rstest, proptest | `{"command": "atuin-server start", "declared_in": "systemd/atuin-server.service", "port": 8888}` | `{"command": "cargo test", "declared_in": "crates/atuin-server/Cargo.toml"}` | yes | Axum sync server of Atuin, with the atuin-server binary and its administration commands. |
| axoasset | vendored crate, outside the workspace, patched in by the root manifest | library | vendor/axoasset | cargo | vendor/axoasset/Cargo.toml | vendor/axoasset/Cargo.lock |  | rust |  | reqwest, miette, serde, toml, toml_edit, tar, zip, zstd, flate2, xz2, wiremock |  | `{"command": "cargo test", "declared_in": "vendor/axoasset/Cargo.toml"}` | no | Vendored copy of the axoasset crate, patched in by the root manifest: reads, writes and copies local and remote assets. |
| atuin-cli-docs |  | docs | docs | uv | docs/pyproject.toml | docs/uv.lock |  | markdown, python, markup, css | `[{"tool": "python", "version": ">=3.11", "declared_in": "docs/pyproject.toml"}, {"tool": "python", "version": "3.12", "declared_in": ".github/actions/docs-setup/action.yml"}]` | mkdocs, mkdocs-material, mike, mkdocs-macros, uv, python | `{"command": "uv run mkdocs serve", "declared_in": "CONTRIBUTING.md"}` |  | no | Atuin CLI documentation, a MkDocs Material site. |

## 7. Edges between modules

| kind | from | to | at | optional | via |
| --- | --- | --- | --- | --- | --- |
| cargo | atuin | atuin-ai | crates/atuin/Cargo.toml:93 | yes |  |
| cargo | atuin | atuin-client | crates/atuin/Cargo.toml:97 | yes |  |
| cargo | atuin | atuin-common | crates/atuin/Cargo.toml:98 |  |  |
| cargo | atuin | atuin-daemon | crates/atuin/Cargo.toml:99 | yes |  |
| cargo | atuin | atuin-domain | crates/atuin/Cargo.toml:100 |  |  |
| cargo | atuin | atuin-dotfiles | crates/atuin/Cargo.toml:101 |  |  |
| cargo | atuin | atuin-history | crates/atuin/Cargo.toml:102 |  |  |
| cargo | atuin | atuin-kv | crates/atuin/Cargo.toml:104 |  |  |
| cargo | atuin | atuin-octavo | crates/atuin/Cargo.toml:105 | yes |  |
| cargo | atuin | atuin-pty-proxy | crates/atuin/Cargo.toml:106 | yes |  |
| cargo | atuin | atuin-scripts | crates/atuin/Cargo.toml:107 |  |  |
| cargo dev-dependency | atuin | atuin-server | crates/atuin/Cargo.toml:186 |  |  |
| cargo | atuin-ai | atuin-client | crates/atuin-ai/Cargo.toml:21 |  |  |
| cargo | atuin-ai | atuin-common | crates/atuin-ai/Cargo.toml:22 |  |  |
| cargo | atuin-ai | atuin-daemon | crates/atuin-ai/Cargo.toml:23 |  |  |
| cargo | atuin-ai | atuin-domain | crates/atuin-ai/Cargo.toml:24 |  |  |
| cargo | atuin-client | atuin-common | crates/atuin-client/Cargo.toml:29 |  |  |
| cargo | atuin-client | atuin-domain | crates/atuin-client/Cargo.toml:30 |  |  |
| cargo | atuin-daemon | atuin-client | crates/atuin-daemon/Cargo.toml:19 |  |  |
| cargo | atuin-daemon | atuin-common | crates/atuin-daemon/Cargo.toml:20 |  |  |
| cargo | atuin-daemon | atuin-domain | crates/atuin-daemon/Cargo.toml:21 |  |  |
| cargo | atuin-daemon | atuin-history | crates/atuin-daemon/Cargo.toml:22 |  |  |
| cargo | atuin-daemon | atuin-kv | crates/atuin-daemon/Cargo.toml:23 |  |  |
| cargo | atuin-daemon | atuin-octavo | crates/atuin-daemon/Cargo.toml:24 | yes |  |
| cargo | atuin-daemon | atuin-scripts | crates/atuin-daemon/Cargo.toml:25 |  |  |
| cargo | atuin-domain | atuin-common | crates/atuin-domain/Cargo.toml:15 |  |  |
| cargo | atuin-dotfiles | atuin-client | crates/atuin-dotfiles/Cargo.toml:15 |  |  |
| cargo | atuin-dotfiles | atuin-common | crates/atuin-dotfiles/Cargo.toml:16 |  |  |
| cargo | atuin-dotfiles | atuin-domain | crates/atuin-dotfiles/Cargo.toml:17 |  |  |
| cargo | atuin-history | atuin-client | crates/atuin-history/Cargo.toml:15 |  |  |
| cargo | atuin-kv | atuin-client | crates/atuin-kv/Cargo.toml:15 |  |  |
| cargo | atuin-kv | atuin-common | crates/atuin-kv/Cargo.toml:16 |  |  |
| cargo | atuin-kv | atuin-domain | crates/atuin-kv/Cargo.toml:17 |  |  |
| cargo | atuin-octavo | atuin-client | crates/atuin-octavo/Cargo.toml:16 |  |  |
| cargo | atuin-octavo | atuin-common | crates/atuin-octavo/Cargo.toml:17 |  |  |
| cargo | atuin-octavo | atuin-domain | crates/atuin-octavo/Cargo.toml:18 |  |  |
| cargo, Unix only | atuin-pty-proxy | atuin-client | crates/atuin-pty-proxy/Cargo.toml:19 |  |  |
| cargo, Unix only | atuin-pty-proxy | atuin-common | crates/atuin-pty-proxy/Cargo.toml:20 |  |  |
| cargo | atuin-scripts | atuin-client | crates/atuin-scripts/Cargo.toml:15 |  |  |
| cargo | atuin-scripts | atuin-common | crates/atuin-scripts/Cargo.toml:16 |  |  |
| cargo | atuin-scripts | atuin-domain | crates/atuin-scripts/Cargo.toml:17 |  |  |
| cargo | atuin-server | atuin-common | crates/atuin-server/Cargo.toml:33 |  |  |
| cargo | atuin-server | atuin-domain | crates/atuin-server/Cargo.toml:34 |  |  |
| cargo dev-dependency | atuin-server | atuin-client | crates/atuin-server/Cargo.toml:71 |  |  |
| http | atuin-client | atuin-server | crates/atuin-client/src/settings.rs:1674 |  | sync_address, api.atuin.sh by default: the edge holds when it names a server built from this repository |
| grpc | atuin | atuin-daemon | crates/atuin/src/command/client/daemon.rs:120 |  | Unix socket, or a TCP port on Windows |
| grpc | atuin-ai | atuin-daemon | crates/atuin-ai/src/tools/session/mod.rs:24 |  | Unix socket, or a TCP port on Windows |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | k8s/atuin.yaml, crates/atuin-server/Cargo.toml, .buildkite/scripts/start-postgres.sh, devenv.nix | postgresql | crates/atuin-server/src/db/postgres/mod.rs::Postgres |  |
|  | database | crates/atuin-client/Cargo.toml, crates/atuin-ai/Cargo.toml, crates/atuin-common/Cargo.toml, crates/atuin-server/Cargo.toml | sqlite | crates/atuin-client/src/database.rs::Sqlite, crates/atuin-client/src/record/sqlite_store.rs::SqliteStore, crates/atuin-client/src/meta.rs::MetaStore, crates/atuin-client/src/ai_session/database.rs::AiSessionDatabase, crates/atuin-ai/src/store.rs::AiSessionStore, crates/atuin-kv/src/database.rs::Database, crates/atuin-scripts/src/database.rs::Database, crates/atuin-octavo/src/queue/mod.rs::UploadQueue, crates/atuin-server/src/db/sqlite/mod.rs::Sqlite |  |
|  | database | crates/atuin-server/Cargo.toml, crates/atuin-server/server.toml | mysql | crates/atuin-server/src/db/mysql/mod.rs::MySql |  |
|  | servizio o API | crates/atuin-server/Cargo.toml | prometheus | crates/atuin-server/src/metrics.rs::setup_metrics_recorder |  |
|  | servizio o API | crates/atuin-client/src/settings.rs | atuin-sync | crates/atuin-client/src/api_client.rs::Client, crates/atuin-client/src/api_client.rs::latest_version, crates/atuin-octavo/src/hub.rs::HubClient | https://api.atuin.sh |
|  | servizio o API | crates/atuin-client/src/settings.rs | atuin-hub | crates/atuin-client/src/auth.rs::HubAuthClient, crates/atuin-client/src/hub.rs::HubAuthSession, crates/atuin-ai/src/stream.rs::create_chat_stream, crates/atuin-ai/src/models.rs::fetch_models, crates/atuin-ai/src/usage.rs::fetch_usage | https://hub.atuin.sh |
| Octavo MCP server | servizio o API | crates/atuin/src/command/client/mcp.rs |  | crates/atuin-ai/src/mcp.rs::Remote | https://mcp.atuin.sh |
|  | servizio o API | crates/atuin-server/src/settings.rs | discord | crates/atuin-server/src/handlers/user.rs::send_register_hook |  |
| Coding agents | servizio o API | crates/atuin-common/src/harnesstools |  | crates/atuin-daemon/src/session_capture/engine/mod.rs, crates/atuin-ai/src/mcp.rs, crates/atuin/src/command/client/hook.rs |  |
|  | altro | .buildkite/pipeline.yml | buildkite |  |  |
|  | servizio o API | .github/workflows | github.actions |  |  |
|  | servizio o API | .github/workflows/release.yml, .github/workflows/docker.yaml, install.sh, scripts/release.sh | github | crates/atuin/src/command/client/update.rs |  |
|  | servizio o API | .github/actions/docs-deploy-main/action.yml, docs/root-files/CNAME | github.pages |  |  |
|  | servizio o API | .buildkite/scripts/demos-publish.sh, .buildkite/pipeline.yml | cloudflare.pages |  |  |
|  | altro | depot.json, .github/workflows/docker.yaml, dist-workspace.toml | depot |  |  |
|  | altro | k8s/atuin.yaml, k8s/namespaces.yaml | kubernetes |  |  |
|  | altro | scripts/release.sh | crates-io |  |  |
| Cachix | servizio o API | .buildkite/pipeline.yml, .buildkite/scripts/lib.sh |  |  |  |

## 9. Entry points

### route

| module | method | path | handler | at | auth | listener |
| --- | --- | --- | --- | --- | --- | --- |
| atuin-server | GET | / | crates/atuin-server/src/handlers/mod.rs::index | crates/atuin-server/src/router.rs:124 |  |  |
| atuin-server | GET | /user/{username} | crates/atuin-server/src/handlers/user.rs::get | crates/atuin-server/src/router.rs:125 |  |  |
| atuin-server | DELETE | /account | crates/atuin-server/src/handlers/user.rs::delete | crates/atuin-server/src/router.rs:126 | Authorization: Token |  |
| atuin-server | PATCH | /account/password | crates/atuin-server/src/handlers/user.rs::change_password | crates/atuin-server/src/router.rs:127 | Authorization: Token |  |
| atuin-server | POST | /register | crates/atuin-server/src/handlers/user.rs::register | crates/atuin-server/src/router.rs:128 |  |  |
| atuin-server | POST | /login | crates/atuin-server/src/handlers/user.rs::login | crates/atuin-server/src/router.rs:129 |  |  |
| atuin-server | GET | /api/v0/me | crates/atuin-server/src/handlers/v0/me.rs::get | crates/atuin-server/src/router.rs:130 | Authorization: Token |  |
| atuin-server | POST | /api/v0/record | crates/atuin-server/src/handlers/v0/record.rs::post | crates/atuin-server/src/router.rs:131 | Authorization: Token |  |
| atuin-server | GET | /api/v0/record | crates/atuin-server/src/handlers/v0/record.rs::index | crates/atuin-server/src/router.rs:132 | Authorization: Token |  |
| atuin-server | GET | /api/v0/record/next | crates/atuin-server/src/handlers/v0/record.rs::next | crates/atuin-server/src/router.rs:133 | Authorization: Token |  |
| atuin-server | DELETE | /api/v0/store | crates/atuin-server/src/handlers/v0/store.rs::delete | crates/atuin-server/src/router.rs:134 | Authorization: Token |  |
| atuin-server | GET | /api/v0/capabilities | crates/atuin-domain/src/caps/axum.rs::get | crates/atuin-server/src/router.rs:138 |  |  |
| atuin-server | GET | /healthz | crates/atuin-server/src/handlers/health.rs::health_check | crates/atuin-server/src/router.rs:156 |  |  |
| atuin-server | GET | /metrics | crates/atuin-server/src/lib.rs::launch_metrics_server | crates/atuin-server/src/lib.rs:97 |  | its own, metrics.host:metrics.port, only with metrics.enable |

### rpc

| module | method | service | handler | at |
| --- | --- | --- | --- | --- |
| atuin-daemon | StartHistory | history.History | crates/atuin-daemon/src/grpc/history/mod.rs::Service.start_history | crates/atuin-daemon/proto/history.proto:245 |
| atuin-daemon | EndHistory | history.History | crates/atuin-daemon/src/grpc/history/mod.rs::Service.end_history | crates/atuin-daemon/proto/history.proto:247 |
| atuin-daemon | CancelHistory | history.History | crates/atuin-daemon/src/grpc/history/mod.rs::Service.cancel_history | crates/atuin-daemon/proto/history.proto:249 |
| atuin-daemon | DeleteHistory | history.History | crates/atuin-daemon/src/grpc/history/mod.rs::Service.delete_history | crates/atuin-daemon/proto/history.proto:260 |
| atuin-daemon | RebuildHistory | history.History | crates/atuin-daemon/src/grpc/history/mod.rs::Service.rebuild_history | crates/atuin-daemon/proto/history.proto:262 |
| atuin-daemon | CompactStore | history.History | crates/atuin-daemon/src/grpc/history/mod.rs::Service.compact_store | crates/atuin-daemon/proto/history.proto:264 |
| atuin-daemon | ImportHistory | history.History | crates/atuin-daemon/src/grpc/history/mod.rs::Service.import_history | crates/atuin-daemon/proto/history.proto:266 |
| atuin-daemon | TailHistory | history.History | crates/atuin-daemon/src/grpc/history/mod.rs::Service.tail_history | crates/atuin-daemon/proto/history.proto:268 |
| atuin-daemon | Status | history.History | crates/atuin-daemon/src/grpc/history/mod.rs::Service.status | crates/atuin-daemon/proto/history.proto:271 |
| atuin-daemon | Shutdown | history.History | crates/atuin-daemon/src/grpc/history/mod.rs::Service.shutdown | crates/atuin-daemon/proto/history.proto:274 |
| atuin-daemon | LoggedIn | history.History | crates/atuin-daemon/src/grpc/history/mod.rs::Service.logged_in | crates/atuin-daemon/proto/history.proto:277 |
| atuin-daemon | RegisterCommandOutput | history.History | crates/atuin-daemon/src/grpc/history/mod.rs::Service.register_command_output | crates/atuin-daemon/proto/history.proto:280 |
| atuin-daemon | GetCommandOutput | history.History | crates/atuin-daemon/src/grpc/history/mod.rs::Service.get_command_output | crates/atuin-daemon/proto/history.proto:288 |
| atuin-daemon | Search | search.Search | crates/atuin-daemon/src/components/search.rs::SearchGrpcService.search | crates/atuin-daemon/proto/search.proto:85 |
| atuin-daemon | PrepareIndex | search.Search | crates/atuin-daemon/src/components/search.rs::SearchGrpcService.prepare_index | crates/atuin-daemon/proto/search.proto:86 |
| atuin-daemon | RebuildIndex | search.Search | crates/atuin-daemon/src/components/search.rs::SearchGrpcService.rebuild_index | crates/atuin-daemon/proto/search.proto:87 |
| atuin-daemon | SearchCommandOutput | search.Search | crates/atuin-daemon/src/components/search.rs::SearchGrpcService.search_command_output | crates/atuin-daemon/proto/search.proto:92 |
| atuin-daemon | ListenLogs | userio.UserIo | crates/atuin-daemon/src/grpc/userio/mod.rs::Service.listen_logs | crates/atuin-daemon/proto/userio.proto:31 |
| atuin-daemon | ListSessions | ai.session.AiSession | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.list_sessions | crates/atuin-daemon/proto/ai/session.proto:182 |
| atuin-daemon | GetSession | ai.session.AiSession | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.get_session | crates/atuin-daemon/proto/ai/session.proto:187 |
| atuin-daemon | SearchSessions | ai.session.AiSession | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.search_sessions | crates/atuin-daemon/proto/ai/session.proto:192 |
| atuin-daemon | TailSessions | ai.session.AiSession | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.tail_sessions | crates/atuin-daemon/proto/ai/session.proto:195 |
| atuin-daemon | ImportSessions | ai.session.AiSession | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.import_sessions | crates/atuin-daemon/proto/ai/session.proto:199 |
| atuin-daemon | PushMessages | ai.session.AiSession | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.push_messages | crates/atuin-daemon/proto/ai/session.proto:205 |
| atuin-daemon | RebuildSessions | ai.session.AiSession | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.rebuild_sessions | crates/atuin-daemon/proto/ai/session.proto:212 |
| atuin-daemon | ProjectSynced | ai.session.AiSession | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.project_synced | crates/atuin-daemon/proto/ai/session.proto:218 |

### tool

| name | module | handler | at |
| --- | --- | --- | --- |
| atuin_history | atuin-ai | crates/atuin-ai/src/tools/mod.rs::AtuinHistoryToolCall | crates/atuin-ai/src/mcp.rs:496 |
| atuin_output | atuin-ai | crates/atuin-ai/src/tools/mod.rs::AtuinOutputToolCall | crates/atuin-ai/src/mcp.rs:509 |
| atuin_output_search | atuin-ai | crates/atuin-ai/src/tools/output/search.rs::AtuinOutputSearchToolCall | crates/atuin-ai/src/mcp.rs:520 |
| atuin_threads_search | atuin-ai | crates/atuin-ai/src/tools/session/search.rs::AtuinThreadsSearchToolCall | crates/atuin-ai/src/mcp.rs:531 |
| atuin_threads_list | atuin-ai | crates/atuin-ai/src/tools/session/list.rs::AtuinThreadsListToolCall | crates/atuin-ai/src/mcp.rs:545 |
| atuin_threads_read | atuin-ai | crates/atuin-ai/src/tools/session/read.rs::AtuinThreadsReadToolCall | crates/atuin-ai/src/mcp.rs:557 |

### command

| module | command | at | subcommands | feature | hidden |
| --- | --- | --- | --- | --- | --- |
| atuin | atuin search | crates/atuin/src/command/client.rs:67 |  |  |  |
| atuin | atuin output search | crates/atuin/src/command/client/output/mod.rs:14 |  |  |  |
| atuin | atuin stats | crates/atuin/src/command/client.rs:75 |  |  |  |
| atuin | atuin sync | crates/atuin/src/command/client/sync.rs:30 |  |  |  |
| atuin | atuin login | crates/atuin/src/command/client/sync.rs:37 |  |  |  |
| atuin | atuin logout | crates/atuin/src/command/client/sync.rs:41 |  |  |  |
| atuin | atuin register | crates/atuin/src/command/client/sync.rs:45 |  |  |  |
| atuin | atuin key | crates/atuin/src/command/client/sync.rs:49 |  |  |  |
| atuin | atuin status | crates/atuin/src/command/client/sync.rs:56 |  |  |  |
| atuin | atuin account | crates/atuin/src/command/client.rs:84 | login, register, logout, delete, change-password, link |  |  |
| atuin | atuin history | crates/atuin/src/command/client.rs:88 | start, end, tail, list, last, init-store, prune, dedup |  |  |
| atuin | atuin setup | crates/atuin/src/command/client.rs:92 |  |  |  |
| atuin | atuin init | crates/atuin/src/command/client.rs:96 | zsh, bash, fish, nu, xonsh, powershell |  |  |
| atuin | atuin import | crates/atuin/src/command/client.rs:101 | auto, zsh, zsh-hist-db, bash, replxx, resh, fish, nu, nu-hist-db, xonsh, xonsh-sqlite, powershell |  |  |
| atuin | atuin doctor | crates/atuin/src/command/client.rs:105 |  |  |  |
| atuin | atuin update | crates/atuin/src/command/client.rs:110 |  | self-update |  |
| atuin | atuin kv | crates/atuin/src/command/client.rs:115 | set, delete, get, list, rebuild |  |  |
| atuin | atuin store | crates/atuin/src/command/client.rs:120 | status, rebuild, rekey, compact, purge, verify, push, pull |  |  |
| atuin | atuin dotfiles | crates/atuin/src/command/client.rs:125 | alias, var |  |  |
| atuin | atuin scripts | crates/atuin/src/command/client.rs:130 | new, run, list, get, edit, delete |  |  |
| atuin | atuin hook | crates/atuin/src/command/client.rs:134 | install |  |  |
| atuin | atuin ai inline | crates/atuin-ai/src/commands.rs:34 |  |  |  |
| atuin | atuin threads | crates/atuin/src/command/client.rs:146 | list, show, search, tail, import, push, resume, enable |  |  |
| atuin | atuin resume | crates/atuin/src/command/client.rs:151 |  |  |  |
| atuin | atuin mcp | crates/atuin/src/command/client.rs:156 | install |  |  |
| atuin | atuin wrapped | crates/atuin/src/command/client.rs:159 |  |  |  |
| atuin | atuin default-config | crates/atuin/src/command/client.rs:169 |  |  |  |
| atuin | atuin config | crates/atuin/src/command/client.rs:174 | get, set, enable, disable, print, check, types |  |  |
| atuin | atuin workspace | crates/atuin/src/command/client.rs:179 |  |  |  |
| atuin | atuin info | crates/atuin/src/command/client.rs:183 |  |  |  |
| atuin | atuin daemon | crates/atuin/src/command/client.rs:188 | start, status, stop, restart |  |  |
| atuin | atuin __internal | crates/atuin/src/command/client.rs:199 | prepare-search-index, pty-proxy-active |  | yes |
| atuin | atuin trick-or-treat | crates/atuin/src/command/client.rs:165 |  |  | yes |
| atuin | atuin pty-proxy | crates/atuin/src/command/mod.rs:44 |  |  |  |
| atuin | atuin uuid | crates/atuin/src/command/mod.rs:48 |  |  | yes |
| atuin | atuin contributors | crates/atuin/src/command/mod.rs:52 |  |  |  |
| atuin | atuin gen-completions | crates/atuin/src/command/mod.rs:56 |  |  |  |
| atuin | atuin <external> | crates/atuin/src/command/mod.rs:59 |  |  |  |
| atuin-server | atuin-server start | crates/atuin-server/src/bin/main.rs:18 |  |  |  |
| atuin-server | atuin-server default-config | crates/atuin-server/src/bin/main.rs:29 |  |  |  |
| atuin-server | atuin-server admin user | crates/atuin-server/src/bin/main.rs:33 | create, set-password, delete |  |  |

### page

| module | title | rendered_by | at | surface | command | template |
| --- | --- | --- | --- | --- | --- | --- |
| atuin | Search | crates/atuin/src/command/client/search/interactive.rs::history | crates/atuin/src/command/client/search/interactive.rs:54 | terminal | atuin search -i |  |
| atuin | Inspect | crates/atuin/src/command/client/search/inspector.rs::draw | crates/atuin/src/command/client/search/interactive.rs:1199 | terminal | atuin search -i, second tab |  |
| atuin | Setup | crates/atuin/src/command/client/setup/view.rs::run | crates/atuin/src/command/client/setup.rs:129 | terminal | atuin setup |  |
| atuin-ai | Inline assistant | crates/atuin-ai/src/commands/inline.rs::run_inline_tui | crates/atuin-ai/src/commands/inline.rs:370 | terminal | atuin ai inline |  |
| atuin-ai | Thread picker | crates/atuin-ai/src/resume_tui/mod.rs | crates/atuin-ai/src/resume_tui/mod.rs:862 | terminal | atuin resume |  |
| atuin-cli-docs | Atuin Docs |  | docs/mkdocs.yml:1 | web |  | docs/overrides |

### hook

| module | what | shell | at |
| --- | --- | --- | --- |
| atuin | preexec, precmd and zshaddhistory | zsh | crates/atuin/src/shell/atuin.zsh:280 |
| atuin | precmd_functions and preexec_functions, through bash-preexec or ble.sh | bash | crates/atuin/src/shell/atuin.bash:489 |
| atuin | events fish_preexec and fish_postexec | fish | crates/atuin/src/shell/atuin.fish:50 |
| atuin | hooks pre_execution and pre_prompt | nushell | crates/atuin/src/shell/atuin.nu:160 |
| atuin | events on_precommand and on_postcommand | xonsh | crates/atuin/src/shell/atuin.xsh:13 |
| atuin | PSConsoleHostReadLine of PSReadLine | powershell | crates/atuin/src/shell/atuin.ps1:59 |

### main

| module | symbol | how |
| --- | --- | --- |
| atuin | crates/atuin/src/main.rs::main | binary atuin |
| atuin-server | crates/atuin-server/src/bin/main.rs::main | binary atuin-server |
| atuin-daemon | crates/atuin-daemon/src/lib.rs::boot | the daemon, run by atuin daemon start |
| atuin-pty-proxy | crates/atuin-pty-proxy/src/lib.rs::PtyProxy | run by atuin pty-proxy, Unix only |

### scheduled

| module | what | symbol | at | every | runs_in |
| --- | --- | --- | --- | --- | --- |
| atuin-daemon | sync of the record store | crates/atuin-daemon/src/sync/engine/worker.rs::Worker.run | crates/atuin-daemon/src/sync/engine/worker.rs:197 | daemon.sync_frequency seconds, 300 by default; 10 seconds while signed out |  |
| atuin-daemon | eviction of captured outputs past the disk budget | crates/atuin-daemon/src/output_capture/engine/gc.rs::Gc.spawn | crates/atuin-daemon/src/output_capture/engine/gc.rs:34 | 1 minute |  |
| atuin-daemon | reconciliation of the output blobs with their index | crates/atuin-daemon/src/output_capture/engine/reconciler.rs | crates/atuin-daemon/src/output_capture/engine/reconciler.rs:25 | 15 minutes |  |
| atuin-daemon | refresh of the frecency of the search index | crates/atuin-daemon/src/components/search.rs::SearchComponent.rebuild_frecency | crates/atuin-daemon/src/components/search.rs:195 | 60 seconds |  |
| atuin-daemon | pass of the Atuin for Teams uploads over the queue | crates/atuin-daemon/src/octavo/client/active/engine.rs::send_forever | crates/atuin-daemon/src/octavo/client/active/engine.rs:290 | 5 minutes, or when woken |  |
| atuin | list of the tools of the hosted MCP server, into the cache | crates/atuin/src/command/client/mcp.rs::keep_octavo_tools_cached | crates/atuin/src/command/client/mcp.rs:93 | 30 minutes, in the daemon process |  |
|  | Beta Release workflow |  | .github/workflows/beta-release.yml:19 | cron 0 15 and 0 16 UTC, Tuesday to Friday; one of the two goes on | Github Actions |
|  | Update Nix Deps workflow |  | .github/workflows/update-nix-deps.yml:5 | cron 0 0 1 * * | Github Actions |
|  | nightly tests and installer tests |  | .buildkite/pipeline.yml:373 | the schedule is set in Buildkite, not in the repository | Buildkite |

### event

| module | what | at | runs_in |
| --- | --- | --- | --- |
| atuin-daemon | a coding agent writes to one of its session files | crates/atuin-daemon/src/session_capture/engine/mod.rs:62 |  |
| atuin-daemon | config.toml changes | crates/atuin-daemon/src/lib.rs:194 |  |
| atuin-daemon | SIGTERM or SIGINT: the daemon shuts down | crates/atuin-daemon/src/lib.rs:246 |  |
| atuin-server | SIGTERM or SIGINT: the server shuts down | crates/atuin-server/src/lib.rs:32 |  |
|  | Buildkite pipeline, on the builds of the pipeline settings | .buildkite/pipeline.yml:78 | Buildkite |
|  | Release, on a version tag or a pull request (plan only) | .github/workflows/release.yml:45 | Github Actions |
|  | build-docker, on a push to main, a version tag or by hand | .github/workflows/docker.yaml:5 | Github Actions |
|  | build-devcontainer, on a change to .devcontainer | .github/workflows/devcontainer.yaml:7 | Github Actions |
|  | Deploy main docs, on a push to main that changes docs | .github/workflows/docs-main.yml:7 | Github Actions |
|  | Deploy release docs, on a version tag | .github/workflows/docs-release.yml:6 | Github Actions |
|  | Publish to WinGet, called by Release for a stable version | .github/workflows/publish-winget.yml:14 | Github Actions |

### test

| module | at | runner | drives | only |
| --- | --- | --- | --- | --- |
| atuin | crates/atuin/tests/e2e_fresh_install.rs | cargo nextest |  |  |
| atuin | crates/atuin/tests/e2e_pty.rs | cargo nextest | the search interface, in a pseudo-terminal |  |
| atuin | crates/atuin/tests/e2e_ai_resume_picker.rs | cargo nextest | the thread picker, in a pseudo-terminal |  |
| atuin | crates/atuin/tests/e2e_ai_sessions.rs | cargo nextest |  |  |
| atuin | crates/atuin/tests/e2e_capture.rs | cargo nextest |  |  |
| atuin | crates/atuin/tests/e2e_daemon.rs | cargo nextest |  |  |
| atuin | crates/atuin/tests/e2e_pty_proxy_foreground.rs | cargo nextest |  |  |
| atuin | crates/atuin/tests/e2e_pty_proxy_init.rs | cargo nextest |  |  |
| atuin | crates/atuin/tests/e2e_pty_proxy_stdin.rs | cargo nextest |  |  |
| atuin | crates/atuin/tests/e2e_sync.rs | cargo nextest |  |  |
| atuin | crates/atuin/tests/e2e_workspace.rs | cargo nextest |  |  |
| atuin | crates/atuin/tests/pty_proxy_active.rs | cargo nextest |  |  |
| atuin-common | crates/atuin-common/tests/backoff.rs | cargo nextest |  |  |
| atuin-daemon | crates/atuin-daemon/tests/adversarial.rs | cargo nextest |  |  |
| atuin-daemon | crates/atuin-daemon/tests/concurrency.rs | cargo nextest |  |  |
| atuin-daemon | crates/atuin-daemon/tests/history_delete.rs | cargo nextest |  |  |
| atuin-daemon | crates/atuin-daemon/tests/history_rebuild.rs | cargo nextest |  |  |
| atuin-daemon | crates/atuin-daemon/tests/index_reload_race.rs | cargo nextest |  |  |
| atuin-daemon | crates/atuin-daemon/tests/journal_model.rs | cargo nextest |  |  |
| atuin-daemon | crates/atuin-daemon/tests/lifecycle.rs | cargo nextest |  |  |
| atuin-daemon | crates/atuin-daemon/tests/nightly.rs | cargo nextest |  | ignored unless the nightly step asks |
| atuin-daemon | crates/atuin-daemon/tests/saboteur.rs | cargo nextest |  |  |
| atuin-daemon | crates/atuin-daemon/tests/scale.rs | cargo nextest |  |  |
| atuin-daemon | crates/atuin-daemon/tests/search.rs | cargo nextest |  |  |
| atuin-daemon | crates/atuin-daemon/tests/search_output.rs | cargo nextest |  |  |
| atuin-server | crates/atuin-server/tests/db_password_file.rs | cargo nextest |  |  |
| atuin-server | crates/atuin-server/tests/db_story.rs | cargo nextest |  |  |
| atuin-server | crates/atuin-server/tests/sync.rs | cargo nextest |  |  |
| atuin-server | crates/atuin-server/tests/users.rs | cargo nextest |  |  |

## 10. Routes and their callers

| module | method | path | from | caller | handler | address | through | built_at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| atuin-server | GET | /user/{username} | atuin-client | crates/atuin-client/src/api_client.rs:159 | crates/atuin-server/src/handlers/user.rs::get | sync_address | atuin register |  |
| atuin-server | POST | /register | atuin-client | crates/atuin-client/src/api_client.rs:166 | crates/atuin-server/src/handlers/user.rs::register | sync_address | atuin register |  |
| atuin-server | POST | /login | atuin-client | crates/atuin-client/src/api_client.rs:189 | crates/atuin-server/src/handlers/user.rs::login | sync_address | atuin login |  |
| atuin-server | PATCH | /account/password | atuin-client | crates/atuin-client/src/auth.rs:212 | crates/atuin-server/src/handlers/user.rs::change_password | sync_address | atuin account change-password |  |
| atuin-server | PATCH | /account/password | atuin-client | crates/atuin-client/src/api_client.rs:682 | crates/atuin-server/src/handlers/user.rs::change_password | sync_address | tests of atuin-server only |  |
| atuin-server | DELETE | /account | atuin-client | crates/atuin-client/src/auth.rs:244 | crates/atuin-server/src/handlers/user.rs::delete | sync_address | atuin account delete |  |
| atuin-server | GET | /api/v0/me | atuin-client | crates/atuin-client/src/api_client.rs:504 | crates/atuin-server/src/handlers/v0/me.rs::get | sync_address | atuin status |  |
| atuin-server | DELETE | /api/v0/store | atuin-client | crates/atuin-client/src/api_client.rs:520 | crates/atuin-server/src/handlers/v0/store.rs::delete | sync_address | atuin store push --force |  |
| atuin-server | POST | /api/v0/record | atuin-client | crates/atuin-client/src/api_client.rs:533 | crates/atuin-server/src/handlers/v0/record.rs::post | sync_address | atuin sync, atuin history end, atuin store push, daemon sync worker |  |
| atuin-server | GET | /api/v0/record | atuin-client | crates/atuin-client/src/api_client.rs:658 | crates/atuin-server/src/handlers/v0/record.rs::index | sync_address | atuin sync, atuin history end, atuin store push and pull, atuin setup, atuin login, daemon sync worker |  |
| atuin-server | GET | /api/v0/record/next | atuin-client | crates/atuin-client/src/api_client.rs:440 | crates/atuin-server/src/handlers/v0/record.rs::next | sync_address | atuin sync, atuin history end, atuin store pull, daemon sync worker |  |
| atuin-server | GET | /api/v0/capabilities | atuin-domain | crates/atuin-domain/src/caps/client.rs:192 | crates/atuin-domain/src/caps/axum.rs::get | sync_address |  | crates/atuin-client/src/api_client.rs:311 |
| atuin-server | GET | / | . | demos/rigs/threads.sh:76 | crates/atuin-server/src/handlers/mod.rs::index | http://127.0.0.1:$sync_port, the server the demo starts |  |  |
| atuin-server | GET | /healthz | . | Dockerfile:46 | crates/atuin-server/src/handlers/health.rs::health_check | http://localhost:${ATUIN_PORT:-8888} |  |  |
| atuin-server | GET | /healthz | . | k8s/atuin.yaml:45 | crates/atuin-server/src/handlers/health.rs::health_check | startup probe, port 8888 |  |  |
| atuin-server | GET | /healthz | . | k8s/atuin.yaml:51 | crates/atuin-server/src/handlers/health.rs::health_check | liveness probe, port 8888 |  |  |
| atuin-daemon | gRPC | /history.History/StartHistory | atuin | crates/atuin/src/command/client/daemon.rs:159 | crates/atuin-daemon/src/grpc/history/mod.rs::Service.start_history |  |  |  |
| atuin-daemon | gRPC | /history.History/EndHistory | atuin | crates/atuin/src/command/client/daemon.rs:173 | crates/atuin-daemon/src/grpc/history/mod.rs::Service.end_history |  |  |  |
| atuin-daemon | gRPC | /history.History/CancelHistory | atuin | crates/atuin/src/command/client/daemon.rs:179 | crates/atuin-daemon/src/grpc/history/mod.rs::Service.cancel_history |  |  |  |
| atuin-daemon | gRPC | /history.History/DeleteHistory | atuin | crates/atuin/src/command/client/daemon.rs:184 | crates/atuin-daemon/src/grpc/history/mod.rs::Service.delete_history |  |  |  |
| atuin-daemon | gRPC | /history.History/RebuildHistory | atuin | crates/atuin/src/command/client/daemon.rs:189 | crates/atuin-daemon/src/grpc/history/mod.rs::Service.rebuild_history |  |  |  |
| atuin-daemon | gRPC | /history.History/CompactStore | atuin | crates/atuin/src/command/client/daemon.rs:263 | crates/atuin-daemon/src/grpc/history/mod.rs::Service.compact_store |  |  |  |
| atuin-daemon | gRPC | /history.History/ImportHistory | atuin | crates/atuin/src/command/client/setup.rs:520 | crates/atuin-daemon/src/grpc/history/mod.rs::Service.import_history |  |  |  |
| atuin-daemon | gRPC | /history.History/TailHistory | atuin | crates/atuin/src/command/client/history.rs:973 | crates/atuin-daemon/src/grpc/history/mod.rs::Service.tail_history |  |  |  |
| atuin-daemon | gRPC | /history.History/Status | atuin | crates/atuin/src/command/client/daemon.rs:286 | crates/atuin-daemon/src/grpc/history/mod.rs::Service.status |  |  |  |
| atuin-daemon | gRPC | /history.History/Status | atuin-daemon | crates/atuin-daemon/src/service/connection.rs:49 | crates/atuin-daemon/src/grpc/history/mod.rs::Service.status |  |  |  |
| atuin-daemon | gRPC | /history.History/Shutdown | atuin-daemon | crates/atuin-daemon/src/service/connection.rs:119 | crates/atuin-daemon/src/grpc/history/mod.rs::Service.shutdown |  |  |  |
| atuin-daemon | gRPC | /history.History/LoggedIn | atuin | crates/atuin/src/command/client/account/login.rs:331 | crates/atuin-daemon/src/grpc/history/mod.rs::Service.logged_in |  |  |  |
| atuin-daemon | gRPC | /history.History/RegisterCommandOutput | atuin | crates/atuin/src/command/mod.rs:177 | crates/atuin-daemon/src/grpc/history/mod.rs::Service.register_command_output |  |  |  |
| atuin-daemon | gRPC | /history.History/GetCommandOutput | atuin | crates/atuin/src/command/client/search/inspector/output.rs:85 | crates/atuin-daemon/src/grpc/history/mod.rs::Service.get_command_output |  |  |  |
| atuin-daemon | gRPC | /history.History/GetCommandOutput | atuin-ai | crates/atuin-ai/src/tools/output/get.rs:103 | crates/atuin-daemon/src/grpc/history/mod.rs::Service.get_command_output |  |  |  |
| atuin-daemon | gRPC | /search.Search/Search | atuin | crates/atuin/src/command/client/search/engines/daemon.rs:173 | crates/atuin-daemon/src/components/search.rs::SearchGrpcService.search |  |  |  |
| atuin-daemon | gRPC | /search.Search/PrepareIndex | atuin | crates/atuin/src/command/client/search/engines/daemon.rs:141 | crates/atuin-daemon/src/components/search.rs::SearchGrpcService.prepare_index |  |  |  |
| atuin-daemon | gRPC | /search.Search/RebuildIndex | atuin | crates/atuin/src/command/client/daemon.rs:255 | crates/atuin-daemon/src/components/search.rs::SearchGrpcService.rebuild_index |  |  |  |
| atuin-daemon | gRPC | /search.Search/SearchCommandOutput | atuin | crates/atuin/src/command/client/output/search/mod.rs:165 | crates/atuin-daemon/src/components/search.rs::SearchGrpcService.search_command_output |  |  |  |
| atuin-daemon | gRPC | /search.Search/SearchCommandOutput | atuin-ai | crates/atuin-ai/src/tools/output/search.rs:72 | crates/atuin-daemon/src/components/search.rs::SearchGrpcService.search_command_output |  |  |  |
| atuin-daemon | gRPC | /userio.UserIo/ListenLogs | atuin-daemon | crates/atuin-daemon/src/client.rs:687 | crates/atuin-daemon/src/grpc/userio/mod.rs::Service.listen_logs |  |  |  |
| atuin-daemon | gRPC | /ai.session.AiSession/ListSessions | atuin-ai | crates/atuin-ai/src/tools/session/mod.rs:45 | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.list_sessions |  |  |  |
| atuin-daemon | gRPC | /ai.session.AiSession/ListSessions | atuin-ai | crates/atuin-ai/src/commands/session.rs:562 | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.list_sessions |  |  |  |
| atuin-daemon | gRPC | /ai.session.AiSession/ListSessions | atuin-ai | crates/atuin-ai/src/commands/session.rs:757 | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.list_sessions |  |  |  |
| atuin-daemon | gRPC | /ai.session.AiSession/ListSessions | atuin-ai | crates/atuin-ai/src/resume_tui/rebuild.rs:68 | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.list_sessions |  |  |  |
| atuin-daemon | gRPC | /ai.session.AiSession/GetSession | atuin-ai | crates/atuin-ai/src/tools/session/read.rs:692 | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.get_session |  |  |  |
| atuin-daemon | gRPC | /ai.session.AiSession/SearchSessions | atuin-ai | crates/atuin-ai/src/commands/session.rs:377 | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.search_sessions |  |  |  |
| atuin-daemon | gRPC | /ai.session.AiSession/SearchSessions | atuin-ai | crates/atuin-ai/src/tools/session/search.rs:212 | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.search_sessions |  |  |  |
| atuin-daemon | gRPC | /ai.session.AiSession/TailSessions | atuin-ai | crates/atuin-ai/src/commands/session.rs:434 | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.tail_sessions |  |  |  |
| atuin-daemon | gRPC | /ai.session.AiSession/ImportSessions | atuin-ai | crates/atuin-ai/src/commands/session.rs:586 | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.import_sessions |  |  |  |
| atuin-daemon | gRPC | /ai.session.AiSession/ImportSessions | atuin | crates/atuin/src/command/client/setup.rs:574 | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.import_sessions |  |  |  |
| atuin-daemon | gRPC | /ai.session.AiSession/ImportSessions | atuin | crates/atuin/src/command/client/setup.rs:577 | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.import_sessions |  |  |  |
| atuin-daemon | gRPC | /ai.session.AiSession/PushMessages | atuin-ai | crates/atuin-ai/src/commands/session.rs:1190 | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.push_messages |  |  |  |
| atuin-daemon | gRPC | /ai.session.AiSession/RebuildSessions | atuin | crates/atuin/src/command/client/daemon.rs:199 | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.rebuild_sessions |  |  |  |
| atuin-daemon | gRPC | /ai.session.AiSession/ProjectSynced | atuin | crates/atuin/src/command/client/daemon.rs:232 | crates/atuin-daemon/src/grpc/ai/session/mod.rs::Service.project_synced |  |  |  |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| atuin-sync | GET / at the fixed default address, for the latest version | crates/atuin-client/src/api_client.rs:208 |
| atuin-sync | POST /api/v0/packfiles, offered by no route of this repository | crates/atuin-client/src/api_client.rs:577 |
| atuin-sync | POST /api/v0/packfiles/{id}/confirm | crates/atuin-client/src/api_client.rs:595 |
| atuin-sync | PUT of a packfile to the presigned address the server answered | crates/atuin-client/src/api_client.rs:610 |
| atuin-sync | GET /api/v0/packfiles/{id}, for a presigned download address | crates/atuin-client/src/api_client.rs:624 |
| atuin-sync | GET of a packfile at the presigned address | crates/atuin-client/src/api_client.rs:637 |
| atuin-hub | POST /api/v0/login | crates/atuin-client/src/auth.rs:311 |
| atuin-hub | POST /api/v0/register | crates/atuin-client/src/auth.rs:356 |
| atuin-hub | PATCH /api/v0/account/password | crates/atuin-client/src/auth.rs:413 |
| atuin-hub | DELETE /api/v0/account | crates/atuin-client/src/auth.rs:478 |
| atuin-hub | POST /api/v0/account/link | crates/atuin-client/src/hub.rs:337 |
| atuin-hub | POST /auth/cli/code | crates/atuin-client/src/hub.rs:382 |
| atuin-hub | POST /auth/cli/verify, polled until the sign-in is confirmed | crates/atuin-client/src/hub.rs:407 |
| atuin-hub | opens /auth/cli in the browser | crates/atuin-client/src/hub.rs:191 |
| atuin-hub | POST /api/cli/chat, answered as a server-sent event stream; the address is ai.endpoint, the hub by default | crates/atuin-ai/src/stream.rs:147 |
| atuin-hub | GET /api/cli/models | crates/atuin-ai/src/models.rs:38 |
| atuin-hub | GET /api/cli/usage | crates/atuin-ai/src/usage.rs:97 |
| Octavo MCP server | tools/call over streamable HTTP, when teams.enabled is set | crates/atuin-ai/src/mcp.rs:140 |
| Octavo MCP server | tools/list over streamable HTTP | crates/atuin-ai/src/mcp.rs:162 |
| atuin-sync | gRPC HubService.InsertHistory | crates/atuin-octavo/src/hub.rs:295 |
| atuin-sync | gRPC HubService.InsertHistoryOutput | crates/atuin-octavo/src/hub.rs:312 |
| atuin-sync | gRPC HubService.DeleteHistory | crates/atuin-octavo/src/hub.rs:328 |
| atuin-sync | gRPC HubService.InsertThreadMessages | crates/atuin-octavo/src/hub.rs:339 |
| atuin-sync | gRPC HubService.ShareThreadWithOrgs | crates/atuin-octavo/src/hub.rs:359 |
| atuin-sync | gRPC HubService.CloseThreadToOrgs | crates/atuin-octavo/src/hub.rs:382 |
| atuin-sync | gRPC HubService.WhoAmI | crates/atuin-octavo/src/hub.rs:426 |
| discord | POST of one message to register_webhook_url, after a registration | crates/atuin-server/src/handlers/user.rs:34 |
| github | query of the newest release, through axoupdater | crates/atuin/src/command/client/update.rs:82 |
| github | download and run of the installer, through axoupdater | crates/atuin/src/command/client/update.rs:101 |
| Coding agents | exec of the agent's resume command | crates/atuin-ai/src/commands/resume.rs:810 |
| github | GET of the latest release's installer | install.sh:39 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| server database/users | SQL table, one schema per engine | crates/atuin-server/src/db/postgres/migrations/20210425153757_create_users.sql:1, crates/atuin-server/src/db/sqlite/migrations/20240621110730_create-users.sql:1, crates/atuin-server/src/db/mysql/migrations/20240621110730_create-users.sql:1 | entità | crates/atuin-server/src/db/mod.rs::add_user_with_session, crates/atuin-server/src/db/mod.rs::update_user_password, crates/atuin-server/src/db/mod.rs::delete_user | crates/atuin-server/src/db/mod.rs::get_user, crates/atuin-server/src/db/mod.rs::get_session_user | `{"writes": ["crates/atuin-server/src/handlers/user.rs::register", "crates/atuin-server/src/handlers/user.rs::change_password", "crates/atuin-server/src/handlers/user.rs::delete", "crates/atuin-server/src/admin/user.rs::create", "crates/atuin-server/src/admin/user.rs::set_password", "crates/atuin-server/src/admin/user.rs::delete"], "reads": ["crates/atuin-server/src/handlers/user.rs::login", "crates/atuin-server/src/handlers/user.rs::get", "crates/atuin-server/src/router.rs::UserAuth"]}` |
| server database/sessions | SQL table, one schema per engine | crates/atuin-server/src/db/postgres/migrations/20210425153800_create_sessions.sql:2, crates/atuin-server/src/db/sqlite/migrations/20240108124831_create-sessions.sql:1, crates/atuin-server/src/db/mysql/migrations/20240108124831_create-sessions.sql:1 | entità | crates/atuin-server/src/db/mod.rs::add_user_with_session, crates/atuin-server/src/db/mod.rs::delete_user | crates/atuin-server/src/db/mod.rs::get_user_session, crates/atuin-server/src/db/mod.rs::get_session_user | `{"writes": ["crates/atuin-server/src/handlers/user.rs::register", "crates/atuin-server/src/handlers/user.rs::delete", "crates/atuin-server/src/admin/user.rs::create"], "reads": ["crates/atuin-server/src/handlers/user.rs::login", "crates/atuin-server/src/router.rs::UserAuth"]}` |
| server database/store | SQL table of encrypted records, one schema per engine | crates/atuin-server/src/db/postgres/migrations/20231202170508_create-store.sql:2, crates/atuin-server/src/db/sqlite/migrations/20231203124112_create-store.sql:1, crates/atuin-server/src/db/mysql/migrations/20231203124112_create-store.sql:1 | entità | crates/atuin-server/src/db/mod.rs::add_records, crates/atuin-server/src/db/mod.rs::delete_store, crates/atuin-server/src/db/mod.rs::delete_user | crates/atuin-server/src/db/mod.rs::next_records, crates/atuin-server/src/db/mod.rs::status | `{"writes": ["crates/atuin-server/src/handlers/v0/record.rs::post", "crates/atuin-server/src/handlers/v0/store.rs::delete"], "reads": ["crates/atuin-server/src/handlers/v0/record.rs::next", "crates/atuin-server/src/handlers/v0/record.rs::index"]}` |
| server database/history | SQL table of the old protocol; only its deletion with the user is left | crates/atuin-server/src/db/postgres/migrations/20210425153745_create_history.sql:1, crates/atuin-server/src/db/sqlite/migrations/20240108124830_create-history.sql:1, crates/atuin-server/src/db/mysql/migrations/20240108124830_create-history.sql:1 | entità | crates/atuin-server/src/db/mod.rs::delete_user |  |  |
| history.db/history | SQLite table | crates/atuin-client/migrations/20210422143411_create_history.sql:2 | entità | crates/atuin-client/src/database.rs::save, crates/atuin-client/src/database.rs::save_bulk, crates/atuin-client/src/database.rs::update, crates/atuin-client/src/database.rs::delete, crates/atuin-client/src/database.rs::delete_rows | crates/atuin-client/src/database.rs::load, crates/atuin-client/src/database.rs::list, crates/atuin-client/src/database.rs::range, crates/atuin-client/src/database.rs::search, crates/atuin-client/src/database.rs::query_history, crates/atuin-client/src/database.rs::stats, crates/atuin-client/src/database.rs::get_dups, crates/atuin-client/src/database.rs::all_paged | `{"writes": ["crates/atuin/src/command/client/history.rs::handle_start", "crates/atuin/src/command/client/history.rs::handle_end", "crates/atuin/src/command/client/import.rs::HistoryImporter", "crates/atuin/src/sync.rs::build", "crates/atuin-daemon/src/history_journal.rs::finish", "crates/atuin-daemon/src/history_journal.rs::delete", "crates/atuin-daemon/src/sync/engine/worker.rs::build_downloaded_records"], "reads": ["crates/atuin/src/command/client/search/engines/db.rs", "crates/atuin/src/command/client/search/engines/daemon.rs::hydrate_from_db", "crates/atuin/src/command/client/stats.rs", "crates/atuin/src/command/client/wrapped.rs", "crates/atuin/src/command/client/history.rs::handle_list", "crates/atuin-ai/src/tools/mod.rs::AtuinHistoryToolCall", "crates/atuin-daemon/src/components/search.rs::populate_index", "crates/atuin-daemon/src/octavo/client/active/engine.rs::send_history_page"]}` |
| records.db/store | SQLite table, append-only log of encrypted records per host and tag | crates/atuin-client/record-migrations/20231127090831_create-store.sql:2 | entità | crates/atuin-client/src/record/sqlite_store.rs::push, crates/atuin-client/src/record/sqlite_store.rs::push_batch, crates/atuin-client/src/record/sqlite_store.rs::re_encrypt, crates/atuin-client/src/record/sqlite_store.rs::purge, crates/atuin-client/src/record/sqlite_store.rs::compact, crates/atuin-client/src/record/sqlite_store.rs::delete_all | crates/atuin-client/src/record/sqlite_store.rs::status, crates/atuin-client/src/record/sqlite_store.rs::next, crates/atuin-client/src/record/sqlite_store.rs::all_tagged, crates/atuin-client/src/record/sqlite_store.rs::last, crates/atuin-client/src/record/sqlite_store.rs::verify | `{"writes": ["crates/atuin/src/command/client/history.rs::handle_end", "crates/atuin-daemon/src/history_journal.rs::finish", "crates/atuin-daemon/src/history_journal.rs::delete", "crates/atuin-daemon/src/session_capture/mod.rs::append_locked", "crates/atuin-kv/src/store.rs::push_record", "crates/atuin-scripts/src/store.rs::push_record", "crates/atuin-client/src/record/sync/mod.rs"], "reads": ["crates/atuin-client/src/record/sync/mod.rs::diff", "crates/atuin-kv/src/store.rs::build", "crates/atuin-scripts/src/store.rs::build", "crates/atuin-dotfiles/src/store.rs::aliases"]}` |
| meta.db/meta | SQLite key-value table: host id, session tokens, sync and version times | crates/atuin-client/meta-migrations/20260203030924_create_meta.sql:1 | entità | crates/atuin-client/src/meta.rs::set, crates/atuin-client/src/meta.rs::save_session, crates/atuin-client/src/meta.rs::delete_session, crates/atuin-client/src/meta.rs::save_hub_session, crates/atuin-client/src/meta.rs::delete_hub_session, crates/atuin-client/src/meta.rs::save_hub_user_id | crates/atuin-client/src/meta.rs::host_id, crates/atuin-client/src/meta.rs::session_token, crates/atuin-client/src/meta.rs::hub_session_token, crates/atuin-client/src/meta.rs::last_sync, crates/atuin-client/src/meta.rs::latest_version | `{"writes": ["crates/atuin/src/command/client/account/login.rs", "crates/atuin/src/command/client/account/register.rs", "crates/atuin-client/src/hub.rs::save_session", "crates/atuin-client/src/logout.rs::logout", "crates/atuin/src/command/client/account/delete.rs"], "reads": ["crates/atuin-client/src/settings.rs::resolve_sync_auth", "crates/atuin-client/src/hub.rs::get_session_token", "crates/atuin-octavo/src/hub.rs::known_user"]}` |
| threads.db/sessions | SQLite table, projection of the record store | crates/atuin-client/src/ai_session/migrations/0001_init.sql:4 | entità | crates/atuin-client/src/ai_session/database.rs::append_all, crates/atuin-client/src/ai_session/database.rs::forget_host | crates/atuin-client/src/ai_session/database.rs::list_sessions, crates/atuin-client/src/ai_session/database.rs::get_session, crates/atuin-client/src/ai_session/database.rs::search | `{"writes": ["crates/atuin-daemon/src/session_capture/mod.rs::project_and_broadcast", "crates/atuin-daemon/src/session_capture/mod.rs::project_synced"], "reads": ["crates/atuin-daemon/src/grpc/ai/session/mod.rs::list_sessions", "crates/atuin-ai/src/resume_tui/sidecar.rs::SidecarSource"]}` |
| threads.db/messages | SQLite table with a full-text index, projection of the record store | crates/atuin-client/src/ai_session/migrations/0001_init.sql:81, crates/atuin-client/src/ai_session/migrations/0001_init.sql:177 | entità | crates/atuin-client/src/ai_session/database.rs::append_all | crates/atuin-client/src/ai_session/database.rs::messages, crates/atuin-client/src/ai_session/database.rs::search | `{"writes": ["crates/atuin-daemon/src/session_capture/mod.rs::project_and_broadcast"], "reads": ["crates/atuin-daemon/src/grpc/ai/session/mod.rs::get_session", "crates/atuin-daemon/src/grpc/ai/session/mod.rs::search_sessions", "crates/atuin-ai/src/resume_tui/sidecar.rs::SidecarSource"]}` |
| ai_sessions.db/sessions | SQLite table of the inline assistant's conversations | crates/atuin-ai/migrations/20260413000000_create_ai_sessions.sql:1 | entità | crates/atuin-ai/src/store.rs::create_session, crates/atuin-ai/src/store.rs::update_server_session_id, crates/atuin-ai/src/store.rs::archive_session | crates/atuin-ai/src/store.rs::get_session, crates/atuin-ai/src/store.rs::find_resumable_session |  |
| ai_sessions.db/session_events | SQLite table | crates/atuin-ai/migrations/20260413000000_create_ai_sessions.sql:17 | entità | crates/atuin-ai/src/store.rs::append_event | crates/atuin-ai/src/store.rs::load_events | `{"writes": ["crates/atuin-ai/src/tui/persist.rs::spawn_persist_worker"]}` |
| ai_sessions.db/session_metadata | SQLite table | crates/atuin-ai/migrations/20260417000000_add_session_metadata.sql:1 | entità | crates/atuin-ai/src/store.rs::set_metadata | crates/atuin-ai/src/store.rs::get_metadata |  |
| ai_sessions.db/usage | SQLite table, cache of the usage the hub answers | crates/atuin-ai/migrations/20260707000000_create_ai_usage.sql:4 | entità | crates/atuin-ai/src/store.rs::set_usage | crates/atuin-ai/src/store.rs::get_usage |  |
| scripts.db/scripts | SQLite table, built from the record store | crates/atuin-scripts/migrations/20250326160051_create_scripts.up.sql:2 | entità | crates/atuin-scripts/src/database.rs::save, crates/atuin-scripts/src/database.rs::update, crates/atuin-scripts/src/database.rs::delete, crates/atuin-scripts/src/database.rs::replay | crates/atuin-scripts/src/database.rs::get_by_name, crates/atuin-scripts/src/database.rs::list | `{"writes": ["crates/atuin-scripts/src/store.rs::build"], "reads": ["crates/atuin/src/command/client/scripts.rs::handle_run", "crates/atuin/src/command/client/scripts.rs::handle_list", "crates/atuin/src/command/client/scripts.rs::handle_get"]}` |
| scripts.db/script_tags | SQLite table | crates/atuin-scripts/migrations/20250326160051_create_scripts.up.sql:11 | entità | crates/atuin-scripts/src/database.rs::save | crates/atuin-scripts/src/database.rs::list |  |
| kv.db/kv | SQLite table, built from the record store | crates/atuin-kv/migrations/20250501160746_create_kv_db.up.sql:2 | entità | crates/atuin-kv/src/database.rs::save, crates/atuin-kv/src/database.rs::delete | crates/atuin-kv/src/database.rs::load, crates/atuin-kv/src/database.rs::list | `{"writes": ["crates/atuin-kv/src/store.rs::set", "crates/atuin-kv/src/store.rs::delete", "crates/atuin-kv/src/store.rs::build"], "reads": ["crates/atuin-kv/src/store.rs::get", "crates/atuin-kv/src/store.rs::list"]}` |
| octavo.db/history_uploads | SQLite table, entries whose upload failed for a reason that may pass | crates/atuin-octavo/migrations/0003_queue_owners.sql:2 | coda | crates/atuin-octavo/src/queue/mod.rs::push_history, crates/atuin-octavo/src/queue/mod.rs::push_many_history, crates/atuin-octavo/src/queue/mod.rs::remove_history | crates/atuin-octavo/src/queue/mod.rs::pending_history | `{"writes": ["crates/atuin-daemon/src/octavo/client/active/mod.rs::upload_or_queue", "crates/atuin/src/command/client/setup/teams.rs::turn_on"], "reads": ["crates/atuin-daemon/src/octavo/client/active/engine.rs::send_history"]}` |
| octavo.db/history_deletions | SQLite table | crates/atuin-octavo/migrations/0003_queue_owners.sql:10 | coda | crates/atuin-octavo/src/queue/mod.rs::push_deletions, crates/atuin-octavo/src/queue/mod.rs::remove_deletion | crates/atuin-octavo/src/queue/mod.rs::pending_deletions | `{"writes": ["crates/atuin/src/command/client/history.rs::queue_octavo_deletions"], "reads": ["crates/atuin-daemon/src/octavo/client/active/engine.rs::delete_pending"]}` |
| octavo.db/output_uploads | SQLite table | crates/atuin-octavo/migrations/0004_output_uploads.sql:1 | coda | crates/atuin-octavo/src/queue/mod.rs::push_output, crates/atuin-octavo/src/queue/mod.rs::remove_output | crates/atuin-octavo/src/queue/mod.rs::pending_outputs | `{"reads": ["crates/atuin-daemon/src/octavo/client/active/engine.rs::send_outputs"]}` |
| octavo.db/thread_message_uploads | SQLite table | crates/atuin-octavo/migrations/0005_thread_uploads.sql:1 | coda | crates/atuin-octavo/src/queue/mod.rs::push_thread_messages, crates/atuin-octavo/src/queue/mod.rs::remove_thread_messages | crates/atuin-octavo/src/queue/mod.rs::pending_thread_messages | `{"reads": ["crates/atuin-daemon/src/octavo/client/active/engine.rs::send_threads"]}` |
| octavo.db/thread_backfills | SQLite table | crates/atuin-octavo/migrations/0005_thread_uploads.sql:15 | coda | crates/atuin-octavo/src/queue/mod.rs::request_thread_backfill, crates/atuin-octavo/src/queue/mod.rs::advance_thread_backfill | crates/atuin-octavo/src/queue/mod.rs::thread_backfills |  |
| octavo.db/octavo_off | SQLite table, accounts with the service off | crates/atuin-octavo/migrations/0006_octavo_off.sql:3 | entità | crates/atuin-octavo/src/queue/mod.rs::mark_off, crates/atuin-octavo/src/queue/mod.rs::clear_off | crates/atuin-octavo/src/queue/mod.rs::is_off |  |
| octavo.db/thread_org_shares | SQLite table, threads to share with organisations or to close to them | crates/atuin-octavo/migrations/0007_thread_org_shares.sql:4 | coda | crates/atuin-octavo/src/queue/shares.rs::push_shares, crates/atuin-octavo/src/queue/shares.rs::narrow_shares | crates/atuin-octavo/src/queue/shares.rs::pending_opens, crates/atuin-octavo/src/queue/shares.rs::pending_closes |  |
| octavo.db/thread_dirs | SQLite table | crates/atuin-octavo/migrations/0008_thread_org_closes.sql:16 | entità | crates/atuin-octavo/src/queue/shares.rs::record_dir, crates/atuin-octavo/src/queue/shares.rs::refresh_dir | crates/atuin-octavo/src/queue/shares.rs::dirs, crates/atuin-octavo/src/queue/shares.rs::knows_dir |  |
| output-capture | folder of a fjall key-value store of blobs with a SQLite full-text index | crates/atuin-client/src/settings.rs:1287, crates/atuin-daemon/src/output_capture/persistence/index/schema/v2.rs:28 | database | crates/atuin-daemon/src/output_capture/engine/mod.rs::capture, crates/atuin-daemon/src/output_capture/engine/mod.rs::remove, crates/atuin-daemon/src/output_capture/engine/gc.rs::Gc | crates/atuin-daemon/src/output_capture/engine/mod.rs::get, crates/atuin-daemon/src/components/search.rs::search_command_output |  |
| data directory/key | file with the encryption key | crates/atuin-client/src/settings.rs:1599 | filesystem | crates/atuin-common/src/encryption/paseto_v4.rs::try_write_path, crates/atuin-common/src/encryption/paseto_v4.rs::overwrite_path, crates/atuin-common/src/encryption/paseto_v4.rs::try_load_or_generate | crates/atuin-common/src/encryption/paseto_v4.rs::try_load_from_path | `{"writes": ["crates/atuin/src/command/client/account/login.rs::store_key", "crates/atuin/src/command/client/account/register.rs", "crates/atuin/src/command/client/store/rekey.rs"]}` |
| data directory/atuin-daemon.pid | pidfile of the daemon | crates/atuin-client/src/settings.rs:1601 | filesystem | crates/atuin-daemon/src/service/claim.rs | crates/atuin-daemon/src/service/mod.rs, crates/atuin-daemon/src/service/pidfile.rs |  |
| data directory/octavo_mcp_tools.json | cache of the hosted MCP tools | crates/atuin-ai/src/mcp.rs:108 | filesystem | crates/atuin-ai/src/mcp.rs::list | crates/atuin-ai/src/mcp.rs::Remote |  |
| config directory/config.toml | configuration of the client | crates/atuin-client/src/settings.rs:1790 | filesystem | crates/atuin-client/src/settings.rs::build_config, crates/atuin/src/command/client/config.rs, crates/atuin/src/command/client/setup.rs::update_config_file | crates/atuin-client/src/settings.rs::build_config, crates/atuin-client/src/settings/watcher.rs |  |
| server config directory/server.toml | configuration of the server | crates/atuin-server/src/settings.rs:79 | filesystem | crates/atuin-server/src/settings.rs::new | crates/atuin-server/src/settings.rs::load |  |
| temporary directory/atuin-hook-<id> | file with the history id an agent's hook opened | crates/atuin/src/command/client/hook.rs:60 | filesystem | crates/atuin/src/command/client/hook.rs::handle | crates/atuin/src/command/client/hook.rs::take_history_id |  |

## 13. Configuration

| kind | declared_in | key | reads | value |
| --- | --- | --- | --- | --- |
|  | crates/atuin-client/src/settings.rs:1773 | ATUIN_* (client settings) | crates/atuin-client/src/settings.rs::environment |  |
|  | crates/atuin-server/src/settings.rs:93 | ATUIN_* (server settings) | crates/atuin-server/src/settings.rs::load |  |
| setting | crates/atuin-client/src/settings.rs:1674 | sync_address | crates/atuin-client/src/auth.rs::auth_client, crates/atuin-client/src/api_client.rs::caps_client |  |
| literal constant, not an environment key | crates/atuin-client/src/settings.rs:63 | DEFAULT_SYNC_URL | crates/atuin-client/src/api_client.rs::latest_version, crates/atuin-octavo/src/hub.rs:145 | https://api.atuin.sh |
| literal constant, not an environment key | crates/atuin-client/src/settings.rs:67 | DEFAULT_HUB_URL | crates/atuin-client/src/settings.rs::hub_endpoint, crates/atuin-ai/src/commands/inline.rs:53, crates/atuin/src/command/client/mcp.rs:56 | https://hub.atuin.sh |
| setting, false by default | crates/atuin-client/src/settings.rs:1726 | daemon.enabled | crates/atuin/src/command/client/history.rs:550, crates/atuin/src/command/client/history.rs:576, crates/atuin/src/command/client/sync.rs:161 |  |
| setting, false by default | crates/atuin-client/src/settings.rs:1727 | daemon.autostart | crates/atuin-daemon/src/service/mod.rs:122 |  |
| setting, 300 seconds by default | crates/atuin-client/src/settings.rs:1725 | daemon.sync_frequency | crates/atuin-daemon/src/sync/engine/worker.rs:170 |  |
| setting, 8889 by default, used on Windows | crates/atuin-client/src/settings.rs:1729 | daemon.tcp_port | crates/atuin-daemon/src/service/address/windows.rs |  |
| setting, true by default | crates/atuin-client/src/settings.rs:1671 | auto_sync | crates/atuin-daemon/src/sync/engine/worker.rs:177 |  |
| setting, false by default | crates/atuin-client/src/settings.rs:1947 | threads.capture | crates/atuin-daemon/src/lib.rs:153, crates/atuin-ai/src/commands/session.rs:209 |  |
| setting, false by default | crates/atuin-client/src/settings.rs:1951 | teams.enabled | crates/atuin-daemon/src/octavo/client/active/mod.rs:85, crates/atuin/src/command/client/mcp.rs:53 |  |
|  | devenv.nix:188 | ATUIN_HOME | crates/atuin-common/src/dirs.rs:67 |  |
|  | Dockerfile:41, systemd/atuin-server.service:12, devenv.nix:192 | ATUIN_CONFIG_DIR | crates/atuin-common/src/dirs.rs:151 |  |
|  | k8s/atuin.yaml:20, .buildkite/pipeline.yml:107, devenv.nix:198 | ATUIN_DB_URI | crates/atuin-server/src/settings.rs::load, crates/atuin-server/tests/common/mod.rs:20, crates/atuin-server/tests/db_password_file.rs:10 |  |
|  | k8s/atuin.yaml:26 | ATUIN_HOST | crates/atuin-server/src/settings.rs::load |  |
|  | k8s/atuin.yaml:28 | ATUIN_PORT | crates/atuin-server/src/settings.rs::load, Dockerfile:46 |  |
|  | k8s/atuin.yaml:30 | ATUIN_OPEN_REGISTRATION | crates/atuin-server/src/settings.rs::load |  |
|  | Dockerfile:40 | RUST_LOG | crates/atuin-server/src/bin/main.rs:44 |  |
|  | crates/atuin/src/command/client/account.rs:24 | ATUIN_PASSWORD | crates/atuin/src/command/client/account.rs:50 |  |
|  |  | ATUIN_GITHUB_TOKEN | crates/atuin/src/command/client/update.rs:29 |  |
|  |  | ATUIN_LOG | crates/atuin/src/logs/mod.rs:62 |  |
|  |  | ATUIN_OTEL | crates/atuin/src/logs/otel/enabled.rs:39 |  |
|  | crates/atuin/src/shell/atuin.zsh:31 | ATUIN_SESSION | crates/atuin-client/src/database.rs:79, crates/atuin-client/src/history.rs:448 |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | shell | note | in_daodan | needs | also_in | before | targets | ports | from_docs | configured_in | runner | scope | env | evidence | port | port_in | interactive | surface | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | . |  |  | . | source, .buildkite/scripts/toolchain.sh | ci | dichiarato | .buildkite/pipeline.yml:48 | source .buildkite/scripts/toolchain.sh | Installs the pinned Rust toolchain and the tools a step names. | yes | The step's variables RUST_TOOLCHAIN, RUST_COMPONENTS, CARGO_TOOLS, APT_PACKAGES and BREW_PACKAGES choose what it installs. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  | .buildkite/scripts/toolchain.sh | . | apt_install, libssl-dev, pkg-config, ${APT_PACKAGES:-} | ci | dichiarato | .buildkite/scripts/toolchain.sh:38 | apt_install libssl-dev pkg-config | Installs the OpenSSL headers the crates link on Linux. | yes |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  | .buildkite/scripts/toolchain.sh | . | rustup, toolchain, install, $channel, --profile, minimal | ci | dichiarato | .buildkite/scripts/toolchain.sh:73 | rustup toolchain install "$channel" --profile minimal | Installs the toolchain of rust-toolchain.toml. | yes |  | not measured | `{"files": [{"name": "rust-toolchain.toml", "at": ".buildkite/scripts/toolchain.sh:72"}]}` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | cargo, fetch, --locked | ci | dichiarato | .buildkite/pipeline.yml:223 | cargo fetch --locked | Downloads every dependency of Cargo.lock. |  |  | not measured |  | .buildkite/pipeline.yml:241, .buildkite/scripts/windows.sh:16 | `[{"root": ".", "argv": ["source", ".buildkite/scripts/toolchain.sh"], "declared_in": ".buildkite/pipeline.yml:48"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  | devenv.nix | . | cargo, fetch, --locked | project | dichiarato | devenv.nix:257 | cargo fetch --locked | The same download, in the devenv script ci-check. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | .buildkite/scripts/start-postgres.sh | ci | dichiarato | .buildkite/pipeline.yml:113 | .buildkite/scripts/start-postgres.sh | Starts PostgreSQL for the server's integration tests. |  |  | not measured | `{"tools": [{"name": "docker", "at": ".buildkite/scripts/start-postgres.sh:7"}]}` |  |  | atuin-server |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  | .buildkite/scripts/start-postgres.sh | . | docker, run, -d, --name, postgres, -e, POSTGRES_USER=atuin, -e, POSTGRES_PASSWORD=$POSTGRES_PASSWORD, -e, POSTGRES_DB=atuin, -p, 127.0.0.1:5432:5432, postgres:18-alpine | ci | dichiarato | .buildkite/scripts/start-postgres.sh:7 | docker run -d --name postgres | The PostgreSQL container of the CI tests. |  | The script writes the password in the command; it is replaced here by its variable (gap secret_in_source). | not measured | `{"tools": [{"name": "docker", "at": ".buildkite/scripts/start-postgres.sh:7"}], "env": [{"name": "POSTGRES_PASSWORD", "at": ".buildkite/scripts/start-postgres.sh:8"}]}` |  |  | atuin-server | `[{"service": "postgres", "port": 5432, "port_in": ".buildkite/scripts/start-postgres.sh:9"}]` |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | .buildkite/scripts/install-blesh.sh | ci | dichiarato | .buildkite/pipeline.yml:117 | .buildkite/scripts/install-blesh.sh | Installs ble.sh where the end-to-end tests expect it. |  |  | not measured |  | .buildkite/pipeline.yml:201 |  | atuin |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | devenv, up, -d | project | dichiarato | CONTRIBUTING.md:64 | devenv up -d | Starts the devenv PostgreSQL for the server's integration tests, on a Unix socket. |  |  | not measured | `{"tools": [{"name": "devenv", "at": "CONTRIBUTING.md:56"}]}` |  |  | atuin-server |  | yes | devenv.nix:202 |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | devenv, shell | project | dichiarato | CONTRIBUTING.md:60 | devenv shell | Opens the development shell with CI's tools and a sandboxed Atuin home. |  |  | not measured | `{"tools": [{"name": "devenv", "at": "CONTRIBUTING.md:56"}]}` |  |  |  |  | yes | devenv.nix:154 |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | cargo, chef, prepare, --recipe-path, recipe.json | project | dichiarato | Dockerfile:11 | cargo chef prepare --recipe-path recipe.json | Writes the recipe of the dependencies, in the image build. |  |  | not measured | `{"tools": [{"name": "cargo-chef", "at": "Dockerfile:1"}]}` |  |  | atuin-server |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | cargo, chef, cook, --release, --recipe-path, recipe.json | project | dichiarato | Dockerfile:22 | cargo chef cook --release --recipe-path recipe.json | Builds the dependencies, in the image build. |  |  | not measured | `{"tools": [{"name": "cargo-chef", "at": "Dockerfile:1"}], "files": [{"name": "vendor", "at": "Dockerfile:21"}]}` |  |  | atuin-server |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | apt, update, &&, apt, install, build-essential, libssl-dev, pkg-config, -y | project | dichiarato | Dockerfile:16 | apt install build-essential libssl-dev pkg-config -y | Installs the C toolchain and OpenSSL headers, in the image build. | yes |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | .devcontainer | rustup, component, add, rust-analyzer, clippy, rustfmt, &&, rustup, toolchain, install, nightly, --profile, minimal, --component, rustfmt, &&, cargo, install, cargo-nextest, --locked, \|\|, true | project | dichiarato | .devcontainer/Dockerfile:14 | rustup component add rust-analyzer clippy rustfmt | Adds the Rust components and cargo-nextest to the development container. | yes |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | . |  |  | . | .buildkite/scripts/build-tests.sh, linux, --lib, --bins, --tests | ci | dichiarato | .buildkite/pipeline.yml:90 | .buildkite/scripts/build-tests.sh linux --lib --bins --tests | Compiles every test once into an archive, on Linux. |  |  | not measured |  |  | `[{"root": ".", "argv": ["source", ".buildkite/scripts/toolchain.sh"], "declared_in": ".buildkite/pipeline.yml:88"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | . |  |  | . | .buildkite/scripts/build-tests.sh, macos, --lib, --bins, --test, e2e_* | ci | dichiarato | .buildkite/pipeline.yml:195 | .buildkite/scripts/build-tests.sh macos --lib --bins --test | Compiles the unit and end-to-end tests into an archive, on macOS. |  |  | not measured |  |  | `[{"root": ".", "argv": ["source", ".buildkite/scripts/toolchain.sh"], "declared_in": ".buildkite/pipeline.yml:194"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | . |  | .buildkite/scripts/build-tests.sh | . | cargo, nextest, archive, --archive-file, test-archive/tests-${os}.tar.zst, $@ | ci | dichiarato | .buildkite/scripts/build-tests.sh:17 | cargo nextest archive --archive-file | The archive of the compiled tests. | yes |  | not measured | `{"tools": [{"name": "cargo-nextest", "at": ".buildkite/pipeline.yml:85"}]}` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | . |  |  | . | .buildkite/scripts/run-tests.sh, linux | ci | dichiarato | .buildkite/pipeline.yml:118 | .buildkite/scripts/run-tests.sh linux | Runs this job's share of the unit, integration and end-to-end tests of every crate, on Linux. |  | bktec asks Buildkite Test Engine how to split the tests; it needs a Buildkite job. | not measured | `{"services": [{"name": "postgres", "at": ".buildkite/pipeline.yml:113"}], "env": [{"name": "ATUIN_DB_URI", "at": ".buildkite/pipeline.yml:107"}, {"name": "ATUIN_E2E_REQUIRE_SHELLS", "at": ".buildkite/pipeline.yml:108"}, {"name": "TEST_TMPDIR", "at": ".buildkite/pipeline.yml:111"}], "tools": [{"name": "cargo-nextest and bktec", "at": ".buildkite/pipeline.yml:105"}, {"name": "zsh and fish", "at": ".buildkite/pipeline.yml:106"}, {"name": "ble.sh", "at": ".buildkite/pipeline.yml:117"}], "files": [{"name": "test-archive", "at": ".buildkite/scripts/run-tests.sh:18"}]}` |  | `[{"root": ".", "argv": [".buildkite/scripts/build-tests.sh", "linux", "--lib", "--bins", "--tests"], "declared_in": ".buildkite/pipeline.yml:90"}, {"root": ".", "argv": [".buildkite/scripts/start-postgres.sh"], "declared_in": ".buildkite/pipeline.yml:113"}, {"root": ".", "argv": [".buildkite/scripts/install-blesh.sh"], "declared_in": ".buildkite/pipeline.yml:117"}]` |  |  |  |  | cargo nextest | integration |  |  |  |  |  |  |  |
| tests | . |  |  | . | .buildkite/scripts/run-tests.sh, macos | ci | dichiarato | .buildkite/pipeline.yml:202 | .buildkite/scripts/run-tests.sh macos | Runs the unit and end-to-end tests, on macOS. |  |  | not measured | `{"env": [{"name": "ATUIN_E2E_REQUIRE_SHELLS", "at": ".buildkite/pipeline.yml:191"}, {"name": "ATUIN_E2E_BASH", "at": ".buildkite/pipeline.yml:200"}], "tools": [{"name": "cargo-nextest and bktec", "at": ".buildkite/pipeline.yml:189"}, {"name": "bash and fish", "at": ".buildkite/pipeline.yml:190"}]}` |  | `[{"root": ".", "argv": [".buildkite/scripts/build-tests.sh", "macos", "--lib", "--bins", "--test", "e2e_*"], "declared_in": ".buildkite/pipeline.yml:195"}, {"root": ".", "argv": [".buildkite/scripts/install-blesh.sh"], "declared_in": ".buildkite/pipeline.yml:201"}]` |  |  |  |  | cargo nextest | integration |  |  |  |  |  |  |  |
| tests | . |  | .buildkite/scripts/run-tests.sh | . | cargo-nextest, nextest, run, --archive-file, $archive, --workspace-remap, $PWD, --extract-to, $PWD, --extract-overwrite, --no-tests=pass | ci | dichiarato | .buildkite/scripts/run-tests.sh:47 | cargo-nextest nextest run --archive-file $archive | The nextest command bktec runs, with the filters of its share added. | yes |  | not measured |  |  |  |  |  |  |  | cargo nextest | integration |  |  |  |  |  |  |  |
| tests | . |  | .buildkite/scripts/run-tests.sh | . | bktec, run | ci | dichiarato | .buildkite/scripts/run-tests.sh:48 | bktec run | Takes this job's share of the tests from Test Engine and runs it. |  |  | not measured | `{"env": [{"name": "BUILDKITE_TEST_ENGINE_SUITE_SLUG", "at": ".buildkite/pipeline.yml:58"}, {"name": "BUILDKITE_TEST_ENGINE_TEST_RUNNER", "at": ".buildkite/pipeline.yml:59"}, {"name": "BUILDKITE_TEST_ENGINE_TEST_CMD", "at": ".buildkite/pipeline.yml:60"}, {"name": "BUILDKITE_TEST_ENGINE_RESULT_PATH", "at": ".buildkite/pipeline.yml:61"}, {"name": "BUILDKITE_TEST_ENGINE_SELECTOR_FILE", "at": ".buildkite/scripts/run-tests.sh:46"}, {"name": "NEXTEST_COMMAND", "at": ".buildkite/scripts/run-tests.sh:47"}]}` |  |  |  |  |  |  | cargo nextest | integration |  |  |  |  |  |  |  |
| tests | . |  |  | . | bash, .buildkite/scripts/windows.sh, tests | ci | dichiarato | .buildkite/pipeline.yml:212 | bash .buildkite/scripts/windows.sh tests | Runs the unit tests, on Windows. |  |  | not measured | `{"tools": [{"name": "cargo-nextest", "at": ".buildkite/pipeline.yml:211"}]}` |  |  |  |  |  |  | cargo nextest | unit |  |  |  |  |  |  |  |
| tests | . |  | .buildkite/scripts/windows.sh | . | cargo, nextest, run, --lib, --bins | ci | dichiarato | .buildkite/scripts/windows.sh:27 | cargo nextest run --lib --bins | The unit tests of every crate. |  |  | not measured |  |  |  |  |  |  |  | cargo nextest | unit |  |  |  |  |  |  |  |
| tests | . |  | devenv.nix | . | cargo, nextest, run, --lib, --bins, --tests, $@ | project | dichiarato | devenv.nix:322 | cargo nextest run --lib --bins --tests | Every test of the workspace as a CI agent runs it, in the devenv script ci-test. | yes |  | not measured | `{"services": [{"name": "postgres", "at": "devenv.nix:202"}], "env": [{"name": "ATUIN_DB_URI", "at": "devenv.nix:198"}, {"name": "ATUIN_E2E_BLESH", "at": "devenv.nix:199"}], "tools": [{"name": "cargo-nextest", "at": "devenv.nix:170"}, {"name": "bash, zsh, fish and ble.sh", "at": "devenv.nix:181"}]}` |  | `[{"root": ".", "argv": ["devenv", "shell"], "declared_in": "CONTRIBUTING.md:60"}, {"root": ".", "argv": ["devenv", "up", "-d"], "declared_in": "CONTRIBUTING.md:64"}]` | atuin, atuin-ai, atuin-client, atuin-common, atuin-daemon, atuin-domain, atuin-dotfiles, atuin-history, atuin-kv, atuin-octavo, atuin-pty-proxy, atuin-scripts, atuin-server |  |  |  | cargo nextest | integration | `{"NEXTEST_PROFILE": "ci", "ATUIN_E2E_REQUIRE_SHELLS": "1"}` |  |  |  |  |  |  |
| tests | . |  |  | . | ci-test | project | dichiarato | devenv.nix:268 | ci-test = ciScript | The devenv script that runs every test in a fresh home; its arguments go to nextest. |  |  | not measured |  |  | `[{"root": ".", "argv": ["devenv", "shell"], "declared_in": "CONTRIBUTING.md:60"}]` |  |  |  |  | cargo nextest | integration |  |  |  |  |  |  |  |
| tests | . |  |  | . | .buildkite/scripts/test-installer.sh, bash | ci | dichiarato | .buildkite/pipeline.yml:487 | .buildkite/scripts/test-installer.sh bash | Runs the published installer under bash and checks that atuin runs. |  | Scheduled builds only; it tests the installer of the main branch from the network, not the checkout. | not measured |  | .buildkite/pipeline.yml:498 |  |  |  |  |  | bash script | integration |  |  |  |  |  |  |  |
| tests | . |  |  | . | .buildkite/scripts/test-installer.sh, zsh | ci | dichiarato | .buildkite/pipeline.yml:488 | .buildkite/scripts/test-installer.sh zsh | Runs the published installer under zsh and checks that atuin runs. |  | Scheduled builds only; it tests the installer of the main branch from the network, not the checkout. | not measured |  | .buildkite/pipeline.yml:499 |  |  |  |  |  | bash script | integration |  |  |  |  |  |  |  |
| builds | . |  |  | . | .buildkite/scripts/illumos.sh | ci | dichiarato | .buildkite/pipeline.yml:368 | .buildkite/scripts/illumos.sh | Builds the client library and the server in an OmniOS virtual machine. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | . |  | .buildkite/scripts/illumos.sh | . | cargo, build, --locked, --profile, ${profile}, -p, atuin-client, -p, atuin-server | ci | dichiarato | .buildkite/scripts/illumos.sh:42 | cargo build --locked --profile ${profile} -p atuin-client -p atuin-server | The build inside the virtual machine. | yes |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | . |  |  | . | nix, build, --print-build-logs | ci | dichiarato | .buildkite/pipeline.yml:429 | nix build --print-build-logs | Builds the Nix package of atuin. |  |  | not measured | `{"tools": [{"name": "nix", "at": ".buildkite/pipeline.yml:428"}], "files": [{"name": "flake.nix", "at": "flake.nix:36"}]}` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | . |  |  | . | nix, run, --inputs-from, ., nixpkgs#cachix, --, watch-exec, atuin, --, nix, build, --print-build-logs | ci | dichiarato | .buildkite/pipeline.yml:418 | nixpkgs#cachix -- watch-exec atuin -- nix build --print-build-logs | The same Nix build on main, pushing what it builds to the binary cache. |  |  | not measured | `{"env": [{"name": "CACHIX_AUTH_TOKEN", "at": ".buildkite/pipeline.yml:414"}], "tools": [{"name": "nix", "at": ".buildkite/pipeline.yml:417"}]}` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | . |  |  | . | dist, build, ${{ needs.plan.outputs.tag-flag }}, --print=linkage, --output-format=json, ${{ matrix.dist_args }} | ci | dichiarato | .github/workflows/release.yml:172 | dist build ${{ needs.plan.outputs.tag-flag }} --print=linkage | Builds the archives and installers of one target, with the features vendored-tls and self-update. | yes |  | not measured | `{"tools": [{"name": "cargo-dist", "at": ".github/workflows/release.yml:67"}], "files": [{"name": "dist-workspace.toml", "at": "dist-workspace.toml:2"}]}` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | . |  |  | . | dist, build, ${{ needs.plan.outputs.tag-flag }}, --output-format=json, --artifacts=global | ci | dichiarato | .github/workflows/release.yml:229 | --artifacts=global | Builds the installers and checksums common to every target. | yes |  | not measured | `{"tools": [{"name": "cargo-dist", "at": ".github/workflows/release.yml:67"}]}` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | . |  |  | . | cargo, build | project | dichiarato | CONTRIBUTING.md:115 | cargo build | Builds every crate of the workspace. |  |  | not measured |  | AGENTS.md:158 |  |  |  | yes | Cargo.toml:3 |  |  |  |  |  |  |  |  |  |
| builds | atuin |  |  | . | cargo, build-traced | project | dichiarato | .cargo/config.toml:2 | build-traced =  | Builds atuin with the profiling-traced profile and the OpenTelemetry exporter. |  | The alias stands for build -p atuin --profile profiling-traced --features profiling-traced. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | atuin |  |  | . | cargo, build, --profile, profiling | project | dichiarato | CONTRIBUTING.md:316 | cargo build --profile profiling | Builds for a statistical profiler. |  |  | not measured |  |  |  |  |  | yes | Cargo.toml:230 |  |  |  |  |  |  |  |  |  |
| builds | atuin |  | crates/atuin-ai/replay-states.sh | . | cargo, build, -p, atuin, --quiet | project | dichiarato | crates/atuin-ai/replay-states.sh:28 | cargo build -p atuin --quiet | Builds atuin for the replay of debug states. |  | The script then runs atuin ai debug-render, which the program does not have at this commit (gap). | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | atuin |  |  | . | cargo, install, --path, crates/atuin, --locked | project | dichiarato | docs/docs/guide/installation.md:167 | cargo install --path crates/atuin --locked | Builds and installs atuin from the checkout. |  |  | not measured |  |  |  |  |  | yes | crates/atuin/Cargo.toml:2 |  |  |  |  |  |  |  |  |  |
| builds | atuin |  |  | . | cargo, build, --release, --no-default-features, --features, client,daemon,clipboard | project | dichiarato | docs/docs/faq.md:88 | cargo build --release --no-default-features --features client,daemon,clipboard | Builds atuin without sync. |  |  | not measured |  |  |  |  |  | yes | crates/atuin/Cargo.toml:48 |  |  |  |  |  |  |  |  |  |
| builds | atuin-ai |  | crates/atuin-ai/render-tests.sh | crates/atuin-ai | cargo, build, -p, atuin-ai, --quiet | project | dichiarato | crates/atuin-ai/render-tests.sh:14 | cargo build -p atuin-ai --quiet | Builds the crate for the rendering script. |  | The script then runs a binary the crate does not have at this commit (gap). | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | atuin-server |  |  | . | cargo, build, --release, --bin, atuin-server | project | dichiarato | Dockerfile:25 | cargo build --release --bin atuin-server | Builds the server, in the image build. |  |  | not measured |  |  | `[{"root": ".", "argv": ["cargo", "chef", "cook", "--release", "--recipe-path", "recipe.json"], "declared_in": "Dockerfile:22"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | atuin | Search |  | . | cargo, nextest, run, -p, atuin, --test, e2e_* | project | dichiarato | crates/atuin/tests/README.md:6 | cargo nextest run -p atuin --test 'e2e_*' | End-to-end tests: e2e_pty drives the search interface, its Inspect tab included, in a pseudo-terminal. |  | A pseudo-terminal drives the interface, on Unix only. Without the variable the cases whose shell is missing skip. | not measured | `{"tools": [{"name": "bash, zsh, fish and ble.sh", "at": "crates/atuin/tests/README.md:9"}]}` |  |  |  |  | yes | .config/nextest.toml:2 | cargo nextest | ui | `{"ATUIN_E2E_REQUIRE_SHELLS": "1"}` |  |  |  |  |  |  |
| tests | atuin | Inspect |  | . | cargo, nextest, run, -p, atuin, --test, e2e_* | project | dichiarato | crates/atuin/tests/README.md:6 | cargo nextest run -p atuin --test 'e2e_*' | The same end-to-end tests: two of e2e_pty open the Inspect tab. |  |  | not measured | `{"tools": [{"name": "bash, zsh, fish and ble.sh", "at": "crates/atuin/tests/README.md:9"}]}` |  |  |  |  | yes | .config/nextest.toml:2 | cargo nextest | ui | `{"ATUIN_E2E_REQUIRE_SHELLS": "1"}` |  |  |  |  |  |  |
| tests | atuin | Thread picker |  | . | cargo, nextest, run, -p, atuin, --test, e2e_* | project | dichiarato | crates/atuin/tests/README.md:6 | cargo nextest run -p atuin --test 'e2e_*' | The same end-to-end tests: e2e_ai_resume_picker drives the thread picker in a pseudo-terminal. |  |  | not measured | `{"tools": [{"name": "bash, zsh, fish and ble.sh", "at": "crates/atuin/tests/README.md:9"}]}` |  |  |  |  | yes | .config/nextest.toml:2 | cargo nextest | ui | `{"ATUIN_E2E_REQUIRE_SHELLS": "1"}` |  |  |  |  |  |  |
| tests | atuin | CLI |  | . | cargo, nextest, run, -p, atuin, --test, e2e_* | project | dichiarato | crates/atuin/tests/README.md:6 | cargo nextest run -p atuin --test 'e2e_*' | The same end-to-end tests run the built binary: installation, daemon, sync, threads and shells. |  |  | not measured | `{"tools": [{"name": "bash, zsh, fish and ble.sh", "at": "crates/atuin/tests/README.md:9"}]}` |  |  |  |  | yes | .config/nextest.toml:2 | cargo nextest | integration | `{"ATUIN_E2E_REQUIRE_SHELLS": "1"}` |  |  |  |  |  |  |
| tests | atuin |  |  | . | cargo, nextest, run, -p, atuin, --test, e2e_workspace, --run-ignored, all | project | dichiarato | crates/atuin/tests/README.md:35 | cargo nextest run -p atuin --test e2e_workspace --run-ignored all | The workspace tests with the live Jujutsu cases. |  |  | not measured | `{"tools": [{"name": "jj 0.46.0 and git 2.42.0", "at": "crates/atuin/tests/README.md:30"}]}` |  |  |  |  | yes | .config/nextest.toml:2 | cargo nextest | integration |  |  |  |  |  |  |  |
| tests | atuin-daemon |  |  | . | cargo, nextest, run, -p, atuin-daemon, --test, nightly, --run-ignored, all | ci | dichiarato | .buildkite/pipeline.yml:378 | cargo nextest run -p atuin-daemon --test nightly --run-ignored all | The large-scale tests of the daemon, in scheduled builds; bktec runs the command from NEXTEST_COMMAND. |  |  | not measured | `{"tools": [{"name": "cargo-nextest and bktec", "at": ".buildkite/pipeline.yml:377"}]}` |  | `[{"root": ".", "argv": ["source", ".buildkite/scripts/toolchain.sh"], "declared_in": ".buildkite/pipeline.yml:382"}]` |  |  |  |  | cargo nextest | integration |  |  |  |  |  |  |  |
| tests | atuin |  |  | crates/atuin | cargo, test | convention | dichiarato | crates/atuin/Cargo.toml:2 | name = "atuin" | Unit and end-to-end tests of the crate. |  | CI runs them through the workspace's nextest archive. | not measured |  |  |  |  |  |  |  | cargo test | integration |  | crates/atuin/tests/e2e_daemon.rs, crates/atuin/src/command/client.rs:507 |  |  |  |  |  |
| tests | atuin-ai |  |  | crates/atuin-ai | cargo, test | convention | dichiarato | crates/atuin-ai/Cargo.toml:2 | name = "atuin-ai" | Unit tests of the crate. |  | CI runs them through the workspace's nextest archive. | not measured |  |  |  |  |  |  |  | cargo test | unit |  | crates/atuin-ai/src/mcp.rs:575 |  |  |  |  |  |
| tests | atuin-client |  |  | crates/atuin-client | cargo, test | convention | dichiarato | crates/atuin-client/Cargo.toml:2 | name = "atuin-client" | Unit tests of the crate, with WireMock servers. |  | CI runs them through the workspace's nextest archive. | not measured |  |  |  |  |  |  |  | cargo test | unit |  | crates/atuin-client/src/hub.rs:419 |  |  |  |  |  |
| tests | atuin-common |  |  | crates/atuin-common | cargo, test | convention | dichiarato | crates/atuin-common/Cargo.toml:2 | name = "atuin-common" | Unit and integration tests of the crate. |  | CI runs them through the workspace's nextest archive. | not measured |  |  |  |  |  |  |  | cargo test | integration |  | crates/atuin-common/tests/backoff.rs |  |  |  |  |  |
| tests | atuin-daemon |  |  | crates/atuin-daemon | cargo, test | convention | dichiarato | crates/atuin-daemon/Cargo.toml:2 | name = "atuin-daemon" | Unit and integration tests of the crate. |  | CI runs them through the workspace's nextest archive. | not measured |  |  |  |  |  |  |  | cargo test | integration |  | crates/atuin-daemon/tests/lifecycle.rs |  |  |  |  |  |
| tests | atuin-domain |  |  | crates/atuin-domain | cargo, test | convention | dichiarato | crates/atuin-domain/Cargo.toml:2 | name = "atuin-domain" | Unit tests of the crate. |  | CI runs them through the workspace's nextest archive. | not measured |  |  |  |  |  |  |  | cargo test | unit |  | crates/atuin-domain/src/caps/server.rs:127 |  |  |  |  |  |
| tests | atuin-dotfiles |  |  | crates/atuin-dotfiles | cargo, test | convention | dichiarato | crates/atuin-dotfiles/Cargo.toml:2 | name = "atuin-dotfiles" | Unit tests of the crate. |  | CI runs them through the workspace's nextest archive. | not measured |  |  |  |  |  |  |  | cargo test | unit |  | crates/atuin-dotfiles/src/store.rs:348 |  |  |  |  |  |
| tests | atuin-history |  |  | crates/atuin-history | cargo, test | convention | dichiarato | crates/atuin-history/Cargo.toml:2 | name = "atuin-history" | Unit tests of the crate. |  | CI runs them through the workspace's nextest archive. | not measured |  |  |  |  |  |  |  | cargo test | unit |  | crates/atuin-history/src/stats.rs |  |  |  |  |  |
| tests | atuin-kv |  |  | crates/atuin-kv | cargo, test | convention | dichiarato | crates/atuin-kv/Cargo.toml:2 | name = "atuin-kv" | Unit tests of the crate. |  | CI runs them through the workspace's nextest archive. | not measured |  |  |  |  |  |  |  | cargo test | unit |  | crates/atuin-kv/src/store.rs:179 |  |  |  |  |  |
| tests | atuin-octavo |  |  | crates/atuin-octavo | cargo, test | convention | dichiarato | crates/atuin-octavo/Cargo.toml:2 | name = "atuin-octavo" | Unit tests of the crate. |  | CI runs them through the workspace's nextest archive. | not measured |  |  |  |  |  |  |  | cargo test | unit |  | crates/atuin-octavo/src/hub.rs |  |  |  |  |  |
| tests | atuin-pty-proxy |  |  | crates/atuin-pty-proxy | cargo, test | convention | dichiarato | crates/atuin-pty-proxy/Cargo.toml:2 | name = "atuin-pty-proxy" | Unit tests of the crate. |  | CI runs them through the workspace's nextest archive. | not measured |  |  |  |  |  |  |  | cargo test | unit |  | crates/atuin-pty-proxy/src/parser.rs |  |  |  |  |  |
| tests | atuin-scripts |  |  | crates/atuin-scripts | cargo, test | convention | dichiarato | crates/atuin-scripts/Cargo.toml:2 | name = "atuin-scripts" | Unit tests of the crate. |  | CI runs them through the workspace's nextest archive. | not measured |  |  |  |  |  |  |  | cargo test | unit |  | crates/atuin-scripts/src/execution.rs |  |  |  |  |  |
| tests | atuin-server |  |  | crates/atuin-server | cargo, test | convention | dichiarato | crates/atuin-server/Cargo.toml:2 | name = "atuin-server" | Unit tests and integration tests against a real server on PostgreSQL. |  | tests/sync.rs runs on SQLite, and tests/db_story.rs on SQLite unless ATUIN_TEST_DB_URI names another database; the rest needs PostgreSQL at ATUIN_DB_URI. | not measured | `{"services": [{"name": "postgres", "at": "crates/atuin-server/tests/common/mod.rs:18"}], "env": [{"name": "ATUIN_DB_URI", "at": "crates/atuin-server/tests/common/mod.rs:20"}]}` |  |  |  |  |  |  | cargo test | integration |  | crates/atuin-server/tests/users.rs, crates/atuin-server/tests/db_password_file.rs |  |  |  |  |  |
| tests | axoasset |  |  | vendor/axoasset | cargo, test | convention | dichiarato | vendor/axoasset/Cargo.toml:2 | name = "axoasset" | Tests of the vendored crate. |  | It is outside the workspace and the pipeline does not run them. | not measured |  |  |  |  |  |  |  | cargo test | integration |  | vendor/axoasset/tests/local_copy.rs |  |  |  |  |  |
| starts | atuin | Search |  | . | cargo, run, --, search, --a-new-flag | project | dichiarato | CONTRIBUTING.md:125 | cargo run -- search --a-new-flag | Runs a development build of the search command. |  | The flag is an example. The workspace has two binaries and no default-run, so cargo run at the root needs --bin. | not measured |  |  |  |  |  | yes | crates/atuin/Cargo.toml:2 |  |  |  |  |  |  |  |  |  |
| starts | atuin |  | demos/rigs/common.sh | . | env, -i, $@, atuin, daemon, start | project | dichiarato | demos/rigs/common.sh:66 | atuin daemon start | Starts the background daemon, in the demos. | yes | It listens on a Unix socket named by daemon.socket_path; on Windows on TCP port daemon.tcp_port, 8889 by default. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | atuin |  |  | . | docker, run, --rm, --name, jaeger, -p, 16686:16686, -p, 4318:4318, jaegertracing/jaeger:latest | project | dichiarato | CONTRIBUTING.md:275 | docker run --rm --name jaeger | Starts a local Jaeger collector for OpenTelemetry tracing of the profiling-traced build. |  |  | not measured | `{"tools": [{"name": "docker", "at": "CONTRIBUTING.md:275"}]}` |  |  |  | `[{"service": "jaeger-ui", "port": 16686, "port_in": "CONTRIBUTING.md:276"}, {"service": "jaeger-otlp", "port": 4318, "port_in": "CONTRIBUTING.md:277"}]` | yes |  |  |  |  |  |  |  |  |  |  |
| starts | atuin |  |  | . | ./target/profiling-traced/atuin, daemon, start | project | dichiarato | CONTRIBUTING.md:284 | ./target/profiling-traced/atuin daemon start | Starts the daemon with traces sent to an OpenTelemetry collector. |  |  | not measured |  |  | `[{"root": ".", "argv": ["cargo", "build-traced"], "declared_in": ".cargo/config.toml:2"}]` |  |  | yes | .cargo/config.toml:2 |  |  | `{"ATUIN_OTEL": "http://localhost:4318"}` |  |  |  |  |  |  |
| starts | atuin-server |  |  | . | atuin-server, start | project | dichiarato | systemd/atuin-server.service:7 | ExecStart=atuin-server start | Starts the sync server, as the systemd unit does. |  | db_uri may come from server.toml instead of the variable. | not measured | `{"services": [{"name": "a PostgreSQL, SQLite or MySQL database", "at": "crates/atuin-server/src/lib.rs:74"}], "env": [{"name": "ATUIN_DB_URI", "at": "crates/atuin-server/src/db/mod.rs:103"}, {"name": "ATUIN_CONFIG_DIR", "at": "systemd/atuin-server.service:12"}]}` |  |  |  |  |  |  |  |  |  |  | 8888 | crates/atuin-server/src/settings.rs:101 |  |  |  |
| starts | atuin-server |  |  | . | /usr/local/bin/atuin-server | project | dichiarato | Dockerfile:48 | ENTRYPOINT ["/usr/local/bin/atuin-server"] | Entry point of the server's image. |  | It needs the argument start, which the Kubernetes manifest adds (k8s/atuin.yaml:18). | not measured | `{"env": [{"name": "ATUIN_DB_URI", "at": "crates/atuin-server/src/db/mod.rs:103"}]}` |  |  |  |  |  |  |  |  |  |  | 8888 | Dockerfile:46 |  |  |  |
| starts | atuin-server |  | demos/rigs/threads.sh | . | $server_bin, start | project | dichiarato | demos/rigs/threads.sh:73 | "$server_bin" start | Starts a local server on SQLite with open registration, in the threads demo. | yes |  | not measured | `{"files": [{"name": "target/debug/atuin-server", "at": "demos/rigs/threads.sh:17"}]}` |  |  |  |  |  |  |  |  | `{"ATUIN_DB_URI": "sqlite://$work/server.db?mode=rwc", "ATUIN_OPEN_REGISTRATION": "true", "ATUIN_HOST": "127.0.0.1", "ATUIN_PORT": "$sync_port", "ATUIN_CONFIG_DIR": "$work"}` |  | 18888 | demos/rigs/threads.sh:19 |  |  |  |
| prepares | atuin-server |  |  | . | atuin-server, admin, user, create, --email, alice@example.com, alice | project | dichiarato | docs/docs/self-hosting/server-setup.md:158 | atuin-server admin user create --email alice@example.com alice | Creates an account on the server, with the password read from a prompt or from standard input. |  |  | not measured | `{"env": [{"name": "ATUIN_DB_URI", "at": "crates/atuin-server/src/db/mod.rs:103"}]}` |  |  |  |  | yes | crates/atuin-server/src/admin/user.rs:19 |  |  |  |  |  |  | yes |  |  |
| prepares | atuin-cli-docs |  |  | docs | uv, python, install, 3.12 | ci | dichiarato | .github/actions/docs-setup/action.yml:18 | uv python install 3.12 | Installs Python for the documentation. |  |  | not measured | `{"tools": [{"name": "uv", "at": ".github/actions/docs-setup/action.yml:11"}]}` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | atuin-cli-docs |  |  | docs | uv, sync | ci | dichiarato | .github/actions/docs-setup/action.yml:23 | uv sync | Installs the packages of the documentation. |  |  | not measured | `{"tools": [{"name": "uv", "at": ".github/actions/docs-setup/action.yml:11"}]}` |  | `[{"root": "docs", "argv": ["uv", "python", "install", "3.12"], "declared_in": ".github/actions/docs-setup/action.yml:18"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | atuin-cli-docs | Documentation site |  | docs | uv, run, mkdocs, serve | project | dichiarato | CONTRIBUTING.md:158 | cd docs && uv run mkdocs serve | Serves a preview of the documentation. |  |  | not measured |  |  |  |  |  | yes | docs/mkdocs.yml:1 |  |  |  |  |  |  |  | web |  |
| starts |  |  |  | . | docker, compose, up, -d | project | dichiarato | docs/docs/self-hosting/docker.md:106 | docker compose up -d | Starts the published server image with its PostgreSQL. |  | The compose file is written in the documentation and is not a file of the repository. | not measured | `{"env": [{"name": "ATUIN_DB_NAME", "at": "docs/docs/self-hosting/docker.md:61"}, {"name": "ATUIN_DB_USERNAME", "at": "docs/docs/self-hosting/docker.md:62"}, {"name": "ATUIN_DB_PASSWORD", "at": "docs/docs/self-hosting/docker.md:64"}], "files": [{"name": "docker-compose.yml, whose text is in the page", "at": "docs/docs/self-hosting/docker.md:23"}]}` |  |  |  | `[{"service": "atuin", "port": 8888, "port_in": "docs/docs/self-hosting/docker.md:34"}]` | yes |  |  |  |  |  |  |  |  |  | yes |
| starts |  |  |  | k8s | kubectl, apply, -n, atuin-namespace, -f, ./secrets.yaml, -f, ./atuin.yaml | project | dichiarato | docs/docs/self-hosting/kubernetes.md:261 | kubectl apply -n atuin-namespace | Deploys the server with its PostgreSQL in a cluster. |  | The Secret manifest of the folder was not opened. | not measured | `{"tools": [{"name": "kubectl and a cluster", "at": "docs/docs/self-hosting/kubernetes.md:257"}]}` |  | `[{"root": "k8s", "argv": ["kubectl", "apply", "-f", "./namespaces.yaml"], "declared_in": "docs/docs/self-hosting/kubernetes.md:260"}]` |  | `[{"service": "atuin", "port": 31929, "port_in": "k8s/atuin.yaml:111"}]` | yes | k8s/atuin.yaml:3 |  |  |  |  |  |  |  |  | yes |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | note | needs | in_daodan | interactive | surface | port | port_in | whole_system | before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | atuin | CLI | . | cargo, run, --bin, atuin, --, --help | proposal | proposto | Runs a development build of the program and lists its commands. | The crate has one binary named after it, and the workspace has two, so cargo needs its name. | crates/atuin/Cargo.toml:2, crates/atuin/src/main.rs:54, CONTRIBUTING.md:120 | ATUIN_HOME should name a throwaway folder, so that the run does not touch the user's own history. | `{"env": [{"name": "ATUIN_HOME", "at": "CONTRIBUTING.md:47"}]}` | not measured |  |  |  |  |  |  |
| starts | atuin | Search | . | cargo, run, --bin, atuin, --, search, -i | proposal | proposto | Opens the search interface of a development build. | The shell widgets open the interface with atuin search -i. | crates/atuin/Cargo.toml:2, crates/atuin/src/command/client.rs:67, crates/atuin/src/command/client/search.rs:67, crates/atuin/src/shell/atuin.zsh:184 |  | `{"env": [{"name": "ATUIN_HOME", "at": "CONTRIBUTING.md:47"}, {"name": "ATUIN_SESSION", "at": "crates/atuin-client/src/database.rs:96"}], "tools": [{"name": "a terminal", "at": "crates/atuin/Cargo.toml:119"}]}` | not measured | yes | tui |  |  |  |  |
| starts | atuin | Inspect | . | cargo, run, --bin, atuin, --, search, -i | proposal | proposto | Opens the search interface, whose second tab is Inspect. | Inspect is the second tab of the search interface. | crates/atuin/Cargo.toml:2, crates/atuin/src/command/client/search/interactive.rs:54, crates/atuin/src/command/client/search.rs:67 |  | `{"env": [{"name": "ATUIN_HOME", "at": "CONTRIBUTING.md:47"}, {"name": "ATUIN_SESSION", "at": "crates/atuin-client/src/database.rs:96"}], "tools": [{"name": "a terminal", "at": "crates/atuin/Cargo.toml:119"}]}` | not measured | yes | tui |  |  |  |  |
| starts | atuin | Setup | . | cargo, run, --bin, atuin, --, setup | proposal | proposto | Opens the setup wizard of a development build. | The command opens the wizard when it has no --yes. | crates/atuin/Cargo.toml:2, crates/atuin/src/command/client.rs:92, crates/atuin/src/command/client/setup.rs:129 | It writes shell startup files and agents' configuration of the home it runs in. | `{"env": [{"name": "ATUIN_HOME", "at": "CONTRIBUTING.md:47"}], "tools": [{"name": "a terminal", "at": "crates/atuin/Cargo.toml:119"}]}` | not measured | yes | tui |  |  |  |  |
| starts | atuin | Inline assistant | . | cargo, run, --bin, atuin, --, ai, inline | proposal | proposto | Opens the inline assistant of a development build. | The program's subcommand opens the overlay of the library atuin-ai. | crates/atuin/Cargo.toml:2, crates/atuin/src/command/client.rs:140, crates/atuin-ai/src/commands.rs:34 | Without a token it asks for a sign-in to the hub; ai.endpoint can name another server. | `{"env": [{"name": "ATUIN_HOME", "at": "CONTRIBUTING.md:47"}, {"name": "ATUIN_AI__API_TOKEN", "at": "crates/atuin-ai/src/commands/inline.rs:56"}], "tools": [{"name": "a terminal", "at": "crates/atuin-ai/Cargo.toml:33"}]}` | not measured | yes | tui |  |  |  |  |
| starts | atuin | Thread picker | . | cargo, run, --bin, atuin, --, resume | proposal | proposto | Opens the thread picker of a development build. | The program's subcommand opens the picker of the library atuin-ai. | crates/atuin/Cargo.toml:2, crates/atuin/src/command/client.rs:151, crates/atuin-ai/src/resume_tui/mod.rs:862 |  | `{"env": [{"name": "ATUIN_HOME", "at": "CONTRIBUTING.md:47"}], "tools": [{"name": "a terminal", "at": "crates/atuin-ai/Cargo.toml:33"}]}` | not measured | yes | tui |  |  |  |  |
| starts | atuin-server |  | . | cargo, run, --bin, atuin-server, --, start | proposal | proposto | Runs a development build of the sync server. | The crate declares the binary atuin-server, and the demo shows that SQLite and open registration are enough for a local run. | crates/atuin-server/Cargo.toml:24, crates/atuin-server/src/bin/main.rs:18, crates/atuin-server/src/settings.rs:101, demos/rigs/threads.sh:71 |  | `{"env": [{"name": "ATUIN_DB_URI", "at": "crates/atuin-server/src/db/mod.rs:103"}, {"name": "ATUIN_OPEN_REGISTRATION", "at": "crates/atuin-server/src/settings.rs:102"}, {"name": "ATUIN_CONFIG_DIR", "at": "crates/atuin-common/src/dirs.rs:151"}]}` | not measured |  |  | 8888 | crates/atuin-server/src/settings.rs:101 |  |  |
| starts |  |  | . | cargo, run, --bin, atuin, --, search, -i | proposal | proposto | Server, account and daemon first, then the search interface. | No file starts server, daemon and client together but the rig of one demo, which starts them in this order. | crates/atuin/Cargo.toml:2, crates/atuin-server/Cargo.toml:24, crates/atuin/src/command/client/daemon.rs:36, demos/rigs/threads.sh:71, demos/rigs/threads.sh:87 |  | `{"env": [{"name": "ATUIN_DB_URI", "at": "crates/atuin-server/src/db/mod.rs:103"}, {"name": "ATUIN_OPEN_REGISTRATION", "at": "crates/atuin-server/src/settings.rs:102"}, {"name": "ATUIN_SYNC_ADDRESS", "at": "docs/docs/self-hosting/usage.md:14"}, {"name": "ATUIN_HOME", "at": "CONTRIBUTING.md:47"}]}` | not measured | yes | tui |  |  | yes | `[{"root": ".", "argv": ["cargo", "run", "--bin", "atuin-server", "--", "start"]}, {"root": ".", "argv": ["cargo", "run", "--bin", "atuin", "--", "register"]}, {"root": ".", "argv": ["cargo", "run", "--bin", "atuin", "--", "daemon", "start"]}]` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ATUIN_DB_URI | Address of the server's database, with its password; server.toml can give it instead, and the tests fall back to a local PostgreSQL written in the test code. | yes | atuin-server | starts, tests, prepares | crates/atuin-server/src/settings.rs:93, crates/atuin-server/tests/common/mod.rs:20, crates/atuin-server/tests/db_password_file.rs:10 | yes |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:107", "how": "literal"}, {"where": "deployment", "at": "k8s/atuin.yaml:20", "how": "secret"}, {"where": "script", "at": "devenv.nix:198", "how": "literal"}, {"where": "script", "at": "demos/rigs/threads.sh:71", "how": "literal"}, {"where": "docs", "at": "docs/docs/self-hosting/docker.md:38", "how": "reference"}]` |  |
| ATUIN_DB_PASSWORD_FILE | Path of a file with the database password. | no | atuin-server | starts | crates/atuin-server/src/db/mod.rs:106 | no |  | `[{"where": "docs", "at": "docs/docs/self-hosting/docker.md:84", "how": "literal"}]` | database password kept out of the address |
| ATUIN_TEST_DB_URI | Address of the database the store tests create and drop. | yes | atuin-server | tests | crates/atuin-server/tests/db_story.rs:38 | no | crates/atuin-server/tests/db_story.rs:20 |  | database tests on an engine other than SQLite |
| ATUIN_HOST | Address the server binds. | no | atuin-server | starts | crates/atuin-server/src/settings.rs:40 | no | crates/atuin-server/src/settings.rs:100 | `[{"where": "deployment", "at": "k8s/atuin.yaml:26", "how": "literal"}, {"where": "script", "at": "demos/rigs/threads.sh:72", "how": "literal"}, {"where": "docs", "at": "docs/docs/self-hosting/docker.md:36", "how": "literal"}]` |  |
| ATUIN_PORT | Port the server binds; the image's health check reads it too. | no | atuin-server | starts | crates/atuin-server/src/settings.rs:41 | no | crates/atuin-server/src/settings.rs:101 | `[{"where": "deployment", "at": "k8s/atuin.yaml:28", "how": "literal"}, {"where": "script", "at": "demos/rigs/threads.sh:72", "how": "reference"}]` |  |
| ATUIN_OPEN_REGISTRATION | Whether anyone may register. | no | atuin-server | starts | crates/atuin-server/src/settings.rs:43 | no | crates/atuin-server/src/settings.rs:102 | `[{"where": "deployment", "at": "k8s/atuin.yaml:30", "how": "literal"}, {"where": "script", "at": "demos/rigs/threads.sh:71", "how": "literal"}, {"where": "docs", "at": "docs/docs/self-hosting/docker.md:37", "how": "literal"}]` | registration of new accounts |
| ATUIN_PATH | Path in front of every route of the server. | no | atuin-server | starts | crates/atuin-server/src/settings.rs:42 | no | crates/atuin-server/src/settings.rs:104 |  |  |
| ATUIN_MAX_RECORD_SIZE | Largest record the server accepts. | no | atuin-server | starts | crates/atuin-server/src/settings.rs:44 | no | crates/atuin-server/src/settings.rs:103 |  |  |
| ATUIN_REGISTER_WEBHOOK_URL | Webhook called when a user registers; its address carries its token. | yes | atuin-server | starts | crates/atuin-server/src/settings.rs:45 | no |  |  | notice of each registration |
| ATUIN_REGISTER_WEBHOOK_USERNAME | Name shown by the webhook's message. | no | atuin-server | starts | crates/atuin-server/src/settings.rs:46 | no | crates/atuin-server/src/settings.rs:105 |  |  |
| ATUIN_METRICS__ENABLE | Whether the metrics listener starts. | no | atuin-server | starts | crates/atuin-server/src/settings.rs:23 | no | crates/atuin-server/src/settings.rs:106 |  | metrics endpoint |
| ATUIN_METRICS__HOST | Address of the metrics listener. | no | atuin-server | starts | crates/atuin-server/src/settings.rs:24 | no | crates/atuin-server/src/settings.rs:107 |  |  |
| ATUIN_METRICS__PORT | Port of the metrics listener. | no | atuin-server | starts | crates/atuin-server/src/settings.rs:25 | no | crates/atuin-server/src/settings.rs:108 |  |  |
| ATUIN_TRUSTED_PROXIES | Networks of the reverse proxies whose address header is trusted. | no | atuin-server | starts | crates/atuin-server/src/settings.rs:52 | no | crates/atuin-server/src/settings.rs:51 | `[{"where": "docs", "at": "docs/docs/self-hosting/server-setup.md:193", "how": "literal"}]` | client address behind a reverse proxy |
| ATUIN_TRUSTED_PROXY_HEADER | Header those proxies report the client address in. | no | atuin-server | starts | crates/atuin-server/src/settings.rs:61 | no | crates/atuin-server/src/settings.rs:76 |  |  |
| ATUIN_FAKE_VERSION | Version the server advertises instead of its own. | no | atuin-server | starts | crates/atuin-server/src/settings.rs:68 | no | crates/atuin-server/src/handlers/mod.rs:21 |  |  |
| RUST_LOG | Log filter of the server. | no | atuin-server | starts | crates/atuin-server/src/bin/main.rs:44 | no | crates/atuin-server/src/bin/main.rs:43 | `[{"where": "dockerfile", "at": "Dockerfile:40", "how": "literal"}, {"where": "docs", "at": "docs/docs/self-hosting/docker.md:39", "how": "literal"}]` |  |
| TZ | Time zone of the server's container. | no |  | starts | Dockerfile:39 | no | Dockerfile:39 | `[{"where": "dockerfile", "at": "Dockerfile:39", "how": "literal"}]` |  |
| ATUIN_DB_NAME | Database name of the compose file in the documentation. | no |  | starts | docs/docs/self-hosting/docker.md:38 | yes |  | `[{"where": "docs", "at": "docs/docs/self-hosting/docker.md:61", "how": "literal"}]` |  |
| ATUIN_DB_USERNAME | Database user of the compose file in the documentation. | no |  | starts | docs/docs/self-hosting/docker.md:38 | yes |  | `[{"where": "docs", "at": "docs/docs/self-hosting/docker.md:62", "how": "literal"}]` |  |
| ATUIN_DB_PASSWORD | Database password of the compose file in the documentation. | yes |  | starts | docs/docs/self-hosting/docker.md:38 | yes |  | `[{"where": "docs", "at": "docs/docs/self-hosting/docker.md:64", "how": "literal"}]` |  |
| POSTGRES_USER | User of the PostgreSQL container. | no |  | starts, tests | k8s/atuin.yaml:76 | yes |  | `[{"where": "deployment", "at": "k8s/atuin.yaml:76", "how": "secret"}, {"where": "ci", "at": ".buildkite/scripts/start-postgres.sh:8", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | Password of the PostgreSQL container. | yes |  | starts, tests | k8s/atuin.yaml:70 | yes |  | `[{"where": "deployment", "at": "k8s/atuin.yaml:70", "how": "secret"}, {"where": "ci", "at": ".buildkite/scripts/start-postgres.sh:8", "how": "literal"}]` |  |
| POSTGRES_DB | Database of the PostgreSQL container. | no |  | starts, tests | k8s/atuin.yaml:68 | yes |  | `[{"where": "deployment", "at": "k8s/atuin.yaml:68", "how": "literal"}, {"where": "ci", "at": ".buildkite/scripts/start-postgres.sh:8", "how": "literal"}]` |  |
| ATUIN_HOME | Folder of the whole profile: configuration, data and logs. | no | atuin-common, atuin, atuin-server | starts, tests | crates/atuin-common/src/dirs.rs:67 | no |  | `[{"where": "script", "at": "devenv.nix:188", "how": "literal"}, {"where": "docs", "at": "CONTRIBUTING.md:47", "how": "literal"}]` |  |
| ATUIN_CONFIG_DIR | Folder of config.toml and server.toml. | no | atuin-common, atuin, atuin-server | starts, tests | crates/atuin-common/src/dirs.rs:151 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:41", "how": "literal"}, {"where": "deployment", "at": "systemd/atuin-server.service:12", "how": "literal"}, {"where": "script", "at": "devenv.nix:192", "how": "literal"}, {"where": "script", "at": "demos/rigs/threads.sh:72", "how": "reference"}]` |  |
| ATUIN_THEME_DIR | Folder of the themes. | no | atuin-common | starts | crates/atuin-common/src/dirs.rs:187 | no |  |  |  |
| ATUIN_SYNC_ADDRESS | Address of the sync server. | no | atuin-client | starts | crates/atuin-client/src/settings.rs:1110 | no | crates/atuin-client/src/settings.rs:1674 | `[{"where": "docs", "at": "docs/docs/self-hosting/usage.md:14", "how": "literal"}]` |  |
| ATUIN_DB_PATH | Path of the history database. | no | atuin-client | starts | crates/atuin-client/src/settings.rs:1773 | no | crates/atuin-client/src/settings.rs:1597 | `[{"where": "script", "at": "flake.nix:67", "how": "literal"}, {"where": "docs", "at": "CONTRIBUTING.md:31", "how": "literal"}]` |  |
| ATUIN_RECORD_STORE_PATH | Path of the record store. | no | atuin-client | starts | crates/atuin-client/src/settings.rs:1773 | no | crates/atuin-client/src/settings.rs:1598 | `[{"where": "script", "at": "flake.nix:68", "how": "literal"}, {"where": "docs", "at": "CONTRIBUTING.md:30", "how": "literal"}]` |  |
| ATUIN_KV__DB_PATH | Path of the key-value database. | no | atuin-client | starts | crates/atuin-client/src/settings.rs:1773 | no | crates/atuin-client/src/settings.rs:1606 | `[{"where": "docs", "at": "CONTRIBUTING.md:32", "how": "literal"}]` |  |
| ATUIN_SCRIPTS__DB_PATH | Path of the scripts database. | no | atuin-client | starts | crates/atuin-client/src/settings.rs:1773 | no | crates/atuin-client/src/settings.rs:1607 | `[{"where": "docs", "at": "CONTRIBUTING.md:33", "how": "literal"}]` |  |
| ATUIN_AI__DB_PATH | Path of the AI assistant's database. | no | atuin-client | starts | crates/atuin-client/src/settings.rs:1773 | no | crates/atuin-client/src/settings.rs:1609 | `[{"where": "docs", "at": "CONTRIBUTING.md:34", "how": "literal"}]` |  |
| ATUIN_META__DB_PATH | Path of the meta database. | no | atuin-client | starts | crates/atuin-client/src/settings.rs:1773 | no | crates/atuin-client/src/settings.rs:1608 | `[{"where": "docs", "at": "CONTRIBUTING.md:35", "how": "literal"}]` |  |
| ATUIN_KEY_PATH | Path of the file with the encryption key. | no | atuin-client | starts | crates/atuin-client/src/settings.rs:1125 | no | crates/atuin-client/src/settings.rs:1599 |  |  |
| ATUIN_DAEMON__SOCKET_PATH | Path of the daemon's socket; without it a folder of the user's runtime or temporary directory. | no | atuin-client | starts | crates/atuin-client/src/settings.rs:1773 | no |  |  |  |
| ATUIN_DAEMON__ENABLED | Whether the client uses the daemon. | no | atuin-client | starts | crates/atuin-client/src/settings.rs:1773 | no | crates/atuin-client/src/settings.rs:1726 |  | background daemon |
| ATUIN_PTY_PROXY__ENABLED | Whether the init script starts the PTY proxy. | no | atuin-client | starts | crates/atuin-client/src/settings.rs:1773 | no | crates/atuin-client/src/settings.rs:1763 |  | PTY proxy started by the init script |
| ATUIN_AI__API_TOKEN | Token of the AI assistant's endpoint. | yes | atuin-client, atuin-ai | starts | crates/atuin-client/src/settings.rs:767 | no |  |  | AI assistant without a hub session |
| ATUIN_AI__ADDITIONAL_CAPS | Extra capabilities announced to the AI endpoint. | no | atuin-ai | starts | crates/atuin-ai/src/context.rs:77 | no |  |  |  |
| ATUIN_PASSWORD | Password of the sync account, for scripts. | yes | atuin | starts | crates/atuin/src/command/client/account.rs:50 | no |  |  | registration and login without a prompt |
| ATUIN_ENCRYPTION_KEY | Encryption key of the account, for scripts. | yes | atuin | starts | crates/atuin/src/command/client/account/login.rs:92 | no |  |  | login without a prompt for the key |
| ATUIN_GITHUB_TOKEN | GitHub token of atuin update. | yes | atuin | starts | crates/atuin/src/command/client/update.rs:29 | no |  |  | program update past the anonymous limit of GitHub |
| ATUIN_LOG | Log filter of the client, over the setting. | no | atuin | starts, debug | crates/atuin/src/logs/mod.rs:62 | no |  | `[{"where": "docs", "at": "CONTRIBUTING.md:227", "how": "literal"}]` |  |
| ATUIN_OTEL | Address of the OpenTelemetry collector. | no | atuin | starts, debug | crates/atuin/src/logs/otel/enabled.rs:39 | no |  | `[{"where": "docs", "at": "CONTRIBUTING.md:284", "how": "literal"}]` | traces, in a profiling-traced build |
| ATUIN_SESSION | Id of the shell session; the search refuses to start without it. | no | atuin-client, atuin | starts | crates/atuin-client/src/database.rs:79 | yes |  | `[{"where": "script", "at": "crates/atuin/src/shell/atuin.zsh:31", "how": "literal"}]` |  |
| ATUIN_SHLVL | Shell level the session id belongs to. | no | atuin | starts | crates/atuin/src/shell/atuin.zsh:30 | no |  | `[{"where": "script", "at": "crates/atuin/src/shell/atuin.zsh:32", "how": "reference"}]` |  |
| ATUIN_SHELL | Name of the shell that runs the program. | no | atuin, atuin-client, atuin-common, atuin-daemon, atuin-pty-proxy | starts | crates/atuin-common/src/shell.rs:73 | no |  | `[{"where": "script", "at": "crates/atuin/src/shell/atuin.zsh:84", "how": "literal"}]` |  |
| ATUIN_QUERY | Query the interface opens with. | no | atuin, atuin-ai | starts | crates/atuin/src/command/client/search.rs:164 | no |  | `[{"where": "script", "at": "crates/atuin/src/shell/atuin.zsh:184", "how": "reference"}]` |  |
| ATUIN_HISTORY_ID | Id of the command that is running. | no | atuin | starts | crates/atuin/src/shell/atuin.zsh:60 | no | crates/atuin/src/shell/atuin.zsh:34 | `[{"where": "script", "at": "crates/atuin/src/shell/atuin.zsh:85", "how": "reference"}]` |  |
| ATUIN_COMMAND_LINE | Command line handed over by PowerShell. | no | atuin | starts | crates/atuin/src/command/client/history.rs:1143 | no |  | `[{"where": "script", "at": "crates/atuin/src/shell/atuin.ps1:118", "how": "reference"}]` |  |
| ATUIN_HISTORY_AUTHOR | Author of the commands recorded. | no | atuin-client | starts | crates/atuin-client/src/history.rs:128 | no |  |  |  |
| ATUIN_HISTORY_AUTHOR_KIND | Whether the author is a person or an agent. | no | atuin-client | starts | crates/atuin-client/src/history.rs:72 | no |  |  |  |
| ATUIN_HISTORY_INTENT | Stated intent of the commands recorded. | no | atuin-client | starts | crates/atuin-client/src/history.rs:455 | no |  |  |  |
| ATUIN_HOST_NAME | Host name recorded with a command. | no | atuin-domain | starts | crates/atuin-domain/src/record/cmd_origin.rs:25 | no |  | `[{"where": "script", "at": "demos/render.sh:68", "how": "literal"}]` |  |
| ATUIN_HOST_USER | User name recorded with a command. | no | atuin-domain | starts | crates/atuin-domain/src/record/cmd_origin.rs:63 | no |  |  |  |
| ATUIN_NOBIND | Leaves the key bindings out of the init script. | no | atuin | starts | crates/atuin/src/command/client/init/zsh.rs:18 | no |  |  |  |
| ATUIN_NO_BUILTIN_PREEXEC | Leaves bash-preexec out of the bash init script. | no | atuin | starts | crates/atuin/src/command/client/init/bash.rs:31 | no |  |  |  |
| ATUIN_PREEXEC_BACKEND | Which hook mechanism the bash integration uses, read by atuin doctor. | no | atuin | starts | crates/atuin/src/command/client/doctor.rs:56 | no |  |  |  |
| ATUIN_TERMINAL | Turns the PTY proxy's capture off. | no | atuin | starts | crates/atuin/src/command/mod.rs:121 | no |  |  | output capture by the PTY proxy |
| ATUIN_TMUX_POPUP | Whether the search opens in a tmux popup. | no | atuin | starts | crates/atuin/src/shell/atuin.zsh:130 | no | crates/atuin/src/shell/atuin.zsh:130 | `[{"where": "script", "at": "crates/atuin/src/command/client/init/zsh.rs:10", "how": "literal"}]` |  |
| ATUIN_TMUX_POPUP_WIDTH | Width of the tmux popup. | no | atuin | starts | crates/atuin/src/shell/atuin.zsh:172 | no | crates/atuin/src/shell/atuin.zsh:172 | `[{"where": "script", "at": "crates/atuin/src/command/client/init/zsh.rs:7", "how": "reference"}]` |  |
| ATUIN_TMUX_POPUP_HEIGHT | Height of the tmux popup. | no | atuin | starts | crates/atuin/src/shell/atuin.zsh:173 | no | crates/atuin/src/shell/atuin.zsh:173 | `[{"where": "script", "at": "crates/atuin/src/command/client/init/zsh.rs:8", "how": "reference"}]` |  |
| ATUIN_PTY_PROXY_ACTIVE | Protocol version of the PTY proxy the shell runs in. | no | atuin, atuin-pty-proxy | starts | crates/atuin/src/shell/atuin.zsh:36 | no |  | `[{"where": "script", "at": "crates/atuin-pty-proxy/src/runtime.rs:123", "how": "literal"}]` |  |
| ATUIN_PTY_PROXY_DEBUG | Shows the marks the PTY proxy reads. | no | atuin-pty-proxy | starts, debug | crates/atuin-pty-proxy/src/pty_proxy.rs:65 | no |  |  |  |
| ATUIN_PID | Process the PowerShell session id belongs to. | no | atuin | starts | crates/atuin/src/shell/atuin.ps1:33 | no |  | `[{"where": "script", "at": "crates/atuin/src/shell/atuin.ps1:35", "how": "reference"}]` |  |
| ATUIN_POWERSHELL_PROMPT_OFFSET | Lines of the PowerShell prompt to skip when the search closes. | no | atuin | starts | crates/atuin/src/shell/atuin.ps1:180 | no |  |  |  |
| ATUIN_STTY | Terminal settings the bash widget restores. | no | atuin | starts | crates/atuin/src/shell/atuin.bash:296 | no |  |  |  |
| ATUIN_TEST_LOCAL_TIMEOUT | Database timeout of the tests, in seconds. | no | atuin-client, atuin-dotfiles | tests | crates/atuin-client/src/settings.rs:2159 | no |  |  |  |
| ATUIN_E2E_REQUIRE_SHELLS | Fails, instead of skipping, the cases whose shell is missing. | no | atuin | tests | crates/atuin/tests/common/shell.rs:134 | no |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:108", "how": "literal"}, {"where": "script", "at": "devenv.nix:286", "how": "literal"}, {"where": "docs", "at": "crates/atuin/tests/README.md:6", "how": "literal"}]` |  |
| ATUIN_E2E_BASH | Bash the end-to-end tests run; ATUIN_E2E_ZSH and ATUIN_E2E_FISH do the same for the other shells. | no | atuin | tests | crates/atuin/tests/common/shell.rs:69 | no |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:200", "how": "literal"}]` |  |
| ATUIN_E2E_ZSH | Zsh the end-to-end tests run. | no | atuin | tests | crates/atuin/tests/common/shell.rs:68 | no |  |  |  |
| ATUIN_E2E_FISH | Fish the end-to-end tests run. | no | atuin | tests | crates/atuin/tests/common/shell.rs:68 | no |  |  |  |
| ATUIN_E2E_BLESH | Path of ble.sh. | no | atuin | tests | crates/atuin/tests/shells/bash-blesh.toml:4 | no | crates/atuin/tests/shells/bash-blesh.toml:12 | `[{"where": "script", "at": "devenv.nix:199", "how": "reference"}]` |  |
| ATUIN_E2E_LOG | Log filter of the daemons the end-to-end tests start. | no | atuin | tests | crates/atuin/tests/common/ai.rs:255 | no |  |  |  |
| HISTFILE | History file of the shell, for the import. | no | atuin-client, atuin | starts | crates/atuin-client/src/import/mod.rs:76 | no |  | `[{"where": "script", "at": "demos/render.sh:69", "how": "literal"}]` |  |
| fish_history | Name of the fish history session, for the import. | no | atuin-client, atuin | starts | crates/atuin-client/src/import/fish.rs:32 | no | crates/atuin-client/src/import/fish.rs:32 |  |  |
| HISTDB_FILE | Database of zsh-histdb, for the import. | no | atuin-client | starts | crates/atuin-client/src/import/zsh_histdb.rs:106 | no |  |  |  |
| XONSH_DATA_DIR | Data folder of xonsh, for the import. | no | atuin-client | starts | crates/atuin-client/src/import/xonsh.rs:110 | no |  |  |  |
| XONSH_HISTORY_FILE | Tells the automatic import that the shell is xonsh. | no | atuin | starts | crates/atuin/src/command/client/import.rs:80 | no |  |  |  |
| PSModulePath | Tells the automatic import that the shell is PowerShell, on Windows. | no | atuin | starts | crates/atuin/src/command/client/import.rs:67 | no |  |  |  |
| CLAUDE_CONFIG_DIR | Folder of Claude Code. | no | atuin-common | starts | crates/atuin-common/src/harnesstools/ccode/mod.rs:16 | no | crates/atuin-common/src/harnesstools/ccode/mod.rs:16 |  |  |
| CODEX_HOME | Folder of Codex. | no | atuin-common | starts | crates/atuin-common/src/harnesstools/codex/mod.rs:17 | no | crates/atuin-common/src/harnesstools/codex/mod.rs:17 |  |  |
| COPILOT_HOME | Folder of Copilot. | no | atuin-common | starts | crates/atuin-common/src/harnesstools/copilot/mod.rs:24 | no | crates/atuin-common/src/harnesstools/copilot/mod.rs:24 |  |  |
| GROK_HOME | Folder of Grok. | no | atuin-common | starts | crates/atuin-common/src/harnesstools/grok/mod.rs:17 | no | crates/atuin-common/src/harnesstools/grok/mod.rs:17 |  |  |
| HERMES_HOME | Folder of Hermes. | no | atuin-common | starts | crates/atuin-common/src/harnesstools/hermes/mod.rs:34 | no |  |  |  |
| HERMES_DATA_DIR_SUFFIX | Suffix of the folder of Hermes. | no | atuin-common | starts | crates/atuin-common/src/harnesstools/hermes/mod.rs:35 | no |  |  |  |
| KIRO_HOME | Folder of Kiro. | no | atuin-common | starts | crates/atuin-common/src/harnesstools/kiro/mod.rs:22 | no |  |  |  |
| OPENCODE_DB | Database of opencode. | no | atuin-common | starts | crates/atuin-common/src/harnesstools/opencode/session.rs:188 | no |  |  |  |
| OPENCODE_DISABLE_CHANNEL_DB | Whether opencode keeps one database per channel. | no | atuin-common | starts | crates/atuin-common/src/harnesstools/opencode/session.rs:204 | no |  |  |  |
| PI_CODING_AGENT_DIR | Folder of Pi. | no | atuin-common | starts | crates/atuin-common/src/harnesstools/pi/mod.rs:34 | no |  |  |  |
| PI_CODING_AGENT_SESSION_DIR | Folder of Pi's sessions. | no | atuin-common | starts | crates/atuin-common/src/harnesstools/pi/session.rs:83 | no |  |  |  |
| CLAUDE_CODE_SESSION_ID | Session of the Claude Code that calls the MCP server. | no | atuin-ai | starts | crates/atuin-ai/src/tools/session/caller.rs:88 | no |  |  |  |
| GROK_SESSION_ID | Session of the Grok that calls the MCP server. | no | atuin-ai | starts | crates/atuin-ai/src/tools/session/caller.rs:89 | no |  |  |  |
| GROK_HOOK_EVENT | Tells the hook that Grok runs it through Claude Code's configuration. | no | atuin | starts | crates/atuin/src/command/client/hook.rs:122 | no |  |  |  |
| EDITOR | Editor of a script's text, and of the changelog in the release script. | no | atuin | starts, release | crates/atuin/src/command/client/scripts.rs:135 | no | crates/atuin/src/command/client/scripts.rs:135 |  |  |
| VISUAL | Editor of the changelog when EDITOR is not set. | no | . | release | scripts/release.sh:319 | no | scripts/release.sh:319 |  |  |
| NEW_VERSION | Version to release; the script asks for it otherwise. | no | . | release | scripts/release.sh:175 | no |  | `[{"where": "ci", "at": ".github/workflows/beta-release.yml:94", "how": "reference"}]` |  |
| NO_COLOR | Turns colours off. | no | atuin, atuin-ai | starts | crates/atuin/src/command/client/output/search/mod.rs:127 | no |  |  |  |
| NO_MOTION | Turns animations off. | no | atuin-client | starts | crates/atuin-client/src/settings.rs:1760 | no |  |  |  |
| ZDOTDIR | Folder of the zsh startup files, for the setup. | no | atuin | starts | crates/atuin/src/command/client/setup.rs:728 | no | crates/atuin/src/command/client/setup.rs:728 |  |  |
| XDG_CONFIG_HOME | Configuration folder of the user. | no | atuin-common | starts | crates/atuin-common/src/harnesstools/opencode/mod.rs:26 | no |  | `[{"where": "script", "at": "devenv.nix:193", "how": "literal"}]` |  |
| XDG_DATA_HOME | Data folder of the user. | no | atuin-client, atuin-common | starts | crates/atuin-client/src/import/fish.rs:23 | no |  | `[{"where": "script", "at": "devenv.nix:194", "how": "literal"}]` |  |
| XDG_RUNTIME_DIR | Folder of the systemd socket of the daemon. | no | atuin-client | starts | crates/atuin-client/src/settings/daemon.rs:206 | no |  |  |  |
| LIBSQLITE3_FLAGS | Compile options of the bundled SQLite. | no | . | builds | .cargo/config.toml:6 | no | .cargo/config.toml:6 |  |  |
| OPENSSL_NO_VENDOR | Links the system OpenSSL instead of compiling it. | no | . | builds | atuin.nix:33 | no |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:282", "how": "literal"}, {"where": "script", "at": "atuin.nix:33", "how": "literal"}, {"where": "script", "at": "devenv.nix:265", "how": "literal"}]` |  |
| CARGO_TARGET_DIR | Folder of the build output. | no | . | builds | .buildkite/scripts/prune-target.sh:14 | no | .buildkite/scripts/prune-target.sh:14 | `[{"where": "script", "at": ".devcontainer/devcontainer.json:40", "how": "literal"}]` |  |
| CARGO_PROFILE_DEV_DEBUG | Leaves debug information out of CI's development builds. | no | . | builds | .buildkite/pipeline.yml:72 | no |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:72", "how": "literal"}]` |  |
| CARGO_PROFILE_TEST_DEBUG | Leaves debug information out of CI's test builds. | no | . | builds | .buildkite/pipeline.yml:73 | no |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:73", "how": "literal"}]` |  |
| CARGO_INCREMENTAL | Turns incremental builds off in CI. | no | . | builds | .buildkite/scripts/toolchain.sh:33 | no |  | `[{"where": "ci", "at": ".buildkite/scripts/toolchain.sh:33", "how": "literal"}]` |  |
| RUST_TOOLCHAIN | Toolchain a CI step installs. | no | . | prepares | .buildkite/scripts/toolchain.sh:60 | no | .buildkite/scripts/toolchain.sh:72 | `[{"where": "ci", "at": ".buildkite/pipeline.yml:104", "how": "literal"}, {"where": "ci", "at": ".buildkite/pipeline.yml:266", "how": "literal"}, {"where": "ci", "at": ".buildkite/pipeline.yml:312", "how": "literal"}]` |  |
| RUST_COMPONENTS | Extra rustup components of a CI step. | no | . | prepares | .buildkite/scripts/toolchain.sh:75 | no |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:279", "how": "literal"}, {"where": "ci", "at": ".buildkite/pipeline.yml:313", "how": "literal"}]` |  |
| CARGO_TOOLS | Prebuilt tools of a CI step. | no | . | prepares | .buildkite/scripts/toolchain.sh:83 | no |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:85", "how": "literal"}, {"where": "ci", "at": ".buildkite/pipeline.yml:105", "how": "literal"}, {"where": "ci", "at": ".buildkite/pipeline.yml:189", "how": "literal"}, {"where": "ci", "at": ".buildkite/pipeline.yml:211", "how": "literal"}, {"where": "ci", "at": ".buildkite/pipeline.yml:323", "how": "literal"}, {"where": "ci", "at": ".buildkite/pipeline.yml:377", "how": "literal"}]` |  |
| APT_PACKAGES | Extra Debian packages of a CI step. | no | . | prepares | .buildkite/scripts/toolchain.sh:38 | no |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:106", "how": "literal"}]` |  |
| BREW_PACKAGES | Homebrew packages of a CI step. | no | . | prepares | .buildkite/scripts/toolchain.sh:43 | no |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:190", "how": "literal"}]` |  |
| TEST_TMPDIR | Temporary folder of the tests. | no | . | tests | .buildkite/scripts/run-tests.sh:42 | no | .buildkite/scripts/run-tests.sh:42 | `[{"where": "ci", "at": ".buildkite/pipeline.yml:111", "how": "literal"}]` |  |
| NEXTEST_PROFILE | Profile of .config/nextest.toml. | no | . | tests | .buildkite/pipeline.yml:76 | no |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:76", "how": "literal"}, {"where": "script", "at": "devenv.nix:286", "how": "literal"}]` |  |
| NEXTEST_COMMAND | The nextest command the Test Engine glue runs. | no | . | tests | .buildkite/scripts/nextest-bktec.py:58 | yes |  | `[{"where": "ci", "at": ".buildkite/scripts/run-tests.sh:47", "how": "literal"}, {"where": "ci", "at": ".buildkite/pipeline.yml:378", "how": "literal"}]` |  |
| BUILDKITE_TEST_ENGINE_SUITE_SLUG | Suite of Buildkite Test Engine. | no | . | tests | .buildkite/pipeline.yml:58 | yes |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:58", "how": "literal"}]` |  |
| BUILDKITE_TEST_ENGINE_TEST_RUNNER | Runner kind of Buildkite Test Engine. | no | . | tests | .buildkite/pipeline.yml:59 | yes |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:59", "how": "literal"}]` |  |
| BUILDKITE_TEST_ENGINE_TEST_CMD | Command bktec runs on its share. | no | . | tests | .buildkite/pipeline.yml:60 | yes |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:60", "how": "literal"}]` |  |
| BUILDKITE_TEST_ENGINE_RESULT_PATH | File of the test results. | no | . | tests | .buildkite/scripts/nextest-bktec.py:99 | no |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:61", "how": "literal"}]` |  |
| BUILDKITE_TEST_ENGINE_SELECTOR_FILE | List of the tests to split. | no | . | tests | .buildkite/scripts/run-tests.sh:46 | yes |  | `[{"where": "ci", "at": ".buildkite/scripts/run-tests.sh:46", "how": "reference"}, {"where": "ci", "at": ".buildkite/pipeline.yml:379", "how": "literal"}]` |  |
| BUILDKITE_TEST_ENGINE_UPLOAD_RESULTS | Whether bktec uploads the results. | no | . | tests | .buildkite/scripts/lib.sh:78 | no |  | `[{"where": "ci", "at": ".buildkite/scripts/lib.sh:78", "how": "literal"}]` | upload of the test timings |
| RUSTDOCFLAGS | Makes documentation warnings fail. | no | . | builds | .buildkite/pipeline.yml:298 | no |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:298", "how": "literal"}, {"where": "script", "at": "devenv.nix:335", "how": "literal"}]` |  |
| SHELLCHECK_OPTS | Options of ShellCheck. | no | . | tests | .buildkite/pipeline.yml:457 | no |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:457", "how": "literal"}, {"where": "script", "at": "devenv.nix:345", "how": "literal"}]` |  |
| CACHIX_AUTH_TOKEN | Token of the Nix binary cache. | yes | . | builds | .buildkite/pipeline.yml:414 | yes |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:414", "how": "secret"}]` |  |
| ANTHROPIC_API_KEY | Key of the agent the demos run. | yes | . | release | .buildkite/scripts/demos.sh:49 | no |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:141", "how": "secret"}]` | the demos that run Claude Code |
| OPENAI_API_KEY | Key of the agent the threads demo runs. | yes | . | release | demos/rigs/threads.sh:23 | no |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:142", "how": "secret"}]` | the threads demo |
| ATUIN_BIN | The atuin the demos record. | no | . | release | demos/render.sh:24 | no | demos/render.sh:24 |  |  |
| ATUIN_SERVER_BIN | The server the threads demo starts. | no | . | release | demos/rigs/threads.sh:17 | no | demos/rigs/threads.sh:17 |  |  |
| BETAMAX | The betamax that records the demos. | no | . | release | demos/render.sh:30 | no | demos/render.sh:30 |  |  |
| CLAUDE_BIN | The Claude Code the demos run. | no | . | release | demos/rigs/common.sh:36 | no | demos/rigs/common.sh:36 |  |  |
| SYNC_PORT | Port of the threads demo's server. | no | . | release | demos/rigs/threads.sh:19 | no | demos/rigs/threads.sh:19 |  |  |
| SSH_PORT | Port of the threads demo's SSH daemon. | no | . | release | demos/rigs/threads.sh:19 | no | demos/rigs/threads.sh:19 |  |  |
| CLOUDFLARE_API_TOKEN | Token wrangler publishes the demos with. | yes | . | release | .buildkite/pipeline.yml:169 | yes |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:169", "how": "secret"}]` |  |
| CLOUDFLARE_ACCOUNT_ID | Account wrangler publishes the demos to. | no | . | release | .buildkite/pipeline.yml:171 | yes |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:171", "how": "literal"}]` |  |
| WRANGLER_SEND_METRICS | Turns wrangler's telemetry off. | no | . | release | .buildkite/pipeline.yml:172 | no |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:172", "how": "literal"}]` |  |
| MISE_NODE_VERSION | Node version wrangler runs on. | no | . | release | .buildkite/pipeline.yml:175 | yes |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:175", "how": "literal"}]` |  |
| GITHUB_TOKEN | Token of the WinGet submission; the workflows also hand the job's own token to the registry login and to dist. | yes | . | release, builds | .github/workflows/publish-winget.yml:44 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-winget.yml:44", "how": "secret"}]` |  |
| GH_TOKEN | Token of the gh command; the development container's entry point uses it to clone. | yes | . | release | .github/workflows/beta-release.yml:146 | yes |  | `[{"where": "ci", "at": ".github/workflows/beta-release.yml:146", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:57", "how": "secret"}]` |  |
| RELEASE_TOKEN | Token of the bot that pushes the beta's branch and tag. | yes | . | release | .github/workflows/beta-release.yml:154 | yes |  | `[{"where": "ci", "at": ".github/workflows/beta-release.yml:145", "how": "secret"}]` |  |
| KOMAC_VERSION | Version of the tool that submits to WinGet. | no | . | release | .github/workflows/publish-winget.yml:37 | yes | .github/workflows/publish-winget.yml:31 | `[{"where": "ci", "at": ".github/workflows/publish-winget.yml:31", "how": "literal"}]` |  |
| MKDOCS_GIT_COMMITTERS_ENABLED | Whether the documentation lists the committers. | no | atuin-cli-docs | builds, starts | docs/mkdocs.yml:71 | no | docs/mkdocs.yml:71 | `[{"where": "ci", "at": ".github/workflows/docs-main.yml:24", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docs-release.yml:20", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docs-release.yml:37", "how": "literal"}]` | committers on each page |
| MKDOCS_GIT_COMMITTERS_APIKEY | GitHub token the documentation reads the committers with. | yes | atuin-cli-docs | builds, starts | docs/mkdocs.yml:72 | no | docs/mkdocs.yml:72 | `[{"where": "ci", "at": ".github/workflows/docs-main.yml:25", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docs-release.yml:21", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docs-release.yml:38", "how": "secret"}]` | committers on each page |
| SBX_REPOS | Repositories the development container clones. | no | . | prepares | .devcontainer/entrypoint.sh:20 | no |  |  | clones in the development container |
| DOTFILES_REPO | Repository of dotfiles the development container installs. | no | . | prepares | .devcontainer/entrypoint.sh:42 | no |  |  | dotfiles in the development container |
| SYNCADDRESS | Sync address the devcontainer feature writes. | no | . | prepares | .devcontainer/features/atuin/install.sh:25 | no | .devcontainer/features/atuin/devcontainer-feature.json:9 |  |  |
| CLAUDE_CODE_OAUTH_TOKEN | Sign-in of the agent of the development container, named only in a comment. | yes | . | prepares | .devcontainer/Dockerfile:52 | no |  |  | Claude Code in the development container |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| atuin-server | CLI | form | prompt-username | Username and password of a self-hosted server, with an account anyone registers while the server's registration is open. | crates/atuin/src/command/client/account/login.rs:165 | crates/atuin-server/src/handlers/user.rs:220 | `{"from": "registration", "env": ["ATUIN_PASSWORD"], "at": "crates/atuin/src/command/client/account/register.rs:128"}` | History sync, Automatic sync, Background sync, Account status, Password change, Account deletion, Store replacement on the server, Store download |  |
| atuin-server | CLI | form | prompt-username | The same form, with an account the server operator creates by hand when registration is closed. | crates/atuin/src/command/client/account/login.rs:165 | crates/atuin-server/src/handlers/user.rs:220 | `{"from": "seed", "env": ["ATUIN_PASSWORD"], "at": "crates/atuin-server/src/admin/user.rs:65", "user": "alice", "documented_in": "docs/docs/self-hosting/server-setup.md:158"}` | History sync, Automatic sync, Background sync |  |
| atuin-server | CLI | form | prompt-username | The same form, with an account the end-to-end tests register on their in-process server, named after the temporary home. | crates/atuin/src/command/client/account/login.rs:165 | crates/atuin-server/src/handlers/user.rs:220 | `{"from": "fixture", "env": [], "at": "crates/atuin/tests/common/ai.rs:205"}` | tests of atuin |  |
| atuin-server |  | token | http::header::AUTHORIZATION | The session token of the Authorization: Token header, which the tests get by registering. | crates/atuin-server/src/router.rs:36 | crates/atuin-server/src/router.rs:59 | `{"from": "fixture", "env": [], "at": "crates/atuin-server/tests/sync.rs:37"}` | tests of atuin-server, History sync |  |
|  | CLI | external provider | HubAuthSession::start(hub_address) | Sign-in to the hosted service in the browser, confirmed with a code. | crates/atuin/src/command/client/account/login.rs:191 | crates/atuin-client/src/hub.rs:407 | `{"from": "external", "env": [], "at": "crates/atuin-client/src/hub.rs:128"}` | Sign-in, Account link to the hub, Team history upload, Team thread upload, MCP tool list refresh | Atuin Hub |
|  | CLI | form | client.login(username, &password, totp_code.as_ref()) | Username, password and a one-time code for the hosted service, without a browser. | crates/atuin/src/command/client/account/login.rs:111 | crates/atuin-client/src/auth.rs:311 | `{"from": "external", "env": ["ATUIN_PASSWORD"], "at": "crates/atuin-client/src/auth.rs:356"}` | Sign-in | Atuin Hub |
|  | Inline assistant | external provider | HubAuthSession::start(&hub_address) | The same sign-in, offered by the assistant when no hub session is saved. | crates/atuin-ai/src/commands/inline.rs:135 | crates/atuin-client/src/hub.rs:407 | `{"from": "external", "env": [], "at": "crates/atuin-client/src/hub.rs:128"}` | AI assistant chat | Atuin Hub |
|  | Inline assistant | token | settings.ai.api_token.clone() | An API token of the assistant's endpoint; an endpoint that asks for none can be used without it. | crates/atuin-ai/src/commands/inline.rs:56 | crates/atuin-ai/src/stream.rs:163 | `{"from": "external", "env": ["ATUIN_AI__API_TOKEN"], "at": "crates/atuin-client/src/settings.rs:767"}` | AI assistant chat | Atuin Hub |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The address of the sync server is a setting (sync_address, api.atuin.sh by default): every arrow from the Sync API client to the routes of the Sync server holds only when the user points the client at a server built from this repository. | The hosted service's code is not in the repository; the join is by method and path. |
| POST /api/v0/packfiles, POST /api/v0/packfiles/{id}/confirm and GET /api/v0/packfiles/{id}, with the presigned upload and download they return, are called by the Sync API client and offered by no route of the Sync server in this repository. | The server advertises no packfile capability (router.rs registers CapabilitiesCap and PageSizeCap only); the blob storage behind the presigned addresses is outside the repository, and a code comment names S3 without any configuration of it. |
| The Atuin for Teams uploads go to DEFAULT_SYNC_URL (api.atuin.sh), which the code calls the hosted hub: they are drawn to Atuin Sync by host name. | Which hosted service answers at each host name cannot be read from the repository. |
| LegacyAuthClient::register (crates/atuin-client/src/auth.rs:181) calls the registration of a self-hosted server and is not drawn: atuin register calls the registration of the Sync API client itself for such a server and the authentication client only for the hub. | Only a test reaches it with a self-hosted address (crates/atuin-server/tests/users.rs:107). |
| How a coding agent writes its session files is not drawn: the agents are programs of others, and the map starts where atuin reads their files. | No line of the repository writes them, except the restore of a synced thread (the rehydrate modules of the session readers), which Thread resume does not detail. |
| The two ends of the release that are not in the repository: what reacts to the /merge comment of the beta release (atuin-bot on the private monorepo called mono), and the service that serves install.sh at setup.atuin.sh. | Both are outside the repository. |
| The demos run Claude Code and Codex on the keys ANTHROPIC_API_KEY and OPENAI_API_KEY of the pipeline (.buildkite/pipeline.yml:141): the two model providers are not nodes. | The agents call them, not a line of this repository. |
| The refresh of the search index's frecency every 60 seconds (crates/atuin-daemon/src/components/search.rs:34), atuin daemon status, stop and restart, atuin store status, verify, compact, purge and rebuild, atuin history prune and dedup, atuin scripts list, get, edit and delete, atuin kv list, delete and rebuild, atuin workspace, atuin gen-completions, atuin contributors, external subcommands, and the hidden seasonal commands have no flow of their own. | Each is one read or one local call of a part that is already a node. |
| The routes /api/v0/login, /api/v0/register, /api/v0/account, /api/v0/account/password and /api/v0/account/link, /auth/cli, /auth/cli/code, /auth/cli/verify and /api/cli/chat, models and usage belong to Atuin Hub and have no handler here. | The hub is a hosted service outside the repository. |
| The gRPC services of the daemon are joined to their callers by the generated client methods (start_history, search, list_sessions); the generated code is not in the repository. | tonic-prost-build writes it into OUT_DIR at build time (crates/atuin-daemon/build.rs). |
| The schedule of the nightly Buildkite build and the triggers of the pipeline are not in the repository. | The pipeline's comment says they are set in the pipeline settings of Buildkite. |
| k8s/secrets.yaml was not opened and belongs to no node. | It is a file of secrets. |
| vendor/axoasset is a vendored copy of a third-party crate, patched in through [patch.crates-io] and outside the workspace; it is in packages and in no node. | Vendored. |
| .atuin, .claude, .greptile, .vale, .cargo, .nvim.lua, .atuin.lua, assets/icons, the root Markdown files, deny.toml, clippy.toml, Cross.toml and .fossier.db belong to no node. | Tooling of the repository, editor and agent configuration, images and documentation, not parts of the running product. |
| The logs (files under the Atuin home, and OpenTelemetry export with ATUIN_OTEL in the profiling-traced build) are not nodes. | Diagnostics; the OpenTelemetry exporter is compiled only with a non-default feature. |
| The address atuin update downloads from is not in the repository; the arrow to GitHub rests on the GitHub token the updater takes (ATUIN_GITHUB_TOKEN) and on the receipt of the installer GitHub Releases serves. | axoupdater, a third-party library, reads the address from the install receipt. |
| SQLite is the engine of every local database and one of the three the server accepts; it is a library linked into the binaries, so it has no node of its own. | A dependency is not a node; the files it writes are in the Data directory. |

### Of the graph

| what | class |
| --- | --- |
| the address of the sync server is a setting (sync_address): the twelve HTTP joins from the client hold by method and path, and only when the client is pointed at a server built from this repository; by default it is the hosted service | address_from_environment |
| paths are built by address.append and append_path on a Url: /user/{username} joins append(["user", username]), /account joins append(["account"]) | path_parameter |
| the packfile requests (POST /api/v0/packfiles, its confirm and GET) and their presigned addresses are offered by no route of this repository: they are external calls | outside_repository |
| the gRPC calls are joined by the method of HistoryClient, SearchClient and AiClient each caller uses; the caller is the line that uses the client, the request is sent in crates/atuin-daemon/src/client.rs; the generated stubs are not in the repository (tonic-prost-build writes them into OUT_DIR) | generated_code |
| AiClient::wait_for_sessions and rebuild_status send ListSessions as a probe from the same client: only the picker's use is listed as a caller of its own | indirect_call |
| GET / of the sync server has no caller in the product pointed at sync_address: the update check sends it to the fixed hosted address, and only a demo's script asks its own server for it; GET /metrics is called by a collector outside the repository | no_caller |
| HubService of atuin-octavo (atuin-octavo/proto) declares 38 calls; the repository is only a client of it and sends seven: InsertHistory, InsertHistoryOutput, DeleteHistory, InsertThreadMessages, ShareThreadWithOrgs, CloseThreadToOrgs and WhoAmI | outside_repository |
| the tests inside the crates' src folders (mod tests with rstest and proptest) are not listed one by one; every crate has some, and the list of test entry points holds the 29 files of the tests folders | not_enumerated |
| the keys of the client's settings (over a hundred, in settings.rs and settings/) can each be set by an ATUIN_ variable; the config list holds the ones that decide a flow | not_enumerated |
| the readers and writers of a store are named by the method of the store's type; the callers of the history and record stores that only pass through another method are not all listed | not_enumerated |
| vendor/axoasset is a vendored third-party crate with its own lockfile: it is a module because it has a manifest and tests, and no other module names it but through [patch.crates-io] | vendored |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| . | The root is a virtual workspace. | It holds no code; the two binaries are in crates/atuin and crates/atuin-server. | not_started |
| atuin-ai | A library. | Its interfaces are opened by subcommands of atuin. | not_started |
| atuin-client | A library. | It has no binary. | not_started |
| atuin-common | A library. | It has no binary. | not_started |
| atuin-daemon | A library. | The daemon is started by atuin daemon start, an entry of atuin. | not_started |
| atuin-domain | A library. | It has no binary. | not_started |
| atuin-dotfiles | A library. | It has no binary. | not_started |
| atuin-history | A library. | It has no binary. | not_started |
| atuin-kv | A library. | It has no binary. | not_started |
| atuin-octavo | A library. | It has no binary. | not_started |
| atuin-pty-proxy | A library. | The proxy is started by atuin pty-proxy. | not_started |
| atuin-scripts | A library. | It has no binary. | not_started |
| axoasset | A vendored library. | It has no binary. | not_started |
| atuin-cli-docs | The documentation has no tests. | No test file and no test command in docs. | no_tests |
| atuin-cli-docs | The Documentation site has no interface tests. | No browser test in the repository. | no_ui_tests |
| atuin | Setup and the Inline assistant have no test that drives them in a terminal. | The end-to-end tests open the search, its Inspect tab and the thread picker; these two have unit tests of their views. | no_ui_tests |
| atuin | No debug command is declared. | The development container lists a debugger extension and no launch configuration; attaching a debugger has no convention of the runtime. | no_debug |
| atuin-server | No debug command is declared. | No launch configuration in the repository; attaching a debugger has no convention of the runtime. | no_debug |
| atuin-cli-docs | No debug command is declared. | The site is generated by MkDocs; its only code is one macros file. | no_debug |
| atuin-cli-docs | The port of the documentation's preview. | No file names it; mkdocs serve uses its own default. | port_not_declared |
| . | cargo check in six forms (pipeline.yml:226-230, 246-251, 271), cargo clippy (290), cargo doc (303), cargo fmt (316), cargo deny check and its bans (329-335), cargo package (354), nix flake check (403), nix fmt (441), codespell (450), shellcheck (461), vale (476), the demos (demos.sh and demos-publish.sh), the devenv scripts ci-check, ci-clippy, ci-fmt, ci-deny, ci-docs, ci-vale, ci-codespell, ci-shellcheck and ci-msrv, dist plan and host, gh release create, komac, scripts/release.sh, vendor/vendor.sh, atuin-dev-reset and atuin-real. | Checks, linters, formatting, packaging, recordings, release and maintenance of the sandbox are none of the five kinds. | other_kind |
| atuin-server | cargo check -p atuin-server (pipeline.yml:228), the image build by depot/build-push-action (docker.yaml:69), and atuin-server admin user set-password and delete. | A check, a workflow action without command words, and administration are none of the five kinds. | other_kind |
| atuin-cli-docs | uv run mike deploy, set-default, list and delete (.github/actions), and the scripts of docs/scripts. | They build and publish in one command, to the gh-pages branch: release. | other_kind |
| atuin-ai | Whether render-tests.sh and replay-states.sh work: they run atuin-ai -- debug-render and atuin -- ai debug-render. | The crate atuin-ai has no binary and its Command has no debug-render at this commit, so their last step cannot run; they are no entries, only their builds are. | not_established |
| . | The full list of the client's variables: every setting of crates/atuin-client/src/settings.rs is also an ATUIN_ variable, more than a hundred keys. | The prefix reads them all (settings.rs:1773); environment lists those a file of the repository names. ATUIN_EXTRA_HEADERS__ followed by a header name can hold a credential. | not_established |
| . | Variables of the operating system or of other programs that the code only looks at are not listed: HOME, PATH, PATHEXT, SHELL, SHLVL, USER, PWD, TMPDIR, TMUX, LANG and LC_, SSH_CONNECTION, SSH_TTY, DISPLAY, WAYLAND_DISPLAY, LOCALAPPDATA, SystemRoot, BLE_, SYSTEMD_EXEC_PID, XPC_SERVICE_NAME, the variables Buildkite, GitHub Actions and Cargo set by themselves, OUT_DIR, and the variables between one shell script and its functions. | Nobody sets them to run the project. | not_established |
| atuin-server | Whether CONTRIBUTING's cargo run -- works as written, and the other starts that need a toolchain. | Nothing was run. | not_established |
| . | Where the Buildkite schedule, the pipeline's triggers, the mono pipeline, its CI image (ghcr.io/atuinsh/ci) and the cluster queues are defined. | The pipeline file refers to settings of Buildkite and to a private repository. | outside_repository |
| atuin-server | The values of the Kubernetes Secret atuin-secrets. | The manifest names its keys (k8s/atuin.yaml:21-25, 70-81); k8s/secrets.yaml was not opened. | outside_repository |
| . | The password of the CI's PostgreSQL, in .buildkite/scripts/start-postgres.sh:8 and in the address of .buildkite/pipeline.yml:107; the one of the devenv PostgreSQL, in devenv.nix:198 and devenv.nix:212. | Development credentials written in the scripts. | secret_in_source |
| atuin-server | The password in the default database address of the tests, crates/atuin-server/tests/common/mod.rs:21 and crates/atuin-server/tests/db_password_file.rs:11; example passwords in the commented addresses of crates/atuin-server/server.toml:13 and 15, and in the documentation (docs/docs/self-hosting/docker.md:64, kubernetes.md:22 and 26, server-setup.md:48). | Test and example credentials written in the source. | secret_in_source |
| atuin | The hosted service (Atuin Sync and Atuin Hub), Atuin for Teams and the default endpoint of the AI assistant. | They need an account of hub.atuin.sh; a self-hosted server covers sync, accounts and nothing of the rest. | external_account_required |
| . | The demos run Claude Code and Codex on real keys, and the release needs accounts of GitHub, Cloudflare, Cachix and crates.io. | The keys are secrets of the pipelines. | external_account_required |
