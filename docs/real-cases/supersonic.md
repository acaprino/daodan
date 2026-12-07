# Supersonic (`supersonic`)

Written by `python tests/references/case_pages.py` from the references in `examples/supersonic/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/dweymouth/supersonic |
| commit | f28980f8d79d0c6b43d43b512c99d84a66632e47 |
| licence | GPL-3.0-or-later |
| why | Supersonic is a cross-platform Go and Fyne desktop music player for Subsonic-compatible and Jellyfin servers, with libmpv playback, DLNA casting, an IPC control server over a local socket and OS media integrations; the case proves a single cgo module with platform build tags, a desktop GUI that is also its own command-line remote, and packaging done only by Makefile targets in CI. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 53 |
| flows | 24 |
| flow steps | 97 |
| modules | 1 |
| entry points | 94 |
| routes joined to callers | 25 |
| external calls | 35 |
| stores | 12 |
| declared commands | 52 |
| proposed commands | 2 |
| environment variables | 8 |
| of which secret | 1 |
| logins | 2 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Supersonic | altro |  |  |  | Cross-platform Go and Fyne desktop client for Subsonic-compatible and Jellyfin music servers, with its CI packaging and development container. | .github, .devcontainer, backend, res, scripts, sharedutil, ui, main.go, go.mod, go.sum, Makefile, FyneApp.toml, win_inno_installscript.iss, .golangci.yml, supersonic.code-workspace | `[{"at": "FyneApp.toml:3", "has": "Name = \"Supersonic\""}, {"at": "go.mod:1", "has": "module github.com/supersonic-app/supersonic"}]` |  |  |  |  |  |  |
| Desktop app | applicazione |  | Supersonic | Desktop computer | The Supersonic executable: Fyne main window, playback engine on libmpv or a DLNA renderer, server clients, local caches, IPC control server and OS media integrations. | main.go, backend, ui, res, sharedutil, go.mod, FyneApp.toml | `[{"at": "main.go:52", "has": "backend.StartupApp("}, {"at": "main.go:112", "has": "app.NewWithID(res.AppID)"}]` |  |  |  |  |  |  |
| Main window | schermata |  | Desktop app | Desktop computer | The master window with toolbar, sidebar, browsing pane, toasts, system tray and keyboard shortcuts that hosts every page. | ui/mainwindow.go, ui/sidebar.go, ui/toolbar.go, ui/toastoverlay.go, ui/shortcuts, ui/theme, ui/layouts, ui/container, ui/widgets, ui/util, ui/visualizations, ui/controller/controller.go, ui/controller/windowtheme_darwin.go, ui/controller/windowtheme_other.go, ui/controller/windowtheme_windows.go, ui/controller/windowtheme.m, ui/cursortheme_linux.go, ui/cursortheme_other.go, ui/app_delegate_darwin.go, ui/app_delegate_darwin.m, ui/app_delegate_other.go, ui/dialogs/aboutdialog.go, ui/dialogs/whatsnewdialog.go, ui/dialogs/albuminfodialog.go, ui/dialogs/trackinfodialog.go | `[{"at": "ui/mainwindow.go:58", "has": "func NewMainWindow"}, {"at": "ui/mainwindow.go:84", "has": "NewToolbar("}]` |  |  |  |  |  |  |
| Library browsing pages | schermata |  | Desktop app | Desktop computer | Albums, Album, Artists, Artist, Genres, Genre, Favorites, Playlists, Playlist, All Tracks and Internet Radio Stations pages, created by the router from a route. | ui/browsing/albumpage.go, ui/browsing/albumspage.go, ui/browsing/artistpage.go, ui/browsing/artistspage.go, ui/browsing/browsingpane.go, ui/browsing/favoritespage.go, ui/browsing/genrepage.go, ui/browsing/genrespage.go, ui/browsing/gridviewpage.go, ui/browsing/playlistpage.go, ui/browsing/playlistspage.go, ui/browsing/radiospage.go, ui/browsing/router.go, ui/browsing/trackspage.go, ui/controller/routes.go | `[{"at": "ui/browsing/router.go:34", "has": "func (r Router) CreatePage"}, {"at": "ui/controller/routes.go:44", "has": "All Tracks"}]` |  |  |  |  |  |  |
| Now Playing page | schermata |  | Desktop app | Desktop computer | The Now Playing page with large cover, play queue, related tracks and synced lyrics. | ui/browsing/nowplayingpage.go, ui/widgets/lyricsviewer.go | `[{"at": "ui/browsing/nowplayingpage.go:422", "has": "a.lm.FetchLyricsAsync(tr"}]` |  |  |  |  |  |  |
| Player controls | schermata |  | Desktop app | Desktop computer | The bottom panel with now-playing card, transport buttons, waveform seekbar, volume and the cast menu that picks a local or DLNA player. | ui/bottompanel.go, ui/widgets/playercontrols.go, ui/widgets/auxcontrols.go, ui/widgets/waveformseekbar.go, ui/widgets/nowplayingcard.go, ui/controller/controller.go | `[{"at": "ui/bottompanel.go:135", "has": "OnShowCastMenu(contr.ShowCastMenu)"}, {"at": "ui/controller/controller.go:148", "has": "func (m *Controller) ShowCastMenu"}]` |  |  |  |  |  |  |
| Server connection dialogs | schermata |  | Desktop app | Desktop computer | Connect to Server, Add Server, Edit server and login dialogs, and the controller workflow that tests, stores and connects a server. | ui/dialogs/logindialog.go, ui/dialogs/addeditserverdialog.go, ui/controller/serverconnection.go | `[{"at": "ui/dialogs/logindialog.go:38", "has": "func NewLoginDialog"}, {"at": "ui/controller/serverconnection.go:18", "has": "func (m *Controller) PromptForFirstServer"}]` |  |  |  |  |  |  |
| Settings dialog | schermata |  | Desktop app | Desktop computer | The Settings dialog (general, playback, appearance, equalizer and advanced tabs) that edits the configuration and saves it when dismissed. | ui/dialogs/settingsdialog.go, ui/controller/controller.go | `[{"at": "ui/dialogs/settingsdialog.go:66", "has": "func NewSettingsDialog("}, {"at": "ui/controller/controller.go:327", "has": "dialogs.NewSettingsDialog(c.App.Config"}]` |  |  |  |  |  |  |
| Equalizer and AutoEQ browser | schermata |  | Settings dialog | Desktop computer | The graphic equalizer tab with its presets and the AutoEQ headphone profile browser. | ui/dialogs/graphicequalizer.go, ui/dialogs/autoeqbrowser.go, ui/controller/controller.go | `[{"at": "ui/dialogs/autoeqbrowser.go:114", "has": "ab.manager.FetchProfile("}, {"at": "ui/dialogs/graphicequalizer.go:428", "has": "g.presetManager.SavePreset(preset)"}]` |  |  |  |  |  |  |
| Search dialogs | schermata |  | Desktop app | Desktop computer | Quick search across albums, artists, tracks and playlists, and the generic search dialog. | ui/dialogs/quicksearch.go, ui/dialogs/searchdialog.go, ui/controller/searchdialog.go | `[{"at": "ui/controller/searchdialog.go:16", "has": "dialogs.NewQuickSearch("}, {"at": "ui/dialogs/quicksearch.go:40", "has": "q.mp.SearchAll(query, 50)"}]` |  |  |  |  |  |  |
| Playlist dialogs | schermata |  | Desktop app | Desktop computer | Add to playlist, create playlist and edit playlist dialogs. | ui/dialogs/selectplaylist.go, ui/dialogs/editplaylistdialog.go, ui/controller/playlist.go | `[{"at": "ui/dialogs/selectplaylist.go:28", "has": "func NewSelectPlaylistDialog"}, {"at": "ui/controller/playlist.go:48", "has": "CreatePlaylistWithTracks("}]` |  |  |  |  |  |  |
| Application core | funzionalità |  | Desktop app |  | Startup and shutdown of the app: config and cache directories, portable mode, single instance, wiring of the managers, play queue save and restore. | backend/app.go, backend/config.go, backend/savedplayqueue.go, backend/nosleep_unsupported.go, backend/nosleep_windows.go, backend/util/util.go, backend/util/stopwatch.go, sharedutil | `[{"at": "backend/app.go:88", "has": "func StartupApp("}, {"at": "backend/app.go:617", "has": "func (a *App) SavePlayQueueIfEnabled"}]` |  |  |  |  |  |  |
| Server manager | funzionalità |  | Desktop app |  | Connects to the selected Subsonic-compatible or Jellyfin server and exposes it through the media provider interface used by every page. | backend/servermanager.go, backend/mediaprovider | `[{"at": "backend/servermanager.go:39", "has": "func NewServerManager"}, {"at": "backend/mediaprovider/mediaprovider.go:286", "has": "DownloadTrack(trackID string)"}]` |  |  |  |  |  |  |
| Playback manager | funzionalità |  | Desktop app |  | Play queue, shuffle and repeat, track changes, scrobble decisions and the switch between the local and remote players. | backend/playbackmanager.go, backend/playbackengine.go, backend/playbackcommands.go, backend/player/player.go | `[{"at": "backend/playbackmanager.go:70", "has": "func NewPlaybackManager("}, {"at": "backend/playbackengine.go:993", "has": "func (p *playbackEngine) setTrack"}]` |  |  |  |  |  |  |
| Local mpv player | funzionalità |  | Desktop app |  | The local player on libmpv through cgo: loads stream URLs or cached files, volume, ReplayGain, equalizer and peak meter. | backend/player/mpv | `[{"at": "backend/player/mpv/player.go:103", "has": "func (p *Player) Init("}, {"at": "backend/player/mpv/player.go:155", "has": "loadfile"}]` |  |  |  |  |  |  |
| DLNA cast player | funzionalità |  | Desktop app |  | Remote player that drives a UPnP/DLNA media renderer through AVTransport and serves it the stream through a local HTTP proxy. | backend/player/dlna | `[{"at": "backend/player/dlna/dlnaplayer.go:98", "has": "func NewDLNAPlayer("}, {"at": "backend/player/dlna/dlnaplayer.go:483", "has": "net.Listen(\"tcp\", \":0\")"}]` |  |  |  |  |  |  |
| IPC control server | servizio o API |  | Desktop app |  | HTTP API served over a Unix socket ($XDG_RUNTIME_DIR/supersonic.sock or /tmp) or the Windows named pipe \\.\pipe\supersonic<user name>, through which another instance controls playback and the window. | backend/ipc/server.go, backend/ipc/api.go, backend/ipc/conn_other.go, backend/ipc/conn_windows.go | `[{"at": "backend/ipc/server.go:77", "has": "func (s *serverImpl) createHandler()"}, {"at": "backend/ipc/conn_other.go:48", "has": "net.Listen(\"unix\", socketPath)"}]` | GET /ping, GET /transport/play, GET /transport/play-album, GET /transport/play-playlist, GET /transport/play-track, GET /transport/search-album, GET /transport/search-playlist, GET /transport/search-track, GET /transport/playpause, GET /transport/pause, GET /transport/stop, GET /transport/pause-after-current, GET /transport/previous, GET /transport/next, GET /transport/timepos, GET /transport/seek-by, GET /volume, GET /volume/adjust, GET /window/show, GET /window/reload-theme, GET /window/quit, GET /current_track, GET /current_track/rate |  |  |  |  |  |
| Command-line remote | funzionalità |  | Desktop app | Desktop computer | The same executable started with control flags (-play-pause, -next, -volume, -play-album-by-id, -current-track, ...) that sends one request to the running instance and exits. | backend/cmdlineoptions.go, backend/ipc/client.go, backend/app.go::checkFlagsAndSendIPCMsg | `[{"at": "backend/cmdlineoptions.go:28", "has": "\"play-pause\""}, {"at": "backend/app.go:705", "has": "func (a *App) checkFlagsAndSendIPCMsg"}]` |  |  |  |  |  |  |
| OS media integrations | funzionalità |  | Desktop app |  | Linux MPRIS over D-Bus, Windows SMTC and taskbar thumbnail buttons and notifications, and the macOS MPNowPlayingInfoCenter bridge. | backend/mpris.go, backend/mpmedia_mac.go, backend/mpmedia_other.go, backend/mpmediabridge.h, backend/mpmediabridge.m, backend/windows | `[{"at": "backend/mpris.go:58", "has": "func NewMPRISHandler"}, {"at": "backend/windows/smtc.go:52", "has": "windows.LoadDLL(\"smtc.dll\")"}]` |  |  |  |  |  |  |
| Image manager | funzionalità |  | Desktop app |  | Fetches album covers and artist images from the server, keeps them in memory with a TTL and on disk. | backend/imagemanager.go, backend/imagecache.go | `[{"at": "backend/imagemanager.go:53", "has": "func NewImageManager("}, {"at": "backend/imagemanager.go:269", "has": "server.GetCoverArt(coverID, coverArtThumbnailSize)"}]` |  |  |  |  |  |  |
| Audio cache and waveform | funzionalità |  | Desktop app |  | Downloads upcoming tracks for gapless local playback and the waveform seekbar, and serves a file being downloaded through a local HTTP streamer. | backend/audiocache.go, backend/waveformimage.go, backend/util/filestreamer.go | `[{"at": "backend/audiocache.go:43", "has": "func NewAudioCache("}, {"at": "backend/audiocache.go:131", "has": "DownloadFileWithContext("}]` |  |  |  |  |  |  |
| Lyrics manager | funzionalità |  | Desktop app |  | Gets lyrics of the playing track from the server, falling back to LRCLIB with a local cache. | backend/lyricsmanager.go, backend/lrclib.go | `[{"at": "backend/lyricsmanager.go:30", "has": "func (lm *LyricsManager) FetchLyricsAsync"}, {"at": "backend/lrclib.go:127", "has": "https://lrclib.net/api/get"}]` |  |  |  |  |  |  |
| AutoEQ and presets manager | funzionalità |  | Desktop app |  | Downloads the AutoEq index and headphone profiles, interpolates them to equalizer bands, and loads and saves custom equalizer presets. | backend/autoeq.go, backend/eq_interpolate.go, backend/eqpresets.go | `[{"at": "backend/autoeq.go:79", "has": "func NewAutoEQManager("}, {"at": "backend/eqpresets.go:29", "has": "func NewEQPresetManager("}]` |  |  |  |  |  |  |
| Update checker | lavoro a orario |  | Desktop app |  | Checks once at startup and then every 24 hours whether a newer release tag exists. | backend/updatechecker.go | `[{"at": "backend/app.go:143", "has": "a.UpdateChecker.Start(a.bgrndCtx, 24*time.Hour)"}, {"at": "backend/updatechecker.go:69", "has": "http.Head(u.latestReleaseURL)"}]` |  |  |  |  |  |  |
| Remote player scan | lavoro a orario |  | Desktop app |  | SSDP search for DLNA media renderers at startup and every 5 minutes. | backend/playbackmanager.go::ScanRemotePlayers | `[{"at": "backend/app.go:190", "has": "time.NewTicker(5 * time.Minute)"}, {"at": "backend/playbackmanager.go:257", "has": "device.SearchMediaRenderers("}]` |  |  |  |  |  |  |
| Periodic configuration save | lavoro a orario |  | Desktop app |  | Writes the configuration every 2 minutes when it changed, so that an abnormal exit keeps the settings. | backend/app.go::startConfigWriter | `[{"at": "backend/app.go:331", "has": "time.NewTicker(2 * time.Minute)"}, {"at": "backend/app.go:339", "has": "a.Config.WriteConfigFile(a.configFilePath())"}]` |  |  |  |  |  |  |
| Configuration file | filesystem |  | Desktop app |  | config.toml in the user config directory (or supersonic_portable/config next to the executable): servers, window, playback, scrobbling, transcoding and page settings. | backend/config.go | `[{"at": "backend/app.go:32", "has": "\"config.toml\""}, {"at": "backend/config.go:318", "has": "toml.NewDecoder(f).Decode(c)"}]` |  |  |  |  |  |  |
| Saved play queue | filesystem |  | Desktop app |  | saved_queue.json, and the shuffled and unshuffled copies, in the config directory. | backend/savedplayqueue.go | `[{"at": "backend/app.go:34", "has": "\"saved_queue.json\""}, {"at": "backend/savedplayqueue.go:53", "has": "os.WriteFile(filepath, b, 0o644)"}]` |  |  |  |  |  |  |
| Cover art cache | filesystem |  | Desktop app |  | Per-server covers and artistimages folders of JPEG files in the cache directory, pruned to the configured size. | backend/imagemanager.go | `[{"at": "backend/imagemanager.go:207", "has": "\"covers\""}, {"at": "backend/imagemanager.go:330", "has": "os.Create(path)"}]` |  |  |  |  |  |  |
| Audio cache folder | filesystem |  | Desktop app |  | The audio subfolder of the cache directory with the downloaded upcoming tracks. | backend/audiocache.go | `[{"at": "backend/app.go:38", "has": "\"audio\""}, {"at": "backend/audiocache.go:193", "has": "filepath.Join(a.baseCacheDir, id)"}]` |  |  |  |  |  |  |
| Lyrics cache | filesystem |  | Desktop app |  | Text files of LRCLIB lyrics in the cache directory, keyed by a hash of the track. | backend/lrclib.go | `[{"at": "backend/lrclib.go:40", "has": "\"%s.txt\""}, {"at": "backend/lrclib.go:62", "has": "writeCachedLyrics(cacheFilePath, lyrics)"}]` |  |  |  |  |  |  |
| AutoEQ cache | filesystem |  | Desktop app |  | The autoeq cache folder with the index and the downloaded headphone profiles as JSON. | backend/autoeq.go | `[{"at": "backend/autoeq.go:103", "has": "\"index.json\""}, {"at": "backend/autoeq.go:328", "has": "os.WriteFile(cachePath, data, 0644)"}]` |  |  |  |  |  |  |
| Equalizer presets folder | filesystem |  | Desktop app |  | JSON files of the user's equalizer presets in the config directory. | backend/eqpresets.go | `[{"at": "backend/eqpresets.go:31", "has": "filepath.Join(configDir, eqPresetsDir)"}, {"at": "backend/eqpresets.go:122", "has": "os.WriteFile(presetPath, data, 0o644)"}]` |  |  |  |  |  |  |
| Themes folder | filesystem |  | Desktop app |  | The themes folder in the config directory with the user's TOML theme files. | ui/theme/themefile.go, ui/theme/theme.go | `[{"at": "backend/app.go:280", "has": "filepath.Join(a.configDir, themesDir)"}, {"at": "ui/theme/theme.go:131", "has": "ReadThemeFile(path.Join(m.themeFileDir"}]` |  |  |  |  |  |  |
| Log file | filesystem |  | Desktop app |  | supersonic.log in the config directory, written only by the Windows GUI build where there is no console. | backend/app.go | `[{"at": "backend/app.go:106", "has": "\"supersonic.log\""}]` |  |  |  |  |  |  |
| Downloaded tracks | filesystem |  | Desktop app |  | Track files saved where the user chooses in the save dialog. | ui/controller/controller.go | `[{"at": "ui/controller/controller.go:491", "has": "dialog.NewFileSave("}, {"at": "ui/controller/controller.go:519", "has": "os.Create(filePath)"}]` |  |  |  |  |  |  |
| Go unit tests | altro |  | Supersonic |  | Standard Go tests of URL normalisation, equalizer interpolation, the stopwatch, shared helpers and UI utilities. | backend/eq_interpolate_test.go, backend/servermanager_test.go, backend/util/stopwatch_test.go, sharedutil/sharedutil_test.go, ui/util/util_test.go, ui/util/widgetpool_test.go | `[{"at": "backend/servermanager_test.go:1", "has": "package backend"}]` |  |  |  |  |  |  |
| Packaging and CI | altro |  | Supersonic |  | GitHub Actions workflows, Makefile packaging targets, AppImage and macOS helper scripts, Inno Setup installer script, lint configuration and the resource bundling script. | .github, Makefile, scripts, win_inno_installscript.iss, .golangci.yml, res/bundled_gen.sh | `[{"at": "Makefile:7", "has": "package_macos:"}, {"at": "win_inno_installscript.iss:4", "has": "#define MyAppName \"Supersonic\""}]` |  |  |  |  |  |  |
| CI workflow | altro |  | Packaging and CI | Github Actions | On pushes and pull requests to main: golangci-lint and packaging for Windows, macOS arm64 and x64, Ubuntu 22.04 and 24.04 and AppImage, uploaded as artifacts. | .github/workflows/ci.yml | `[{"at": ".github/workflows/ci.yml:1", "has": "name: CI"}, {"at": ".github/workflows/ci.yml:59", "has": "make package_windows"}]` |  |  |  |  |  |  |
| Release workflow | altro |  | Packaging and CI | Github Actions | On a v* tag: the same packaging jobs plus macOS legacy, then a draft GitHub release with all artifacts. | .github/workflows/release.yml | `[{"at": ".github/workflows/release.yml:1", "has": "name: Release"}, {"at": ".github/workflows/release.yml:257", "has": "gh release create"}]` |  |  |  |  |  |  |
| Development container | altro |  | Supersonic |  | VS Code dev container on the Go 1.24 image with libmpv, a VNC desktop, the sound card and a demo configuration and keyring. | .devcontainer, supersonic.code-workspace | `[{"at": ".devcontainer/devcontainer.json:5", "has": "\"dockerFile\": \"Dockerfile\""}, {"at": ".devcontainer/Dockerfile:1", "has": "mcr.microsoft.com/devcontainers/go"}]` |  |  |  |  |  |  |
| User | attore | external |  |  | The person who listens to music, manages servers and controls playback from the window, the command line or the OS media keys. |  | `[{"at": "ui/dialogs/logindialog.go:129", "has": "l.OnSubmit(l.servers"}]` |  | ui/dialogs/logindialog.go:129 |  |  |  |  |
| Developer | attore | external |  |  | A maintainer who pushes commits and release tags and works in the dev container. |  | `[{"at": ".github/workflows/release.yml:6", "has": "- 'v*'"}]` |  | .github/workflows/release.yml:6 |  |  |  |  |
| Desktop computer | dispositivo | external |  |  | Linux, macOS or Windows computer with its sound output, on which the app and its command-line remote run. |  | `[{"at": "res/supersonic-desktop.desktop:2", "has": "Type=Application"}, {"at": "Makefile:28", "has": "fyne package -os windows"}]` |  | FyneApp.toml:1, res/supersonic-desktop.desktop:2, Makefile:28 |  |  |  |  |
| DLNA media renderer | dispositivo | external |  |  | A UPnP/DLNA media renderer on the local network (smart speaker, TV, receiver) that plays the stream it is given. |  | `[{"at": "backend/playbackmanager.go:257", "has": "services.AVTransport"}]` |  | backend/playbackmanager.go:257 |  |  |  |  |
| Subsonic-compatible server | servizio o API | external |  |  | The user's Subsonic or OpenSubsonic server (Navidrome, Gonic, Airsonic, Funkwhale, ...) that holds the music library. |  | `[{"at": "backend/servermanager.go:216", "has": "subsonic.Client{"}, {"at": "backend/mediaprovider/subsonic/subsonicserver.go:27", "has": "s.Client.Authenticate(password)"}]` |  | backend/servermanager.go:216, backend/mediaprovider/subsonic/subsonicserver.go:27 | provider | music library, streaming, scrobbling and play queue server | Subsonic REST API (JSON or XML) with token or legacy password authentication |  |
| Jellyfin server | servizio o API | external |  |  | The user's Jellyfin server used as music library. |  | `[{"at": "backend/servermanager.go:192", "has": "jellyfin.NewClient("}]` |  | backend/servermanager.go:192 | provider | music library, streaming and playback reporting server | Jellyfin REST API through go-jellyfin with user login | jellyfin |
| LRCLIB | servizio o API | external |  |  | Public synced-lyrics database. |  | `[{"at": "backend/lrclib.go:127", "has": "https://lrclib.net/api/get"}]` |  | backend/lrclib.go:127 | piattaforma di integrazione | fallback source of synced lyrics | HTTP GET by track name, artist, album and duration |  |
| GitHub releases | servizio o API | external |  |  | The latest-release page of the project on GitHub. |  | `[{"at": "res/metadata.go:11", "has": "/releases/latest"}]` |  | res/metadata.go:11, backend/updatechecker.go:69 | provider | release feed for the update check and host of the draft releases | HTTP HEAD that follows the redirect to the latest tag; gh release create from CI | github |
| GitHub raw content (AutoEq) | servizio o API | external |  |  | The jaakkopasanen/AutoEq results published as raw files on GitHub. |  | `[{"at": "backend/autoeq.go:27", "has": "raw.githubusercontent.com/jaakkopasanen/AutoEq"}]` |  | backend/autoeq.go:27 | piattaforma di integrazione | source of headphone equalization profiles | HTTP GET of INDEX.md and profile files, cached on disk | github |
| OS keyring | autenticazione | external |  |  | The operating system credential store (Secret Service, macOS Keychain, Windows Credential Manager). |  | `[{"at": "backend/servermanager.go:174", "has": "keyring.Set(s.appName"}]` |  | backend/servermanager.go:174 | provider | storage of the server passwords | go-keyring get, set and delete by app name and server ID |  |
| OS media controls | servizio o API | external |  |  | The desktop's now-playing widgets and media keys: MPRIS over the D-Bus session bus, Windows System Media Transport Controls, macOS Now Playing. |  | `[{"at": "backend/mpris.go:60", "has": "server.NewServer(playerName, m, m)"}, {"at": "backend/mpmediabridge.m:59", "has": "MPNowPlayingInfoCenter"}]` |  | backend/mpris.go:60, backend/windows/smtc.go:52, backend/mpmediabridge.m:59 | provider | system media keys and now-playing display | MPRIS D-Bus server, SMTC through a downloaded smtc.dll, MediaPlayer framework through cgo |  |
| Github Actions | servizio o API | external |  |  | GitHub's CI runners (Ubuntu, Windows with MSYS2, macOS) that run the workflows. |  | `[{"at": ".github/workflows/ci.yml:19", "has": "actions/checkout@v7"}]` |  | .github/workflows/ci.yml:19 | provider | CI lint, build, packaging and release runner | workflows on push, pull request and tag | github.actions |

## 4. Flows

### Music server sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Server connection dialogs, Server manager, OS keyring, Subsonic-compatible server, Jellyfin server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | OK in the login or Connect to Server dialog |
| avvio di un processo | Server connection dialogs | reconnection to the default server when the app starts |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Server manager | connected media provider for the chosen server |
| cambio di stato | OS keyring | password stored for the server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Server connection dialogs | server choice and password | attiva | ui/dialogs/logindialog.go:129 | l.OnSubmit(l.servers |
| 2 | Server connection dialogs | Server manager | server connection and password to test | chiama | ui/controller/serverconnection.go:236 | TestConnectionAndAuth(ctx, server.ServerConnection, password) |
| 3 | Server manager | OS keyring | server password | scrive | backend/servermanager.go:174 | keyring.Set(s.appName |
| 4 | Server connection dialogs | Server manager | saved server to reconnect at startup | chiama | ui/controller/serverconnection.go:56 | GetServerPassword(server.ID) |
| 5 | OS keyring | Server manager | stored server password | legge | backend/servermanager.go:167 | keyring.Get(s.appName, serverID.String()) |
| 6 | Server manager | Subsonic-compatible server | ping and authentication with username and password | chiama | backend/mediaprovider/subsonic/subsonicserver.go:27 | s.Client.Authenticate(password) |
| 7 | Server manager | Jellyfin server | username and password login | chiama | backend/mediaprovider/jellyfin/jellyfinmediaprovider.go:30 | j.Client.Login(user, pass) |

### Library browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Library browsing pages, Server manager, Subsonic-compatible server, Jellyfin server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | click on a link, a grid item or a sidebar entry |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Library browsing pages | album with its tracks shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Library browsing pages | navigation to an artist, album, genre or playlist | attiva | ui/browsing/albumpage.go:251 | NavigateTo(controller.ArtistRoute(id)) |
| 2 | Library browsing pages | Server manager | album ID | chiama | ui/browsing/albumpage.go:173 | a.mp.GetAlbum(a.albumID) |
| 3 | Server manager | Subsonic-compatible server | getAlbum request | chiama | backend/mediaprovider/subsonic/subsonicmediaprovider.go:131 | s.client.GetAlbum(albumID) |
| 4 | Server manager | Jellyfin server | album request | chiama | backend/mediaprovider/jellyfin/jellyfinmediaprovider.go:124 | j.client.GetAlbum(albumID) |

### Track playback

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | User, Library browsing pages, Playback manager, Server manager, Local mpv player, Subsonic-compatible server, Desktop computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Play on an album, playlist or track |

**Effects**

| kind | node | what |
| --- | --- | --- |
| comando a un dispositivo | Desktop computer | track heard on the computer's speakers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Library browsing pages | Play button of an album | attiva | ui/browsing/albumpage.go:259 | lang.L("Play") |
| 2 | Library browsing pages | Playback manager | album ID to play from the first track | chiama | ui/browsing/albumpage.go:260 | a.page.pm.PlayAlbum(a.page.albumID, 0, false) |
| 3 | Playback manager | Server manager | track ID and transcoding settings | chiama | backend/playbackengine.go:1064 | p.sm.Server.GetStreamURL(tr.ID |
| 4 | Playback manager | Local mpv player | stream URL or cached file path | chiama | backend/playbackengine.go:1036 | urlP.PlayFile(url, meta, startTime) |
| 5 | Subsonic-compatible server | Local mpv player | audio stream | trasferisce | backend/player/mpv/player.go:155 | loadfile |
| 6 | Local mpv player | Desktop computer | decoded audio to the sound output | trasferisce | backend/player/mpv/player.go:132 | audio-client-name |

### Audio prefetch for gapless playback

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Playback manager, Audio cache and waveform, Subsonic-compatible server, Audio cache folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Playback manager | a track is set as current or next |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Audio cache folder | upcoming track on disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Playback manager | Audio cache and waveform | track ID and stream URL to cache | chiama | backend/playbackengine.go:1002 | p.audiocache.CacheFile(item.Metadata().ID |
| 2 | Audio cache and waveform | Subsonic-compatible server | download of the track file | chiama | backend/audiocache.go:131 | DownloadFileWithContext(ctx, dlURL |
| 3 | Audio cache and waveform | Audio cache folder | downloaded audio file | scrive | backend/audiocache.go:131 | a.pathForID(id) |
| 4 | Audio cache folder | Playback manager | path of the cached file used instead of the URL | legge | backend/playbackengine.go:1010 | PathForCachedFile(track.ID) |

### Scrobbling of played tracks

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo, dati |
| nodes | Local mpv player, Playback manager, Server manager, Subsonic-compatible server, Jellyfin server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Local mpv player | the playing track ends or changes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Subsonic-compatible server | play recorded in the listening history |
| cambio di stato | Jellyfin server | playback reported |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Local mpv player | Playback manager | track change or stop event | attiva | backend/playbackengine.go:177 | pl.OnTrackChange(p.handleOnTrackChange) |
| 2 | Playback manager | Server manager | played track ID, position and submission flag | chiama | backend/playbackengine.go:1100 | server.TrackEndedPlayback(track.ID |
| 3 | Server manager | Subsonic-compatible server | scrobble submission | chiama | backend/mediaprovider/subsonic/subsonicmediaprovider.go:333 | s.client.Scrobble(trackID |
| 4 | Server manager | Jellyfin server | playback stopped report with position | chiama | backend/mediaprovider/jellyfin/jellyfinmediaprovider.go:393 | UpdatePlayStatus(trackID, jellyfin.Stop |

### Casting to a DLNA renderer

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Remote player scan, DLNA media renderer, User, Player controls, Playback manager, DLNA cast player, Subsonic-compatible server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Remote player scan | scan at startup and every 5 minutes |
| controllo dell'interfaccia | User | renderer chosen in the cast menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| comando a un dispositivo | DLNA media renderer | track played on the renderer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Remote player scan | DLNA media renderer | SSDP search for AVTransport renderers | chiama | backend/playbackmanager.go:257 | device.SearchMediaRenderers( |
| 2 | User | Player controls | choice of a renderer in the cast menu | attiva | ui/bottompanel.go:135 | OnShowCastMenu(contr.ShowCastMenu) |
| 3 | Player controls | Playback manager | selected remote playback device | chiama | ui/controller/controller.go:175 | SetRemotePlayer(&_d) |
| 4 | Playback manager | DLNA cast player | renderer to drive | chiama | backend/playbackmanager.go:267 | dlna.NewDLNAPlayer(d, coverArtPathFn) |
| 5 | DLNA cast player | DLNA media renderer | AVTransport URI of the local proxy and Play | chiama | backend/player/dlna/dlnaplayer.go:244 | d.avTransport.Play(ctx) |
| 6 | DLNA media renderer | DLNA cast player | request for the proxied stream | chiama | backend/player/dlna/dlnaplayer.go:588 | func (d *DLNAPlayer) handleRequest |
| 7 | DLNA cast player | Subsonic-compatible server | proxied stream request | chiama | backend/player/dlna/dlnaplayer.go:616 | client.Do(proxyReq) |

### Command-line remote control

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Command-line remote, IPC control server, Playback manager, Main window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Command-line remote | supersonic with a control flag while another instance runs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Playback manager | playback toggled in the running instance |
| valore mostrato | Main window | window shown again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Command-line remote | supersonic -play-pause or another control flag | attiva | backend/cmdlineoptions.go:28 | "play-pause" |
| 2 | Command-line remote | IPC control server | GET /transport/playpause over the local socket | chiama | backend/ipc/client.go:146 | c.httpC.Get("http://supersonic/" + path) |
| 3 | IPC control server | Playback manager | play/pause command | chiama | backend/ipc/server.go:93 | s.pbHandler.PlayPause |
| 4 | IPC control server | Main window | show window request | chiama | backend/ipc/server.go:84 | ShowPath |

### OS media key control

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, hardware |
| nodes | OS media controls, OS media integrations, Playback manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | OS media controls | media key or now-playing widget button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Playback manager | playback toggled |
| valore mostrato | OS media controls | now-playing information updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | OS media controls | OS media integrations | MPRIS PlayPause method call or media key | chiama | backend/mpris.go:123 | m.s.Listen() |
| 2 | OS media integrations | Playback manager | play/pause command | chiama | backend/mpris.go:195 | m.pm.PlayPause() |
| 3 | OS media integrations | OS media controls | now-playing title, artist and artwork | scrive | backend/mpmediabridge.m:59 | MPNowPlayingInfoCenter |

### Synced lyrics display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Now Playing page, Lyrics manager, Server manager, Subsonic-compatible server, Lyrics cache, LRCLIB |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Now Playing page | the playing track changes while the page is shown |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Now Playing page | synced lyrics shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Now Playing page | Lyrics manager | current track | chiama | ui/browsing/nowplayingpage.go:422 | a.lm.FetchLyricsAsync(tr |
| 2 | Lyrics manager | Server manager | track for server lyrics | chiama | backend/lyricsmanager.go:61 | lp.GetLyrics(song) |
| 3 | Server manager | Subsonic-compatible server | getLyricsBySongId request | chiama | backend/mediaprovider/subsonic/subsonicmediaprovider.go:419 | s.client.GetLyricsBySongId(track.ID) |
| 4 | Lyrics cache | Lyrics manager | cached lyrics | legge | backend/lrclib.go:44 | readCachedLyrics(cacheFilePath) |
| 5 | Lyrics manager | LRCLIB | track name, artist, album and duration | chiama | backend/lrclib.go:106 | http.DefaultClient.Do(req) |
| 6 | Lyrics manager | Lyrics cache | fetched lyrics | scrive | backend/lrclib.go:62 | writeCachedLyrics(cacheFilePath, lyrics) |

### AutoEQ headphone profile

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Equalizer and AutoEQ browser, AutoEQ and presets manager, GitHub raw content (AutoEq), AutoEQ cache, Local mpv player |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | profile selected in the AutoEQ browser |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Local mpv player | equalizer applied to playback |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Equalizer and AutoEQ browser | headphone model chosen | attiva | ui/dialogs/settingsdialog.go:611 | browser.SetOnProfileSelected( |
| 2 | Equalizer and AutoEQ browser | AutoEQ and presets manager | profile path | chiama | ui/dialogs/autoeqbrowser.go:114 | ab.manager.FetchProfile( |
| 3 | AutoEQ and presets manager | GitHub raw content (AutoEq) | GET of the profile file | chiama | backend/autoeq.go:372 | http.DefaultClient.Do(req) |
| 4 | AutoEQ and presets manager | AutoEQ cache | parsed profile | scrive | backend/autoeq.go:328 | os.WriteFile(cachePath, data, 0644) |
| 5 | Equalizer and AutoEQ browser | Local mpv player | equalizer bands and preamp | chiama | ui/controller/controller.go:375 | c.App.LocalPlayer.SetEqualizer(eq) |

### Equalizer preset saving

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Equalizer and AutoEQ browser, AutoEQ and presets manager, Equalizer presets folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Save preset in the equalizer tab |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Equalizer presets folder | preset stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Equalizer and AutoEQ browser | preset name | attiva | ui/dialogs/graphicequalizer.go:428 | g.presetManager.SavePreset(preset) |
| 2 | Equalizer and AutoEQ browser | AutoEQ and presets manager | preset to save | chiama | ui/dialogs/graphicequalizer.go:428 | SavePreset(preset) |
| 3 | AutoEQ and presets manager | Equalizer presets folder | preset JSON file | scrive | backend/eqpresets.go:122 | os.WriteFile(presetPath, data, 0o644) |

### Track download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Main window, Server manager, Subsonic-compatible server, Downloaded tracks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Download in a track or album menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Downloaded tracks | track saved on disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main window | download command and destination file | attiva | ui/controller/controller.go:491 | dialog.NewFileSave( |
| 2 | Main window | Server manager | track ID | chiama | ui/controller/controller.go:513 | Server.DownloadTrack(track.ID) |
| 3 | Server manager | Subsonic-compatible server | download request | chiama | backend/mediaprovider/subsonic/subsonicmediaprovider.go:401 | s.client.Download(trackID) |
| 4 | Main window | Downloaded tracks | original track file | scrive | ui/controller/controller.go:519 | os.Create(filePath) |

### Favorites marking

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Library browsing pages, Server manager, Subsonic-compatible server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | heart button on an album or artist |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Subsonic-compatible server | item starred on the server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Library browsing pages | favorite toggle on an album | attiva | ui/browsing/albumpage.go:383 | func (a *AlbumPageHeader) toggleFavorited |
| 2 | Library browsing pages | Server manager | album IDs and favorite flag | chiama | ui/browsing/albumpage.go:385 | a.page.mp.SetFavorite(params |
| 3 | Server manager | Subsonic-compatible server | star or unstar request | chiama | backend/mediaprovider/subsonic/subsonicmediaprovider.go:347 | s.client.Star(subParams) |

### Playlist editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Playlist dialogs, Server manager, Subsonic-compatible server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Add to playlist in a track menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Subsonic-compatible server | tracks added to the playlist |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Playlist dialogs | playlist chosen or named | attiva | ui/controller/playlist.go:46 | if id == "" |
| 2 | Playlist dialogs | Server manager | playlist ID and track IDs | chiama | ui/controller/playlist.go:72 | AddPlaylistTracks(id, filterTrackIDs) |
| 3 | Server manager | Subsonic-compatible server | updatePlaylist request | chiama | backend/mediaprovider/subsonic/subsonicmediaprovider.go:114 | s.client.UpdatePlaylistTracks(id, trackIDsToAdd, nil) |

### Quick search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Search dialogs, Server manager, Subsonic-compatible server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | quick search shortcut or toolbar button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Search dialogs | matching albums, artists, tracks and playlists listed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Search dialogs | search text | attiva | ui/mainwindow.go:520 | m.Controller.ShowQuickSearch() |
| 2 | Search dialogs | Server manager | query | chiama | ui/dialogs/quicksearch.go:40 | q.mp.SearchAll(query, 50) |
| 3 | Server manager | Subsonic-compatible server | search3 request | chiama | backend/mediaprovider/subsonic/searchall.go:34 | s.client.Search3(searchQuery, params) |

### Cover art caching

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Library browsing pages, Image manager, Cover art cache, Server manager, Subsonic-compatible server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Library browsing pages | a grid or page needs a cover |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Library browsing pages | cover shown |
| cambio di stato | Cover art cache | cover kept on disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Library browsing pages | Image manager | cover ID | chiama | ui/browsing/albumpage.go:359 | im.GetCoverThumbnail(album.CoverArtID) |
| 2 | Cover art cache | Image manager | cached JPEG | legge | backend/imagemanager.go:239 | i.loadLocalImage(path) |
| 3 | Image manager | Server manager | cover ID and size | chiama | backend/imagemanager.go:269 | server.GetCoverArt(coverID, coverArtThumbnailSize) |
| 4 | Server manager | Subsonic-compatible server | getCoverArt request | chiama | backend/mediaprovider/subsonic/subsonicmediaprovider.go:197 | s.client.GetCoverArt(id, params) |
| 5 | Image manager | Cover art cache | thumbnail JPEG | scrive | backend/imagemanager.go:273 | i.writeJpeg(img, i.filePathForCover(coverID)) |

### Play queue saving and restore

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Playback manager, Application core, Saved play queue, Server manager, Subsonic-compatible server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Playback manager | the play queue or the current track changes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Saved play queue | queue kept on disk |
| cambio di stato | Playback manager | queue restored after restart |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Playback manager | Application core | queue change event | attiva | backend/app.go:212 | OnQueueChange(func() |
| 2 | Application core | Saved play queue | server ID, track IDs, index and position | scrive | backend/savedplayqueue.go:53 | os.WriteFile(filepath, b, 0o644) |
| 3 | Application core | Server manager | queue to save on the server | chiama | backend/savedplayqueue.go:57 | server.SavePlayQueue(trackIDs, trackIdx |
| 4 | Server manager | Subsonic-compatible server | savePlayQueue request | chiama | backend/mediaprovider/subsonic/subsonicmediaprovider.go:498 | s.client.SavePlayQueue(trackIDs, params) |
| 5 | Saved play queue | Application core | saved queue at the next start | legge | backend/savedplayqueue.go:83 | os.ReadFile(filepath) |
| 6 | Application core | Playback manager | restored queue | chiama | backend/app.go:690 | a.PlaybackManager.SetQueueState(playQueue.Tracks, PlayQueue) |

### Settings change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Settings dialog, Application core, Configuration file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Settings in the toolbar menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Configuration file | settings saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Settings dialog | changed preferences | attiva | ui/mainwindow.go:565 | m.Controller.ShowSettingsDialog( |
| 2 | Settings dialog | Application core | save on dismiss | chiama | ui/controller/controller.go:385 | c.App.SaveConfigFile() |
| 3 | Application core | Configuration file | TOML of the whole configuration | scrive | backend/config.go:348 | os.WriteFile(filepath, b, 0o644) |
| 4 | Configuration file | Application core | configuration at startup | legge | backend/config.go:318 | toml.NewDecoder(f).Decode(c) |

### Periodic configuration save

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Periodic configuration save, Configuration file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Periodic configuration save | every 2 minutes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Configuration file | configuration on disk up to date |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Periodic configuration save | Configuration file | changed configuration | scrive | backend/app.go:339 | a.Config.WriteConfigFile(a.configFilePath()) |

### Update availability check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Update checker, GitHub releases, Main window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Update checker | at startup and every 24 hours |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Main window | new version dialog shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Update checker | GitHub releases | HEAD of the latest release page | chiama | backend/updatechecker.go:69 | http.Head(u.latestReleaseURL) |
| 2 | Update checker | Main window | newer version tag found | attiva | ui/mainwindow.go:397 | OnUpdatedVersionFound = func() |

### Library rescan request

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | User, Main window, Server manager, Subsonic-compatible server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Rescan Library in the settings menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Subsonic-compatible server | library scan started on the server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main window | Rescan Library menu item | attiva | ui/mainwindow.go:139 | "Rescan Library" |
| 2 | Main window | Server manager | rescan request | chiama | ui/mainwindow.go:139 | app.ServerManager.Server.RescanLibrary() |
| 3 | Server manager | Subsonic-compatible server | startScan request | chiama | backend/mediaprovider/subsonic/subsonicmediaprovider.go:405 | s.client.StartScan() |

### Continuous integration packaging

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI workflow, Desktop app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Developer | push or pull request on main |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Github Actions | packages uploaded as workflow artifacts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push or pull request to main | attiva | .github/workflows/ci.yml:5 | branches: ["main"] |
| 2 | Github Actions | CI workflow | lint and build jobs | attiva | .github/workflows/ci.yml:9 | jobs: |
| 3 | CI workflow | Desktop app | golangci-lint and make package targets | chiama | .github/workflows/ci.yml:59 | make package_windows |
| 4 | CI workflow | Github Actions | zip, installer, tar.xz and AppImage artifacts | trasferisce | .github/workflows/ci.yml:77 | actions/upload-artifact@v7 |

### Draft release publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Release workflow, Desktop app, GitHub releases |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Developer | push of a v* tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | GitHub releases | draft release created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | v* tag | attiva | .github/workflows/release.yml:6 | - 'v*' |
| 2 | Github Actions | Release workflow | packaging and release jobs | attiva | .github/workflows/release.yml:8 | jobs: |
| 3 | Release workflow | Desktop app | make package targets for every platform | chiama | .github/workflows/release.yml:39 | make package_windows |
| 4 | Release workflow | GitHub releases | draft release with all artifacts | scrive | .github/workflows/release.yml:257 | gh release create |

### Development container provisioning

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Development container, Configuration file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | Reopen in Container in VS Code |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Configuration file | app configured with the demo servers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Development container | container build from the Dockerfile | attiva | .devcontainer/devcontainer.json:5 | "dockerFile": "Dockerfile" |
| 2 | Development container | Configuration file | demo server configuration copied to ~/.config/supersonic/config.toml | scrive | .devcontainer/devcontainer.json:29 | default-config.toml ~/.config/supersonic/config.toml |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| go-module | . | go.mod |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/supersonic-app/supersonic | desktop | . | go | go.mod | go.sum | go, c, objective-c, shell, makefile, toml, yaml, json, inno-setup, dockerfile, xml | `[{"tool": "go", "version": "1.24.0", "declared_in": "go.mod:3"}, {"tool": "go", "version": "stable", "declared_in": ".github/workflows/ci.yml:22"}, {"tool": "go", "version": "stable", "declared_in": ".github/workflows/release.yml:31"}, {"tool": "go", "version": "1.24", "declared_in": ".github/workflows/release.yml:144"}, {"tool": "go", "version": "1.24", "declared_in": ".golangci.yml:3"}, {"tool": "go", "version": "1.24", "declared_in": ".devcontainer/Dockerfile:1"}, {"tool": "golangci-lint", "version": "v2.8", "declared_in": ".github/workflows/ci.yml:28"}, {"tool": "fyne", "version": "latest", "declared_in": ".github/workflows/ci.yml:57"}, {"tool": "fyne", "version": "latest", "declared_in": ".github/workflows/release.yml:37"}, {"tool": "fyne", "version": "latest", "declared_in": ".devcontainer/Dockerfile:7"}, {"tool": "xcode", "version": "latest", "declared_in": ".github/workflows/ci.yml:96"}, {"tool": "xcode", "version": "latest", "declared_in": ".github/workflows/release.yml:76"}]` | go, cgo, fyne, fyne-cli, libmpv, go-mpv, go-subsonic, opensubsonic, go-jellyfin, go-upnpcast, upnp, dlna, ssdp, go-mpris-server, mpris, dbus, go-keyring, go-toml, go-retryablehttp, go-winio, windows-named-pipe, unix-socket, smtc, mediaplayer-framework, cocoa, objective-c, go-audio-wav, configdir, net-http, golangci-lint, github-actions, msys2, inno-setup, appimage, dylibbundler, homebrew, devcontainer, vnc, fyne-lyrics, fyne-tooltip, fyne-advanced-list, imaging, dominantcolor, google-uuid, make | `{"command": "./supersonic", "declared_in": ".devcontainer/DEVCONTAINER.md:3", "port": null}` | `{"command": "go test ./...", "declared_in": "go.mod", "runner": "go test", "source": "convention"}` | yes | Supersonic: a cross-platform Go and Fyne desktop music player for Subsonic-compatible and Jellyfin servers, with libmpv playback, DLNA casting and command-line options that control a running instance. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | url | used_by | registry |
| --- | --- | --- | --- | --- | --- |
| Subsonic-compatible server | servizio o API | backend/servermanager.go:216, backend/servermanager.go:228 | configured per server (Hostname, AltHostname in config.toml) | backend/mediaprovider/subsonic/subsonicmediaprovider.go, backend/mediaprovider/subsonic/subsonicserver.go, backend/mediaprovider/subsonic/jukebox.go |  |
| Jellyfin server | servizio o API | backend/servermanager.go:192, backend/servermanager.go:203 | configured per server (Hostname, AltHostname in config.toml) | backend/mediaprovider/jellyfin/jellyfinmediaprovider.go | jellyfin |
| LRCLIB | servizio o API | backend/lrclib.go:127 | https://lrclib.net/api/get | backend/lrclib.go::fetchFromServer |  |
| GitHub releases | servizio o API | res/metadata.go:11 | https://github.com/supersonic-app/supersonic/releases/latest | backend/updatechecker.go::CheckLatestVersionTag | github |
| GitHub raw content (AutoEq) | servizio o API | backend/autoeq.go:27, backend/autoeq.go:28 | https://raw.githubusercontent.com/jaakkopasanen/AutoEq/master/results/ | backend/autoeq.go::fetchIndexFromNetwork, backend/autoeq.go::fetchProfileFromNetwork | github |
| DLNA media renderer | dispositivo | backend/playbackmanager.go:257 | discovered by SSDP | backend/player/dlna/dlnaplayer.go |  |
| OS media controls | servizio o API | backend/mpris.go:60, backend/windows/smtc.go:52, backend/mpmediabridge.m:59 | MPRIS on the D-Bus session bus; smtc.dll; MediaPlayer framework | backend/mpris.go, backend/windows/smtc.go, backend/mpmedia_mac.go |  |
| OS keyring | autenticazione | backend/servermanager.go:20 | Secret Service, macOS Keychain or Windows Credential Manager through go-keyring | backend/servermanager.go, backend/app.go::LoginToDefaultServer |  |
| Artist image host | servizio o API | backend/imagemanager.go:218 | artist image URL returned by the music server's artist info | backend/imagemanager.go::fetchRemoteArtistImage |  |
| MusicBrainz | servizio o API | ui/dialogs/albuminfodialog.go:21 | https://musicbrainz.org/release | ui/dialogs/albuminfodialog.go | musicbrainz |
| Github Actions | servizio o API | .github/workflows/ci.yml:19, .github/workflows/release.yml:27 | https://github.com/features/actions | .github/workflows/ci.yml, .github/workflows/release.yml | github.actions |

## 9. Entry points

### main

| module | symbol | at |
| --- | --- | --- |
| github.com/supersonic-app/supersonic | main.go::main | main.go:30 |

### cli

| module | command | role | handler | at | via |
| --- | --- | --- | --- | --- | --- |
| github.com/supersonic-app/supersonic | supersonic | start the GUI, or reactivate the running instance | main.go::main | main.go:52 |  |
| github.com/supersonic-app/supersonic | supersonic -play | unpause or begin playback | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:26 | Client.Play |
| github.com/supersonic-app/supersonic | supersonic -pause | pause playback | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:27 | Client.Pause |
| github.com/supersonic-app/supersonic | supersonic -play-pause | toggle play/pause | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:28 | Client.PlayPause |
| github.com/supersonic-app/supersonic | supersonic -previous | previous track or start of current | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:29 | Client.SeekBackOrPrevious |
| github.com/supersonic-app/supersonic | supersonic -next | next track | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:30 | Client.SeekNext |
| github.com/supersonic-app/supersonic | supersonic -stop | stop playback | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:31 | Client.Stop |
| github.com/supersonic-app/supersonic | supersonic -pause-after-current | pause after the current track | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:32 | Client.PauseAfterCurrent |
| github.com/supersonic-app/supersonic | supersonic -start-minimized | start the app minimized and log in to the default server | main.go::main | backend/cmdlineoptions.go:33 | main |
| github.com/supersonic-app/supersonic | supersonic -show | show the minimized app | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:34 | Client.Show |
| github.com/supersonic-app/supersonic | supersonic -reload-theme | reload the current theme | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:35 | Client.ReloadTheme |
| github.com/supersonic-app/supersonic | supersonic -shuffle | shuffle with -play-album-by-id or -play-playlist-by-id | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:36 | Client.PlayAlbum |
| github.com/supersonic-app/supersonic | supersonic -current-track | print the current track as JSON | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:37 | Client.CurrentTrack |
| github.com/supersonic-app/supersonic | supersonic -version | print the version and exit | main.go::main | backend/cmdlineoptions.go:38 | main |
| github.com/supersonic-app/supersonic | supersonic -help | print the options and exit | main.go::main | backend/cmdlineoptions.go:39 | main |
| github.com/supersonic-app/supersonic | supersonic -volume | set the volume 0-100 | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:47 | Client.SetVolume |
| github.com/supersonic-app/supersonic | supersonic -seek-to | seek to a position in seconds | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:53 | Client.SeekSeconds |
| github.com/supersonic-app/supersonic | supersonic -seek-by | seek by a number of seconds | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:58 | Client.SeekBySeconds |
| github.com/supersonic-app/supersonic | supersonic -volume-adjust-pct | adjust the volume by a percentage | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:63 | Client.AdjustVolumePct |
| github.com/supersonic-app/supersonic | supersonic -play-album-by-id | play an album by ID (also from standard input) | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:71 | Client.PlayAlbum |
| github.com/supersonic-app/supersonic | supersonic -play-playlist-by-id | play a playlist by ID (also from standard input) | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:75 | Client.PlayPlaylist |
| github.com/supersonic-app/supersonic | supersonic -play-track-by-id | play a track by ID (also from standard input) | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:79 | Client.PlayTrack |
| github.com/supersonic-app/supersonic | supersonic -first-track | first track index with -play-album-by-id or -play-playlist-by-id | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:88 | Client.PlayAlbum |
| github.com/supersonic-app/supersonic | supersonic -search-album | search albums, print JSON | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:96 | Client.SearchAlbum |
| github.com/supersonic-app/supersonic | supersonic -search-playlist | search playlists, print JSON | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:100 | Client.SearchPlaylist |
| github.com/supersonic-app/supersonic | supersonic -search-track | search tracks, print JSON | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:104 | Client.SearchTrack |
| github.com/supersonic-app/supersonic | supersonic -rate-current | rate the current track 0-5 | backend/app.go::checkFlagsAndSendIPCMsg | backend/cmdlineoptions.go:108 | Client.RateCurrentTrack |

### route

| module | method | path | handler | at | transport | literal | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/supersonic-app/supersonic | GET | /ping | backend/ipc/server.go:83 | backend/ipc/api.go:10 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /transport/play | backend/ipc/server.go:91 | backend/ipc/api.go:11 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /transport/play-album | backend/ipc/server.go:116 | backend/ipc/api.go:12 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /transport/play-playlist | backend/ipc/server.go:117 | backend/ipc/api.go:13 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /transport/play-track | backend/ipc/server.go:118 | backend/ipc/api.go:14 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /transport/search-album | backend/ipc/server.go:123 | backend/ipc/api.go:15 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /transport/search-playlist | backend/ipc/server.go:141 | backend/ipc/api.go:16 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /transport/search-track | backend/ipc/server.go:167 | backend/ipc/api.go:17 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /transport/playpause | backend/ipc/server.go:93 | backend/ipc/api.go:18 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /transport/pause | backend/ipc/server.go:92 | backend/ipc/api.go:19 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /transport/stop | backend/ipc/server.go:94 | backend/ipc/api.go:20 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /transport/pause-after-current | backend/ipc/server.go:95 | backend/ipc/api.go:21 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /transport/previous | backend/ipc/server.go:98 | backend/ipc/api.go:22 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /transport/next | backend/ipc/server.go:99 | backend/ipc/api.go:23 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /transport/timepos | backend/ipc/server.go:100 | backend/ipc/api.go:24 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /transport/seek-by | backend/ipc/server.go:101 | backend/ipc/api.go:25 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /volume | backend/ipc/server.go:102 | backend/ipc/api.go:26 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /volume/adjust | backend/ipc/server.go:111 | backend/ipc/api.go:27 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /window/show | backend/ipc/server.go:84 | backend/ipc/api.go:28 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /window/reload-theme | backend/ipc/server.go:87 | backend/ipc/api.go:29 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /window/quit | backend/ipc/server.go:88 | backend/ipc/api.go:30 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /current_track | backend/ipc/server.go:184 | backend/ipc/api.go:31 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /current_track/rate | backend/ipc/server.go:191 | backend/ipc/api.go:32 | HTTP over a Unix socket or the Windows named pipe \\.\pipe\supersonic<user name> |  |  |
| github.com/supersonic-app/supersonic | GET | /{key} | backend/player/dlna/dlnaplayer.go::handleRequest | backend/player/dlna/dlnaplayer.go:589 | HTTP on an ephemeral TCP port of the LAN address | TrimPrefix(r.URL.Path | proxy that serves a cached file or forwards the request to the music server for the DLNA renderer |
| github.com/supersonic-app/supersonic | GET | / | backend/util/filestreamer.go::handler | backend/util/filestreamer.go:36 | HTTP on an ephemeral TCP port of 127.0.0.1 | handler{fs} | streams a still-downloading audio file to mpv for the waveform conversion |

### screen

| name | module | title | symbol | at |
| --- | --- | --- | --- | --- |
| NewAlbumsPage | github.com/supersonic-app/supersonic | Albums | ui/browsing/albumspage.go::NewAlbumsPage | ui/browsing/router.go:41 |
| NewAlbumPage | github.com/supersonic-app/supersonic | Album | ui/browsing/albumpage.go::NewAlbumPage | ui/browsing/router.go:39 |
| NewArtistsPage | github.com/supersonic-app/supersonic | Artists | ui/browsing/artistspage.go::NewArtistsPage | ui/browsing/router.go:45 |
| NewArtistPage | github.com/supersonic-app/supersonic | Artist | ui/browsing/artistpage.go::NewArtistPage | ui/browsing/router.go:43 |
| NewFavoritesPage | github.com/supersonic-app/supersonic | Favorites | ui/browsing/favoritespage.go::NewFavoritesPage | ui/browsing/router.go:47 |
| NewGenrePage | github.com/supersonic-app/supersonic | Genre | ui/browsing/genrepage.go::NewGenrePage | ui/browsing/router.go:49 |
| NewGenresPage | github.com/supersonic-app/supersonic | Genres | ui/browsing/genrespage.go::NewGenresPage | ui/browsing/router.go:51 |
| NewNowPlayingPage | github.com/supersonic-app/supersonic | Now Playing | ui/browsing/nowplayingpage.go::NewNowPlayingPage | ui/browsing/router.go:53 |
| NewPlaylistPage | github.com/supersonic-app/supersonic | Playlist | ui/browsing/playlistpage.go::NewPlaylistPage | ui/browsing/router.go:55 |
| NewPlaylistsPage | github.com/supersonic-app/supersonic | Playlists | ui/browsing/playlistspage.go::NewPlaylistsPage | ui/browsing/router.go:57 |
| NewTracksPage | github.com/supersonic-app/supersonic | All Tracks | ui/browsing/trackspage.go::NewTracksPage | ui/browsing/router.go:59 |
| NewRadiosPage | github.com/supersonic-app/supersonic | Internet Radio Stations | ui/browsing/radiospage.go::NewRadiosPage | ui/browsing/router.go:63 |
| NewMainWindow | github.com/supersonic-app/supersonic | Main window | ui/mainwindow.go::NewMainWindow | ui/mainwindow.go:58 |
| NewLoginDialog | github.com/supersonic-app/supersonic | Login | ui/dialogs/logindialog.go::NewLoginDialog | ui/dialogs/logindialog.go:38 |
| NewAddEditServerDialog | github.com/supersonic-app/supersonic | Connect to Server / Add Server / Edit server | ui/dialogs/addeditserverdialog.go::NewAddEditServerDialog | ui/controller/serverconnection.go:19 |
| NewSettingsDialog | github.com/supersonic-app/supersonic | Settings | ui/dialogs/settingsdialog.go::NewSettingsDialog | ui/dialogs/settingsdialog.go:66 |
| NewGraphicEqualizer | github.com/supersonic-app/supersonic | Graphic equalizer | ui/dialogs/graphicequalizer.go::NewGraphicEqualizer | ui/dialogs/graphicequalizer.go:51 |
| NewAutoEQBrowser | github.com/supersonic-app/supersonic | AutoEQ browser | ui/dialogs/autoeqbrowser.go::NewAutoEQBrowser | ui/dialogs/autoeqbrowser.go:28 |
| NewQuickSearch | github.com/supersonic-app/supersonic | Quick search | ui/dialogs/quicksearch.go::NewQuickSearch | ui/dialogs/quicksearch.go:31 |
| NewSelectPlaylistDialog | github.com/supersonic-app/supersonic | Add to playlist | ui/dialogs/selectplaylist.go::NewSelectPlaylistDialog | ui/dialogs/selectplaylist.go:28 |
| NewEditPlaylistDialog | github.com/supersonic-app/supersonic | Edit playlist / Create playlist | ui/dialogs/editplaylistdialog.go::NewEditPlaylistDialog | ui/dialogs/editplaylistdialog.go:28 |
| albuminfodialog.go | github.com/supersonic-app/supersonic | Album info | ui/dialogs/albuminfodialog.go | ui/dialogs/albuminfodialog.go:21 |
| trackinfodialog.go | github.com/supersonic-app/supersonic | Track info | ui/dialogs/trackinfodialog.go | ui/dialogs/trackinfodialog.go:1 |
| aboutdialog.go | github.com/supersonic-app/supersonic | About | ui/dialogs/aboutdialog.go | ui/dialogs/aboutdialog.go:91 |
| whatsnewdialog.go | github.com/supersonic-app/supersonic | What's new | ui/dialogs/whatsnewdialog.go | ui/dialogs/whatsnewdialog.go:1 |

### scheduled

| name | module | every | symbol | at |
| --- | --- | --- | --- | --- |
| Update check | github.com/supersonic-app/supersonic | 24h, and once at startup | backend/updatechecker.go::Start | backend/app.go:143 |
| Remote player scan | github.com/supersonic-app/supersonic | 5m, and a fast then slow scan at startup | backend/playbackmanager.go::ScanRemotePlayers | backend/app.go:190 |
| Periodic configuration save | github.com/supersonic-app/supersonic | 2m | backend/app.go::startConfigWriter | backend/app.go:331 |
| In-memory image cache eviction | github.com/supersonic-app/supersonic |  | backend/imagecache.go::periodicallyEvict | backend/imagecache.go:205 |

### event

| name | module | source | handler | at |
| --- | --- | --- | --- | --- |
| MPRIS D-Bus player methods | github.com/supersonic-app/supersonic | D-Bus session bus | backend/mpris.go::PlayPause | backend/mpris.go:194 |
| Windows SMTC button press | github.com/supersonic-app/supersonic | smtc.dll callback | backend/windows/smtc.go::btnCallback | backend/windows/smtc.go:198 |
| macOS remote command | github.com/supersonic-app/supersonic | MPRemoteCommandCenter | backend/mpmedia_mac.go::os_remote_command_callback | backend/mpmedia_mac.go:29 |
| System tray and dock menu | github.com/supersonic-app/supersonic | Fyne system tray | ui/mainwindow.go::createSystemTrayAndDockMenu | ui/mainwindow.go:420 |
| Keyboard shortcuts | github.com/supersonic-app/supersonic | window canvas | ui/mainwindow.go::addShortcuts | ui/mainwindow.go:484 |
| Player track change | github.com/supersonic-app/supersonic | local or remote player | backend/playbackengine.go::handleOnTrackChange | backend/playbackengine.go:177 |

### test

| name | module | at | runner |
| --- | --- | --- | --- |
| backend/eq_interpolate_test.go | github.com/supersonic-app/supersonic | backend/eq_interpolate_test.go:1 | go test |
| backend/servermanager_test.go | github.com/supersonic-app/supersonic | backend/servermanager_test.go:1 | go test |
| backend/util/stopwatch_test.go | github.com/supersonic-app/supersonic | backend/util/stopwatch_test.go:1 | go test |
| sharedutil/sharedutil_test.go | github.com/supersonic-app/supersonic | sharedutil/sharedutil_test.go:1 | go test |
| ui/util/util_test.go | github.com/supersonic-app/supersonic | ui/util/util_test.go:1 | go test |
| ui/util/widgetpool_test.go | github.com/supersonic-app/supersonic | ui/util/widgetpool_test.go:1 | go test |

## 10. Routes and their callers

| module | method | path | caller | handler | via |
| --- | --- | --- | --- | --- | --- |
| github.com/supersonic-app/supersonic | GET | /ping | backend/ipc/client.go:33 | backend/ipc/server.go:83 | Client.Ping |
| github.com/supersonic-app/supersonic | GET | /transport/play | backend/ipc/client.go:40 | backend/ipc/server.go:91 | Client.Play |
| github.com/supersonic-app/supersonic | GET | /transport/play-album | backend/ipc/client.go:50 | backend/ipc/server.go:116 | Client.PlayAlbum |
| github.com/supersonic-app/supersonic | GET | /transport/play-playlist | backend/ipc/client.go:55 | backend/ipc/server.go:117 | Client.PlayPlaylist |
| github.com/supersonic-app/supersonic | GET | /transport/play-track | backend/ipc/client.go:72 | backend/ipc/server.go:118 | Client.PlayTrack |
| github.com/supersonic-app/supersonic | GET | /transport/search-album | backend/ipc/client.go:60 | backend/ipc/server.go:123 | Client.SearchAlbum |
| github.com/supersonic-app/supersonic | GET | /transport/search-playlist | backend/ipc/client.go:64 | backend/ipc/server.go:141 | Client.SearchPlaylist |
| github.com/supersonic-app/supersonic | GET | /transport/search-track | backend/ipc/client.go:68 | backend/ipc/server.go:167 | Client.SearchTrack |
| github.com/supersonic-app/supersonic | GET | /transport/playpause | backend/ipc/client.go:77 | backend/ipc/server.go:93 | Client.PlayPause |
| github.com/supersonic-app/supersonic | GET | /transport/pause | backend/ipc/client.go:45 | backend/ipc/server.go:92 | Client.Pause |
| github.com/supersonic-app/supersonic | GET | /transport/stop | backend/ipc/client.go:82 | backend/ipc/server.go:94 | Client.Stop |
| github.com/supersonic-app/supersonic | GET | /transport/pause-after-current | backend/ipc/client.go:87 | backend/ipc/server.go:95 | Client.PauseAfterCurrent |
| github.com/supersonic-app/supersonic | GET | /transport/previous | backend/ipc/client.go:97 | backend/ipc/server.go:98 | Client.SeekBackOrPrevious |
| github.com/supersonic-app/supersonic | GET | /transport/next | backend/ipc/client.go:92 | backend/ipc/server.go:99 | Client.SeekNext |
| github.com/supersonic-app/supersonic | GET | /transport/timepos | backend/ipc/client.go:102 | backend/ipc/server.go:100 | Client.SeekSeconds |
| github.com/supersonic-app/supersonic | GET | /transport/seek-by | backend/ipc/client.go:107 | backend/ipc/server.go:101 | Client.SeekBySeconds |
| github.com/supersonic-app/supersonic | GET | /volume | backend/ipc/client.go:112 | backend/ipc/server.go:102 | Client.SetVolume |
| github.com/supersonic-app/supersonic | GET | /volume/adjust | backend/ipc/client.go:117 | backend/ipc/server.go:111 | Client.AdjustVolumePct |
| github.com/supersonic-app/supersonic | GET | /window/show | backend/ipc/client.go:131 | backend/ipc/server.go:84 | Client.Show |
| github.com/supersonic-app/supersonic | GET | /window/reload-theme | backend/ipc/client.go:136 | backend/ipc/server.go:87 | Client.ReloadTheme |
| github.com/supersonic-app/supersonic | GET | /window/quit | backend/ipc/client.go:141 | backend/ipc/server.go:88 | Client.Quit |
| github.com/supersonic-app/supersonic | GET | /current_track | backend/ipc/client.go:122 | backend/ipc/server.go:184 | Client.CurrentTrack |
| github.com/supersonic-app/supersonic | GET | /current_track/rate | backend/ipc/client.go:126 | backend/ipc/server.go:191 | Client.RateCurrentTrack |
| github.com/supersonic-app/supersonic | GET | /{key} | backend/player/dlna/dlnaplayer.go:585 | backend/player/dlna/dlnaplayer.go::handleRequest | URL given to the renderer as AVTransport URI |
| github.com/supersonic-app/supersonic | GET | / | backend/waveformimage.go:189 | backend/util/filestreamer.go::handler | srv.Addr() passed as the input path of the WAV conversion |

## 11. Calls to external services

| kind | method | what | external | caller | at | note | url |
| --- | --- | --- | --- | --- | --- | --- | --- |
| sdk |  | ping | Subsonic-compatible server | backend/mediaprovider/subsonic/subsonicserver.go::Login | backend/mediaprovider/subsonic/subsonicserver.go:15 | go-subsonic; JSON API switched to XML for Funkwhale |  |
| sdk |  | authentication with the password (token or legacy auth) | Subsonic-compatible server | backend/mediaprovider/subsonic/subsonicserver.go::Login | backend/mediaprovider/subsonic/subsonicserver.go:27 |  |  |
| sdk |  | getAlbum | Subsonic-compatible server | backend/mediaprovider/subsonic/subsonicmediaprovider.go::GetAlbum | backend/mediaprovider/subsonic/subsonicmediaprovider.go:131 |  |  |
| sdk |  | getCoverArt | Subsonic-compatible server | backend/mediaprovider/subsonic/subsonicmediaprovider.go::GetCoverArt | backend/mediaprovider/subsonic/subsonicmediaprovider.go:197 |  |  |
| sdk |  | stream URL handed to mpv, the audio cache or the DLNA proxy | Subsonic-compatible server | backend/mediaprovider/subsonic/subsonicmediaprovider.go::GetStreamURL | backend/mediaprovider/subsonic/subsonicmediaprovider.go:293 |  |  |
| sdk |  | now-playing scrobble | Subsonic-compatible server | backend/mediaprovider/subsonic/subsonicmediaprovider.go::TrackBeganPlayback | backend/mediaprovider/subsonic/subsonicmediaprovider.go:323 |  |  |
| sdk |  | scrobble submission | Subsonic-compatible server | backend/mediaprovider/subsonic/subsonicmediaprovider.go::TrackEndedPlayback | backend/mediaprovider/subsonic/subsonicmediaprovider.go:333 |  |  |
| sdk |  | star and unstar | Subsonic-compatible server | backend/mediaprovider/subsonic/subsonicmediaprovider.go::SetFavorite | backend/mediaprovider/subsonic/subsonicmediaprovider.go:347 |  |  |
| sdk |  | updatePlaylist | Subsonic-compatible server | backend/mediaprovider/subsonic/subsonicmediaprovider.go::AddPlaylistTracks | backend/mediaprovider/subsonic/subsonicmediaprovider.go:114 |  |  |
| sdk |  | download | Subsonic-compatible server | backend/mediaprovider/subsonic/subsonicmediaprovider.go::DownloadTrack | backend/mediaprovider/subsonic/subsonicmediaprovider.go:401 |  |  |
| sdk |  | startScan | Subsonic-compatible server | backend/mediaprovider/subsonic/subsonicmediaprovider.go::RescanLibrary | backend/mediaprovider/subsonic/subsonicmediaprovider.go:405 |  |  |
| sdk |  | getLyricsBySongId | Subsonic-compatible server | backend/mediaprovider/subsonic/subsonicmediaprovider.go::GetLyrics | backend/mediaprovider/subsonic/subsonicmediaprovider.go:419 |  |  |
| sdk |  | savePlayQueue | Subsonic-compatible server | backend/mediaprovider/subsonic/subsonicmediaprovider.go::SavePlayQueue | backend/mediaprovider/subsonic/subsonicmediaprovider.go:498 |  |  |
| sdk |  | getPlayQueue | Subsonic-compatible server | backend/mediaprovider/subsonic/subsonicmediaprovider.go::GetPlayQueue | backend/mediaprovider/subsonic/subsonicmediaprovider.go:502 |  |  |
| sdk |  | search3 | Subsonic-compatible server | backend/mediaprovider/subsonic/searchall.go::SearchAll | backend/mediaprovider/subsonic/searchall.go:34 |  |  |
| sdk |  | jukeboxControl | Subsonic-compatible server | backend/mediaprovider/subsonic/jukebox.go::JukeboxStart | backend/mediaprovider/subsonic/jukebox.go:13 | unreachable: no code constructs the jukebox player |  |
| http | GET | download of an upcoming track by stream URL | Subsonic-compatible server | backend/audiocache.go::cacheFile | backend/audiocache.go:131 |  |  |
| http |  | stream request proxied for the DLNA renderer | Subsonic-compatible server | backend/player/dlna/dlnaplayer.go::handleRequest | backend/player/dlna/dlnaplayer.go:616 |  |  |
| sdk |  | user login | Jellyfin server | backend/mediaprovider/jellyfin/jellyfinmediaprovider.go::Login | backend/mediaprovider/jellyfin/jellyfinmediaprovider.go:30 | go-jellyfin |  |
| sdk |  | album | Jellyfin server | backend/mediaprovider/jellyfin/jellyfinmediaprovider.go::GetAlbum | backend/mediaprovider/jellyfin/jellyfinmediaprovider.go:124 |  |  |
| sdk |  | stream URL | Jellyfin server | backend/mediaprovider/jellyfin/jellyfinmediaprovider.go::GetStreamURL | backend/mediaprovider/jellyfin/jellyfinmediaprovider.go:371 |  |  |
| sdk |  | playback start report | Jellyfin server | backend/mediaprovider/jellyfin/jellyfinmediaprovider.go::TrackBeganPlayback | backend/mediaprovider/jellyfin/jellyfinmediaprovider.go:389 |  |  |
| sdk |  | playback stop report | Jellyfin server | backend/mediaprovider/jellyfin/jellyfinmediaprovider.go::TrackEndedPlayback | backend/mediaprovider/jellyfin/jellyfinmediaprovider.go:393 |  |  |
| http | GET | lyrics by track name, artist, album and duration | LRCLIB | backend/lrclib.go::fetchFromServer | backend/lrclib.go:106 |  | https://lrclib.net/api/get |
| http | HEAD | latest release tag from the redirect | GitHub releases | backend/updatechecker.go::CheckLatestVersionTag | backend/updatechecker.go:69 |  | https://github.com/supersonic-app/supersonic/releases/latest |
| http | GET | AutoEq INDEX.md | GitHub raw content (AutoEq) | backend/autoeq.go::fetchIndexFromNetwork | backend/autoeq.go:177 |  | https://raw.githubusercontent.com/jaakkopasanen/AutoEq/master/results/INDEX.md |
| http | GET | headphone profile | GitHub raw content (AutoEq) | backend/autoeq.go::fetchProfileFromNetwork | backend/autoeq.go:372 |  |  |
| http | GET | artist image | Artist image host | backend/imagemanager.go::fetchRemoteArtistImage | backend/imagemanager.go:220 |  |  |
| ssdp |  | search for AVTransport and RenderingControl renderers | DLNA media renderer | backend/playbackmanager.go::scanRemotePlayers | backend/playbackmanager.go:257 |  |  |
| upnp |  | AVTransport Play | DLNA media renderer | backend/player/dlna/dlnaplayer.go::playAVTransportMedia | backend/player/dlna/dlnaplayer.go:244 |  |  |
| dbus |  | MPRIS server on the session bus | OS media controls | backend/mpris.go::Start | backend/mpris.go:123 |  |  |
| dll |  | load smtc.dll | OS media controls | backend/windows/smtc.go::InitSMTCForWindow | backend/windows/smtc.go:52 |  |  |
| keyring |  | store a server password | OS keyring | backend/servermanager.go::SetServerPassword | backend/servermanager.go:174 |  |  |
| keyring |  | read a server password | OS keyring | backend/servermanager.go::GetServerPassword | backend/servermanager.go:167 |  |  |
| browser_open |  | release page link | MusicBrainz | ui/dialogs/albuminfodialog.go | ui/dialogs/albuminfodialog.go:21 |  | https://musicbrainz.org/release |

## 12. Stores

| store | kind | declared_in | path_note | writes | reads |
| --- | --- | --- | --- | --- | --- |
| config.toml | filesystem | backend/app.go:32 | <user config dir>/supersonic/config.toml, or supersonic_portable/config/config.toml next to the executable | backend/config.go:348, backend/app.go:339, backend/app.go:701, .devcontainer/devcontainer.json:29 | backend/config.go:318, backend/app.go:316 |
| saved_queue.json | filesystem | backend/app.go:34 | <config dir>/saved_queue.json, saved_unshuffled_queue.json and saved_shuffled_queue.json | backend/savedplayqueue.go:53 | backend/savedplayqueue.go:83 |
| Cover art cache | filesystem | backend/imagemanager.go:207 | <cache dir>/<server ID>/covers and artistimages, JPEG files | backend/imagemanager.go:273, backend/imagemanager.go:182 | backend/imagemanager.go:239, backend/imagemanager.go:172 |
| Audio cache | filesystem | backend/app.go:38 | <cache dir>/audio/<track ID> | backend/audiocache.go:131 | backend/playbackengine.go:1010 |
| Lyrics cache | filesystem | backend/lrclib.go:40 | <cache dir>/lrclib/<hash>.txt for LRCLIB lyrics | backend/lrclib.go:62 | backend/lrclib.go:44 |
| AutoEQ cache | filesystem | backend/autoeq.go:103 | <cache dir>/autoeq/index.json and <profile>.json | backend/autoeq.go:328 | backend/autoeq.go:292 |
| Equalizer presets | filesystem | backend/eqpresets.go:31 | <config dir>/eq_presets/<name>.json | backend/eqpresets.go:122 | backend/eqpresets.go:77 |
| Themes | filesystem | backend/app.go:280 | <config dir>/themes/*.toml |  | ui/theme/theme.go:131, ui/theme/theme.go:260 |
| supersonic.log | filesystem | backend/app.go:106 | <config dir>/supersonic.log, Windows GUI build only | backend/app.go:106 |  |
| Downloaded tracks | filesystem | ui/controller/controller.go:491 | path chosen by the user in the save dialog | ui/controller/controller.go:519 |  |
| OS keyring | os_keyring | backend/servermanager.go:20 | service supersonic, account the server UUID | backend/servermanager.go:174, backend/servermanager.go:151 | backend/servermanager.go:167, backend/app.go:563 |
| IPC socket | socket | backend/ipc/conn_other.go:20 | $XDG_RUNTIME_DIR/supersonic.sock, ~/Library/Caches/supersonic/supersonic.sock or /tmp/supersonic-<uid>.sock; \\.\pipe\supersonic<user> on Windows | backend/ipc/conn_other.go:48, backend/ipc/conn_windows.go:26 | backend/ipc/conn_other.go:41, backend/ipc/conn_windows.go:22 |

## 13. Configuration

| name | at | keys | note |
| --- | --- | --- | --- |
| config.toml sections | backend/config.go:178 | Application, Servers, AlbumPage, AlbumsPage, ArtistPage, ArtistsPage, FavoritesPage, GridView, PlaylistPage, PlaylistsPage, TracksPage, NowPlayingConfig, Playback, LocalPlayback, Scrobbling, ReplayGain, Transcoding, Theme, PeakMeter |  |
| FyneApp.toml | FyneApp.toml:1 | Details.Icon, Details.Name, Details.ID, Details.Version, LinuxAndBSD.Categories, LinuxAndBSD.Comment | read by fyne package |
| res/metadata.go constants | res/metadata.go:3 | AppName, AppID, DisplayName, AppVersion, ConfigFile, GithubURL, LatestReleaseURL, KofiURL |  |
| environment set or read at runtime | main.go:65 | FYNE_SCALE, FYNE_DISABLE_DPI_DETECTION, XCURSOR_THEME, XCURSOR_SIZE, XDG_RUNTIME_DIR | FYNE_* are set from config.toml before Fyne starts; XCURSOR_* are set on Linux only if missing (ui/cursortheme_linux.go:21); XDG_RUNTIME_DIR places the IPC socket (backend/ipc/conn_other.go:30) |
| build constraints | backend/mpmedia_mac.go:1 | darwin, windows, linux, !darwin, !windows, !linux | platform files; Makefile passes -tags migrated_fynedo, consumed by the Fyne fork |
| golangci-lint | .golangci.yml:1 | run.go, run.tests, linters.disable |  |
| development container | .devcontainer/devcontainer.json:14 | VNC_RESOLUTION, APPIMAGE_EXTRACT_AND_RUN |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | shell | also_in | in_daodan | needs | note | from_docs | before | configured_in | runner | scope | evidence | surface | port |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | github.com/supersonic-app/supersonic |  |  | . | sudo, apt, update, &&, sudo, apt, install, -y, libmpv-dev, gcc, libegl1-mesa-dev, xorg-dev, libwayland-dev, libxkbcommon-dev | ci | dichiarato | .github/workflows/ci.yml:24 | sudo apt install -y libmpv-dev gcc libegl1-mesa-dev xorg-dev libwayland-dev libxkbcommon-dev | Installs libmpv, gcc and the X11, EGL and Wayland headers that cgo and Fyne need on Ubuntu runners. | yes | .github/workflows/ci.yml:172, .github/workflows/ci.yml:220, .github/workflows/release.yml:173, .github/workflows/release.yml:197, .github/workflows/release.yml:221 | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | . | sudo, apt, update, &&, sudo, apt, install, -y, libmpv-dev, gcc, libegl1-mesa-dev, xorg-dev | ci | dichiarato | .github/workflows/ci.yml:196 | sudo apt install -y libmpv-dev gcc libegl1-mesa-dev xorg-dev | Installs libmpv, gcc and the X11 and EGL headers on the Ubuntu 24.04 runner of the CI workflow (without the Wayland packages). | yes |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | . | pacman, -Syu, &&, pacman, --noconfirm, -S, mingw-w64-x86_64-toolchain, mingw-w64-x86_64-mpv | ci | dichiarato | .github/workflows/ci.yml:54 | pacman -Syu && | Updates MSYS2 and installs the MinGW toolchain and mpv on the Windows runner. | yes | .github/workflows/release.yml:34 | not measured | `{"tools": [{"name": "MSYS2 with make, wget, zip, p7zip (msys2/setup-msys2)", "at": ".github/workflows/ci.yml:38"}]}` | The second half of the command is on the next line of the folded YAML scalar (.github/workflows/ci.yml:55). |  |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | . | brew, install, --force, mpv, &&, brew, install, --force, dylibbundler | ci | dichiarato | .github/workflows/ci.yml:102 | brew install --force mpv && brew install --force dylibbundler | Installs mpv and dylibbundler with Homebrew on the macOS runners. | yes | .github/workflows/ci.yml:135, .github/workflows/release.yml:82, .github/workflows/release.yml:115, .github/workflows/release.yml:146 | not measured | `{"tools": [{"name": "Xcode (maxim-lobanov/setup-xcode, latest)", "at": ".github/workflows/ci.yml:94"}]}` |  |  |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | . | go, install, fyne.io/fyne/v2/cmd/fyne@latest | ci | dichiarato | .github/workflows/ci.yml:57 | go install fyne.io/fyne/v2/cmd/fyne@latest | Installs the fyne packaging CLI used by the package targets. |  | .github/workflows/ci.yml:106, .github/workflows/ci.yml:139, .github/workflows/ci.yml:174, .github/workflows/ci.yml:198, .github/workflows/release.yml:37, .github/workflows/release.yml:86, .github/workflows/release.yml:119, .github/workflows/release.yml:150, .github/workflows/release.yml:175, .github/workflows/release.yml:199 | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | . | go, install, fyne.io/fyne/v2/cmd/fyne@latest | project | dichiarato | .devcontainer/Dockerfile:7 | go install fyne.io/fyne/v2/cmd/fyne@latest | Installs the fyne CLI in the development container image. |  | BUILD.md:24, BUILD.md:49 | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | . | apt, update, &&, apt, install, -y, libmpv-dev, gcc, libegl1-mesa-dev, xorg-dev, acl | project | dichiarato | .devcontainer/Dockerfile:3 | apt install -y libmpv-dev gcc libegl1-mesa-dev xorg-dev acl | Installs libmpv, gcc, the X11 and EGL headers and acl in the development container image. | yes |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | . | sudo, apt, install, libmpv-dev, gcc, libegl1-mesa-dev, xorg-dev, libwayland-dev, libxkbcommon-dev | project | dichiarato | BUILD.md:10 | sudo apt install libmpv-dev gcc | Installs the Ubuntu build dependencies named in the build instructions. |  |  | not measured |  |  | yes |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | . | usermod, -aG, audio, vscode | project | dichiarato | .devcontainer/Dockerfile:4 | usermod -aG audio vscode | Adds the container user to the audio group in the development container image. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | . | sudo, apt, install, golang, libmpv-dev, gcc, libegl1-mesa-dev, xorg-dev, libwayland-dev, libxkbcommon-dev | project | dichiarato | BUILD.md:13 | sudo apt install golang libmpv-dev | Installs Go and the Debian build dependencies named in the build instructions. |  |  | not measured |  |  | yes |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | . | sudo, dnf, install, golang, mpv-devel, libX11-devel, libXcursor-devel, libXrandr-devel, libXinerama-devel, libXi-devel, libglvnd-devel, libXxf86vm-devel | project | dichiarato | BUILD.md:17 | sudo dnf install golang mpv-devel | Installs Go and the Fedora build dependencies named in the build instructions. |  |  | not measured |  |  | yes |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | . | brew, install, mpv | project | dichiarato | BUILD.md:53 | brew install mpv | Installs libmpv with Homebrew on macOS. |  |  | not measured |  |  | yes |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | . | brew, install, dylibbundler | project | dichiarato | BUILD.md:54 | brew install dylibbundler | Installs dylibbundler with Homebrew for the macOS bundledeps step. |  |  | not measured |  |  | yes |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | . | sudo, port, install, mpv, +libmpv | project | dichiarato | BUILD.md:57 | sudo port install mpv +libmpv | Installs mpv with the libmpv variant with MacPorts. |  |  | not measured |  |  | yes |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | . | sudo, port, install, dylibbundler | project | dichiarato | BUILD.md:58 | sudo port install dylibbundler | Installs dylibbundler with MacPorts for the macOS bundledeps step. |  |  | not measured |  |  | yes |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | . | pacman, -S, mingw-w64-x86_64-mpv | project | dichiarato | BUILD.md:77 | pacman -S mingw-w64-x86_64-mpv | Installs libmpv in the MSYS2 terminal on Windows. |  |  | not measured |  |  | yes |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | . | .devcontainer/init-go.sh | project | dichiarato | .devcontainer/devcontainer.json:28 | ".devcontainer/init-go.sh" | Runs the dev container's Go set-up script when the container is created. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  | .devcontainer/devcontainer.json:28 | . | go, get | project | dichiarato | .devcontainer/init-go.sh:6 | go get | Downloads the module dependencies inside the dev container. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | . | bash, -c, mkdir -p ~/.config/supersonic && (cp .devcontainer/custom-config.toml ~/.config/supersonic/config.toml 2> /dev/null \|\| cp .devcontainer/default-config.toml ~/.config/supersonic/config.toml) | project | dichiarato | .devcontainer/devcontainer.json:29 | mkdir -p ~/.config/supersonic | Seeds ~/.config/supersonic/config.toml in the dev container with the custom or the default demo-server configuration. | yes |  | not measured |  | .devcontainer/custom-config.toml is ignored by .devcontainer/.gitignore and is not in the repository; the fallback copies .devcontainer/default-config.toml. |  |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | . | bash, -c, .devcontainer/init-keychain.sh | project | dichiarato | .devcontainer/devcontainer.json:30 | init-keychain.sh | Initialises the keyring of the dev container so that saved server passwords can be read. | yes |  | not measured |  | The script and .devcontainer/login.keyring were not opened because they may hold the demo credentials. |  |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | . | sudo, setfacl, -m, u:vscode:rw, /dev/snd/* | project | dichiarato | .devcontainer/devcontainer.json:22 | sudo setfacl -m u:vscode:rw /dev/snd/* | Gives the container user access to the forwarded sound devices at each start. | yes |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | res | fyne, bundle, -package, res, -prefix, Res, appicon-256.png, >, bundled.go | project | dichiarato | res/bundled_gen.sh:3 | fyne bundle -package res -prefix Res appicon-256.png > bundled.go | Regenerates res/bundled.go from the app icon and the SVG and PNG icons (the next lines append the others). | yes |  | not measured | `{"tools": [{"name": "fyne CLI", "at": ".github/workflows/ci.yml:57"}]}` | res/bundled_gen.sh is not called by the Makefile or CI; res/bundled.go is committed. |  |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | . | wget, https://github.com/shinchiro/mpv-winbuild-cmake/releases/download/20260610/mpv-dev-x86_64-20260610-git-304426c.7z, &&, 7z, x, mpv-dev-x86_64-20260610-git-304426c.7z | ci | dichiarato | .github/workflows/ci.yml:62 | mpv-winbuild-cmake/releases/download | Downloads and unpacks the prebuilt libmpv-2.dll for the Windows bundle. | yes | .github/workflows/release.yml:42 | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/supersonic-app/supersonic |  |  | . | wget, https://github.com/supersonic-app/smtc-dll/releases/download/v0.1.2/SMTC.dll | ci | dichiarato | .github/workflows/ci.yml:66 | smtc-dll/releases/download/v0.1.2/SMTC.dll | Downloads SMTC.dll, the Windows media transport controls bridge loaded at run time. |  | .github/workflows/release.yml:46 | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  |  | . | make, build | ci | dichiarato | .github/workflows/ci.yml:222 | make build | Builds the executable before the AppImage step. |  | .github/workflows/release.yml:223 | not measured | `{"tools": [{"name": "go (actions/setup-go, stable)", "at": ".github/workflows/ci.yml:22"}]}` |  |  | `[{"root": ".", "argv": ["sudo", "apt", "update", "&&", "sudo", "apt", "install", "-y", "libmpv-dev", "gcc", "libegl1-mesa-dev", "xorg-dev", "libwayland-dev", "libxkbcommon-dev"], "declared_in": ".github/workflows/ci.yml:220"}]` |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  |  | . | make, build | project | dichiarato | Makefile:1 | build: | Makefile target that builds ./supersonic. |  | BUILD.md:20, BUILD.md:63 | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  | Makefile:1 | . | go, build, -tags, migrated_fynedo | project | dichiarato | Makefile:2 | go build -tags migrated_fynedo | Compiles the module into the supersonic executable with the tag the Fyne fork reads. |  |  | not measured | `{"tools": [{"name": "libmpv development headers and gcc (cgo)", "at": "BUILD.md:10"}]}` |  |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  |  | . | go, build | project | dichiarato | BUILD.md:80 | run ``go build`` | Builds the Windows executable in the MSYS2 terminal. |  |  | not measured |  |  | yes |  | go.mod:1 |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  |  | . | make, package_linux | ci | dichiarato | .github/workflows/ci.yml:176 | make package_linux | Packages Supersonic.tar.xz for Ubuntu 22.04 and 24.04. |  | .github/workflows/ci.yml:200, .github/workflows/release.yml:177, .github/workflows/release.yml:201 | not measured | `{"tools": [{"name": "fyne CLI", "at": ".github/workflows/ci.yml:57"}]}` |  |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  |  | . | make, package_linux | project | dichiarato | Makefile:30 | package_linux: | Makefile target that packages the Linux tar.xz bundle. |  | BUILD.md:25 | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  | Makefile:30 | . | fyne, package, -os, linux, -tags, migrated_fynedo | project | dichiarato | Makefile:31 | fyne package -os linux -tags migrated_fynedo | Packages the Linux tar.xz with the icon and metadata of FyneApp.toml. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  |  | . | make, package_windows | ci | dichiarato | .github/workflows/ci.yml:59 | make package_windows | Packages Supersonic.exe on the Windows runner; the job then zips it with the DLLs and builds the Inno Setup installer. | yes | .github/workflows/release.yml:39 | not measured |  | The job runs in the MSYS2 shell (.github/workflows/ci.yml:36); the installer step uses Minionguyjpro/Inno-Setup-Action with win_inno_installscript.iss (.github/workflows/ci.yml:73). |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  |  | . | make, package_windows | project | dichiarato | Makefile:27 | package_windows: | Makefile target that packages the Windows executable. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  | Makefile:27 | . | fyne, package, -os, windows, -tags, migrated_fynedo | project | dichiarato | Makefile:28 | fyne package -os windows -tags migrated_fynedo | Packages Supersonic.exe with its icon. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  |  | . | zip, Supersonic_windows_x64.zip, Supersonic.exe, libmpv-2.dll, SMTC.dll | ci | dichiarato | .github/workflows/ci.yml:69 | zip Supersonic_windows_x64.zip Supersonic.exe libmpv-2.dll SMTC.dll | Zips the Windows executable with libmpv and SMTC DLLs. |  | .github/workflows/release.yml:49 | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  |  | . | make, package_macos, &&, make, bundledeps_macos_homebrew, &&, make, zip_macos | ci | dichiarato | .github/workflows/ci.yml:109 | make package_macos && | Builds the macOS app bundle, copies its Homebrew dylibs in and zips it. | yes | .github/workflows/release.yml:89 | not measured |  | Folded YAML scalar over .github/workflows/ci.yml:109-111; the x64 job adds the High Sierra variant (.github/workflows/ci.yml:142-149). |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  |  | . | make, package_macos | project | dichiarato | Makefile:7 | package_macos: | Makefile target that builds Supersonic.app. |  | BUILD.md:65 | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  | Makefile:7 | . | fyne, package, -os, darwin, -tags, migrated_fynedo | project | dichiarato | Makefile:8 | fyne package -os darwin -tags migrated_fynedo | Builds the Supersonic.app bundle. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  |  | . | make, bundledeps_macos_homebrew | project | dichiarato | Makefile:10 | bundledeps_macos_homebrew: | Copies the Homebrew libmpv dependencies into the app bundle, fixes the Python framework and ad-hoc signs it. |  | BUILD.md:69 | not measured | `{"tools": [{"name": "dylibbundler", "at": "BUILD.md:54"}]}` |  |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  | Makefile:10 | . | dylibbundler, -od, -b, -x, ./Supersonic.app/Contents/MacOS/supersonic, -d, ./Supersonic.app/Contents/Frameworks/, -p, @executable_path/../Frameworks/ | project | dichiarato | Makefile:11 | dylibbundler -od -b -x | Copies the linked dylibs into the bundle and rewrites their paths. |  | Makefile:16 | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  | Makefile:10 | . | ./scripts/copy_python_dep_osx.sh | project | dichiarato | Makefile:12 | ./scripts/copy_python_dep_osx.sh | Copies the Python framework that the VapourSynth dylib needs into the bundle, if present. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  | Makefile:10 | . | codesign, --force, --deep, --preserve-metadata=entitlements,requirements,flags,runtime, --sign, -, ./Supersonic.app/Contents/MacOS/supersonic | project | dichiarato | Makefile:13 | codesign --force --deep | Ad-hoc signs the bundled executable. |  | Makefile:17 | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  |  | . | make, bundledeps_macos_macports | project | dichiarato | Makefile:15 | bundledeps_macos_macports: | Copies the MacPorts libmpv dependencies into the app bundle and signs it. |  | BUILD.md:70 | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  |  | . | make, bundledeps_macos_highsierra | ci | dichiarato | .github/workflows/ci.yml:148 | make bundledeps_macos_highsierra | Copies the committed x64 mpv dylibs into the bundle for macOS High Sierra to Catalina. | yes | .github/workflows/release.yml:154 | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  |  | . | make, bundledeps_macos_highsierra | project | dichiarato | Makefile:19 | bundledeps_macos_highsierra: | Makefile target that copies res/libs/mac_x64/mpv into the bundle and relinks libmpv. |  | BUILD.md:66 | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  | Makefile:19 | . | cp, -R, res/libs/mac_x64/mpv/*, ./Supersonic.app/Contents/Frameworks | project | dichiarato | Makefile:21 | cp -R res/libs/mac_x64/mpv/* | Copies the committed mpv dylibs into the bundle. | yes |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  |  | . | make, zip_macos | project | dichiarato | Makefile:24 | zip_macos: | Makefile target that zips Supersonic.app. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  | Makefile:24 | . | zip, --symlinks, -r, Supersonic.zip, Supersonic.app/ | project | dichiarato | Makefile:25 | zip --symlinks -r Supersonic.zip Supersonic.app/ | Zips the app bundle keeping symbolic links. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/supersonic-app/supersonic |  |  | . | ./scripts/appimage-build.sh, --manual-libs | ci | dichiarato | .github/workflows/ci.yml:226 | ./scripts/appimage-build.sh --manual-libs | Builds Supersonic-x86_64.AppImage from the built executable with appimagetool. |  | .github/workflows/release.yml:227 | not measured |  | The script downloads the pkg2appimage exclude list, the app icon and appimagetool from GitHub (scripts/appimage-build.sh:10, :125, :129). |  | `[{"root": ".", "argv": ["make", "build"], "declared_in": ".github/workflows/ci.yml:222"}, {"root": ".", "argv": ["chmod", "+x", "./scripts/appimage-build.sh"], "declared_in": ".github/workflows/ci.yml:225"}]` |  |  |  |  |  |  |
| tests | github.com/supersonic-app/supersonic |  |  | . | go, test, ./... | convention | dichiarato | go.mod:1 | module github.com/supersonic-app/supersonic | Runs the standard Go tests of backend, backend/util, sharedutil and ui/util. |  |  | not measured | `{"tools": [{"name": "libmpv development headers and gcc (cgo of backend/player/mpv, imported by backend)", "at": "BUILD.md:10"}]}` | No workflow, Makefile target or script runs the tests; .golangci.yml:5 only lets the linter read test files. |  |  |  | go test | unit | backend/servermanager_test.go |  |  |
| starts | github.com/supersonic-app/supersonic | Main window |  | . | ./supersonic | project | dichiarato | .devcontainer/DEVCONTAINER.md:3 | `./supersonic` | Starts the desktop app built by make; it opens the main window and asks for a server on first launch. |  |  | not measured |  | No TCP port: the IPC control server listens on a Unix socket or Windows named pipe (backend/ipc/conn_other.go:48). A music server account is needed past the first dialog. | yes | `[{"root": ".", "argv": ["make"], "declared_in": ".devcontainer/DEVCONTAINER.md:3"}]` | Makefile:2 |  |  |  | desktop |  |
| starts | github.com/supersonic-app/supersonic | Command-line remote |  | . | supersonic, -play-pause | project | dichiarato | backend/cmdlineoptions.go:28 | "play-pause" | Sends play/pause to the running instance through the IPC socket and exits; the other control flags work the same way. |  |  | not measured | `{"commands": [{"name": "a running instance started with ./supersonic", "at": "backend/app.go:124"}]}` | The flags are declared in backend/cmdlineoptions.go:26-108 and dispatched in backend/app.go:705; the binary name is the module's last element, as make build writes it. |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | surface | port | before | rests_on | in_daodan | needs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Main window | . | ./supersonic | proposal | proposto | Builds and starts the whole system: the desktop app, which reaches an external Subsonic-compatible or Jellyfin server configured in its first dialog. | The repository holds one executable and no server; make build produces ./supersonic and the music server is the user's own (the dev container seeds demo servers in .devcontainer/default-config.toml:7). | yes | desktop |  | `[{"root": ".", "argv": ["make", "build"], "declared_in": "Makefile:1"}]` | Makefile:2, main.go:30, .devcontainer/DEVCONTAINER.md:3, backend/servermanager.go:216 | not measured |  |
| debug | github.com/supersonic-app/supersonic | Main window | . | dlv, debug, . | proposal | proposto | Starts the desktop app under the Delve debugger. | DEVCONTAINER.md:11 says the app can be started from the VS Code debugger, but no launch configuration is committed (.gitignore ignores .vscode/); Delve is the Go debugger convention. |  | desktop |  |  | main.go:30, go.mod:3, .devcontainer/DEVCONTAINER.md:11 | not measured | `{"tools": [{"name": "dlv", "at": "go.mod:3"}]}` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| XDG_RUNTIME_DIR | Directory of the IPC socket on Linux; without it the socket is /tmp/supersonic-<uid>.sock. | no | github.com/supersonic-app/supersonic | starts | backend/ipc/conn_other.go:30 | no | backend/ipc/conn_other.go:33 |  |  |
| XCURSOR_THEME | Cursor theme; set from the desktop settings when missing. | no | github.com/supersonic-app/supersonic | starts | ui/cursortheme_linux.go:21 | no | ui/cursortheme_linux.go:23 |  | cursor theme of the window on Linux |
| XCURSOR_SIZE | Cursor size; set from the desktop settings when missing. | no | github.com/supersonic-app/supersonic | starts | ui/cursortheme_linux.go:28 | no | ui/cursortheme_linux.go:30 |  | cursor size of the window on Linux |
| C_INCLUDE_PATH | C header search path for cgo on macOS runners (Homebrew prefixes); exported in a step of its own, so it does not reach later steps. | no | github.com/supersonic-app/supersonic | builds | .github/workflows/ci.yml:104 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:104", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release.yml:84", "how": "literal"}]` |  |
| LIBRARY_PATH | Library search path for cgo linking on macOS runners; exported in a step of its own. | no | github.com/supersonic-app/supersonic | builds | .github/workflows/ci.yml:104 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:104", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release.yml:84", "how": "literal"}]` |  |
| VNC_RESOLUTION | Screen size of the desktop-lite VNC desktop in the dev container. | no |  | starts | .devcontainer/devcontainer.json:15 | no |  | `[{"where": "deployment", "at": ".devcontainer/devcontainer.json:15", "how": "literal"}]` | resolution of the dev container's VNC desktop |
| APPIMAGE_EXTRACT_AND_RUN | Lets AppImages such as appimagetool run without FUSE inside the dev container. | no |  | builds | .devcontainer/devcontainer.json:16 | no |  | `[{"where": "deployment", "at": ".devcontainer/devcontainer.json:16", "how": "literal"}]` |  |
| GH_TOKEN | Token with which gh creates the draft release. | yes |  | release | .github/workflows/release.yml:255 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:255", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | external | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Server connection dialogs | form | widget.NewPasswordEntry() | Username and password of a Subsonic-compatible server; the dev container configuration names the public Navidrome demo account. | Subsonic-compatible server | ui/dialogs/logindialog.go:43 | backend/mediaprovider/subsonic/subsonicserver.go:27 | `{"from": "external", "env": [], "at": ".devcontainer/default-config.toml:9", "user": "demo"}` | starts of github.com/supersonic-app/supersonic, Music server sign-in, Library browsing, Track playback |
|  | Server connection dialogs | form | widget.NewPasswordEntry() | Username and password of a Jellyfin server; the dev container configuration names the public Jellyfin demo account. | Jellyfin server | ui/dialogs/logindialog.go:43 | backend/mediaprovider/jellyfin/jellyfinmediaprovider.go:30 | `{"from": "external", "env": [], "at": ".devcontainer/default-config.toml:20", "user": "demo"}` | starts of github.com/supersonic-app/supersonic, Music server sign-in, Library browsing |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| backend/player/jukebox and backend/mediaprovider/subsonic/jukebox.go are not modelled as a player node | JukeboxPlayer is never constructed: no file outside those two and the JukeboxProvider interface in backend/mediaprovider/mediaprovider.go names it, so Subsonic jukebox mode is unreachable at this commit |
| res is not a node of its own | it holds translations, icons, themes, metadata and Windows taskbar thumbnails embedded at build time (code of the Desktop app); res/libs holds macOS mpv dylibs copied into the bundle by make bundledeps_macos_highsierra, and res/bundled.go is generated by res/bundled_gen.sh |
| the Jellyfin branches of lyrics, download, favorites, playlist, search, cover art, rescan and play-queue flows are not drawn arrow by arrow | each flow cites the Subsonic provider; backend/mediaprovider/jellyfin implements the same MediaProvider interface against go-jellyfin, and Jellyfin has no saved server play queue |
| MusicBrainz and Ko-fi are not nodes | ui/dialogs/albuminfodialog.go only opens a musicbrainz.org release link and res/metadata.go a Ko-fi link in the browser; no data passes through the program |
| the macOS and Windows OS media integrations are not drawn arrow by arrow | the OS media key flow cites the MPRIS handler for commands and the macOS bridge for now-playing; Windows SMTC (backend/windows/smtc.go) follows the same path through a downloaded smtc.dll |
| Go unit tests have no flow | no workflow, Makefile target or script runs go test; .golangci.yml sets tests: true only for the linter |
| .devcontainer/login.keyring, .devcontainer/init-keychain.sh lines 2-3 and the LegacyAuth lines of .devcontainer/default-config.toml were not read | they hold or set demo credentials |
| the hosts of artist images are not a node | backend/imagemanager.go:220 loads whatever artist image URL the music server's artist info returns (fyne.LoadResourceFromURLString), so the host depends on the server and its metadata agents |

### Of the graph

| what | why |
| --- | --- |
| no HTTP route faces the network: the 23 IPC routes are served on a Unix socket or Windows named pipe, the DLNA proxy and the file streamer on ephemeral TCP ports | backend/ipc/conn_other.go:48, backend/player/dlna/dlnaplayer.go:483, backend/util/filestreamer.go:23 |
| IPC route /window/quit has no caller in the project | backend/ipc/client.go:141 Client.Quit is called by no file; the other 22 routes are reached from backend/app.go checkFlagsAndSendIPCMsg (or Show at backend/app.go:133, Ping at backend/ipc/client.go:27) |
| external calls to the music servers are listed only for the calls used by the flows | there are 58 s.client calls in backend/mediaprovider/subsonic and 51 j.client calls in backend/mediaprovider/jellyfin; the rest are listing, iterator and playlist calls of the same SDKs |
| the Subsonic jukebox player is unreachable | backend/player/jukebox/jukeboxplayer.go is constructed nowhere at this commit |
| screen entry points list the pages of the router and the main dialogs only | context menus, popups (image popup, track context menu) and toasts of ui/widgets and ui/util are not enumerated |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| github.com/supersonic-app/supersonic | no interface of the desktop app has UI tests | the only tests are the six *_test.go unit tests; nothing drives the Fyne window | no_ui_tests |
| github.com/supersonic-app/supersonic | the Command-line remote and the IPC control server have no tests | no test file is in backend/ipc or exercises backend/cmdlineoptions.go | no_tests |
| github.com/supersonic-app/supersonic | lint: golangci-lint run (Makefile:35) and the golangci/golangci-lint-action v2.8 step (.github/workflows/ci.yml:26); release: gh release create (.github/workflows/release.yml:257), artifact upload and download steps and the Inno Setup installer step (.github/workflows/ci.yml:71) | they lint, package an installer through a third-party action or publish, which are none of the five kinds | other_kind |
| github.com/supersonic-app/supersonic | golangci/golangci-lint-action@v9 and Minionguyjpro/Inno-Setup-Action@v1.2.9 run commands that are not in the checkout | they are third-party actions referenced by .github/workflows/ci.yml:26 and :71 | outside_repository |
|  | a literal password of the dev container's desktop-lite VNC feature is written at .devcontainer/devcontainer.json:9 | the feature's password option is set in the configuration instead of coming from a variable | secret_in_source |
|  | .devcontainer/init-keychain.sh and .devcontainer/login.keyring were not read | they may hold the passwords of the demo accounts; the keyring prepare command keeps only its call | not_established |
| github.com/supersonic-app/supersonic | the app cannot be used past the first dialog without a Subsonic-compatible or Jellyfin server and an account on it | every page reads the library through the connected server (backend/servermanager.go:55); the repository holds no server | external_account_required |
| github.com/supersonic-app/supersonic | res/supersonic-desktop.desktop:9 starts supersonic-desktop, a binary name that no build of this repository produces | make build and fyne package produce supersonic or Supersonic; the name matches the AUR package named in BUILD.md:29 | not_established |
| github.com/supersonic-app/supersonic | the Arch Linux build (makepkg -si, yay -S supersonic-desktop) uses the PKGBUILD of the AUR repository supersonic-desktop | BUILD.md:35 clones https://aur.archlinux.org/supersonic-desktop.git, which is not part of this checkout | outside_repository |
