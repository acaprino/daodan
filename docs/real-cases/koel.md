# Koel (`koel`)

Written by `python tests/references/case_pages.py` from the references in `examples/koel/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/koel/koel |
| commit | 9ec40db3ca9b01a0822d11ad24591b70cc6aca63 |
| licence | MIT |
| why | Laravel back end and Vue front end in one root, with about forty external services selected by environment variables and integration classes |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 218 |
| flows | 91 |
| flow steps | 479 |
| modules | 2 |
| entry points | 419 |
| routes joined to callers | 168 |
| external calls | 65 |
| stores | 54 |
| declared commands | 40 |
| proposed commands | 0 |
| environment variables | 246 |
| of which secret | 59 |
| logins | 16 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | routes | registry | family | role | mode | where |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Koel | altro |  |  |  | A self-hosted music, podcast and radio streaming server with its web player. | app, bootstrap, config, database, docs, public, resources, routes, scripts, storage, artisan, server.php | `[{"at": "composer.json:2", "has": "koel/koel"}]` |  |  |  |  |  |  |  |
| Listener | attore | external |  |  | A person with an account who plays and organises music. |  | `[{"at": "app/Enums/Acl/Role.php:14", "has": "case USER"}, {"at": "resources/assets/js/components/auth/CredentialsLoginForm.vue:96", "has": "authService.login"}]` | app/Enums/Acl/Role.php:14 |  |  |  |  |  |  |
| Administrator | attore | external |  |  | A person who manages users, settings and the installation. |  | `[{"at": "app/Console/Commands/InitCommand.php:218", "has": "Creating default admin account"}]` | app/Console/Commands/InitCommand.php:216 |  |  |  |  |  |  |
| Embed visitor | attore | external |  |  | An anonymous person who plays an embed on another site. |  | `[{"at": "routes/api.base.php:150", "has": "embeds.payload"}]` | routes/api.base.php:149 |  |  |  |  |  |  |
| Maintainer | attore | external |  |  | A developer who tests, builds and releases the project. |  | `[{"at": "app/Console/Commands/ReleaseCommand.php:20", "has": "koel:release"}]` | app/Console/Commands/ReleaseCommand.php:20 |  |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that runs the player, the remote control and the documentation site. |  | `[{"at": "resources/views/index.blade.php:25", "has": "@vite"}]` | resources/views/index.blade.php:25 |  |  |  |  |  |  |
| Web player | applicazione |  | Koel | Browser | The Vue single-page application a listener opens. | resources/assets/js, resources/assets/css, resources/views/index.blade.php | `[{"at": "resources/assets/js/app.ts:18", "has": "createApp(App)"}]` |  |  |  |  |  |  |  |
| Sign in | schermata |  | Web player | Browser | The sign-in form with password, passkey and single sign-on buttons, and the forgotten-password form. | resources/assets/js/components/auth/Auth.vue, resources/assets/js/components/auth/CredentialsLoginForm.vue, resources/assets/js/components/auth/ForgotPasswordForm.vue, resources/assets/js/components/auth/PasskeyLoginButton.vue, resources/assets/js/components/auth/sso | `[{"at": "resources/assets/js/App.vue:28", "has": "<Auth"}]` |  |  |  |  |  |  |  |
| Reset password | schermata |  | Web player | Browser | The page of the reset link. | resources/assets/js/components/auth/ResetPasswordForm.vue | `[{"at": "resources/assets/js/config/routes.ts:230", "has": "/reset-password/:payload"}]` |  |  |  |  |  |  |  |
| Accept invitation | schermata |  | Web player | Browser | The page where an invited person sets name and password. | resources/assets/js/components/invitation | `[{"at": "resources/assets/js/config/routes.ts:218", "has": "/invitation/accept/:token"}]` |  |  |  |  |  |  |  |
| Confirm email change | schermata |  | Web player | Browser | The page of the e-mail confirmation link. | resources/assets/js/components/email-change | `[{"at": "resources/assets/js/config/routes.ts:242", "has": "/email-change/:payload"}]` |  |  |  |  |  |  |  |
| Home | schermata |  | Web player | Browser | Shelves of played, added, random and similar music. | resources/assets/js/components/screens/HomeScreen.vue, resources/assets/js/components/screens/home | `[{"at": "resources/assets/js/config/routes.ts:13", "has": "title: 'Home'"}]` |  |  |  |  |  |  |  |
| Current Queue | schermata |  | Web player | Browser | The playing queue. | resources/assets/js/components/screens/QueueScreen.vue | `[{"at": "resources/assets/js/config/routes.ts:28", "has": "Current Queue"}]` |  |  |  |  |  |  |  |
| All Songs | schermata |  | Web player | Browser | The paginated list of songs with its context menu. | resources/assets/js/components/screens/AllSongsScreen.vue, resources/assets/js/components/playable/playable-list, resources/assets/js/components/playable/PlayableContextMenu.vue | `[{"at": "resources/assets/js/config/routes.ts:34", "has": "All Songs"}]` |  |  |  |  |  |  |  |
| Edit song dialog | schermata |  | Web player | Browser | The form that edits the tags and lyrics of songs. | resources/assets/js/components/playable/EditSongForm.vue | `[{"at": "resources/assets/js/components/playable/EditSongForm.vue:234", "has": "updateSongs"}]` |  |  |  |  |  |  |  |
| Albums | schermata |  | Web player | Browser | The list of albums. | resources/assets/js/components/screens/AlbumListScreen.vue | `[{"at": "resources/assets/js/config/routes.ts:40", "has": "title: 'Albums'"}]` |  |  |  |  |  |  |  |
| Album | schermata |  | Web player | Browser | One album: songs, other albums and information. | resources/assets/js/components/screens/AlbumScreen.vue, resources/assets/js/components/album | `[{"at": "resources/assets/js/config/routes.ts:129", "has": "/albums/:id/:tab?"}]` |  |  |  |  |  |  |  |
| Artists | schermata |  | Web player | Browser | The list of artists. | resources/assets/js/components/screens/ArtistListScreen.vue | `[{"at": "resources/assets/js/config/routes.ts:46", "has": "title: 'Artists'"}]` |  |  |  |  |  |  |  |
| Artist | schermata |  | Web player | Browser | One artist: songs, albums, information and events. | resources/assets/js/components/screens/ArtistScreen.vue, resources/assets/js/components/artist | `[{"at": "resources/assets/js/config/routes.ts:138", "has": "/artists/:id/:tab?"}]` |  |  |  |  |  |  |  |
| Genres | schermata |  | Web player | Browser | The list of genres and one genre's songs. | resources/assets/js/components/screens/GenreListScreen.vue, resources/assets/js/components/screens/GenreScreen.vue, resources/assets/js/components/genre | `[{"at": "resources/assets/js/config/routes.ts:165", "has": "title: 'Genres'"}]` |  |  |  |  |  |  |  |
| Your Favorites | schermata |  | Web player | Browser | The favourite songs and episodes. | resources/assets/js/components/screens/FavoritesScreen.vue | `[{"at": "resources/assets/js/config/routes.ts:52", "has": "Your Favorites"}]` |  |  |  |  |  |  |  |
| Recently Played | schermata |  | Web player | Browser | The last played songs and episodes. | resources/assets/js/components/screens/RecentlyPlayedScreen.vue | `[{"at": "resources/assets/js/config/routes.ts:58", "has": "Recently Played"}]` |  |  |  |  |  |  |  |
| Statistics | schermata |  | Web player | Browser | Listening and library statistics. | resources/assets/js/components/screens/StatisticsScreen.vue, resources/assets/js/components/screens/statistics | `[{"at": "resources/assets/js/config/routes.ts:64", "has": "Statistics"}]` |  |  |  |  |  |  |  |
| Available Offline | schermata |  | Web player | Browser | The songs kept in the browser. | resources/assets/js/components/screens/OfflineSongsScreen.vue, resources/assets/js/composables/useOfflinePlayback.ts | `[{"at": "resources/assets/js/config/routes.ts:70", "has": "Available Offline"}]` |  |  |  |  |  |  |  |
| Search | schermata |  | Web player | Browser | Search results by kind and the full list of found songs. | resources/assets/js/components/screens/search | `[{"at": "resources/assets/js/config/routes.ts:76", "has": "title: 'Search'"}]` |  |  |  |  |  |  |  |
| Upload Media | schermata |  | Web player | Browser | The upload list and the duplicate uploads to decide on. | resources/assets/js/components/screens/UploadScreen.vue, resources/assets/js/services/uploadService.ts, resources/assets/js/services/httpUpload.ts | `[{"at": "resources/assets/js/config/routes.ts:88", "has": "Upload Media"}]` |  |  |  |  |  |  |  |
| Settings | schermata |  | Web player | Browser | Media path, branding, AI, users and third-party services. | resources/assets/js/components/screens/SettingsScreen.vue, resources/assets/js/components/screens/settings, resources/assets/js/components/user | `[{"at": "resources/assets/js/config/routes.ts:97", "has": "title: 'Settings'"}]` |  |  |  |  |  |  |  |
| Profile and preferences | schermata |  | Settings | Browser | Profile, security, themes, integrations, offline storage and QR sign-in. | resources/assets/js/components/profile-preferences, resources/assets/js/components/auth/passkey, resources/assets/js/components/auth/two-factor | `[{"at": "resources/assets/js/config/routes.ts:115", "has": "/profile"}]` |  |  |  |  |  |  |  |
| YouTube video | schermata |  | Web player | Browser | The video screen and the list of related videos. | resources/assets/js/components/screens/YouTubeScreen.vue, resources/assets/js/components/ui/youtube | `[{"at": "resources/assets/js/config/routes.ts:111", "has": "title: 'YouTube'"}]` |  |  |  |  |  |  |  |
| Visualizer | schermata |  | Web player | Browser | The visualizers of the playing audio. | resources/assets/js/components/screens/VisualizerScreen.vue, resources/assets/js/components/visualizer, resources/assets/js/visualizers | `[{"at": "resources/assets/js/config/routes.ts:201", "has": "title: 'Visualizer'"}]` |  |  |  |  |  |  |  |
| Playlist | schermata |  | Web player | Browser | One playlist, its collaborators and the playlist and folder dialogs. | resources/assets/js/components/screens/PlaylistScreen.vue, resources/assets/js/components/playlist | `[{"at": "resources/assets/js/config/routes.ts:147", "has": "/playlists/:id"}]` |  |  |  |  |  |  |  |
| Accept collaboration | schermata |  | Web player | Browser | The page of a playlist collaboration link. | resources/assets/js/components/screens/AcceptPlaylistCollaborationInvite.vue | `[{"at": "resources/assets/js/config/routes.ts:155", "has": "/playlist/collaborate/:id"}]` |  |  |  |  |  |  |  |
| Podcasts | schermata |  | Web player | Browser | The subscribed podcasts and the form that adds one. | resources/assets/js/components/screens/PodcastListScreen.vue, resources/assets/js/components/podcast/AddPodcastForm.vue | `[{"at": "resources/assets/js/config/routes.ts:176", "has": "title: 'Podcasts'"}]` |  |  |  |  |  |  |  |
| Podcast | schermata |  | Web player | Browser | One podcast with its episodes, and one episode. | resources/assets/js/components/screens/PodcastScreen.vue, resources/assets/js/components/screens/EpisodeScreen.vue | `[{"at": "resources/assets/js/config/routes.ts:180", "has": "/podcasts/:id"}]` |  |  |  |  |  |  |  |
| Radio Stations | schermata |  | Web player | Browser | The radio stations and the forms that add and edit one. | resources/assets/js/components/screens/RadioStationListScreen.vue, resources/assets/js/components/radio | `[{"at": "resources/assets/js/config/routes.ts:195", "has": "Radio Stations"}]` |  |  |  |  |  |  |  |
| Media Browser | schermata |  | Web player | Browser | The folder view of the media library. | resources/assets/js/components/screens/MediaBrowserScreen.vue, resources/assets/js/components/playable/media-browser, resources/assets/js/services/mediaBrowser.ts | `[{"at": "resources/assets/js/config/routes.ts:262", "has": "Media Browser"}]` |  |  |  |  |  |  |  |
| AI Assistant | schermata |  | Web player | Browser | The chat with the assistant. | resources/assets/js/components/ai, resources/assets/js/composables/useAiChat.ts, resources/assets/js/services/aiService.ts | `[{"at": "resources/assets/js/config/routes.ts:256", "has": "AI Assistant"}]` |  |  |  |  |  |  |  |
| Embed dialog | schermata |  | Web player | Browser | The dialog that makes the code of an embed. | resources/assets/js/components/embed/CreateEmbedForm.vue, resources/assets/js/components/embed/EmbedOptionsPanel.vue | `[{"at": "resources/assets/js/components/embed/CreateEmbedForm.vue:154", "has": "resolveForEmbeddable"}]` |  |  |  |  |  |  |  |
| Embed widget | schermata |  | Web player | Browser | The public page an iframe on another site shows. | resources/assets/js/components/embed/widget | `[{"at": "resources/assets/js/config/routes.ts:269", "has": "/embed/:id/:options"}]` |  |  |  |  |  |  |  |
| Koel Plus dialog | schermata |  | Web player | Browser | The purchase and activation of the paid edition. | resources/assets/js/components/koel-plus, resources/assets/js/composables/useKoelPlus.ts, resources/assets/js/services/plusService.ts | `[{"at": "resources/assets/js/components/koel-plus/KoelPlusModal.vue:63", "has": "lemonSqueezy.Url.Open"}]` |  |  |  |  |  |  |  |
| Player bar | schermata |  | Web player | Browser | The footer with the audio element and the playback engine. | resources/assets/js/components/layout/app-footer, resources/assets/js/services/QueuePlaybackService.ts, resources/assets/js/services/RadioPlaybackService.ts, resources/assets/js/services/audioService.ts | `[{"at": "resources/assets/js/App.vue:22", "has": "<AppFooter"}]` |  |  |  |  |  |  |  |
| Side panel | schermata |  | Web player | Browser | Lyrics, artist, album and video panels beside the content, with the account menu. | resources/assets/js/components/layout/main-wrapper/side-sheet | `[{"at": "resources/assets/js/components/layout/main-wrapper/side-sheet/SideSheet.vue:129", "has": "artistStore.resolve"}]` |  |  |  |  |  |  |  |
| App start | funzionalità |  | Web player |  | The first load of the player: the initial data and the live connections. | resources/assets/js/components/utils/AppInitializer.vue, resources/assets/js/stores/commonStore.ts | `[{"at": "resources/assets/js/components/utils/AppInitializer.vue:42", "has": "commonStore.init"}]` |  |  |  |  |  |  |  |
| Live connection | funzionalità |  | Web player |  | The WebSocket client that receives server events and exchanges remote-control messages. | resources/assets/js/services/socketService.ts, resources/assets/js/services/socketListener.ts, resources/assets/js/services/broadcastSubscriber.ts | `[{"at": "resources/assets/js/services/socketService.ts:23", "has": "new PusherLib"}]` |  |  |  |  |  |  |  |
| Service worker | funzionalità |  | Web player | Browser | Keeps audio, images and scripts in the browser caches. | resources/assets/js/service-worker.ts | `[{"at": "resources/assets/js/service-worker.ts:5", "has": "koel-audio-v1"}]` |  |  |  |  |  |  |  |
| Offline audio cache | filesystem |  | Web player | Browser | The Cache Storage entries that hold the audio kept for offline use. | resources/assets/js/service-worker.ts::AUDIO_CACHE_NAME | `[{"at": "resources/assets/js/service-worker.ts:5", "has": "koel-audio-v1"}]` |  |  |  |  |  |  |  |
| Offline manifest | database |  | Web player | Browser | The IndexedDB database that lists the songs kept offline. | resources/assets/js/services/offlineManifest.ts | `[{"at": "resources/assets/js/services/offlineManifest.ts:22", "has": "koel-offline"}]` |  |  |  |  |  |  |  |
| Browser session store | altro |  | Web player | Browser | The local storage entries that hold the API token and the place to return to. | resources/assets/js/services/authService.ts, resources/assets/js/composables/useLocalStorage.ts | `[{"at": "resources/assets/js/services/authService.ts:17", "has": "api-token"}]` |  |  |  |  |  |  |  |
| Remote control | applicazione |  | Koel | Browser | The page that drives a player running in another browser. | resources/assets/js/remote, resources/views/remote.blade.php | `[{"at": "resources/assets/js/remote/app.ts:7", "has": "createApp(App)"}]` |  |  |  |  |  |  |  |
| Server | servizio o API |  | Koel |  | The Laravel back end: pages, JSON API, Subsonic API and streaming. | app, bootstrap, config, routes, public, resources/views, resources/lang, server.php | `[{"at": "bootstrap/app.php:30", "has": "Application::configure"}]` |  |  |  |  |  |  |  |
| App pages | servizio o API |  | Server |  | The pages and manifests that start the player and the remote control. | app/Http/Controllers/IndexController.php, app/Http/Controllers/AppManifestController.php, app/Http/Controllers/RemoteManifestController.php, resources/views/base.blade.php, resources/views/index.blade.php | `[{"at": "routes/web.base.php:33", "has": "Route::get('/'"}]` |  | GET /, GET /remote, GET /manifest.json, GET /manifest-remote.json, GET /up |  |  |  |  |  |
| Demo pages | servizio o API |  | Server |  | The session of a demo visitor and the credits of the demo library. | app/Http/Controllers/Demo, app/Http/Controllers/API/FetchDemoCreditsController.php | `[{"at": "routes/web.base.php:87", "has": "/new-session"}]` |  | GET /demo/new-session, GET /api/demo/credits |  |  |  |  |  |
| Sign-in API | servizio o API |  | Server |  | Sign-in, sign-out, password reset, invitations and e-mail confirmation. | app/Http/Controllers/API/Auth, app/Http/Controllers/API/ForgotPasswordController.php, app/Http/Controllers/API/ResetPasswordController.php, app/Http/Controllers/API/ConfirmEmailChangeController.php, app/Http/Controllers/API/GetOneTimeTokenController.php | `[{"at": "routes/api.base.php:128", "has": "auth.login"}]` |  | POST /api/me, POST /api/me/otp, POST /api/me/two-factor-challenge, GET /api/me/passkey-login-options, POST /api/me/passkey-login, DELETE /api/me, POST /api/forgot-password, POST /api/reset-password, POST /api/email-change/confirm/{user}, GET /api/one-time-token |  |  |  |  |  |
| Single sign-on routes | autenticazione |  | Server |  | The redirects to and callbacks from Google and an OpenID Connect provider. | app/Http/Controllers/SSO, app/Socialite, resources/views/sso-callback.blade.php | `[{"at": "routes/web.base.php:54", "has": "auth/google/redirect"}]` |  | GET /auth/google/redirect, GET /auth/google/callback, GET /auth/oidc/redirect, GET /auth/oidc/callback |  |  |  |  |  |
| Initial data API | servizio o API |  | Server |  | The data of the first load and the shelves of the home screen. | app/Http/Controllers/API/FetchInitialDataController.php, app/Http/Controllers/API/FetchOverviewController.php | `[{"at": "routes/api.base.php:164", "has": "FetchInitialDataController"}]` |  | GET /api/data, GET /api/overview, GET /api/ping |  |  |  |  |  |
| Library API | servizio o API |  | Server |  | Songs, albums, artists and genres: lists, details, edits and deletion. | app/Http/Controllers/API/SongController.php, app/Http/Controllers/API/AlbumController.php, app/Http/Controllers/API/Artist, app/Http/Controllers/API/GenreController.php, app/Http/Controllers/API/PublicizeSongsController.php, app/Http/Controllers/API/PrivatizeSongsController.php | `[{"at": "routes/api.base.php:176", "has": "apiResource('albums'"}]` |  | GET /api/songs, GET /api/songs/{song}, PUT /api/songs, DELETE /api/songs, GET /api/albums, GET /api/artists, GET /api/genres |  |  |  |  |  |
| Media browser API | servizio o API |  | Server |  | Folders and the songs in them. | app/Http/Controllers/API/MediaBrowser, app/Services/MediaBrowser.php | `[{"at": "routes/api.base.php:348", "has": "browse/folders"}]` |  | GET /api/browse/folders, GET /api/browse/songs, GET /api/songs/in-folder, POST /api/songs/by-folders |  |  |  |  |  |
| Upload API | servizio o API |  | Server |  | Direct and presigned uploads and the decision on duplicates. | app/Http/Controllers/API/Upload, app/Services/Upload | `[{"at": "routes/api.base.php:213", "has": "UploadSongController"}]` |  | POST /api/upload, POST /api/upload/presign, POST /api/upload/complete, GET /api/duplicate-uploads, POST /api/duplicate-uploads/{duplicateUpload}, DELETE /api/duplicate-uploads/{duplicateUpload} |  |  |  |  |  |
| Playback API | servizio o API |  | Server |  | The queue, the playback position, plays, scrobbles, signed play addresses and waveforms. | app/Http/Controllers/API/QueueStateController.php, app/Http/Controllers/API/UpdatePlaybackStatusController.php, app/Http/Controllers/API/RegisterPlayController.php, app/Http/Controllers/API/ScrobbleController.php, app/Http/Controllers/API/FetchSongPlayUrlController.php, app/Http/Controllers/API/FetchSongsForQueueController.php, app/Http/Controllers/API/FetchSongWaveformController.php | `[{"at": "routes/api.base.php:167", "has": "queue/playback-status"}]` |  | GET /api/queue/state, PUT /api/queue/state, PUT /api/queue/playback-status, GET /api/queue/fetch, POST /api/interaction/play, POST /api/songs/{song}/scrobble, GET /api/songs/{song}/play-url, GET /api/songs/{song}/waveform |  |  |  |  |  |
| Streaming routes | servizio o API |  | Server |  | The plain addresses that stream or download audio. | app/Http/Controllers/PlayController.php, app/Http/Controllers/DownloadSongController.php, app/Http/Controllers/StreamRadioController.php, app/Http/Controllers/StreamEmbedController.php | `[{"at": "routes/web.base.php:65", "has": "song.play"}]` |  | GET /play/{songId}/{transcode?}/{bitRate?}, GET /download/songs, GET /radio/stream/{radioStation}, GET /embeds/{embed}/stream/{song}/{options} |  |  |  |  |  |
| Favorites and ratings API | servizio o API |  | Server |  | Favourites of any kind and star ratings. | app/Http/Controllers/API/FavoriteController.php, app/Http/Controllers/API/MoveFavoriteSongsController.php, app/Http/Controllers/API/RateSongController.php, app/Http/Controllers/API/RateAlbumController.php, app/Http/Controllers/API/RateArtistController.php, app/Http/Controllers/API/RatePodcastController.php | `[{"at": "routes/api.base.php:230", "has": "favorites/toggle"}]` |  | POST /api/favorites/toggle, POST /api/favorites, DELETE /api/favorites, PUT /api/songs/{song}/rating |  |  |  |  |  |
| Playlist API | servizio o API |  | Server |  | Playlists, smart playlists, folders and collaboration. | app/Http/Controllers/API/PlaylistController.php, app/Http/Controllers/API/PlaylistSongController.php, app/Http/Controllers/API/PlaylistFolderController.php, app/Http/Controllers/API/PlaylistFolderPlaylistController.php, app/Http/Controllers/API/PlaylistCollaboration, app/Http/Controllers/API/MovePlaylistSongsController.php, app/Services/Playlist | `[{"at": "routes/api.base.php:256", "has": "apiResource('playlists'"}]` |  | GET /api/playlists, POST /api/playlists, PUT /api/playlists/{playlist}, GET /api/playlists/{playlist}/songs, POST /api/playlists/{playlist}/collaborators/invite, POST /api/playlists/collaborators/accept |  |  |  |  |  |
| Search API | servizio o API |  | Server |  | Excerpt search over every kind, and search of songs, albums and artists. | app/Http/Controllers/API/ExcerptSearchController.php, app/Http/Controllers/API/SongSearchController.php, app/Http/Controllers/API/AlbumSearchController.php, app/Http/Controllers/API/ArtistSearchController.php, app/Services/SearchService.php | `[{"at": "routes/api.base.php:320", "has": "ExcerptSearchController"}]` |  | GET /api/search, GET /api/search/songs, GET /api/search/albums, GET /api/search/artists |  |  |  |  |  |
| Podcast API | servizio o API |  | Server |  | Podcast subscriptions and episodes. | app/Http/Controllers/API/Podcast | `[{"at": "routes/api.base.php:342", "has": "apiResource('podcasts'"}]` |  | GET /api/podcasts, POST /api/podcasts, GET /api/podcasts/{podcast}, GET /api/podcasts/{podcast}/episodes, DELETE /api/podcasts/{podcast}/subscriptions |  |  |  |  |  |
| Radio API | servizio o API |  | Server |  | Radio stations, their stream address and what is playing. | app/Http/Controllers/API/RadioStationController.php, app/Http/Controllers/API/RadioStationNowPlayingController.php, app/Http/Controllers/API/FetchRadioStationStreamUrlController.php, app/Services/RadioService.php | `[{"at": "routes/api.base.php:353", "has": "apiResource('stations'"}]` |  | GET /api/radio/stations, POST /api/radio/stations, GET /api/radio/stations/{radioStation}/now-playing, GET /api/radio/stations/{radioStation}/stream-url |  |  |  |  |  |
| User management API | servizio o API |  | Server |  | Users and invitations. | app/Http/Controllers/API/UserController.php, app/Http/Controllers/API/UserInvitationController.php, app/Services/UserService.php, app/Services/UserInvitationService.php | `[{"at": "routes/api.base.php:267", "has": "apiResource('users'"}]` |  | GET /api/users, POST /api/users, PUT /api/users/{user}, DELETE /api/users/{user}, GET /api/invitations, POST /api/invitations, POST /api/invitations/accept, DELETE /api/invitations |  |  |  |  |  |
| Profile API | servizio o API |  | Server |  | The own profile, password, preferences, two-factor, passkeys, equalizer presets and Subsonic key. | app/Http/Controllers/API/ProfileController.php, app/Http/Controllers/API/ChangePasswordController.php, app/Http/Controllers/API/UpdateUserPreferenceController.php, app/Http/Controllers/API/EqualizerPresetController.php, app/Http/Controllers/API/Me | `[{"at": "routes/api.base.php:272", "has": "ProfileController"}]` |  | GET /api/me, PUT /api/me, PUT /api/me/password, PATCH /api/me/preferences, POST /api/me/two-factor, GET /api/me/passkeys, POST /api/me/subsonic-api-key/regenerate |  |  |  |  |  |
| Settings API | servizio o API |  | Server |  | Media path, branding and AI settings, and the license. | app/Http/Controllers/API/Settings, app/Http/Controllers/API/ActivateLicenseController.php, app/Services/SettingService.php | `[{"at": "routes/api.base.php:171", "has": "settings/media-path"}]` |  | PUT /api/settings/media-path, PUT /api/settings/branding, PUT /api/settings/ai, POST /api/licenses/activate |  |  |  |  |  |
| Statistics API | servizio o API |  | Server |  | Listening and library statistics of the user. | app/Http/Controllers/API/FetchListeningStatisticsController.php, app/Http/Controllers/API/FetchLibraryStatisticsController.php, app/Services/ListeningStatisticsService.php, app/Services/LibraryStatisticsService.php | `[{"at": "routes/api.base.php:279", "has": "listening-statistics"}]` |  | GET /api/me/listening-statistics, GET /api/me/library-statistics |  |  |  |  |  |
| Integrations API | servizio o API |  | Server |  | The connection of Last.fm and ListenBrainz accounts, artist and album information, events, videos and iTunes links. | app/Http/Controllers/LastfmController.php, app/Http/Controllers/API/GetLastfmAuthorizationUrlController.php, app/Http/Controllers/API/SetLastfmSessionKeyController.php, app/Http/Controllers/API/DisconnectFromLastfmController.php, app/Http/Controllers/API/ListenBrainzTokenController.php, app/Http/Controllers/API/SearchYouTubeController.php, app/Http/Controllers/API/FetchAlbumInformationController.php, app/Http/Controllers/ViewSongOnITunesController.php | `[{"at": "routes/api.base.php:294", "has": "lastfm/authorization-url"}]` |  | GET /api/lastfm/authorization-url, POST /api/lastfm/session-key, DELETE /api/lastfm/disconnect, GET /lastfm/callback, POST /api/listenbrainz/token, DELETE /api/listenbrainz/token, GET /api/youtube/search/song/{song}, GET /api/albums/{album}/information, GET /api/artists/{artist}/information, GET /api/artists/{artist}/events, GET /itunes/song/{album} |  |  |  |  |  |
| AI assistant API | servizio o API |  | Server |  | The prompt endpoint and the agent with its library tools. | app/Http/Controllers/API/AiController.php, app/Ai | `[{"at": "routes/api.base.php:359", "has": "ai/prompt"}]` |  | POST /api/ai/prompt |  |  |  |  |  |
| Theme API | servizio o API |  | Server |  | The custom themes of a user. | app/Http/Controllers/API/ThemeController.php, app/Services/ThemeService.php | `[{"at": "routes/api.base.php:362", "has": "apiResource('themes'"}]` |  | GET /api/themes, POST /api/themes, DELETE /api/themes/{theme} |  |  |  |  |  |
| Embed API | servizio o API |  | Server |  | The creation and the public payload of embeds. | app/Http/Controllers/API/Embed, app/Services/Embed | `[{"at": "routes/api.base.php:150", "has": "embeds.payload"}]` |  | POST /api/embeds/resolve, POST /api/embed-options, GET /api/embeds/{embed}/{options} |  |  |  |  |  |
| Object storage API | servizio o API |  | Server |  | The routes an S3 Lambda function calls when a file is put or removed. | app/Http/Controllers/API/LambdaSongController.php, app/Http/Middleware/ObjectStorageAuthenticate.php | `[{"at": "routes/api.base.php:374", "has": "s3.song.put"}]` |  | POST /api/os/s3/song, DELETE /api/os/s3/song |  |  |  |  |  |
| Channel authorization | autenticazione |  | Server |  | The check of who may join a private broadcast channel. | routes/channels.php, app/Providers/BroadcastServiceProvider.php | `[{"at": "routes/channels.php:6", "has": "user.{publicId}"}]` |  | POST /api/broadcasting/auth |  |  |  |  |  |
| Subsonic API | servizio o API |  | Server |  | The 51 endpoints of the Subsonic protocol under /rest. | routes/subsonic.php, app/Http/Controllers/Subsonic, app/Services/Subsonic, app/Http/Middleware/AuthenticateSubsonicRequests.php | `[{"at": "routes/subsonic.php:125", "has": "prefix('rest')"}]` |  | GET /rest/ping, GET /rest/stream, GET /rest/getAlbumList2, GET /rest/scrobble |  |  |  |  |  |
| Authentication service | autenticazione |  | Server |  | Checks credentials, passkeys, codes and proxy headers and issues tokens. | app/Services/Auth, app/Http/Middleware/Authenticate.php, app/Http/Middleware/AuthenticateAudioRequests.php | `[{"at": "app/Services/Auth/AuthenticationService.php:32", "has": "function authenticate"}]` |  |  |  |  |  |  |  |
| Media scanner | funzionalità |  | Server |  | Reads the audio files of the media folder into the library. | app/Services/Scanners, app/Services/SongService.php | `[{"at": "app/Services/Scanners/DirectoryScanner.php:33", "has": "function scan"}]` |  |  |  |  |  |  |  |
| Song storage | funzionalità |  | Server |  | The storage driver that keeps the song files: local, SFTP, S3, Dropbox or WebDAV. | app/Services/SongStorages, app/Providers/SongStorageServiceProvider.php, app/Filesystems | `[{"at": "app/Providers/SongStorageServiceProvider.php:29", "has": "koel.storage_driver"}]` |  |  |  |  |  |  |  |
| Streamer | funzionalità |  | Server |  | Chooses how a song or episode is sent to the client. | app/Services/Streamer, app/Providers/StreamerServiceProvider.php | `[{"at": "app/Services/Streamer/Streamer.php:41", "has": "match ($this->song->storage)"}]` |  |  |  |  |  |  |  |
| Transcoder | funzionalità |  | Server |  | Converts songs and previews to AAC with FFmpeg. | app/Services/Transcoding | `[{"at": "app/Services/Transcoding/Transcoder.php:41", "has": "$process->run"}]` |  |  |  |  |  |  |  |
| Audio analyzer | funzionalità |  | Server |  | Measures loudness and waveform with FFmpeg. | app/Services/AudioAnalysis | `[{"at": "app/Services/AudioAnalysis/AudioAnalyzer.php:22", "has": "function analyzeSong"}]` |  |  |  |  |  |  |  |
| Encyclopedia | funzionalità |  | Server |  | Collects information, identifiers and artwork of artists and albums. | app/Services/Integrations/EncyclopediaService.php, app/Services/Integrations/MusicBrainzService.php, app/Services/Integrations/MbidService.php, app/Services/Integrations/CoverArtArchiveService.php, app/Services/Integrations/WikidataService.php, app/Services/Integrations/SpotifyService.php, app/Pipelines | `[{"at": "app/Services/Integrations/EncyclopediaService.php:31", "has": "getAlbumInformation"}]` |  |  |  |  |  |  |  |
| Scrobbler | funzionalità |  | Server |  | Sends plays and the playing song to the connected services. | app/Services/ScrobbleService.php, app/Services/Integrations/LastfmService.php, app/Services/Integrations/ListenBrainzService.php | `[{"at": "app/Services/ScrobbleService.php:22", "has": "function scrobble"}]` |  |  |  |  |  |  |  |
| Image storage | funzionalità |  | Server |  | Encodes and stores covers, artist images, avatars and logos. | app/Services/Image | `[{"at": "app/Services/Image/ImageStorage.php:29", "has": "function storeImage"}]` |  |  |  |  |  |  |  |
| Podcast service | funzionalità |  | Server |  | Reads podcast feeds and keeps subscriptions and episodes. | app/Services/Podcast, app/Values/Podcast | `[{"at": "app/Services/Podcast/PodcastService.php:47", "has": "function addPodcast"}]` |  |  |  |  |  |  |  |
| Radio proxy | funzionalità |  | Server |  | Relays a radio stream and reads its metadata. | app/Services/Radio | `[{"at": "app/Services/Radio/RadioStreamService.php:19", "has": "function stream"}]` |  |  |  |  |  |  |  |
| License service | funzionalità |  | Server |  | Activates, validates and releases the Koel Plus license. | app/Services/License | `[{"at": "app/Services/License/LicenseService.php:37", "has": "function activate"}]` |  |  |  |  |  |  |  |
| Mailer | funzionalità |  | Server |  | The e-mails of invitations, resets and security notices. | app/Mail, resources/views/emails, app/Services/SecurityNoticeService.php, app/Services/EmailChangeService.php | `[{"at": "app/Services/SecurityNoticeService.php:37", "has": "Mail::to"}]` |  |  |  |  |  |  |  |
| Event broadcasts | coda |  | Server |  | The events the server sends to open players. | app/Events, app/Responses, app/Listeners | `[{"at": "app/Events/NewVersionDeployed.php:8", "has": "ShouldBroadcastNow"}]` |  |  |  |  |  |  |  |
| Media folder | filesystem |  | Server |  | The folder of the song files and of local uploads. | app/Services/SongStorages/LocalStorage.php | `[{"at": "app/Services/SongStorages/LocalStorage.php:42", "has": "__KOEL_UPLOADS_"}]` |  |  |  |  |  |  |  |
| Artifacts folder | filesystem |  | Server |  | Transcodes, downloaded episodes and temporary files. | app/Helpers.php::artifact_path | `[{"at": "config/koel.php:12", "has": "ARTIFACTS_PATH"}]` |  |  |  |  |  |  |  |
| Image folder | filesystem |  | Server |  | The artwork on the local images disk. | app/Services/Image/ImageStorage.php::disk, app/Services/PublicStorageLinker.php | `[{"at": "config/filesystems.php:47", "has": "IMAGE_STORAGE_DRIVER"}]` |  |  |  |  |  |  |  |
| Search index files | filesystem |  | Server |  | The TNTSearch indexes of the default search driver. | storage/search-indexes, app/Services/Search | `[{"at": "config/scout.php:109", "has": "search-indexes"}]` |  |  |  |  |  |  |  |
| Log files | filesystem |  | Server |  | The application log and the scan logs. | storage/logs | `[{"at": "config/logging.php:39", "has": "logs/laravel.log"}, {"at": "app/Listeners/WriteScanLog.php:26", "has": "logs/sync-"}]` |  |  |  |  |  |  |  |
| Application cache | filesystem |  | Server |  | The cache of tokens, statuses and answers of other services; files by default. | storage/framework, config/cache.php | `[{"at": "config/cache.php:51", "has": "framework/cache/data"}]` |  |  |  |  |  |  |  |
| Environment file | filesystem |  | Server |  | The .env file that the installer and the storage commands write. | app/Services/DotenvEditor.php | `[{"at": "app/Console/Commands/InitCommand.php:137", "has": ".env.example"}]` |  |  |  |  |  |  |  |
| Queue worker | coda |  | Koel |  | The jobs that run in the queue, or inline when no queue is configured. | app/Jobs, app/Services/Dispatcher.php, config/queue.php | `[{"at": "app/Services/Dispatcher.php:27", "has": "dispatch($job)"}]` |  |  |  |  |  |  |  |
| Song upload jobs | coda |  | Queue worker |  | Process an uploaded file into a song. | app/Jobs/HandleSongUploadJob.php, app/Jobs/HandlePresignedSongUploadJob.php | `[{"at": "app/Jobs/HandleSongUploadJob.php:24", "has": "handleUpload"}]` |  |  |  |  |  |  |  |
| Transcoding jobs | coda |  | Queue worker |  | Transcode a song or create its preview. | app/Jobs/TranscodeSongJob.php, app/Jobs/CreateSongPreviewJob.php | `[{"at": "app/Jobs/TranscodeSongJob.php:27", "has": "getTranscodeLocation"}]` |  |  |  |  |  |  |  |
| Audio analysis job | coda |  | Queue worker |  | Analyses a song's loudness and waveform. | app/Jobs/AnalyzeSongAudioJob.php | `[{"at": "app/Jobs/AnalyzeSongAudioJob.php:29", "has": "analyzeSong"}]` |  |  |  |  |  |  |  |
| Encyclopedia jobs | coda |  | Queue worker |  | Fetch album and artist information when MusicBrainz is busy. | app/Jobs/FetchEncyclopediaInformationJob.php, app/Jobs/FetchAlbumInformationJob.php, app/Jobs/FetchArtistInformationJob.php | `[{"at": "app/Jobs/FetchEncyclopediaInformationJob.php:27", "has": "waitForRequestSlotsUpTo"}]` |  |  |  |  |  |  |  |
| Album cover jobs | coda |  | Queue worker |  | Generate the thumbnail and the small cover of an album. | app/Jobs/GenerateAlbumThumbnailJob.php, app/Jobs/GenerateAlbumSmallCoverJob.php | `[{"at": "app/Jobs/GenerateAlbumThumbnailJob.php:16", "has": "generateAlbumThumbnail"}]` |  |  |  |  |  |  |  |
| File deletion jobs | coda |  | Queue worker |  | Remove song and transcode files. | app/Jobs/DeleteSongFilesJob.php, app/Jobs/DeleteTranscodeFilesJob.php | `[{"at": "app/Jobs/DeleteSongFilesJob.php:24", "has": "$storage->delete"}]` |  |  |  |  |  |  |  |
| User deletion job | coda |  | Queue worker |  | Deletes a user and what belongs to the user. | app/Jobs/DeleteUserJob.php | `[{"at": "app/Jobs/DeleteUserJob.php:18", "has": "deleteUser"}]` |  |  |  |  |  |  |  |
| Folder structure job | coda |  | Queue worker |  | Creates the folders of a scanned song. | app/Jobs/ExtractSongFolderStructureJob.php | `[{"at": "app/Jobs/ExtractSongFolderStructureJob.php:16", "has": "maybeCreateFolderStructureForSong"}]` |  |  |  |  |  |  |  |
| Scrobble job | coda |  | Queue worker |  | Scrobbles one play. | app/Jobs/ScrobbleJob.php | `[{"at": "app/Jobs/ScrobbleJob.php:19", "has": "scrobble("}]` |  |  |  |  |  |  |  |
| Command job | coda |  | Queue worker |  | Runs the command a schedule names, never two at once. | app/Jobs/RunCommandJob.php | `[{"at": "app/Jobs/RunCommandJob.php:30", "has": "Artisan::call"}]` |  |  |  |  |  |  |  |
| Scheduler | lavoro a orario |  | Koel |  | The daily schedule, started by cron every minute. | routes/console.php, app/Console/Commands/InstallSchedulerCommand.php | `[{"at": "routes/console.php:6", "has": "koel:scan"}]` |  |  |  |  |  |  |  |
| Daily library scan | lavoro a orario |  | Scheduler |  | Scans the media folder, only with local storage. | routes/console.php, app/Console/Commands/ScanCommand.php | `[{"at": "routes/console.php:6", "has": "koel:scan"}]` |  |  |  |  |  |  |  |
| Daily library pruning | lavoro a orario |  | Scheduler |  | Removes empty albums and artists. | routes/console.php, app/Console/Commands/PruneLibraryCommand.php | `[{"at": "routes/console.php:9", "has": "koel:prune"}]` |  |  |  |  |  |  |  |
| Daily podcast synchronization | lavoro a orario |  | Scheduler |  | Reads every podcast feed again. | routes/console.php, app/Console/Commands/SyncPodcastsCommand.php, app/Console/Commands/SyncPodcastsChunkCommand.php | `[{"at": "routes/console.php:10", "has": "koel:podcasts:sync"}]` |  |  |  |  |  |  |  |
| Daily temporary file cleanup | lavoro a orario |  | Scheduler |  | Deletes temporary files older than a day. | routes/console.php, app/Console/Commands/CleanUpTempFilesCommand.php | `[{"at": "routes/console.php:13", "has": "koel:clean-up-temp-files"}]` |  |  |  |  |  |  |  |
| Daily duplicate upload cleanup | lavoro a orario |  | Scheduler |  | Discards duplicate uploads older than a week. | routes/console.php, app/Console/Commands/CleanUpDuplicateUploadsCommand.php | `[{"at": "routes/console.php:14", "has": "koel:clean-up-duplicate-uploads"}]` |  |  |  |  |  |  |  |
| Daily record pruning | lavoro a orario |  | Scheduler |  | Prunes old audit records and demo users. | routes/console.php, app/Models/Audit.php::prunable, app/Models/User.php::prunable | `[{"at": "routes/console.php:15", "has": "model:prune"}]` |  |  |  |  |  |  |  |
| Command line | funzionalità |  | Koel |  | The artisan commands an administrator or a maintainer runs. | app/Console/Commands, scripts, artisan | `[{"at": "app/Console/Commands/InitCommand.php:35", "has": "koel:init"}]` |  |  |  |  |  |  |  |
| Installer | funzionalità |  | Command line |  | Installs or upgrades the application. | app/Console/Commands/InitCommand.php, scripts/koel-init.php | `[{"at": "app/Console/Commands/InitCommand.php:35", "has": "koel:init"}]` |  |  |  |  |  |  |  |
| Scan command | funzionalità |  | Command line |  | Scans the media folder, or one changed path, by hand. | app/Console/Commands/ScanCommand.php, app/Console/Commands/ScanChunkCommand.php | `[{"at": "app/Console/Commands/ScanCommand.php:24", "has": "koel:scan"}]` |  |  |  |  |  |  |  |
| Storage setup commands | funzionalità |  | Command line |  | Configure the storage driver. | app/Console/Commands/Storage | `[{"at": "app/Console/Commands/Storage/SetupDropboxStorageCommand.php:14", "has": "koel:storage:dropbox"}]` |  |  |  |  |  |  |  |
| License commands | funzionalità |  | Command line |  | Activate, show and deactivate the license. | app/Console/Commands/ActivateLicenseCommand.php, app/Console/Commands/CheckLicenseStatusCommand.php, app/Console/Commands/DeactivateLicenseCommand.php | `[{"at": "app/Console/Commands/DeactivateLicenseCommand.php:11", "has": "koel:license:deactivate"}]` |  |  |  |  |  |  |  |
| Account commands | funzionalità |  | Command line |  | Change a password or a role, and show a Subsonic key. | app/Console/Commands/Admin, app/Console/Commands/Subsonic | `[{"at": "app/Console/Commands/Subsonic/ShowApiKeyCommand.php:10", "has": "koel:subsonic:apikey"}]` |  |  |  |  |  |  |  |
| Library maintenance commands | funzionalità |  | Command line |  | Fetch artwork and identifiers, rebuild indexes, create previews, fill file data. | app/Console/Commands/FetchArtworkCommand.php, app/Console/Commands/FetchMbidsCommand.php, app/Console/Commands/ImportSearchableEntitiesCommand.php, app/Console/Commands/CreateSongPreviewsCommand.php, app/Console/Commands/FillFileSizesCommand.php, app/Console/Commands/GenerateSmallCoversCommand.php, app/Console/Commands/ExtractFoldersCommand.php, app/Console/Commands/CollectTagsCommand.php, app/Console/Commands/TidyLibraryCommand.php | `[{"at": "app/Console/Commands/FetchArtworkCommand.php:16", "has": "koel:fetch-artwork"}]` |  |  |  |  |  |  |  |
| Doctor | funzionalità |  | Command line |  | Checks the installation and its services. | app/Console/Commands/DoctorCommand.php | `[{"at": "app/Console/Commands/DoctorCommand.php:39", "has": "koel:doctor"}]` |  |  |  |  |  |  |  |
| Update announcement | funzionalità |  | Command line |  | Tells open players that a new build is deployed. | app/Console/Commands/AnnounceUpdateCommand.php, app/Services/BuildIdentifier.php | `[{"at": "app/Console/Commands/AnnounceUpdateCommand.php:11", "has": "koel:announce-update"}]` |  |  |  |  |  |  |  |
| Release command | funzionalità |  | Command line |  | Tags and pushes a version. | app/Console/Commands/ReleaseCommand.php | `[{"at": "app/Console/Commands/ReleaseCommand.php:20", "has": "koel:release"}]` |  |  |  |  |  |  |  |
| WebSocket server | servizio o API |  | Koel |  | The optional Laravel Reverb server, started by artisan, that replaces Pusher. | config/reverb.php | `[{"at": "config/reverb.php:31", "has": "REVERB_SERVER_PORT"}]` |  |  |  |  |  |  |  |
| Documentation site | applicazione |  | Koel | Browser | The VitePress documentation. | docs | `[{"at": "package.json:27", "has": "vitepress build docs"}]` |  |  |  |  |  |  |  |
| Database | database |  | Koel | Mysql, MariaDB, Postgres, Microsoft SQL Server, SQLite file | The relational database of the installation. | database, config/database.php, app/Models, app/Repositories | `[{"at": "config/database.php:17", "has": "DB_CONNECTION"}]` |  |  |  |  |  |  |  |
| User | entità |  | Database | Database | An account with its preferences, or an invited prospect. | app/Models/User.php, store:database/users | `[{"at": "database/migrations/2014_10_12_000000_create_users_table.php:11", "has": "users"}]` |  |  |  |  |  |  |  |
| Organization | entità |  | Database | Database | The group users and settings belong to. | app/Models/Organization.php, store:database/organizations | `[{"at": "database/migrations/2025_06_16_141017_create_organizations_table.php:16", "has": "organizations"}]` |  |  |  |  |  |  |  |
| Access token | entità |  | Database | Database | An API or audio token of a session. | app/Models/PersonalAccessToken.php, store:database/personal_access_tokens | `[{"at": "database/migrations/2019_12_14_000001_create_personal_access_tokens_table.php:11", "has": "personal_access_tokens"}]` |  |  |  |  |  |  |  |
| Passkey | entità |  | Database | Database | A WebAuthn credential of a user. | app/Models/Passkey.php, store:database/passkeys | `[{"at": "database/migrations/2026_10_08_203918_create_passkeys_table.php:10", "has": "passkeys"}]` |  |  |  |  |  |  |  |
| Song | entità |  | Database | Database | A song or a podcast episode. | app/Models/Song.php, store:database/songs | `[{"at": "database/migrations/2015_11_23_074713_create_songs_table.php:11", "has": "songs"}]` |  |  |  |  |  |  |  |
| Album record | entità |  | Database | Database | An album. | app/Models/Album.php, store:database/albums | `[{"at": "database/migrations/2015_11_23_074709_create_albums_table.php:11", "has": "albums"}]` |  |  |  |  |  |  |  |
| Artist record | entità |  | Database | Database | An artist. | app/Models/Artist.php, store:database/artists | `[{"at": "database/migrations/2015_11_23_074600_create_artists_table.php:11", "has": "artists"}]` |  |  |  |  |  |  |  |
| Genre | entità |  | Database | Database | A genre and its songs. | app/Models/Genre.php, store:database/genres, store:database/genre_song | `[{"at": "database/migrations/2025_06_25_103531_add_genres_table.php:12", "has": "genres"}]` |  |  |  |  |  |  |  |
| Folder | entità |  | Database | Database | A folder of the media library. | app/Models/Folder.php, store:database/folders | `[{"at": "database/migrations/2025_05_17_131024_add_folders_table.php:15", "has": "folders"}]` |  |  |  |  |  |  |  |
| Playlist record | entità |  | Database | Database | A playlist with its items and collaborators. | app/Models/Playlist.php, store:database/playlists, store:database/playlist_song, store:database/playlist_collaborators | `[{"at": "database/migrations/2015_11_23_074723_create_playlists_table.php:11", "has": "playlists"}]` |  |  |  |  |  |  |  |
| Playlist folder | entità |  | Database | Database | A folder of playlists. | app/Models/PlaylistFolder.php, store:database/playlist_folders, store:database/playlist_playlist_folder | `[{"at": "database/migrations/2022_08_10_075423_support_playlist_folders.php:11", "has": "playlist_folders"}]` |  |  |  |  |  |  |  |
| Collaboration token | entità |  | Database | Database | The token of a collaboration link. | app/Models/PlaylistCollaborationToken.php, store:database/playlist_collaboration_tokens | `[{"at": "database/migrations/2024_01_17_104332_create_playlist_collaboration_tokens_table.php:11", "has": "playlist_collaboration_tokens"}]` |  |  |  |  |  |  |  |
| Podcast record | entità |  | Database | Database | A podcast and its subscriptions. | app/Models/Podcast.php, app/Models/PodcastUserPivot.php, store:database/podcasts, store:database/podcast_user | `[{"at": "database/migrations/2024_05_08_094243_create_podcast_related_tables.php:11", "has": "podcasts"}]` |  |  |  |  |  |  |  |
| Radio station | entità |  | Database | Database | A radio station of a user. | app/Models/RadioStation.php, store:database/radio_stations | `[{"at": "database/migrations/2025_08_08_085019_support_radio_stations.php:10", "has": "radio_stations"}]` |  |  |  |  |  |  |  |
| Favorite | entità |  | Database | Database | A favourite of a user. | app/Models/Favorite.php, store:database/favorites | `[{"at": "database/migrations/2025_07_18_105237_favorites.php:16", "has": "favorites"}]` |  |  |  |  |  |  |  |
| Rating | entità |  | Database | Database | A star rating of a user. | app/Models/Rating.php, store:database/ratings | `[{"at": "database/migrations/2026_05_28_164312_create_ratings_table.php:10", "has": "ratings"}]` |  |  |  |  |  |  |  |
| Interaction | entità |  | Database | Database | The play count and last play of a song by a user. | app/Models/Interaction.php, store:database/interactions | `[{"at": "database/migrations/2015_11_23_074733_create_interactions_table.php:11", "has": "interactions"}]` |  |  |  |  |  |  |  |
| Play | entità |  | Database | Database | One play of a song, for the statistics. | app/Models/Play.php, store:database/plays | `[{"at": "database/migrations/2026_10_09_152143_create_plays_table.php:10", "has": "plays"}]` |  |  |  |  |  |  |  |
| Queue state | entità |  | Database | Database | The queue and the playback position of a user. | app/Models/QueueState.php, store:database/queue_states | `[{"at": "database/migrations/2023_12_28_223335_create_queue_states_table.php:11", "has": "queue_states"}]` |  |  |  |  |  |  |  |
| Embed | entità |  | Database | Database | An embed of a song, album, artist, playlist or favourites. | app/Models/Embed.php, store:database/embeds | `[{"at": "database/migrations/2025_09_12_133454_add_embeds_table.php:11", "has": "embeds"}]` |  |  |  |  |  |  |  |
| Theme | entità |  | Database | Database | A custom theme of a user. | app/Models/Theme.php, store:database/themes | `[{"at": "database/migrations/2025_10_17_125814_add_themes_table.php:11", "has": "themes"}]` |  |  |  |  |  |  |  |
| Transcode | entità |  | Database | Database | Where a transcoded or preview file is. | app/Models/Transcode.php, store:database/transcodes | `[{"at": "database/migrations/2025_06_07_160704_add_transcodes_table.php:11", "has": "transcodes"}]` |  |  |  |  |  |  |  |
| Song analysis | entità |  | Database | Database | The loudness and waveform of a song. | app/Models/SongAnalysis.php, store:database/song_analyses | `[{"at": "database/migrations/2026_10_02_065658_create_song_analyses_table.php:10", "has": "song_analyses"}]` |  |  |  |  |  |  |  |
| Duplicate upload | entità |  | Database | Database | An uploaded file that waits for a decision. | app/Models/DuplicateUpload.php, store:database/duplicate_uploads | `[{"at": "database/migrations/2026_03_18_171005_create_duplicate_uploads_table.php:10", "has": "duplicate_uploads"}]` |  |  |  |  |  |  |  |
| Scanned file | entità |  | Database | Database | The result of one file in a running scan. | app/Models/ScannedFile.php, store:database/scanned_files | `[{"at": "database/migrations/2026_10_14_231331_create_scanned_files_table.php:14", "has": "scanned_files"}]` |  |  |  |  |  |  |  |
| License | entità |  | Database | Database | The activated Koel Plus license. | app/Models/License.php, store:database/licenses | `[{"at": "database/migrations/2024_01_05_102651_add_license_support.php:11", "has": "licenses"}]` |  |  |  |  |  |  |  |
| Setting | entità |  | Database | Database | A setting of the installation or of an organization. | app/Models/Setting.php, store:database/settings | `[{"at": "database/migrations/2015_11_25_033351_create_settings_table.php:10", "has": "settings"}]` |  |  |  |  |  |  |  |
| Audit record | entità |  | Database | Database | The recorded changes of audited models. | app/Models/Audit.php, store:database/audits | `[{"at": "config/audit.php:172", "has": "audits"}]` |  |  |  |  |  |  |  |
| Assistant conversation | entità |  | Database | Database | The conversations with the AI assistant and their messages. | database/migrations/2026_01_11_000001_create_agent_conversations_table.php, store:database/agent_conversations, store:database/agent_conversation_messages | `[{"at": "database/migrations/2026_01_11_000001_create_agent_conversations_table.php:13", "has": "agent_conversations"}]` |  |  |  |  |  |  |  |
| Encyclopedia cache | entità |  | Database | Database | The stored answers of Last.fm. | database/migrations/2026_09_30_100000_create_encyclopedia_cache_table.php, store:database/encyclopedia_cache | `[{"at": "config/cache.php:45", "has": "encyclopedia_cache"}]` |  |  |  |  |  |  |  |
| Password reset token | entità |  | Database | Database | The token of a reset link. | database/migrations/2014_10_12_100000_create_password_resets_table.php, store:database/password_resets | `[{"at": "database/migrations/2014_10_12_100000_create_password_resets_table.php:11", "has": "password_resets"}]` |  |  |  |  |  |  |  |
| Queued job | entità |  | Database | Database | The waiting and failed jobs of the database queue. | database/migrations/2025_07_02_085134_create_jobs_table.php, database/migrations/2025_07_02_092423_create_failed_jobs_table.php, store:database/jobs, store:database/failed_jobs | `[{"at": "database/migrations/2025_07_02_085134_create_jobs_table.php:11", "has": "jobs"}]` |  |  |  |  |  |  |  |
| Mysql | database | external |  |  | The default database server. |  | `[{"at": "config/database.php:63", "has": "'driver' => 'mysql'"}]` | config/database.php:62 |  | mysql | provider | relational database | PDO connection |  |
| MariaDB | database | external |  |  | A supported database server, also used by CI. |  | `[{"at": "config/database.php:84", "has": "mariadb"}]` | config/database.php:83 |  | mariadb | provider | relational database | PDO connection |  |
| Postgres | database | external |  |  | A supported database server, also used by CI. |  | `[{"at": "config/database.php:105", "has": "pgsql"}]` | config/database.php:104 |  | postgresql | provider | relational database | PDO connection |  |
| Microsoft SQL Server | database | external |  |  | A supported database server. |  | `[{"at": "config/database.php:147", "has": "sqlsrv"}]` | config/database.php:146 |  | microsoft-sql-server | provider | relational database | PDO connection |  |
| SQLite file | filesystem | external |  |  | The database file of the SQLite connections. |  | `[{"at": "config/database.php:58", "has": "koel.sqlite"}]` | config/database.php:56 |  | sqlite |  |  |  |  |
| Redis | database | external |  |  | An optional cache, queue and Reverb scaling store. |  | `[{"at": "config/cache.php:66", "has": "redis"}]` | config/database.php:184, config/cache.php:65, config/queue.php:64 |  | redis | provider | cache and queue store | Redis protocol |  |
| Memcached | database | external |  |  | An optional cache. |  | `[{"at": "config/cache.php:55", "has": "memcached"}]` | config/cache.php:54 |  | memcached | provider | cache | Memcached protocol |  |
| Beanstalkd | coda | external |  |  | An optional queue. |  | `[{"at": "config/queue.php:45", "has": "beanstalkd"}]` | config/queue.php:44 |  |  | provider | job queue | Beanstalkd protocol |  |
| AWS SQS | coda | external |  |  | An optional queue. |  | `[{"at": "config/queue.php:54", "has": "sqs"}]` | config/queue.php:53 |  | aws.sqs | provider | job queue | AWS API calls |  |
| Pusher | servizio o API | external |  |  | The hosted WebSocket service. |  | `[{"at": "config/broadcasting.php:49", "has": "pusher"}]` | config/broadcasting.php:48, resources/assets/js/services/socketService.ts:23 |  | pusher | provider | live events and remote-control messages | API calls from the server, WebSocket from the browser |  |
| Ably | servizio o API | external |  |  | A broadcast connection the configuration offers. |  | `[{"at": "config/broadcasting.php:67", "has": "ably"}]` | config/broadcasting.php:66 |  |  | provider | live events | API calls |  |
| Algolia | servizio o API | external |  |  | An optional search engine. |  | `[{"at": "config/scout.php:102", "has": "algolia"}]` | config/scout.php:102, composer.json:25 |  | algolia | provider | full-text search | API calls through Laravel Scout |  |
| Meilisearch | servizio o API | external |  |  | An optional search engine. |  | `[{"at": "composer.json:30", "has": "meilisearch"}]` | composer.json:30, .env.example:177 |  | meilisearch | provider | full-text search | API calls through Laravel Scout |  |
| AWS S3 | servizio o API | external |  |  | Amazon S3 or a compatible store, for songs and artwork. |  | `[{"at": "config/filesystems.php:84", "has": "s3"}]` | config/filesystems.php:83, app/Services/SongStorages/S3CompatibleStorage.php |  | aws.s3 | provider | song and artwork storage | S3 API calls and presigned addresses |  |
| AWS Lambda | servizio o API | external |  |  | A function outside this repository that reports the files put into a bucket. |  | `[{"at": "app/Services/SongStorages/S3LambdaStorage.php:18", "has": "Lambda"}]` | app/Services/SongStorages/S3LambdaStorage.php:18, routes/api.base.php:374 |  | aws.lambda | piattaforma di integrazione | source of songs of an S3 bucket | calls to the object-storage routes |  |
| Dropbox | servizio o API | external |  |  | A song storage. |  | `[{"at": "app/Services/SongStorages/DropboxStorage.php:36", "has": "api.dropboxapi.com"}]` | config/filesystems.php:95, app/Services/SongStorages/DropboxStorage.php:36 |  | dropbox | provider | song storage | API calls with a refreshed OAuth token |  |
| SFTP server | servizio o API | external |  |  | A song storage over SSH. |  | `[{"at": "config/filesystems.php:103", "has": "sftp"}]` | config/filesystems.php:102 |  |  | provider | song storage | SFTP |  |
| WebDAV server | servizio o API | external |  |  | A song storage such as Nextcloud or ownCloud. |  | `[{"at": "config/filesystems.php:116", "has": "webdav"}]` | config/filesystems.php:115 |  |  | provider | song storage | WebDAV |  |
| SMTP server | servizio o API | external |  |  | The default outgoing mail server. |  | `[{"at": "config/mail.php:37", "has": "smtp"}]` | config/mail.php:36 |  |  | provider | outgoing e-mail | mail protocol |  |
| AWS Simple Email Service | servizio o API | external |  |  | A mailer the configuration offers. |  | `[{"at": "config/mail.php:48", "has": "ses"}]` | config/mail.php:47, config/services.php:27 |  | aws.ses | provider | outgoing e-mail | API calls |  |
| Mailgun | servizio o API | external |  |  | A mailer the configuration offers. |  | `[{"at": "config/mail.php:52", "has": "mailgun"}]` | config/mail.php:51, config/services.php:18 |  | mailgun | provider | outgoing e-mail | API calls |  |
| Postmark | servizio o API | external |  |  | A mailer the configuration offers. |  | `[{"at": "config/mail.php:56", "has": "postmark"}]` | config/mail.php:55 |  | postmark | provider | outgoing e-mail | API calls |  |
| Slack | servizio o API | external |  |  | An optional log channel for critical errors. |  | `[{"at": "config/logging.php:50", "has": "LOG_SLACK_WEBHOOK_URL"}]` | config/logging.php:48 |  | slack | piattaforma di integrazione | critical error messages | incoming webhook |  |
| Sentry | servizio o API | external |  |  | Receives unhandled exceptions when a DSN is set. |  | `[{"at": "bootstrap/app.php:87", "has": "SentryIntegration::handles"}]` | bootstrap/app.php:86 |  | sentry | provider | error reports | API calls through the SDK |  |
| Laravel Nightwatch | servizio o API | external |  |  | Monitoring through an installed package with no configuration in this repository. |  | `[{"at": "composer.json:46", "has": "laravel/nightwatch"}]` | composer.json:46 |  | laravel-nightwatch | provider | application monitoring | package agent |  |
| Last.fm | servizio o API | external |  |  | Artist and album information, scrobbles and loved tracks. |  | `[{"at": "config/koel.php:155", "has": "ws.audioscrobbler.com"}]` | app/Http/Integrations/Lastfm/LastfmConnector.php, config/koel.php:155 |  | lastfm | piattaforma di integrazione | music information and scrobbling | signed API calls and an authorization callback |  |
| ListenBrainz | servizio o API | external |  |  | Receives listens. |  | `[{"at": "config/koel.php:158", "has": "api.listenbrainz.org"}]` | app/Http/Integrations/ListenBrainz/ListenBrainzConnector.php, config/koel.php:158 |  | listenbrainz | piattaforma di integrazione | scrobbling | API calls with the user's token |  |
| MusicBrainz | servizio o API | external |  |  | Identifiers, releases and tracks. |  | `[{"at": "config/koel.php:144", "has": "musicbrainz.org/ws/2"}]` | app/Http/Integrations/MusicBrainz/MusicBrainzConnector.php, config/koel.php:144 |  | musicbrainz | provider | music metadata | rate-limited API calls |  |
| Cover Art Archive | servizio o API | external |  |  | Album covers by MusicBrainz identifier. |  | `[{"at": "config/koel.php:145", "has": "coverartarchive.org"}]` | app/Http/Integrations/CoverArtArchive/CoverArtArchiveConnector.php, config/koel.php:145 |  |  | provider | album covers | API calls |  |
| Wikidata | servizio o API | external |  |  | The entity of an artist or album: its Wikipedia page and image. |  | `[{"at": "app/Http/Integrations/Wikidata/WikidataConnector.php:14", "has": "www.wikidata.org"}]` | app/Http/Integrations/Wikidata/WikidataConnector.php:14 |  |  | provider | links and artist images | API calls |  |
| Wikipedia | servizio o API | external |  |  | The summary of an artist or album page. |  | `[{"at": "app/Http/Integrations/Wikipedia/WikipediaConnector.php:14", "has": "en.wikipedia.org"}]` | app/Http/Integrations/Wikipedia/WikipediaConnector.php:14 |  | wikipedia | provider | descriptions | API calls |  |
| Wikimedia Commons | servizio o API | external |  |  | The files of artist images. |  | `[{"at": "app/Pipelines/Encyclopedia/GetArtistImageUsingWikidataId.php:64", "has": "commons.wikimedia.org"}]` | app/Pipelines/Encyclopedia/GetArtistImageUsingWikidataId.php:64 |  |  | provider | artist images | file downloads |  |
| Spotify | servizio o API | external |  |  | Artist images and album covers. |  | `[{"at": "app/Http/Integrations/Spotify/SpotifyClient.php:34", "has": "requestCredentialsToken"}]` | app/Http/Integrations/Spotify/SpotifyClient.php |  | spotify | provider | artwork | API calls with client credentials |  |
| Apple iTunes Search | servizio o API | external |  |  | The store page of a track and the feed of an Apple podcast. |  | `[{"at": "config/koel.php:167", "has": "itunes.apple.com"}]` | app/Http/Integrations/iTunes/ITunesConnector.php, config/koel.php:167 |  |  | provider | store links and podcast feeds | API calls |  |
| Youtube | servizio o API | external |  |  | Videos related to a song, and the player of a chosen video. |  | `[{"at": "config/koel.php:150", "has": "googleapis.com/youtube"}]` | app/Http/Integrations/YouTube/YouTubeConnector.php, config/koel.php:150, package.json:62 |  | youtube | provider | related videos | Data API calls and the embedded player |  |
| Ticketmaster | servizio o API | external |  |  | The events of an artist. |  | `[{"at": "config/koel.php:171", "has": "app.ticketmaster.com"}]` | app/Http/Integrations/Ticketmaster/TicketmasterConnector.php, config/koel.php:171 |  | ticketmaster | provider | live events | API calls |  |
| IPinfo | servizio o API | external |  |  | The country of a visitor's address. |  | `[{"at": "config/koel.php:176", "has": "api.ipinfo.io"}]` | app/Http/Integrations/IPinfo/IPinfoConnector.php, config/koel.php:176 |  | ipinfo | provider | geolocation | API calls |  |
| Gravatar | servizio o API | external |  |  | The avatar of a user without one. |  | `[{"at": "config/services.php:55", "has": "gravatar.com"}]` | app/Helpers.php:108, config/services.php:55 |  | gravatar | provider | avatars | image addresses |  |
| Lemon Squeezy | gateway | external |  |  | The checkout and the license keys of Koel Plus. |  | `[{"at": "app/Http/Integrations/LemonSqueezy/LemonSqueezyConnector.php:16", "has": "api.lemonsqueezy.com"}]` | app/Http/Integrations/LemonSqueezy/LemonSqueezyConnector.php:16, resources/assets/js/composables/useKoelPlus.ts:16 |  | lemonsqueezy | provider | payment and license keys | API calls and an embedded checkout |  |
| GitHub | servizio o API | external |  |  | The tags that tell the latest version, and the repository of the releases. |  | `[{"at": "app/Services/ApplicationInformationService.php:22", "has": "api.github.com"}]` | app/Services/ApplicationInformationService.php:22, .github/workflows/release.yml:55 |  | github | provider | latest version and release files | API calls |  |
| Github Actions | servizio o API | external |  |  | Runs tests, lint and the release. |  | `[{"at": ".github/workflows/release.yml:6", "has": "Upload Release Assets"}]` | .github/workflows |  | github.actions | provider | continuous integration | workflow files |  |
| Google OAuth | autenticazione | external |  |  | Signs users in with Google. |  | `[{"at": "app/Http/Controllers/SSO/GoogleCallbackController.php:17", "has": "driver('google')"}]` | config/services.php:47, app/Http/Controllers/SSO/GoogleCallbackController.php |  | google.oauth | provider | sign-in | OAuth redirect and callback |  |
| OpenID Connect provider | autenticazione | external |  |  | The identity provider the administrator configures. |  | `[{"at": "app/Socialite/OpenIDConnect/Provider.php:44", "has": "openid-configuration"}]` | config/services.php:39, app/Socialite/OpenIDConnect/Provider.php |  |  | provider | sign-in | OpenID Connect discovery, redirect and callback |  |
| Reverse proxy | gateway | external |  |  | A proxy in front of the server that authenticates users and passes their name in headers. |  | `[{"at": "config/koel.php:236", "has": "PROXY_AUTH_USER_HEADER"}]` | app/Services/Auth/ProxyAuthService.php, config/koel.php:235 |  |  | provider | sign-in | trusted request headers |  |
| Have I Been Pwned | servizio o API | external |  |  | Laravel's check of new passwords against known leaks, in production. |  | `[{"at": "app/Providers/AuthServiceProvider.php:75", "has": "uncompromised"}]` | app/Providers/AuthServiceProvider.php:75 |  |  | provider | leaked password check | API calls by the framework's password rule |  |
| Openai | servizio o API | external |  |  | A model provider an administrator can choose for the assistant. |  | `[{"at": "app/Values/AiSettings.php:12", "has": "Lab::OpenAI"}]` | app/Values/AiSettings.php:12, config/ai.php:107 |  | openai | provider | language model | API calls through Laravel AI |  |
| Anthropic | servizio o API | external |  |  | A model provider an administrator can choose for the assistant. |  | `[{"at": "app/Values/AiSettings.php:13", "has": "Lab::Anthropic"}]` | app/Values/AiSettings.php:13, config/ai.php:52 |  | anthropic | provider | language model | API calls through Laravel AI |  |
| Gemini AI | servizio o API | external |  |  | A model provider an administrator can choose for the assistant. |  | `[{"at": "app/Values/AiSettings.php:14", "has": "Lab::Gemini"}]` | app/Values/AiSettings.php:14, config/ai.php:81 |  | geminiai | provider | language model | API calls through Laravel AI |  |
| Deepseek | servizio o API | external |  |  | A model provider an administrator can choose for the assistant. |  | `[{"at": "app/Values/AiSettings.php:15", "has": "Lab::DeepSeek"}]` | app/Values/AiSettings.php:15, config/ai.php:71 |  | deepseek | provider | language model | API calls through Laravel AI |  |
| Groq | servizio o API | external |  |  | A model provider an administrator can choose for the assistant. |  | `[{"at": "app/Values/AiSettings.php:16", "has": "Lab::Groq"}]` | app/Values/AiSettings.php:16, config/ai.php:86 |  | groq | provider | language model | API calls through Laravel AI |  |
| Mistral AI | servizio o API | external |  |  | A model provider an administrator can choose for the assistant. |  | `[{"at": "app/Values/AiSettings.php:17", "has": "Lab::Mistral"}]` | app/Values/AiSettings.php:17, config/ai.php:96 |  | mistralai | provider | language model | API calls through Laravel AI |  |
| OpenRouter | servizio o API | external |  |  | A model provider an administrator can choose for the assistant. |  | `[{"at": "app/Values/AiSettings.php:18", "has": "Lab::OpenRouter"}]` | app/Values/AiSettings.php:18, config/ai.php:112 |  | openrouter | provider | language model | API calls through Laravel AI |  |
| X AI | servizio o API | external |  |  | A model provider an administrator can choose for the assistant. |  | `[{"at": "app/Values/AiSettings.php:19", "has": "Lab::xAI"}]` | app/Values/AiSettings.php:19, config/ai.php:122 |  | xai | provider | language model | API calls through Laravel AI |  |
| Podcast feeds | servizio o API | external |  |  | The feeds and the audio files of podcasts. |  | `[{"at": "app/Services/Podcast/PodcastService.php:350", "has": "Poddle::fromXml"}]` | app/Services/Podcast/PodcastService.php:350 |  |  | piattaforma di integrazione | source of podcasts | RSS feeds and file downloads |  |
| Radio streams | servizio o API | external |  |  | The internet radio streams. |  | `[{"at": "app/Services/Radio/RadioStreamConnector.php:63", "has": "fopen($pinnedUrl"}]` | app/Services/Radio/RadioStreamConnector.php:63 |  |  | piattaforma di integrazione | source of radio audio | HTTP streams with ICY metadata |  |
| CDN | gateway | external |  |  | An optional content delivery network for the static files. |  | `[{"at": "config/koel.php:181", "has": "CDN_URL"}]` | config/koel.php:181 |  |  | provider | static file delivery | file addresses |  |
| Subsonic client | applicazione | external |  |  | Any player that speaks the Subsonic protocol. |  | `[{"at": "routes/subsonic.php:125", "has": "prefix('rest')"}]` | routes/subsonic.php:125 |  |  | piattaforma di integrazione | player of the library | Subsonic API calls |  |
| Mobile app | applicazione | unseen |  |  | The Koel mobile apps, which sign in with a one-time token shown as a QR code. |  | `[{"at": "resources/assets/js/components/profile-preferences/QRLogin.vue:46", "has": "host: window.KOEL.base_url"}]` |  |  |  |  |  |  | another repository, described in docs/mobile-apps.md |

## 4. Flows

### Sign-in with a password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Listener, Sign in, Sign-in API, Authentication service, User, Access token, Application cache, Browser session store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | submit of the sign-in form |

**Effects**

| node | what |
| --- | --- |
| Browser session store | the session token is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | Sign in | e-mail and password | attiva | resources/assets/js/components/auth/CredentialsLoginForm.vue:96 | authService.login |
| 2 | Sign in | Sign-in API | e-mail and password | chiama | resources/assets/js/services/authService.ts:29 | http.post<LoginResponse>('me' |
| 3 | Sign-in API | Authentication service | credentials | chiama | app/Http/Controllers/API/Auth/LoginWithCredentialsController.php:20 | authenticate( |
| 4 | User | Authentication service | password hash | legge | app/Services/Auth/AuthenticationService.php:34 | findFirstWhere('email' |
| 5 | Authentication service | Access token | API and audio tokens | scrive | app/Services/Auth/TokenManager.php:16 | createToken( |
| 6 | Authentication service | Application cache | pair of tokens | scrive | app/Services/Auth/TokenManager.php:26 | app.composite-tokens |
| 7 | Sign-in API | Sign in | token, or the demand for a code | trasferisce | app/Http/Controllers/API/Auth/LoginWithCredentialsController.php:25 | logUserInOrStartTwoFactorChallenge |
| 8 | Sign in | Browser session store | API token | scrive | resources/assets/js/services/authService.ts:83 | setApiToken(compositeToken.token) |

### Second-factor check at sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Sign in, Sign-in API, Authentication service, Application cache, User, Access token, Browser session store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | submit of the code |

**Effects**

| node | what |
| --- | --- |
| Browser session store | the session token is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sign in | Sign-in API | login token and code | chiama | resources/assets/js/services/authService.ts:42 | me/two-factor-challenge |
| 2 | Sign-in API | Authentication service | login token and code | chiama | app/Http/Controllers/API/Auth/TwoFactorChallengeController.php:21 | loginViaTwoFactorChallenge |
| 3 | Application cache | Authentication service | user of the login token | legge | app/Services/Auth/AuthenticationService.php:165 | Cache::get($cacheKey) |
| 4 | User | Authentication service | two-factor secret and recovery codes | legge | app/Services/Auth/AuthenticationService.php:70 | twoFactorAuth->verify |
| 5 | Authentication service | Access token | tokens | scrive | app/Services/Auth/TokenManager.php:16 | createToken( |
| 6 | Sign in | Browser session store | API token | scrive | resources/assets/js/services/authService.ts:41 | setTokensUsingCompositeToken |

### Sign-in with a passkey

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Sign in, Sign-in API, Authentication service, Application cache, Passkey, Access token, Browser session store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | click on the passkey button |

**Effects**

| node | what |
| --- | --- |
| Browser session store | the session token is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sign in | Sign-in API | request of the options, then the credential | chiama | resources/assets/js/services/passkeyService.ts:43 | me/passkey-login |
| 2 | Sign-in API | Authentication service | credential | chiama | app/Http/Controllers/API/Auth/Passkey/LoginController.php:22 | verifyLogin |
| 3 | Authentication service | Application cache | login options | scrive | app/Services/Auth/PasskeyService.php:53 | Cache::set |
| 4 | Application cache | Authentication service | login options | legge | app/Services/Auth/PasskeyService.php:67 | passkey login options |
| 5 | Passkey | Authentication service | public key | legge | app/Services/Auth/PasskeyService.php:73 | verifyPasskey |
| 6 | Authentication service | Access token | tokens | scrive | app/Services/Auth/TokenManager.php:16 | createToken( |
| 7 | Sign-in API | Browser session store | API token | trasferisce | app/Http/Controllers/API/Auth/Passkey/LoginController.php:27 | logUserIn($user) |

### Sign-in with Google

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Sign in, Single sign-on routes, Google OAuth, User management API, User, Authentication service, Access token, Browser session store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | click on the Google button |
| rotta | Single sign-on routes | GET /auth/google/callback |

**Effects**

| node | what |
| --- | --- |
| Browser session store | the session token is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sign in | Single sign-on routes | opening of the sign-in window | chiama | resources/assets/js/components/auth/sso/GoogleLoginButton.vue:21 | /auth/google/redirect |
| 2 | Single sign-on routes | Google OAuth | authorization request | chiama | routes/web.base.php:54 | driver('google')->redirect |
| 3 | Google OAuth | Single sign-on routes | identity | trasferisce | app/Http/Controllers/SSO/GoogleCallbackController.php:17 | driver('google')->user() |
| 4 | Single sign-on routes | User management API | identity | chiama | app/Http/Controllers/SSO/GoogleCallbackController.php:18 | createOrUpdateUserFromSso |
| 5 | User management API | User | account | scrive | app/Services/UserService.php:69 | existingUser->update |
| 6 | Single sign-on routes | Authentication service | user | chiama | app/Http/Controllers/SSO/GoogleCallbackController.php:20 | logUserInOrStartTwoFactorChallenge |
| 7 | Authentication service | Access token | tokens | scrive | app/Services/Auth/TokenManager.php:16 | createToken( |
| 8 | Single sign-on routes | Sign in | tokens | trasferisce | resources/assets/js/composables/useSsoLogin.ts:38 | onLoginResponse(message.data) |
| 9 | Sign in | Browser session store | API token | scrive | resources/assets/js/services/authService.ts:83 | setApiToken |

### Sign-in with OpenID Connect

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Sign in, Single sign-on routes, OpenID Connect provider, User management API, User, Authentication service, Access token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | click on the OpenID button |
| rotta | Single sign-on routes | GET /auth/oidc/callback |

**Effects**

| node | what |
| --- | --- |
| Access token | tokens of the session |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sign in | Single sign-on routes | opening of the sign-in window | chiama | resources/assets/js/components/auth/sso/OpenIDLoginButton.vue:56 | /auth/oidc/redirect |
| 2 | Single sign-on routes | OpenID Connect provider | discovery and authorization request | chiama | app/Socialite/OpenIDConnect/Provider.php:44 | openid-configuration |
| 3 | OpenID Connect provider | Single sign-on routes | identity | trasferisce | app/Socialite/OpenIDConnect/Provider.php:67 | userinfo_endpoint |
| 4 | Single sign-on routes | User management API | identity | chiama | app/Http/Controllers/SSO/OpenIDConnectCallbackController.php:18 | createOrUpdateUserFromSso |
| 5 | User management API | User | account | scrive | app/Services/UserService.php:69 | existingUser->update |
| 6 | Single sign-on routes | Authentication service | user | chiama | app/Http/Controllers/SSO/OpenIDConnectCallbackController.php:20 | logUserInOrStartTwoFactorChallenge |
| 7 | Authentication service | Access token | tokens | scrive | app/Services/Auth/TokenManager.php:16 | createToken( |

### Sign-in through a reverse proxy

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Reverse proxy, App pages, Authentication service, User, Access token, App start, Browser session store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | App pages | GET / |

**Effects**

| node | what |
| --- | --- |
| Browser session store | the session token is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reverse proxy | App pages | request with the user's headers | chiama | app/Http/Controllers/IndexController.php:18 | koel.proxy_auth.enabled |
| 2 | App pages | Authentication service | request | chiama | app/Http/Controllers/IndexController.php:20 | tryGetProxyAuthenticatedUserFromRequest |
| 3 | Authentication service | User | account | scrive | app/Services/Auth/ProxyAuthService.php:38 | createOrUpdateUserFromSso |
| 4 | Authentication service | Access token | tokens | scrive | app/Services/Auth/TokenManager.php:16 | createToken( |
| 5 | App pages | App start | token in the page | trasferisce | resources/views/index.blade.php:20 | auth_token |
| 6 | App start | Browser session store | API token | scrive | resources/assets/js/App.vue:138 | setTokensUsingCompositeToken |

### Sign-in of the mobile app with a QR code

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Profile and preferences, Sign-in API, Authentication service, Application cache, Mobile app, Access token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile and preferences | opening of the QR sign-in |
| rotta | Sign-in API | POST /api/me/otp |

**Effects**

| node | what |
| --- | --- |
| Access token | tokens of the mobile session |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Profile and preferences | Sign-in API | request of a one-time token | chiama | resources/assets/js/services/authService.ts:99 | one-time-token |
| 2 | Sign-in API | Authentication service | user | chiama | app/Http/Controllers/API/GetOneTimeTokenController.php:15 | generateOneTimeToken |
| 3 | Authentication service | Application cache | one-time token | scrive | app/Services/Auth/AuthenticationService.php:149 | one-time token |
| 4 | Profile and preferences | Mobile app | host and token as a QR code | trasferisce | resources/assets/js/components/profile-preferences/QRLogin.vue:46 | host: window.KOEL.base_url |
| 5 | Mobile app | Sign-in API | one-time token | chiama | routes/api.base.php:129 | me/otp |
| 6 | Sign-in API | Access token | tokens | scrive | app/Http/Controllers/API/Auth/LoginWithOneTimeTokenController.php:20 | loginViaOneTimeToken |

### Sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Side panel, Sign-in API, Authentication service, Access token, Browser session store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Side panel | click on log out |

**Effects**

| node | what |
| --- | --- |
| Access token | the tokens are deleted |
| Browser session store | the token is removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Side panel | Sign-in API | bearer token | chiama | resources/assets/js/services/authService.ts:60 | http.delete('me') |
| 2 | Sign-in API | Authentication service | bearer token | chiama | app/Http/Controllers/API/Auth/LogoutController.php:17 | logoutViaBearerToken |
| 3 | Authentication service | Access token | deletion | scrive | app/Services/Auth/TokenManager.php:70 | ->delete() |
| 4 | Side panel | Browser session store | removal of the token | scrive | resources/assets/js/services/authService.ts:87 | lsRemove(API_TOKEN_STORAGE_KEY) |

### Password reset

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Sign in, Sign-in API, Authentication service, Password reset token, Mailer, SMTP server, Reset password, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | submit of the forgotten-password form |
| controllo dell'interfaccia | Reset password | submit of the new password |

**Effects**

| node | what |
| --- | --- |
| User | the password is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sign in | Sign-in API | e-mail | chiama | resources/assets/js/services/authService.ts:91 | forgot-password |
| 2 | Sign-in API | Authentication service | e-mail | chiama | app/Http/Controllers/API/ForgotPasswordController.php:15 | trySendResetPasswordLink |
| 3 | Authentication service | Password reset token | token | scrive | app/Services/Auth/AuthenticationService.php:108 | sendResetLink |
| 4 | Authentication service | Mailer | link with the token | chiama | app/Providers/AuthServiceProvider.php:48 | ResetPassword::toMailUsing |
| 5 | Mailer | SMTP server | e-mail | trasferisce | config/mail.php:37 | smtp |
| 6 | SMTP server | Reset password | link opened by the person | attiva | app/Providers/AuthServiceProvider.php:57 | reset-password/ |
| 7 | Reset password | Sign-in API | new password and token | chiama | resources/assets/js/services/authService.ts:94 | reset-password |
| 8 | Authentication service | User | password hash | scrive | app/Services/Auth/AuthenticationService.php:137 | $user->save() |

### Two-factor enrolment

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Profile and preferences, Profile API, Authentication service, User, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile and preferences | submit of the confirmation code |

**Effects**

| node | what |
| --- | --- |
| User | two-factor sign-in is on |
| Mailer | a security notice is sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Profile and preferences | Profile API | enrolment and code | chiama | resources/assets/js/services/authService.ts:47 | me/two-factor |
| 2 | Profile API | Authentication service | code | chiama | app/Http/Controllers/API/Auth/TwoFactor/ConfirmController.php:26 | twoFactorAuth->confirm |
| 3 | Authentication service | User | secret and recovery codes | scrive | app/Services/Auth/TwoFactorAuthenticator.php:61 | $user->save() |
| 4 | Authentication service | Mailer | security notice | chiama | app/Services/Auth/TwoFactorAuthenticator.php:63 | notifyTwoFactorEnabled |

### Passkey registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Profile and preferences, Profile API, Authentication service, Passkey |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile and preferences | submit of the passkey form |

**Effects**

| node | what |
| --- | --- |
| Passkey | a passkey is stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Profile and preferences | Profile API | options request and new credential | chiama | resources/assets/js/services/passkeyService.ts:71 | me/passkeys |
| 2 | Profile API | Authentication service | credential | chiama | app/Http/Controllers/API/Auth/Passkey/PasskeyController.php:27 | function store |
| 3 | Authentication service | Passkey | public key | scrive | app/Services/Auth/PasskeyService.php:163 | storePasskey |

### User invitation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Settings, User management API, User, Mailer, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | submit of the invitation form |

**Effects**

| node | what |
| --- | --- |
| SMTP server | the invitation is sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Settings | e-mails and role | attiva | resources/assets/js/components/user/InviteUserForm.vue:80 | invitationService.invite |
| 2 | Settings | User management API | e-mails and role | chiama | resources/assets/js/services/invitationService.ts:15 | http.post<User[]>('invitations' |
| 3 | User management API | User | prospect with a token | scrive | app/Services/UserInvitationService.php:57 | ->create([ |
| 4 | User management API | Mailer | invitation | chiama | app/Services/UserInvitationService.php:68 | new UserInvite |
| 5 | Mailer | SMTP server | e-mail | trasferisce | config/mail.php:37 | smtp |

### Invitation acceptance

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Accept invitation, User management API, User, Authentication service, Access token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Accept invitation | submit of the acceptance form |

**Effects**

| node | what |
| --- | --- |
| User | the account is active |
| Access token | the person is signed in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User management API | Accept invitation | prospect | trasferisce | resources/assets/js/services/invitationService.ts:6 | invitations?token= |
| 2 | Accept invitation | User management API | name and password | chiama | resources/assets/js/services/invitationService.ts:9 | invitations/accept |
| 3 | User management API | User | completed account | scrive | app/Services/UserInvitationService.php:82 | $user->update |
| 4 | User management API | Authentication service | credentials | chiama | app/Http/Controllers/API/UserInvitationController.php:50 | auth->login |
| 5 | Authentication service | Access token | tokens | scrive | app/Services/Auth/TokenManager.php:16 | createToken( |

### E-mail address change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Profile and preferences, Profile API, Mailer, Application cache, SMTP server, Confirm email change, Sign-in API, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile and preferences | submit of the profile |
| controllo dell'interfaccia | Confirm email change | confirmation of the link |

**Effects**

| node | what |
| --- | --- |
| User | the e-mail is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Profile and preferences | Profile API | new e-mail | chiama | resources/assets/js/services/authService.ts:67 | http.put<User>('me' |
| 2 | Profile API | Mailer | new e-mail | chiama | app/Services/UserService.php:115 | emailChangeService->requestChange |
| 3 | Mailer | Application cache | request token | scrive | app/Services/EmailChangeService.php:36 | Cache::put |
| 4 | Mailer | SMTP server | confirmation link | trasferisce | app/Services/EmailChangeService.php:57 | new ConfirmEmailChange |
| 5 | SMTP server | Confirm email change | link opened by the person | attiva | app/Services/EmailChangeService.php:53 | email-change/ |
| 6 | Confirm email change | Sign-in API | signed path | chiama | resources/assets/js/services/authService.ts:97 | confirmEmailChange |
| 7 | Sign-in API | User | new e-mail | scrive | app/Services/EmailChangeService.php:92 | 'email' => $newEmail |

### Password change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Profile and preferences, Profile API, User, Access token, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile and preferences | submit of the password form |

**Effects**

| node | what |
| --- | --- |
| User | the password is changed |
| Mailer | a security notice is sent |
| Access token | other sessions are closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Profile and preferences | Profile API | current and new password | chiama | resources/assets/js/services/authService.ts:71 | me/password |
| 2 | Profile API | User | password hash | scrive | app/Http/Controllers/API/ChangePasswordController.php:41 | changePassword |
| 3 | Profile API | Access token | new token, other sessions deleted | scrive | app/Http/Controllers/API/ChangePasswordController.php:44 | destroyOtherSessions |
| 4 | Profile API | Mailer | security notice | chiama | app/Services/UserService.php:88 | notifyPasswordChanged |

### Demo session

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Browser, Demo pages, User, App pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Demo pages | GET /demo/new-session |

**Effects**

| node | what |
| --- | --- |
| App pages | the sign-in form is filled with the demo account |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Demo pages | page request | chiama | routes/web.base.php:30 | DemoIndexController |
| 2 | Demo pages | User | demo account of the visitor | scrive | app/Http/Controllers/Demo/NewSessionController.php:29 | createUser |
| 3 | Demo pages | App pages | demo account | trasferisce | app/Http/Controllers/Demo/NewSessionController.php:36 | redirect('/') |

### Application load

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | App pages, App start, Initial data API, Setting, Playlist record, Queue state, License service, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | App pages | GET / |

**Effects**

| node | what |
| --- | --- |
| App start | the player is ready |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | App pages | App start | page with the global settings | trasferisce | resources/views/base.blade.php:54 | window.KOEL |
| 2 | App start | Initial data API | request | chiama | resources/assets/js/stores/commonStore.ts:64 | http.get<CommonStoreState>('data') |
| 3 | Initial data API | License service | status request | chiama | app/Http/Controllers/API/FetchInitialDataController.php:50 | getStatus |
| 4 | Setting | Initial data API | settings | legge | app/Http/Controllers/API/FetchInitialDataController.php:61 | getInstallWideAsKeyValueArray |
| 5 | Playlist record | Initial data API | playlists | legge | app/Http/Controllers/API/FetchInitialDataController.php:66 | getAllAccessibleByUser |
| 6 | Queue state | Initial data API | queue and position | legge | app/Http/Controllers/API/FetchInitialDataController.php:93 | getQueueState |
| 7 | Initial data API | GitHub | request of the latest tag | chiama | app/Services/ApplicationInformationService.php:22 | api.github.com |
| 8 | Initial data API | App start | initial data | trasferisce | resources/assets/js/components/utils/AppInitializer.vue:42 | commonStore.init |

### Home overview

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Home, Initial data API, Song, Album record, Artist record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Home | opening of the screen |

**Effects**

| node | what |
| --- | --- |
| Home | the shelves are shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Home | Initial data API | request | chiama | resources/assets/js/components/screens/HomeScreen.vue:230 | overviewStore.fetch |
| 2 | Song | Initial data API | played, added and similar songs | legge | app/Http/Controllers/API/FetchOverviewController.php:32 | getRecentlyPlayed |
| 3 | Album record | Initial data API | most played and random albums | legge | app/Http/Controllers/API/FetchOverviewController.php:37 | albumRepository->getMostPlayed |
| 4 | Artist record | Initial data API | most played and random artists | legge | app/Http/Controllers/API/FetchOverviewController.php:38 | artistRepository->getMostPlayed |
| 5 | Initial data API | Home | shelves | trasferisce | resources/assets/js/stores/overviewStore.ts:24 | http.get |

### Library browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Listener, All Songs, Albums, Artists, Album, Artist, Genres, Library API, Song, Album record, Genre |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | All Songs | opening of the list |
| controllo dell'interfaccia | Albums | opening of the list |
| controllo dell'interfaccia | Artists | opening of the list |
| controllo dell'interfaccia | Album | opening of an album |
| controllo dell'interfaccia | Artist | opening of an artist |
| controllo dell'interfaccia | Genres | opening of the genres |

**Effects**

| node | what |
| --- | --- |
| All Songs | the songs are shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | All Songs | opening and sorting of the list | attiva | resources/assets/js/components/screens/AllSongsScreen.vue:114 | paginateSongs |
| 2 | All Songs | Library API | page request | chiama | resources/assets/js/stores/playableStore.ts:371 | songs?${query} |
| 3 | Albums | Library API | page request | chiama | resources/assets/js/stores/albumStore.ts:117 | albums?${query} |
| 4 | Artists | Library API | page request | chiama | resources/assets/js/stores/artistStore.ts:120 | artists?${query} |
| 5 | Album | Library API | album and its songs | chiama | resources/assets/js/components/screens/AlbumScreen.vue:180 | fetchSongsForAlbum |
| 6 | Artist | Library API | artist and songs | chiama | resources/assets/js/components/screens/ArtistScreen.vue:213 | fetchSongsForArtist |
| 7 | Genres | Library API | genres and songs of one | chiama | resources/assets/js/stores/genreStore.ts:4 | http.get<Genre[]>('genres') |
| 8 | Song | Library API | songs | legge | app/Http/Controllers/API/SongController.php:34 | songRepository->paginate |
| 9 | Album record | Library API | albums | legge | app/Http/Controllers/API/AlbumController.php:30 | repository->paginate |
| 10 | Genre | Library API | genre summaries | legge | app/Http/Controllers/API/GenreController.php:24 | getGenreSummaries |
| 11 | Library API | All Songs | songs | trasferisce | resources/assets/js/stores/playableStore.ts:371 | CursorPaginatorResource |

### Song editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Edit song dialog, Library API, Media scanner, Song, Album record, Artist record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Edit song dialog | submit of the form |

**Effects**

| node | what |
| --- | --- |
| Song | the songs are updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Edit song dialog | Library API | new tags and lyrics | chiama | resources/assets/js/stores/playableStore.ts:220 | http.put<SongUpdateResult>('songs' |
| 2 | Library API | Media scanner | new tags | chiama | app/Http/Controllers/API/SongController.php:56 | updateSongs |
| 3 | Media scanner | Artist record | artist | scrive | app/Services/SongService.php:146 | Artist::getOrCreate |
| 4 | Media scanner | Album record | album | scrive | app/Services/SongService.php:147 | Album::getOrCreate |
| 5 | Media scanner | Song | tags | scrive | app/Services/SongService.php:119 | function updateSong |

### Song deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | All Songs, Library API, Media scanner, Song, File deletion jobs, Song storage, Media folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | All Songs | Delete from the context menu |

**Effects**

| node | what |
| --- | --- |
| Media folder | the files are removed or backed up |
| Song | the songs are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | All Songs | Library API | song ids | chiama | resources/assets/js/stores/playableStore.ts:395 | http.delete('songs' |
| 2 | Library API | Media scanner | song ids | chiama | app/Http/Controllers/API/SongController.php:75 | function destroy |
| 3 | Media scanner | Song | deletion | scrive | app/Services/SongService.php:264 | ->delete() |
| 4 | Media scanner | File deletion jobs | file locations | attiva | app/Services/SongService.php:273 | new DeleteSongFilesJob |
| 5 | File deletion jobs | Song storage | file location | chiama | app/Jobs/DeleteSongFilesJob.php:24 | $storage->delete |
| 6 | Song storage | Media folder | deletion or backup | scrive | app/Services/SongStorages/LocalStorage.php:72 | File::move |

### Song visibility change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | All Songs, Library API, Media scanner, Song |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | All Songs | Make public or private in the context menu |

**Effects**

| node | what |
| --- | --- |
| Song | the visibility is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | All Songs | Library API | song ids | chiama | resources/assets/js/stores/playableStore.ts:403 | songs/publicize |
| 2 | Library API | Media scanner | songs | chiama | app/Http/Controllers/API/PublicizeSongsController.php:22 | markSongsAsPublic |
| 3 | Media scanner | Song | public flag | scrive | app/Services/SongService.php:202 | is_public |

### Folder browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Media Browser, Media browser API, Folder, Song |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Media Browser | opening of a folder |

**Effects**

| node | what |
| --- | --- |
| Media Browser | the folder is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Media Browser | Media browser API | folder | chiama | resources/assets/js/services/mediaBrowser.ts:26 | browse/folders |
| 2 | Folder | Media browser API | subfolders | legge | app/Http/Controllers/API/MediaBrowser/FetchSubfoldersController.php:22 | getSubfolderView |
| 3 | Song | Media browser API | songs of the folder | legge | resources/assets/js/services/mediaBrowser.ts:29 | browse/songs |
| 4 | Media browser API | Media Browser | folders and songs | trasferisce | app/Http/Controllers/API/MediaBrowser/FetchSubfoldersController.php:27 | subfolders |

### Library scan

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, funzionale |
| nodes | Administrator, Daily library scan, Command job, Scan command, Media scanner, Media folder, Song, Scanned file, Search index files, Event broadcasts, Log files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Daily library scan | daily |
| comando | Scan command | php artisan koel:scan |

**Effects**

| node | what |
| --- | --- |
| Song | the library follows the media folder |
| Search index files | the songs can be found |
| Scanned file | the results of the scan |
| Log files | a scan log |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Daily library scan | Command job | command name | attiva | routes/console.php:6 | RunCommandJob('koel:scan') |
| 2 | Command job | Scan command | command name | chiama | app/Jobs/RunCommandJob.php:30 | Artisan::call |
| 3 | Administrator | Scan command | command | attiva | app/Console/Commands/ScanCommand.php:24 | koel:scan |
| 4 | Scan command | Media scanner | media path | chiama | app/Console/Commands/ScanCommand.php:120 | directoryScanner->scan |
| 5 | Media folder | Media scanner | file names and audio tags | legge | app/Services/Scanners/FileScanner.php:24 | getID3->analyze |
| 6 | Media scanner | Song | songs | scrive | app/Services/SongService.php:349 | Song::query()->create |
| 7 | Media scanner | Scanned file | result of each file | scrive | app/Services/Scanners/ScanRecorder.php:54 | recordScannedFiles |
| 8 | Media scanner | Search index files | searchable text | scrive | app/Services/Scanners/ScanIndexer.php:84 | $songs->searchable() |
| 9 | Media scanner | Event broadcasts | scan summary | attiva | app/Services/Scanners/DirectoryScanner.php:63 | MediaScanCompleted |
| 10 | Event broadcasts | Song | deletion of missing songs | scrive | app/Listeners/DeleteNonExistingRecordsPostScan.php:33 | deleteLocalSongsMissingFromScan |
| 11 | Event broadcasts | Log files | scan log | scrive | app/Listeners/WriteScanLog.php:26 | logs/sync- |

### Media path setting

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Settings, Settings API, Setting, Media scanner, Media folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | submit of the media path |

**Effects**

| node | what |
| --- | --- |
| Setting | the media path is kept |
| Media scanner | the library is scanned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Settings | media path | attiva | resources/assets/js/components/screens/settings/MediaPathSettingGroup.vue:62 | updateMediaPath |
| 2 | Settings | Settings API | media path | chiama | resources/assets/js/stores/settingStore.ts:16 | settings/media-path |
| 3 | Settings API | Setting | media path | scrive | app/Services/SettingService.php:81 | Setting::set('media_path' |
| 4 | Settings API | Media scanner | media path | chiama | app/Http/Controllers/API/Settings/UpdateMediaPathController.php:28 | mediaSyncService->scan |
| 5 | Media folder | Media scanner | audio tags | legge | app/Services/Scanners/FileScanner.php:24 | getID3->analyze |

### Song upload

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Listener, Upload Media, Upload API, Artifacts folder, Song upload jobs, Song storage, Media folder, SFTP server, WebDAV server, Dropbox, Media scanner, Song, Event broadcasts, Pusher |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Upload Media | files chosen or dropped |

**Effects**

| node | what |
| --- | --- |
| Song | the song is in the library |
| Upload Media | the upload is shown as done |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | Upload Media | audio files | attiva | resources/assets/js/composables/useUpload.ts:43 | uploadService.queue |
| 2 | Upload Media | Upload API | audio file | chiama | resources/assets/js/services/uploadService.ts:227 | 'upload' |
| 3 | Upload API | Artifacts folder | temporary file | scrive | app/Http/Controllers/API/Upload/UploadSongController.php:38 | artifact_path |
| 4 | Upload API | Song upload jobs | temporary file path | attiva | app/Http/Controllers/API/Upload/UploadSongController.php:43 | new HandleSongUploadJob |
| 5 | Song upload jobs | Song storage | file | chiama | app/Services/Upload/UploadService.php:42 | storeUploadedFile |
| 6 | Song storage | Media folder | file, with local storage | scrive | app/Services/SongStorages/LocalStorage.php:20 | File::move |
| 7 | Song storage | SFTP server | file, with SFTP storage | scrive | app/Services/SongStorages/RemoteDiskStorage.php:53 | disk->put |
| 8 | Song storage | WebDAV server | file, with WebDAV storage | scrive | app/Services/SongStorages/WebDAVStorage.php:19 | disk->put |
| 9 | Song storage | Dropbox | file, with Dropbox storage | scrive | app/Services/SongStorages/DropboxStorage.php:78 | writeStream |
| 10 | Song upload jobs | Media scanner | file to read | chiama | app/Services/Upload/UploadService.php:50 | scanAndStore |
| 11 | Media scanner | Song | song | scrive | app/Services/SongService.php:349 | Song::query()->create |
| 12 | Song upload jobs | Event broadcasts | uploaded song | attiva | app/Jobs/HandleSongUploadJob.php:30 | SongUploadResponse |
| 13 | Event broadcasts | Pusher | song.uploaded event | trasferisce | app/Responses/SongUploadResponse.php:27 | song.uploaded |
| 14 | Pusher | Upload Media | uploaded song | trasferisce | resources/assets/js/services/broadcastSubscriber.ts:57 | .song.uploaded |

### Presigned upload to object storage

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Upload Media, Upload API, Song storage, AWS S3, Song upload jobs, Media scanner, Song |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Upload Media | files chosen or dropped |

**Effects**

| node | what |
| --- | --- |
| Song | the song is in the library |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Upload Media | Upload API | file name and size | chiama | resources/assets/js/services/uploadService.ts:234 | upload/presign |
| 2 | Upload API | Song storage | file name and size | chiama | app/Http/Controllers/API/Upload/PresignUploadController.php:30 | presignUpload |
| 3 | Upload Media | AWS S3 | audio file | scrive | resources/assets/js/services/uploadService.ts:242 | putToStorageWithProgress |
| 4 | Upload Media | Upload API | key of the finished upload | chiama | resources/assets/js/services/uploadService.ts:246 | upload/complete |
| 5 | Song storage | AWS S3 | move out of the pending folder | scrive | app/Services/SongStorages/S3CompatibleStorage.php:57 | ->move( |
| 6 | Upload API | Song upload jobs | location | attiva | app/Http/Controllers/API/Upload/CompletePresignedUploadController.php:60 | new HandlePresignedSongUploadJob |
| 7 | Song upload jobs | AWS S3 | file copied to the server | legge | app/Jobs/HandlePresignedSongUploadJob.php:35 | getLocalPath |
| 8 | Song upload jobs | Media scanner | file to read | chiama | app/Jobs/HandlePresignedSongUploadJob.php:40 | handleStoredUpload |
| 9 | Media scanner | Song | song | scrive | app/Services/SongService.php:349 | Song::query()->create |

### Duplicate upload decision

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Upload Media, Upload API, Duplicate upload, Media scanner, Song, File deletion jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Upload API | POST /api/upload |
| controllo dell'interfaccia | Upload Media | Keep or Discard |

**Effects**

| node | what |
| --- | --- |
| Song | a kept file becomes a song |
| File deletion jobs | a discarded file is deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Upload API | Duplicate upload | file waiting for a decision | scrive | app/Services/Upload/DuplicateUploadService.php:67 | DuplicateUpload::query()->create |
| 2 | Duplicate upload | Upload API | duplicates of the user | legge | app/Http/Controllers/API/Upload/FetchDuplicateUploadsController.php:16 | getAllForUser |
| 3 | Upload API | Upload Media | duplicates | trasferisce | resources/assets/js/services/uploadService.ts:253 | duplicate-uploads |
| 4 | Upload Media | Upload API | keep or discard | chiama | resources/assets/js/services/uploadService.ts:257 | duplicate-uploads/${id} |
| 5 | Upload API | Media scanner | kept file | chiama | app/Services/Upload/DuplicateUploadService.php:101 | scanAndStore |
| 6 | Media scanner | Song | song | scrive | app/Services/SongService.php:349 | Song::query()->create |
| 7 | Upload API | File deletion jobs | discarded files | attiva | app/Services/Upload/DuplicateUploadService.php:133 | new DeleteSongFilesJob |

### Song import from an S3 bucket

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | AWS Lambda, Object storage API, Song storage, Song, Artist record, Album record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Object storage API | POST /api/os/s3/song |

**Effects**

| node | what |
| --- | --- |
| Song | the library follows the bucket |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AWS Lambda | Object storage API | bucket, key and tags | chiama | routes/api.base.php:374 | s3.song.put |
| 2 | Object storage API | Song storage | bucket, key and tags | chiama | app/Http/Controllers/API/LambdaSongController.php:23 | createSongEntry |
| 3 | Song storage | Artist record | artist | scrive | app/Services/SongStorages/S3LambdaStorage.php:56 | Artist::getOrCreate |
| 4 | Song storage | Album record | album | scrive | app/Services/SongStorages/S3LambdaStorage.php:62 | Album::getOrCreate |
| 5 | Song storage | Song | song, or its deletion | scrive | app/Services/SongStorages/S3LambdaStorage.php:70 | updateOrCreate |

### Song playback

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Listener, Player bar, Playback API, Streaming routes, Streamer, Song, Media folder, AWS S3, Dropbox, Song storage, Transcoder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Player bar | play |

**Effects**

| node | what |
| --- | --- |
| Player bar | the audio plays |
| AWS S3 | serves the audio |
| Dropbox | serves the audio |
| Transcoder | makes a playable file |
| Song storage | makes a local copy |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | Player bar | play of a song | attiva | resources/assets/js/services/QueuePlaybackService.ts:90 | resolveSourceUrl |
| 2 | Player bar | Playback API | song | chiama | resources/assets/js/stores/playableStore.ts:247 | signedUrlService.fetch |
| 3 | Playback API | Player bar | signed address | trasferisce | app/Http/Controllers/API/FetchSongPlayUrlController.php:27 | signSongPlayUrl |
| 4 | Player bar | Streaming routes | audio request | chiama | resources/assets/js/services/QueuePlaybackService.ts:90 | setAttribute('src' |
| 5 | Song | Streaming routes | location and format | legge | app/Http/Controllers/PlayController.php:25 | getOneWithoutRelations |
| 6 | Streaming routes | Streamer | song and options | chiama | app/Http/Controllers/PlayController.php:40 | new Streamer |
| 7 | Media folder | Streamer | audio, with local storage | legge | app/Services/Streamer/Adapters/PhpStreamerAdapter.php:16 | streamLocalPath |
| 8 | Streamer | AWS S3 | redirect to a presigned address | usa | app/Services/Streamer/Adapters/S3CompatibleStreamerAdapter.php:21 | getPresignedUrl |
| 9 | Streamer | Dropbox | redirect to a temporary address | usa | app/Services/Streamer/Adapters/DropboxStreamerAdapter.php:21 | getPresignedUrl |
| 10 | Streamer | Song storage | local copy, with SFTP or WebDAV storage | chiama | app/Services/Streamer/Adapters/RemoteDiskStreamerAdapter.php:23 | getReusableLocalCopy |
| 11 | Streamer | Transcoder | song to transcode | chiama | app/Services/Streamer/Adapters/TranscodingStreamerAdapter.php:28 | getTranscodeLocation |
| 12 | Streaming routes | Player bar | audio | trasferisce | app/Http/Controllers/PlayController.php:45 | ->stream() |

### Song transcoding

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico, operativo |
| nodes | Media scanner, Transcoding jobs, Transcoder, Transcode, Artifacts folder, Song storage, AWS S3 |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Transcoding jobs | a queued transcoding |
| messaggio | Media scanner | a scanned or uploaded song |

**Effects**

| node | what |
| --- | --- |
| Transcode | the transcoded file is known |
| Artifacts folder | the transcoded file |
| AWS S3 | the transcoded file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Media scanner | Transcoding jobs | scanned song | attiva | app/Services/Transcoding/TranscodeOnScan.php:44 | new TranscodeSongJob |
| 2 | Transcoding jobs | Transcoder | song and bit rate | chiama | app/Jobs/TranscodeSongJob.php:27 | getTranscodeLocation |
| 3 | Transcoder | Artifacts folder | AAC file | scrive | app/Services/Transcoding/LocalTranscodingStrategy.php:33 | transcoder->transcode |
| 4 | Transcoder | Song storage | AAC file, with cloud storage | chiama | app/Services/Transcoding/CloudTranscodingStrategy.php:61 | uploadToStorage |
| 5 | Song storage | AWS S3 | AAC file | scrive | app/Services/SongStorages/S3CompatibleStorage.php:94 | ->put($key |
| 6 | Transcoder | Transcode | location | scrive | app/Services/Transcoding/TranscodingStrategy.php:41 | Transcode::query()->upsert |

### Audio analysis

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Media scanner, Audio analysis job, Audio analyzer, Song storage, Song analysis, Player bar, Playback API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Media scanner | a scanned or uploaded song |

**Effects**

| node | what |
| --- | --- |
| Player bar | the waveform is shown |
| Song storage | a local copy of the file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Media scanner | Audio analysis job | song | attiva | app/Services/AudioAnalysis/AnalyzeAudioOnScan.php:28 | new AnalyzeSongAudioJob |
| 2 | Audio analysis job | Song storage | file location | chiama | app/Jobs/AnalyzeSongAudioJob.php:26 | getLocalPath |
| 3 | Audio analysis job | Audio analyzer | file | chiama | app/Jobs/AnalyzeSongAudioJob.php:29 | analyzeSong |
| 4 | Audio analyzer | Song analysis | loudness and waveform | scrive | app/Services/AudioAnalysis/AudioAnalyzer.php:58 | SongAnalysis::query()->updateOrCreate |
| 5 | Song analysis | Playback API | waveform | legge | app/Http/Controllers/API/FetchSongWaveformController.php:21 | analysis->waveform |
| 6 | Playback API | Player bar | waveform | trasferisce | resources/assets/js/services/waveformService.ts:9 | waveform |

### Play count

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Player bar, Playback API, Interaction, Play, Event broadcasts, Scrobbler, Last.fm, ListenBrainz |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Player bar | a song starts |

**Effects**

| node | what |
| --- | --- |
| Interaction | the count grows |
| Play | the play is recorded |
| Last.fm | shows the playing song |
| ListenBrainz | shows the playing song |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Player bar | Playback API | played song | chiama | resources/assets/js/stores/playableStore.ts:194 | interaction/play |
| 2 | Playback API | Play | play | scrive | app/Services/InteractionService.php:19 | Play::query()->create |
| 3 | Playback API | Interaction | play count | scrive | app/Services/InteractionService.php:29 | Interaction::query()->firstOrCreate |
| 4 | Playback API | Event broadcasts | playback started | attiva | app/Http/Controllers/API/RegisterPlayController.php:27 | new PlaybackStarted |
| 5 | Event broadcasts | Scrobbler | playing song | chiama | app/Listeners/UpdateNowPlaying.php:21 | updateNowPlaying |
| 6 | Scrobbler | Last.fm | playing song | chiama | app/Services/Integrations/LastfmService.php:111 | UpdateNowPlayingRequest |
| 7 | Scrobbler | ListenBrainz | playing song | chiama | app/Services/Integrations/ListenBrainzService.php:34 | SubmitListensRequest |

### Scrobbling

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, operativo |
| nodes | Player bar, Playback API, Scrobble job, Scrobbler, Last.fm, ListenBrainz |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Player bar | a song has been played long enough |

**Effects**

| node | what |
| --- | --- |
| Last.fm | a scrobble |
| ListenBrainz | a listen |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Player bar | Playback API | song and time | chiama | resources/assets/js/stores/playableStore.ts:210 | /scrobble |
| 2 | Playback API | Scrobble job | song, user and time | attiva | app/Http/Controllers/API/ScrobbleController.php:26 | new ScrobbleJob |
| 3 | Scrobble job | Scrobbler | song, user and time | chiama | app/Jobs/ScrobbleJob.php:19 | scrobbleService->scrobble |
| 4 | Scrobbler | Last.fm | scrobble | chiama | app/Services/Integrations/LastfmService.php:87 | ScrobbleRequest |
| 5 | Scrobbler | ListenBrainz | listen | chiama | app/Services/Integrations/ListenBrainzService.php:27 | connector->send |

### Queue synchronization

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, tecnico |
| nodes | Current Queue, Player bar, Playback API, Queue state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Current Queue | change of the queue |
| controllo dell'interfaccia | Player bar | progress of the playback |

**Effects**

| node | what |
| --- | --- |
| Queue state | the queue is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Current Queue | Playback API | song ids | chiama | resources/assets/js/stores/queueStore.ts:9 | queue/state |
| 2 | Player bar | Playback API | song and position | chiama | resources/assets/js/services/QueuePlaybackService.ts:41 | queue/playback-status |
| 3 | Playback API | Queue state | queue and position | scrive | app/Services/QueueService.php:36 | QueueState::query()->updateOrCreate |

### Queue filling with library songs

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Current Queue, Playback API, Song |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Current Queue | Shuffle all |

**Effects**

| node | what |
| --- | --- |
| Current Queue | the queue is filled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Current Queue | Playback API | order and limit | chiama | resources/assets/js/stores/queueStore.ts:185 | queue/fetch?order=rand |
| 2 | Song | Playback API | songs | legge | app/Http/Controllers/API/FetchSongsForQueueController.php:19 | getRandom |
| 3 | Playback API | Current Queue | songs | trasferisce | resources/assets/js/stores/queueStore.ts:185 | this.all = await |

### Favorite toggle

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | All Songs, Favorites and ratings API, Favorite, Event broadcasts, Last.fm, Your Favorites |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | All Songs | click on the heart |
| controllo dell'interfaccia | Your Favorites | opening of the screen |

**Effects**

| node | what |
| --- | --- |
| Favorite | the favourite is kept or removed |
| Last.fm | the track is loved or not |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | All Songs | Favorites and ratings API | type and id | chiama | resources/assets/js/stores/playableStore.ts:465 | favorites/toggle |
| 2 | Favorites and ratings API | Favorite | favourite | scrive | app/Services/FavoriteService.php:26 | favorites() |
| 3 | Favorites and ratings API | Event broadcasts | song and state | attiva | app/Services/FavoriteService.php:36 | new SongFavoriteToggled |
| 4 | Event broadcasts | Last.fm | loved track | chiama | app/Services/Integrations/LastfmService.php:92 | ToggleLoveTrackRequest |
| 5 | Your Favorites | Favorites and ratings API | request of the favourites | chiama | resources/assets/js/stores/playableStore.ts:456 | songs/favorite |

### Star rating

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | All Songs, Favorites and ratings API, Rating |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | All Songs | choice of the stars |

**Effects**

| node | what |
| --- | --- |
| Rating | the rating is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | All Songs | Favorites and ratings API | rating | chiama | resources/assets/js/stores/playableStore.ts:482 | /rating |
| 2 | Favorites and ratings API | Rating | rating | scrive | app/Services/RatingService.php:27 | Rating::query()->upsert |

### Playlist creation and editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Playlist, Playlist API, Playlist record, Playlist folder, Song |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Playlist | submit of a playlist form |

**Effects**

| node | what |
| --- | --- |
| Playlist record | the playlist is kept |
| Playlist folder | the playlist is in its folder |
| Playlist | its songs are shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Playlist | Playlist API | name, rules and songs | chiama | resources/assets/js/stores/playlistStore.ts:96 | http.post<Playlist>('playlists' |
| 2 | Playlist API | Playlist record | playlist | scrive | app/Services/Playlist/PlaylistService.php:41 | Playlist::query()->create |
| 3 | Playlist API | Playlist folder | place in a folder | scrive | app/Services/Playlist/PlaylistService.php:55 | folders()->attach |
| 4 | Song | Playlist API | songs, by rules for a smart playlist | legge | app/Http/Controllers/API/PlaylistSongController.php:34 | getByPlaylist |
| 5 | Playlist API | Playlist | songs | trasferisce | resources/assets/js/stores/playableStore.ts:309 | playlists/${id}/songs |

### Playlist collaboration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Playlist, Playlist API, Collaboration token, Accept collaboration, Playlist record, Event broadcasts, Song |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Playlist | Invite collaborators |
| controllo dell'interfaccia | Accept collaboration | opening of the link |

**Effects**

| node | what |
| --- | --- |
| Playlist record | the collaborator is added |
| Song | the playlist's songs are public |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Playlist | Playlist API | request of a link | chiama | resources/assets/js/services/playlistCollaborationService.ts:11 | collaborators/invite |
| 2 | Playlist API | Collaboration token | token | scrive | app/Services/Playlist/PlaylistCollaborationService.php:24 | collaborationTokens()->create |
| 3 | Accept collaboration | Playlist API | token | chiama | resources/assets/js/services/playlistCollaborationService.ts:16 | collaborators/accept |
| 4 | Collaboration token | Playlist API | playlist of the token | legge | app/Services/Playlist/PlaylistCollaborationService.php:30 | where('token' |
| 5 | Playlist API | Playlist record | collaborator | scrive | app/Services/Playlist/PlaylistCollaborationService.php:38 | addCollaborator |
| 6 | Playlist API | Event broadcasts | new collaborator | attiva | app/Services/Playlist/PlaylistCollaborationService.php:42 | new NewPlaylistCollaboratorJoined |
| 7 | Event broadcasts | Song | public flag | scrive | app/Listeners/MakePlaylistSongsPublic.php:17 | makePlaylistContentPublic |

### Search in the library

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Search, Search API, Search index files, Algolia, Meilisearch, Song |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Search | typing of the keywords |

**Effects**

| node | what |
| --- | --- |
| Search | the results are shown |
| Algolia | answers the search |
| Meilisearch | answers the search |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Search | Search API | keywords | chiama | resources/assets/js/stores/searchStore.ts:41 | search? |
| 2 | Search index files | Search API | matches, with the default driver | legge | app/Repositories/SongRepository.php:856 | Song::search($keywords) |
| 3 | Search API | Algolia | keywords, with that driver | chiama | app/Repositories/SongRepository.php:856 | Song::search($keywords) |
| 4 | Search API | Meilisearch | keywords, with that driver | chiama | app/Repositories/SongRepository.php:856 | Song::search($keywords) |
| 5 | Song | Search API | found songs | legge | app/Repositories/SongRepository.php:853 | function search |
| 6 | Search API | Search | results | trasferisce | app/Http/Controllers/API/ExcerptSearchController.php:14 | excerptSearch |

### Podcast subscription

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Podcasts, Podcast API, Podcast service, Apple iTunes Search, Podcast feeds, Podcast record, Song |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Podcasts | submit of the feed address |

**Effects**

| node | what |
| --- | --- |
| Podcast record | the subscription |
| Song | the episodes |
| Apple iTunes Search | gives the feed of an Apple podcast |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Podcasts | Podcast API | feed address | chiama | resources/assets/js/stores/podcastStore.ts:19 | http.post<Podcast>('podcasts' |
| 2 | Podcast API | Podcast service | feed address | chiama | app/Http/Controllers/API/Podcast/PodcastController.php:43 | addPodcast |
| 3 | Podcast service | Apple iTunes Search | Apple podcast id | chiama | app/Services/Podcast/PodcastService.php:116 | getPodcastFeedUrl |
| 4 | Podcast feeds | Podcast service | feed | legge | app/Services/Podcast/PodcastService.php:350 | http->get($url) |
| 5 | Podcast service | Podcast record | podcast and subscription | scrive | app/Services/Podcast/PodcastService.php:72 | Podcast::query()->create |
| 6 | Podcast service | Song | episodes | scrive | app/Services/Podcast/PodcastService.php:215 | Episode::query()->insert |

### Podcast unsubscription

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Podcast, Podcast API, Podcast service, Podcast record, Event broadcasts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Podcast | Unsubscribe |

**Effects**

| node | what |
| --- | --- |
| Podcast record | the subscription, and an unused podcast, are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Podcast | Podcast API | podcast | chiama | resources/assets/js/stores/podcastStore.ts:36 | /subscriptions |
| 2 | Podcast API | Podcast service | podcast | chiama | app/Http/Controllers/API/Podcast/UnsubscribeFromPodcastController.php:19 | unsubscribeUserFromPodcast |
| 3 | Podcast service | Event broadcasts | user and podcast | attiva | app/Services/Podcast/PodcastService.php:256 | new UserUnsubscribedFromPodcast |
| 4 | Event broadcasts | Podcast record | deletion without subscribers | scrive | app/Listeners/DeletePodcastIfNoSubscribers.php:18 | deletePodcast |

### Episode playback

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Podcast, Player bar, Streaming routes, Streamer, Podcast service, Podcast feeds, Artifacts folder, Playback API, Podcast record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Podcast | play of an episode |

**Effects**

| node | what |
| --- | --- |
| Podcast record | the progress is kept |
| Podcast feeds | serves the audio |
| Artifacts folder | keeps an episode that cannot be streamed directly |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Podcast | Player bar | episode to play | attiva | resources/assets/js/components/screens/EpisodeScreen.vue:105 | queueIfNotQueued |
| 2 | Player bar | Streaming routes | audio request | chiama | resources/assets/js/services/QueuePlaybackService.ts:90 | resolveSourceUrl |
| 3 | Streaming routes | Streamer | episode | chiama | app/Http/Controllers/PlayController.php:40 | new Streamer |
| 4 | Streamer | Podcast service | episode | chiama | app/Services/Streamer/Adapters/PodcastStreamerAdapter.php:31 | getStreamableUrl |
| 5 | Podcast service | Podcast feeds | check of the audio address | chiama | app/Services/Podcast/PodcastService.php:308 | $client->request |
| 6 | Streamer | Artifacts folder | downloaded episode | scrive | app/Values/Podcast/EpisodePlayable.php:42 | safeHttp->download |
| 7 | Player bar | Playback API | position | chiama | resources/assets/js/services/QueuePlaybackService.ts:41 | queue/playback-status |
| 8 | Playback API | Podcast record | progress of the episode | scrive | app/Services/Podcast/PodcastService.php:250 | subscription->update |

### Daily podcast refresh

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Daily podcast synchronization, Command job, Podcast service, Podcast feeds, Podcast record, Song |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Daily podcast synchronization | daily |

**Effects**

| node | what |
| --- | --- |
| Song | the new episodes |
| Podcast record | the podcast is up to date |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Daily podcast synchronization | Command job | command name | attiva | routes/console.php:10 | koel:podcasts:sync |
| 2 | Command job | Podcast service | podcasts | chiama | app/Console/Commands/SyncPodcastsChunkCommand.php:34 | refreshPodcast |
| 3 | Podcast feeds | Podcast service | feed | legge | app/Services/Podcast/PodcastService.php:350 | http->get($url) |
| 4 | Podcast service | Podcast record | podcast details | scrive | app/Services/Podcast/PodcastService.php:142 | podcast->update |
| 5 | Podcast service | Song | new episodes | scrive | app/Services/Podcast/PodcastService.php:215 | Episode::query()->insert |

### Radio station creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Radio Stations, Radio API, Image storage, Radio station |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Radio Stations | submit of the station form |

**Effects**

| node | what |
| --- | --- |
| Radio station | the station is kept |
| Image storage | the logo is stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Radio Stations | Radio API | address, name and logo | chiama | resources/assets/js/stores/radioStationStore.ts:65 | http.post<RadioStation>('radio/stations' |
| 2 | Radio API | Image storage | logo | chiama | app/Services/RadioService.php:21 | storeOptionalImage |
| 3 | Radio API | Radio station | station | scrive | app/Services/RadioService.php:24 | radioStations()->create |

### Radio playback

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Radio Stations, Player bar, Radio API, Streaming routes, Radio proxy, Radio streams, Application cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Radio Stations | play of a station |

**Effects**

| node | what |
| --- | --- |
| Player bar | the station plays and its title is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Radio Stations | Player bar | station to play | attiva | resources/assets/js/services/RadioPlaybackService.ts:18 | resolveSourceUrl |
| 2 | Player bar | Radio API | request of the stream address | chiama | resources/assets/js/stores/radioStationStore.ts:56 | /stream-url |
| 3 | Player bar | Streaming routes | audio request to the signed address | chiama | resources/assets/js/services/RadioPlaybackService.ts:28 | this.media.src = sourceUrl |
| 4 | Radio proxy | Application cache | playing title | scrive | app/Services/Radio/RadioStreamMetadata.php:36 | Cache::put |
| 5 | Streaming routes | Radio proxy | station | chiama | app/Http/Controllers/StreamRadioController.php:19 | radioStreamService->stream |
| 6 | Radio streams | Radio proxy | audio and metadata | trasferisce | app/Services/Radio/RadioStreamConnector.php:63 | fopen |
| 7 | Application cache | Radio API | playing title | legge | app/Http/Controllers/API/RadioStationNowPlayingController.php:21 | getCached |
| 8 | Radio proxy | Player bar | audio | trasferisce | app/Services/Radio/RadioStreamService.php:37 | proxyWithMetadata |
| 9 | Radio API | Player bar | playing title | trasferisce | resources/assets/js/stores/radioStationStore.ts:83 | now-playing |

### Song download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | All Songs, Playback API, Streaming routes, Song storage, Media folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | All Songs | Download |

**Effects**

| node | what |
| --- | --- |
| All Songs | the file, or a zip of files, is saved |
| Playback API | a signed address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | All Songs | Playback API | song | chiama | resources/assets/js/services/downloadService.ts:48 | download-url |
| 2 | All Songs | Streaming routes | file request | chiama | resources/assets/js/services/zipDownloadService.ts:96 | download/songs |
| 3 | Streaming routes | Song storage | song | chiama | app/Http/Controllers/DownloadSongController.php:18 | getDownloadable |
| 4 | Media folder | Song storage | file, with local storage | legge | app/Services/DownloadService.php:40 | getLocalPath |
| 5 | Streaming routes | All Songs | file | trasferisce | app/Http/Controllers/DownloadSongController.php:21 | toResponse |

### Offline playback

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Available Offline, Service worker, Streaming routes, Offline audio cache, Offline manifest, Library API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Available Offline | Make available offline |

**Effects**

| node | what |
| --- | --- |
| Offline audio cache | the audio is kept |
| Offline manifest | the song is listed |
| Library API | the details are refreshed |
| Streaming routes | serves the audio |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Available Offline | Service worker | song and address | chiama | resources/assets/js/composables/useOfflinePlayback.ts:292 | sw.postMessage |
| 2 | Service worker | Streaming routes | audio request | chiama | resources/assets/js/service-worker.ts:231 | fetch(sourceUrl) |
| 3 | Service worker | Offline audio cache | audio | scrive | resources/assets/js/service-worker.ts:280 | cache.put(cacheKey |
| 4 | Available Offline | Offline manifest | song details | scrive | resources/assets/js/composables/useOfflinePlayback.ts:211 | offlineManifest.put |
| 5 | Available Offline | Library API | ids of the kept songs | chiama | resources/assets/js/composables/useOfflinePlayback.ts:105 | songs/by-ids |
| 6 | Offline audio cache | Service worker | audio | legge | resources/assets/js/service-worker.ts:71 | cache.match(cacheKey) |

### Static asset caching

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, Service worker, App pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Browser | a request of the page |

**Effects**

| node | what |
| --- | --- |
| Browser | the file is served |
| App pages | a file not yet cached |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Service worker | request of a script, style or image | attiva | resources/assets/js/service-worker.ts:49 | addEventListener('fetch' |
| 2 | Service worker | App pages | request from the network | chiama | resources/assets/js/service-worker.ts:132 | await fetch(request) |
| 3 | Service worker | Browser | cached file | trasferisce | resources/assets/js/service-worker.ts:161 | return cached |

### Artist and album information

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Album, Artist, Side panel, Integrations API, Encyclopedia, Encyclopedia cache, Encyclopedia jobs, Last.fm, MusicBrainz, Wikidata, Wikipedia |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Album | opening of the information |
| controllo dell'interfaccia | Artist | opening of the information |

**Effects**

| node | what |
| --- | --- |
| Side panel | the information is shown |
| Encyclopedia cache | the answer is kept |
| Encyclopedia jobs | a later fetch |
| MusicBrainz | answers |
| Wikidata | answers |
| Wikipedia | answers |
| Last.fm | answers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Album | Integrations API | album | chiama | resources/assets/js/services/encyclopediaService.ts:31 | albums/${album.id}/information |
| 2 | Artist | Integrations API | artist | chiama | resources/assets/js/services/encyclopediaService.ts:15 | artists/${artist.id}/information |
| 3 | Integrations API | Encyclopedia | album or artist | chiama | app/Http/Controllers/API/FetchAlbumInformationController.php:15 | getAlbumInformation |
| 4 | Encyclopedia | Last.fm | name, when configured | chiama | app/Services/Integrations/LastfmService.php:78 | GetAlbumInfoRequest |
| 5 | Encyclopedia | Encyclopedia cache | answer of Last.fm | scrive | app/Services/Integrations/LastfmService.php:75 | Cache::store('encyclopedia') |
| 6 | Encyclopedia | MusicBrainz | name or identifier | chiama | app/Pipelines/Encyclopedia/GetReleaseAndReleaseGroupMbidsForAlbum.php:29 | SearchForReleaseRequest |
| 7 | Encyclopedia | Wikidata | entity | chiama | app/Pipelines/Encyclopedia/GetWikipediaPageTitleUsingWikidataId.php:27 | GetEntityDataRequest |
| 8 | Encyclopedia | Wikipedia | page title | chiama | app/Pipelines/Encyclopedia/GetWikipediaPageSummaryUsingPageTitle.php:29 | GetPageSummaryRequest |
| 9 | Encyclopedia | Encyclopedia jobs | album or artist, while MusicBrainz is busy | attiva | app/Services/Integrations/EncyclopediaService.php:137 | dispatch($job) |
| 10 | Integrations API | Side panel | information | trasferisce | resources/assets/js/components/album/AlbumInfo.vue:53 | fetchForAlbum |

### Artwork fetching

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, operativo |
| nodes | Administrator, Library maintenance commands, Encyclopedia, Cover Art Archive, Spotify, Wikidata, Wikimedia Commons, Image storage, Image folder, AWS S3, Album record, Album cover jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Library maintenance commands | php artisan koel:fetch-artwork |
| messaggio | Encyclopedia | information of an album or artist without an image |

**Effects**

| node | what |
| --- | --- |
| Image folder | the artwork is stored |
| AWS S3 | the artwork is stored |
| Album cover jobs | smaller covers are generated |
| Cover Art Archive | answers |
| Spotify | answers |
| Wikidata | answers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Library maintenance commands | command | attiva | app/Console/Commands/FetchArtworkCommand.php:16 | koel:fetch-artwork |
| 2 | Library maintenance commands | Encyclopedia | albums and artists | chiama | app/Console/Commands/FetchArtworkCommand.php:63 | getAlbumInformation |
| 3 | Encyclopedia | Cover Art Archive | release identifier | chiama | app/Services/Integrations/CoverArtArchiveService.php:47 | connector->send |
| 4 | Encyclopedia | Spotify | album or artist name | chiama | app/Services/Integrations/SpotifyService.php:46 | client->search |
| 5 | Encyclopedia | Wikidata | entity of the artist | chiama | app/Pipelines/Encyclopedia/GetArtistImageUsingWikidataId.php:32 | GetEntityDataRequest |
| 6 | Encyclopedia | Image storage | image address | chiama | app/Services/Integrations/EncyclopediaService.php:191 | storeImage |
| 7 | Wikimedia Commons | Image storage | image | legge | app/Pipelines/Encyclopedia/GetArtistImageUsingWikidataId.php:64 | commons.wikimedia.org |
| 8 | Image storage | Image folder | encoded image | scrive | app/Services/Image/ImageStorage.php:118 | disk()->put |
| 9 | Image storage | AWS S3 | encoded image, with the S3 driver | scrive | config/filesystems.php:47 | IMAGE_STORAGE_DRIVER |
| 10 | Encyclopedia | Album record | cover | scrive | app/Services/Integrations/EncyclopediaService.php:193 | $album->save() |
| 11 | Album record | Album cover jobs | saved cover | attiva | app/Observers/AlbumObserver.php:27 | new GenerateAlbumThumbnailJob |

### Artist events

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Artist, Integrations API, IPinfo, Ticketmaster, Application cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Artist | opening of the events |

**Effects**

| node | what |
| --- | --- |
| Artist | the events are shown |
| Application cache | the events are kept for a day |
| IPinfo | answers |
| Ticketmaster | answers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Artist | Integrations API | artist | chiama | resources/assets/js/stores/artistStore.ts:176 | /events |
| 2 | Integrations API | IPinfo | address of the visitor | chiama | app/Services/Geolocation/IPinfoService.php:30 | GetLiteDataRequest |
| 3 | Integrations API | Ticketmaster | artist and country | chiama | app/Services/Integrations/TicketmasterService.php:65 | EventSearchRequest |
| 4 | Integrations API | Application cache | events | scrive | app/Services/Integrations/TicketmasterService.php:58 | Cache::remember |
| 5 | Integrations API | Artist | events | trasferisce | app/Http/Controllers/API/Artist/FetchArtistEventsController.php:22 | LiveEventResource |

### Related videos

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Side panel, YouTube video, Integrations API, Youtube, Application cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Side panel | opening of the video panel |

**Effects**

| node | what |
| --- | --- |
| YouTube video | the videos are shown |
| Application cache | the results are kept for a week |
| Youtube | answers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Side panel | Integrations API | song | chiama | resources/assets/js/services/youTubeService.ts:14 | youtube/search/song |
| 2 | Integrations API | Youtube | search | chiama | app/Services/Integrations/YouTubeService.php:35 | connector->send |
| 3 | Integrations API | Application cache | results | scrive | app/Services/Integrations/YouTubeService.php:32 | Cache::remember |
| 4 | Integrations API | YouTube video | videos | trasferisce | resources/assets/js/components/ui/youtube/YouTubeVideoList.vue:50 | searchVideosBySong |

### Track on the iTunes Store

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Album, Integrations API, Apple iTunes Search, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Album | click on the Apple Music button |

**Effects**

| node | what |
| --- | --- |
| Browser | the store page opens |
| Apple iTunes Search | answers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Album | Integrations API | track title | chiama | resources/assets/js/components/album/AlbumTrackListItem.vue:42 | itunes/song |
| 2 | Integrations API | Apple iTunes Search | track and album | chiama | app/Services/Integrations/ITunesService.php:32 | connector->send |
| 3 | Integrations API | Browser | redirect to the store page | trasferisce | app/Http/Controllers/ViewSongOnITunesController.php:24 | redirect($url) |

### Last.fm connection

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Profile and preferences, Integrations API, Application cache, Last.fm, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile and preferences | Connect |
| rotta | Integrations API | GET /lastfm/callback |

**Effects**

| node | what |
| --- | --- |
| User | the account is connected |
| Application cache | the state is kept for ten minutes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Profile and preferences | Integrations API | request of the authorization address | chiama | resources/assets/js/components/profile-preferences/LastfmIntegration.vue:83 | lastfm/authorization-url |
| 2 | Integrations API | Application cache | connection state | scrive | app/Services/Integrations/LastfmService.php:133 | lastfm connect state |
| 3 | Integrations API | Last.fm | authorization request | chiama | app/Services/Integrations/LastfmService.php:135 | www.last.fm/api/auth |
| 4 | Last.fm | Integrations API | state and token | chiama | routes/web.base.php:46 | lastfm/callback |
| 5 | Integrations API | User | session key | scrive | app/Http/Controllers/LastfmController.php:23 | setUserSessionKey |

### ListenBrainz connection

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Profile and preferences, Integrations API, ListenBrainz, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile and preferences | submit of the token |

**Effects**

| node | what |
| --- | --- |
| User | the account is connected |
| ListenBrainz | validates the token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Profile and preferences | Integrations API | user token | chiama | resources/assets/js/components/profile-preferences/ListenBrainzIntegration.vue:73 | listenbrainz/token |
| 2 | Integrations API | ListenBrainz | token to validate | chiama | app/Services/Integrations/ListenBrainzService.php:48 | ValidateTokenRequest |
| 3 | Integrations API | User | token | scrive | app/Services/Integrations/ListenBrainzService.php:57 | listenBrainzToken |

### Prompt to the AI assistant

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | AI Assistant, AI assistant API, Setting, Openai, Anthropic, Gemini AI, Deepseek, Groq, Mistral AI, OpenRouter, X AI, Assistant conversation, Song, Player bar |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | AI Assistant | submit of the prompt |

**Effects**

| node | what |
| --- | --- |
| Player bar | the chosen songs play |
| Assistant conversation | the conversation is kept |
| Openai | answers |
| Anthropic | answers |
| Gemini AI | answers |
| Deepseek | answers |
| Groq | answers |
| Mistral AI | answers |
| OpenRouter | answers |
| X AI | answers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AI Assistant | AI assistant API | prompt | chiama | resources/assets/js/services/aiService.ts:37 | ai/prompt |
| 2 | Setting | AI assistant API | provider and key | legge | app/Http/Controllers/API/AiController.php:30 | getAiSettings |
| 3 | AI assistant API | Openai | prompt and tools, with that provider | chiama | app/Http/Controllers/API/AiController.php:62 | agent->prompt |
| 4 | AI assistant API | Anthropic | prompt and tools, with that provider | chiama | app/Values/AiSettings.php:13 | Lab::Anthropic |
| 5 | AI assistant API | Gemini AI | prompt and tools, with that provider | chiama | app/Values/AiSettings.php:14 | Lab::Gemini |
| 6 | AI assistant API | Deepseek | prompt and tools, with that provider | chiama | app/Values/AiSettings.php:15 | Lab::DeepSeek |
| 7 | AI assistant API | Groq | prompt and tools, with that provider | chiama | app/Values/AiSettings.php:16 | Lab::Groq |
| 8 | AI assistant API | Mistral AI | prompt and tools, with that provider | chiama | app/Values/AiSettings.php:17 | Lab::Mistral |
| 9 | AI assistant API | OpenRouter | prompt and tools, with that provider | chiama | app/Values/AiSettings.php:18 | Lab::OpenRouter |
| 10 | AI assistant API | X AI | prompt and tools, with that provider | chiama | app/Values/AiSettings.php:19 | Lab::xAI |
| 11 | AI assistant API | Assistant conversation | messages of the user's conversation | scrive | app/Http/Controllers/API/AiController.php:58 | forUser($user) |
| 12 | Song | AI assistant API | songs a tool finds | legge | app/Ai/Tools/PlaySongs.php:17 | SongRepository |
| 13 | AI assistant API | AI Assistant | answer and action | trasferisce | app/Http/Controllers/API/AiController.php:73 | result->action |
| 14 | AI Assistant | Player bar | songs to queue | attiva | resources/assets/js/components/ai/AiAssistantScreen.vue:92 | queueStore.queue |

### AI settings

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Settings, Settings API, Setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | submit of the AI settings |

**Effects**

| node | what |
| --- | --- |
| Setting | the settings are kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Settings API | provider and key | chiama | resources/assets/js/stores/settingStore.ts:28 | settings/ai |
| 2 | Settings API | Setting | provider and encrypted key | scrive | app/Services/SettingService.php:72 | Crypt::encryptString |

### Branding

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Settings, Settings API, Image storage, Setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | submit of the branding |

**Effects**

| node | what |
| --- | --- |
| Setting | the branding is kept |
| Image storage | the images are stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Settings API | name, logo and cover | chiama | resources/assets/js/stores/settingStore.ts:24 | settings/branding |
| 2 | Settings API | Image storage | logo and cover | chiama | app/Services/SettingService.php:108 | storeImage |
| 3 | Settings API | Setting | branding | scrive | app/Services/SettingService.php:119 | Setting::set('branding' |

### User creation and editing

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Settings, User management API, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | submit of a user form |

**Effects**

| node | what |
| --- | --- |
| User | the account is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Settings | account | attiva | resources/assets/js/components/user/AddUserForm.vue:57 | userStore.store |
| 2 | Settings | User management API | account | chiama | resources/assets/js/stores/userStore.ts:38 | http.post<User>('users' |
| 3 | User management API | User | account | scrive | app/Services/UserService.php:49 | users()->create |

### User deletion

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale, operativo |
| nodes | Settings, User management API, User deletion job, User, Song |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Delete of a user |

**Effects**

| node | what |
| --- | --- |
| User | the account is gone |
| Song | its songs are handed over or deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | User management API | user | chiama | resources/assets/js/stores/userStore.ts:52 | http.delete(`users/ |
| 2 | User management API | User deletion job | user | attiva | app/Services/UserService.php:178 | new DeleteUserJob |
| 3 | User deletion job | User | deletion | scrive | app/Services/UserService.php:183 | $user->delete() |
| 4 | User deletion job | Song | handover or deletion of the songs | scrive | app/Observers/UserObserver.php:47 | deleteSongsByUser |

### Profile and preference update

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Profile and preferences, Profile API, User, Gravatar |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile and preferences | change of a preference or of the profile |

**Effects**

| node | what |
| --- | --- |
| User | the preference is kept |
| Gravatar | gives the avatar |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Profile and preferences | Profile API | preference | chiama | resources/assets/js/stores/preferenceStore.ts:120 | me/preferences |
| 2 | Profile API | User | preference | scrive | app/Services/UserService.php:186 | function savePreference |
| 3 | Profile API | Gravatar | address of the avatar without an own one | usa | app/Helpers.php:121 | gravatar($email) |

### Custom theme

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Profile and preferences, Theme API, Theme |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile and preferences | submit of the theme form |

**Effects**

| node | what |
| --- | --- |
| Theme | the theme is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Profile and preferences | Theme API | colours, font and background | chiama | resources/assets/js/stores/themeStore.ts:118 | http.post<Theme>('themes' |
| 2 | Theme API | Theme | theme | scrive | app/Services/ThemeService.php:36 | themes()->create |

### Listening statistics

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Statistics, Statistics API, Play, Application cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Statistics | choice of the period |

**Effects**

| node | what |
| --- | --- |
| Statistics | the statistics are shown |
| Application cache | the totals are kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Statistics | Statistics API | period | chiama | resources/assets/js/services/statisticsService.ts:9 | me/listening-statistics |
| 2 | Play | Statistics API | plays of the period | legge | app/Services/ListeningStatisticsService.php:132 | playRepository->getSummary |
| 3 | Statistics API | Application cache | totals | scrive | app/Services/ListeningStatisticsService.php:107 | Cache::put |
| 4 | Statistics API | Statistics | statistics | trasferisce | app/Http/Controllers/API/FetchListeningStatisticsController.php:21 | ListeningStatisticsResource |

### Embed creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Embed dialog, Embed API, Embed |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Embed dialog | opening and options of the dialog |

**Effects**

| node | what |
| --- | --- |
| Embed | the embed exists |
| Embed dialog | the code to paste |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Embed dialog | Embed API | what to embed and the options | chiama | resources/assets/js/stores/embedService.ts:16 | embeds/resolve |
| 2 | Embed API | Embed | embed | scrive | app/Services/Embed/EmbedService.php:31 | Embed::query()->firstOrCreate |
| 3 | Embed API | Embed dialog | encrypted options | trasferisce | app/Http/Controllers/API/Embed/EmbedOptionsController.php:14 | encrypted |

### Embed playback

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Embed visitor, Embed widget, Embed API, Embed, Streaming routes, Streamer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Embed widget | opening and play |

**Effects**

| node | what |
| --- | --- |
| Embed widget | the audio plays |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Embed visitor | Embed widget | opening of the page with the iframe | attiva | resources/assets/js/components/embed/widget/EmbedWidget.vue:74 | getWidgetPayload |
| 2 | Embed widget | Embed API | embed and options | chiama | resources/assets/js/stores/embedService.ts:31 | http.get |
| 3 | Embed | Embed API | what is embedded | legge | app/Http/Controllers/API/Embed/EmbedController.php:44 | findEmbeddable |
| 4 | Embed API | Embed widget | songs and theme | trasferisce | app/Http/Controllers/API/Embed/EmbedController.php:52 | EmbedResource::make |
| 5 | Embed widget | Streaming routes | signed audio request | chiama | resources/assets/js/components/embed/widget/audio-player/EmbedAudioPlayer.vue:74 | embed_stream_url |
| 6 | Streaming routes | Streamer | song or preview | chiama | app/Http/Controllers/StreamEmbedController.php:24 | new Streamer |
| 7 | Streamer | Embed widget | audio | trasferisce | app/Services/Streamer/Streamer.php:56 | adapter->stream |

### Remote control of a player

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Remote control, Sign-in API, Profile API, Channel authorization, Pusher, WebSocket server, Live connection, Player bar |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Remote control | a control is pressed |
| messaggio | Live connection | a client message on the user's channel |

**Effects**

| node | what |
| --- | --- |
| Player bar | the player obeys |
| Remote control | the state is shown |
| Channel authorization | the channel is allowed |
| Profile API | gives the user |
| Sign-in API | gives the token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Remote control | Profile API | request of the user | chiama | resources/assets/js/remote/App.vue:71 | authService.getProfile |
| 2 | Remote control | Sign-in API | credentials, when not signed in | chiama | resources/assets/js/remote/App.vue:20 | <Auth |
| 3 | Live connection | Channel authorization | channel | chiama | resources/assets/js/services/socketService.ts:25 | api/broadcasting/auth |
| 4 | Remote control | Pusher | play, next, volume and favourite messages | trasferisce | resources/assets/js/remote/components/RemoteFooter.vue:63 | SOCKET_TOGGLE_PLAYBACK |
| 5 | Remote control | WebSocket server | the same messages, with Reverb | trasferisce | resources/assets/js/services/socketService.ts:19 | makeReverbConnectionOptions |
| 6 | Pusher | Live connection | messages | trasferisce | resources/assets/js/services/socketService.ts:45 | bind( |
| 7 | WebSocket server | Live connection | messages | trasferisce | resources/assets/js/services/socketService.ts:45 | bind( |
| 8 | Live connection | Player bar | command | attiva | resources/assets/js/services/socketListener.ts:14 | toggle() |
| 9 | Player bar | Remote control | playing song and state | trasferisce | resources/assets/js/services/QueuePlaybackService.ts:233 | SOCKET_STREAMABLE |

### Koel Plus purchase and activation

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Koel Plus dialog, Lemon Squeezy, Settings API, License service, License, Application cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Koel Plus dialog | purchase or submit of the key |

**Effects**

| node | what |
| --- | --- |
| License | the paid features are on |
| Application cache | the status is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Koel Plus dialog | Lemon Squeezy | checkout | chiama | resources/assets/js/components/koel-plus/KoelPlusModal.vue:63 | checkoutUrl |
| 2 | Koel Plus dialog | Settings API | license key | chiama | resources/assets/js/services/plusService.ts:4 | licenses/activate |
| 3 | Settings API | License service | license key | chiama | app/Http/Controllers/API/ActivateLicenseController.php:16 | licenseService->activate |
| 4 | License service | Lemon Squeezy | activation | chiama | app/Services/License/LicenseService.php:40 | ActivateLicenseRequest |
| 5 | License service | License | license | scrive | app/Services/License/LicenseService.php:133 | License::query()->updateOrCreate |
| 6 | License service | Application cache | license status | scrive | app/Services/License/LicenseService.php:153 | license_status |

### License validation

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | tecnico |
| nodes | Initial data API, License service, Application cache, License, Lemon Squeezy |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Initial data API | GET /api/data |

**Effects**

| node | what |
| --- | --- |
| Lemon Squeezy | validates the license when the kept status expired |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Initial data API | License service | status request | chiama | app/Http/Controllers/API/FetchInitialDataController.php:50 | getStatus |
| 2 | Application cache | License service | kept status | legge | app/Services/License/LicenseService.php:93 | Cache::get('license_status') |
| 3 | License | License service | license | legge | app/Services/License/LicenseService.php:97 | License::query()->latest |
| 4 | License service | Lemon Squeezy | validation | chiama | app/Services/License/LicenseService.php:104 | ValidateLicenseRequest |

### License deactivation

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Administrator, License commands, License service, Lemon Squeezy, License |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | License commands | php artisan koel:license:deactivate |

**Effects**

| node | what |
| --- | --- |
| License | the license is removed |
| Lemon Squeezy | the seat is free |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | License commands | command | attiva | app/Console/Commands/DeactivateLicenseCommand.php:11 | koel:license:deactivate |
| 2 | License commands | License service | license | chiama | app/Console/Commands/DeactivateLicenseCommand.php:39 | deactivate |
| 3 | License service | Lemon Squeezy | deactivation | chiama | app/Services/License/LicenseService.php:61 | DeactivateLicenseRequest |
| 4 | License service | License | deletion | scrive | app/Services/License/LicenseService.php:146 | $license->delete() |

### Playback from a Subsonic client

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Subsonic client, Subsonic API, User, Album record, Streamer, Interaction, Scrobble job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Subsonic API | GET or POST /rest/{endpoint} |

**Effects**

| node | what |
| --- | --- |
| Subsonic client | the audio plays |
| Interaction | the count grows |
| Scrobble job | a scrobble |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Subsonic client | Subsonic API | credentials and request | chiama | routes/subsonic.php:129 | Route::match |
| 2 | User | Subsonic API | API key or password | legge | app/Http/Middleware/AuthenticateSubsonicRequests.php:20 | auth->authenticate |
| 3 | Album record | Subsonic API | albums | legge | app/Http/Controllers/Subsonic/GetAlbumList2Controller.php:30 | loadAlbumsByType |
| 4 | Subsonic API | Streamer | song and options | chiama | app/Http/Controllers/Subsonic/StreamController.php:26 | new Streamer |
| 5 | Streamer | Subsonic client | audio | trasferisce | app/Http/Controllers/Subsonic/StreamController.php:31 | ->stream() |
| 6 | Subsonic API | Interaction | play | scrive | app/Http/Controllers/Subsonic/ScrobbleController.php:41 | increasePlayCount |
| 7 | Subsonic API | Scrobble job | play | attiva | app/Http/Controllers/Subsonic/ScrobbleController.php:44 | new ScrobbleJob |

### Library pruning

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Daily library pruning, Command job, Event broadcasts, Album record, Artist record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Daily library pruning | daily |
| messaggio | Event broadcasts | LibraryChanged |

**Effects**

| node | what |
| --- | --- |
| Album record | empty albums are gone |
| Artist record | empty artists are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Daily library pruning | Command job | command name | attiva | routes/console.php:9 | koel:prune |
| 2 | Command job | Album record | deletion of empty albums | scrive | app/Services/LibraryManager.php:122 | albumQuery->delete |
| 3 | Command job | Artist record | deletion of empty artists | scrive | app/Services/LibraryManager.php:123 | artistQuery->delete |
| 4 | Event broadcasts | Album record | deletion after a library change | scrive | app/Listeners/PruneLibrary.php:18 | libraryManager->prune |

### Temporary file cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Daily temporary file cleanup, Command job, Artifacts folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Daily temporary file cleanup | daily |

**Effects**

| node | what |
| --- | --- |
| Artifacts folder | old temporary files are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Daily temporary file cleanup | Command job | command name | attiva | routes/console.php:13 | koel:clean-up-temp-files |
| 2 | Command job | Artifacts folder | deletion of old files | scrive | app/Console/Commands/CleanUpTempFilesCommand.php:27 | File::delete |

### Stale duplicate upload cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Daily duplicate upload cleanup, Command job, Upload API, Duplicate upload, File deletion jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Daily duplicate upload cleanup | daily |

**Effects**

| node | what |
| --- | --- |
| Duplicate upload | entries older than a week are gone |
| File deletion jobs | their files are deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Daily duplicate upload cleanup | Command job | command name | attiva | routes/console.php:14 | koel:clean-up-duplicate-uploads |
| 2 | Command job | Upload API | stale uploads | chiama | app/Console/Commands/CleanUpDuplicateUploadsCommand.php:39 | service->discard |
| 3 | Upload API | File deletion jobs | files | attiva | app/Services/Upload/DuplicateUploadService.php:133 | new DeleteSongFilesJob |
| 4 | Upload API | Duplicate upload | deletion | scrive | app/Services/Upload/DuplicateUploadService.php:136 | $upload->delete() |

### Old record pruning

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Daily record pruning, Command job, Audit record, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Daily record pruning | daily |

**Effects**

| node | what |
| --- | --- |
| Audit record | old records are gone |
| User | old demo users are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Daily record pruning | Command job | command name | attiva | routes/console.php:15 | model:prune |
| 2 | Command job | Audit record | deletion of old records | scrive | app/Models/Audit.php:13 | function prunable |
| 3 | Command job | User | deletion of demo users | scrive | app/Models/User.php:180 | DEMO_USER_DOMAIN |

### Model audit

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Library API, Album record, Audit record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Library API | PUT /api/albums/{album} |

**Effects**

| node | what |
| --- | --- |
| Audit record | the change is recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Library API | Album record | change | scrive | app/Http/Controllers/API/AlbumController.php:49 | updateAlbum |
| 2 | Album record | Audit record | old and new values | scrive | app/Models/Album.php:63 | use Auditable |

### Error reports

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Server, Sentry, Log files, Slack |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Server | an exception or a log record |

**Effects**

| node | what |
| --- | --- |
| Sentry | the exception is reported |
| Log files | the record is written |
| Slack | the critical record is posted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server | Sentry | unhandled exception, when a DSN is set | trasferisce | bootstrap/app.php:87 | SentryIntegration::handles |
| 2 | Server | Log files | log records | scrive | config/logging.php:39 | logs/laravel.log |
| 3 | Server | Slack | critical records, with that channel | trasferisce | config/logging.php:50 | LOG_SLACK_WEBHOOK_URL |

### New version notice to open players

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Installer, Update announcement, Event broadcasts, Pusher, WebSocket server, Live connection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Installer | php artisan koel:init |

**Effects**

| node | what |
| --- | --- |
| Live connection | the player offers to reload |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Installer | Update announcement | command | chiama | app/Console/Commands/InitCommand.php:443 | koel:announce-update |
| 2 | Update announcement | Event broadcasts | build identifier | attiva | app/Console/Commands/AnnounceUpdateCommand.php:30 | new NewVersionDeployed |
| 3 | Event broadcasts | Pusher | app.updated event | trasferisce | app/Events/NewVersionDeployed.php:21 | app.updated |
| 4 | Event broadcasts | WebSocket server | app.updated event, with Reverb | trasferisce | config/broadcasting.php:33 | reverb |
| 5 | Pusher | Live connection | app.updated event | trasferisce | resources/assets/js/services/broadcastSubscriber.ts:53 | .app.updated |
| 6 | WebSocket server | Live connection | app.updated event | trasferisce | resources/assets/js/services/broadcastSubscriber.ts:28 | if (reverb) |

### Installation and upgrade

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Administrator, Installer, Environment file, Database, User, Setting, Scheduler, Web player |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Installer | composer koel:init |

**Effects**

| node | what |
| --- | --- |
| Database | the schema is current |
| User | the first administrator exists |
| Environment file | the configuration exists |
| Setting | the settings are seeded |
| Web player | the player is built |
| Scheduler | the schedule runs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Installer | command | attiva | scripts/koel-init.php:7 | koel:init |
| 2 | Installer | Environment file | copied template, key and connection | scrive | app/Console/Commands/InitCommand.php:137 | .env.example |
| 3 | Installer | Database | migrations | scrive | app/Console/Commands/InitCommand.php:284 | Artisan::call('migrate' |
| 4 | Installer | User | default administrator | scrive | app/Console/Commands/InitCommand.php:219 | getOrCreateFirstAdmin |
| 5 | Installer | Setting | empty media path | scrive | app/Console/Commands/InitCommand.php:230 | db:seed |
| 6 | Installer | Web player | front-end build | scrive | app/Console/Commands/InitCommand.php:375 | pnpm run --color build |
| 7 | Installer | Scheduler | cron entry | scrive | app/Console/Commands/InitCommand.php:424 | koel:scheduler:install |

### Dropbox storage setup

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Storage setup commands, Server, Dropbox, Environment file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Storage setup commands | php artisan koel:storage:dropbox |
| rotta | Server | GET /dropbox/authorize/{key} |

**Effects**

| node | what |
| --- | --- |
| Environment file | the storage is configured |
| Dropbox | the app is authorized |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Storage setup commands | app key and secret | attiva | app/Console/Commands/Storage/SetupDropboxStorageCommand.php:14 | koel:storage:dropbox |
| 2 | Storage setup commands | Server | authorization address to open | usa | app/Console/Commands/Storage/SetupDropboxStorageCommand.php:42 | dropbox.authorize |
| 3 | Server | Dropbox | redirect to the authorization | chiama | app/Http/Controllers/AuthorizeDropboxController.php:16 | www.dropbox.com/oauth2/authorize |
| 4 | Storage setup commands | Dropbox | access code | chiama | app/Console/Commands/Storage/SetupDropboxStorageCommand.php:48 | api.dropboxapi.com |
| 5 | Storage setup commands | Environment file | driver and tokens | scrive | app/Services/DotenvEditor.php:26 | function setKeys |

### Installation check

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Administrator, Doctor, Last.fm, Youtube, Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Doctor | php artisan koel:doctor |

**Effects**

| node | what |
| --- | --- |
| Server | answers the ping |
| Last.fm | answers |
| Youtube | answers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Doctor | command | attiva | app/Console/Commands/DoctorCommand.php:39 | koel:doctor |
| 2 | Doctor | Last.fm | test request | chiama | app/Console/Commands/DoctorCommand.php:172 | GetArtistInfoRequest |
| 3 | Doctor | Youtube | test request | chiama | app/Console/Commands/DoctorCommand.php:192 | SearchVideosRequest |
| 4 | Doctor | Server | ping | chiama | app/Console/Commands/DoctorCommand.php:268 | api/ping |

### Backend tests

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Server, MariaDB, Postgres |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push or pull request to master |

**Effects**

| node | what |
| --- | --- |
| Server | tested |
| MariaDB | a test run |
| Postgres | a test run |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Server | test run on SQLite | chiama | .github/workflows/test-backend-sqlite.yml:50 | composer test |
| 2 | Github Actions | MariaDB | test database | usa | .github/workflows/test-backend-mariadb.yml:35 | mariadb: |
| 3 | Github Actions | Postgres | test database | usa | .github/workflows/test-backend-pgsql.yml:35 | postgres: |

### Frontend tests

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Web player |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push or pull request to master |

**Effects**

| node | what |
| --- | --- |
| Web player | tested |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Web player | unit tests in three shards | chiama | .github/workflows/unit-frontend.yml:50 | vp test --run |

### Lint and static analysis

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Server, Web player |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push or pull request to master |

**Effects**

| node | what |
| --- | --- |
| Server | checked |
| Web player | checked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Server | style, lint and analysis | chiama | .github/workflows/lint-backend.yml:49 | composer analyze |
| 2 | Github Actions | Web player | format, lint and types | chiama | .github/workflows/lint-frontend.yml:48 | vp check |

### Proxy sign-in test

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Reverse proxy, Server, Lemon Squeezy, SQLite file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | change of the proxy sign-in |

**Effects**

| node | what |
| --- | --- |
| Server | the proxy sign-in is proved |
| Lemon Squeezy | the seat is free |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Server | start of the server | attiva | .github/workflows/test-proxy-auth-e2e.yml:148 | php artisan serve |
| 2 | Github Actions | Reverse proxy | start of Caddy and requests | attiva | .github/workflows/test-proxy-auth-e2e.yml:151 | caddy run |
| 3 | Reverse proxy | Server | request with the user's headers | chiama | .github/workflows/test-proxy-auth-e2e.yml:140 | reverse_proxy 127.0.0.1:8000 |
| 4 | Github Actions | Lemon Squeezy | release of the license seat | chiama | .github/workflows/test-proxy-auth-e2e.yml:208 | koel:license:deactivate |
| 5 | SQLite file | Github Actions | provisioned user | legge | .github/workflows/test-proxy-auth-e2e.yml:190 | sqlite3 database/database.sqlite |

### Release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Release command, GitHub, Github Actions, Installer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Release command | php artisan koel:release |
| evento del repository | Github Actions | push of a v tag |

**Effects**

| node | what |
| --- | --- |
| GitHub | a draft release with its files |
| Installer | builds the release |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Release command | version | attiva | app/Console/Commands/ReleaseCommand.php:20 | koel:release |
| 2 | Release command | GitHub | tags | scrive | app/Console/Commands/ReleaseCommand.php:71 | push origin --tags |
| 3 | GitHub | Github Actions | tag | attiva | .github/workflows/release.yml:4 | 'v*' |
| 4 | Github Actions | Installer | build of the release | chiama | .github/workflows/release.yml:44 | koel:init |
| 5 | Github Actions | GitHub | zip and tar.gz of a draft release | scrive | .github/workflows/release.yml:55 | action-gh-release |

### Playback position across queue and podcast

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Queue state, Podcast record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Queue state | the position is saved |

**Effects**

| node | what |
| --- | --- |
| Podcast record | the progress of the episode |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Queue state | Podcast record | position in an episode | stessa informazione | app/Http/Controllers/API/UpdatePlaybackStatusController.php:28 | updateEpisodeProgress |

### Session token in the browser and in the database

| field | value |
| --- | --- |
| area | accesso e identità |
| types | dati |
| nodes | Access token, Application cache, Browser session store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Access token | a token is created |

**Effects**

| node | what |
| --- | --- |
| Browser session store | the copy of the browser |
| Application cache | the pair of the server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Access token | Application cache | pair of API and audio token | stessa informazione | app/Services/Auth/TokenManager.php:26 | app.composite-tokens |
| 2 | Access token | Browser session store | API token | stessa informazione | resources/assets/js/services/authService.ts:80 | lsSet(API_TOKEN_STORAGE_KEY |

### Songs in the search index

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Song, Search index files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Song | a song is saved |

**Effects**

| node | what |
| --- | --- |
| Search index files | the copy of the index |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Song | Search index files | searchable text | stessa informazione | app/Models/Song.php:178 | toSearchableArray |

### Songs kept offline

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Song, Offline manifest, Offline audio cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Song | a song is made available offline |

**Effects**

| node | what |
| --- | --- |
| Offline audio cache | the audio of the listed songs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Song | Offline manifest | song details | stessa informazione | resources/assets/js/composables/useOfflinePlayback.ts:111 | offlineManifest.put |
| 2 | Offline manifest | Offline audio cache | which songs are kept | stessa informazione | resources/assets/js/composables/useOfflinePlayback.ts:120 | offlineManifest.remove |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | yes |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| composer-package | . | composer.json |
| npm-package | . | package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | lint | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| koel/koel | module | app | web | yes | . | composer | composer.json | composer.lock | php, blade, shell | `[{"tool": "php", "version": ">=8.3", "declared_in": "composer.json:12"}, {"tool": "php", "version": "8.3.0", "declared_in": "composer.json:147"}, {"tool": "php", "version": "8.4", "declared_in": ".github/workflows/release.yml:27"}]` | laravel, laravel sanctum, laravel scout, laravel socialite, laravel reverb, laravel ai, laravel passkeys, laravel nightwatch, laravel boost, laravel tinker, laravel prompts, laravel helpers, laravel ui, saloon, guzzle, flysystem, predis, pusher, tntsearch, algolia, meilisearch, getid3, spatie permission, spatie ray, laravel auditing, intervention image, html purifier, svg-sanitize, poddle, twofactorauth, ip-lib, crawler-detect, crontab-manager, mimemap, sentry, spotify-web-api-php, collision, faker, phpunit, paratest, mockery, php-mock, larastan, phpstan, mago, log-viewer, semver, security-advisories | `{"command": "php artisan dev", "declared_in": "composer.json:130", "port": 8000}` | `{"command": "php artisan test --parallel", "declared_in": "composer.json:123"}` | `{"command": "mago lint", "declared_in": "composer.json:126"}` | Laravel back end of the Koel personal music streaming server: the REST API, authentication, media scanning, streaming, queues and the page that hosts the player. |
| koel | module | app | web | yes | . | pnpm | package.json | pnpm-lock.yaml | typescript, vue, css, javascript, markdown | `[{"tool": "node", "version": "^22.18.0 \|\| ^24.11.0 \|\| >=26.0.0", "declared_in": "package.json:104"}, {"tool": "node", "version": "22", "declared_in": ".github/workflows/unit-frontend.yml:36"}, {"tool": "pnpm", "version": "10.32.1", "declared_in": "package.json:106"}]` | vue, vite, vite+, vitest, vitepress, vitepress-plugin-llms, typescript, vue-tsc, tailwind, postcss, autoprefixer, laravel-vite-plugin, laravel-echo, pusher-js, ky, idb, tiptap, chart.js, vue-chartjs, three, projectm-wasm, fontawesome, lucide, vueuse, floating-ui, fuse.js, dompurify, marked, qrcode, nouislider, nprogress, lodash-es, zip.js, youtube-player, vue-advanced-cropper, style-observer, ismobilejs, testing-library, jsdom, factoria, faker, fake-indexeddb, commitlint, rollup-plugin-visualizer | `{"command": "vitepress dev docs", "declared_in": "package.json:26", "port": 5173}` | `{"command": "vp test", "declared_in": "package.json:21"}` | `{"command": "vp check resources/assets", "declared_in": "package.json:18"}` | Vue and Vite front end of Koel (the web player and remote control) built into the Laravel app's assets, with the VitePress documentation site. |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| http | koel | koel/koel | resources/views/base.blade.php:54 | resources/assets/js/services/http.ts:33 | window.KOEL.base_url + api |
| ipc | koel | koel/koel | routes/channels.php:6, routes/channels.php:12 | resources/assets/js/services/broadcastSubscriber.ts:53 | Pusher or Reverb channels |
| build-dependency | koel/koel | koel | vite.config.ts:84 | resources/views/index.blade.php:25 | @vite of resources/assets/js/app.ts |
| dependency | koel/koel | koel |  | app/Console/Commands/InitCommand.php:375 | koel:init runs pnpm install and pnpm run build |
| dependency | koel/koel | koel |  | app/Providers/AppServiceProvider.php:61 | php artisan dev runs vp dev |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | config/database.php:63 | mysql | app/Models/Song.php |
|  | database | config/database.php:84, .github/workflows/test-backend-mariadb.yml:35 | mariadb | app/Models/Song.php |
|  | database | config/database.php:105, .github/workflows/test-backend-pgsql.yml:36 | postgresql | app/Models/Song.php |
|  | database | config/database.php:147 | microsoft-sql-server | app/Models/Song.php |
|  | database | config/database.php:37, config/database.php:57 | sqlite | app/Providers/AppServiceProvider.php::enableOnDeleteCascadeForSqliteConnections |
|  | database | config/database.php:184, config/cache.php:66, config/queue.php:65, composer.json:17 | redis |  |
|  | database | config/cache.php:55 | memcached |  |
| Beanstalkd | coda | config/queue.php:45 |  | app/Services/Dispatcher.php::dispatch |
|  | coda | config/queue.php:54 | aws.sqs | app/Services/Dispatcher.php::dispatch |
|  | servizio o API | config/broadcasting.php:49, composer.json:16, package.json:92 | pusher | resources/assets/js/services/socketService.ts, resources/assets/js/services/broadcastSubscriber.ts, app/Responses/BroadcastableResponse.php |
| Ably | servizio o API | config/broadcasting.php:67 |  |  |
|  | servizio o API | config/scout.php:102, composer.json:25 | algolia | app/Repositories/SongRepository.php::search |
|  | servizio o API | composer.json:30, .env.example:177 | meilisearch | app/Repositories/SongRepository.php::search |
|  | servizio o API | config/filesystems.php:84, composer.json:32 | aws.s3 | app/Services/SongStorages/S3CompatibleStorage.php, app/Services/SongStorages/S3UploadUrlSigner.php, app/Services/Image/ImageStorage.php, resources/assets/js/services/uploadService.ts |
|  | servizio o API | app/Services/SongStorages/S3LambdaStorage.php:18 | aws.lambda | app/Http/Controllers/API/LambdaSongController.php |
|  | servizio o API | config/filesystems.php:96, composer.json:33 | dropbox | app/Services/SongStorages/DropboxStorage.php, app/Console/Commands/Storage/SetupDropboxStorageCommand.php, app/Http/Controllers/AuthorizeDropboxController.php |
| SFTP server | servizio o API | config/filesystems.php:103, composer.json:39 |  | app/Services/SongStorages/SftpStorage.php |
| WebDAV server | servizio o API | config/filesystems.php:116, composer.json:54 |  | app/Services/SongStorages/WebDAVStorage.php |
| SMTP server | servizio o API | config/mail.php:37 |  | app/Services/UserInvitationService.php, app/Services/EmailChangeService.php, app/Services/SecurityNoticeService.php |
|  | servizio o API | config/mail.php:48 | aws.ses |  |
|  | servizio o API | config/mail.php:52 | mailgun |  |
|  | servizio o API | config/mail.php:56 | postmark |  |
|  | servizio o API | config/logging.php:49 | slack |  |
|  | servizio o API | composer.json:58 | sentry | bootstrap/app.php:87 |
|  | servizio o API | composer.json:46 | laravel-nightwatch |  |
|  | servizio o API | config/koel.php:155 | lastfm | app/Services/Integrations/LastfmService.php, app/Console/Commands/DoctorCommand.php |
|  | servizio o API | config/koel.php:158 | listenbrainz | app/Services/Integrations/ListenBrainzService.php |
|  | servizio o API | config/koel.php:144 | musicbrainz | app/Services/Integrations/MusicBrainzService.php, app/Services/Integrations/MbidService.php, app/Pipelines/Encyclopedia |
| Cover Art Archive | servizio o API | config/koel.php:145 |  | app/Services/Integrations/CoverArtArchiveService.php |
| Wikidata | servizio o API | app/Http/Integrations/Wikidata/WikidataConnector.php:14 |  | app/Pipelines/Encyclopedia/GetArtistImageUsingWikidataId.php, app/Pipelines/Encyclopedia/GetWikipediaPageTitleUsingWikidataId.php |
|  | servizio o API | app/Http/Integrations/Wikipedia/WikipediaConnector.php:14 | wikipedia | app/Pipelines/Encyclopedia/GetWikipediaPageSummaryUsingPageTitle.php |
| Wikimedia Commons | servizio o API | app/Pipelines/Encyclopedia/GetArtistImageUsingWikidataId.php:64 |  | app/Services/Image/ImageWriter.php::fetch |
|  | servizio o API | config/koel.php:160, composer.json:29 | spotify | app/Http/Integrations/Spotify/SpotifyClient.php, app/Services/Integrations/SpotifyService.php |
| Apple iTunes Search | servizio o API | config/koel.php:167 |  | app/Services/Integrations/ITunesService.php |
|  | servizio o API | config/koel.php:150, package.json:62 | youtube | app/Services/Integrations/YouTubeService.php, app/Console/Commands/DoctorCommand.php, resources/assets/js/components/screens/YouTubeScreen.vue |
|  | servizio o API | config/koel.php:171 | ticketmaster | app/Services/Integrations/TicketmasterService.php |
|  | servizio o API | config/koel.php:176 | ipinfo | app/Services/Geolocation/IPinfoService.php |
|  | servizio o API | config/services.php:55 | gravatar | app/Helpers.php::gravatar |
|  | gateway | app/Http/Integrations/LemonSqueezy/LemonSqueezyConnector.php:16, config/lemonsqueezy.php | lemonsqueezy | app/Services/License/LicenseService.php, resources/assets/js/composables/useKoelPlus.ts |
|  | servizio o API | app/Services/ApplicationInformationService.php:22 | github | app/Services/ApplicationInformationService.php::getLatestVersionNumber |
|  | servizio o API | .github/workflows | github.actions |  |
|  | autenticazione | config/services.php:47, composer.json:36 | google.oauth | app/Http/Controllers/SSO/GoogleCallbackController.php |
| OpenID Connect provider | autenticazione | config/services.php:39 |  | app/Socialite/OpenIDConnect/Provider.php, app/Http/Controllers/SSO/OpenIDConnectCallbackController.php |
| Reverse proxy | gateway | config/koel.php:235 |  | app/Services/Auth/ProxyAuthService.php |
| Have I Been Pwned | servizio o API | app/Providers/AuthServiceProvider.php:75 |  | app/Providers/AuthServiceProvider.php::setPasswordDefaultRules |
|  | servizio o API | config/ai.php:107, app/Values/AiSettings.php:12 | openai | app/Ai/Services/AiProviderRegistrar.php |
|  | servizio o API | config/ai.php:52, app/Values/AiSettings.php:13 | anthropic | app/Ai/Services/AiProviderRegistrar.php |
|  | servizio o API | config/ai.php:81, app/Values/AiSettings.php:14 | geminiai | app/Ai/Services/AiProviderRegistrar.php |
|  | servizio o API | config/ai.php:71, app/Values/AiSettings.php:15 | deepseek | app/Ai/Services/AiProviderRegistrar.php |
|  | servizio o API | config/ai.php:86, app/Values/AiSettings.php:16 | groq | app/Ai/Services/AiProviderRegistrar.php |
|  | servizio o API | config/ai.php:96, app/Values/AiSettings.php:17 | mistralai | app/Ai/Services/AiProviderRegistrar.php |
|  | servizio o API | config/ai.php:112, app/Values/AiSettings.php:18 | openrouter | app/Ai/Services/AiProviderRegistrar.php |
|  | servizio o API | config/ai.php:122, app/Values/AiSettings.php:19 | xai | app/Ai/Services/AiProviderRegistrar.php |
| Podcast feeds | servizio o API | app/Services/Podcast/PodcastService.php:350 |  | app/Services/Podcast/PodcastService.php, app/Values/Podcast/EpisodePlayable.php |
| Radio streams | servizio o API | app/Services/Radio/RadioStreamConnector.php:63 |  | app/Services/Radio/RadioStreamService.php |
| CDN | gateway | config/koel.php:181 |  | app/Helpers.php::static_url |

## 9. Entry points

### route

| kind | module | method | path | at | handler | also | literal | condition | deprecated |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| framework health check | koel/koel | GET | /up | bootstrap/app.php:39 |  |  |  |  |  |
|  | koel/koel | GET | / | routes/web.base.php:33 | app/Http/Controllers/IndexController.php::__invoke | app/Http/Controllers/Demo/IndexController.php in demo mode |  |  |  |
| fallback, only with clean addresses | koel/koel | GET | /{fallbackPlaceholder} | routes/web.base.php:35 | app/Http/Controllers/IndexController.php::__invoke |  | fallback |  |  |
| view resources/views/remote.blade.php | koel/koel | GET | /remote | routes/web.base.php:41 |  |  | remote |  |  |
|  | koel/koel | GET | /manifest.json | routes/web.base.php:43 | app/Http/Controllers/AppManifestController.php::__invoke |  | manifest.json |  |  |
|  | koel/koel | GET | /manifest-remote.json | routes/web.base.php:44 | app/Http/Controllers/RemoteManifestController.php::__invoke |  | manifest-remote.json |  |  |
|  | koel/koel | GET | /lastfm/callback | routes/web.base.php:46 | app/Http/Controllers/LastfmController.php::LastfmController.callback |  | lastfm/callback |  |  |
|  | koel/koel | GET | /itunes/song/{album} | routes/web.base.php:50 | app/Http/Controllers/ViewSongOnITunesController.php::__invoke |  | itunes/song/{album} | USE_ITUNES |  |
| closure | koel/koel | GET | /auth/google/redirect | routes/web.base.php:54 |  |  | auth/google/redirect |  |  |
|  | koel/koel | GET | /auth/google/callback | routes/web.base.php:55 | app/Http/Controllers/SSO/GoogleCallbackController.php::__invoke |  | auth/google/callback |  |  |
| closure | koel/koel | GET | /auth/oidc/redirect | routes/web.base.php:57 |  |  | auth/oidc/redirect |  |  |
|  | koel/koel | GET | /auth/oidc/callback | routes/web.base.php:58 | app/Http/Controllers/SSO/OpenIDConnectCallbackController.php::__invoke |  | auth/oidc/callback |  |  |
|  | koel/koel | GET | /dropbox/authorize/{key} | routes/web.base.php:60 | app/Http/Controllers/AuthorizeDropboxController.php::__invoke |  | dropbox/authorize/{key} |  |  |
|  | koel/koel | GET | /play/{songId}/{transcode?}/{bitRate?} | routes/web.base.php:65 | app/Http/Controllers/PlayController.php::__invoke |  | play/{songId}/{transcode?}/{bitRate?} |  |  |
|  | koel/koel | GET | /radio/stream/{radioStation} | routes/web.base.php:67 | app/Http/Controllers/StreamRadioController.php::__invoke |  | radio/stream/{radioStation} |  |  |
|  | koel/koel | GET | /download/songs | routes/web.base.php:73 | app/Http/Controllers/DownloadSongController.php::__invoke |  | songs | ALLOW_DOWNLOAD |  |
|  | koel/koel | GET | /embeds/{embed}/stream/{song}/{options} | routes/web.base.php:78 | app/Http/Controllers/StreamEmbedController.php::__invoke |  | embeds/{embed}/stream/{song}/{options} |  |  |
|  | koel/koel | GET | /demo/new-session | routes/web.base.php:87 | app/Http/Controllers/Demo/NewSessionController.php::__invoke |  | /new-session |  |  |
| framework channel authorization | koel/koel | GET\|POST | /broadcasting/auth | app/Providers/BroadcastServiceProvider.php:12 |  |  | Broadcast::routes |  |  |
| closure | koel/koel | GET | /api/ping | routes/api.base.php:125 |  |  | ping |  |  |
|  | koel/koel | POST | /api/me | routes/api.base.php:128 | app/Http/Controllers/API/Auth/LoginWithCredentialsController.php::__invoke |  | me |  |  |
|  | koel/koel | POST | /api/me/otp | routes/api.base.php:129 | app/Http/Controllers/API/Auth/LoginWithOneTimeTokenController.php::__invoke |  | me/otp |  |  |
|  | koel/koel | POST | /api/me/two-factor-challenge | routes/api.base.php:130 | app/Http/Controllers/API/Auth/TwoFactorChallengeController.php::__invoke |  | me/two-factor-challenge |  |  |
|  | koel/koel | GET | /api/me/passkey-login-options | routes/api.base.php:132 | app/Http/Controllers/API/Auth/Passkey/LoginOptionsController.php::__invoke |  | me/passkey-login-options |  |  |
|  | koel/koel | POST | /api/me/passkey-login | routes/api.base.php:133 | app/Http/Controllers/API/Auth/Passkey/LoginController.php::__invoke |  | me/passkey-login |  |  |
|  | koel/koel | DELETE | /api/me | routes/api.base.php:136 | app/Http/Controllers/API/Auth/LogoutController.php::__invoke |  | me |  |  |
|  | koel/koel | POST | /api/forgot-password | routes/api.base.php:138 | app/Http/Controllers/API/ForgotPasswordController.php::__invoke |  | forgot-password |  |  |
|  | koel/koel | POST | /api/reset-password | routes/api.base.php:139 | app/Http/Controllers/API/ResetPasswordController.php::__invoke |  | reset-password |  |  |
|  | koel/koel | GET | /api/invitations | routes/api.base.php:141 | app/Http/Controllers/API/UserInvitationController.php::UserInvitationController.get |  | invitations |  |  |
|  | koel/koel | POST | /api/invitations/accept | routes/api.base.php:142 | app/Http/Controllers/API/UserInvitationController.php::UserInvitationController.accept |  | invitations/accept |  |  |
|  | koel/koel | POST | /api/email-change/confirm/{user} | routes/api.base.php:144 | app/Http/Controllers/API/ConfirmEmailChangeController.php::__invoke |  | email-change/confirm/{user} |  |  |
|  | koel/koel | GET | /api/embeds/{embed}/{options} | routes/api.base.php:150 | app/Http/Controllers/API/Embed/EmbedController.php::EmbedController.getPayload |  | embeds/{embed}/{options} |  |  |
|  | koel/koel | POST | /api/embed-options | routes/api.base.php:151 | app/Http/Controllers/API/Embed/EmbedOptionsController.php::EmbedOptionsController.encrypt |  | embed-options |  |  |
|  | koel/koel | GET | /api/one-time-token | routes/api.base.php:156 | app/Http/Controllers/API/GetOneTimeTokenController.php::__invoke |  | one-time-token |  |  |
| closure | koel/koel | POST | /api/broadcasting/auth | routes/api.base.php:159 |  |  | broadcasting/auth |  |  |
|  | koel/koel | GET | /api/overview | routes/api.base.php:163 | app/Http/Controllers/API/FetchOverviewController.php::__invoke |  | overview |  |  |
|  | koel/koel | GET | /api/data | routes/api.base.php:164 | app/Http/Controllers/API/FetchInitialDataController.php::__invoke |  | data |  |  |
|  | koel/koel | GET | /api/queue/fetch | routes/api.base.php:166 | app/Http/Controllers/API/FetchSongsForQueueController.php::__invoke |  | queue/fetch |  |  |
|  | koel/koel | PUT | /api/queue/playback-status | routes/api.base.php:167 | app/Http/Controllers/API/UpdatePlaybackStatusController.php::__invoke |  | queue/playback-status |  |  |
|  | koel/koel | GET | /api/queue/state | routes/api.base.php:168 | app/Http/Controllers/API/QueueStateController.php::QueueStateController.show |  | queue/state |  |  |
|  | koel/koel | PUT | /api/queue/state | routes/api.base.php:169 | app/Http/Controllers/API/QueueStateController.php::QueueStateController.update |  | queue/state |  |  |
|  | koel/koel | PUT | /api/settings/media-path | routes/api.base.php:171 | app/Http/Controllers/API/Settings/UpdateMediaPathController.php::__invoke |  | settings/media-path |  |  |
|  | koel/koel | PUT | /api/settings/branding | routes/api.base.php:172 | app/Http/Controllers/API/Settings/UpdateBrandingController.php::__invoke |  | settings/branding |  |  |
|  | koel/koel | PUT | /api/settings/ai | routes/api.base.php:173 | app/Http/Controllers/API/Settings/UpdateAiSettingsController.php::__invoke |  | settings/ai |  |  |
|  | koel/koel | GET | /api/albums/random | routes/api.base.php:175 | app/Http/Controllers/API/FetchRandomAlbumsController.php::__invoke |  | albums/random |  |  |
|  | koel/koel | GET | /api/albums | routes/api.base.php:176 | app/Http/Controllers/API/AlbumController.php::AlbumController.index |  | albums |  |  |
|  | koel/koel | GET | /api/albums/{album} | routes/api.base.php:176 | app/Http/Controllers/API/AlbumController.php::AlbumController.show |  | albums |  |  |
|  | koel/koel | PUT\|PATCH | /api/albums/{album} | routes/api.base.php:176 | app/Http/Controllers/API/AlbumController.php::AlbumController.update |  | albums |  |  |
|  | koel/koel | GET | /api/albums/{album}/songs | routes/api.base.php:177 | app/Http/Controllers/API/AlbumSongController.php::AlbumSongController.index |  | albums.songs |  |  |
|  | koel/koel | GET | /api/artists/random | routes/api.base.php:179 | app/Http/Controllers/API/FetchRandomArtistsController.php::__invoke |  | artists/random |  |  |
|  | koel/koel | GET | /api/artists | routes/api.base.php:180 | app/Http/Controllers/API/Artist/ArtistController.php::ArtistController.index |  | artists |  |  |
|  | koel/koel | GET | /api/artists/{artist} | routes/api.base.php:180 | app/Http/Controllers/API/Artist/ArtistController.php::ArtistController.show |  | artists |  |  |
|  | koel/koel | PUT\|PATCH | /api/artists/{artist} | routes/api.base.php:180 | app/Http/Controllers/API/Artist/ArtistController.php::ArtistController.update |  | artists |  |  |
|  | koel/koel | GET | /api/artists/{artist}/albums | routes/api.base.php:181 | app/Http/Controllers/API/Artist/ArtistAlbumController.php::ArtistAlbumController.index |  | artists.albums |  |  |
|  | koel/koel | GET | /api/artists/{artist}/songs | routes/api.base.php:182 | app/Http/Controllers/API/Artist/ArtistSongController.php::ArtistSongController.index |  | artists.songs |  |  |
|  | koel/koel | POST | /api/songs/{song}/scrobble | routes/api.base.php:184 | app/Http/Controllers/API/ScrobbleController.php::__invoke |  | songs/{song}/scrobble |  |  |
|  | koel/koel | GET | /api/songs/{song}/play-url | routes/api.base.php:186 | app/Http/Controllers/API/FetchSongPlayUrlController.php::__invoke |  | songs/{song}/play-url |  |  |
|  | koel/koel | GET | /api/songs/{song}/download-url | routes/api.base.php:189 | app/Http/Controllers/API/FetchSongDownloadUrlController.php::__invoke |  | songs/{song}/download-url | ALLOW_DOWNLOAD |  |
|  | koel/koel | GET | /api/songs/{song}/waveform | routes/api.base.php:194 | app/Http/Controllers/API/FetchSongWaveformController.php::__invoke |  | songs/{song}/waveform |  |  |
|  | koel/koel | GET | /api/songs | routes/api.base.php:198 | app/Http/Controllers/API/SongController.php::SongController.index |  | songs |  |  |
|  | koel/koel | GET | /api/songs/{song} | routes/api.base.php:198 | app/Http/Controllers/API/SongController.php::SongController.show |  | songs |  |  |
|  | koel/koel | PUT | /api/songs | routes/api.base.php:202 | app/Http/Controllers/API/SongController.php::SongController.update |  | songs |  |  |
|  | koel/koel | DELETE | /api/songs | routes/api.base.php:203 | app/Http/Controllers/API/SongController.php::SongController.destroy |  | songs |  |  |
|  | koel/koel | POST | /api/songs/by-folders | routes/api.base.php:207 | app/Http/Controllers/API/MediaBrowser/FetchRecursiveFolderSongsController.php::__invoke |  | songs/by-folders |  |  |
|  | koel/koel | POST | /api/songs/by-ids | routes/api.base.php:208 | app/Http/Controllers/API/FetchSongsByIdsController.php::__invoke |  | songs/by-ids |  |  |
|  | koel/koel | GET | /api/songs/in-folder | routes/api.base.php:211 | app/Http/Controllers/API/MediaBrowser/FetchFolderSongsController.php::__invoke |  | songs/in-folder |  |  |
|  | koel/koel | POST | /api/upload | routes/api.base.php:213 | app/Http/Controllers/API/Upload/UploadSongController.php::__invoke |  | upload |  |  |
|  | koel/koel | POST | /api/upload/presign | routes/api.base.php:214 | app/Http/Controllers/API/Upload/PresignUploadController.php::__invoke |  | upload/presign |  |  |
|  | koel/koel | POST | /api/upload/complete | routes/api.base.php:215 | app/Http/Controllers/API/Upload/CompletePresignedUploadController.php::__invoke |  | upload/complete |  |  |
|  | koel/koel | GET | /api/duplicate-uploads | routes/api.base.php:216 | app/Http/Controllers/API/Upload/FetchDuplicateUploadsController.php::__invoke |  | duplicate-uploads |  |  |
|  | koel/koel | POST | /api/duplicate-uploads/{duplicateUpload} | routes/api.base.php:217 | app/Http/Controllers/API/Upload/KeepDuplicateUploadController.php::__invoke |  | duplicate-uploads/{duplicateUpload} |  |  |
|  | koel/koel | POST | /api/duplicate-uploads | routes/api.base.php:218 | app/Http/Controllers/API/Upload/KeepAllDuplicateUploadsController.php::__invoke |  | duplicate-uploads |  |  |
|  | koel/koel | DELETE | /api/duplicate-uploads/{duplicateUpload} | routes/api.base.php:219 | app/Http/Controllers/API/Upload/DiscardDuplicateUploadController.php::__invoke |  | duplicate-uploads/{duplicateUpload} |  |  |
|  | koel/koel | DELETE | /api/duplicate-uploads | routes/api.base.php:220 | app/Http/Controllers/API/Upload/DiscardAllDuplicateUploadsController.php::__invoke |  | duplicate-uploads |  |  |
|  | koel/koel | POST | /api/interaction/play | routes/api.base.php:223 | app/Http/Controllers/API/RegisterPlayController.php::__invoke |  | interaction/play |  |  |
|  | koel/koel | POST | /api/interaction/like | routes/api.base.php:226 | app/Http/Controllers/API/ToggleLikeSongController.php::__invoke |  | interaction/like |  | yes |
|  | koel/koel | POST | /api/interaction/batch/like | routes/api.base.php:227 | app/Http/Controllers/API/LikeMultipleSongsController.php::__invoke |  | interaction/batch/like |  | yes |
|  | koel/koel | POST | /api/interaction/batch/unlike | routes/api.base.php:228 | app/Http/Controllers/API/UnlikeMultipleSongsController.php::__invoke |  | interaction/batch/unlike |  | yes |
|  | koel/koel | POST | /api/favorites/toggle | routes/api.base.php:230 | app/Http/Controllers/API/FavoriteController.php::FavoriteController.toggle |  | favorites/toggle |  |  |
|  | koel/koel | POST | /api/favorites/move | routes/api.base.php:231 | app/Http/Controllers/API/MoveFavoriteSongsController.php::__invoke |  | favorites/move |  |  |
|  | koel/koel | POST | /api/favorites | routes/api.base.php:232 | app/Http/Controllers/API/FavoriteController.php::FavoriteController.store |  | favorites |  |  |
|  | koel/koel | DELETE | /api/favorites | routes/api.base.php:233 | app/Http/Controllers/API/FavoriteController.php::FavoriteController.destroy |  | favorites |  |  |
|  | koel/koel | GET | /api/songs/recently-played | routes/api.base.php:235 | app/Http/Controllers/API/FetchRecentlyPlayedSongController.php::__invoke |  | songs/recently-played |  |  |
|  | koel/koel | GET | /api/songs/favorite | routes/api.base.php:236 | app/Http/Controllers/API/FetchFavoriteSongsController.php::__invoke |  | songs/favorite |  | yes |
|  | koel/koel | GET | /api/songs/favorites | routes/api.base.php:237 | app/Http/Controllers/API/FetchFavoriteSongsController.php::__invoke |  | songs/favorites |  |  |
|  | koel/koel | PUT | /api/songs/{song}/rating | routes/api.base.php:239 | app/Http/Controllers/API/RateSongController.php::__invoke |  | songs/{song}/rating |  |  |
|  | koel/koel | PUT | /api/albums/{album}/rating | routes/api.base.php:240 | app/Http/Controllers/API/RateAlbumController.php::__invoke |  | albums/{album}/rating |  |  |
|  | koel/koel | PUT | /api/artists/{artist}/rating | routes/api.base.php:241 | app/Http/Controllers/API/RateArtistController.php::__invoke |  | artists/{artist}/rating |  |  |
|  | koel/koel | PUT | /api/podcasts/{podcast}/rating | routes/api.base.php:242 | app/Http/Controllers/API/RatePodcastController.php::__invoke |  | podcasts/{podcast}/rating |  |  |
|  | koel/koel | GET | /api/playlist-folders | routes/api.base.php:246 | app/Http/Controllers/API/PlaylistFolderController.php::PlaylistFolderController.index |  | playlist-folders |  |  |
|  | koel/koel | POST | /api/playlist-folders | routes/api.base.php:246 | app/Http/Controllers/API/PlaylistFolderController.php::PlaylistFolderController.store |  | playlist-folders |  |  |
|  | koel/koel | PUT\|PATCH | /api/playlist-folders/{playlist_folder} | routes/api.base.php:246 | app/Http/Controllers/API/PlaylistFolderController.php::PlaylistFolderController.update |  | playlist-folders |  |  |
|  | koel/koel | DELETE | /api/playlist-folders/{playlist_folder} | routes/api.base.php:246 | app/Http/Controllers/API/PlaylistFolderController.php::PlaylistFolderController.destroy |  | playlist-folders |  |  |
|  | koel/koel | POST | /api/playlist-folders/{playlist_folder}/playlists | routes/api.base.php:247 | app/Http/Controllers/API/PlaylistFolderPlaylistController.php::PlaylistFolderPlaylistController.store |  | playlist-folders.playlists |  |  |
|  | koel/koel | DELETE | /api/playlist-folders/{playlistFolder}/playlists | routes/api.base.php:250 | app/Http/Controllers/API/PlaylistFolderPlaylistController.php::PlaylistFolderPlaylistController.destroy |  | playlist-folders/{playlistFolder}/playlists |  |  |
|  | koel/koel | GET | /api/playlists | routes/api.base.php:256 | app/Http/Controllers/API/PlaylistController.php::PlaylistController.index |  | playlists |  |  |
|  | koel/koel | POST | /api/playlists | routes/api.base.php:256 | app/Http/Controllers/API/PlaylistController.php::PlaylistController.store |  | playlists |  |  |
|  | koel/koel | PUT\|PATCH | /api/playlists/{playlist} | routes/api.base.php:256 | app/Http/Controllers/API/PlaylistController.php::PlaylistController.update |  | playlists |  |  |
|  | koel/koel | DELETE | /api/playlists/{playlist} | routes/api.base.php:256 | app/Http/Controllers/API/PlaylistController.php::PlaylistController.destroy |  | playlists |  |  |
|  | koel/koel | GET | /api/playlists/{playlist}/songs | routes/api.base.php:257 | app/Http/Controllers/API/PlaylistSongController.php::PlaylistSongController.index |  | playlists.songs |  |  |
|  | koel/koel | POST | /api/playlists/{playlist}/songs | routes/api.base.php:257 | app/Http/Controllers/API/PlaylistSongController.php::PlaylistSongController.store |  | playlists.songs |  |  |
|  | koel/koel | DELETE | /api/playlists/{playlist}/songs | routes/api.base.php:258 | app/Http/Controllers/API/PlaylistSongController.php::PlaylistSongController.destroy |  | playlists/{playlist}/songs |  |  |
|  | koel/koel | POST | /api/playlists/{playlist}/songs/move | routes/api.base.php:259 | app/Http/Controllers/API/MovePlaylistSongsController.php::__invoke |  | playlists/{playlist}/songs/move |  |  |
|  | koel/koel | GET | /api/genres/{genre?}/songs | routes/api.base.php:262 | app/Http/Controllers/API/PaginateSongsByGenreController.php::__invoke |  | genres/{genre?}/songs |  |  |
|  | koel/koel | GET | /api/genres/{genre?}/songs/queue | routes/api.base.php:263 | app/Http/Controllers/API/FetchSongsToQueueByGenreController.php::__invoke |  | genres/{genre?}/songs/queue |  |  |
|  | koel/koel | GET | /api/genres | routes/api.base.php:264 | app/Http/Controllers/API/GenreController.php::GenreController.index |  | genres |  |  |
|  | koel/koel | GET | /api/genres/{genre} | routes/api.base.php:265 | app/Http/Controllers/API/GenreController.php::GenreController.show |  | genres/{genre} |  |  |
|  | koel/koel | GET | /api/users | routes/api.base.php:267 | app/Http/Controllers/API/UserController.php::UserController.index |  | users |  |  |
|  | koel/koel | POST | /api/users | routes/api.base.php:267 | app/Http/Controllers/API/UserController.php::UserController.store |  | users |  |  |
|  | koel/koel | PUT\|PATCH | /api/users/{user} | routes/api.base.php:267 | app/Http/Controllers/API/UserController.php::UserController.update |  | users |  |  |
|  | koel/koel | DELETE | /api/users/{user} | routes/api.base.php:267 | app/Http/Controllers/API/UserController.php::UserController.destroy |  | users |  |  |
|  | koel/koel | GET | /api/user | routes/api.base.php:270 | app/Http/Controllers/API/UserController.php::UserController.index |  | user |  |  |
|  | koel/koel | POST | /api/user | routes/api.base.php:270 | app/Http/Controllers/API/UserController.php::UserController.store |  | user |  |  |
|  | koel/koel | PUT\|PATCH | /api/user/{user} | routes/api.base.php:270 | app/Http/Controllers/API/UserController.php::UserController.update |  | user |  |  |
|  | koel/koel | DELETE | /api/user/{user} | routes/api.base.php:270 | app/Http/Controllers/API/UserController.php::UserController.destroy |  | user |  |  |
|  | koel/koel | GET | /api/me | routes/api.base.php:271 | app/Http/Controllers/API/ProfileController.php::ProfileController.show |  | me |  |  |
|  | koel/koel | PUT | /api/me | routes/api.base.php:272 | app/Http/Controllers/API/ProfileController.php::ProfileController.update |  | me |  |  |
|  | koel/koel | PUT | /api/me/password | routes/api.base.php:273 | app/Http/Controllers/API/ChangePasswordController.php::__invoke |  | me/password |  |  |
|  | koel/koel | DELETE | /api/me/sessions/others | routes/api.base.php:274 | app/Http/Controllers/API/Auth/LogOutOtherSessionsController.php::__invoke |  | me/sessions/others |  |  |
|  | koel/koel | PATCH | /api/me/preferences | routes/api.base.php:275 | app/Http/Controllers/API/UpdateUserPreferenceController.php::__invoke |  | me/preferences |  |  |
|  | koel/koel | POST | /api/me/equalizer-presets | routes/api.base.php:276 | app/Http/Controllers/API/EqualizerPresetController.php::EqualizerPresetController.store |  | me/equalizer-presets |  |  |
|  | koel/koel | DELETE | /api/me/equalizer-presets/{id} | routes/api.base.php:277 | app/Http/Controllers/API/EqualizerPresetController.php::EqualizerPresetController.destroy |  | me/equalizer-presets/{id} |  |  |
|  | koel/koel | POST | /api/me/subsonic-api-key/regenerate | routes/api.base.php:278 | app/Http/Controllers/API/Me/RegenerateSubsonicApiKeyController.php::__invoke |  | me/subsonic-api-key/regenerate |  |  |
|  | koel/koel | GET | /api/me/listening-statistics | routes/api.base.php:279 | app/Http/Controllers/API/FetchListeningStatisticsController.php::__invoke |  | me/listening-statistics |  |  |
|  | koel/koel | GET | /api/me/library-statistics | routes/api.base.php:280 | app/Http/Controllers/API/FetchLibraryStatisticsController.php::__invoke |  | me/library-statistics |  |  |
|  | koel/koel | POST | /api/me/two-factor | routes/api.base.php:282 | app/Http/Controllers/API/Auth/TwoFactor/EnrollController.php::__invoke |  | me/two-factor |  |  |
|  | koel/koel | POST | /api/me/two-factor/confirm | routes/api.base.php:283 | app/Http/Controllers/API/Auth/TwoFactor/ConfirmController.php::__invoke |  | me/two-factor/confirm |  |  |
|  | koel/koel | POST | /api/me/two-factor/recovery-codes | routes/api.base.php:284 | app/Http/Controllers/API/Auth/TwoFactor/RegenerateRecoveryCodesController.php::__invoke |  | me/two-factor/recovery-codes |  |  |
|  | koel/koel | DELETE | /api/me/two-factor | routes/api.base.php:285 | app/Http/Controllers/API/Auth/TwoFactor/DisableController.php::__invoke |  | me/two-factor |  |  |
|  | koel/koel | GET | /api/me/passkeys/confirmation-options | routes/api.base.php:288 | app/Http/Controllers/API/Auth/Passkey/ConfirmationOptionsController.php::__invoke |  | me/passkeys/confirmation-options |  |  |
|  | koel/koel | POST | /api/me/passkeys/registration-options | routes/api.base.php:289 | app/Http/Controllers/API/Auth/Passkey/RegistrationOptionsController.php::__invoke |  | me/passkeys/registration-options |  |  |
|  | koel/koel | GET | /api/me/passkeys | routes/api.base.php:290 | app/Http/Controllers/API/Auth/Passkey/PasskeyController.php::PasskeyController.index |  | me/passkeys |  |  |
|  | koel/koel | POST | /api/me/passkeys | routes/api.base.php:290 | app/Http/Controllers/API/Auth/Passkey/PasskeyController.php::PasskeyController.store |  | me/passkeys |  |  |
|  | koel/koel | DELETE | /api/me/passkeys/{passkey} | routes/api.base.php:290 | app/Http/Controllers/API/Auth/Passkey/PasskeyController.php::PasskeyController.destroy |  | me/passkeys |  |  |
|  | koel/koel | GET | /api/lastfm/authorization-url | routes/api.base.php:294 | app/Http/Controllers/API/GetLastfmAuthorizationUrlController.php::__invoke |  | lastfm/authorization-url |  |  |
|  | koel/koel | POST | /api/lastfm/session-key | routes/api.base.php:295 | app/Http/Controllers/API/SetLastfmSessionKeyController.php::__invoke |  | lastfm/session-key |  |  |
|  | koel/koel | DELETE | /api/lastfm/disconnect | routes/api.base.php:296 | app/Http/Controllers/API/DisconnectFromLastfmController.php::__invoke |  | lastfm/disconnect |  |  |
|  | koel/koel | POST | /api/listenbrainz/token | routes/api.base.php:299 | app/Http/Controllers/API/ListenBrainzTokenController.php::ListenBrainzTokenController.store |  | listenbrainz/token |  |  |
|  | koel/koel | DELETE | /api/listenbrainz/token | routes/api.base.php:300 | app/Http/Controllers/API/ListenBrainzTokenController.php::ListenBrainzTokenController.destroy |  | listenbrainz/token |  |  |
|  | koel/koel | GET | /api/youtube/search/song/{song} | routes/api.base.php:304 | app/Http/Controllers/API/SearchYouTubeController.php::__invoke |  | youtube/search/song/{song} | YOUTUBE_API_KEY |  |
|  | koel/koel | GET | /api/albums/{album}/information | routes/api.base.php:308 | app/Http/Controllers/API/FetchAlbumInformationController.php::__invoke |  | albums/{album}/information |  |  |
|  | koel/koel | GET | /api/artists/{artist}/information | routes/api.base.php:309 | app/Http/Controllers/API/Artist/FetchArtistInformationController.php::__invoke |  | artists/{artist}/information |  |  |
|  | koel/koel | GET | /api/artists/{artist}/events | routes/api.base.php:312 | app/Http/Controllers/API/Artist/FetchArtistEventsController.php::__invoke |  | artists/{artist}/events |  |  |
|  | koel/koel | GET | /api/albums/{album}/thumbnail | routes/api.base.php:315 | app/Http/Controllers/API/FetchAlbumThumbnailController.php::__invoke |  | albums/{album}/thumbnail |  |  |
|  | koel/koel | GET | /api/album/{album}/thumbnail | routes/api.base.php:318 | app/Http/Controllers/API/FetchAlbumThumbnailController.php::__invoke |  | album/{album}/thumbnail |  | yes |
|  | koel/koel | GET | /api/search | routes/api.base.php:320 | app/Http/Controllers/API/ExcerptSearchController.php::__invoke |  | search |  |  |
|  | koel/koel | GET | /api/search/songs | routes/api.base.php:321 | app/Http/Controllers/API/SongSearchController.php::__invoke |  | search/songs |  |  |
|  | koel/koel | GET | /api/search/albums | routes/api.base.php:322 | app/Http/Controllers/API/AlbumSearchController.php::__invoke |  | search/albums |  |  |
|  | koel/koel | GET | /api/search/artists | routes/api.base.php:323 | app/Http/Controllers/API/ArtistSearchController.php::__invoke |  | search/artists |  |  |
|  | koel/koel | POST | /api/invitations | routes/api.base.php:325 | app/Http/Controllers/API/UserInvitationController.php::UserInvitationController.invite |  | invitations |  |  |
|  | koel/koel | DELETE | /api/invitations | routes/api.base.php:326 | app/Http/Controllers/API/UserInvitationController.php::UserInvitationController.revoke |  | invitations |  |  |
|  | koel/koel | PUT | /api/songs/publicize | routes/api.base.php:328 | app/Http/Controllers/API/PublicizeSongsController.php::__invoke |  | songs/publicize |  |  |
|  | koel/koel | PUT | /api/songs/privatize | routes/api.base.php:329 | app/Http/Controllers/API/PrivatizeSongsController.php::__invoke |  | songs/privatize |  |  |
|  | koel/koel | POST | /api/licenses/activate | routes/api.base.php:332 | app/Http/Controllers/API/ActivateLicenseController.php::__invoke |  | licenses/activate |  |  |
|  | koel/koel | POST | /api/playlists/{playlist}/collaborators/invite | routes/api.base.php:335 | app/Http/Controllers/API/PlaylistCollaboration/CreatePlaylistCollaborationTokenController.php::__invoke |  | playlists/{playlist}/collaborators/invite |  |  |
|  | koel/koel | POST | /api/playlists/collaborators/accept | routes/api.base.php:336 | app/Http/Controllers/API/PlaylistCollaboration/AcceptPlaylistCollaborationInviteController.php::__invoke |  | playlists/collaborators/accept |  |  |
|  | koel/koel | GET | /api/playlists/{playlist}/collaborators | routes/api.base.php:337 | app/Http/Controllers/API/PlaylistCollaboration/PlaylistCollaboratorController.php::PlaylistCollaboratorController.index |  | playlists/{playlist}/collaborators |  |  |
|  | koel/koel | DELETE | /api/playlists/{playlist}/collaborators | routes/api.base.php:338 | app/Http/Controllers/API/PlaylistCollaboration/PlaylistCollaboratorController.php::PlaylistCollaboratorController.destroy |  | playlists/{playlist}/collaborators |  |  |
|  | koel/koel | GET | /api/podcasts | routes/api.base.php:342 | app/Http/Controllers/API/Podcast/PodcastController.php::PodcastController.index |  | podcasts |  |  |
|  | koel/koel | POST | /api/podcasts | routes/api.base.php:342 | app/Http/Controllers/API/Podcast/PodcastController.php::PodcastController.store |  | podcasts |  |  |
|  | koel/koel | GET | /api/podcasts/{podcast} | routes/api.base.php:342 | app/Http/Controllers/API/Podcast/PodcastController.php::PodcastController.show |  | podcasts |  |  |
|  | koel/koel | GET | /api/podcasts/{podcast}/episodes | routes/api.base.php:343 | app/Http/Controllers/API/Podcast/PodcastEpisodeController.php::PodcastEpisodeController.index |  | podcasts.episodes |  |  |
|  | koel/koel | DELETE | /api/podcasts/{podcast}/subscriptions | routes/api.base.php:344 | app/Http/Controllers/API/Podcast/UnsubscribeFromPodcastController.php::__invoke |  | podcasts/{podcast}/subscriptions |  |  |
|  | koel/koel | GET | /api/browse/folders | routes/api.base.php:348 | app/Http/Controllers/API/MediaBrowser/FetchSubfoldersController.php::__invoke |  | browse/folders |  |  |
|  | koel/koel | GET | /api/browse/songs | routes/api.base.php:349 | app/Http/Controllers/API/MediaBrowser/PaginateFolderSongsController.php::__invoke |  | browse/songs |  |  |
|  | koel/koel | GET | /api/radio/stations | routes/api.base.php:353 | app/Http/Controllers/API/RadioStationController.php::RadioStationController.index |  | stations |  |  |
|  | koel/koel | POST | /api/radio/stations | routes/api.base.php:353 | app/Http/Controllers/API/RadioStationController.php::RadioStationController.store |  | stations |  |  |
|  | koel/koel | PUT\|PATCH | /api/radio/stations/{station} | routes/api.base.php:353 | app/Http/Controllers/API/RadioStationController.php::RadioStationController.update |  | stations |  |  |
|  | koel/koel | DELETE | /api/radio/stations/{station} | routes/api.base.php:353 | app/Http/Controllers/API/RadioStationController.php::RadioStationController.destroy |  | stations |  |  |
|  | koel/koel | GET | /api/radio/stations/{radioStation}/now-playing | routes/api.base.php:354 | app/Http/Controllers/API/RadioStationNowPlayingController.php::__invoke |  | stations/{radioStation}/now-playing |  |  |
|  | koel/koel | GET | /api/radio/stations/{radioStation}/stream-url | routes/api.base.php:355 | app/Http/Controllers/API/FetchRadioStationStreamUrlController.php::__invoke |  | stations/{radioStation}/stream-url |  |  |
|  | koel/koel | POST | /api/ai/prompt | routes/api.base.php:359 | app/Http/Controllers/API/AiController.php::__invoke |  | ai/prompt |  |  |
|  | koel/koel | GET | /api/themes | routes/api.base.php:362 | app/Http/Controllers/API/ThemeController.php::ThemeController.index |  | themes |  |  |
|  | koel/koel | POST | /api/themes | routes/api.base.php:362 | app/Http/Controllers/API/ThemeController.php::ThemeController.store |  | themes |  |  |
|  | koel/koel | DELETE | /api/themes/{theme} | routes/api.base.php:362 | app/Http/Controllers/API/ThemeController.php::ThemeController.destroy |  | themes |  |  |
|  | koel/koel | POST | /api/embeds/resolve | routes/api.base.php:366 | app/Http/Controllers/API/Embed/EmbedController.php::EmbedController.resolveForEmbeddable |  | embeds/resolve |  |  |
|  | koel/koel | POST | /api/os/s3/song | routes/api.base.php:374 | app/Http/Controllers/API/LambdaSongController.php::LambdaSongController.put |  | song |  |  |
|  | koel/koel | DELETE | /api/os/s3/song | routes/api.base.php:375 | app/Http/Controllers/API/LambdaSongController.php::LambdaSongController.remove |  | song |  |  |
|  | koel/koel | GET | /api/demo/credits | routes/api.base.php:378 | app/Http/Controllers/API/FetchDemoCreditsController.php::__invoke |  | demo/credits |  |  |
|  | koel/koel | GET\|POST | /rest/ping{format?} | routes/subsonic.php:60 | app/Http/Controllers/Subsonic/PingController.php::__invoke |  | ping |  |  |
|  | koel/koel | GET\|POST | /rest/getLicense{format?} | routes/subsonic.php:61 | app/Http/Controllers/Subsonic/GetLicenseController.php::__invoke |  | getLicense |  |  |
|  | koel/koel | GET\|POST | /rest/getMusicFolders{format?} | routes/subsonic.php:62 | app/Http/Controllers/Subsonic/GetMusicFoldersController.php::__invoke |  | getMusicFolders |  |  |
|  | koel/koel | GET\|POST | /rest/getArtists{format?} | routes/subsonic.php:63 | app/Http/Controllers/Subsonic/GetArtistsController.php::__invoke |  | getArtists |  |  |
|  | koel/koel | GET\|POST | /rest/getIndexes{format?} | routes/subsonic.php:64 | app/Http/Controllers/Subsonic/GetIndexesController.php::__invoke |  | getIndexes |  |  |
|  | koel/koel | GET\|POST | /rest/getMusicDirectory{format?} | routes/subsonic.php:65 | app/Http/Controllers/Subsonic/GetMusicDirectoryController.php::__invoke |  | getMusicDirectory |  |  |
|  | koel/koel | GET\|POST | /rest/getInternetRadioStations{format?} | routes/subsonic.php:66 | app/Http/Controllers/Subsonic/GetInternetRadioStationsController.php::__invoke |  | getInternetRadioStations |  |  |
|  | koel/koel | GET\|POST | /rest/createInternetRadioStation{format?} | routes/subsonic.php:67 | app/Http/Controllers/Subsonic/CreateInternetRadioStationController.php::__invoke |  | createInternetRadioStation |  |  |
|  | koel/koel | GET\|POST | /rest/updateInternetRadioStation{format?} | routes/subsonic.php:68 | app/Http/Controllers/Subsonic/UpdateInternetRadioStationController.php::__invoke |  | updateInternetRadioStation |  |  |
|  | koel/koel | GET\|POST | /rest/deleteInternetRadioStation{format?} | routes/subsonic.php:69 | app/Http/Controllers/Subsonic/DeleteInternetRadioStationController.php::__invoke |  | deleteInternetRadioStation |  |  |
|  | koel/koel | GET\|POST | /rest/getArtist{format?} | routes/subsonic.php:70 | app/Http/Controllers/Subsonic/GetArtistController.php::__invoke |  | getArtist |  |  |
|  | koel/koel | GET\|POST | /rest/getAlbum{format?} | routes/subsonic.php:71 | app/Http/Controllers/Subsonic/GetAlbumController.php::__invoke |  | getAlbum |  |  |
|  | koel/koel | GET\|POST | /rest/getSong{format?} | routes/subsonic.php:72 | app/Http/Controllers/Subsonic/GetSongController.php::__invoke |  | getSong |  |  |
|  | koel/koel | GET\|POST | /rest/getGenres{format?} | routes/subsonic.php:73 | app/Http/Controllers/Subsonic/GetGenresController.php::__invoke |  | getGenres |  |  |
|  | koel/koel | GET\|POST | /rest/search2{format?} | routes/subsonic.php:74 | app/Http/Controllers/Subsonic/Search2Controller.php::__invoke |  | search2 |  |  |
|  | koel/koel | GET\|POST | /rest/search3{format?} | routes/subsonic.php:75 | app/Http/Controllers/Subsonic/Search3Controller.php::__invoke |  | search3 |  |  |
|  | koel/koel | GET\|POST | /rest/getAlbumList{format?} | routes/subsonic.php:76 | app/Http/Controllers/Subsonic/GetAlbumListController.php::__invoke |  | getAlbumList |  |  |
|  | koel/koel | GET\|POST | /rest/getAlbumList2{format?} | routes/subsonic.php:77 | app/Http/Controllers/Subsonic/GetAlbumList2Controller.php::__invoke |  | getAlbumList2 |  |  |
|  | koel/koel | GET\|POST | /rest/stream{format?} | routes/subsonic.php:78 | app/Http/Controllers/Subsonic/StreamController.php::__invoke |  | stream |  |  |
|  | koel/koel | GET\|POST | /rest/getCoverArt{format?} | routes/subsonic.php:79 | app/Http/Controllers/Subsonic/GetCoverArtController.php::__invoke |  | getCoverArt |  |  |
|  | koel/koel | GET\|POST | /rest/getPlaylists{format?} | routes/subsonic.php:80 | app/Http/Controllers/Subsonic/GetPlaylistsController.php::__invoke |  | getPlaylists |  |  |
|  | koel/koel | GET\|POST | /rest/getPlaylist{format?} | routes/subsonic.php:81 | app/Http/Controllers/Subsonic/GetPlaylistController.php::__invoke |  | getPlaylist |  |  |
|  | koel/koel | GET\|POST | /rest/createPlaylist{format?} | routes/subsonic.php:82 | app/Http/Controllers/Subsonic/CreatePlaylistController.php::__invoke |  | createPlaylist |  |  |
|  | koel/koel | GET\|POST | /rest/updatePlaylist{format?} | routes/subsonic.php:83 | app/Http/Controllers/Subsonic/UpdatePlaylistController.php::__invoke |  | updatePlaylist |  |  |
|  | koel/koel | GET\|POST | /rest/deletePlaylist{format?} | routes/subsonic.php:84 | app/Http/Controllers/Subsonic/DeletePlaylistController.php::__invoke |  | deletePlaylist |  |  |
|  | koel/koel | GET\|POST | /rest/scrobble{format?} | routes/subsonic.php:85 | app/Http/Controllers/Subsonic/ScrobbleController.php::__invoke |  | scrobble |  |  |
|  | koel/koel | GET\|POST | /rest/star{format?} | routes/subsonic.php:86 | app/Http/Controllers/Subsonic/StarController.php::__invoke |  | star |  |  |
|  | koel/koel | GET\|POST | /rest/unstar{format?} | routes/subsonic.php:87 | app/Http/Controllers/Subsonic/UnstarController.php::__invoke |  | unstar |  |  |
|  | koel/koel | GET\|POST | /rest/setRating{format?} | routes/subsonic.php:88 | app/Http/Controllers/Subsonic/SetRatingController.php::__invoke |  | setRating |  |  |
|  | koel/koel | GET\|POST | /rest/getStarred{format?} | routes/subsonic.php:89 | app/Http/Controllers/Subsonic/GetStarredController.php::GetStarredController |  | getStarred |  |  |
|  | koel/koel | GET\|POST | /rest/getStarred2{format?} | routes/subsonic.php:90 | app/Http/Controllers/Subsonic/GetStarred2Controller.php::__invoke |  | getStarred2 |  |  |
|  | koel/koel | GET\|POST | /rest/getRandomSongs{format?} | routes/subsonic.php:91 | app/Http/Controllers/Subsonic/GetRandomSongsController.php::__invoke |  | getRandomSongs |  |  |
|  | koel/koel | GET\|POST | /rest/getNowPlaying{format?} | routes/subsonic.php:92 | app/Http/Controllers/Subsonic/GetNowPlayingController.php::__invoke |  | getNowPlaying |  |  |
|  | koel/koel | GET\|POST | /rest/getUser{format?} | routes/subsonic.php:93 | app/Http/Controllers/Subsonic/GetUserController.php::__invoke |  | getUser |  |  |
|  | koel/koel | GET\|POST | /rest/getAvatar{format?} | routes/subsonic.php:94 | app/Http/Controllers/Subsonic/GetAvatarController.php::__invoke |  | getAvatar |  |  |
|  | koel/koel | GET\|POST | /rest/getOpenSubsonicExtensions{format?} | routes/subsonic.php:95 | app/Http/Controllers/Subsonic/GetOpenSubsonicExtensionsController.php::__invoke |  | getOpenSubsonicExtensions |  |  |
|  | koel/koel | GET\|POST | /rest/download{format?} | routes/subsonic.php:96 | app/Http/Controllers/Subsonic/DownloadController.php::__invoke |  | download |  |  |
|  | koel/koel | GET\|POST | /rest/getSongsByGenre{format?} | routes/subsonic.php:97 | app/Http/Controllers/Subsonic/GetSongsByGenreController.php::__invoke |  | getSongsByGenre |  |  |
|  | koel/koel | GET\|POST | /rest/getLyrics{format?} | routes/subsonic.php:98 | app/Http/Controllers/Subsonic/GetLyricsController.php::__invoke |  | getLyrics |  |  |
|  | koel/koel | GET\|POST | /rest/getLyricsBySongId{format?} | routes/subsonic.php:99 | app/Http/Controllers/Subsonic/GetLyricsBySongIdController.php::__invoke |  | getLyricsBySongId |  |  |
|  | koel/koel | GET\|POST | /rest/getArtistInfo{format?} | routes/subsonic.php:100 | app/Http/Controllers/Subsonic/GetArtistInfoController.php::GetArtistInfoController |  | getArtistInfo |  |  |
|  | koel/koel | GET\|POST | /rest/getArtistInfo2{format?} | routes/subsonic.php:101 | app/Http/Controllers/Subsonic/GetArtistInfo2Controller.php::__invoke |  | getArtistInfo2 |  |  |
|  | koel/koel | GET\|POST | /rest/getAlbumInfo{format?} | routes/subsonic.php:102 | app/Http/Controllers/Subsonic/GetAlbumInfoController.php::GetAlbumInfoController |  | getAlbumInfo |  |  |
|  | koel/koel | GET\|POST | /rest/getAlbumInfo2{format?} | routes/subsonic.php:103 | app/Http/Controllers/Subsonic/GetAlbumInfo2Controller.php::__invoke |  | getAlbumInfo2 |  |  |
|  | koel/koel | GET\|POST | /rest/getPodcasts{format?} | routes/subsonic.php:104 | app/Http/Controllers/Subsonic/GetPodcastsController.php::__invoke |  | getPodcasts |  |  |
|  | koel/koel | GET\|POST | /rest/getNewestPodcasts{format?} | routes/subsonic.php:105 | app/Http/Controllers/Subsonic/GetNewestPodcastsController.php::__invoke |  | getNewestPodcasts |  |  |
|  | koel/koel | GET\|POST | /rest/refreshPodcasts{format?} | routes/subsonic.php:106 | app/Http/Controllers/Subsonic/RefreshPodcastsController.php::__invoke |  | refreshPodcasts |  |  |
|  | koel/koel | GET\|POST | /rest/createPodcastChannel{format?} | routes/subsonic.php:107 | app/Http/Controllers/Subsonic/CreatePodcastChannelController.php::__invoke |  | createPodcastChannel |  |  |
|  | koel/koel | GET\|POST | /rest/deletePodcastChannel{format?} | routes/subsonic.php:108 | app/Http/Controllers/Subsonic/DeletePodcastChannelController.php::__invoke |  | deletePodcastChannel |  |  |
|  | koel/koel | GET\|POST | /rest/getPlayQueue{format?} | routes/subsonic.php:109 | app/Http/Controllers/Subsonic/GetPlayQueueController.php::__invoke |  | getPlayQueue |  |  |
|  | koel/koel | GET\|POST | /rest/savePlayQueue{format?} | routes/subsonic.php:110 | app/Http/Controllers/Subsonic/SavePlayQueueController.php::__invoke |  | savePlayQueue |  |  |

### page

| module | template | title | route | at | also | rendered_by |
| --- | --- | --- | --- | --- | --- | --- |
| koel | resources/assets/js/components/screens/HomeScreen.vue | Home | /home | resources/assets/js/config/routes.ts:11 |  |  |
| koel | resources/assets/js/components/screens/NotFoundScreen.vue | Not Found | /404 | resources/assets/js/config/routes.ts:17 |  |  |
| koel | resources/assets/js/components/screens/QueueScreen.vue | Current Queue | /queue | resources/assets/js/config/routes.ts:26 | /songs/:id redirects here |  |
| koel | resources/assets/js/components/screens/AllSongsScreen.vue | All Songs | /songs | resources/assets/js/config/routes.ts:32 |  |  |
| koel | resources/assets/js/components/screens/AlbumListScreen.vue | Albums | /albums | resources/assets/js/config/routes.ts:38 |  |  |
| koel | resources/assets/js/components/screens/ArtistListScreen.vue | Artists | /artists | resources/assets/js/config/routes.ts:44 |  |  |
| koel | resources/assets/js/components/screens/FavoritesScreen.vue | Your Favorites | /favorites | resources/assets/js/config/routes.ts:50 |  |  |
| koel | resources/assets/js/components/screens/RecentlyPlayedScreen.vue | Recently Played | /recently-played | resources/assets/js/config/routes.ts:56 |  |  |
| koel | resources/assets/js/components/screens/StatisticsScreen.vue | Statistics | /statistics | resources/assets/js/config/routes.ts:62 |  |  |
| koel | resources/assets/js/components/screens/OfflineSongsScreen.vue | Available Offline | /offline-songs | resources/assets/js/config/routes.ts:68 |  |  |
| koel | resources/assets/js/components/screens/search/SearchExcerptsScreen.vue | Search | /search | resources/assets/js/config/routes.ts:74 |  |  |
| koel | resources/assets/js/components/screens/search/SearchPlayableResultsScreen.vue | Search | /search/songs | resources/assets/js/config/routes.ts:80 |  |  |
| koel | resources/assets/js/components/screens/UploadScreen.vue | Upload Media | /upload | resources/assets/js/config/routes.ts:86 |  |  |
| koel | resources/assets/js/components/screens/SettingsScreen.vue | Settings | /settings/:section? | resources/assets/js/config/routes.ts:95 | /users and /profile redirect here |  |
| koel | resources/assets/js/components/screens/YouTubeScreen.vue | YouTube | /youtube | resources/assets/js/config/routes.ts:109 |  |  |
| koel | resources/assets/js/components/screens/VisualizerScreen.vue | Visualizer | /visualizer | resources/assets/js/config/routes.ts:199 | declared a second time without the slash at line 123 |  |
| koel | resources/assets/js/components/screens/AlbumScreen.vue |  | /albums/:id/:tab? | resources/assets/js/config/routes.ts:129 |  |  |
| koel | resources/assets/js/components/screens/ArtistScreen.vue |  | /artists/:id/:tab? | resources/assets/js/config/routes.ts:138 |  |  |
| koel | resources/assets/js/components/screens/PlaylistScreen.vue |  | /playlists/:id | resources/assets/js/config/routes.ts:147 |  |  |
| koel | resources/assets/js/components/screens/AcceptPlaylistCollaborationInvite.vue |  | /playlist/collaborate/:id | resources/assets/js/config/routes.ts:155 |  |  |
| koel | resources/assets/js/components/screens/GenreListScreen.vue | Genres | /genres | resources/assets/js/config/routes.ts:163 |  |  |
| koel | resources/assets/js/components/screens/GenreScreen.vue |  | /genres/:id | resources/assets/js/config/routes.ts:169 |  |  |
| koel | resources/assets/js/components/screens/PodcastListScreen.vue | Podcasts | /podcasts | resources/assets/js/config/routes.ts:174 |  |  |
| koel | resources/assets/js/components/screens/PodcastScreen.vue |  | /podcasts/:id | resources/assets/js/config/routes.ts:180 |  |  |
| koel | resources/assets/js/components/screens/EpisodeScreen.vue |  | /episodes/:id | resources/assets/js/config/routes.ts:188 |  |  |
| koel | resources/assets/js/components/screens/RadioStationListScreen.vue | Radio Stations | /radio/stations | resources/assets/js/config/routes.ts:193 |  |  |
| koel | resources/assets/js/components/invitation/AcceptInvitation.vue |  | /invitation/accept/:token | resources/assets/js/config/routes.ts:218 |  |  |
| koel | resources/assets/js/components/auth/ResetPasswordForm.vue |  | /reset-password/:payload | resources/assets/js/config/routes.ts:230 |  |  |
| koel | resources/assets/js/components/email-change/ConfirmEmailChange.vue |  | /email-change/:payload | resources/assets/js/config/routes.ts:242 |  |  |
| koel | resources/assets/js/components/ai/AiAssistantScreen.vue | AI Assistant | /ai | resources/assets/js/config/routes.ts:254 |  |  |
| koel | resources/assets/js/components/screens/MediaBrowserScreen.vue | Media Browser | /browse/:folder? | resources/assets/js/config/routes.ts:260 |  |  |
| koel | resources/assets/js/components/embed/widget/EmbedWidget.vue |  | /embed/:id/:options | resources/assets/js/config/routes.ts:269 |  |  |
| koel | resources/assets/js/components/auth/Auth.vue | sign-in layout | any route that is not public, before the sign-in | resources/assets/js/App.vue:28 |  |  |
| koel | resources/assets/js/remote/App.vue | remote control | /remote | routes/web.base.php:41 |  | resources/views/remote.blade.php |
| koel/koel | resources/views/index.blade.php |  | / | app/Http/Controllers/IndexController.php:25 |  | app/Http/Controllers/IndexController.php::__invoke |
| koel/koel | resources/views/sso-callback.blade.php |  | /auth/google/callback and /auth/oidc/callback | app/Http/Controllers/SSO/GoogleCallbackController.php:20 |  | app/Http/Controllers/SSO/GoogleCallbackController.php::__invoke |
| koel/koel | resources/views/lastfm/callback.blade.php |  | /lastfm/callback | app/Http/Controllers/LastfmController.php:25 |  | app/Http/Controllers/LastfmController.php::LastfmController.callback |

### action

| label | in | at | does |
| --- | --- | --- | --- |
| sign in | resources/assets/js/components/auth/CredentialsLoginForm.vue | resources/assets/js/components/auth/CredentialsLoginForm.vue:96 | POST /api/me |
| forgot password | resources/assets/js/components/auth/ForgotPasswordForm.vue | resources/assets/js/components/auth/ForgotPasswordForm.vue:34 | POST /api/forgot-password |
| reset password | resources/assets/js/components/auth/ResetPasswordForm.vue | resources/assets/js/components/auth/ResetPasswordForm.vue:50 | POST /api/reset-password, then POST /api/me |
| Google sign-in | resources/assets/js/components/auth/sso/GoogleLoginButton.vue | resources/assets/js/components/auth/sso/GoogleLoginButton.vue:21 | GET /auth/google/redirect in a popup |
| OpenID sign-in | resources/assets/js/components/auth/sso/OpenIDLoginButton.vue | resources/assets/js/components/auth/sso/OpenIDLoginButton.vue:56 | GET /auth/oidc/redirect in a popup |
| confirm two-factor enrolment | resources/assets/js/components/auth/two-factor/TwoFactorEnrollment.vue | resources/assets/js/components/auth/two-factor/TwoFactorEnrollment.vue:61 | POST /api/me/two-factor/confirm |
| add a passkey | resources/assets/js/components/auth/passkey/AddPasskeyForm.vue | resources/assets/js/components/auth/passkey/AddPasskeyForm.vue:108 | POST /api/me/passkeys |
| accept an invitation | resources/assets/js/components/invitation/AcceptInvitation.vue | resources/assets/js/components/invitation/AcceptInvitation.vue:63 | POST /api/invitations/accept |
| confirm the e-mail change | resources/assets/js/components/email-change/ConfirmEmailChange.vue | resources/assets/js/components/email-change/ConfirmEmailChange.vue:55 | POST /api/email-change/confirm/{user} |
| activate the license | resources/assets/js/components/koel-plus/ActivateLicenseForm.vue | resources/assets/js/components/koel-plus/ActivateLicenseForm.vue:34 | POST /api/licenses/activate |
| purchase | resources/assets/js/components/koel-plus/KoelPlusModal.vue | resources/assets/js/components/koel-plus/KoelPlusModal.vue:63 | opens the Lemon Squeezy checkout |
| edit songs | resources/assets/js/components/playable/EditSongForm.vue | resources/assets/js/components/playable/EditSongForm.vue:234 | PUT /api/songs |
| edit an album | resources/assets/js/components/album/EditAlbumForm.vue | resources/assets/js/components/album/EditAlbumForm.vue:60 | PUT /api/albums/{album} |
| edit an artist | resources/assets/js/components/artist/EditArtistForm.vue | resources/assets/js/components/artist/EditArtistForm.vue:50 | PUT /api/artists/{artist} |
| create a playlist | resources/assets/js/components/playlist/CreatePlaylistForm.vue | resources/assets/js/components/playlist/CreatePlaylistForm.vue:64 | POST /api/playlists |
| create a smart playlist | resources/assets/js/components/playlist/smart-playlist/CreateSmartPlaylistForm.vue | resources/assets/js/components/playlist/smart-playlist/CreateSmartPlaylistForm.vue:66 | POST /api/playlists |
| edit a playlist | resources/assets/js/components/playlist/EditPlaylistForm.vue | resources/assets/js/components/playlist/EditPlaylistForm.vue:56 | PUT /api/playlists/{playlist} |
| edit a smart playlist | resources/assets/js/components/playlist/smart-playlist/EditSmartPlaylistForm.vue | resources/assets/js/components/playlist/smart-playlist/EditSmartPlaylistForm.vue:66 | PUT /api/playlists/{playlist} |
| create a playlist folder | resources/assets/js/components/playlist/CreatePlaylistFolderForm.vue | resources/assets/js/components/playlist/CreatePlaylistFolderForm.vue:49 | POST /api/playlist-folders |
| edit a playlist folder | resources/assets/js/components/playlist/EditPlaylistFolderForm.vue | resources/assets/js/components/playlist/EditPlaylistFolderForm.vue:72 | PATCH /api/playlist-folders/{playlist_folder} |
| invite collaborators | resources/assets/js/components/playlist/InvitePlaylistCollaborators.vue | resources/assets/js/components/playlist/InvitePlaylistCollaborators.vue:29 | POST /api/playlists/{playlist}/collaborators/invite |
| add a podcast | resources/assets/js/components/podcast/AddPodcastForm.vue | resources/assets/js/components/podcast/AddPodcastForm.vue:51 | POST /api/podcasts |
| add a radio station | resources/assets/js/components/radio/AddRadioStationForm.vue | resources/assets/js/components/radio/AddRadioStationForm.vue:79 | POST /api/radio/stations |
| edit a radio station | resources/assets/js/components/radio/EditRadioStationForm.vue | resources/assets/js/components/radio/EditRadioStationForm.vue:89 | PUT /api/radio/stations/{station} |
| update the profile | resources/assets/js/components/profile-preferences/ProfileForm.vue | resources/assets/js/components/profile-preferences/ProfileForm.vue:70 | PUT /api/me |
| create a theme | resources/assets/js/components/profile-preferences/theme/CreateThemeForm.vue | resources/assets/js/components/profile-preferences/theme/CreateThemeForm.vue:120 | POST /api/themes |
| connect Last.fm | resources/assets/js/components/profile-preferences/LastfmIntegration.vue | resources/assets/js/components/profile-preferences/LastfmIntegration.vue:83 | GET /api/lastfm/authorization-url |
| connect ListenBrainz | resources/assets/js/components/profile-preferences/ListenBrainzIntegration.vue | resources/assets/js/components/profile-preferences/ListenBrainzIntegration.vue:73 | POST /api/listenbrainz/token |
| save the media path | resources/assets/js/components/screens/settings/MediaPathSettingGroup.vue | resources/assets/js/components/screens/settings/MediaPathSettingGroup.vue:62 | PUT /api/settings/media-path |
| save the branding | resources/assets/js/components/screens/settings/BrandingSettingGroup.vue | resources/assets/js/components/screens/settings/BrandingSettingGroup.vue:64 | PUT /api/settings/branding |
| save the AI settings | resources/assets/js/components/screens/settings/AiSettingGroup.vue | resources/assets/js/components/screens/settings/AiSettingGroup.vue:79 | PUT /api/settings/ai |
| add a user | resources/assets/js/components/user/AddUserForm.vue | resources/assets/js/components/user/AddUserForm.vue:57 | POST /api/users |
| edit a user | resources/assets/js/components/user/EditUserForm.vue | resources/assets/js/components/user/EditUserForm.vue:76 | PUT /api/users/{user} |
| invite users | resources/assets/js/components/user/InviteUserForm.vue | resources/assets/js/components/user/InviteUserForm.vue:80 | POST /api/invitations |
| create an embed | resources/assets/js/components/embed/CreateEmbedForm.vue | resources/assets/js/components/embed/CreateEmbedForm.vue:86 | POST /api/embed-options |
| prompt the assistant | resources/assets/js/composables/useAiChat.ts | resources/assets/js/composables/useAiChat.ts:37 | POST /api/ai/prompt |
| choose files to upload | resources/assets/js/composables/useUpload.ts | resources/assets/js/composables/useUpload.ts:43 | POST /api/upload, or POST /api/upload/presign and /complete |
| search | resources/assets/js/components/screens/search/SearchExcerptsScreen.vue | resources/assets/js/components/screens/search/SearchExcerptsScreen.vue:77 | GET /api/search |
| remote play or pause | resources/assets/js/remote/components/RemoteFooter.vue | resources/assets/js/remote/components/RemoteFooter.vue:63 | client message SOCKET_TOGGLE_PLAYBACK |
| remote next | resources/assets/js/remote/components/RemoteFooter.vue | resources/assets/js/remote/components/RemoteFooter.vue:66 | client message SOCKET_PLAY_NEXT |
| remote previous | resources/assets/js/remote/components/RemoteFooter.vue | resources/assets/js/remote/components/RemoteFooter.vue:67 | client message SOCKET_PLAY_PREV |
| remote favourite | resources/assets/js/remote/components/RemoteFooter.vue | resources/assets/js/remote/components/RemoteFooter.vue:55 | client message SOCKET_TOGGLE_FAVORITE |
| remote volume | resources/assets/js/remote/components/VolumeControl.vue | resources/assets/js/remote/components/VolumeControl.vue:52 | client message SOCKET_SET_VOLUME |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| koel/koel | app/Http/Middleware/TrustHosts.php | bootstrap/app.php:42 | on every request, first |
| koel/koel | app/Http/Middleware/AddRequestContextForLogging.php::handle | bootstrap/app.php:52 | before every api and web route |
| koel/koel | app/Http/Middleware/AddBuildHeader.php::handle | bootstrap/app.php:60 | on api routes |
| koel/koel | app/Http/Middleware/RestrictPlusFeatures.php::handle | bootstrap/app.php:61 | on api and web routes |
| koel/koel | app/Http/Middleware/HandleDemoMode.php::handle | bootstrap/app.php:62 | on api and web routes |
| koel/koel | app/Http/Middleware/ForceHttps.php::handle | bootstrap/app.php:63 | on api and web routes |
| koel/koel | app/Http/Middleware/Authenticate.php | bootstrap/app.php:73 | alias auth |
| koel/koel | app/Http/Middleware/AuthenticateAudioRequests.php::handle | bootstrap/app.php:74 | alias audio.auth |
| koel/koel | app/Http/Middleware/ObjectStorageAuthenticate.php::handle | bootstrap/app.php:75 | alias os.auth |
| koel/koel | app/Http/Middleware/EnsureEmbedsEnabled.php::handle | bootstrap/app.php:76 | alias embeds.enabled |
| koel/koel | app/Http/Middleware/EnsurePodcastsEnabled.php::handle | bootstrap/app.php:77 | alias podcasts.enabled |
| koel/koel | app/Http/Middleware/EnsureRadioEnabled.php::handle | bootstrap/app.php:78 | alias radio.enabled |
| koel/koel | app/Http/Middleware/AllowPasskeysFromRequestOrigin.php::handle | routes/api.base.php:131 | on the passkey routes |
| koel/koel | app/Http/Middleware/NormalizeSubsonicArrayParams.php::handle | routes/subsonic.php:126 | on the Subsonic routes |
| koel/koel | app/Http/Middleware/AuthenticateSubsonicRequests.php::handle | routes/subsonic.php:126 | on the Subsonic routes |
| koel | resources/assets/js/service-worker.ts | resources/assets/js/service-worker.ts:49 | on every fetch of the page |

### main

| module | symbol | how |
| --- | --- | --- |
| koel/koel | public/index.php | web front controller |
| koel/koel | artisan | command line |
| koel/koel | server.php | router script of the PHP built-in server |
| koel/koel | scripts/koel-init.php | composer koel:init |
| koel | resources/assets/js/app.ts | browser bundle of the player |
| koel | resources/assets/js/remote/app.ts | browser bundle of the remote control |
| koel | resources/assets/js/service-worker.ts | service worker built to public/sw.js |
| koel | docs/.vitepress/config.mts | VitePress documentation site |

### command

| name | module | symbol | at | also | internal |
| --- | --- | --- | --- | --- | --- |
| koel:init | koel/koel | app/Console/Commands/InitCommand.php::handle | app/Console/Commands/InitCommand.php:35 |  |  |
| koel:scan | koel/koel | app/Console/Commands/ScanCommand.php::handle | app/Console/Commands/ScanCommand.php:24 | alias koel:sync |  |
| koel:scan:chunk | koel/koel | app/Console/Commands/ScanChunkCommand.php::handle | app/Console/Commands/ScanChunkCommand.php:16 |  | yes |
| koel:prune | koel/koel | app/Console/Commands/PruneLibraryCommand.php::handle | app/Console/Commands/PruneLibraryCommand.php:10 |  |  |
| koel:podcasts:sync | koel/koel | app/Console/Commands/SyncPodcastsCommand.php::handle | app/Console/Commands/SyncPodcastsCommand.php:15 |  |  |
| koel:podcasts:sync-chunk | koel/koel | app/Console/Commands/SyncPodcastsChunkCommand.php::handle | app/Console/Commands/SyncPodcastsChunkCommand.php:13 |  | yes |
| koel:clean-up-temp-files | koel/koel | app/Console/Commands/CleanUpTempFilesCommand.php::handle | app/Console/Commands/CleanUpTempFilesCommand.php:11 |  |  |
| koel:clean-up-duplicate-uploads | koel/koel | app/Console/Commands/CleanUpDuplicateUploadsCommand.php::handle | app/Console/Commands/CleanUpDuplicateUploadsCommand.php:11 |  |  |
| koel:license:activate | koel/koel | app/Console/Commands/ActivateLicenseCommand.php::handle | app/Console/Commands/ActivateLicenseCommand.php:11 |  |  |
| koel:license:status | koel/koel | app/Console/Commands/CheckLicenseStatusCommand.php::handle | app/Console/Commands/CheckLicenseStatusCommand.php:13 |  |  |
| koel:license:deactivate | koel/koel | app/Console/Commands/DeactivateLicenseCommand.php::handle | app/Console/Commands/DeactivateLicenseCommand.php:11 |  |  |
| koel:admin:change-password | koel/koel | app/Console/Commands/Admin/ChangePasswordCommand.php::handle | app/Console/Commands/Admin/ChangePasswordCommand.php |  |  |
| koel:admin:set-user-role | koel/koel | app/Console/Commands/Admin/SetUserRoleCommand.php::handle | app/Console/Commands/Admin/SetUserRoleCommand.php |  |  |
| koel:subsonic:apikey | koel/koel | app/Console/Commands/Subsonic/ShowApiKeyCommand.php::handle | app/Console/Commands/Subsonic/ShowApiKeyCommand.php:10 |  |  |
| koel:announce-update | koel/koel | app/Console/Commands/AnnounceUpdateCommand.php::handle | app/Console/Commands/AnnounceUpdateCommand.php:11 |  |  |
| koel:tags:collect | koel/koel | app/Console/Commands/CollectTagsCommand.php::handle | app/Console/Commands/CollectTagsCommand.php:10 |  |  |
| koel:create-song-previews | koel/koel | app/Console/Commands/CreateSongPreviewsCommand.php::handle | app/Console/Commands/CreateSongPreviewsCommand.php:13 |  |  |
| koel:doctor | koel/koel | app/Console/Commands/DoctorCommand.php::handle | app/Console/Commands/DoctorCommand.php:39 |  |  |
| koel:extract-folders | koel/koel | app/Console/Commands/ExtractFoldersCommand.php::handle | app/Console/Commands/ExtractFoldersCommand.php:13 |  |  |
| koel:fetch-artwork | koel/koel | app/Console/Commands/FetchArtworkCommand.php::handle | app/Console/Commands/FetchArtworkCommand.php:16 |  |  |
| koel:fetch-mbids | koel/koel | app/Console/Commands/FetchMbidsCommand.php::handle | app/Console/Commands/FetchMbidsCommand.php:20 |  |  |
| koel:fill-file-sizes | koel/koel | app/Console/Commands/FillFileSizesCommand.php::handle | app/Console/Commands/FillFileSizesCommand.php:12 |  |  |
| koel:generate-small-covers | koel/koel | app/Console/Commands/GenerateSmallCoversCommand.php::handle | app/Console/Commands/GenerateSmallCoversCommand.php:11 |  |  |
| koel:search:import | koel/koel | app/Console/Commands/ImportSearchableEntitiesCommand.php::handle | app/Console/Commands/ImportSearchableEntitiesCommand.php:22 |  |  |
| koel:scheduler:install | koel/koel | app/Console/Commands/InstallSchedulerCommand.php::handle | app/Console/Commands/InstallSchedulerCommand.php:12 |  |  |
| koel:release | koel/koel | app/Console/Commands/ReleaseCommand.php::handle | app/Console/Commands/ReleaseCommand.php:20 |  |  |
| koel:storage | koel/koel | app/Console/Commands/Storage/StorageCommand.php::handle | app/Console/Commands/Storage/StorageCommand.php:11 |  |  |
| koel:storage:local | koel/koel | app/Console/Commands/Storage/SetupLocalStorageCommand.php::handle | app/Console/Commands/Storage/SetupLocalStorageCommand.php:16 |  |  |
| koel:storage:s3 | koel/koel | app/Console/Commands/Storage/SetupS3StorageCommand.php | app/Console/Commands/Storage/SetupS3StorageCommand.php:11 |  |  |
| koel:storage:dropbox | koel/koel | app/Console/Commands/Storage/SetupDropboxStorageCommand.php | app/Console/Commands/Storage/SetupDropboxStorageCommand.php:14 |  |  |
| koel:storage:webdav | koel/koel | app/Console/Commands/Storage/SetupWebDAVStorageCommand.php | app/Console/Commands/Storage/SetupWebDAVStorageCommand.php:12 |  |  |
| koel:tidy | koel/koel | app/Console/Commands/TidyLibraryCommand.php::handle | app/Console/Commands/TidyLibraryCommand.php:9 |  |  |

### scheduled

| module | what | symbol | at | every |
| --- | --- | --- | --- | --- |
| koel/koel | koel:scan, only with local storage | app/Jobs/RunCommandJob.php::handle | routes/console.php:6 | day |
| koel/koel | koel:prune | app/Jobs/RunCommandJob.php::handle | routes/console.php:9 | day |
| koel/koel | koel:podcasts:sync, unless podcasts are off | app/Jobs/RunCommandJob.php::handle | routes/console.php:10 | day |
| koel/koel | koel:clean-up-temp-files | app/Jobs/RunCommandJob.php::handle | routes/console.php:13 | day |
| koel/koel | koel:clean-up-duplicate-uploads | app/Jobs/RunCommandJob.php::handle | routes/console.php:14 | day |
| koel/koel | model:prune (audit records, demo users) | app/Jobs/RunCommandJob.php::handle | routes/console.php:15 | day |
| koel/koel | cron entry that runs schedule:run, written by koel:scheduler:install | app/Console/Commands/InstallSchedulerCommand.php::handle | app/Console/Commands/InstallSchedulerCommand.php:34 | minute |
| koel | update check of the service worker | resources/assets/js/app.ts | resources/assets/js/app.ts:40 | hour |

### job

| module | symbol | dispatched_by |
| --- | --- | --- |
| koel/koel | app/Jobs/HandleSongUploadJob.php::handle | app/Http/Controllers/API/Upload/UploadSongController.php:43 |
| koel/koel | app/Jobs/HandlePresignedSongUploadJob.php::handle | app/Http/Controllers/API/Upload/CompletePresignedUploadController.php:60 |
| koel/koel | app/Jobs/TranscodeSongJob.php::handle | app/Services/Transcoding/TranscodeOnScan.php:44 |
| koel/koel | app/Jobs/CreateSongPreviewJob.php::handle | app/Services/Transcoding/TranscodeOnScan.php:55 |
| koel/koel | app/Jobs/AnalyzeSongAudioJob.php::handle | app/Services/AudioAnalysis/AnalyzeAudioOnScan.php:28 |
| koel/koel | app/Jobs/DeleteSongFilesJob.php::handle | app/Services/SongService.php:273 |
| koel/koel | app/Jobs/DeleteTranscodeFilesJob.php::handle | app/Services/SongService.php:276 |
| koel/koel | app/Jobs/DeleteUserJob.php::handle | app/Services/UserService.php:178 |
| koel/koel | app/Jobs/ExtractSongFolderStructureJob.php::handle | app/Services/SongService.php:370 |
| koel/koel | app/Jobs/FetchAlbumInformationJob.php | app/Services/Integrations/EncyclopediaService.php:36 |
| koel/koel | app/Jobs/FetchArtistInformationJob.php | app/Services/Integrations/EncyclopediaService.php:74 |
| koel/koel | app/Jobs/GenerateAlbumThumbnailJob.php::handle | app/Observers/AlbumObserver.php:27 |
| koel/koel | app/Jobs/GenerateAlbumSmallCoverJob.php::handle | app/Observers/AlbumObserver.php:31 |
| koel/koel | app/Jobs/ScrobbleJob.php::handle | app/Http/Controllers/API/ScrobbleController.php:26 |
| koel/koel | app/Jobs/RunCommandJob.php::handle | routes/console.php:6 |

### event

| module | what | at | symbol | emitted_by | runs_in |
| --- | --- | --- | --- | --- | --- |
| koel/koel | SongFavoriteToggled -> LoveTrackOnLastfm | app/Providers/EventServiceProvider.php:28 | app/Listeners/LoveTrackOnLastfm.php::handle |  |  |
| koel/koel | MultipleSongsLiked -> LoveMultipleTracksOnLastfm | app/Providers/EventServiceProvider.php:32 | app/Listeners/LoveMultipleTracksOnLastfm.php::handle |  |  |
| koel/koel | MultipleSongsUnliked -> UnloveMultipleTracksOnLastfm | app/Providers/EventServiceProvider.php:36 | app/Listeners/UnloveMultipleTracksOnLastfm.php::handle |  |  |
| koel/koel | PlaybackStarted -> UpdateNowPlaying | app/Providers/EventServiceProvider.php:40 | app/Listeners/UpdateNowPlaying.php::handle |  |  |
| koel/koel | LibraryChanged -> PruneLibrary | app/Providers/EventServiceProvider.php:44 | app/Listeners/PruneLibrary.php::handle |  |  |
| koel/koel | LibraryChanged and MediaScanCompleted -> InvalidateLibrarySummaries | app/Providers/EventServiceProvider.php:46 | app/Listeners/InvalidateLibrarySummaries.php::handle |  |  |
| koel/koel | MediaScanCompleted -> DeleteNonExistingRecordsPostScan | app/Providers/EventServiceProvider.php:50 | app/Listeners/DeleteNonExistingRecordsPostScan.php::handle |  |  |
| koel/koel | MediaScanCompleted -> WriteScanLog | app/Providers/EventServiceProvider.php:51 | app/Listeners/WriteScanLog.php::handle |  |  |
| koel/koel | NewPlaylistCollaboratorJoined -> MakePlaylistSongsPublic | app/Providers/EventServiceProvider.php:55 | app/Listeners/MakePlaylistSongsPublic.php::handle |  |  |
| koel/koel | UserUnsubscribedFromPodcast -> DeletePodcastIfNoSubscribers | app/Providers/EventServiceProvider.php:59 | app/Listeners/DeletePodcastIfNoSubscribers.php::handle |  |  |
| koel/koel | private channel user.{publicId} | routes/channels.php:6 |  |  |  |
| koel/koel | private channel koel.{publicId}, client messages only | routes/channels.php:12 |  |  |  |
| koel | .app.updated on channel koel | resources/assets/js/services/broadcastSubscriber.ts:53 |  | app/Events/NewVersionDeployed.php |  |
| koel | .song.uploaded | resources/assets/js/services/broadcastSubscriber.ts:57 |  | app/Responses/SongUploadResponse.php |  |
| koel | .song.upload_failed | resources/assets/js/services/broadcastSubscriber.ts:58 |  | app/Responses/SongUploadFailedResponse.php |  |
| koel | .song.upload_duplicated | resources/assets/js/services/broadcastSubscriber.ts:59 |  | app/Responses/SongUploadDuplicatedResponse.php |  |
| koel | client messages of the remote control | resources/assets/js/services/socketListener.ts:14 |  |  |  |
|  | Backend Tests - SQLite, on a push or pull request to master | .github/workflows/test-backend-sqlite.yml:3 |  |  | Github Actions |
|  | Backend Tests - MariaDB, on a push or pull request to master | .github/workflows/test-backend-mariadb.yml:3 |  |  | Github Actions |
|  | Backend Tests - PostgreSQL, on a push or pull request to master | .github/workflows/test-backend-pgsql.yml:3 |  |  | Github Actions |
|  | Proxy sign-in end-to-end test, on a change of its files | .github/workflows/test-proxy-auth-e2e.yml:3 |  |  | Github Actions |
|  | Frontend Unit Tests, on a push to master or next or a pull request | .github/workflows/unit-frontend.yml:2 |  |  | Github Actions |
|  | Frontend Lint | .github/workflows/lint-frontend.yml:2 |  |  | Github Actions |
|  | Backend Lint and Static Analysis | .github/workflows/lint-backend.yml:3 |  |  | Github Actions |
|  | Upload Release Assets, on a tag v* | .github/workflows/release.yml:4 |  |  | Github Actions |
|  | commit hooks of vite-plus | .vite-hooks/pre-commit:1 |  |  | git |

### test

| module | at | runner | files |
| --- | --- | --- | --- |
| koel/koel | tests/Feature | phpunit | 236 |
| koel/koel | tests/Unit | phpunit | 142 |
| koel/koel | tests/Integration | phpunit | 78 |
| koel | resources/assets/js | vitest | 407 |

## 10. Routes and their callers

| module | method | path | from | caller | handler | note | sent_at |
| --- | --- | --- | --- | --- | --- | --- | --- |
| koel/koel | GET | /api/demo/credits | koel | resources/assets/js/components/meta/CreditsBlock.vue:25 | app/Http/Controllers/API/FetchDemoCreditsController.php::__invoke |  |  |
| koel/koel | GET | /api/lastfm/authorization-url | koel | resources/assets/js/components/profile-preferences/LastfmIntegration.vue:83 | app/Http/Controllers/API/GetLastfmAuthorizationUrlController.php::__invoke |  |  |
| koel/koel | DELETE | /api/lastfm/disconnect | koel | resources/assets/js/components/profile-preferences/LastfmIntegration.vue:88 | app/Http/Controllers/API/DisconnectFromLastfmController.php::__invoke |  |  |
| koel/koel | POST | /api/listenbrainz/token | koel | resources/assets/js/components/profile-preferences/ListenBrainzIntegration.vue:73 | app/Http/Controllers/API/ListenBrainzTokenController.php::ListenBrainzTokenController.store |  |  |
| koel/koel | DELETE | /api/listenbrainz/token | koel | resources/assets/js/components/profile-preferences/ListenBrainzIntegration.vue:80 | app/Http/Controllers/API/ListenBrainzTokenController.php::ListenBrainzTokenController.destroy |  |  |
| koel/koel | POST | /api/songs/by-ids | koel | resources/assets/js/composables/useOfflinePlayback.ts:105 | app/Http/Controllers/API/FetchSongsByIdsController.php::__invoke |  |  |
| koel/koel | POST | /api/ai/prompt | koel | resources/assets/js/services/aiService.ts:37 | app/Http/Controllers/API/AiController.php::__invoke |  |  |
| koel/koel | POST | /api/me | koel | resources/assets/js/services/authService.ts:29 | app/Http/Controllers/API/Auth/LoginWithCredentialsController.php::__invoke |  |  |
| koel/koel | POST | /api/me/two-factor-challenge | koel | resources/assets/js/services/authService.ts:42 | app/Http/Controllers/API/Auth/TwoFactorChallengeController.php::__invoke |  |  |
| koel/koel | POST | /api/me/two-factor | koel | resources/assets/js/services/authService.ts:47 | app/Http/Controllers/API/Auth/TwoFactor/EnrollController.php::__invoke |  |  |
| koel/koel | POST | /api/me/two-factor/confirm | koel | resources/assets/js/services/authService.ts:50 | app/Http/Controllers/API/Auth/TwoFactor/ConfirmController.php::__invoke |  |  |
| koel/koel | DELETE | /api/me/two-factor | koel | resources/assets/js/services/authService.ts:52 | app/Http/Controllers/API/Auth/TwoFactor/DisableController.php::__invoke |  |  |
| koel/koel | POST | /api/me/two-factor/recovery-codes | koel | resources/assets/js/services/authService.ts:55 | app/Http/Controllers/API/Auth/TwoFactor/RegenerateRecoveryCodesController.php::__invoke |  |  |
| koel/koel | DELETE | /api/me/sessions/others | koel | resources/assets/js/services/authService.ts:57 | app/Http/Controllers/API/Auth/LogOutOtherSessionsController.php::__invoke |  |  |
| koel/koel | DELETE | /api/me | koel | resources/assets/js/services/authService.ts:60 | app/Http/Controllers/API/Auth/LogoutController.php::__invoke |  |  |
| koel/koel | GET | /api/me | koel | resources/assets/js/services/authService.ts:64 | app/Http/Controllers/API/ProfileController.php::ProfileController.show |  |  |
| koel/koel | PUT | /api/me | koel | resources/assets/js/services/authService.ts:67 | app/Http/Controllers/API/ProfileController.php::ProfileController.update |  |  |
| koel/koel | PUT | /api/me/password | koel | resources/assets/js/services/authService.ts:71 | app/Http/Controllers/API/ChangePasswordController.php::__invoke |  |  |
| koel/koel | POST | /api/forgot-password | koel | resources/assets/js/services/authService.ts:91 | app/Http/Controllers/API/ForgotPasswordController.php::__invoke |  |  |
| koel/koel | POST | /api/reset-password | koel | resources/assets/js/services/authService.ts:94 | app/Http/Controllers/API/ResetPasswordController.php::__invoke |  |  |
| koel/koel | POST | /api/email-change/confirm/{user} | koel | resources/assets/js/services/authService.ts:97 | app/Http/Controllers/API/ConfirmEmailChangeController.php::__invoke | the path comes from the link of the e-mail |  |
| koel/koel | GET | /api/one-time-token | koel | resources/assets/js/services/authService.ts:99 | app/Http/Controllers/API/GetOneTimeTokenController.php::__invoke |  |  |
| koel/koel | GET | /api/songs/{song}/download-url | koel | resources/assets/js/services/downloadService.ts:48 | app/Http/Controllers/API/FetchSongDownloadUrlController.php::__invoke |  |  |
| koel/koel | GET | /download/songs | koel | resources/assets/js/services/zipDownloadService.ts:96 | app/Http/Controllers/DownloadSongController.php::__invoke |  | resources/assets/js/services/zipDownloadService.ts:239 |
| koel/koel | GET | /api/artists/{artist}/information | koel | resources/assets/js/services/encyclopediaService.ts:15 | app/Http/Controllers/API/Artist/FetchArtistInformationController.php::__invoke |  |  |
| koel/koel | GET | /api/albums/{album}/information | koel | resources/assets/js/services/encyclopediaService.ts:31 | app/Http/Controllers/API/FetchAlbumInformationController.php::__invoke |  |  |
| koel/koel | GET | /api/invitations | koel | resources/assets/js/services/invitationService.ts:6 | app/Http/Controllers/API/UserInvitationController.php::UserInvitationController.get |  |  |
| koel/koel | POST | /api/invitations/accept | koel | resources/assets/js/services/invitationService.ts:9 | app/Http/Controllers/API/UserInvitationController.php::UserInvitationController.accept |  |  |
| koel/koel | POST | /api/invitations | koel | resources/assets/js/services/invitationService.ts:15 | app/Http/Controllers/API/UserInvitationController.php::UserInvitationController.invite |  |  |
| koel/koel | DELETE | /api/invitations | koel | resources/assets/js/services/invitationService.ts:20 | app/Http/Controllers/API/UserInvitationController.php::UserInvitationController.revoke |  |  |
| koel/koel | GET | /api/browse/folders | koel | resources/assets/js/services/mediaBrowser.ts:26 | app/Http/Controllers/API/MediaBrowser/FetchSubfoldersController.php::__invoke |  |  |
| koel/koel | GET | /api/browse/songs | koel | resources/assets/js/services/mediaBrowser.ts:29 | app/Http/Controllers/API/MediaBrowser/PaginateFolderSongsController.php::__invoke |  |  |
| koel/koel | GET | /api/me/passkey-login-options | koel | resources/assets/js/services/passkeyService.ts:36 | app/Http/Controllers/API/Auth/Passkey/LoginOptionsController.php::__invoke |  |  |
| koel/koel | POST | /api/me/passkey-login | koel | resources/assets/js/services/passkeyService.ts:43 | app/Http/Controllers/API/Auth/Passkey/LoginController.php::__invoke |  |  |
| koel/koel | GET | /api/me/passkeys | koel | resources/assets/js/services/passkeyService.ts:52 | app/Http/Controllers/API/Auth/Passkey/PasskeyController.php::PasskeyController.index |  |  |
| koel/koel | GET | /api/me/passkeys/confirmation-options | koel | resources/assets/js/services/passkeyService.ts:55 | app/Http/Controllers/API/Auth/Passkey/ConfirmationOptionsController.php::__invoke |  |  |
| koel/koel | POST | /api/me/passkeys/registration-options | koel | resources/assets/js/services/passkeyService.ts:65 | app/Http/Controllers/API/Auth/Passkey/RegistrationOptionsController.php::__invoke |  |  |
| koel/koel | POST | /api/me/passkeys | koel | resources/assets/js/services/passkeyService.ts:71 | app/Http/Controllers/API/Auth/Passkey/PasskeyController.php::PasskeyController.store |  |  |
| koel/koel | DELETE | /api/me/passkeys/{passkey} | koel | resources/assets/js/services/passkeyService.ts:77 | app/Http/Controllers/API/Auth/Passkey/PasskeyController.php::PasskeyController.destroy |  |  |
| koel/koel | POST | /api/playlists/{playlist}/collaborators/invite | koel | resources/assets/js/services/playlistCollaborationService.ts:11 | app/Http/Controllers/API/PlaylistCollaboration/CreatePlaylistCollaborationTokenController.php::__invoke |  |  |
| koel/koel | POST | /api/playlists/collaborators/accept | koel | resources/assets/js/services/playlistCollaborationService.ts:16 | app/Http/Controllers/API/PlaylistCollaboration/AcceptPlaylistCollaborationInviteController.php::__invoke |  |  |
| koel/koel | GET | /api/playlists/{playlist}/collaborators | koel | resources/assets/js/services/playlistCollaborationService.ts:20 | app/Http/Controllers/API/PlaylistCollaboration/PlaylistCollaboratorController.php::PlaylistCollaboratorController.index |  |  |
| koel/koel | DELETE | /api/playlists/{playlist}/collaborators | koel | resources/assets/js/services/playlistCollaborationService.ts:24 | app/Http/Controllers/API/PlaylistCollaboration/PlaylistCollaboratorController.php::PlaylistCollaboratorController.destroy |  |  |
| koel/koel | POST | /api/licenses/activate | koel | resources/assets/js/services/plusService.ts:4 | app/Http/Controllers/API/ActivateLicenseController.php::__invoke |  |  |
| koel/koel | PUT | /api/queue/playback-status | koel | resources/assets/js/services/QueuePlaybackService.ts:41 | app/Http/Controllers/API/UpdatePlaybackStatusController.php::__invoke |  |  |
| koel/koel | GET | /api/me/listening-statistics | koel | resources/assets/js/services/statisticsService.ts:9 | app/Http/Controllers/API/FetchListeningStatisticsController.php::__invoke |  |  |
| koel/koel | GET | /api/me/library-statistics | koel | resources/assets/js/services/statisticsService.ts:12 | app/Http/Controllers/API/FetchLibraryStatisticsController.php::__invoke |  |  |
| koel/koel | POST | /api/upload | koel | resources/assets/js/services/uploadService.ts:227 | app/Http/Controllers/API/Upload/UploadSongController.php::__invoke |  | resources/assets/js/services/httpUpload.ts:21 |
| koel/koel | POST | /api/upload/presign | koel | resources/assets/js/services/uploadService.ts:234 | app/Http/Controllers/API/Upload/PresignUploadController.php::__invoke |  | resources/assets/js/services/httpUpload.ts:38 |
| koel/koel | POST | /api/upload/complete | koel | resources/assets/js/services/uploadService.ts:246 | app/Http/Controllers/API/Upload/CompletePresignedUploadController.php::__invoke |  | resources/assets/js/services/httpUpload.ts:38 |
| koel/koel | GET | /api/duplicate-uploads | koel | resources/assets/js/services/uploadService.ts:253 | app/Http/Controllers/API/Upload/FetchDuplicateUploadsController.php::__invoke |  |  |
| koel/koel | POST | /api/duplicate-uploads/{duplicateUpload} | koel | resources/assets/js/services/uploadService.ts:257 | app/Http/Controllers/API/Upload/KeepDuplicateUploadController.php::__invoke |  |  |
| koel/koel | POST | /api/duplicate-uploads | koel | resources/assets/js/services/uploadService.ts:263 | app/Http/Controllers/API/Upload/KeepAllDuplicateUploadsController.php::__invoke |  |  |
| koel/koel | DELETE | /api/duplicate-uploads/{duplicateUpload} | koel | resources/assets/js/services/uploadService.ts:269 | app/Http/Controllers/API/Upload/DiscardDuplicateUploadController.php::__invoke |  |  |
| koel/koel | DELETE | /api/duplicate-uploads | koel | resources/assets/js/services/uploadService.ts:274 | app/Http/Controllers/API/Upload/DiscardAllDuplicateUploadsController.php::__invoke |  |  |
| koel/koel | GET | /api/songs/{song}/waveform | koel | resources/assets/js/services/waveformService.ts:9 | app/Http/Controllers/API/FetchSongWaveformController.php::__invoke |  |  |
| koel/koel | GET | /api/youtube/search/song/{song} | koel | resources/assets/js/services/youTubeService.ts:14 | app/Http/Controllers/API/SearchYouTubeController.php::__invoke |  |  |
| koel/koel | POST | /api/broadcasting/auth | koel | resources/assets/js/services/socketService.ts:25 |  | sent by the Pusher library; the handler is a closure |  |
| koel/koel | POST | /api/broadcasting/auth | koel | resources/assets/js/services/broadcastSubscriber.ts:33 |  | sent by Laravel Echo, with Reverb |  |
| koel/koel | POST | /api/broadcasting/auth | koel | resources/assets/js/services/broadcastSubscriber.ts:43 |  | sent by Laravel Echo, with Pusher |  |
| koel/koel | PUT | /api/albums/{album} | koel | resources/assets/js/stores/albumStore.ts:61 | app/Http/Controllers/API/AlbumController.php::AlbumController.update |  |  |
| koel/koel | GET | /api/albums/{album}/thumbnail | koel | resources/assets/js/stores/albumStore.ts:89 | app/Http/Controllers/API/FetchAlbumThumbnailController.php::__invoke |  |  |
| koel/koel | GET | /api/albums/{album} | koel | resources/assets/js/stores/albumStore.ts:98 | app/Http/Controllers/API/AlbumController.php::AlbumController.show |  |  |
| koel/koel | GET | /api/search/albums | koel | resources/assets/js/stores/albumStore.ts:110 | app/Http/Controllers/API/AlbumSearchController.php::__invoke |  |  |
| koel/koel | GET | /api/albums | koel | resources/assets/js/stores/albumStore.ts:117 | app/Http/Controllers/API/AlbumController.php::AlbumController.index |  |  |
| koel/koel | GET | /api/artists/{artist}/albums | koel | resources/assets/js/stores/albumStore.ts:127 | app/Http/Controllers/API/Artist/ArtistAlbumController.php::ArtistAlbumController.index |  |  |
| koel/koel | POST | /api/favorites | koel | resources/assets/js/stores/albumStore.ts:134 | app/Http/Controllers/API/FavoriteController.php::FavoriteController.store |  |  |
| koel/koel | DELETE | /api/favorites | koel | resources/assets/js/stores/albumStore.ts:140 | app/Http/Controllers/API/FavoriteController.php::FavoriteController.destroy |  |  |
| koel/koel | POST | /api/favorites/toggle | koel | resources/assets/js/stores/albumStore.ts:148 | app/Http/Controllers/API/FavoriteController.php::FavoriteController.toggle |  |  |
| koel/koel | PUT | /api/albums/{album}/rating | koel | resources/assets/js/stores/albumStore.ts:161 | app/Http/Controllers/API/RateAlbumController.php::__invoke |  |  |
| koel/koel | PUT | /api/artists/{artist} | koel | resources/assets/js/stores/artistStore.ts:56 | app/Http/Controllers/API/Artist/ArtistController.php::ArtistController.update |  |  |
| koel/koel | GET | /api/artists/{artist} | koel | resources/assets/js/stores/artistStore.ts:101 | app/Http/Controllers/API/Artist/ArtistController.php::ArtistController.show |  |  |
| koel/koel | GET | /api/search/artists | koel | resources/assets/js/stores/artistStore.ts:113 | app/Http/Controllers/API/ArtistSearchController.php::__invoke |  |  |
| koel/koel | GET | /api/artists | koel | resources/assets/js/stores/artistStore.ts:120 | app/Http/Controllers/API/Artist/ArtistController.php::ArtistController.index |  |  |
| koel/koel | POST | /api/favorites | koel | resources/assets/js/stores/artistStore.ts:134 | app/Http/Controllers/API/FavoriteController.php::FavoriteController.store |  |  |
| koel/koel | DELETE | /api/favorites | koel | resources/assets/js/stores/artistStore.ts:140 | app/Http/Controllers/API/FavoriteController.php::FavoriteController.destroy |  |  |
| koel/koel | POST | /api/favorites/toggle | koel | resources/assets/js/stores/artistStore.ts:148 | app/Http/Controllers/API/FavoriteController.php::FavoriteController.toggle |  |  |
| koel/koel | PUT | /api/artists/{artist}/rating | koel | resources/assets/js/stores/artistStore.ts:161 | app/Http/Controllers/API/RateArtistController.php::__invoke |  |  |
| koel/koel | GET | /api/artists/{artist}/events | koel | resources/assets/js/stores/artistStore.ts:176 | app/Http/Controllers/API/Artist/FetchArtistEventsController.php::__invoke |  |  |
| koel/koel | GET | /api/data | koel | resources/assets/js/stores/commonStore.ts:64 | app/Http/Controllers/API/FetchInitialDataController.php::__invoke |  |  |
| koel/koel | POST | /api/embeds/resolve | koel | resources/assets/js/stores/embedService.ts:7 | app/Http/Controllers/API/Embed/EmbedController.php::EmbedController.resolveForEmbeddable |  |  |
| koel/koel | POST | /api/embeds/resolve | koel | resources/assets/js/stores/embedService.ts:16 | app/Http/Controllers/API/Embed/EmbedController.php::EmbedController.resolveForEmbeddable |  |  |
| koel/koel | POST | /api/embed-options | koel | resources/assets/js/stores/embedService.ts:23 | app/Http/Controllers/API/Embed/EmbedOptionsController.php::EmbedOptionsController.encrypt |  |  |
| koel/koel | GET | /api/embeds/{embed}/{options} | koel | resources/assets/js/stores/embedService.ts:31 | app/Http/Controllers/API/Embed/EmbedController.php::EmbedController.getPayload |  |  |
| koel/koel | POST | /api/me/equalizer-presets | koel | resources/assets/js/stores/equalizerStore.ts:62 | app/Http/Controllers/API/EqualizerPresetController.php::EqualizerPresetController.store |  |  |
| koel/koel | DELETE | /api/me/equalizer-presets/{id} | koel | resources/assets/js/stores/equalizerStore.ts:69 | app/Http/Controllers/API/EqualizerPresetController.php::EqualizerPresetController.destroy |  |  |
| koel/koel | GET | /api/genres | koel | resources/assets/js/stores/genreStore.ts:4 | app/Http/Controllers/API/GenreController.php::GenreController.index |  |  |
| koel/koel | GET | /api/genres/{genre} | koel | resources/assets/js/stores/genreStore.ts:5 | app/Http/Controllers/API/GenreController.php::GenreController.show |  |  |
| koel/koel | GET | /api/overview | koel | resources/assets/js/stores/overviewStore.ts:24 | app/Http/Controllers/API/FetchOverviewController.php::__invoke |  |  |
| koel/koel | GET | /api/queue/fetch | koel | resources/assets/js/stores/overviewStore.ts:58 | app/Http/Controllers/API/FetchSongsForQueueController.php::__invoke |  |  |
| koel/koel | GET | /api/albums/random | koel | resources/assets/js/stores/overviewStore.ts:66 | app/Http/Controllers/API/FetchRandomAlbumsController.php::__invoke |  |  |
| koel/koel | GET | /api/artists/random | koel | resources/assets/js/stores/overviewStore.ts:74 | app/Http/Controllers/API/FetchRandomArtistsController.php::__invoke |  |  |
| koel/koel | GET | /api/songs/{song} | koel | resources/assets/js/stores/playableStore.ts:176 | app/Http/Controllers/API/SongController.php::SongController.show |  |  |
| koel/koel | POST | /api/interaction/play | koel | resources/assets/js/stores/playableStore.ts:194 | app/Http/Controllers/API/RegisterPlayController.php::__invoke |  |  |
| koel/koel | POST | /api/songs/{song}/scrobble | koel | resources/assets/js/stores/playableStore.ts:210 | app/Http/Controllers/API/ScrobbleController.php::__invoke |  |  |
| koel/koel | PUT | /api/songs | koel | resources/assets/js/stores/playableStore.ts:220 | app/Http/Controllers/API/SongController.php::SongController.update |  |  |
| koel/koel | GET | /play/{songId}/{transcode?}/{bitRate?} | koel | resources/assets/js/stores/playableStore.ts:240 | app/Http/Controllers/PlayController.php::__invoke | the unsigned address; the signed one comes from play-url |  |
| koel/koel | GET | /api/songs/{song}/play-url | koel | resources/assets/js/stores/playableStore.ts:247 | app/Http/Controllers/API/FetchSongPlayUrlController.php::__invoke |  |  |
| koel/koel | GET | /api/albums/{album}/songs | koel | resources/assets/js/stores/playableStore.ts:272 | app/Http/Controllers/API/AlbumSongController.php::AlbumSongController.index |  |  |
| koel/koel | GET | /api/artists/{artist}/songs | koel | resources/assets/js/stores/playableStore.ts:291 | app/Http/Controllers/API/Artist/ArtistSongController.php::ArtistSongController.index |  |  |
| koel/koel | GET | /api/playlists/{playlist}/songs | koel | resources/assets/js/stores/playableStore.ts:309 | app/Http/Controllers/API/PlaylistSongController.php::PlaylistSongController.index |  |  |
| koel/koel | GET | /api/podcasts/{podcast}/episodes | koel | resources/assets/js/stores/playableStore.ts:335 | app/Http/Controllers/API/Podcast/PodcastEpisodeController.php::PodcastEpisodeController.index |  |  |
| koel/koel | GET | /api/genres/{genre?}/songs | koel | resources/assets/js/stores/playableStore.ts:346 | app/Http/Controllers/API/PaginateSongsByGenreController.php::__invoke |  |  |
| koel/koel | GET | /api/genres/{genre?}/songs/queue | koel | resources/assets/js/stores/playableStore.ts:364 | app/Http/Controllers/API/FetchSongsToQueueByGenreController.php::__invoke |  |  |
| koel/koel | GET | /api/songs | koel | resources/assets/js/stores/playableStore.ts:371 | app/Http/Controllers/API/SongController.php::SongController.index |  |  |
| koel/koel | DELETE | /api/songs | koel | resources/assets/js/stores/playableStore.ts:395 | app/Http/Controllers/API/SongController.php::SongController.destroy |  |  |
| koel/koel | PUT | /api/songs/publicize | koel | resources/assets/js/stores/playableStore.ts:403 | app/Http/Controllers/API/PublicizeSongsController.php::__invoke |  |  |
| koel/koel | PUT | /api/songs/privatize | koel | resources/assets/js/stores/playableStore.ts:415 | app/Http/Controllers/API/PrivatizeSongsController.php::__invoke |  |  |
| koel/koel | POST | /api/songs/by-folders | koel | resources/assets/js/stores/playableStore.ts:441 | app/Http/Controllers/API/MediaBrowser/FetchRecursiveFolderSongsController.php::__invoke |  |  |
| koel/koel | GET | /api/songs/in-folder | koel | resources/assets/js/stores/playableStore.ts:452 | app/Http/Controllers/API/MediaBrowser/FetchFolderSongsController.php::__invoke |  |  |
| koel/koel | GET | /api/songs/favorite | koel | resources/assets/js/stores/playableStore.ts:456 | app/Http/Controllers/API/FetchFavoriteSongsController.php::__invoke |  |  |
| koel/koel | POST | /api/favorites/toggle | koel | resources/assets/js/stores/playableStore.ts:465 | app/Http/Controllers/API/FavoriteController.php::FavoriteController.toggle |  |  |
| koel/koel | PUT | /api/songs/{song}/rating | koel | resources/assets/js/stores/playableStore.ts:482 | app/Http/Controllers/API/RateSongController.php::__invoke |  |  |
| koel/koel | POST | /api/favorites | koel | resources/assets/js/stores/playableStore.ts:494 | app/Http/Controllers/API/FavoriteController.php::FavoriteController.store |  |  |
| koel/koel | DELETE | /api/favorites | koel | resources/assets/js/stores/playableStore.ts:506 | app/Http/Controllers/API/FavoriteController.php::FavoriteController.destroy |  |  |
| koel/koel | POST | /api/favorites/move | koel | resources/assets/js/stores/playableStore.ts:524 | app/Http/Controllers/API/MoveFavoriteSongsController.php::__invoke |  |  |
| koel/koel | GET | /api/playlist-folders | koel | resources/assets/js/stores/playlistFolderStore.ts:19 | app/Http/Controllers/API/PlaylistFolderController.php::PlaylistFolderController.index |  |  |
| koel/koel | POST | /api/playlist-folders | koel | resources/assets/js/stores/playlistFolderStore.ts:79 | app/Http/Controllers/API/PlaylistFolderController.php::PlaylistFolderController.store |  |  |
| koel/koel | DELETE | /api/playlist-folders/{playlist_folder} | koel | resources/assets/js/stores/playlistFolderStore.ts:91 | app/Http/Controllers/API/PlaylistFolderController.php::PlaylistFolderController.destroy |  |  |
| koel/koel | PUT | /api/playlist-folders/{playlist_folder} | koel | resources/assets/js/stores/playlistFolderStore.ts:103 | app/Http/Controllers/API/PlaylistFolderController.php::PlaylistFolderController.update |  |  |
| koel/koel | PATCH | /api/playlist-folders/{playlist_folder} | koel | resources/assets/js/stores/playlistFolderStore.ts:108 | app/Http/Controllers/API/PlaylistFolderController.php::PlaylistFolderController.update |  |  |
| koel/koel | POST | /api/playlist-folders/{playlist_folder}/playlists | koel | resources/assets/js/stores/playlistFolderStore.ts:140 | app/Http/Controllers/API/PlaylistFolderPlaylistController.php::PlaylistFolderPlaylistController.store |  |  |
| koel/koel | DELETE | /api/playlist-folders/{playlistFolder}/playlists | koel | resources/assets/js/stores/playlistFolderStore.ts:142 | app/Http/Controllers/API/PlaylistFolderPlaylistController.php::PlaylistFolderPlaylistController.destroy |  |  |
| koel/koel | POST | /api/playlists | koel | resources/assets/js/stores/playlistStore.ts:96 | app/Http/Controllers/API/PlaylistController.php::PlaylistController.store |  |  |
| koel/koel | DELETE | /api/playlists/{playlist} | koel | resources/assets/js/stores/playlistStore.ts:113 | app/Http/Controllers/API/PlaylistController.php::PlaylistController.destroy |  |  |
| koel/koel | POST | /api/playlists/{playlist}/songs | koel | resources/assets/js/stores/playlistStore.ts:122 | app/Http/Controllers/API/PlaylistSongController.php::PlaylistSongController.store |  |  |
| koel/koel | DELETE | /api/playlists/{playlist}/songs | koel | resources/assets/js/stores/playlistStore.ts:137 | app/Http/Controllers/API/PlaylistSongController.php::PlaylistSongController.destroy |  |  |
| koel/koel | PUT | /api/playlists/{playlist} | koel | resources/assets/js/stores/playlistStore.ts:148 | app/Http/Controllers/API/PlaylistController.php::PlaylistController.update |  |  |
| koel/koel | POST | /api/playlists/{playlist}/songs/move | koel | resources/assets/js/stores/playlistStore.ts:215 | app/Http/Controllers/API/MovePlaylistSongsController.php::__invoke |  |  |
| koel/koel | POST | /api/podcasts | koel | resources/assets/js/stores/podcastStore.ts:19 | app/Http/Controllers/API/Podcast/PodcastController.php::PodcastController.store |  |  |
| koel/koel | GET | /api/podcasts | koel | resources/assets/js/stores/podcastStore.ts:26 | app/Http/Controllers/API/Podcast/PodcastController.php::PodcastController.index |  |  |
| koel/koel | GET | /api/podcasts/{podcast} | koel | resources/assets/js/stores/podcastStore.ts:31 | app/Http/Controllers/API/Podcast/PodcastController.php::PodcastController.show |  |  |
| koel/koel | DELETE | /api/podcasts/{podcast}/subscriptions | koel | resources/assets/js/stores/podcastStore.ts:36 | app/Http/Controllers/API/Podcast/UnsubscribeFromPodcastController.php::__invoke |  |  |
| koel/koel | POST | /api/favorites/toggle | koel | resources/assets/js/stores/podcastStore.ts:49 | app/Http/Controllers/API/FavoriteController.php::FavoriteController.toggle |  |  |
| koel/koel | PUT | /api/podcasts/{podcast}/rating | koel | resources/assets/js/stores/podcastStore.ts:62 | app/Http/Controllers/API/RatePodcastController.php::__invoke |  |  |
| koel/koel | PATCH | /api/me/preferences | koel | resources/assets/js/stores/preferenceStore.ts:120 | app/Http/Controllers/API/UpdateUserPreferenceController.php::__invoke |  |  |
| koel/koel | PUT | /api/queue/state | koel | resources/assets/js/stores/queueStore.ts:9 | app/Http/Controllers/API/QueueStateController.php::QueueStateController.update |  |  |
| koel/koel | GET | /api/queue/fetch | koel | resources/assets/js/stores/queueStore.ts:185 | app/Http/Controllers/API/FetchSongsForQueueController.php::__invoke |  |  |
| koel/koel | GET | /api/queue/fetch | koel | resources/assets/js/stores/queueStore.ts:190 | app/Http/Controllers/API/FetchSongsForQueueController.php::__invoke |  |  |
| koel/koel | GET | /api/radio/stations/{radioStation}/stream-url | koel | resources/assets/js/stores/radioStationStore.ts:56 | app/Http/Controllers/API/FetchRadioStationStreamUrlController.php::__invoke |  |  |
| koel/koel | POST | /api/radio/stations | koel | resources/assets/js/stores/radioStationStore.ts:65 | app/Http/Controllers/API/RadioStationController.php::RadioStationController.store |  |  |
| koel/koel | GET | /api/radio/stations | koel | resources/assets/js/stores/radioStationStore.ts:69 | app/Http/Controllers/API/RadioStationController.php::RadioStationController.index |  |  |
| koel/koel | PUT | /api/radio/stations/{station} | koel | resources/assets/js/stores/radioStationStore.ts:73 | app/Http/Controllers/API/RadioStationController.php::RadioStationController.update |  |  |
| koel/koel | DELETE | /api/radio/stations/{station} | koel | resources/assets/js/stores/radioStationStore.ts:77 | app/Http/Controllers/API/RadioStationController.php::RadioStationController.destroy |  |  |
| koel/koel | GET | /api/radio/stations/{radioStation}/now-playing | koel | resources/assets/js/stores/radioStationStore.ts:83 | app/Http/Controllers/API/RadioStationNowPlayingController.php::__invoke |  |  |
| koel/koel | POST | /api/favorites | koel | resources/assets/js/stores/radioStationStore.ts:108 | app/Http/Controllers/API/FavoriteController.php::FavoriteController.store |  |  |
| koel/koel | DELETE | /api/favorites | koel | resources/assets/js/stores/radioStationStore.ts:114 | app/Http/Controllers/API/FavoriteController.php::FavoriteController.destroy |  |  |
| koel/koel | POST | /api/favorites/toggle | koel | resources/assets/js/stores/radioStationStore.ts:120 | app/Http/Controllers/API/FavoriteController.php::FavoriteController.toggle |  |  |
| koel/koel | GET | /api/songs/recently-played | koel | resources/assets/js/stores/recentlyPlayedStore.ts:22 | app/Http/Controllers/API/FetchRecentlyPlayedSongController.php::__invoke |  |  |
| koel/koel | GET | /api/search | koel | resources/assets/js/stores/searchStore.ts:41 | app/Http/Controllers/API/ExcerptSearchController.php::__invoke |  |  |
| koel/koel | GET | /api/search/songs | koel | resources/assets/js/stores/searchStore.ts:56 | app/Http/Controllers/API/SongSearchController.php::__invoke |  |  |
| koel/koel | PUT | /api/settings/media-path | koel | resources/assets/js/stores/settingStore.ts:16 | app/Http/Controllers/API/Settings/UpdateMediaPathController.php::__invoke |  |  |
| koel/koel | PUT | /api/settings/branding | koel | resources/assets/js/stores/settingStore.ts:24 | app/Http/Controllers/API/Settings/UpdateBrandingController.php::__invoke |  |  |
| koel/koel | PUT | /api/settings/ai | koel | resources/assets/js/stores/settingStore.ts:28 | app/Http/Controllers/API/Settings/UpdateAiSettingsController.php::__invoke |  |  |
| koel/koel | POST | /api/themes | koel | resources/assets/js/stores/themeStore.ts:118 | app/Http/Controllers/API/ThemeController.php::ThemeController.store |  |  |
| koel/koel | GET | /api/themes | koel | resources/assets/js/stores/themeStore.ts:126 | app/Http/Controllers/API/ThemeController.php::ThemeController.index |  |  |
| koel/koel | DELETE | /api/themes/{theme} | koel | resources/assets/js/stores/themeStore.ts:137 | app/Http/Controllers/API/ThemeController.php::ThemeController.destroy |  |  |
| koel/koel | GET | /api/users | koel | resources/assets/js/stores/userStore.ts:30 | app/Http/Controllers/API/UserController.php::UserController.index |  |  |
| koel/koel | POST | /api/users | koel | resources/assets/js/stores/userStore.ts:38 | app/Http/Controllers/API/UserController.php::UserController.store |  |  |
| koel/koel | PUT | /api/users/{user} | koel | resources/assets/js/stores/userStore.ts:48 | app/Http/Controllers/API/UserController.php::UserController.update |  |  |
| koel/koel | DELETE | /api/users/{user} | koel | resources/assets/js/stores/userStore.ts:52 | app/Http/Controllers/API/UserController.php::UserController.destroy |  |  |
| koel/koel | POST | /api/me/subsonic-api-key/regenerate | koel | resources/assets/js/stores/userStore.ts:81 | app/Http/Controllers/API/Me/RegenerateSubsonicApiKeyController.php::__invoke |  |  |
| koel/koel | GET | /auth/google/redirect | koel | resources/assets/js/components/auth/sso/GoogleLoginButton.vue:21 |  | opened in a popup; the handler is a closure |  |
| koel/koel | GET | /auth/oidc/redirect | koel | resources/assets/js/components/auth/sso/OpenIDLoginButton.vue:56 |  | opened in a popup; the handler is a closure |  |
| koel/koel | GET | /itunes/song/{album} | koel | resources/assets/js/components/album/AlbumTrackListItem.vue:42 | app/Http/Controllers/ViewSongOnITunesController.php::__invoke |  |  |
| koel/koel | GET | /embeds/{embed}/stream/{song}/{options} | koel | resources/assets/js/components/embed/widget/audio-player/EmbedAudioPlayer.vue:74 | app/Http/Controllers/StreamEmbedController.php::__invoke | the address comes signed in the payload |  |
| koel/koel | GET | /api/ping | koel/koel | app/Console/Commands/DoctorCommand.php:268 |  | the handler is a closure |  |
| koel/koel | GET | /dropbox/authorize/{key} | koel/koel | app/Console/Commands/Storage/SetupDropboxStorageCommand.php:42 | app/Http/Controllers/AuthorizeDropboxController.php::__invoke | printed for a person to open |  |

## 11. Calls to external services

| method | path | to | what | caller |
| --- | --- | --- | --- | --- |
| GET | / | lastfm | artist information | app/Services/Integrations/LastfmService.php:61 |
| GET | / | lastfm | album information | app/Services/Integrations/LastfmService.php:78 |
| POST | / | lastfm | scrobble | app/Services/Integrations/LastfmService.php:87 |
| POST | / | lastfm | love or unlove a track | app/Services/Integrations/LastfmService.php:92 |
| POST | / | lastfm | love or unlove several tracks in a pool | app/Services/Integrations/LastfmService.php:106 |
| POST | / | lastfm | now playing | app/Services/Integrations/LastfmService.php:111 |
| GET | / | lastfm | session key | app/Services/Integrations/LastfmService.php:121 |
|  |  | lastfm | authorization page opened in the browser | app/Services/Integrations/LastfmService.php:135 |
| GET | / | lastfm | check of the configuration | app/Console/Commands/DoctorCommand.php:172 |
| POST | /1/submit-listens | listenbrainz | a listen | app/Services/Integrations/ListenBrainzService.php:27 |
| POST | /1/submit-listens | listenbrainz | now playing | app/Services/Integrations/ListenBrainzService.php:34 |
| GET | /1/validate-token | listenbrainz | check of the user's token | app/Services/Integrations/ListenBrainzService.php:48 |
| GET | /artist | musicbrainz | identifier of an artist | app/Pipelines/Encyclopedia/GetMbidForArtist.php:26 |
| GET | /release | musicbrainz | identifiers of an album | app/Pipelines/Encyclopedia/GetReleaseAndReleaseGroupMbidsForAlbum.php:29 |
| GET | /release/{mbid} | musicbrainz | tracks | app/Pipelines/Encyclopedia/GetAlbumTracksUsingMbid.php:32 |
| GET | /release/{mbid} | musicbrainz | year | app/Pipelines/Encyclopedia/GetAlbumYearUsingReleaseMbid.php:28 |
| GET | /release/{mbid} | musicbrainz | release group | app/Pipelines/Encyclopedia/GetReleaseGroupMbidUsingReleaseMbid.php:27 |
| GET | /release-group/{mbid} | musicbrainz | link to Wikidata | app/Pipelines/Encyclopedia/GetAlbumWikidataIdUsingReleaseGroupMbid.php:30 |
| GET | /artist/{mbid} | musicbrainz | link to Wikidata | app/Pipelines/Encyclopedia/GetArtistWikidataIdUsingMbid.php:30 |
| GET | /release/{mbid} or /release-group/{mbid} | Cover Art Archive | front cover | app/Services/Integrations/CoverArtArchiveService.php:47 |
| GET | Special:EntityData/{entityId} | Wikidata | page title | app/Pipelines/Encyclopedia/GetWikipediaPageTitleUsingWikidataId.php:27 |
| GET | Special:EntityData/{entityId} | Wikidata | image of an artist | app/Pipelines/Encyclopedia/GetArtistImageUsingWikidataId.php:32 |
| GET | page/summary/{pageTitle} | wikipedia | summary | app/Pipelines/Encyclopedia/GetWikipediaPageSummaryUsingPageTitle.php:29 |
| GET |  | Wikimedia Commons | download of an image; also covers of the other sources | app/Services/Image/ImageWriter.php:164 |
|  |  | spotify | client credentials token | app/Http/Integrations/Spotify/SpotifyClient.php:34 |
|  |  | spotify | search of an artist image | app/Services/Integrations/SpotifyService.php:31 |
|  |  | spotify | search of an album cover | app/Services/Integrations/SpotifyService.php:46 |
| GET | /search | Apple iTunes Search | store page of a track | app/Services/Integrations/ITunesService.php:32 |
| GET | /lookup | Apple iTunes Search | feed of an Apple podcast | app/Services/Integrations/ITunesService.php:51 |
| GET | /search | youtube | videos related to a song | app/Services/Integrations/YouTubeService.php:35 |
| GET | /search | youtube | check of the configuration | app/Console/Commands/DoctorCommand.php:192 |
| GET | /events.json | ticketmaster | events | app/Services/Integrations/TicketmasterService.php:65 |
| GET | /attractions.json | ticketmaster | artist | app/Services/Integrations/TicketmasterService.php:80 |
| GET | lite/{ip} | ipinfo | country of an address | app/Services/Geolocation/IPinfoService.php:30 |
| POST | /licenses/activate | lemonsqueezy | activation | app/Services/License/LicenseService.php:40 |
| POST | /licenses/deactivate | lemonsqueezy | deactivation | app/Services/License/LicenseService.php:61 |
| POST | /licenses/validate | lemonsqueezy | validation | app/Services/License/LicenseService.php:104 |
| GET |  | lemonsqueezy | script of the embedded checkout | resources/assets/js/composables/useKoelPlus.ts:16 |
| GET | /repos/koel/koel/tags | github | latest version | app/Services/ApplicationInformationService.php:22 |
| POST | /oauth2/token | dropbox | refresh of the access token | app/Services/SongStorages/DropboxStorage.php:36 |
|  |  | dropbox | upload through the filesystem driver | app/Services/SongStorages/DropboxStorage.php:78 |
| POST | /oauth2/token | dropbox | exchange of the access code | app/Console/Commands/Storage/SetupDropboxStorageCommand.php:48 |
|  |  | aws.s3 | upload through the filesystem driver | app/Services/SongStorages/S3CompatibleStorage.php:94 |
|  |  | aws.s3 | move of a finished upload | app/Services/SongStorages/S3CompatibleStorage.php:57 |
| PUT |  | aws.s3 | upload from the browser to a presigned address | resources/assets/js/services/uploadService.ts:242 |
|  |  | aws.s3 | artwork, when the images disk is S3 | app/Services/Image/ImageStorage.php:118 |
|  |  | SFTP server | upload through the filesystem driver | app/Services/SongStorages/RemoteDiskStorage.php:53 |
|  |  | WebDAV server | upload through the filesystem driver | app/Services/SongStorages/WebDAVStorage.php:19 |
| GET |  | Podcast feeds | feed | app/Services/Podcast/PodcastService.php:350 |
| HEAD |  | Podcast feeds | last change of a feed | app/Services/Podcast/PodcastService.php:278 |
| OPTIONS |  | Podcast feeds | whether the browser may stream the episode; HEAD on a second try | app/Services/Podcast/PodcastService.php:308 |
| GET |  | Podcast feeds | download of an episode | app/Values/Podcast/EpisodePlayable.php:42 |
| GET |  | Radio streams | stream with ICY metadata | app/Services/Radio/RadioStreamConnector.php:63 |
| GET | .well-known/openid-configuration | OpenID Connect provider | discovery | app/Socialite/OpenIDConnect/Provider.php:44 |
| GET |  | OpenID Connect provider | user info | app/Socialite/OpenIDConnect/Provider.php:67 |
|  |  | google.oauth | token and user, through Socialite | app/Http/Controllers/SSO/GoogleCallbackController.php:17 |
|  |  | openai | prompt to the provider of the settings: OpenAI, Anthropic, Gemini, DeepSeek, Groq, Mistral, OpenRouter or xAI | app/Http/Controllers/API/AiController.php:62 |
|  |  | SMTP server | invitation | app/Services/UserInvitationService.php:68 |
|  |  | SMTP server | confirmation of a new address | app/Services/EmailChangeService.php:57 |
|  |  | SMTP server | security notices | app/Services/SecurityNoticeService.php:37 |
|  |  | SMTP server | reset link | app/Services/Auth/AuthenticationService.php:108 |
|  |  | pusher | app.updated event, or Reverb | app/Console/Commands/AnnounceUpdateCommand.php:30 |
|  |  | pusher | song.uploaded event, or Reverb | app/Jobs/HandleSongUploadJob.php:30 |
|  |  | pusher | WebSocket of the browser, or Reverb | resources/assets/js/services/socketService.ts:23 |
|  |  | sentry | unhandled exceptions, when a DSN is set | bootstrap/app.php:87 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| database/users | table | database/migrations/2014_10_12_000000_create_users_table.php:11, app/Models/User.php | entità | app/Services/UserService.php::createUser, app/Services/UserService.php::createOrUpdateUserFromSso, app/Services/UserInvitationService.php::inviteOne, app/Services/UserInvitationService.php::accept, app/Repositories/UserRepository.php::getOrCreateFirstAdmin, app/Services/Integrations/LastfmService.php::setUserSessionKey, app/Services/Integrations/ListenBrainzService.php::setUserToken, app/Services/Auth/TwoFactorAuthenticator.php::confirm | app/Services/Auth/AuthenticationService.php::authenticate, app/Repositories/UserRepository.php::getAllInOrganization |
| database/organizations | table | database/migrations/2025_06_16_141017_create_organizations_table.php:16, app/Models/Organization.php | entità | app/Models/Organization.php | app/Repositories/UserRepository.php::getOrCreateFirstAdmin, app/Http/Controllers/API/AiController.php |
| database/personal_access_tokens | table | database/migrations/2019_12_14_000001_create_personal_access_tokens_table.php:11, app/Models/PersonalAccessToken.php | entità | app/Services/Auth/TokenManager.php::createToken, app/Services/Auth/TokenManager.php::deleteTokenByPlainTextToken, app/Services/Auth/TokenManager.php::destroyOtherSessions | app/Services/Auth/TokenManager.php::getUserFromPlainTextToken |
| database/passkeys | table | database/migrations/2026_10_08_203918_create_passkeys_table.php:10, app/Models/Passkey.php | entità | app/Services/Auth/PasskeyService.php::registerPasskey, app/Services/Auth/PasskeyService.php::deletePasskey | app/Services/Auth/PasskeyService.php::verifyLogin |
| database/songs | table (songs and podcast episodes) | database/migrations/2015_11_23_074713_create_songs_table.php:11, app/Models/Song.php | entità | app/Services/SongService.php::createOrUpdateSongFromScan, app/Services/SongService.php::updateSong, app/Services/SongService.php::deleteSongsAndQueueFileRemoval, app/Services/SongStorages/S3LambdaStorage.php::createSongEntry, app/Services/Podcast/PodcastService.php::synchronizeEpisodes, app/Services/LibraryManager.php::deleteLocalSongsMissingFromScan | app/Http/Controllers/API/SongController.php::index, app/Http/Controllers/PlayController.php, app/Http/Controllers/API/FetchOverviewController.php, app/Repositories/SongRepository.php::search |
| database/albums | table | database/migrations/2015_11_23_074709_create_albums_table.php:11, app/Models/Album.php | entità | app/Services/SongService.php::resolveAlbum, app/Services/Integrations/EncyclopediaService.php::fetchAndStoreAlbumCover, app/Services/LibraryManager.php::prune | app/Http/Controllers/API/AlbumController.php::index, app/Repositories/AlbumRepository.php::search |
| database/artists | table | database/migrations/2015_11_23_074600_create_artists_table.php:11, app/Models/Artist.php | entità | app/Services/SongService.php::resolveArtist, app/Services/Integrations/EncyclopediaService.php::fetchAndStoreArtistImage, app/Services/LibraryManager.php::prune | app/Http/Controllers/API/Artist/ArtistController.php::index, app/Repositories/ArtistRepository.php::search |
| database/genres | table, with genre_song | database/migrations/2025_06_25_103531_add_genres_table.php:12, app/Models/Genre.php | entità | app/Services/SongService.php::createOrUpdateSongFromScan | app/Http/Controllers/API/GenreController.php::index |
| database/folders | table | database/migrations/2025_05_17_131024_add_folders_table.php:15, app/Models/Folder.php | entità | app/Services/MediaBrowser.php::maybeCreateFolderStructureForSong | app/Repositories/FolderRepository.php::getSubfolders |
| database/playlists | table, with playlist_song and playlist_collaborators | database/migrations/2015_11_23_074723_create_playlists_table.php:11, app/Models/Playlist.php | entità | app/Services/Playlist/PlaylistService.php::createPlaylist, app/Services/Playlist/PlaylistService.php::updatePlaylist, app/Services/Playlist/PlaylistService.php::addPlayablesToPlaylist, app/Services/Playlist/PlaylistService.php::deletePlaylist, app/Services/Playlist/PlaylistCollaborationService.php::acceptUsingToken | app/Repositories/PlaylistRepository.php::getAllAccessibleByUser |
| database/playlist_folders | table, with playlist_playlist_folder | database/migrations/2022_08_10_075423_support_playlist_folders.php:11, app/Models/PlaylistFolder.php | entità | app/Services/Playlist/PlaylistFolderService.php | app/Http/Controllers/API/PlaylistFolderController.php::index |
| database/playlist_collaboration_tokens | table | database/migrations/2024_01_17_104332_create_playlist_collaboration_tokens_table.php:11, app/Models/PlaylistCollaborationToken.php | entità | app/Services/Playlist/PlaylistCollaborationService.php::createToken | app/Services/Playlist/PlaylistCollaborationService.php::acceptUsingToken |
| database/podcasts | table, with podcast_user | database/migrations/2024_05_08_094243_create_podcast_related_tables.php:11, app/Models/Podcast.php | entità | app/Services/Podcast/PodcastService.php::addPodcast, app/Services/Podcast/PodcastService.php::refreshPodcast, app/Services/Podcast/PodcastService.php::updateEpisodeProgress, app/Services/Podcast/PodcastService.php::deletePodcast | app/Repositories/PodcastRepository.php::getAllSubscribedByUser |
| database/radio_stations | table | database/migrations/2025_08_08_085019_support_radio_stations.php:10, app/Models/RadioStation.php | entità | app/Services/RadioService.php::createRadioStation, app/Services/RadioService.php::updateRadioStation, app/Services/RadioService.php::deleteRadioStation | app/Repositories/RadioStationRepository.php::getAllForUser |
| database/favorites | table | database/migrations/2025_07_18_105237_favorites.php:16, app/Models/Favorite.php | entità | app/Services/FavoriteService.php::toggleFavorite, app/Services/FavoriteService.php::batchFavorite, app/Services/FavoriteService.php::batchUndoFavorite, app/Services/FavoriteService.php::moveFavorites | app/Http/Controllers/API/FetchFavoriteSongsController.php |
| database/ratings | table | database/migrations/2026_05_28_164312_create_ratings_table.php:10, app/Models/Rating.php | entità | app/Services/RatingService.php::setRating | app/Models/Concerns/MorphsToRatings.php |
| database/interactions | table | database/migrations/2015_11_23_074733_create_interactions_table.php:11, app/Models/Interaction.php | entità | app/Services/InteractionService.php::increasePlayCount | app/Http/Controllers/API/FetchRecentlyPlayedSongController.php |
| database/plays | table | database/migrations/2026_10_09_152143_create_plays_table.php:10, app/Models/Play.php | entità | app/Services/InteractionService.php::increasePlayCount | app/Repositories/PlayRepository.php::getSummary |
| database/queue_states | table | database/migrations/2023_12_28_223335_create_queue_states_table.php:11, app/Models/QueueState.php | entità | app/Services/QueueService.php::updateQueueState, app/Services/QueueService.php::updatePlaybackStatus, app/Services/QueueService.php::savePlayQueue | app/Services/QueueService.php::getQueueState |
| database/embeds | table | database/migrations/2025_09_12_133454_add_embeds_table.php:11, app/Models/Embed.php | entità | app/Services/Embed/EmbedService.php::resolveEmbed | app/Http/Controllers/API/Embed/EmbedController.php::getPayload |
| database/themes | table | database/migrations/2025_10_17_125814_add_themes_table.php:11, app/Models/Theme.php | entità | app/Services/ThemeService.php::createTheme, app/Services/ThemeService.php::deleteTheme | app/Repositories/ThemeRepository.php::getAllByUser |
| database/transcodes | table | database/migrations/2025_06_07_160704_add_transcodes_table.php:11, app/Models/Transcode.php | entità | app/Services/Transcoding/TranscodingStrategy.php::createOrUpdateTranscode | app/Services/Transcoding/TranscodingStrategy.php::findTranscode |
| database/song_analyses | table | database/migrations/2026_10_02_065658_create_song_analyses_table.php:10, app/Models/SongAnalysis.php | entità | app/Services/AudioAnalysis/AudioAnalyzer.php::analyzeSong | app/Http/Controllers/API/FetchSongWaveformController.php |
| database/duplicate_uploads | table | database/migrations/2026_03_18_171005_create_duplicate_uploads_table.php:10, app/Models/DuplicateUpload.php | entità | app/Services/Upload/DuplicateUploadService.php::detectDuplicate, app/Services/Upload/DuplicateUploadService.php::keepOne, app/Services/Upload/DuplicateUploadService.php::discard | app/Repositories/DuplicateUploadRepository.php::getAllForUser, app/Repositories/DuplicateUploadRepository.php::getStaleUploads |
| database/scanned_files | table, cleared after a scan | database/migrations/2026_10_14_231331_create_scanned_files_table.php:14, app/Models/ScannedFile.php | entità | app/Services/Scanners/ScannedFileService.php | app/Repositories/ScannedFileRepository.php::lazyGetByScanId, app/Listeners/WriteScanLog.php |
| database/licenses | table | database/migrations/2024_01_05_102651_add_license_support.php:11, app/Models/License.php | entità | app/Services/License/LicenseService.php::updateOrCreateLicenseFromApiResponseBody, app/Services/License/LicenseService.php::deleteLicense | app/Services/License/LicenseService.php::resolveStatus |
| database/settings | table | database/migrations/2015_11_25_033351_create_settings_table.php:10, app/Models/Setting.php | entità | app/Services/SettingService.php::updateMediaPath, app/Services/SettingService.php::updateAiSettings, app/Services/SettingService.php::updateBranding, database/seeders/SettingTableSeeder.php | app/Services/SettingService.php::getAiSettings, app/Services/SettingService.php::getBranding, app/Repositories/SettingRepository.php::getInstallWideAsKeyValueArray |
| database/audits | table | config/audit.php:172, app/Models/Audit.php | entità | app/Models/Album.php, app/Models/Artist.php, app/Models/Song.php, app/Models/Playlist.php | app/Models/Audit.php::prunable |
| database/agent_conversations | table, with agent_conversation_messages | database/migrations/2026_01_11_000001_create_agent_conversations_table.php:13 | entità | app/Http/Controllers/API/AiController.php | app/Http/Controllers/API/AiController.php |
| database/encyclopedia_cache | cache table | config/cache.php:45 | entità | app/Services/Integrations/LastfmService.php::getAlbumInformation, app/Services/Integrations/LastfmService.php::getArtistInformation | app/Services/Integrations/LastfmService.php::getAlbumInformation, app/Services/Integrations/LastfmService.php::getArtistInformation |
| database/password_resets | table | database/migrations/2014_10_12_100000_create_password_resets_table.php:11 | entità | app/Services/Auth/AuthenticationService.php::trySendResetPasswordLink | app/Services/Auth/AuthenticationService.php::tryResetPasswordUsingBroker |
| database/jobs | queue table, with failed_jobs | database/migrations/2025_07_02_085134_create_jobs_table.php:11, config/queue.php:38 | coda | app/Services/Dispatcher.php::dispatch | app/Jobs/QueuedJob.php |
| media folder | folder of the setting media_path | app/Services/SongStorages/LocalStorage.php:38 | filesystem | app/Services/SongStorages/LocalStorage.php::storeUploadedFile, app/Services/SongStorages/LocalStorage.php::delete | app/Services/Scanners/FileScanner.php::scan, app/Services/Streamer/Adapters/PhpStreamerAdapter.php::stream |
| artifacts folder | transcodes, episodes, temporary files | config/koel.php:12 | filesystem | app/Services/Transcoding/LocalTranscodingStrategy.php::findOrCreateTranscodeLocation, app/Values/Podcast/EpisodePlayable.php::createForEpisode, app/Http/Controllers/API/Upload/UploadSongController.php, app/Console/Commands/CleanUpTempFilesCommand.php::handle | app/Services/Streamer/Adapters/TranscodingStreamerAdapter.php::stream, app/Services/Streamer/Adapters/PodcastStreamerAdapter.php::stream |
| image folder | images disk | config/filesystems.php:46 | filesystem | app/Services/Image/ImageStorage.php::put, app/Services/Image/ImageStorage.php::delete | app/Services/Image/ImageStorage.php::get |
| search indexes | TNTSearch index files | config/scout.php:109 | filesystem | app/Services/Scanners/ScanIndexer.php::index, app/Console/Commands/ImportSearchableEntitiesCommand.php::handle | app/Repositories/SongRepository.php::search |
| cache/app.composite-tokens | cache key | app/Services/Auth/TokenManager.php:26 | entità | app/Services/Auth/TokenManager.php::createCompositeToken | app/Services/Auth/TokenManager.php::deleteCompositionToken, app/Services/Auth/TokenManager.php::destroyOtherSessions |
| cache/license_status | cache key | app/Services/License/LicenseService.php:153 | entità | app/Services/License/LicenseService.php::cacheStatus, app/Services/License/LicenseService.php::cacheUnknownStatus | app/Services/License/LicenseService.php::resolveStatus |
| cache/dropbox_access_token | cache key | app/Services/SongStorages/DropboxStorage.php:42 | entità | app/Services/SongStorages/DropboxStorage.php::maybeRefreshAccessToken | app/Services/SongStorages/DropboxStorage.php::maybeRefreshAccessToken |
| cache/spotify.access_token | cache key | app/Http/Integrations/Spotify/SpotifyClient.php:16 | entità | app/Http/Integrations/Spotify/SpotifyClient.php::setAccessToken | app/Http/Integrations/Spotify/SpotifyClient.php::setAccessToken |
| environment file | .env | app/Services/DotenvEditor.php | filesystem | app/Services/DotenvEditor.php::setKeys, app/Console/Commands/InitCommand.php::ensureEnvFileExists | config/app.php |
| logs | application and scan logs | config/logging.php:39 | filesystem | app/Listeners/WriteScanLog.php::handle | app/Listeners/WriteScanLog.php::pruneOldLogs |
| localStorage/api-token | browser local storage | resources/assets/js/services/authService.ts:17 | entità | resources/assets/js/services/authService.ts::setApiToken, resources/assets/js/services/authService.ts::destroy | resources/assets/js/services/authService.ts::getApiToken |
| localStorage/redirect | browser local storage | resources/assets/js/services/authService.ts:19 | entità | resources/assets/js/services/authService.ts::setRedirect | resources/assets/js/services/authService.ts::maybeRedirect |
| indexedDB/koel-offline | IndexedDB database, store manifest | resources/assets/js/services/offlineManifest.ts:22 | database | resources/assets/js/services/offlineManifest.ts::put, resources/assets/js/services/offlineManifest.ts::remove | resources/assets/js/services/offlineManifest.ts::getAll |
| cacheStorage/koel-audio-v1 | browser Cache Storage | resources/assets/js/service-worker.ts:5 | filesystem | resources/assets/js/service-worker.ts::cacheAudio, resources/assets/js/service-worker.ts::deleteAudioCache | resources/assets/js/service-worker.ts::handlePlayRequest, resources/assets/js/service-worker.ts::getCacheStatus |
| cacheStorage/koel-static-v2 and koel-images-v1 | browser Cache Storage | resources/assets/js/service-worker.ts:6 | filesystem | resources/assets/js/service-worker.ts::handleJsAsset, resources/assets/js/service-worker.ts::handleOtherStaticAsset | resources/assets/js/service-worker.ts::handleOtherStaticAsset |
| database/genre_song | table | database/migrations/2025_06_25_103531_add_genres_table.php:12 | entità |  |  |
| database/playlist_song | table | database/migrations/2015_11_23_074723_create_playlists_table.php:11 | entità |  |  |
| database/playlist_collaborators | table | database/migrations/2015_11_23_074723_create_playlists_table.php:11 | entità |  |  |
| database/playlist_playlist_folder | table | database/migrations/2022_08_10_075423_support_playlist_folders.php:11 | entità |  |  |
| database/podcast_user | table | database/migrations/2024_05_08_094243_create_podcast_related_tables.php:11 | entità |  |  |
| database/agent_conversation_messages | table | database/migrations/2026_01_11_000001_create_agent_conversations_table.php:13 | entità |  |  |
| database/failed_jobs | table | database/migrations/2025_07_02_085134_create_jobs_table.php:11 | entità |  |  |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| .env.example:28, .github/workflows/test-backend-mariadb.yml:49, .github/workflows/test-backend-pgsql.yml:48, phpunit.xml.dist:27 | DB_CONNECTION | config/database.php:17, config/queue.php:86, config/queue.php:105 |
| .env.example:51, phpunit.xml.dist:20 | STORAGE_DRIVER | config/koel.php:6 |
| .env.example:56 | MEDIA_PATH | config/koel.php:8 |
| .env.example:63 | ARTIFACTS_PATH | config/koel.php:12 |
| .env.example:229 | IMAGE_STORAGE_DRIVER | config/filesystems.php:47, config/filesystems.php:48 |
| .env.example:167 | STREAMING_METHOD | config/koel.php:51 |
| .env.example:174, phpunit.xml.dist:23 | SCOUT_DRIVER | config/scout.php:19 |
| phpunit.xml.dist:26 | BROADCAST_CONNECTION | config/broadcasting.php:18 |
| .env.example:395 | QUEUE_CONNECTION | config/queue.php:15 |
| .env.example:393, phpunit.xml.dist:21 | CACHE_DRIVER | config/cache.php:15 |
| .env.example:396, phpunit.xml.dist:24 | SESSION_DRIVER | config/session.php:18 |
| .env.example:375, phpunit.xml.dist:43 | MAIL_MAILER | config/mail.php:15 |
|  | LOG_CHANNEL | config/logging.php:16 |
| phpunit.xml.dist:29 | AI_ENABLED | config/koel.php:246 |
|  | AI_PROVIDER | config/ai.php:15 |
| .env.example:183 | USE_MUSICBRAINZ | config/koel.php:143 |
|  | USE_ITUNES | config/koel.php:165 |
| .env.example:324 | PROXY_AUTH_ENABLED | config/koel.php:235 |
| .env.example:273 | ALLOW_DOWNLOAD | config/koel.php:194 |
| .env.example:283 | MEDIA_BROWSER_ENABLED | config/koel.php:198 |
| .env.example:286 | CLEAN_URLS_ENABLED | config/koel.php:202 |
| .env.example:290 | EMBED_ENABLED | config/koel.php:206 |
| .env.example:295 | PODCASTS_ENABLED | config/koel.php:210 |
| .env.example:300 | RADIO_ENABLED | config/koel.php:214 |
|  | KOEL_DEMO | config/koel.php:254 |
| .env.example:240 | TRANSCODE_FLAC | config/koel.php:53 |
| .env.example:246 | TRANSCODE_ON_SCAN | config/koel.php:54 |
| .env.example:251 | PREVIEWS_ON_SCAN | config/koel.php:55 |
| .env.example:152 | ANALYZE_AUDIO_ON_SCAN | config/koel.php:29 |
|  | VITEST | vite.config.ts:80 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | env | before | needs | note | in_daodan | configured_in | evidence | shell | interactive | also_in | whole_system | surface | port | port_in | ports | from_docs | targets |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | koel/koel |  |  | . | composer, test | ci | dichiarato | .github/workflows/test-backend-sqlite.yml:50 | composer test | Runs every PHPUnit suite (unit, feature, integration) in parallel on SQLite in memory. | phpunit | unit | `{"COMPOSER_PROCESS_TIMEOUT": "600"}` | `[{"root": ".", "argv": ["composer", "install", "--prefer-dist"], "declared_in": ".github/workflows/test-backend-sqlite.yml:44"}, {"root": ".", "argv": ["php", "artisan", "key:generate", "--quiet"], "declared_in": ".github/workflows/test-backend-sqlite.yml:48"}]` | `{"tools": [{"name": "php 8.3 with pdo_sqlite, zip and gd, composer v2", "at": ".github/workflows/test-backend-sqlite.yml:39"}], "env": [{"name": "COMPOSER_PROCESS_TIMEOUT", "at": ".github/workflows/test-backend-sqlite.yml:52"}]}` | The install step is the action ramsey/composer-install with the option --prefer-dist. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | koel/koel |  |  | . | composer, test | ci | dichiarato | .github/workflows/test-backend-mariadb.yml:72 | composer test | Runs every PHPUnit suite on MariaDB. | phpunit | integration | `{"COMPOSER_PROCESS_TIMEOUT": "600"}` | `[{"root": ".", "argv": ["composer", "install", "--prefer-dist"], "declared_in": ".github/workflows/test-backend-mariadb.yml:66"}, {"root": ".", "argv": ["php", "artisan", "key:generate", "--quiet"], "declared_in": ".github/workflows/test-backend-mariadb.yml:70"}]` | `{"services": [{"name": "mariadb 11.7", "at": ".github/workflows/test-backend-mariadb.yml:35"}], "tools": [{"name": "php 8.3 with pdo_mysql, zip and gd, composer v2", "at": ".github/workflows/test-backend-mariadb.yml:62"}], "env": [{"name": "DB_CONNECTION", "at": ".github/workflows/test-backend-mariadb.yml:49"}, {"name": "DB_HOST", "at": ".github/workflows/test-backend-mariadb.yml:50"}, {"name": "DB_PORT", "at": ".github/workflows/test-backend-mariadb.yml:51"}, {"name": "DB_DATABASE", "at": ".github/workflows/test-backend-mariadb.yml:52"}, {"name": "DB_USERNAME", "at": ".github/workflows/test-backend-mariadb.yml:53"}, {"name": "DB_PASSWORD", "at": ".github/workflows/test-backend-mariadb.yml:54"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | koel/koel |  |  | . | composer, test | ci | dichiarato | .github/workflows/test-backend-pgsql.yml:71 | composer test | Runs every PHPUnit suite on PostgreSQL. | phpunit | integration | `{"COMPOSER_PROCESS_TIMEOUT": "600"}` | `[{"root": ".", "argv": ["composer", "install", "--prefer-dist"], "declared_in": ".github/workflows/test-backend-pgsql.yml:65"}, {"root": ".", "argv": ["php", "artisan", "key:generate", "--quiet"], "declared_in": ".github/workflows/test-backend-pgsql.yml:69"}]` | `{"services": [{"name": "postgres 15", "at": ".github/workflows/test-backend-pgsql.yml:35"}], "tools": [{"name": "php 8.3 with pdo_pgsql, zip and gd, composer v2", "at": ".github/workflows/test-backend-pgsql.yml:61"}], "env": [{"name": "DB_CONNECTION", "at": ".github/workflows/test-backend-pgsql.yml:48"}, {"name": "DB_HOST", "at": ".github/workflows/test-backend-pgsql.yml:49"}, {"name": "DB_PORT", "at": ".github/workflows/test-backend-pgsql.yml:50"}, {"name": "DB_DATABASE", "at": ".github/workflows/test-backend-pgsql.yml:51"}, {"name": "DB_USERNAME", "at": ".github/workflows/test-backend-pgsql.yml:52"}, {"name": "DB_PASSWORD", "at": ".github/workflows/test-backend-pgsql.yml:53"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | koel/koel |  |  | . | php, artisan, test, --parallel | project | dichiarato | composer.json:123 | @php artisan test --parallel | The composer script test: the three PHPUnit suites, in parallel with ParaTest. | phpunit | unit |  |  |  | The script writes @php, Composer's word for the running PHP binary. | not measured | phpunit.xml.dist:4 |  |  |  |  |  |  |  |  |  |  |  |
| tests | koel/koel |  |  | . | vendor/bin/phpunit | convention | dichiarato | composer.json:65 | phpunit/phpunit | The runner's own command on its configuration file. | phpunit | unit |  |  |  |  | not measured | phpunit.xml.dist:2 | phpunit.xml.dist:6 |  |  |  |  |  |  |  |  |  |  |
| tests | koel |  |  | . | pnpm, exec, vp, test, --run, --shard=${{ matrix.shard }} | ci | dichiarato | .github/workflows/unit-frontend.yml:50 | vp test --run | Runs one of three shards of the front-end unit tests. | vitest | unit |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/unit-frontend.yml:48"}]` | `{"tools": [{"name": "node 22", "at": ".github/workflows/unit-frontend.yml:36"}, {"name": "pnpm", "at": ".github/workflows/unit-frontend.yml:42"}], "env": [{"name": "LARAVEL_BYPASS_ENV_CHECK", "at": ".github/workflows/unit-frontend.yml:25"}]}` |  | not measured |  |  | yes |  |  |  |  |  |  |  |  |  |
| tests | koel |  |  | . | vp, test | project | dichiarato | package.json:21 | "test": "vp test" | The scripts test and test:unit: Vitest through Vite+, watching. | vitest | unit |  |  |  |  | not measured | vite.config.ts:104 |  |  | yes | package.json:22 |  |  |  |  |  |  |  |
| tests |  |  |  | . | curl, -s, -o, /dev/null, -w, %{http_code}, -u, $PROXY_TEST_CREDENTIALS, http://127.0.0.1:8001/ | ci | dichiarato | .github/workflows/test-proxy-auth-e2e.yml:182 | http://127.0.0.1:8001/ | End-to-end check of the reverse-proxy sign-in through Caddy, with the provisioned user read from SQLite. | curl | integration |  | `[{"root": ".", "argv": ["cp", ".env.example", ".env"], "declared_in": ".github/workflows/test-proxy-auth-e2e.yml:60"}, {"root": ".", "argv": ["php", "artisan", "key:generate", "--quiet"], "declared_in": ".github/workflows/test-proxy-auth-e2e.yml:61"}, {"root": ".", "argv": ["touch", "database/database.sqlite"], "declared_in": ".github/workflows/test-proxy-auth-e2e.yml:62"}, {"root": ".", "argv": ["php", "artisan", "migrate", "--force"], "declared_in": ".github/workflows/test-proxy-auth-e2e.yml:82"}, {"root": ".", "argv": ["php", "artisan", "koel:license:activate", "$KOEL_PLUS_LICENSE_KEY"], "declared_in": ".github/workflows/test-proxy-auth-e2e.yml:109"}, {"root": ".", "argv": ["php", "artisan", "serve", "--host=127.0.0.1", "--port=8000"], "declared_in": ".github/workflows/test-proxy-auth-e2e.yml:148"}, {"root": ".", "argv": ["caddy", "run", "--config", "/tmp/Caddyfile"], "declared_in": ".github/workflows/test-proxy-auth-e2e.yml:151"}]` | `{"tools": [{"name": "php 8.3 with pdo_sqlite, sqlite3, zip and gd", "at": ".github/workflows/test-proxy-auth-e2e.yml:49"}, {"name": "caddy", "at": ".github/workflows/test-proxy-auth-e2e.yml:116"}], "env": [{"name": "KOEL_PLUS_LICENSE_KEY", "at": ".github/workflows/test-proxy-auth-e2e.yml:101"}, {"name": "PROXY_AUTH_ENABLED", "at": ".github/workflows/test-proxy-auth-e2e.yml:77"}, {"name": "PROXY_AUTH_USER_HEADER", "at": ".github/workflows/test-proxy-auth-e2e.yml:78"}, {"name": "PROXY_AUTH_ALLOW_LIST", "at": ".github/workflows/test-proxy-auth-e2e.yml:80"}]}` | The step is a shell script of several checks; this is its main request. The credentials written in the line are replaced by $PROXY_TEST_CREDENTIALS. | not measured |  |  |  |  |  | yes |  |  |  |  |  |  |
| starts | koel/koel | Web player |  | . | php, artisan, dev | project | dichiarato | composer.json:130 | @php artisan dev | The development start: the web server, a queue worker and Vite together. |  |  |  |  | `{"commands": [{"name": "composer install", "at": "docs/development.md:27"}, {"name": "pnpm install", "at": "docs/development.md:28"}, {"name": "koel:init", "at": "composer.json:122"}], "env": [{"name": "APP_KEY", "at": "config/app.php:134"}, {"name": "DB_CONNECTION", "at": "config/database.php:17"}]}` | composer dev runs it after switching off the process timeout; the Vite part is registered as vp dev. | not measured |  |  |  |  |  |  | web | 8000 | .env.example:4 | `[{"service": "web server", "port": 8000, "port_in": ".env.example:4"}]` |  |  |
| starts |  |  |  | . | composer, dev | project | dichiarato | composer.json:128 | "dev": [ | Starts the whole system for development. |  |  |  |  | `{"commands": [{"name": "composer koel:init", "at": "composer.json:122"}]}` |  | not measured |  |  |  |  |  | yes |  | 8000 | .env.example:4 |  |  |  |
| starts | koel | Web player |  | . | vp, dev | project | dichiarato | app/Providers/AppServiceProvider.php:61 | DevCommands::register('vp dev' | The Vite development server of the player's assets, started by php artisan dev. |  |  |  |  |  | The pages themselves are served by the back end. | not measured |  |  |  |  |  |  | web |  |  |  |  |  |
| starts | koel/koel | Web player |  | . | php, artisan, serve, --host=127.0.0.1, --port=8000 | ci | dichiarato | .github/workflows/test-proxy-auth-e2e.yml:148 | php artisan serve --host=127.0.0.1 --port=8000 | Serves the application with PHP's built-in server. |  |  |  | `[{"root": ".", "argv": ["php", "artisan", "migrate", "--force"], "declared_in": ".github/workflows/test-proxy-auth-e2e.yml:82"}]` |  | Needs a front-end build, or the stub manifest that the workflow writes. | not measured |  |  |  |  |  |  | web | 8000 | .github/workflows/test-proxy-auth-e2e.yml:148 |  |  |  |
| starts | koel/koel | Remote control |  | . | php, artisan, serve | project | dichiarato | docs/guide/getting-started.md:61 | php artisan serve | Serves the application; the remote control is its page /remote. |  |  |  |  | `{"commands": [{"name": "pnpm run build", "at": "package.json:24"}]}` |  | not measured |  |  |  |  | docs/guide/getting-started.md:76 |  | web | 8000 | docs/guide/getting-started.md:79 |  | yes |  |
| starts | koel | Documentation site |  | . | vitepress, dev, docs | project | dichiarato | package.json:26 | vitepress dev docs | Development server of the documentation. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | web | 5173 | docs/development.md:67 |  |  |  |
| starts | koel | Documentation site |  | . | vitepress, preview, docs | project | dichiarato | package.json:28 | vitepress preview docs | Serves the built documentation. |  |  |  |  | `{"commands": [{"name": "vitepress build docs", "at": "package.json:27"}]}` |  | not measured |  |  |  |  |  |  | web |  |  |  |  |  |
| starts | koel/koel |  |  | . | php, artisan, queue:work, --queue=default,analysis | project | dichiarato | .env.example:155 | php artisan queue:work --queue=default,analysis | A queue worker that also takes the audio analysis queue. |  |  |  |  |  | Only when QUEUE_CONNECTION is not sync and AUDIO_ANALYSIS_QUEUE is analysis. | not measured |  |  |  |  | docs/plus/volume-normalization.md:34 |  |  |  |  |  | yes |  |
| starts | koel/koel |  |  | . | php, artisan, reverb:start | project | dichiarato | .env.example:362 | php artisan reverb:start | The WebSocket server that replaces Pusher. |  |  |  |  | `{"env": [{"name": "REVERB_APP_ID", "at": "config/reverb.php:74"}, {"name": "REVERB_APP_KEY", "at": "config/reverb.php:72"}, {"name": "REVERB_APP_SECRET", "at": "config/reverb.php:73"}]}` |  | not measured | config/reverb.php:31 |  |  |  | docs/usage/remote-controller.md:38 |  |  | 8080 | config/reverb.php:31 |  | yes |  |
| starts | koel/koel |  |  | . | php, artisan, schedule:run | project | dichiarato | app/Console/Commands/InstallSchedulerCommand.php:34 | php artisan schedule:run | The cron line, every minute, that runs the daily jobs. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | koel |  |  | . | pnpm, run, build | project | dichiarato | package.json:24 | vp build && pnpm run build:sw | Builds the player and the remote control, then the service worker. |  |  |  |  |  |  | not measured | vite.config.ts:93 |  |  |  |  |  |  |  |  |  |  |  |
| builds | koel |  | package.json | . | vp, build, --config, vite.config.sw.js | project | dichiarato | package.json:23 | vp build --config vite.config.sw.js | Builds the service worker into public/sw.js. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | koel |  | app/Console/Commands/InitCommand.php | . | pnpm, run, --color, build | project | dichiarato | app/Console/Commands/InitCommand.php:375 | pnpm run --color build | The front-end build that the installer runs. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | koel | Documentation site |  | . | vitepress, build, docs | project | dichiarato | package.json:27 | vitepress build docs | Builds the documentation. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | php, artisan, koel:init, --no-interaction | ci | dichiarato | .github/workflows/release.yml:44 | php artisan koel:init --no-interaction | Builds the release: the installer migrates a throw-away database and compiles the front end. |  |  |  | `[{"root": ".", "argv": ["composer", "install", "--prefer-dist", "--no-dev", "--optimize-autoloader"], "declared_in": ".github/workflows/release.yml:33"}, {"root": ".", "argv": ["sudo", "apt", "install", "pngquant", "zip", "unzip"], "declared_in": ".github/workflows/release.yml:41"}]` | `{"tools": [{"name": "php 8.4 with pdo_sqlite, zip and gd", "at": ".github/workflows/release.yml:27"}, {"name": "node 22", "at": ".github/workflows/release.yml:37"}, {"name": "pnpm", "at": ".github/workflows/release.yml:38"}], "env": [{"name": "DB_CONNECTION", "at": ".github/workflows/release.yml:42"}, {"name": "DB_DATABASE", "at": ".github/workflows/release.yml:43"}]}` |  | not measured |  |  |  |  |  | yes |  |  |  |  |  |  |
| prepares | koel/koel |  |  | . | php, scripts/koel-init.php | project | dichiarato | composer.json:122 | @php scripts/koel-init.php | composer koel:init, the install command: dependencies, then the installation wizard. |  |  |  |  |  |  | not measured |  |  |  | yes |  |  |  |  |  |  |  | koel/koel, koel |
| prepares | koel/koel |  | scripts/koel-init.php | . | composer, install, --ansi | project | dichiarato | scripts/koel-init.php:6 | composer install --ansi | Installs the PHP dependencies. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | koel/koel |  | scripts/koel-init.php | . | php, artisan, koel:init, --ansi | project | dichiarato | scripts/koel-init.php:7 | php artisan koel:init --ansi | Writes .env, makes the key, migrates, creates the default administrator, seeds, links storage, builds the front end and installs the scheduler. |  |  |  |  | `{"env": [{"name": "DB_CONNECTION", "at": "config/database.php:17"}, {"name": "APP_KEY", "at": "app/Console/Commands/InitCommand.php:152"}]}` | Options of the caller are appended; --no-assets skips the front end, --no-scheduler the cron entry, --no-interaction the questions. | not measured |  |  |  | yes |  |  |  |  |  |  |  | koel/koel, koel |
| prepares | koel/koel |  |  | . | composer, koel:init, --, --no-assets | project | dichiarato | docs/guide/getting-started.md:57 | composer koel:init -- --no-assets | Installs from a release archive, without building the front end. |  |  |  |  |  |  | not measured | composer.json:122 |  |  | yes | docs/guide/getting-started.md:162 |  |  |  |  |  | yes |  |
| prepares | koel/koel |  |  | . | php, artisan, migrate, --force | ci | dichiarato | .github/workflows/test-proxy-auth-e2e.yml:82 | php artisan migrate --force | Migrates the database. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | koel/koel |  |  | . | php, artisan, key:generate, --quiet | ci | dichiarato | .github/workflows/test-backend-sqlite.yml:48 | php artisan key:generate --quiet | Generates the application key in .env. |  |  |  |  | `{"files": [{"name": ".env", "at": "composer.json:106"}]}` |  | not measured |  |  |  |  | .github/workflows/test-backend-mariadb.yml:70, .github/workflows/test-backend-pgsql.yml:69, .github/workflows/test-proxy-auth-e2e.yml:61 |  |  |  |  |  |  |  |
| prepares | koel/koel |  |  | . | php, artisan, key:generate | project | dichiarato | composer.json:120 | @php artisan key:generate | The key after composer create-project. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | koel/koel |  |  | . | php, artisan, clear-compiled | project | dichiarato | composer.json:104 | @php artisan clear-compiled | Clears the compiled classes after an install or before an update. |  |  |  |  |  |  | not measured |  |  |  |  | composer.json:110 |  |  |  |  |  |  |  |
| prepares | koel/koel |  |  | . | php, artisan, cache:clear | project | dichiarato | composer.json:105 | @php artisan cache:clear | Clears the cache after an install or an update. |  |  |  |  |  |  | not measured |  |  |  |  | composer.json:113 |  |  |  |  |  |  |  |
| prepares | koel/koel |  |  | . | php, artisan, package:discover | project | dichiarato | composer.json:101 | @php artisan package:discover | Discovers the Laravel packages after the autoloader is written. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | koel/koel |  |  | . | php, artisan, boost:update, --ansi | project | dichiarato | composer.json:114 | @php artisan boost:update --ansi | Updates the agent guidelines after a dependency update. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | koel/koel |  |  | . | cp, .env.example, .env | ci | dichiarato | .github/workflows/test-proxy-auth-e2e.yml:60 | cp .env.example .env | Makes the environment file from the template. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | koel |  |  | . | pnpm, install, --frozen-lockfile | ci | dichiarato | .github/workflows/unit-frontend.yml:48 | pnpm install --frozen-lockfile | Installs the front-end dependencies. |  |  |  |  | `{"tools": [{"name": "node 22", "at": ".github/workflows/unit-frontend.yml:36"}]}` |  | not measured |  |  |  |  | .github/workflows/lint-frontend.yml:46 |  |  |  |  |  |  |  |
| prepares | koel |  | app/Console/Commands/InitCommand.php | . | pnpm, install, --color | project | dichiarato | app/Console/Commands/InitCommand.php:371 | pnpm install --color | The front-end dependencies that the installer installs. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | koel |  |  | . | vp, config | project | dichiarato | package.json:29 | vp config | Sets up the Vite+ commit hooks after an install. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | koel/koel |  |  | . | php, artisan, koel:scan | project | dichiarato | docs/cli-commands.md:287 | php artisan koel:scan | Fills the library from the media folder; only with local storage. |  |  |  |  | `{"env": [{"name": "MEDIA_PATH", "at": "config/koel.php:8"}]}` |  | not measured | app/Console/Commands/ScanCommand.php:24 |  |  |  |  |  |  |  |  |  | yes |  |
| prepares | koel/koel |  |  | . | php, artisan, koel:search:import | project | dichiarato | docs/cli-commands.md:312 | php artisan koel:search:import | Rebuilds the search index. |  |  |  |  |  |  | not measured | app/Console/Commands/ImportSearchableEntitiesCommand.php:22 |  |  |  |  |  |  |  |  |  | yes |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| APP_NAME | Name of the application; here the prefix of the Redis keys. | no | koel/koel | starts | config/database.php:189 | no | config/database.php:189 | `[{"where": "template", "at": ".env.example:1", "how": "literal"}]` |  |
| APP_ENV | Environment name. | no | koel/koel | starts, tests | config/app.php:42 | no | config/app.php:42 | `[{"where": "template", "at": ".env.example:2", "how": "literal"}, {"where": "script", "at": "phpunit.xml.dist:16", "how": "literal"}]` |  |
| APP_DEBUG | Detailed error pages. | no | koel/koel | starts | config/app.php:56 | no | config/app.php:56 | `[{"where": "template", "at": ".env.example:3", "how": "literal"}]` |  |
| APP_URL | Address of the installation. | no | koel/koel | starts, tests | config/app.php:69 | no | config/app.php:69 | `[{"where": "template", "at": ".env.example:4", "how": "literal"}, {"where": "script", "at": "phpunit.xml.dist:18", "how": "literal"}]` |  |
| TRUSTED_HOSTS | Host names the server accepts. | no | koel/koel | starts | config/app.php:82 | no | config/app.php:82 | `[{"where": "template", "at": ".env.example:10", "how": "empty"}]` |  |
| TRUSTED_PROXIES | Reverse proxies whose headers are trusted. | no | koel/koel | starts | config/trustedproxy.php:4 | no | config/trustedproxy.php:4 | `[{"where": "template", "at": ".env.example:15", "how": "literal"}]` |  |
| APP_KEY | Encryption key; the installer or key:generate makes it. | yes | koel/koel | starts, tests | config/app.php:134 | yes |  | `[{"where": "template", "at": ".env.example:18", "how": "empty"}, {"where": "script", "at": "phpunit.xml.dist:19", "how": "literal"}, {"where": "script", "at": "app/Console/Commands/InitCommand.php:152", "how": "variable"}]` |  |
| APP_PREVIOUS_KEYS | Earlier encryption keys. | yes | koel/koel | starts | config/app.php:139 | no | config/app.php:139 |  |  |
| X_API_VERSION | API version of the routes in unit tests. | no | koel/koel | tests | app/Providers/RouteServiceProvider.php:31 | no |  |  |  |
| GITHUB_ACTIONS | Set by GitHub Actions; drops a table before a migration. | no | koel/koel | tests | database/migrations/2025_05_17_131024_add_folders_table.php:11 | no |  |  |  |
| PATH | Where FFmpeg is searched. | no | koel/koel | starts | app/Helpers.php:225 | no |  |  |  |
| VITEST | Set by Vitest; leaves the Laravel plugin out. | no | koel | tests | vite.config.ts:80 | no |  |  |  |
| LARAVEL_BYPASS_ENV_CHECK | Lets the Laravel Vite plugin run in CI. | no | koel | tests | .github/workflows/unit-frontend.yml:25 | no |  | `[{"where": "ci", "at": ".github/workflows/unit-frontend.yml:25", "how": "literal"}, {"where": "ci", "at": ".github/workflows/lint-frontend.yml:25", "how": "literal"}]` |  |
| COMPOSER_PROCESS_TIMEOUT | Timeout of the composer script. | no | koel/koel | tests | .github/workflows/test-backend-sqlite.yml:52 | no |  | `[{"where": "ci", "at": ".github/workflows/test-backend-sqlite.yml:52", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-backend-mariadb.yml:74", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-backend-pgsql.yml:73", "how": "literal"}]` |  |
| CADDY_VERSION | Version of Caddy in the proxy test. | no |  | tests | .github/workflows/test-proxy-auth-e2e.yml:119 | yes |  | `[{"where": "ci", "at": ".github/workflows/test-proxy-auth-e2e.yml:116", "how": "literal"}]` |  |
| KOEL_PLUS_LICENSE_KEY | License key of the proxy test. | yes |  | tests | .github/workflows/test-proxy-auth-e2e.yml:101 | yes |  | `[{"where": "ci", "at": ".github/workflows/test-proxy-auth-e2e.yml:101", "how": "secret"}]` |  |
| GITHUB_REF | Tag of the release, set by GitHub Actions. | no |  | release | .github/workflows/release.yml:20 | yes |  |  |  |
| GITHUB_TOKEN | Token that publishes the release files. | yes |  | release | .github/workflows/release.yml:57 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:57", "how": "secret"}]` |  |
| MYSQL_DATABASE | Database of the MariaDB test container. | no |  | tests | .github/workflows/test-backend-mariadb.yml:37 | yes |  | `[{"where": "ci", "at": ".github/workflows/test-backend-mariadb.yml:37", "how": "literal"}]` |  |
| MYSQL_USER | User of the MariaDB test container. | no |  | tests | .github/workflows/test-backend-mariadb.yml:38 | yes |  | `[{"where": "ci", "at": ".github/workflows/test-backend-mariadb.yml:38", "how": "literal"}]` |  |
| MYSQL_PASSWORD | Password of the MariaDB test container. | yes |  | tests | .github/workflows/test-backend-mariadb.yml:39 | yes |  | `[{"where": "ci", "at": ".github/workflows/test-backend-mariadb.yml:39", "how": "literal"}]` |  |
| MYSQL_ROOT_PASSWORD | Root password of the MariaDB test container. | yes |  | tests | .github/workflows/test-backend-mariadb.yml:40 | yes |  | `[{"where": "ci", "at": ".github/workflows/test-backend-mariadb.yml:40", "how": "literal"}]` |  |
| POSTGRES_DB | Database of the PostgreSQL test container. | no |  | tests | .github/workflows/test-backend-pgsql.yml:37 | yes |  | `[{"where": "ci", "at": ".github/workflows/test-backend-pgsql.yml:37", "how": "literal"}]` |  |
| POSTGRES_USER | User of the PostgreSQL test container. | no |  | tests | .github/workflows/test-backend-pgsql.yml:38 | yes |  | `[{"where": "ci", "at": ".github/workflows/test-backend-pgsql.yml:38", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | Password of the PostgreSQL test container. | yes |  | tests | .github/workflows/test-backend-pgsql.yml:39 | yes |  | `[{"where": "ci", "at": ".github/workflows/test-backend-pgsql.yml:39", "how": "literal"}]` |  |
| DB_CONNECTION | Database connection. | no | koel/koel | starts, tests, prepares | config/database.php:17, config/queue.php:86, config/queue.php:105 | no | config/database.php:17 | `[{"where": "template", "at": ".env.example:28", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-backend-mariadb.yml:49", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-backend-pgsql.yml:48", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-proxy-auth-e2e.yml:75", "how": "literal"}, {"where": "script", "at": "phpunit.xml.dist:27", "how": "literal"}]` |  |
| DB_HOST | Database host. | no | koel/koel | starts, tests, prepares | config/database.php:65, config/database.php:86, config/database.php:107, config/database.php:149 | no | config/database.php:65 | `[{"where": "template", "at": ".env.example:30", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-backend-mariadb.yml:50", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-backend-pgsql.yml:49", "how": "literal"}]` |  |
| DB_PORT | Database port. | no | koel/koel | starts, tests, prepares | config/database.php:66, config/database.php:108 | no | config/database.php:66 | `[{"where": "template", "at": ".env.example:31", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-backend-mariadb.yml:51", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-backend-pgsql.yml:50", "how": "literal"}]` |  |
| DB_DATABASE | Database name, or the SQLite file. | no | koel/koel | starts, tests, prepares | config/database.php:39, config/database.php:58, config/database.php:67, config/database.php:109 | no | config/database.php:67 | `[{"where": "template", "at": ".env.example:32", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-backend-mariadb.yml:52", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-backend-pgsql.yml:51", "how": "literal"}, {"where": "script", "at": "phpunit.xml.dist:28", "how": "literal"}]` |  |
| DB_USERNAME | Database user. | no | koel/koel | starts, tests, prepares | config/database.php:68, config/database.php:110 | no | config/database.php:68 | `[{"where": "template", "at": ".env.example:33", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-backend-mariadb.yml:53", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-backend-pgsql.yml:52", "how": "literal"}]` |  |
| DB_PASSWORD | Database password. | yes | koel/koel | starts, tests, prepares | config/database.php:69, config/database.php:90, config/database.php:111, config/database.php:153 | no | config/database.php:69 | `[{"where": "template", "at": ".env.example:34", "how": "empty"}, {"where": "ci", "at": ".github/workflows/test-backend-mariadb.yml:54", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-backend-pgsql.yml:53", "how": "literal"}]` |  |
| DATABASE_URL | Database address with its password, instead of the separate values. | yes | koel/koel | starts, prepares | config/database.php:64, config/database.php:106, config/database.php:148 | no |  | `[{"where": "template", "at": ".env.example:38", "how": "empty"}]` |  |
| DB_URL | Database address of the sqlite and mariadb connections. | yes | koel/koel | starts | config/database.php:38, config/database.php:85 | no |  |  |  |
| DB_SOCKET | Unix socket of MySQL. | no | koel/koel | starts | config/database.php:70, config/database.php:91 | no | config/database.php:70 |  |  |
| DB_CHARSET | Character set of MariaDB. | no | koel/koel | starts | config/database.php:92 | no | config/database.php:92 |  |  |
| DB_COLLATION | Collation of MariaDB. | no | koel/koel | starts | config/database.php:93 | no | config/database.php:93 |  |  |
| DB_FOREIGN_KEYS | Foreign keys of SQLite. | no | koel/koel | starts | config/database.php:42 | no | config/database.php:42 |  |  |
| MYSQL_ATTR_SSL_CA | Root certificates of a MySQL connection over TLS. | no | koel/koel | starts | config/database.php:79, config/database.php:100 | no |  | `[{"where": "template", "at": ".env.example:41", "how": "empty"}]` |  |
| REDIS_CLIENT | Redis client library. | no | koel/koel | starts | config/database.php:185 | no | config/database.php:185 |  |  |
| REDIS_CLUSTER | Kind of Redis cluster. | no | koel/koel | starts | config/database.php:188 | no | config/database.php:188 |  |  |
| REDIS_PREFIX | Prefix of the Redis keys. | no | koel/koel | starts | config/database.php:189 | no | config/database.php:189 |  |  |
| REDIS_URL | Redis address, which may hold a password. | yes | koel/koel | starts | config/database.php:193, config/database.php:202, config/reverb.php:42 | no |  |  |  |
| REDIS_HOST | Redis host. | no | koel/koel | starts | config/database.php:194, config/database.php:203, config/reverb.php:43 | no | config/database.php:194 |  |  |
| REDIS_USERNAME | Redis user. | no | koel/koel | starts | config/database.php:195, config/reverb.php:45 | no |  |  |  |
| REDIS_PASSWORD | Redis password. | yes | koel/koel | starts | config/database.php:196, config/database.php:205, config/reverb.php:46 | no |  |  |  |
| REDIS_PORT | Redis port. | no | koel/koel | starts | config/database.php:197, config/database.php:206, config/reverb.php:44 | no | config/database.php:197 |  |  |
| REDIS_DB | Redis database. | no | koel/koel | starts | config/database.php:198, config/reverb.php:47 | no | config/database.php:198 |  |  |
| REDIS_CACHE_DB | Redis database of the cache. | no | koel/koel | starts | config/database.php:207 | no | config/database.php:207 |  |  |
| REDIS_TIMEOUT | Timeout of Reverb's Redis. | no | koel/koel | starts | config/reverb.php:48 | no | config/reverb.php:48 |  |  |
| STORAGE_DRIVER | Where songs are stored. | no | koel/koel | starts, tests | config/koel.php:6 | no | config/koel.php:6 | `[{"where": "template", "at": ".env.example:51", "how": "literal"}, {"where": "script", "at": "phpunit.xml.dist:20", "how": "literal"}]` |  |
| MEDIA_PATH | Media folder the installer stores as a setting. | no | koel/koel | prepares | config/koel.php:8 | no |  | `[{"where": "template", "at": ".env.example:56", "how": "empty"}]` | media folder of a non-interactive installation |
| ARTIFACTS_PATH | Folder of transcodes, episodes and temporary files. | no | koel/koel | starts | config/koel.php:12 | no | config/koel.php:12 | `[{"where": "template", "at": ".env.example:63", "how": "empty"}]` |  |
| LARAVEL_STORAGE_PATH | Folder of writable runtime data, read by the framework. | no | koel/koel | starts | docs/environment-variables.md:24 | no |  | `[{"where": "docs", "at": "docs/environment-variables.md:24", "how": "variable"}]` |  |
| AWS_ACCESS_KEY_ID | S3 access key. | yes | koel/koel | starts | config/filesystems.php:51, config/filesystems.php:85, config/queue.php:55 | no |  | `[{"where": "template", "at": ".env.example:68", "how": "empty"}]` | S3 storage and SQS queue |
| AWS_SECRET_ACCESS_KEY | S3 secret key. | yes | koel/koel | starts | config/filesystems.php:52, config/filesystems.php:86, config/queue.php:56 | no |  | `[{"where": "template", "at": ".env.example:69", "how": "empty"}]` | S3 storage and SQS queue |
| AWS_REGION | S3 region. | no | koel/koel | starts, tests | config/filesystems.php:53, config/filesystems.php:87 | no | config/filesystems.php:87 | `[{"where": "template", "at": ".env.example:71", "how": "empty"}, {"where": "script", "at": "phpunit.xml.dist:39", "how": "literal"}]` |  |
| AWS_ENDPOINT | Endpoint of an S3-compatible service. | no | koel/koel | starts | config/filesystems.php:55, config/filesystems.php:90 | no |  | `[{"where": "template", "at": ".env.example:72", "how": "empty"}]` |  |
| AWS_BUCKET | S3 bucket. | no | koel/koel | starts, tests | config/filesystems.php:54, config/filesystems.php:88 | no |  | `[{"where": "template", "at": ".env.example:73", "how": "empty"}, {"where": "script", "at": "phpunit.xml.dist:40", "how": "literal"}]` | S3 storage |
| AWS_URL | Public address of the bucket. | no | koel/koel | starts | config/filesystems.php:89 | no |  |  |  |
| AWS_USE_PATH_STYLE_ENDPOINT | Path-style S3 addresses. | no | koel/koel | starts | config/filesystems.php:56, config/filesystems.php:91 | no | config/filesystems.php:91 |  |  |
| AWS_DEFAULT_REGION | Region of the SQS queue. | no | koel/koel | starts | config/queue.php:60 | no | config/queue.php:60 |  |  |
| PRESIGNED_UPLOAD_MAX_SIZE | Largest presigned upload in MB. | no | koel/koel | starts | config/koel.php:34 | no | config/koel.php:34 | `[{"where": "template", "at": ".env.example:76", "how": "empty"}]` |  |
| DROPBOX_APP_KEY | Dropbox app key. | yes | koel/koel | starts | config/filesystems.php:97 | no | config/filesystems.php:97 | `[{"where": "template", "at": ".env.example:83", "how": "empty"}]` | Dropbox storage |
| DROPBOX_APP_SECRET | Dropbox app secret. | yes | koel/koel | starts | config/filesystems.php:98 | no | config/filesystems.php:98 | `[{"where": "template", "at": ".env.example:84", "how": "empty"}]` | Dropbox storage |
| DROPBOX_REFRESH_TOKEN | Dropbox refresh token, written by koel:storage:dropbox. | yes | koel/koel | starts | config/filesystems.php:99 | no | config/filesystems.php:99 | `[{"where": "template", "at": ".env.example:85", "how": "empty"}]` | Dropbox storage |
| SFTP_HOST | SFTP host. | no | koel/koel | starts | config/filesystems.php:104 | no | config/filesystems.php:104 | `[{"where": "template", "at": ".env.example:89", "how": "empty"}]` | SFTP storage |
| SFTP_ROOT | SFTP folder. | no | koel/koel | starts | config/filesystems.php:105 | no | config/filesystems.php:105 | `[{"where": "template", "at": ".env.example:94", "how": "empty"}]` | SFTP storage |
| SFTP_USERNAME | SFTP user. | no | koel/koel | starts | config/filesystems.php:107 | no | config/filesystems.php:107 | `[{"where": "template", "at": ".env.example:97", "how": "empty"}]` | SFTP storage |
| SFTP_PASSWORD | SFTP password. | yes | koel/koel | starts | config/filesystems.php:108 | no | config/filesystems.php:108 | `[{"where": "template", "at": ".env.example:98", "how": "empty"}]` | SFTP storage |
| SFTP_PRIVATE_KEY | SFTP private key. | yes | koel/koel | starts | config/filesystems.php:110 | no |  | `[{"where": "template", "at": ".env.example:101", "how": "empty"}]` | SFTP storage |
| SFTP_PASSPHRASE | Passphrase of the private key. | yes | koel/koel | starts | config/filesystems.php:111 | no |  | `[{"where": "template", "at": ".env.example:102", "how": "empty"}]` | SFTP storage |
| WEBDAV_BASE_URL | WebDAV address. | no | koel/koel | starts | config/filesystems.php:117 | no | config/filesystems.php:117 | `[{"where": "template", "at": ".env.example:108", "how": "empty"}]` | WebDAV storage |
| WEBDAV_USERNAME | WebDAV user. | no | koel/koel | starts | config/filesystems.php:118 | no | config/filesystems.php:118 | `[{"where": "template", "at": ".env.example:109", "how": "empty"}]` | WebDAV storage |
| WEBDAV_PASSWORD | WebDAV password. | yes | koel/koel | starts | config/filesystems.php:119 | no | config/filesystems.php:119 | `[{"where": "template", "at": ".env.example:110", "how": "empty"}]` | WebDAV storage |
| WEBDAV_PATH_PREFIX | Folder in the WebDAV server. | no | koel/koel | starts | config/filesystems.php:120 | no | config/filesystems.php:120 | `[{"where": "template", "at": ".env.example:114", "how": "empty"}]` |  |
| IMAGE_STORAGE_DRIVER | Where artwork is stored. | no | koel/koel | starts | config/filesystems.php:47, config/filesystems.php:48 | no | config/filesystems.php:47 | `[{"where": "template", "at": ".env.example:229", "how": "literal"}]` |  |
| IMAGE_STORAGE_DIR | Folder of the artwork. | no | koel/koel | starts | config/filesystems.php:49, config/filesystems.php:50, config/koel.php:14 | no | config/koel.php:14 | `[{"where": "template", "at": ".env.example:230", "how": "literal"}]` |  |
| IMAGE_STORAGE_BUCKET | Bucket of the artwork. | no | koel/koel | starts | config/filesystems.php:54 | no | config/filesystems.php:54 | `[{"where": "template", "at": ".env.example:231", "how": "empty"}]` |  |
| IMAGE_STORAGE_URL | Public address of the artwork. | no | koel/koel | starts | config/filesystems.php:57 | no |  | `[{"where": "template", "at": ".env.example:232", "how": "empty"}]` |  |
| IMAGE_DRIVER | Image library. | no | koel/koel | starts | config/images.php:17 | no | config/images.php:17 | `[{"where": "template", "at": ".env.example:235", "how": "literal"}]` |  |
| TICKETMASTER_API_KEY | Ticketmaster key. | yes | koel/koel | starts | config/koel.php:170 | no |  | `[{"where": "template", "at": ".env.example:119", "how": "empty"}]` | artist events |
| TICKETMASTER_DEFAULT_COUNTRY_CODE | Country of the events without a geolocation. | no | koel/koel | starts | config/koel.php:172 | no | config/koel.php:172 | `[{"where": "template", "at": ".env.example:125", "how": "literal"}]` |  |
| IPINFO_TOKEN | IPinfo token. | yes | koel/koel | starts | config/koel.php:175 | no |  | `[{"where": "template", "at": ".env.example:127", "how": "empty"}]` | events near the visitor |
| IGNORE_DOT_FILES | Leaves dot files out of the scan. | no | koel/koel | starts | config/koel.php:225 | no | config/koel.php:225 | `[{"where": "template", "at": ".env.example:133", "how": "literal"}]` |  |
| APP_MAX_SCAN_TIME | Longest scan in seconds. | no | koel/koel | starts | config/koel.php:26 | no | config/koel.php:26 | `[{"where": "template", "at": ".env.example:138", "how": "literal"}]` |  |
| MEMORY_LIMIT | Memory of the scan in MB. | no | koel/koel | starts | config/koel.php:27 | no |  | `[{"where": "template", "at": ".env.example:144", "how": "empty"}]` |  |
| SCAN_JOBS | Parallel scan workers. | no | koel/koel | starts | config/koel.php:28 | no | config/koel.php:28 | `[{"where": "template", "at": ".env.example:148", "how": "empty"}]` |  |
| ANALYZE_AUDIO_ON_SCAN | Analyses audio on scan. | no | koel/koel | starts | config/koel.php:29 | no | config/koel.php:29 | `[{"where": "template", "at": ".env.example:152", "how": "literal"}]` | audio analysis |
| AUDIO_ANALYSIS_QUEUE | Queue of the analysis jobs. | no | koel/koel | starts | config/koel.php:30 | no |  | `[{"where": "template", "at": ".env.example:157", "how": "empty"}]` |  |
| STREAMING_METHOD | How a local file is sent. | no | koel/koel | starts | config/koel.php:51 | no |  | `[{"where": "template", "at": ".env.example:167", "how": "literal"}]` |  |
| SCOUT_DRIVER | Search engine. | no | koel/koel | starts, tests | config/scout.php:19 | no | config/scout.php:19 | `[{"where": "template", "at": ".env.example:174", "how": "literal"}, {"where": "script", "at": "phpunit.xml.dist:23", "how": "literal"}]` |  |
| SCOUT_PREFIX | Prefix of the search indexes. | no | koel/koel | starts | config/scout.php:32 | no | config/scout.php:32 |  |  |
| SCOUT_QUEUE | Queues the index updates. | no | koel/koel | starts | config/scout.php:45 | no | config/scout.php:45 |  |  |
| SCOUT_IDENTIFY | Sends the user with a search. | no | koel/koel | starts | config/scout.php:89 | no | config/scout.php:89 |  |  |
| ALGOLIA_APP_ID | Algolia application. | no | koel/koel | starts | config/scout.php:103 | no | config/scout.php:103 | `[{"where": "template", "at": ".env.example:175", "how": "empty"}]` | Algolia search |
| ALGOLIA_SECRET | Algolia key. | yes | koel/koel | starts | config/scout.php:104 | no | config/scout.php:104 | `[{"where": "template", "at": ".env.example:176", "how": "empty"}]` | Algolia search |
| MEILISEARCH_HOST | Meilisearch host, read by the Scout package's own configuration. | no | koel/koel | starts | composer.json:30 | no |  | `[{"where": "template", "at": ".env.example:177", "how": "empty"}]` | Meilisearch search |
| MEILISEARCH_KEY | Meilisearch key, read by the Scout package's own configuration. | yes | koel/koel | starts | composer.json:30 | no |  | `[{"where": "template", "at": ".env.example:178", "how": "empty"}]` | Meilisearch search |
| TNTSEARCH_FUZZINESS | Fuzzy search. | no | koel/koel | starts | config/scout.php:110 | no | config/scout.php:110 |  |  |
| TNTSEARCH_BOOLEAN | Boolean search. | no | koel/koel | starts | config/scout.php:117 | no | config/scout.php:117 |  |  |
| USE_MUSICBRAINZ | Uses MusicBrainz. | no | koel/koel | starts | config/koel.php:143 | no | config/koel.php:143 | `[{"where": "template", "at": ".env.example:183", "how": "literal"}]` | MusicBrainz information |
| MUSICBRAINZ_USER_AGENT | User agent for MusicBrainz. | no | koel/koel | starts | config/koel.php:146 | no |  | `[{"where": "template", "at": ".env.example:187", "how": "empty"}]` |  |
| LASTFM_API_KEY | Last.fm key. | yes | koel/koel | starts, tests | config/koel.php:153 | no |  | `[{"where": "template", "at": ".env.example:195", "how": "empty"}, {"where": "script", "at": "phpunit.xml.dist:33", "how": "literal"}]` | Last.fm |
| LASTFM_API_SECRET | Last.fm secret. | yes | koel/koel | starts, tests | config/koel.php:154 | no |  | `[{"where": "template", "at": ".env.example:196", "how": "empty"}, {"where": "script", "at": "phpunit.xml.dist:34", "how": "literal"}]` | Last.fm |
| LISTENBRAINZ_API_ENDPOINT | ListenBrainz server. | no | koel/koel | starts | config/koel.php:158 | no | config/koel.php:158 | `[{"where": "template", "at": ".env.example:201", "how": "empty"}]` |  |
| SPOTIFY_CLIENT_ID | Spotify client. | no | koel/koel | starts, tests | config/koel.php:161 | no |  | `[{"where": "template", "at": ".env.example:208", "how": "empty"}, {"where": "script", "at": "phpunit.xml.dist:36", "how": "empty"}]` | Spotify artwork |
| SPOTIFY_CLIENT_SECRET | Spotify secret. | yes | koel/koel | starts, tests | config/koel.php:162 | no |  | `[{"where": "template", "at": ".env.example:209", "how": "empty"}, {"where": "script", "at": "phpunit.xml.dist:37", "how": "empty"}]` | Spotify artwork |
| YOUTUBE_API_KEY | YouTube key. | yes | koel/koel | starts, tests | config/koel.php:149 | no |  | `[{"where": "template", "at": ".env.example:214", "how": "empty"}, {"where": "script", "at": "phpunit.xml.dist:38", "how": "literal"}]` | related videos |
| USE_ITUNES | Links to the iTunes Store. | no | koel/koel | starts | config/koel.php:165 | no | config/koel.php:165 |  |  |
| CDN_URL | Address of a CDN. | no | koel/koel | starts | config/koel.php:181 | no |  | `[{"where": "template", "at": ".env.example:220", "how": "empty"}]` |  |
| TRANSCODE_FLAC | Transcodes FLAC. | no | koel/koel | starts | config/koel.php:53 | no | config/koel.php:53 | `[{"where": "template", "at": ".env.example:240", "how": "literal"}]` |  |
| TRANSCODE_ON_SCAN | Transcodes on scan. | no | koel/koel | starts | config/koel.php:54 | no | config/koel.php:54 | `[{"where": "template", "at": ".env.example:246", "how": "literal"}]` |  |
| PREVIEWS_ON_SCAN | Creates previews on scan. | no | koel/koel | starts | config/koel.php:55 | no | config/koel.php:55 | `[{"where": "template", "at": ".env.example:251", "how": "literal"}]` |  |
| FFMPEG_PATH | FFmpeg program. | no | koel/koel | starts | config/koel.php:52 | no | config/koel.php:52 | `[{"where": "template", "at": ".env.example:254", "how": "empty"}]` |  |
| TRANSCODE_BIT_RATE | Bit rate of the transcodes. | no | koel/koel | starts | config/koel.php:49 | no | config/koel.php:49 | `[{"where": "template", "at": ".env.example:259", "how": "literal"}]` |  |
| OUTPUT_BIT_RATE | Older name of the bit rate. | no | koel/koel | starts | config/koel.php:49 | no | config/koel.php:49 |  |  |
| TRANSCODE_AAC_FAST | Fast AAC encoder. | no | koel/koel | starts | config/koel.php:50 | no | config/koel.php:50 | `[{"where": "template", "at": ".env.example:264", "how": "literal"}]` |  |
| TRANSCODE_TIMEOUT | Longest transcoding. | no | koel/koel | starts | config/koel.php:56 | no | config/koel.php:56 | `[{"where": "template", "at": ".env.example:269", "how": "literal"}]` |  |
| ALLOW_DOWNLOAD | Allows downloads. | no | koel/koel | starts | config/koel.php:194 | no | config/koel.php:194 | `[{"where": "template", "at": ".env.example:273", "how": "literal"}]` |  |
| BACKUP_ON_DELETE | Keeps a copy of a deleted song. | no | koel/koel | starts | config/koel.php:228 | no | config/koel.php:228 | `[{"where": "template", "at": ".env.example:277", "how": "literal"}]` |  |
| MEDIA_BROWSER_ENABLED | Media browser. | no | koel/koel | starts | config/koel.php:198 | no | config/koel.php:198 | `[{"where": "template", "at": ".env.example:283", "how": "literal"}]` | media browser |
| CLEAN_URLS_ENABLED | Addresses without a hash. | no | koel/koel | starts | config/koel.php:202 | no | config/koel.php:202 | `[{"where": "template", "at": ".env.example:286", "how": "literal"}]` |  |
| EMBED_ENABLED | Embeds. | no | koel/koel | starts | config/koel.php:206 | no | config/koel.php:206 | `[{"where": "template", "at": ".env.example:290", "how": "literal"}]` |  |
| PODCASTS_ENABLED | Podcasts. | no | koel/koel | starts | config/koel.php:210 | no | config/koel.php:210 | `[{"where": "template", "at": ".env.example:295", "how": "literal"}]` |  |
| RADIO_ENABLED | Radio. | no | koel/koel | starts | config/koel.php:214 | no | config/koel.php:214 | `[{"where": "template", "at": ".env.example:300", "how": "literal"}]` |  |
| SSO_GOOGLE_CLIENT_ID | Google client. | no | koel/koel | starts | config/services.php:48 | no |  | `[{"where": "template", "at": ".env.example:305", "how": "empty"}]` | Google sign-in |
| SSO_GOOGLE_CLIENT_SECRET | Google secret. | yes | koel/koel | starts | config/services.php:49 | no |  | `[{"where": "template", "at": ".env.example:306", "how": "empty"}]` | Google sign-in |
| SSO_GOOGLE_HOSTED_DOMAIN | Domain of the Google users. | no | koel/koel | starts | config/services.php:51 | no |  | `[{"where": "template", "at": ".env.example:308", "how": "literal"}]` | Google sign-in |
| SSO_OIDC_ISSUER | OpenID Connect issuer. | no | koel/koel | starts | config/services.php:40 | no |  | `[{"where": "template", "at": ".env.example:312", "how": "empty"}]` | OpenID Connect sign-in |
| SSO_OIDC_CLIENT_ID | OpenID Connect client. | no | koel/koel | starts | config/services.php:41 | no |  | `[{"where": "template", "at": ".env.example:313", "how": "empty"}]` | OpenID Connect sign-in |
| SSO_OIDC_CLIENT_SECRET | OpenID Connect secret. | yes | koel/koel | starts | config/services.php:42 | no |  | `[{"where": "template", "at": ".env.example:314", "how": "empty"}]` | OpenID Connect sign-in |
| SSO_OIDC_BUTTON_LABEL | Label of the OpenID button. | no | koel/koel | starts | config/services.php:44 | no | config/services.php:44 | `[{"where": "template", "at": ".env.example:316", "how": "empty"}]` |  |
| SSO_DEFAULT_ROLE | Role of a user created by single sign-on. | no | koel/koel | starts | config/koel.php:242 | no | config/koel.php:242 | `[{"where": "template", "at": ".env.example:319", "how": "literal"}]` |  |
| PROXY_AUTH_ENABLED | Reverse-proxy sign-in. | no | koel/koel | starts, tests | config/koel.php:235 | no | config/koel.php:235 | `[{"where": "template", "at": ".env.example:324", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-proxy-auth-e2e.yml:77", "how": "literal"}]` | reverse-proxy sign-in |
| PROXY_AUTH_USER_HEADER | Header with the user. | no | koel/koel | starts, tests | config/koel.php:236 | no | config/koel.php:236 | `[{"where": "template", "at": ".env.example:326", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-proxy-auth-e2e.yml:78", "how": "literal"}]` |  |
| PROXY_AUTH_PREFERRED_NAME_HEADER | Header with the name. | no | koel/koel | starts, tests | config/koel.php:237 | no | config/koel.php:237 | `[{"where": "template", "at": ".env.example:328", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-proxy-auth-e2e.yml:79", "how": "literal"}]` |  |
| PROXY_AUTH_ALLOW_LIST | Addresses of the allowed proxies. | no | koel/koel | starts, tests | config/koel.php:238 | no | config/koel.php:238 | `[{"where": "template", "at": ".env.example:331", "how": "empty"}, {"where": "ci", "at": ".github/workflows/test-proxy-auth-e2e.yml:80", "how": "literal"}]` | reverse-proxy sign-in |
| SYNC_LOG_LEVEL | What a scan log holds. | no | koel/koel | starts | config/koel.php:230 | no | config/koel.php:230 | `[{"where": "template", "at": ".env.example:337", "how": "literal"}]` |  |
| SCAN_LOG_MAX_FILES | How many scan logs are kept. | no | koel/koel | starts | config/koel.php:232 | no | config/koel.php:232 | `[{"where": "template", "at": ".env.example:340", "how": "literal"}]` |  |
| FORCE_HTTPS | Forces HTTPS addresses. | no | koel/koel | starts | config/koel.php:227 | no | config/koel.php:227 | `[{"where": "template", "at": ".env.example:345", "how": "empty"}]` |  |
| AI_ENABLED | Switch of the assistant; the settings of the organization decide now. | no | koel/koel | tests, starts | config/koel.php:246 | no | config/koel.php:246 | `[{"where": "script", "at": "phpunit.xml.dist:29", "how": "literal"}]` |  |
| KOEL_DEMO | Demo mode. | no | koel/koel | starts | config/koel.php:254 | no | config/koel.php:254 |  | demo mode |
| PLUS_PRODUCT_ID | Product of the checkout. | no | koel/koel | starts | config/lemonsqueezy.php:5 | no | config/lemonsqueezy.php:5 |  |  |
| SENTRY_LARAVEL_DSN | Sentry address; the package's configuration reads it. | yes | koel/koel | starts | bootstrap/app.php:86 | no |  | `[{"where": "template", "at": ".env.example:350", "how": "empty"}]` | error reports |
| BROADCAST_CONNECTION | Broadcast connection. | no | koel/koel | starts, tests | config/broadcasting.php:18 | no | config/broadcasting.php:18 | `[{"where": "script", "at": "phpunit.xml.dist:26", "how": "literal"}, {"where": "docs", "at": "docs/usage/remote-controller.md:29", "how": "literal"}]` |  |
| PUSHER_APP_ID | Pusher application. | no | koel/koel | starts | config/broadcasting.php:52 | no |  | `[{"where": "template", "at": ".env.example:356", "how": "empty"}]` | live updates and remote control |
| PUSHER_APP_KEY | Pusher key. | yes | koel/koel | starts | config/broadcasting.php:18, config/broadcasting.php:50 | no |  | `[{"where": "template", "at": ".env.example:357", "how": "empty"}]` | live updates and remote control |
| PUSHER_APP_SECRET | Pusher secret. | yes | koel/koel | starts | config/broadcasting.php:51 | no |  | `[{"where": "template", "at": ".env.example:358", "how": "empty"}]` | live updates and remote control |
| PUSHER_APP_CLUSTER | Pusher cluster. | no | koel/koel | starts | config/broadcasting.php:54, config/broadcasting.php:55 | no | config/broadcasting.php:55 | `[{"where": "template", "at": ".env.example:359", "how": "empty"}]` |  |
| PUSHER_HOST | Pusher host. | no | koel/koel | starts | config/broadcasting.php:55 | no | config/broadcasting.php:55 |  |  |
| PUSHER_PORT | Pusher port. | no | koel/koel | starts | config/broadcasting.php:56 | no | config/broadcasting.php:56 |  |  |
| PUSHER_SCHEME | Pusher scheme. | no | koel/koel | starts | config/broadcasting.php:57, config/broadcasting.php:59 | no | config/broadcasting.php:57 |  |  |
| ABLY_KEY | Ably key. | yes | koel/koel | starts | config/broadcasting.php:68 | no |  |  | Ably broadcasts |
| REVERB_APP_ID | Reverb application. | no | koel/koel | starts | config/broadcasting.php:36, config/reverb.php:74 | no |  | `[{"where": "template", "at": ".env.example:364", "how": "empty"}]` | live updates with Reverb |
| REVERB_APP_KEY | Reverb key. | yes | koel/koel | starts | config/broadcasting.php:34, config/reverb.php:72 | no |  | `[{"where": "template", "at": ".env.example:365", "how": "empty"}]` | live updates with Reverb |
| REVERB_APP_SECRET | Reverb secret. | yes | koel/koel | starts | config/broadcasting.php:35, config/reverb.php:73 | no |  | `[{"where": "template", "at": ".env.example:366", "how": "empty"}]` | live updates with Reverb |
| REVERB_HOST | Public host of Reverb. | no | koel/koel | starts | config/broadcasting.php:38, config/reverb.php:33, config/reverb.php:76 | no |  | `[{"where": "template", "at": ".env.example:367", "how": "empty"}]` | live updates with Reverb |
| REVERB_PORT | Public port of Reverb. | no | koel/koel | starts | config/broadcasting.php:39, config/reverb.php:77 | no | config/broadcasting.php:39 | `[{"where": "template", "at": ".env.example:368", "how": "literal"}]` |  |
| REVERB_SCHEME | Public scheme of Reverb. | no | koel/koel | starts | config/broadcasting.php:40, config/reverb.php:78 | no | config/broadcasting.php:40 | `[{"where": "template", "at": ".env.example:369", "how": "literal"}]` |  |
| REVERB_SERVER | Reverb server. | no | koel/koel | starts | config/reverb.php:15 | no | config/reverb.php:15 |  |  |
| REVERB_SERVER_HOST | Address Reverb listens on. | no | koel/koel | starts | config/reverb.php:30 | no | config/reverb.php:30 |  |  |
| REVERB_SERVER_PORT | Port Reverb listens on. | no | koel/koel | starts | config/reverb.php:31 | no | config/reverb.php:31 |  |  |
| REVERB_SERVER_PATH | Path of Reverb. | no | koel/koel | starts | config/reverb.php:32 | no | config/reverb.php:32 |  |  |
| REVERB_MAX_REQUEST_SIZE | Largest Reverb request. | no | koel/koel | starts | config/reverb.php:37 | no | config/reverb.php:37 |  |  |
| REVERB_SCALING_ENABLED | Reverb over several servers. | no | koel/koel | starts | config/reverb.php:39 | no | config/reverb.php:39 |  |  |
| REVERB_SCALING_CHANNEL | Redis channel of Reverb. | no | koel/koel | starts | config/reverb.php:40 | no | config/reverb.php:40 |  |  |
| REVERB_PULSE_INGEST_INTERVAL | Pulse interval of Reverb. | no | koel/koel | starts | config/reverb.php:51 | no | config/reverb.php:51 |  |  |
| REVERB_TELESCOPE_INGEST_INTERVAL | Telescope interval of Reverb. | no | koel/koel | starts | config/reverb.php:52 | no | config/reverb.php:52 |  |  |
| REVERB_APP_PING_INTERVAL | Ping interval. | no | koel/koel | starts | config/reverb.php:82 | no | config/reverb.php:82 |  |  |
| REVERB_APP_ACTIVITY_TIMEOUT | Activity timeout. | no | koel/koel | starts | config/reverb.php:83 | no | config/reverb.php:83 |  |  |
| REVERB_APP_MAX_CONNECTIONS | Most connections. | no | koel/koel | starts | config/reverb.php:84 | no |  |  |  |
| REVERB_APP_MAX_MESSAGE_SIZE | Largest message. | no | koel/koel | starts | config/reverb.php:85 | no | config/reverb.php:85 |  |  |
| REVERB_APP_ACCEPT_CLIENT_EVENTS_FROM | Who may send client events. | no | koel/koel | starts | config/reverb.php:86 | no | config/reverb.php:86 |  |  |
| REVERB_APP_RATE_LIMITING_ENABLED | Rate limit of Reverb. | no | koel/koel | starts | config/reverb.php:88 | no | config/reverb.php:88 |  |  |
| REVERB_APP_RATE_LIMIT_MAX_ATTEMPTS | Attempts of the rate limit. | no | koel/koel | starts | config/reverb.php:89 | no | config/reverb.php:89 |  |  |
| REVERB_APP_RATE_LIMIT_DECAY_SECONDS | Window of the rate limit. | no | koel/koel | starts | config/reverb.php:90 | no | config/reverb.php:90 |  |  |
| REVERB_APP_RATE_LIMIT_TERMINATE | Closes a limited connection. | no | koel/koel | starts | config/reverb.php:91 | no | config/reverb.php:91 |  |  |
| MAIL_FROM_ADDRESS | Sender address. | no | koel/koel | starts | config/mail.php:94 | no | config/mail.php:94 | `[{"where": "template", "at": ".env.example:373", "how": "literal"}]` |  |
| MAIL_FROM_NAME | Sender name. | no | koel/koel | starts | config/mail.php:95 | no | config/mail.php:95 | `[{"where": "template", "at": ".env.example:374", "how": "reference"}]` |  |
| MAIL_MAILER | Mailer. | no | koel/koel | starts, tests | config/mail.php:15 | no | config/mail.php:15 | `[{"where": "template", "at": ".env.example:375", "how": "literal"}, {"where": "script", "at": "phpunit.xml.dist:43", "how": "literal"}]` |  |
| MAIL_HOST | Mail host. | no | koel/koel | starts | config/mail.php:38 | no | config/mail.php:38 | `[{"where": "template", "at": ".env.example:376", "how": "literal"}]` | outgoing e-mail |
| MAIL_PORT | Mail port. | no | koel/koel | starts | config/mail.php:39 | no | config/mail.php:39 | `[{"where": "template", "at": ".env.example:377", "how": "literal"}]` |  |
| MAIL_USERNAME | Mail user. | no | koel/koel | starts | config/mail.php:41 | no |  | `[{"where": "template", "at": ".env.example:378", "how": "literal"}]` | outgoing e-mail |
| MAIL_PASSWORD | Mail password. | yes | koel/koel | starts | config/mail.php:42 | no |  | `[{"where": "template", "at": ".env.example:379", "how": "literal"}]` | outgoing e-mail |
| MAIL_ENCRYPTION | Mail encryption. | no | koel/koel | starts | config/mail.php:40 | no | config/mail.php:40 | `[{"where": "template", "at": ".env.example:380", "how": "literal"}]` |  |
| MAIL_EHLO_DOMAIN | EHLO domain. | no | koel/koel | starts | config/mail.php:44 | no |  |  |  |
| MAIL_SENDMAIL_PATH | Sendmail command. | no | koel/koel | starts | config/mail.php:61 | no | config/mail.php:61 |  |  |
| MAIL_LOG_CHANNEL | Log channel of the log mailer. | no | koel/koel | starts | config/mail.php:66 | no |  |  |  |
| MAILGUN_DOMAIN | Mailgun domain. | no | koel/koel | starts | config/services.php:19 | no |  |  | Mailgun mailer |
| MAILGUN_SECRET | Mailgun key. | yes | koel/koel | starts | config/services.php:20 | no |  |  | Mailgun mailer |
| MANDRILL_SECRET | Mandrill key of the Laravel skeleton; nothing uses it. | yes | koel/koel | starts | config/services.php:24 | no |  |  |  |
| SES_KEY | SES key. | yes | koel/koel | starts | config/services.php:28 | no |  |  | SES mailer |
| SES_SECRET | SES secret. | yes | koel/koel | starts | config/services.php:29 | no |  |  | SES mailer |
| STRIPE_KEY | Stripe key of the Laravel skeleton; nothing uses it. | yes | koel/koel | starts | config/services.php:35 | no |  |  |  |
| STRIPE_SECRET | Stripe secret of the Laravel skeleton; nothing uses it. | yes | koel/koel | starts | config/services.php:36 | no |  |  |  |
| GRAVATAR_URL | Avatar service. | no | koel/koel | starts | config/services.php:55 | no | config/services.php:55 |  |  |
| GRAVATAR_DEFAULT | Default avatar. | no | koel/koel | starts | config/services.php:56 | no | config/services.php:56 |  |  |
| CACHE_DRIVER | Cache store. | no | koel/koel | starts, tests | config/cache.php:15 | no | config/cache.php:15 | `[{"where": "template", "at": ".env.example:393", "how": "literal"}, {"where": "script", "at": "phpunit.xml.dist:21", "how": "literal"}]` |  |
| CACHE_STORE | Cache store of AI embeddings. | no | koel/koel | starts | config/ai.php:36 | no | config/ai.php:36 |  |  |
| SESSION_DRIVER | Session store. | no | koel/koel | starts, tests | config/session.php:18 | no | config/session.php:18 | `[{"where": "template", "at": ".env.example:396", "how": "literal"}, {"where": "script", "at": "phpunit.xml.dist:24", "how": "literal"}]` |  |
| QUEUE_CONNECTION | Queue connection. | no | koel/koel | starts | config/queue.php:15 | no | config/queue.php:15 | `[{"where": "template", "at": ".env.example:395", "how": "literal"}]` |  |
| DB_QUEUE_CONNECTION | Database of the queue. | no | koel/koel | starts | config/queue.php:37 | no |  |  |  |
| DB_QUEUE_TABLE | Table of the queue. | no | koel/koel | starts | config/queue.php:38 | no | config/queue.php:38 |  |  |
| DB_QUEUE | Name of the database queue. | no | koel/koel | starts | config/queue.php:39 | no | config/queue.php:39 |  |  |
| DB_QUEUE_RETRY_AFTER | Retry of the database queue. | no | koel/koel | starts | config/queue.php:40 | no | config/queue.php:40 |  |  |
| BEANSTALKD_QUEUE_HOST | Beanstalkd host. | no | koel/koel | starts | config/queue.php:46 | no | config/queue.php:46 |  |  |
| BEANSTALKD_QUEUE | Beanstalkd queue. | no | koel/koel | starts | config/queue.php:47 | no | config/queue.php:47 |  |  |
| BEANSTALKD_QUEUE_RETRY_AFTER | Beanstalkd retry. | no | koel/koel | starts | config/queue.php:48 | no | config/queue.php:48 |  |  |
| SQS_PREFIX | SQS prefix. | no | koel/koel | starts | config/queue.php:57 | no | config/queue.php:57 |  | SQS queue |
| SQS_QUEUE | SQS queue. | no | koel/koel | starts | config/queue.php:58 | no | config/queue.php:58 |  |  |
| SQS_SUFFIX | SQS suffix. | no | koel/koel | starts | config/queue.php:59 | no |  |  |  |
| REDIS_QUEUE_CONNECTION | Redis connection of the queue. | no | koel/koel | starts | config/queue.php:66 | no | config/queue.php:66 |  |  |
| REDIS_QUEUE | Redis queue. | no | koel/koel | starts | config/queue.php:67 | no | config/queue.php:67 |  |  |
| REDIS_QUEUE_RETRY_AFTER | Redis queue retry. | no | koel/koel | starts | config/queue.php:68 | no | config/queue.php:68 |  |  |
| QUEUE_FAILED_DRIVER | Store of the failed jobs. | no | koel/koel | starts | config/queue.php:104 | no | config/queue.php:104 |  |  |
| LOG_CHANNEL | Log channel. | no | koel/koel | starts | config/logging.php:16 | no | config/logging.php:16 |  |  |
| LOG_SLACK_WEBHOOK_URL | Slack webhook. | yes | koel/koel | starts | config/logging.php:50 | no |  |  | Slack log channel |
| BCRYPT_ROUNDS | Cost of the password hash. | no | koel/koel | starts, tests | config/hashing.php:29 | no | config/hashing.php:29 | `[{"where": "script", "at": "phpunit.xml.dist:17", "how": "literal"}]` |  |
| AUDITING_ENABLED | Audit of the models. | no | koel/koel | starts | config/audit.php:10 | no | config/audit.php:10 |  |  |
| IGNITION_EDITOR | Editor of the error page. | no | koel/koel | debug | config/ignition.php:18 | no | config/ignition.php:18 |  |  |
| IGNITION_THEME | Theme of the error page. | no | koel/koel | debug | config/ignition.php:31 | no | config/ignition.php:31 |  |  |
| IGNITION_SHARING_ENABLED | Sharing of errors. | no | koel/koel | debug | config/ignition.php:45 | no | config/ignition.php:45 |  |  |
| REGISTER_IGNITION_COMMANDS | Commands of the error page package. | no | koel/koel | debug | config/ignition.php:59 | no | config/ignition.php:59 |  |  |
| IGNITION_ENABLE_RUNNABLE_SOLUTIONS | Runnable solutions of the error page. | no | koel/koel | debug | config/ignition.php:87 | no | config/ignition.php:87 |  |  |
| IGNITION_REMOTE_SITES_PATH | Remote path of the sources. | no | koel/koel | debug | config/ignition.php:112 | no | config/ignition.php:112 |  |  |
| IGNITION_LOCAL_SITES_PATH | Local path of the sources. | no | koel/koel | debug | config/ignition.php:113 | no | config/ignition.php:113 |  |  |
| AI_PROVIDER | Default model provider of the package. | no | koel/koel | starts | config/ai.php:15 | no | config/ai.php:15 |  |  |
| ANTHROPIC_API_KEY | Anthropic key; the key of the settings replaces it. | yes | koel/koel | starts, tests | config/ai.php:54 | no |  | `[{"where": "script", "at": "phpunit.xml.dist:31", "how": "empty"}]` |  |
| AZURE_OPENAI_API_KEY | Azure OpenAI key; not a selectable provider. | yes | koel/koel | starts | config/ai.php:59 | no |  |  |  |
| AZURE_OPENAI_URL | Azure OpenAI address. | no | koel/koel | starts | config/ai.php:60 | no |  |  |  |
| AZURE_OPENAI_API_VERSION | Azure OpenAI version. | no | koel/koel | starts | config/ai.php:61 | no | config/ai.php:61 |  |  |
| AZURE_OPENAI_DEPLOYMENT | Azure OpenAI deployment. | no | koel/koel | starts | config/ai.php:62 | no | config/ai.php:62 |  |  |
| AZURE_OPENAI_EMBEDDING_DEPLOYMENT | Azure OpenAI embedding deployment. | no | koel/koel | starts | config/ai.php:63 | no | config/ai.php:63 |  |  |
| COHERE_API_KEY | Cohere key; not a selectable provider. | yes | koel/koel | starts | config/ai.php:68 | no |  |  |  |
| DEEPSEEK_API_KEY | DeepSeek key; the key of the settings replaces it. | yes | koel/koel | starts | config/ai.php:73 | no |  |  |  |
| ELEVENLABS_API_KEY | ElevenLabs key; not a selectable provider. | yes | koel/koel | starts | config/ai.php:78 | no |  |  |  |
| GEMINI_API_KEY | Gemini key; the key of the settings replaces it. | yes | koel/koel | starts, tests | config/ai.php:83 | no |  | `[{"where": "script", "at": "phpunit.xml.dist:32", "how": "empty"}]` |  |
| GROQ_API_KEY | Groq key; the key of the settings replaces it. | yes | koel/koel | starts | config/ai.php:88 | no |  |  |  |
| JINA_API_KEY | Jina key; not a selectable provider. | yes | koel/koel | starts | config/ai.php:93 | no |  |  |  |
| MISTRAL_API_KEY | Mistral key; the key of the settings replaces it. | yes | koel/koel | starts | config/ai.php:98 | no |  |  |  |
| OLLAMA_API_KEY | Ollama key; not a selectable provider. | yes | koel/koel | starts | config/ai.php:103 | no | config/ai.php:103 |  |  |
| OLLAMA_BASE_URL | Ollama address. | no | koel/koel | starts | config/ai.php:104 | no | config/ai.php:104 |  |  |
| OPENAI_API_KEY | OpenAI key; the key of the settings replaces it. | yes | koel/koel | starts, tests | config/ai.php:109 | no |  | `[{"where": "script", "at": "phpunit.xml.dist:30", "how": "empty"}]` |  |
| OPENROUTER_API_KEY | OpenRouter key; the key of the settings replaces it. | yes | koel/koel | starts | config/ai.php:114 | no |  |  |  |
| VOYAGEAI_API_KEY | VoyageAI key; not a selectable provider. | yes | koel/koel | starts | config/ai.php:119 | no |  |  |  |
| XAI_API_KEY | xAI key; the key of the settings replaces it. | yes | koel/koel | starts | config/ai.php:124 | no |  |  |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| koel/koel | Web player | form | authService.login | The default administrator that koel:init creates on an empty database. | resources/assets/js/components/auth/CredentialsLoginForm.vue:96 | app/Services/Auth/AuthenticationService.php:35 | `{"from": "seed", "env": [], "at": "app/Console/Commands/InitCommand.php:219", "user": "admin@koel.dev", "documented_in": "docs/usage/user-management.md:25"}` | Web player, Library browsing, Song playback, Song upload, User invitation, Media path setting |  |
| koel/koel | Web player | form | invitationService.accept | An invited person sets name and password and is signed in. | resources/assets/js/components/invitation/AcceptInvitation.vue:63 | app/Services/UserInvitationService.php:80 | `{"from": "registration", "env": [], "at": "app/Services/UserInvitationService.php:82"}` | Invitation acceptance |  |
| koel/koel | Web player | form | createUser | In demo mode a visitor gets a throw-away account. | app/Http/Controllers/Demo/NewSessionController.php:29 | app/Services/Auth/AuthenticationService.php:35 | `{"from": "seed", "env": ["KOEL_DEMO"], "at": "app/Http/Controllers/Demo/NewSessionController.php:29"}` | Demo session |  |
| koel/koel | Web player | token | me/two-factor-challenge | A code of the authenticator app or a recovery code, for an account with two-factor sign-in. | resources/assets/js/services/authService.ts:42 | app/Services/Auth/AuthenticationService.php:70 | `{"from": "none", "env": [], "at": "app/Services/Auth/TwoFactorAuthenticator.php:29"}` | Second-factor check at sign-in |  |
| koel/koel | Web player | certificate | me/passkey-login | A passkey that a signed-in user registered. | resources/assets/js/services/passkeyService.ts:43 | app/Services/Auth/PasskeyService.php:73 | `{"from": "registration", "env": [], "at": "app/Services/Auth/PasskeyService.php:163"}` | Sign-in with a passkey |  |
| koel/koel | Web player | external provider | /auth/google/redirect | A Google account of the hosted domain; Koel Plus only. | resources/assets/js/components/auth/sso/GoogleLoginButton.vue:21 | app/Http/Controllers/SSO/GoogleCallbackController.php:17 | `{"from": "external", "env": ["SSO_GOOGLE_CLIENT_ID", "SSO_GOOGLE_CLIENT_SECRET", "SSO_GOOGLE_HOSTED_DOMAIN"], "at": "app/Services/UserService.php:56"}` | Sign-in with Google | Google OAuth |
| koel/koel | Web player | external provider | /auth/oidc/redirect | An account of the configured identity provider; Koel Plus only. | resources/assets/js/components/auth/sso/OpenIDLoginButton.vue:56 | app/Http/Controllers/SSO/OpenIDConnectCallbackController.php:17 | `{"from": "external", "env": ["SSO_OIDC_ISSUER", "SSO_OIDC_CLIENT_ID", "SSO_OIDC_CLIENT_SECRET"], "at": "app/Services/UserService.php:56"}` | Sign-in with OpenID Connect | OpenID Connect provider |
| koel/koel | Web player | external provider | tryGetProxyAuthenticatedUserFromRequest | The user that an allowed reverse proxy names in a header; Koel Plus only. | app/Http/Controllers/IndexController.php:20 | app/Services/Auth/ProxyAuthService.php:35 | `{"from": "external", "env": ["PROXY_AUTH_ENABLED", "PROXY_AUTH_USER_HEADER", "PROXY_AUTH_ALLOW_LIST"], "at": "app/Services/Auth/ProxyAuthService.php:38"}` | Sign-in through a reverse proxy | Reverse proxy |
| koel/koel | Web player | basic | alice | The basic-auth user of Caddy in the proxy test. | .github/workflows/test-proxy-auth-e2e.yml:138 |  | `{"from": "fixture", "env": [], "at": ".github/workflows/test-proxy-auth-e2e.yml:138", "user": "alice"}` | Proxy sign-in test | Reverse proxy |
| koel/koel | Remote control | form | <Auth | The same sign-in form in the remote control. | resources/assets/js/remote/App.vue:20 | app/Services/Auth/AuthenticationService.php:35 | `{"from": "seed", "env": [], "at": "app/Console/Commands/InitCommand.php:219", "user": "admin@koel.dev", "documented_in": "docs/usage/user-management.md:25"}` | Remote control of a player |  |
| koel/koel |  | token | me/otp | A one-time token that a signed-in user shows as a QR code. | routes/api.base.php:129 | app/Services/Auth/AuthenticationService.php:157 | `{"from": "none", "env": [], "at": "app/Services/Auth/AuthenticationService.php:149"}` | Sign-in of the mobile app with a QR code |  |
| koel/koel |  | token | getAccessTokenFromRequestUsing | The bearer token of the API; the tests create their users with a factory. | app/Providers/AuthServiceProvider.php:40 | routes/api.base.php:155 | `{"from": "fixture", "env": [], "at": "tests/Helpers.php:11"}` | tests of koel/koel |  |
| koel/koel |  | token | public function handle | A signed address, or an audio token in the query, for streaming and downloads. | app/Http/Middleware/AuthenticateAudioRequests.php:17 | app/Http/Middleware/AuthenticateAudioRequests.php:19 | `{"from": "none", "env": [], "at": "app/Http/Controllers/API/FetchSongPlayUrlController.php:27"}` | Song playback, Song download, Radio playback |  |
| koel/koel |  | api key | AuthenticateSubsonicRequests | The Subsonic API key that every account gets; koel:subsonic:apikey shows it. | routes/subsonic.php:126 | app/Services/Subsonic/Authenticators/ApiKeyAuthenticator.php:27 | `{"from": "seed", "env": [], "at": "app/Observers/UserObserver.php:35"}` | Playback from a Subsonic client |  |
| koel/koel |  | basic | AuthenticateSubsonicRequests | E-mail with the password, or with a salted token, in the query of a Subsonic request. | routes/subsonic.php:126 | app/Services/Subsonic/Authenticators/PasswordAuthenticator.php:23 | `{"from": "seed", "env": [], "at": "app/Console/Commands/InitCommand.php:219", "user": "admin@koel.dev"}` | Playback from a Subsonic client |  |
| koel/koel |  | api key | os.auth | The application key as a query parameter, for the Lambda function. | routes/api.base.php:371 | app/Http/Middleware/ObjectStorageAuthenticate.php:17 | `{"from": "none", "env": ["APP_KEY"], "at": "app/Http/Middleware/ObjectStorageAuthenticate.php:17"}` | Song import from an S3 bucket |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| tests | tests of the server, owned by no node: 456 test files in tests/Feature, tests/Unit and tests/Integration; 407 spec files of the player sit beside its source |
| api-docs, .github (except the workflows), .vscode, .cursor, .junie, .vite-hooks | documentation and editor, agent or commit tooling |
| resources/artifacts | design files that no code reads |
| the remaining routes of each group | a node lists its main routes; every route is in graph.json |
| area comunicazioni | mail is sent only as a step of sign-in, invitation and security flows; there is no messaging between users |
| Rackspace and FTP disks, Mandrill and Stripe keys in config | left from the Laravel skeleton: no driver or package of them is required in composer.json and no code reads them, so they are not nodes |
| Cohere, ElevenLabs, Jina, VoyageAI, Azure OpenAI and Ollama in config/ai.php | the settings accept only the eight providers of AiSettings::PROVIDERS; the defaults for images, audio and reranking are not used by any code found |
| Ray | spatie/laravel-ray is required, but no call to ray() exists |
| Laravel Nightwatch, Ably, Amazon SES, Mailgun and Postmark | declared by a package or a configuration entry only; their driver packages (except Nightwatch) are not required, so no flow crosses them |
| Redis, Memcached, Beanstalkd, SQS and the CDN in flows | alternatives a configuration selects; no flow differs by them |
| Meilisearch configuration | config/scout.php has no meilisearch section; the keys of .env.example reach the package's merged defaults, which are outside the repository |
| Have I Been Pwned in a flow | the call is made by Laravel's password rule in production, not by a line of the project |
| the WebSocket transport of the pages of the demo and the installer check of caches | not modelled as their own flows |
| the plugin hooks (app/Hooks, resources/assets/js/hooks.ts) | the filters and actions are declared and applied, but no code of the repository registers one besides an empty registerHooks.ts |
| the Docker image and the AWS Lambda function | they live in other repositories |

### Of the graph

| what | class |
| --- | --- |
| the config list holds the selectors and switches (30 keys); every other variable (over 180) is in commands.json, environment | not_enumerated |
| 25 routes that apiResource registers have no method in their controller and are not listed: albums store and destroy; albums.songs store, show, update, destroy; artists store and destroy; artists.albums and artists.songs store, show, update, destroy; songs store; playlist-folders show; playlist-folders.playlists index, show, update; playlists show; playlists.songs show and update; stations show | registered_without_handler |
| about 505 event bindings in the Vue templates (click, submit, change, key and drag handlers); the actions listed are the 43 that submit a form, start a sign-in, upload or drive the remote control | not_enumerated |
| 863 test files (456 of PHPUnit, 407 of Vitest) are given as four folders with counts | not_enumerated |
| the routes of subsonic.php are built in a loop from an array: the at line is the endpoint's line of the array, the registration is line 129 | computed_route |
| the api and web route files are loaded with a name built from the X-Api-Version header (routes/api.{version}.php); only the base files exist in the repository | computed_route |
| four routes exist only with a configuration value: download-url and download/songs, youtube/search, itunes/song | conditional_route |
| the front end sends every path relative to window.KOEL.base_url + api, a value of the served page: the join to a route holds by method and path | address_from_environment |
| the signed play, download and radio addresses come from the server as an opaque address: the browser's call to /play, /download/songs and /radio/stream after it has no path of its own in the code (the unsigned play address has one) | indirect_call |
| the e-mail confirmation posts a path read from the link | indirect_call |
| routes with no caller in the repository: interaction/like and batch (deprecated), songs/favorites, queue/state GET, playlists index, invitations are called by other clients, lastfm/session-key, me/otp (mobile app), os/s3/song (Lambda), user alias of users, album/{album}/thumbnail, every Subsonic route | no_caller |
| the encyclopedia, storage, streaming and broadcast targets are bound at run time from the configuration; a call through Storage::disk or broadcast() reaches the service the variables select | runtime_binding |
| the model provider is chosen by a method name built from the setting (create{Driver}Driver) | dynamic_dispatch |
| the AI tools are found by reading the folder app/Ai/Tools at run time | dynamic_dispatch |
| Meilisearch, Nightwatch and Sentry read their variables in their packages' own configuration, which is not in the repository | outside_repository |
| the S3 client binding of ObjectStorageServiceProvider reads config('aws.credentials'), and no config/aws.php exists: it returns null | dead_binding |
| the actions and filters of app/Hooks and resources/assets/js/hooks.ts have no registration in the repository | extension_point |
| two modules share the root: the composer module and the npm module; the tests, docs and scripts are attributed by the manifest that declares their command | shared_root |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| koel | Web player, Remote control and Documentation site have no browser tests | the Vitest tests run in jsdom; the only end-to-end workflow checks the proxy sign-in with curl | no_ui_tests |
| koel | the documentation site has no tests | docs holds pages and a VitePress theme; check-frontmatter.sh is a check of the pages that nothing calls | no_tests |
| koel/koel | no debug configuration | no Xdebug setting or launch configuration is in the repository, and attaching to PHP needs an extension that the project does not name | no_debug |
| koel | no debug configuration | the front end runs in the browser and .vscode has no launch.json | no_debug |
| koel | port of the Vite development server and of vitepress preview | no file names them; the documentation gives 5173 for vitepress dev only | port_not_declared |
| koel/koel | composer cs, cs:fix, lint, analyze; the MCP server php artisan boost:mcp; php artisan koel:release and the other koel commands of maintenance | format, lint, static analysis, agent tooling, release and administration are none of the five kinds | other_kind |
| koel | check, check:fix, typecheck, the commit hooks (vp staged, commitlint), docs/.vitepress/check-frontmatter.sh, and dev, which only prints that it was removed | format, lint, types and commit checks are none of the five kinds | other_kind |
| koel/koel | the archive and draft-release steps of release.yml, and the license deactivation of the proxy test | release and cleanup | other_kind |
| koel/koel | password of the default administrator, app/Models/User.php:110 | a constant of the code, printed by the installer and written in the documentation | secret_in_source |
| koel/koel | password of the demo accounts, app/Models/User.php:111 | a constant of the code | secret_in_source |
| koel/koel | database passwords of the test containers, .github/workflows/test-backend-mariadb.yml:39, :40, :54 and .github/workflows/test-backend-pgsql.yml:39, :53 | written in the workflow | secret_in_source |
| koel/koel | basic-auth password of the proxy test, .github/workflows/test-proxy-auth-e2e.yml:182 | written in the workflow | secret_in_source |
| koel/koel | application key and integration keys of the tests, phpunit.xml.dist:19, :33, :34, :38 | written in the test configuration | secret_in_source |
| koel/koel | Koel Plus features (cloud storage, single sign-on, collaboration, assistant, events, themes) need a license of Lemon Squeezy; the proxy test needs KOEL_PLUS_LICENSE_KEY | the license is validated by the service | external_account_required |
| koel/koel | Last.fm, Spotify, YouTube, Ticketmaster, IPinfo, Pusher, Dropbox, S3, Google, the OpenID Connect provider and the model providers need their own accounts | each feature is off without its keys | external_account_required |
| koel/koel | no local account for Google, OpenID Connect, two-factor and passkey sign-in | they need a person, a device or a third party | no_test_account |
| koel/koel | the Docker image, the AWS Lambda function and the mobile apps | other repositories; the documentation names them | outside_repository |
| koel/koel | the standalone binary (./koel php-server) and the FrankenPHP run | programs built or installed elsewhere; only documentation starts them | outside_repository |
| koel/koel | SFTP_PORT, SQS_PUBLIC_KEY, SQS_SECRET_KEY, SQS_QUEUE_PREFIX, SQS_QUEUE_NAME, SQS_QUEUE_REGION, SESSION_LIFETIME and FILESYSTEM_DISK in .env.example; QUEUE_DRIVER and CACHE_MEDIA in phpunit.xml.dist | they are set, but no configuration file of the repository reads them | not_established |
| koel/koel | variables of the framework and of packages without a file here (Nightwatch, Ray, Sentry beyond its DSN, Laravel itself) | they are read in the packages, which are not in the repository | not_established |
| koel/koel | whether php artisan dev also starts a log viewer or other processes | the command is the framework's; the project registers only vp dev, and the documentation says web server, queue worker and Vite | not_established |
