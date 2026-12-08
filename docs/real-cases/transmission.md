# Transmission (`transmission`)

Written by `python tests/references/case_pages.py` from the references in `examples/transmission/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/transmission/transmission |
| commit | 1a3c942d1eb589763cf42eaee36977c4cd328402 |
| licence | (GPL-2.0-only OR GPL-3.0-only) WITH OpenSSL-exception (project and core per COPYING, or any future license endorsed by Mnemosyne LLC); MIT (web/package.json and selected macosx, gtk, and libtransmission source files); GPL-2.0-only (selected web/src/*.js files); GPL-2.0-or-later (release/find-broken-translations.py); Zlib (third-party/madler-crcany and macosx/VDKQueue); BSD-3-Clause and LGPL-2.1-only on selected files |
| why | Cross-platform C++20/CMake BitTorrent client suite combining a shared core library (libtransmission) with a headless daemon, JSON-RPC 2.0 HTTP server, three native desktop GUIs (Qt, GTK 3/4, macOS Cocoa + QuickLook extension via CMake and Xcode), an esbuild-bundled browser Web UI, CLI utilities, and an Android Gradle/NDK wrapper. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 78 |
| flows | 25 |
| flow steps | 119 |
| modules | 29 |
| entry points | 69 |
| routes joined to callers | 66 |
| external calls | 20 |
| stores | 12 |
| declared commands | 22 |
| proposed commands | 21 |
| environment variables | 54 |
| of which secret | 5 |
| logins | 2 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Transmission | altro |  |  |  | Cross-platform BitTorrent client suite combining a C++20 core library, headless daemon, JSON-RPC 2.0 HTTP server, Web UI, three native desktop GUIs (Qt, GTK, macOS), CLI utilities, and an Android NDK library wrapper. | libtransmission, libtransmission-app, daemon, cli, utils, qt, gtk, macosx, web, android, po, dist, cmake, release, extras, tests, CMakeLists.txt, Transmission.xcodeproj | `[{"at": "CMakeLists.txt:24", "has": "project(transmission)"}, {"at": "README.md:3", "has": "Transmission is a fast, easy, and free BitTorrent client."}]` |  |  |  |  |  |  |
| BitTorrent core library | altro |  | Transmission |  | Shared C++20 static libraries implementing the BitTorrent protocol, peer swarm, DHT, LPD, UPnP/NAT-PMP, embedded libevent HTTP/JSON-RPC server, persistence, and shared GUI helpers. | libtransmission, libtransmission-app | `[{"at": "libtransmission/CMakeLists.txt:15", "has": "add_library(${TR_NAME} STATIC)"}, {"at": "libtransmission-app/CMakeLists.txt:6", "has": "add_library(${LIBNAME} STATIC)"}]` |  |  |  |  |  |  |
| Headless daemon | servizio o API |  | Transmission |  | Headless BitTorrent daemon process hosting libtransmission, the embedded RPC/Web HTTP server, watch-directory ingestion, PID file management, and systemd readiness notifications. | daemon | `[{"at": "daemon/CMakeLists.txt:1", "has": "add_executable(${TR_NAME}-daemon)"}, {"at": "daemon/daemon.cc:1088", "has": "int tr_main(int argc, char* argv[])"}]` |  |  |  |  |  |  |
| Web interface | applicazione |  | Transmission | Browser | Browser-based single-page BitTorrent client bundled with esbuild and served by the embedded HTTP server at /transmission/web/. | web | `[{"at": "web/package.json:2", "has": "\"name\": \"transmission-web\""}, {"at": "web/public_html/index.html:17", "has": "<title>Transmission Web Interface</title>"}]` |  |  |  |  |  |  |
| Qt desktop client | applicazione |  | Transmission | Desktop computer | Cross-platform Qt 5/6 desktop GUI supporting both an embedded local libtransmission session and remote JSON-RPC daemon control. | qt | `[{"at": "qt/CMakeLists.txt:234", "has": "add_executable(${TR_NAME}-qt WIN32)"}, {"at": "qt/main.cc:162", "has": "int tr_main(int argc, char** argv)"}]` |  |  |  |  |  |  |
| GTK desktop client | applicazione |  | Transmission | Desktop computer | Native GTKmm 3/4 desktop GUI hosting a local libtransmission session with Gettext translations, system tray integration, and FreeDesktop notifications. | gtk, po | `[{"at": "gtk/CMakeLists.txt:3", "has": "add_executable(${TR_NAME}-gtk WIN32)"}, {"at": "gtk/main.cc:69", "has": "int main(int argc, char** argv)"}]` |  |  |  |  |  |  |
| macOS desktop client | applicazione |  | Transmission | macOS computer | Native Objective-C++ AppKit macOS desktop application bundling a local libtransmission session, QuickLook .torrent preview extension, VDKQueue watcher, Bonjour publishing, and Sparkle auto-updates. | macosx | `[{"at": "macosx/CMakeLists.txt:36", "has": "add_executable(${TR_NAME}-mac MACOSX_BUNDLE)"}, {"at": "macosx/main.mm:15", "has": "int main(int argc, char** argv)"}]` |  |  |  |  |  |  |
| CLI utilities | altro |  | Transmission |  | Command-line tools for controlling a remote daemon (transmission-remote), creating/editing/inspecting .torrent files (create, edit, show), and legacy standalone downloading (transmission-cli). | utils, cli | `[{"at": "utils/CMakeLists.txt:1", "has": "foreach(P create edit remote show)"}, {"at": "cli/CMakeLists.txt:1", "has": "add_executable(${TR_NAME}-cli)"}]` |  |  |  |  |  |  |
| Android library wrapper | altro |  | Transmission | Android device | Android Gradle library module cross-compiling libtransmission for arm64-v8a via CMake externalNativeBuild, Android NDK, and vcpkg. | android, cmake/VcpkgAndroid.cmake | `[{"at": "android/build.gradle:12", "has": "apply plugin: \"com.android.library\""}, {"at": "android/build.gradle:43", "has": "path \"../CMakeLists.txt\""}]` |  |  |  |  |  |  |
| Build and release toolchain | altro |  | Transmission |  | CMake and Xcode build definitions, GoogleTest/QtTest/CTest suites, Windows WiX MSI packager, CI workflows, and formatting scripts. | CMakeLists.txt, Transmission.xcodeproj, cmake, dist, release, extras, tests, .github, appveyor.yml, code_style.sh, update-version-h.sh | `[{"at": "tests/CMakeLists.txt:13", "has": "add_custom_target(all-tests)"}, {"at": "dist/msi/CMakeLists.txt:116", "has": "add_custom_target(pack-msi"}]` |  |  |  |  |  |  |
| Session engine | funzionalità |  | BitTorrent core library |  | Central BitTorrent session coordinator managing active torrents, download/seed queues, bandwidth groups, statistics, and event loop thread lifecycle. | libtransmission/session.cc, libtransmission/session.h, libtransmission/session-thread.cc, libtransmission/torrents.cc, libtransmission/torrent.cc, libtransmission/torrent-ctor.cc, libtransmission/torrent-queue.cc, libtransmission/stats.cc | `[{"at": "libtransmission/session.cc:516", "has": "settings.json"}, {"at": "libtransmission/session.cc:1529", "has": "void session_load_torrents"}]` |  |  |  |  |  |  |
| RPC HTTP server | servizio o API |  | BitTorrent core library |  | Embedded libevent HTTP server listening on port 9091 by default, serving the static Web UI bundle and executing all 24 JSON-RPC 2.0 (plus legacy compat) methods. | libtransmission/rpc-server.cc, libtransmission/rpc-server.h, libtransmission/rpcimpl.cc, libtransmission/rpcimpl.h, libtransmission/api-compat.cc | `[{"at": "libtransmission/constants.h:21", "has": "TrDefaultRpcPort = 9091U"}, {"at": "libtransmission/rpc-server.cc:591", "has": "TrHttpServerRpcRelativePath"}, {"at": "libtransmission/rpcimpl.cc:2809", "has": "sync_handlers"}]` | GET /transmission/web/*, POST /transmission/rpc, OPTIONS /transmission/rpc |  |  |  |  |  |
| RPC authentication and host guard | autenticazione |  | BitTorrent core library |  | Enforces IP whitelist, anti-brute-force attempt limiting, HTTP Basic SSHA1 credential verification, Host header DNS-rebinding checks, and X-Transmission-Session-Id CSRF tokens. | libtransmission/rpc-server.cc, libtransmission/session-id.cc | `[{"at": "libtransmission/rpc-server.cc:490", "has": "bool is_authorized("}, {"at": "libtransmission/rpc-server.cc:483", "has": "bool test_session_id("}]` |  |  |  |  |  |  |
| Peer wire and swarm manager | funzionalità |  | BitTorrent core library |  | Manages peer connections over TCP and uTP on port 51413, MSE/PE encryption handshakes, piece requests, choking, PEX peer exchange, and BEP 55 holepunching. | libtransmission/peer-mgr.cc, libtransmission/peer-msgs.cc, libtransmission/peer-io.cc, libtransmission/peer-mse.cc, libtransmission/handshake.cc, libtransmission/peer-socket.cc, libtransmission/peer-socket-tcp.cc, libtransmission/peer-socket-utp.cc, libtransmission/tr-utp.cc, libtransmission/bep55-holepunch.cc, libtransmission/bandwidth.cc | `[{"at": "libtransmission/constants.h:19", "has": "TrDefaultPeerPort = 51413U"}, {"at": "libtransmission/peer-mgr.cc:1207", "has": "tr_peerMgrNew("}]` |  |  |  |  |  |  |
| Tracker announcer | lavoro a orario |  | BitTorrent core library |  | Scheduled upkeep worker sending periodic HTTP/HTTPS and UDP announce and scrape requests to BitTorrent trackers. | libtransmission/announcer.cc, libtransmission/announcer-http.cc, libtransmission/announcer-udp.cc, libtransmission/announce-list.cc | `[{"at": "libtransmission/announcer.cc:129", "has": "upkeep_timer_->start_repeating(UpkeepInterval)"}, {"at": "libtransmission/announcer-http.cc:260", "has": "void tr_tracker_http_announce("}]` |  |  |  |  |  |  |
| DHT and local peer discovery | lavoro a orario |  | BitTorrent core library |  | Periodic Kademlia UDP DHT bootstrapping/announcing and multicast Local Peer Discovery on 239.192.152.143:6771. | libtransmission/tr-dht.cc, libtransmission/tr-lpd.cc, libtransmission/tr-udp.cc | `[{"at": "libtransmission/tr-dht.cc:165", "has": "announce_timer_->start_repeating(1s)"}, {"at": "libtransmission/tr-lpd.cc:69", "has": "239.192.152.143:6771"}]` |  |  |  |  |  |  |
| Port forwarding manager | lavoro a orario |  | BitTorrent core library |  | Scheduled UPnP IGD and NAT-PMP client that maps and renews the BitTorrent listening port on the local router. | libtransmission/port-forwarding.cc, libtransmission/port-forwarding-upnp.cc, libtransmission/port-forwarding-natpmp.cc | `[{"at": "libtransmission/port-forwarding.cc:123", "has": "natpmp_->renewTime()"}, {"at": "libtransmission/port-forwarding-upnp.cc:175", "has": "UPNP_AddPortMapping("}]` |  |  |  |  |  |  |
| Web seed fetcher | funzionalità |  | BitTorrent core library |  | Downloads torrent file chunks via HTTP/HTTPS byte-range requests from BEP 19 web seed URLs using libcurl. | libtransmission/webseed.cc, libtransmission/web.cc | `[{"at": "libtransmission/webseed.cc:512", "has": "tor.session->fetch(std::move(options))"}, {"at": "libtransmission/webseed.cc:400", "has": "tr_ioWrite(*torrent"}]` |  |  |  |  |  |  |
| Storage and piece verifier | funzionalità |  | BitTorrent core library |  | Reads and writes torrent payload blocks on disk, manages open file handles and relocations, and hashes pieces in a background verification thread. | libtransmission/inout.cc, libtransmission/local-data.cc, libtransmission/open-files.cc, libtransmission/verify.cc, libtransmission/file-posix.cc, libtransmission/file-win32.cc, libtransmission/completion.cc, libtransmission/bitfield.cc | `[{"at": "libtransmission/inout.cc:275", "has": "tr_ioWrite("}, {"at": "libtransmission/verify.cc:167", "has": "verify_thread_func"}]` |  |  |  |  |  |  |
| Torrent metainfo and magnet builder | funzionalità |  | BitTorrent core library |  | Parses .torrent files and magnet URIs, exchanges BEP 9 ut_metadata from peers, and hashes local files to build new .torrent files. | libtransmission/makemeta.cc, libtransmission/torrent-metainfo.cc, libtransmission/magnet-metainfo.cc, libtransmission/torrent-magnet.cc | `[{"at": "libtransmission/makemeta.cc:377", "has": "tr_metainfo_builder::save("}, {"at": "utils/create.cc:214", "has": "tr_metainfo_builder(options.infile)"}]` |  |  |  |  |  |  |
| Blocklist engine | funzionalità |  | BitTorrent core library |  | Parses downloaded IP blocklists into sorted binary ranges (blocklist.bin) and filters blocked peer addresses. | libtransmission/blocklist.cc | `[{"at": "libtransmission/blocklist.cc:546", "has": "void Blocklists::load("}, {"at": "libtransmission/blocklist.cc:448", "has": "Blocklists::Blocklist::contains("}]` |  |  |  |  |  |  |
| Watch directory monitor | lavoro a orario |  | BitTorrent core library |  | Watches a configured directory via inotify, kqueue, Win32 directory handles, or periodic polling to auto-add .torrent and .magnet files. | libtransmission/watchdir.cc, libtransmission/watchdir-inotify.cc, libtransmission/watchdir-kqueue.cc, libtransmission/watchdir-win32.cc, libtransmission/watchdir-generic.cc | `[{"at": "libtransmission/watchdir-generic.cc:33", "has": "rescan_timer_->start_repeating(rescan_interval)"}, {"at": "daemon/daemon.cc:939", "has": "Watchdir::create("}]` |  |  |  |  |  |  |
| Alt-speed and session scheduler | lavoro a orario |  | BitTorrent core library |  | Periodic session timers updating scheduled turtle/alt-speed windows, advancing download/seed queues, and saving dirty torrent resume files. | libtransmission/session-alt-speeds.cc, libtransmission/session.cc | `[{"at": "libtransmission/session.cc:2199", "has": "save_timer_->start_repeating(SaveInterval)"}, {"at": "libtransmission/session-alt-speeds.cc:28", "has": "tr_session_alt_speeds::update_minutes()"}]` |  |  |  |  |  |  |
| Event hook script runner | funzionalità |  | BitTorrent core library |  | Asynchronously spawns user-configured scripts on torrent-added, torrent-done, and torrent-done-seeding events with TR_TORRENT_* environment variables. | libtransmission/subprocess-posix.cc, libtransmission/subprocess-win32.cc, libtransmission/torrent.cc | `[{"at": "libtransmission/torrent.cc:435", "has": "tr_spawn_async("}, {"at": "libtransmission/torrent.cc:448", "has": "void callScriptIfEnabled("}]` |  |  |  |  |  |  |
| Shared GUI helpers | funzionalità |  | BitTorrent core library |  | Shared C++ formatting, converter, display-mode, and tracker favicon caching templates used by the Qt and GTK desktop clients. | libtransmission-app | `[{"at": "libtransmission-app/CMakeLists.txt:6", "has": "add_library(${LIBNAME} STATIC)"}, {"at": "qt/FaviconCache.cc:7", "has": "#include <libtransmission-app/favicon-cache.h>"}]` |  |  |  |  |  |  |
| Config directory store | filesystem |  | BitTorrent core library |  | Per-instance Transmission configuration directory (TRANSMISSION_HOME or XDG/OS default) holding JSON settings, bandwidth groups, stats, DHT state, blocklists, and per-torrent metadata/resume files with an exclusive lock. | libtransmission/platform.cc, libtransmission/config-dir-lock.cc | `[{"at": "libtransmission/platform.cc:166", "has": "TRANSMISSION_HOME"}, {"at": "libtransmission/session.cc:2184", "has": "makeResumeDir(config_dir)"}]` |  |  |  |  |  |  |
| Session settings | entità |  | Config directory store | Config directory store | Persisted JSON configuration file (settings.json) storing RPC auth/whitelist, ports, directories, limits, and feature flags. | store:config_dir/settings.json, libtransmission/session-settings.h | `[{"at": "libtransmission/session.cc:516", "has": "settings.json"}, {"at": "libtransmission/session.cc:559", "has": "tr_variant_serde::json().to_file(settings, filename)"}]` |  |  |  |  |  |  |
| Bandwidth groups | entità |  | Config directory store | Config directory store | Persisted JSON definitions of named upload/download bandwidth groups (bandwidth-groups.json). | store:config_dir/bandwidth-groups.json, libtransmission/session.cc | `[{"at": "libtransmission/session.cc:75", "has": "bandwidth-groups.json"}, {"at": "libtransmission/session.cc:158", "has": "BandwidthGroupsFilename"}]` |  |  |  |  |  |  |
| Torrent resume state | entità |  | Config directory store | Config directory store | Per-torrent bencoded .resume files storing downloaded bitfield progress, file priorities, labels, queue position, and transfer totals. | store:config_dir/resume, libtransmission/resume.cc | `[{"at": "libtransmission/resume.cc:640", "has": "tr_variant_serde::benc()"}, {"at": "libtransmission/session.cc:740", "has": "tor->save_resume_file()"}]` |  |  |  |  |  |  |
| Torrent metadata archive | entità |  | Config directory store | Config directory store | Per-torrent .torrent and .magnet files persisted under the config directory's torrents/ folder. | store:config_dir/torrents, libtransmission/torrent-metainfo.cc | `[{"at": "libtransmission/session.cc:2185", "has": "makeTorrentDir(config_dir)"}, {"at": "libtransmission/session.cc:1524", "has": ".torrent"}]` |  |  |  |  |  |  |
| Transfer statistics | entità |  | Config directory store | Config directory store | Cumulative lifetime upload/download byte counts, session counts, and active seconds stored in stats.json. | store:config_dir/stats.json, libtransmission/stats.cc | `[{"at": "libtransmission/stats.cc:40", "has": "stats.json"}, {"at": "libtransmission/stats.cc:64", "has": "stats.json"}]` |  |  |  |  |  |  |
| DHT routing state | entità |  | Config directory store | Config directory store | Bencoded dht.dat file persisting the local DHT node ID and known IPv4/IPv6 bootstrap nodes across restarts. | store:config_dir/dht.dat, libtransmission/tr-dht.cc | `[{"at": "libtransmission/tr-dht.cc:145", "has": "dht.dat"}, {"at": "libtransmission/tr-dht.cc:475", "has": "state_filename_"}]` |  |  |  |  |  |  |
| IP blocklist database | entità |  | Config directory store | Config directory store | Compiled binary IPv4/IPv6 range tables (blocklists/blocklist.bin) used to block restricted peers. | store:config_dir/blocklists, libtransmission/blocklist.cc | `[{"at": "libtransmission/constants.h:15", "has": "blocklist.bin"}, {"at": "libtransmission/blocklist.cc:495", "has": "Blocklists::Blocklist::saveNew("}]` |  |  |  |  |  |  |
| Torrent payload files | filesystem |  | BitTorrent core library |  | Downloaded and seeded torrent payload files in download_dir and incomplete_dir on local disk. | libtransmission/inout.cc, libtransmission/local-data.cc | `[{"at": "libtransmission/inout.cc:247", "has": "tr_ioRead("}, {"at": "libtransmission/inout.cc:275", "has": "tr_ioWrite("}]` |  |  |  |  |  |  |
| Watched torrent folder | filesystem |  | BitTorrent core library |  | User-designated folder on disk monitored for newly dropped .torrent and .magnet files. | libtransmission/watchdir.cc | `[{"at": "daemon/daemon.cc:922", "has": "maybe add a watchdir"}]` |  |  |  |  |  |  |
| Daemon process and lifecycle | servizio o API |  | Headless daemon |  | Starts the libtransmission session with RPC enabled by default, handles POSIX SIGHUP config reloads and Win32 service events, and reports status via sd_notify. | daemon/daemon.cc, daemon/daemon-posix.cc, daemon/daemon-win32.cc | `[{"at": "daemon/daemon.cc:843", "has": "tr_sessionInit(config_dir_, true, settings_)"}, {"at": "daemon/daemon.cc:994", "has": "sd_notify(0, \"READY=1\\n\")"}]` |  |  |  |  |  |  |
| Daemon PID file | filesystem |  | Headless daemon |  | Optional PID file written on daemon startup and removed on clean shutdown when --pid-file is configured. | daemon/daemon.cc | `[{"at": "daemon/daemon.cc:895", "has": "Saved pidfile"}]` |  |  |  |  |  |  |
| Web torrent list and toolbar | schermata |  | Web interface | Browser | Main Web UI screen displaying the filterable torrent list, toolbar controls, turtle speed toggle, and drag-and-drop upload target. | web/public_html/index.html, web/src/main.js, web/src/transmission.js, web/src/torrent-row.js, web/src/action-manager.js, web/src/context-menu.js, web/src/overflow-menu.js | `[{"at": "web/public_html/index.html:21", "has": "<div id=\"mainwin\">"}, {"at": "web/src/transmission.js:900", "has": "addTorrentByUrl"}]` |  |  |  |  |  |  |
| Web torrent inspector | schermata |  | Web interface | Browser | Side panel showing selected torrent metadata, peers, trackers, and interactive file priority and download toggles. | web/src/inspector.js, web/src/file-row.js | `[{"at": "web/src/inspector.js:943", "has": "controller.changeFileCommand("}]` |  |  |  |  |  |  |
| Web dialogs and preferences | schermata |  | Web interface | Browser | Modal dialogs for adding torrents, editing session preferences, checking peer port reachability, updating blocklists, moving data, renaming files, and viewing statistics. | web/src/open-dialog.js, web/src/prefs-dialog.js, web/src/move-dialog.js, web/src/remove-dialog.js, web/src/rename-dialog.js, web/src/labels-dialog.js, web/src/statistics-dialog.js, web/src/about-dialog.js, web/src/shortcuts-dialog.js, web/src/alert-dialog.js | `[{"at": "web/src/open-dialog.js:84", "has": "method: 'torrent_add'"}, {"at": "web/src/prefs-dialog.js:51", "has": "this.remote.checkPort("}]` |  |  |  |  |  |  |
| Web RPC client | funzionalità |  | Web interface |  | Browser fetch client posting JSON-RPC 2.0 requests to ../rpc with automatic 409 X-Transmission-Session-Id retry handling. | web/src/remote.js, web/src/prefs.js | `[{"at": "web/src/remote.js:55", "has": "fetch(RPC._Root,"}, {"at": "web/src/remote.js:364", "has": "X-Transmission-Session-Id"}]` |  |  |  |  |  |  |
| Built web assets bundle | filesystem |  | Web interface |  | Prebuilt minified JS and CSS web assets compiled by esbuild from web/src and web/assets into web/public_html. | web/public_html/transmission-app.js, web/public_html/transmission-app.css, web/esbuild.mjs | `[{"at": "web/esbuild.mjs:14", "has": "outfile: './public_html/transmission-app.js'"}]` |  |  |  |  |  |  |
| Qt main window | schermata |  | Qt desktop client | Desktop computer | Primary Qt desktop window with torrent list, filter bar, menus, speed controls, and system tray notifications. | qt/MainWindow.cc, qt/MainWindow.ui, qt/TorrentView.cc, qt/TorrentModel.cc, qt/FilterBar.cc, qt/Application.cc, qt/main.cc | `[{"at": "qt/MainWindow.cc:121", "has": "MainWindow::openTorrent"}, {"at": "qt/Application.cc:49", "has": "org.freedesktop.Notifications"}]` |  |  |  |  |  |  |
| Qt torrent details and dialogs | schermata |  | Qt desktop client | Desktop computer | Qt dialogs for torrent properties, add options, torrent file creation, data relocation, and transfer statistics. | qt/DetailsDialog.cc, qt/DetailsDialog.ui, qt/OptionsDialog.cc, qt/MakeDialog.cc, qt/RelocateDialog.cc, qt/StatsDialog.cc, qt/AboutDialog.cc, qt/LicenseDialog.cc | `[{"at": "qt/MainWindow.cc:531", "has": "new RelocateDialog"}, {"at": "qt/MakeDialog.cc:170", "has": "void MakeDialog::makeTorrent()"}]` |  |  |  |  |  |  |
| Qt preferences and session dialog | schermata |  | Qt desktop client | Desktop computer | Qt preferences editor and session connection dialog switching between local embedded mode and authenticated remote daemon mode. | qt/PrefsDialog.cc, qt/PrefsDialog.ui, qt/SessionDialog.cc, qt/SessionDialog.ui | `[{"at": "qt/SessionDialog.cc:58", "has": "remoteSessionRadio"}, {"at": "qt/PrefsDialog.cc:247", "has": "PrefsDialog::initRemoteTab()"}]` |  |  |  |  |  |  |
| Qt session and RPC client | funzionalità |  | Qt desktop client |  | Dispatches Qt client operations either in-process via tr_rpc_request_exec or over HTTP POST to a remote Transmission RPC server. | qt/Session.cc, qt/RpcClient.cc, qt/RpcQueue.cc, qt/WatchDir.cc, qt/Prefs.cc, qt/FaviconCache.cc | `[{"at": "qt/RpcClient.cc:100", "has": "if (session_ != nullptr)"}, {"at": "qt/RpcClient.cc:139", "has": "nam_->post(req, body)"}]` |  |  |  |  |  |  |
| Qt desktop interop | funzionalità |  | Qt desktop client |  | Single-instance desktop IPC forwarding torrent URIs via D-Bus on Unix and COM/ActiveX on Windows. | qt/InteropHelper.cc, qt/DBusInteropHelper.cc, qt/ComInteropHelper.cc, qt/InteropObject.cc | `[{"at": "qt/DBusInteropHelper.cc:42", "has": "com.transmissionbt.Transmission"}, {"at": "qt/ComInteropHelper.cc:27", "has": "Transmission.QtClient"}]` |  |  |  |  |  |  |
| GTK main window | schermata |  | GTK desktop client | Desktop computer | GTKmm 3/4 main window with torrent list, filter bar, status controls, and optional AppIndicator system tray icon. | gtk/MainWindow.cc, gtk/ui/gtk4/MainWindow.ui, gtk/ui/gtk3/MainWindow.ui, gtk/FilterBar.cc, gtk/SystemTrayIcon.cc, gtk/Application.cc, gtk/main.cc | `[{"at": "gtk/Application.cc:607", "has": "tr_sessionInit(config_dir_, true, gtr_pref_get_all())"}]` |  |  |  |  |  |  |
| GTK torrent details and dialogs | schermata |  | GTK desktop client | Desktop computer | GTK dialogs for torrent details, add options, torrent creation, data relocation, statistics, and message log inspection. | gtk/DetailsDialog.cc, gtk/OptionsDialog.cc, gtk/MakeDialog.cc, gtk/RelocateDialog.cc, gtk/StatsDialog.cc, gtk/MessageLogWindow.cc, gtk/Dialogs.cc, gtk/FileList.cc | `[{"at": "gtk/OptionsDialog.cc:175", "has": "tr_torrentNew("}]` |  |  |  |  |  |  |
| GTK preferences dialog | schermata |  | GTK desktop client | Desktop computer | GTK settings dialog configuring peer ports, speed schedules, privacy/blocklists, and remote RPC access. | gtk/PrefsDialog.cc, gtk/Prefs.cc | `[{"at": "gtk/PrefsDialog.cc:594", "has": "core_->blocklist_update()"}, {"at": "gtk/PrefsDialog.cc:1027", "has": "core_->port_test("}]` |  |  |  |  |  |  |
| GTK session controller | funzionalità |  | GTK desktop client |  | Bridges GTK UI actions to the embedded libtransmission session, executes in-process RPC calls for port tests and blocklist updates, and sends FreeDesktop notifications. | gtk/Session.cc, gtk/Notify.cc, gtk/FaviconCache.cc, gtk/Actions.cc | `[{"at": "gtk/Session.cc:1215", "has": "tr_rpc_request_exec(session_, req"}, {"at": "gtk/Notify.cc:39", "has": "org.freedesktop.Notifications"}]` |  |  |  |  |  |  |
| macOS main window and controller | schermata |  | macOS desktop client | macOS computer | Main AppKit window and application delegate managing the local libtransmission session, torrent table, Dock badge, and macOS UserNotifications. | macosx/Controller.mm, macosx/Base.lproj/MainMenu.xib, macosx/TorrentTableView.mm, macosx/FilterBarController.mm, macosx/StatusBarController.mm, macosx/main.mm | `[{"at": "macosx/Controller.mm:515", "has": "tr_sessionInit(default_config_dir, YES, settings)"}, {"at": "macosx/Controller.mm:2709", "has": "UNUserNotificationCenter"}]` |  |  |  |  |  |  |
| macOS inspector and creation windows | schermata |  | macOS desktop client | macOS computer | AppKit sheets and inspector windows for adding torrents/magnets, inspecting peers/trackers/files, creating .torrent files, and viewing stats. | macosx/InfoWindowController.mm, macosx/CreatorWindowController.mm, macosx/AddWindowController.mm, macosx/AddMagnetWindowController.mm, macosx/StatsWindowController.mm, macosx/MessageWindowController.mm, macosx/URLSheetWindowController.mm | `[{"at": "macosx/CreatorWindowController.mm:96", "has": "tr_metainfo_builder"}]` |  |  |  |  |  |  |
| macOS preferences and services | schermata |  | macOS desktop client | macOS computer | macOS preferences window and native helpers for Sparkle update checks, direct port checking, scheduled blocklist downloads, and Bonjour web service advertisement. | macosx/PrefsController.mm, macosx/GroupsPrefsController.mm, macosx/PortChecker.mm, macosx/BlocklistDownloader.mm, macosx/BlocklistScheduler.mm, macosx/BonjourController.mm, macosx/PowerManager.mm, macosx/SparkleProxy.mm | `[{"at": "macosx/PortChecker.mm:71", "has": "https://portcheck.transmissionbt.com/"}, {"at": "macosx/BonjourController.mm:45", "has": "_http._tcp."}]` |  |  |  |  |  |  |
| macOS QuickLook extension | schermata |  | macOS desktop client | macOS computer | macOS Finder QuickLook .appex extension parsing .torrent files via libtransmission to render an HTML preview. | macosx/QuickLookExtension | `[{"at": "macosx/QuickLookExtension/PreviewProvider.mm:68", "has": "providePreviewForFileRequest:"}, {"at": "macosx/QuickLookExtension/PreviewProvider.mm:86", "has": "tr_torrent_metainfo"}]` |  |  |  |  |  |  |
| macOS kqueue file watcher | funzionalità |  | macOS desktop client |  | Objective-C kqueue wrapper monitoring macOS watch folders for newly added .torrent files. | macosx/VDKQueue | `[{"at": "macosx/Controller.mm:587", "has": "[[VDKQueue alloc] init]"}, {"at": "macosx/Controller.mm:3630", "has": "VDKQueue:"}]` |  |  |  |  |  |  |
| Remote control CLI | funzionalità |  | CLI utilities |  | Command-line JSON-RPC 2.0 client (transmission-remote) controlling a local or remote daemon over HTTP or Unix socket via libcurl. | utils/remote.cc | `[{"at": "utils/remote.cc:3623", "has": "int tr_main(int argc, char* argv[])"}, {"at": "utils/remote.cc:2458", "has": "CURLOPT_URL, rpcurl_http.c_str()"}]` |  |  |  |  |  |  |
| Torrent file utilities | funzionalità |  | CLI utilities |  | Standalone CLI tools to create (transmission-create), edit tracker URLs in (transmission-edit), and inspect/scrape (transmission-show) .torrent files. | utils/create.cc, utils/edit.cc, utils/show.cc | `[{"at": "utils/create.cc:214", "has": "tr_metainfo_builder"}, {"at": "utils/show.cc:441", "has": "tr_torrent_metainfo"}]` |  |  |  |  |  |  |
| Standalone legacy CLI | funzionalità |  | CLI utilities |  | Deprecated single-torrent standalone command-line client (transmission-cli) embedding libtransmission directly. | cli/cli.cc | `[{"at": "cli/cli.cc:327", "has": "int tr_main(int argc, char* argv[])"}, {"at": "cli/cli.cc:364", "has": "tr_sessionInit(config_dir, false, settings)"}]` |  |  |  |  |  |  |
| Torrent user | attore | external |  |  | Person adding, monitoring, prioritizing, creating, and inspecting torrents via the Web UI, desktop clients, or CLI tools. |  | `[{"at": "web/public_html/index.html:17", "has": "<title>Transmission Web Interface</title>"}]` |  | web/public_html/index.html:17, qt/MainWindow.cc:121 |  |  |  |  |
| Server administrator | attore | external |  |  | Operator running transmission-daemon on a server or router and managing it through transmission-remote, settings.json, SIGHUP, and watch folders. |  | `[{"at": "daemon/daemon.cc:1088", "has": "int tr_main(int argc, char* argv[])"}]` |  | daemon/daemon.cc:1088, utils/remote.cc:3623 |  |  |  |  |
| Developer | attore | external |  |  | Contributor building, testing, formatting, and packaging Transmission across platforms. |  | `[{"at": "code_style.sh:1", "has": "#!/usr/bin/env bash"}]` |  | .github/workflows/actions.yml:3, code_style.sh:1 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser hosting the Transmission Web UI served at /transmission/web/. |  | `[{"at": "web/public_html/index.html:1", "has": "<!doctype html>"}]` |  | web/public_html/index.html:1 |  |  |  |  |
| Desktop computer | dispositivo | external |  |  | Linux, BSD, or Windows desktop machine running the Qt or GTK Transmission client. |  | `[{"at": "qt/CMakeLists.txt:234", "has": "add_executable(${TR_NAME}-qt WIN32)"}]` |  | qt/CMakeLists.txt:234, gtk/CMakeLists.txt:3 |  |  |  |  |
| macOS computer | dispositivo | external |  |  | macOS 12+ computer running the native AppKit Transmission.app bundle and Finder QuickLook extension. |  | `[{"at": "macosx/CMakeLists.txt:36", "has": "add_executable(${TR_NAME}-mac MACOSX_BUNDLE)"}]` |  | macosx/CMakeLists.txt:1, macosx/CMakeLists.txt:36 |  |  |  |  |
| Android device | dispositivo | external |  |  | Android arm64-v8a device hosting an app that links the Android library wrapper. |  | `[{"at": "android/build.gradle:26", "has": "namespace \"com.transmissionbt.transmission\""}]` |  | android/build.gradle:25 |  |  |  |  |
| BitTorrent peers | servizio o API | external |  |  | Remote BitTorrent peers in the swarm transferring torrent piece blocks and metadata. |  | `[{"at": "libtransmission/peer-mgr.cc:1207", "has": "tr_peerMgrNew("}]` |  | libtransmission/peer-mgr.cc:1207, libtransmission/peer-msgs.cc:1926 | piattaforma di integrazione | remote peer-to-peer swarm exchanging pieces, metadata, PEX, and holepunch rendezvous | TCP and uTP BitTorrent peer wire protocol with MSE/PE encryption |  |
| BitTorrent trackers | servizio o API | external |  |  | External HTTP/HTTPS and UDP BitTorrent tracker servers providing peer lists and scrape counts. |  | `[{"at": "libtransmission/announcer-http.cc:260", "has": "void tr_tracker_http_announce("}]` |  | libtransmission/announcer-http.cc:260, libtransmission/announcer-udp.cc:1 | piattaforma di integrazione | swarm peer discovery and transfer statistics coordination | HTTP/HTTPS and UDP announce and scrape requests |  |
| BitTorrent DHT network | servizio o API | external |  |  | Global BitTorrent Mainline DHT overlay network used to find peers without a tracker. |  | `[{"at": "libtransmission/tr-dht.cc:145", "has": "dht.dat"}]` |  | libtransmission/tr-dht.cc:145 | piattaforma di integrazione | trackerless peer discovery via Kademlia DHT | UDP DHT RPC messages |  |
| Web seed servers | servizio o API | external |  |  | External HTTP/HTTPS web servers serving torrent payload files directly as BEP 19 web seeds. |  | `[{"at": "libtransmission/webseed.cc:512", "has": "tor.session->fetch(std::move(options))"}]` |  | libtransmission/webseed.cc:512 | piattaforma di integrazione | HTTP/HTTPS file piece download mirrors | HTTP byte-range GET requests via libcurl |  |
| UPnP and NAT-PMP router | servizio o API | external |  |  | Local LAN gateway router accepting automatic port-forwarding leases. |  | `[{"at": "libtransmission/port-forwarding-upnp.cc:175", "has": "UPNP_AddPortMapping("}]` |  | libtransmission/port-forwarding-upnp.cc:175, libtransmission/port-forwarding-natpmp.cc:107 | provider | local network gateway port mapping for incoming peer traffic | UPnP IGD SOAP and NAT-PMP UDP requests |  |
| Transmission port check service | servizio o API | external |  |  | Transmission-hosted web service probing whether the client's listening peer port is reachable from the internet. |  | `[{"at": "libtransmission/rpcimpl.cc:1530", "has": "https://portcheck.transmissionbt.com/"}]` |  | libtransmission/rpcimpl.cc:1530, macosx/PortChecker.mm:71 | provider | external TCP reachability check for the configured BitTorrent peer port | HTTPS GET requests to portcheck.transmissionbt.com |  |
| Blocklist feed servers | servizio o API | external |  |  | User-configured HTTP/HTTPS servers hosting IP range blocklist files. |  | `[{"at": "libtransmission/rpcimpl.cc:1658", "has": "session->fetch("}]` |  | libtransmission/rpcimpl.cc:1658, macosx/BlocklistDownloader.mm:183 | piattaforma di integrazione | source of third-party IP peer blocklist files | HTTP/HTTPS downloads parsed into blocklist.bin |  |
| Sparkle update server | servizio o API | external |  |  | Transmission Appcast server at update.transmissionbt.com queried by Sparkle in the macOS client. |  | `[{"at": "macosx/Info.plist.in:87", "has": "https://update.transmissionbt.com/appcast.xml"}]` |  | macosx/Info.plist.in:87 | provider | macOS release feed for automatic application updates | HTTPS Appcast XML polling via Sparkle framework |  |
| Host desktop notification and IPC services | servizio o API | external |  |  | Operating-system services receiving desktop notifications, daemon readiness heartbeats, and single-instance IPC calls. |  | `[{"at": "gtk/Notify.cc:39", "has": "org.freedesktop.Notifications"}]` |  | daemon/daemon.cc:994, gtk/Notify.cc:39, qt/DBusInteropHelper.cc:42, macosx/BonjourController.mm:45 | provider | OS notifications, systemd lifecycle signalling, single-instance IPC, and Bonjour discovery | FreeDesktop D-Bus, systemd sd_notify, Windows COM, macOS UserNotifications and Bonjour mDNS |  |
| User completion hook script | servizio o API | external |  |  | External user script (such as the sample email notification script) invoked by libtransmission on torrent lifecycle events. |  | `[{"at": "libtransmission/torrent.cc:435", "has": "tr_spawn_async("}]` |  | libtransmission/torrent.cc:435, extras/send-email-when-torrent-done.sh:51 | piattaforma di integrazione | user-configured external script executed on torrent add or completion | asynchronous subprocess execution with TR_TORRENT_* environment variables |  |
| Github Actions | servizio o API | external |  |  | GitHub Actions CI running CMake, Xcode, Gradle, and npm builds and CTest suites across Linux, macOS, Windows, BSD, and Android. |  | `[{"at": ".github/workflows/actions.yml:130", "has": "sanitizer-tests-ubuntu:"}]` |  | .github/workflows/actions.yml:1, .github/workflows/webapp.yml:1 | provider | multi-platform continuous integration, sanitizer testing, and Web UI verification | GitHub Actions workflows in .github/workflows/ | github.actions |
| AppVeyor | servizio o API | external |  |  | AppVeyor CI building, testing, and archiving Windows x86/x64 Qt 5/6 releases. |  | `[{"at": "appveyor.yml:14", "has": "APPVEYOR_BUILD_WORKER_IMAGE: Visual Studio 2022"}]` |  | appveyor.yml:14 | provider | Windows MSVC continuous integration and MSI packaging | AppVeyor CI configuration in appveyor.yml | appveyor |

## 4. Flows

### RPC Basic authentication and session handshake

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, tecnico |
| nodes | Torrent user, Web RPC client, RPC HTTP server, RPC authentication and host guard, Session settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Web RPC client | POST /transmission/rpc with optional Basic auth and X-Transmission-Session-Id |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Web RPC client | session CSRF token cached and RPC request authorized |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Torrent user | Web RPC client | browser session loading Web UI and triggering initial RPC call | attiva | web/public_html/index.html:16 | transmission-app.js |
| 2 | Web RPC client | RPC HTTP server | POST /transmission/rpc JSON-RPC request with optional Basic credentials and session header | chiama | web/src/remote.js:55 | fetch(RPC._Root, |
| 3 | Session settings | RPC authentication and host guard | RPC username, SSHA1 salted password, IP whitelist, host whitelist, and anti-brute-force limit | legge | libtransmission/rpc-server.cc:512 | tr_ssha1_matches(server->settings().salted_password, password) |
| 4 | RPC HTTP server | RPC authentication and host guard | incoming HTTP request headers and peer address for authorization and CSRF verification | chiama | libtransmission/rpc-server.cc:570 | is_authorized(server, evhttp_find_header(input_headers, "Authorization")) |
| 5 | RPC authentication and host guard | Web RPC client | 401 Basic challenge or 409 X-Transmission-Session-Id token triggering automatic retry | trasferisce | libtransmission/rpc-server.cc:638 | TrRpcSessionIdHeader |

### Qt remote daemon connection

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Torrent user, Qt preferences and session dialog, Qt session and RPC client, RPC HTTP server, RPC authentication and host guard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Qt preferences and session dialog | Remote session radio button and authentication checkbox in SessionDialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Qt session and RPC client | Qt client bound to remote daemon RPC endpoint |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Torrent user | Qt preferences and session dialog | remote host, port, RPC path, and authentication credentials | attiva | qt/SessionDialog.cc:58 | remoteSessionRadio |
| 2 | Qt preferences and session dialog | Qt session and RPC client | remote session URL and credentials on dialog acceptance | chiama | qt/SessionDialog.cc:14 | void SessionDialog::accept() |
| 3 | Qt session and RPC client | RPC HTTP server | authenticated HTTP POST JSON-RPC request via QNetworkAccessManager | chiama | qt/RpcClient.cc:139 | nam_->post(req, body) |
| 4 | RPC HTTP server | RPC authentication and host guard | Basic authorization header and X-Transmission-Session-Id validation | chiama | libtransmission/rpc-server.cc:635 | test_session_id(server, req) |

### Web UI torrent addition and control

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Torrent user, Web torrent list and toolbar, Web dialogs and preferences, Web RPC client, RPC HTTP server, Session engine, Torrent metadata archive, Torrent resume state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web torrent list and toolbar | Toolbar Open, Start, Stop, Delete buttons and drag-drop upload area |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Torrent metadata archive | torrent metadata persisted in torrents/ |
| state change | Torrent resume state | torrent resume file saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Torrent user | Web torrent list and toolbar | click on Open, Start, Stop, or Delete toolbar actions | attiva | web/public_html/index.html:27 | data-action="open-torrent" |
| 2 | Web torrent list and toolbar | Web dialogs and preferences | open torrent dialog with .torrent file or magnet URL | chiama | web/src/transmission.js:154 | new OpenDialog(this, this.remote) |
| 3 | Web dialogs and preferences | Web RPC client | torrent_add JSON-RPC payload with metainfo or URL | chiama | web/src/open-dialog.js:91 | remote.sendRequest(o, |
| 4 | Web torrent list and toolbar | Web RPC client | torrent_start, torrent_stop, torrent_remove, or queue_move_* request | chiama | web/src/transmission.js:1108 | this.remote.startTorrents( |
| 5 | Web RPC client | RPC HTTP server | POST /transmission/rpc JSON-RPC 2.0 request | chiama | web/src/remote.js:299 | method: 'torrent_add' |
| 6 | RPC HTTP server | Session engine | dispatch torrentAdd or torrent lifecycle handler | chiama | libtransmission/rpcimpl.cc:2837 | TR_KEY_torrent_add |
| 7 | Session engine | Torrent metadata archive | persisted .torrent or .magnet copy in torrents/ folder | scrive | libtransmission/torrent.cc:1000 | ctor.save(file_path, &error) |
| 8 | Session engine | Torrent resume state | initial or updated .resume bencoded state file | scrive | libtransmission/torrent.cc:1771 | void tr_torrent::save_resume_file() |

### Web UI torrent inspection and file priority update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Torrent user, Web torrent inspector, Web RPC client, RPC HTTP server, Session engine, Torrent resume state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web torrent inspector | File download checkbox and priority selector in Web inspector |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Torrent resume state | updated file priorities persisted in .resume |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Torrent user | Web torrent inspector | toggle file download selection or priority in inspector Files tab | attiva | web/src/inspector.js:940 | _changeFileCommand(fileIndices, command) |
| 2 | Web torrent inspector | Web RPC client | torrent_set file wanted/unwanted or priority indices | chiama | web/src/remote.js:207 | method: 'torrent_set' |
| 3 | Web RPC client | RPC HTTP server | POST /transmission/rpc torrent_set and torrent_get refresh | chiama | web/src/remote.js:169 | method: 'torrent_get' |
| 4 | RPC HTTP server | Session engine | apply file priority and wanted flags on torrent | chiama | libtransmission/rpcimpl.cc:2824 | TR_KEY_torrent_set |
| 5 | Session engine | Torrent resume state | updated per-file priority and wanted arrays persisted to .resume | scrive | libtransmission/resume.cc:983 | save_file_priorities(map, tor) |

### Qt desktop torrent addition and management

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Torrent user, Qt main window, Qt torrent details and dialogs, Qt session and RPC client, RPC HTTP server, Session engine, Torrent metadata archive |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Qt main window | Open File, Add URL, and torrent action menus in Qt MainWindow |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Torrent metadata archive | added torrent stored in local or remote session config dir |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Torrent user | Qt main window | open .torrent file, magnet URL, or torrent action in Qt UI | attiva | qt/MainWindow.cc:121 | MainWindow::openTorrent |
| 2 | Qt main window | Qt torrent details and dialogs | display add options, details, or relocate dialog | chiama | qt/MainWindow.cc:531 | new RelocateDialog |
| 3 | Qt torrent details and dialogs | Qt session and RPC client | queue torrent_add, torrent_set, or torrent_set_location request | chiama | qt/Session.cc:938 | exec(TR_KEY_torrent_add, args_dict) |
| 4 | Qt session and RPC client | RPC HTTP server | in-process tr_rpc_request_exec or remote HTTP POST JSON-RPC call | chiama | qt/RpcClient.cc:102 | sendLocalRequest(req, promise, id) |
| 5 | RPC HTTP server | Session engine | add or mutate torrent state in session | chiama | libtransmission/rpcimpl.cc:2930 | func(session, *params, data) |
| 6 | Session engine | Torrent metadata archive | persisted torrent metadata file | scrive | libtransmission/torrent.cc:1000 | ctor.save(file_path, &error) |

### GTK desktop torrent addition and management

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Torrent user, GTK main window, GTK torrent details and dialogs, GTK session controller, Session engine, Torrent metadata archive |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | GTK main window | GTK application open action and OptionsDialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Torrent metadata archive | torrent added and persisted by embedded session |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Torrent user | GTK main window | open torrent file or URL from GTK main window | attiva | gtk/Application.cc:715 | Gtk::Application( |
| 2 | GTK main window | GTK torrent details and dialogs | confirm torrent add options in OptionsDialog | chiama | gtk/Application.cc:1105 | OptionsDialog::create(*wind_, core_ |
| 3 | GTK torrent details and dialogs | GTK session controller | register newly created torrent in GTK session model | chiama | gtk/OptionsDialog.cc:113 | core_->add_torrent(Torrent::create(tor_), false) |
| 4 | GTK session controller | Session engine | create and start torrent in embedded libtransmission session | chiama | gtk/Session.cc:698 | tr_torrent* const tor = tr_torrentNew(ctor, nullptr) |
| 5 | Session engine | Torrent metadata archive | persisted .torrent file in config directory | scrive | libtransmission/torrent.cc:1000 | ctor.save(file_path, &error) |

### macOS desktop torrent addition and management

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Torrent user, macOS main window and controller, macOS kqueue file watcher, Watched torrent folder, Session engine, Torrent metadata archive |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | macOS main window and controller | AppKit open file/URL action in Transmission.app |
| evento del sistema operativo | Watched torrent folder | kqueue file creation event in macOS auto-add directory |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Torrent metadata archive | torrent loaded and persisted in macOS session |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Torrent user | macOS main window and controller | open .torrent file or magnet link in Transmission.app | attiva | macosx/Controller.mm:1246 | auto metainfo = tr_torrent_metainfo{} |
| 2 | Watched torrent folder | macOS kqueue file watcher | kqueue write notification for newly dropped .torrent file | legge | macosx/PrefsController.mm:161 | VDKQueueNotifyAboutWrite |
| 3 | macOS kqueue file watcher | macOS main window and controller | VDKQueue path callback for auto-add folder | chiama | macosx/Controller.mm:3630 | VDKQueue:(VDKQueue*)queue receivedNotification: |
| 4 | macOS main window and controller | Session engine | initialize session and construct torrent in embedded libtransmission | chiama | macosx/Controller.mm:515 | tr_sessionInit(default_config_dir, YES, settings) |
| 5 | Session engine | Torrent metadata archive | saved .torrent metadata copy | scrive | libtransmission/torrent.cc:1000 | ctor.save(file_path, &error) |

### CLI remote daemon administration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Server administrator, Remote control CLI, RPC HTTP server, Session engine, Session settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Remote control CLI | transmission-remote invocation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session settings | remote daemon session state or settings updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server administrator | Remote control CLI | transmission-remote flags for torrent or session operations and optional TR_AUTH credentials | attiva | utils/remote.cc:3623 | int tr_main(int argc, char* argv[]) |
| 2 | Remote control CLI | RPC HTTP server | HTTP/Unix-socket POST JSON-RPC 2.0 request via libcurl | chiama | utils/remote.cc:2458 | CURLOPT_URL, rpcurl_http.c_str() |
| 3 | RPC HTTP server | Session engine | execute torrent_*, session_*, group_get, or session_close method | chiama | libtransmission/rpcimpl.cc:2817 | TR_KEY_session_close |
| 4 | Session engine | Session settings | persisted session configuration changes on session_set | scrive | libtransmission/session.cc:559 | tr_variant_serde::json().to_file(settings, filename) |

### Torrent file creation, editing, and inspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Torrent user, Torrent file utilities, Torrent metainfo and magnet builder, Torrent payload files, BitTorrent trackers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Torrent file utilities | transmission-create, transmission-edit, or transmission-show CLI command |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Torrent payload files | .torrent metainfo file created or modified on disk |
| external message | BitTorrent trackers | optional scrape query sent when --scrape is passed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Torrent user | Torrent file utilities | CLI invocation of transmission-create, transmission-edit, or transmission-show | attiva | utils/create.cc:143 | int tr_main(int argc, char* argv[]) |
| 2 | Torrent payload files | Torrent metainfo and magnet builder | source files hashed into SHA-1/SHA-256 torrent piece digests | legge | utils/create.cc:214 | tr_metainfo_builder(options.infile) |
| 3 | Torrent file utilities | Torrent metainfo and magnet builder | parse, edit, or build .torrent bencoded metainfo | chiama | utils/show.cc:441 | auto metainfo = tr_torrent_metainfo{} |
| 4 | Torrent metainfo and magnet builder | Torrent payload files | written .torrent file on disk | scrive | utils/create.cc:290 | builder.save(options.outfile, &error) |
| 5 | Torrent file utilities | BitTorrent trackers | optional tracker scrape query from transmission-show --scrape | chiama | utils/show.cc:316 | void doScrape(tr_torrent_metainfo const& metainfo) |

### Peer-to-peer piece download and verification

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | BitTorrent peers, Peer wire and swarm manager, Storage and piece verifier, Torrent payload files, Transfer statistics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | BitTorrent peers | incoming or outgoing TCP/uTP peer wire connection on peer port |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Torrent payload files | verified torrent piece data written to disk |
| state change | Transfer statistics | cumulative byte counters recorded in stats.json |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | BitTorrent peers | Peer wire and swarm manager | TCP/uTP peer wire protocol blocks, bitfields, PEX, and metadata | trasferisce | libtransmission/peer-mgr.cc:1648 | tr_peerMgrAddIncoming( |
| 2 | Peer wire and swarm manager | Storage and piece verifier | received 16 KiB torrent blocks for disk write and piece verification | chiama | libtransmission/peer-msgs.cc:1926 | tr_ioWrite(tor_, session->openFiles() |
| 3 | Storage and piece verifier | Torrent payload files | written payload blocks in incomplete_dir or download_dir | scrive | libtransmission/inout.cc:275 | tr_ioWrite( |
| 4 | Torrent payload files | Storage and piece verifier | payload blocks read back for SHA verification and peer seeding | legge | libtransmission/peer-msgs.cc:2230 | tr_ioRead( |
| 5 | Peer wire and swarm manager | Transfer statistics | accumulated downloaded and uploaded byte counters | scrive | libtransmission/stats.cc:64 | stats.json |

### Web seed HTTP piece download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Session engine, Web seed fetcher, Web seed servers, Storage and piece verifier, Torrent payload files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Session engine | Web seed idle_timer_ polling for needed torrent blocks |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Torrent payload files | web-seeded torrent blocks written to local storage |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Session engine | Web seed fetcher | idle timer triggering next contiguous piece chunk request | attiva | libtransmission/webseed.cc:186 | idle_timer_->start_repeating(IdleTimerInterval) |
| 2 | Web seed fetcher | Web seed servers | HTTP/HTTPS byte-range GET request via libcurl | chiama | libtransmission/webseed.cc:512 | tor.session->fetch(std::move(options)) |
| 3 | Web seed fetcher | Storage and piece verifier | fetched HTTP chunk blocks | chiama | libtransmission/webseed.cc:400 | tr_ioWrite(*torrent, session->openFiles(), loc, buf) |
| 4 | Storage and piece verifier | Torrent payload files | written payload blocks | scrive | libtransmission/inout.cc:275 | tr_ioWrite( |

### macOS QuickLook torrent file preview

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Torrent user, macOS QuickLook extension, Torrent metainfo and magnet builder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | macOS QuickLook extension | QuickLook QLFilePreviewRequest from macOS Finder |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | macOS QuickLook extension | rendered HTML preview of .torrent metadata |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Torrent user | macOS QuickLook extension | Finder QuickLook preview request on a .torrent file | attiva | macosx/QuickLookExtension/PreviewProvider.mm:68 | providePreviewForFileRequest: |
| 2 | macOS QuickLook extension | Torrent metainfo and magnet builder | parse .torrent metainfo for file tree, trackers, and sizes | chiama | macosx/QuickLookExtension/PreviewProvider.mm:86 | auto metainfo = tr_torrent_metainfo{} |

### Periodic session and resume state persistence

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo, dati |
| nodes | Alt-speed and session scheduler, Session engine, Torrent resume state, Session settings, Bandwidth groups, Transfer statistics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Alt-speed and session scheduler | Periodic save_timer_, queue_timer_, and now_timer_ ticks in tr_session |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Torrent resume state | dirty .resume files saved |
| state change | Session settings | settings.json saved |
| state change | Bandwidth groups | bandwidth-groups.json saved |
| state change | Transfer statistics | stats.json saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Alt-speed and session scheduler | Session engine | periodic save timer, queue tick, and alt-speed minute schedule update | attiva | libtransmission/session.cc:2199 | save_timer_->start_repeating(SaveInterval) |
| 2 | Session engine | Torrent resume state | dirty torrent .resume files flushed to disk | scrive | libtransmission/session.cc:740 | tor->save_resume_file() |
| 3 | Session engine | Session settings | current session settings written to settings.json on save or shutdown | scrive | libtransmission/session.cc:559 | tr_variant_serde::json().to_file(settings, filename) |
| 4 | Session engine | Bandwidth groups | bandwidth group definitions persisted to bandwidth-groups.json | scrive | libtransmission/session.cc:158 | BandwidthGroupsFilename |
| 5 | Session engine | Transfer statistics | lifetime upload/download statistics flushed to stats.json | scrive | libtransmission/stats.cc:64 | stats.json |

### Torrent data relocation and file renaming

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Torrent user, Web dialogs and preferences, Web RPC client, RPC HTTP server, Session engine, Storage and piece verifier, Torrent payload files, Torrent resume state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web dialogs and preferences | Move and Rename dialogs in Web UI |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Torrent payload files | payload files moved or renamed on local disk |
| state change | Torrent resume state | updated paths recorded in .resume |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Torrent user | Web dialogs and preferences | new target folder or renamed file path in move/rename dialog | attiva | web/src/move-dialog.js:54 | this.remote.moveTorrents(ids, path) |
| 2 | Web dialogs and preferences | Web RPC client | torrent_set_location or torrent_rename_path RPC invocation | chiama | web/src/remote.js:247 | 'torrent_set_location' |
| 3 | Web RPC client | RPC HTTP server | POST /transmission/rpc move or rename request | chiama | web/src/remote.js:130 | method: 'torrent_rename_path' |
| 4 | RPC HTTP server | Session engine | dispatch torrentSetLocation or torrentRenamePath handler | chiama | libtransmission/rpcimpl.cc:1426 | torrentSetLocation( |
| 5 | Session engine | Storage and piece verifier | move payload files or rename path on filesystem | chiama | libtransmission/torrent.cc:1172 | void tr_torrentSetLocation( |
| 6 | Storage and piece verifier | Torrent payload files | relocated or renamed torrent files on disk | scrive | libtransmission/torrent.cc:2538 | void tr_torrentRenamePath( |
| 7 | Session engine | Torrent resume state | updated filenames and download location persisted in .resume | scrive | libtransmission/resume.cc:991 | save_filenames(map, tor) |

### Tracker announcement and peer discovery

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Tracker announcer, BitTorrent trackers, Peer wire and swarm manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Tracker announcer | upkeep_timer_ repeating schedule in tr_announcer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Peer wire and swarm manager | new tracker-supplied peers added to swarm pool |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tracker announcer | BitTorrent trackers | periodic HTTP/HTTPS and UDP announce and scrape requests | chiama | libtransmission/announcer.cc:200 | tr_tracker_http_announce(session, request |
| 2 | BitTorrent trackers | Tracker announcer | compact peer list, interval, and seeder/leecher counts | trasferisce | libtransmission/announcer-http.cc:289 | session->fetch(std::move(opt)) |
| 3 | Tracker announcer | Peer wire and swarm manager | discovered peer endpoints injected into torrent swarm | chiama | libtransmission/peer-mgr.cc:1672 | tr_peerMgrAddPex( |

### DHT and local peer discovery

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo, hardware |
| nodes | DHT and local peer discovery, DHT routing state, BitTorrent DHT network, Peer wire and swarm manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | DHT and local peer discovery | DHT bootstrap/announce timers and LPD announce_timer_ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | DHT routing state | dht.dat updated with known DHT nodes |
| state change | Peer wire and swarm manager | trackerless and LAN peers added to swarm |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | DHT routing state | DHT and local peer discovery | saved node ID and bootstrap nodes loaded from dht.dat | legge | libtransmission/tr-dht.cc:490 | tr_variant_serde::benc().parse_file(filename) |
| 2 | DHT and local peer discovery | BitTorrent DHT network | UDP Kademlia DHT bootstrap, get_peers, announce_peer, and LPD multicast beacons | chiama | libtransmission/tr-dht.cc:165 | announce_timer_->start_repeating(1s) |
| 3 | DHT and local peer discovery | DHT routing state | updated routing table snapshot persisted to dht.dat | scrive | libtransmission/tr-dht.cc:475 | tr_variant_serde::benc().to_file( |
| 4 | DHT and local peer discovery | Peer wire and swarm manager | DHT and LAN LPD discovered peer addresses | chiama | libtransmission/session.cc:245 | session_.torrents().get(info_hash) |

### UPnP and NAT-PMP router port forwarding

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo, hardware |
| nodes | Port forwarding manager, UPnP and NAT-PMP router |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Port forwarding manager | Port-forwarding startup probe and NAT-PMP lease renewal timer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | UPnP and NAT-PMP router | incoming peer port forwarded on local gateway router |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Port forwarding manager | UPnP and NAT-PMP router | UPnP IGD AddPortMapping SOAP call for TCP/UDP peer port | chiama | libtransmission/port-forwarding-upnp.cc:175 | UPNP_AddPortMapping( |
| 2 | Port forwarding manager | UPnP and NAT-PMP router | NAT-PMP port mapping and periodic lease renewal UDP packet | chiama | libtransmission/port-forwarding-natpmp.cc:107 | sendnewportmappingrequest( |

### External peer port reachability test

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Torrent user, Web dialogs and preferences, Web RPC client, RPC HTTP server, Transmission port check service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web dialogs and preferences | Preferences Network tab port reachability check |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Transmission port check service | port reachability probed and open/closed status returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Torrent user | Web dialogs and preferences | open Network preferences tab triggering peer port check | attiva | web/src/prefs-dialog.js:45 | _checkPort() |
| 2 | Web dialogs and preferences | Web RPC client | port_test RPC call for IPv4/IPv6 peer port | chiama | web/src/prefs-dialog.js:51 | this.remote.checkPort( |
| 3 | Web RPC client | RPC HTTP server | POST /transmission/rpc port_test request | chiama | web/src/remote.js:118 | method: 'port_test' |
| 4 | RPC HTTP server | Transmission port check service | HTTPS GET to https://portcheck.transmissionbt.com/<port> | chiama | libtransmission/rpcimpl.cc:1530 | https://portcheck.transmissionbt.com/ |

### IP blocklist update and peer filtering

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, operativo |
| nodes | Torrent user, Web dialogs and preferences, Web RPC client, RPC HTTP server, Blocklist feed servers, Blocklist engine, IP blocklist database, Peer wire and swarm manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web dialogs and preferences | Update blocklist button in Preferences |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | IP blocklist database | blocklists/blocklist.bin regenerated with new IP rules |
| state change | Peer wire and swarm manager | blocked peer addresses denied connection |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Torrent user | Web dialogs and preferences | click Update blocklist button in Preferences | attiva | web/src/prefs-dialog.js:795 | this.remote.updateBlocklist() |
| 2 | Web dialogs and preferences | Web RPC client | blocklist_update JSON-RPC call | chiama | web/src/remote.js:322 | method: 'blocklist_update' |
| 3 | Web RPC client | RPC HTTP server | POST /transmission/rpc blocklist_update request | chiama | libtransmission/rpcimpl.cc:2835 | TR_KEY_blocklist_update |
| 4 | RPC HTTP server | Blocklist feed servers | HTTP/HTTPS download of configured blocklist URL | chiama | libtransmission/rpcimpl.cc:1658 | session->fetch( |
| 5 | RPC HTTP server | Blocklist engine | downloaded blocklist text file passed to tr_blocklistSetContent | chiama | libtransmission/rpcimpl.cc:1645 | tr_blocklistSetContent(session, filename) |
| 6 | Blocklist engine | IP blocklist database | compiled sorted binary IP ranges saved to blocklist.bin | scrive | libtransmission/blocklist.cc:495 | Blocklists::Blocklist::saveNew( |
| 7 | IP blocklist database | Blocklist engine | memory-mapped IP ranges checked per peer address | legge | libtransmission/blocklist.cc:448 | Blocklists::Blocklist::contains( |
| 8 | Blocklist engine | Peer wire and swarm manager | block decision rejecting restricted peer IPs | trasferisce | libtransmission/peer-mgr.cc:1209 | session->blocklist() |

### Torrent event hook script execution

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Session engine, Event hook script runner, User completion hook script |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Session engine | Torrent added, download completed, or seeding completed state transition |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | User completion hook script | external user hook script spawned asynchronously |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Session engine | Event hook script runner | torrent-added, torrent-done, or torrent-done-seeding lifecycle event | attiva | libtransmission/torrent.cc:448 | void callScriptIfEnabled( |
| 2 | Event hook script runner | User completion hook script | asynchronous subprocess spawn with TR_TORRENT_ID, TR_TORRENT_NAME, TR_TORRENT_DIR, and TR_TORRENT_HASH | chiama | libtransmission/torrent.cc:435 | tr_spawn_async( |

### Desktop completion notifications and single-instance interop

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Session engine, GTK session controller, Qt desktop interop, macOS main window and controller, Host desktop notification and IPC services |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Session engine | Torrent download/seeding completion callback |
| avvio di un processo | Qt desktop interop | Secondary Qt client invocation forwarding torrent arguments |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Host desktop notification and IPC services | OS notification displayed or URI delegated to running instance |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Session engine | GTK session controller | torrent completion callback in GTK client | attiva | gtk/Session.cc:553 | tr_sessionSetCompletenessCallback( |
| 2 | GTK session controller | Host desktop notification and IPC services | org.freedesktop.Notifications D-Bus desktop alert | chiama | gtk/Notify.cc:39 | org.freedesktop.Notifications |
| 3 | Qt desktop interop | Host desktop notification and IPC services | single-instance D-Bus (com.transmissionbt.Transmission) or Windows COM forwarding | chiama | qt/DBusInteropHelper.cc:42 | com.transmissionbt.Transmission |
| 4 | macOS main window and controller | Host desktop notification and IPC services | UNUserNotificationCenter torrent alert and Bonjour _http._tcp service advertisement | chiama | macosx/Controller.mm:2709 | UNUserNotificationCenter |

### Daemon startup, watch directory auto-add, and SIGHUP reload

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Server administrator, Daemon process and lifecycle, Session settings, Daemon PID file, Watch directory monitor, Watched torrent folder, Session engine, Host desktop notification and IPC services |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Daemon process and lifecycle | transmission-daemon process start or SIGHUP signal |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Daemon PID file | PID file written on disk |
| external message | Host desktop notification and IPC services | systemd readiness and status updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server administrator | Daemon process and lifecycle | start transmission-daemon with CLI options or send SIGHUP reload signal | attiva | daemon/daemon.cc:1088 | int tr_main(int argc, char* argv[]) |
| 2 | Session settings | Daemon process and lifecycle | settings.json loaded on startup and reloaded on SIGHUP | legge | daemon/daemon.cc:810 | tr_sessionSet(my_session_, load_settings(config_dir)) |
| 3 | Daemon process and lifecycle | Daemon PID file | daemon process ID written when --pid-file is configured | scrive | daemon/daemon.cc:895 | Saved pidfile |
| 4 | Daemon process and lifecycle | Session engine | initialize embedded libtransmission session with RPC server enabled | chiama | daemon/daemon.cc:843 | tr_sessionInit(config_dir_, true, settings_) |
| 5 | Daemon process and lifecycle | Watch directory monitor | register watch directory monitor for auto-adding torrents | chiama | daemon/daemon.cc:939 | Watchdir::create( |
| 6 | Watched torrent folder | Watch directory monitor | newly dropped .torrent and .magnet files detected via inotify, kqueue, Win32, or polling | legge | libtransmission/watchdir-generic.cc:33 | rescan_timer_->start_repeating(rescan_interval) |
| 7 | Watch directory monitor | Session engine | construct and add discovered torrent to session | chiama | daemon/daemon.cc:949 | tr_ctorSetPaused(ctor |
| 8 | Daemon process and lifecycle | Host desktop notification and IPC services | systemd READY=1, STATUS=..., and MAINPID notifications via sd_notify | chiama | daemon/daemon.cc:994 | sd_notify(0, "READY=1\n") |

### Session preferences and bandwidth group configuration

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Server administrator, Web dialogs and preferences, Web RPC client, RPC HTTP server, Session engine, Session settings, Bandwidth groups |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web dialogs and preferences | Preferences dialog settings form in Web UI |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session settings | updated configuration persisted to settings.json |
| state change | Bandwidth groups | bandwidth groups persisted to bandwidth-groups.json |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server administrator | Web dialogs and preferences | speed limits, peer port, RPC, and queue settings edits | attiva | web/src/prefs-dialog.js:120 | this.remote.savePrefs( |
| 2 | Web dialogs and preferences | Web RPC client | session_set parameters payload | chiama | web/src/remote.js:312 | method: 'session_set' |
| 3 | Web RPC client | RPC HTTP server | POST /transmission/rpc session_set or group_set request | chiama | libtransmission/rpcimpl.cc:2819 | TR_KEY_session_set |
| 4 | RPC HTTP server | Session engine | apply updated session settings or bandwidth group limits | chiama | libtransmission/rpcimpl.cc:1957 | groupSet( |
| 5 | Session engine | Session settings | persisted settings.json update | scrive | libtransmission/session.cc:559 | tr_variant_serde::json().to_file(settings, filename) |
| 6 | Session engine | Bandwidth groups | persisted bandwidth-groups.json update | scrive | libtransmission/session.cc:158 | BandwidthGroupsFilename |

### macOS automatic update check via Sparkle

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Torrent user, macOS main window and controller, macOS preferences and services, Sparkle update server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | macOS main window and controller | Sparkle Check for Updates menu item and background updater |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Sparkle update server | latest macOS release metadata fetched from Appcast feed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Torrent user | macOS main window and controller | check for updates menu action or scheduled Sparkle poll | attiva | macosx/Controller.mm:379 | SPUStandardUpdaterController* fUpdaterController |
| 2 | macOS main window and controller | macOS preferences and services | Sparkle updater invocation or unsigned dev proxy fallback | chiama | macosx/SparkleProxy.mm:15 | SPUStandardUpdaterController_checkForUpdates |
| 3 | macOS preferences and services | Sparkle update server | HTTPS Appcast XML check against https://update.transmissionbt.com/appcast.xml | chiama | macosx/Info.plist.in:87 | https://update.transmissionbt.com/appcast.xml |

### Multi-platform CI build, test, and Web UI bundle check

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, AppVeyor, Build and release toolchain, Built web assets bundle |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Push or pull_request trigger on GitHub |
| evento del repository | AppVeyor | Branch push trigger on AppVeyor |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Built web assets bundle | binaries tested, MSI/tarball artifacts built, and generated Web UI assets checked or refreshed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | git push or pull request triggering actions.yml and webapp.yml | attiva | .github/workflows/actions.yml:3 | push: |
| 2 | Developer | AppVeyor | branch push triggering Windows x86/x64 Qt 5/6 CI matrix | attiva | appveyor.yml:14 | APPVEYOR_BUILD_WORKER_IMAGE: Visual Studio 2022 |
| 3 | Github Actions | Build and release toolchain | CMake/Ninja, Xcode, Android Gradle, and CTest build and test jobs | chiama | .github/workflows/actions.yml:178 | cmake --build obj --config Debug --target all-tests |
| 4 | AppVeyor | Build and release toolchain | release/windows/main.ps1 build and test execution | chiama | appveyor.yml:102 | -Mode Test |
| 5 | Build and release toolchain | Built web assets bundle | esbuild verification and automated regeneration of web/public_html/transmission-app.{js,css} | scrive | .github/workflows/webapp.yml:142 | npm --prefix web run build |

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
| cmake-target | libtransmission | libtransmission/CMakeLists.txt |
| cmake-target | libtransmission-app | libtransmission-app/CMakeLists.txt |
| cmake-target | daemon | daemon/CMakeLists.txt |
| cmake-target | cli | cli/CMakeLists.txt |
| cmake-target | utils | utils/CMakeLists.txt |
| cmake-target | qt | qt/CMakeLists.txt |
| cmake-target | gtk | gtk/CMakeLists.txt |
| cmake-target | macosx | macosx/CMakeLists.txt |
| cmake-target | macosx/QuickLookExtension | macosx/QuickLookExtension/CMakeLists.txt |
| cmake-target | macosx/VDKQueue | macosx/VDKQueue/CMakeLists.txt |
| npm-package | web | web/package.json |
| gradle-project | android | android/build.gradle |
| xcode-target | . | Transmission.xcodeproj/project.pbxproj |
| cmake-target | tests/libtransmission | tests/libtransmission/CMakeLists.txt |
| cmake-target | tests/libtransmission-app | tests/libtransmission-app/CMakeLists.txt |
| cmake-target | tests/qt | tests/qt/CMakeLists.txt |
| cmake-target | third-party/madler-crcany | third-party/madler-crcany/CMakeLists.txt |
| cmake-target | third-party/wildmat | third-party/wildmat/CMakeLists.txt |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| transmission | module | library |  | no | libtransmission | cmake | libtransmission/CMakeLists.txt |  | c++, objective-c++ | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}, {"tool": "c++", "version": "20", "declared_in": "CMakeLists.txt"}]` | cpp20, cmake, libevent, libcurl, openssl, wolfssl, mbedtls, commoncrypto, libdeflate, libutp, dht, miniupnpc, libnatpmp, rapidjson, fmt, fast_float, sigslot, small, utfcpp, wide-integer, libb64, libpsl, gettext | libtransmission, the core BitTorrent engine library (sessions, peers, trackers, DHT, RPC server) shared by every Transmission client. |
| transmission-app | module | library |  | no | libtransmission-app | cmake | libtransmission-app/CMakeLists.txt |  | c++ | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}, {"tool": "c++", "version": "20", "declared_in": "CMakeLists.txt"}]` | cpp20, cmake, fmt | Helper library with application-level settings and conversions shared by the Qt and GTK clients. |
| transmission-daemon | module | service |  | yes | daemon | cmake | daemon/CMakeLists.txt |  | c++ | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}, {"tool": "c++", "version": "20", "declared_in": "CMakeLists.txt"}]` | cpp20, cmake, libevent, systemd, fmt | Headless BitTorrent daemon that runs a libtransmission session and serves the RPC interface and Web UI. |
| transmission-cli | module | cli |  | yes | cli | cmake | cli/CMakeLists.txt |  | c++ | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}, {"tool": "c++", "version": "20", "declared_in": "CMakeLists.txt"}]` | cpp20, cmake, fmt | Deprecated command-line client that downloads a single torrent. |
| transmission-create | module | cli |  | yes | utils | cmake | utils/CMakeLists.txt |  | c++ | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}, {"tool": "c++", "version": "20", "declared_in": "CMakeLists.txt"}]` | cpp20, cmake, libcurl, libevent, fmt | Command-line tool that creates .torrent files. |
| transmission-edit | module | cli |  | yes | utils | cmake | utils/CMakeLists.txt |  | c++ | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}, {"tool": "c++", "version": "20", "declared_in": "CMakeLists.txt"}]` | cpp20, cmake, libcurl, libevent, fmt | Command-line tool that edits the announce URLs of .torrent files. |
| transmission-remote | module | cli |  | yes | utils | cmake | utils/CMakeLists.txt |  | c++ | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}, {"tool": "c++", "version": "20", "declared_in": "CMakeLists.txt"}]` | cpp20, cmake, libcurl, libevent, fmt, json-rpc | Command-line remote control for a Transmission daemon or client over RPC. |
| transmission-show | module | cli |  | yes | utils | cmake | utils/CMakeLists.txt |  | c++ | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}, {"tool": "c++", "version": "20", "declared_in": "CMakeLists.txt"}]` | cpp20, cmake, libcurl, libevent, fmt | Command-line tool that prints the metadata of a .torrent file or magnet link. |
| transmission-qt-lib | module | library |  | no | qt | cmake | qt/CMakeLists.txt |  | c++, objective-c++, xml | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}, {"tool": "c++", "version": "20", "declared_in": "CMakeLists.txt"}]` | cpp20, cmake, qt5, qt6, dbus, com, json-rpc | Static library with the dialogs, models and RPC client of the Qt desktop client. |
| transmission-qt | module | app | desktop | yes | qt | cmake | qt/CMakeLists.txt |  | c++ | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}, {"tool": "c++", "version": "20", "declared_in": "CMakeLists.txt"}]` | cpp20, cmake, qt5, qt6 | Qt desktop BitTorrent client, the executable built on transmission-qt-lib. |
| transmission-gtk | module | app | desktop | yes | gtk | cmake | gtk/CMakeLists.txt |  | c++, xml | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}, {"tool": "c++", "version": "20", "declared_in": "CMakeLists.txt"}, {"tool": "gettext", "version": "0.19.7", "declared_in": "CMakeLists.txt"}]` | cpp20, cmake, gtkmm3, gtkmm4, glibmm, giomm, appindicator, gettext, dbus | GTK desktop BitTorrent client for Linux desktops. |
| vdkqueue | module | library |  | no | macosx/VDKQueue | cmake | macosx/VDKQueue/CMakeLists.txt |  | objective-c++ | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}]` | objc++, cmake, kqueue | Objective-C kqueue file-watching library linked into the macOS client. |
| transmission-mac-qlappex | module | plugin |  | no | macosx/QuickLookExtension | cmake | macosx/QuickLookExtension/CMakeLists.txt |  | objective-c++, css | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}, {"tool": "macos-sdk", "version": "12.0", "declared_in": "macosx/QuickLookExtension/CMakeLists.txt"}]` | objc++, cmake, quicklook, appkit | macOS QuickLook extension that previews .torrent files in Finder. |
| transmission-mac | module | app | desktop | yes | macosx | cmake | macosx/CMakeLists.txt |  | objective-c++ | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}, {"tool": "macos-sdk", "version": "12.0", "declared_in": "CMakeLists.txt"}]` | objc++, cmake, appkit, cocoa, sparkle, bonjour, usernotifications | Native macOS Cocoa BitTorrent client built with CMake. |
| MadlerCrcany | module | library |  | no | third-party/madler-crcany | cmake | third-party/madler-crcany/CMakeLists.txt |  | c | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}, {"tool": "c", "version": "11", "declared_in": "CMakeLists.txt"}]` | c11, cmake | Vendored CRC computation library linked into libtransmission. |
| wildmat | module | library |  | no | third-party/wildmat | cmake | third-party/wildmat/CMakeLists.txt |  | c | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}, {"tool": "c", "version": "11", "declared_in": "CMakeLists.txt"}]` | c11, cmake | Vendored wildcard pattern matching library linked into libtransmission. |
| subprocess-test | support | test |  | no | tests/libtransmission | cmake | tests/libtransmission/CMakeLists.txt |  | c++ | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}]` | cpp20, cmake | Helper executable spawned by the libtransmission subprocess tests. |
| libtransmission-test | support | test |  | no | tests/libtransmission | cmake | tests/libtransmission/CMakeLists.txt |  | c++, objective-c++ | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}]` | cpp20, cmake, googletest, ctest | GoogleTest suite of libtransmission. |
| libtransmission-app-test | support | test |  | no | tests/libtransmission-app | cmake | tests/libtransmission-app/CMakeLists.txt |  | c++ | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}]` | cpp20, cmake, googletest, ctest | GoogleTest suite of libtransmission-app. |
| qt-test-filterbar | support | test |  | no | tests/qt | cmake | tests/qt/CMakeLists.txt |  | c++ | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}]` | cpp20, cmake, qt-test, ctest | Qt Test of the Qt client's filter bar. |
| qt-test-prefs | support | test |  | no | tests/qt | cmake | tests/qt/CMakeLists.txt |  | c++ | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}]` | cpp20, cmake, qt-test, ctest | Qt Test of the Qt client's preferences. |
| qt-test-rpcclient | support | test |  | no | tests/qt | cmake | tests/qt/CMakeLists.txt |  | c++ | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}]` | cpp20, cmake, qt-test, ctest | Qt Test of the Qt client's RPC client. |
| qt-test-session | support | test |  | no | tests/qt | cmake | tests/qt/CMakeLists.txt |  | c++ | `[{"tool": "cmake", "version": "3.16.3", "declared_in": "CMakeLists.txt"}]` | cpp20, cmake, qt-test, ctest | Qt Test of the Qt client's session handling. |
| transmission-web | module | app | web | yes | web | npm | web/package.json | web/package-lock.json | javascript, scss, html | `[{"tool": "node", "version": "v16.14.0", "declared_in": "web/.nvmrc"}, {"tool": "node", "version": "lts/*", "declared_in": ".github/workflows/webapp.yml"}, {"tool": "npm", "version": "10.8.2", "declared_in": "CMakeLists.txt"}]` | javascript, esm, esbuild, sass, clusterize.js, eslint, stylelint, prettier, json-rpc | Browser Web UI for remote control of Transmission, bundled with esbuild and served by the daemon's RPC server. |
|  | module | library |  | no | android | gradle | android/build.gradle |  | groovy, xml | `[{"tool": "gradle", "version": "8.13", "declared_in": ".github/workflows/actions.yml"}, {"tool": "java", "version": "1.8", "declared_in": "android/build.gradle"}, {"tool": "java", "version": "17", "declared_in": ".github/workflows/actions.yml"}, {"tool": "cmake", "version": "3.22.1", "declared_in": "android/build.gradle"}, {"tool": "android-sdk", "version": "31", "declared_in": "android/gradle.properties"}, {"tool": "android-ndk", "version": "27.3.13750724", "declared_in": "android/gradle.properties"}]` | gradle, android-gradle-plugin, android-ndk, cmake, vcpkg | Android library that builds libtransmission with the NDK for a host Android app. |
| Transmission | module | app | desktop | yes | . | xcode | Transmission.xcodeproj/project.pbxproj |  | objective-c++, c++, c | `[{"tool": "macos-sdk", "version": "12.0", "declared_in": "CMakeLists.txt"}]` | xcode, objc++, appkit, cocoa, sparkle, quicklook | Native macOS Cocoa BitTorrent client built from the Xcode project. |
| QuickLookExtension | module | plugin |  | no | . | xcode | Transmission.xcodeproj/project.pbxproj |  | objective-c++, css | `[{"tool": "macos-sdk", "version": "12.0", "declared_in": "macosx/QuickLookExtension/CMakeLists.txt"}]` | xcode, objc++, quicklook | Xcode target of the QuickLook extension that previews .torrent files in Finder, embedded in Transmission.app. |
| libtransmission | module | library |  | no | . | xcode | Transmission.xcodeproj/project.pbxproj |  | c++, objective-c++ |  | xcode, cpp20, commoncrypto | Xcode target of the libtransmission static library linked into the macOS app and tools. |
| transmissioncli | module | cli |  | yes | . | xcode | Transmission.xcodeproj/project.pbxproj |  | c++ |  | xcode, cpp20 | Xcode target of the deprecated command-line client built from cli/cli.cc. |

## 7. Edges between modules

| kind | from | to | declared_in | via |
| --- | --- | --- | --- | --- |
| project-reference | transmission | MadlerCrcany | libtransmission/CMakeLists.txt:295 | cmake-link |
| project-reference | transmission | wildmat | libtransmission/CMakeLists.txt:293 | cmake-link |
| project-reference | transmission-daemon | transmission | daemon/CMakeLists.txt:35 | cmake-link |
| project-reference | transmission-cli | transmission | cli/CMakeLists.txt:9 | cmake-link |
| project-reference | transmission-create | transmission | utils/CMakeLists.txt:10 | cmake-link |
| project-reference | transmission-edit | transmission | utils/CMakeLists.txt:10 | cmake-link |
| project-reference | transmission-remote | transmission | utils/CMakeLists.txt:10 | cmake-link |
| project-reference | transmission-show | transmission | utils/CMakeLists.txt:10 | cmake-link |
| project-reference | transmission-qt-lib | transmission | qt/CMakeLists.txt:217 | cmake-link |
| project-reference | transmission-qt-lib | transmission-app | qt/CMakeLists.txt:216 | cmake-link |
| project-reference | transmission-qt | transmission-qt-lib | qt/CMakeLists.txt:243 | cmake-link |
| project-reference | transmission-gtk | transmission | gtk/CMakeLists.txt:185 | cmake-link |
| project-reference | transmission-gtk | transmission-app | gtk/CMakeLists.txt:184 | cmake-link |
| project-reference | transmission-mac-qlappex | transmission | macosx/QuickLookExtension/CMakeLists.txt:100 | cmake-link |
| project-reference | transmission-mac | transmission | macosx/CMakeLists.txt:404 | cmake-link |
| project-reference | transmission-mac | vdkqueue | macosx/CMakeLists.txt:406 | cmake-link |
| project-reference | subprocess-test | transmission | tests/libtransmission/CMakeLists.txt:124 | cmake-link |
| project-reference | libtransmission-test | transmission | tests/libtransmission/CMakeLists.txt:94 | cmake-link |
| project-reference | libtransmission-test | subprocess-test | tests/libtransmission/CMakeLists.txt:126 | cmake-dependency |
| project-reference | libtransmission-app-test | transmission | tests/libtransmission-app/CMakeLists.txt:18 | cmake-link |
| project-reference | libtransmission-app-test | transmission-app | tests/libtransmission-app/CMakeLists.txt:17 | cmake-link |
| project-reference | qt-test-filterbar | transmission-qt-lib | tests/qt/CMakeLists.txt:6 | cmake-link |
| project-reference | qt-test-prefs | transmission-qt-lib | tests/qt/CMakeLists.txt:6 | cmake-link |
| project-reference | qt-test-rpcclient | transmission-qt-lib | tests/qt/CMakeLists.txt:6 | cmake-link |
| project-reference | qt-test-session | transmission-qt-lib | tests/qt/CMakeLists.txt:6 | cmake-link |
| build-dependency | android | transmission | android/build.gradle:43 | external-native-build |
| project-reference | Transmission | libtransmission | Transmission.xcodeproj/project.pbxproj:2747 | xcode-dependency |
| project-reference | Transmission | QuickLookExtension | Transmission.xcodeproj/project.pbxproj:2748 | xcode-dependency |
| project-reference | QuickLookExtension | libtransmission | Transmission.xcodeproj/project.pbxproj:2993 | xcode-dependency |
| project-reference | transmissioncli | libtransmission | Transmission.xcodeproj/project.pbxproj:2727 | xcode-dependency |
| rpc | transmission-web | transmission | web/src/remote.js:55 | http-rpc |
| rpc | transmission-qt-lib | transmission | qt/RpcClient.cc:139 | http-rpc |
| rpc | transmission-remote | transmission | utils/remote.cc:2458 | http-rpc |

## 8. External services and projects

| name | type | declared_in | used_by | registry |
| --- | --- | --- | --- | --- |
| BitTorrent peers | servizio o API | libtransmission/peer-mgr.cc:1207, libtransmission/peer-msgs.cc:1926 | libtransmission/peer-mgr.cc::tr_peerMgrNew, libtransmission/peer-msgs.cc, libtransmission/bep55-holepunch.cc |  |
| BitTorrent trackers | servizio o API | libtransmission/announcer-http.cc:260, libtransmission/announcer-udp.cc:1 | libtransmission/announcer-http.cc::tr_tracker_http_announce, libtransmission/announcer-udp.cc, utils/show.cc::doScrape |  |
| BitTorrent DHT network | servizio o API | libtransmission/tr-dht.cc:145 | libtransmission/tr-dht.cc |  |
| Web seed servers | servizio o API | libtransmission/webseed.cc:512 | libtransmission/webseed.cc::tr_webseed_task |  |
| UPnP and NAT-PMP router | servizio o API | libtransmission/port-forwarding-upnp.cc:175, libtransmission/port-forwarding-natpmp.cc:107 | libtransmission/port-forwarding-upnp.cc, libtransmission/port-forwarding-natpmp.cc |  |
| Transmission port check service | servizio o API | libtransmission/rpcimpl.cc:1530, macosx/PortChecker.mm:71 | libtransmission/rpcimpl.cc::portTest, macosx/PortChecker.mm |  |
| Blocklist feed servers | servizio o API | libtransmission/rpcimpl.cc:1658, macosx/BlocklistDownloader.mm:183 | libtransmission/rpcimpl.cc::blocklistUpdate, macosx/BlocklistDownloader.mm |  |
| Sparkle update server | servizio o API | macosx/Info.plist.in:87 | macosx/Controller.mm, macosx/SparkleProxy.mm |  |
| Host desktop notification and IPC services | servizio o API | daemon/daemon.cc:994, gtk/Notify.cc:39, qt/DBusInteropHelper.cc:42, macosx/BonjourController.mm:45 | daemon/daemon.cc, gtk/Notify.cc, qt/DBusInteropHelper.cc, qt/ComInteropHelper.cc, macosx/Controller.mm, macosx/BonjourController.mm |  |
| User completion hook script | servizio o API | libtransmission/torrent.cc:435 | libtransmission/torrent.cc::callScriptIfEnabled |  |
|  | servizio o API | .github/workflows/actions.yml:1, .github/workflows/webapp.yml:1 | .github/workflows/actions.yml, .github/workflows/webapp.yml, .github/workflows/codeql.yml | github.actions |
|  | servizio o API | appveyor.yml:14 | appveyor.yml | appveyor |

## 9. Entry points

### route

| module | method | path | literal | handler | at |
| --- | --- | --- | --- | --- | --- |
| transmission | GET | /transmission/web/* | web_base_path | libtransmission/rpc-server.cc::handle_web_client | libtransmission/rpc-server.cc:601 |
| transmission | POST | /transmission/rpc | TrHttpServerRpcRelativePath | libtransmission/rpc-server.cc::handle_rpc | libtransmission/rpc-server.cc:591 |
| transmission | OPTIONS | /transmission/rpc | EVHTTP_REQ_OPTIONS | libtransmission/rpc-server.cc::handle_request | libtransmission/rpc-server.cc:564 |
| transmission | RPC | free_space | TR_KEY_free_space | libtransmission/rpcimpl.cc::freeSpace | libtransmission/rpcimpl.cc:2810 |
| transmission | RPC | group_get | TR_KEY_group_get | libtransmission/rpcimpl.cc::groupGet | libtransmission/rpcimpl.cc:2811 |
| transmission | RPC | group_set | TR_KEY_group_set | libtransmission/rpcimpl.cc::groupSet | libtransmission/rpcimpl.cc:2812 |
| transmission | RPC | queue_move_bottom | TR_KEY_queue_move_bottom | libtransmission/rpcimpl.cc::queueMoveBottom | libtransmission/rpcimpl.cc:2813 |
| transmission | RPC | queue_move_down | TR_KEY_queue_move_down | libtransmission/rpcimpl.cc::queueMoveDown | libtransmission/rpcimpl.cc:2814 |
| transmission | RPC | queue_move_top | TR_KEY_queue_move_top | libtransmission/rpcimpl.cc::queueMoveTop | libtransmission/rpcimpl.cc:2815 |
| transmission | RPC | queue_move_up | TR_KEY_queue_move_up | libtransmission/rpcimpl.cc::queueMoveUp | libtransmission/rpcimpl.cc:2816 |
| transmission | RPC | session_close | TR_KEY_session_close | libtransmission/rpcimpl.cc::sessionClose | libtransmission/rpcimpl.cc:2817 |
| transmission | RPC | session_get | TR_KEY_session_get | libtransmission/rpcimpl.cc::sessionGet | libtransmission/rpcimpl.cc:2818 |
| transmission | RPC | session_set | TR_KEY_session_set | libtransmission/rpcimpl.cc::sessionSet | libtransmission/rpcimpl.cc:2819 |
| transmission | RPC | session_stats | TR_KEY_session_stats | libtransmission/rpcimpl.cc::sessionStats | libtransmission/rpcimpl.cc:2820 |
| transmission | RPC | torrent_get | TR_KEY_torrent_get | libtransmission/rpcimpl.cc::torrentGet | libtransmission/rpcimpl.cc:2821 |
| transmission | RPC | torrent_reannounce | TR_KEY_torrent_reannounce | libtransmission/rpcimpl.cc::torrentReannounce | libtransmission/rpcimpl.cc:2822 |
| transmission | RPC | torrent_remove | TR_KEY_torrent_remove | libtransmission/rpcimpl.cc::torrentRemove | libtransmission/rpcimpl.cc:2823 |
| transmission | RPC | torrent_set | TR_KEY_torrent_set | libtransmission/rpcimpl.cc::torrentSet | libtransmission/rpcimpl.cc:2824 |
| transmission | RPC | torrent_set_location | TR_KEY_torrent_set_location | libtransmission/rpcimpl.cc::torrentSetLocation | libtransmission/rpcimpl.cc:2825 |
| transmission | RPC | torrent_start | TR_KEY_torrent_start | libtransmission/rpcimpl.cc::torrentStart | libtransmission/rpcimpl.cc:2826 |
| transmission | RPC | torrent_start_now | TR_KEY_torrent_start_now | libtransmission/rpcimpl.cc::torrentStartNow | libtransmission/rpcimpl.cc:2827 |
| transmission | RPC | torrent_stop | TR_KEY_torrent_stop | libtransmission/rpcimpl.cc::torrentStop | libtransmission/rpcimpl.cc:2828 |
| transmission | RPC | torrent_verify | TR_KEY_torrent_verify | libtransmission/rpcimpl.cc::torrentVerify | libtransmission/rpcimpl.cc:2829 |
| transmission | RPC | blocklist_update | TR_KEY_blocklist_update | libtransmission/rpcimpl.cc::blocklistUpdate | libtransmission/rpcimpl.cc:2835 |
| transmission | RPC | port_test | TR_KEY_port_test | libtransmission/rpcimpl.cc::portTest | libtransmission/rpcimpl.cc:2836 |
| transmission | RPC | torrent_add | TR_KEY_torrent_add | libtransmission/rpcimpl.cc::torrentAdd | libtransmission/rpcimpl.cc:2837 |
| transmission | RPC | torrent_rename_path | TR_KEY_torrent_rename_path | libtransmission/rpcimpl.cc::torrentRenamePath | libtransmission/rpcimpl.cc:2838 |

### main

| module | symbol | at |
| --- | --- | --- |
| transmission-daemon | daemon/daemon.cc::tr_main | daemon/daemon.cc:1088 |
| transmission-cli | cli/cli.cc::tr_main | cli/cli.cc:327 |
| transmission-create | utils/create.cc::tr_main | utils/create.cc:143 |
| transmission-edit | utils/edit.cc::tr_main | utils/edit.cc:352 |
| transmission-remote | utils/remote.cc::tr_main | utils/remote.cc:3623 |
| transmission-show | utils/show.cc::tr_main | utils/show.cc:410 |
| transmission-qt | qt/main.cc::tr_main | qt/main.cc:162 |
| transmission-gtk | gtk/main.cc::main | gtk/main.cc:69 |
| transmission-mac | macosx/main.mm::main | macosx/main.mm:15 |

### page

| module | template | route | at |
| --- | --- | --- | --- |
| transmission-web | web/public_html/index.html | /transmission/web/ | web/public_html/index.html:1 |

### screen

| name | module | at |
| --- | --- | --- |
| Qt MainWindow | transmission-qt-lib | qt/MainWindow.cc:121 |
| Qt SessionDialog | transmission-qt-lib | qt/SessionDialog.cc:47 |
| Qt PrefsDialog | transmission-qt-lib | qt/PrefsDialog.cc:247 |
| Qt MakeDialog | transmission-qt-lib | qt/MakeDialog.cc:237 |
| GTK Application and MainWindow | transmission-gtk | gtk/Application.cc:607 |
| GTK OptionsDialog | transmission-gtk | gtk/OptionsDialog.cc:175 |
| GTK PrefsDialog | transmission-gtk | gtk/PrefsDialog.cc:594 |
| macOS Controller MainMenu | transmission-mac | macosx/Controller.mm:515 |
| macOS PrefsController | transmission-mac | macosx/PrefsController.mm:470 |
| macOS CreatorWindowController | transmission-mac | macosx/CreatorWindowController.mm:96 |
| macOS QuickLook PreviewProvider | transmission-mac-qlappex | macosx/QuickLookExtension/PreviewProvider.mm:68 |

### scheduled

| name | module | at |
| --- | --- | --- |
| tracker upkeep timer | transmission | libtransmission/announcer.cc:129 |
| session now timer (1s) | transmission | libtransmission/session.cc:2197 |
| session queue timer | transmission | libtransmission/session.cc:2198 |
| session periodic resume save timer | transmission | libtransmission/session.cc:2199 |
| DHT announce timer (1s) | transmission | libtransmission/tr-dht.cc:165 |
| LPD multicast announce timer | transmission | libtransmission/tr-lpd.cc:233 |
| peer bandwidth and rechoke timers | transmission | libtransmission/peer-mgr.cc:1111 |
| PEX exchange timer | transmission | libtransmission/peer-msgs.cc:992 |
| NAT-PMP/UPnP port forwarding timer | transmission | libtransmission/port-forwarding.cc:123 |
| webseed idle timer | transmission | libtransmission/webseed.cc:186 |
| watchdir generic rescan timer | transmission | libtransmission/watchdir-generic.cc:33 |

### ipc

| name | module | at |
| --- | --- | --- |
| D-Bus com.transmissionbt.Transmission | transmission-qt-lib | qt/DBusInteropHelper.cc:42 |
| Windows COM Transmission.QtClient | transmission-qt-lib | qt/ComInteropHelper.cc:27 |
| QuickLook QLFilePreviewRequest | transmission-mac-qlappex | macosx/QuickLookExtension/PreviewProvider.mm:68 |

### test

| name | module | at |
| --- | --- | --- |
| GoogleTest LT.* suite | libtransmission-test | tests/libtransmission/CMakeLists.txt:101 |
| GoogleTest LTA.* suite | libtransmission-app-test | tests/libtransmission-app/CMakeLists.txt:21 |
| QtTest QT.filterbar | qt-test-filterbar | tests/qt/CMakeLists.txt:26 |
| QtTest QT.prefs | qt-test-prefs | tests/qt/CMakeLists.txt:27 |
| QtTest QT.rpcclient | qt-test-rpcclient | tests/qt/CMakeLists.txt:28 |
| QtTest QT.session | qt-test-session | tests/qt/CMakeLists.txt:29 |
| CTest transmission-show golden tests | transmission-show | tests/utils/CMakeLists.txt:14 |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| transmission | POST | /transmission/rpc | web/src/remote.js:55 | libtransmission/rpc-server.cc::handle_rpc |
| transmission | RPC | session_get | web/src/remote.js:109 | libtransmission/rpcimpl.cc::sessionGet |
| transmission | RPC | port_test | web/src/remote.js:118 | libtransmission/rpcimpl.cc::portTest |
| transmission | RPC | torrent_rename_path | web/src/remote.js:130 | libtransmission/rpcimpl.cc::torrentRenamePath |
| transmission | RPC | torrent_set | web/src/remote.js:149 | libtransmission/rpcimpl.cc::torrentSet |
| transmission | RPC | session_stats | web/src/remote.js:160 | libtransmission/rpcimpl.cc::sessionStats |
| transmission | RPC | torrent_get | web/src/remote.js:169 | libtransmission/rpcimpl.cc::torrentGet |
| transmission | RPC | free_space | web/src/remote.js:190 | libtransmission/rpcimpl.cc::freeSpace |
| transmission | RPC | torrent_set | web/src/remote.js:207 | libtransmission/rpcimpl.cc::torrentSet |
| transmission | RPC | torrent_start | web/src/remote.js:233 | libtransmission/rpcimpl.cc::torrentStart |
| transmission | RPC | torrent_start_now | web/src/remote.js:233 | libtransmission/rpcimpl.cc::torrentStartNow |
| transmission | RPC | torrent_stop | web/src/remote.js:238 | libtransmission/rpcimpl.cc::torrentStop |
| transmission | RPC | torrent_set_location | web/src/remote.js:247 | libtransmission/rpcimpl.cc::torrentSetLocation |
| transmission | RPC | torrent_remove | web/src/remote.js:261 | libtransmission/rpcimpl.cc::torrentRemove |
| transmission | RPC | torrent_verify | web/src/remote.js:279 | libtransmission/rpcimpl.cc::torrentVerify |
| transmission | RPC | torrent_reannounce | web/src/remote.js:287 | libtransmission/rpcimpl.cc::torrentReannounce |
| transmission | RPC | torrent_add | web/src/remote.js:299 | libtransmission/rpcimpl.cc::torrentAdd |
| transmission | RPC | torrent_add | web/src/open-dialog.js:84 | libtransmission/rpcimpl.cc::torrentAdd |
| transmission | RPC | session_set | web/src/remote.js:312 | libtransmission/rpcimpl.cc::sessionSet |
| transmission | RPC | blocklist_update | web/src/remote.js:322 | libtransmission/rpcimpl.cc::blocklistUpdate |
| transmission | RPC | queue_move_top | web/src/remote.js:332 | libtransmission/rpcimpl.cc::queueMoveTop |
| transmission | RPC | queue_move_bottom | web/src/remote.js:340 | libtransmission/rpcimpl.cc::queueMoveBottom |
| transmission | RPC | queue_move_up | web/src/remote.js:348 | libtransmission/rpcimpl.cc::queueMoveUp |
| transmission | RPC | queue_move_down | web/src/remote.js:356 | libtransmission/rpcimpl.cc::queueMoveDown |
| transmission | POST | /transmission/rpc | qt/RpcClient.cc:139 | libtransmission/rpc-server.cc::handle_rpc |
| transmission | RPC | free_space | qt/FreeSpaceLabel.cc:79 | libtransmission/rpcimpl.cc::freeSpace |
| transmission | RPC | session_set | qt/Session.cc:63 | libtransmission/rpcimpl.cc::sessionSet |
| transmission | RPC | port_test | qt/Session.cc:91 | libtransmission/rpcimpl.cc::portTest |
| transmission | RPC | torrent_get | qt/Session.cc:114 | libtransmission/rpcimpl.cc::torrentGet |
| transmission | RPC | torrent_set | qt/Session.cc:382 | libtransmission/rpcimpl.cc::torrentSet |
| transmission | RPC | torrent_set_location | qt/Session.cc:452 | libtransmission/rpcimpl.cc::torrentSetLocation |
| transmission | RPC | torrent_rename_path | qt/Session.cc:466 | libtransmission/rpcimpl.cc::torrentRenamePath |
| transmission | RPC | torrent_stop | qt/Session.cc:714 | libtransmission/rpcimpl.cc::torrentStop |
| transmission | RPC | torrent_start | qt/Session.cc:719 | libtransmission/rpcimpl.cc::torrentStart |
| transmission | RPC | torrent_start_now | qt/Session.cc:724 | libtransmission/rpcimpl.cc::torrentStartNow |
| transmission | RPC | queue_move_top | qt/Session.cc:729 | libtransmission/rpcimpl.cc::queueMoveTop |
| transmission | RPC | queue_move_up | qt/Session.cc:734 | libtransmission/rpcimpl.cc::queueMoveUp |
| transmission | RPC | queue_move_down | qt/Session.cc:739 | libtransmission/rpcimpl.cc::queueMoveDown |
| transmission | RPC | queue_move_bottom | qt/Session.cc:744 | libtransmission/rpcimpl.cc::queueMoveBottom |
| transmission | RPC | session_stats | qt/Session.cc:769 | libtransmission/rpcimpl.cc::sessionStats |
| transmission | RPC | session_get | qt/Session.cc:780 | libtransmission/rpcimpl.cc::sessionGet |
| transmission | RPC | blocklist_update | qt/Session.cc:791 | libtransmission/rpcimpl.cc::blocklistUpdate |
| transmission | RPC | torrent_add | qt/Session.cc:938 | libtransmission/rpcimpl.cc::torrentAdd |
| transmission | RPC | torrent_remove | qt/Session.cc:1034 | libtransmission/rpcimpl.cc::torrentRemove |
| transmission | RPC | torrent_verify | qt/Session.cc:1046 | libtransmission/rpcimpl.cc::torrentVerify |
| transmission | RPC | torrent_reannounce | qt/Session.cc:1058 | libtransmission/rpcimpl.cc::torrentReannounce |
| transmission | RPC | port_test | gtk/Session.cc:1236 | libtransmission/rpcimpl.cc::portTest |
| transmission | RPC | blocklist_update | gtk/Session.cc:1284 | libtransmission/rpcimpl.cc::blocklistUpdate |
| transmission | POST | /transmission/rpc | utils/remote.cc:2458 | libtransmission/rpc-server.cc::handle_rpc |
| transmission | RPC | session_set | utils/remote.cc:2526 | libtransmission/rpcimpl.cc::sessionSet |
| transmission | RPC | torrent_set | utils/remote.cc:2546 | libtransmission/rpcimpl.cc::torrentSet |
| transmission | RPC | torrent_add | utils/remote.cc:2566 | libtransmission/rpcimpl.cc::torrentAdd |
| transmission | RPC | torrent_get | utils/remote.cc:2740 | libtransmission/rpcimpl.cc::torrentGet |
| transmission | RPC | torrent_remove | utils/remote.cc:3300 | libtransmission/rpcimpl.cc::torrentRemove |
| transmission | RPC | torrent_stop | utils/remote.cc:3323 | libtransmission/rpcimpl.cc::torrentStop |
| transmission | RPC | torrent_start | utils/remote.cc:3323 | libtransmission/rpcimpl.cc::torrentStart |
| transmission | RPC | torrent_verify | utils/remote.cc:3340 | libtransmission/rpcimpl.cc::torrentVerify |
| transmission | RPC | torrent_reannounce | utils/remote.cc:3342 | libtransmission/rpcimpl.cc::torrentReannounce |
| transmission | RPC | session_get | utils/remote.cc:3380 | libtransmission/rpcimpl.cc::sessionGet |
| transmission | RPC | session_close | utils/remote.cc:3399 | libtransmission/rpcimpl.cc::sessionClose |
| transmission | RPC | blocklist_update | utils/remote.cc:3409 | libtransmission/rpcimpl.cc::blocklistUpdate |
| transmission | RPC | session_stats | utils/remote.cc:3420 | libtransmission/rpcimpl.cc::sessionStats |
| transmission | RPC | port_test | utils/remote.cc:3431 | libtransmission/rpcimpl.cc::portTest |
| transmission | RPC | torrent_set_location | utils/remote.cc:3447 | libtransmission/rpcimpl.cc::torrentSetLocation |
| transmission | RPC | torrent_rename_path | utils/remote.cc:3496 | libtransmission/rpcimpl.cc::torrentRenamePath |
| transmission | RPC | group_get | utils/remote.cc:3514 | libtransmission/rpcimpl.cc::groupGet |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| BitTorrent peers | Accepts incoming and manages outgoing TCP/uTP BitTorrent peer wire connections | libtransmission/peer-mgr.cc:1648 |
| BitTorrent trackers | HTTP/HTTPS tracker announce request via libcurl | libtransmission/announcer-http.cc:289 |
| BitTorrent trackers | HTTP/HTTPS tracker scrape request via libcurl | libtransmission/announcer-http.cc:562 |
| BitTorrent trackers | Standalone tracker scrape request from transmission-show --scrape | utils/show.cc:316 |
| BitTorrent DHT network | UDP Kademlia DHT peer discovery and announcements | libtransmission/tr-dht.cc:165 |
| Web seed servers | HTTP/HTTPS byte-range file piece download from BEP 19 web seed URLs | libtransmission/webseed.cc:512 |
| UPnP and NAT-PMP router | UPnP IGD AddPortMapping request to local router | libtransmission/port-forwarding-upnp.cc:175 |
| UPnP and NAT-PMP router | NAT-PMP UDP port mapping request to local gateway | libtransmission/port-forwarding-natpmp.cc:107 |
| Transmission port check service | HTTPS GET to portcheck.transmissionbt.com for peer port reachability test | libtransmission/rpcimpl.cc:1530 |
| Transmission port check service | macOS native HTTPS port check request to portcheck.transmissionbt.com | macosx/PortChecker.mm:71 |
| Blocklist feed servers | HTTP/HTTPS fetch of configured blocklist URL | libtransmission/rpcimpl.cc:1658 |
| Blocklist feed servers | macOS native download of configured blocklist URL | macosx/BlocklistDownloader.mm:183 |
| Sparkle update server | Sparkle Appcast XML polling against update.transmissionbt.com | macosx/Info.plist.in:87 |
| Host desktop notification and IPC services | systemd sd_notify READY=1 and status reporting | daemon/daemon.cc:994 |
| Host desktop notification and IPC services | FreeDesktop org.freedesktop.Notifications D-Bus desktop notification | gtk/Notify.cc:39 |
| Host desktop notification and IPC services | Qt single-instance D-Bus service registration and call | qt/DBusInteropHelper.cc:42 |
| Host desktop notification and IPC services | Qt Windows COM single-instance client dispatch | qt/ComInteropHelper.cc:27 |
| Host desktop notification and IPC services | macOS UNUserNotificationCenter torrent alert delivery | macosx/Controller.mm:2709 |
| Host desktop notification and IPC services | Bonjour mDNS _http._tcp service advertisement for Web UI | macosx/BonjourController.mm:45 |
| User completion hook script | Async subprocess spawn of configured torrent-added/done/done-seeding script | libtransmission/torrent.cc:435 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| config_dir/settings.json | JSON file | libtransmission/session.cc:516, libtransmission/session-settings.h:43 | entità | libtransmission/session.cc:559, daemon/daemon.cc:869 | libtransmission/session.cc:518, daemon/daemon.cc:394 |
| config_dir/bandwidth-groups.json | JSON file | libtransmission/session.cc:75 | entità | libtransmission/session.cc:158 | libtransmission/session.cc:85 |
| config_dir/stats.json | JSON file | libtransmission/stats.cc:40 | entità | libtransmission/stats.cc:64 | libtransmission/stats.cc:42 |
| config_dir/dht.dat | Bencoded file | libtransmission/tr-dht.cc:145 | entità | libtransmission/tr-dht.cc:475 | libtransmission/tr-dht.cc:490 |
| config_dir/resume | Bencoded files directory | libtransmission/session.cc:2184, libtransmission/resume.cc:640 | entità | libtransmission/resume.cc:998, libtransmission/session.cc:740 | libtransmission/resume.cc:640 |
| config_dir/torrents | Torrent metadata directory | libtransmission/session.cc:2185 | entità | libtransmission/torrent.cc:1000, libtransmission/torrent.cc:1005 | libtransmission/session.cc:1529 |
| config_dir/blocklists | Binary IP range file directory | libtransmission/session.cc:2168, libtransmission/constants.h:15 | entità | libtransmission/blocklist.cc:495, libtransmission/blocklist.cc:590 | libtransmission/blocklist.cc:352, libtransmission/blocklist.cc:546 |
| config_dir/lock | Exclusive lockfile | libtransmission/config-dir-lock.cc:17 | filesystem | libtransmission/config-dir-lock.cc:24 | libtransmission/config-dir-lock.cc:30 |
| disk/payload_files | Downloaded torrent payload files | libtransmission/inout.cc:247 | filesystem | libtransmission/inout.cc:275, libtransmission/peer-msgs.cc:1926, libtransmission/webseed.cc:400, libtransmission/torrent.cc:1172 | libtransmission/inout.cc:247, libtransmission/peer-msgs.cc:2230, libtransmission/verify.cc:33, utils/create.cc:214 |
| disk/watch_dir | Watched directory for .torrent/.magnet auto-add | daemon/daemon.cc:922 | filesystem |  | libtransmission/watchdir-generic.cc:33, daemon/daemon.cc:939, macosx/PrefsController.mm:161 |
| disk/pidfile | Daemon PID file | daemon/daemon.cc:880 | filesystem | daemon/daemon.cc:895 |  |
| disk/web_assets | Static bundled Web UI files | web/esbuild.mjs:14 | filesystem | web/esbuild.mjs:14 | libtransmission/rpc-server.cc:309 |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| libtransmission/platform.cc:166, daemon/transmission-daemon.1:145 | TRANSMISSION_HOME | libtransmission/platform.cc:166 |
| libtransmission/platform.cc:223 | TRANSMISSION_WEB_HOME | libtransmission/platform.cc:223 |
| libtransmission/platform.cc:218 | CLUTCH_HOME | libtransmission/platform.cc:218 |
| libtransmission/platform.cc:107 | XDG_CONFIG_HOME | libtransmission/platform.cc:107 |
| libtransmission/platform.cc:289 | XDG_DATA_HOME | libtransmission/platform.cc:289 |
| libtransmission/platform.cc:301 | XDG_DATA_DIRS | libtransmission/platform.cc:301 |
| utils/remote.cc:274, utils/remote.cc:2642 | TR_AUTH | utils/remote.cc:2642 |
| qt/RpcClient.h:108, gtk/Session.cc:1142 | TR_RPC_VERBOSE | qt/RpcClient.h:108, gtk/Session.cc:1142 |
| libtransmission/web.cc:453, libtransmission/announcer-http.cc:51 | TR_CURL_VERBOSE | libtransmission/web.cc:453, libtransmission/announcer-http.cc:51 |
| libtransmission/web.cc:454 | TR_CURL_SSL_NO_VERIFY | libtransmission/web.cc:454 |
| libtransmission/web.cc:455 | TR_CURL_PROXY_SSL_NO_VERIFY | libtransmission/web.cc:455 |
| libtransmission/web.cc:192 | CURL_CA_BUNDLE | libtransmission/web.cc:192 |
| libtransmission/api-compat.cc:1131 | TR_SAVE_VERSION_FORMAT | libtransmission/api-compat.cc:1131 |
| web/esbuild.mjs:19, web/package.json:9 | DEV | web/esbuild.mjs:19 |
| cmake/VcpkgAndroid.cmake:26 | ANDROID_NDK_HOME | cmake/VcpkgAndroid.cmake:95 |
| cmake/VcpkgAndroid.cmake:39 | VCPKG_ROOT | cmake/VcpkgAndroid.cmake:96 |
| extras/pre-commit:3 | TR_SKIP_HOOKS | extras/pre-commit:3 |
| qt/NativeIcon.cc:520 | TR_SHOW_MENU_ICONS | qt/NativeIcon.cc:520 |
| qt/NativeIcon.cc:521 | XDG_CURRENT_DESKTOP | qt/NativeIcon.cc:521 |
| libtransmission/platform.cc:77 | HOME | libtransmission/platform.cc:77 |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | whole_system | needs | in_daodan | from_docs | configured_in | also_in | before | note | targets | shell | runner | scope | env | port | port_in | ports |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  | . | git, submodule, update, --init, --recursive | ci | dichiarato | appveyor.yml:57 | git submodule update --init --recursive | Initializes and checks out all 17 third-party Git submodules required for CMake and Xcode builds. | yes | `{"files": [{"name": ".gitmodules", "at": ".gitmodules"}], "tools": [{"name": "git", "at": "appveyor.yml:57"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares |  | . | git, submodule, update, --init, --recursive | project | dichiarato | README.md:71 | $ git submodule update --init --recursive | Documented submodule initialization command for building Transmission from Git. | yes | `{"files": [{"name": ".gitmodules", "at": ".gitmodules"}], "tools": [{"name": "git", "at": "README.md:71"}]}` | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares |  | . | cmake, -B, build, -DCMAKE_BUILD_TYPE=RelWithDebInfo | project | dichiarato | README.md:39 | $ cmake -B build -DCMAKE_BUILD_TYPE=RelWithDebInfo | Configures the CMake build tree in RelWithDebInfo mode for all enabled Transmission targets. | yes | `{"files": [{"name": "CMakeLists.txt", "at": "CMakeLists.txt:1"}], "tools": [{"name": "cmake", "at": "CMakeLists.txt:1"}]}` | not measured | yes | CMakeLists.txt:1 |  |  |  |  |  |  |  |  |  |  |  |
| builds |  | . | cmake, --build, obj, --config, RelWithDebInfo | ci | dichiarato | .github/workflows/actions.yml:553 | run: cmake --build obj --config RelWithDebInfo | Builds all enabled CMake targets (libtransmission, daemon, utils, Qt, GTK, macOS, tests) in CI. | yes | `{"tools": [{"name": "cmake", "at": ".github/workflows/actions.yml:527"}]}` | not measured |  |  | .github/workflows/actions.yml:647, .github/workflows/actions.yml:851, .github/workflows/actions.yml:946, .github/workflows/actions.yml:1025, .github/workflows/actions.yml:1286 | `[{"root": ".", "argv": ["cmake", "-S", ".", "-B", "obj"], "declared_in": ".github/workflows/actions.yml:527"}]` |  |  |  |  |  |  |  |  |  |
| builds |  | . | cmake, --build, . | project | dichiarato | README.md:41 | $ cmake --build . | Builds all configured Transmission targets inside the build/ directory. | yes | `{"tools": [{"name": "cmake", "at": "CMakeLists.txt:1"}]}` | not measured | yes |  |  | `[{"root": ".", "argv": ["cmake", "-B", "build", "-DCMAKE_BUILD_TYPE=RelWithDebInfo"], "declared_in": "README.md:39"}]` | README runs cd build before cmake --build . |  |  |  |  |  |  |  |  |
| builds | transmission | . | cmake, --build, obj, --config, Debug, --target, transmission | ci | dichiarato | .github/workflows/actions.yml:289 | cmake --build obj --config Debug --target transmission | Builds the static libtransmission core library target in Debug mode. |  | `{"tools": [{"name": "cmake", "at": ".github/workflows/actions.yml:271"}]}` | not measured |  |  |  | `[{"root": ".", "argv": ["cmake", "-S", ".", "-B", "obj"], "declared_in": ".github/workflows/actions.yml:271"}]` |  | MadlerCrcany, wildmat |  |  |  |  |  |  |  |
| builds | transmission-app | . | cmake, --build, obj, --config, Debug, --target, transmission-app | ci | dichiarato | .github/workflows/actions.yml:293 | cmake --build obj --config Debug --target transmission-app | Builds the static libtransmission-app shared GUI helper library target. |  | `{"tools": [{"name": "cmake", "at": ".github/workflows/actions.yml:271"}]}` | not measured |  |  |  | `[{"root": ".", "argv": ["cmake", "-S", ".", "-B", "obj"], "declared_in": ".github/workflows/actions.yml:271"}]` |  |  |  |  |  |  |  |  |  |
| builds |  | . | cmake, --build, obj, --config, Debug, --target, all-tests | ci | dichiarato | .github/workflows/actions.yml:178 | run: cmake --build obj --config Debug --target all-tests | Builds the all-tests aggregate target (libtransmission-test, libtransmission-app-test, qt-tests, transmission-show). | yes | `{"tools": [{"name": "cmake", "at": ".github/workflows/actions.yml:152"}]}` | not measured |  |  | .github/workflows/actions.yml:230 | `[{"root": ".", "argv": ["cmake", "-S", ".", "-B", "obj"], "declared_in": ".github/workflows/actions.yml:152"}]` |  |  |  |  |  |  |  |  |  |
| builds |  | . | pwsh, -File, release/windows/main.ps1, -Mode, Build, -BuildArch, $env:TR_ARCH, -CCachePart, App, -UseQtVersion, $Env:QT_VERSION | ci | dichiarato | appveyor.yml:85 | Join-Path $Env:APPVEYOR_BUILD_FOLDER release windows main.ps1 | Builds Windows x86/x64 Transmission binaries and Qt 5/6 MSI packages on AppVeyor CI. | yes | `{"env": [{"name": "TR_ARCH", "at": "appveyor.yml:87"}, {"name": "QT_VERSION", "at": "appveyor.yml:89"}, {"name": "APPVEYOR_BUILD_FOLDER", "at": "appveyor.yml:85"}, {"name": "APPVEYOR_REPO_BRANCH", "at": "appveyor.yml:90"}, {"name": "APPVEYOR_REPO_TAG", "at": "appveyor.yml:90"}, {"name": "CCACHE_DIR", "at": "appveyor.yml:79"}, {"name": "CCACHE_MAXSIZE", "at": "appveyor.yml:80"}], "tools": [{"name": "pwsh", "at": "appveyor.yml:71"}]}` | not measured |  |  |  |  |  |  | yes |  |  |  |  |  |  |
| builds | libtransmission-test | . | cmake, --build, obj, --config, Debug, --target, libtransmission-test | ci | dichiarato | .github/workflows/actions.yml:455 | cmake --build obj --config Debug --target libtransmission-test | Builds the libtransmission-test GoogleTest executable on Windows CI. |  | `{"env": [{"name": "VCVARSALL", "at": ".github/workflows/actions.yml:455"}, {"name": "VC_ARCH", "at": ".github/workflows/actions.yml:455"}, {"name": "DEPS_PREFIX", "at": ".github/workflows/actions.yml:440"}], "tools": [{"name": "cmake", "at": ".github/workflows/actions.yml:445"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests |  | . | ctest, --test-dir, $build_dir, -j, $parallel, --output-on-failure | ci | dichiarato | .github/actions/run-tests/action.yml:130 | ctest "${args[@]}" | Runs the full CTest suite (GoogleTest LT.*, LTA.*, QtTest QT.*, and transmission-show golden tests) in CI. | yes | `{"env": [{"name": "CTEST_OUTPUT_ON_FAILURE", "at": ".github/actions/set-test-env/action.yml:45"}, {"name": "QT_QPA_PLATFORM", "at": ".github/actions/set-test-env/action.yml:46"}, {"name": "GTEST_OUTPUT", "at": ".github/workflows/actions.yml:15"}, {"name": "RUNNER_TEMP", "at": ".github/actions/run-tests/action.yml:122"}], "tools": [{"name": "ctest", "at": ".github/actions/run-tests/action.yml:130"}]}` | not measured |  |  |  | `[{"root": ".", "argv": ["cmake", "--build", "obj", "--config", "Debug", "--target", "all-tests"], "declared_in": ".github/workflows/actions.yml:178"}]` |  |  | yes | ctest | unit |  |  |  |  |
| tests |  | . | cmake, -E, chdir, obj, ctest, -j, `getconf NPROCESSORS_ONLN`, --build-config, RelWithDebInfo, --output-on-failure | ci | dichiarato | .github/workflows/actions.yml:1374 | QT_QPA_PLATFORM=offscreen cmake -E chdir obj ctest | Runs CTest offscreen across FreeBSD, OpenBSD, NetBSD, and DragonFlyBSD CI VM jobs. | yes | `{"env": [{"name": "QT_QPA_PLATFORM", "at": ".github/workflows/actions.yml:1374"}], "tools": [{"name": "ctest", "at": ".github/workflows/actions.yml:1374"}]}` | not measured |  |  | .github/workflows/actions.yml:1543, .github/workflows/actions.yml:1636, .github/workflows/actions.yml:1723 |  |  |  | yes | ctest | unit | `{"QT_QPA_PLATFORM": "offscreen"}` |  |  |  |
| tests |  | . | pwsh, -File, release/windows/main.ps1, -Mode, Test, -BuildArch, $env:TR_ARCH | ci | dichiarato | appveyor.yml:101 | Join-Path $Env:APPVEYOR_BUILD_FOLDER release windows main.ps1 | Runs the Windows test suite through release/windows/main.ps1 on AppVeyor CI. | yes | `{"env": [{"name": "TR_ARCH", "at": "appveyor.yml:103"}, {"name": "APPVEYOR_BUILD_FOLDER", "at": "appveyor.yml:101"}], "tools": [{"name": "pwsh", "at": "appveyor.yml:97"}]}` | not measured |  |  |  |  |  |  | yes | ctest | unit |  |  |  |  |
| prepares | transmission-web | . | npm, --prefix, web, ci | ci | dichiarato | .github/workflows/webapp.yml:71 | npm --prefix web ci | Clean-installs Web UI npm dependencies from web/package-lock.json in CI. |  | `{"files": [{"name": "web/package-lock.json", "at": "web/package-lock.json"}], "tools": [{"name": "node", "at": ".github/workflows/webapp.yml:63"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | transmission-web | web | npm, ci, --no-audit, --no-fund, --no-progress | project | dichiarato | web/CMakeLists.txt:70 | COMMAND "${NPM}" ci --no-audit --no-fund --no-progress | Installs Web UI dependencies during CMake REBUILD_WEB execution. |  | `{"files": [{"name": "web/package-lock.json", "at": "web/package-lock.json"}], "tools": [{"name": "npm", "at": "CMakeLists.txt:64"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | transmission-web | . | npm, --prefix, web, run, build | ci | dichiarato | .github/workflows/webapp.yml:142 | npm --prefix web run build | Rebuilds Web UI static assets in GitHub Actions CI. |  | `{"tools": [{"name": "node", "at": ".github/workflows/webapp.yml:130"}]}` | not measured |  |  |  | `[{"root": ".", "argv": ["npm", "--prefix", "web", "ci"], "declared_in": ".github/workflows/webapp.yml:141"}]` |  |  |  |  |  |  |  |  |  |
| builds | transmission-web | web | npm, run, build | project | dichiarato | web/package.json:8 | "build": "node esbuild.mjs" | Bundles web/src/main.js and web/assets/css/transmission-app.scss into web/public_html/ via esbuild. |  | `{"tools": [{"name": "node", "at": "web/.nvmrc:1"}]}` | not measured |  |  | web/CMakeLists.txt:71 | `[{"root": "web", "argv": ["npm", "ci", "--no-audit", "--no-fund", "--no-progress"], "declared_in": "web/CMakeLists.txt:70"}]` |  |  |  |  |  |  |  |  |  |
| builds | transmission-web | web | npm, run, dev | project | dichiarato | web/package.json:9 | "dev": "DEV=true node esbuild.mjs" | Runs esbuild in watch mode to rebuild Web UI static assets on source changes. |  | `{"env": [{"name": "DEV", "at": "web/esbuild.mjs:19"}], "tools": [{"name": "node", "at": "web/.nvmrc:1"}]}` | not measured |  |  |  |  |  |  |  |  |  | `{"DEV": "true"}` |  |  |  |
| prepares | android | . | vcpkg, install, openssl, curl | ci | dichiarato | .github/workflows/actions.yml:1161 | vcpkg install openssl curl | Installs arm64-android OpenSSL and libcurl packages via vcpkg before building the Android library. |  | `{"env": [{"name": "VCPKG_DEFAULT_TRIPLET", "at": ".github/workflows/actions.yml:1123"}, {"name": "ANDROID_NDK_HOME", "at": "cmake/VcpkgAndroid.cmake:26"}, {"name": "VCPKG_ROOT", "at": "cmake/VcpkgAndroid.cmake:39"}], "tools": [{"name": "vcpkg", "at": ".github/workflows/actions.yml:1155"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | android | android | gradle, build | ci | dichiarato | .github/workflows/actions.yml:1166 | gradle build | Builds the Android Gradle AAR library wrapping native libtransmission via CMake externalNativeBuild. |  | `{"env": [{"name": "VCPKG_DEFAULT_TRIPLET", "at": ".github/workflows/actions.yml:1123"}, {"name": "ANDROID_NDK_HOME", "at": "cmake/VcpkgAndroid.cmake:26"}, {"name": "VCPKG_ROOT", "at": "cmake/VcpkgAndroid.cmake:39"}], "tools": [{"name": "gradle", "at": ".github/workflows/actions.yml:1144"}, {"name": "java", "at": ".github/workflows/actions.yml:1138"}]}` | not measured |  |  |  | `[{"root": ".", "argv": ["sdkmanager", "ndk;27.3.13750724"], "declared_in": ".github/workflows/actions.yml:1152"}, {"root": ".", "argv": ["vcpkg", "install", "openssl", "curl"], "declared_in": ".github/workflows/actions.yml:1161"}]` |  |  |  |  |  |  |  |  |  |
| builds | Transmission | . | xcodebuild, -project, src/Transmission.xcodeproj, -scheme, Transmission, -configuration, Release - Debug, -derivedDataPath, pfx, ONLY_ACTIVE_ARCH=NO, build | ci | dichiarato | .github/workflows/actions.yml:481 | xcodebuild -project src/Transmission.xcodeproj -scheme Transmission -configuration 'Release - Debug' | Builds universal Transmission.app and its embedded QuickLookExtension via Xcode in macOS CI. |  | `{"files": [{"name": "Transmission.xcodeproj/project.pbxproj", "at": "Transmission.xcodeproj/project.pbxproj:2734"}], "tools": [{"name": "xcodebuild", "at": ".github/workflows/actions.yml:481"}]}` | not measured |  |  |  |  | CI checks the repository out into src/ and pipes output to xcbeautify; locally pass -project Transmission.xcodeproj. | QuickLookExtension, libtransmission |  |  |  |  |  |  |  |
| starts | transmission-daemon | . | transmission-daemon, -f, --log-level=error | project | dichiarato | daemon/transmission-daemon.service.in:10 | ExecStart=@CMAKE_INSTALL_FULL_BINDIR@/@TR_NAME@-daemon -f --log-level=error | Starts the headless Transmission daemon in the foreground serving the JSON-RPC API and Web UI on port 9091. |  | `{"commands": [{"name": "cmake --build build --target transmission-daemon", "at": "daemon/CMakeLists.txt:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  | 9091 | libtransmission/constants.h:21 | `[{"service": "RPC and Web UI HTTP server", "port": 9091, "port_in": "libtransmission/constants.h:21"}, {"service": "BitTorrent peer wire listener", "port": 51413, "port_in": "libtransmission/constants.h:19"}]` |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | runner | scope | rests_on | before | in_daodan | targets | env | needs | surface | port | port_in | note | whole_system | ports |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | libtransmission-test |  | . | ctest, --test-dir, build, -R, ^LT\., --output-on-failure | proposal | proposto | Runs only the libtransmission core GoogleTest unit test suite via CTest. | tests/libtransmission/CMakeLists.txt registers all libtransmission GoogleTest tests with the LT. CTest prefix. | googletest | unit | tests/libtransmission/CMakeLists.txt:101, CMakeLists.txt:936 | `[{"root": ".", "argv": ["cmake", "-B", "build", "-DENABLE_TESTS=ON"], "declared_in": "CMakeLists.txt:81"}, {"root": ".", "argv": ["cmake", "--build", "build", "--target", "libtransmission-test"], "declared_in": "tests/libtransmission/CMakeLists.txt:3"}]` | not measured | transmission |  |  |  |  |  |  |  |  |
| tests | libtransmission-app-test |  | . | ctest, --test-dir, build, -R, ^LTA\., --output-on-failure | proposal | proposto | Runs only the libtransmission-app GoogleTest unit test suite via CTest. | tests/libtransmission-app/CMakeLists.txt registers libtransmission-app GoogleTest tests with the LTA. CTest prefix. | googletest | unit | tests/libtransmission-app/CMakeLists.txt:21, CMakeLists.txt:936 | `[{"root": ".", "argv": ["cmake", "-B", "build", "-DENABLE_TESTS=ON"], "declared_in": "CMakeLists.txt:81"}, {"root": ".", "argv": ["cmake", "--build", "build", "--target", "libtransmission-app-test"], "declared_in": "tests/libtransmission-app/CMakeLists.txt:3"}]` | not measured | transmission-app |  |  |  |  |  |  |  |  |
| tests | qt-test-filterbar |  | . | ctest, --test-dir, build, -R, ^QT\.filterbar$, --output-on-failure | proposal | proposto | Runs the Qt FilterBar unit test offscreen via CTest. | tests/qt/CMakeLists.txt registers QT.filterbar under CTest with QT_QPA_PLATFORM=offscreen on Unix. | qttest | unit | tests/qt/CMakeLists.txt:16, tests/qt/CMakeLists.txt:22, tests/qt/CMakeLists.txt:26 |  | not measured | transmission-qt-lib, transmission-qt | `{"QT_QPA_PLATFORM": "offscreen"}` | `{"env": [{"name": "QT_QPA_PLATFORM", "at": "tests/qt/CMakeLists.txt:22"}]}` |  |  |  |  |  |  |
| tests | qt-test-prefs |  | . | ctest, --test-dir, build, -R, ^QT\.prefs$, --output-on-failure | proposal | proposto | Runs the Qt Prefs unit test offscreen via CTest. | tests/qt/CMakeLists.txt registers QT.prefs under CTest. | qttest | unit | tests/qt/CMakeLists.txt:16, tests/qt/CMakeLists.txt:22, tests/qt/CMakeLists.txt:27 |  | not measured | transmission-qt-lib, transmission-qt | `{"QT_QPA_PLATFORM": "offscreen"}` | `{"env": [{"name": "QT_QPA_PLATFORM", "at": "tests/qt/CMakeLists.txt:22"}]}` |  |  |  |  |  |  |
| tests | qt-test-rpcclient |  | . | ctest, --test-dir, build, -R, ^QT\.rpcclient$, --output-on-failure | proposal | proposto | Runs the Qt RpcClient unit test offscreen via CTest. | tests/qt/CMakeLists.txt registers QT.rpcclient under CTest. | qttest | unit | tests/qt/CMakeLists.txt:16, tests/qt/CMakeLists.txt:22, tests/qt/CMakeLists.txt:28 |  | not measured | transmission-qt-lib, transmission-qt | `{"QT_QPA_PLATFORM": "offscreen"}` | `{"env": [{"name": "QT_QPA_PLATFORM", "at": "tests/qt/CMakeLists.txt:22"}]}` |  |  |  |  |  |  |
| tests | qt-test-session |  | . | ctest, --test-dir, build, -R, ^QT\.session$, --output-on-failure | proposal | proposto | Runs the Qt Session unit test offscreen via CTest. | tests/qt/CMakeLists.txt registers QT.session under CTest. | qttest | unit | tests/qt/CMakeLists.txt:16, tests/qt/CMakeLists.txt:22, tests/qt/CMakeLists.txt:29 |  | not measured | transmission-qt-lib, transmission-qt | `{"QT_QPA_PLATFORM": "offscreen"}` | `{"env": [{"name": "QT_QPA_PLATFORM", "at": "tests/qt/CMakeLists.txt:22"}]}` |  |  |  |  |  |  |
| tests | transmission-show |  | . | ctest, --test-dir, build, -R, ^transmission-show-, --output-on-failure | proposal | proposto | Runs the six transmission-show golden CLI output tests via CTest. | tests/utils/CMakeLists.txt registers six transmission-show-* golden output CTest cases. | ctest | integration | tests/utils/CMakeLists.txt:14, tests/utils/run_transmission_show.cmake:18 |  | not measured |  |  | `{"env": [{"name": "LC_ALL", "at": "tests/utils/run_transmission_show.cmake:18"}, {"name": "TZ", "at": "tests/utils/run_transmission_show.cmake:22"}]}` |  |  |  |  |  |  |
| builds | transmission-mac |  | . | cmake, --build, build, --target, transmission-mac | proposal | proposto | Builds the macOS desktop application bundle through CMake. | macosx/CMakeLists.txt defines the transmission-mac MACOSX_BUNDLE executable target. |  |  | macosx/CMakeLists.txt:36, CMakeLists.txt:76 | `[{"root": ".", "argv": ["cmake", "-B", "build", "-DENABLE_MAC=ON"], "declared_in": "CMakeLists.txt:76"}]` | not measured | vdkqueue |  |  |  |  |  |  |  |  |
| builds | transmission-qt |  | . | cmake, --build, build, --target, transmission-qt | proposal | proposto | Builds the Qt desktop client executable through CMake. | qt/CMakeLists.txt defines the transmission-qt executable target. |  |  | qt/CMakeLists.txt:234, CMakeLists.txt:75 | `[{"root": ".", "argv": ["cmake", "-B", "build", "-DENABLE_QT=ON"], "declared_in": "CMakeLists.txt:75"}]` | not measured |  |  |  |  |  |  |  |  |  |
| builds | transmission-gtk |  | . | cmake, --build, build, --target, transmission-gtk | proposal | proposto | Builds the GTK desktop client executable through CMake. | gtk/CMakeLists.txt defines the transmission-gtk executable target. |  |  | gtk/CMakeLists.txt:3, CMakeLists.txt:74 | `[{"root": ".", "argv": ["cmake", "-B", "build", "-DENABLE_GTK=ON"], "declared_in": "CMakeLists.txt:74"}]` | not measured |  |  |  |  |  |  |  |  |  |
| starts | transmission-web | Web interface | . | ./build/daemon/transmission-daemon, --foreground | proposal | proposto | Starts transmission-daemon serving the Web UI at http://localhost:9091/transmission/web/. | The Web UI is static assets in web/public_html served at /transmission/web/ by transmission-daemon when TRANSMISSION_WEB_HOME points to web/public_html. |  |  | libtransmission/platform.cc:223, libtransmission/constants.h:21, libtransmission/rpc-server.cc:601, daemon/transmission-daemon.service.in:10 | `[{"root": "web", "argv": ["npm", "run", "build"], "declared_in": "web/package.json:8"}, {"root": ".", "argv": ["cmake", "--build", "build", "--target", "transmission-daemon"], "declared_in": "daemon/CMakeLists.txt:1"}]` | not measured |  | `{"TRANSMISSION_WEB_HOME": "web/public_html"}` | `{"env": [{"name": "TRANSMISSION_WEB_HOME", "at": "libtransmission/platform.cc:223"}]}` | web | 9091 | libtransmission/constants.h:21 |  |  |  |
| starts | transmission-qt | Qt desktop client | . | ./build/qt/transmission-qt | proposal | proposto | Launches the native Qt desktop BitTorrent client. | qt/CMakeLists.txt builds the transmission-qt desktop executable. |  |  | qt/CMakeLists.txt:234, qt/main.cc:162 | `[{"root": ".", "argv": ["cmake", "-B", "build", "-DENABLE_QT=ON"], "declared_in": "CMakeLists.txt:75"}, {"root": ".", "argv": ["cmake", "--build", "build", "--target", "transmission-qt"], "declared_in": "qt/CMakeLists.txt:234"}]` | not measured |  |  |  | desktop |  |  | Native desktop GUI; optional embedded HTTP RPC server on port 9091 is disabled by default (libtransmission/session-settings.h:298). |  |  |
| starts | transmission-gtk | GTK desktop client | . | ./build/gtk/transmission-gtk | proposal | proposto | Launches the native GTK desktop BitTorrent client. | gtk/CMakeLists.txt builds the transmission-gtk desktop executable. |  |  | gtk/CMakeLists.txt:3, gtk/main.cc:69 | `[{"root": ".", "argv": ["cmake", "-B", "build", "-DENABLE_GTK=ON"], "declared_in": "CMakeLists.txt:74"}, {"root": ".", "argv": ["cmake", "--build", "build", "--target", "transmission-gtk"], "declared_in": "gtk/CMakeLists.txt:3"}]` | not measured |  |  |  | desktop |  |  | Native desktop GUI; optional embedded HTTP RPC server on port 9091 is disabled by default (libtransmission/session-settings.h:298). |  |  |
| starts | transmission-mac | macOS desktop client | . | open, build/macosx/Transmission.app | proposal | proposto | Launches the native macOS Transmission.app desktop client. | macosx/CMakeLists.txt builds Transmission.app as a macOS application bundle. |  |  | macosx/CMakeLists.txt:36, macosx/CMakeLists.txt:430, macosx/main.mm:15 | `[{"root": ".", "argv": ["cmake", "-B", "build", "-DENABLE_MAC=ON"], "declared_in": "CMakeLists.txt:76"}, {"root": ".", "argv": ["cmake", "--build", "build", "--target", "transmission-mac"], "declared_in": "macosx/CMakeLists.txt:36"}]` | not measured |  |  |  | desktop |  |  | Native desktop GUI; optional embedded HTTP RPC server on port 9091 is disabled by default (macosx/Defaults.plist:133). |  |  |
| starts | Transmission | macOS desktop client | . | open, build/Release/Transmission.app | proposal | proposto | Launches the Xcode-built Transmission.app desktop client on macOS. | Transmission.xcodeproj produces Transmission.app as the native macOS application bundle. |  |  | Transmission.xcodeproj/project.pbxproj:2734, Transmission.xcodeproj/project.pbxproj:2753 |  | not measured |  |  |  | desktop |  |  | Native desktop GUI; optional embedded HTTP RPC server on port 9091 is disabled by default (macosx/Defaults.plist:133). |  |  |
| starts | transmission-remote |  | . | ./build/utils/transmission-remote, localhost:9091, --list | proposal | proposto | Runs the transmission-remote CLI client to list torrents on a running daemon. | utils/CMakeLists.txt builds transmission-remote which connects to localhost:9091 by default. |  |  | utils/CMakeLists.txt:1, utils/remote.cc:3623, utils/remote.cc:3630 |  | not measured |  |  |  |  |  |  |  |  |  |
| starts | transmission-create |  | . | ./build/utils/transmission-create, --help | proposal | proposto | Invokes transmission-create to create a .torrent file from local files. | utils/CMakeLists.txt builds the transmission-create CLI utility. |  |  | utils/CMakeLists.txt:1, utils/create.cc:143 |  | not measured |  |  |  |  |  |  |  |  |  |
| starts | transmission-edit |  | . | ./build/utils/transmission-edit, --help | proposal | proposto | Invokes transmission-edit to modify tracker URLs inside a .torrent file. | utils/CMakeLists.txt builds the transmission-edit CLI utility. |  |  | utils/CMakeLists.txt:1, utils/edit.cc:352 |  | not measured |  |  |  |  |  |  |  |  |  |
| starts | transmission-show |  | . | ./build/utils/transmission-show, --help | proposal | proposto | Invokes transmission-show to inspect and optionally scrape a .torrent file. | utils/CMakeLists.txt builds the transmission-show CLI utility. |  |  | utils/CMakeLists.txt:1, utils/show.cc:410 |  | not measured |  |  |  |  |  |  |  |  |  |
| starts | transmission-cli |  | . | ./build/cli/transmission-cli, --help | proposal | proposto | Invokes the deprecated standalone single-torrent transmission-cli client. | cli/CMakeLists.txt builds the optional legacy transmission-cli executable when -DENABLE_CLI=ON. |  |  | cli/CMakeLists.txt:1, cli/cli.cc:327, CMakeLists.txt:80 |  | not measured |  |  |  |  |  |  |  |  |  |
| starts |  |  | . | ./build/daemon/transmission-daemon, --foreground | proposal | proposto | Starts the whole Transmission daemon and Web UI locally after building from source. | Running transmission-daemon with TRANSMISSION_WEB_HOME=web/public_html starts the full local BitTorrent engine, JSON-RPC API, and Web UI together. |  |  | CMakeLists.txt:73, daemon/transmission-daemon.service.in:10, libtransmission/constants.h:21, libtransmission/platform.cc:223, web/package.json:8 | `[{"root": ".", "argv": ["git", "submodule", "update", "--init", "--recursive"], "declared_in": "README.md:71"}, {"root": ".", "argv": ["cmake", "-B", "build", "-DCMAKE_BUILD_TYPE=RelWithDebInfo"], "declared_in": "README.md:39"}, {"root": ".", "argv": ["cmake", "--build", "build"], "declared_in": "README.md:41"}]` | not measured |  | `{"TRANSMISSION_WEB_HOME": "web/public_html"}` | `{"env": [{"name": "TRANSMISSION_WEB_HOME", "at": "libtransmission/platform.cc:223"}]}` |  | 9091 | libtransmission/constants.h:21 |  | yes | `[{"service": "RPC and Web UI HTTP server", "port": 9091, "port_in": "libtransmission/constants.h:21"}, {"service": "BitTorrent peer wire listener", "port": 51413, "port_in": "libtransmission/constants.h:19"}]` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TRANSMISSION_HOME | Overrides the default Transmission configuration directory holding settings.json, resume/, torrents/, and blocklists/. | no | transmission, transmission-daemon, transmission-cli, transmission-qt, transmission-gtk, transmission-mac | starts, tests | libtransmission/platform.cc:166 | no | libtransmission/platform.cc:107 | `[{"where": "docs", "at": "daemon/transmission-daemon.1:145", "how": "empty"}]` |  |
| TRANSMISSION_WEB_HOME | Overrides the directory from which the embedded HTTP server serves Web UI static assets. | no | transmission, transmission-daemon, transmission-web | starts | libtransmission/platform.cc:223 | no | libtransmission/platform.cc:289 |  |  |
| CLUTCH_HOME | Legacy alias for overriding the Web UI static assets directory checked before TRANSMISSION_WEB_HOME. | no | transmission | starts | libtransmission/platform.cc:218 | no |  |  |  |
| XDG_CONFIG_HOME | XDG base directory used on Unix to locate the default Transmission configuration directory. | no | transmission | starts, tests | libtransmission/platform.cc:107 | no | libtransmission/platform.cc:107 |  |  |
| XDG_DATA_HOME | XDG user data directory searched when locating installed Web UI assets. | no | transmission | starts | libtransmission/platform.cc:289 | no | libtransmission/platform.cc:289 |  |  |
| XDG_DATA_DIRS | Colon-separated XDG system data directories searched when locating installed Web UI assets. | no | transmission | starts | libtransmission/platform.cc:301 | no | libtransmission/platform.cc:301 |  |  |
| TR_AUTH | Username and password pair (user:password) read by transmission-remote when invoked with --authenv. | yes | transmission-remote | starts | utils/remote.cc:2642 | no |  |  | HTTP Basic RPC authentication via --authenv |
| TR_RPC_VERBOSE | Enables verbose JSON-RPC request and response logging in the Qt and GTK clients when set. | no | transmission-qt-lib, transmission-gtk | starts, debug | qt/RpcClient.h:108, gtk/Session.cc:1142 | no |  |  | verbose RPC request logging |
| TR_CURL_VERBOSE | Enables verbose libcurl diagnostics for tracker, webseed, blocklist, and port-check HTTP requests. | no | transmission | starts, debug | libtransmission/web.cc:453, libtransmission/announcer-http.cc:51 | no |  |  | verbose libcurl HTTP logging |
| TR_CURL_SSL_NO_VERIFY | Disables TLS peer certificate verification for libcurl requests when set. | no | transmission | starts, debug | libtransmission/web.cc:454 | no | libtransmission/web.cc:454 |  | disable libcurl TLS certificate verification |
| TR_CURL_PROXY_SSL_NO_VERIFY | Disables TLS certificate verification for HTTPS proxies in libcurl when set. | no | transmission | starts, debug | libtransmission/web.cc:455 | no | libtransmission/web.cc:455 |  | disable libcurl HTTPS proxy certificate verification |
| CURL_CA_BUNDLE | Path to a custom CA bundle PEM file passed to libcurl CURLOPT_CAINFO. | no | transmission | starts | libtransmission/web.cc:192 | no |  |  | custom CA certificate bundle for HTTPS requests |
| TR_SAVE_VERSION_FORMAT | Selects JSON/settings serialization schema style (defaults to 4; set to 5 for Transmission 5 snake_case format). | no | transmission | starts, tests | libtransmission/api-compat.cc:1131 | no | libtransmission/api-compat.cc:1131 |  |  |
| DEV | Runs esbuild in incremental watch mode instead of a single rebuild. | no | transmission-web | builds | web/esbuild.mjs:19 | no |  | `[{"where": "script", "at": "web/package.json:9", "how": "literal"}]` | esbuild watch mode |
| ANDROID_NDK_HOME | Path to the Android NDK installation chained into CMAKE_TOOLCHAIN_FILE when VCPKG_TARGET_ANDROID is enabled. | no | android, transmission | builds, prepares | cmake/VcpkgAndroid.cmake:26, cmake/VcpkgAndroid.cmake:95 | yes |  |  | Android NDK cross-compilation via CMake |
| VCPKG_ROOT | Path to the vcpkg root directory providing vcpkg.cmake during Android native builds. | no | android, transmission | builds, prepares | cmake/VcpkgAndroid.cmake:39, cmake/VcpkgAndroid.cmake:96 | yes |  |  | vcpkg toolchain integration for Android builds |
| VCPKG_DEFAULT_TRIPLET | Default vcpkg triplet (arm64-android) used by the Android CI job. | no | android | prepares, builds | .github/workflows/actions.yml:1123 | no |  | `[{"where": "ci", "at": ".github/workflows/actions.yml:1123", "how": "literal"}]` |  |
| QT_QPA_PLATFORM | Sets Qt platform plugin to offscreen for headless QtTest execution. | no | qt-test-filterbar, qt-test-prefs, qt-test-rpcclient, qt-test-session | tests | tests/qt/CMakeLists.txt:22, .github/actions/set-test-env/action.yml:46, .github/workflows/actions.yml:1374 | no | tests/qt/CMakeLists.txt:22 | `[{"where": "ci", "at": ".github/actions/set-test-env/action.yml:46", "how": "literal"}, {"where": "ci", "at": ".github/workflows/actions.yml:1374", "how": "literal"}]` |  |
| CTEST_OUTPUT_ON_FAILURE | Instructs CTest to print full failing test output automatically. | no | libtransmission-test, libtransmission-app-test | tests | .github/actions/set-test-env/action.yml:45 | no |  | `[{"where": "ci", "at": ".github/actions/set-test-env/action.yml:45", "how": "literal"}]` |  |
| GTEST_OUTPUT | Configures GoogleTest XML report output directory in GitHub Actions. | no | libtransmission-test, libtransmission-app-test | tests | .github/workflows/actions.yml:15 | no |  | `[{"where": "ci", "at": ".github/workflows/actions.yml:15", "how": "literal"}]` |  |
| ASAN_OPTIONS | AddressSanitizer runtime options configured for sanitizer CI test runs. | no | libtransmission-test, libtransmission-app-test | tests | .github/actions/set-test-env/action.yml:81 | no |  | `[{"where": "ci", "at": ".github/actions/set-test-env/action.yml:81", "how": "literal"}]` |  |
| UBSAN_OPTIONS | UndefinedBehaviorSanitizer runtime options configured for sanitizer CI test runs. | no | libtransmission-test, libtransmission-app-test | tests | .github/actions/set-test-env/action.yml:89 | no |  | `[{"where": "ci", "at": ".github/actions/set-test-env/action.yml:89", "how": "literal"}]` |  |
| LSAN_OPTIONS | LeakSanitizer runtime options configured for sanitizer CI test runs. | no | libtransmission-test, libtransmission-app-test | tests | .github/actions/set-test-env/action.yml:97 | no |  | `[{"where": "ci", "at": ".github/actions/set-test-env/action.yml:97", "how": "literal"}]` |  |
| LC_ALL | Forces en_US.UTF-8 locale when running transmission-show golden comparison tests. | no | transmission-show | tests | tests/utils/run_transmission_show.cmake:18 | no | tests/utils/run_transmission_show.cmake:18 | `[{"where": "script", "at": "tests/utils/run_transmission_show.cmake:18", "how": "literal"}]` |  |
| TZ | Forces UTC timezone for deterministic timestamp formatting in transmission-show tests. | no | transmission-show | tests | tests/utils/run_transmission_show.cmake:22 | no | tests/utils/run_transmission_show.cmake:22 | `[{"where": "script", "at": "tests/utils/run_transmission_show.cmake:22", "how": "literal"}]` |  |
| JENKINS_URL | Detected by CMake to source VCS revision from GIT_COMMIT on Jenkins. | no | transmission | builds | CMakeLists.txt:205 | no |  |  |  |
| GIT_COMMIT | Git revision hash embedded in version.h when building under Jenkins. | no | transmission | builds | CMakeLists.txt:206 | no |  |  |  |
| TEAMCITY_PROJECT_NAME | Detected by CMake to source VCS revision from BUILD_VCS_NUMBER on TeamCity. | no | transmission | builds | CMakeLists.txt:207 | no |  |  |  |
| BUILD_VCS_NUMBER | VCS revision hash embedded in version.h when building under TeamCity. | no | transmission | builds | CMakeLists.txt:208 | no |  |  |  |
| LGTM_SRC | Disables automatic clang-tidy when set during LGTM analysis builds. | no | transmission | builds | CMakeLists.txt:887 | no |  |  |  |
| APPVEYOR | Disables automatic clang-tidy when building on AppVeyor CI. | no | transmission | builds | CMakeLists.txt:887 | no |  |  |  |
| DESTDIR | Staged installation root prefix honored by macOS bundle fixup install hooks. | no | transmission-mac, transmission-mac-qlappex | builds, release | macosx/CMakeLists.txt:446, macosx/QuickLookExtension/CMakeLists.txt:118 | no |  |  |  |
| TR_SKIP_HOOKS | Bypasses the Git pre-commit code_style.sh check when non-empty. | no |  | prepares | extras/pre-commit:3 | no |  |  |  |
| TR_ARCH | Target Windows CPU architecture (x86 or x64) in the AppVeyor CI matrix. | no |  | builds, tests, release | appveyor.yml:41, appveyor.yml:103 | no |  | `[{"where": "ci", "at": "appveyor.yml:15", "how": "literal"}]` |  |
| QT_VERSION | Target Qt major version (5 or 6) in the AppVeyor Windows CI matrix. | no |  | builds, tests | appveyor.yml:89 | no |  | `[{"where": "ci", "at": "appveyor.yml:16", "how": "literal"}]` |  |
| APPVEYOR_BUILD_FOLDER | Checkout path supplied by AppVeyor to invoke release/windows/main.ps1. | no |  | builds, tests | appveyor.yml:85, appveyor.yml:101 | no |  |  |  |
| APPVEYOR_REPO_BRANCH | Current Git branch supplied by AppVeyor for build version tagging and debug symbol packing. | no |  | builds, release | appveyor.yml:46, appveyor.yml:90 | no |  |  |  |
| APPVEYOR_REPO_TAG | AppVeyor flag enabling debug symbol packaging and tagged release webhook deployment. | no |  | builds, release | appveyor.yml:90, appveyor.yml:119 | no |  |  |  |
| CCACHE_DIR | Directory used by ccache in AppVeyor Windows builds. | no |  | builds | appveyor.yml:79 | no |  | `[{"where": "ci", "at": "appveyor.yml:79", "how": "reference"}]` |  |
| CCACHE_MAXSIZE | Maximum ccache cache size configured in AppVeyor Windows builds. | no |  | builds | appveyor.yml:80 | no |  | `[{"where": "ci", "at": "appveyor.yml:80", "how": "literal"}]` |  |
| AWS_ACCESS_KEY_ID | AppVeyor encrypted AWS access key ID used when deploying Windows build artifacts. | yes |  | release | appveyor.yml:4 | no |  | `[{"where": "ci", "at": "appveyor.yml:4", "how": "secret"}]` | AppVeyor Windows artifact deployment to S3 |
| AWS_SECRET_ACCESS_KEY | AppVeyor encrypted AWS secret access key used when deploying Windows build artifacts. | yes |  | release | appveyor.yml:6 | no |  | `[{"where": "ci", "at": "appveyor.yml:6", "how": "secret"}]` | AppVeyor Windows artifact deployment to S3 |
| AWS_S3_BUCKET_NAME | AppVeyor encrypted target S3 bucket name for Windows release artifacts. | yes |  | release | appveyor.yml:8 | no |  | `[{"where": "ci", "at": "appveyor.yml:8", "how": "secret"}]` | AppVeyor Windows artifact deployment to S3 |
| GITHUB_TOKEN | GitHub Actions token passed to action-update-license-year to open copyright update pull requests. | yes |  | release | .github/workflows/update-copyright.yml:19, .github/workflows/update-copyright.yml:25, .github/workflows/update-copyright.yml:33, .github/workflows/update-copyright.yml:44 | no |  | `[{"where": "ci", "at": ".github/workflows/update-copyright.yml:19", "how": "secret"}]` | automated annual copyright year PR workflow |
| GITHUB_BASE_REF | Base branch reference provided by GitHub Actions pull_request jobs to diff generated Web UI assets. | no | transmission-web | builds | .github/workflows/webapp.yml:46, .github/workflows/webapp.yml:105 | no |  |  |  |
| ASAN_SYMBOLIZER_PATH | Path to llvm-symbolizer exported by the set-test-env GitHub Action for sanitizer stack traces. | no | libtransmission-test, libtransmission-app-test | tests | .github/actions/set-test-env/action.yml:60 | no |  | `[{"where": "ci", "at": ".github/actions/set-test-env/action.yml:60", "how": "reference"}]` |  |
| DEPS_PREFIX | Prefix directory holding prebuilt Windows third-party CMake dependencies in GitHub Actions. | no | transmission, libtransmission-test | prepares, builds | .github/workflows/actions.yml:440, .github/workflows/actions.yml:703 | no |  | `[{"where": "ci", "at": ".github/actions/prepare-deps-win32/action.yml:16", "how": "literal"}]` |  |
| VCVARSALL | Path to Visual Studio vcvarsall.bat discovered by setup-vs-env-win32 for Windows MSVC CI jobs. | no | transmission, transmission-app, libtransmission-test | builds | .github/workflows/actions.yml:445, .github/workflows/actions.yml:455 | no |  | `[{"where": "ci", "at": ".github/actions/setup-vs-env-win32/action.yml:38", "how": "reference"}]` |  |
| VC_ARCH | Target MSVC architecture passed to vcvarsall.bat in Windows GitHub Actions jobs. | no | transmission, transmission-app, libtransmission-test | builds | .github/workflows/actions.yml:445, .github/workflows/actions.yml:455 | no |  | `[{"where": "ci", "at": ".github/actions/setup-vs-env-win32/action.yml:39", "how": "reference"}]` |  |
| RUNNER_TEMP | GitHub Actions runner temporary directory used by run-tests to track CTest crash markers. | no | libtransmission-test, libtransmission-app-test | tests | .github/actions/run-tests/action.yml:122 | no |  |  |  |
| TMPDIR | Temporary directory overridden in CI test steps to keep Unix socket paths within length limits. | no | libtransmission-test, libtransmission-app-test | tests | .github/workflows/actions.yml:557, .github/workflows/actions.yml:651, .github/workflows/actions.yml:855, .github/workflows/actions.yml:1106 | no |  | `[{"where": "ci", "at": ".github/workflows/actions.yml:557", "how": "reference"}]` |  |
| TR_SHOW_MENU_ICONS | Forces display of menu icons in the Qt desktop client even under GNOME when non-empty. | no | transmission-qt-lib | starts | qt/NativeIcon.cc:520 | no |  |  | force Qt menu icons on GNOME desktops |
| XDG_CURRENT_DESKTOP | Desktop environment identifier inspected by the Qt client to detect GNOME menu icon conventions. | no | transmission-qt-lib | starts | qt/NativeIcon.cc:521 | no |  |  |  |
| HOME | User home directory used to derive default config, XDG data, and Downloads paths. | no | transmission | starts, tests | libtransmission/platform.cc:77 | no |  |  |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| transmission | Web interface | basic | WWW-Authenticate | Optional HTTP Basic authentication on /transmission/web/ and /transmission/rpc (disabled by default on localhost; enabled via rpc_authentication_required and --username/--password or settings.json). | libtransmission/rpc-server.cc:576 | libtransmission/rpc-server.cc:512 | `{"from": "none", "env": []}` | RPC Basic authentication and session handshake, Web UI torrent addition and control, Session preferences and bandwidth group configuration |
| transmission |  | basic | is_authorized(server, evhttp_find_header(input_headers, "Authorization")) | Optional HTTP Basic authentication for JSON-RPC 2.0 API clients (transmission-remote via TR_AUTH or --auth, and Qt SessionDialog remote mode). | libtransmission/rpc-server.cc:570 | libtransmission/rpc-server.cc:512 | `{"from": "none", "env": ["TR_AUTH"]}` | CLI remote daemon administration, Qt remote daemon connection |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level docs/, news/, licenses/, icons/, icon.png, and root documentation files (README.md, CONTRIBUTING.md, AUTHORS, COPYING, CLAUDE.md) are not runtime node members | Documentation, release notes, license texts, and static icon artwork outside executable runtime modules. |
| Top-level third-party/ directory (17 Git submodules plus vendored madler-crcany and wildmat) and macosx/Sparkle.framework are not modeled as separate application nodes | Third-party libraries and Git submodules are external build dependencies rather than product subsystems. |
| Top-level .tx/ folder and dotfiles (.clang-format*, .gitattributes, .gitignore, .gitmodules) are not runtime node members | Transifex translation tooling configuration and Git/formatter metadata. |
| Tracker favicon HTTP fetches in qt/FaviconCache.cc and gtk/FaviconCache.cc (via libtransmission-app/favicon-cache.h) are not broken out as a separate external service node | Secondary cosmetic icon fetches cached under the client cache directory; core tracker communication is modeled via BitTorrent trackers. |
| Optional sample email dispatch in extras/send-email-when-torrent-done.sh via external nail/SMTP is not modeled as an active runtime SMTP service node | Transmission itself has no built-in SMTP client; the shell script is an unconfigured example installed as documentation for User completion hook script. |

### Of the graph

| what | class |
| --- | --- |
| 64 individual GoogleTest source files under tests/libtransmission/ (63 .cc test files plus utils-apple-test.mm) and 6 transmission-show fixture tests under tests/utils/CMakeLists.txt are summarized at target level in entry_points.test rather than enumerated per test case. | large_surface_not_enumerated |
| Direct C/C++ in-process API calls from transmission-gtk, transmission-mac, transmission-daemon, transmission-cli, and utils/* into libtransmission are captured as cmake-link/xcode-dependency module edges rather than per-function edges. | in_process_library_calls |
| 5 app/CLI Xcode targets in Transmission.xcodeproj/project.pbxproj that duplicate CMake target names (transmission-daemon, transmission-remote, transmission-create, transmission-edit, transmission-show) plus 10 third-party static library Xcode targets (wildmat, madler-crcany, and 8 Git submodule targets) are omitted from graph.json modules (the 6 project/vendored targets are tracked in expected.json). | duplicate_build_system_targets |
| 17 Git submodules under third-party/ are external libraries with empty gitlink folders in a non-recursive checkout and are excluded from internal modules. | submodule_not_materialized |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| transmission-web | web/ has no unit or browser test suite declared | web/package.json defines only build, dev, generate-buildonly, and lint scripts; no Jest, Vitest, or Playwright tests exist. | no_tests |
| transmission-daemon | daemon/ has no dedicated test target | tests/ covers libtransmission, libtransmission-app, qt, and utils/transmission-show only. | no_tests |
| transmission-gtk | gtk/ has no unit or UI test target | No GTK test executables exist under tests/. | no_tests |
| transmission-mac | macosx/ has no XCTest or UI test target | Neither macosx/CMakeLists.txt nor Transmission.xcodeproj declares macOS UI/unit test targets. | no_tests |
| android | android/ has no Gradle instrumented or unit tests | android/ contains only build.gradle, gradle.properties, and AndroidManifest.xml. | no_tests |
| transmission-remote | transmission-remote has no dedicated CTest target | tests/utils/CMakeLists.txt invokes only transmission-show. | no_tests |
| transmission-create | transmission-create has no dedicated CTest target | tests/utils/CMakeLists.txt invokes only transmission-show. | no_tests |
| transmission-edit | transmission-edit has no dedicated CTest target | tests/utils/CMakeLists.txt invokes only transmission-show. | no_tests |
| transmission-cli | cli/ has no test target | transmission-cli is deprecated and disabled by default (ENABLE_CLI=OFF). | no_tests |
| transmission-web | Web interface has no browser-driven UI tests | No Playwright, Cypress, or Selenium tests exist in the repository. | no_ui_tests |
| transmission-qt | Qt desktop client has unit-level QtTest targets (filterbar, prefs, rpcclient, session) but no full GUI end-to-end tests | tests/qt/ runs headless offscreen component tests rather than full window interaction tests. | no_ui_tests |
| transmission-gtk | GTK desktop client has no UI tests | No automated GTK GUI tests are declared. | no_ui_tests |
| transmission-mac | macOS desktop client has no XCUITest or UI tests | No macOS UI test target is defined in CMake or Transmission.xcodeproj. | no_ui_tests |
|  | No IDE debug launcher configuration is declared in the repository | No .vscode/launch.json or portable debugger wrapper exists (daemon/my-valgrind.sh is a legacy cachegrind script with a hardcoded personal path); developers build with RelWithDebInfo or Debug and attach gdb, lldb, Visual Studio, or Xcode. | no_debug |
| transmission | No seeded username or password exists when RPC Basic authentication is enabled | HTTP Basic auth is disabled by default on localhost and requires operator-supplied credentials (--username/--password, settings.json, or TR_AUTH) when enabled. | no_test_account |
| transmission-web | web/package.json declares lint, lint:fix, lint:eslint, lint:prettier, lint:stylelint, and generate-buildonly scripts | Formatting, linting, and generated-manifest scripts fall outside tests/starts/builds/prepares/debug. | other_kind |
|  | Repository declares formatting (./code_style.sh, CMake format/check-format targets), static analysis (clang-tidy CI jobs, .github/workflows/codeql.yml), copyright update (.github/workflows/update-copyright.yml), translation check (release/find-broken-translations.py), source tarball (package_source), and Windows MSI packaging (pack-msi) | Formatting, linting, security scanning, and release packaging commands are outside the five core command kinds. | other_kind |
| transmission-mac-qlappex | The QuickLook extension has no test target | tests/CMakeLists.txt adds only libtransmission, libtransmission-app, utils and qt test directories. | no_tests |
| Transmission | The Xcode Transmission app has no test target | Transmission.xcodeproj declares no XCTest or UI test target. | no_tests |
| transmissioncli | The Xcode transmissioncli tool has no test target | Transmission.xcodeproj declares no test target for it. | no_tests |
| transmissioncli | No file builds or runs the Xcode transmissioncli target | The only xcodebuild in CI builds the Transmission scheme, whose target does not depend on transmissioncli; its CMake counterpart is transmission-cli. | not_started |
