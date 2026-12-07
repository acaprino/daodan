# Navidrome (`navidrome`)

Written by `python tests/references/case_pages.py` from the references in `examples/navidrome/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/navidrome/navidrome |
| commit | 498fb5e14acff9122c723e3791c24ff2784e704a |
| licence | GPL-3.0 |
| why | Self-hosted music server: one Go module (chi routers for a native REST API, the Subsonic/OpenSubsonic API, a Jellyfin-compatible API and API v1; SQLite with goose migrations; scanner, scheduler, WebAssembly plugin host on Extism/wazero) embedding a React-Admin/Vite UI, with a Makefile and Procfile.dev (foreman + reflex hot reload, not air), 36 nested Go/Cargo/Make plugin and tool modules. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 89 |
| flows | 26 |
| flow steps | 134 |
| modules | 38 |
| entry points | 295 |
| routes joined to callers | 37 |
| external calls | 11 |
| stores | 18 |
| declared commands | 85 |
| proposed commands | 1 |
| environment variables | 95 |
| of which secret | 12 |
| logins | 7 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | registry | family | role | mode | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Navidrome | altro |  |  |  | Self-hosted music server: one Go binary serving a native REST API, the Subsonic/OpenSubsonic API, a Jellyfin-compatible API, API v1 and an embedded React-Admin web UI over a SQLite library database. | main.go, cmd, server, core, model, persistence, db, scanner, scheduler, plugins, adapters, conf, consts, ui, utils, log, resources | `[{"at": "cmd/root.go:83", "has": "func runNavidrome(parentCtx context.Context) error {"}, {"at": "Dockerfile:216", "has": "ENTRYPOINT [\"/app/navidrome\"]"}]` |  |  |  |  |  |
| Navidrome server | applicazione |  | Navidrome |  | The navidrome process: loads configuration, migrates the database, mounts every HTTP router and starts the scanner, scheduler, watcher, jukebox, artwork worker, insights collector and plugin manager. | main.go, cmd, server/server.go, server/middlewares.go, server/serve_index.go, conf, consts | `[{"at": "cmd/root.go:128", "has": "a.MountRouter(\"Native API\", consts.URLPathNativeAPI, CreateNativeAPIRouter(ctx))"}, {"at": "cmd/root.go:155", "has": "a.Run(ctx, conf.Server().Address, conf.Server().Port"}]` |  |  |  |  |  |
| Web UI | applicazione |  | Navidrome | Browser | React 17 / React-Admin 3 single-page app built by Vite and embedded in the Go binary, talking to the native REST API and the Subsonic API. | ui/src/App.jsx, ui/src/index.jsx, ui/src/authProvider.js, ui/src/dataProvider, ui/src/layout/Layout.jsx, ui/src/consts.js, ui/embed.go, ui/vite.config.js, ui/index.html | `[{"at": "ui/src/App.jsx:116", "has": "dataProvider={dataProvider}"}, {"at": "ui/embed.go:8", "has": "//go:embed all:build"}]` |  |  |  |  |  |
| Login screen | schermata |  | Web UI |  | Sign-in form, and first-admin sign-up form when no user exists yet. | ui/src/layout/Login.jsx | `[{"at": "ui/src/layout/Login.jsx:124", "has": "<form onSubmit={handleSubmit} noValidate>"}, {"at": "ui/src/layout/Login.jsx:342", "has": "login(auth, location.state ? location.state.nextPathname : '/')"}]` |  |  |  |  |  |
| Library browsing screens | schermata |  | Web UI |  | Album, artist, song and internet radio lists and detail pages, with cover art and artist information. | ui/src/album, ui/src/artist, ui/src/song, ui/src/radio, ui/src/common | `[{"at": "ui/src/App.jsx:127", "has": "<Resource name=\"album\" {...album}"}, {"at": "ui/src/subsonic/index.js:119", "has": "url('getArtistInfo', id)"}]` |  |  |  |  |  |
| Audio player | schermata |  | Web UI |  | In-browser player that streams tracks from /rest/stream and reports playback state to /rest/reportPlayback. | ui/src/audioplayer, ui/src/subsonic, ui/src/reducers/playerReducer.js | `[{"at": "ui/src/reducers/playerReducer.js:41", "has": "subsonic.streamUrl(trackId)"}, {"at": "ui/src/audioplayer/Player.jsx:298", "has": ".reportPlayback(info.trackId, posMs, 'starting')"}]` |  |  |  |  |  |
| Playlist screens | schermata |  | Web UI |  | Playlist lists, playlist detail with track reordering, and the add-to-playlist dialog. | ui/src/playlist, ui/src/dialogs/AddToPlaylistDialog.jsx | `[{"at": "ui/src/App.jsx:136", "has": "name=\"playlist\""}, {"at": "ui/src/dialogs/AddToPlaylistDialog.jsx:53", "has": ".create('playlist', {"}]` |  |  |  |  |  |
| Shares screen | schermata |  | Web UI |  | Share dialog and share list, plus the public share player page shown to link recipients. | ui/src/share, ui/src/dialogs/ShareDialog.jsx | `[{"at": "ui/src/App.jsx:134", "has": "config.enableSharing && <Resource name=\"share\""}, {"at": "ui/src/App.jsx:195", "has": "return <SharePlayer />"}]` |  |  |  |  |  |
| Personal settings screen | schermata |  | Web UI |  | Per-user preferences: theme, language, replay gain, and the Last.fm and ListenBrainz scrobbling toggles. | ui/src/personal, ui/src/dialogs/ListenBrainzTokenDialog.jsx | `[{"at": "ui/src/personal/LastfmScrobbleToggle.jsx:138", "has": "id={'lastfm'}"}, {"at": "ui/src/dialogs/ListenBrainzTokenDialog.jsx:128", "has": "data-testid=\"listenbrainz-token-save\""}]` |  |  |  |  |  |
| Activity panel | schermata |  | Web UI |  | App bar panel showing scan progress and now-playing sessions from the server event stream, with quick and full scan buttons. | ui/src/layout/ActivityPanel.jsx, ui/src/layout/NowPlayingPanel.jsx, ui/src/eventStream.js | `[{"at": "ui/src/layout/ActivityPanel.jsx:100", "has": "subsonic.startScan({ fullScan: full })"}, {"at": "ui/src/eventStream.js:12", "has": "new EventSource(url)"}]` |  |  |  |  |  |
| Administration screens | schermata |  | Web UI |  | Settings menu for users, libraries, missing files, plugins, transcoding profiles and players; most of it admin-only. | ui/src/user, ui/src/library, ui/src/missing, ui/src/plugin, ui/src/transcoding, ui/src/player | `[{"at": "ui/src/App.jsx:140", "has": "<Resource name=\"user\" {...user}"}, {"at": "ui/src/plugin/PluginList.jsx:91", "has": ".rescanPlugins()"}]` |  |  |  |  |  |
| Authentication endpoints | autenticazione |  | Navidrome server |  | /auth/login and /auth/createAdmin, JWT issue and refresh, reverse-proxy header authentication and the development admin seed. | server/auth.go, server/initial_setup.go, core/auth | `[{"at": "server/auth.go:140", "has": "userRepo.FindByUsernameWithPassword(ctx, userName)"}, {"at": "server/auth.go:59", "has": "auth.CreateToken(user)"}]` |  |  |  |  |  |
| Native REST API | servizio o API |  | Navidrome server |  | JSON REST API under /api used by the web UI: users, songs, albums, artists, playlists, queue, shares, libraries, plugins, missing files. | server/nativeapi | `[{"at": "server/nativeapi/native_api.go:68", "has": "r.Use(server.Authenticator(api.ds))"}, {"at": "cmd/root.go:128", "has": "consts.URLPathNativeAPI"}]` |  |  |  |  |  |
| Subsonic API | servizio o API |  | Navidrome server |  | Subsonic/OpenSubsonic API under /rest for third-party clients and the web player: browsing, streaming, scrobbling, playlists, scans, jukebox. | server/subsonic | `[{"at": "server/subsonic/api.go:102", "has": "r.Use(authenticate(api.ds))"}, {"at": "server/subsonic/api.go:295", "has": "r.HandleFunc(\"/\"+path, handle)"}]` |  |  |  |  |  |
| Jellyfin-compatible API | servizio o API |  | Navidrome server |  | Jellyfin API subset under /jellyfin for Jellyfin music clients (Finamp, Streamyfin), mounted when Jellyfin.Enabled is set. | server/jellyfin | `[{"at": "server/jellyfin/api.go:78", "has": "login.Post(\"/users/authenticatebyname\", api.authenticateByName)"}, {"at": "cmd/root.go:138", "has": "a.MountRouter(\"Jellyfin API\", consts.URLPathJellyfinAPI"}]` |  |  |  |  |  |
| API v1 | servizio o API |  | Navidrome server |  | OpenAPI-defined API under /api/v1 (login, grants, setup, capabilities, server info), mounted when DevAPIv1 is set. | server/apiv1, api, core/apiauth | `[{"at": "server/apiv1/auth_handlers.go:19", "has": "rt.auth.Login(ctx, b.Username, b.Password"}, {"at": "core/apiauth/service.go:109", "has": "ds.Grant().Put(ctx, &g)"}]` |  |  |  |  |  |
| Public share endpoints | servizio o API |  | Navidrome server |  | Unauthenticated /share pages, streams, downloads, M3U and images for share links. | server/public | `[{"at": "server/public/handle_shares.go:36", "has": "pub.share.Load(r.Context(), id)"}, {"at": "cmd/root.go:130", "has": "a.MountRouter(\"Public Endpoints\", consts.URLPathPublic, CreatePublicRouter())"}]` |  |  |  |  |  |
| Last.fm link endpoints | servizio o API |  | Navidrome server |  | /api/lastfm/link routes that start, complete (callback) and remove a user's Last.fm account link. | adapters/lastfm/auth_router.go | `[{"at": "adapters/lastfm/auth_router.go:61", "has": "r.Get(\"/link/callback\", s.callback)"}, {"at": "adapters/lastfm/auth_router.go:139", "has": "s.sessionKeys.Put(ctx, uid, sessionKey)"}]` |  |  |  |  |  |
| ListenBrainz link endpoints | servizio o API |  | Navidrome server |  | /api/listenbrainz/link routes that validate and store or remove a user's ListenBrainz token. | adapters/listenbrainz/auth_router.go | `[{"at": "adapters/listenbrainz/auth_router.go:54", "has": "r.Put(\"/link\", s.link)"}, {"at": "adapters/listenbrainz/auth_router.go:102", "has": "s.sessionKeys.Put(r.Context(), u.ID, payload.Token)"}]` |  |  |  |  |  |
| Server-sent events broker | servizio o API |  | Navidrome server |  | Event broker serving /api/events as text/event-stream to browsers (scan status, now playing, resource refresh). | server/events | `[{"at": "server/events/sse.go:147", "has": "text/event-stream"}, {"at": "server/events/sse.go:83", "has": "func (b *broker) SendBroadcastMessage(ctx context.Context, evt Event) {"}]` |  |  |  |  |  |
| Library scanner | servizio o API |  | Navidrome server |  | Walks each library folder, reads tags with TagLib, writes folders, tracks, albums and artists in phases, imports playlist files and watches folders for changes; can run as an external subprocess. | scanner, adapters/gotaglib, core/storage | `[{"at": "scanner/phase_1_folders.go:299", "has": "entry.job.fs.ReadTags(chunk...)"}, {"at": "scanner/external.go:71", "has": "exec.CommandContext(ctx, exe, args...)"}]` |  |  |  |  |  |
| Media streamer and transcoder | servizio o API |  | Navidrome server |  | Opens the original audio file or transcodes it through FFmpeg, caching transcoded output in the transcoding cache. | core/stream, core/ffmpeg | `[{"at": "core/stream/media_streamer.go:112", "has": "ms.cache.Get(ctx, job)"}, {"at": "core/ffmpeg/ffmpeg.go:160", "has": "exec.CommandContext(ctx, args[0], args[1:]...)"}]` |  |  |  |  |  |
| Play tracker and scrobbler | servizio o API |  | Navidrome server |  | Tracks playback sessions, increments play counts and dispatches scrobbles to enabled scrobblers through a persistent buffer. | core/scrobbler | `[{"at": "core/scrobbler/play_tracker.go:514", "has": "tx.MediaFile().IncPlayCount(ctx, track.ID, timestamp)"}, {"at": "core/scrobbler/buffered_scrobbler.go:100", "has": "b.ds.ScrobbleBuffer().Enqueue(ctx, b.service, userId, s.ID, s.TimeStamp)"}]` |  |  |  |  |  |
| Metadata agents | servizio o API |  | Navidrome server |  | Agent chain (Agents setting, default deezer,listenbrainz plus Last.fm and plugins) that fetches artist and album information, images, similar artists and top songs. | core/agents, core/external | `[{"at": "core/external/provider.go:148", "has": "e.ag.GetAlbumInfo(ctx, albumName, album.AlbumArtist, album.MbzAlbumID)"}, {"at": "conf/configuration.go:1096", "has": "viper.SetDefault(\"agents\", \"deezer,listenbrainz\")"}]` |  |  |  |  |  |
| External service adapters | servizio o API |  | Navidrome server |  | HTTP clients and agents for Last.fm, ListenBrainz and Deezer used for scrobbling and metadata. | adapters/lastfm/agent.go, adapters/lastfm/client.go, adapters/listenbrainz/agent.go, adapters/listenbrainz/client.go, adapters/deezer | `[{"at": "adapters/lastfm/client.go:23", "has": "https://ws.audioscrobbler.com/2.0/"}, {"at": "adapters/deezer/client.go:20", "has": "https://api.deezer.com"}]` |  |  |  |  |  |
| Artwork service | servizio o API |  | Navidrome server |  | Resolves, resizes and caches cover art and artist images; a background worker fills an artwork queue and image store. | core/artwork | `[{"at": "core/artwork/image_store.go:30", "has": "consts.ArtworkFolder"}, {"at": "server/subsonic/media_retrieval.go:74", "has": "api.artwork.GetOrPlaceholder(ctx, id, size, square)"}]` |  |  |  |  |  |
| Playlist service | servizio o API |  | Navidrome server |  | Creates, edits and imports playlists (M3U/NSP files from the library or uploads). | core/playlists | `[{"at": "core/playlists/import.go:136", "has": "func (s *playlists) ImportM3U(ctx context.Context, reader io.Reader)"}, {"at": "core/playlists/import.go:159", "has": "s.ds.Playlist().Put(ctx, pls)"}]` |  |  |  |  |  |
| Share service | servizio o API |  | Navidrome server |  | Creates share records for albums, playlists or songs and loads them for public links and zip downloads. | core/share.go, core/archiver.go | `[{"at": "core/share.go:83", "has": "func (r *shareRepositoryWrapper) Save(ctx context.Context, s *model.Share) (string, error) {"}]` |  |  |  |  |  |
| Jukebox playback | servizio o API |  | Navidrome server |  | Server-side playback devices driven by the Subsonic jukeboxControl endpoint, playing tracks through mpv. | core/playback | `[{"at": "core/playback/device.go:304", "has": "mpv.NewTrack("}, {"at": "cmd/root.go:379", "has": "playbackInstance := GetPlaybackServer()"}]` |  |  |  |  |  |
| Scheduler | servizio o API |  | Navidrome server |  | Cron scheduler running the periodic scan, backup, database analysis and artwork housekeeping jobs. | scheduler | `[{"at": "cmd/root.go:334", "has": "schedulerInstance.Run(ctx)"}]` |  |  |  |  |  |
| Plugin manager | servizio o API |  | Navidrome server |  | Discovers .ndp packages in the plugins folder and runs them as WebAssembly through Extism, exposing host services and capabilities. | plugins/manager.go, plugins/manager_sync.go, plugins/manager_loader.go, plugins/package.go, plugins/host, plugins/capabilities | `[{"at": "plugins/manager_loader.go:402", "has": "extism.NewCompiledPlugin(ctx, pluginManifest, extismConfig, hostFunctions)"}, {"at": "plugins/manager_sync.go:150", "has": "os.ReadDir(folder)"}]` |  |  |  |  |  |
| Insights collector | servizio o API |  | Navidrome server |  | Collects anonymous usage statistics and posts them to the Navidrome insights endpoint when EnableInsightsCollector is on. | core/metrics/insights.go, core/metrics/insights | `[{"at": "core/metrics/insights.go:112", "has": "http.NewRequestWithContext(ctx, http.MethodPost, consts.InsightsEndpoint, body)"}]` |  |  |  |  |  |
| Prometheus metrics exporter | servizio o API |  | Navidrome server |  | Prometheus collectors and handler mounted at Prometheus.MetricsPath when Prometheus.Enabled is set. | core/metrics/prometheus.go | `[{"at": "core/metrics/prometheus.go:17", "has": "prometheus/promhttp"}, {"at": "cmd/root.go:147", "has": "a.MountRouter(\"Prometheus metrics\", conf.Server().Prometheus.MetricsPath, p.GetHandler())"}]` |  |  |  |  |  |
| UI translations | altro |  | Navidrome |  | Translation JSON files embedded in the binary and served at /api/translation; synchronised with POEditor by CI. | resources/i18n, server/nativeapi/translations.go | `[{"at": ".github/workflows/update-translations.sh:5", "has": "I18N_DIR=resources/i18n"}, {"at": "server/nativeapi/translations.go:59", "has": "resources.FS()"}]` |  |  |  |  |  |
| Database | database |  | Navidrome | SQLite | SQLite database navidrome.db in the data folder, migrated with goose on start and accessed through the persistence repositories. | db/db.go, db/migrations, db/sqlb, db/repair.go, persistence, model/datastore.go | `[{"at": "db/db.go:132", "has": "goose.UpContext(ctx, db, migrationsFolder)"}, {"at": "consts/consts.go:14", "has": "navidrome.db?cache=shared"}]` |  |  |  |  |  |
| Periodic library scan | lavoro a orario |  | Navidrome server |  | Scanner.Schedule job that runs a quick scan of all libraries. | cmd/root.go::schedulePeriodicScan | `[{"at": "cmd/root.go:181", "has": "s.ScanAll(ctx, false)"}]` |  |  |  |  |  |
| Periodic database backup | lavoro a orario |  | Navidrome server |  | Backup.Schedule job that copies the database into the backup folder and prunes old backups. | cmd/root.go::schedulePeriodicBackup, db/backup.go | `[{"at": "cmd/root.go:284", "has": "db.Backup(ctx)"}, {"at": "cmd/root.go:292", "has": "db.Prune(ctx)"}]` |  |  |  |  |  |
| Database analyzer | lavoro a orario |  | Navidrome server |  | Every 30 minutes, when EnableScheduledDBAnalyze is on and no scan runs, optimizes the SQLite statistics if needed. | cmd/root.go::scheduleDBAnalyzer, db/optimize.go | `[{"at": "cmd/root.go:314", "has": "consts.DBAnalyzeCheckSchedule"}, {"at": "consts/consts.go:44", "has": "DBAnalyzeCheckSchedule = \"@every 30m\""}]` |  |  |  |  |  |
| Artwork housekeeping | lavoro a orario |  | Navidrome server |  | Hourly re-queue of entities missing artwork and daily prune of the artwork store. | cmd/root.go::scheduleArtworkHousekeeping | `[{"at": "cmd/root.go:415", "has": "consts.ArtworkEnqueueMissingSchedule"}, {"at": "cmd/root.go:421", "has": "consts.ArtworkPruneSchedule"}]` |  |  |  |  |  |
| Users | entità |  | Database |  | user table: accounts, encrypted passwords, admin flag, last access. | persistence/user_repository.go, model/user.go, core/user.go | `[{"at": "persistence/user_repository.go:58", "has": "r.tableName = \"user\""}]` |  |  |  |  |  |
| Libraries | entità |  | Database |  | library table: music folders configured as libraries and their scan state; user_library links users to libraries. | persistence/library_repository.go, model/library.go, core/library.go | `[{"at": "persistence/library_repository.go:40", "has": "r.tableName = \"library\""}]` |  |  |  |  |  |
| Media files | entità |  | Database |  | media_file table: one row per audio track with path, tags and audio properties. | persistence/mediafile_repository.go, model/mediafile.go | `[{"at": "persistence/mediafile_repository.go:85", "has": "r.tableName = \"media_file\""}]` |  |  |  |  |  |
| Albums | entità |  | Database |  | album table aggregated from media files, with external info. | persistence/album_repository.go, model/album.go | `[{"at": "persistence/album_repository.go:105", "has": "r.tableName = \"album\""}]` |  |  |  |  |  |
| Artists | entità |  | Database |  | artist table with biography, images and similar artists fetched by the agents. | persistence/artist_repository.go, model/artist.go, model/artist_info.go | `[{"at": "persistence/artist_repository.go:130", "has": "r.tableName = \"artist\""}]` |  |  |  |  |  |
| Folders | entità |  | Database |  | folder table: scanned directories with update markers. | persistence/folder_repository.go, model/folder.go | `[{"at": "persistence/folder_repository.go:83", "has": "r.tableName = \"folder\""}]` |  |  |  |  |  |
| Playlists | entità |  | Database |  | playlist and playlist_tracks tables, including smart playlists. | persistence/playlist_repository.go, persistence/playlist_track_repository.go, persistence/smart_playlist_repository.go, model/playlist.go | `[{"at": "persistence/playlist_repository.go:55", "has": "r.tableName = \"playlist\""}]` |  |  |  |  |  |
| Play queues | entità |  | Database |  | playqueue table: saved play queue per user. | persistence/playqueue_repository.go, model/playqueue.go | `[{"at": "persistence/playqueue_repository.go:23", "has": "r.tableName = \"playqueue\""}]` |  |  |  |  |  |
| Players | entità |  | Database |  | player table: client players registered per user, client and IP, with transcoding preferences. | persistence/player_repository.go, model/player.go, core/players.go | `[{"at": "persistence/player_repository.go:24", "has": "r.tableName = \"player\""}]` |  |  |  |  |  |
| Shares | entità |  | Database |  | share table: public share links with expiry and download flag. | persistence/share_repository.go, model/share.go | `[{"at": "persistence/share_repository.go:23", "has": "r.tableName = \"share\""}]` |  |  |  |  |  |
| Internet radios | entità |  | Database |  | radio table: internet radio stations. | persistence/radio_repository.go, model/radio.go | `[{"at": "persistence/radio_repository.go:23", "has": "r.tableName = \"radio\""}]` |  |  |  |  |  |
| Annotations | entità |  | Database |  | annotation table: per-user play count, last played date, star and rating of tracks, albums and artists. | persistence/sql_annotations.go, model/annotation.go | `[{"at": "persistence/sql_annotations.go:21", "has": "const annotationTable = \"annotation\""}]` |  |  |  |  |  |
| Scrobble buffer | entità |  | Database |  | scrobble_buffer table: scrobbles waiting to be delivered to an external service. | persistence/scrobble_buffer_repository.go, model/scrobble_buffer.go | `[{"at": "persistence/scrobble_buffer_repository.go:34", "has": "r.tableName = \"scrobble_buffer\""}]` |  |  |  |  |  |
| Scrobble history | entità |  | Database |  | scrobbles table: local listening history. | persistence/scrobble_repository.go, model/scrobble.go | `[{"at": "persistence/scrobble_repository.go:35", "has": "r.tableName = \"scrobbles\""}]` |  |  |  |  |  |
| User properties | entità |  | Database |  | user_props table: per-user key/values such as the Last.fm session key and the ListenBrainz token. | persistence/user_props_repository.go, model/user_props.go, core/agents/session_keys.go | `[{"at": "persistence/user_props_repository.go:18", "has": "r.tableName = \"user_props\""}, {"at": "core/agents/session_keys.go:18", "has": "sk.DataStore.UserProps().Put(ctx, userId, sk.KeyName, sessionKey)"}]` |  |  |  |  |  |
| Plugin registry | entità |  | Database |  | plugin table: discovered plugins, their manifest, enabled flag, configuration and errors. | persistence/plugin_repository.go, model/plugin.go | `[{"at": "persistence/plugin_repository.go:20", "has": "r.tableName = \"plugin\""}]` |  |  |  |  |  |
| Server properties | entità |  | Database |  | property table: server key/values such as last scan type, time and error, and the initial setup flag. | persistence/property_repository.go, model/properties.go | `[{"at": "persistence/property_repository.go:18", "has": "r.tableName = \"property\""}]` |  |  |  |  |  |
| Transcoding profiles | entità |  | Database |  | transcoding table: target formats with their FFmpeg command templates. | persistence/transcoding_repository.go, model/transcoding.go | `[{"at": "persistence/transcoding_repository.go:18", "has": "r.tableName = \"transcoding\""}]` |  |  |  |  |  |
| API grants | entità |  | Database |  | api_grant table: API v1 credentials issued to clients, stored as secret hashes. | persistence/grant_repository.go, model/grant.go | `[{"at": "persistence/grant_repository.go:19", "has": "r.tableName = \"api_grant\""}]` |  |  |  |  |  |
| Artwork records | entità |  | Database |  | artwork and artwork_queue tables: per-entity artwork state and the acquisition queue. | persistence/artwork_repository.go, persistence/artwork_queue_repository.go, model/artwork.go | `[{"at": "persistence/artwork_repository.go:26", "has": "r.tableName = \"artwork\""}, {"at": "persistence/artwork_queue_repository.go:28", "has": "r.tableName = \"artwork_queue\""}]` |  |  |  |  |  |
| Tags | entità |  | Database |  | tag table and its links to media files, albums and libraries; genres are tags. | persistence/sql_tags.go, persistence/tag_repository.go, persistence/genre_repository.go, model/tag.go | `[{"at": "persistence/sql_tags.go:164", "has": "r.tableName = \"tag\""}]` |  |  |  |  |  |
| Music folder | filesystem |  | Navidrome server |  | Folder(s) of audio files read by the scanner, the streamer and the watcher; ./music by default, /music in the container. | conf/configuration.go::MusicFolder, store:files/music | `[{"at": "conf/configuration.go:985", "has": "viper.SetDefault(\"musicfolder\", filepath.Join(\".\", \"music\"))"}, {"at": "Dockerfile:206", "has": "ENV ND_MUSICFOLDER=/music"}]` |  |  |  |  |  |
| Data folder | filesystem |  | Navidrome server |  | Folder holding navidrome.db, the artwork image store, plugin data and, by default, the cache and plugins folders; /data in the container. | conf/configuration.go::DataFolder, store:files/data | `[{"at": "conf/configuration.go:394", "has": "s.DbPath = filepath.Join(s.DataFolder.String(), consts.DefaultDbPath)"}, {"at": "Dockerfile:207", "has": "ENV ND_DATAFOLDER=/data"}]` |  |  |  |  |  |
| Cache folder | filesystem |  | Navidrome server |  | Transcoding, image and plugin compilation caches; data/cache by default. | conf/configuration.go::CacheFolder, utils/cache, store:files/data/cache | `[{"at": "conf/configuration.go:381", "has": "s.CacheFolder = NewDir(filepath.Join(s.DataFolder.String(), \"cache\"))"}, {"at": "utils/cache/file_caches.go:309", "has": "conf.Server().CacheFolder.MustPath()"}]` |  |  |  |  |  |
| Plugins folder | filesystem |  | Navidrome server |  | Folder of .ndp plugin packages; data/plugins by default, created with mode 0700. | conf/configuration.go::Plugins, store:files/data/plugins | `[{"at": "conf/configuration.go:386", "has": "s.Plugins.Folder = NewDirWithPerm(filepath.Join(s.DataFolder.String(), \"plugins\"), 0700)"}]` |  |  |  |  |  |
| Plugin data stores | filesystem |  | Navidrome server |  | Per-plugin SQLite key-value store and storage folder under data/plugins/<name>. | plugins/host_kvstore.go, plugins/host_storage.go, store:files/data/plugins/kvstore.db | `[{"at": "plugins/host_kvstore.go:64", "has": "kvstore.db"}, {"at": "plugins/host_storage.go:21", "has": "\"plugins\", pluginName, \"storage\""}]` |  |  |  |  |  |
| Backup folder | filesystem |  | Navidrome server |  | Backup.Path folder receiving timestamped copies of the database. | db/backup.go::backupPath, store:files/backup | `[{"at": "db/backup.go:32", "has": "conf.Server().Backup.Path.MustPath()"}]` |  |  |  |  |  |
| SQLite | database | external |  |  | Embedded SQLite engine storing the whole server database. |  | `[{"at": "db/db.go:86", "has": "sql.Open(Driver, Path)"}]` | sqlite | provider | embedded relational database engine | go-sqlite3 driver on the navidrome.db file (WAL, FTS5 build tag); also per-plugin kvstore.db files | consts/consts.go:14, db/db.go:86, Makefile:5 |
| FFmpeg | altro | external |  |  | FFmpeg binary used to transcode streams and extract embedded artwork. |  | `[{"at": "Dockerfile:190", "has": "ffmpeg mpv sqlite"}]` | ffmpeg | provider | audio transcoder and probe | ffmpeg executable spawned as a subprocess, installed in the container image | core/ffmpeg/ffmpeg.go:160, Dockerfile:190 |
| mpv | altro | external |  |  | mpv media player that plays jukebox tracks on the server's audio output. |  | `[{"at": "core/playback/mpv/mpv.go:48", "has": "exec.CommandContext(ctx, j.args[0], j.args[1:]...)"}]` |  | provider | audio player for the jukebox | mpv executable spawned per track, controlled over its IPC socket | core/playback/mpv/mpv.go:48, Dockerfile:190 |
| Last.fm | servizio o API | external |  |  | Last.fm web service receiving scrobbles and providing artist and album info. |  | `[{"at": "adapters/lastfm/client.go:232", "has": "c.hc.Do(req)"}]` | lastfm | piattaforma di integrazione | scrobbling and artist/album information | HTTPS REST calls to ws.audioscrobbler.com signed with the API key and secret; browser redirect to last.fm/api/auth for linking | adapters/lastfm/client.go:23, ui/src/personal/LastfmScrobbleToggle.jsx:110 |
| ListenBrainz | servizio o API | external |  |  | ListenBrainz service receiving listens and serving artist data. |  | `[{"at": "consts/consts.go:113", "has": "https://api.listenbrainz.org/1/"}]` | listenbrainz | piattaforma di integrazione | scrobbling and artist top songs | HTTPS REST calls to api.listenbrainz.org with the user's token | consts/consts.go:113, adapters/listenbrainz/agent.go:34 |
| Deezer API | servizio o API | external |  |  | Public Deezer API used by the default metadata agent. |  | `[{"at": "adapters/deezer/client.go:57", "has": "apiBaseURL+\"/search/artist\""}]` |  | piattaforma di integrazione | artist search, images, biography, related artists and top tracks | HTTPS GET calls to api.deezer.com and pipe.deezer.com | adapters/deezer/client.go:20, adapters/deezer/client.go:148 |
| Gravatar | servizio o API | external |  |  | Gravatar avatars shown for users when EnableGravatar is on. |  | `[{"at": "utils/gravatar/gravatar.go:9", "has": "https://www.gravatar.com/avatar"}]` | gravatar | provider | user avatar images | avatar URL built from the user's email hash | utils/gravatar/gravatar.go:9 |
| Navidrome insights service | servizio o API | external |  |  | insights.navidrome.org endpoint run by the Navidrome project. |  | `[{"at": "consts/consts.go:169", "has": "https://insights.navidrome.org/collect"}]` |  | provider | anonymous usage statistics collector | HTTPS POST of a JSON document | consts/consts.go:169 |
| Navidrome background images | servizio o API | external |  |  | Curated background image collection hosted on navidrome.org. |  | `[{"at": "server/backgrounds/handler.go:24", "has": "https://www.navidrome.org/images/index.yml"}]` |  | provider | login page background images | HTTPS GET of an image index and images from www.navidrome.org, cached and served at /backgrounds | server/backgrounds/handler.go:23, server/backgrounds/handler.go:24 |
| Google Analytics | servizio o API | external |  |  | Optional Google Analytics tracking of the web UI. |  | `[{"at": "ui/src/App.jsx:57", "has": "ReactGA.initialize(config.gaTrackingId)"}]` | google.analytics | provider | web UI analytics | react-ga in the browser when a gaTrackingId is configured | ui/src/App.jsx:1, ui/src/App.jsx:57 |
| Prometheus | servizio o API | external |  |  | Prometheus server scraping Navidrome's metrics. |  | `[{"at": "cmd/root.go:147", "has": "Prometheus metrics"}]` | prometheus | provider | metrics scraper | HTTP scrape of the metrics path, optionally with basic auth | cmd/root.go:147, conf/configuration.go:1066 |
| POEditor | servizio o API | external |  |  | POEditor project holding the UI translations. |  | `[{"at": ".github/workflows/update-translations.sh:15", "has": "https://poeditor.com/api/"}]` |  | piattaforma di integrazione | translation management | HTTPS API calls with a project id and API token from CI secrets | .github/workflows/update-translations.sh:15, .github/workflows/push-translations.sh:37 |
| Github Actions | servizio o API | external |  |  | CI that lints, tests, builds images and binaries, releases and syncs translations. |  | `[{"at": ".github/workflows/pipeline.yml:168", "has": "go test -shuffle=on -tags netgo,sqlite_fts5 -race"}]` | github.actions | provider | continuous integration and release | workflows in .github/workflows | .github/workflows/pipeline.yml:3 |
| Docker Hub | altro | external |  |  | Docker Hub repository receiving the navidrome images. |  | `[{"at": ".github/workflows/pipeline.yml:526", "has": "push-manifest-dockerhub:"}]` | docker-hub | provider | container image registry | multi-arch manifest pushed by CI | .github/workflows/pipeline.yml:526 |
| GitHub releases and container registry | servizio o API | external |  |  | GitHub releases and the GitHub Container Registry. |  | `[{"at": ".github/workflows/pipeline.yml:645", "has": "goreleaser/goreleaser-action@v7"}]` | github | provider | release binaries, packages and container images | GoReleaser upload and ghcr.io manifest push from CI | .github/workflows/pipeline.yml:490, .github/workflows/pipeline.yml:645 |
| Reverse proxy | gateway | external |  |  | Optional reverse proxy that authenticates users and forwards their name. |  | `[{"at": "server/auth.go:185", "has": "func UsernameFromExtAuthHeader(r *http.Request) string {"}]` |  | provider | authenticating proxy in front of Navidrome | sends the authenticated username in the ExtAuth.UserHeader HTTP header from a trusted IP | server/auth.go:185, conf/configuration.go:1063 |
| Listener | attore | external |  |  | Signed-in user who browses, plays, rates, shares and builds playlists. |  | `[{"at": "ui/src/audioplayer/Player.jsx:298", "has": "reportPlayback"}]` |  |  |  |  | ui/src/layout/Login.jsx:124 |
| Administrator | attore | external |  |  | Admin user who creates the first account, manages users, libraries and plugins, and starts scans. |  | `[{"at": "server/nativeapi/native_api.go:94", "has": "r.With(adminOnlyMiddleware).Group(func(r chi.Router) {"}]` |  |  |  |  | server/nativeapi/native_api.go:94 |
| Share recipient | attore | external |  |  | Anyone holding a share link, without an account. |  | `[{"at": "server/public/handle_shares.go:21", "has": "func (pub *Router) handleShares(w http.ResponseWriter, r *http.Request) {"}]` |  |  |  |  | server/public/handle_shares.go:21 |
| Maintainer | attore | external |  |  | Project maintainer pushing code and triggering workflows. |  | `[{"at": ".github/workflows/update-translations.yml:3", "has": "workflow_dispatch:"}]` |  |  |  |  | .github/workflows/update-translations.yml:3 |
| Browser | dispositivo | external |  |  | Web browser running the web UI, keeping the JWT and Subsonic token in localStorage. |  | `[{"at": "ui/src/authProvider.js:17", "has": "localStorage.setItem('token', authInfo.token)"}]` |  |  |  |  | ui/src/eventStream.js:12 |
| Subsonic client app | dispositivo | external |  |  | Third-party Subsonic/OpenSubsonic music client on phone or desktop. |  | `[{"at": "server/subsonic/middlewares.go:312", "has": "players.Register(ctx, playerIDFromCookie(r, userName), client, userAgent, ip)"}]` |  |  |  |  | server/subsonic/api.go:102 |
| Jellyfin client app | dispositivo | external |  |  | Jellyfin music client such as Finamp or Streamyfin. |  | `[{"at": "server/jellyfin/api.go:82", "has": "Finamp and Streamyfin"}]` |  |  |  |  | server/jellyfin/api.go:82 |

## 4. Flows

### Sign in to the web UI

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Listener, Login screen, Authentication endpoints, Users, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login screen | sign-in form submit |
| rotta | Authentication endpoints | POST /auth/login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser | session token and Subsonic credentials stored in localStorage |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | Login screen | username and password | attiva | ui/src/layout/Login.jsx:124 | <form onSubmit={handleSubmit} noValidate> |
| 2 | Login screen | Authentication endpoints | POST /auth/login with the credentials | chiama | ui/src/authProvider.js:30 | baseUrl('/auth/login') |
| 3 | Users | Authentication endpoints | user record with encrypted password | legge | server/auth.go:140 | userRepo.FindByUsernameWithPassword(ctx, userName) |
| 4 | Authentication endpoints | Login screen | JWT token, user info, Subsonic salt and token | trasferisce | server/auth.go:59 | auth.CreateToken(user) |
| 5 | Login screen | Browser | token, subsonic-salt and subsonic-token in localStorage | scrive | ui/src/authProvider.js:17 | localStorage.setItem('token', authInfo.token) |

### Create the first administrator

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Login screen, Authentication endpoints, Users, Navidrome server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authentication endpoints | POST /auth/createAdmin |
| avvio di un processo | Navidrome server | initial setup when the server starts |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Users | first admin account created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Login screen | new admin username and password | attiva | ui/src/layout/Login.jsx:256 | <form onSubmit={handleSubmit} noValidate> |
| 2 | Login screen | Authentication endpoints | POST /auth/createAdmin | chiama | ui/src/authProvider.js:32 | baseUrl('/auth/createAdmin') |
| 3 | Authentication endpoints | Users | first admin user, only when no user exists | scrive | core/auth/first_admin.go:39 | tx.User().Put(ctx, &u) |
| 4 | Navidrome server | Authentication endpoints | initial setup at start, with ND_DEVAUTOCREATEADMINPASSWORD when set | attiva | server/initial_setup.go:19 | func initialSetup(ctx context.Context, ds model.DataStore) error { |
| 5 | Authentication endpoints | Users | development admin user | scrive | server/initial_setup.go:56 | users.Put(ctx, &initialUser) |

### Sign in through a reverse proxy header

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, tecnico |
| nodes | Reverse proxy, Authentication endpoints, Users |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authentication endpoints | any request carrying the configured user header from a trusted IP |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Users | user auto-created when missing |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reverse proxy | Authentication endpoints | authenticated username in the ExtAuth user header | chiama | server/auth.go:185 | func UsernameFromExtAuthHeader(r *http.Request) string { |
| 2 | Users | Authentication endpoints | existing user for the header name | legge | server/auth.go:375 | userRepo.FindByUsernameWithPassword(ctx, username) |
| 3 | Authentication endpoints | Users | user created on first header login | scrive | server/auth.go:390 | userRepo.Put(ctx, &newUser) |

### Authenticate a Subsonic client

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, tecnico |
| nodes | Subsonic client app, Subsonic API, Users, Players |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Subsonic API | any protected /rest/* request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Players | client player row created or refreshed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Subsonic client app | Subsonic API | u plus t/s token-salt, p password or apiKey query parameters | chiama | server/subsonic/api.go:102 | r.Use(authenticate(api.ds)) |
| 2 | Users | Subsonic API | user with decrypted password to check the token | legge | server/subsonic/middlewares.go:160 | ds.User().FindByUsernameWithPassword(ctx, username) |
| 3 | Subsonic API | Players | player registered for the user, client name and IP | scrive | server/subsonic/middlewares.go:312 | players.Register(ctx, playerIDFromCookie(r, userName), client, userAgent, ip) |

### Sign in a Jellyfin client

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Jellyfin client app, Jellyfin-compatible API, Users |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Jellyfin-compatible API | POST /jellyfin/users/authenticatebyname |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Jellyfin client app | client signed in with an access token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Jellyfin client app | Jellyfin-compatible API | POST /users/authenticatebyname with username and password | chiama | server/jellyfin/api.go:78 | login.Post("/users/authenticatebyname", api.authenticateByName) |
| 2 | Users | Jellyfin-compatible API | user record with password | legge | server/jellyfin/auth.go:27 | api.ds.User().FindByUsernameWithPassword(ctx, body.Username) |
| 3 | Jellyfin-compatible API | Jellyfin client app | Jellyfin access token (signed API token) | trasferisce | server/jellyfin/auth.go:44 | auth.CreateAPIToken(usr, auth.AudienceJellyfin) |

### Scan the music library on demand

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Administrator, Activity panel, Subsonic API, Library scanner, Music folder, Media files, Albums, Artists, Folders, Server properties |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Activity panel | quick scan or full scan button |
| rotta | Subsonic API | GET /rest/startScan (admin only) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Media files | library tables reflect the files on disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Activity panel | quick or full scan request | attiva | ui/src/layout/ActivityPanel.jsx:100 | subsonic.startScan({ fullScan: full }) |
| 2 | Activity panel | Subsonic API | GET /rest/startScan | chiama | ui/src/subsonic/index.js:69 | url('startScan', null, options) |
| 3 | Subsonic API | Library scanner | full-scan flag and optional target folders | chiama | server/subsonic/library_scanning.go:91 | api.scanner.ScanAll(ctx, fullScan) |
| 4 | Music folder | Library scanner | directory entries and audio files | legge | scanner/walk_dir_tree.go:197 | dir.ReadDir(-1) |
| 5 | Library scanner | Folders | scanned folder rows | scrive | scanner/phase_1_folders.go:393 | folderRepo.Put(ctx, folder) |
| 6 | Library scanner | Artists | artists from tags | scrive | scanner/phase_1_folders.go:406 | artistRepo.Put(ctx, &entry.artists[i] |
| 7 | Library scanner | Media files | tracks with tags read by TagLib | scrive | scanner/phase_1_folders.go:433 | mfRepo.Put(ctx, &entry.tracks[i]) |
| 8 | Library scanner | Albums | refreshed albums | scrive | scanner/phase_3_refresh_albums.go:106 | tx.Album().Put(ctx, album) |
| 9 | Library scanner | Server properties | last scan type, start time and error | scrive | scanner/scanner.go:126 | s.ds.Property().Put(ctx, consts.LastScanTypeKey, scanType) |

### Rescan the library on schedule or on file changes

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo, dati |
| nodes | Scheduler, Periodic library scan, Library scanner, Music folder, Media files, Playlist service, Playlists |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Periodic library scan | Scanner.Schedule cron expression |
| evento del sistema operativo | Library scanner | file system change in a watched library folder |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Playlists | library playlists imported or refreshed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Scheduler | Periodic library scan | Scanner.Schedule cron tick | attiva | cmd/root.go:180 | schedulerInstance.Add(schedule, func() { |
| 2 | Periodic library scan | Library scanner | quick scan of all libraries | chiama | cmd/root.go:181 | s.ScanAll(ctx, false) |
| 3 | Music folder | Library scanner | changed folders seen by the folder watcher | attiva | scanner/watcher.go:105 | w.scanner.ScanFolders(ctx, false, targetSlice) |
| 4 | Library scanner | Media files | new and changed tracks | scrive | scanner/phase_1_folders.go:433 | mfRepo.Put(ctx, &entry.tracks[i]) |
| 5 | Library scanner | Playlist service | playlist files found in the library | chiama | scanner/phase_4_playlists.go:142 | p.pls.ImportFromFolder(p.ctx, folder, f.Name()) |
| 6 | Playlist service | Playlists | imported playlist | scrive | core/playlists/import.go:258 | s.ds.Playlist().Put(ctx, newPls) |

### Stream a song in the web player

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Listener, Audio player, Subsonic API, Media files, Media streamer and transcoder, Music folder, FFmpeg, Cache folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Audio player | play button on a song, album or playlist |
| rotta | Subsonic API | GET /rest/stream |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Audio player | track plays in the browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | Audio player | track chosen to play | attiva | ui/src/reducers/playerReducer.js:41 | subsonic.streamUrl(trackId) |
| 2 | Audio player | Subsonic API | GET /rest/stream?id with format and bitrate | chiama | ui/src/subsonic/index.js:149 | url('stream', id, { |
| 3 | Media files | Subsonic API | track path and audio properties | legge | server/subsonic/stream.go:30 | api.ds.MediaFile().Get(ctx, id) |
| 4 | Subsonic API | Media streamer and transcoder | media file and stream request | chiama | server/subsonic/stream.go:36 | api.streamer.NewStream(ctx, mf, streamReq) |
| 5 | Music folder | Media streamer and transcoder | original audio file | legge | core/stream/media_streamer.go:91 | os.Open(filePath) |
| 6 | Media streamer and transcoder | FFmpeg | transcode command for the target format and bitrate | chiama | core/ffmpeg/ffmpeg.go:160 | exec.CommandContext(ctx, args[0], args[1:]...) |
| 7 | Media streamer and transcoder | Cache folder | transcoded output | scrive | core/stream/media_streamer.go:112 | ms.cache.Get(ctx, job) |
| 8 | Subsonic API | Audio player | audio bytes with range support | trasferisce | server/subsonic/stream.go:51 | stream.Serve(ctx, w, r) |

### Record plays and scrobble them

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, dati |
| nodes | Audio player, Subsonic API, Play tracker and scrobbler, Annotations, Scrobble buffer, User properties, External service adapters, Last.fm, ListenBrainz |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Subsonic API | GET /rest/reportPlayback and /rest/scrobble |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Annotations | play counts updated |
| external message | Last.fm | scrobble delivered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Audio player | Subsonic API | reportPlayback with media id, position and state | chiama | ui/src/subsonic/index.js:45 | url('reportPlayback', null, { mediaId |
| 2 | Subsonic API | Play tracker and scrobbler | playback report | chiama | server/subsonic/media_annotation.go:239 | api.scrobbler.ReportPlayback(ctx, scrobbler.ReportPlaybackParams{ |
| 3 | Play tracker and scrobbler | Annotations | play count and last played date | scrive | core/scrobbler/play_tracker.go:514 | tx.MediaFile().IncPlayCount(ctx, track.ID, timestamp) |
| 4 | Play tracker and scrobbler | Scrobble buffer | pending scrobble per service | scrive | core/scrobbler/buffered_scrobbler.go:100 | b.ds.ScrobbleBuffer().Enqueue(ctx, b.service, userId, s.ID, s.TimeStamp) |
| 5 | Scrobble buffer | Play tracker and scrobbler | buffered scrobbles to deliver | legge | core/scrobbler/buffered_scrobbler.go:158 | buffer.UserIDs(ctx, b.service) |
| 6 | Play tracker and scrobbler | External service adapters | scrobble with track and timestamp | chiama | core/scrobbler/buffered_scrobbler.go:200 | s.Scrobble(ctx, entry.UserID, Scrobble{ |
| 7 | User properties | External service adapters | Last.fm session key or ListenBrainz token | legge | adapters/lastfm/agent.go:408 | l.sessionKeys.Get(ctx, userId) |
| 8 | External service adapters | Last.fm | track.scrobble signed request | chiama | adapters/lastfm/client.go:232 | c.hc.Do(req) |
| 9 | External service adapters | ListenBrainz | submit-listens request | chiama | adapters/listenbrainz/client.go:181 | c.hc.Do(req) |

### Link a Last.fm account

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Listener, Personal settings screen, Last.fm link endpoints, Last.fm, User properties |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Personal settings screen | Last.fm scrobbling toggle |
| rotta | Last.fm link endpoints | GET /api/lastfm/link/callback |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User properties | session key stored for the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | Personal settings screen | Last.fm scrobbling toggle switched on | attiva | ui/src/personal/LastfmScrobbleToggle.jsx:138 | id={'lastfm'} |
| 2 | Personal settings screen | Last.fm link endpoints | GET /api/lastfm/link for a link token | chiama | ui/src/dataProvider/wrapperDataProvider.js:259 | getLastfmLink: () => fetchData(`${REST_URL}/lastfm/link`) |
| 3 | Personal settings screen | Last.fm | browser tab to the Last.fm auth page with the callback URL | trasferisce | ui/src/personal/LastfmScrobbleToggle.jsx:110 | https://www.last.fm/api/auth/ |
| 4 | Last.fm | Last.fm link endpoints | callback with the authorization token | chiama | adapters/lastfm/auth_router.go:61 | r.Get("/link/callback", s.callback) |
| 5 | Last.fm link endpoints | Last.fm | auth.getSession with the token | chiama | adapters/lastfm/auth_router.go:133 | s.client.getSession(ctx, token) |
| 6 | Last.fm link endpoints | User properties | Last.fm session key | scrive | adapters/lastfm/auth_router.go:139 | s.sessionKeys.Put(ctx, uid, sessionKey) |

### Link a ListenBrainz account

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Listener, Personal settings screen, ListenBrainz link endpoints, ListenBrainz, User properties |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Personal settings screen | save button of the ListenBrainz token dialog |
| rotta | ListenBrainz link endpoints | PUT /api/listenbrainz/link |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User properties | token stored for the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | Personal settings screen | ListenBrainz user token | attiva | ui/src/dialogs/ListenBrainzTokenDialog.jsx:128 | data-testid="listenbrainz-token-save" |
| 2 | Personal settings screen | ListenBrainz link endpoints | PUT /api/listenbrainz/link with the token | chiama | ui/src/dataProvider/wrapperDataProvider.js:264 | fetchData(`${REST_URL}/listenbrainz/link`, { |
| 3 | ListenBrainz link endpoints | ListenBrainz | validate-token request | chiama | adapters/listenbrainz/auth_router.go:91 | s.client.validateToken(r.Context(), payload.Token) |
| 4 | ListenBrainz link endpoints | User properties | ListenBrainz token | scrive | adapters/listenbrainz/auth_router.go:102 | s.sessionKeys.Put(r.Context(), u.ID, payload.Token) |

### Fetch artist information from external agents

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, dati |
| nodes | Library browsing screens, Subsonic API, Metadata agents, External service adapters, Last.fm, Deezer API, Artists |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Library browsing screens | artist page opened |
| rotta | Subsonic API | GET /rest/getArtistInfo and getArtistInfo2 |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Artists | external info cached on the artist |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Library browsing screens | Subsonic API | GET /rest/getArtistInfo | chiama | ui/src/subsonic/index.js:119 | url('getArtistInfo', id) |
| 2 | Subsonic API | Metadata agents | artist id, similar count | chiama | server/subsonic/browsing.go:293 | api.provider.UpdateArtistInfo(ctx, id, count, includeNotPresent) |
| 3 | Metadata agents | External service adapters | artist name and MBID lookups | chiama | core/external/provider.go:254 | e.ag.GetArtistMBID(ctx, artist.ID, artistName) |
| 4 | External service adapters | Last.fm | artist.getInfo request | chiama | adapters/lastfm/agent.go:316 | l.client.artistGetInfo(ctx, name, lang) |
| 5 | External service adapters | Deezer API | artist search | chiama | adapters/deezer/deezer.go:93 | s.client.searchArtists(ctx, name, deezerArtistSearchLimit) |
| 6 | Metadata agents | Artists | biography, images and similar artists | scrive | core/external/provider.go:283 | e.ds.Artist().UpdateExternalInfo(ctx, &artist.Artist) |

### Serve cover art

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Library browsing screens, Subsonic API, Artwork service, Cache folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Subsonic API | GET /rest/getCoverArt |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Library browsing screens | cover image displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Library browsing screens | Subsonic API | GET /rest/getCoverArt for an album id and size | chiama | ui/src/subsonic/index.js:96 | url('getCoverArt', 'al-' |
| 2 | Subsonic API | Artwork service | artwork id, size, square flag | chiama | server/subsonic/media_retrieval.go:74 | api.artwork.GetOrPlaceholder(ctx, id, size, square) |
| 3 | Artwork service | Cache folder | resized image | scrive | core/artwork/artwork.go:155 | s.cache.Get(ctx, &resizedItem{ |

### Manage playlists and import M3U files

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Listener, Playlist screens, Native REST API, Playlist service, Playlists |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Playlist screens | add to playlist dialog |
| rotta | Native REST API | POST /api/playlist and POST /api/playlist/{playlistId}/tracks |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Playlists | playlist created or updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | Playlist screens | tracks to add to a new or existing playlist | attiva | ui/src/dialogs/AddToPlaylistDialog.jsx:53 | .create('playlist', { |
| 2 | Playlist screens | Native REST API | POST /api/playlist/{id}/tracks with track ids | chiama | ui/src/dataProvider/wrapperDataProvider.js:223 | fetchData(`${REST_URL}/playlist/${playlistId}/tracks`, { |
| 3 | Native REST API | Playlist service | uploaded M3U body when the content type is not JSON | chiama | server/nativeapi/native_api.go:135 | createPlaylistFromM3U(api.playlists)(w, r) |
| 4 | Native REST API | Playlist service | track ids to append, from POST /api/playlist/{id}/tracks | chiama | server/nativeapi/playlists.go:183 | pls.AddTracks(ctx, playlistId, payload.Ids) |
| 5 | Playlist service | Playlists | playlist parsed from the M3U | scrive | core/playlists/import.go:159 | s.ds.Playlist().Put(ctx, pls) |
| 6 | Playlist service | Playlists | playlist with added tracks | scrive | core/playlists/playlists.go:302 | s.ds.Playlist().Tracks(ctx, playlistID, false).Add(ctx, ids) |

### Share music through a public link

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Listener, Shares screen, Native REST API, Share service, Shares, Share recipient, Public share endpoints, Media streamer and transcoder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shares screen | share dialog save |
| rotta | Public share endpoints | GET /share/{id}, /share/s/{id} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Shares | share link created |
| shown value | Share recipient | public player page plays the shared music |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | Shares screen | share of selected albums, playlist or songs with options | attiva | ui/src/dialogs/ShareDialog.jsx:82 | createShare() |
| 2 | Shares screen | Native REST API | POST /api/share | chiama | ui/src/dialogs/ShareDialog.jsx:43 | useCreate( |
| 3 | Native REST API | Share service | share record | chiama | server/nativeapi/native_api.go:82 | rx(r, "/share", api.share.Repository(), true) |
| 4 | Share service | Shares | share with resource ids, expiry and format | scrive | core/share.go:115 | r.ShareRepository.Save(ctx, s) |
| 5 | Share recipient | Public share endpoints | GET /share/{id} and stream requests | chiama | server/public/public.go:54 | r.HandleFunc("/{id}", pub.handleShares) |
| 6 | Shares | Public share endpoints | share and its tracks | legge | server/public/handle_shares.go:36 | pub.share.Load(r.Context(), id) |
| 7 | Public share endpoints | Media streamer and transcoder | shared track stream request | chiama | server/public/handle_streams.go:64 | pub.streamer.NewStream(ctx, mf, streamReq) |

### Play music on a Jellyfin client

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Jellyfin client app, Jellyfin-compatible API, Media streamer and transcoder, Music folder, Play tracker and scrobbler, Annotations |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Jellyfin-compatible API | GET /jellyfin/audio/{itemId}/stream |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Jellyfin client app | track plays on the client |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Jellyfin client app | Jellyfin-compatible API | GET /audio/{itemId}/stream | chiama | server/jellyfin/api.go:183 | r.Get("/audio/{itemId}/stream", api.streamAudio) |
| 2 | Jellyfin-compatible API | Media streamer and transcoder | media file and stream request | chiama | server/jellyfin/stream.go:188 | api.streamer.NewStream(ctx, mf, streamReq) |
| 3 | Music folder | Media streamer and transcoder | original audio file | legge | core/stream/media_streamer.go:91 | os.Open(filePath) |
| 4 | Jellyfin client app | Jellyfin-compatible API | POST /sessions/playing start, progress and stop reports | chiama | server/jellyfin/api.go:202 | r.Post("/sessions/playing", api.reportPlaybackStart) |
| 5 | Jellyfin-compatible API | Play tracker and scrobbler | playback report | chiama | server/jellyfin/sessions.go:73 | api.scrobbler.ReportPlayback(ctx, scrobbler.ReportPlaybackParams{ |
| 6 | Play tracker and scrobbler | Annotations | play recorded when the track is played long enough | scrive | core/scrobbler/play_tracker.go:381 | p.incPlay(ctx, mf, now) |

### Control the server-side jukebox

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Subsonic client app, Subsonic API, Jukebox playback, mpv |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Subsonic API | /rest/jukeboxControl (only when Jukebox.Enabled) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | mpv | audio played on the server's sound device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Subsonic client app | Subsonic API | jukeboxControl action (get, set, start, stop, skip...) | chiama | server/subsonic/api.go:223 | h(r, "jukeboxControl", api.JukeboxControl) |
| 2 | Subsonic API | Jukebox playback | user's playback device and action | chiama | server/subsonic/jukebox.go:47 | api.playback.GetDeviceForUser(user.UserName) |
| 3 | Jukebox playback | mpv | mpv process for the current track | chiama | core/playback/mpv/mpv.go:48 | exec.CommandContext(ctx, j.args[0], j.args[1:]...) |

### Rescan and load plugins

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale, tecnico |
| nodes | Administrator, Administration screens, Native REST API, Plugin manager, Plugins folder, Plugin registry, Cache folder, Navidrome server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administration screens | rescan button of the plugin list |
| avvio di un processo | Navidrome server | server start |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Plugin registry | plugins discovered, updated or removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Administration screens | rescan request | attiva | ui/src/plugin/PluginList.jsx:107 | label="resources.plugin.actions.rescan" |
| 2 | Administration screens | Native REST API | POST /api/plugin/rescan | chiama | ui/src/dataProvider/wrapperDataProvider.js:271 | plugin/rescan |
| 3 | Native REST API | Plugin manager | rescan of the plugins folder | chiama | server/nativeapi/plugin.go:35 | api.pluginManager.RescanPlugins(ctx) |
| 4 | Navidrome server | Plugin manager | start when Plugins.Enabled is set | attiva | cmd/root.go:447 | manager.Start(ctx) |
| 5 | Plugins folder | Plugin manager | .ndp packages | legge | plugins/manager_sync.go:150 | os.ReadDir(folder) |
| 6 | Plugin manager | Plugin registry | plugin manifest, state and errors | scrive | plugins/manager.go:367 | repo.Put(adminCtx, plugin) |
| 7 | Plugin manager | Cache folder | compiled WebAssembly cache | scrive | plugins/manager.go:176 | wazero.NewCompilationCacheWithDir(cacheDir) |

### Manage user accounts

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Administration screens, Native REST API, Users |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Native REST API | POST /api/user, PUT /api/user/{id}, DELETE /api/user/{id} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Users | user created, changed or deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Administration screens | new or edited user | attiva | ui/src/App.jsx:140 | <Resource name="user" {...user} |
| 2 | Administration screens | Native REST API | POST/PUT/DELETE /api/user through the react-admin data provider | chiama | ui/src/dataProvider/wrapperDataProvider.js:5 | jsonServerProvider(REST_URL, httpClient) |
| 3 | Native REST API | Users | user record with encrypted password | scrive | server/nativeapi/native_api.go:71 | rx(r, "/user", api.users.Repository(), true) |

### Maintain the database on schedule

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Scheduler, Periodic database backup, Database, Backup folder, Database analyzer, Artwork housekeeping, Artwork service, Artwork records |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Periodic database backup | Backup.Schedule |
| orario | Database analyzer | @every 30m |
| orario | Artwork housekeeping | @every 1h and @daily |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Backup folder | new backup file, old ones pruned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Scheduler | Periodic database backup | Backup.Schedule cron tick | attiva | cmd/root.go:282 | schedulerInstance.Add(schedule, func() { |
| 2 | Database | Periodic database backup | live database pages | legge | db/backup.go:148 | copyDatabase(ctx, backupDb, Db()) |
| 3 | Periodic database backup | Backup folder | timestamped database copy | scrive | db/backup.go:142 | openBackupFile(destPath) |
| 4 | Periodic database backup | Backup folder | removal of backups beyond Backup.Count | scrive | cmd/root.go:292 | db.Prune(ctx) |
| 5 | Scheduler | Database analyzer | 30-minute tick | attiva | cmd/root.go:314 | schedulerInstance.Add(consts.DBAnalyzeCheckSchedule, func() { |
| 6 | Database analyzer | Database | optimize statistics when needed | chiama | cmd/root.go:321 | db.OptimizeIfNeeded(ctx) |
| 7 | Scheduler | Artwork housekeeping | hourly and daily ticks | attiva | cmd/root.go:415 | schedulerInstance.Add(consts.ArtworkEnqueueMissingSchedule, func() { |
| 8 | Artwork housekeeping | Artwork service | requeue entities without artwork, prune store | chiama | cmd/root.go:416 | worker.EnqueueMissingAll |
| 9 | Artwork service | Artwork records | artwork queue entries | scrive | core/artwork/housekeeping.go:99 | queue.EnqueueAllMissing(ctx, kind, model.ArtworkPriorityRecheck) |

### Send anonymous usage insights

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, dati |
| nodes | Navidrome server, Insights collector, Media files, Navidrome insights service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Navidrome server | server start with the insights collector enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Navidrome insights service | usage report received |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Navidrome server | Insights collector | start after DevInsightsInitialDelay when EnableInsightsCollector is on | attiva | cmd/root.go:353 | ic.Run(ctx) |
| 2 | Media files | Insights collector | library counts | legge | core/metrics/insights.go:322 | c.ds.MediaFile().CountAll(ctx) |
| 3 | Insights collector | Navidrome insights service | anonymous JSON usage report | chiama | core/metrics/insights.go:112 | http.MethodPost, consts.InsightsEndpoint |

### Expose Prometheus metrics

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Subsonic API, Prometheus metrics exporter, Prometheus |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Prometheus metrics exporter | GET Prometheus.MetricsPath (default /metrics) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Prometheus | metrics collected |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Subsonic API | Prometheus metrics exporter | per-endpoint request duration and status | chiama | server/subsonic/api.go:91 | r.Use(recordStats(api.metrics)) |
| 2 | Prometheus | Prometheus metrics exporter | scrape of the metrics path | chiama | cmd/root.go:147 | a.MountRouter("Prometheus metrics", conf.Server().Prometheus.MetricsPath, p.GetHandler()) |

### Push live server events to the web UI

| field | value |
| --- | --- |
| area | comunicazioni |
| types | tecnico |
| nodes | Activity panel, Server-sent events broker, Library scanner, Play tracker and scrobbler |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Server-sent events broker | GET /api/events |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Activity panel | live scan progress and now-playing count |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Activity panel | Server-sent events broker | EventSource connection to /api/events | chiama | ui/src/eventStream.js:8 | baseUrl(`${REST_URL}/events`) |
| 2 | Library scanner | Server-sent events broker | scan status | chiama | scanner/controller.go:389 | s.broker.SendBroadcastMessage(ctx, status) |
| 3 | Play tracker and scrobbler | Server-sent events broker | now-playing count | chiama | core/scrobbler/play_tracker.go:433 | p.broker.SendBroadcastMessage(ctx, &events.NowPlayingCount{Count: p.playMap.Len()}) |
| 4 | Server-sent events broker | Activity panel | text/event-stream messages | trasferisce | server/events/sse.go:147 | text/event-stream |

### Test and lint in continuous integration

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Navidrome server, Web UI, Plugin manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push or pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Github Actions | check results on the commit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | push or pull request | attiva | .github/workflows/pipeline.yml:3 | push: |
| 2 | Github Actions | Navidrome server | go test -race over all packages except plugins | chiama | .github/workflows/pipeline.yml:168 | go test -shuffle=on -tags netgo,sqlite_fts5 -race |
| 3 | Github Actions | Plugin manager | ginkgo plugin suite with test WebAssembly plugins | chiama | .github/workflows/pipeline.yml:206 | go tool ginkgo -p -race -tags netgo,sqlite_fts5 |
| 4 | Github Actions | Web UI | prettier, eslint, vitest and vite build | chiama | .github/workflows/pipeline.yml:355 | npm test |

### Publish container images and releases

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Web UI, Navidrome server, Docker Hub, GitHub releases and container registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to master or a version tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Docker Hub | new image published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Web UI | npm build of the UI bundle in the Dockerfile ui stage | usa | Dockerfile:39 | RUN npm run build -- --outDir=/build |
| 2 | Github Actions | Navidrome server | cross-compiled binaries from the Dockerfile binary target | usa | .github/workflows/pipeline.yml:424 | uses: docker/build-push-action@v7 |
| 3 | Github Actions | GitHub releases and container registry | ghcr.io multi-arch manifest | trasferisce | .github/workflows/pipeline.yml:490 | push-manifest-ghcr: |
| 4 | Github Actions | Docker Hub | Docker Hub multi-arch manifest | trasferisce | .github/workflows/pipeline.yml:526 | push-manifest-dockerhub: |
| 5 | Github Actions | GitHub releases and container registry | GoReleaser archives and packages | trasferisce | .github/workflows/pipeline.yml:645 | goreleaser/goreleaser-action@v7 |

### Sync UI translations with POEditor

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, POEditor, UI translations |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | cron 0 10 * * * of update-translations.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | UI translations | translation files updated through a pull request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | manual dispatch or daily schedule | attiva | .github/workflows/update-translations.yml:3 | workflow_dispatch: |
| 2 | Github Actions | POEditor | export request per language | chiama | .github/workflows/update-translations.sh:15 | curl -s -X POST https://poeditor.com/api/ |
| 3 | POEditor | Github Actions | exported translation JSON | trasferisce | .github/workflows/update-translations.sh:25 | curl -sSL "$url" > poeditor.json |
| 4 | Github Actions | UI translations | changed language files, opened as a pull request | scrive | .github/workflows/update-translations.sh:33 | mv poeditor.json "$filename" |
| 5 | UI translations | POEditor | changed English source terms pushed on merge | trasferisce | .github/workflows/push-translations.sh:71 | https://api.poeditor.com/v2/languages/update |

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
| go-module | . | go.mod |
| npm-package | ui | ui/package.json |
| go-module | plugins/cmd/ndpgen | plugins/cmd/ndpgen/go.mod |
| go-module | plugins/pdk/go | plugins/pdk/go/go.mod |
| go-module | tools/ctxvariant | tools/ctxvariant/go.mod |
| go-module | tools/sqltext | tools/sqltext/go.mod |
| go-module | plugins/examples/crypto-ticker | plugins/examples/crypto-ticker/go.mod |
| go-module | plugins/examples/minimal | plugins/examples/minimal/go.mod |
| go-module | plugins/examples/wikimedia | plugins/examples/wikimedia/go.mod |
| cargo-crate | plugins/examples/discord-rich-presence-rs | plugins/examples/discord-rich-presence-rs/Cargo.toml |
| cargo-crate | plugins/examples/library-inspector-rs | plugins/examples/library-inspector-rs/Cargo.toml |
| cargo-crate | plugins/examples/webhook-rs | plugins/examples/webhook-rs/Cargo.toml |
| make-target | plugins/examples/coverartarchive-py | plugins/examples/coverartarchive-py/Makefile |
| make-target | plugins/examples/nowplaying-py | plugins/examples/nowplaying-py/Makefile |
| cargo-crate | plugins/pdk/rust/nd-pdk | plugins/pdk/rust/nd-pdk/Cargo.toml |
| cargo-crate | plugins/pdk/rust/nd-pdk-host | plugins/pdk/rust/nd-pdk-host/Cargo.toml |
| cargo-crate | plugins/pdk/rust/nd-pdk-types | plugins/pdk/rust/nd-pdk-types/Cargo.toml |
| cargo-crate | plugins/pdk/rust/nd-pdk-capabilities | plugins/pdk/rust/nd-pdk-capabilities/Cargo.toml |
| cargo-crate | plugins/testdata/test-streams-rs | plugins/testdata/test-streams-rs/Cargo.toml |
| go-module | plugins/testdata/partial-metadata-agent | plugins/testdata/partial-metadata-agent/go.mod |
| go-module | plugins/testdata/test-artwork | plugins/testdata/test-artwork/go.mod |
| go-module | plugins/testdata/test-cache-plugin | plugins/testdata/test-cache-plugin/go.mod |
| go-module | plugins/testdata/test-config | plugins/testdata/test-config/go.mod |
| go-module | plugins/testdata/test-kvstore | plugins/testdata/test-kvstore/go.mod |
| go-module | plugins/testdata/test-library | plugins/testdata/test-library/go.mod |
| go-module | plugins/testdata/test-lyrics | plugins/testdata/test-lyrics/go.mod |
| go-module | plugins/testdata/test-matcher | plugins/testdata/test-matcher/go.mod |
| go-module | plugins/testdata/test-metadata-agent | plugins/testdata/test-metadata-agent/go.mod |
| go-module | plugins/testdata/test-scheduler | plugins/testdata/test-scheduler/go.mod |
| go-module | plugins/testdata/test-scrobble-retriever | plugins/testdata/test-scrobble-retriever/go.mod |
| go-module | plugins/testdata/test-scrobbler | plugins/testdata/test-scrobbler/go.mod |
| go-module | plugins/testdata/test-sonic-similarity | plugins/testdata/test-sonic-similarity/go.mod |
| go-module | plugins/testdata/test-storage-plugin | plugins/testdata/test-storage-plugin/go.mod |
| go-module | plugins/testdata/test-streams | plugins/testdata/test-streams/go.mod |
| go-module | plugins/testdata/test-subsonicapi-plugin | plugins/testdata/test-subsonicapi-plugin/go.mod |
| go-module | plugins/testdata/test-taskqueue | plugins/testdata/test-taskqueue/go.mod |
| go-module | plugins/testdata/test-users | plugins/testdata/test-users/go.mod |
| go-module | plugins/testdata/test-websocket | plugins/testdata/test-websocket/go.mod |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/navidrome/navidrome | service | . | go | go.mod | go.sum | go, sql, shell, javascript | `[{"tool": "go", "version": "1.27", "declared_in": "go.mod"}, {"tool": "go", "version": "1.27", "declared_in": "Dockerfile"}, {"tool": "go", "version": "1.27", "declared_in": ".devcontainer/devcontainer.json"}]` | go-chi, viper, goose, go-sqlite3, extism, wazero, go-taglib, google-wire, ginkgo, gomega, prometheus-client, jwtauth, oapi-codegen, reflex | `{"command": "go tool reflex -d none -c reflex.conf", "declared_in": "Makefile", "port": 4633}` | `{"command": "go test -tags netgo,sqlite_fts5 ./...", "declared_in": "Makefile"}` | yes | Navidrome server: one Go binary with the native REST API, the Subsonic/OpenSubsonic and Jellyfin-compatible APIs, the library scanner, the SQLite store and the WebAssembly plugin host, which also serves the embedded web UI build. |
| ui | web | ui | npm | ui/package.json | ui/package-lock.json | javascript, typescript, css, html | `[{"tool": "node", "version": "v24", "declared_in": ".nvmrc"}, {"tool": "node", "version": "24", "declared_in": ".github/workflows/pipeline.yml"}]` | react, react-admin, material-ui, redux, vite, vite-plugin-pwa, vitest, testing-library, eslint, prettier, react-ga | `{"command": "npm start", "declared_in": "Procfile.dev", "port": 4533}` | `{"command": "npm test", "declared_in": "ui/package.json"}` | yes | Web interface of Navidrome, a React-Admin single-page app built with Vite. |
| github.com/navidrome/navidrome/plugins/cmd/ndpgen | cli | plugins/cmd/ndpgen | go | plugins/cmd/ndpgen/go.mod | plugins/cmd/ndpgen/go.sum | go | `[{"tool": "go", "version": "1.25.0", "declared_in": "plugins/cmd/ndpgen/go.mod"}]` | ginkgo |  | `{"command": "go test -shuffle=on -v", "declared_in": ".github/workflows/pipeline.yml"}` | yes | Code generator of the plugin development kit: reads annotated Go interfaces and writes the host and capability wrappers for Go and Rust plugins. |
| github.com/navidrome/navidrome/plugins/pdk/go | library | plugins/pdk/go | go | plugins/pdk/go/go.mod | plugins/pdk/go/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/pdk/go/go.mod"}]` | extism-go-pdk |  |  | no | Generated Go plugin development kit: host function wrappers and capability interfaces for building Navidrome plugins. |
| github.com/navidrome/navidrome/tools/ctxvariant | plugin | tools/ctxvariant | go | tools/ctxvariant/go.mod | tools/ctxvariant/go.sum | go | `[{"tool": "go", "version": "1.26.0", "declared_in": "tools/ctxvariant/go.mod"}]` | golangci-lint-plugin |  | `{"command": "go test ./...", "declared_in": ".github/workflows/pipeline.yml"}` | no | Analyzer for the custom golangci-lint that reports calls to a function whose context-taking variant exists. |
| github.com/navidrome/navidrome/tools/sqltext | plugin | tools/sqltext | go | tools/sqltext/go.mod | tools/sqltext/go.sum | go | `[{"tool": "go", "version": "1.26.0", "declared_in": "tools/sqltext/go.mod"}]` | golangci-lint-plugin |  | `{"command": "go test ./...", "declared_in": ".github/workflows/pipeline.yml"}` | no | Analyzer for the custom golangci-lint that reports runtime strings turned into SQL text. |
| crypto-ticker | plugin | plugins/examples/crypto-ticker | go | plugins/examples/crypto-ticker/go.mod | plugins/examples/crypto-ticker/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/examples/crypto-ticker/go.mod"}]` | navidrome-pdk |  |  | no | Example Go plugin: a real-time cryptocurrency price ticker on the Coinbase WebSocket API. |
| minimal-plugin | plugin | plugins/examples/minimal | go | plugins/examples/minimal/go.mod | plugins/examples/minimal/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/examples/minimal/go.mod"}]` | navidrome-pdk |  |  | no | Minimal example Go plugin. |
| wikimedia-plugin | plugin | plugins/examples/wikimedia | go | plugins/examples/wikimedia/go.mod | plugins/examples/wikimedia/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/examples/wikimedia/go.mod"}]` | navidrome-pdk |  |  | no | Example Go plugin that fetches artist metadata from Wikidata, DBpedia and Wikipedia. |
| discord-rich-presence-rs | plugin | plugins/examples/discord-rich-presence-rs | cargo | plugins/examples/discord-rich-presence-rs/Cargo.toml |  | rust | `[{"tool": "rust", "version": "edition 2021", "declared_in": "plugins/examples/discord-rich-presence-rs/Cargo.toml"}]` | nd-pdk |  |  | no | Example Rust plugin: Discord Rich Presence integration. |
| library-inspector-rs | plugin | plugins/examples/library-inspector-rs | cargo | plugins/examples/library-inspector-rs/Cargo.toml |  | rust | `[{"tool": "rust", "version": "edition 2021", "declared_in": "plugins/examples/library-inspector-rs/Cargo.toml"}]` | nd-pdk |  |  | no | Example Rust plugin that periodically logs library details and finds the largest files. |
| webhook-rs | plugin | plugins/examples/webhook-rs | cargo | plugins/examples/webhook-rs/Cargo.toml |  | rust | `[{"tool": "rust", "version": "edition 2021", "declared_in": "plugins/examples/webhook-rs/Cargo.toml"}]` | nd-pdk |  |  | no | Example Rust plugin that sends HTTP webhooks on scrobble events. |
|  | plugin | plugins/examples/coverartarchive-py | make | plugins/examples/coverartarchive-py/Makefile |  | python |  | extism-py |  |  | no | Example Python plugin that gets album cover art from the Cover Art Archive. |
|  | plugin | plugins/examples/nowplaying-py | make | plugins/examples/nowplaying-py/Makefile |  | python |  | extism-py |  |  | no | Example Python plugin that periodically logs the tracks being played, through the Scheduler and SubsonicAPI host services. |
| nd-pdk | library | plugins/pdk/rust/nd-pdk | cargo | plugins/pdk/rust/nd-pdk/Cargo.toml |  | rust | `[{"tool": "rust", "version": "edition 2021", "declared_in": "plugins/pdk/rust/nd-pdk/Cargo.toml"}]` | extism-pdk |  |  | no | Navidrome Plugin Development Kit for Rust, the crate plugins depend on. |
| nd-pdk-host | library | plugins/pdk/rust/nd-pdk-host | cargo | plugins/pdk/rust/nd-pdk-host/Cargo.toml | plugins/pdk/rust/nd-pdk-host/Cargo.lock | rust | `[{"tool": "rust", "version": "edition 2021", "declared_in": "plugins/pdk/rust/nd-pdk-host/Cargo.toml"}]` | extism-pdk |  |  | no | Navidrome host function wrappers for Rust plugins. |
| nd-pdk-types | library | plugins/pdk/rust/nd-pdk-types | cargo | plugins/pdk/rust/nd-pdk-types/Cargo.toml |  | rust | `[{"tool": "rust", "version": "edition 2021", "declared_in": "plugins/pdk/rust/nd-pdk-types/Cargo.toml"}]` | serde |  |  | no | Navidrome shared plugin data types for Rust. |
| nd-pdk-capabilities | library | plugins/pdk/rust/nd-pdk-capabilities | cargo | plugins/pdk/rust/nd-pdk-capabilities/Cargo.toml |  | rust | `[{"tool": "rust", "version": "edition 2021", "declared_in": "plugins/pdk/rust/nd-pdk-capabilities/Cargo.toml"}]` | extism-pdk |  |  | no | Navidrome capability wrappers for Rust plugins. |
| test-streams-rs | plugin | plugins/testdata/test-streams-rs | cargo | plugins/testdata/test-streams-rs/Cargo.toml |  | rust | `[{"tool": "rust", "version": "edition 2021", "declared_in": "plugins/testdata/test-streams-rs/Cargo.toml"}]` | nd-pdk |  |  | no | Test plugin for the Rust PDK Stream type and the generated Rust stream host functions. |
| partial-metadata-agent | plugin | plugins/testdata/partial-metadata-agent | go | plugins/testdata/partial-metadata-agent/go.mod | plugins/testdata/partial-metadata-agent/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/testdata/partial-metadata-agent/go.mod"}]` | navidrome-pdk |  |  | no | Test plugin that implements only some metadata methods. |
| test-artwork | plugin | plugins/testdata/test-artwork | go | plugins/testdata/test-artwork/go.mod | plugins/testdata/test-artwork/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/testdata/test-artwork/go.mod"}]` | navidrome-pdk |  |  | no | Test artwork plugin for the integration tests of the plugin host. |
| test-cache-plugin | plugin | plugins/testdata/test-cache-plugin | go | plugins/testdata/test-cache-plugin/go.mod | plugins/testdata/test-cache-plugin/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/testdata/test-cache-plugin/go.mod"}]` | navidrome-pdk |  |  | no | Test cache plugin for the integration tests of the plugin host. |
| test-config | plugin | plugins/testdata/test-config | go | plugins/testdata/test-config/go.mod | plugins/testdata/test-config/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/testdata/test-config/go.mod"}]` | navidrome-pdk |  |  | no | Test plugin for the integration tests of the config service. |
| test-kvstore | plugin | plugins/testdata/test-kvstore | go | plugins/testdata/test-kvstore/go.mod | plugins/testdata/test-kvstore/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/testdata/test-kvstore/go.mod"}]` | navidrome-pdk |  |  | no | Test key-value store plugin for the integration tests of the plugin host. |
| test-library | plugin | plugins/testdata/test-library | go | plugins/testdata/test-library/go.mod | plugins/testdata/test-library/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/testdata/test-library/go.mod"}]` | navidrome-pdk |  |  | no | Test library plugin for the integration tests of the plugin host. |
| test-lyrics | plugin | plugins/testdata/test-lyrics | go | plugins/testdata/test-lyrics/go.mod | plugins/testdata/test-lyrics/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/testdata/test-lyrics/go.mod"}]` | navidrome-pdk |  |  | no | Test lyrics plugin for the integration tests of the plugin host. |
| test-matcher | plugin | plugins/testdata/test-matcher | go | plugins/testdata/test-matcher/go.mod | plugins/testdata/test-matcher/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/testdata/test-matcher/go.mod"}]` | navidrome-pdk |  |  | no | Test plugin for the integration tests of the Matcher capability. |
| test-metadata-agent | plugin | plugins/testdata/test-metadata-agent | go | plugins/testdata/test-metadata-agent/go.mod | plugins/testdata/test-metadata-agent/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/testdata/test-metadata-agent/go.mod"}]` | navidrome-pdk |  |  | no | Test metadata agent plugin for the integration tests of the plugin host. |
| test-scheduler | plugin | plugins/testdata/test-scheduler | go | plugins/testdata/test-scheduler/go.mod | plugins/testdata/test-scheduler/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/testdata/test-scheduler/go.mod"}]` | navidrome-pdk |  |  | no | Test scheduler plugin for the integration tests of the plugin host. |
| test-scrobble-retriever | plugin | plugins/testdata/test-scrobble-retriever | go | plugins/testdata/test-scrobble-retriever/go.mod | plugins/testdata/test-scrobble-retriever/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/testdata/test-scrobble-retriever/go.mod"}]` | navidrome-pdk |  |  | no | Test plugin for the integration tests of the scrobble retriever. |
| test-scrobbler | plugin | plugins/testdata/test-scrobbler | go | plugins/testdata/test-scrobbler/go.mod | plugins/testdata/test-scrobbler/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/testdata/test-scrobbler/go.mod"}]` | navidrome-pdk |  |  | no | Test scrobbler plugin for the integration tests of the plugin host. |
| test-sonic-similarity | plugin | plugins/testdata/test-sonic-similarity | go | plugins/testdata/test-sonic-similarity/go.mod | plugins/testdata/test-sonic-similarity/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/testdata/test-sonic-similarity/go.mod"}]` | navidrome-pdk |  |  | no | Test plugin for the integration tests of sonic similarity. |
| test-storage-plugin | plugin | plugins/testdata/test-storage-plugin | go | plugins/testdata/test-storage-plugin/go.mod | plugins/testdata/test-storage-plugin/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/testdata/test-storage-plugin/go.mod"}]` | navidrome-pdk |  |  | no | Test plugin for the storage host function. |
| test-streams | plugin | plugins/testdata/test-streams | go | plugins/testdata/test-streams/go.mod | plugins/testdata/test-streams/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/testdata/test-streams/go.mod"}]` | navidrome-pdk |  |  | no | Test plugin for the stream host functions and call time limits. |
| test-subsonicapi-plugin | plugin | plugins/testdata/test-subsonicapi-plugin | go | plugins/testdata/test-subsonicapi-plugin/go.mod | plugins/testdata/test-subsonicapi-plugin/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/testdata/test-subsonicapi-plugin/go.mod"}]` | navidrome-pdk |  |  | no | Test plugin for the SubsonicAPI host function. |
| test-taskqueue | plugin | plugins/testdata/test-taskqueue | go | plugins/testdata/test-taskqueue/go.mod | plugins/testdata/test-taskqueue/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/testdata/test-taskqueue/go.mod"}]` | navidrome-pdk |  |  | no | Test plugin for the integration tests of the task queue. |
| test-users | plugin | plugins/testdata/test-users | go | plugins/testdata/test-users/go.mod | plugins/testdata/test-users/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/testdata/test-users/go.mod"}]` | navidrome-pdk |  |  | no | Test users plugin for the integration tests of the plugin host. |
| test-websocket | plugin | plugins/testdata/test-websocket | go | plugins/testdata/test-websocket/go.mod | plugins/testdata/test-websocket/go.sum | go | `[{"tool": "go", "version": "1.25", "declared_in": "plugins/testdata/test-websocket/go.mod"}]` | navidrome-pdk |  |  | no | Test WebSocket plugin for the integration tests of the plugin host. |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| embed | . | ui |  | ui/embed.go:8 | go:embed of ui/build in the server binary |
| local replace | crypto-ticker | github.com/navidrome/navidrome/plugins/pdk/go | plugins/examples/crypto-ticker/go.mod:16 |  |  |
| local replace | minimal-plugin | github.com/navidrome/navidrome/plugins/pdk/go | plugins/examples/minimal/go.mod:16 |  |  |
| local replace | wikimedia-plugin | github.com/navidrome/navidrome/plugins/pdk/go | plugins/examples/wikimedia/go.mod:16 |  |  |
| local replace | plugins/testdata/* | github.com/navidrome/navidrome/plugins/pdk/go | plugins/testdata/test-scrobbler/go.mod:16 |  | the same replace line 16 in each of the 19 Go test plugins |
| path dependency | discord-rich-presence-rs | nd-pdk | plugins/examples/discord-rich-presence-rs/Cargo.toml:13 |  |  |
| path dependency | library-inspector-rs | nd-pdk | plugins/examples/library-inspector-rs/Cargo.toml:13 |  |  |
| path dependency | webhook-rs | nd-pdk | plugins/examples/webhook-rs/Cargo.toml:13 |  |  |
| path dependency | test-streams-rs | nd-pdk | plugins/testdata/test-streams-rs/Cargo.toml:10 |  |  |
| path dependency | test-streams-rs | nd-pdk-types | plugins/testdata/test-streams-rs/Cargo.toml:11 |  |  |
| path dependency | nd-pdk | nd-pdk-host | plugins/pdk/rust/nd-pdk/Cargo.toml:14 |  |  |
| path dependency | nd-pdk | nd-pdk-capabilities | plugins/pdk/rust/nd-pdk/Cargo.toml:15 |  |  |
| path dependency | nd-pdk | nd-pdk-types | plugins/pdk/rust/nd-pdk/Cargo.toml:16 |  |  |
| path dependency | nd-pdk-host | nd-pdk-types | plugins/pdk/rust/nd-pdk-host/Cargo.toml:16 |  |  |
| path dependency | nd-pdk-capabilities | nd-pdk-types | plugins/pdk/rust/nd-pdk-capabilities/Cargo.toml:14 |  |  |
| test build | . | plugins/testdata/* |  | plugins/testdata_builder_test.go:77 | the plugin test suite compiles every test plugin to WebAssembly with go build (and cargo for test-streams-rs) |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | go.mod:38, consts/consts.go:14, db/db.go:86 | sqlite | db/db.go::Db, plugins/host_kvstore.go:65 |
|  | altro | Dockerfile:190, .devcontainer/Dockerfile:14 | ffmpeg | core/ffmpeg/ffmpeg.go:160 |
| mpv | altro | Dockerfile:190 |  | core/playback/mpv/mpv.go:48 |
|  | servizio o API | adapters/lastfm/client.go:23 | lastfm | adapters/lastfm/client.go:232, adapters/lastfm/auth_router.go:133, ui/src/personal/LastfmScrobbleToggle.jsx:110 |
|  | servizio o API | consts/consts.go:113, adapters/listenbrainz/agent.go:34 | listenbrainz | adapters/listenbrainz/client.go:181 |
| Deezer API | servizio o API | adapters/deezer/client.go:20 |  | adapters/deezer/client.go:77 |
|  | servizio o API | utils/gravatar/gravatar.go:9 | gravatar | server/auth.go:77, server/subsonic/media_retrieval.go:44 |
|  | servizio o API | ui/package.json:45 | google.analytics | ui/src/App.jsx:57 |
|  | servizio o API | go.mod:47 | prometheus | core/metrics/prometheus.go:17, cmd/root.go:147 |
|  | altro | go.mod:19 | extism | plugins/manager_loader.go:402 |
|  | altro | go.mod:56 | wazero | plugins/manager.go:176, plugins/manager_loader.go:393 |
| Navidrome insights service | servizio o API | consts/consts.go:169 |  | core/metrics/insights.go:118 |
| Navidrome background images | servizio o API | server/backgrounds/handler.go:23, server/backgrounds/handler.go:24 |  | server/backgrounds/handler.go:59 |
| POEditor | servizio o API | .github/workflows/update-translations.yml:15, .github/workflows/push-translations.yml:29 |  | .github/workflows/update-translations.sh:15, .github/workflows/push-translations.sh:15 |
|  | servizio o API | .github/workflows/pipeline.yml | github.actions | .github/workflows/pipeline.yml:168 |
|  | altro | .github/workflows/pipeline.yml:526 | docker-hub | .github/workflows/pipeline.yml:556 |
|  | servizio o API | .github/workflows/pipeline.yml:490, .github/workflows/pipeline.yml:645 | github | .github/workflows/pipeline.yml:650 |

## 9. Entry points

### main

| module | symbol | how |
| --- | --- | --- |
| github.com/navidrome/navidrome | main.go | the navidrome binary; the root command runs cmd/root.go::runNavidrome |
| ui | ui/src/index.jsx | Vite entry of ui/index.html; the built bundle is embedded by ui/embed.go |
| github.com/navidrome/navidrome/plugins/cmd/ndpgen | plugins/cmd/ndpgen/main.go | code generator run by make gen |

### scheduled

| module | what | symbol | at | every |
| --- | --- | --- | --- | --- |
| github.com/navidrome/navidrome | quick scan of all libraries | cmd/root.go::schedulePeriodicScan | cmd/root.go:180 | Scanner.Schedule (cron or duration) |
| github.com/navidrome/navidrome | database backup and prune | cmd/root.go::schedulePeriodicBackup | cmd/root.go:282 | Backup.Schedule |
| github.com/navidrome/navidrome | SQLite optimize when needed | cmd/root.go::scheduleDBAnalyzer | cmd/root.go:314 | @every 30m |
| github.com/navidrome/navidrome | requeue entities missing artwork | cmd/root.go::scheduleArtworkHousekeeping | cmd/root.go:415 | consts.ArtworkEnqueueMissingSchedule |
| github.com/navidrome/navidrome | prune the artwork store | cmd/root.go::scheduleArtworkHousekeeping | cmd/root.go:421 | consts.ArtworkPruneSchedule |

### test

| module | at | runner |
| --- | --- | --- |
| github.com/navidrome/navidrome | server/subsonic/api_suite_test.go:26 | ginkgo |
| github.com/navidrome/navidrome | persistence/persistence_suite_test.go:34 | ginkgo |
| github.com/navidrome/navidrome | scanner/scanner_suite_test.go:50 | ginkgo |
| github.com/navidrome/navidrome | plugins/plugins_suite_test.go:54 | ginkgo |
| github.com/navidrome/navidrome/plugins/cmd/ndpgen | plugins/cmd/ndpgen/ndpgen_suite_test.go:12 | ginkgo |
| ui | ui/src/album/AlbumActions.test.jsx | vitest |

### route

| module | method | path | literal | handler | at |
| --- | --- | --- | --- | --- | --- |
| github.com/navidrome/navidrome | POST | /auth/login | "/login" | server/auth.go::login | server/server.go:220 |
| github.com/navidrome/navidrome | POST | /auth/createAdmin | "/createAdmin" | server/auth.go::createAdmin | server/server.go:222 |
| github.com/navidrome/navidrome | GET | /api/events | "events" | server/events/sse.go::ServeHTTP | server/server.go:195 |
| github.com/navidrome/navidrome | GET | /app/* | Index(s.ds, ui.BuildAssets()) | server/serve_index.go::Index | server/server.go:241 |
| github.com/navidrome/navidrome | * | /api/* | "Native API" | server/nativeapi/native_api.go | cmd/root.go:128 |
| github.com/navidrome/navidrome | * | /rest/* | "Subsonic API" | server/subsonic/api.go | cmd/root.go:129 |
| github.com/navidrome/navidrome | * | /share/* | "Public Endpoints" | server/public/public.go | cmd/root.go:130 |
| github.com/navidrome/navidrome | * | /api/lastfm/* | "LastFM Auth" | adapters/lastfm/auth_router.go | cmd/root.go:132 |
| github.com/navidrome/navidrome | * | /api/listenbrainz/* | "ListenBrainz Auth" | adapters/listenbrainz/auth_router.go | cmd/root.go:135 |
| github.com/navidrome/navidrome | * | /jellyfin/* | "Jellyfin API" | server/jellyfin/api.go | cmd/root.go:138 |
| github.com/navidrome/navidrome | * | /api/v1/* | "API v1" | server/apiv1/api.go | cmd/root.go:141 |
| github.com/navidrome/navidrome | GET | /metrics | "Prometheus metrics" | core/metrics/prometheus.go | cmd/root.go:147 |
| github.com/navidrome/navidrome | * | /debug/* | "/debug" | cmd/root.go::profilerHandler | cmd/root.go:150 |
| github.com/navidrome/navidrome | GET | /backgrounds/* | "Background images" | server/backgrounds/handler.go | cmd/root.go:153 |
| github.com/navidrome/navidrome | GET | /ping | "/ping" | server/server.go::initRoutes | server/server.go:180 |
| github.com/navidrome/navidrome | GET | /* | "/*" | server/server.go::mountRootRedirector | server/server.go:230 |
| github.com/navidrome/navidrome | GET | /app | s.appRoot | server/server.go::mountRootRedirector | server/server.go:233 |
| github.com/navidrome/navidrome | * | /rest/getOpenSubsonicExtensions | "getOpenSubsonicExtensions" | server/subsonic/opensubsonic.go::GetOpenSubsonicExtensions | server/subsonic/api.go:97 |
| github.com/navidrome/navidrome | * | /rest/ping | "ping" | server/subsonic/system.go::Ping | server/subsonic/api.go:108 |
| github.com/navidrome/navidrome | * | /rest/tokenInfo | "tokenInfo" | server/subsonic/system.go::TokenInfo | server/subsonic/api.go:110 |
| github.com/navidrome/navidrome | * | /rest/getMusicFolders | "getMusicFolders" | server/subsonic/browsing.go::GetMusicFolders | server/subsonic/api.go:114 |
| github.com/navidrome/navidrome | * | /rest/getArtists | "getArtists" | server/subsonic/browsing.go::GetArtists | server/subsonic/api.go:116 |
| github.com/navidrome/navidrome | * | /rest/getAlbum | "getAlbum" | server/subsonic/browsing.go::GetAlbum | server/subsonic/api.go:120 |
| github.com/navidrome/navidrome | * | /rest/getSong | "getSong" | server/subsonic/browsing.go::GetSong | server/subsonic/api.go:121 |
| github.com/navidrome/navidrome | * | /rest/getArtistInfo | "getArtistInfo" | server/subsonic/browsing.go::GetArtistInfo | server/subsonic/api.go:124 |
| github.com/navidrome/navidrome | * | /rest/getAlbumList2 | "getAlbumList2" | server/subsonic/album_lists.go::GetAlbumList2 | server/subsonic/api.go:135 |
| github.com/navidrome/navidrome | * | /rest/getRandomSongs | "getRandomSongs" | server/subsonic/album_lists.go::GetRandomSongs | server/subsonic/api.go:139 |
| github.com/navidrome/navidrome | * | /rest/setRating | "setRating" | server/subsonic/media_annotation.go::SetRating | server/subsonic/api.go:144 |
| github.com/navidrome/navidrome | * | /rest/star | "star" | server/subsonic/media_annotation.go::Star | server/subsonic/api.go:145 |
| github.com/navidrome/navidrome | * | /rest/scrobble | "scrobble" | server/subsonic/media_annotation.go::Scrobble | server/subsonic/api.go:147 |
| github.com/navidrome/navidrome | * | /rest/reportPlayback | "reportPlayback" | server/subsonic/media_annotation.go::ReportPlayback | server/subsonic/api.go:148 |
| github.com/navidrome/navidrome | * | /rest/getPlaylists | "getPlaylists" | server/subsonic/playlists.go::GetPlaylists | server/subsonic/api.go:152 |
| github.com/navidrome/navidrome | * | /rest/createPlaylist | "createPlaylist" | server/subsonic/playlists.go::CreatePlaylist | server/subsonic/api.go:154 |
| github.com/navidrome/navidrome | * | /rest/savePlayQueue | "savePlayQueue" | server/subsonic/bookmarks.go::SavePlayQueue | server/subsonic/api.go:165 |
| github.com/navidrome/navidrome | * | /rest/search3 | "search3" | server/subsonic/searching.go::Search3 | server/subsonic/api.go:171 |
| github.com/navidrome/navidrome | * | /rest/getUser | "getUser" | server/subsonic/users.go::GetUser | server/subsonic/api.go:175 |
| github.com/navidrome/navidrome | * | /rest/getUsers | "getUsers" | server/subsonic/users.go::GetUsers | server/subsonic/api.go:176 |
| github.com/navidrome/navidrome | * | /rest/getScanStatus | "getScanStatus" | server/subsonic/library_scanning.go::GetScanStatus | server/subsonic/api.go:180 |
| github.com/navidrome/navidrome | * | /rest/startScan | "startScan" | server/subsonic/library_scanning.go::StartScan | server/subsonic/api.go:181 |
| github.com/navidrome/navidrome | * | /rest/getAvatar | "getAvatar" | server/subsonic/media_retrieval.go::GetAvatar | server/subsonic/api.go:185 |
| github.com/navidrome/navidrome | * | /rest/getLyricsBySongId | "getLyricsBySongId" | server/subsonic/media_retrieval.go::GetLyricsBySongId | server/subsonic/api.go:187 |
| github.com/navidrome/navidrome | * | /rest/stream | "stream" | server/subsonic/stream.go::Stream | server/subsonic/api.go:188 |
| github.com/navidrome/navidrome | * | /rest/download | "download" | server/subsonic/stream.go::Download | server/subsonic/api.go:189 |
| github.com/navidrome/navidrome | * | /rest/getCoverArt | "getCoverArt" | server/subsonic/media_retrieval.go::GetCoverArt | server/subsonic/api.go:196 |
| github.com/navidrome/navidrome | * | /rest/getInternetRadioStations | "getInternetRadioStations" | server/subsonic/radio.go::GetInternetRadios | server/subsonic/api.go:200 |
| github.com/navidrome/navidrome | * | /rest/createShare | "createShare" | server/subsonic/sharing.go::CreateShare | server/subsonic/api.go:212 |
| github.com/navidrome/navidrome | * | /rest/jukeboxControl | "jukeboxControl" | server/subsonic/jukebox.go::JukeboxControl | server/subsonic/api.go:223 |
| github.com/navidrome/navidrome | * | /rest/getLicense | "getLicense" | server/subsonic/system.go::GetLicense | server/subsonic/api.go:109 |
| github.com/navidrome/navidrome | * | /rest/getIndexes | "getIndexes" | server/subsonic/browsing.go::GetIndexes | server/subsonic/api.go:115 |
| github.com/navidrome/navidrome | * | /rest/getGenres | "getGenres" | server/subsonic/browsing.go::GetGenres | server/subsonic/api.go:117 |
| github.com/navidrome/navidrome | * | /rest/getMusicDirectory | "getMusicDirectory" | server/subsonic/browsing.go::GetMusicDirectory | server/subsonic/api.go:118 |
| github.com/navidrome/navidrome | * | /rest/getArtist | "getArtist" | server/subsonic/browsing.go::GetArtist | server/subsonic/api.go:119 |
| github.com/navidrome/navidrome | * | /rest/getAlbumInfo | "getAlbumInfo" | server/subsonic/browsing.go::GetAlbumInfo | server/subsonic/api.go:122 |
| github.com/navidrome/navidrome | * | /rest/getAlbumInfo2 | "getAlbumInfo2" | server/subsonic/browsing.go::GetAlbumInfo | server/subsonic/api.go:123 |
| github.com/navidrome/navidrome | * | /rest/getArtistInfo2 | "getArtistInfo2" | server/subsonic/browsing.go::GetArtistInfo2 | server/subsonic/api.go:125 |
| github.com/navidrome/navidrome | * | /rest/getTopSongs | "getTopSongs" | server/subsonic/browsing.go::GetTopSongs | server/subsonic/api.go:126 |
| github.com/navidrome/navidrome | * | /rest/getSimilarSongs | "getSimilarSongs" | server/subsonic/browsing.go::GetSimilarSongs | server/subsonic/api.go:127 |
| github.com/navidrome/navidrome | * | /rest/getSimilarSongs2 | "getSimilarSongs2" | server/subsonic/browsing.go::GetSimilarSongs2 | server/subsonic/api.go:128 |
| github.com/navidrome/navidrome | * | /rest/getSonicSimilarTracks | "getSonicSimilarTracks" | server/subsonic/sonic_similarity.go::GetSonicSimilarTracks | server/subsonic/api.go:129 |
| github.com/navidrome/navidrome | * | /rest/findSonicPath | "findSonicPath" | server/subsonic/sonic_similarity.go::FindSonicPath | server/subsonic/api.go:130 |
| github.com/navidrome/navidrome | * | /rest/getAlbumList | "getAlbumList" | server/subsonic/album_lists.go::GetAlbumList | server/subsonic/api.go:134 |
| github.com/navidrome/navidrome | * | /rest/getStarred | "getStarred" | server/subsonic/album_lists.go::GetStarred | server/subsonic/api.go:136 |
| github.com/navidrome/navidrome | * | /rest/getStarred2 | "getStarred2" | server/subsonic/album_lists.go::GetStarred2 | server/subsonic/api.go:137 |
| github.com/navidrome/navidrome | * | /rest/getNowPlaying | "getNowPlaying" | server/subsonic/album_lists.go::GetNowPlaying | server/subsonic/api.go:138 |
| github.com/navidrome/navidrome | * | /rest/getSongsByGenre | "getSongsByGenre" | server/subsonic/album_lists.go::GetSongsByGenre | server/subsonic/api.go:140 |
| github.com/navidrome/navidrome | * | /rest/unstar | "unstar" | server/subsonic/media_annotation.go::Unstar | server/subsonic/api.go:146 |
| github.com/navidrome/navidrome | * | /rest/getPlaylist | "getPlaylist" | server/subsonic/playlists.go::GetPlaylist | server/subsonic/api.go:153 |
| github.com/navidrome/navidrome | * | /rest/deletePlaylist | "deletePlaylist" | server/subsonic/playlists.go::DeletePlaylist | server/subsonic/api.go:155 |
| github.com/navidrome/navidrome | * | /rest/updatePlaylist | "updatePlaylist" | server/subsonic/playlists.go::UpdatePlaylist | server/subsonic/api.go:156 |
| github.com/navidrome/navidrome | * | /rest/getBookmarks | "getBookmarks" | server/subsonic/bookmarks.go::GetBookmarks | server/subsonic/api.go:160 |
| github.com/navidrome/navidrome | * | /rest/createBookmark | "createBookmark" | server/subsonic/bookmarks.go::CreateBookmark | server/subsonic/api.go:161 |
| github.com/navidrome/navidrome | * | /rest/deleteBookmark | "deleteBookmark" | server/subsonic/bookmarks.go::DeleteBookmark | server/subsonic/api.go:162 |
| github.com/navidrome/navidrome | * | /rest/getPlayQueue | "getPlayQueue" | server/subsonic/bookmarks.go::GetPlayQueue | server/subsonic/api.go:163 |
| github.com/navidrome/navidrome | * | /rest/getPlayQueueByIndex | "getPlayQueueByIndex" | server/subsonic/bookmarks.go::GetPlayQueueByIndex | server/subsonic/api.go:164 |
| github.com/navidrome/navidrome | * | /rest/savePlayQueueByIndex | "savePlayQueueByIndex" | server/subsonic/bookmarks.go::SavePlayQueueByIndex | server/subsonic/api.go:166 |
| github.com/navidrome/navidrome | * | /rest/search2 | "search2" | server/subsonic/searching.go::Search2 | server/subsonic/api.go:170 |
| github.com/navidrome/navidrome | * | /rest/getLyrics | "getLyrics" | server/subsonic/media_retrieval.go::GetLyrics | server/subsonic/api.go:186 |
| github.com/navidrome/navidrome | * | /rest/getTranscodeDecision | "getTranscodeDecision" | server/subsonic/transcode.go::GetTranscodeDecision | server/subsonic/api.go:190 |
| github.com/navidrome/navidrome | * | /rest/getTranscodeStream | "getTranscodeStream" | server/subsonic/transcode.go::GetTranscodeStream | server/subsonic/api.go:191 |
| github.com/navidrome/navidrome | * | /rest/createInternetRadioStation | "createInternetRadioStation" | server/subsonic/radio.go::CreateInternetRadio | server/subsonic/api.go:203 |
| github.com/navidrome/navidrome | * | /rest/deleteInternetRadioStation | "deleteInternetRadioStation" | server/subsonic/radio.go::DeleteInternetRadio | server/subsonic/api.go:204 |
| github.com/navidrome/navidrome | * | /rest/updateInternetRadioStation | "updateInternetRadioStation" | server/subsonic/radio.go::UpdateInternetRadio | server/subsonic/api.go:205 |
| github.com/navidrome/navidrome | * | /rest/getShares | "getShares" | server/subsonic/sharing.go::GetShares | server/subsonic/api.go:211 |
| github.com/navidrome/navidrome | * | /rest/updateShare | "updateShare" | server/subsonic/sharing.go::UpdateShare | server/subsonic/api.go:213 |
| github.com/navidrome/navidrome | * | /rest/deleteShare | "deleteShare" | server/subsonic/sharing.go::DeleteShare | server/subsonic/api.go:214 |
| github.com/navidrome/navidrome | GET | /api/translation | "/translation" | server/nativeapi/translations.go::newTranslationRepository | server/nativeapi/native_api.go:64 |
| github.com/navidrome/navidrome | GET | /api/translation/{id} | "/translation" | server/nativeapi/translations.go::newTranslationRepository | server/nativeapi/native_api.go:64 |
| github.com/navidrome/navidrome | GET | /api/user | "/user" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:71 |
| github.com/navidrome/navidrome | POST | /api/user | "/user" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:71 |
| github.com/navidrome/navidrome | GET | /api/user/{id} | "/user" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:71 |
| github.com/navidrome/navidrome | PUT | /api/user/{id} | "/user" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:71 |
| github.com/navidrome/navidrome | DELETE | /api/user/{id} | "/user" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:71 |
| github.com/navidrome/navidrome | GET | /api/song | "/song" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:72 |
| github.com/navidrome/navidrome | GET | /api/song/{id} | "/song" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:72 |
| github.com/navidrome/navidrome | GET | /api/album | "/album" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:73 |
| github.com/navidrome/navidrome | GET | /api/album/{id} | "/album" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:73 |
| github.com/navidrome/navidrome | GET | /api/artist | "/artist" | server/nativeapi/artists.go | server/nativeapi/artists.go:19 |
| github.com/navidrome/navidrome | GET | /api/artist/{id} | "/{id}" | server/nativeapi/artists.go | server/nativeapi/artists.go:21 |
| github.com/navidrome/navidrome | POST | /api/artist/{id}/image | "/image" | server/nativeapi/artists.go::uploadArtistImage | server/nativeapi/artists.go:24 |
| github.com/navidrome/navidrome | DELETE | /api/artist/{id}/image | "/image" | server/nativeapi/artists.go::deleteArtistImage | server/nativeapi/artists.go:25 |
| github.com/navidrome/navidrome | GET | /api/genre | "/genre" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:75 |
| github.com/navidrome/navidrome | GET | /api/genre/{id} | "/genre" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:75 |
| github.com/navidrome/navidrome | GET | /api/player | "/player" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:76 |
| github.com/navidrome/navidrome | POST | /api/player | "/player" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:76 |
| github.com/navidrome/navidrome | GET | /api/player/{id} | "/player" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:76 |
| github.com/navidrome/navidrome | PUT | /api/player/{id} | "/player" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:76 |
| github.com/navidrome/navidrome | DELETE | /api/player/{id} | "/player" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:76 |
| github.com/navidrome/navidrome | GET | /api/transcoding | "/transcoding" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:77 |
| github.com/navidrome/navidrome | POST | /api/transcoding | "/transcoding" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:77 |
| github.com/navidrome/navidrome | GET | /api/transcoding/{id} | "/transcoding" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:77 |
| github.com/navidrome/navidrome | PUT | /api/transcoding/{id} | "/transcoding" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:77 |
| github.com/navidrome/navidrome | DELETE | /api/transcoding/{id} | "/transcoding" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:77 |
| github.com/navidrome/navidrome | GET | /api/radio | "/radio" | server/nativeapi/radios.go | server/nativeapi/radios.go:18 |
| github.com/navidrome/navidrome | POST | /api/radio | "/radio" | server/nativeapi/radios.go | server/nativeapi/radios.go:18 |
| github.com/navidrome/navidrome | GET | /api/radio/{id} | "/{id}" | server/nativeapi/radios.go | server/nativeapi/radios.go:21 |
| github.com/navidrome/navidrome | PUT | /api/radio/{id} | "/{id}" | server/nativeapi/radios.go | server/nativeapi/radios.go:21 |
| github.com/navidrome/navidrome | DELETE | /api/radio/{id} | "/{id}" | server/nativeapi/radios.go | server/nativeapi/radios.go:21 |
| github.com/navidrome/navidrome | POST | /api/radio/{id}/image | "/image" | server/nativeapi/radios.go::uploadRadioImage | server/nativeapi/radios.go:27 |
| github.com/navidrome/navidrome | DELETE | /api/radio/{id}/image | "/image" | server/nativeapi/radios.go::deleteRadioImage | server/nativeapi/radios.go:27 |
| github.com/navidrome/navidrome | GET | /api/tag | "/tag" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:79 |
| github.com/navidrome/navidrome | GET | /api/tag/{id} | "/tag" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:79 |
| github.com/navidrome/navidrome | GET | /api/scrobble | "/scrobble" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:80 |
| github.com/navidrome/navidrome | GET | /api/scrobble/{id} | "/scrobble" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:80 |
| github.com/navidrome/navidrome | GET | /api/share | "/share" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:82 |
| github.com/navidrome/navidrome | POST | /api/share | "/share" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:82 |
| github.com/navidrome/navidrome | GET | /api/share/{id} | "/share" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:82 |
| github.com/navidrome/navidrome | PUT | /api/share/{id} | "/share" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:82 |
| github.com/navidrome/navidrome | DELETE | /api/share/{id} | "/share" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:82 |
| github.com/navidrome/navidrome | GET | /api/playlist | "/playlist" | server/nativeapi/native_api.go::addPlaylistRoute | server/nativeapi/native_api.go:127 |
| github.com/navidrome/navidrome | POST | /api/playlist | "/playlist" | server/nativeapi/playlists.go::createPlaylistFromM3U | server/nativeapi/native_api.go:127 |
| github.com/navidrome/navidrome | GET | /api/playlist/{id} | "/{id}" | server/nativeapi/native_api.go::addPlaylistRoute | server/nativeapi/native_api.go:138 |
| github.com/navidrome/navidrome | PUT | /api/playlist/{id} | "/{id}" | server/nativeapi/native_api.go::addPlaylistRoute | server/nativeapi/native_api.go:138 |
| github.com/navidrome/navidrome | DELETE | /api/playlist/{id} | "/{id}" | server/nativeapi/native_api.go::addPlaylistRoute | server/nativeapi/native_api.go:138 |
| github.com/navidrome/navidrome | POST | /api/playlist/{id}/image | "/image" | server/nativeapi/playlists.go::uploadPlaylistImage | server/nativeapi/native_api.go:143 |
| github.com/navidrome/navidrome | DELETE | /api/playlist/{id}/image | "/image" | server/nativeapi/playlists.go::deletePlaylistImage | server/nativeapi/native_api.go:144 |
| github.com/navidrome/navidrome | GET | /api/playlist/{playlistId}/tracks | "/playlist/{playlistId}/tracks" | server/nativeapi/playlists.go::getPlaylist | server/nativeapi/native_api.go:150 |
| github.com/navidrome/navidrome | POST | /api/playlist/{playlistId}/tracks | "/playlist/{playlistId}/tracks" | server/nativeapi/playlists.go::addToPlaylist | server/nativeapi/native_api.go:150 |
| github.com/navidrome/navidrome | DELETE | /api/playlist/{playlistId}/tracks | "/playlist/{playlistId}/tracks" | server/nativeapi/playlists.go::deleteFromPlaylist | server/nativeapi/native_api.go:150 |
| github.com/navidrome/navidrome | GET | /api/playlist/{playlistId}/tracks/{id} | "/{id}" | server/nativeapi/playlists.go::getPlaylistTrack | server/nativeapi/native_api.go:162 |
| github.com/navidrome/navidrome | PUT | /api/playlist/{playlistId}/tracks/{id} | "/{id}" | server/nativeapi/playlists.go::reorderItem | server/nativeapi/native_api.go:162 |
| github.com/navidrome/navidrome | DELETE | /api/playlist/{playlistId}/tracks/{id} | "/{id}" | server/nativeapi/playlists.go::deleteFromPlaylist | server/nativeapi/native_api.go:162 |
| github.com/navidrome/navidrome | GET | /api/song/{id}/playlists | "/song/{id}/playlists" | server/nativeapi/playlists.go::getSongPlaylists | server/nativeapi/native_api.go:178 |
| github.com/navidrome/navidrome | GET | /api/queue | "/queue" | server/nativeapi/queue.go::getQueue | server/nativeapi/native_api.go:184 |
| github.com/navidrome/navidrome | POST | /api/queue | "/queue" | server/nativeapi/queue.go::saveQueue | server/nativeapi/native_api.go:184 |
| github.com/navidrome/navidrome | PUT | /api/queue | "/queue" | server/nativeapi/queue.go::updateQueue | server/nativeapi/native_api.go:184 |
| github.com/navidrome/navidrome | DELETE | /api/queue | "/queue" | server/nativeapi/queue.go::clearQueue | server/nativeapi/native_api.go:184 |
| github.com/navidrome/navidrome | GET | /api/missing | "/missing" | server/nativeapi/missing.go::newMissingRepository | server/nativeapi/native_api.go:193 |
| github.com/navidrome/navidrome | GET | /api/missing/{id} | "/missing" | server/nativeapi/missing.go::newMissingRepository | server/nativeapi/native_api.go:193 |
| github.com/navidrome/navidrome | DELETE | /api/missing | deleteMissingFiles | server/nativeapi/missing.go::deleteMissingFiles | server/nativeapi/native_api.go:195 |
| github.com/navidrome/navidrome | GET | /api/keepalive/* | "/keepalive/*" | server/nativeapi/native_api.go::addKeepAliveRoute | server/nativeapi/native_api.go:236 |
| github.com/navidrome/navidrome | GET | /api/insights/* | "/insights/*" | server/nativeapi/native_api.go::addInsightsRoute | server/nativeapi/native_api.go:242 |
| github.com/navidrome/navidrome | GET | /api/quickconnect | "/quickconnect" | server/nativeapi/quickconnect.go::lookupQuickConnect | server/nativeapi/quickconnect.go:27 |
| github.com/navidrome/navidrome | POST | /api/quickconnect/authorize | "/authorize" | server/nativeapi/quickconnect.go::authorizeQuickConnect | server/nativeapi/quickconnect.go:33 |
| github.com/navidrome/navidrome | GET | /api/inspect | "/inspect" | server/nativeapi/inspect.go::inspect | server/nativeapi/native_api.go:224 |
| github.com/navidrome/navidrome | GET | /api/config/* | "/config/*" | server/nativeapi/config.go::getConfig | server/nativeapi/native_api.go:231 |
| github.com/navidrome/navidrome | GET | /api/user/{id}/library | "/user/{id}/library" | server/nativeapi/library.go::getUserLibraries | server/nativeapi/library.go:18 |
| github.com/navidrome/navidrome | PUT | /api/user/{id}/library | "/user/{id}/library" | server/nativeapi/library.go::setUserLibraries | server/nativeapi/library.go:18 |
| github.com/navidrome/navidrome | GET | /api/plugin | "/plugin" | server/nativeapi/plugin.go | server/nativeapi/plugin.go:20 |
| github.com/navidrome/navidrome | POST | /api/plugin/rescan | "/rescan" | server/nativeapi/plugin.go::rescanPlugins | server/nativeapi/plugin.go:23 |
| github.com/navidrome/navidrome | GET | /api/plugin/{id} | "/{id}" | server/nativeapi/plugin.go | server/nativeapi/plugin.go:24 |
| github.com/navidrome/navidrome | PUT | /api/plugin/{id} | "/{id}" | server/nativeapi/plugin.go::updatePlugin | server/nativeapi/plugin.go:24 |
| github.com/navidrome/navidrome | POST | /api/metadata/{kind}/{id}/refresh | "/metadata/{kind}/{id}/refresh" | server/nativeapi/metadata.go::refreshMetadata | server/nativeapi/metadata.go:17 |
| github.com/navidrome/navidrome | GET | /api/library | "/library" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:100 |
| github.com/navidrome/navidrome | POST | /api/library | "/library" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:100 |
| github.com/navidrome/navidrome | GET | /api/library/{id} | "/library" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:100 |
| github.com/navidrome/navidrome | PUT | /api/library/{id} | "/library" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:100 |
| github.com/navidrome/navidrome | DELETE | /api/library/{id} | "/library" | server/nativeapi/native_api.go::rx | server/nativeapi/native_api.go:100 |
| github.com/navidrome/navidrome | GET | /api/lastfm/link | "/link" | adapters/lastfm/auth_router.go::getLinkStatus | adapters/lastfm/auth_router.go:57 |
| github.com/navidrome/navidrome | DELETE | /api/lastfm/link | "/link" | adapters/lastfm/auth_router.go::unlink | adapters/lastfm/auth_router.go:58 |
| github.com/navidrome/navidrome | GET | /api/lastfm/link/callback | "/link/callback" | adapters/lastfm/auth_router.go::callback | adapters/lastfm/auth_router.go:61 |
| github.com/navidrome/navidrome | GET | /api/listenbrainz/link | "/link" | adapters/listenbrainz/auth_router.go::getLinkStatus | adapters/listenbrainz/auth_router.go:53 |
| github.com/navidrome/navidrome | PUT | /api/listenbrainz/link | "/link" | adapters/listenbrainz/auth_router.go::link | adapters/listenbrainz/auth_router.go:54 |
| github.com/navidrome/navidrome | DELETE | /api/listenbrainz/link | "/link" | adapters/listenbrainz/auth_router.go::unlink | adapters/listenbrainz/auth_router.go:55 |
| github.com/navidrome/navidrome | * | /share/ | "/" | server/public/handle_shares.go::handleShares | server/public/public.go:55 |
| github.com/navidrome/navidrome | * | /share/img/{id} | "/img/{id}" | server/public/handle_images.go::handleImages | server/public/public.go:46 |
| github.com/navidrome/navidrome | * | /share/s/{id} | "/s/{id}" | server/public/handle_streams.go::handleStream | server/public/public.go:49 |
| github.com/navidrome/navidrome | * | /share/d/{id} | "/d/{id}" | server/public/handle_downloads.go::handleDownloads | server/public/public.go:51 |
| github.com/navidrome/navidrome | * | /share/{id}/m3u | "/{id}/m3u" | server/public/handle_shares.go::handleM3U | server/public/public.go:53 |
| github.com/navidrome/navidrome | * | /share/{id} | "/{id}" | server/public/handle_shares.go::handleShares | server/public/public.go:54 |
| github.com/navidrome/navidrome | GET | /jellyfin/system/info/public | "/system/info/public" | server/jellyfin/system.go::getPublicSystemInfo | server/jellyfin/api.go:68 |
| github.com/navidrome/navidrome | GET | /jellyfin/system/ping | "/system/ping" | server/jellyfin/system.go::ping | server/jellyfin/api.go:69 |
| github.com/navidrome/navidrome | POST | /jellyfin/system/ping | "/system/ping" | server/jellyfin/system.go::ping | server/jellyfin/api.go:70 |
| github.com/navidrome/navidrome | GET | /jellyfin/quickconnect/enabled | "/quickconnect/enabled" | server/jellyfin/quickconnect.go::quickConnectEnabled | server/jellyfin/api.go:71 |
| github.com/navidrome/navidrome | POST | /jellyfin/users/authenticatebyname | "/users/authenticatebyname" | server/jellyfin/auth.go::authenticateByName | server/jellyfin/api.go:78 |
| github.com/navidrome/navidrome | POST | /jellyfin/quickconnect/initiate | "/quickconnect/initiate" | server/jellyfin/quickconnect.go::quickConnectInitiate | server/jellyfin/api.go:80 |
| github.com/navidrome/navidrome | POST | /jellyfin/users/authenticatewithquickconnect | "/users/authenticatewithquickconnect" | server/jellyfin/quickconnect.go::authenticateWithQuickConnect | server/jellyfin/api.go:81 |
| github.com/navidrome/navidrome | GET | /jellyfin/quickconnect/connect | "/quickconnect/connect" | server/jellyfin/quickconnect.go::quickConnectConnect | server/jellyfin/api.go:83 |
| github.com/navidrome/navidrome | GET | /jellyfin/users/public | "/users/public" | server/jellyfin/users.go::getPublicUsers | server/jellyfin/api.go:84 |
| github.com/navidrome/navidrome | GET | /jellyfin/items/{itemId}/images/{type} | "/items/{itemId}/images/{type}" | server/jellyfin/images.go::getItemImage | server/jellyfin/api.go:92 |
| github.com/navidrome/navidrome | GET | /jellyfin/items/{itemId}/images/{type}/{index} | "/items/{itemId}/images/{type}/{index}" | server/jellyfin/images.go::getItemImage | server/jellyfin/api.go:93 |
| github.com/navidrome/navidrome | HEAD | /jellyfin/items/{itemId}/images/{type} | "/items/{itemId}/images/{type}" | server/jellyfin/images.go::getItemImage | server/jellyfin/api.go:94 |
| github.com/navidrome/navidrome | HEAD | /jellyfin/items/{itemId}/images/{type}/{index} | "/items/{itemId}/images/{type}/{index}" | server/jellyfin/images.go::getItemImage | server/jellyfin/api.go:95 |
| github.com/navidrome/navidrome | GET | /jellyfin/system/info | "/system/info" | server/jellyfin/system.go::getSystemInfo | server/jellyfin/api.go:104 |
| github.com/navidrome/navidrome | GET | /jellyfin/system/endpoint | "/system/endpoint" | server/jellyfin/system.go::getEndpointInfo | server/jellyfin/api.go:105 |
| github.com/navidrome/navidrome | GET | /jellyfin/userviews | "/userviews" | server/jellyfin/users.go::getUserViews | server/jellyfin/api.go:106 |
| github.com/navidrome/navidrome | GET | /jellyfin/users/{userId}/views | "/users/{userId}/views" | server/jellyfin/users.go::getUserViews | server/jellyfin/api.go:107 |
| github.com/navidrome/navidrome | GET | /jellyfin/users/me | "/users/me" | server/jellyfin/users.go::getCurrentUser | server/jellyfin/api.go:108 |
| github.com/navidrome/navidrome | GET | /jellyfin/users/{userId} | "/users/{userId}" | server/jellyfin/users.go::getCurrentUser | server/jellyfin/api.go:109 |
| github.com/navidrome/navidrome | POST | /jellyfin/quickconnect/authorize | "/quickconnect/authorize" | server/jellyfin/quickconnect.go::quickConnectAuthorize | server/jellyfin/api.go:115 |
| github.com/navidrome/navidrome | GET | /jellyfin/items | "/items" | server/jellyfin/items.go::getItems | server/jellyfin/api.go:123 |
| github.com/navidrome/navidrome | GET | /jellyfin/users/{userId}/items | "/users/{userId}/items" | server/jellyfin/items.go::getItems | server/jellyfin/api.go:124 |
| github.com/navidrome/navidrome | GET | /jellyfin/items/latest | "/items/latest" | server/jellyfin/items.go::getLatest | server/jellyfin/api.go:125 |
| github.com/navidrome/navidrome | GET | /jellyfin/users/{userId}/items/latest | "/users/{userId}/items/latest" | server/jellyfin/items.go::getLatest | server/jellyfin/api.go:126 |
| github.com/navidrome/navidrome | GET | /jellyfin/artists | "/artists" | server/jellyfin/browsing.go::getArtists | server/jellyfin/api.go:127 |
| github.com/navidrome/navidrome | GET | /jellyfin/artists/albumartists | "/artists/albumartists" | server/jellyfin/browsing.go::getAlbumArtists | server/jellyfin/api.go:128 |
| github.com/navidrome/navidrome | GET | /jellyfin/playlists/{playlistId}/items | "/playlists/{playlistId}/items" | server/jellyfin/playlists.go::getPlaylistItems | server/jellyfin/api.go:129 |
| github.com/navidrome/navidrome | GET | /jellyfin/items/{itemId} | "/items/{itemId}" | server/jellyfin/items.go::getItem | server/jellyfin/api.go:132 |
| github.com/navidrome/navidrome | GET | /jellyfin/users/{userId}/items/{itemId} | "/users/{userId}/items/{itemId}" | server/jellyfin/items.go::getItem | server/jellyfin/api.go:133 |
| github.com/navidrome/navidrome | DELETE | /jellyfin/items/{itemId} | "/items/{itemId}" | server/jellyfin/items.go::deleteItem | server/jellyfin/api.go:134 |
| github.com/navidrome/navidrome | POST | /jellyfin/userfavoriteitems/{itemId} | "/userfavoriteitems/{itemId}" | server/jellyfin/annotations.go::markFavorite | server/jellyfin/api.go:138 |
| github.com/navidrome/navidrome | DELETE | /jellyfin/userfavoriteitems/{itemId} | "/userfavoriteitems/{itemId}" | server/jellyfin/annotations.go::unmarkFavorite | server/jellyfin/api.go:139 |
| github.com/navidrome/navidrome | POST | /jellyfin/users/{userId}/favoriteitems/{itemId} | "/users/{userId}/favoriteitems/{itemId}" | server/jellyfin/annotations.go::markFavorite | server/jellyfin/api.go:140 |
| github.com/navidrome/navidrome | DELETE | /jellyfin/users/{userId}/favoriteitems/{itemId} | "/users/{userId}/favoriteitems/{itemId}" | server/jellyfin/annotations.go::unmarkFavorite | server/jellyfin/api.go:141 |
| github.com/navidrome/navidrome | POST | /jellyfin/useritems/{itemId}/rating | "/useritems/{itemId}/rating" | server/jellyfin/annotations.go::setRating | server/jellyfin/api.go:142 |
| github.com/navidrome/navidrome | DELETE | /jellyfin/useritems/{itemId}/rating | "/useritems/{itemId}/rating" | server/jellyfin/annotations.go::removeRating | server/jellyfin/api.go:143 |
| github.com/navidrome/navidrome | POST | /jellyfin/users/{userId}/items/{itemId}/rating | "/users/{userId}/items/{itemId}/rating" | server/jellyfin/annotations.go::setRating | server/jellyfin/api.go:144 |
| github.com/navidrome/navidrome | DELETE | /jellyfin/users/{userId}/items/{itemId}/rating | "/users/{userId}/items/{itemId}/rating" | server/jellyfin/annotations.go::removeRating | server/jellyfin/api.go:145 |
| github.com/navidrome/navidrome | GET | /jellyfin/useritems/{itemId}/userdata | "/useritems/{itemId}/userdata" | server/jellyfin/annotations.go::getUserItemData | server/jellyfin/api.go:149 |
| github.com/navidrome/navidrome | GET | /jellyfin/users/{userId}/items/{itemId}/userdata | "/users/{userId}/items/{itemId}/userdata" | server/jellyfin/annotations.go::getUserItemData | server/jellyfin/api.go:150 |
| github.com/navidrome/navidrome | POST | /jellyfin/useritems/{itemId}/userdata | "/useritems/{itemId}/userdata" | server/jellyfin/annotations.go::updateUserItemData | server/jellyfin/api.go:151 |
| github.com/navidrome/navidrome | POST | /jellyfin/users/{userId}/items/{itemId}/userdata | "/users/{userId}/items/{itemId}/userdata" | server/jellyfin/annotations.go::updateUserItemData | server/jellyfin/api.go:152 |
| github.com/navidrome/navidrome | GET | /jellyfin/artists/{itemId}/similar | "/artists/{itemId}/similar" | server/jellyfin/similar.go::getSimilarArtists | server/jellyfin/api.go:154 |
| github.com/navidrome/navidrome | GET | /jellyfin/items/{itemId}/similar | "/items/{itemId}/similar" | server/jellyfin/similar.go::getSimilarItems | server/jellyfin/api.go:155 |
| github.com/navidrome/navidrome | GET | /jellyfin/albums/{itemId}/similar | "/albums/{itemId}/similar" | server/jellyfin/similar.go::getSimilarAlbums | server/jellyfin/api.go:156 |
| github.com/navidrome/navidrome | GET | /jellyfin/items/{itemId}/instantmix | "/items/{itemId}/instantmix" | server/jellyfin/similar.go::getInstantMix | server/jellyfin/api.go:157 |
| github.com/navidrome/navidrome | GET | /jellyfin/songs/{itemId}/instantmix | "/songs/{itemId}/instantmix" | server/jellyfin/similar.go::getInstantMix | server/jellyfin/api.go:158 |
| github.com/navidrome/navidrome | GET | /jellyfin/albums/{itemId}/instantmix | "/albums/{itemId}/instantmix" | server/jellyfin/similar.go::getInstantMix | server/jellyfin/api.go:159 |
| github.com/navidrome/navidrome | GET | /jellyfin/artists/{itemId}/instantmix | "/artists/{itemId}/instantmix" | server/jellyfin/similar.go::getInstantMix | server/jellyfin/api.go:160 |
| github.com/navidrome/navidrome | GET | /jellyfin/playlists/{itemId}/instantmix | "/playlists/{itemId}/instantmix" | server/jellyfin/similar.go::getInstantMix | server/jellyfin/api.go:161 |
| github.com/navidrome/navidrome | GET | /jellyfin/artists/instantmix | "/artists/instantmix" | server/jellyfin/similar.go::getInstantMixByQuery | server/jellyfin/api.go:162 |
| github.com/navidrome/navidrome | GET | /jellyfin/musicgenres/instantmix | "/musicgenres/instantmix" | server/jellyfin/similar.go::getInstantMixByQuery | server/jellyfin/api.go:163 |
| github.com/navidrome/navidrome | GET | /jellyfin/genres | "/genres" | server/jellyfin/browsing.go::getGenres | server/jellyfin/api.go:164 |
| github.com/navidrome/navidrome | GET | /jellyfin/musicgenres | "/musicgenres" | server/jellyfin/browsing.go::getGenres | server/jellyfin/api.go:165 |
| github.com/navidrome/navidrome | GET | /jellyfin/studios | "/studios" | server/jellyfin/browsing.go::getStudios | server/jellyfin/api.go:166 |
| github.com/navidrome/navidrome | GET | /jellyfin/items/filters | "/items/filters" | server/jellyfin/browsing.go::getQueryFiltersLegacy | server/jellyfin/api.go:167 |
| github.com/navidrome/navidrome | POST | /jellyfin/playlists | "/playlists" | server/jellyfin/playlists.go::createPlaylist | server/jellyfin/api.go:169 |
| github.com/navidrome/navidrome | GET | /jellyfin/playlists/{playlistId} | "/playlists/{playlistId}" | server/jellyfin/playlists.go::getPlaylist | server/jellyfin/api.go:170 |
| github.com/navidrome/navidrome | POST | /jellyfin/playlists/{playlistId} | "/playlists/{playlistId}" | server/jellyfin/playlists.go::updatePlaylist | server/jellyfin/api.go:171 |
| github.com/navidrome/navidrome | POST | /jellyfin/playlists/{playlistId}/items | "/playlists/{playlistId}/items" | server/jellyfin/playlists.go::addToPlaylist | server/jellyfin/api.go:172 |
| github.com/navidrome/navidrome | DELETE | /jellyfin/playlists/{playlistId}/items | "/playlists/{playlistId}/items" | server/jellyfin/playlists.go::removeFromPlaylist | server/jellyfin/api.go:173 |
| github.com/navidrome/navidrome | POST | /jellyfin/playlists/{playlistId}/items/{entryId}/move/{newIndex} | "/playlists/{playlistId}/items/{entryId}/move/{newIndex}" | server/jellyfin/playlists.go::movePlaylistItem | server/jellyfin/api.go:174 |
| github.com/navidrome/navidrome | GET | /jellyfin/playlists/{playlistId}/users | "/playlists/{playlistId}/users" | server/jellyfin/playlists.go::getPlaylistUsers | server/jellyfin/api.go:175 |
| github.com/navidrome/navidrome | GET | /jellyfin/playlists/{playlistId}/users/{userId} | "/playlists/{playlistId}/users/{userId}" | server/jellyfin/playlists.go::getPlaylistUser | server/jellyfin/api.go:176 |
| github.com/navidrome/navidrome | POST | /jellyfin/items/{itemId}/images/{type} | "/items/{itemId}/images/{type}" | server/jellyfin/images.go::postItemImage | server/jellyfin/api.go:180 |
| github.com/navidrome/navidrome | DELETE | /jellyfin/items/{itemId}/images/{type} | "/items/{itemId}/images/{type}" | server/jellyfin/images.go::deleteItemImage | server/jellyfin/api.go:181 |
| github.com/navidrome/navidrome | GET | /jellyfin/audio/{itemId}/stream | "/audio/{itemId}/stream" | server/jellyfin/stream.go::streamAudio | server/jellyfin/api.go:183 |
| github.com/navidrome/navidrome | GET | /jellyfin/audio/{itemId}/stream.{container} | "/audio/{itemId}/stream.{container}" | server/jellyfin/stream.go::streamAudio | server/jellyfin/api.go:184 |
| github.com/navidrome/navidrome | GET | /jellyfin/audio/{itemId}/universal | "/audio/{itemId}/universal" | server/jellyfin/stream.go::streamUniversal | server/jellyfin/api.go:185 |
| github.com/navidrome/navidrome | HEAD | /jellyfin/audio/{itemId}/stream | "/audio/{itemId}/stream" | server/jellyfin/stream.go::streamAudio | server/jellyfin/api.go:187 |
| github.com/navidrome/navidrome | HEAD | /jellyfin/audio/{itemId}/stream.{container} | "/audio/{itemId}/stream.{container}" | server/jellyfin/stream.go::streamAudio | server/jellyfin/api.go:188 |
| github.com/navidrome/navidrome | HEAD | /jellyfin/audio/{itemId}/universal | "/audio/{itemId}/universal" | server/jellyfin/stream.go::streamUniversal | server/jellyfin/api.go:189 |
| github.com/navidrome/navidrome | GET | /jellyfin/audio/{itemId}/main.m3u8 | "/audio/{itemId}/main.m3u8" | server/jellyfin/stream.go::streamHls | server/jellyfin/api.go:190 |
| github.com/navidrome/navidrome | GET | /jellyfin/items/{itemId}/playbackinfo | "/items/{itemId}/playbackinfo" | server/jellyfin/stream.go::getPlaybackInfo | server/jellyfin/api.go:191 |
| github.com/navidrome/navidrome | POST | /jellyfin/items/{itemId}/playbackinfo | "/items/{itemId}/playbackinfo" | server/jellyfin/stream.go::getPlaybackInfo | server/jellyfin/api.go:192 |
| github.com/navidrome/navidrome | GET | /jellyfin/livetv/channels | "/livetv/channels" | server/jellyfin/livetv.go::getLiveTvChannels | server/jellyfin/api.go:193 |
| github.com/navidrome/navidrome | GET | /jellyfin/audio/{itemId}/lyrics | "/audio/{itemId}/lyrics" | server/jellyfin/lyrics.go::getLyrics | server/jellyfin/api.go:194 |
| github.com/navidrome/navidrome | GET | /jellyfin/items/{itemId}/file | "/items/{itemId}/file" | server/jellyfin/stream.go::streamFile | server/jellyfin/api.go:197 |
| github.com/navidrome/navidrome | GET | /jellyfin/items/{itemId}/download | "/items/{itemId}/download" | server/jellyfin/stream.go::streamFile | server/jellyfin/api.go:198 |
| github.com/navidrome/navidrome | HEAD | /jellyfin/items/{itemId}/file | "/items/{itemId}/file" | server/jellyfin/stream.go::streamFile | server/jellyfin/api.go:199 |
| github.com/navidrome/navidrome | HEAD | /jellyfin/items/{itemId}/download | "/items/{itemId}/download" | server/jellyfin/stream.go::streamFile | server/jellyfin/api.go:200 |
| github.com/navidrome/navidrome | POST | /jellyfin/sessions/playing | "/sessions/playing" | server/jellyfin/sessions.go::reportPlaybackStart | server/jellyfin/api.go:202 |
| github.com/navidrome/navidrome | POST | /jellyfin/sessions/playing/progress | "/sessions/playing/progress" | server/jellyfin/sessions.go::reportPlaybackProgress | server/jellyfin/api.go:203 |
| github.com/navidrome/navidrome | POST | /jellyfin/sessions/playing/stopped | "/sessions/playing/stopped" | server/jellyfin/sessions.go::reportPlaybackStopped | server/jellyfin/api.go:204 |
| github.com/navidrome/navidrome | POST | /jellyfin/sessions/playing/ping | "/sessions/playing/ping" | server/jellyfin/sessions.go::acknowledge | server/jellyfin/api.go:205 |
| github.com/navidrome/navidrome | POST | /jellyfin/sessions/capabilities | "/sessions/capabilities" | server/jellyfin/sessions.go::acknowledge | server/jellyfin/api.go:206 |
| github.com/navidrome/navidrome | POST | /jellyfin/sessions/capabilities/full | "/sessions/capabilities/full" | server/jellyfin/sessions.go::acknowledge | server/jellyfin/api.go:207 |
| github.com/navidrome/navidrome | WS | /jellyfin/socket | "/socket" | server/jellyfin/socket.go::handleSocket | server/jellyfin/api.go:210 |
| github.com/navidrome/navidrome | GET | /jellyfin/audiomuseai/info | "/audiomuseai/info" | server/jellyfin/audiomuse.go::audioMuseInfo | server/jellyfin/api.go:212 |
| github.com/navidrome/navidrome | GET | /jellyfin/audiomuseai/health | "/audiomuseai/health" | server/jellyfin/audiomuse.go::audioMuseHealth | server/jellyfin/api.go:213 |
| github.com/navidrome/navidrome | GET | /jellyfin/audiomuseai/similar_tracks | "/audiomuseai/similar_tracks" | server/jellyfin/audiomuse.go::audioMuseSimilarTracks | server/jellyfin/api.go:214 |
| github.com/navidrome/navidrome | GET | /jellyfin/audiomuseai/find_path | "/audiomuseai/find_path" | server/jellyfin/audiomuse.go::audioMuseFindPath | server/jellyfin/api.go:215 |
| github.com/navidrome/navidrome | GET | /api/v1/auth/grants | "/auth/grants" | server/apiv1/auth_handlers.go::ListGrants | server/apiv1/api_gen.go:722 |
| github.com/navidrome/navidrome | DELETE | /api/v1/auth/grants/{id} | "/auth/grants/{id}" | server/apiv1/auth_handlers.go::RevokeGrant | server/apiv1/api_gen.go:725 |
| github.com/navidrome/navidrome | POST | /api/v1/auth/login | "/auth/login" | server/apiv1/auth_handlers.go::Login | server/apiv1/api_gen.go:728 |
| github.com/navidrome/navidrome | POST | /api/v1/auth/logout | "/auth/logout" | server/apiv1/auth_handlers.go::Logout | server/apiv1/api_gen.go:731 |
| github.com/navidrome/navidrome | POST | /api/v1/auth/password | "/auth/password" | server/apiv1/auth_handlers.go::ChangePassword | server/apiv1/api_gen.go:734 |
| github.com/navidrome/navidrome | POST | /api/v1/auth/setup | "/auth/setup" | server/apiv1/auth_handlers.go::SetupFirstAdmin | server/apiv1/api_gen.go:737 |
| github.com/navidrome/navidrome | GET | /api/v1/capabilities | "/capabilities" | server/apiv1/server_handlers.go::GetCapabilities | server/apiv1/api_gen.go:740 |
| github.com/navidrome/navidrome | GET | /api/v1/server | "/server" | server/apiv1/server_handlers.go::GetServerInfo | server/apiv1/api_gen.go:743 |
| github.com/navidrome/navidrome | GET | /api/v1/openapi.json | "/openapi.json" | server/apiv1/spec.go::specHandler | server/apiv1/api.go:59 |
| github.com/navidrome/navidrome | GET | /api/v1/openapi.yaml | "/openapi.yaml" | server/apiv1/spec.go::specHandler | server/apiv1/api.go:60 |

## 10. Routes and their callers

| module | method | path | caller | handler | note |
| --- | --- | --- | --- | --- | --- |
| ui | POST | /auth/login | ui/src/authProvider.js:30 | server/auth.go::login |  |
| ui | POST | /auth/createAdmin | ui/src/authProvider.js:32 | server/auth.go::createAdmin |  |
| ui | GET | /api/events | ui/src/eventStream.js:12 | server/events/sse.go::ServeHTTP |  |
| ui | GET | /rest/stream | ui/src/subsonic/index.js:149 | server/subsonic/stream.go::Stream |  |
| ui | GET | /rest/reportPlayback | ui/src/subsonic/index.js:45 | server/subsonic/media_annotation.go::ReportPlayback |  |
| ui | GET | /rest/startScan | ui/src/subsonic/index.js:69 | server/subsonic/library_scanning.go::StartScan |  |
| ui | GET | /rest/getCoverArt | ui/src/subsonic/index.js:96 | server/subsonic/media_retrieval.go::GetCoverArt |  |
| ui | GET | /rest/getArtistInfo | ui/src/subsonic/index.js:119 | server/subsonic/browsing.go::GetArtistInfo |  |
| ui | GET | /rest/ping | ui/src/subsonic/index.js:42 | server/subsonic/system.go::Ping |  |
| ui | GET | /rest/star | ui/src/subsonic/index.js:60 | server/subsonic/media_annotation.go::Star |  |
| ui | GET | /rest/unstar | ui/src/subsonic/index.js:62 | server/subsonic/media_annotation.go::Unstar |  |
| ui | GET | /rest/setRating | ui/src/subsonic/index.js:64 | server/subsonic/media_annotation.go::SetRating |  |
| ui | GET | /rest/download | ui/src/subsonic/index.js:67 | server/subsonic/stream.go::Download |  |
| ui | GET | /rest/getScanStatus | ui/src/subsonic/index.js:71 | server/subsonic/library_scanning.go::GetScanStatus |  |
| ui | GET | /rest/getNowPlaying | ui/src/subsonic/index.js:73 | server/subsonic/album_lists.go::GetNowPlaying |  |
| ui | GET | /rest/getAvatar | ui/src/subsonic/index.js:77 | server/subsonic/media_retrieval.go::GetAvatar |  |
| ui | GET | /rest/getAlbumInfo | ui/src/subsonic/index.js:123 | server/subsonic/browsing.go::GetAlbumInfo |  |
| ui | GET | /rest/getSimilarSongs2 | ui/src/subsonic/index.js:127 | server/subsonic/browsing.go::GetSimilarSongs2 |  |
| ui | GET | /rest/getTopSongs | ui/src/subsonic/index.js:131 | server/subsonic/browsing.go::GetTopSongs |  |
| ui | GET | /rest/getTranscodeDecision | ui/src/subsonic/index.js:136 | server/subsonic/transcode.go::GetTranscodeDecision |  |
| ui | GET | /rest/getTranscodeStream | ui/src/transcode/decisionService.js:82 | server/subsonic/transcode.go::GetTranscodeStream |  |
| ui | * | /api/{resource} | ui/src/dataProvider/wrapperDataProvider.js:5 | server/nativeapi/native_api.go::rx |  |
| ui | PUT | /api/user/{id}/library | ui/src/dataProvider/wrapperDataProvider.js:106 | server/nativeapi/library.go::setUserLibraries |  |
| ui | POST | /api/playlist/{playlistId}/tracks | ui/src/dataProvider/wrapperDataProvider.js:223 | server/nativeapi/playlists.go::addToPlaylist |  |
| ui | GET | /api/song/{id}/playlists | ui/src/dataProvider/wrapperDataProvider.js:227 | server/nativeapi/playlists.go::getSongPlaylists |  |
| ui | GET | /api/quickconnect | ui/src/dataProvider/wrapperDataProvider.js:229 | server/nativeapi/quickconnect.go::lookupQuickConnect |  |
| ui | POST | /api/quickconnect/authorize | ui/src/dataProvider/wrapperDataProvider.js:231 | server/nativeapi/quickconnect.go::authorizeQuickConnect |  |
| ui | GET | /api/inspect | ui/src/dataProvider/wrapperDataProvider.js:235 | server/nativeapi/inspect.go::inspect |  |
| ui | POST | /api/metadata/{kind}/{id}/refresh | ui/src/dataProvider/wrapperDataProvider.js:239 | server/nativeapi/metadata.go::refreshMetadata |  |
| ui | GET | /api/playlist/{playlistId}/tracks | ui/src/dataProvider/wrapperDataProvider.js:254 | server/nativeapi/playlists.go::getPlaylist |  |
| ui | GET | /api/lastfm/link | ui/src/dataProvider/wrapperDataProvider.js:259 | adapters/lastfm/auth_router.go::getLinkStatus |  |
| ui | DELETE | /api/lastfm/link | ui/src/dataProvider/wrapperDataProvider.js:261 | adapters/lastfm/auth_router.go::unlink |  |
| ui | GET | /api/listenbrainz/link | ui/src/dataProvider/wrapperDataProvider.js:262 | adapters/listenbrainz/auth_router.go::getLinkStatus |  |
| ui | PUT | /api/listenbrainz/link | ui/src/dataProvider/wrapperDataProvider.js:264 | adapters/listenbrainz/auth_router.go::link |  |
| ui | DELETE | /api/listenbrainz/link | ui/src/dataProvider/wrapperDataProvider.js:269 | adapters/listenbrainz/auth_router.go::unlink |  |
| ui | POST | /api/plugin/rescan | ui/src/dataProvider/wrapperDataProvider.js:271 | server/nativeapi/plugin.go::rescanPlugins |  |
| ui | * | /(auth\|api\|rest\|backgrounds)/* | ui/vite.config.js:32 | server/server.go | development proxy from Vite on PORT to the Go server on PORT+100 |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| sqlite | opens navidrome.db with the go-sqlite3 driver | db/db.go:86 |
| sqlite | opens a plugin's kvstore.db | plugins/host_kvstore.go:65 |
| ffmpeg | spawns ffmpeg to transcode or extract artwork | core/ffmpeg/ffmpeg.go:160 |
| mpv | spawns mpv for a jukebox track | core/playback/mpv/mpv.go:48 |
| lastfm | Last.fm web service request (artist/album info, scrobble, session) | adapters/lastfm/client.go:232 |
| listenbrainz | authenticated ListenBrainz request (submit listens, validate token) | adapters/listenbrainz/client.go:181 |
| Deezer API | Deezer artist search and related requests | adapters/deezer/client.go:77 |
| Navidrome insights service | POST of the anonymous usage report | core/metrics/insights.go:118 |
| google.analytics | initializes react-ga with the configured tracking id | ui/src/App.jsx:57 |
| POEditor | export request for each language | .github/workflows/update-translations.sh:15 |
| POEditor | list of languages before pushing changed terms | .github/workflows/push-translations.sh:15 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| sqlite/user | SQLite table (goose migrations) | persistence/user_repository.go:58 | entità | core/auth/first_admin.go::CreateFirstAdmin, server/initial_setup.go::createInitialAdminUser, server/auth.go::handleLoginFromHeaders | server/auth.go::validateLogin, server/subsonic/middlewares.go::authenticate, server/jellyfin/auth.go::authenticateByName |
| sqlite/media_file | SQLite table (goose migrations) | persistence/mediafile_repository.go:85 | entità | scanner/phase_1_folders.go:433 | server/subsonic/stream.go:30, core/metrics/insights.go:322 |
| sqlite/album | SQLite table (goose migrations) | persistence/album_repository.go:105 | entità | scanner/phase_3_refresh_albums.go:106, core/external/provider.go:183 | server/subsonic/browsing.go::GetAlbum |
| sqlite/artist | SQLite table (goose migrations) | persistence/artist_repository.go:130 | entità | scanner/phase_1_folders.go:406, core/external/provider.go:283, server/nativeapi/artists.go:47 | server/subsonic/browsing.go::GetArtists |
| sqlite/folder | SQLite table (goose migrations) | persistence/folder_repository.go:83 | entità | scanner/phase_1_folders.go:393 | persistence/folder_repository.go |
| sqlite/annotation | SQLite table (goose migrations) | persistence/sql_annotations.go:21 | entità | core/scrobbler/play_tracker.go:514, server/subsonic/media_annotation.go::SetRating, server/subsonic/media_annotation.go::Star | persistence/sql_annotations.go |
| sqlite/scrobble_buffer | SQLite table (goose migrations) | persistence/scrobble_buffer_repository.go:34 | entità | core/scrobbler/buffered_scrobbler.go:100 | core/scrobbler/buffered_scrobbler.go:157 |
| sqlite/user_props | SQLite table (goose migrations) | persistence/user_props_repository.go:18 | entità | core/agents/session_keys.go:18 | core/agents/session_keys.go:22 |
| sqlite/playlist | SQLite table (goose migrations) | persistence/playlist_repository.go:55 | entità | core/playlists/import.go:159, core/playlists/import.go:258, core/playlists/playlists.go:174 | server/subsonic/playlists.go::GetPlaylists |
| sqlite/share | SQLite table (goose migrations) | persistence/share_repository.go:23 | entità | core/share.go:115 | server/public/handle_shares.go:36 |
| sqlite/player | SQLite table (goose migrations) | persistence/player_repository.go:24 | entità | core/players.go:83 | core/players.go::Register |
| sqlite/radio | SQLite table (goose migrations) | persistence/radio_repository.go:23 | entità | persistence/radio_repository.go:85, server/nativeapi/radios.go:51 | server/nativeapi/radios.go:38 |
| sqlite/library | SQLite table (goose migrations) | persistence/library_repository.go:40 | entità | persistence/library_repository.go:94 | scanner/scanner.go:83 |
| sqlite/plugin | SQLite table (goose migrations) | persistence/plugin_repository.go:20 | entità | plugins/manager.go:367 | persistence/plugin_repository.go |
| sqlite/property | SQLite table (goose migrations) | persistence/property_repository.go:18 | entità | scanner/scanner.go:126, server/initial_setup.go:33 | persistence/property_repository.go |
| sqlite/api_grant | SQLite table (goose migrations) | persistence/grant_repository.go:19 | entità | core/apiauth/service.go:109 | persistence/grant_repository.go |
| sqlite/artwork_queue | SQLite table (goose migrations) | persistence/artwork_queue_repository.go:28 | entità | core/artwork/worker.go::EnqueueMissingAll | core/artwork/worker.go:160 |
| sqlite/kvstore | per-plugin SQLite file kvstore.db | plugins/host_kvstore.go:64 | filesystem | plugins/host_kvstore.go | plugins/host_kvstore.go |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| conf/configuration.go:991, conf/configuration.go:1197, Dockerfile:209 | Port / ND_PORT / PORT | cmd/root.go:155 |
| conf/configuration.go:990 | Address / ND_ADDRESS | cmd/root.go:155 |
| Dockerfile:208 | ConfigFile / ND_CONFIGFILE | conf/configuration.go:1217 |
| conf/configuration.go:985, Dockerfile:206, .devcontainer/devcontainer.json:60 | MusicFolder / ND_MUSICFOLDER | conf/configuration.go:1202 |
| conf/configuration.go:987, Dockerfile:207, .devcontainer/devcontainer.json:61 | DataFolder / ND_DATAFOLDER | conf/configuration.go:394 |
| conf/configuration.go:41 | CacheFolder | conf/configuration.go:381, plugins/manager.go:120 |
| conf/configuration.go:386, conf/configuration.go:1125 | Plugins.Folder / Plugins.Enabled | cmd/root.go:442 |
| conf/configuration.go:1074 | Scanner.Schedule | cmd/root.go:170 |
| conf/configuration.go:1115, conf/configuration.go:1116 | Backup.Schedule / Backup.Path | cmd/root.go:273, db/backup.go:32 |
| conf/configuration.go:1058 | EnableScheduledDBAnalyze | cmd/root.go:308 |
| conf/configuration.go:1057, Makefile:8 | EnableInsightsCollector / ND_ENABLEINSIGHTSCOLLECTOR | cmd/root.go:342 |
| conf/configuration.go:1069 | Jukebox.Enabled | cmd/root.go:374 |
| conf/configuration.go:1109 | Jellyfin.Enabled | cmd/root.go:137 |
| conf/configuration.go:1142 | DevAPIv1 | cmd/root.go:140 |
| conf/configuration.go:1133 | DevEnableProfiler | cmd/root.go:149 |
| conf/configuration.go:1066, conf/configuration.go:1067 | Prometheus.Enabled / Prometheus.MetricsPath | cmd/root.go:143, cmd/root.go:147 |
| conf/configuration.go:1063, conf/configuration.go:1064 | ExtAuth.UserHeader / ExtAuth.TrustedSources | server/auth.go:185 |
| conf/configuration.go:1096 | Agents | core/agents/agents.go:108 |
| conf/configuration.go:1097, conf/configuration.go:1099, conf/configuration.go:1100 | LastFM.Enabled / LastFM.ApiKey / LastFM.Secret | cmd/root.go:131 |
| conf/configuration.go:1105, consts/consts.go:113 | ListenBrainz.Enabled / ListenBrainz.BaseURL | cmd/root.go:134, adapters/listenbrainz/agent.go:34 |
| conf/configuration.go:1052 | EnableSharing | server/nativeapi/native_api.go:81, server/subsonic/api.go:208 |
| conf/configuration.go:1035 | EnableGravatar | server/auth.go:76, server/subsonic/media_retrieval.go:24 |
| conf/configuration.go:998 | UILoginBackgroundURL | cmd/root.go:152, server/serve_index.go:48 |
| conf/configuration.go:1134 | DevAutoCreateAdminPassword | server/initial_setup.go:28 |
| core/metrics/insights.go:171 | ND_PLATFORM | core/metrics/insights.go:171 |
| ui/vite.config.js:5 | PORT (Vite dev server) | ui/vite.config.js:30, ui/vite.config.js:32 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | shell | runner | scope | needs | before | note | in_daodan | configured_in | env | interactive | also_in | evidence | whole_system | surface | ports | port | port_in | targets |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | github.com/navidrome/navidrome |  |  | . | go, test, -shuffle=on, -tags, netgo,sqlite_fts5, -race, -v, -covermode=atomic, -coverprofile=coverage.out, $(go list ./... \| grep -v '/plugins$') | ci | dichiarato | .github/workflows/pipeline.yml:168 | go test -shuffle=on -tags netgo,sqlite_fts5 -race -v | Runs every Go package of the server except the plugins package (522 *_test.go files, mostly Ginkgo suites) with the race detector and coverage. | yes | go test | unit | `{"tools": [{"name": "go", "at": ".github/workflows/pipeline.yml:158"}]}` | `[{"root": ".", "argv": ["go", "mod", "download"], "declared_in": ".github/workflows/pipeline.yml:163"}]` | The plugins package is excluded here and run by its own job. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/navidrome/navidrome |  |  | . | go, tool, ginkgo, -p, -race, -tags, netgo,sqlite_fts5, --cover, --covermode=atomic, --coverprofile=coverage.out, --output-dir=., ./plugins/ | ci | dichiarato | .github/workflows/pipeline.yml:206 | go tool ginkgo -p -race -tags netgo,sqlite_fts5 | Runs the plugin host suite, which compiles the test plugins of plugins/testdata to WebAssembly and loads them through Extism. |  | ginkgo | integration | `{"tools": [{"name": "go", "at": ".github/workflows/pipeline.yml:191"}]}` |  | The suite runs go build for each Go test plugin (plugins/testdata_builder_test.go:77) and cargo build for test-streams-rs (plugins/stream_integration_test.go:190). | not measured | plugins/plugins_suite_test.go:54 |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/navidrome/navidrome |  |  | . | go, test, -shuffle=on, -tags, netgo,sqlite_fts5, ./..., -v | ci | dichiarato | .github/workflows/pipeline.yml:319 | go test -shuffle=on -tags netgo,sqlite_fts5 ./... -v | Runs all Go packages, plugins included, on a Windows runner with FFmpeg on the PATH. |  | go test | unit | `{"tools": [{"name": "ffmpeg", "at": ".github/workflows/pipeline.yml:286"}, {"name": "gcc", "at": ".github/workflows/pipeline.yml:306"}]}` | `[{"root": ".", "argv": ["go", "mod", "download"], "declared_in": ".github/workflows/pipeline.yml:313"}]` |  | not measured |  | `{"CGO_ENABLED": "1"}` |  |  |  |  |  |  |  |  |  |
| tests | github.com/navidrome/navidrome |  |  | . | make, test | project | dichiarato | Makefile:57 | test: ##@Development Run Go tests | Runs go test -tags netgo,sqlite_fts5 on $(PKG), ./... by default. |  | go test | unit |  |  | PKG selects packages, e.g. make test PKG=./server. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/navidrome/navidrome |  |  | . | make, test-race | project | dichiarato | Makefile:68 | test-race: | Runs the Go tests with the race detector and shuffled order. |  | go test | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/navidrome/navidrome |  |  | . | make, watch | project | dichiarato | Makefile:52 | watch: | Runs ginkgo watch, re-running the Go tests when code changes. |  | ginkgo | unit |  |  |  | not measured |  |  | yes |  |  |  |  |  |  |  |  |
| tests | github.com/navidrome/navidrome |  |  | . | make, snapshots | project | dichiarato | Makefile:164 | snapshots: | Runs the Subsonic response suite with UPDATE_SNAPSHOTS=true to rewrite its snapshot files. |  | ginkgo | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/navidrome/navidrome |  |  | . | make, test-i18n | project | dichiarato | Makefile:76 | test-i18n: | Validates every translation file in resources/i18n. |  | validate-translations.sh | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/navidrome/navidrome |  |  | . | ./.github/workflows/validate-translations.sh, -v | ci | dichiarato | .github/workflows/pipeline.yml:378 | ./.github/workflows/validate-translations.sh -v | Validates the translation files in CI, after a jq syntax check of each file. |  | validate-translations.sh | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/navidrome/navidrome/plugins/cmd/ndpgen |  |  | plugins/cmd/ndpgen | go, test, -shuffle=on, -v | ci | dichiarato | .github/workflows/pipeline.yml:173 | go test -shuffle=on -v | Runs the ndpgen generator's Ginkgo suites. |  | ginkgo | unit | `{"tools": [{"name": "go", "at": ".github/workflows/pipeline.yml:158"}]}` |  |  | not measured |  |  |  | .github/workflows/pipeline.yml:325 |  |  |  |  |  |  |  |
| tests | github.com/navidrome/navidrome/plugins/cmd/ndpgen |  |  | . | make, test-ndpgen | project | dichiarato | Makefile:61 | test-ndpgen: | Runs go test in plugins/cmd/ndpgen. |  | go test | unit |  |  | The recipe line (Makefile:62) writes the package pattern as ./...... (six dots). | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/navidrome/navidrome/tools/ctxvariant |  |  | tools/ctxvariant | go, test, ./... | ci | dichiarato | .github/workflows/pipeline.yml:78 | for d in tools/*/; do (cd "$d" && go test ./...) | Tests the custom golangci-lint analyzer ctxvariant (one loop over tools/*). |  | go test | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/navidrome/navidrome/tools/sqltext |  |  | tools/sqltext | go, test, ./... | ci | dichiarato | .github/workflows/pipeline.yml:78 | for d in tools/*/; do (cd "$d" && go test ./...) | Tests the custom golangci-lint analyzer sqltext (one loop over tools/*). |  | go test | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/navidrome/navidrome/plugins/pdk/go |  |  | plugins/pdk/go | go, test, ./... | convention | dichiarato | plugins/pdk/go/go.mod:1 | module github.com/navidrome/navidrome/plugins/pdk/go | Runs the Go plugin development kit's tests; no workflow or Makefile runs them. |  | go test | unit |  |  |  | not measured |  |  |  |  | plugins/pdk/go/pdk/example_test.go |  |  |  |  |  |  |
| tests | ui |  |  | ui | npm, test | ci | dichiarato | .github/workflows/pipeline.yml:355 | npm test | Runs the 99 Vitest component and reducer test files of the web UI in jsdom. |  | vitest | unit | `{"tools": [{"name": "node", "at": ".github/workflows/pipeline.yml:336"}], "env": [{"name": "NODE_OPTIONS", "at": ".github/workflows/pipeline.yml:333"}]}` | `[{"root": "ui", "argv": ["npm", "ci"], "declared_in": ".github/workflows/pipeline.yml:345"}]` |  | not measured | ui/vite.config.js:44 |  |  |  |  |  |  |  |  |  |  |
| tests | ui |  |  | ui | npm, test | project | dichiarato | ui/package.json:10 | "test": "vitest --watch=false" | Runs the Vitest suite once. |  | vitest | unit |  |  |  | not measured | ui/vite.config.js:44 |  |  |  |  |  |  |  |  |  |  |
| tests | ui |  |  | ui | npm, run, test:coverage | project | dichiarato | ui/package.json:11 | vitest run --coverage --watch=false | Runs the Vitest suite once with coverage. |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | ui |  |  | ui | npm, run, test:watch | project | dichiarato | ui/package.json:9 | "test:watch": "vitest" | Runs Vitest in watch mode. |  | vitest | unit |  |  |  | not measured |  |  | yes |  |  |  |  |  |  |  |  |
| tests | ui |  |  | . | make, test-js | project | dichiarato | Makefile:72 | test-js: | Runs npm run test in ui. |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | make, testall | project | dichiarato | Makefile:65 | testall: test test-ndpgen test-i18n test-js | Runs the Go tests, the ndpgen tests, the translation check and the UI tests. |  | go test, vitest | unit |  |  |  | not measured |  |  |  |  |  | yes |  |  |  |  |  |
| starts |  | Web UI |  | . | make, dev | project | dichiarato | Makefile:36 | dev: check_env | Starts the Vite dev server and the Go server with hot reload together through foreman and Procfile.dev. |  |  |  | `{"tools": [{"name": "go", "at": "Makefile:334"}, {"name": "node", "at": "Makefile:343"}]}` | `[{"root": ".", "argv": ["make", "setup"], "declared_in": "Makefile:31"}]` | foreman gives PORT 4533 to the first process and 4633 to the second; Vite proxies /auth, /api, /rest and /backgrounds to PORT+100. | not measured |  |  |  |  |  | yes | web | `[{"service": "JS (Vite)", "port": 4533, "port_in": "Makefile:37"}, {"service": "GO (navidrome)", "port": 4633, "port_in": "ui/vite.config.js:6"}]` |  |  |  |
| starts |  | Web UI | Makefile:36 | . | npx, foreman, -j, Procfile.dev, -p, 4533, start | project | dichiarato | Makefile:37 | npx foreman -j Procfile.dev -p 4533 start | Runs the two processes of Procfile.dev with foreman. |  |  |  |  |  |  | not measured |  |  |  |  |  | yes | web |  | 4533 | Makefile:37 |  |
| starts | ui | Web UI |  | . | sh, -c, cd ./ui && npm start | project | dichiarato | Procfile.dev:1 | sh -c "cd ./ui && npm start" | Starts the Vite dev server of the web UI (JS process of Procfile.dev). |  |  |  |  |  |  | not measured |  |  |  |  |  |  | web |  | 4533 | ui/vite.config.js:5 |  |
| starts | github.com/navidrome/navidrome |  |  | . | go, tool, reflex, -d, none, -c, reflex.conf | project | dichiarato | Procfile.dev:2 | go tool reflex -d none -c reflex.conf | Watches Go sources and restarts the server with go run on every change (GO process of Procfile.dev). |  |  |  | `{"env": [{"name": "PORT", "at": "conf/configuration.go:1197"}]}` |  | Hot reload uses reflex (a go tool of go.mod:145), not air. | not measured |  |  |  |  |  |  |  |  | 4633 | ui/vite.config.js:6 |  |
| starts | github.com/navidrome/navidrome |  | Procfile.dev:2 | . | go, run, -race, -tags, netgo,sqlite_fts5, . | project | dichiarato | reflex.conf:1 | go run -race -tags netgo,sqlite_fts5 . | Runs the server from source with the race detector; reflex re-runs it. |  |  |  |  |  | On its own it listens on Port (4533 by default); under foreman PORT is 4633. | not measured |  |  |  |  |  |  |  |  | 4533 | conf/configuration.go:991 |  |
| starts | github.com/navidrome/navidrome | Web UI |  | . | make, server | project | dichiarato | Makefile:40 | server: check_go_env buildjs | Builds the UI once, then runs the Go server with reflex hot reload, serving the embedded UI under /app. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | web |  | 4533 | conf/configuration.go:991 |  |
| starts | ui | Web UI |  | ui | npm, start | project | dichiarato | ui/package.json:6 | "start": "vite" | Starts the Vite dev server, proxying API calls to the Go server on PORT+100. |  |  |  | `{"commands": [{"name": "go tool reflex -d none -c reflex.conf", "at": "ui/vite.config.js:32"}]}` |  |  | not measured |  |  |  |  |  |  | web |  | 4533 | ui/vite.config.js:5 |  |
| starts | ui | Web UI |  | ui | npm, run, serve | project | dichiarato | ui/package.json:8 | "serve": "vite preview" | Serves the built UI bundle with vite preview. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | web |  |  |  |  |
| starts | github.com/navidrome/navidrome | Web UI |  | . | /app/navidrome | project | dichiarato | Dockerfile:216 | ENTRYPOINT ["/app/navidrome"] | Starts the server in the container image, with music in /music and data in /data. |  |  |  | `{"env": [{"name": "ND_MUSICFOLDER", "at": "Dockerfile:206"}, {"name": "ND_DATAFOLDER", "at": "Dockerfile:207"}, {"name": "ND_CONFIGFILE", "at": "Dockerfile:208"}, {"name": "ND_PORT", "at": "Dockerfile:209"}]}` |  | The final image's WORKDIR is /app (Dockerfile:213). | not measured |  |  |  |  |  |  | web |  | 4533 | Dockerfile:209 |  |
| starts | github.com/navidrome/navidrome |  | Makefile:40 | . | go, tool, reflex, -d, none, -c, reflex.conf | project | dichiarato | Makefile:41 | go tool reflex -d none -c reflex.conf | The recipe of make server: watches Go sources and restarts the server, which listens on Port (4533 by default). |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | 4533 | conf/configuration.go:991 |  |
| starts |  | Web UI |  | contrib/docker-compose | docker, compose, up | project | dichiarato | contrib/docker-compose/docker-compose.yml:8 | navidrome: | Starts the published deluan/navidrome image with a named data volume. |  |  |  |  |  | The music volume is commented out (line 18). | not measured |  |  |  |  |  | yes | web |  | 4533 | contrib/docker-compose/docker-compose.yml:15 |  |
| starts |  | Web UI |  | contrib/docker-compose | docker, compose, -f, docker-compose-caddy.yml, up | project | dichiarato | contrib/docker-compose/docker-compose-caddy.yml:9 | caddy: | Starts the published deluan/navidrome image behind Caddy 2.6, which proxies the site to navidrome:4533 (Caddyfile:2). |  |  |  |  |  | The Caddyfile's site address https://your.website (line 1) is a placeholder to replace; the music volume is commented out (line 31). | not measured | contrib/docker-compose/Caddyfile:1 |  |  |  |  | yes | web | `[{"service": "caddy", "port": 443, "port_in": "contrib/docker-compose/docker-compose-caddy.yml:19"}, {"service": "navidrome", "port": 4533, "port_in": "contrib/docker-compose/docker-compose-caddy.yml:28"}]` |  |  |  |
| starts |  | Web UI |  | contrib/docker-compose | docker, compose, -f, docker-compose-traefik.yml, up | project | dichiarato | contrib/docker-compose/docker-compose-traefik.yml:9 | traefik: | Starts the published deluan/navidrome image behind Traefik 2.9 with a TLS-ALPN ACME resolver, routed by container labels (lines 45-51). |  |  |  | `{"env": [{"name": "ND_LOGLEVEL", "at": "contrib/docker-compose/docker-compose-traefik.yml:39"}, {"name": "ND_SESSIONTIMEOUT", "at": "contrib/docker-compose/docker-compose-traefik.yml:40"}]}` |  | Host(`foo.com`) (line 47) and the ACME e-mail (line 21) are placeholders; the Docker socket mount the docker provider (line 16) reads is commented out (line 27). | not measured |  |  |  |  |  | yes | web | `[{"service": "traefik", "port": 443, "port_in": "contrib/docker-compose/docker-compose-traefik.yml:24"}, {"service": "navidrome", "port": 4533, "port_in": "contrib/docker-compose/docker-compose-traefik.yml:36"}]` |  |  |  |
| starts | github.com/navidrome/navidrome | Web UI |  | . | make, docker-run | project | dichiarato | Makefile:243 | docker-run: | Runs a Navidrome image given as tag=<tag>, mounting the local data and music folders. |  |  |  |  |  | Usage: make docker-run tag=<tag>. | not measured |  |  |  |  |  |  | web |  | 4533 | Makefile:254 |  |
| builds | github.com/navidrome/navidrome |  |  | . | make, build | project | dichiarato | Makefile:187 | build: check_go_env buildjs | Builds the UI bundle, then the navidrome binary with the UI embedded. |  |  |  | `{"tools": [{"name": "go", "at": "Makefile:334"}, {"name": "node", "at": "Makefile:343"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/navidrome/navidrome |  | Makefile:187 | . | go, build, -ldflags=-X github.com/navidrome/navidrome/consts.gitSha=$(GIT_SHA) -X github.com/navidrome/navidrome/consts.gitTag=$(GIT_TAG), -tags=$(GO_BUILD_TAGS) | project | dichiarato | Makefile:188 | go build -ldflags= | Compiles the navidrome binary with the netgo,sqlite_fts5 tags and the version stamped in. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/navidrome/navidrome |  |  | . | make, debug-build | project | dichiarato | Makefile:194 | debug-build: check_go_env buildjs | Builds the binary without optimizations or inlining (-gcflags all=-N -l) for a debugger. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/navidrome/navidrome |  |  | . | go, build, -tags="${BUILD_TAGS}", -ldflags="-w -s -linkmode=external -extldflags '-latomic' -X github.com/navidrome/navidrome/consts.gitSha=${GIT_SHA} -X github.com/navidrome/navidrome/consts.gitTag=${GIT_TAG}", -o, /out/navidrome, . | project | dichiarato | Dockerfile:74 | go build -tags="${BUILD_TAGS}" -ldflags="-w -s | Cross-compiles the static binary for the Alpine image in the build-alpine stage. | yes |  |  |  | `[{"root": ".", "argv": ["go", "mod", "download"], "declared_in": "Dockerfile:60"}, {"root": ".", "argv": ["./release/build-tags.sh"], "declared_in": "Dockerfile:72"}]` | The trixie build stage compiles the release binaries the same way (Dockerfile:141). | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/navidrome/navidrome |  |  | . | make, docker-build | project | dichiarato | Makefile:215 | docker-build: | Cross-compiles binaries for the PLATFORMS list into ./binaries with the Dockerfile binary target. |  |  |  | `{"tools": [{"name": "docker buildx", "at": "Makefile:216"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/navidrome/navidrome |  |  | . | make, docker-image | project | dichiarato | Makefile:223 | docker-image: | Builds the container image tagged DOCKER_TAG (navidrome/navidrome:develop). |  |  |  | `{"tools": [{"name": "docker buildx", "at": "Makefile:227"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/navidrome/navidrome |  |  | . | make, docker-msi | project | dichiarato | Makefile:234 | docker-msi: | Cross-compiles the Windows binaries and builds MSI installers with a WiX container. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/navidrome/navidrome |  |  | . | make, package | project | dichiarato | Makefile:257 | package: docker-build | Builds snapshot binaries and packages for all platforms with GoReleaser, without publishing. |  |  |  | `{"tools": [{"name": "goreleaser", "at": "Makefile:258"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/navidrome/navidrome |  |  | . | release/wix/build_msi.sh, ${GITHUB_WORKSPACE}, amd64 | ci | dichiarato | .github/workflows/pipeline.yml:610 | release/wix/build_msi.sh ${GITHUB_WORKSPACE} amd64 | Builds the Windows MSI installer from the cross-compiled binaries (386 at line 609). |  |  |  | `{"tools": [{"name": "wixl", "at": ".github/workflows/pipeline.yml:602"}]}` |  |  | not measured |  | `{"GIT_TAG": "$GIT_TAG"}` |  | .github/workflows/pipeline.yml:609 |  |  |  |  |  |  |  |
| builds | ui |  |  | . | make, buildjs | project | dichiarato | Makefile:198 | buildjs: check_node_env ui/build/index.html | Builds the UI bundle into ui/build when a UI source changed. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | ui |  |  | ui | npm, run, build | ci | dichiarato | .github/workflows/pipeline.yml:360 | npm run build | Builds the UI bundle with Vite in CI. |  |  |  |  | `[{"root": "ui", "argv": ["npm", "ci"], "declared_in": ".github/workflows/pipeline.yml:345"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | ui |  |  | ui | npm, run, build | project | dichiarato | ui/package.json:7 | "build": "vite build" | Builds the UI bundle into ui/build. |  |  |  |  |  |  | not measured |  |  |  | Makefile:206 |  |  |  |  |  |  |  |
| builds | ui |  |  | . | npm, run, build, --, --outDir=/build | project | dichiarato | Dockerfile:39 | RUN npm run build -- --outDir=/build | Builds the UI bundle in the ui stage of the image. |  |  |  |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": "Dockerfile:35"}]` | The ui stage copies ui/package.json, ui/package-lock.json and ui/ into WORKDIR /app (Dockerfile:30-38). | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | ui |  |  | . | make, docker-buildjs | project | dichiarato | Makefile:201 | docker-buildjs: | Builds the UI bundle in Docker (ui-bundle target) and writes it to ui/build. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | crypto-ticker |  |  | plugins/examples/crypto-ticker | go, build, -buildmode=c-shared, -o, ../$@, . | project | dichiarato | plugins/examples/Makefile:78 | GOOS=wasip1 GOARCH=wasm go build -buildmode=c-shared | Compiles the example plugin to WebAssembly (tinygo instead when installed, line 76); make all-go packs it as crypto-ticker.ndp. |  |  |  |  |  |  | not measured |  | `{"GOOS": "wasip1", "GOARCH": "wasm"}` |  |  |  |  |  |  |  |  |  |
| builds | minimal-plugin |  |  | plugins/examples/minimal | go, build, -buildmode=c-shared, -o, ../$@, . | project | dichiarato | plugins/examples/Makefile:78 | GOOS=wasip1 GOARCH=wasm go build -buildmode=c-shared | Compiles the minimal example plugin to WebAssembly (tinygo when installed). |  |  |  |  |  |  | not measured |  | `{"GOOS": "wasip1", "GOARCH": "wasm"}` |  |  |  |  |  |  |  |  |  |
| builds | wikimedia-plugin |  |  | plugins/examples/wikimedia | go, build, -buildmode=c-shared, -o, ../$@, . | project | dichiarato | plugins/examples/Makefile:78 | GOOS=wasip1 GOARCH=wasm go build -buildmode=c-shared | Compiles the Wikimedia example plugin to WebAssembly (tinygo when installed). |  |  |  |  |  |  | not measured |  | `{"GOOS": "wasip1", "GOARCH": "wasm"}` |  |  |  |  |  |  |  |  |  |
| builds | discord-rich-presence-rs |  |  | plugins/examples/discord-rich-presence-rs | $(RUSTUP_CARGO), build, --release, --target, $(RUST_TARGET) | project | dichiarato | plugins/examples/Makefile:97 | build --release --target $(RUST_TARGET) | Compiles the Rust example plugin to WebAssembly; make all-rust packs it as an .ndp. |  |  |  |  |  |  | not measured |  | `{"CARGO_BUILD_RUSTC": "$(RUSTUP_RUSTC)"}` |  |  |  |  |  |  |  |  |  |
| builds | library-inspector-rs |  |  | plugins/examples/library-inspector-rs | $(RUSTUP_CARGO), build, --release, --target, $(RUST_TARGET) | project | dichiarato | plugins/examples/Makefile:97 | build --release --target $(RUST_TARGET) | Compiles the Rust example plugin to WebAssembly. |  |  |  |  |  |  | not measured |  | `{"CARGO_BUILD_RUSTC": "$(RUSTUP_RUSTC)"}` |  |  |  |  |  |  |  |  |  |
| builds | webhook-rs |  |  | plugins/examples/webhook-rs | $(RUSTUP_CARGO), build, --release, --target, $(RUST_TARGET) | project | dichiarato | plugins/examples/Makefile:97 | build --release --target $(RUST_TARGET) | Compiles the Rust example plugin to WebAssembly. |  |  |  |  |  |  | not measured |  | `{"CARGO_BUILD_RUSTC": "$(RUSTUP_RUSTC)"}` |  |  |  |  |  |  |  |  |  |
| builds | plugins/examples/coverartarchive-py |  |  | plugins/examples/coverartarchive-py | extism-py, plugin/__init__.py, -o, $(WASM_FILE) | project | dichiarato | plugins/examples/coverartarchive-py/Makefile:9 | extism-py plugin/__init__.py -o $(WASM_FILE) | Compiles the Python example plugin to WebAssembly with extism-py. |  |  |  | `{"tools": [{"name": "extism-py", "at": "plugins/examples/Makefile:86"}]}` |  |  | not measured |  |  |  | plugins/examples/Makefile:88 |  |  |  |  |  |  |  |
| builds | plugins/examples/nowplaying-py |  |  | plugins/examples/nowplaying-py | extism-py, plugin/__init__.py, -o, $(WASM_FILE) | project | dichiarato | plugins/examples/nowplaying-py/Makefile:9 | extism-py plugin/__init__.py -o $(WASM_FILE) | Compiles the Python example plugin to WebAssembly with extism-py. |  |  |  | `{"tools": [{"name": "extism-py", "at": "plugins/examples/Makefile:86"}]}` |  |  | not measured |  |  |  | plugins/examples/Makefile:88 |  |  |  |  |  |  |  |
| builds | test-scrobbler |  |  | plugins/testdata/test-scrobbler | go, build, -buildvcs=false, -buildmode=c-shared, -o, ../$@, . | project | dichiarato | plugins/testdata/Makefile:35 | GOOS=wasip1 GOARCH=wasm go build -buildvcs=false -buildmode=c-shared | Compiles a test plugin to WebAssembly; the same pattern rule builds each of the 19 Go modules of plugins/testdata (make all, line 9). |  |  |  |  |  | The plugin test suite runs the same go build itself (plugins/testdata_builder_test.go:77). | not measured |  | `{"GOOS": "wasip1", "GOARCH": "wasm"}` |  |  |  |  |  |  |  |  |  |
| builds | test-streams-rs |  |  | plugins/testdata/test-streams-rs | cargo, build, --release, --target, wasm32-wasip1 | project | dichiarato | plugins/stream_integration_test.go:190 | "build", "--release", "--target", "wasm32-wasip1" | The stream integration test compiles the Rust test plugin to WebAssembly with cargo. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/navidrome/navidrome/plugins/cmd/ndpgen |  |  | plugins/cmd/ndpgen | go, build, -o, ndpgen, . | ci | dichiarato | .github/workflows/pipeline.yml:174 | go build -o ndpgen . | Builds the ndpgen code generator binary in CI after its tests. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | crypto-ticker |  |  | plugins/examples | make, all | project | dichiarato | plugins/examples/Makefile:47 | all: all-go all-python all-rust | Builds every example plugin (Go, Python, Rust) and packs each as an .ndp file. |  |  |  |  |  | make all-go, all-python and all-rust (lines 49, 51, 53) build one language each. | not measured |  |  |  |  |  |  |  |  |  |  | crypto-ticker, minimal-plugin, wikimedia-plugin, plugins/examples/coverartarchive-py, plugins/examples/nowplaying-py, discord-rich-presence-rs, library-inspector-rs, webhook-rs |
| builds | test-scrobbler |  |  | plugins/testdata | make, all | project | dichiarato | plugins/testdata/Makefile:9 | all: $(PLUGINS:%=%.ndp) | Builds every Go test plugin (each folder with a go.mod) to WebAssembly and packs it as an .ndp file. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | partial-metadata-agent, test-artwork, test-cache-plugin, test-config, test-kvstore, test-library, test-lyrics, test-matcher, test-metadata-agent, test-scheduler, test-scrobble-retriever, test-scrobbler, test-sonic-similarity, test-storage-plugin, test-streams, test-subsonicapi-plugin, test-taskqueue, test-users, test-websocket |
| prepares | github.com/navidrome/navidrome |  |  | . | make, setup | project | dichiarato | Makefile:31 | setup: check_env download-deps install-golangci-lint setup-git | Downloads the Go modules, builds golangci-lint, installs the git hooks and runs npm ci in ui. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | github.com/navidrome/navidrome, ui |
| prepares | github.com/navidrome/navidrome |  | Makefile:324 | . | go, mod, download | project | dichiarato | Makefile:326 | @go mod download | Downloads the Go module dependencies (download-deps), then go mod tidy. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | ui |  | Makefile:31 | ui | npm, ci | project | dichiarato | Makefile:33 | @(cd ./ui && npm ci) | Installs the UI dependencies from package-lock.json. |  |  |  |  |  |  | not measured |  |  |  | Dockerfile:35 |  |  |  |  |  |  |  |
| prepares | ui |  |  | ui | npm, ci | ci | dichiarato | .github/workflows/pipeline.yml:345 | npm ci | Installs the UI dependencies in CI. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | ui |  |  | ui | bin/update-workbox.sh | project | dichiarato | ui/package.json:16 | "postinstall": "bin/update-workbox.sh" | npm postinstall hook run after every install of the UI dependencies. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/navidrome/navidrome |  |  | . | make, gen | project | dichiarato | Makefile:154 | gen: check_go_env api-gen | Regenerates the API v1 server code, runs go generate and regenerates the plugin PDKs and host wrappers with ndpgen. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | github.com/navidrome/navidrome, github.com/navidrome/navidrome/plugins/pdk/go, nd-pdk |
| prepares | github.com/navidrome/navidrome |  |  | . | go, generate, ./... | ci | dichiarato | .github/workflows/pipeline.yml:115 | go generate ./... | Runs go generate; CI then fails if generated code differs from the commit. |  |  |  |  | `[{"root": ".", "argv": ["make", "api-gen"], "declared_in": ".github/workflows/pipeline.yml:114"}]` |  | not measured |  |  |  | Makefile:155 |  |  |  |  |  |  |  |
| prepares | github.com/navidrome/navidrome/plugins/cmd/ndpgen |  | Makefile:154 | plugins/cmd/ndpgen | go, run, ., -shared-types, -input=../../types, -output=../../pdk, -go, -rust | project | dichiarato | Makefile:156 | go run . -shared-types -input=../../types -output=../../pdk -go -rust | Generates the shared plugin types for the Go and Rust PDKs. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | github.com/navidrome/navidrome/plugins/pdk/go, nd-pdk-types |
| prepares | github.com/navidrome/navidrome/plugins/cmd/ndpgen |  | Makefile:154 | plugins/cmd/ndpgen | go, run, ., -host-wrappers, -input=../../host, -package=host, -shared=../../types | project | dichiarato | Makefile:157 | go run . -host-wrappers -input=../../host | Generates the host function wrappers of the plugin host. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | github.com/navidrome/navidrome |
| prepares | github.com/navidrome/navidrome/plugins/cmd/ndpgen |  | Makefile:154 | plugins/cmd/ndpgen | go, run, ., -input=../../host, -output=../../pdk, -go, -rust, -shared=../../types | project | dichiarato | Makefile:158 | go run . -input=../../host -output=../../pdk -go -rust | Generates the host-service clients of the Go and Rust PDKs. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | github.com/navidrome/navidrome/plugins/pdk/go, nd-pdk-host |
| prepares | github.com/navidrome/navidrome/plugins/cmd/ndpgen |  | Makefile:154 | plugins/cmd/ndpgen | go, run, ., -capability-only, -input=../../capabilities, -output=../../pdk, -go, -rust, -shared=../../types | project | dichiarato | Makefile:159 | go run . -capability-only -input=../../capabilities | Generates the capability interfaces of the Go and Rust PDKs. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | github.com/navidrome/navidrome/plugins/pdk/go, nd-pdk-capabilities |
| prepares | github.com/navidrome/navidrome/plugins/cmd/ndpgen |  | Makefile:154 | plugins/cmd/ndpgen | go, run, ., -schemas, -input=../../capabilities, -shared=../../types | project | dichiarato | Makefile:160 | go run . -schemas -input=../../capabilities | Generates the JSON schemas of the plugin capabilities. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | github.com/navidrome/navidrome |
| prepares | github.com/navidrome/navidrome |  |  | . | make, api-gen | project | dichiarato | Makefile:116 | api-gen: api-bundle | Bundles the OpenAPI spec with vacuum and generates the API v1 server code with oapi-codegen. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/navidrome/navidrome |  | Makefile:116 | . | ./bin/oapi-codegen, -config, server/apiv1/oapi-codegen.yaml, api/bundled/openapi.json | project | dichiarato | Makefile:117 | ./bin/oapi-codegen -config server/apiv1/oapi-codegen.yaml | Generates server/apiv1/api_gen.go from the bundled OpenAPI spec. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/navidrome/navidrome |  |  | . | make, install-api-tools | project | dichiarato | Makefile:96 | install-api-tools: | Installs vacuum, oapi-codegen and oasdiff into ./bin with go install. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/navidrome/navidrome |  |  | . | make, wire | project | dichiarato | Makefile:150 | wire: check_go_env | Regenerates the Wire dependency-injection code. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/navidrome/navidrome |  |  | . | make, get-music | project | dichiarato | Makefile:262 | get-music: | Downloads sample albums from Navidrome's demo instance into ./music. |  |  |  |  |  | Its recipe writes the demo instance's credentials (see gaps). | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/navidrome/navidrome |  |  | . | make, migration-sql | project | dichiarato | Makefile:168 | migration-sql: | Creates an empty goose SQL migration in db/migrations (needs name=...). |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/navidrome/navidrome |  |  | . | make, migration-go | project | dichiarato | Makefile:173 | migration-go: | Creates an empty goose Go migration in db/migrations (needs name=...). |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | github.com/navidrome/navidrome/plugins/cmd/ndpgen |  | Makefile:154 | plugins/cmd/ndpgen | go, run, ., -shared-types, -input=../../types, -output=../../pdk, -go, -rust | project | dichiarato | Makefile:156 | go run . -shared-types -input=../../types -output=../../pdk -go -rust | Runs the ndpgen code generator CLI from source; make gen runs it five times with different modes (Makefile:156-160). |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | nd-pdk |  |  | plugins/pdk/rust/nd-pdk | cargo, build | convention | dichiarato | plugins/pdk/rust/nd-pdk/Cargo.toml:2 | name = "nd-pdk" | Compiles the crate; it has no tests of its own. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | nd-pdk-host |  |  | plugins/pdk/rust/nd-pdk-host | cargo, build | convention | dichiarato | plugins/pdk/rust/nd-pdk-host/Cargo.toml:2 | name = "nd-pdk-host" | Compiles the crate; it has no tests of its own. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | nd-pdk-types |  |  | plugins/pdk/rust/nd-pdk-types | cargo, build | convention | dichiarato | plugins/pdk/rust/nd-pdk-types/Cargo.toml:2 | name = "nd-pdk-types" | Compiles the crate; it has no tests of its own. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | nd-pdk-capabilities |  |  | plugins/pdk/rust/nd-pdk-capabilities | cargo, build | convention | dichiarato | plugins/pdk/rust/nd-pdk-capabilities/Cargo.toml:2 | name = "nd-pdk-capabilities" | Compiles the crate; it has no tests of its own. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | interactive | surface | port | port_in | before | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | github.com/navidrome/navidrome | Web UI | . | dlv, exec, ./navidrome | proposal | proposto | Runs the debug build under Delve. | The Makefile builds an unoptimized binary for remote debugging but declares no debugger; Delve is Go's debugger convention. | yes | web | 4533 | conf/configuration.go:991 | `[{"root": ".", "argv": ["make", "debug-build"], "declared_in": "Makefile:194"}]` | Makefile:195, conf/configuration.go:991 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PORT | Port of the process: the Go server binds it like Port, the Vite dev server listens on it and proxies to PORT+100; foreman assigns it in make dev. | no | github.com/navidrome/navidrome, ui | starts | conf/configuration.go:1197, ui/vite.config.js:5 | no | ui/vite.config.js:5 | `[{"where": "script", "at": "Makefile:37", "how": "literal"}]` |  |
| ND_PORT | HTTP port of the server (Port setting through the ND_ environment prefix). | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202 | no | conf/configuration.go:991 | `[{"where": "dockerfile", "at": "Dockerfile:209", "how": "literal"}]` |  |
| ND_MUSICFOLDER | Folder of the music library (./music by default, /music in the image, ./music in the dev container). | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202 | no | conf/configuration.go:985 | `[{"where": "dockerfile", "at": "Dockerfile:206", "how": "literal"}]` |  |
| ND_DATAFOLDER | Folder of the database, caches and plugins (. by default, /data in the image). | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202 | no | conf/configuration.go:987 | `[{"where": "dockerfile", "at": "Dockerfile:207", "how": "literal"}]` |  |
| ND_CONFIGFILE | Path of the TOML configuration file; without it navidrome.toml is looked up in the working folder. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1217 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:208", "how": "literal"}]` |  |
| ND_ENABLEINSIGHTSCOLLECTOR | Turns the anonymous usage report off; the Makefile exports false for every target. | no | github.com/navidrome/navidrome | tests, starts, builds | conf/configuration.go:1202 | no | conf/configuration.go:1057 | `[{"where": "script", "at": "Makefile:8", "how": "literal"}]` |  |
| ND_DEVAUTOCREATEADMINPASSWORD | Password of an admin user created automatically on a fresh database (development aid). | yes | github.com/navidrome/navidrome | starts, debug | conf/configuration.go:1202, server/initial_setup.go:28 | no | conf/configuration.go:1134 |  | admin account created at first start |
| ND_ADDRESS | Address the HTTP server listens on; default 0.0.0.0. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, cmd/root.go:155 | no | conf/configuration.go:990 |  |  |
| ND_LOGLEVEL | Log level; default info. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202 | no | conf/configuration.go:988 | `[{"where": "compose", "at": "contrib/docker-compose/docker-compose-traefik.yml:39", "how": "literal"}, {"where": "deployment", "at": "contrib/k8s/manifest.yml:48", "how": "literal"}]` |  |
| ND_SESSIONTIMEOUT | Session timeout set up by core/auth. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, core/auth/auth.go:42 | no | conf/configuration.go:994 | `[{"where": "compose", "at": "contrib/docker-compose/docker-compose-traefik.yml:40", "how": "literal"}, {"where": "deployment", "at": "contrib/k8s/manifest.yml:46", "how": "literal"}]` |  |
| ND_CACHEFOLDER | Cache folder; the plugin cache is its plugins subfolder. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, plugins/manager.go:120 | no | conf/configuration.go:986 |  |  |
| ND_UILOGINBACKGROUNDURL | Login background URL; a value starting with / mounts the backgrounds handler at that path. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, cmd/root.go:152 | no | conf/configuration.go:998 |  |  |
| ND_ENABLETRANSCODINGCONFIG | Makes /api/transcoding writable (POST, PUT, DELETE). | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, server/nativeapi/native_api.go:77 | no | conf/configuration.go:1001 | `[{"where": "deployment", "at": "contrib/k8s/manifest.yml:50", "how": "literal"}]` |  |
| ND_TRANSCODINGCACHESIZE | Size of the transcoding file cache; default 100MB. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, core/stream/media_streamer.go:271 | no | conf/configuration.go:1002 | `[{"where": "deployment", "at": "contrib/k8s/manifest.yml:52", "how": "literal"}]` |  |
| ND_ENABLEDOWNLOADS | Enables downloads, including the public share download route. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, server/public/public.go:50 | no | conf/configuration.go:1010 |  |  |
| ND_FFMPEGPATH | Path of the ffmpeg binary, used when set. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, core/ffmpeg/ffmpeg.go:606 | no | conf/configuration.go:1025 |  |  |
| ND_ENABLEFAVOURITES | Passed to the web UI configuration as enableFavourites. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, server/serve_index.go:53 | no | conf/configuration.go:1036 | `[{"where": "deployment", "at": "contrib/k8s/manifest.yml:56", "how": "literal"}]` |  |
| ND_ENABLESTARRATING | Passed to the web UI configuration as enableStarRating. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, server/serve_index.go:54 | no | conf/configuration.go:1037 | `[{"where": "deployment", "at": "contrib/k8s/manifest.yml:54", "how": "literal"}]` |  |
| ND_ENABLESHARING | Enables the share routes of the native API and of the public router. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, server/nativeapi/native_api.go:81 | no | conf/configuration.go:1052 |  |  |
| ND_SHAREURL | Base URL of public share links; empty uses the request's absolute URL. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, core/publicurl/publicurl.go:44 | no | conf/configuration.go:1053 |  |  |
| ND_GATRACKINGID | Passed to the web UI configuration as gaTrackingId. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, server/serve_index.go:66 | no | conf/configuration.go:1056 |  |  |
| ND_ENABLESCHEDULEDDBANALYZE | Runs the scheduled database analysis; default true. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, cmd/root.go:308 | no | conf/configuration.go:1058 |  |  |
| ND_PASSWORDENCRYPTIONKEY | Key that encrypts stored passwords; empty falls back to consts.DefaultEncryptionKey. | yes | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, core/auth/auth.go:200 | no | conf/configuration.go:1062 |  |  |
| ND_EXTAUTH_USERHEADER | Request header that carries the user name of external authentication. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, server/auth.go:205 | no | conf/configuration.go:1063 |  |  |
| ND_EXTAUTH_TRUSTEDSOURCES | Sources trusted to send the external-authentication header; empty turns it off. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, server/auth.go:197 | no | conf/configuration.go:1064 |  |  |
| ND_EXTAUTH_LOGOUTURL | Logout URL passed to the web UI configuration. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, server/serve_index.go:87 | no | conf/configuration.go:1065 |  |  |
| ND_PROMETHEUS_ENABLED | Mounts the Prometheus metrics handler; default false. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, cmd/root.go:143 | no | conf/configuration.go:1066 |  |  |
| ND_PROMETHEUS_METRICSPATH | Path of the metrics handler; default /metrics. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, cmd/root.go:147 | no | conf/configuration.go:1067 |  |  |
| ND_PROMETHEUS_PASSWORD | Password of the basic authentication on the metrics handler. | yes | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, core/metrics/prometheus.go:94 | no | conf/configuration.go:1068 |  |  |
| ND_SCANNER_ENABLED | Starts the scan watcher; default true. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, cmd/root.go:100 | no | conf/configuration.go:1073 |  |  |
| ND_SCANNER_SCHEDULE | Schedule of periodic library scans. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, cmd/root.go:170 | no | conf/configuration.go:1074 |  |  |
| ND_LASTFM_ENABLED | Mounts /api/lastfm; the Last.fm agent also needs the API key and secret. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, cmd/root.go:131, adapters/lastfm/agent.go:53 | no | conf/configuration.go:1097 |  |  |
| ND_LASTFM_APIKEY | Last.fm API key; with the secret it enables the Last.fm agent. | yes | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, adapters/lastfm/agent.go:53 | no | conf/configuration.go:1099 |  |  |
| ND_LASTFM_SECRET | Last.fm shared secret; with the API key it enables the Last.fm agent. | yes | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, adapters/lastfm/agent.go:53 | no | conf/configuration.go:1100 |  |  |
| ND_LISTENBRAINZ_ENABLED | Mounts /api/listenbrainz and enables the ListenBrainz agent. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, cmd/root.go:134, adapters/listenbrainz/agent.go:240 | no | conf/configuration.go:1105 |  |  |
| ND_JELLYFIN_ENABLED | Mounts the Jellyfin API at /jellyfin; default false. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, cmd/root.go:137 | no | conf/configuration.go:1109 |  |  |
| ND_JELLYFIN_AUTODISCOVERY | Starts Jellyfin auto-discovery when the Jellyfin API is enabled. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, cmd/root.go:361 | no | conf/configuration.go:1111 |  |  |
| ND_BACKUP_PATH | Folder of database backups. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, cmd/backup.go:86 | no | conf/configuration.go:1115 |  |  |
| ND_BACKUP_SCHEDULE | Schedule of automatic database backups. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, cmd/root.go:273 | no | conf/configuration.go:1116 |  |  |
| ND_PLUGINS_FOLDER | Folder the plugin manager loads plugins from. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, plugins/manager.go:127 | no | conf/configuration.go:1124 |  |  |
| ND_PLUGINS_ENABLED | Starts the plugin system; default true. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, plugins/manager.go:111 | no | conf/configuration.go:1125 |  |  |
| ND_DEVENABLEPROFILER | Mounts the profiler at /debug; default false. | no | github.com/navidrome/navidrome | starts, debug | conf/configuration.go:1202, cmd/root.go:149 | no | conf/configuration.go:1133 |  |  |
| ND_DEVAUTOLOGINUSERNAME | User name the server takes from configuration in place of a login. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, server/auth.go:236 | no | conf/configuration.go:1135 |  |  |
| ND_DEVAPIV1 | Mounts API v1 at /api/v1; default false. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, cmd/root.go:140 | no | conf/configuration.go:1142 |  |  |
| ND_BASEURL | Public base URL; parsed into BasePath, BaseHost and BaseScheme (conf/configuration.go:461-470). | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, conf/configuration.go:461 | no | conf/configuration.go:995 | `[{"where": "compose", "at": "contrib/docker-compose/docker-compose-traefik.yml:41", "how": "literal"}]` |  |
| ND_UIAPPENDREMIXERS | Shows remixers after the track artists in the UI. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, conf/configuration.go:105 | no | conf/configuration.go:1044 |  |  |
| ND_SCANNER_ARTISTSPLITEXCEPTIONS | Artist names never split by tag separators. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, conf/configuration.go:177 | no | conf/configuration.go:1079 |  |  |
| ND_SCANNER_GENRESEPARATORS | Deprecated: replaced by Tags.genre.Split. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, conf/configuration.go:178 | no | conf/configuration.go:1080 |  |  |
| ND_SCANNER_GROUPALBUMRELEASES | Deprecated: replaced by PID.Album. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, conf/configuration.go:179 | no | conf/configuration.go:1081 |  |  |
| ND_SCANNER_FOLLOWSYMLINKS | Follows symlinks when scanning directories; default true. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, conf/configuration.go:180 | no | conf/configuration.go:1082 |  |  |
| ND_SCANNER_IGNOREDOTFOLDERS | Skips folders whose name starts with a dot when scanning; default true. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, conf/configuration.go:181 | no | conf/configuration.go:1083 |  |  |
| ND_SCANNER_RESPECTNOMEDIA | Skips folders and subfolders that contain a .nomedia file. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, conf/configuration.go:182 | no | conf/configuration.go:1084 |  |  |
| ND_SCANNER_PURGEMISSING | When missing files are purged: never, always or full. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, conf/configuration.go:183 | no | conf/configuration.go:1085 |  |  |
| ND_JELLYFIN_MAXCONCURRENTSTREAMS | Bounds how many Jellyfin collection responses stream at once, each holding a database cursor. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:1202, conf/configuration.go:246 | no | conf/configuration.go:1147 |  |  |
| ND_SCANINTERVAL | Set by the Traefik compose file; at this commit scaninterval is only a command-line flag (cmd/root.go:480, 500) and no Options field reads it. | no |  | starts | contrib/docker-compose/docker-compose-traefik.yml:38 | no |  | `[{"where": "compose", "at": "contrib/docker-compose/docker-compose-traefik.yml:38", "how": "literal"}]` |  |
| ND_SCANSCHEDULE | Set by the Kubernetes manifest (image 0.49.3, line 40); at this commit no default or Options field has this key, the schedule is ND_SCANNER_SCHEDULE. | no |  | starts | contrib/k8s/manifest.yml:44 | no |  | `[{"where": "deployment", "at": "contrib/k8s/manifest.yml:44", "how": "literal"}]` |  |
| ND_PLATFORM | Self-declared app store or hosting provider sent in the insights report. | no | github.com/navidrome/navidrome | starts | core/metrics/insights.go:171 | no |  |  | platform field of the insights report |
| ND_SYSTEMD_PRIORITY_LOGGING | With JOURNAL_STREAM set, prefixes log lines with syslog priorities so journald assigns severities. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:407 | no |  |  | syslog priority prefixes on log lines |
| JOURNAL_STREAM | Set by systemd when stdout goes to the journal; checked together with ND_SYSTEMD_PRIORITY_LOGGING. | no | github.com/navidrome/navidrome | starts | conf/configuration.go:407 | no |  |  |  |
| NOLOG | Lowers the log level to errors in the test helpers. | no | github.com/navidrome/navidrome | tests | tests/init_tests.go:32 | no |  |  |  |
| UPDATE_SNAPSHOTS | Makes the Subsonic response suite rewrite its snapshot files. | no | github.com/navidrome/navidrome | tests | server/subsonic/responses/responses_suite_test.go:43 | no |  | `[{"where": "script", "at": "Makefile:165", "how": "literal"}]` |  |
| PKG | Go packages for make test and make test-race (./... by default). | no | github.com/navidrome/navidrome | tests | Makefile:58, Makefile:69 | no | Makefile:56 |  |  |
| EXTRA_BUILD_TAGS | Extra Go build tags appended to netgo,sqlite_fts5 by the Makefile. | no | github.com/navidrome/navidrome | tests, builds, starts | Makefile:5 | no |  |  |  |
| GIT_SHA | Commit stamped into consts.gitSha of the binary. | no | github.com/navidrome/navidrome | builds, release | Makefile:188, Dockerfile:62 | no | Makefile:11 | `[{"where": "ci", "at": ".github/workflows/pipeline.yml:403", "how": "reference"}, {"where": "ci", "at": ".github/workflows/pipeline.yml:433", "how": "reference"}]` |  |
| GIT_TAG | Version tag stamped into consts.gitTag and used for the MSI packages. | no | github.com/navidrome/navidrome | builds, release | Makefile:188, Dockerfile:63 | no | Makefile:12 | `[{"where": "ci", "at": ".github/workflows/pipeline.yml:404", "how": "reference"}, {"where": "ci", "at": ".github/workflows/pipeline.yml:434", "how": "reference"}, {"where": "ci", "at": ".github/workflows/pipeline.yml:606", "how": "reference"}]` |  |
| PLATFORMS | Target platforms of make docker-build. | no | github.com/navidrome/navidrome | builds, release | Makefile:217 | no | Makefile:20 | `[{"where": "script", "at": "Makefile:235", "how": "literal"}]` |  |
| IMAGE_PLATFORMS | Target platforms of make docker-image (the Linux subset by default). | no | github.com/navidrome/navidrome | builds | Makefile:228 | no | Makefile:19 |  |  |
| DOCKER_TAG | Tag of the image built by make docker-image. | no | github.com/navidrome/navidrome | builds | Makefile:231 | no | Makefile:21 |  |  |
| API_DIFF_BASE | Git ref the OpenAPI breaking-change check compares against. | no | github.com/navidrome/navidrome | tests | Makefile:121 | no | Makefile:27 | `[{"where": "ci", "at": ".github/workflows/pipeline.yml:128", "how": "reference"}]` |  |
| NODE_OPTIONS | Raises Node's heap size for the UI job in CI. | no | ui | tests, builds | .github/workflows/pipeline.yml:333 | no |  | `[{"where": "ci", "at": ".github/workflows/pipeline.yml:333", "how": "literal"}]` |  |
| CGO_ENABLED | Enables cgo, needed by go-sqlite3, for the Windows tests and the image build. | no | github.com/navidrome/navidrome | tests, builds | .github/workflows/pipeline.yml:318, Dockerfile:71 | no |  | `[{"where": "ci", "at": ".github/workflows/pipeline.yml:318", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:71", "how": "literal"}]` |  |
| BASE_REF | Base branch the migration check and the new //nolint gate compare against. | no | github.com/navidrome/navidrome | tests | .github/workflows/pipeline.yml:148, .github/workflows/check-new-nolint.sh:7 | no | .github/workflows/check-new-nolint.sh:7 | `[{"where": "ci", "at": ".github/workflows/pipeline.yml:148", "how": "reference"}, {"where": "ci", "at": ".github/workflows/nolint-gate.yml:30", "how": "reference"}]` |  |
| DOCKER_HUB_USERNAME | Docker Hub account that pushes the images; its presence enables the push jobs. | yes |  | release | .github/workflows/pipeline.yml:389, .github/workflows/pipeline.yml:420, .github/workflows/pipeline.yml:555 | no |  | `[{"where": "ci", "at": ".github/workflows/pipeline.yml:389", "how": "secret"}, {"where": "ci", "at": ".github/workflows/pipeline.yml:420", "how": "secret"}, {"where": "ci", "at": ".github/workflows/pipeline.yml:555", "how": "secret"}]` | Docker Hub publishing |
| DOCKER_HUB_PASSWORD | Docker Hub password or token for the image push. | yes |  | release | .github/workflows/pipeline.yml:421, .github/workflows/pipeline.yml:556 | no |  | `[{"where": "ci", "at": ".github/workflows/pipeline.yml:421", "how": "secret"}]` | Docker Hub publishing |
| DOCKER_HUB_REPO | Docker Hub repository of the published images. | no |  | release | .github/workflows/pipeline.yml:419, .github/workflows/pipeline.yml:532 | no |  | `[{"where": "ci", "at": ".github/workflows/pipeline.yml:419", "how": "variable"}]` |  |
| POEDITOR_APIKEY | POEditor API token for the translation import and push workflows. | yes |  | release | .github/workflows/update-translations.sh:42, .github/workflows/push-translations.sh:38 | yes |  | `[{"where": "ci", "at": ".github/workflows/update-translations.yml:16", "how": "secret"}, {"where": "ci", "at": ".github/workflows/push-translations.yml:29", "how": "secret"}]` |  |
| GITHUB_TOKEN | Token of the workflow: the prepare-docker action (lines 418, 514, 553), GoReleaser (line 650) and the artifact download of the coverage comment. | yes |  | release, tests | .github/workflows/pipeline.yml:418, .github/workflows/pipeline.yml:514, .github/workflows/pipeline.yml:553, .github/workflows/pipeline.yml:650, .github/workflows/coverage-on-pr.yml:34 | yes |  | `[{"where": "ci", "at": ".github/workflows/pipeline.yml:418", "how": "secret"}, {"where": "ci", "at": ".github/workflows/pipeline.yml:514", "how": "secret"}, {"where": "ci", "at": ".github/workflows/pipeline.yml:553", "how": "secret"}, {"where": "ci", "at": ".github/workflows/pipeline.yml:650", "how": "secret"}, {"where": "ci", "at": ".github/workflows/coverage-on-pr.yml:34", "how": "secret"}]` |  |
| GH_TOKEN | Token of the gh command: deletes digest artifacts (pipeline.yml:583-584) and checks the PR head (coverage-on-pr.yml:46). | yes |  | release, tests | .github/workflows/pipeline.yml:581, .github/workflows/coverage-on-pr.yml:39 | yes |  | `[{"where": "ci", "at": ".github/workflows/pipeline.yml:581", "how": "secret"}, {"where": "ci", "at": ".github/workflows/coverage-on-pr.yml:39", "how": "secret"}]` |  |
| IS_RELEASE | true when the run is for a tag ref. | no |  | release | .github/workflows/pipeline.yml:17 | no |  | `[{"where": "ci", "at": ".github/workflows/pipeline.yml:17", "how": "reference"}]` |  |
| COVERAGE_COMMENT | Selects which octocov section runs: false in the coverage job, true in the PR comment workflow. | no |  | tests | .octocov.yml:19, .octocov.yml:37 | no |  | `[{"where": "ci", "at": ".github/workflows/pipeline.yml:223", "how": "literal"}, {"where": "ci", "at": ".github/workflows/coverage-on-pr.yml:16", "how": "literal"}]` |  |
| FFMPEG_VERSION | FFmpeg version (7.1) downloaded for the Windows tests. | no |  | tests | .github/workflows/pipeline.yml:259 | no |  | `[{"where": "ci", "at": ".github/workflows/pipeline.yml:259", "how": "literal"}]` |  |
| FFMPEG_REPOSITORY | Repository of the Windows FFmpeg builds (navidrome/ffmpeg-windows-builds). | no |  | tests | .github/workflows/pipeline.yml:260 | no |  | `[{"where": "ci", "at": ".github/workflows/pipeline.yml:260", "how": "literal"}]` |  |
| IS_LINUX | true for linux/ platforms; gates the binary smoke test and the image push. | no |  | builds, release | .github/workflows/pipeline.yml:437, .github/workflows/pipeline.yml:444, .github/workflows/pipeline.yml:460 | no |  | `[{"where": "ci", "at": ".github/workflows/pipeline.yml:399", "how": "reference"}]` |  |
| IS_ARMV5 | true for linux/arm/v5, which gets no image. | no |  | release | .github/workflows/pipeline.yml:460 | no |  | `[{"where": "ci", "at": ".github/workflows/pipeline.yml:400", "how": "reference"}]` |  |
| IS_DOCKER_PUSH_CONFIGURED | Output of the check-push-enabled job; gates the image push. | no |  | release | .github/workflows/pipeline.yml:460 | no |  | `[{"where": "ci", "at": ".github/workflows/pipeline.yml:401", "how": "reference"}]` |  |
| DOCKER_BUILD_SUMMARY | Set to false for the Docker build steps of the build job. | no |  | builds | .github/workflows/pipeline.yml:402 | no |  | `[{"where": "ci", "at": ".github/workflows/pipeline.yml:402", "how": "literal"}]` |  |
| REGISTRY_IMAGE | ghcr.io image name of the repository, for the GHCR manifest job. | no |  | release | .github/workflows/pipeline.yml:499 | no |  | `[{"where": "ci", "at": ".github/workflows/pipeline.yml:499", "how": "reference"}]` |  |
| RELEASE_FLAGS | Extra GoReleaser flags; --skip=publish --snapshot for snapshot releases. | no |  | release | .github/workflows/pipeline.yml:648 | no |  | `[{"where": "ci", "at": ".github/workflows/pipeline.yml:642", "how": "literal"}]` |  |
| HEAD_SHA | Head commit of the run that produced the coverage artifact; checked against the PR head. | no |  | tests | .github/workflows/coverage-on-pr.yml:47 | no |  | `[{"where": "ci", "at": ".github/workflows/coverage-on-pr.yml:40", "how": "reference"}]` |  |
| GITHUB_PULL_REQUEST_NUMBER | Points octocov at the pull request of the coverage comment. | no |  | tests | .github/workflows/coverage-on-pr.yml:57 | no |  | `[{"where": "ci", "at": ".github/workflows/coverage-on-pr.yml:57", "how": "reference"}]` |  |
| OCTOCOV_GITHUB_REF | Merge ref of the pull request, for octocov. | no |  | tests | .github/workflows/coverage-on-pr.yml:58 | no |  | `[{"where": "ci", "at": ".github/workflows/coverage-on-pr.yml:58", "how": "reference"}]` |  |
| OCTOCOV_GITHUB_SHA | Head commit of the pull request, for octocov. | no |  | tests | .github/workflows/coverage-on-pr.yml:59 | no |  | `[{"where": "ci", "at": ".github/workflows/coverage-on-pr.yml:59", "how": "reference"}]` |  |
| OCTOCOV_GITHUB_RUN_ID | Run that produced the coverage profile, for octocov. | no |  | tests | .github/workflows/coverage-on-pr.yml:60 | no |  | `[{"where": "ci", "at": ".github/workflows/coverage-on-pr.yml:60", "how": "reference"}]` |  |
| POEDITOR_PROJECTID | POEditor project id of the UI translations. | yes |  | release | .github/workflows/update-translations.sh:43, .github/workflows/push-translations.sh:39 | yes |  | `[{"where": "ci", "at": ".github/workflows/update-translations.yml:15", "how": "secret"}, {"where": "ci", "at": ".github/workflows/push-translations.yml:30", "how": "secret"}]` |  |
| PAT | Personal access token that opens the translation update pull request. | yes |  | release | .github/workflows/update-translations.yml:29 | yes |  | `[{"where": "ci", "at": ".github/workflows/update-translations.yml:29", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | note | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/navidrome/navidrome | Login screen | form | Post("/login", login(s.ds)) | Username and password form; with ND_DEVAUTOCREATEADMINPASSWORD set, a fresh database gets an admin user named admin. | server/server.go:216 | server/auth.go:140 | `{"from": "seed", "env": ["ND_DEVAUTOCREATEADMINPASSWORD"], "at": "server/initial_setup.go:56", "user": "admin"}` | make dev, Sign in to the web UI | The user name comes from consts.DevInitialUserName (consts/consts.go:57). |  |
| github.com/navidrome/navidrome | Login screen | form | Post("/createAdmin", createAdmin(s.ds)) | On an empty database the UI asks for the first administrator's name and password (ui/src/authProvider.js:32) and creates that account. | server/server.go:222 | server/auth.go:118 | `{"from": "registration", "env": [], "at": "core/auth/first_admin.go:39"}` | make dev, Create the first administrator |  |  |
| github.com/navidrome/navidrome |  | token | validateCredentials(usr, pass, token, salt, jwt) | Subsonic clients sign each request with user name and password, salted token or JWT. | server/subsonic/middlewares.go:162 | server/subsonic/middlewares.go:106 | `{"from": "registration", "env": [], "at": "core/auth/first_admin.go:39"}` | Authenticate a Subsonic client |  |  |
| github.com/navidrome/navidrome |  | api key | func authenticateAPIKey( | OpenSubsonic clients may authenticate with an API key instead of credentials. | server/subsonic/middlewares.go:196 |  | `{"from": "registration", "env": []}` |  |  |  |
| github.com/navidrome/navidrome |  | token | FindByUsernameWithPassword(ctx, body.Username) | Jellyfin clients authenticate by name and password and receive an API token (only when Jellyfin is enabled). | server/jellyfin/auth.go:27 | server/jellyfin/auth.go:44 | `{"from": "registration", "env": []}` |  |  |  |
| github.com/navidrome/navidrome |  | token | rt.auth.Login(ctx, b.Username, b.Password | API v1 issues scoped tokens from a user name and password (only with DevAPIv1). | server/apiv1/auth_handlers.go:19 |  | `{"from": "registration", "env": []}` |  |  |  |
| github.com/navidrome/navidrome | Login screen | external provider | func UsernameFromExtAuthHeader(r *http.Request) string { | A trusted reverse proxy may pass the authenticated user name in a header (ExtAuth.UserHeader). | server/auth.go:185 | server/auth.go:364 | `{"from": "external", "env": []}` |  |  | Reverse proxy |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Example plugins (plugins/examples), the plugin development kits (plugins/pdk), the ndpgen generator, the test plugins (plugins/testdata) and the tools/ analyzers | Separate build units that run inside the Plugin manager as WebAssembly or only at development time; listed in packages, not mapped as nodes. |
| Plugin capabilities and host services (scrobbler, metadata agent, lyrics, sonic similarity, scheduler, task queue, websocket, Subsonic API, cache, config, users, library, artwork, streams) | Grouped in the Plugin manager node; their behaviour depends on the plugins installed. |
| Most of the 68 Subsonic endpoints and 92 Jellyfin route registrations (all listed in graph.json) (bookmarks, play queue, lyrics, internet radio, search, ratings, similar songs, instant mix, quick connect), plus the h501/h410 stubs | Represented by the API nodes and the flows that reach the data that matters; not every endpoint has its own flow. |
| Jellyfin UDP discovery on port 7359, profiling endpoints under /debug, the external scanner subprocess and the Windows MSI build | Secondary operational paths; cited in graph.json and commands.json where relevant. |
| MusicBrainz and Unsplash mentions | MusicBrainz appears only as outbound links on album and artist pages (ui/src/album/AlbumExternalLinks.jsx:44); Unsplash appears in comments and in a UI default (ui/src/config.js:10) that the page config from the server replaces with UILoginBackgroundURL (server/serve_index.go:48); no server-side call to either was found. |

### Of the graph

| what | class |
| --- | --- |
| All 68 working Subsonic endpoints of server/subsonic/api.go:97-223 are enumerated once, as /rest/<name>; each is also registered at /rest/<name>.view for any HTTP method (server/subsonic/api.go:295-296). Not enumerated: the 16 names answered with 501 Not Implemented (api.go:217, 226, 230-232: shares and jukebox when disabled, podcasts, user management) and the 7 answered with 410 Gone (api.go:235-237) | large_surface_not_enumerated |
| Jellyfin routes are matched case-insensitively (server/jellyfin/api.go:224 caseInsensitivePaths); all 92 registrations of api.go:68-215 are enumerated with their lowercase paths. The native /api/v1 routes are generated from api/openapi by oapi-codegen (server/apiv1/api_gen.go:721-744) | framework_routing |
| The react-admin data provider calls /api/<resource> generically (ui/src/dataProvider/wrapperDataProvider.js:5), and image upload and delete go to /api/<resource>/<id>/image for artist, playlist and radio (wrapperDataProvider.js:245, 252), so callers of those routes are not bound to one line per route. Subsonic and Jellyfin client apps are outside the repository, so the routes they call have no caller here | framework_routing |
| 178 configuration keys are set with viper.SetDefault in conf/configuration.go:985-1170 and read through AutomaticEnv with the ND_ prefix; 26 are listed | large_surface_not_enumerated |
| Tables scrobbles, playqueue, playlist_tracks, transcoding, tag, artwork and their readers are declared in persistence/*_repository.go and db/migrations but not listed as stores | large_surface_not_enumerated |
| The plugin host services (kvstore, cache, storage, scheduler, task queue, websocket, Subsonic API, users, library, artwork) expose functions to WebAssembly plugins through Extism; not enumerated as routes | large_surface_not_enumerated |
| Jellyfin client discovery listens on UDP port 7359 (server/jellyfin/discovery.go:21) when Jellyfin is enabled | other |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| github.com/navidrome/navidrome | The get-music target writes credentials of Navidrome's demo instance in its recipe (Makefile:265-268). | Credentials written in the Makefile instead of coming from a variable; lines cited, values not read. | secret_in_source |
| github.com/navidrome/navidrome | 178 settings have a default (viper.SetDefault, conf/configuration.go:985-1170) and each is read as ND_<KEY> with dots as underscores through AutomaticEnv (1199-1202); 52 are listed, the other 126 (UI options, artwork, Subsonic, transcoding, PID, inspect, search, matcher and most Dev* flags) are not. | Only settings whose reading code or field comment was read are listed; the purpose of the rest was not read in code. | not_established |
| github.com/navidrome/navidrome | consts.DefaultEncryptionKey (consts/consts.go:52) is a key written in the source; core/auth/auth.go:200 uses it to encrypt stored passwords when ND_PASSWORDENCRYPTIONKEY is empty. | Fallback key in code; line cited, value not read. | secret_in_source |
| github.com/navidrome/navidrome | make lint, lintall, format, api-lint, api-diff, install-golangci-lint, setup-git, pre-push, pre-push-go, release, wt, rm-wt, ls-wt, stop, clean, docker-platforms, help; CI golangci-lint, goimports and go mod tidy checks (.github/workflows/pipeline.yml:82-90), image publishing and goreleaser (pipeline.yml:645). | Lint, format, hooks and release commands are none of the five kinds. | other_kind |
| ui | npm run lint, prettier, check-formatting and type-check (ui/package.json:12-15); CI lint at pipeline.yml:350. | Lint and format commands are none of the five kinds. | other_kind |
| ui | No debug configuration for the Vite dev server. | No launch configuration or --inspect script exists. | no_debug |
| ui | No browser-driven test of the web UI; the Vitest files render components in jsdom. | No Playwright, Cypress or similar configuration in the repository. | no_ui_tests |
| nd-pdk | The Rust PDK crate has no tests. | No #[test] or #[cfg(test)] in plugins/pdk/rust/nd-pdk. | no_tests |
| nd-pdk-host | The Rust PDK crate has no tests. | No #[test] or #[cfg(test)] in plugins/pdk/rust/nd-pdk-host. | no_tests |
| nd-pdk-types | The Rust PDK crate has no tests. | No #[test] or #[cfg(test)] in plugins/pdk/rust/nd-pdk-types. | no_tests |
| nd-pdk-capabilities | The Rust PDK crate has no tests. | No #[test] or #[cfg(test)] in plugins/pdk/rust/nd-pdk-capabilities. | no_tests |
| crypto-ticker | The example plugin has no tests. | No *_test.go in plugins/examples/crypto-ticker. | no_tests |
| minimal-plugin | The example plugin has no tests. | No *_test.go in plugins/examples/minimal. | no_tests |
| wikimedia-plugin | The example plugin has no tests. | No *_test.go in plugins/examples/wikimedia. | no_tests |
| discord-rich-presence-rs | The example plugin has no tests. | No #[test] or #[cfg(test)] in the crate. | no_tests |
| library-inspector-rs | The example plugin has no tests. | No #[test] or #[cfg(test)] in the crate. | no_tests |
| webhook-rs | The example plugin has no tests. | No #[test] or #[cfg(test)] in the crate. | no_tests |
| plugins/examples/coverartarchive-py | The example plugin has no tests. | No Python test file; its Makefile has only build and clean (lines 6, 11). | no_tests |
| plugins/examples/nowplaying-py | The example plugin has no tests. | No Python test file; its Makefile has only build and clean. | no_tests |
| test-streams-rs | Fixture of the plugin suite, with no tests of its own. | Built with cargo by plugins/stream_integration_test.go:190. | no_tests |
| partial-metadata-agent | Fixture of the plugin suite, with no tests of its own. | Built and loaded by the plugin suite (plugins/testdata_builder_test.go:77). | no_tests |
| test-artwork | Fixture of the plugin suite, with no tests of its own. | Built and loaded by the plugin suite (plugins/testdata_builder_test.go:77). | no_tests |
| test-cache-plugin | Fixture of the plugin suite, with no tests of its own. | Built and loaded by the plugin suite (plugins/testdata_builder_test.go:77). | no_tests |
| test-config | Fixture of the plugin suite, with no tests of its own. | Built and loaded by the plugin suite (plugins/testdata_builder_test.go:77). | no_tests |
| test-kvstore | Fixture of the plugin suite, with no tests of its own. | Built and loaded by the plugin suite (plugins/testdata_builder_test.go:77). | no_tests |
| test-library | Fixture of the plugin suite, with no tests of its own. | Built and loaded by the plugin suite (plugins/testdata_builder_test.go:77). | no_tests |
| test-lyrics | Fixture of the plugin suite, with no tests of its own. | Built and loaded by the plugin suite (plugins/testdata_builder_test.go:77). | no_tests |
| test-matcher | Fixture of the plugin suite, with no tests of its own. | Built and loaded by the plugin suite (plugins/testdata_builder_test.go:77). | no_tests |
| test-metadata-agent | Fixture of the plugin suite, with no tests of its own. | Built and loaded by the plugin suite (plugins/testdata_builder_test.go:77). | no_tests |
| test-scheduler | Fixture of the plugin suite, with no tests of its own. | Built and loaded by the plugin suite (plugins/testdata_builder_test.go:77). | no_tests |
| test-scrobble-retriever | Fixture of the plugin suite, with no tests of its own. | Built and loaded by the plugin suite (plugins/testdata_builder_test.go:77). | no_tests |
| test-scrobbler | Fixture of the plugin suite, with no tests of its own. | Built and loaded by the plugin suite (plugins/testdata_builder_test.go:77). | no_tests |
| test-sonic-similarity | Fixture of the plugin suite, with no tests of its own. | Built and loaded by the plugin suite (plugins/testdata_builder_test.go:77). | no_tests |
| test-storage-plugin | Fixture of the plugin suite, with no tests of its own. | Built and loaded by the plugin suite (plugins/testdata_builder_test.go:77). | no_tests |
| test-streams | Fixture of the plugin suite, with no tests of its own. | Built and loaded by the plugin suite (plugins/testdata_builder_test.go:77). | no_tests |
| test-subsonicapi-plugin | Fixture of the plugin suite, with no tests of its own. | Built and loaded by the plugin suite (plugins/testdata_builder_test.go:77). | no_tests |
| test-taskqueue | Fixture of the plugin suite, with no tests of its own. | Built and loaded by the plugin suite (plugins/testdata_builder_test.go:77). | no_tests |
| test-users | Fixture of the plugin suite, with no tests of its own. | Built and loaded by the plugin suite (plugins/testdata_builder_test.go:77). | no_tests |
| test-websocket | Fixture of the plugin suite, with no tests of its own. | Built and loaded by the plugin suite (plugins/testdata_builder_test.go:77). | no_tests |
| github.com/navidrome/navidrome/plugins/pdk/go | Go plugin development kit, a library imported by Go plugins. | A library; nothing starts it. | not_started |
| github.com/navidrome/navidrome/tools/ctxvariant | Analyzer built into the custom golangci-lint (Makefile:81). | A lint plug-in; nothing starts it. | not_started |
| github.com/navidrome/navidrome/tools/sqltext | Analyzer built into the custom golangci-lint (Makefile:81). | A lint plug-in; nothing starts it. | not_started |
| nd-pdk | Rust plugin development kit, a library crate. | A library; nothing starts it. | not_started |
| nd-pdk-host | Rust plugin development kit, a library crate. | A library; nothing starts it. | not_started |
| nd-pdk-types | Rust plugin development kit, a library crate. | A library; nothing starts it. | not_started |
| nd-pdk-capabilities | Rust plugin development kit, a library crate. | A library; nothing starts it. | not_started |
| crypto-ticker | Example plugin compiled to WebAssembly. | Loaded by the server's plugin host, never started on its own. | not_started |
| minimal-plugin | Example plugin compiled to WebAssembly. | Loaded by the server's plugin host, never started on its own. | not_started |
| wikimedia-plugin | Example plugin compiled to WebAssembly. | Loaded by the server's plugin host, never started on its own. | not_started |
| discord-rich-presence-rs | Example plugin compiled to WebAssembly. | Loaded by the server's plugin host, never started on its own. | not_started |
| library-inspector-rs | Example plugin compiled to WebAssembly. | Loaded by the server's plugin host, never started on its own. | not_started |
| webhook-rs | Example plugin compiled to WebAssembly. | Loaded by the server's plugin host, never started on its own. | not_started |
| plugins/examples/coverartarchive-py | Example plugin compiled to WebAssembly. | Loaded by the server's plugin host, never started on its own. | not_started |
| plugins/examples/nowplaying-py | Example plugin compiled to WebAssembly. | Loaded by the server's plugin host, never started on its own. | not_started |
| test-streams-rs | Test plugin compiled to WebAssembly. | Loaded by the plugin suite, never started on its own. | not_started |
| partial-metadata-agent | Test plugin compiled to WebAssembly. | Loaded by the plugin suite, never started on its own. | not_started |
| test-artwork | Test plugin compiled to WebAssembly. | Loaded by the plugin suite, never started on its own. | not_started |
| test-cache-plugin | Test plugin compiled to WebAssembly. | Loaded by the plugin suite, never started on its own. | not_started |
| test-config | Test plugin compiled to WebAssembly. | Loaded by the plugin suite, never started on its own. | not_started |
| test-kvstore | Test plugin compiled to WebAssembly. | Loaded by the plugin suite, never started on its own. | not_started |
| test-library | Test plugin compiled to WebAssembly. | Loaded by the plugin suite, never started on its own. | not_started |
| test-lyrics | Test plugin compiled to WebAssembly. | Loaded by the plugin suite, never started on its own. | not_started |
| test-matcher | Test plugin compiled to WebAssembly. | Loaded by the plugin suite, never started on its own. | not_started |
| test-metadata-agent | Test plugin compiled to WebAssembly. | Loaded by the plugin suite, never started on its own. | not_started |
| test-scheduler | Test plugin compiled to WebAssembly. | Loaded by the plugin suite, never started on its own. | not_started |
| test-scrobble-retriever | Test plugin compiled to WebAssembly. | Loaded by the plugin suite, never started on its own. | not_started |
| test-scrobbler | Test plugin compiled to WebAssembly. | Loaded by the plugin suite, never started on its own. | not_started |
| test-sonic-similarity | Test plugin compiled to WebAssembly. | Loaded by the plugin suite, never started on its own. | not_started |
| test-storage-plugin | Test plugin compiled to WebAssembly. | Loaded by the plugin suite, never started on its own. | not_started |
| test-streams | Test plugin compiled to WebAssembly. | Loaded by the plugin suite, never started on its own. | not_started |
| test-subsonicapi-plugin | Test plugin compiled to WebAssembly. | Loaded by the plugin suite, never started on its own. | not_started |
| test-taskqueue | Test plugin compiled to WebAssembly. | Loaded by the plugin suite, never started on its own. | not_started |
| test-users | Test plugin compiled to WebAssembly. | Loaded by the plugin suite, never started on its own. | not_started |
| test-websocket | Test plugin compiled to WebAssembly. | Loaded by the plugin suite, never started on its own. | not_started |
| ui | vite preview (npm run serve) uses Vite's default preview port. | ui/vite.config.js sets server.port only, not preview.port. | port_not_declared |
