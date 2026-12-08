# Jellyfin (`jellyfin`)

Written by `python tests/references/case_pages.py` from the references in `examples/jellyfin/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/jellyfin/jellyfin |
| commit | 07bcec2e1f4e835bc3a667c856dd444ec46b4611 |
| licence | GPL-2.0 |
| why | large .NET media server of 43 projects: ASP.NET Core enters through the Web SDK, a framework reference and a single package, and the services are metadata APIs named in provider code |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 252 |
| flows | 91 |
| flow steps | 437 |
| modules | 43 |
| entry points | 599 |
| routes joined to callers | 139 |
| external calls | 77 |
| stores | 49 |
| declared commands | 59 |
| proposed commands | 2 |
| environment variables | 42 |
| of which secret | 7 |
| logins | 5 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | where | evidence | routes | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Jellyfin | altro |  |  |  | The whole media server: one .NET process that indexes a person's media folders, enriches them with metadata, transcodes and streams them, and serves every client over HTTP and WebSocket. | . | `[{"at": "Jellyfin.Server/Jellyfin.Server.csproj:9", "has": "<AssemblyName>jellyfin</AssemblyName>"}]` |  |  |  |  |  |  |  |
| HTTP API | servizio o API |  | Jellyfin | Server machine | The ASP.NET Core application on Kestrel: the controllers, the middleware, the WebSocket and the API documentation. | Jellyfin.Api, Jellyfin.Server/Startup.cs, Jellyfin.Server/Extensions, Jellyfin.Server/Filters, Jellyfin.Server/HealthChecks, Jellyfin.Server/Configuration/CorsPolicyProvider.cs, Jellyfin.Server/wwwroot, MediaBrowser.Providers/Plugins/Tmdb/Api | `[{"at": "Jellyfin.Server/Startup.cs:250", "has": "endpoints.MapControllers()"}]` |  |  |  |  |  |  |  |
| Server process | altro |  | Jellyfin | Server machine | The executable: it reads the options, builds the services, runs the migrations, starts and stops the web host. | Jellyfin.Server/Program.cs, Jellyfin.Server/CoreAppHost.cs, Jellyfin.Server/StartupOptions.cs, Jellyfin.Server/Helpers, Jellyfin.Server/Migrations, Jellyfin.Server/ServerSetupApp, Jellyfin.Server/Resources, Jellyfin.Server/Properties, Emby.Server.Implementations/ApplicationHost.cs, Emby.Server.Implementations/AppBase, Emby.Server.Implementations/Configuration, Emby.Server.Implementations/ServerApplicationPaths.cs, Emby.Server.Implementations/SystemManager.cs, Emby.Server.Implementations/Localization, Jellyfin.Server.Implementations/FullSystemBackup, Jellyfin.Server.Implementations/StorageHelpers, Emby.Server.Implementations/Serialization, Emby.Server.Implementations/Cryptography, Emby.Server.Implementations/Branding | `[{"at": "Jellyfin.Server/Program.cs:72", "has": "public static Task Main"}]` |  |  |  |  |  |  |  |
| Accounts and access | autenticazione |  | Jellyfin |  | Users, passwords, permissions, devices and the tokens they carry, API keys and Quick Connect. | Jellyfin.Server.Implementations/Users, Jellyfin.Server.Implementations/Security, Jellyfin.Server.Implementations/Devices, Emby.Server.Implementations/QuickConnect, Emby.Server.Implementations/HttpServer/Security, Jellyfin.Api/Auth | `[{"at": "Jellyfin.Api/Auth/CustomAuthenticationHandler.cs:48", "has": "_authService.Authenticate(Request)"}]` |  |  |  |  |  |  |  |
| Library | funzionalità |  | Jellyfin |  | The catalogue of the person's media: it resolves files into items, stores them, queries them and groups them. | Emby.Server.Implementations/Library, Emby.Server.Implementations/Collections, Emby.Server.Implementations/Playlists, Emby.Server.Implementations/Images, Emby.Server.Implementations/Sorting, Emby.Server.Implementations/TV, Emby.Server.Implementations/Dto, Emby.Server.Implementations/Data, Emby.Naming, Jellyfin.Server.Implementations/Item | `[{"at": "Emby.Server.Implementations/Library/LibraryManager.cs:1417", "has": "ValidateMediaLibraryInternal"}]` |  |  |  |  |  |  |  |
| Library monitor | funzionalità |  | Jellyfin |  | Watches the media folders while the server runs and tells the clients what changed in the library. | Emby.Server.Implementations/IO, Emby.Server.Implementations/EntryPoints/LibraryChangedNotifier.cs | `[{"at": "Emby.Server.Implementations/IO/LibraryMonitor.cs:20", "has": "class LibraryMonitor"}]` |  |  |  |  |  |  |  |
| Metadata | funzionalità |  | Jellyfin |  | Collects titles, descriptions, people, images and technical data of the items from files and from the metadata services. | MediaBrowser.Providers, MediaBrowser.LocalMetadata, MediaBrowser.XbmcMetadata, Emby.Photos | `[{"at": "MediaBrowser.Providers/Manager/ProviderManager.cs:1136", "has": "QueueRefresh"}]` |  |  |  |  |  |  |  |
| Media encoding | funzionalità |  | Jellyfin |  | Everything that runs FFmpeg: probing, transcoding, HLS, subtitles, attachments, chapter images, trickplay tiles, keyframes. | MediaBrowser.MediaEncoding, src/Jellyfin.MediaEncoding.Hls, src/Jellyfin.MediaEncoding.Keyframes, Jellyfin.Server.Implementations/Trickplay, Jellyfin.Server.Implementations/MediaSegments, Emby.Server.Implementations/Chapters, MediaBrowser.Controller/MediaEncoding | `[{"at": "MediaBrowser.MediaEncoding/Transcoding/TranscodeManager.cs:371", "has": "StartFfMpeg"}]` |  |  |  |  |  |  |  |
| Image processing | funzionalità |  | Jellyfin |  | Resizes, converts and caches the images the clients ask for. | src/Jellyfin.Drawing, src/Jellyfin.Drawing.Skia | `[{"at": "src/Jellyfin.Drawing/ImageProcessor.cs:204", "has": "_imageEncoder.EncodeImage"}]` |  |  |  |  |  |  |  |
| Live TV | funzionalità |  | Jellyfin |  | Tuners, channels, programme guide, recordings and internet channels. | src/Jellyfin.LiveTv | `[{"at": "src/Jellyfin.LiveTv/Extensions/LiveTvServiceCollectionExtensions.cs:33", "has": "AddSingleton"}]` |  |  |  |  |  |  |  |
| Sessions | funzionalità |  | Jellyfin |  | Who is connected and what each session plays, remote control, watching together, events and the activity log. | Emby.Server.Implementations/Session, Emby.Server.Implementations/SyncPlay, Emby.Server.Implementations/EntryPoints/UserDataChangeNotifier.cs, Jellyfin.Server.Implementations/Activity, Jellyfin.Server.Implementations/Events | `[{"at": "Emby.Server.Implementations/Session/SessionManager.cs:765", "has": "OnPlaybackStart"}]` |  |  |  |  |  |  |  |
| Plugins | funzionalità |  | Jellyfin |  | Loads the plugins from disk and installs, updates and removes them from the configured repositories. | Emby.Server.Implementations/Plugins, Emby.Server.Implementations/Updates | `[{"at": "Emby.Server.Implementations/Plugins/PluginManager.cs:140", "has": "LoadFromAssemblyPath"}]` |  |  |  |  |  |  |  |
| Scheduled tasks | funzionalità |  | Jellyfin |  | The task manager and the twenty jobs it runs on a trigger (start, interval, daily, weekly) or when an administrator asks. | Emby.Server.Implementations/ScheduledTasks, MediaBrowser.Providers/Lyric/LyricScheduledTask.cs, MediaBrowser.Providers/MediaInfo/SubtitleScheduledTask.cs, MediaBrowser.Providers/Plugins/Tmdb/TV/TmdbUpcomingEpisodesTask.cs, MediaBrowser.Providers/Trickplay, src/Jellyfin.LiveTv/Channels/RefreshChannelsScheduledTask.cs, src/Jellyfin.LiveTv/Guide/RefreshGuideScheduledTask.cs, src/Jellyfin.MediaEncoding.Hls/ScheduledTasks | `[{"at": "Emby.Server.Implementations/ApplicationHost.cs:424", "has": "AddTasks(GetExports<IScheduledTask>"}]` |  |  |  |  |  |  |  |
| Networking | funzionalità |  | Jellyfin |  | Bind addresses, local and remote network rules, outgoing connections and the discovery of the server on the network. | src/Jellyfin.Networking | `[{"at": "src/Jellyfin.Networking/AutoDiscoveryHost.cs:20", "has": "class AutoDiscoveryHost"}]` |  |  |  |  |  |  |  |
| Database | database |  | Jellyfin | Data folder | The SQLite database jellyfin.db, reached through Entity Framework Core. | src/Jellyfin.Database, Jellyfin.Server.Implementations/DbConfiguration | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Providers.Sqlite/SqliteDatabaseProvider.cs:66", "has": "jellyfin.db"}, {"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:84", "has": "DbSet<User> Users"}]` |  |  |  |  |  |  |  |
| Shared libraries | altro |  | Jellyfin |  | The models, interfaces and base classes the server and its plugins share; some are published as NuGet packages. | MediaBrowser.Model, MediaBrowser.Common, MediaBrowser.Controller, Jellyfin.Data, src/Jellyfin.Extensions, Jellyfin.Server.Implementations/Extensions, Emby.Server.Implementations/Devices | `[{"at": "bump_version:27", "has": "MediaBrowser.Model/MediaBrowser.Model.csproj"}]` |  |  |  |  |  |  |  |
| Web client | applicazione | unseen | Jellyfin | Browser | The web application a person opens in the browser; the server hosts its static files and answers its calls. |  | `[{"at": "Jellyfin.Server/Startup.cs:217", "has": "RequestPath = \"/web\""}]` | github.com/jellyfin/jellyfin-web; its built files sit in the folder given by --webdir or JELLYFIN_WEB_DIR and are served under /web | Jellyfin.Server/Startup.cs:214, README.md:77 |  |  |  |  |  |
| Automated tests | altro |  | Jellyfin |  | Seventeen xUnit projects, one of them starting the whole server in process. | tests | `[{"at": "Jellyfin.slnx:26", "has": "tests/Jellyfin.Api.Tests"}]` |  |  |  |  |  |  |  |
| Fuzz tests | altro |  | Jellyfin |  | Two SharpFuzz harnesses driven by AFL++. | fuzz | `[{"at": "fuzz/Jellyfin.Api.Fuzz/fuzz.sh:11", "has": "afl-fuzz"}]` |  |  |  |  |  |  |  |
| Code analyzers | altro |  | Jellyfin |  | The project's own Roslyn analyzer, applied to every project in a Debug build. | src/Jellyfin.CodeAnalysis | `[{"at": "Directory.Build.props:25", "has": "Jellyfin.CodeAnalysis.csproj"}]` |  |  |  |  |  |  |  |
| Continuous integration | altro |  | Jellyfin | Github Actions | The workflows that test, check, describe and version the server. | .github/workflows, bump_version | `[{"at": ".github/workflows/ci-tests.yml:31", "has": "dotnet test Jellyfin.slnx"}]` |  |  |  |  |  |  |  |
| Activity log routes | servizio o API |  | HTTP API |  | Reads the activity log; administrators only. | Jellyfin.Api/Controllers/ActivityLogController.cs | `[{"at": "Jellyfin.Api/Controllers/ActivityLogController.cs:20", "has": "System/ActivityLog"}]` |  |  | GET /System/ActivityLog/Entries |  |  |  |  |
| API key routes | servizio o API |  | HTTP API |  | Lists, creates and revokes the API keys. | Jellyfin.Api/Controllers/ApiKeyController.cs | `[{"at": "Jellyfin.Api/Controllers/ApiKeyController.cs:18", "has": "[Route(\"Auth\")]"}]` |  |  | GET /Auth/Keys, POST /Auth/Keys, DELETE /Auth/Keys/{key} |  |  |  |  |
| Artists routes | servizio o API |  | HTTP API |  | Lists artists and album artists. | Jellyfin.Api/Controllers/ArtistsController.cs | `[{"at": "Jellyfin.Api/Controllers/ArtistsController.cs:26", "has": "[Route(\"Artists\")]"}]` |  |  | GET /Artists, GET /Artists/AlbumArtists, GET /Artists/{name} |  |  |  |  |
| Audio routes | servizio o API |  | HTTP API |  | Streams a track, as it is or transcoded progressively. | Jellyfin.Api/Controllers/AudioController.cs | `[{"at": "Jellyfin.Api/Controllers/AudioController.cs:88", "has": "{itemId}/stream"}]` |  |  | GET /Audio/{itemId}/stream, HEAD /Audio/{itemId}/stream, GET /Audio/{itemId}/stream.{container}, HEAD /Audio/{itemId}/stream.{container} |  |  |  |  |
| Backup routes | servizio o API |  | HTTP API |  | Creates, lists and restores backups. | Jellyfin.Api/Controllers/BackupController.cs | `[{"at": "Jellyfin.Api/Controllers/BackupController.cs:42", "has": "[HttpPost(\"Create\")]"}]` |  |  | POST /Backup/Create, POST /Backup/Restore, GET /Backup, GET /Backup/Manifest |  |  |  |  |
| Branding routes | servizio o API |  | HTTP API |  | Gives the branding options and the custom CSS. | Jellyfin.Api/Controllers/BrandingController.cs | `[{"at": "Jellyfin.Api/Controllers/BrandingController.cs:30", "has": "Configuration"}]` |  |  | GET /Branding/Configuration, GET /Branding/Css, GET /Branding/Css.css |  |  |  |  |
| Channels routes | servizio o API |  | HTTP API |  | The internet channels that plugins offer and their items. | Jellyfin.Api/Controllers/ChannelsController.cs | `[{"at": "Jellyfin.Api/Controllers/ChannelsController.cs:119", "has": "{channelId}/Items"}]` |  |  | GET /Channels, GET /Channels/Features, GET /Channels/{channelId}/Features, GET /Channels/{channelId}/Items, GET /Channels/Items/Latest |  |  |  |  |
| Client log routes | servizio o API |  | HTTP API |  | Takes a log document a client sends. | Jellyfin.Api/Controllers/ClientLogController.cs | `[{"at": "Jellyfin.Api/Controllers/ClientLogController.cs:45", "has": "[HttpPost(\"Document\")]"}]` |  |  | POST /ClientLog/Document |  |  |  |  |
| Collections routes | servizio o API |  | HTTP API |  | Creates collections and changes their items. | Jellyfin.Api/Controllers/CollectionController.cs | `[{"at": "Jellyfin.Api/Controllers/CollectionController.cs:20", "has": "[Route(\"Collections\")]"}]` |  |  | POST /Collections, POST /Collections/{collectionId}/Items, DELETE /Collections/{collectionId}/Items |  |  |  |  |
| Configuration routes | servizio o API |  | HTTP API |  | Reads and replaces the server configuration and its named parts. | Jellyfin.Api/Controllers/ConfigurationController.cs | `[{"at": "Jellyfin.Api/Controllers/ConfigurationController.cs:62", "has": "[HttpPost(\"Configuration\")]"}]` |  |  | GET /System/Configuration, POST /System/Configuration, GET /System/Configuration/{key}, POST /System/Configuration/{key}, GET /System/Configuration/MetadataOptions/Default, POST /System/Configuration/Branding |  |  |  |  |
| Dashboard routes | servizio o API |  | HTTP API |  | Lists and serves the configuration pages embedded in the plugins. | Jellyfin.Api/Controllers/DashboardController.cs | `[{"at": "Jellyfin.Api/Controllers/DashboardController.cs:73", "has": "web/ConfigurationPage"}]` |  |  | GET /web/ConfigurationPages, GET /web/ConfigurationPage |  |  |  |  |
| Devices routes | servizio o API |  | HTTP API |  | Lists, renames and removes the devices that signed in. | Jellyfin.Api/Controllers/DevicesController.cs | `[{"at": "Jellyfin.Api/Controllers/DevicesController.cs:125", "has": "[HttpDelete]"}]` |  |  | GET /Devices, GET /Devices/Info, GET /Devices/Options, POST /Devices/Options, DELETE /Devices |  |  |  |  |
| Display preferences routes | servizio o API |  | HTTP API |  | Reads and saves how a user sees each view. | Jellyfin.Api/Controllers/DisplayPreferencesController.cs | `[{"at": "Jellyfin.Api/Controllers/DisplayPreferencesController.cs:112", "has": "{displayPreferencesId}"}]` |  |  | GET /DisplayPreferences/{displayPreferencesId}, POST /DisplayPreferences/{displayPreferencesId} |  |  |  |  |
| HLS streaming routes | servizio o API |  | HTTP API |  | HLS master, variant and live playlists and the segments, transcoded on demand. | Jellyfin.Api/Controllers/DynamicHlsController.cs | `[{"at": "Jellyfin.Api/Controllers/DynamicHlsController.cs:404", "has": "master.m3u8"}]` |  |  | GET /Videos/{itemId}/live.m3u8, GET /Videos/{itemId}/master.m3u8, HEAD /Videos/{itemId}/master.m3u8, GET /Audio/{itemId}/master.m3u8, HEAD /Audio/{itemId}/master.m3u8, GET /Videos/{itemId}/main.m3u8, GET /Audio/{itemId}/main.m3u8, GET /Videos/{itemId}/hls1/{playlistId}/{segmentId}.{container}, GET /Audio/{itemId}/hls1/{playlistId}/{segmentId}.{container} |  |  |  |  |
| Environment routes | servizio o API |  | HTTP API |  | Browses the drives and folders of the server machine, for setup. | Jellyfin.Api/Controllers/EnvironmentController.cs | `[{"at": "Jellyfin.Api/Controllers/EnvironmentController.cs:48", "has": "DirectoryContents"}]` |  |  | GET /Environment/DirectoryContents, POST /Environment/ValidatePath, GET /Environment/Drives, GET /Environment/ParentPath, GET /Environment/DefaultDirectoryBrowser |  |  |  |  |
| Filters routes | servizio o API |  | HTTP API |  | The genres, tags, years and ratings a list can be filtered by. | Jellyfin.Api/Controllers/FilterController.cs | `[{"at": "Jellyfin.Api/Controllers/FilterController.cs:53", "has": "Items/Filters"}]` |  |  | GET /Items/Filters, GET /Items/Filters2 |  |  |  |  |
| Genres routes | servizio o API |  | HTTP API |  | Lists the genres. | Jellyfin.Api/Controllers/GenresController.cs | `[{"at": "Jellyfin.Api/Controllers/GenresController.cs:162", "has": "{genreName}"}]` |  |  | GET /Genres, GET /Genres/{genreName} |  |  |  |  |
| HLS segment routes | servizio o API |  | HTTP API |  | Legacy HLS segments and the stop of a running transcode. | Jellyfin.Api/Controllers/HlsSegmentController.cs | `[{"at": "Jellyfin.Api/Controllers/HlsSegmentController.cs:103", "has": "Videos/ActiveEncodings"}]` |  |  | GET /Audio/{itemId}/hls/{segmentId}/stream.mp3, GET /Audio/{itemId}/hls/{segmentId}/stream.aac, GET /Videos/{itemId}/hls/{playlistId}/stream.m3u8, DELETE /Videos/ActiveEncodings, GET /Videos/{itemId}/hls/{playlistId}/{segmentId}.{segmentContainer} |  |  |  |  |
| Images routes | servizio o API |  | HTTP API |  | Serves, uploads and deletes the images of items, people, studios, genres and users, and the splash screen. | Jellyfin.Api/Controllers/ImageController.cs | `[{"at": "Jellyfin.Api/Controllers/ImageController.cs:552", "has": "Items/{itemId}/Images/{imageType}"}]` |  |  | POST /UserImage, POST /Users/{userId}/Images/{imageType}, POST /Users/{userId}/Images/{imageType}/{index}, DELETE /UserImage, DELETE /Users/{userId}/Images/{imageType}, DELETE /Users/{userId}/Images/{imageType}/{index}, DELETE /Items/{itemId}/Images/{imageType}, DELETE /Items/{itemId}/Images/{imageType}/{imageIndex}, POST /Items/{itemId}/Images/{imageType}, POST /Items/{itemId}/Images/{imageType}/{imageIndex}, POST /Items/{itemId}/Images/{imageType}/{imageIndex}/Index, GET /Items/{itemId}/Images, GET /Items/{itemId}/Images/{imageType}, HEAD /Items/{itemId}/Images/{imageType}, GET /Items/{itemId}/Images/{imageType}/{imageIndex}, HEAD /Items/{itemId}/Images/{imageType}/{imageIndex}, GET /Items/{itemId}/Images/{imageType}/{imageIndex}/{tag}/{format}/{maxWidth}/{maxHeight}/{percentPlayed}/{unplayedCount}, HEAD /Items/{itemId}/Images/{imageType}/{imageIndex}/{tag}/{format}/{maxWidth}/{maxHeight}/{percentPlayed}/{unplayedCount}, GET /Artists/{name}/Images/{imageType}/{imageIndex}, HEAD /Artists/{name}/Images/{imageType}/{imageIndex}, GET /Genres/{name}/Images/{imageType}, HEAD /Genres/{name}/Images/{imageType}, GET /Genres/{name}/Images/{imageType}/{imageIndex}, HEAD /Genres/{name}/Images/{imageType}/{imageIndex}, GET /MusicGenres/{name}/Images/{imageType}, HEAD /MusicGenres/{name}/Images/{imageType}, GET /MusicGenres/{name}/Images/{imageType}/{imageIndex}, HEAD /MusicGenres/{name}/Images/{imageType}/{imageIndex}, GET /Persons/{name}/Images/{imageType}, HEAD /Persons/{name}/Images/{imageType}, GET /Persons/{name}/Images/{imageType}/{imageIndex}, HEAD /Persons/{name}/Images/{imageType}/{imageIndex}, GET /Studios/{name}/Images/{imageType}, HEAD /Studios/{name}/Images/{imageType}, GET /Studios/{name}/Images/{imageType}/{imageIndex}, HEAD /Studios/{name}/Images/{imageType}/{imageIndex}, GET /UserImage, HEAD /UserImage, GET /Users/{userId}/Images/{imageType}, HEAD /Users/{userId}/Images/{imageType}, GET /Users/{userId}/Images/{imageType}/{imageIndex}, HEAD /Users/{userId}/Images/{imageType}/{imageIndex}, GET /Branding/Splashscreen, POST /Branding/Splashscreen, DELETE /Branding/Splashscreen |  |  |  |  |
| Instant mix routes | servizio o API |  | HTTP API |  | Builds a mix of tracks from a song, album, artist, playlist or genre. | Jellyfin.Api/Controllers/InstantMixController.cs | `[{"at": "Jellyfin.Api/Controllers/InstantMixController.cs:277", "has": "Items/{itemId}/InstantMix"}]` |  |  | GET /Songs/{itemId}/InstantMix, GET /Albums/{itemId}/InstantMix, GET /Playlists/{itemId}/InstantMix, GET /MusicGenres/{name}/InstantMix, GET /Artists/{itemId}/InstantMix, GET /Items/{itemId}/InstantMix, GET /Artists/InstantMix, GET /MusicGenres/InstantMix |  |  |  |  |
| Item lookup routes | servizio o API |  | HTTP API |  | Searches the metadata services by hand and applies the chosen result. | Jellyfin.Api/Controllers/ItemLookupController.cs | `[{"at": "Jellyfin.Api/Controllers/ItemLookupController.cs:88", "has": "Items/RemoteSearch/Movie"}]` |  |  | GET /Items/{itemId}/ExternalIdInfos, POST /Items/RemoteSearch/Movie, POST /Items/RemoteSearch/Trailer, POST /Items/RemoteSearch/MusicVideo, POST /Items/RemoteSearch/Series, POST /Items/RemoteSearch/BoxSet, POST /Items/RemoteSearch/MusicArtist, POST /Items/RemoteSearch/MusicAlbum, POST /Items/RemoteSearch/Person, POST /Items/RemoteSearch/Book, POST /Items/RemoteSearch/Apply/{itemId} |  |  |  |  |
| Item refresh routes | servizio o API |  | HTTP API |  | Queues the refresh of one item's metadata. | Jellyfin.Api/Controllers/ItemRefreshController.cs | `[{"at": "Jellyfin.Api/Controllers/ItemRefreshController.cs:58", "has": "{itemId}/Refresh"}]` |  |  | POST /Items/{itemId}/Refresh |  |  |  |  |
| Item update routes | servizio o API |  | HTTP API |  | Edits the metadata and the content type of an item. | Jellyfin.Api/Controllers/ItemUpdateController.cs | `[{"at": "Jellyfin.Api/Controllers/ItemUpdateController.cs:72", "has": "Items/{itemId}"}]` |  |  | POST /Items/{itemId}, GET /Items/{itemId}/MetadataEditor, POST /Items/{itemId}/ContentType |  |  |  |  |
| Items routes | servizio o API |  | HTTP API |  | Queries the library, the items to resume and the user data of an item. | Jellyfin.Api/Controllers/ItemsController.cs | `[{"at": "Jellyfin.Api/Controllers/ItemsController.cs:171", "has": "[HttpGet(\"Items\")]"}]` |  |  | GET /Items, GET /Users/{userId}/Items, GET /UserItems/Resume, GET /Users/{userId}/Items/Resume, GET /UserItems/{itemId}/UserData, GET /Users/{userId}/Items/{itemId}/UserData, POST /UserItems/{itemId}/UserData, POST /Users/{userId}/Items/{itemId}/UserData |  |  |  |  |
| Library routes | servizio o API |  | HTTP API |  | Scan, deletion, download, theme media, similar items and notices of changed media. | Jellyfin.Api/Controllers/LibraryController.cs | `[{"at": "Jellyfin.Api/Controllers/LibraryController.cs:337", "has": "Library/Refresh"}]` |  |  | GET /Items/{itemId}/File, GET /Items/{itemId}/ThemeSongs, GET /Items/{itemId}/ThemeVideos, GET /Items/{itemId}/ThemeMedia, POST /Library/Refresh, DELETE /Items/{itemId}, DELETE /Items, GET /Items/Counts, GET /Items/{itemId}/Ancestors, GET /Library/PhysicalPaths, GET /Library/MediaFolders, POST /Library/Series/Added, POST /Library/Series/Updated, POST /Library/Movies/Added, POST /Library/Movies/Updated, POST /Library/Media/Updated, GET /Items/{itemId}/Download, GET /Items/{itemId}/Collections, GET /Artists/{itemId}/Similar, GET /Items/{itemId}/Similar, GET /Albums/{itemId}/Similar, GET /Shows/{itemId}/Similar, GET /Movies/{itemId}/Similar, GET /Trailers/{itemId}/Similar, GET /Libraries/AvailableOptions |  |  |  |  |
| Library structure routes | servizio o API |  | HTTP API |  | Adds, renames and removes libraries and their folders. | Jellyfin.Api/Controllers/LibraryStructureController.cs | `[{"at": "Jellyfin.Api/Controllers/LibraryStructureController.cs:35", "has": "Library/VirtualFolders"}]` |  |  | GET /Library/VirtualFolders, POST /Library/VirtualFolders, DELETE /Library/VirtualFolders, POST /Library/VirtualFolders/Name, POST /Library/VirtualFolders/Paths, POST /Library/VirtualFolders/Paths/Update, DELETE /Library/VirtualFolders/Paths, POST /Library/VirtualFolders/LibraryOptions |  |  |  |  |
| Live TV routes | servizio o API |  | HTTP API |  | Channels, guide, timers, recordings, tuners and listings providers. | Jellyfin.Api/Controllers/LiveTvController.cs | `[{"at": "Jellyfin.Api/Controllers/LiveTvController.cs:41", "has": "class LiveTvController"}]` |  |  | GET /LiveTv/Info, GET /LiveTv/Channels, GET /LiveTv/Channels/{channelId}, GET /LiveTv/Recordings, GET /LiveTv/Recordings/Series, GET /LiveTv/Recordings/Groups, GET /LiveTv/Recordings/Folders, GET /LiveTv/Recordings/{recordingId}, POST /LiveTv/Tuners/{tunerId}/Reset, GET /LiveTv/Timers/{timerId}, GET /LiveTv/Timers/Defaults, GET /LiveTv/Timers, GET /LiveTv/Programs, POST /LiveTv/Programs, GET /LiveTv/Programs/Recommended, GET /LiveTv/Programs/{programId}, DELETE /LiveTv/Recordings/{recordingId}, DELETE /LiveTv/Timers/{timerId}, POST /LiveTv/Timers/{timerId}, POST /LiveTv/Timers, GET /LiveTv/SeriesTimers/{timerId}, GET /LiveTv/SeriesTimers, DELETE /LiveTv/SeriesTimers/{timerId}, POST /LiveTv/SeriesTimers/{timerId}, POST /LiveTv/SeriesTimers, GET /LiveTv/GuideInfo, POST /LiveTv/TunerHosts, DELETE /LiveTv/TunerHosts, GET /LiveTv/ListingProviders/Default, POST /LiveTv/ListingProviders, DELETE /LiveTv/ListingProviders, GET /LiveTv/ListingProviders/Lineups, GET /LiveTv/ListingProviders/SchedulesDirect/Countries, GET /LiveTv/ChannelMappingOptions, POST /LiveTv/ChannelMappings, GET /LiveTv/TunerHosts/Types, GET /LiveTv/Tuners/Discvover, GET /LiveTv/Tuners/Discover, GET /LiveTv/LiveRecordings/{recordingId}/stream, GET /LiveTv/LiveStreamFiles/{streamId}/stream.{container} |  |  |  |  |
| Localization routes | servizio o API |  | HTTP API |  | Cultures, countries, parental ratings and languages. | Jellyfin.Api/Controllers/LocalizationController.cs | `[{"at": "Jellyfin.Api/Controllers/LocalizationController.cs:66", "has": "ParentalRatings"}]` |  |  | GET /Localization/Cultures, GET /Localization/Countries, GET /Localization/ParentalRatings, GET /Localization/Options |  |  |  |  |
| Lyrics routes | servizio o API |  | HTTP API |  | Reads, uploads, searches and deletes the lyrics of a track. | Jellyfin.Api/Controllers/LyricsController.cs | `[{"at": "Jellyfin.Api/Controllers/LyricsController.cs:67", "has": "Audio/{itemId}/Lyrics"}]` |  |  | GET /Audio/{itemId}/Lyrics, POST /Audio/{itemId}/Lyrics, DELETE /Audio/{itemId}/Lyrics, GET /Audio/{itemId}/RemoteSearch/Lyrics, POST /Audio/{itemId}/RemoteSearch/Lyrics/{lyricId}, GET /Providers/Lyrics/{lyricId} |  |  |  |  |
| Media info routes | servizio o API |  | HTTP API |  | Decides how an item is played, opens and closes live streams, measures the bitrate. | Jellyfin.Api/Controllers/MediaInfoController.cs | `[{"at": "Jellyfin.Api/Controllers/MediaInfoController.cs:116", "has": "Items/{itemId}/PlaybackInfo"}]` |  |  | GET /Items/{itemId}/PlaybackInfo, POST /Items/{itemId}/PlaybackInfo, POST /LiveStreams/Open, POST /LiveStreams/Close, GET /Playback/BitrateTest |  |  |  |  |
| Media segments routes | servizio o API |  | HTTP API |  | The intro, recap and credits segments of an item. | Jellyfin.Api/Controllers/MediaSegmentsController.cs | `[{"at": "Jellyfin.Api/Controllers/MediaSegmentsController.cs:46", "has": "{itemId}"}]` |  |  | GET /MediaSegments/{itemId} |  |  |  |  |
| Movies routes | servizio o API |  | HTTP API |  | Movie recommendations. | Jellyfin.Api/Controllers/MoviesController.cs | `[{"at": "Jellyfin.Api/Controllers/MoviesController.cs:59", "has": "Recommendations"}]` |  |  | GET /Movies/Recommendations |  |  |  |  |
| Music genres routes | servizio o API |  | HTTP API |  | Lists the music genres. | Jellyfin.Api/Controllers/MusicGenresController.cs | `[{"at": "Jellyfin.Api/Controllers/MusicGenresController.cs:152", "has": "{genreName}"}]` |  |  | GET /MusicGenres, GET /MusicGenres/{genreName} |  |  |  |  |
| Packages routes | servizio o API |  | HTTP API |  | The plugin catalogue, its installation and the plugin repositories. | Jellyfin.Api/Controllers/PackageController.cs | `[{"at": "Jellyfin.Api/Controllers/PackageController.cs:105", "has": "Packages/Installed/{name}"}]` |  |  | GET /Packages/{name}, GET /Packages, POST /Packages/Installed/{name}, DELETE /Packages/Installing/{packageId}, GET /Repositories, POST /Repositories |  |  |  |  |
| Persons routes | servizio o API |  | HTTP API |  | Lists actors, directors and other people. | Jellyfin.Api/Controllers/PersonsController.cs | `[{"at": "Jellyfin.Api/Controllers/PersonsController.cs:151", "has": "{name}"}]` |  |  | GET /Persons, GET /Persons/{name} |  |  |  |  |
| Playlists routes | servizio o API |  | HTTP API |  | Creates, changes and shares playlists. | Jellyfin.Api/Controllers/PlaylistsController.cs | `[{"at": "Jellyfin.Api/Controllers/PlaylistsController.cs:369", "has": "{playlistId}/Items"}]` |  |  | POST /Playlists, POST /Playlists/{playlistId}, GET /Playlists/{playlistId}, GET /Playlists/{playlistId}/Users, GET /Playlists/{playlistId}/Users/{userId}, POST /Playlists/{playlistId}/Users/{userId}, DELETE /Playlists/{playlistId}/Users/{userId}, POST /Playlists/{playlistId}/Items, POST /Playlists/{playlistId}/Items/{itemId}/Move/{newIndex}, DELETE /Playlists/{playlistId}/Items, GET /Playlists/{playlistId}/Items |  |  |  |  |
| Play state routes | servizio o API |  | HTTP API |  | Takes the playback reports and the played marks. | Jellyfin.Api/Controllers/PlaystateController.cs | `[{"at": "Jellyfin.Api/Controllers/PlaystateController.cs:201", "has": "Sessions/Playing"}]` |  |  | POST /UserPlayedItems/{itemId}, POST /Users/{userId}/PlayedItems/{itemId}, DELETE /UserPlayedItems/{itemId}, DELETE /Users/{userId}/PlayedItems/{itemId}, POST /Sessions/Playing, POST /Sessions/Playing/Progress, POST /Sessions/Playing/Ping, POST /Sessions/Playing/Stopped, POST /PlayingItems/{itemId}, POST /Users/{userId}/PlayingItems/{itemId}, POST /PlayingItems/{itemId}/Progress, POST /Users/{userId}/PlayingItems/{itemId}/Progress, DELETE /PlayingItems/{itemId}, DELETE /Users/{userId}/PlayingItems/{itemId} |  |  |  |  |
| Plugins routes | servizio o API |  | HTTP API |  | Lists, enables, disables, configures and uninstalls the installed plugins. | Jellyfin.Api/Controllers/PluginsController.cs | `[{"at": "Jellyfin.Api/Controllers/PluginsController.cs:188", "has": "{pluginId}/Configuration"}]` |  |  | GET /Plugins, POST /Plugins/{pluginId}/{version}/Enable, POST /Plugins/{pluginId}/{version}/Disable, DELETE /Plugins/{pluginId}/{version}, DELETE /Plugins/{pluginId}, GET /Plugins/{pluginId}/Configuration, POST /Plugins/{pluginId}/Configuration, GET /Plugins/{pluginId}/{version}/Image, POST /Plugins/{pluginId}/Manifest |  |  |  |  |
| Quick Connect routes | servizio o API |  | HTTP API |  | Starts, checks and authorizes a sign-in by code. | Jellyfin.Api/Controllers/QuickConnectController.cs | `[{"at": "Jellyfin.Api/Controllers/QuickConnectController.cs:54", "has": "Initiate"}]` |  |  | GET /QuickConnect/Enabled, POST /QuickConnect/Initiate, GET /QuickConnect/Connect, POST /QuickConnect/Authorize |  |  |  |  |
| Remote images routes | servizio o API |  | HTTP API |  | Lists and downloads the images the metadata services offer for an item. | Jellyfin.Api/Controllers/RemoteImageController.cs | `[{"at": "Jellyfin.Api/Controllers/RemoteImageController.cs:151", "has": "RemoteImages/Download"}]` |  |  | GET /Items/{itemId}/RemoteImages, GET /Items/{itemId}/RemoteImages/Providers, POST /Items/{itemId}/RemoteImages/Download |  |  |  |  |
| Scheduled tasks routes | servizio o API |  | HTTP API |  | Lists, starts, stops and re-schedules the tasks. | Jellyfin.Api/Controllers/ScheduledTasksController.cs | `[{"at": "Jellyfin.Api/Controllers/ScheduledTasksController.cs:95", "has": "Running/{taskId}"}]` |  |  | GET /ScheduledTasks, GET /ScheduledTasks/{taskId}, POST /ScheduledTasks/Running/{taskId}, DELETE /ScheduledTasks/Running/{taskId}, POST /ScheduledTasks/{taskId}/Triggers |  |  |  |  |
| Search routes | servizio o API |  | HTTP API |  | Search hints. | Jellyfin.Api/Controllers/SearchController.cs | `[{"at": "Jellyfin.Api/Controllers/SearchController.cs:29", "has": "Search/Hints"}]` |  |  | GET /Search/Hints |  |  |  |  |
| Sessions routes | servizio o API |  | HTTP API |  | Lists the sessions, sends them commands and signs out. | Jellyfin.Api/Controllers/SessionController.cs | `[{"at": "Jellyfin.Api/Controllers/SessionController.cs:119", "has": "Sessions/{sessionId}/Playing"}]` |  |  | GET /Sessions, POST /Sessions/{sessionId}/Viewing, POST /Sessions/{sessionId}/Playing, POST /Sessions/{sessionId}/Playing/{command}, POST /Sessions/{sessionId}/System/{command}, POST /Sessions/{sessionId}/Command/{command}, POST /Sessions/{sessionId}/Command, POST /Sessions/{sessionId}/Message, POST /Sessions/{sessionId}/User/{userId}, DELETE /Sessions/{sessionId}/User/{userId}, POST /Sessions/Capabilities, POST /Sessions/Capabilities/Full, POST /Sessions/Viewing, POST /Sessions/Logout, GET /Auth/Providers, GET /Auth/PasswordResetProviders |  |  |  |  |
| Startup routes | servizio o API |  | HTTP API |  | The first-run wizard: language, administrator, remote access. | Jellyfin.Api/Controllers/StartupController.cs | `[{"at": "Jellyfin.Api/Controllers/StartupController.cs:40", "has": "Complete"}]` |  |  | POST /Startup/Complete, GET /Startup/Configuration, POST /Startup/Configuration, POST /Startup/RemoteAccess, GET /Startup/User, GET /Startup/FirstUser, POST /Startup/User |  |  |  |  |
| Studios routes | servizio o API |  | HTTP API |  | Lists the studios. | Jellyfin.Api/Controllers/StudiosController.cs | `[{"at": "Jellyfin.Api/Controllers/StudiosController.cs:145", "has": "{name}"}]` |  |  | GET /Studios, GET /Studios/{name} |  |  |  |  |
| Subtitles routes | servizio o API |  | HTTP API |  | Serves, converts, searches, uploads and deletes subtitles, and the fallback fonts. | Jellyfin.Api/Controllers/SubtitleController.cs | `[{"at": "Jellyfin.Api/Controllers/SubtitleController.cs:124", "has": "RemoteSearch/Subtitles/{language}"}]` |  |  | DELETE /Videos/{itemId}/Subtitles/{index}, GET /Items/{itemId}/RemoteSearch/Subtitles/{language}, POST /Items/{itemId}/RemoteSearch/Subtitles/{subtitleId}, GET /Providers/Subtitles/Subtitles/{subtitleId}, GET /Videos/{routeItemId}/{routeMediaSourceId}/Subtitles/{routeIndex}/Stream.{routeFormat}, GET /Videos/{routeItemId}/{routeMediaSourceId}/Subtitles/{routeIndex}/{routeStartPositionTicks}/Stream.{routeFormat}, GET /Videos/{itemId}/{mediaSourceId}/Subtitles/{index}/subtitles.m3u8, POST /Videos/{itemId}/Subtitles, GET /FallbackFont/Fonts, GET /FallbackFont/Fonts/{name} |  |  |  |  |
| Suggestions routes | servizio o API |  | HTTP API |  | Random suggestions from the library. | Jellyfin.Api/Controllers/SuggestionsController.cs | `[{"at": "Jellyfin.Api/Controllers/SuggestionsController.cs:60", "has": "Items/Suggestions"}]` |  |  | GET /Items/Suggestions, GET /Users/{userId}/Suggestions |  |  |  |  |
| SyncPlay routes | servizio o API |  | HTTP API |  | Groups that watch together: create, join, queue and playback requests. | Jellyfin.Api/Controllers/SyncPlayController.cs | `[{"at": "Jellyfin.Api/Controllers/SyncPlayController.cs:54", "has": "[HttpPost(\"New\")]"}]` |  |  | POST /SyncPlay/New, POST /SyncPlay/Join, POST /SyncPlay/Leave, GET /SyncPlay/List, GET /SyncPlay/{id}, POST /SyncPlay/SetNewQueue, POST /SyncPlay/SetPlaylistItem, POST /SyncPlay/RemoveFromPlaylist, POST /SyncPlay/MovePlaylistItem, POST /SyncPlay/Queue, POST /SyncPlay/Unpause, POST /SyncPlay/Pause, POST /SyncPlay/Stop, POST /SyncPlay/Seek, POST /SyncPlay/Buffering, POST /SyncPlay/Ready, POST /SyncPlay/SetIgnoreWait, POST /SyncPlay/NextItem, POST /SyncPlay/PreviousItem, POST /SyncPlay/SetRepeatMode, POST /SyncPlay/SetShuffleMode, POST /SyncPlay/Ping |  |  |  |  |
| System routes | servizio o API |  | HTTP API |  | Server information, storage, log files, restart and shutdown. | Jellyfin.Api/Controllers/SystemController.cs | `[{"at": "Jellyfin.Api/Controllers/SystemController.cs:114", "has": "Restart"}]` |  |  | GET /System/Info, GET /System/Info/Storage, GET /System/Info/Public, GET /System/Ping, POST /System/Ping, POST /System/Restart, POST /System/Shutdown, GET /System/Logs, GET /System/Endpoint, GET /System/Logs/Log |  |  |  |  |
| Time sync routes | servizio o API |  | HTTP API |  | The server's UTC time, for SyncPlay clients. | Jellyfin.Api/Controllers/TimeSyncController.cs | `[{"at": "Jellyfin.Api/Controllers/TimeSyncController.cs:20", "has": "GetUtcTime"}]` |  |  | GET /GetUtcTime |  |  |  |  |
| TMDb routes | servizio o API |  | HTTP API |  | The TMDb client configuration, for the TMDb settings page. | MediaBrowser.Providers/Plugins/Tmdb/Api/TmdbController.cs | `[{"at": "MediaBrowser.Providers/Plugins/Tmdb/Api/TmdbController.cs:35", "has": "ClientConfiguration"}]` |  |  | GET /Tmdb/ClientConfiguration |  |  |  |  |
| Trailers routes | servizio o API |  | HTTP API |  | Lists the trailers. | Jellyfin.Api/Controllers/TrailersController.cs | `[{"at": "Jellyfin.Api/Controllers/TrailersController.cs:20", "has": "class TrailersController"}]` |  |  | GET /Trailers |  |  |  |  |
| Trickplay routes | servizio o API |  | HTTP API |  | The preview tiles shown while seeking. | Jellyfin.Api/Controllers/TrickplayController.cs | `[{"at": "Jellyfin.Api/Controllers/TrickplayController.cs:79", "has": "Trickplay/{width}/{index}.jpg"}]` |  |  | GET /Videos/{itemId}/Trickplay/{width}/tiles.m3u8, GET /Videos/{itemId}/Trickplay/{width}/{index}.jpg |  |  |  |  |
| TV shows routes | servizio o API |  | HTTP API |  | Next up, upcoming episodes, seasons and episodes of a series. | Jellyfin.Api/Controllers/TvShowsController.cs | `[{"at": "Jellyfin.Api/Controllers/TvShowsController.cs:75", "has": "NextUp"}]` |  |  | GET /Shows/NextUp, GET /Shows/Upcoming, GET /Shows/{seriesId}/Episodes, GET /Shows/{seriesId}/Seasons |  |  |  |  |
| Universal audio routes | servizio o API |  | HTTP API |  | Streams a track choosing direct play, progressive or HLS for the client. | Jellyfin.Api/Controllers/UniversalAudioController.cs | `[{"at": "Jellyfin.Api/Controllers/UniversalAudioController.cs:92", "has": "Audio/{itemId}/universal"}]` |  |  | GET /Audio/{itemId}/universal, HEAD /Audio/{itemId}/universal |  |  |  |  |
| Users routes | servizio o API |  | HTTP API |  | Signs in, creates, changes and deletes users, resets passwords. | Jellyfin.Api/Controllers/UserController.cs | `[{"at": "Jellyfin.Api/Controllers/UserController.cs:209", "has": "AuthenticateByName"}]` |  |  | GET /Users, GET /Users/Public, GET /Users/{userId}, DELETE /Users/{userId}, POST /Users/{userId}/Authenticate, POST /Users/AuthenticateByName, POST /Users/AuthenticateWithQuickConnect, POST /Users/Password, POST /Users/{userId}/Password, POST /Users, POST /Users/{userId}, POST /Users/{userId}/Policy, POST /Users/Configuration, POST /Users/{userId}/Configuration, POST /Users/New, POST /Users/ForgotPassword, POST /Users/ForgotPassword/Pin, GET /Users/Me |  |  |  |  |
| User library routes | servizio o API |  | HTTP API |  | One item in full, favourites, ratings, trailers, extras and the latest media. | Jellyfin.Api/Controllers/UserLibraryController.cs | `[{"at": "Jellyfin.Api/Controllers/UserLibraryController.cs:220", "has": "UserFavoriteItems/{itemId}"}]` |  |  | GET /Items/{itemId}, GET /Users/{userId}/Items/{itemId}, GET /Items/Root, GET /Users/{userId}/Items/Root, GET /Items/{itemId}/Intros, GET /Users/{userId}/Items/{itemId}/Intros, POST /UserFavoriteItems/{itemId}, POST /Users/{userId}/FavoriteItems/{itemId}, DELETE /UserFavoriteItems/{itemId}, DELETE /Users/{userId}/FavoriteItems/{itemId}, DELETE /UserItems/{itemId}/Rating, DELETE /Users/{userId}/Items/{itemId}/Rating, POST /UserItems/{itemId}/Rating, POST /Users/{userId}/Items/{itemId}/Rating, GET /Items/{itemId}/LocalTrailers, GET /Users/{userId}/Items/{itemId}/LocalTrailers, GET /Items/{itemId}/SpecialFeatures, GET /Users/{userId}/Items/{itemId}/SpecialFeatures, GET /Items/Latest, GET /Users/{userId}/Items/Latest |  |  |  |  |
| User views routes | servizio o API |  | HTTP API |  | The home views of a user. | Jellyfin.Api/Controllers/UserViewsController.cs | `[{"at": "Jellyfin.Api/Controllers/UserViewsController.cs:65", "has": "UserViews"}]` |  |  | GET /UserViews, GET /Users/{userId}/Views, GET /UserViews/GroupingOptions, GET /Users/{userId}/GroupingOptions |  |  |  |  |
| Video attachments routes | servizio o API |  | HTTP API |  | The fonts and other files embedded in a video. | Jellyfin.Api/Controllers/VideoAttachmentsController.cs | `[{"at": "Jellyfin.Api/Controllers/VideoAttachmentsController.cs:50", "has": "Attachments/{index}"}]` |  |  | GET /Videos/{videoId}/{mediaSourceId}/Attachments/{index} |  |  |  |  |
| Videos routes | servizio o API |  | HTTP API |  | Streams a video as a file or transcoded progressively, and merges versions. | Jellyfin.Api/Controllers/VideosController.cs | `[{"at": "Jellyfin.Api/Controllers/VideosController.cs:314", "has": "{itemId}/stream"}]` |  |  | GET /Videos/{itemId}/AdditionalParts, DELETE /Videos/{itemId}/AlternateSources, POST /Videos/MergeVersions, GET /Videos/{itemId}/stream, HEAD /Videos/{itemId}/stream, GET /Videos/{itemId}/stream.{container}, HEAD /Videos/{itemId}/stream.{container} |  |  |  |  |
| Years routes | servizio o API |  | HTTP API |  | Lists the years. | Jellyfin.Api/Controllers/YearsController.cs | `[{"at": "Jellyfin.Api/Controllers/YearsController.cs:173", "has": "{year}"}]` |  |  | GET /Years, GET /Years/{year} |  |  |  |  |
| WebSocket | servizio o API |  | HTTP API |  | The connection on which the server pushes messages to a client and a client subscribes to activity, sessions and tasks; any path with an upgrade is accepted. | Jellyfin.Api/Middleware/WebSocketHandlerMiddleware.cs, Jellyfin.Api/WebSocketListeners, Emby.Server.Implementations/HttpServer/WebSocketManager.cs, Emby.Server.Implementations/HttpServer/WebSocketConnection.cs | `[{"at": "Jellyfin.Server/Extensions/ApiApplicationBuilderExtensions.cs:109", "has": "WebSocketHandlerMiddleware"}]` |  |  |  |  |  |  |  |
| Health and metrics | servizio o API |  | HTTP API |  | The health check of the database and, when enabled, the Prometheus metrics. | Jellyfin.Server/HealthChecks/DbContextFactoryHealthCheck.cs | `[{"at": "Jellyfin.Server/Startup.cs:256", "has": "/health"}, {"at": "Jellyfin.Server/Startup.cs:253", "has": "MapMetrics"}]` |  |  | GET /health, GET /metrics |  |  |  |  |
| API documentation | schermata |  | HTTP API | Browser | The Swagger UI and ReDoc pages of the API and its OpenAPI document. | Jellyfin.Server/Extensions/ApiApplicationBuilderExtensions.cs::UseJellyfinApiSwagger, Jellyfin.Server/wwwroot/api-docs | `[{"at": "Jellyfin.Server/Extensions/ApiApplicationBuilderExtensions.cs:50", "has": "api-docs/swagger"}]` |  |  | GET /api-docs/openapi.json, GET /api-docs/swagger, GET /api-docs/redoc |  |  |  |  |
| Request pipeline | altro |  | HTTP API |  | The middleware every request crosses: base URL, errors, IP access rules, web client files, sign-in. | Jellyfin.Api/Middleware, Jellyfin.Server/Startup.cs::Configure | `[{"at": "Jellyfin.Server/Startup.cs:173", "has": "UseBaseUrlRedirection"}]` |  |  |  |  |  |  |  |
| Startup page | schermata |  | Server process | Browser | The page shown on every path while the server starts, migrates or fails to start, with the startup log. | Jellyfin.Server/ServerSetupApp | `[{"at": "Jellyfin.Server/ServerSetupApp/SetupServer.cs:137", "has": "/startup/logger"}]` |  |  | GET /startup/logger, GET /System/Info/Public, GET /health |  |  |  |  |
| Application host | altro |  | Server process |  | Composes the services, starts and stops the server, restarts it. | Jellyfin.Server/Program.cs, Jellyfin.Server/CoreAppHost.cs, Emby.Server.Implementations/ApplicationHost.cs, Emby.Server.Implementations/SystemManager.cs | `[{"at": "Emby.Server.Implementations/ApplicationHost.cs:418", "has": "RunStartupTasksAsync"}]` |  |  |  |  |  |  |  |
| Migrations | funzionalità |  | Server process |  | Runs the pending database and code migrations in three stages at start. | Jellyfin.Server/Migrations | `[{"at": "Jellyfin.Server/Migrations/JellyfinMigrationService.cs:246", "has": "MigrateStepAsync"}]` |  |  |  |  |  |  |  |
| Configuration store | funzionalità |  | Server process |  | Reads and writes the server's XML configuration. | Emby.Server.Implementations/AppBase/BaseConfigurationManager.cs, Emby.Server.Implementations/AppBase/ConfigurationHelper.cs, Emby.Server.Implementations/Configuration | `[{"at": "Emby.Server.Implementations/AppBase/BaseConfigurationManager.cs:168", "has": "SerializeToFile(CommonConfiguration"}]` |  |  |  |  |  |  |  |
| Backup service | funzionalità |  | Server process |  | Writes the database and the folders into a zip archive and restores them. | Jellyfin.Server.Implementations/FullSystemBackup | `[{"at": "Jellyfin.Server.Implementations/FullSystemBackup/BackupService.cs:269", "has": "CreateBackupAsync"}]` |  |  |  |  |  |  |  |
| Localization | funzionalità |  | Server process |  | Translations of the server's texts, cultures, countries and ratings. | Emby.Server.Implementations/Localization | `[{"at": "Emby.Server.Implementations/ApplicationHost.cs:547", "has": "LocalizationManager"}]` |  |  |  |  |  |  |  |
| Configuration folder | filesystem |  | Server process | Server machine | system.xml, network.xml, encoding.xml, livetv.xml, logging.json and the triggers of the tasks. | Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs::ConfigurationDirectoryPath, Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs::SystemConfigurationFilePath | `[{"at": "Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs:70", "has": "system.xml"}]` |  |  |  |  |  |  |  |
| Data folder | filesystem |  | Server process | Server machine | The folder of jellyfin.db and of the data files of the server, with the subtitles and attachments extracted from videos. | Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs::DataPath | `[{"at": "Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs:49", "has": "DataPath"}]` |  |  |  |  |  |  |  |
| Log folder | filesystem |  | Server process | Server machine | The server's daily log files, the FFmpeg logs and the client logs. | Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs::LogDirectoryPath, Jellyfin.Server/Resources/Configuration/logging.json | `[{"at": "Jellyfin.Server/Resources/Configuration/logging.json:27", "has": "JELLYFIN_LOG_DIR"}]` |  |  |  |  |  |  |  |
| Cache folder | filesystem |  | Server process | Server machine | What can be rebuilt: answers of the metadata services, resized images, guide files, temporary files. | Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs::CachePath, Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs::TempDirectory | `[{"at": "Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs:73", "has": "CachePath"}]` |  |  |  |  |  |  |  |
| Backup folder | filesystem |  | Server process | Server machine | The zip archives of the backups. | Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs::BackupPath | `[{"at": "Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs:82", "has": "backups"}]` |  |  |  |  |  |  |  |
| User manager | autenticazione |  | Accounts and access |  | Creates, changes and deletes users and checks their passwords. | Jellyfin.Server.Implementations/Users/UserManager.cs, Jellyfin.Server.Implementations/Users/DefaultAuthenticationProvider.cs, Jellyfin.Server.Implementations/Users/InvalidAuthProvider.cs, Jellyfin.Server.Implementations/Users/DefaultPasswordResetProvider.cs | `[{"at": "Jellyfin.Server.Implementations/Users/UserManager.cs:536", "has": "AuthenticateUser"}]` |  |  |  |  |  |  |  |
| Token check | autenticazione |  | Accounts and access |  | Recognizes the token of a request as a device's or an API key and applies the access policies. | Emby.Server.Implementations/HttpServer/Security, Jellyfin.Server.Implementations/Security/AuthorizationContext.cs, Jellyfin.Api/Auth | `[{"at": "Jellyfin.Server.Implementations/Security/AuthorizationContext.cs:132", "has": "_deviceManager.GetDevices"}]` |  |  |  |  |  |  |  |
| API keys | autenticazione |  | Accounts and access |  | Creates and revokes API keys. | Jellyfin.Server.Implementations/Security/AuthenticationManager.cs | `[{"at": "Jellyfin.Server.Implementations/Security/AuthenticationManager.cs:26", "has": "CreateApiKey"}]` |  |  |  |  |  |  |  |
| Device manager | autenticazione |  | Accounts and access |  | The devices that signed in, their tokens, names and capabilities. | Jellyfin.Server.Implementations/Devices | `[{"at": "Jellyfin.Server.Implementations/Devices/DeviceManager.cs:98", "has": "CreateDevice"}]` |  |  |  |  |  |  |  |
| Device access check | autenticazione |  | Accounts and access |  | Signs out the devices a changed user may no longer use. | Jellyfin.Server.Implementations/Users/DeviceAccessHost.cs | `[{"at": "Jellyfin.Server.Implementations/Users/DeviceAccessHost.cs:49", "has": "OnUserUpdated"}]` |  |  |  |  |  |  |  |
| Quick Connect | autenticazione |  | Accounts and access |  | The pending sign-ins by code, kept in memory. | Emby.Server.Implementations/QuickConnect | `[{"at": "Emby.Server.Implementations/QuickConnect/QuickConnectManager.cs:72", "has": "TryConnect"}]` |  |  |  |  |  |  |  |
| Display preferences | funzionalità |  | Accounts and access |  | Stores how each user sees each view on each client. | Jellyfin.Server.Implementations/Users/DisplayPreferencesManager.cs | `[{"at": "Jellyfin.Server.Implementations/Users/DisplayPreferencesManager.cs:134", "has": "UpdateDisplayPreferences"}]` |  |  |  |  |  |  |  |
| Password reset files | filesystem |  | Accounts and access | Server machine | A file per pending password reset, with the PIN only who reaches the machine can read. | Jellyfin.Server.Implementations/Users/DefaultPasswordResetProvider.cs::_passwordResetFileBase | `[{"at": "Jellyfin.Server.Implementations/Users/DefaultPasswordResetProvider.cs:24", "has": "passwordreset"}]` |  |  |  |  |  |  |  |
| Library manager | funzionalità |  | Library |  | Scans the folders, creates, updates and deletes items, manages the libraries. | Emby.Server.Implementations/Library/LibraryManager.cs, Emby.Server.Implementations/Library/ExternalDataManager.cs, Emby.Server.Implementations/Library/PathManager.cs | `[{"at": "Emby.Server.Implementations/Library/LibraryManager.cs:3807", "has": "AddVirtualFolder"}]` |  |  |  |  |  |  |  |
| File resolvers | funzionalità |  | Library |  | Decides from names and folders what a file is: movie, episode, album, book, extra. | Emby.Server.Implementations/Library/Resolvers, Emby.Naming, Emby.Server.Implementations/Library/DotIgnoreIgnoreRule.cs, Emby.Server.Implementations/Library/CoreResolutionIgnoreRule.cs, Emby.Server.Implementations/Library/IgnorePatterns.cs | `[{"at": "Emby.Server.Implementations/Library/Resolvers/Movies/MovieResolver.cs:30", "has": "MovieResolver"}]` |  |  |  |  |  |  |  |
| Item repository | funzionalità |  | Library |  | Stores and queries the items and everything attached to them. | Jellyfin.Server.Implementations/Item | `[{"at": "Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs:173", "has": "SaveItems"}]` |  |  |  |  |  |  |  |
| User data manager | funzionalità |  | Library |  | Played state, position, favourites and ratings of each user. | Emby.Server.Implementations/Library/UserDataManager.cs | `[{"at": "Emby.Server.Implementations/Library/UserDataManager.cs:73", "has": "UserData.Add"}]` |  |  |  |  |  |  |  |
| Media sources | funzionalità |  | Library |  | The playable versions of an item and the open live streams. | Emby.Server.Implementations/Library/MediaSourceManager.cs, Emby.Server.Implementations/Library/LiveStreamHelper.cs, Emby.Server.Implementations/Library/MediaStreamSelector.cs | `[{"at": "Emby.Server.Implementations/Library/MediaSourceManager.cs:177", "has": "GetPlaybackMediaSources"}]` |  |  |  |  |  |  |  |
| Views and next up | funzionalità |  | Library |  | The home views, the latest media and the next episode to watch. | Emby.Server.Implementations/Library/UserViewManager.cs, Emby.Server.Implementations/TV, Emby.Server.Implementations/Dto, Emby.Server.Implementations/Sorting | `[{"at": "Emby.Server.Implementations/TV/TVSeriesManager.cs:105", "has": "GetNextUpSeriesKeys"}]` |  |  |  |  |  |  |  |
| Search | funzionalità |  | Library |  | Full search over the items. | Emby.Server.Implementations/Library/Search | `[{"at": "Emby.Server.Implementations/Library/Search/SearchManager.cs:178", "has": "GetSearchHintsAsync"}]` |  |  |  |  |  |  |  |
| Similar items | funzionalità |  | Library |  | Similar items from the library and, when a library enables them, from TMDb and ListenBrainz; instant mixes. | Emby.Server.Implementations/Library/SimilarItems, Emby.Server.Implementations/Library/MusicManager.cs | `[{"at": "Emby.Server.Implementations/Library/SimilarItems/SimilarItemsManager.cs:92", "has": "GetSimilarItemsAsync"}]` |  |  |  |  |  |  |  |
| Collections | funzionalità |  | Library |  | Creates collections and changes their items. | Emby.Server.Implementations/Collections | `[{"at": "Emby.Server.Implementations/Collections/CollectionManager.cs:158", "has": "CreateCollectionAsync"}]` |  |  |  |  |  |  |  |
| Playlists | funzionalità |  | Library |  | Creates playlists, changes their items and shares them. | Emby.Server.Implementations/Playlists | `[{"at": "Emby.Server.Implementations/Playlists/PlaylistManager.cs:80", "has": "CreatePlaylist"}]` |  |  |  |  |  |  |  |
| Generated artwork | funzionalità |  | Library |  | Collages made for collections, playlists, genres and folders that have no image. | Emby.Server.Implementations/Images | `[{"at": "Emby.Server.Implementations/Images/BaseDynamicImageProvider.cs:26", "has": "BaseDynamicImageProvider"}]` |  |  |  |  |  |  |  |
| Post-scan tasks | funzionalità |  | Library |  | What runs at the end of a scan: artists, genres, studios, collections, dead items, statistics, splash screen. | Emby.Server.Implementations/Library/Validators, Emby.Server.Implementations/Library/SplashscreenPostScanTask.cs, Emby.Server.Implementations/Data | `[{"at": "Emby.Server.Implementations/Data/CleanDatabaseScheduledTask.cs:19", "has": "ILibraryPostScanTask"}]` |  |  |  |  |  |  |  |
| Media folders | filesystem |  | Library | Server machine | The person's media: films, series, music, books, photos, with subtitles, NFO files and images beside them. | MediaBrowser.Controller/Entities/CollectionFolder.cs, deployment/unraid/docker-templates/jellyfin.xml | `[{"at": "deployment/unraid/docker-templates/jellyfin.xml:45", "has": "/media"}]` |  |  |  |  |  |  |  |
| Library definitions folder | filesystem |  | Library | Server machine | One folder per library, with its options.xml and a shortcut to each media folder. | Emby.Server.Implementations/ServerApplicationPaths.cs::RootFolderPath, Emby.Server.Implementations/ServerApplicationPaths.cs::DefaultUserViewsPath | `[{"at": "Emby.Server.Implementations/ServerApplicationPaths.cs:50", "has": "DefaultUserViewsPath"}]` |  |  |  |  |  |  |  |
| Playlist and collection folders | filesystem |  | Library | Data folder | A folder per playlist and per collection. | Emby.Server.Implementations/Playlists/PlaylistManager.cs::SavePlaylistFile, Emby.Server.Implementations/Collections/CollectionManager.cs::CreateCollectionAsync | `[{"at": "Emby.Server.Implementations/Playlists/PlaylistManager.cs:137", "has": "Directory.CreateDirectory"}]` |  |  |  |  |  |  |  |
| File watcher | funzionalità |  | Library monitor |  | Watches the media folders and refreshes the changed items after a quiet period. | Emby.Server.Implementations/IO/LibraryMonitor.cs, Emby.Server.Implementations/IO/FileRefresher.cs | `[{"at": "Emby.Server.Implementations/IO/LibraryMonitor.cs:255", "has": "new FileSystemWatcher"}]` |  |  |  |  |  |  |  |
| Library change notifier | funzionalità |  | Library monitor |  | Groups the added, changed and removed items and tells the connected sessions. | Emby.Server.Implementations/EntryPoints/LibraryChangedNotifier.cs | `[{"at": "Emby.Server.Implementations/EntryPoints/LibraryChangedNotifier.cs:80", "has": "ItemAdded +="}]` |  |  |  |  |  |  |  |
| Provider manager | funzionalità |  | Metadata |  | The refresh queue and the services that merge local and remote metadata and save images. | MediaBrowser.Providers/Manager, MediaBrowser.Providers/Movies, MediaBrowser.Providers/TV, MediaBrowser.Providers/Music, MediaBrowser.Providers/BoxSets, MediaBrowser.Providers/Folders | `[{"at": "MediaBrowser.Providers/Manager/ProviderManager.cs:1165", "has": "StartProcessingRefreshQueue"}]` |  |  |  |  |  |  |  |
| TMDb plugin | funzionalità |  | Metadata |  | Movies, series, people and images from TMDb. | MediaBrowser.Providers/Plugins/Tmdb | `[{"at": "MediaBrowser.Providers/Plugins/Tmdb/TmdbClientManager.cs:52", "has": "new TMDbClient"}]` |  |  |  |  |  |  |  |
| MusicBrainz plugin | funzionalità |  | Metadata |  | Albums and artists from MusicBrainz. | MediaBrowser.Providers/Plugins/MusicBrainz | `[{"at": "MediaBrowser.Providers/Plugins/MusicBrainz/Plugin.cs:47", "has": "new Query()"}]` |  |  |  |  |  |  |  |
| ListenBrainz plugin | funzionalità |  | Metadata |  | Similar artists from ListenBrainz Labs. | MediaBrowser.Providers/Plugins/ListenBrainz | `[{"at": "MediaBrowser.Providers/Plugins/ListenBrainz/Api/ListenBrainzLabsClient.cs:64", "has": "GetFromJsonAsync"}]` |  |  |  |  |  |  |  |
| TheAudioDB plugin | funzionalità |  | Metadata |  | Albums, artists and images from TheAudioDB. | MediaBrowser.Providers/Plugins/AudioDb | `[{"at": "MediaBrowser.Providers/Plugins/AudioDb/AudioDbAlbumProvider.cs:180", "has": "album-mb.php"}]` |  |  |  |  |  |  |  |
| OMDb plugin | funzionalità |  | Metadata |  | Movies, series and ratings from OMDb. | MediaBrowser.Providers/Plugins/Omdb | `[{"at": "MediaBrowser.Providers/Plugins/Omdb/OmdbProvider.cs:335", "has": "GetFromJsonAsync"}]` |  |  |  |  |  |  |  |
| Studio images plugin | funzionalità |  | Metadata |  | Studio thumbnails from a GitHub repository. | MediaBrowser.Providers/Plugins/StudioImages | `[{"at": "MediaBrowser.Providers/Plugins/StudioImages/StudiosImageProvider.cs:106", "has": "thumbs.txt"}]` |  |  |  |  |  |  |  |
| Book metadata | funzionalità |  | Metadata |  | Metadata and covers read inside EPUB, comic and audio book files. | MediaBrowser.Providers/Books | `[{"at": "MediaBrowser.Providers/Books/ComicBookInfo/ComicBookInfoProvider.cs:22", "has": "ComicBookInfoProvider"}]` |  |  |  |  |  |  |  |
| Media probing | funzionalità |  | Metadata |  | Streams, chapters, tags and embedded images read from the media file itself. | MediaBrowser.Providers/MediaInfo | `[{"at": "MediaBrowser.Providers/MediaInfo/FFProbeVideoInfo.cs:170", "has": "_mediaEncoder.GetMediaInfo"}]` |  |  |  |  |  |  |  |
| Subtitle manager | funzionalità |  | Metadata |  | Searches, saves and deletes subtitles; the sources are plugins. | MediaBrowser.Providers/Subtitles | `[{"at": "MediaBrowser.Providers/Subtitles/SubtitleManager.cs:98", "has": "provider.Search"}]` |  |  |  |  |  |  |  |
| Lyric manager | funzionalità |  | Metadata |  | Parses, searches and saves lyrics; the remote sources are plugins. | MediaBrowser.Providers/Lyric | `[{"at": "MediaBrowser.Providers/Lyric/LyricManager.cs:283", "has": "File.ReadAllTextAsync"}]` |  |  |  |  |  |  |  |
| NFO metadata | funzionalità |  | Metadata |  | Reads and writes Kodi NFO files, with the user data when asked. | MediaBrowser.XbmcMetadata | `[{"at": "MediaBrowser.XbmcMetadata/Savers/BaseNfoSaver.cs:189", "has": "SaveAsync"}]` |  |  |  |  |  |  |  |
| NFO user data saver | funzionalità |  | NFO metadata |  | Writes the NFO file again when the user data of an item changes. | MediaBrowser.XbmcMetadata/NfoUserDataSaver.cs | `[{"at": "MediaBrowser.XbmcMetadata/NfoUserDataSaver.cs:47", "has": "UserDataSaved"}]` |  |  |  |  |  |  |  |
| Local images | funzionalità |  | Metadata |  | Images and XML metadata kept beside the media. | MediaBrowser.LocalMetadata | `[{"at": "MediaBrowser.LocalMetadata/Images/LocalImageProvider.cs:131", "has": "GetImages"}]` |  |  |  |  |  |  |  |
| Photo metadata | funzionalità |  | Metadata |  | EXIF data of photos. | Emby.Photos | `[{"at": "Emby.Photos/PhotoProvider.cs:14", "has": "using TagLib"}]` |  |  |  |  |  |  |  |
| Metadata folder | filesystem |  | Metadata | Server machine | Downloaded images and metadata kept outside the media folders. | Emby.Server.Implementations/ServerApplicationPaths.cs::InternalMetadataPath | `[{"at": "Emby.Server.Implementations/ServerApplicationPaths.cs:95", "has": "InternalMetadataPath"}]` |  |  |  |  |  |  |  |
| TMDb | servizio o API | external |  |  | The Movie Database. |  | `[{"at": "MediaBrowser.Providers/MediaBrowser.Providers.csproj:28", "has": "TMDbLib"}]` |  | MediaBrowser.Providers/Plugins/Tmdb/TmdbClientManager.cs:52, MediaBrowser.Providers/MediaBrowser.Providers.csproj:28 |  | tmdb | provider | metadata and images of movies, series and people | API calls through the TMDbLib client |
| MusicBrainz | servizio o API | external |  |  | The open music encyclopedia; a mirror can be configured. |  | `[{"at": "MediaBrowser.Providers/Plugins/MusicBrainz/Configuration/PluginConfiguration.cs:13", "has": "musicbrainz.org"}]` |  | MediaBrowser.Providers/Plugins/MusicBrainz/Plugin.cs:149, MediaBrowser.Providers/Plugins/MusicBrainz/Configuration/PluginConfiguration.cs:13 |  | musicbrainz | provider | metadata of albums and artists | API calls through the MetaBrainz client |
| ListenBrainz | servizio o API | external |  |  | The ListenBrainz Labs API. |  | `[{"at": "MediaBrowser.Providers/Plugins/ListenBrainz/Configuration/PluginConfiguration.cs:13", "has": "labs.api.listenbrainz.org"}]` |  | MediaBrowser.Providers/Plugins/ListenBrainz/Configuration/PluginConfiguration.cs:13 |  | listenbrainz | provider | similar artists | API calls |
| TheAudioDB | servizio o API | external |  |  | The music metadata service theaudiodb.com. |  | `[{"at": "MediaBrowser.Providers/Plugins/AudioDb/AudioDbAlbumProvider.cs:180", "has": "AudioDbArtistProvider.BaseUrl"}]` |  | MediaBrowser.Providers/Plugins/AudioDb/AudioDbAlbumProvider.cs:180 |  |  | provider | metadata and images of albums and artists | API calls |
| OMDb | servizio o API | external |  |  | The Open Movie Database. |  | `[{"at": "MediaBrowser.Providers/Plugins/Omdb/OmdbProvider.cs:267", "has": "GetOmdbUrl"}]` |  | MediaBrowser.Providers/Plugins/Omdb/OmdbProvider.cs:267 |  | omdb | provider | metadata, ratings and posters of movies and series | API calls |
| GitHub | servizio o API | external |  |  | The emby-artwork repository, read as raw files. |  | `[{"at": "MediaBrowser.Providers/Plugins/StudioImages/Plugin.cs:22", "has": "raw.githubusercontent.com"}]` |  | MediaBrowser.Providers/Plugins/StudioImages/Plugin.cs:22 |  | github | provider | source of the studio images | HTTP download of raw files |
| TMDb settings | schermata |  | TMDb plugin | Browser | The TMDb configuration page embedded in the server and shown inside the web client. | MediaBrowser.Providers/Plugins/Tmdb/Configuration/config.html | `[{"at": "MediaBrowser.Providers/Plugins/Tmdb/Configuration/config.html:10", "has": "<h1>TMDb</h1>"}]` |  |  |  |  |  |  |  |
| MusicBrainz settings | schermata |  | MusicBrainz plugin | Browser | The MusicBrainz configuration page. | MediaBrowser.Providers/Plugins/MusicBrainz/Configuration/config.html | `[{"at": "MediaBrowser.Providers/Plugins/MusicBrainz/Configuration/config.html:10", "has": "<h1>MusicBrainz</h1>"}]` |  |  |  |  |  |  |  |
| ListenBrainz settings | schermata |  | ListenBrainz plugin | Browser | The ListenBrainz configuration page. | MediaBrowser.Providers/Plugins/ListenBrainz/Configuration/config.html | `[{"at": "MediaBrowser.Providers/Plugins/ListenBrainz/Configuration/config.html:10", "has": "<h1>ListenBrainz</h1>"}]` |  |  |  |  |  |  |  |
| TheAudioDB settings | schermata |  | TheAudioDB plugin | Browser | The TheAudioDB configuration page. | MediaBrowser.Providers/Plugins/AudioDb/Configuration/config.html | `[{"at": "MediaBrowser.Providers/Plugins/AudioDb/Configuration/config.html:10", "has": "<h1>TheAudioDB</h1>"}]` |  |  |  |  |  |  |  |
| OMDb settings | schermata |  | OMDb plugin | Browser | The OMDb configuration page. | MediaBrowser.Providers/Plugins/Omdb/Configuration/config.html | `[{"at": "MediaBrowser.Providers/Plugins/Omdb/Configuration/config.html:10", "has": "<h1>OMDb</h1>"}]` |  |  |  |  |  |  |  |
| Studio images settings | schermata |  | Studio images plugin | Browser | The Studio Images configuration page. | MediaBrowser.Providers/Plugins/StudioImages/Configuration/config.html | `[{"at": "MediaBrowser.Providers/Plugins/StudioImages/Configuration/config.html:10", "has": "<h1>Studio Images</h1>"}]` |  |  |  |  |  |  |  |
| Media encoder | funzionalità |  | Media encoding |  | Finds and validates FFmpeg, probes files, extracts images. | MediaBrowser.MediaEncoding/Encoder, MediaBrowser.MediaEncoding/Probing, MediaBrowser.MediaEncoding/BdInfo, MediaBrowser.MediaEncoding/Configuration | `[{"at": "MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:418", "has": "GetMediaInfo"}]` |  |  |  |  |  |  |  |
| Transcode manager | funzionalità |  | Media encoding |  | Starts, tracks, throttles and kills the transcodes. | MediaBrowser.MediaEncoding/Transcoding | `[{"at": "MediaBrowser.MediaEncoding/Transcoding/TranscodeManager.cs:492", "has": "process.Start()"}]` |  |  |  |  |  |  |  |
| HLS playlists | funzionalità |  | Media encoding |  | Builds the variant playlist, from keyframes when they are known. | src/Jellyfin.MediaEncoding.Hls | `[{"at": "src/Jellyfin.MediaEncoding.Hls/Playlist/DynamicHlsPlaylistGenerator.cs:109", "has": "TryExtractKeyframes"}]` |  |  |  |  |  |  |  |
| Keyframe extraction | funzionalità |  | Media encoding |  | Reads the keyframes from Matroska cues or through FFprobe and keeps them. | src/Jellyfin.MediaEncoding.Keyframes, src/Jellyfin.MediaEncoding.Hls/Extractors, src/Jellyfin.MediaEncoding.Hls/Cache | `[{"at": "src/Jellyfin.MediaEncoding.Keyframes/FfProbe/FfProbeKeyframeExtractor.cs:23", "has": "new Process"}]` |  |  |  |  |  |  |  |
| Subtitle encoder | funzionalità |  | Media encoding |  | Extracts embedded subtitles and converts between formats. | MediaBrowser.MediaEncoding/Subtitles | `[{"at": "MediaBrowser.MediaEncoding/Subtitles/SubtitleEncoder.cs:523", "has": "ExtractAllExtractableSubtitles"}]` |  |  |  |  |  |  |  |
| Attachment extractor | funzionalità |  | Media encoding |  | Extracts the fonts embedded in a video. | MediaBrowser.MediaEncoding/Attachments | `[{"at": "MediaBrowser.MediaEncoding/Transcoding/TranscodeManager.cs:408", "has": "ExtractAllAttachments"}]` |  |  |  |  |  |  |  |
| Trickplay manager | funzionalità |  | Media encoding |  | Makes, moves and serves the preview tiles. | Jellyfin.Server.Implementations/Trickplay | `[{"at": "Jellyfin.Server.Implementations/Trickplay/TrickplayManager.cs:282", "has": "RefreshTrickplayDataAsync"}]` |  |  |  |  |  |  |  |
| Chapter manager | funzionalità |  | Media encoding |  | Chapters and their images. | Emby.Server.Implementations/Chapters | `[{"at": "Emby.Server.Implementations/Chapters/ChapterManager.cs:257", "has": "SaveChapters"}]` |  |  |  |  |  |  |  |
| Media segments | funzionalità |  | Media encoding |  | Intro, recap and credits segments that plugins find. | Jellyfin.Server.Implementations/MediaSegments | `[{"at": "Jellyfin.Server.Implementations/MediaSegments/MediaSegmentManager.cs:54", "has": "RunSegmentPluginProviders"}]` |  |  |  |  |  |  |  |
| Transcode folder | filesystem |  | Media encoding | Server machine | The segments and temporary files of the running transcodes and live streams. | MediaBrowser.MediaEncoding/Configuration/EncodingConfigurationFactory.cs, MediaBrowser.MediaEncoding/Transcoding/TranscodeManager.cs::GetTranscodePath | `[{"at": "MediaBrowser.MediaEncoding/Transcoding/TranscodeManager.cs:720", "has": "GetTranscodePath"}]` |  |  |  |  |  |  |  |
| Trickplay folder | filesystem |  | Media encoding | Data folder | The preview tiles kept outside the media folders. | Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs::TrickplayPath | `[{"at": "Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs:79", "has": "trickplay"}]` |  |  |  |  |  |  |  |
| FFmpeg | altro | external |  | Server machine | The FFmpeg and FFprobe programs installed on the server machine; the server does not start without them. |  | `[{"at": "MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:200", "has": "ffmpegPath = \"ffmpeg\""}]` |  | MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:200, .devcontainer/install-ffmpeg.sh:32 |  | ffmpeg | provider | probing, transcoding and extraction of media | child processes |
| Image processor | funzionalità |  | Image processing |  | Answers an image request from the cache or makes the resized image. | src/Jellyfin.Drawing | `[{"at": "src/Jellyfin.Drawing/ImageProcessor.cs:178", "has": "cacheFilePath"}]` |  |  |  |  |  |  |  |
| Skia encoder | funzionalità |  | Image processing |  | Decodes, resizes and encodes images, collages, splash screen and tiles. | src/Jellyfin.Drawing.Skia | `[{"at": "src/Jellyfin.Drawing.Skia/Jellyfin.Drawing.Skia.csproj:24", "has": "SkiaSharp"}]` |  |  |  |  |  |  |  |
| Image cache | filesystem |  | Image processing | Cache folder | The resized images. | src/Jellyfin.Drawing/ImageProcessor.cs::ResizedImageCachePath, Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs::ImageCachePath | `[{"at": "src/Jellyfin.Drawing/ImageProcessor.cs:77", "has": "resized-images"}]` |  |  |  |  |  |  |  |
| Live TV manager | funzionalità |  | Live TV |  | Channels, programmes and timers behind the routes, and the live streams of the tuners. | src/Jellyfin.LiveTv/LiveTvManager.cs, src/Jellyfin.LiveTv/DefaultLiveTvService.cs, src/Jellyfin.LiveTv/LiveTvDtoService.cs, src/Jellyfin.LiveTv/LiveTvMediaSourceProvider.cs, src/Jellyfin.LiveTv/Configuration, src/Jellyfin.LiveTv/Extensions | `[{"at": "src/Jellyfin.LiveTv/LiveTvManager.cs:1112", "has": "CreateTimer"}]` |  |  |  |  |  |  |  |
| Tuner hosts | funzionalità |  | Live TV |  | HDHomeRun and M3U tuners: discovery, channel list and streams. | src/Jellyfin.LiveTv/TunerHosts | `[{"at": "src/Jellyfin.LiveTv/TunerHosts/TunerHostManager.cs:131", "has": "DiscoverTuners"}]` |  |  |  |  |  |  |  |
| Guide | funzionalità |  | Live TV |  | Turns channels and programmes into library items. | src/Jellyfin.LiveTv/Guide | `[{"at": "src/Jellyfin.LiveTv/Guide/GuideManager.cs:100", "has": "RefreshGuide"}]` |  |  |  |  |  |  |  |
| Listings providers | funzionalità |  | Live TV |  | The programme guide from Schedules Direct or XMLTV and the channel mapping. | src/Jellyfin.LiveTv/Listings | `[{"at": "src/Jellyfin.LiveTv/Listings/ListingsManager.cs:119", "has": "GetProgramsAsync"}]` |  |  |  |  |  |  |  |
| Recordings | funzionalità |  | Live TV |  | Records a channel to disk and cleans old recordings. | src/Jellyfin.LiveTv/Recordings/RecordingsManager.cs, src/Jellyfin.LiveTv/Recordings/RecordingsHost.cs, src/Jellyfin.LiveTv/Recordings/RecordingHelper.cs, src/Jellyfin.LiveTv/Recordings/RecordingsMetadataManager.cs, src/Jellyfin.LiveTv/IO | `[{"at": "src/Jellyfin.LiveTv/Recordings/RecordingsManager.cs:364", "has": "recorder.Record"}]` |  |  |  |  |  |  |  |
| Timers | funzionalità |  | Live TV |  | The recording timers, kept in files and fired in memory. | src/Jellyfin.LiveTv/Timers | `[{"at": "src/Jellyfin.LiveTv/Timers/TimerManager.cs:113", "has": "new Timer"}]` |  |  |  |  |  |  |  |
| Recording notifier | funzionalità |  | Live TV |  | Tells the clients that a timer was created or cancelled. | src/Jellyfin.LiveTv/Recordings/RecordingNotifier.cs | `[{"at": "src/Jellyfin.LiveTv/Recordings/RecordingNotifier.cs:49", "has": "TimerCancelled"}]` |  |  |  |  |  |  |  |
| Internet channels | funzionalità |  | Live TV |  | Channels that plugins offer, as library folders. | src/Jellyfin.LiveTv/Channels | `[{"at": "src/Jellyfin.LiveTv/Channels/ChannelManager.cs:289", "has": "RefreshChannels"}]` |  |  |  |  |  |  |  |
| Timer files | filesystem |  | Live TV | Data folder | livetv/timers.json and livetv/seriestimers.json. | src/Jellyfin.LiveTv/Timers/ItemDataProvider.cs, src/Jellyfin.LiveTv/Timers/TimerManager.cs | `[{"at": "src/Jellyfin.LiveTv/Timers/TimerManager.cs:25", "has": "livetv/timers.json"}]` |  |  |  |  |  |  |  |
| Recordings folder | filesystem |  | Live TV | Server machine | The recorded programmes. | src/Jellyfin.LiveTv/Recordings/RecordingsManager.cs::DefaultRecordingPath | `[{"at": "src/Jellyfin.LiveTv/Recordings/RecordingsManager.cs:106", "has": "DefaultRecordingPath"}]` |  |  |  |  |  |  |  |
| Schedules Direct | servizio o API | external |  |  | A paid programme guide service. |  | `[{"at": "src/Jellyfin.LiveTv/Listings/SchedulesDirect.cs:38", "has": "json.schedulesdirect.org"}]` |  | src/Jellyfin.LiveTv/Listings/SchedulesDirect.cs:38 |  | schedules-direct | provider | programme guide of the television channels | API calls with a token from an account |
| XMLTV source | altro | external |  |  | A guide file in XMLTV format at an address or path the administrator gives. |  | `[{"at": "src/Jellyfin.LiveTv/Listings/XmlTvListingsProvider.cs:108", "has": "GetAsync(info.Path"}]` |  | src/Jellyfin.LiveTv/Listings/XmlTvListingsProvider.cs:108 |  |  | piattaforma di integrazione | programme guide of the television channels | HTTP download of a file |
| M3U source | altro | external |  |  | A channel list in M3U format and the streams it points to. |  | `[{"at": "src/Jellyfin.LiveTv/TunerHosts/M3UTunerHost.cs:74", "has": "M3uParser"}]` |  | src/Jellyfin.LiveTv/TunerHosts/M3uParser.cs:65, src/Jellyfin.LiveTv/TunerHosts/M3UTunerHost.cs:74 |  |  | piattaforma di integrazione | television channels over IP | HTTP download of the list and of the streams |
| HDHomeRun tuner | dispositivo | external |  |  | A network television tuner found by UDP broadcast, read over HTTP and UDP. |  | `[{"at": "src/Jellyfin.LiveTv/TunerHosts/HdHomerun/HdHomerunHost.cs:500", "has": "65001"}]` |  | src/Jellyfin.LiveTv/TunerHosts/HdHomerun/HdHomerunHost.cs:500 |  |  |  |  |  |
| Session manager | funzionalità |  | Sessions |  | The live sessions: sign-in, playback reports, commands and messages to the clients. | Emby.Server.Implementations/Session | `[{"at": "Emby.Server.Implementations/Session/SessionManager.cs:1701", "has": "AuthenticateNewSession"}]` |  |  |  |  |  |  |  |
| SyncPlay | funzionalità |  | Sessions |  | Groups of sessions that play the same queue together. | Emby.Server.Implementations/SyncPlay, MediaBrowser.Controller/SyncPlay | `[{"at": "Emby.Server.Implementations/SyncPlay/SyncPlayManager.cs:120", "has": "NewGroup"}]` |  |  |  |  |  |  |  |
| User data notifier | funzionalità |  | Sessions |  | Tells a user's sessions that the user data of an item changed. | Emby.Server.Implementations/EntryPoints/UserDataChangeNotifier.cs | `[{"at": "Emby.Server.Implementations/EntryPoints/UserDataChangeNotifier.cs:52", "has": "UserDataSaved"}]` |  |  |  |  |  |  |  |
| Activity log | funzionalità |  | Sessions |  | Writes and reads the activity log. | Jellyfin.Server.Implementations/Activity | `[{"at": "Jellyfin.Server.Implementations/Activity/ActivityManager.cs:44", "has": "ActivityLogs.Add"}]` |  |  |  |  |  |  |  |
| Event consumers | funzionalità |  | Sessions |  | Turns the events of the server into activity log entries and notices to the administrators. | Jellyfin.Server.Implementations/Events | `[{"at": "Jellyfin.Server.Implementations/Events/EventManager.cs:56", "has": "OnEvent"}]` |  |  |  |  |  |  |  |
| Client logs | funzionalità |  | Sessions |  | Saves a log document a client uploads. | MediaBrowser.Controller/ClientEvent | `[{"at": "MediaBrowser.Controller/ClientEvent/ClientEventLogger.cs:34", "has": "new FileStream"}]` |  |  |  |  |  |  |  |
| Plugin manager | funzionalità |  | Plugins |  | Loads, enables, disables and removes the plugins. | Emby.Server.Implementations/Plugins | `[{"at": "Emby.Server.Implementations/Plugins/PluginManager.cs:325", "has": "EnablePlugin"}]` |  |  |  |  |  |  |  |
| Plugin installer | funzionalità |  | Plugins |  | Reads the catalogues and installs a package after its checksum. | Emby.Server.Implementations/Updates | `[{"at": "Emby.Server.Implementations/Updates/InstallationManager.cs:305", "has": "InstallPackage"}]` |  |  |  |  |  |  |  |
| Plugins folder | filesystem |  | Plugins | Server machine | The installed plugins and their configurations. | Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs::PluginsPath, Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs::PluginConfigurationsPath | `[{"at": "Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs:58", "has": "plugins"}]` |  |  |  |  |  |  |  |
| Plugin repository | servizio o API | external |  |  | repo.jellyfin.org by default, or another repository the administrator adds. |  | `[{"at": "Jellyfin.Server/Migrations/Routines/20250420170000_UpdateDefaultPluginRepository.cs:14", "has": "repo.jellyfin.org"}]` |  | Jellyfin.Server/Migrations/Routines/20250420170000_UpdateDefaultPluginRepository.cs:14, Emby.Server.Implementations/Updates/InstallationManager.cs:109 |  |  | provider | catalogue and packages of the plugins | HTTP download of a manifest and of zip archives |
| Task manager | funzionalità |  | Scheduled tasks |  | Queues, starts and stops the tasks and keeps their triggers and results. | Emby.Server.Implementations/ScheduledTasks/TaskManager.cs, Emby.Server.Implementations/ScheduledTasks/ScheduledTaskWorker.cs, Emby.Server.Implementations/ScheduledTasks/Triggers | `[{"at": "Emby.Server.Implementations/ScheduledTasks/ScheduledTaskWorker.cs:331", "has": "ScheduledTask.ExecuteAsync"}]` |  |  |  |  |  |  |  |
| Task files | filesystem |  | Scheduled tasks | Server machine | A file with the triggers and one with the last result of each task. | Emby.Server.Implementations/ScheduledTasks/ScheduledTaskWorker.cs::GetHistoryFilePath, Emby.Server.Implementations/ScheduledTasks/ScheduledTaskWorker.cs::GetConfigurationFilePath | `[{"at": "Emby.Server.Implementations/ScheduledTasks/ScheduledTaskWorker.cs:405", "has": "ScheduledTasks"}]` |  |  |  |  |  |  |  |
| Scan media library | lavoro a orario |  | Scheduled tasks |  | Scans every library; every 12 hours. | Emby.Server.Implementations/ScheduledTasks/Tasks/RefreshMediaLibraryTask.cs | `[{"at": "Emby.Server.Implementations/ScheduledTasks/Tasks/RefreshMediaLibraryTask.cs:63", "has": "ValidateMediaLibraryInternal"}]` |  |  |  |  |  |  |  |
| Extract chapter images | lavoro a orario |  | Scheduled tasks |  | Makes the chapter images; daily at 02:00, at most 4 hours. | Emby.Server.Implementations/ScheduledTasks/Tasks/ChapterImagesTask.cs | `[{"at": "Emby.Server.Implementations/ScheduledTasks/Tasks/ChapterImagesTask.cs:77", "has": "FromHours(2)"}]` |  |  |  |  |  |  |  |
| Audio normalization | lavoro a orario |  | Scheduled tasks |  | Measures the loudness of tracks and albums; every 24 hours. | Emby.Server.Implementations/ScheduledTasks/Tasks/AudioNormalizationTask.cs | `[{"at": "Emby.Server.Implementations/ScheduledTasks/Tasks/AudioNormalizationTask.cs:224", "has": "FromHours(24)"}]` |  |  |  |  |  |  |  |
| Clean activity log | lavoro a orario |  | Scheduled tasks |  | Deletes old activity log entries; no default trigger. | Emby.Server.Implementations/ScheduledTasks/Tasks/CleanActivityLogTask.cs | `[{"at": "Emby.Server.Implementations/ScheduledTasks/Tasks/CleanActivityLogTask.cs:68", "has": "CleanAsync"}]` |  |  |  |  |  |  |  |
| Clean up user data | lavoro a orario |  | Scheduled tasks |  | Deletes the user data detached from any item for long; no default trigger. | Emby.Server.Implementations/ScheduledTasks/Tasks/CleanupUserDataTask.cs | `[{"at": "Emby.Server.Implementations/ScheduledTasks/Tasks/CleanupUserDataTask.cs:59", "has": "dbContext.UserData"}]` |  |  |  |  |  |  |  |
| Clean cache directory | lavoro a orario |  | Scheduled tasks |  | Deletes old cache and temporary files; every 24 hours. | Emby.Server.Implementations/ScheduledTasks/Tasks/DeleteCacheFileTask.cs | `[{"at": "Emby.Server.Implementations/ScheduledTasks/Tasks/DeleteCacheFileTask.cs:87", "has": "CachePath"}]` |  |  |  |  |  |  |  |
| Clean log directory | lavoro a orario |  | Scheduled tasks |  | Deletes old log files; every 24 hours. | Emby.Server.Implementations/ScheduledTasks/Tasks/DeleteLogFileTask.cs | `[{"at": "Emby.Server.Implementations/ScheduledTasks/Tasks/DeleteLogFileTask.cs:77", "has": "LogDirectoryPath"}]` |  |  |  |  |  |  |  |
| Clean transcode directory | lavoro a orario |  | Scheduled tasks |  | Deletes old transcode files; at start and every 24 hours. | Emby.Server.Implementations/ScheduledTasks/Tasks/DeleteTranscodeFileTask.cs | `[{"at": "Emby.Server.Implementations/ScheduledTasks/Tasks/DeleteTranscodeFileTask.cs:86", "has": "GetTranscodePath"}]` |  |  |  |  |  |  |  |
| Scan media segments | lavoro a orario |  | Scheduled tasks |  | Asks the segment plugins for every video and track; every 12 hours. | Emby.Server.Implementations/ScheduledTasks/Tasks/MediaSegmentExtractionTask.cs | `[{"at": "Emby.Server.Implementations/ScheduledTasks/Tasks/MediaSegmentExtractionTask.cs:96", "has": "RunSegmentPluginProviders"}]` |  |  |  |  |  |  |  |
| Optimize database | lavoro a orario |  | Scheduled tasks |  | VACUUM and ANALYZE of the database; every 6 hours. | Emby.Server.Implementations/ScheduledTasks/Tasks/OptimizeDatabaseTask.cs | `[{"at": "Emby.Server.Implementations/ScheduledTasks/Tasks/OptimizeDatabaseTask.cs:89", "has": "RunScheduledOptimisation"}]` |  |  |  |  |  |  |  |
| Refresh people | lavoro a orario |  | Scheduled tasks |  | Removes duplicate and orphan people; every 7 days. | Emby.Server.Implementations/ScheduledTasks/Tasks/PeopleValidationTask.cs | `[{"at": "Emby.Server.Implementations/ScheduledTasks/Tasks/PeopleValidationTask.cs:94", "has": "FromDays(7)"}]` |  |  |  |  |  |  |  |
| Update plugins | lavoro a orario |  | Scheduled tasks |  | Installs the updates of the plugins; at start and every 24 hours. | Emby.Server.Implementations/ScheduledTasks/Tasks/PluginUpdateTask.cs | `[{"at": "Emby.Server.Implementations/ScheduledTasks/Tasks/PluginUpdateTask.cs:79", "has": "GetAvailablePluginUpdates"}]` |  |  |  |  |  |  |  |
| Download missing lyrics | lavoro a orario |  | Scheduled tasks |  | Searches lyrics for tracks without them; every 24 hours. | MediaBrowser.Providers/Lyric/LyricScheduledTask.cs | `[{"at": "MediaBrowser.Providers/Lyric/LyricScheduledTask.cs:114", "has": "SearchLyricsAsync"}]` |  |  |  |  |  |  |  |
| Download missing subtitles | lavoro a orario |  | Scheduled tasks |  | Searches subtitles for videos without them; every 24 hours. | MediaBrowser.Providers/MediaInfo/SubtitleScheduledTask.cs | `[{"at": "MediaBrowser.Providers/MediaInfo/SubtitleScheduledTask.cs:188", "has": "DownloadSubtitles"}]` |  |  |  |  |  |  |  |
| Refresh upcoming and missing episodes | lavoro a orario |  | Scheduled tasks |  | Creates the virtual episodes TMDb announces; every number of days the TMDb settings give. | MediaBrowser.Providers/Plugins/Tmdb/TV/TmdbUpcomingEpisodesTask.cs | `[{"at": "MediaBrowser.Providers/Plugins/Tmdb/TV/TmdbUpcomingEpisodesTask.cs:49", "has": "Refresh upcoming and missing episodes"}]` |  |  |  |  |  |  |  |
| Generate trickplay images | lavoro a orario |  | Scheduled tasks |  | Makes the preview tiles; daily at 03:00. | MediaBrowser.Providers/Trickplay/TrickplayImagesTask.cs | `[{"at": "MediaBrowser.Providers/Trickplay/TrickplayImagesTask.cs:103", "has": "RefreshTrickplayDataAsync"}]` |  |  |  |  |  |  |  |
| Migrate trickplay image location | lavoro a orario |  | Scheduled tasks |  | Moves the tiles to where the library options say; no default trigger. | MediaBrowser.Providers/Trickplay/TrickplayMoveImagesTask.cs | `[{"at": "MediaBrowser.Providers/Trickplay/TrickplayMoveImagesTask.cs:108", "has": "MoveGeneratedTrickplayDataAsync"}]` |  |  |  |  |  |  |  |
| Refresh channels | lavoro a orario |  | Scheduled tasks |  | Refreshes the internet channels; every 24 hours. | src/Jellyfin.LiveTv/Channels/RefreshChannelsScheduledTask.cs | `[{"at": "src/Jellyfin.LiveTv/Channels/RefreshChannelsScheduledTask.cs:68", "has": "RefreshChannels"}]` |  |  |  |  |  |  |  |
| Refresh guide | lavoro a orario |  | Scheduled tasks |  | Downloads channels and programmes; every 24 hours. | src/Jellyfin.LiveTv/Guide/RefreshGuideScheduledTask.cs | `[{"at": "src/Jellyfin.LiveTv/Guide/RefreshGuideScheduledTask.cs:60", "has": "RefreshGuide"}]` |  |  |  |  |  |  |  |
| Keyframe extractor | lavoro a orario |  | Scheduled tasks |  | Extracts the keyframes of the videos; no default trigger. | src/Jellyfin.MediaEncoding.Hls/ScheduledTasks/KeyframeExtractionScheduledTask.cs | `[{"at": "src/Jellyfin.MediaEncoding.Hls/ScheduledTasks/KeyframeExtractionScheduledTask.cs:88", "has": "TryExtractKeyframes"}]` |  |  |  |  |  |  |  |
| Network manager | funzionalità |  | Networking |  | Interfaces to bind, what is local, what may reach the server. | src/Jellyfin.Networking/Manager, src/Jellyfin.Networking/HappyEyeballs, src/Jellyfin.Networking/Udp | `[{"at": "Emby.Server.Implementations/ApplicationHost.cs:468", "has": "new NetworkManager"}]` |  |  |  |  |  |  |  |
| Auto discovery | servizio o API |  | Networking |  | Answers on UDP port 7359 who asks where the server is. | src/Jellyfin.Networking/AutoDiscoveryHost.cs | `[{"at": "src/Jellyfin.Networking/AutoDiscoveryHost.cs:25", "has": "7359"}]` |  |  |  |  |  |  |  |
| User | entità |  | Database | Database | An account, with its password hash and preferences. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/User.cs, store:jellyfin.db/Users | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:84", "has": "Users"}]` |  |  |  |  |  |  |  |
| Permission | entità |  | Database | Database | What a user may do. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/Permission.cs, store:jellyfin.db/Permissions | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:74", "has": "Permissions"}]` |  |  |  |  |  |  |  |
| Preference | entità |  | Database | Database | A list-valued setting of a user, such as the blocked tags. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/Preference.cs, store:jellyfin.db/Preferences | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:79", "has": "Preferences"}]` |  |  |  |  |  |  |  |
| Access schedule | entità |  | Database | Database | The hours in which a user may use the server. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/AccessSchedule.cs, store:jellyfin.db/AccessSchedules | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:29", "has": "AccessSchedules"}]` |  |  |  |  |  |  |  |
| Profile image | entità |  | Database | Database | The path of a user's image. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/ImageInfo.cs, store:jellyfin.db/ImageInfos | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:59", "has": "ImageInfos"}]` |  |  |  |  |  |  |  |
| Device | entità |  | Database | Database | A device a user signed in on, with its access token. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/Security/Device.cs, store:jellyfin.db/Devices | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:44", "has": "Devices"}]` |  |  |  |  |  |  |  |
| Device options | entità |  | Database | Database | The name an administrator gives to a device. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/Security/DeviceOptions.cs, store:jellyfin.db/DeviceOptions | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:49", "has": "DeviceOptions"}]` |  |  |  |  |  |  |  |
| API key | entità |  | Database | Database | A key for another program. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/Security/ApiKey.cs, store:jellyfin.db/ApiKeys | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:39", "has": "ApiKeys"}]` |  |  |  |  |  |  |  |
| Activity log entry | entità |  | Database | Database | One thing that happened on the server. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/ActivityLog.cs, store:jellyfin.db/ActivityLogs | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:34", "has": "ActivityLogs"}]` |  |  |  |  |  |  |  |
| Display preference | entità |  | Database | Database | How a user sees a view on a client, with the home sections. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/DisplayPreferences.cs, src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/HomeSection.cs, store:jellyfin.db/DisplayPreferences | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:54", "has": "DisplayPreferences"}]` |  |  |  |  |  |  |  |
| Item display preference | entità |  | Database | Database | Sort order and view type of one folder for a user. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/ItemDisplayPreferences.cs, store:jellyfin.db/ItemDisplayPreferences | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:64", "has": "ItemDisplayPreferences"}]` |  |  |  |  |  |  |  |
| Custom display preference | entità |  | Database | Database | A free key and value a client stores for a user and an item. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/CustomItemDisplayPreferences.cs, store:jellyfin.db/CustomItemDisplayPreferences | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:69", "has": "CustomItemDisplayPreferences"}]` |  |  |  |  |  |  |  |
| Media item | entità |  | Database | Database | Anything in the library: a film, an episode, a track, a folder, a person, a channel, a programme. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/BaseItemEntity.cs, MediaBrowser.Controller/Entities/BaseItem.cs, store:jellyfin.db/BaseItems | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:114", "has": "BaseItems"}]` |  |  |  |  |  |  |  |
| Ancestor link | entità |  | Database | Database | An item and one of the folders above it. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/AncestorId.cs, store:jellyfin.db/AncestorIds | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:104", "has": "AncestorIds"}]` |  |  |  |  |  |  |  |
| External id | entità |  | Database | Database | The id of an item in a metadata service. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/BaseItemProvider.cs, store:jellyfin.db/BaseItemProviders | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:154", "has": "BaseItemProviders"}]` |  |  |  |  |  |  |  |
| Item image | entità |  | Database | Database | Path, size and blur hash of an image of an item. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/BaseItemImageInfo.cs, store:jellyfin.db/BaseItemImageInfos | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:159", "has": "BaseItemImageInfos"}]` |  |  |  |  |  |  |  |
| Locked field | entità |  | Database | Database | A field of an item a refresh may not change. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/BaseItemMetadataField.cs, store:jellyfin.db/BaseItemMetadataFields | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:164", "has": "BaseItemMetadataFields"}]` |  |  |  |  |  |  |  |
| Trailer type | entità |  | Database | Database | The kinds of a trailer item. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/BaseItemTrailerType.cs, store:jellyfin.db/BaseItemTrailerTypes | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:169", "has": "BaseItemTrailerTypes"}]` |  |  |  |  |  |  |  |
| Item value | entità |  | Database | Database | A genre, studio, tag or artist name and the items that carry it. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/ItemValue.cs, src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/ItemValueMap.cs, store:jellyfin.db/ItemValues, store:jellyfin.db/ItemValuesMap | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:124", "has": "ItemValues"}]` |  |  |  |  |  |  |  |
| Linked child | entità |  | Database | Database | An item in a collection or playlist, or an alternate version. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/LinkedChildEntity.cs, store:jellyfin.db/LinkedChildren | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:149", "has": "LinkedChildren"}]` |  |  |  |  |  |  |  |
| User data | entità |  | Database | Database | Played state, position, favourite and rating of an item for a user. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/UserData.cs, store:jellyfin.db/UserData | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:99", "has": "UserData"}]` |  |  |  |  |  |  |  |
| Chapter | entità |  | Database | Database | A chapter of a video and its image. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/Chapter.cs, store:jellyfin.db/Chapters | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:119", "has": "Chapters"}]` |  |  |  |  |  |  |  |
| Media stream | entità |  | Database | Database | A video, audio or subtitle stream of a file. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/MediaStreamInfo.cs, store:jellyfin.db/MediaStreamInfos | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:134", "has": "MediaStreamInfos"}]` |  |  |  |  |  |  |  |
| Attachment | entità |  | Database | Database | A file embedded in a video. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/AttachmentStreamInfo.cs, store:jellyfin.db/AttachmentStreamInfos | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:109", "has": "AttachmentStreamInfos"}]` |  |  |  |  |  |  |  |
| Person | entità |  | Database | Database | An actor, director or other person. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/People.cs, store:jellyfin.db/Peoples | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:139", "has": "Peoples"}]` |  |  |  |  |  |  |  |
| Credit | entità |  | Database | Database | The role of a person in an item. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/PeopleBaseItemMap.cs, store:jellyfin.db/PeopleBaseItemMap | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:144", "has": "PeopleBaseItemMap"}]` |  |  |  |  |  |  |  |
| Keyframe data | entità |  | Database | Database | The keyframes of a video. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/KeyframeData.cs, store:jellyfin.db/KeyframeData | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:174", "has": "KeyframeData"}]` |  |  |  |  |  |  |  |
| Media segment | entità |  | Database | Database | An intro, recap or credits interval. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/MediaSegment.cs, store:jellyfin.db/MediaSegments | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:94", "has": "MediaSegments"}]` |  |  |  |  |  |  |  |
| Trickplay info | entità |  | Database | Database | Size and count of the preview tiles of a video. | src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/TrickplayInfo.cs, store:jellyfin.db/TrickplayInfos | `[{"at": "src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:89", "has": "TrickplayInfos"}]` |  |  |  |  |  |  |  |
| Viewer | attore | external |  |  | A person with an account who browses and plays media. |  | `[{"at": "Jellyfin.Api/Controllers/UserController.cs:209", "has": "AuthenticateByName"}]` |  | Jellyfin.Api/Controllers/UserController.cs:209, Jellyfin.Api/Controllers/ItemsController.cs:35 |  |  |  |  |  |
| Administrator | attore | external |  |  | The person who sets up and runs the server. |  | `[{"at": "MediaBrowser.Common/Api/Policies.cs:16", "has": "RequiresElevation"}]` |  | MediaBrowser.Common/Api/Policies.cs:16, Jellyfin.Api/Auth/CustomAuthenticationHandler.cs:58 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser that opens the web client and the pages the server serves. |  | `[{"at": "Jellyfin.Server/Properties/launchSettings.json:21", "has": "api-docs/swagger"}]` |  | Jellyfin.Server/Properties/launchSettings.json:21 |  |  |  |  |  |
| Client device | dispositivo | external |  |  | A television, phone or computer with a Jellyfin client, found or connected over the network. |  | `[{"at": "src/Jellyfin.Networking/AutoDiscoveryHost.cs:76", "has": "who is JellyfinServer?"}]` |  | src/Jellyfin.Networking/AutoDiscoveryHost.cs:76 |  |  |  |  |  |
| Server machine | dispositivo | external |  |  | The Linux, macOS or Windows machine, or the container, the server runs on. |  | `[{"at": "deployment/unraid/docker-templates/jellyfin.xml:31", "has": "8096"}]` |  | deployment/unraid/docker-templates/jellyfin.xml:23, .github/workflows/ci-tests.yml:18 |  |  |  |  |  |
| Prometheus | servizio o API | external |  |  | A metrics collector that reads /metrics when the administrator enables it. |  | `[{"at": "Jellyfin.Server/Jellyfin.Server.csproj:50", "has": "prometheus-net.AspNetCore"}]` |  | Jellyfin.Server/Startup.cs:253, Jellyfin.Server/Jellyfin.Server.csproj:50 |  | prometheus | piattaforma di integrazione | metrics collector | scrapes the metrics endpoint |
| Graylog | servizio o API | external |  |  | A log server the administrator may add to logging.json. |  | `[{"at": "Jellyfin.Server/Jellyfin.Server.csproj:58", "has": "Serilog.Sinks.Graylog"}]` |  | Jellyfin.Server/Jellyfin.Server.csproj:58 |  | graylog | piattaforma di integrazione | destination of the server log | log sink named in the logging configuration |
| Github Actions | servizio o API | external |  |  | Runs the workflows of the project. |  | `[{"at": ".github/workflows/ci-tests.yml:15", "has": "run-tests"}]` |  | .github/workflows/ci-tests.yml:1 |  | github.actions | provider | continuous integration | workflows started by pushes, pull requests, releases and schedules |
| GitHub CodeQL | servizio o API | external |  |  | The code scanning of GitHub. |  | `[{"at": ".github/workflows/ci-codeql-analysis.yml:44", "has": "codeql-action/analyze"}]` |  | .github/workflows/ci-codeql-analysis.yml:35 |  | github.codeql | provider | static security analysis | actions of a workflow |
| OpenAPI repository server | servizio o API | external |  |  | The project's own server that holds the published OpenAPI documents; its address is a secret of the CI. |  | `[{"at": ".github/workflows/openapi-merge.yml:44", "has": "/srv/incoming/openapi/unstable"}]` |  | .github/workflows/openapi-merge.yml:44 |  |  | provider | publication of the OpenAPI document | file copy and commands over SSH |

## 4. Flows

### First-run setup

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Startup routes, User manager, User, Configuration store, Configuration folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Startup routes | POST /Startup/User, POST /Startup/Complete |

**Effects**

| node | what |
| --- | --- |
| User | the administrator exists |
| Configuration folder | the wizard is marked completed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Startup routes | language, name and password of the first user | usa | Jellyfin.Api/Controllers/StartupController.cs:133 | [HttpPost("User")] |
| 2 | Startup routes | User manager | the first administrator | chiama | Jellyfin.Api/Controllers/StartupController.cs:116 | _userManager.InitializeAsync |
| 3 | User manager | User | the new user | scrive | Jellyfin.Server.Implementations/Users/UserManager.cs:769 | dbContext.Users.Add |
| 4 | Startup routes | Configuration store | wizard completed, remote access | chiama | Jellyfin.Api/Controllers/StartupController.cs:45 | SaveConfiguration |
| 5 | Configuration store | Configuration folder | system.xml | scrive | Emby.Server.Implementations/AppBase/BaseConfigurationManager.cs:168 | SerializeToFile |

### Sign-in with name and password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Viewer, Users routes, Session manager, User manager, User, Device manager, Device, Event consumers, Activity log, Activity log entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Users routes | POST /Users/AuthenticateByName |

**Effects**

| node | what |
| --- | --- |
| Device | an access token for the device, returned to the client |
| Activity log entry | the sign-in is recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Users routes | name and password | usa | Jellyfin.Api/Controllers/UserController.cs:209 | AuthenticateByName |
| 2 | Users routes | Session manager | sign-in request | chiama | Jellyfin.Api/Controllers/UserController.cs:218 | AuthenticateNewSession |
| 3 | Session manager | User manager | credentials | chiama | Emby.Server.Implementations/Session/SessionManager.cs:1735 | _userManager.AuthenticateUser |
| 4 | User | User manager | password hash | legge | Jellyfin.Server.Implementations/Users/UserManager.cs:552 | CreateDbContext |
| 5 | Session manager | Device manager | device with its access token | chiama | Emby.Server.Implementations/Session/SessionManager.cs:1810 | _deviceManager.CreateDevice |
| 6 | Device manager | Device | device and token | scrive | Jellyfin.Server.Implementations/Devices/DeviceManager.cs:103 | Devices.Add |
| 7 | Session manager | Event consumers | successful or failed sign-in | attiva | Emby.Server.Implementations/Session/SessionManager.cs:1780 | AuthenticationResultEventArgs |
| 8 | Event consumers | Activity log | sign-in entry | chiama | Jellyfin.Server.Implementations/Events/Consumers/Security/AuthenticationSucceededLogger.cs:33 | _activityManager.CreateAsync |
| 9 | Activity log | Activity log entry | entry | scrive | Jellyfin.Server.Implementations/Activity/ActivityManager.cs:44 | ActivityLogs.Add |

### Sign-in with Quick Connect

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Viewer, Quick Connect routes, Quick Connect, Session manager, Device manager, Device, Users routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Quick Connect routes | POST /QuickConnect/Initiate, POST /QuickConnect/Authorize |
| rotta | Users routes | POST /Users/AuthenticateWithQuickConnect |

**Effects**

| node | what |
| --- | --- |
| Device | an access token for the new device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Quick Connect routes | request of a code, then its approval from a signed-in client | usa | Jellyfin.Api/Controllers/QuickConnectController.cs:54 | Initiate |
| 2 | Quick Connect routes | Quick Connect | code approved by a user | chiama | Jellyfin.Api/Controllers/QuickConnectController.cs:114 | AuthorizeRequest |
| 3 | Quick Connect | Session manager | sign-in without password | chiama | Emby.Server.Implementations/QuickConnect/QuickConnectManager.cs:154 | _sessionManager.AuthenticateDirect |
| 4 | Session manager | Device manager | device with its access token | chiama | Emby.Server.Implementations/Session/SessionManager.cs:1810 | _deviceManager.CreateDevice |
| 5 | Device manager | Device | device and token | scrive | Jellyfin.Server.Implementations/Devices/DeviceManager.cs:103 | Devices.Add |
| 6 | Users routes | Quick Connect | the secret of the request, against the result | chiama | Jellyfin.Api/Controllers/UserController.cs:252 | GetAuthorizedRequest |

### Sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Viewer, Sessions routes, Session manager, Device manager, Device |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Sessions routes | POST /Sessions/Logout |

**Effects**

| node | what |
| --- | --- |
| Device | the token no longer exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Sessions routes | sign-out | usa | Jellyfin.Api/Controllers/SessionController.cs:427 | Sessions/Logout |
| 2 | Sessions routes | Session manager | access token | chiama | Jellyfin.Api/Controllers/SessionController.cs:432 | _sessionManager.Logout |
| 3 | Session manager | Device manager | device to forget | chiama | Emby.Server.Implementations/Session/SessionManager.cs:1842 | _deviceManager.DeleteDevice |
| 4 | Device manager | Device | deletion | scrive | Jellyfin.Server.Implementations/Devices/DeviceManager.cs:216 | dbContext.Devices |

### Device removal

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Devices routes, Session manager, Device manager, Device |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Devices routes | DELETE /Devices |

**Effects**

| node | what |
| --- | --- |
| Device | the device must sign in again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Devices routes | devices to remove | usa | Jellyfin.Api/Controllers/DevicesController.cs:125 | [HttpDelete] |
| 2 | Devices routes | Session manager | each session of the device | chiama | Jellyfin.Api/Controllers/DevicesController.cs:142 | _sessionManager.Logout |
| 3 | Session manager | Device manager | device to forget | chiama | Emby.Server.Implementations/Session/SessionManager.cs:1842 | _deviceManager.DeleteDevice |
| 4 | Device manager | Device | deletion | scrive | Jellyfin.Server.Implementations/Devices/DeviceManager.cs:216 | dbContext.Devices |

### Password reset by PIN

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Viewer, Users routes, User manager, Password reset files, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Users routes | POST /Users/ForgotPassword, POST /Users/ForgotPassword/Pin |

**Effects**

| node | what |
| --- | --- |
| Password reset files | the PIN file on the server machine |
| User | the password is the PIN |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Users routes | user name, then the PIN | usa | Jellyfin.Api/Controllers/UserController.cs:541 | ForgotPassword |
| 2 | Users routes | User manager | reset request | chiama | Jellyfin.Api/Controllers/UserController.cs:555 | StartForgotPasswordProcess |
| 3 | User manager | Password reset files | PIN and expiry | scrive | Jellyfin.Server.Implementations/Users/DefaultPasswordResetProvider.cs:116 | AsyncFile.Create(pinFile) |
| 4 | Password reset files | User manager | PIN to compare | legge | Jellyfin.Server.Implementations/Users/DefaultPasswordResetProvider.cs:58 | AsyncFile.OpenRead |
| 5 | User manager | User | new password hash | scrive | Jellyfin.Server.Implementations/Users/UserManager.cs:444 | SaveChangesAsync |

### User creation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Users routes, User manager, User, Event consumers, Activity log, Activity log entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Users routes | POST /Users/New |

**Effects**

| node | what |
| --- | --- |
| User | the user can sign in |
| Activity log entry | the creation is recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Users routes | name and password | usa | Jellyfin.Api/Controllers/UserController.cs:517 | [HttpPost("New")] |
| 2 | Users routes | User manager | new user | chiama | Jellyfin.Api/Controllers/UserController.cs:522 | CreateUserAsync |
| 3 | User manager | User | user | scrive | Jellyfin.Server.Implementations/Users/UserManager.cs:361 | dbContext.Users.Add |
| 4 | User manager | Event consumers | user created | attiva | Jellyfin.Server.Implementations/Users/UserManager.cs:365 | UserCreatedEventArgs |
| 5 | Event consumers | Activity log | entry | chiama | Jellyfin.Server.Implementations/Events/Consumers/Users/UserCreatedLogger.cs:31 | _activityManager.CreateAsync |
| 6 | Activity log | Activity log entry | entry | scrive | Jellyfin.Server.Implementations/Activity/ActivityManager.cs:44 | ActivityLogs.Add |

### User policy change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Users routes, User manager, User, Permission, Device access check, Session manager, Device manager, Device |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Users routes | POST /Users/{userId}/Policy |

**Effects**

| node | what |
| --- | --- |
| Permission | the new permissions hold |
| User | the policy is saved |
| Device | the devices no longer allowed are signed out |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Users routes | permissions, libraries, devices | usa | Jellyfin.Api/Controllers/UserController.cs:412 | {userId}/Policy |
| 2 | Users routes | User manager | policy | chiama | Jellyfin.Api/Controllers/UserController.cs:454 | UpdatePolicyAsync |
| 3 | User manager | User | policy of the user | scrive | Jellyfin.Server.Implementations/Users/UserManager.cs:920 | dbContext.Update(user) |
| 4 | User manager | Permission | permissions of the user | scrive | Jellyfin.Server.Implementations/Users/UserManager.cs:920 | dbContext.Update(user) |
| 5 | User manager | Device access check | changed user | attiva | Jellyfin.Server.Implementations/Users/UserManager.cs:927 | OnUserUpdated |
| 6 | Device access check | Session manager | device no longer allowed | chiama | Jellyfin.Server.Implementations/Users/DeviceAccessHost.cs:91 | _sessionManager.Logout |
| 7 | Session manager | Device manager | device to forget | chiama | Emby.Server.Implementations/Session/SessionManager.cs:1842 | _deviceManager.DeleteDevice |
| 8 | Device manager | Device | deletion | scrive | Jellyfin.Server.Implementations/Devices/DeviceManager.cs:216 | dbContext.Devices |

### User deletion

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Users routes, Session manager, Device manager, Device, Playlists, User manager, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Users routes | DELETE /Users/{userId} |

**Effects**

| node | what |
| --- | --- |
| User | the user is gone |
| Device | the user's tokens are gone |
| Playlists | the user's playlists are removed or handed over |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Users routes | user to delete | usa | Jellyfin.Api/Controllers/UserController.cs:151 | [HttpDelete("{userId}")] |
| 2 | Users routes | Session manager | tokens to revoke | chiama | Jellyfin.Api/Controllers/UserController.cs:163 | RevokeUserTokens |
| 3 | Session manager | Device manager | devices to forget | chiama | Emby.Server.Implementations/Session/SessionManager.cs:1842 | _deviceManager.DeleteDevice |
| 4 | Device manager | Device | deletion | scrive | Jellyfin.Server.Implementations/Devices/DeviceManager.cs:216 | dbContext.Devices |
| 5 | Users routes | Playlists | playlists of the user | chiama | Jellyfin.Api/Controllers/UserController.cs:164 | RemovePlaylistsAsync |
| 6 | Users routes | User manager | user | chiama | Jellyfin.Api/Controllers/UserController.cs:165 | DeleteUserAsync |
| 7 | User manager | User | deletion | scrive | Jellyfin.Server.Implementations/Users/UserManager.cs:410 | dbContext.Users.Remove |

### API key creation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, API key routes, API keys, API key |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API key routes | POST /Auth/Keys |

**Effects**

| node | what |
| --- | --- |
| API key | a key another program can use |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | API key routes | name of the program | usa | Jellyfin.Api/Controllers/ApiKeyController.cs:54 | [HttpPost("Keys")] |
| 2 | API key routes | API keys | name of the program | chiama | Jellyfin.Api/Controllers/ApiKeyController.cs:59 | CreateApiKey |
| 3 | API keys | API key | key | scrive | Jellyfin.Server.Implementations/Security/AuthenticationManager.cs:32 | ApiKeys.Add |

### Token check of a request

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Request pipeline, Token check, Device manager, Device, API key, User manager, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Request pipeline | any request |

**Effects**

| node | what |
| --- | --- |
| Token check | the identity and role of the request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Request pipeline | Token check | request with its token | chiama | Jellyfin.Server/Startup.cs:232 | UseAuthentication |
| 2 | Token check | Device manager | token | chiama | Jellyfin.Server.Implementations/Security/AuthorizationContext.cs:132 | _deviceManager.GetDevices |
| 3 | Device | Device manager | device of the token, loaded at start | legge | Jellyfin.Server.Implementations/Devices/DeviceManager.cs:50 | dbContext.Devices |
| 4 | API key | Token check | API key of the token | legge | Jellyfin.Server.Implementations/Security/AuthorizationContext.cs:195 | ApiKeys |
| 5 | Token check | User manager | id of the user | chiama | Jellyfin.Server.Implementations/Security/AuthorizationContext.cs:186 | _userManager.GetUserById |
| 6 | User | User manager | user with permissions | legge | Jellyfin.Server.Implementations/Users/UserManager.cs:137 | dbContext.Users |

### Web client delivery

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Browser, Request pipeline, Web client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Request pipeline | GET /web/ |

**Effects**

| node | what |
| --- | --- |
| Web client | the application opens in the browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Request pipeline | request of the start page | chiama | Jellyfin.Server/Startup.cs:173 | UseBaseUrlRedirection |
| 2 | Web client | Request pipeline | static files of the web client | legge | Jellyfin.Server/Startup.cs:216 | ApplicationPaths.WebPath |

### Library creation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Library structure routes, Library manager, File watcher, Library definitions folder, Task manager, Scan media library |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Library structure routes | POST /Library/VirtualFolders |

**Effects**

| node | what |
| --- | --- |
| Library definitions folder | the library exists |
| Scan media library | the library is scanned |
| File watcher | the new folders are watched |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Library structure routes | name, kind and folders of the library | usa | Jellyfin.Api/Controllers/LibraryStructureController.cs:89 | [HttpPost] |
| 2 | Library structure routes | Library manager | library options | chiama | Jellyfin.Api/Controllers/LibraryStructureController.cs:107 | AddVirtualFolder |
| 3 | Library manager | File watcher | pause and restart of the watch | chiama | Emby.Server.Implementations/Library/LibraryManager.cs:3838 | LibraryMonitor.Stop |
| 4 | Library manager | Library definitions folder | folder, options.xml and shortcuts | scrive | Emby.Server.Implementations/Library/LibraryManager.cs:3851 | SaveLibraryOptions |
| 5 | Library manager | Task manager | request of a scan | chiama | Emby.Server.Implementations/Library/LibraryManager.cs:3294 | QueueScheduledTask<RefreshMediaLibraryTask> |
| 6 | Task manager | Scan media library | start | attiva | Emby.Server.Implementations/ScheduledTasks/ScheduledTaskWorker.cs:331 | ScheduledTask.ExecuteAsync |

### Library scan

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Administrator, Library routes, Library manager, Task manager, Scan media library, Media folders, File resolvers, Item repository, Media item, Provider manager, Post-scan tasks, Collections, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Scan media library | every 12 hours |
| rotta | Library routes | POST /Library/Refresh |

**Effects**

| node | what |
| --- | --- |
| Media item | the library mirrors the folders |
| Provider manager | new items get their metadata |
| Collections | automatic collections |
| Database | statistics refreshed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Library routes | request of a scan | usa | Jellyfin.Api/Controllers/LibraryController.cs:337 | Library/Refresh |
| 2 | Library routes | Library manager | request of a scan | chiama | Jellyfin.Api/Controllers/LibraryController.cs:344 | ValidateMediaLibrary |
| 3 | Library manager | Task manager | scan task to queue | chiama | Emby.Server.Implementations/Library/LibraryManager.cs:1406 | CancelIfRunningAndQueue<RefreshMediaLibraryTask> |
| 4 | Task manager | Scan media library | start | attiva | Emby.Server.Implementations/ScheduledTasks/ScheduledTaskWorker.cs:331 | ScheduledTask.ExecuteAsync |
| 5 | Scan media library | Library manager | scan | chiama | Emby.Server.Implementations/ScheduledTasks/Tasks/RefreshMediaLibraryTask.cs:63 | ValidateMediaLibraryInternal |
| 6 | Media folders | Library manager | files and folders found | legge | MediaBrowser.Controller/Entities/Folder.cs:925 | GetFileSystemChildren |
| 7 | Library manager | File resolvers | files to recognize | chiama | Emby.Server.Implementations/Library/LibraryManager.cs:1031 | ResolvePaths |
| 8 | Library manager | Item repository | new and changed items | chiama | Emby.Server.Implementations/Library/LibraryManager.cs:2491 | _persistenceService.SaveItems |
| 9 | Item repository | Media item | items | scrive | Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs:346 | BaseItems.Add |
| 10 | Library manager | Provider manager | item to refresh | chiama | MediaBrowser.Controller/Entities/BaseItem.cs:1592 | RefreshSingleItem |
| 11 | Library manager | Post-scan tasks | end of the scan | attiva | Emby.Server.Implementations/Library/LibraryManager.cs:1555 | task.Run |
| 12 | Post-scan tasks | Collections | films of a same collection | chiama | Emby.Server.Implementations/Library/Validators/CollectionPostScanTask.cs:125 | CreateCollectionAsync |
| 13 | Post-scan tasks | Database | new statistics | chiama | Emby.Server.Implementations/Data/RefreshDatabaseStatisticsPostScanTask.cs:32 | RefreshStatistics |

### File change detection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Media folders, File watcher, Provider manager, Library routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | File watcher | a file in a media folder changes |
| rotta | Library routes | POST /Library/Media/Updated |

**Effects**

| node | what |
| --- | --- |
| Provider manager | the changed folder or item is refreshed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Media folders | File watcher | created, changed, renamed or deleted file | attiva | Emby.Server.Implementations/IO/LibraryMonitor.cs:270 | newWatcher.Changed += |
| 2 | Library routes | File watcher | path another program changed | chiama | Jellyfin.Api/Controllers/LibraryController.cs:655 | ReportFileSystemChanged |
| 3 | File watcher | Provider manager | item to refresh after the quiet period | chiama | MediaBrowser.Controller/Entities/BaseItem.cs:2331 | ProviderManager.QueueRefresh |

### Metadata refresh of an item

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Administrator, Item refresh routes, Provider manager, Media probing, Media encoder, FFmpeg, Local images, NFO metadata, TMDb plugin, TMDb, OMDb plugin, OMDb, MusicBrainz plugin, MusicBrainz, TheAudioDB plugin, TheAudioDB, Studio images plugin, GitHub, Metadata folder, Item repository, Media item, Media stream, Chapter manager, Chapter, Media folders |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Item refresh routes | POST /Items/{itemId}/Refresh |

**Effects**

| node | what |
| --- | --- |
| Media item | titles, descriptions, ids, people |
| Metadata folder | the images |
| Media stream | the streams |
| Chapter | the chapters |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Item refresh routes | refresh options | usa | Jellyfin.Api/Controllers/ItemRefreshController.cs:58 | {itemId}/Refresh |
| 2 | Item refresh routes | Provider manager | item to refresh | chiama | Jellyfin.Api/Controllers/ItemRefreshController.cs:91 | _providerManager.QueueRefresh |
| 3 | Provider manager | Local images | images beside the item | chiama | MediaBrowser.Providers/Manager/MetadataService.cs:121 | GetImageProviders |
| 4 | Media folders | Local images | images beside the media | legge | MediaBrowser.LocalMetadata/Images/LocalImageProvider.cs:133 | GetFiles(item |
| 5 | Provider manager | NFO metadata | item to read from disk | chiama | MediaBrowser.Providers/Manager/MetadataService.cs:814 | provider.GetMetadata |
| 6 | Provider manager | TMDb plugin | item to look up | chiama | MediaBrowser.Providers/Manager/MetadataService.cs:975 | provider.GetMetadata |
| 7 | TMDb plugin | TMDb | movie, series, season, episode or person | chiama | MediaBrowser.Providers/Plugins/Tmdb/TmdbClientManager.cs:83 | _tmDbClient.GetMovieAsync |
| 8 | Provider manager | OMDb plugin | item to look up | chiama | MediaBrowser.Providers/Manager/MetadataService.cs:975 | provider.GetMetadata |
| 9 | OMDb plugin | OMDb | movie, series or episode | chiama | MediaBrowser.Providers/Plugins/Omdb/OmdbProvider.cs:335 | GetFromJsonAsync |
| 10 | Provider manager | MusicBrainz plugin | album or artist to look up | chiama | MediaBrowser.Providers/Manager/MetadataService.cs:975 | provider.GetMetadata |
| 11 | MusicBrainz plugin | MusicBrainz | release, release group or artist | chiama | MediaBrowser.Providers/Plugins/MusicBrainz/MusicBrainzQueryExtensions.cs:62 | LookupReleaseAsync |
| 12 | Provider manager | TheAudioDB plugin | album or artist to look up | chiama | MediaBrowser.Providers/Manager/MetadataService.cs:975 | provider.GetMetadata |
| 13 | TheAudioDB plugin | TheAudioDB | album or artist | chiama | MediaBrowser.Providers/Plugins/AudioDb/AudioDbAlbumProvider.cs:191 | GetAsync(url |
| 14 | Provider manager | Studio images plugin | studio without an image | chiama | MediaBrowser.Providers/Manager/MetadataService.cs:121 | GetImageProviders |
| 15 | Studio images plugin | GitHub | list of thumbnails and the image | chiama | MediaBrowser.Providers/Plugins/StudioImages/StudiosImageProvider.cs:115 | GetAsync(url |
| 16 | Provider manager | Media probing | media file | chiama | MediaBrowser.Providers/MediaInfo/ProbeProvider.cs:332 | ProbeVideo |
| 17 | Media probing | Media encoder | file to probe | chiama | MediaBrowser.Providers/MediaInfo/FFProbeVideoInfo.cs:170 | _mediaEncoder.GetMediaInfo |
| 18 | Media encoder | FFmpeg | FFprobe command | attiva | MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:524 | new Process |
| 19 | Media probing | Media stream | streams of the file | scrive | MediaBrowser.Providers/MediaInfo/FFProbeVideoInfo.cs:272 | SaveMediaStreams |
| 20 | Media probing | Chapter manager | chapters of the file | chiama | MediaBrowser.Providers/MediaInfo/FFProbeVideoInfo.cs:294 | SaveChapters |
| 21 | Chapter manager | Chapter | chapters | scrive | Emby.Server.Implementations/Chapters/ChapterManager.cs:257 | SaveChapters |
| 22 | Provider manager | Metadata folder | downloaded images | scrive | MediaBrowser.Providers/Manager/ImageSaver.cs:300 | new FileStream |
| 23 | Provider manager | Item repository | item with the merged metadata | chiama | MediaBrowser.Providers/Manager/MetadataService.cs:314 | UpdateToRepositoryAsync |
| 24 | Item repository | Media item | item | scrive | Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs:360 | BaseItems.Attach |

### Identification of an item by hand

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Administrator, Item lookup routes, Provider manager, TMDb plugin, TMDb, Item repository, Media item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Item lookup routes | POST /Items/RemoteSearch/Movie, POST /Items/RemoteSearch/Apply/{itemId} |

**Effects**

| node | what |
| --- | --- |
| Media item | the item is the chosen one |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Item lookup routes | title and year, then the chosen result | usa | Jellyfin.Api/Controllers/ItemLookupController.cs:88 | RemoteSearch/Movie |
| 2 | Item lookup routes | Provider manager | search | chiama | Jellyfin.Api/Controllers/ItemLookupController.cs:91 | GetRemoteSearchResults |
| 3 | Provider manager | TMDb plugin | search | chiama | MediaBrowser.Providers/Manager/ProviderManager.cs:985 | GetSearchResults |
| 4 | TMDb plugin | TMDb | search of a movie, series, person or collection | chiama | MediaBrowser.Providers/Plugins/Tmdb/TmdbClientManager.cs:453 | SearchMovieAsync |
| 5 | Provider manager | Item repository | item with the chosen ids | chiama | MediaBrowser.Providers/Manager/MetadataService.cs:314 | UpdateToRepositoryAsync |
| 6 | Item repository | Media item | item | scrive | Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs:360 | BaseItems.Attach |

### Metadata editing

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Item update routes, Library manager, Provider manager, NFO metadata, Media folders, Item repository, Media item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Item update routes | POST /Items/{itemId} |

**Effects**

| node | what |
| --- | --- |
| Media item | the edited metadata |
| Media folders | the NFO file, where the library asks for it |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Item update routes | edited fields | usa | Jellyfin.Api/Controllers/ItemUpdateController.cs:72 | Items/{itemId} |
| 2 | Item update routes | Library manager | edited item | chiama | Jellyfin.Api/Controllers/ItemUpdateController.cs:109 | UpdateToRepositoryAsync |
| 3 | Library manager | Item repository | item | chiama | Emby.Server.Implementations/Library/LibraryManager.cs:2716 | _persistenceService.SaveItems |
| 4 | Item repository | Media item | item | scrive | Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs:360 | BaseItems.Attach |
| 5 | Library manager | Provider manager | item to save beside the media | chiama | Emby.Server.Implementations/Library/LibraryManager.cs:2799 | ProviderManager.SaveMetadataAsync |
| 6 | Provider manager | NFO metadata | item | chiama | MediaBrowser.Providers/Manager/ProviderManager.cs:832 | saver.SaveAsync |
| 7 | NFO metadata | Media folders | NFO file | scrive | MediaBrowser.XbmcMetadata/Savers/BaseNfoSaver.cs:230 | new FileStream |

### Library browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, Items routes, Library manager, Item repository, Media item, Views and next up |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Items routes | GET /Items |

**Effects**

| node | what |
| --- | --- |
| Views and next up | the list of items returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Items routes | folder, filters and order | usa | Jellyfin.Api/Controllers/ItemsController.cs:171 | [HttpGet("Items")] |
| 2 | Items routes | Library manager | query limited to what the user may see | chiama | Jellyfin.Api/Controllers/ItemsController.cs:595 | folder.GetItems(query) |
| 3 | Library manager | Item repository | query | chiama | Emby.Server.Implementations/Library/LibraryManager.cs:2034 | _itemRepository.GetItems |
| 4 | Media item | Item repository | items found | legge | Jellyfin.Server.Implementations/Item/BaseItemRepository.Querying.cs:91 | BaseItems |
| 5 | Items routes | Views and next up | items to describe for the client | chiama | Jellyfin.Api/Controllers/ItemsController.cs:629 | GetBaseItemDtos |

### Home views and next episode

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, User views routes, TV shows routes, Views and next up, Library manager, Item repository, User data, Media item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User views routes | GET /UserViews |
| rotta | TV shows routes | GET /Shows/NextUp |

**Effects**

| node | what |
| --- | --- |
| Views and next up | the views and the next episodes returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | User views routes | request of the home views | usa | Jellyfin.Api/Controllers/UserViewsController.cs:65 | UserViews |
| 2 | Viewer | TV shows routes | request of the next episodes | usa | Jellyfin.Api/Controllers/TvShowsController.cs:75 | NextUp |
| 3 | User views routes | Views and next up | user | chiama | Jellyfin.Api/Controllers/UserViewsController.cs:88 | GetUserViews |
| 4 | TV shows routes | Views and next up | user and libraries | chiama | Jellyfin.Api/Controllers/TvShowsController.cs:102 | GetNextUp |
| 5 | Views and next up | Library manager | series being watched | chiama | Emby.Server.Implementations/TV/TVSeriesManager.cs:105 | GetNextUpSeriesKeys |
| 6 | Library manager | Item repository | query | chiama | Emby.Server.Implementations/Library/LibraryManager.cs:1756 | _itemRepository.GetItemList |
| 7 | User data | Item repository | last played episodes | legge | Jellyfin.Server.Implementations/Item/NextUpService.cs:54 | context.UserData |
| 8 | Media item | Item repository | episodes not yet played | legge | Jellyfin.Server.Implementations/Item/NextUpService.cs:49 | context.BaseItems |

### Search in the library

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, Search routes, Search, Media item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Search routes | GET /Search/Hints |

**Effects**

| node | what |
| --- | --- |
| Search | the hints returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Search routes | words | usa | Jellyfin.Api/Controllers/SearchController.cs:80 | [HttpGet] |
| 2 | Search routes | Search | words and filters | chiama | Jellyfin.Api/Controllers/SearchController.cs:104 | GetSearchHintsAsync |
| 3 | Media item | Search | items that match | legge | Emby.Server.Implementations/Library/Search/SqlSearchProvider.cs:118 | dbContext.BaseItems |

### Similar items lookup

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Viewer, Library routes, Similar items, TMDb plugin, TMDb, ListenBrainz plugin, ListenBrainz, Cache folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Library routes | GET /Items/{itemId}/Similar |

**Effects**

| node | what |
| --- | --- |
| Similar items | the similar items returned |
| Cache folder | the answers kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Library routes | item | usa | Jellyfin.Api/Controllers/LibraryController.cs:801 | Items/{itemId}/Similar |
| 2 | Library routes | Similar items | item and limits | chiama | Jellyfin.Api/Controllers/LibraryController.cs:840 | GetSimilarItemsAsync |
| 3 | Cache folder | Similar items | answers kept from before | legge | Emby.Server.Implementations/Library/SimilarItems/SimilarItemsManager.cs:178 | TryReadSimilarItemsCacheAsync |
| 4 | Similar items | TMDb plugin | movie or series | chiama | Emby.Server.Implementations/Library/SimilarItems/SimilarItemsManager.cs:203 | remoteProvider.GetSimilarItemsAsync |
| 5 | TMDb plugin | TMDb | recommendations | chiama | MediaBrowser.Providers/Plugins/Tmdb/Movies/TmdbMovieSimilarProvider.cs:69 | GetMovieRecommendationsPageAsync |
| 6 | Similar items | ListenBrainz plugin | artist | chiama | Emby.Server.Implementations/Library/SimilarItems/SimilarItemsManager.cs:203 | remoteProvider.GetSimilarItemsAsync |
| 7 | ListenBrainz plugin | ListenBrainz | similar artists | chiama | MediaBrowser.Providers/Plugins/ListenBrainz/Api/ListenBrainzLabsClient.cs:64 | GetFromJsonAsync |
| 8 | Similar items | Cache folder | answers to keep | scrive | Emby.Server.Implementations/Library/SimilarItems/SimilarItemsManager.cs:231 | SaveSimilarItemsCacheAsync |

### Playback negotiation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, Media info routes, Media sources, Media stream, Device manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Media info routes | POST /Items/{itemId}/PlaybackInfo |

**Effects**

| node | what |
| --- | --- |
| Media info routes | direct play, remux or transcode, with the address of the stream |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Media info routes | item and what the device can play | usa | Jellyfin.Api/Controllers/MediaInfoController.cs:116 | Items/{itemId}/PlaybackInfo |
| 2 | Device manager | Media info routes | capabilities of the device | legge | Jellyfin.Api/Controllers/MediaInfoController.cs:142 | GetCapabilities |
| 3 | Media info routes | Media sources | versions of the item | chiama | Jellyfin.Api/Helpers/MediaInfoHelper.cs:148 | GetPlaybackMediaSources |
| 4 | Media stream | Media sources | streams of each version | legge | Emby.Server.Implementations/Library/MediaSourceManager.cs:104 | GetMediaStreams |

### Direct play of a file

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, Videos routes, Audio routes, Media sources, Media folders |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Videos routes | GET /Videos/{itemId}/stream |
| rotta | Audio routes | GET /Audio/{itemId}/stream |

**Effects**

| node | what |
| --- | --- |
| Videos routes | the file streamed to the client |
| Audio routes | the file streamed to the client |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Videos routes | video to play | usa | Jellyfin.Api/Controllers/VideosController.cs:314 | {itemId}/stream |
| 2 | Viewer | Audio routes | track to play | usa | Jellyfin.Api/Controllers/AudioController.cs:88 | {itemId}/stream |
| 3 | Videos routes | Media sources | source of the item | chiama | Jellyfin.Api/Controllers/VideosController.cs:428 | GetStreamingState |
| 4 | Audio routes | Media sources | source of the item | chiama | Jellyfin.Api/Helpers/AudioHelper.cs:88 | GetStreamingState |
| 5 | Media folders | Videos routes | bytes of the file, by range | legge | Jellyfin.Api/Controllers/VideosController.cs:478 | GetStaticFileResult |
| 6 | Media folders | Audio routes | bytes of the file, by range | legge | Jellyfin.Api/Helpers/AudioHelper.cs:140 | GetStaticFileResult |

### HLS transcoding

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, HLS streaming routes, Media sources, HLS playlists, Keyframe extraction, Keyframe data, Transcode manager, Attachment extractor, FFmpeg, Media folders, Transcode folder, Log folder, Session manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | HLS streaming routes | GET /Videos/{itemId}/master.m3u8 and its segments |

**Effects**

| node | what |
| --- | --- |
| Transcode folder | the segments, sent to the client |
| Session manager | the session shows the transcode |
| Log folder | the FFmpeg log |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | HLS streaming routes | video and what the device can play | usa | Jellyfin.Api/Controllers/DynamicHlsController.cs:404 | master.m3u8 |
| 2 | HLS streaming routes | Media sources | source of the item | chiama | Jellyfin.Api/Helpers/StreamingHelpers.cs:129 | GetPlaybackMediaSources |
| 3 | HLS streaming routes | HLS playlists | request of the variant playlist | chiama | Jellyfin.Api/Controllers/DynamicHlsController.cs:1422 | CreateMainPlaylist |
| 4 | HLS playlists | Keyframe extraction | file | chiama | src/Jellyfin.MediaEncoding.Hls/Playlist/DynamicHlsPlaylistGenerator.cs:121 | TryExtractKeyframes |
| 5 | Keyframe data | Keyframe extraction | keyframes | legge | src/Jellyfin.MediaEncoding.Hls/Cache/CacheDecorator.cs:45 | GetKeyframeData |
| 6 | HLS streaming routes | Transcode manager | FFmpeg arguments | chiama | Jellyfin.Api/Controllers/DynamicHlsController.cs:1530 | StartFfMpeg |
| 7 | Transcode manager | Attachment extractor | video with embedded fonts | chiama | MediaBrowser.MediaEncoding/Transcoding/TranscodeManager.cs:408 | ExtractAllAttachments |
| 8 | Attachment extractor | FFmpeg | extraction command | attiva | MediaBrowser.MediaEncoding/Attachments/AttachmentExtractor.cs:172 | new Process |
| 9 | Transcode manager | FFmpeg | transcoding command | attiva | MediaBrowser.MediaEncoding/Transcoding/TranscodeManager.cs:492 | process.Start() |
| 10 | Media folders | FFmpeg | media file | legge | MediaBrowser.MediaEncoding/Transcoding/TranscodeManager.cs:417 | new Process |
| 11 | FFmpeg | Transcode folder | segments | scrive | MediaBrowser.MediaEncoding/Transcoding/TranscodeManager.cs:720 | GetTranscodePath |
| 12 | Transcode manager | Log folder | FFmpeg log | scrive | MediaBrowser.MediaEncoding/Transcoding/TranscodeManager.cs:466 | LogDirectoryPath |
| 13 | Transcode manager | Session manager | progress of the transcode | chiama | MediaBrowser.MediaEncoding/Transcoding/TranscodeManager.cs:351 | ReportTranscodingInfo |
| 14 | Transcode folder | HLS streaming routes | segment for the client | legge | Jellyfin.Api/Controllers/DynamicHlsController.cs:1563 | OnTranscodeBeginRequest |

### Stop of a transcode

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, HLS segment routes, Transcode manager, Transcode folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | HLS segment routes | DELETE /Videos/ActiveEncodings |

**Effects**

| node | what |
| --- | --- |
| Transcode folder | the segments of the job are deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | HLS segment routes | device and play session | usa | Jellyfin.Api/Controllers/HlsSegmentController.cs:103 | Videos/ActiveEncodings |
| 2 | HLS segment routes | Transcode manager | jobs to kill | chiama | Jellyfin.Api/Controllers/HlsSegmentController.cs:110 | KillTranscodingJobs |
| 3 | Transcode manager | Transcode folder | deletion of the partial files | scrive | MediaBrowser.MediaEncoding/Transcoding/TranscodeManager.cs:240 | DeletePartialStreamFiles |

### Playback report

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Viewer, Play state routes, Session manager, User data manager, User data, Event consumers, Activity log, Activity log entry, Transcode manager, User data notifier, NFO user data saver |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Play state routes | POST /Sessions/Playing, /Sessions/Playing/Progress, /Sessions/Playing/Stopped |

**Effects**

| node | what |
| --- | --- |
| User data | where the user stopped |
| Activity log entry | what was played |
| Transcode manager | the transcode of the session is stopped |
| User data notifier | the user's other sessions are told |
| NFO user data saver | the NFO file is written again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Play state routes | start, position and stop | usa | Jellyfin.Api/Controllers/PlaystateController.cs:217 | Sessions/Playing/Progress |
| 2 | Play state routes | Session manager | playback report | chiama | Jellyfin.Api/Controllers/PlaystateController.cs:223 | _sessionManager.OnPlaybackProgress |
| 3 | Session manager | User data manager | position and played state | chiama | Emby.Server.Implementations/Session/SessionManager.cs:998 | SaveUserData |
| 4 | User data manager | User data | position and played state | scrive | Emby.Server.Implementations/Library/UserDataManager.cs:77 | SaveChanges |
| 5 | User data manager | User data notifier | saved user data | attiva | Emby.Server.Implementations/Library/UserDataManager.cs:101 | UserDataSaved?.Invoke |
| 6 | User data manager | NFO user data saver | saved user data | attiva | Emby.Server.Implementations/Library/UserDataManager.cs:101 | UserDataSaved?.Invoke |
| 7 | Session manager | Event consumers | playback started or stopped | attiva | Emby.Server.Implementations/Session/SessionManager.cs:826 | _eventManager.PublishAsync |
| 8 | Event consumers | Activity log | entry | chiama | Jellyfin.Server.Implementations/Events/Consumers/Session/PlaybackStartLogger.cs:61 | _activityManager.CreateAsync |
| 9 | Activity log | Activity log entry | entry | scrive | Jellyfin.Server.Implementations/Activity/ActivityManager.cs:44 | ActivityLogs.Add |
| 10 | Play state routes | Transcode manager | end of the play session | chiama | Jellyfin.Api/Controllers/PlaystateController.cs:254 | KillTranscodingJobs |

### Played mark

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Viewer, Play state routes, User data manager, User data |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Play state routes | POST /UserPlayedItems/{itemId}, DELETE /UserPlayedItems/{itemId} |

**Effects**

| node | what |
| --- | --- |
| User data | the item is played or not played |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Play state routes | item played or not | usa | Jellyfin.Api/Controllers/PlaystateController.cs:72 | UserPlayedItems/{itemId} |
| 2 | Play state routes | User data manager | played state | chiama | MediaBrowser.Controller/Entities/BaseItem.cs:2290 | UserDataManager.SaveUserData |
| 3 | User data manager | User data | played state | scrive | Emby.Server.Implementations/Library/UserDataManager.cs:73 | UserData.Add |

### Favourite and rating

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Viewer, User library routes, User data manager, User data |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User library routes | POST /UserFavoriteItems/{itemId}, POST /UserItems/{itemId}/Rating |

**Effects**

| node | what |
| --- | --- |
| User data | the favourite or the rating |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | User library routes | favourite or rating | usa | Jellyfin.Api/Controllers/UserLibraryController.cs:220 | UserFavoriteItems/{itemId} |
| 2 | User library routes | User data manager | favourite or rating | chiama | Jellyfin.Api/Controllers/UserLibraryController.cs:697 | SaveUserData |
| 3 | User data manager | User data | favourite or rating | scrive | Emby.Server.Implementations/Library/UserDataManager.cs:77 | SaveChanges |

### Display preferences saving

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Viewer, Display preferences routes, Display preferences, Display preference, Custom display preference |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Display preferences routes | POST /DisplayPreferences/{displayPreferencesId} |

**Effects**

| node | what |
| --- | --- |
| Display preference | the preferences kept |
| Custom display preference | the client's values kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Display preferences routes | order, view and home sections | usa | Jellyfin.Api/Controllers/DisplayPreferencesController.cs:112 | {displayPreferencesId} |
| 2 | Display preferences routes | Display preferences | preferences | chiama | Jellyfin.Api/Controllers/DisplayPreferencesController.cs:220 | UpdateDisplayPreferences |
| 3 | Display preferences | Display preference | preferences | scrive | Jellyfin.Server.Implementations/Users/DisplayPreferencesManager.cs:137 | DisplayPreferences.Attach |
| 4 | Display preferences | Custom display preference | free values of the client | scrive | Jellyfin.Server.Implementations/Users/DisplayPreferencesManager.cs:115 | CustomItemDisplayPreferences |

### Image delivery

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Viewer, Images routes, Image processor, Image cache, Skia encoder, Metadata folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Images routes | GET /Items/{itemId}/Images/{imageType} |

**Effects**

| node | what |
| --- | --- |
| Image cache | the resized image, sent to the client |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Images routes | image and size | usa | Jellyfin.Api/Controllers/ImageController.cs:552 | Items/{itemId}/Images/{imageType} |
| 2 | Images routes | Image processor | image and size | chiama | Jellyfin.Api/Controllers/ImageController.cs:2006 | ProcessImage |
| 3 | Image cache | Image processor | image made before | legge | src/Jellyfin.Drawing/ImageProcessor.cs:197 | File.Exists(cacheFilePath) |
| 4 | Image processor | Skia encoder | image to resize | chiama | src/Jellyfin.Drawing/ImageProcessor.cs:204 | _imageEncoder.EncodeImage |
| 5 | Metadata folder | Skia encoder | original image | legge | src/Jellyfin.Drawing/ImageProcessor.cs:204 | originalImagePath |
| 6 | Skia encoder | Image cache | resized image | scrive | src/Jellyfin.Drawing/ImageProcessor.cs:204 | cacheFilePath |
| 7 | Image cache | Images routes | image sent to the client | legge | Jellyfin.Api/Controllers/ImageController.cs:2069 | PhysicalFile(imagePath |

### Remote image download

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Administrator, Remote images routes, Provider manager, TMDb, Metadata folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Remote images routes | POST /Items/{itemId}/RemoteImages/Download |

**Effects**

| node | what |
| --- | --- |
| Metadata folder | the image of the item |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Remote images routes | chosen image | usa | Jellyfin.Api/Controllers/RemoteImageController.cs:151 | RemoteImages/Download |
| 2 | Remote images routes | Provider manager | address of the image | chiama | Jellyfin.Api/Controllers/RemoteImageController.cs:166 | _providerManager.SaveImage |
| 3 | Provider manager | TMDb | image, from the service that offers it | chiama | MediaBrowser.Providers/Manager/ProviderManager.cs:213 | httpClient.GetAsync(url |
| 4 | Provider manager | Metadata folder | image file | scrive | MediaBrowser.Providers/Manager/ImageSaver.cs:300 | new FileStream |

### Subtitle delivery

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, Subtitles routes, Subtitle encoder, Media sources, FFmpeg, Data folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Subtitles routes | GET /Videos/{id}/{source}/Subtitles/{index}/Stream.{format} |

**Effects**

| node | what |
| --- | --- |
| Data folder | the extracted subtitle, kept, converted and sent to the client |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Subtitles routes | subtitle and format | usa | Jellyfin.Api/Controllers/SubtitleController.cs:215 | Subtitles/{routeIndex}/Stream.{routeFormat} |
| 2 | Subtitles routes | Subtitle encoder | subtitle and format | chiama | Jellyfin.Api/Controllers/SubtitleController.cs:560 | _subtitleEncoder.GetSubtitles |
| 3 | Subtitle encoder | Media sources | source of the subtitle | chiama | MediaBrowser.MediaEncoding/Subtitles/SubtitleEncoder.cs:128 | GetPlaybackMediaSources |
| 4 | Subtitle encoder | FFmpeg | extraction command | attiva | MediaBrowser.MediaEncoding/Subtitles/SubtitleEncoder.cs:898 | process.Start() |
| 5 | FFmpeg | Data folder | extracted subtitle | scrive | MediaBrowser.MediaEncoding/Subtitles/SubtitleEncoder.cs:541 | GetSubtitleCachePath |
| 6 | Data folder | Subtitle encoder | extracted subtitle | legge | MediaBrowser.MediaEncoding/Subtitles/SubtitleEncoder.cs:222 | GetSubtitleCachePath |

### Subtitle upload

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, Subtitles routes, Subtitle manager, Media folders, Provider manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Subtitles routes | POST /Videos/{itemId}/Subtitles |

**Effects**

| node | what |
| --- | --- |
| Media folders | the subtitle beside the video |
| Provider manager | the video is refreshed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Subtitles routes | subtitle file | usa | Jellyfin.Api/Controllers/SubtitleController.cs:459 | Videos/{itemId}/Subtitles |
| 2 | Subtitles routes | Subtitle manager | subtitle | chiama | Jellyfin.Api/Controllers/SubtitleController.cs:481 | UploadSubtitle |
| 3 | Subtitle manager | Media folders | subtitle file | scrive | MediaBrowser.Providers/Subtitles/SubtitleManager.cs:278 | AsyncFile.WriteOptions |
| 4 | Subtitles routes | Provider manager | video to refresh | chiama | Jellyfin.Api/Controllers/SubtitleController.cs:491 | QueueRefresh |

### Missing subtitle download

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Download missing subtitles, Library manager, Subtitle manager, Media folders |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Download missing subtitles | every 24 hours |

**Effects**

| node | what |
| --- | --- |
| Media folders | new subtitles beside the videos |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Library manager | Download missing subtitles | videos without subtitles | legge | MediaBrowser.Providers/MediaInfo/SubtitleScheduledTask.cs:125 | _libraryManager.GetItemList |
| 2 | Download missing subtitles | Subtitle manager | video and languages | chiama | MediaBrowser.Providers/MediaInfo/SubtitleScheduledTask.cs:188 | DownloadSubtitles |
| 3 | Subtitle manager | Media folders | subtitle a plugin found | scrive | MediaBrowser.Providers/Subtitles/SubtitleManager.cs:240 | TrySaveToFiles |

### Lyrics delivery

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, Lyrics routes, Lyric manager, Media folders |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Lyrics routes | GET /Audio/{itemId}/Lyrics |

**Effects**

| node | what |
| --- | --- |
| Lyric manager | the parsed lyrics returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Lyrics routes | track | usa | Jellyfin.Api/Controllers/LyricsController.cs:67 | Audio/{itemId}/Lyrics |
| 2 | Lyrics routes | Lyric manager | track | chiama | Jellyfin.Api/Controllers/LyricsController.cs:79 | GetLyricsAsync |
| 3 | Media folders | Lyric manager | lyric file | legge | MediaBrowser.Providers/Lyric/LyricManager.cs:283 | File.ReadAllTextAsync |

### Missing lyrics download

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Download missing lyrics, Lyric manager, Media folders |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Download missing lyrics | every 24 hours |

**Effects**

| node | what |
| --- | --- |
| Media folders | new lyric files |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Download missing lyrics | Lyric manager | track without lyrics | chiama | MediaBrowser.Providers/Lyric/LyricScheduledTask.cs:133 | DownloadLyricsAsync |
| 2 | Lyric manager | Media folders | lyric file a plugin found | scrive | MediaBrowser.Providers/Lyric/LyricManager.cs:446 | AsyncFile.WriteOptions |

### Trickplay tile generation

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Generate trickplay images, Trickplay manager, Media encoder, FFmpeg, Skia encoder, Trickplay folder, Trickplay info |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Generate trickplay images | daily at 03:00 |

**Effects**

| node | what |
| --- | --- |
| Trickplay folder | the tiles |
| Trickplay info | their description |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Generate trickplay images | Trickplay manager | video | chiama | MediaBrowser.Providers/Trickplay/TrickplayImagesTask.cs:103 | RefreshTrickplayDataAsync |
| 2 | Trickplay manager | Media encoder | video and interval | chiama | Jellyfin.Server.Implementations/Trickplay/TrickplayManager.cs:491 | ExtractVideoImagesOnIntervalAccelerated |
| 3 | Media encoder | FFmpeg | extraction command | attiva | MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:1043 | new Process |
| 4 | Trickplay manager | Skia encoder | frames of one tile | chiama | Jellyfin.Server.Implementations/Trickplay/TrickplayManager.cs:604 | CreateTrickplayTile |
| 5 | Trickplay manager | Trickplay folder | tiles | scrive | Jellyfin.Server.Implementations/Trickplay/TrickplayManager.cs:626 | MoveDirectory(workDir, outputDir) |
| 6 | Trickplay manager | Trickplay info | size and count of the tiles | scrive | Jellyfin.Server.Implementations/Trickplay/TrickplayManager.cs:724 | dbContext.Add(info) |

### Trickplay tile delivery

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, Trickplay routes, Trickplay manager, Trickplay info, Trickplay folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Trickplay routes | GET /Videos/{itemId}/Trickplay/{width}/{index}.jpg |

**Effects**

| node | what |
| --- | --- |
| Trickplay folder | the tile sent to the client |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Trickplay routes | tile while seeking | usa | Jellyfin.Api/Controllers/TrickplayController.cs:79 | Trickplay/{width}/{index}.jpg |
| 2 | Trickplay routes | Trickplay manager | video and width | chiama | Jellyfin.Api/Controllers/TrickplayController.cs:96 | GetTrickplayTilePathAsync |
| 3 | Trickplay info | Trickplay manager | size and count of the tiles | legge | Jellyfin.Server.Implementations/Trickplay/TrickplayManager.cs:879 | TrickplayInfos |
| 4 | Trickplay folder | Trickplay manager | path of the tile | legge | Jellyfin.Server.Implementations/Trickplay/TrickplayManager.cs:763 | GetTrickplayTilePathAsync |

### Trickplay tile migration

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Migrate trickplay image location, Trickplay manager, Trickplay folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Migrate trickplay image location | started by an administrator; no default trigger |

**Effects**

| node | what |
| --- | --- |
| Trickplay folder | the tiles where the library asks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Migrate trickplay image location | Trickplay manager | video and library options | chiama | MediaBrowser.Providers/Trickplay/TrickplayMoveImagesTask.cs:108 | MoveGeneratedTrickplayDataAsync |
| 2 | Trickplay manager | Trickplay folder | tiles moved | scrive | Jellyfin.Server.Implementations/Trickplay/TrickplayManager.cs:128 | MoveDirectory |

### Chapter image extraction

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Extract chapter images, Library manager, Chapter manager, Media encoder, FFmpeg, Chapter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Extract chapter images | daily at 02:00 |

**Effects**

| node | what |
| --- | --- |
| Chapter | the chapter has an image |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Library manager | Extract chapter images | videos with chapters | legge | Emby.Server.Implementations/ScheduledTasks/Tasks/ChapterImagesTask.cs:85 | _libraryManager.GetItemList |
| 2 | Extract chapter images | Chapter manager | video | chiama | Emby.Server.Implementations/ScheduledTasks/Tasks/ChapterImagesTask.cs:139 | RefreshChapterImages |
| 3 | Chapter manager | Media encoder | video and time | chiama | Emby.Server.Implementations/Chapters/ChapterManager.cs:183 | _encoder.ExtractVideoImage |
| 4 | Media encoder | FFmpeg | extraction command | attiva | MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:783 | new Process |
| 5 | Chapter manager | Chapter | image of the chapter | scrive | Emby.Server.Implementations/Chapters/ChapterManager.cs:257 | SaveChapters |

### Loudness measurement

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Audio normalization, FFmpeg, Item repository, Media item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Audio normalization | every 24 hours |

**Effects**

| node | what |
| --- | --- |
| Media item | the loudness of each track |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Audio normalization | FFmpeg | measuring command | attiva | Emby.Server.Implementations/ScheduledTasks/Tasks/AudioNormalizationTask.cs:246 | process.Start() |
| 2 | Audio normalization | Item repository | loudness of tracks and albums | chiama | Emby.Server.Implementations/ScheduledTasks/Tasks/AudioNormalizationTask.cs:187 | _persistenceService.SaveItems |
| 3 | Item repository | Media item | loudness | scrive | Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs:360 | BaseItems.Attach |

### Media segment scan

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Scan media segments, Media segments, Media segment |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Scan media segments | every 12 hours |

**Effects**

| node | what |
| --- | --- |
| Media segment | intros and credits known |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Scan media segments | Media segments | item | chiama | Emby.Server.Implementations/ScheduledTasks/Tasks/MediaSegmentExtractionTask.cs:96 | RunSegmentPluginProviders |
| 2 | Media segments | Media segment | segments a plugin found | scrive | Jellyfin.Server.Implementations/MediaSegments/MediaSegmentManager.cs:176 | MediaSegments.Add |

### Media segment delivery

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, Media segments routes, Media segments, Media segment |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Media segments routes | GET /MediaSegments/{itemId} |

**Effects**

| node | what |
| --- | --- |
| Media segments | the segments returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Media segments routes | item being played | usa | Jellyfin.Api/Controllers/MediaSegmentsController.cs:46 | {itemId} |
| 2 | Media segments routes | Media segments | item | chiama | Jellyfin.Api/Controllers/MediaSegmentsController.cs:60 | GetSegmentsAsync |
| 3 | Media segment | Media segments | segments | legge | Jellyfin.Server.Implementations/MediaSegments/MediaSegmentManager.cs:227 | db.MediaSegments |

### Keyframe extraction of the library

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Keyframe extractor, Keyframe extraction, FFmpeg, Keyframe data |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Keyframe extractor | started by an administrator; no default trigger |

**Effects**

| node | what |
| --- | --- |
| Keyframe data | the keyframes of each video |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Keyframe extractor | Keyframe extraction | video | chiama | src/Jellyfin.MediaEncoding.Hls/ScheduledTasks/KeyframeExtractionScheduledTask.cs:88 | TryExtractKeyframes |
| 2 | Keyframe extraction | FFmpeg | FFprobe command | attiva | src/Jellyfin.MediaEncoding.Keyframes/FfProbe/FfProbeKeyframeExtractor.cs:23 | new Process |
| 3 | Keyframe extraction | Keyframe data | keyframes | scrive | src/Jellyfin.MediaEncoding.Hls/Cache/CacheDecorator.cs:56 | SaveKeyframeDataAsync |

### Collection creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, Collections routes, Collections, Playlist and collection folders, Provider manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Collections routes | POST /Collections |

**Effects**

| node | what |
| --- | --- |
| Playlist and collection folders | the collection exists |
| Provider manager | its image and metadata are made |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Collections routes | name and items | usa | Jellyfin.Api/Controllers/CollectionController.cs:49 | [HttpPost] |
| 2 | Collections routes | Collections | name and items | chiama | Jellyfin.Api/Controllers/CollectionController.cs:59 | CreateCollectionAsync |
| 3 | Collections | Playlist and collection folders | folder of the collection | scrive | Emby.Server.Implementations/Collections/CollectionManager.cs:180 | Directory.CreateDirectory |
| 4 | Collections | Provider manager | collection to refresh | chiama | Emby.Server.Implementations/Collections/CollectionManager.cs:208 | QueueRefresh |

### Playlist creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, Playlists routes, Playlists, Playlist and collection folders, Provider manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Playlists routes | POST /Playlists |

**Effects**

| node | what |
| --- | --- |
| Playlist and collection folders | the playlist exists |
| Provider manager | its image is made |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Playlists routes | name and items | usa | Jellyfin.Api/Controllers/PlaylistsController.cs:76 | [HttpPost] |
| 2 | Playlists routes | Playlists | name and items | chiama | Jellyfin.Api/Controllers/PlaylistsController.cs:92 | CreatePlaylist |
| 3 | Playlists | Playlist and collection folders | folder of the playlist | scrive | Emby.Server.Implementations/Playlists/PlaylistManager.cs:137 | Directory.CreateDirectory |
| 4 | Playlists | Provider manager | playlist to refresh | chiama | Emby.Server.Implementations/Playlists/PlaylistManager.cs:267 | QueueRefresh |

### Watching together

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, SyncPlay routes, SyncPlay, Session manager, WebSocket, Client device |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | SyncPlay routes | POST /SyncPlay/New and the playback requests |

**Effects**

| node | what |
| --- | --- |
| Client device | every client of the group plays at the same point |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | SyncPlay routes | group, queue, play, pause, seek | usa | Jellyfin.Api/Controllers/SyncPlayController.cs:54 | [HttpPost("New")] |
| 2 | SyncPlay routes | SyncPlay | request of a session | chiama | Jellyfin.Api/Controllers/SyncPlayController.cs:148 | HandleRequest |
| 3 | SyncPlay | Session manager | command for every session of the group | chiama | Emby.Server.Implementations/SyncPlay/Group.cs:456 | SendSyncPlayCommand |
| 4 | Session manager | WebSocket | SyncPlay command | chiama | Emby.Server.Implementations/Session/SessionManager.cs:1332 | controller.SendMessage |
| 5 | WebSocket | Client device | SyncPlay command | trasferisce | Emby.Server.Implementations/HttpServer/WebSocketConnection.cs:112 | _socket.SendAsync |

### Remote control of a session

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Viewer, Sessions routes, Session manager, WebSocket, Client device |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Sessions routes | POST /Sessions/{sessionId}/Playing |

**Effects**

| node | what |
| --- | --- |
| Client device | the other client plays, pauses or shows a message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Sessions routes | command for another session | usa | Jellyfin.Api/Controllers/SessionController.cs:119 | Sessions/{sessionId}/Playing |
| 2 | Sessions routes | Session manager | play command | chiama | Jellyfin.Api/Controllers/SessionController.cs:143 | SendPlayCommand |
| 3 | Session manager | WebSocket | play command | chiama | Emby.Server.Implementations/Session/SessionManager.cs:1437 | SendMessageToSession |
| 4 | WebSocket | Client device | play command | trasferisce | Emby.Server.Implementations/Session/WebSocketController.cs:121 | socket.SendAsync |

### WebSocket connection

| field | value |
| --- | --- |
| area | comunicazioni |
| types | tecnico |
| nodes | Client device, WebSocket, Token check, Session manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | WebSocket | a client opens the socket |

**Effects**

| node | what |
| --- | --- |
| Session manager | the session can receive messages |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client device | WebSocket | upgrade request | chiama | Jellyfin.Api/Middleware/WebSocketHandlerMiddleware.cs:31 | IsWebSocketRequest |
| 2 | WebSocket | Token check | request with its token | chiama | Emby.Server.Implementations/HttpServer/WebSocketManager.cs:40 | _authService.Authenticate |
| 3 | WebSocket | Session manager | connection of the session | chiama | Emby.Server.Implementations/Session/SessionWebSocketListener.cs:117 | EnsureController |

### Notice of a library change

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Library manager, Library change notifier, Session manager, WebSocket, Client device |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Library change notifier | an item is added, updated or removed |

**Effects**

| node | what |
| --- | --- |
| Client device | the client reloads the list |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Library manager | Library change notifier | added, updated or removed item | attiva | Emby.Server.Implementations/EntryPoints/LibraryChangedNotifier.cs:80 | _libraryManager.ItemAdded |
| 2 | Library change notifier | Session manager | changed folders and items | chiama | Emby.Server.Implementations/EntryPoints/LibraryChangedNotifier.cs:295 | SendMessageToUserSessions |
| 3 | Session manager | WebSocket | library changed message | chiama | Emby.Server.Implementations/Session/SessionManager.cs:1346 | controller.SendMessage |
| 4 | WebSocket | Client device | library changed message | trasferisce | Emby.Server.Implementations/Session/WebSocketController.cs:121 | socket.SendAsync |

### Notice of a user data change

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | User data manager, User data notifier, Session manager, WebSocket, Client device |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | User data notifier | user data is saved |

**Effects**

| node | what |
| --- | --- |
| Client device | the other clients of the user show the new state |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User data manager | User data notifier | saved user data | attiva | Emby.Server.Implementations/EntryPoints/UserDataChangeNotifier.cs:52 | UserDataSaved |
| 2 | User data notifier | Session manager | changed items of the user | chiama | Emby.Server.Implementations/EntryPoints/UserDataChangeNotifier.cs:147 | SendMessageToUserSessions |
| 3 | Session manager | WebSocket | user data changed message | chiama | Emby.Server.Implementations/Session/SessionManager.cs:1346 | controller.SendMessage |
| 4 | WebSocket | Client device | user data changed message | trasferisce | Emby.Server.Implementations/Session/WebSocketController.cs:121 | socket.SendAsync |

### User data copy in the NFO file

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati, operativo |
| nodes | User data, User data manager, NFO user data saver, Provider manager, NFO metadata, Media folders |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | User data manager | user data is saved |
| cambio di un dato | User data | the row of the user and the item changes |

**Effects**

| node | what |
| --- | --- |
| Media folders | the NFO file repeats the played state |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User data manager | NFO user data saver | saved user data | attiva | MediaBrowser.XbmcMetadata/NfoUserDataSaver.cs:47 | UserDataSaved |
| 2 | NFO user data saver | Provider manager | item to save again | chiama | MediaBrowser.XbmcMetadata/NfoUserDataSaver.cs:79 | SaveMetadataAsync |
| 3 | Provider manager | NFO metadata | item | chiama | MediaBrowser.Providers/Manager/ProviderManager.cs:832 | saver.SaveAsync |
| 4 | NFO metadata | Media folders | NFO file with the played state | scrive | MediaBrowser.XbmcMetadata/Savers/BaseNfoSaver.cs:881 | userDataRepo.GetUserData |
| 5 | User data | Media folders | played state, position, favourite of the chosen user | stessa informazione | MediaBrowser.XbmcMetadata/Savers/BaseNfoSaver.cs:881 | GetUserData |

### Server discovery

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo, hardware |
| nodes | Client device, Auto discovery |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Auto discovery | a UDP datagram on port 7359 |

**Effects**

| node | what |
| --- | --- |
| Client device | the client knows the server's address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client device | Auto discovery | UDP question | chiama | src/Jellyfin.Networking/AutoDiscoveryHost.cs:76 | who is JellyfinServer? |
| 2 | Auto discovery | Client device | address, id and name of the server | trasferisce | src/Jellyfin.Networking/AutoDiscoveryHost.cs:112 | SendAsync |

### Tuner discovery

| field | value |
| --- | --- |
| area | live TV and recordings |
| types | funzionale, hardware |
| nodes | Administrator, Live TV routes, Tuner hosts, HDHomeRun tuner |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Live TV routes | GET /LiveTv/Tuners/Discover |

**Effects**

| node | what |
| --- | --- |
| Tuner hosts | the tuners found, returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Live TV routes | request of the tuners on the network | usa | Jellyfin.Api/Controllers/LiveTvController.cs:1102 | Tuners/Discover |
| 2 | Live TV routes | Tuner hosts | request | chiama | Jellyfin.Api/Controllers/LiveTvController.cs:1106 | DiscoverTuners |
| 3 | Tuner hosts | HDHomeRun tuner | UDP broadcast, then discover.json | chiama | src/Jellyfin.LiveTv/TunerHosts/HdHomerun/HdHomerunHost.cs:500 | IPAddress.Broadcast |

### Tuner setup

| field | value |
| --- | --- |
| area | live TV and recordings |
| types | funzionale |
| nodes | Administrator, Live TV routes, Tuner hosts, Configuration store, Configuration folder, Task manager, Refresh guide |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Live TV routes | POST /LiveTv/TunerHosts |

**Effects**

| node | what |
| --- | --- |
| Configuration folder | the tuner is saved |
| Refresh guide | the guide is refreshed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Live TV routes | kind and address of the tuner | usa | Jellyfin.Api/Controllers/LiveTvController.cs:950 | [HttpPost("TunerHosts")] |
| 2 | Live TV routes | Tuner hosts | tuner | chiama | Jellyfin.Api/Controllers/LiveTvController.cs:954 | SaveTunerHost |
| 3 | Tuner hosts | Configuration store | live TV configuration | chiama | src/Jellyfin.LiveTv/TunerHosts/TunerHostManager.cs:93 | SaveConfiguration("livetv" |
| 4 | Configuration store | Configuration folder | livetv.xml | scrive | Emby.Server.Implementations/AppBase/BaseConfigurationManager.cs:349 | SerializeToFile |
| 5 | Tuner hosts | Task manager | guide task to queue | chiama | src/Jellyfin.LiveTv/TunerHosts/TunerHostManager.cs:97 | CancelIfRunningAndQueue<RefreshGuideScheduledTask> |
| 6 | Task manager | Refresh guide | start | attiva | Emby.Server.Implementations/ScheduledTasks/ScheduledTaskWorker.cs:331 | ScheduledTask.ExecuteAsync |

### Listings provider setup

| field | value |
| --- | --- |
| area | live TV and recordings |
| types | funzionale |
| nodes | Administrator, Live TV routes, Listings providers, Schedules Direct, Configuration store, Configuration folder, Task manager, Refresh guide |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Live TV routes | POST /LiveTv/ListingProviders |

**Effects**

| node | what |
| --- | --- |
| Configuration folder | the guide source is saved |
| Refresh guide | the guide is refreshed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Live TV routes | kind of the guide, account or address | usa | Jellyfin.Api/Controllers/LiveTvController.cs:993 | [HttpPost("ListingProviders")] |
| 2 | Live TV routes | Listings providers | guide source | chiama | Jellyfin.Api/Controllers/LiveTvController.cs:1008 | SaveListingProvider |
| 3 | Listings providers | Schedules Direct | account to validate | chiama | src/Jellyfin.LiveTv/Listings/SchedulesDirect.cs:775 | /token |
| 4 | Listings providers | Configuration store | live TV configuration | chiama | src/Jellyfin.LiveTv/Listings/ListingsManager.cs:77 | SaveConfiguration("livetv" |
| 5 | Configuration store | Configuration folder | livetv.xml | scrive | Emby.Server.Implementations/AppBase/BaseConfigurationManager.cs:349 | SerializeToFile |
| 6 | Listings providers | Task manager | guide task to queue | chiama | src/Jellyfin.LiveTv/Listings/ListingsManager.cs:81 | CancelIfRunningAndQueue<RefreshGuideScheduledTask> |
| 7 | Task manager | Refresh guide | start | attiva | Emby.Server.Implementations/ScheduledTasks/ScheduledTaskWorker.cs:331 | ScheduledTask.ExecuteAsync |

### Guide refresh

| field | value |
| --- | --- |
| area | live TV and recordings |
| types | operativo |
| nodes | Refresh guide, Guide, Live TV manager, Tuner hosts, M3U source, HDHomeRun tuner, Listings providers, Schedules Direct, XMLTV source, Cache folder, Library manager, Item repository, Media item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Refresh guide | every 24 hours |

**Effects**

| node | what |
| --- | --- |
| Media item | the channels and the guide of the coming days |
| Cache folder | the XMLTV file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Refresh guide | Guide | start | chiama | src/Jellyfin.LiveTv/Guide/RefreshGuideScheduledTask.cs:60 | _guideManager.RefreshGuide |
| 2 | Guide | Live TV manager | channels and programmes wanted | chiama | src/Jellyfin.LiveTv/Guide/GuideManager.cs:185 | service.GetChannelsAsync |
| 3 | Live TV manager | Tuner hosts | channels of each tuner | chiama | src/Jellyfin.LiveTv/DefaultLiveTvService.cs:123 | _tunerHostManager.TunerHosts |
| 4 | Tuner hosts | M3U source | channel list | chiama | src/Jellyfin.LiveTv/TunerHosts/M3uParser.cs:65 | SendAsync |
| 5 | Tuner hosts | HDHomeRun tuner | lineup.json | chiama | src/Jellyfin.LiveTv/TunerHosts/HdHomerun/HdHomerunHost.cs:77 | lineup.json |
| 6 | Live TV manager | Listings providers | channel and period | chiama | src/Jellyfin.LiveTv/DefaultLiveTvService.cs:453 | _listingsManager.GetProgramsAsync |
| 7 | Listings providers | Schedules Direct | schedules and programmes | chiama | src/Jellyfin.LiveTv/Listings/SchedulesDirect.cs:129 | /schedules |
| 8 | Listings providers | XMLTV source | guide file | chiama | src/Jellyfin.LiveTv/Listings/XmlTvListingsProvider.cs:108 | GetAsync(info.Path |
| 9 | Listings providers | Cache folder | guide file | scrive | src/Jellyfin.LiveTv/Listings/XmlTvListingsProvider.cs:68 | xmltv |
| 10 | Guide | Library manager | channels and programmes as items | chiama | src/Jellyfin.LiveTv/Guide/GuideManager.cs:290 | _libraryManager.CreateItems |
| 11 | Library manager | Item repository | items | chiama | Emby.Server.Implementations/Library/LibraryManager.cs:2491 | _persistenceService.SaveItems |
| 12 | Item repository | Media item | channels and programmes | scrive | Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs:346 | BaseItems.Add |

### Live channel viewing

| field | value |
| --- | --- |
| area | live TV and recordings |
| types | funzionale, hardware |
| nodes | Viewer, Media info routes, Media sources, Live TV manager, Tuner hosts, M3U source, HDHomeRun tuner, Transcode folder, Live TV routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Media info routes | POST /LiveStreams/Open |
| rotta | Live TV routes | GET /LiveTv/LiveStreamFiles/{streamId}/stream.{container} |
| evento hardware | HDHomeRun tuner | the tuner sends the stream |

**Effects**

| node | what |
| --- | --- |
| Transcode folder | the live stream, shared by the clients |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Media info routes | channel to open | usa | Jellyfin.Api/Controllers/MediaInfoController.cs:270 | LiveStreams/Open |
| 2 | Media info routes | Media sources | channel to open | chiama | Jellyfin.Api/Helpers/MediaInfoHelper.cs:428 | OpenLiveStream |
| 3 | Media sources | Live TV manager | channel | chiama | Emby.Server.Implementations/Library/MediaSourceManager.cs:656 | provider.OpenMediaSource |
| 4 | Live TV manager | Tuner hosts | channel | chiama | src/Jellyfin.LiveTv/DefaultLiveTvService.cs:479 | _tunerHostManager.TunerHosts |
| 5 | Tuner hosts | M3U source | stream of the channel | chiama | src/Jellyfin.LiveTv/TunerHosts/SharedHttpStream.cs:59 | GetAsync(url |
| 6 | HDHomeRun tuner | Tuner hosts | stream of the channel over UDP | trasferisce | src/Jellyfin.LiveTv/TunerHosts/HdHomerun/HdHomerunUdpStream.cs:196 | udpClient.ReceiveAsync |
| 7 | Tuner hosts | Transcode folder | temporary file of the stream | scrive | src/Jellyfin.LiveTv/TunerHosts/HdHomerun/HdHomerunUdpStream.cs:167 | TempFilePath |
| 8 | Transcode folder | Live TV routes | stream sent to the client | legge | Jellyfin.Api/Controllers/LiveTvController.cs:1153 | GetLiveStreamInfoByUniqueId |

### Recording timer creation

| field | value |
| --- | --- |
| area | live TV and recordings |
| types | funzionale |
| nodes | Viewer, Live TV routes, Live TV manager, Timers, Timer files, Recording notifier, Session manager, WebSocket, Client device |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Live TV routes | POST /LiveTv/Timers |

**Effects**

| node | what |
| --- | --- |
| Timer files | the timer is kept |
| Client device | the clients show the timer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Live TV routes | programme to record | usa | Jellyfin.Api/Controllers/LiveTvController.cs:835 | [HttpPost("Timers")] |
| 2 | Live TV routes | Live TV manager | timer | chiama | Jellyfin.Api/Controllers/LiveTvController.cs:840 | CreateTimer |
| 3 | Live TV manager | Timers | timer | chiama | src/Jellyfin.LiveTv/DefaultLiveTvService.cs:256 | _timerManager.Add |
| 4 | Timers | Timer files | timers | scrive | src/Jellyfin.LiveTv/Timers/ItemDataProvider.cs:74 | File.WriteAllText |
| 5 | Live TV manager | Recording notifier | timer created | attiva | src/Jellyfin.LiveTv/Recordings/RecordingNotifier.cs:51 | TimerCreated |
| 6 | Recording notifier | Session manager | message for the users with live TV access | chiama | src/Jellyfin.LiveTv/Recordings/RecordingNotifier.cs:89 | SendMessageToUserSessions |
| 7 | Session manager | WebSocket | timer message | chiama | Emby.Server.Implementations/Session/SessionManager.cs:1346 | controller.SendMessage |
| 8 | WebSocket | Client device | timer message | trasferisce | Emby.Server.Implementations/Session/WebSocketController.cs:121 | socket.SendAsync |

### Recording of a programme

| field | value |
| --- | --- |
| area | live TV and recordings |
| types | operativo |
| nodes | Timers, Live TV manager, Recordings, Media sources, FFmpeg, Recordings folder, File watcher, Provider manager, TMDb plugin, TMDb |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Timers | the start of a timer |

**Effects**

| node | what |
| --- | --- |
| Recordings folder | the recorded programme |
| File watcher | the library learns of the file at the end |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Timers | Live TV manager | timer that fired | attiva | src/Jellyfin.LiveTv/DefaultLiveTvService.cs:65 | TimerFired += |
| 2 | Live TV manager | Recordings | programme and channel | chiama | src/Jellyfin.LiveTv/DefaultLiveTvService.cs:586 | RecordStream |
| 3 | Recordings | Provider manager | series to find | chiama | src/Jellyfin.LiveTv/Recordings/RecordingsManager.cs:471 | GetRemoteSearchResults |
| 4 | Provider manager | TMDb plugin | search | chiama | MediaBrowser.Providers/Manager/ProviderManager.cs:985 | GetSearchResults |
| 5 | TMDb plugin | TMDb | search of a series | chiama | MediaBrowser.Providers/Plugins/Tmdb/TmdbClientManager.cs:382 | SearchTvShowAsync |
| 6 | Recordings | Media sources | channel to open | chiama | src/Jellyfin.LiveTv/Recordings/RecordingsManager.cs:324 | OpenLiveStreamInternal |
| 7 | Recordings | FFmpeg | recording command, when the stream is encoded | attiva | src/Jellyfin.LiveTv/IO/EncodedRecorder.cs:115 | _process.Start() |
| 8 | FFmpeg | Recordings folder | recorded file | scrive | src/Jellyfin.LiveTv/IO/EncodedRecorder.cs:90 | EncoderPath |
| 9 | Recordings | Recordings folder | recorded file, when the stream is copied, and its NFO | scrive | src/Jellyfin.LiveTv/IO/DirectRecorder.cs:91 | new FileStream(targetFile |
| 10 | Recordings | File watcher | path being written | chiama | src/Jellyfin.LiveTv/Recordings/RecordingsManager.cs:342 | ReportFileSystemChangeBeginning |

### Internet channel refresh

| field | value |
| --- | --- |
| area | live TV and recordings |
| types | operativo |
| nodes | Refresh channels, Internet channels, Library manager, Item repository, Media item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Refresh channels | every 24 hours |

**Effects**

| node | what |
| --- | --- |
| Media item | the channels the plugins offer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Refresh channels | Internet channels | start | chiama | src/Jellyfin.LiveTv/Channels/RefreshChannelsScheduledTask.cs:68 | RefreshChannels |
| 2 | Internet channels | Library manager | channel as an item | chiama | src/Jellyfin.LiveTv/Channels/ChannelManager.cs:510 | _libraryManager.CreateItem |
| 3 | Library manager | Item repository | items | chiama | Emby.Server.Implementations/Library/LibraryManager.cs:2491 | _persistenceService.SaveItems |
| 4 | Item repository | Media item | channels | scrive | Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs:346 | BaseItems.Add |

### Upcoming and missing episode refresh

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Refresh upcoming and missing episodes, Library manager, Provider manager, TMDb plugin, TMDb, Media item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Refresh upcoming and missing episodes | every number of days given in the TMDb settings |

**Effects**

| node | what |
| --- | --- |
| Media item | the missing and coming episodes appear |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Library manager | Refresh upcoming and missing episodes | series of the chosen libraries | legge | MediaBrowser.Providers/Plugins/Tmdb/TV/TmdbUpcomingEpisodesTask.cs:98 | _libraryManager.GetItemList |
| 2 | Refresh upcoming and missing episodes | Provider manager | series to refresh | chiama | MediaBrowser.Providers/Plugins/Tmdb/TV/TmdbUpcomingEpisodesTask.cs:129 | ValidateChildren |
| 3 | Provider manager | TMDb plugin | series | chiama | MediaBrowser.Providers/Manager/MetadataService.cs:936 | provider.FetchAsync |
| 4 | TMDb plugin | TMDb | seasons and episodes of the series | chiama | MediaBrowser.Providers/Plugins/Tmdb/TV/TmdbMissingEpisodeProvider.cs:137 | _tmdbClientManager |
| 5 | TMDb plugin | Media item | virtual episodes | scrive | MediaBrowser.Providers/Plugins/Tmdb/TV/TmdbMissingEpisodeProvider.cs:641 | season.AddChild |

### Plugin installation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Packages routes, Plugin installer, Plugin repository, Plugins folder, Plugin manager, Event consumers, Session manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Packages routes | POST /Packages/Installed/{name} |

**Effects**

| node | what |
| --- | --- |
| Plugins folder | the plugin is on disk, loaded at the next start |
| Plugin manager | the plugin is listed |
| Session manager | the administrators are told |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Packages routes | plugin and version | usa | Jellyfin.Api/Controllers/PackageController.cs:105 | Packages/Installed/{name} |
| 2 | Packages routes | Plugin installer | package | chiama | Jellyfin.Api/Controllers/PackageController.cs:138 | InstallPackage |
| 3 | Plugin installer | Plugin repository | catalogue, then the package | chiama | Emby.Server.Implementations/Updates/InstallationManager.cs:564 | package.SourceUrl |
| 4 | Plugin installer | Plugins folder | files of the package | scrive | Emby.Server.Implementations/Updates/InstallationManager.cs:615 | ExtractToDirectoryAsync |
| 5 | Plugin installer | Plugin manager | manifest of the new plugin | chiama | Emby.Server.Implementations/Updates/InstallationManager.cs:621 | ImportPluginFrom |
| 6 | Plugin installer | Event consumers | plugin installed | attiva | Emby.Server.Implementations/Updates/InstallationManager.cs:341 | PluginInstalledEventArgs |
| 7 | Event consumers | Session manager | message for the administrators | chiama | Jellyfin.Server.Implementations/Events/Consumers/Updates/PluginInstalledNotifier.cs:29 | SendMessageToAdminSessions |

### Plugin update

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Update plugins, Plugin installer, Plugin repository, Plugins folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Update plugins | at start and every 24 hours |

**Effects**

| node | what |
| --- | --- |
| Plugins folder | the newer versions |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Update plugins | Plugin installer | request of the updates | chiama | Emby.Server.Implementations/ScheduledTasks/Tasks/PluginUpdateTask.cs:79 | GetAvailablePluginUpdates |
| 2 | Plugin installer | Plugin repository | catalogue, then the package | chiama | Emby.Server.Implementations/Updates/InstallationManager.cs:109 | GetFromJsonAsync |
| 3 | Plugin installer | Plugins folder | files of the package | scrive | Emby.Server.Implementations/Updates/InstallationManager.cs:615 | ExtractToDirectoryAsync |

### Plugin settings change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, TMDb settings, Dashboard routes, TMDb routes, TMDb plugin, TMDb, Plugins routes, Plugin manager, Plugins folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | TMDb settings | save of the TMDb page (the other five settings pages follow the same path) |
| rotta | Dashboard routes | GET /web/ConfigurationPage |

**Effects**

| node | what |
| --- | --- |
| Plugins folder | the configuration of the plugin |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | TMDb settings | options of the plugin | usa | MediaBrowser.Providers/Plugins/Tmdb/Configuration/config.html:10 | <h1>TMDb</h1> |
| 2 | TMDb settings | Dashboard routes | page embedded in the plugin | legge | Jellyfin.Api/Controllers/DashboardController.cs:87 | GetManifestResourceStream |
| 3 | TMDb settings | TMDb routes | image sizes of TMDb | chiama | MediaBrowser.Providers/Plugins/Tmdb/Configuration/config.html:187 | tmdb/ClientConfiguration |
| 4 | TMDb routes | TMDb plugin | request of the configuration | chiama | MediaBrowser.Providers/Plugins/Tmdb/Api/TmdbController.cs:39 | GetClientConfiguration |
| 5 | TMDb plugin | TMDb | configuration of the service | chiama | MediaBrowser.Providers/Plugins/Tmdb/TmdbClientManager.cs:682 | GetConfigAsync |
| 6 | TMDb settings | Plugins routes | options of the plugin | chiama | MediaBrowser.Providers/Plugins/Tmdb/Configuration/config.html:277 | updatePluginConfiguration |
| 7 | Plugins routes | Plugin manager | plugin | chiama | Jellyfin.Api/Controllers/PluginsController.cs:193 | _pluginManager.GetPlugin |
| 8 | Plugins routes | Plugins folder | configuration of the plugin | scrive | Jellyfin.Api/Controllers/PluginsController.cs:204 | UpdateConfiguration |

### Plugin start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Application host, Plugin manager, Plugins folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Application host | the server starts |

**Effects**

| node | what |
| --- | --- |
| Plugin manager | the plugins run in the server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application host | Plugin manager | start | chiama | Emby.Server.Implementations/ApplicationHost.cs:492 | _pluginManager.RegisterServices |
| 2 | Plugins folder | Plugin manager | assemblies of the plugins | legge | Emby.Server.Implementations/Plugins/PluginManager.cs:140 | LoadFromAssemblyPath |

### Server configuration change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Configuration routes, Configuration store, Configuration folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Configuration routes | POST /System/Configuration |

**Effects**

| node | what |
| --- | --- |
| Configuration folder | the new configuration |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Configuration routes | configuration | usa | Jellyfin.Api/Controllers/ConfigurationController.cs:62 | [HttpPost("Configuration")] |
| 2 | Configuration routes | Configuration store | configuration | chiama | Jellyfin.Api/Controllers/ConfigurationController.cs:67 | ReplaceConfiguration |
| 3 | Configuration store | Configuration folder | system.xml or the file of the named part | scrive | Emby.Server.Implementations/AppBase/BaseConfigurationManager.cs:349 | SerializeToFile |

### Task run on request

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Scheduled tasks routes, Task manager, Task files, Event consumers, Session manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Scheduled tasks routes | POST /ScheduledTasks/Running/{taskId} |

**Effects**

| node | what |
| --- | --- |
| Task files | the last result |
| Session manager | the administrators see the end of the task |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Scheduled tasks routes | task to start, or its triggers | usa | Jellyfin.Api/Controllers/ScheduledTasksController.cs:95 | Running/{taskId} |
| 2 | Scheduled tasks routes | Task manager | task | chiama | Jellyfin.Api/Controllers/ScheduledTasksController.cs:108 | _taskManager.Execute |
| 3 | Task manager | Task files | result, triggers | scrive | Emby.Server.Implementations/ScheduledTasks/ScheduledTaskWorker.cs:125 | JsonSerializer.Serialize |
| 4 | Task manager | Event consumers | task completed | attiva | Emby.Server.Implementations/ScheduledTasks/ScheduledTaskWorker.cs:526 | OnTaskCompleted |
| 5 | Event consumers | Session manager | message for the administrators | chiama | Jellyfin.Server.Implementations/Events/Consumers/System/TaskCompletedNotifier.cs:29 | SendMessageToAdminSessions |

### Backup creation

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Administrator, Backup routes, Backup service, Database, Configuration folder, Data folder, Backup folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Backup routes | POST /Backup/Create |

**Effects**

| node | what |
| --- | --- |
| Backup folder | the archive |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Backup routes | what to include | usa | Jellyfin.Api/Controllers/BackupController.cs:42 | [HttpPost("Create")] |
| 2 | Backup routes | Backup service | options | chiama | Jellyfin.Api/Controllers/BackupController.cs:47 | CreateBackupAsync |
| 3 | Database | Backup service | every table | legge | Jellyfin.Server.Implementations/FullSystemBackup/BackupService.cs:342 | BeginTransactionAsync |
| 4 | Configuration folder | Backup service | configuration files | legge | Jellyfin.Server.Implementations/FullSystemBackup/BackupService.cs:430 | ConfigurationDirectoryPath |
| 5 | Data folder | Backup service | collections, playlists, subtitles, trickplay | legge | Jellyfin.Server.Implementations/FullSystemBackup/BackupService.cs:433 | DataPath |
| 6 | Backup service | Backup folder | zip archive | scrive | Jellyfin.Server.Implementations/FullSystemBackup/BackupService.cs:314 | new ZipArchive |

### Backup restore

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Administrator, Backup routes, Backup service, Application host, Backup folder, Configuration folder, Data folder, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Backup routes | POST /Backup/Restore |
| comando | Application host | --restore-archive |

**Effects**

| node | what |
| --- | --- |
| Database | the restored rows |
| Configuration folder | the restored configuration |
| Data folder | the restored files |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Backup routes | archive to restore | usa | Jellyfin.Api/Controllers/BackupController.cs:57 | [HttpPost("Restore")] |
| 2 | Backup routes | Backup service | archive | chiama | Jellyfin.Api/Controllers/BackupController.cs:69 | ScheduleRestoreAndRestartServer |
| 3 | Backup service | Application host | restart with the archive to restore | scrive | Jellyfin.Server.Implementations/FullSystemBackup/BackupService.cs:77 | RestoreBackupPath |
| 4 | Application host | Backup service | archive, at the new start | chiama | Jellyfin.Server/Program.cs:208 | RestoreBackupAsync |
| 5 | Backup folder | Backup service | archive | legge | Jellyfin.Server.Implementations/FullSystemBackup/BackupService.cs:101 | ZipArchiveMode.Read |
| 6 | Backup service | Configuration folder | configuration files | scrive | Jellyfin.Server.Implementations/FullSystemBackup/BackupService.cs:155 | ConfigurationDirectoryPath |
| 7 | Backup service | Data folder | data files | scrive | Jellyfin.Server.Implementations/FullSystemBackup/BackupService.cs:156 | DataPath |
| 8 | Backup service | Database | every row of the archive | scrive | Jellyfin.Server.Implementations/FullSystemBackup/BackupService.cs:249 | SaveChangesAsync |

### Server restart

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, System routes, Application host, Startup page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | System routes | POST /System/Restart |

**Effects**

| node | what |
| --- | --- |
| Startup page | the server starts again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | System routes | restart | usa | Jellyfin.Api/Controllers/SystemController.cs:114 | Restart |
| 2 | System routes | Application host | restart | chiama | Jellyfin.Api/Controllers/SystemController.cs:120 | _systemManager.Restart |
| 3 | Application host | Startup page | start again | attiva | Jellyfin.Server/Program.cs:155 | _setupServer.RunAsync |

### Server start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Application host, Configuration store, Configuration folder, Startup page, Migrations, Database, HTTP API, Task manager, Media encoder, FFmpeg, Localization |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Application host | the jellyfin executable starts |

**Effects**

| node | what |
| --- | --- |
| HTTP API | the server answers on port 8096 |
| Task manager | the triggers of the tasks are armed |
| Database | the schema is current |
| Startup page | the progress was shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application host | Startup page | progress of the start | attiva | Jellyfin.Server/Program.cs:105 | _setupServer.RunAsync |
| 2 | Application host | Configuration store | configuration to load | chiama | Emby.Server.Implementations/ApplicationHost.cs:174 | new ServerConfigurationManager |
| 3 | Application host | Configuration folder | logging configuration | scrive | Jellyfin.Server/Helpers/StartupHelpers.cs:247 | CopyToAsync |
| 4 | Application host | Migrations | stage to run | chiama | Jellyfin.Server/Program.cs:219 | MigrateStepAsync |
| 5 | Migrations | Database | schema and data changes | scrive | Jellyfin.Server/Migrations/JellyfinMigrationService.cs:544 | MigrateAsync |
| 6 | Application host | Localization | texts to load | chiama | Emby.Server.Implementations/ApplicationHost.cs:648 | LoadAll |
| 7 | Application host | HTTP API | web host to start | attiva | Jellyfin.Server/Program.cs:235 | _jellyfinHost.StartAsync |
| 8 | Application host | Task manager | tasks | chiama | Emby.Server.Implementations/ApplicationHost.cs:424 | AddTasks |
| 9 | Application host | Media encoder | FFmpeg to find | chiama | Emby.Server.Implementations/ApplicationHost.cs:429 | SetFFmpegPath |
| 10 | Media encoder | FFmpeg | version and features | attiva | MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:359 | GetFFmpegVersion |

### Log reading

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, System routes, Log folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | System routes | GET /System/Logs/Log |

**Effects**

| node | what |
| --- | --- |
| System routes | the log file returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | System routes | log file to read | usa | Jellyfin.Api/Controllers/SystemController.cs:206 | Logs/Log |
| 2 | Log folder | System routes | log file | legge | Jellyfin.Api/Controllers/SystemController.cs:215 | LogDirectoryPath |

### Activity log reading

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Activity log routes, Activity log, Activity log entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Activity log routes | GET /System/ActivityLog/Entries |

**Effects**

| node | what |
| --- | --- |
| Activity log | the entries returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Activity log routes | period and filters | usa | Jellyfin.Api/Controllers/ActivityLogController.cs:55 | Entries |
| 2 | Activity log routes | Activity log | query | chiama | Jellyfin.Api/Controllers/ActivityLogController.cs:90 | GetPagedResultAsync |
| 3 | Activity log entry | Activity log | entries | legge | Jellyfin.Server.Implementations/Activity/ActivityManager.cs:59 | dbContext.ActivityLogs |

### Client log upload

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Client device, Client log routes, Client logs, Log folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Client log routes | POST /ClientLog/Document |

**Effects**

| node | what |
| --- | --- |
| Log folder | the client's log |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client device | Client log routes | log document | chiama | Jellyfin.Api/Controllers/ClientLogController.cs:45 | Document |
| 2 | Client log routes | Client logs | log document | chiama | Jellyfin.Api/Controllers/ClientLogController.cs:65 | WriteDocumentAsync |
| 3 | Client logs | Log folder | log file | scrive | MediaBrowser.Controller/ClientEvent/ClientEventLogger.cs:34 | new FileStream |

### Database optimization

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Optimize database, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Optimize database | every 6 hours |

**Effects**

| node | what |
| --- | --- |
| Database | a compact database with fresh statistics |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Optimize database | Database | VACUUM and ANALYZE | chiama | Emby.Server.Implementations/ScheduledTasks/Tasks/OptimizeDatabaseTask.cs:89 | RunScheduledOptimisation |

### Cache cleaning

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Clean cache directory, Cache folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Clean cache directory | every 24 hours |

**Effects**

| node | what |
| --- | --- |
| Cache folder | old files are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clean cache directory | Cache folder | deletion of old files | scrive | Emby.Server.Implementations/ScheduledTasks/Tasks/DeleteCacheFileTask.cs:87 | CachePath |

### Log cleaning

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Clean log directory, Log folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Clean log directory | every 24 hours |

**Effects**

| node | what |
| --- | --- |
| Log folder | old logs are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clean log directory | Log folder | deletion of old files | scrive | Emby.Server.Implementations/ScheduledTasks/Tasks/DeleteLogFileTask.cs:92 | DeleteFile |

### Transcode file cleaning

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Clean transcode directory, Transcode folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Clean transcode directory | at start and every 24 hours |

**Effects**

| node | what |
| --- | --- |
| Transcode folder | old files are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clean transcode directory | Transcode folder | deletion of old files | scrive | Emby.Server.Implementations/ScheduledTasks/Tasks/DeleteTranscodeFileTask.cs:86 | GetTranscodePath |

### Activity log cleaning

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Clean activity log, Activity log, Activity log entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Clean activity log | started by an administrator; no default trigger |

**Effects**

| node | what |
| --- | --- |
| Activity log entry | old entries are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clean activity log | Activity log | date limit | chiama | Emby.Server.Implementations/ScheduledTasks/Tasks/CleanActivityLogTask.cs:68 | CleanAsync |
| 2 | Activity log | Activity log entry | deletion of old entries | scrive | Jellyfin.Server.Implementations/Activity/ActivityManager.cs:142 | dbContext.ActivityLogs |

### Detached user data cleaning

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Clean up user data, User data |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Clean up user data | started by an administrator; no default trigger |

**Effects**

| node | what |
| --- | --- |
| User data | the detached rows are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clean up user data | User data | deletion of rows without an item | scrive | Emby.Server.Implementations/ScheduledTasks/Tasks/CleanupUserDataTask.cs:59 | dbContext.UserData |

### People cleaning

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Refresh people, Person, Credit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Refresh people | every 7 days |

**Effects**

| node | what |
| --- | --- |
| Person | one row per person |
| Credit | the credits of the kept person |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Refresh people | Credit | credits of duplicate people | scrive | Emby.Server.Implementations/ScheduledTasks/Tasks/PeopleValidationTask.cs:146 | PeopleBaseItemMap |
| 2 | Refresh people | Person | deletion of duplicate and orphan people | scrive | Emby.Server.Implementations/ScheduledTasks/Tasks/PeopleValidationTask.cs:149 | Peoples |

### Metrics reading

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Prometheus, Health and metrics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Health and metrics | GET /metrics, when EnableMetrics is on |

**Effects**

| node | what |
| --- | --- |
| Health and metrics | the metrics returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Health and metrics | Prometheus | metrics of requests and runtime | legge | Jellyfin.Server/Startup.cs:253 | MapMetrics |

### Health check

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Health and metrics, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Health and metrics | GET /health |

**Effects**

| node | what |
| --- | --- |
| Health and metrics | healthy or not |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database | Health and metrics | connection test | legge | Jellyfin.Server/Startup.cs:129 | DbContextFactoryHealthCheck |

### API document reading

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, API documentation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API documentation | GET /api-docs/swagger, GET /api-docs/redoc |

**Effects**

| node | what |
| --- | --- |
| API documentation | the routes shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API documentation | Browser | OpenAPI document of the API | legge | Jellyfin.Server/Extensions/ApiApplicationBuilderExtensions.cs:48 | api-docs/openapi.json |

### Test run

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, Continuous integration, Automated tests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to master, pull request |

**Effects**

| node | what |
| --- | --- |
| Automated tests | tests passed or failed, with coverage |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Continuous integration | push to master or pull request | attiva | .github/workflows/ci-tests.yml:3 | push: |
| 2 | Continuous integration | Automated tests | solution to test on three systems | attiva | .github/workflows/ci-tests.yml:31 | dotnet test Jellyfin.slnx |

### OpenAPI publication

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, Continuous integration, Automated tests, HTTP API, OpenAPI repository server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to master, tag v* |

**Effects**

| node | what |
| --- | --- |
| OpenAPI repository server | the published document |
| HTTP API | the document it served in the test |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Continuous integration | push to master or version tag | attiva | .github/workflows/openapi-merge.yml:3 | push: |
| 2 | Continuous integration | Automated tests | test that writes the document | attiva | .github/workflows/openapi-generate.yml:36 | OpenApiSpecTests |
| 3 | Automated tests | HTTP API | OpenAPI document | chiama | tests/Jellyfin.Server.Integration.Tests/OpenApiSpecTests.cs:27 | /api-docs/openapi.json |
| 4 | Continuous integration | OpenAPI repository server | openapi.json | trasferisce | .github/workflows/openapi-merge.yml:42 | openapi-head/openapi.json |

### API compatibility check

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, Continuous integration, Server process |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | pull request |

**Effects**

| node | what |
| --- | --- |
| Server process | the differences of its public interface, written on the pull request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Continuous integration | pull request | attiva | .github/workflows/ci-compat.yml:3 | pull_request: |
| 2 | Server process | Continuous integration | build of the head and of the ancestor, compared | legge | .github/workflows/ci-compat.yml:26 | dotnet build Jellyfin.Server |

### Code scanning

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, Continuous integration, GitHub CodeQL |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | every Thursday, and at each push or pull request |

**Effects**

| node | what |
| --- | --- |
| GitHub CodeQL | the security findings |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Continuous integration | push, pull request or weekly schedule | attiva | .github/workflows/ci-codeql-analysis.yml:9 | cron |
| 2 | Continuous integration | GitHub CodeQL | C# code to analyse | chiama | .github/workflows/ci-codeql-analysis.yml:44 | codeql-action/analyze |

### Version bump

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, Continuous integration, Shared libraries |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | release published |

**Effects**

| node | what |
| --- | --- |
| Shared libraries | the version of the packages and of the server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Continuous integration | published release or manual run | attiva | .github/workflows/release-bump-version.yaml:4 | release: |
| 2 | Continuous integration | Shared libraries | next version | scrive | bump_version:57 | sed -i |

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
| live TV and recordings | yes |
| development and release | yes |

| kind | path | manifest |
| --- | --- | --- |
| dotnet-project | Emby.Naming | Emby.Naming/Emby.Naming.csproj |
| dotnet-project | Emby.Photos | Emby.Photos/Emby.Photos.csproj |
| dotnet-project | Emby.Server.Implementations | Emby.Server.Implementations/Emby.Server.Implementations.csproj |
| dotnet-project | Jellyfin.Api | Jellyfin.Api/Jellyfin.Api.csproj |
| dotnet-project | Jellyfin.Data | Jellyfin.Data/Jellyfin.Data.csproj |
| dotnet-project | Jellyfin.Server | Jellyfin.Server/Jellyfin.Server.csproj |
| dotnet-project | Jellyfin.Server.Implementations | Jellyfin.Server.Implementations/Jellyfin.Server.Implementations.csproj |
| dotnet-project | MediaBrowser.Common | MediaBrowser.Common/MediaBrowser.Common.csproj |
| dotnet-project | MediaBrowser.Controller | MediaBrowser.Controller/MediaBrowser.Controller.csproj |
| dotnet-project | MediaBrowser.LocalMetadata | MediaBrowser.LocalMetadata/MediaBrowser.LocalMetadata.csproj |
| dotnet-project | MediaBrowser.MediaEncoding | MediaBrowser.MediaEncoding/MediaBrowser.MediaEncoding.csproj |
| dotnet-project | MediaBrowser.Model | MediaBrowser.Model/MediaBrowser.Model.csproj |
| dotnet-project | MediaBrowser.Providers | MediaBrowser.Providers/MediaBrowser.Providers.csproj |
| dotnet-project | MediaBrowser.XbmcMetadata | MediaBrowser.XbmcMetadata/MediaBrowser.XbmcMetadata.csproj |
| dotnet-project | src/Jellyfin.CodeAnalysis | src/Jellyfin.CodeAnalysis/Jellyfin.CodeAnalysis.csproj |
| dotnet-project | src/Jellyfin.Database/Jellyfin.Database.Implementations | src/Jellyfin.Database/Jellyfin.Database.Implementations/Jellyfin.Database.Implementations.csproj |
| dotnet-project | src/Jellyfin.Database/Jellyfin.Database.Providers.Sqlite | src/Jellyfin.Database/Jellyfin.Database.Providers.Sqlite/Jellyfin.Database.Providers.Sqlite.csproj |
| dotnet-project | src/Jellyfin.Drawing | src/Jellyfin.Drawing/Jellyfin.Drawing.csproj |
| dotnet-project | src/Jellyfin.Drawing.Skia | src/Jellyfin.Drawing.Skia/Jellyfin.Drawing.Skia.csproj |
| dotnet-project | src/Jellyfin.Extensions | src/Jellyfin.Extensions/Jellyfin.Extensions.csproj |
| dotnet-project | src/Jellyfin.LiveTv | src/Jellyfin.LiveTv/Jellyfin.LiveTv.csproj |
| dotnet-project | src/Jellyfin.MediaEncoding.Hls | src/Jellyfin.MediaEncoding.Hls/Jellyfin.MediaEncoding.Hls.csproj |
| dotnet-project | src/Jellyfin.MediaEncoding.Keyframes | src/Jellyfin.MediaEncoding.Keyframes/Jellyfin.MediaEncoding.Keyframes.csproj |
| dotnet-project | src/Jellyfin.Networking | src/Jellyfin.Networking/Jellyfin.Networking.csproj |
| dotnet-project | fuzz/Emby.Server.Implementations.Fuzz | fuzz/Emby.Server.Implementations.Fuzz/Emby.Server.Implementations.Fuzz.csproj |
| dotnet-project | fuzz/Jellyfin.Api.Fuzz | fuzz/Jellyfin.Api.Fuzz/Jellyfin.Api.Fuzz.csproj |
| dotnet-project | tests/Jellyfin.Api.Tests | tests/Jellyfin.Api.Tests/Jellyfin.Api.Tests.csproj |
| dotnet-project | tests/Jellyfin.Common.Tests | tests/Jellyfin.Common.Tests/Jellyfin.Common.Tests.csproj |
| dotnet-project | tests/Jellyfin.Controller.Tests | tests/Jellyfin.Controller.Tests/Jellyfin.Controller.Tests.csproj |
| dotnet-project | tests/Jellyfin.Drawing.Skia.Tests | tests/Jellyfin.Drawing.Skia.Tests/Jellyfin.Drawing.Skia.Tests.csproj |
| dotnet-project | tests/Jellyfin.Extensions.Tests | tests/Jellyfin.Extensions.Tests/Jellyfin.Extensions.Tests.csproj |
| dotnet-project | tests/Jellyfin.LiveTv.Tests | tests/Jellyfin.LiveTv.Tests/Jellyfin.LiveTv.Tests.csproj |
| dotnet-project | tests/Jellyfin.MediaEncoding.Hls.Tests | tests/Jellyfin.MediaEncoding.Hls.Tests/Jellyfin.MediaEncoding.Hls.Tests.csproj |
| dotnet-project | tests/Jellyfin.MediaEncoding.Keyframes.Tests | tests/Jellyfin.MediaEncoding.Keyframes.Tests/Jellyfin.MediaEncoding.Keyframes.Tests.csproj |
| dotnet-project | tests/Jellyfin.MediaEncoding.Tests | tests/Jellyfin.MediaEncoding.Tests/Jellyfin.MediaEncoding.Tests.csproj |
| dotnet-project | tests/Jellyfin.Model.Tests | tests/Jellyfin.Model.Tests/Jellyfin.Model.Tests.csproj |
| dotnet-project | tests/Jellyfin.Naming.Tests | tests/Jellyfin.Naming.Tests/Jellyfin.Naming.Tests.csproj |
| dotnet-project | tests/Jellyfin.Networking.Tests | tests/Jellyfin.Networking.Tests/Jellyfin.Networking.Tests.csproj |
| dotnet-project | tests/Jellyfin.Providers.Tests | tests/Jellyfin.Providers.Tests/Jellyfin.Providers.Tests.csproj |
| dotnet-project | tests/Jellyfin.Server.Implementations.Tests | tests/Jellyfin.Server.Implementations.Tests/Jellyfin.Server.Implementations.Tests.csproj |
| dotnet-project | tests/Jellyfin.Server.Integration.Tests | tests/Jellyfin.Server.Integration.Tests/Jellyfin.Server.Integration.Tests.csproj |
| dotnet-project | tests/Jellyfin.Server.Tests | tests/Jellyfin.Server.Tests/Jellyfin.Server.Tests.csproj |
| dotnet-project | tests/Jellyfin.XbmcMetadata.Tests | tests/Jellyfin.XbmcMetadata.Tests/Jellyfin.XbmcMetadata.Tests.csproj |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | package_id | description | sdk | assembly |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Emby.Naming | module | library |  | no | Emby.Naming | dotnet | Emby.Naming/Emby.Naming.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "Emby.Naming/Emby.Naming.csproj:9"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet | Jellyfin.Naming | Parses media file and folder names into titles, seasons, episodes and other naming metadata. |  |  |
| Emby.Photos | module | library |  | no | Emby.Photos | dotnet | Emby.Photos/Emby.Photos.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "Emby.Photos/Emby.Photos.csproj:22"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, taglibsharp |  | Provides photo metadata to the server by reading image tags. |  |  |
| Emby.Server.Implementations | module | library |  | no | Emby.Server.Implementations | dotnet | Emby.Server.Implementations/Emby.Server.Implementations.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "Emby.Server.Implementations/Emby.Server.Implementations.csproj"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, entity-framework-core, microsoft-data-sqlite, bitfaster-caching, prometheus-net, discutils, dotnet-glob |  | Implements the server's core services: library scanning, sessions, scheduled tasks, playlists and the application host. |  |  |
| Jellyfin.Api | module | library |  | no | Jellyfin.Api | dotnet | Jellyfin.Api/Jellyfin.Api.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "Jellyfin.Api/Jellyfin.Api.csproj"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, aspnetcore, swashbuckle |  | Holds the ASP.NET Core controllers, middleware and models of the server's HTTP API. |  |  |
| Jellyfin.Data | module | library |  | no | Jellyfin.Data | dotnet | Jellyfin.Data/Jellyfin.Data.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "Jellyfin.Data/Jellyfin.Data.csproj"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet | Jellyfin.Data | Defines shared data types of the server: DTOs, enums, events and queries. |  |  |
| Jellyfin.Server | module | app | web | yes | Jellyfin.Server | dotnet | Jellyfin.Server/Jellyfin.Server.csproj |  | csharp, html, css, json | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "Jellyfin.Server/Jellyfin.Server.csproj"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, aspnetcore, entity-framework-core, serilog, prometheus-net, commandlineparser, morestachio |  | The Jellyfin media server executable: an ASP.NET Core host that serves the HTTP API and the web client. | Microsoft.NET.Sdk.Web | jellyfin |
| Jellyfin.Server.Implementations | module | library |  | no | Jellyfin.Server.Implementations | dotnet | Jellyfin.Server.Implementations/Jellyfin.Server.Implementations.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "Jellyfin.Server.Implementations/Jellyfin.Server.Implementations.csproj"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, entity-framework-core, asynckeyedlock |  | Implements server services backed by the database: users, devices, activity log, item repository and security. |  |  |
| MediaBrowser.Common | module | library |  | no | MediaBrowser.Common | dotnet | MediaBrowser.Common/MediaBrowser.Common.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "MediaBrowser.Common/MediaBrowser.Common.csproj"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, aspnetcore | Jellyfin.Common | Common contracts and helpers shared by the server and its plugins: configuration, networking, plugins and providers. |  |  |
| MediaBrowser.Controller | module | library |  | no | MediaBrowser.Controller | dotnet | MediaBrowser.Controller/MediaBrowser.Controller.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "MediaBrowser.Controller/MediaBrowser.Controller.csproj"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet | Jellyfin.Controller | Defines the server's domain interfaces and entities (library items, managers, providers) used by the server and plugins. |  |  |
| MediaBrowser.LocalMetadata | module | library |  | no | MediaBrowser.LocalMetadata | dotnet | MediaBrowser.LocalMetadata/MediaBrowser.LocalMetadata.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "MediaBrowser.LocalMetadata/MediaBrowser.LocalMetadata.csproj"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet |  | Reads and writes local XML metadata and images stored beside the media. |  |  |
| MediaBrowser.MediaEncoding | module | library |  | no | MediaBrowser.MediaEncoding | dotnet | MediaBrowser.MediaEncoding/MediaBrowser.MediaEncoding.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "MediaBrowser.MediaEncoding/MediaBrowser.MediaEncoding.csproj"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, ffmpeg, bdinfo, libse, asynckeyedlock, utf-unknown |  | Drives ffmpeg to probe, transcode and extract subtitles and attachments from media. |  |  |
| MediaBrowser.Model | module | library |  | no | MediaBrowser.Model | dotnet | MediaBrowser.Model/MediaBrowser.Model.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "MediaBrowser.Model/MediaBrowser.Model.csproj"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, aspnetcore | Jellyfin.Model | Shared model classes of the server and its clients: DTOs, configuration and enums. |  |  |
| MediaBrowser.Providers | module | library |  | no | MediaBrowser.Providers | dotnet | MediaBrowser.Providers/MediaBrowser.Providers.csproj |  | csharp, html, javascript | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "MediaBrowser.Providers/MediaBrowser.Providers.csproj"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, aspnetcore, tmdblib, metabrainz-musicbrainz, json-net, lrcparser, pdftoimage, playlistsnet, sharpcompress, z440-atl, asynckeyedlock, utf-unknown |  | Metadata and image providers that fetch information from TMDb, MusicBrainz, OMDb, TheAudioDB and others. |  |  |
| MediaBrowser.XbmcMetadata | module | library |  | no | MediaBrowser.XbmcMetadata | dotnet | MediaBrowser.XbmcMetadata/MediaBrowser.XbmcMetadata.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "MediaBrowser.XbmcMetadata/MediaBrowser.XbmcMetadata.csproj"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet |  | Reads and writes Kodi (XBMC) NFO metadata files. |  |  |
| Jellyfin.CodeAnalysis | module | plugin |  | no | src/Jellyfin.CodeAnalysis | dotnet | src/Jellyfin.CodeAnalysis/Jellyfin.CodeAnalysis.csproj |  | csharp | `[{"tool": "dotnet", "version": "netstandard2.0", "declared_in": "src/Jellyfin.CodeAnalysis/Jellyfin.CodeAnalysis.csproj:4"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, roslyn |  | Roslyn analyzer of the repository's own coding rules, loaded by the compiler. |  |  |
| Jellyfin.Database.Implementations | module | library |  | no | src/Jellyfin.Database/Jellyfin.Database.Implementations | dotnet | src/Jellyfin.Database/Jellyfin.Database.Implementations/Jellyfin.Database.Implementations.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "src/Jellyfin.Database/Jellyfin.Database.Implementations/Jellyfin.Database.Implementations.csproj"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, entity-framework-core, polly | Jellyfin.Database.Implementations | The Entity Framework Core database context, entities and provider abstractions of the server. |  |  |
| Jellyfin.Database.Providers.Sqlite | module | library |  | no | src/Jellyfin.Database/Jellyfin.Database.Providers.Sqlite | dotnet | src/Jellyfin.Database/Jellyfin.Database.Providers.Sqlite/Jellyfin.Database.Providers.Sqlite.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "src/Jellyfin.Database/Jellyfin.Database.Providers.Sqlite/Jellyfin.Database.Providers.Sqlite.csproj"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, entity-framework-core, sqlite |  | The SQLite database provider of the server, with its Entity Framework migrations. |  |  |
| Jellyfin.Drawing | module | library |  | no | src/Jellyfin.Drawing | dotnet | src/Jellyfin.Drawing/Jellyfin.Drawing.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "src/Jellyfin.Drawing/Jellyfin.Drawing.csproj"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, asynckeyedlock |  | Image processing service of the server that resizes and caches images through an encoder. |  |  |
| Jellyfin.Drawing.Skia | module | library |  | no | src/Jellyfin.Drawing.Skia | dotnet | src/Jellyfin.Drawing.Skia/Jellyfin.Drawing.Skia.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "src/Jellyfin.Drawing.Skia/Jellyfin.Drawing.Skia.csproj"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, skiasharp, blurhashsharp, svg-skia, harfbuzzsharp |  | Image encoder of the server built on SkiaSharp. |  |  |
| Jellyfin.Extensions | module | library |  | no | src/Jellyfin.Extensions | dotnet | src/Jellyfin.Extensions/Jellyfin.Extensions.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "src/Jellyfin.Extensions/Jellyfin.Extensions.csproj"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, diacritics, icu4n | Jellyfin.Extensions | General extension methods and JSON converters used across the server. |  |  |
| Jellyfin.LiveTv | module | library |  | no | src/Jellyfin.LiveTv | dotnet | src/Jellyfin.LiveTv/Jellyfin.LiveTv.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "src/Jellyfin.LiveTv/Jellyfin.LiveTv.csproj"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, asynckeyedlock, jellyfin-xmltv |  | Live TV and DVR support: tuners, guide providers, recordings and channels. |  |  |
| Jellyfin.MediaEncoding.Hls | module | library |  | no | src/Jellyfin.MediaEncoding.Hls | dotnet | src/Jellyfin.MediaEncoding.Hls/Jellyfin.MediaEncoding.Hls.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "src/Jellyfin.MediaEncoding.Hls/Jellyfin.MediaEncoding.Hls.csproj"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet |  | Generates HLS playlists for streaming from keyframe data. |  |  |
| Jellyfin.MediaEncoding.Keyframes | module | library |  | no | src/Jellyfin.MediaEncoding.Keyframes | dotnet | src/Jellyfin.MediaEncoding.Keyframes/Jellyfin.MediaEncoding.Keyframes.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "src/Jellyfin.MediaEncoding.Keyframes/Jellyfin.MediaEncoding.Keyframes.csproj"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, nebml, ffmpeg | Jellyfin.MediaEncoding.Keyframes | Extracts keyframe positions from media files with ffprobe or Matroska parsing. |  |  |
| Jellyfin.Networking | module | library |  | no | src/Jellyfin.Networking | dotnet | src/Jellyfin.Networking/Jellyfin.Networking.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "src/Jellyfin.Networking/Jellyfin.Networking.csproj"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet |  | Network management of the server: interfaces, LAN detection, auto-discovery and connection helpers. |  |  |
| Emby.Server.Implementations.Fuzz | support | test |  | no | fuzz/Emby.Server.Implementations.Fuzz | dotnet | fuzz/Emby.Server.Implementations.Fuzz/Emby.Server.Implementations.Fuzz.csproj |  | csharp, shell | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "fuzz/Emby.Server.Implementations.Fuzz/Emby.Server.Implementations.Fuzz.csproj:5"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, sharpfuzz, autofixture, moq |  | SharpFuzz harness that fuzzes functions of Emby.Server.Implementations with AFL. |  |  |
| Jellyfin.Api.Fuzz | support | test |  | no | fuzz/Jellyfin.Api.Fuzz | dotnet | fuzz/Jellyfin.Api.Fuzz/Jellyfin.Api.Fuzz.csproj |  | csharp, shell | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "fuzz/Jellyfin.Api.Fuzz/Jellyfin.Api.Fuzz.csproj:5"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, aspnetcore, sharpfuzz |  | SharpFuzz harness that fuzzes the URL-decoding query feature of Jellyfin.Api with AFL. | Microsoft.NET.Sdk.Web |  |
| Jellyfin.Api.Tests | support | test |  | no | tests/Jellyfin.Api.Tests | dotnet | tests/Jellyfin.Api.Tests/Jellyfin.Api.Tests.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "tests/Directory.Build.props"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, xunit, autofixture, moq, coverlet, aspnetcore-mvc-testing |  | xUnit tests of the server's Api code. |  |  |
| Jellyfin.Common.Tests | support | test |  | no | tests/Jellyfin.Common.Tests | dotnet | tests/Jellyfin.Common.Tests/Jellyfin.Common.Tests.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "tests/Directory.Build.props"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, xunit, fscheck, coverlet |  | xUnit tests of the server's Common code. |  |  |
| Jellyfin.Controller.Tests | support | test |  | no | tests/Jellyfin.Controller.Tests | dotnet | tests/Jellyfin.Controller.Tests/Jellyfin.Controller.Tests.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "tests/Directory.Build.props"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, xunit, moq, coverlet |  | xUnit tests of the server's Controller code. |  |  |
| Jellyfin.Drawing.Skia.Tests | support | test |  | no | tests/Jellyfin.Drawing.Skia.Tests | dotnet | tests/Jellyfin.Drawing.Skia.Tests/Jellyfin.Drawing.Skia.Tests.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "tests/Directory.Build.props"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, xunit, coverlet |  | xUnit tests of the server's Drawing.Skia code. |  |  |
| Jellyfin.Extensions.Tests | support | test |  | no | tests/Jellyfin.Extensions.Tests | dotnet | tests/Jellyfin.Extensions.Tests/Jellyfin.Extensions.Tests.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "tests/Directory.Build.props"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, xunit, fscheck, coverlet |  | xUnit tests of the server's Extensions code. |  |  |
| Jellyfin.LiveTv.Tests | support | test |  | no | tests/Jellyfin.LiveTv.Tests | dotnet | tests/Jellyfin.LiveTv.Tests/Jellyfin.LiveTv.Tests.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "tests/Directory.Build.props"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, xunit, autofixture, moq, coverlet |  | xUnit tests of the server's LiveTv code. |  |  |
| Jellyfin.MediaEncoding.Hls.Tests | support | test |  | no | tests/Jellyfin.MediaEncoding.Hls.Tests | dotnet | tests/Jellyfin.MediaEncoding.Hls.Tests/Jellyfin.MediaEncoding.Hls.Tests.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "tests/Directory.Build.props"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, xunit, coverlet |  | xUnit tests of the server's MediaEncoding.Hls code. |  |  |
| Jellyfin.MediaEncoding.Keyframes.Tests | support | test |  | no | tests/Jellyfin.MediaEncoding.Keyframes.Tests | dotnet | tests/Jellyfin.MediaEncoding.Keyframes.Tests/Jellyfin.MediaEncoding.Keyframes.Tests.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "tests/Directory.Build.props"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, xunit, coverlet |  | xUnit tests of the server's MediaEncoding.Keyframes code. |  |  |
| Jellyfin.MediaEncoding.Tests | support | test |  | no | tests/Jellyfin.MediaEncoding.Tests | dotnet | tests/Jellyfin.MediaEncoding.Tests/Jellyfin.MediaEncoding.Tests.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "tests/Directory.Build.props"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, xunit, autofixture, moq, coverlet |  | xUnit tests of the server's MediaEncoding code. |  |  |
| Jellyfin.Model.Tests | support | test |  | no | tests/Jellyfin.Model.Tests | dotnet | tests/Jellyfin.Model.Tests/Jellyfin.Model.Tests.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "tests/Directory.Build.props"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, xunit, fscheck, moq, coverlet |  | xUnit tests of the server's Model code. |  |  |
| Jellyfin.Naming.Tests | support | test |  | no | tests/Jellyfin.Naming.Tests | dotnet | tests/Jellyfin.Naming.Tests/Jellyfin.Naming.Tests.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "tests/Directory.Build.props"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, xunit, moq, coverlet |  | xUnit tests of the server's Naming code. |  |  |
| Jellyfin.Networking.Tests | support | test |  | no | tests/Jellyfin.Networking.Tests | dotnet | tests/Jellyfin.Networking.Tests/Jellyfin.Networking.Tests.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "tests/Directory.Build.props"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, xunit, fscheck, moq, coverlet |  | xUnit tests of the server's Networking code. |  |  |
| Jellyfin.Providers.Tests | support | test |  | no | tests/Jellyfin.Providers.Tests | dotnet | tests/Jellyfin.Providers.Tests/Jellyfin.Providers.Tests.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "tests/Directory.Build.props"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, xunit, autofixture, moq, coverlet |  | xUnit tests of the server's Providers code. |  |  |
| Jellyfin.Server.Implementations.Tests | support | test |  | no | tests/Jellyfin.Server.Implementations.Tests | dotnet | tests/Jellyfin.Server.Implementations.Tests/Jellyfin.Server.Implementations.Tests.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "tests/Directory.Build.props"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, xunit, autofixture, moq, coverlet |  | xUnit tests of the server's Server.Implementations code. |  |  |
| Jellyfin.Server.Integration.Tests | support | test |  | no | tests/Jellyfin.Server.Integration.Tests | dotnet | tests/Jellyfin.Server.Integration.Tests/Jellyfin.Server.Integration.Tests.csproj |  | csharp, html | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "tests/Directory.Build.props"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, xunit, aspnetcore-mvc-testing, autofixture, moq, coverlet |  | xUnit integration tests that start the server in memory and call its HTTP API. |  |  |
| Jellyfin.Server.Tests | support | test |  | no | tests/Jellyfin.Server.Tests | dotnet | tests/Jellyfin.Server.Tests/Jellyfin.Server.Tests.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "tests/Directory.Build.props"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, xunit, aspnetcore-mvc-testing, autofixture, moq, coverlet |  | xUnit tests of the server's Server code. |  |  |
| Jellyfin.XbmcMetadata.Tests | support | test |  | no | tests/Jellyfin.XbmcMetadata.Tests | dotnet | tests/Jellyfin.XbmcMetadata.Tests/Jellyfin.XbmcMetadata.Tests.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "tests/Directory.Build.props"}, {"tool": "dotnet-sdk", "version": "10.0.0", "declared_in": "global.json:3"}]` | dotnet, xunit, moq, coverlet |  | xUnit tests of the server's XbmcMetadata code. |  |  |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| project-reference | Emby.Naming | MediaBrowser.Common | Emby.Naming/Emby.Naming.csproj:32 | project reference |
| project-reference | Emby.Naming | MediaBrowser.Model | Emby.Naming/Emby.Naming.csproj:33 | project reference |
| project-reference | Emby.Photos | MediaBrowser.Controller | Emby.Photos/Emby.Photos.csproj:9 | project reference |
| project-reference | Emby.Photos | MediaBrowser.Model | Emby.Photos/Emby.Photos.csproj:10 | project reference |
| project-reference | Emby.Server.Implementations | Emby.Naming | Emby.Server.Implementations/Emby.Server.Implementations.csproj:9 | project reference |
| project-reference | Emby.Server.Implementations | Jellyfin.Api | Emby.Server.Implementations/Emby.Server.Implementations.csproj:10 | project reference |
| project-reference | Emby.Server.Implementations | Jellyfin.Server.Implementations | Emby.Server.Implementations/Emby.Server.Implementations.csproj:11 | project reference |
| project-reference | Emby.Server.Implementations | MediaBrowser.Model | Emby.Server.Implementations/Emby.Server.Implementations.csproj:12 | project reference |
| project-reference | Emby.Server.Implementations | MediaBrowser.Common | Emby.Server.Implementations/Emby.Server.Implementations.csproj:13 | project reference |
| project-reference | Emby.Server.Implementations | MediaBrowser.Controller | Emby.Server.Implementations/Emby.Server.Implementations.csproj:14 | project reference |
| project-reference | Emby.Server.Implementations | MediaBrowser.Providers | Emby.Server.Implementations/Emby.Server.Implementations.csproj:15 | project reference |
| project-reference | Emby.Server.Implementations | MediaBrowser.XbmcMetadata | Emby.Server.Implementations/Emby.Server.Implementations.csproj:16 | project reference |
| project-reference | Emby.Server.Implementations | MediaBrowser.LocalMetadata | Emby.Server.Implementations/Emby.Server.Implementations.csproj:17 | project reference |
| project-reference | Emby.Server.Implementations | Emby.Photos | Emby.Server.Implementations/Emby.Server.Implementations.csproj:18 | project reference |
| project-reference | Emby.Server.Implementations | Jellyfin.Drawing | Emby.Server.Implementations/Emby.Server.Implementations.csproj:19 | project reference |
| project-reference | Emby.Server.Implementations | MediaBrowser.MediaEncoding | Emby.Server.Implementations/Emby.Server.Implementations.csproj:20 | project reference |
| project-reference | Emby.Server.Implementations | Jellyfin.Database.Implementations | Emby.Server.Implementations/Emby.Server.Implementations.csproj:21 | project reference |
| project-reference | Jellyfin.Api | MediaBrowser.Controller | Jellyfin.Api/Jellyfin.Api.csproj:21 | project reference |
| project-reference | Jellyfin.Api | MediaBrowser.MediaEncoding | Jellyfin.Api/Jellyfin.Api.csproj:22 | project reference |
| project-reference | Jellyfin.Api | Jellyfin.MediaEncoding.Hls | Jellyfin.Api/Jellyfin.Api.csproj:23 | project reference |
| project-reference | Jellyfin.Api | Jellyfin.Networking | Jellyfin.Api/Jellyfin.Api.csproj:24 | project reference |
| project-reference | Jellyfin.Data | Jellyfin.Database.Implementations | Jellyfin.Data/Jellyfin.Data.csproj:42 | project reference |
| project-reference | Jellyfin.Server.Implementations | Jellyfin.Data | Jellyfin.Server.Implementations/Jellyfin.Server.Implementations.csproj:34 | project reference |
| project-reference | Jellyfin.Server.Implementations | MediaBrowser.Controller | Jellyfin.Server.Implementations/Jellyfin.Server.Implementations.csproj:35 | project reference |
| project-reference | Jellyfin.Server.Implementations | MediaBrowser.Model | Jellyfin.Server.Implementations/Jellyfin.Server.Implementations.csproj:36 | project reference |
| project-reference | Jellyfin.Server.Implementations | Jellyfin.Database.Implementations | Jellyfin.Server.Implementations/Jellyfin.Server.Implementations.csproj:37 | project reference |
| project-reference | Jellyfin.Server.Implementations | Jellyfin.Database.Providers.Sqlite | Jellyfin.Server.Implementations/Jellyfin.Server.Implementations.csproj:38 | project reference |
| project-reference | Jellyfin.Server | Jellyfin.Drawing | Jellyfin.Server/Jellyfin.Server.csproj:62 | project reference |
| project-reference | Jellyfin.Server | Emby.Server.Implementations | Jellyfin.Server/Jellyfin.Server.csproj:63 | project reference |
| project-reference | Jellyfin.Server | Jellyfin.Drawing.Skia | Jellyfin.Server/Jellyfin.Server.csproj:64 | project reference |
| project-reference | Jellyfin.Server | Jellyfin.LiveTv | Jellyfin.Server/Jellyfin.Server.csproj:65 | project reference |
| project-reference | Jellyfin.Server | Jellyfin.Server.Implementations | Jellyfin.Server/Jellyfin.Server.csproj:66 | project reference |
| project-reference | Jellyfin.Server | Jellyfin.MediaEncoding.Hls | Jellyfin.Server/Jellyfin.Server.csproj:67 | project reference |
| project-reference | Jellyfin.Server | Jellyfin.Database.Implementations | Jellyfin.Server/Jellyfin.Server.csproj:68 | project reference |
| project-reference | MediaBrowser.Common | MediaBrowser.Model | MediaBrowser.Common/MediaBrowser.Common.csproj:18 | project reference |
| project-reference | MediaBrowser.Controller | Emby.Naming | MediaBrowser.Controller/MediaBrowser.Controller.csproj:25 | project reference |
| project-reference | MediaBrowser.Controller | MediaBrowser.Model | MediaBrowser.Controller/MediaBrowser.Controller.csproj:26 | project reference |
| project-reference | MediaBrowser.Controller | MediaBrowser.Common | MediaBrowser.Controller/MediaBrowser.Controller.csproj:27 | project reference |
| project-reference | MediaBrowser.Controller | Jellyfin.MediaEncoding.Keyframes | MediaBrowser.Controller/MediaBrowser.Controller.csproj:28 | project reference |
| project-reference | MediaBrowser.LocalMetadata | MediaBrowser.Controller | MediaBrowser.LocalMetadata/MediaBrowser.LocalMetadata.csproj:9 | project reference |
| project-reference | MediaBrowser.LocalMetadata | MediaBrowser.Model | MediaBrowser.LocalMetadata/MediaBrowser.LocalMetadata.csproj:10 | project reference |
| project-reference | MediaBrowser.MediaEncoding | MediaBrowser.Common | MediaBrowser.MediaEncoding/MediaBrowser.MediaEncoding.csproj:20 | project reference |
| project-reference | MediaBrowser.MediaEncoding | MediaBrowser.Controller | MediaBrowser.MediaEncoding/MediaBrowser.MediaEncoding.csproj:21 | project reference |
| project-reference | MediaBrowser.MediaEncoding | MediaBrowser.Model | MediaBrowser.MediaEncoding/MediaBrowser.MediaEncoding.csproj:22 | project reference |
| project-reference | MediaBrowser.Model | Jellyfin.Data | MediaBrowser.Model/MediaBrowser.Model.csproj:66 | project reference |
| project-reference | MediaBrowser.Model | Jellyfin.Extensions | MediaBrowser.Model/MediaBrowser.Model.csproj:67 | project reference |
| project-reference | MediaBrowser.Providers | MediaBrowser.Controller | MediaBrowser.Providers/MediaBrowser.Providers.csproj:9 | project reference |
| project-reference | MediaBrowser.Providers | MediaBrowser.Model | MediaBrowser.Providers/MediaBrowser.Providers.csproj:10 | project reference |
| project-reference | MediaBrowser.XbmcMetadata | MediaBrowser.Model | MediaBrowser.XbmcMetadata/MediaBrowser.XbmcMetadata.csproj:9 | project reference |
| project-reference | MediaBrowser.XbmcMetadata | MediaBrowser.Controller | MediaBrowser.XbmcMetadata/MediaBrowser.XbmcMetadata.csproj:10 | project reference |
| project-reference | Emby.Server.Implementations.Fuzz | MediaBrowser.Controller | fuzz/Emby.Server.Implementations.Fuzz/Emby.Server.Implementations.Fuzz.csproj:15 | project reference |
| project-reference | Jellyfin.Api.Fuzz | MediaBrowser.Common | fuzz/Jellyfin.Api.Fuzz/Jellyfin.Api.Fuzz.csproj:15 | project reference |
| dependency | Emby.Server.Implementations.Fuzz | Emby.Server.Implementations | fuzz/Emby.Server.Implementations.Fuzz/fuzz.sh:5 | instrumented assembly |
| dependency | Jellyfin.Api.Fuzz | Jellyfin.Api | fuzz/Jellyfin.Api.Fuzz/fuzz.sh:5 | instrumented assembly |
| project-reference | Jellyfin.Database.Providers.Sqlite | MediaBrowser.Common | src/Jellyfin.Database/Jellyfin.Database.Providers.Sqlite/Jellyfin.Database.Providers.Sqlite.csproj:27 | project reference |
| project-reference | Jellyfin.Database.Providers.Sqlite | Jellyfin.Database.Implementations | src/Jellyfin.Database/Jellyfin.Database.Providers.Sqlite/Jellyfin.Database.Providers.Sqlite.csproj:28 | project reference |
| project-reference | Jellyfin.Drawing.Skia | MediaBrowser.Model | src/Jellyfin.Drawing.Skia/Jellyfin.Drawing.Skia.csproj:31 | project reference |
| project-reference | Jellyfin.Drawing.Skia | MediaBrowser.Controller | src/Jellyfin.Drawing.Skia/Jellyfin.Drawing.Skia.csproj:32 | project reference |
| project-reference | Jellyfin.Drawing.Skia | MediaBrowser.Common | src/Jellyfin.Drawing.Skia/Jellyfin.Drawing.Skia.csproj:33 | project reference |
| project-reference | Jellyfin.Drawing | MediaBrowser.Model | src/Jellyfin.Drawing/Jellyfin.Drawing.csproj:15 | project reference |
| project-reference | Jellyfin.Drawing | MediaBrowser.Controller | src/Jellyfin.Drawing/Jellyfin.Drawing.csproj:16 | project reference |
| project-reference | Jellyfin.Drawing | MediaBrowser.Common | src/Jellyfin.Drawing/Jellyfin.Drawing.csproj:17 | project reference |
| project-reference | Jellyfin.LiveTv | MediaBrowser.Model | src/Jellyfin.LiveTv/Jellyfin.LiveTv.csproj:19 | project reference |
| project-reference | Jellyfin.LiveTv | MediaBrowser.Controller | src/Jellyfin.LiveTv/Jellyfin.LiveTv.csproj:20 | project reference |
| project-reference | Jellyfin.LiveTv | MediaBrowser.Common | src/Jellyfin.LiveTv/Jellyfin.LiveTv.csproj:21 | project reference |
| project-reference | Jellyfin.MediaEncoding.Hls | MediaBrowser.Common | src/Jellyfin.MediaEncoding.Hls/Jellyfin.MediaEncoding.Hls.csproj:9 | project reference |
| project-reference | Jellyfin.MediaEncoding.Hls | MediaBrowser.Model | src/Jellyfin.MediaEncoding.Hls/Jellyfin.MediaEncoding.Hls.csproj:10 | project reference |
| project-reference | Jellyfin.MediaEncoding.Hls | MediaBrowser.Controller | src/Jellyfin.MediaEncoding.Hls/Jellyfin.MediaEncoding.Hls.csproj:11 | project reference |
| project-reference | Jellyfin.MediaEncoding.Hls | Jellyfin.MediaEncoding.Keyframes | src/Jellyfin.MediaEncoding.Hls/Jellyfin.MediaEncoding.Hls.csproj:12 | project reference |
| project-reference | Jellyfin.Networking | MediaBrowser.Common | src/Jellyfin.Networking/Jellyfin.Networking.csproj:13 | project reference |
| project-reference | Jellyfin.Networking | MediaBrowser.Controller | src/Jellyfin.Networking/Jellyfin.Networking.csproj:14 | project reference |
| project-reference | Jellyfin.Api.Tests | Jellyfin.Api | tests/Jellyfin.Api.Tests/Jellyfin.Api.Tests.csproj:25 | project reference |
| project-reference | Jellyfin.Api.Tests | Jellyfin.Server.Implementations | tests/Jellyfin.Api.Tests/Jellyfin.Api.Tests.csproj:26 | project reference |
| project-reference | Jellyfin.Common.Tests | MediaBrowser.Common | tests/Jellyfin.Common.Tests/Jellyfin.Common.Tests.csproj:21 | project reference |
| project-reference | Jellyfin.Common.Tests | MediaBrowser.Providers | tests/Jellyfin.Common.Tests/Jellyfin.Common.Tests.csproj:22 | project reference |
| project-reference | Jellyfin.Controller.Tests | MediaBrowser.Controller | tests/Jellyfin.Controller.Tests/Jellyfin.Controller.Tests.csproj:21 | project reference |
| project-reference | Jellyfin.Drawing.Skia.Tests | Jellyfin.Drawing.Skia | tests/Jellyfin.Drawing.Skia.Tests/Jellyfin.Drawing.Skia.Tests.csproj:23 | project reference |
| project-reference | Jellyfin.Extensions.Tests | MediaBrowser.Model | tests/Jellyfin.Extensions.Tests/Jellyfin.Extensions.Tests.csproj:22 | project reference |
| project-reference | Jellyfin.Extensions.Tests | Jellyfin.Extensions | tests/Jellyfin.Extensions.Tests/Jellyfin.Extensions.Tests.csproj:23 | project reference |
| project-reference | Jellyfin.LiveTv.Tests | Jellyfin.LiveTv | tests/Jellyfin.LiveTv.Tests/Jellyfin.LiveTv.Tests.csproj:27 | project reference |
| project-reference | Jellyfin.MediaEncoding.Hls.Tests | Jellyfin.MediaEncoding.Hls | tests/Jellyfin.MediaEncoding.Hls.Tests/Jellyfin.MediaEncoding.Hls.Tests.csproj:21 | project reference |
| project-reference | Jellyfin.MediaEncoding.Hls.Tests | Jellyfin.MediaEncoding.Keyframes | tests/Jellyfin.MediaEncoding.Hls.Tests/Jellyfin.MediaEncoding.Hls.Tests.csproj:22 | project reference |
| project-reference | Jellyfin.MediaEncoding.Keyframes.Tests | Jellyfin.MediaEncoding.Keyframes | tests/Jellyfin.MediaEncoding.Keyframes.Tests/Jellyfin.MediaEncoding.Keyframes.Tests.csproj:21 | project reference |
| project-reference | Jellyfin.MediaEncoding.Tests | MediaBrowser.MediaEncoding | tests/Jellyfin.MediaEncoding.Tests/Jellyfin.MediaEncoding.Tests.csproj:30 | project reference |
| project-reference | Jellyfin.Model.Tests | MediaBrowser.Model | tests/Jellyfin.Model.Tests/Jellyfin.Model.Tests.csproj:26 | project reference |
| project-reference | Jellyfin.Naming.Tests | Emby.Naming | tests/Jellyfin.Naming.Tests/Jellyfin.Naming.Tests.csproj:21 | project reference |
| project-reference | Jellyfin.Networking.Tests | Jellyfin.Networking | tests/Jellyfin.Networking.Tests/Jellyfin.Networking.Tests.csproj:22 | project reference |
| project-reference | Jellyfin.Providers.Tests | MediaBrowser.Providers | tests/Jellyfin.Providers.Tests/Jellyfin.Providers.Tests.csproj:31 | project reference |
| project-reference | Jellyfin.Server.Implementations.Tests | Emby.Server.Implementations | tests/Jellyfin.Server.Implementations.Tests/Jellyfin.Server.Implementations.Tests.csproj:30 | project reference |
| project-reference | Jellyfin.Server.Implementations.Tests | Jellyfin.Server.Implementations | tests/Jellyfin.Server.Implementations.Tests/Jellyfin.Server.Implementations.Tests.csproj:31 | project reference |
| project-reference | Jellyfin.Server.Implementations.Tests | Jellyfin.Server.Integration.Tests | tests/Jellyfin.Server.Implementations.Tests/Jellyfin.Server.Implementations.Tests.csproj:32 | project reference |
| project-reference | Jellyfin.Server.Implementations.Tests | Jellyfin.Database.Implementations | tests/Jellyfin.Server.Implementations.Tests/Jellyfin.Server.Implementations.Tests.csproj:33 | project reference |
| project-reference | Jellyfin.Server.Integration.Tests | Jellyfin.Server | tests/Jellyfin.Server.Integration.Tests/Jellyfin.Server.Integration.Tests.csproj:34 | project reference |
| project-reference | Jellyfin.Server.Tests | Jellyfin.Server | tests/Jellyfin.Server.Tests/Jellyfin.Server.Tests.csproj:23 | project reference |
| project-reference | Jellyfin.XbmcMetadata.Tests | MediaBrowser.XbmcMetadata | tests/Jellyfin.XbmcMetadata.Tests/Jellyfin.XbmcMetadata.Tests.csproj:25 | project reference |
| project-reference | Jellyfin.XbmcMetadata.Tests | MediaBrowser.Providers | tests/Jellyfin.XbmcMetadata.Tests/Jellyfin.XbmcMetadata.Tests.csproj:26 | project reference |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
| SQLite | database | src/Jellyfin.Database/Jellyfin.Database.Providers.Sqlite/Jellyfin.Database.Providers.Sqlite.csproj:14, Emby.Server.Implementations/Emby.Server.Implementations.csproj:27 | sqlite | src/Jellyfin.Database/Jellyfin.Database.Providers.Sqlite/SqliteDatabaseProvider.cs::SqliteDatabaseProvider, Emby.Server.Implementations/Data/SqliteExtensions.cs |
| TMDb | servizio o API | MediaBrowser.Providers/MediaBrowser.Providers.csproj:28 | tmdb | MediaBrowser.Providers/Plugins/Tmdb/TmdbClientManager.cs::TmdbClientManager |
| MusicBrainz | servizio o API | MediaBrowser.Providers/MediaBrowser.Providers.csproj:20, MediaBrowser.Providers/Plugins/MusicBrainz/Configuration/PluginConfiguration.cs:13 | musicbrainz | MediaBrowser.Providers/Plugins/MusicBrainz/MusicBrainzAlbumProvider.cs::MusicBrainzAlbumProvider, MediaBrowser.Providers/Plugins/MusicBrainz/MusicBrainzArtistProvider.cs::MusicBrainzArtistProvider |
| ListenBrainz | servizio o API | MediaBrowser.Providers/Plugins/ListenBrainz/Configuration/PluginConfiguration.cs:13 | listenbrainz | MediaBrowser.Providers/Plugins/ListenBrainz/Api/ListenBrainzLabsClient.cs::ListenBrainzLabsClient |
| TheAudioDB | servizio o API | MediaBrowser.Providers/Plugins/AudioDb/AudioDbArtistProvider.cs:33 |  | MediaBrowser.Providers/Plugins/AudioDb/AudioDbAlbumProvider.cs::AudioDbAlbumProvider, MediaBrowser.Providers/Plugins/AudioDb/AudioDbArtistProvider.cs::AudioDbArtistProvider |
| OMDb | servizio o API | MediaBrowser.Providers/Plugins/Omdb/OmdbProvider.cs:267 | omdb | MediaBrowser.Providers/Plugins/Omdb/OmdbProvider.cs::OmdbProvider, MediaBrowser.Providers/Plugins/Omdb/OmdbItemProvider.cs::OmdbItemProvider |
| GitHub | servizio o API | MediaBrowser.Providers/Plugins/StudioImages/Plugin.cs:22 | github | MediaBrowser.Providers/Plugins/StudioImages/StudiosImageProvider.cs::StudiosImageProvider |
| Schedules Direct | servizio o API | src/Jellyfin.LiveTv/Listings/SchedulesDirect.cs:38 | schedules-direct | src/Jellyfin.LiveTv/Listings/SchedulesDirect.cs::SchedulesDirect |
| XMLTV source | altro | src/Jellyfin.LiveTv/Listings/XmlTvListingsProvider.cs:108 |  | src/Jellyfin.LiveTv/Listings/XmlTvListingsProvider.cs::XmlTvListingsProvider |
| M3U source | altro | src/Jellyfin.LiveTv/TunerHosts/M3uParser.cs:65 |  | src/Jellyfin.LiveTv/TunerHosts/M3UTunerHost.cs::M3UTunerHost, src/Jellyfin.LiveTv/TunerHosts/SharedHttpStream.cs::SharedHttpStream |
| HDHomeRun tuner | dispositivo | src/Jellyfin.LiveTv/TunerHosts/HdHomerun/HdHomerunHost.cs:500 |  | src/Jellyfin.LiveTv/TunerHosts/HdHomerun/HdHomerunHost.cs::HdHomerunHost, src/Jellyfin.LiveTv/TunerHosts/HdHomerun/HdHomerunManager.cs::HdHomerunManager |
| Plugin repository | servizio o API | Jellyfin.Server/Migrations/Routines/20250420170000_UpdateDefaultPluginRepository.cs:14 |  | Emby.Server.Implementations/Updates/InstallationManager.cs::InstallationManager, Emby.Server.Implementations/Plugins/PluginManager.cs::PluginManager |
| FFmpeg | altro | MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:200, .devcontainer/install-ffmpeg.sh:32 | ffmpeg | MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs::MediaEncoder, MediaBrowser.MediaEncoding/Transcoding/TranscodeManager.cs::TranscodeManager, MediaBrowser.MediaEncoding/Subtitles/SubtitleEncoder.cs::SubtitleEncoder, MediaBrowser.MediaEncoding/Attachments/AttachmentExtractor.cs::AttachmentExtractor, src/Jellyfin.LiveTv/IO/EncodedRecorder.cs::EncodedRecorder, src/Jellyfin.MediaEncoding.Keyframes/FfProbe/FfProbeKeyframeExtractor.cs::FfProbeKeyframeExtractor, Emby.Server.Implementations/ScheduledTasks/Tasks/AudioNormalizationTask.cs::AudioNormalizationTask |
| Prometheus | servizio o API | Jellyfin.Server/Jellyfin.Server.csproj:50 | prometheus | Jellyfin.Server/Startup.cs::Configure |
| Graylog | servizio o API | Jellyfin.Server/Jellyfin.Server.csproj:58 | graylog |  |
| NuGet | servizio o API | nuget.config | nuget |  |
| Github Actions | servizio o API | .github/workflows | github.actions |  |
| GitHub CodeQL | servizio o API | .github/workflows/ci-codeql-analysis.yml:35 | github.codeql |  |
| OpenAPI repository server | servizio o API | .github/workflows/openapi-merge.yml:44 |  |  |

## 9. Entry points

### route

| kind | module | method | path | handler | at | literal |
| --- | --- | --- | --- | --- | --- | --- |
|  | Jellyfin.Api | GET | /System/ActivityLog/Entries | Jellyfin.Api/Controllers/ActivityLogController.cs::GetLogEntries | Jellyfin.Api/Controllers/ActivityLogController.cs:55 | Entries |
|  | Jellyfin.Api | GET | /Auth/Keys | Jellyfin.Api/Controllers/ApiKeyController.cs::GetKeys | Jellyfin.Api/Controllers/ApiKeyController.cs:38 | Keys |
|  | Jellyfin.Api | POST | /Auth/Keys | Jellyfin.Api/Controllers/ApiKeyController.cs::CreateKey | Jellyfin.Api/Controllers/ApiKeyController.cs:54 | Keys |
|  | Jellyfin.Api | DELETE | /Auth/Keys/{key} | Jellyfin.Api/Controllers/ApiKeyController.cs::RevokeKey | Jellyfin.Api/Controllers/ApiKeyController.cs:70 | Keys/{key} |
|  | Jellyfin.Api | GET | /Artists | Jellyfin.Api/Controllers/ArtistsController.cs::GetArtists | Jellyfin.Api/Controllers/ArtistsController.cs:88 | HttpGet |
|  | Jellyfin.Api | GET | /Artists/AlbumArtists | Jellyfin.Api/Controllers/ArtistsController.cs::GetAlbumArtists | Jellyfin.Api/Controllers/ArtistsController.cs:242 | AlbumArtists |
|  | Jellyfin.Api | GET | /Artists/{name} | Jellyfin.Api/Controllers/ArtistsController.cs::GetArtistByName | Jellyfin.Api/Controllers/ArtistsController.cs:366 | {name} |
|  | Jellyfin.Api | GET | /Audio/{itemId}/stream | Jellyfin.Api/Controllers/AudioController.cs::GetAudioStream | Jellyfin.Api/Controllers/AudioController.cs:88 | {itemId}/stream |
|  | Jellyfin.Api | HEAD | /Audio/{itemId}/stream | Jellyfin.Api/Controllers/AudioController.cs::GetAudioStream | Jellyfin.Api/Controllers/AudioController.cs:89 | {itemId}/stream |
|  | Jellyfin.Api | GET | /Audio/{itemId}/stream.{container} | Jellyfin.Api/Controllers/AudioController.cs::GetAudioStreamByContainer | Jellyfin.Api/Controllers/AudioController.cs:252 | {itemId}/stream.{container} |
|  | Jellyfin.Api | HEAD | /Audio/{itemId}/stream.{container} | Jellyfin.Api/Controllers/AudioController.cs::GetAudioStreamByContainer | Jellyfin.Api/Controllers/AudioController.cs:253 | {itemId}/stream.{container} |
|  | Jellyfin.Api | POST | /Backup/Create | Jellyfin.Api/Controllers/BackupController.cs::CreateBackup | Jellyfin.Api/Controllers/BackupController.cs:42 | Create |
|  | Jellyfin.Api | POST | /Backup/Restore | Jellyfin.Api/Controllers/BackupController.cs::StartRestoreBackup | Jellyfin.Api/Controllers/BackupController.cs:57 | Restore |
|  | Jellyfin.Api | GET | /Backup | Jellyfin.Api/Controllers/BackupController.cs::ListBackups | Jellyfin.Api/Controllers/BackupController.cs:79 | HttpGet |
|  | Jellyfin.Api | GET | /Backup/Manifest | Jellyfin.Api/Controllers/BackupController.cs::GetBackup | Jellyfin.Api/Controllers/BackupController.cs:96 | Manifest |
|  | Jellyfin.Api | GET | /Branding/Configuration | Jellyfin.Api/Controllers/BrandingController.cs::GetBrandingOptions | Jellyfin.Api/Controllers/BrandingController.cs:30 | Configuration |
|  | Jellyfin.Api | GET | /Branding/Css | Jellyfin.Api/Controllers/BrandingController.cs::GetBrandingCss | Jellyfin.Api/Controllers/BrandingController.cs:55 | Css |
|  | Jellyfin.Api | GET | /Branding/Css.css | Jellyfin.Api/Controllers/BrandingController.cs::GetBrandingCss | Jellyfin.Api/Controllers/BrandingController.cs:56 | Css.css |
|  | Jellyfin.Api | GET | /Channels | Jellyfin.Api/Controllers/ChannelsController.cs::GetChannels | Jellyfin.Api/Controllers/ChannelsController.cs:56 | HttpGet |
|  | Jellyfin.Api | GET | /Channels/Features | Jellyfin.Api/Controllers/ChannelsController.cs::GetAllChannelFeatures | Jellyfin.Api/Controllers/ChannelsController.cs:83 | Features |
|  | Jellyfin.Api | GET | /Channels/{channelId}/Features | Jellyfin.Api/Controllers/ChannelsController.cs::GetChannelFeatures | Jellyfin.Api/Controllers/ChannelsController.cs:96 | {channelId}/Features |
|  | Jellyfin.Api | GET | /Channels/{channelId}/Items | Jellyfin.Api/Controllers/ChannelsController.cs::GetChannelItems | Jellyfin.Api/Controllers/ChannelsController.cs:119 | {channelId}/Items |
|  | Jellyfin.Api | GET | /Channels/Items/Latest | Jellyfin.Api/Controllers/ChannelsController.cs::GetLatestChannelItems | Jellyfin.Api/Controllers/ChannelsController.cs:165 | Items/Latest |
|  | Jellyfin.Api | POST | /ClientLog/Document | Jellyfin.Api/Controllers/ClientLogController.cs::LogFile | Jellyfin.Api/Controllers/ClientLogController.cs:45 | Document |
|  | Jellyfin.Api | POST | /Collections | Jellyfin.Api/Controllers/CollectionController.cs::CreateCollection | Jellyfin.Api/Controllers/CollectionController.cs:49 | HttpPost |
|  | Jellyfin.Api | POST | /Collections/{collectionId}/Items | Jellyfin.Api/Controllers/CollectionController.cs::AddToCollection | Jellyfin.Api/Controllers/CollectionController.cs:85 | {collectionId}/Items |
|  | Jellyfin.Api | DELETE | /Collections/{collectionId}/Items | Jellyfin.Api/Controllers/CollectionController.cs::RemoveFromCollection | Jellyfin.Api/Controllers/CollectionController.cs:102 | {collectionId}/Items |
|  | Jellyfin.Api | GET | /System/Configuration | Jellyfin.Api/Controllers/ConfigurationController.cs::GetConfiguration | Jellyfin.Api/Controllers/ConfigurationController.cs:49 | Configuration |
|  | Jellyfin.Api | POST | /System/Configuration | Jellyfin.Api/Controllers/ConfigurationController.cs::UpdateConfiguration | Jellyfin.Api/Controllers/ConfigurationController.cs:62 | Configuration |
|  | Jellyfin.Api | GET | /System/Configuration/{key} | Jellyfin.Api/Controllers/ConfigurationController.cs::GetNamedConfiguration | Jellyfin.Api/Controllers/ConfigurationController.cs:77 | Configuration/{key} |
|  | Jellyfin.Api | POST | /System/Configuration/{key} | Jellyfin.Api/Controllers/ConfigurationController.cs::UpdateNamedConfiguration | Jellyfin.Api/Controllers/ConfigurationController.cs:92 | Configuration/{key} |
|  | Jellyfin.Api | GET | /System/Configuration/MetadataOptions/Default | Jellyfin.Api/Controllers/ConfigurationController.cs::GetDefaultMetadataOptions | Jellyfin.Api/Controllers/ConfigurationController.cs:114 | Configuration/MetadataOptions/Default |
|  | Jellyfin.Api | POST | /System/Configuration/Branding | Jellyfin.Api/Controllers/ConfigurationController.cs::UpdateBrandingConfiguration | Jellyfin.Api/Controllers/ConfigurationController.cs:128 | Configuration/Branding |
|  | Jellyfin.Api | GET | /web/ConfigurationPages | Jellyfin.Api/Controllers/DashboardController.cs::GetConfigurationPages | Jellyfin.Api/Controllers/DashboardController.cs:49 | web/ConfigurationPages |
|  | Jellyfin.Api | GET | /web/ConfigurationPage | Jellyfin.Api/Controllers/DashboardController.cs::GetDashboardConfigurationPage | Jellyfin.Api/Controllers/DashboardController.cs:73 | web/ConfigurationPage |
|  | Jellyfin.Api | GET | /Devices | Jellyfin.Api/Controllers/DevicesController.cs::GetDevices | Jellyfin.Api/Controllers/DevicesController.cs:51 | HttpGet |
|  | Jellyfin.Api | GET | /Devices/Info | Jellyfin.Api/Controllers/DevicesController.cs::GetDeviceInfo | Jellyfin.Api/Controllers/DevicesController.cs:66 | Info |
|  | Jellyfin.Api | GET | /Devices/Options | Jellyfin.Api/Controllers/DevicesController.cs::GetDeviceOptions | Jellyfin.Api/Controllers/DevicesController.cs:87 | Options |
|  | Jellyfin.Api | POST | /Devices/Options | Jellyfin.Api/Controllers/DevicesController.cs::UpdateDeviceOptions | Jellyfin.Api/Controllers/DevicesController.cs:108 | Options |
|  | Jellyfin.Api | DELETE | /Devices | Jellyfin.Api/Controllers/DevicesController.cs::DeleteDevice | Jellyfin.Api/Controllers/DevicesController.cs:125 | HttpDelete |
|  | Jellyfin.Api | GET | /DisplayPreferences/{displayPreferencesId} | Jellyfin.Api/Controllers/DisplayPreferencesController.cs::GetDisplayPreferences | Jellyfin.Api/Controllers/DisplayPreferencesController.cs:48 | {displayPreferencesId} |
|  | Jellyfin.Api | POST | /DisplayPreferences/{displayPreferencesId} | Jellyfin.Api/Controllers/DisplayPreferencesController.cs::UpdateDisplayPreferences | Jellyfin.Api/Controllers/DisplayPreferencesController.cs:112 | {displayPreferencesId} |
|  | Jellyfin.Api | GET | /Videos/{itemId}/live.m3u8 | Jellyfin.Api/Controllers/DynamicHlsController.cs::GetLiveHlsStream | Jellyfin.Api/Controllers/DynamicHlsController.cs:164 | Videos/{itemId}/live.m3u8 |
|  | Jellyfin.Api | GET | /Videos/{itemId}/master.m3u8 | Jellyfin.Api/Controllers/DynamicHlsController.cs::GetMasterHlsVideoPlaylist | Jellyfin.Api/Controllers/DynamicHlsController.cs:404 | Videos/{itemId}/master.m3u8 |
|  | Jellyfin.Api | HEAD | /Videos/{itemId}/master.m3u8 | Jellyfin.Api/Controllers/DynamicHlsController.cs::GetMasterHlsVideoPlaylist | Jellyfin.Api/Controllers/DynamicHlsController.cs:405 | Videos/{itemId}/master.m3u8 |
|  | Jellyfin.Api | GET | /Audio/{itemId}/master.m3u8 | Jellyfin.Api/Controllers/DynamicHlsController.cs::GetMasterHlsAudioPlaylist | Jellyfin.Api/Controllers/DynamicHlsController.cs:577 | Audio/{itemId}/master.m3u8 |
|  | Jellyfin.Api | HEAD | /Audio/{itemId}/master.m3u8 | Jellyfin.Api/Controllers/DynamicHlsController.cs::GetMasterHlsAudioPlaylist | Jellyfin.Api/Controllers/DynamicHlsController.cs:578 | Audio/{itemId}/master.m3u8 |
|  | Jellyfin.Api | GET | /Videos/{itemId}/main.m3u8 | Jellyfin.Api/Controllers/DynamicHlsController.cs::GetVariantHlsVideoPlaylist | Jellyfin.Api/Controllers/DynamicHlsController.cs:745 | Videos/{itemId}/main.m3u8 |
|  | Jellyfin.Api | GET | /Audio/{itemId}/main.m3u8 | Jellyfin.Api/Controllers/DynamicHlsController.cs::GetVariantHlsAudioPlaylist | Jellyfin.Api/Controllers/DynamicHlsController.cs:914 | Audio/{itemId}/main.m3u8 |
|  | Jellyfin.Api | GET | /Videos/{itemId}/hls1/{playlistId}/{segmentId}.{container} | Jellyfin.Api/Controllers/DynamicHlsController.cs::GetHlsVideoSegment | Jellyfin.Api/Controllers/DynamicHlsController.cs:1086 | Videos/{itemId}/hls1/{playlistId}/{segmentId}.{container} |
|  | Jellyfin.Api | GET | /Audio/{itemId}/hls1/{playlistId}/{segmentId}.{container} | Jellyfin.Api/Controllers/DynamicHlsController.cs::GetHlsAudioSegment | Jellyfin.Api/Controllers/DynamicHlsController.cs:1268 | Audio/{itemId}/hls1/{playlistId}/{segmentId}.{container} |
|  | Jellyfin.Api | GET | /Environment/DirectoryContents | Jellyfin.Api/Controllers/EnvironmentController.cs::GetDirectoryContents | Jellyfin.Api/Controllers/EnvironmentController.cs:48 | DirectoryContents |
|  | Jellyfin.Api | POST | /Environment/ValidatePath | Jellyfin.Api/Controllers/EnvironmentController.cs::ValidatePath | Jellyfin.Api/Controllers/EnvironmentController.cs:76 | ValidatePath |
|  | Jellyfin.Api | GET | /Environment/Drives | Jellyfin.Api/Controllers/EnvironmentController.cs::GetDrives | Jellyfin.Api/Controllers/EnvironmentController.cs:135 | Drives |
|  | Jellyfin.Api | GET | /Environment/ParentPath | Jellyfin.Api/Controllers/EnvironmentController.cs::GetParentPath | Jellyfin.Api/Controllers/EnvironmentController.cs:147 | ParentPath |
|  | Jellyfin.Api | GET | /Environment/DefaultDirectoryBrowser | Jellyfin.Api/Controllers/EnvironmentController.cs::GetDefaultDirectoryBrowser | Jellyfin.Api/Controllers/EnvironmentController.cs:176 | DefaultDirectoryBrowser |
|  | Jellyfin.Api | GET | /Items/Filters | Jellyfin.Api/Controllers/FilterController.cs::GetQueryFiltersLegacy | Jellyfin.Api/Controllers/FilterController.cs:53 | Items/Filters |
|  | Jellyfin.Api | GET | /Items/Filters2 | Jellyfin.Api/Controllers/FilterController.cs::GetQueryFilters | Jellyfin.Api/Controllers/FilterController.cs:112 | Items/Filters2 |
|  | Jellyfin.Api | GET | /Genres | Jellyfin.Api/Controllers/GenresController.cs::GetGenres | Jellyfin.Api/Controllers/GenresController.cs:74 | HttpGet |
|  | Jellyfin.Api | GET | /Genres/{genreName} | Jellyfin.Api/Controllers/GenresController.cs::GetGenre | Jellyfin.Api/Controllers/GenresController.cs:162 | {genreName} |
|  | Jellyfin.Api | GET | /Audio/{itemId}/hls/{segmentId}/stream.mp3 | Jellyfin.Api/Controllers/HlsSegmentController.cs::GetHlsAudioSegmentLegacy | Jellyfin.Api/Controllers/HlsSegmentController.cs:55 | Audio/{itemId}/hls/{segmentId}/stream.mp3 |
|  | Jellyfin.Api | GET | /Audio/{itemId}/hls/{segmentId}/stream.aac | Jellyfin.Api/Controllers/HlsSegmentController.cs::GetHlsAudioSegmentLegacy | Jellyfin.Api/Controllers/HlsSegmentController.cs:56 | Audio/{itemId}/hls/{segmentId}/stream.aac |
|  | Jellyfin.Api | GET | /Videos/{itemId}/hls/{playlistId}/stream.m3u8 | Jellyfin.Api/Controllers/HlsSegmentController.cs::GetHlsPlaylistLegacy | Jellyfin.Api/Controllers/HlsSegmentController.cs:79 | Videos/{itemId}/hls/{playlistId}/stream.m3u8 |
|  | Jellyfin.Api | DELETE | /Videos/ActiveEncodings | Jellyfin.Api/Controllers/HlsSegmentController.cs::StopEncodingProcess | Jellyfin.Api/Controllers/HlsSegmentController.cs:103 | Videos/ActiveEncodings |
|  | Jellyfin.Api | GET | /Videos/{itemId}/hls/{playlistId}/{segmentId}.{segmentContainer} | Jellyfin.Api/Controllers/HlsSegmentController.cs::GetHlsVideoSegmentLegacy | Jellyfin.Api/Controllers/HlsSegmentController.cs:126 | Videos/{itemId}/hls/{playlistId}/{segmentId}.{segmentContainer} |
|  | Jellyfin.Api | POST | /UserImage | Jellyfin.Api/Controllers/ImageController.cs::PostUserImage | Jellyfin.Api/Controllers/ImageController.cs:96 | UserImage |
|  | Jellyfin.Api | POST | /Users/{userId}/Images/{imageType} | Jellyfin.Api/Controllers/ImageController.cs::PostUserImageLegacy | Jellyfin.Api/Controllers/ImageController.cs:159 | Users/{userId}/Images/{imageType} |
|  | Jellyfin.Api | POST | /Users/{userId}/Images/{imageType}/{index} | Jellyfin.Api/Controllers/ImageController.cs::PostUserImageByIndexLegacy | Jellyfin.Api/Controllers/ImageController.cs:182 | Users/{userId}/Images/{imageType}/{index} |
|  | Jellyfin.Api | DELETE | /UserImage | Jellyfin.Api/Controllers/ImageController.cs::DeleteUserImage | Jellyfin.Api/Controllers/ImageController.cs:205 | UserImage |
|  | Jellyfin.Api | DELETE | /Users/{userId}/Images/{imageType} | Jellyfin.Api/Controllers/ImageController.cs::DeleteUserImageLegacy | Jellyfin.Api/Controllers/ImageController.cs:251 | Users/{userId}/Images/{imageType} |
|  | Jellyfin.Api | DELETE | /Users/{userId}/Images/{imageType}/{index} | Jellyfin.Api/Controllers/ImageController.cs::DeleteUserImageByIndexLegacy | Jellyfin.Api/Controllers/ImageController.cs:274 | Users/{userId}/Images/{imageType}/{index} |
|  | Jellyfin.Api | DELETE | /Items/{itemId}/Images/{imageType} | Jellyfin.Api/Controllers/ImageController.cs::DeleteItemImage | Jellyfin.Api/Controllers/ImageController.cs:297 | Items/{itemId}/Images/{imageType} |
|  | Jellyfin.Api | DELETE | /Items/{itemId}/Images/{imageType}/{imageIndex} | Jellyfin.Api/Controllers/ImageController.cs::DeleteItemImageByIndex | Jellyfin.Api/Controllers/ImageController.cs:325 | Items/{itemId}/Images/{imageType}/{imageIndex} |
|  | Jellyfin.Api | POST | /Items/{itemId}/Images/{imageType} | Jellyfin.Api/Controllers/ImageController.cs::SetItemImage | Jellyfin.Api/Controllers/ImageController.cs:352 | Items/{itemId}/Images/{imageType} |
|  | Jellyfin.Api | POST | /Items/{itemId}/Images/{imageType}/{imageIndex} | Jellyfin.Api/Controllers/ImageController.cs::SetItemImageByIndex | Jellyfin.Api/Controllers/ImageController.cs:395 | Items/{itemId}/Images/{imageType}/{imageIndex} |
|  | Jellyfin.Api | POST | /Items/{itemId}/Images/{imageType}/{imageIndex}/Index | Jellyfin.Api/Controllers/ImageController.cs::UpdateItemImageIndex | Jellyfin.Api/Controllers/ImageController.cs:440 | Items/{itemId}/Images/{imageType}/{imageIndex}/Index |
|  | Jellyfin.Api | GET | /Items/{itemId}/Images | Jellyfin.Api/Controllers/ImageController.cs::GetItemImageInfos | Jellyfin.Api/Controllers/ImageController.cs:467 | Items/{itemId}/Images |
|  | Jellyfin.Api | GET | /Items/{itemId}/Images/{imageType} | Jellyfin.Api/Controllers/ImageController.cs::GetItemImage | Jellyfin.Api/Controllers/ImageController.cs:552 | Items/{itemId}/Images/{imageType} |
|  | Jellyfin.Api | HEAD | /Items/{itemId}/Images/{imageType} | Jellyfin.Api/Controllers/ImageController.cs::GetItemImage | Jellyfin.Api/Controllers/ImageController.cs:553 | Items/{itemId}/Images/{imageType} |
|  | Jellyfin.Api | GET | /Items/{itemId}/Images/{imageType}/{imageIndex} | Jellyfin.Api/Controllers/ImageController.cs::GetItemImageByIndex | Jellyfin.Api/Controllers/ImageController.cs:630 | Items/{itemId}/Images/{imageType}/{imageIndex} |
|  | Jellyfin.Api | HEAD | /Items/{itemId}/Images/{imageType}/{imageIndex} | Jellyfin.Api/Controllers/ImageController.cs::GetItemImageByIndex | Jellyfin.Api/Controllers/ImageController.cs:631 | Items/{itemId}/Images/{imageType}/{imageIndex} |
|  | Jellyfin.Api | GET | /Items/{itemId}/Images/{imageType}/{imageIndex}/{tag}/{format}/{maxWidth}/{maxHeight}/{percentPlayed}/{unplayedCount} | Jellyfin.Api/Controllers/ImageController.cs::GetItemImage2 | Jellyfin.Api/Controllers/ImageController.cs:708 | {imageIndex}/{tag}/{format}/{maxWidth}/{maxHeight}/{percentPlayed}/{unplayedCount} |
|  | Jellyfin.Api | HEAD | /Items/{itemId}/Images/{imageType}/{imageIndex}/{tag}/{format}/{maxWidth}/{maxHeight}/{percentPlayed}/{unplayedCount} | Jellyfin.Api/Controllers/ImageController.cs::GetItemImage2 | Jellyfin.Api/Controllers/ImageController.cs:709 | {imageIndex}/{tag}/{format}/{maxWidth}/{maxHeight}/{percentPlayed}/{unplayedCount} |
|  | Jellyfin.Api | GET | /Artists/{name}/Images/{imageType}/{imageIndex} | Jellyfin.Api/Controllers/ImageController.cs::GetArtistImage | Jellyfin.Api/Controllers/ImageController.cs:786 | Artists/{name}/Images/{imageType}/{imageIndex} |
|  | Jellyfin.Api | HEAD | /Artists/{name}/Images/{imageType}/{imageIndex} | Jellyfin.Api/Controllers/ImageController.cs::GetArtistImage | Jellyfin.Api/Controllers/ImageController.cs:787 | Artists/{name}/Images/{imageType}/{imageIndex} |
|  | Jellyfin.Api | GET | /Genres/{name}/Images/{imageType} | Jellyfin.Api/Controllers/ImageController.cs::GetGenreImage | Jellyfin.Api/Controllers/ImageController.cs:864 | Genres/{name}/Images/{imageType} |
|  | Jellyfin.Api | HEAD | /Genres/{name}/Images/{imageType} | Jellyfin.Api/Controllers/ImageController.cs::GetGenreImage | Jellyfin.Api/Controllers/ImageController.cs:865 | Genres/{name}/Images/{imageType} |
|  | Jellyfin.Api | GET | /Genres/{name}/Images/{imageType}/{imageIndex} | Jellyfin.Api/Controllers/ImageController.cs::GetGenreImageByIndex | Jellyfin.Api/Controllers/ImageController.cs:942 | Genres/{name}/Images/{imageType}/{imageIndex} |
|  | Jellyfin.Api | HEAD | /Genres/{name}/Images/{imageType}/{imageIndex} | Jellyfin.Api/Controllers/ImageController.cs::GetGenreImageByIndex | Jellyfin.Api/Controllers/ImageController.cs:943 | Genres/{name}/Images/{imageType}/{imageIndex} |
|  | Jellyfin.Api | GET | /MusicGenres/{name}/Images/{imageType} | Jellyfin.Api/Controllers/ImageController.cs::GetMusicGenreImage | Jellyfin.Api/Controllers/ImageController.cs:1020 | MusicGenres/{name}/Images/{imageType} |
|  | Jellyfin.Api | HEAD | /MusicGenres/{name}/Images/{imageType} | Jellyfin.Api/Controllers/ImageController.cs::GetMusicGenreImage | Jellyfin.Api/Controllers/ImageController.cs:1021 | MusicGenres/{name}/Images/{imageType} |
|  | Jellyfin.Api | GET | /MusicGenres/{name}/Images/{imageType}/{imageIndex} | Jellyfin.Api/Controllers/ImageController.cs::GetMusicGenreImageByIndex | Jellyfin.Api/Controllers/ImageController.cs:1098 | MusicGenres/{name}/Images/{imageType}/{imageIndex} |
|  | Jellyfin.Api | HEAD | /MusicGenres/{name}/Images/{imageType}/{imageIndex} | Jellyfin.Api/Controllers/ImageController.cs::GetMusicGenreImageByIndex | Jellyfin.Api/Controllers/ImageController.cs:1099 | MusicGenres/{name}/Images/{imageType}/{imageIndex} |
|  | Jellyfin.Api | GET | /Persons/{name}/Images/{imageType} | Jellyfin.Api/Controllers/ImageController.cs::GetPersonImage | Jellyfin.Api/Controllers/ImageController.cs:1176 | Persons/{name}/Images/{imageType} |
|  | Jellyfin.Api | HEAD | /Persons/{name}/Images/{imageType} | Jellyfin.Api/Controllers/ImageController.cs::GetPersonImage | Jellyfin.Api/Controllers/ImageController.cs:1177 | Persons/{name}/Images/{imageType} |
|  | Jellyfin.Api | GET | /Persons/{name}/Images/{imageType}/{imageIndex} | Jellyfin.Api/Controllers/ImageController.cs::GetPersonImageByIndex | Jellyfin.Api/Controllers/ImageController.cs:1254 | Persons/{name}/Images/{imageType}/{imageIndex} |
|  | Jellyfin.Api | HEAD | /Persons/{name}/Images/{imageType}/{imageIndex} | Jellyfin.Api/Controllers/ImageController.cs::GetPersonImageByIndex | Jellyfin.Api/Controllers/ImageController.cs:1255 | Persons/{name}/Images/{imageType}/{imageIndex} |
|  | Jellyfin.Api | GET | /Studios/{name}/Images/{imageType} | Jellyfin.Api/Controllers/ImageController.cs::GetStudioImage | Jellyfin.Api/Controllers/ImageController.cs:1332 | Studios/{name}/Images/{imageType} |
|  | Jellyfin.Api | HEAD | /Studios/{name}/Images/{imageType} | Jellyfin.Api/Controllers/ImageController.cs::GetStudioImage | Jellyfin.Api/Controllers/ImageController.cs:1333 | Studios/{name}/Images/{imageType} |
|  | Jellyfin.Api | GET | /Studios/{name}/Images/{imageType}/{imageIndex} | Jellyfin.Api/Controllers/ImageController.cs::GetStudioImageByIndex | Jellyfin.Api/Controllers/ImageController.cs:1410 | Studios/{name}/Images/{imageType}/{imageIndex} |
|  | Jellyfin.Api | HEAD | /Studios/{name}/Images/{imageType}/{imageIndex} | Jellyfin.Api/Controllers/ImageController.cs::GetStudioImageByIndex | Jellyfin.Api/Controllers/ImageController.cs:1411 | Studios/{name}/Images/{imageType}/{imageIndex} |
|  | Jellyfin.Api | GET | /UserImage | Jellyfin.Api/Controllers/ImageController.cs::GetUserImage | Jellyfin.Api/Controllers/ImageController.cs:1475 | UserImage |
|  | Jellyfin.Api | HEAD | /UserImage | Jellyfin.Api/Controllers/ImageController.cs::GetUserImage | Jellyfin.Api/Controllers/ImageController.cs:1476 | UserImage |
|  | Jellyfin.Api | GET | /Users/{userId}/Images/{imageType} | Jellyfin.Api/Controllers/ImageController.cs::GetUserImageLegacy | Jellyfin.Api/Controllers/ImageController.cs:1554 | Users/{userId}/Images/{imageType} |
|  | Jellyfin.Api | HEAD | /Users/{userId}/Images/{imageType} | Jellyfin.Api/Controllers/ImageController.cs::GetUserImageLegacy | Jellyfin.Api/Controllers/ImageController.cs:1555 | Users/{userId}/Images/{imageType} |
|  | Jellyfin.Api | GET | /Users/{userId}/Images/{imageType}/{imageIndex} | Jellyfin.Api/Controllers/ImageController.cs::GetUserImageByIndexLegacy | Jellyfin.Api/Controllers/ImageController.cs:1610 | Users/{userId}/Images/{imageType}/{imageIndex} |
|  | Jellyfin.Api | HEAD | /Users/{userId}/Images/{imageType}/{imageIndex} | Jellyfin.Api/Controllers/ImageController.cs::GetUserImageByIndexLegacy | Jellyfin.Api/Controllers/ImageController.cs:1611 | Users/{userId}/Images/{imageType}/{imageIndex} |
|  | Jellyfin.Api | GET | /Branding/Splashscreen | Jellyfin.Api/Controllers/ImageController.cs::GetSplashscreen | Jellyfin.Api/Controllers/ImageController.cs:1647 | Branding/Splashscreen |
|  | Jellyfin.Api | POST | /Branding/Splashscreen | Jellyfin.Api/Controllers/ImageController.cs::UploadCustomSplashscreen | Jellyfin.Api/Controllers/ImageController.cs:1721 | Branding/Splashscreen |
|  | Jellyfin.Api | DELETE | /Branding/Splashscreen | Jellyfin.Api/Controllers/ImageController.cs::DeleteCustomSplashscreen | Jellyfin.Api/Controllers/ImageController.cs:1758 | Branding/Splashscreen |
|  | Jellyfin.Api | GET | /Songs/{itemId}/InstantMix | Jellyfin.Api/Controllers/InstantMixController.cs::GetInstantMixFromSong | Jellyfin.Api/Controllers/InstantMixController.cs:69 | Songs/{itemId}/InstantMix |
|  | Jellyfin.Api | GET | /Albums/{itemId}/InstantMix | Jellyfin.Api/Controllers/InstantMixController.cs::GetInstantMixFromAlbum | Jellyfin.Api/Controllers/InstantMixController.cs:112 | Albums/{itemId}/InstantMix |
|  | Jellyfin.Api | GET | /Playlists/{itemId}/InstantMix | Jellyfin.Api/Controllers/InstantMixController.cs::GetInstantMixFromPlaylist | Jellyfin.Api/Controllers/InstantMixController.cs:155 | Playlists/{itemId}/InstantMix |
|  | Jellyfin.Api | GET | /MusicGenres/{name}/InstantMix | Jellyfin.Api/Controllers/InstantMixController.cs::GetInstantMixFromMusicGenreByName | Jellyfin.Api/Controllers/InstantMixController.cs:197 | MusicGenres/{name}/InstantMix |
|  | Jellyfin.Api | GET | /Artists/{itemId}/InstantMix | Jellyfin.Api/Controllers/InstantMixController.cs::GetInstantMixFromArtists | Jellyfin.Api/Controllers/InstantMixController.cs:234 | Artists/{itemId}/InstantMix |
|  | Jellyfin.Api | GET | /Items/{itemId}/InstantMix | Jellyfin.Api/Controllers/InstantMixController.cs::GetInstantMixFromItem | Jellyfin.Api/Controllers/InstantMixController.cs:277 | Items/{itemId}/InstantMix |
|  | Jellyfin.Api | GET | /Artists/InstantMix | Jellyfin.Api/Controllers/InstantMixController.cs::GetInstantMixFromArtists2 | Jellyfin.Api/Controllers/InstantMixController.cs:320 | Artists/InstantMix |
|  | Jellyfin.Api | GET | /MusicGenres/InstantMix | Jellyfin.Api/Controllers/InstantMixController.cs::GetInstantMixFromMusicGenreById | Jellyfin.Api/Controllers/InstantMixController.cs:360 | MusicGenres/InstantMix |
|  | Jellyfin.Api | GET | /Items/{itemId}/ExternalIdInfos | Jellyfin.Api/Controllers/ItemLookupController.cs::GetExternalIdInfos | Jellyfin.Api/Controllers/ItemLookupController.cs:64 | Items/{itemId}/ExternalIdInfos |
|  | Jellyfin.Api | POST | /Items/RemoteSearch/Movie | Jellyfin.Api/Controllers/ItemLookupController.cs::GetMovieRemoteSearchResults | Jellyfin.Api/Controllers/ItemLookupController.cs:88 | Items/RemoteSearch/Movie |
|  | Jellyfin.Api | POST | /Items/RemoteSearch/Trailer | Jellyfin.Api/Controllers/ItemLookupController.cs::GetTrailerRemoteSearchResults | Jellyfin.Api/Controllers/ItemLookupController.cs:105 | Items/RemoteSearch/Trailer |
|  | Jellyfin.Api | POST | /Items/RemoteSearch/MusicVideo | Jellyfin.Api/Controllers/ItemLookupController.cs::GetMusicVideoRemoteSearchResults | Jellyfin.Api/Controllers/ItemLookupController.cs:122 | Items/RemoteSearch/MusicVideo |
|  | Jellyfin.Api | POST | /Items/RemoteSearch/Series | Jellyfin.Api/Controllers/ItemLookupController.cs::GetSeriesRemoteSearchResults | Jellyfin.Api/Controllers/ItemLookupController.cs:139 | Items/RemoteSearch/Series |
|  | Jellyfin.Api | POST | /Items/RemoteSearch/BoxSet | Jellyfin.Api/Controllers/ItemLookupController.cs::GetBoxSetRemoteSearchResults | Jellyfin.Api/Controllers/ItemLookupController.cs:156 | Items/RemoteSearch/BoxSet |
|  | Jellyfin.Api | POST | /Items/RemoteSearch/MusicArtist | Jellyfin.Api/Controllers/ItemLookupController.cs::GetMusicArtistRemoteSearchResults | Jellyfin.Api/Controllers/ItemLookupController.cs:173 | Items/RemoteSearch/MusicArtist |
|  | Jellyfin.Api | POST | /Items/RemoteSearch/MusicAlbum | Jellyfin.Api/Controllers/ItemLookupController.cs::GetMusicAlbumRemoteSearchResults | Jellyfin.Api/Controllers/ItemLookupController.cs:190 | Items/RemoteSearch/MusicAlbum |
|  | Jellyfin.Api | POST | /Items/RemoteSearch/Person | Jellyfin.Api/Controllers/ItemLookupController.cs::GetPersonRemoteSearchResults | Jellyfin.Api/Controllers/ItemLookupController.cs:207 | Items/RemoteSearch/Person |
|  | Jellyfin.Api | POST | /Items/RemoteSearch/Book | Jellyfin.Api/Controllers/ItemLookupController.cs::GetBookRemoteSearchResults | Jellyfin.Api/Controllers/ItemLookupController.cs:225 | Items/RemoteSearch/Book |
|  | Jellyfin.Api | POST | /Items/RemoteSearch/Apply/{itemId} | Jellyfin.Api/Controllers/ItemLookupController.cs::ApplySearchCriteria | Jellyfin.Api/Controllers/ItemLookupController.cs:245 | Items/RemoteSearch/Apply/{itemId} |
|  | Jellyfin.Api | POST | /Items/{itemId}/Refresh | Jellyfin.Api/Controllers/ItemRefreshController.cs::RefreshItem | Jellyfin.Api/Controllers/ItemRefreshController.cs:58 | {itemId}/Refresh |
|  | Jellyfin.Api | POST | /Items/{itemId} | Jellyfin.Api/Controllers/ItemUpdateController.cs::UpdateItem | Jellyfin.Api/Controllers/ItemUpdateController.cs:72 | Items/{itemId} |
|  | Jellyfin.Api | GET | /Items/{itemId}/MetadataEditor | Jellyfin.Api/Controllers/ItemUpdateController.cs::GetMetadataEditorInfo | Jellyfin.Api/Controllers/ItemUpdateController.cs:145 | Items/{itemId}/MetadataEditor |
|  | Jellyfin.Api | POST | /Items/{itemId}/ContentType | Jellyfin.Api/Controllers/ItemUpdateController.cs::UpdateItemContentType | Jellyfin.Api/Controllers/ItemUpdateController.cs:207 | Items/{itemId}/ContentType |
|  | Jellyfin.Api | GET | /Items | Jellyfin.Api/Controllers/ItemsController.cs::GetItems | Jellyfin.Api/Controllers/ItemsController.cs:171 | Items |
|  | Jellyfin.Api | GET | /Users/{userId}/Items | Jellyfin.Api/Controllers/ItemsController.cs::GetItemsByUserIdLegacy | Jellyfin.Api/Controllers/ItemsController.cs:721 | Users/{userId}/Items |
|  | Jellyfin.Api | GET | /UserItems/Resume | Jellyfin.Api/Controllers/ItemsController.cs::GetResumeItems | Jellyfin.Api/Controllers/ItemsController.cs:921 | UserItems/Resume |
|  | Jellyfin.Api | GET | /Users/{userId}/Items/Resume | Jellyfin.Api/Controllers/ItemsController.cs::GetResumeItemsLegacy | Jellyfin.Api/Controllers/ItemsController.cs:1027 | Users/{userId}/Items/Resume |
|  | Jellyfin.Api | GET | /UserItems/{itemId}/UserData | Jellyfin.Api/Controllers/ItemsController.cs::GetItemUserData | Jellyfin.Api/Controllers/ItemsController.cs:1072 | UserItems/{itemId}/UserData |
|  | Jellyfin.Api | GET | /Users/{userId}/Items/{itemId}/UserData | Jellyfin.Api/Controllers/ItemsController.cs::GetItemUserDataLegacy | Jellyfin.Api/Controllers/ItemsController.cs:1109 | Users/{userId}/Items/{itemId}/UserData |
|  | Jellyfin.Api | POST | /UserItems/{itemId}/UserData | Jellyfin.Api/Controllers/ItemsController.cs::UpdateItemUserData | Jellyfin.Api/Controllers/ItemsController.cs:1128 | UserItems/{itemId}/UserData |
|  | Jellyfin.Api | POST | /Users/{userId}/Items/{itemId}/UserData | Jellyfin.Api/Controllers/ItemsController.cs::UpdateItemUserDataLegacy | Jellyfin.Api/Controllers/ItemsController.cs:1169 | Users/{userId}/Items/{itemId}/UserData |
|  | Jellyfin.Api | GET | /Items/{itemId}/File | Jellyfin.Api/Controllers/LibraryController.cs::GetFile | Jellyfin.Api/Controllers/LibraryController.cs:109 | Items/{itemId}/File |
|  | Jellyfin.Api | GET | /Items/{itemId}/ThemeSongs | Jellyfin.Api/Controllers/LibraryController.cs::GetThemeSongs | Jellyfin.Api/Controllers/LibraryController.cs:147 | Items/{itemId}/ThemeSongs |
|  | Jellyfin.Api | GET | /Items/{itemId}/ThemeVideos | Jellyfin.Api/Controllers/LibraryController.cs::GetThemeVideos | Jellyfin.Api/Controllers/LibraryController.cs:221 | Items/{itemId}/ThemeVideos |
|  | Jellyfin.Api | GET | /Items/{itemId}/ThemeMedia | Jellyfin.Api/Controllers/LibraryController.cs::GetThemeMedia | Jellyfin.Api/Controllers/LibraryController.cs:294 | Items/{itemId}/ThemeMedia |
|  | Jellyfin.Api | POST | /Library/Refresh | Jellyfin.Api/Controllers/LibraryController.cs::RefreshLibrary | Jellyfin.Api/Controllers/LibraryController.cs:337 | Library/Refresh |
|  | Jellyfin.Api | DELETE | /Items/{itemId} | Jellyfin.Api/Controllers/LibraryController.cs::DeleteItem | Jellyfin.Api/Controllers/LibraryController.cs:362 | Items/{itemId} |
|  | Jellyfin.Api | DELETE | /Items | Jellyfin.Api/Controllers/LibraryController.cs::DeleteItems | Jellyfin.Api/Controllers/LibraryController.cs:406 | Items |
|  | Jellyfin.Api | GET | /Items/Counts | Jellyfin.Api/Controllers/LibraryController.cs::GetItemCounts | Jellyfin.Api/Controllers/LibraryController.cs:453 | Items/Counts |
|  | Jellyfin.Api | GET | /Items/{itemId}/Ancestors | Jellyfin.Api/Controllers/LibraryController.cs::GetAncestors | Jellyfin.Api/Controllers/LibraryController.cs:487 | Items/{itemId}/Ancestors |
|  | Jellyfin.Api | GET | /Library/PhysicalPaths | Jellyfin.Api/Controllers/LibraryController.cs::GetPhysicalPaths | Jellyfin.Api/Controllers/LibraryController.cs:532 | Library/PhysicalPaths |
|  | Jellyfin.Api | GET | /Library/MediaFolders | Jellyfin.Api/Controllers/LibraryController.cs::GetMediaFolders | Jellyfin.Api/Controllers/LibraryController.cs:547 | Library/MediaFolders |
|  | Jellyfin.Api | POST | /Library/Series/Added | Jellyfin.Api/Controllers/LibraryController.cs::PostUpdatedSeries | Jellyfin.Api/Controllers/LibraryController.cs:576 | Library/Series/Added |
|  | Jellyfin.Api | POST | /Library/Series/Updated | Jellyfin.Api/Controllers/LibraryController.cs::PostUpdatedSeries | Jellyfin.Api/Controllers/LibraryController.cs:577 | Library/Series/Updated |
|  | Jellyfin.Api | POST | /Library/Movies/Added | Jellyfin.Api/Controllers/LibraryController.cs::PostUpdatedMovies | Jellyfin.Api/Controllers/LibraryController.cs:606 | Library/Movies/Added |
|  | Jellyfin.Api | POST | /Library/Movies/Updated | Jellyfin.Api/Controllers/LibraryController.cs::PostUpdatedMovies | Jellyfin.Api/Controllers/LibraryController.cs:607 | Library/Movies/Updated |
|  | Jellyfin.Api | POST | /Library/Media/Updated | Jellyfin.Api/Controllers/LibraryController.cs::PostUpdatedMedia | Jellyfin.Api/Controllers/LibraryController.cs:648 | Library/Media/Updated |
|  | Jellyfin.Api | GET | /Items/{itemId}/Download | Jellyfin.Api/Controllers/LibraryController.cs::GetDownload | Jellyfin.Api/Controllers/LibraryController.cs:669 | Items/{itemId}/Download |
|  | Jellyfin.Api | GET | /Items/{itemId}/Collections | Jellyfin.Api/Controllers/LibraryController.cs::GetItemCollections | Jellyfin.Api/Controllers/LibraryController.cs:735 | Items/{itemId}/Collections |
|  | Jellyfin.Api | GET | /Artists/{itemId}/Similar | Jellyfin.Api/Controllers/LibraryController.cs::GetSimilarItems | Jellyfin.Api/Controllers/LibraryController.cs:800 | Artists/{itemId}/Similar |
|  | Jellyfin.Api | GET | /Items/{itemId}/Similar | Jellyfin.Api/Controllers/LibraryController.cs::GetSimilarItems | Jellyfin.Api/Controllers/LibraryController.cs:801 | Items/{itemId}/Similar |
|  | Jellyfin.Api | GET | /Albums/{itemId}/Similar | Jellyfin.Api/Controllers/LibraryController.cs::GetSimilarItems | Jellyfin.Api/Controllers/LibraryController.cs:802 | Albums/{itemId}/Similar |
|  | Jellyfin.Api | GET | /Shows/{itemId}/Similar | Jellyfin.Api/Controllers/LibraryController.cs::GetSimilarItems | Jellyfin.Api/Controllers/LibraryController.cs:803 | Shows/{itemId}/Similar |
|  | Jellyfin.Api | GET | /Movies/{itemId}/Similar | Jellyfin.Api/Controllers/LibraryController.cs::GetSimilarItems | Jellyfin.Api/Controllers/LibraryController.cs:804 | Movies/{itemId}/Similar |
|  | Jellyfin.Api | GET | /Trailers/{itemId}/Similar | Jellyfin.Api/Controllers/LibraryController.cs::GetSimilarItems | Jellyfin.Api/Controllers/LibraryController.cs:805 | Trailers/{itemId}/Similar |
|  | Jellyfin.Api | GET | /Libraries/AvailableOptions | Jellyfin.Api/Controllers/LibraryController.cs::GetLibraryOptionsInfo | Jellyfin.Api/Controllers/LibraryController.cs:864 | Libraries/AvailableOptions |
|  | Jellyfin.Api | GET | /Library/VirtualFolders | Jellyfin.Api/Controllers/LibraryStructureController.cs::GetVirtualFolders | Jellyfin.Api/Controllers/LibraryStructureController.cs:72 | HttpGet |
|  | Jellyfin.Api | POST | /Library/VirtualFolders | Jellyfin.Api/Controllers/LibraryStructureController.cs::AddVirtualFolder | Jellyfin.Api/Controllers/LibraryStructureController.cs:89 | HttpPost |
|  | Jellyfin.Api | DELETE | /Library/VirtualFolders | Jellyfin.Api/Controllers/LibraryStructureController.cs::RemoveVirtualFolder | Jellyfin.Api/Controllers/LibraryStructureController.cs:120 | HttpDelete |
|  | Jellyfin.Api | POST | /Library/VirtualFolders/Name | Jellyfin.Api/Controllers/LibraryStructureController.cs::RenameVirtualFolder | Jellyfin.Api/Controllers/LibraryStructureController.cs:144 | Name |
|  | Jellyfin.Api | POST | /Library/VirtualFolders/Paths | Jellyfin.Api/Controllers/LibraryStructureController.cs::AddMediaPath | Jellyfin.Api/Controllers/LibraryStructureController.cs:364 | Paths |
|  | Jellyfin.Api | POST | /Library/VirtualFolders/Paths/Update | Jellyfin.Api/Controllers/LibraryStructureController.cs::UpdateMediaPath | Jellyfin.Api/Controllers/LibraryStructureController.cs:407 | Paths/Update |
|  | Jellyfin.Api | DELETE | /Library/VirtualFolders/Paths | Jellyfin.Api/Controllers/LibraryStructureController.cs::RemoveMediaPath | Jellyfin.Api/Controllers/LibraryStructureController.cs:429 | Paths |
|  | Jellyfin.Api | POST | /Library/VirtualFolders/LibraryOptions | Jellyfin.Api/Controllers/LibraryStructureController.cs::UpdateLibraryOptions | Jellyfin.Api/Controllers/LibraryStructureController.cs:474 | LibraryOptions |
|  | Jellyfin.Api | GET | /LiveTv/Info | Jellyfin.Api/Controllers/LiveTvController.cs::GetLiveTvInfo | Jellyfin.Api/Controllers/LiveTvController.cs:102 | Info |
|  | Jellyfin.Api | GET | /LiveTv/Channels | Jellyfin.Api/Controllers/LiveTvController.cs::GetLiveTvChannels | Jellyfin.Api/Controllers/LiveTvController.cs:138 | Channels |
|  | Jellyfin.Api | GET | /LiveTv/Channels/{channelId} | Jellyfin.Api/Controllers/LiveTvController.cs::GetChannel | Jellyfin.Api/Controllers/LiveTvController.cs:218 | Channels/{channelId} |
|  | Jellyfin.Api | GET | /LiveTv/Recordings | Jellyfin.Api/Controllers/LiveTvController.cs::GetRecordings | Jellyfin.Api/Controllers/LiveTvController.cs:265 | Recordings |
|  | Jellyfin.Api | GET | /LiveTv/Recordings/Series | Jellyfin.Api/Controllers/LiveTvController.cs::GetRecordingsSeries | Jellyfin.Api/Controllers/LiveTvController.cs:336 | Recordings/Series |
|  | Jellyfin.Api | GET | /LiveTv/Recordings/Groups | Jellyfin.Api/Controllers/LiveTvController.cs::GetRecordingGroups | Jellyfin.Api/Controllers/LiveTvController.cs:366 | Recordings/Groups |
|  | Jellyfin.Api | GET | /LiveTv/Recordings/Folders | Jellyfin.Api/Controllers/LiveTvController.cs::GetRecordingFolders | Jellyfin.Api/Controllers/LiveTvController.cs:382 | Recordings/Folders |
|  | Jellyfin.Api | GET | /LiveTv/Recordings/{recordingId} | Jellyfin.Api/Controllers/LiveTvController.cs::GetRecording | Jellyfin.Api/Controllers/LiveTvController.cs:406 | Recordings/{recordingId} |
|  | Jellyfin.Api | POST | /LiveTv/Tuners/{tunerId}/Reset | Jellyfin.Api/Controllers/LiveTvController.cs::ResetTuner | Jellyfin.Api/Controllers/LiveTvController.cs:435 | Tuners/{tunerId}/Reset |
|  | Jellyfin.Api | GET | /LiveTv/Timers/{timerId} | Jellyfin.Api/Controllers/LiveTvController.cs::GetTimer | Jellyfin.Api/Controllers/LiveTvController.cs:452 | Timers/{timerId} |
|  | Jellyfin.Api | GET | /LiveTv/Timers/Defaults | Jellyfin.Api/Controllers/LiveTvController.cs::GetDefaultTimer | Jellyfin.Api/Controllers/LiveTvController.cs:468 | Timers/Defaults |
|  | Jellyfin.Api | GET | /LiveTv/Timers | Jellyfin.Api/Controllers/LiveTvController.cs::GetTimers | Jellyfin.Api/Controllers/LiveTvController.cs:488 | Timers |
|  | Jellyfin.Api | GET | /LiveTv/Programs | Jellyfin.Api/Controllers/LiveTvController.cs::GetLiveTvPrograms | Jellyfin.Api/Controllers/LiveTvController.cs:542 | Programs |
|  | Jellyfin.Api | POST | /LiveTv/Programs | Jellyfin.Api/Controllers/LiveTvController.cs::GetPrograms | Jellyfin.Api/Controllers/LiveTvController.cs:626 | Programs |
|  | Jellyfin.Api | GET | /LiveTv/Programs/Recommended | Jellyfin.Api/Controllers/LiveTvController.cs::GetRecommendedPrograms | Jellyfin.Api/Controllers/LiveTvController.cs:694 | Programs/Recommended |
|  | Jellyfin.Api | GET | /LiveTv/Programs/{programId} | Jellyfin.Api/Controllers/LiveTvController.cs::GetProgram | Jellyfin.Api/Controllers/LiveTvController.cs:749 | Programs/{programId} |
|  | Jellyfin.Api | DELETE | /LiveTv/Recordings/{recordingId} | Jellyfin.Api/Controllers/LiveTvController.cs::DeleteRecording | Jellyfin.Api/Controllers/LiveTvController.cs:778 | Recordings/{recordingId} |
|  | Jellyfin.Api | DELETE | /LiveTv/Timers/{timerId} | Jellyfin.Api/Controllers/LiveTvController.cs::CancelTimer | Jellyfin.Api/Controllers/LiveTvController.cs:804 | Timers/{timerId} |
|  | Jellyfin.Api | POST | /LiveTv/Timers/{timerId} | Jellyfin.Api/Controllers/LiveTvController.cs::UpdateTimer | Jellyfin.Api/Controllers/LiveTvController.cs:820 | Timers/{timerId} |
|  | Jellyfin.Api | POST | /LiveTv/Timers | Jellyfin.Api/Controllers/LiveTvController.cs::CreateTimer | Jellyfin.Api/Controllers/LiveTvController.cs:835 | Timers |
|  | Jellyfin.Api | GET | /LiveTv/SeriesTimers/{timerId} | Jellyfin.Api/Controllers/LiveTvController.cs::GetSeriesTimer | Jellyfin.Api/Controllers/LiveTvController.cs:851 | SeriesTimers/{timerId} |
|  | Jellyfin.Api | GET | /LiveTv/SeriesTimers | Jellyfin.Api/Controllers/LiveTvController.cs::GetSeriesTimers | Jellyfin.Api/Controllers/LiveTvController.cs:873 | SeriesTimers |
|  | Jellyfin.Api | DELETE | /LiveTv/SeriesTimers/{timerId} | Jellyfin.Api/Controllers/LiveTvController.cs::CancelSeriesTimer | Jellyfin.Api/Controllers/LiveTvController.cs:893 | SeriesTimers/{timerId} |
|  | Jellyfin.Api | POST | /LiveTv/SeriesTimers/{timerId} | Jellyfin.Api/Controllers/LiveTvController.cs::UpdateSeriesTimer | Jellyfin.Api/Controllers/LiveTvController.cs:909 | SeriesTimers/{timerId} |
|  | Jellyfin.Api | POST | /LiveTv/SeriesTimers | Jellyfin.Api/Controllers/LiveTvController.cs::CreateSeriesTimer | Jellyfin.Api/Controllers/LiveTvController.cs:924 | SeriesTimers |
|  | Jellyfin.Api | GET | /LiveTv/GuideInfo | Jellyfin.Api/Controllers/LiveTvController.cs::GetGuideInfo | Jellyfin.Api/Controllers/LiveTvController.cs:938 | GuideInfo |
|  | Jellyfin.Api | POST | /LiveTv/TunerHosts | Jellyfin.Api/Controllers/LiveTvController.cs::AddTunerHost | Jellyfin.Api/Controllers/LiveTvController.cs:950 | TunerHosts |
|  | Jellyfin.Api | DELETE | /LiveTv/TunerHosts | Jellyfin.Api/Controllers/LiveTvController.cs::DeleteTunerHost | Jellyfin.Api/Controllers/LiveTvController.cs:962 | TunerHosts |
|  | Jellyfin.Api | GET | /LiveTv/ListingProviders/Default | Jellyfin.Api/Controllers/LiveTvController.cs::GetDefaultListingProvider | Jellyfin.Api/Controllers/LiveTvController.cs:976 | ListingProviders/Default |
|  | Jellyfin.Api | POST | /LiveTv/ListingProviders | Jellyfin.Api/Controllers/LiveTvController.cs::AddListingProvider | Jellyfin.Api/Controllers/LiveTvController.cs:993 | ListingProviders |
|  | Jellyfin.Api | DELETE | /LiveTv/ListingProviders | Jellyfin.Api/Controllers/LiveTvController.cs::DeleteListingProvider | Jellyfin.Api/Controllers/LiveTvController.cs:1017 | ListingProviders |
|  | Jellyfin.Api | GET | /LiveTv/ListingProviders/Lineups | Jellyfin.Api/Controllers/LiveTvController.cs::GetLineups | Jellyfin.Api/Controllers/LiveTvController.cs:1035 | ListingProviders/Lineups |
|  | Jellyfin.Api | GET | /LiveTv/ListingProviders/SchedulesDirect/Countries | Jellyfin.Api/Controllers/LiveTvController.cs::GetSchedulesDirectCountries | Jellyfin.Api/Controllers/LiveTvController.cs:1050 | ListingProviders/SchedulesDirect/Countries |
|  | Jellyfin.Api | GET | /LiveTv/ChannelMappingOptions | Jellyfin.Api/Controllers/LiveTvController.cs::GetChannelMappingOptions | Jellyfin.Api/Controllers/LiveTvController.cs:1066 | ChannelMappingOptions |
|  | Jellyfin.Api | POST | /LiveTv/ChannelMappings | Jellyfin.Api/Controllers/LiveTvController.cs::SetChannelMapping | Jellyfin.Api/Controllers/LiveTvController.cs:1078 | ChannelMappings |
|  | Jellyfin.Api | GET | /LiveTv/TunerHosts/Types | Jellyfin.Api/Controllers/LiveTvController.cs::GetTunerHostTypes | Jellyfin.Api/Controllers/LiveTvController.cs:1089 | TunerHosts/Types |
|  | Jellyfin.Api | GET | /LiveTv/Tuners/Discvover | Jellyfin.Api/Controllers/LiveTvController.cs::DiscoverTuners | Jellyfin.Api/Controllers/LiveTvController.cs:1101 | Tuners/Discvover |
|  | Jellyfin.Api | GET | /LiveTv/Tuners/Discover | Jellyfin.Api/Controllers/LiveTvController.cs::DiscoverTuners | Jellyfin.Api/Controllers/LiveTvController.cs:1102 | Tuners/Discover |
|  | Jellyfin.Api | GET | /LiveTv/LiveRecordings/{recordingId}/stream | Jellyfin.Api/Controllers/LiveTvController.cs::GetLiveRecordingFile | Jellyfin.Api/Controllers/LiveTvController.cs:1118 | LiveRecordings/{recordingId}/stream |
|  | Jellyfin.Api | GET | /LiveTv/LiveStreamFiles/{streamId}/stream.{container} | Jellyfin.Api/Controllers/LiveTvController.cs::GetLiveStreamFile | Jellyfin.Api/Controllers/LiveTvController.cs:1145 | LiveStreamFiles/{streamId}/stream.{container} |
|  | Jellyfin.Api | GET | /Localization/Cultures | Jellyfin.Api/Controllers/LocalizationController.cs::GetCultures | Jellyfin.Api/Controllers/LocalizationController.cs:35 | Cultures |
|  | Jellyfin.Api | GET | /Localization/Countries | Jellyfin.Api/Controllers/LocalizationController.cs::GetCountries | Jellyfin.Api/Controllers/LocalizationController.cs:54 | Countries |
|  | Jellyfin.Api | GET | /Localization/ParentalRatings | Jellyfin.Api/Controllers/LocalizationController.cs::GetParentalRatings | Jellyfin.Api/Controllers/LocalizationController.cs:66 | ParentalRatings |
|  | Jellyfin.Api | GET | /Localization/Options | Jellyfin.Api/Controllers/LocalizationController.cs::GetLocalizationOptions | Jellyfin.Api/Controllers/LocalizationController.cs:78 | Options |
|  | Jellyfin.Api | GET | /Audio/{itemId}/Lyrics | Jellyfin.Api/Controllers/LyricsController.cs::GetLyrics | Jellyfin.Api/Controllers/LyricsController.cs:67 | Audio/{itemId}/Lyrics |
|  | Jellyfin.Api | POST | /Audio/{itemId}/Lyrics | Jellyfin.Api/Controllers/LyricsController.cs::UploadLyrics | Jellyfin.Api/Controllers/LyricsController.cs:97 | Audio/{itemId}/Lyrics |
|  | Jellyfin.Api | DELETE | /Audio/{itemId}/Lyrics | Jellyfin.Api/Controllers/LyricsController.cs::DeleteLyrics | Jellyfin.Api/Controllers/LyricsController.cs:152 | Audio/{itemId}/Lyrics |
|  | Jellyfin.Api | GET | /Audio/{itemId}/RemoteSearch/Lyrics | Jellyfin.Api/Controllers/LyricsController.cs::SearchRemoteLyrics | Jellyfin.Api/Controllers/LyricsController.cs:176 | Audio/{itemId}/RemoteSearch/Lyrics |
|  | Jellyfin.Api | POST | /Audio/{itemId}/RemoteSearch/Lyrics/{lyricId} | Jellyfin.Api/Controllers/LyricsController.cs::DownloadRemoteLyrics | Jellyfin.Api/Controllers/LyricsController.cs:200 | Audio/{itemId}/RemoteSearch/Lyrics/{lyricId} |
|  | Jellyfin.Api | GET | /Providers/Lyrics/{lyricId} | Jellyfin.Api/Controllers/LyricsController.cs::GetRemoteLyrics | Jellyfin.Api/Controllers/LyricsController.cs:231 | Providers/Lyrics/{lyricId} |
|  | Jellyfin.Api | GET | /Items/{itemId}/PlaybackInfo | Jellyfin.Api/Controllers/MediaInfoController.cs::GetPlaybackInfo | Jellyfin.Api/Controllers/MediaInfoController.cs:72 | Items/{itemId}/PlaybackInfo |
|  | Jellyfin.Api | POST | /Items/{itemId}/PlaybackInfo | Jellyfin.Api/Controllers/MediaInfoController.cs::GetPostedPlaybackInfo | Jellyfin.Api/Controllers/MediaInfoController.cs:116 | Items/{itemId}/PlaybackInfo |
|  | Jellyfin.Api | POST | /LiveStreams/Open | Jellyfin.Api/Controllers/MediaInfoController.cs::OpenLiveStream | Jellyfin.Api/Controllers/MediaInfoController.cs:270 | LiveStreams/Open |
|  | Jellyfin.Api | POST | /LiveStreams/Close | Jellyfin.Api/Controllers/MediaInfoController.cs::CloseLiveStream | Jellyfin.Api/Controllers/MediaInfoController.cs:315 | LiveStreams/Close |
|  | Jellyfin.Api | GET | /Playback/BitrateTest | Jellyfin.Api/Controllers/MediaInfoController.cs::GetBitrateTestBytes | Jellyfin.Api/Controllers/MediaInfoController.cs:329 | Playback/BitrateTest |
|  | Jellyfin.Api | GET | /MediaSegments/{itemId} | Jellyfin.Api/Controllers/MediaSegmentsController.cs::GetItemSegments | Jellyfin.Api/Controllers/MediaSegmentsController.cs:46 | {itemId} |
|  | Jellyfin.Api | GET | /Movies/Recommendations | Jellyfin.Api/Controllers/MoviesController.cs::GetMovieRecommendations | Jellyfin.Api/Controllers/MoviesController.cs:59 | Recommendations |
|  | Jellyfin.Api | GET | /MusicGenres | Jellyfin.Api/Controllers/MusicGenresController.cs::GetMusicGenres | Jellyfin.Api/Controllers/MusicGenresController.cs:74 | HttpGet |
|  | Jellyfin.Api | GET | /MusicGenres/{genreName} | Jellyfin.Api/Controllers/MusicGenresController.cs::GetMusicGenre | Jellyfin.Api/Controllers/MusicGenresController.cs:152 | {genreName} |
|  | Jellyfin.Api | GET | /Packages/{name} | Jellyfin.Api/Controllers/PackageController.cs::GetPackageInfo | Jellyfin.Api/Controllers/PackageController.cs:53 | Packages/{name} |
|  | Jellyfin.Api | GET | /Packages | Jellyfin.Api/Controllers/PackageController.cs::GetPackages | Jellyfin.Api/Controllers/PackageController.cs:86 | Packages |
|  | Jellyfin.Api | POST | /Packages/Installed/{name} | Jellyfin.Api/Controllers/PackageController.cs::InstallPackage | Jellyfin.Api/Controllers/PackageController.cs:105 | Packages/Installed/{name} |
|  | Jellyfin.Api | DELETE | /Packages/Installing/{packageId} | Jellyfin.Api/Controllers/PackageController.cs::CancelPackageInstallation | Jellyfin.Api/Controllers/PackageController.cs:149 | Packages/Installing/{packageId} |
|  | Jellyfin.Api | GET | /Repositories | Jellyfin.Api/Controllers/PackageController.cs::GetRepositories | Jellyfin.Api/Controllers/PackageController.cs:163 | Repositories |
|  | Jellyfin.Api | POST | /Repositories | Jellyfin.Api/Controllers/PackageController.cs::SetRepositories | Jellyfin.Api/Controllers/PackageController.cs:176 | Repositories |
|  | Jellyfin.Api | GET | /Persons | Jellyfin.Api/Controllers/PersonsController.cs::GetPersons | Jellyfin.Api/Controllers/PersonsController.cs:72 | HttpGet |
|  | Jellyfin.Api | GET | /Persons/{name} | Jellyfin.Api/Controllers/PersonsController.cs::GetPerson | Jellyfin.Api/Controllers/PersonsController.cs:151 | {name} |
|  | Jellyfin.Api | POST | /Playlists | Jellyfin.Api/Controllers/PlaylistsController.cs::CreatePlaylist | Jellyfin.Api/Controllers/PlaylistsController.cs:76 | HttpPost |
|  | Jellyfin.Api | POST | /Playlists/{playlistId} | Jellyfin.Api/Controllers/PlaylistsController.cs::UpdatePlaylist | Jellyfin.Api/Controllers/PlaylistsController.cs:117 | {playlistId} |
|  | Jellyfin.Api | GET | /Playlists/{playlistId} | Jellyfin.Api/Controllers/PlaylistsController.cs::GetPlaylist | Jellyfin.Api/Controllers/PlaylistsController.cs:163 | {playlistId} |
|  | Jellyfin.Api | GET | /Playlists/{playlistId}/Users | Jellyfin.Api/Controllers/PlaylistsController.cs::GetPlaylistUsers | Jellyfin.Api/Controllers/PlaylistsController.cs:195 | {playlistId}/Users |
|  | Jellyfin.Api | GET | /Playlists/{playlistId}/Users/{userId} | Jellyfin.Api/Controllers/PlaylistsController.cs::GetPlaylistUser | Jellyfin.Api/Controllers/PlaylistsController.cs:226 | {playlistId}/Users/{userId} |
|  | Jellyfin.Api | POST | /Playlists/{playlistId}/Users/{userId} | Jellyfin.Api/Controllers/PlaylistsController.cs::UpdatePlaylistUser | Jellyfin.Api/Controllers/PlaylistsController.cs:277 | {playlistId}/Users/{userId} |
|  | Jellyfin.Api | DELETE | /Playlists/{playlistId}/Users/{userId} | Jellyfin.Api/Controllers/PlaylistsController.cs::RemoveUserFromPlaylist | Jellyfin.Api/Controllers/PlaylistsController.cs:323 | {playlistId}/Users/{userId} |
|  | Jellyfin.Api | POST | /Playlists/{playlistId}/Items | Jellyfin.Api/Controllers/PlaylistsController.cs::AddItemToPlaylist | Jellyfin.Api/Controllers/PlaylistsController.cs:369 | {playlistId}/Items |
|  | Jellyfin.Api | POST | /Playlists/{playlistId}/Items/{itemId}/Move/{newIndex} | Jellyfin.Api/Controllers/PlaylistsController.cs::MoveItem | Jellyfin.Api/Controllers/PlaylistsController.cs:408 | {playlistId}/Items/{itemId}/Move/{newIndex} |
|  | Jellyfin.Api | DELETE | /Playlists/{playlistId}/Items | Jellyfin.Api/Controllers/PlaylistsController.cs::RemoveItemFromPlaylist | Jellyfin.Api/Controllers/PlaylistsController.cs:446 | {playlistId}/Items |
|  | Jellyfin.Api | GET | /Playlists/{playlistId}/Items | Jellyfin.Api/Controllers/PlaylistsController.cs::GetPlaylistItems | Jellyfin.Api/Controllers/PlaylistsController.cs:509 | {playlistId}/Items |
|  | Jellyfin.Api | POST | /UserPlayedItems/{itemId} | Jellyfin.Api/Controllers/PlaystateController.cs::MarkPlayedItem | Jellyfin.Api/Controllers/PlaystateController.cs:72 | UserPlayedItems/{itemId} |
|  | Jellyfin.Api | POST | /Users/{userId}/PlayedItems/{itemId} | Jellyfin.Api/Controllers/PlaystateController.cs::MarkPlayedItemLegacy | Jellyfin.Api/Controllers/PlaystateController.cs:120 | Users/{userId}/PlayedItems/{itemId} |
|  | Jellyfin.Api | DELETE | /UserPlayedItems/{itemId} | Jellyfin.Api/Controllers/PlaystateController.cs::MarkUnplayedItem | Jellyfin.Api/Controllers/PlaystateController.cs:139 | UserPlayedItems/{itemId} |
|  | Jellyfin.Api | DELETE | /Users/{userId}/PlayedItems/{itemId} | Jellyfin.Api/Controllers/PlaystateController.cs::MarkUnplayedItemLegacy | Jellyfin.Api/Controllers/PlaystateController.cs:185 | Users/{userId}/PlayedItems/{itemId} |
|  | Jellyfin.Api | POST | /Sessions/Playing | Jellyfin.Api/Controllers/PlaystateController.cs::ReportPlaybackStart | Jellyfin.Api/Controllers/PlaystateController.cs:201 | Sessions/Playing |
|  | Jellyfin.Api | POST | /Sessions/Playing/Progress | Jellyfin.Api/Controllers/PlaystateController.cs::ReportPlaybackProgress | Jellyfin.Api/Controllers/PlaystateController.cs:217 | Sessions/Playing/Progress |
|  | Jellyfin.Api | POST | /Sessions/Playing/Ping | Jellyfin.Api/Controllers/PlaystateController.cs::PingPlaybackSession | Jellyfin.Api/Controllers/PlaystateController.cs:233 | Sessions/Playing/Ping |
|  | Jellyfin.Api | POST | /Sessions/Playing/Stopped | Jellyfin.Api/Controllers/PlaystateController.cs::ReportPlaybackStopped | Jellyfin.Api/Controllers/PlaystateController.cs:247 | Sessions/Playing/Stopped |
|  | Jellyfin.Api | POST | /PlayingItems/{itemId} | Jellyfin.Api/Controllers/PlaystateController.cs::OnPlaybackStart | Jellyfin.Api/Controllers/PlaystateController.cs:275 | PlayingItems/{itemId} |
|  | Jellyfin.Api | POST | /Users/{userId}/PlayingItems/{itemId} | Jellyfin.Api/Controllers/PlaystateController.cs::OnPlaybackStartLegacy | Jellyfin.Api/Controllers/PlaystateController.cs:321 | Users/{userId}/PlayingItems/{itemId} |
|  | Jellyfin.Api | POST | /PlayingItems/{itemId}/Progress | Jellyfin.Api/Controllers/PlaystateController.cs::OnPlaybackProgress | Jellyfin.Api/Controllers/PlaystateController.cs:355 | PlayingItems/{itemId}/Progress |
|  | Jellyfin.Api | POST | /Users/{userId}/PlayingItems/{itemId}/Progress | Jellyfin.Api/Controllers/PlaystateController.cs::OnPlaybackProgressLegacy | Jellyfin.Api/Controllers/PlaystateController.cs:413 | Users/{userId}/PlayingItems/{itemId}/Progress |
|  | Jellyfin.Api | DELETE | /PlayingItems/{itemId} | Jellyfin.Api/Controllers/PlaystateController.cs::OnPlaybackStopped | Jellyfin.Api/Controllers/PlaystateController.cs:445 | PlayingItems/{itemId} |
|  | Jellyfin.Api | DELETE | /Users/{userId}/PlayingItems/{itemId} | Jellyfin.Api/Controllers/PlaystateController.cs::OnPlaybackStoppedLegacy | Jellyfin.Api/Controllers/PlaystateController.cs:490 | Users/{userId}/PlayingItems/{itemId} |
|  | Jellyfin.Api | GET | /Plugins | Jellyfin.Api/Controllers/PluginsController.cs::GetPlugins | Jellyfin.Api/Controllers/PluginsController.cs:52 | HttpGet |
|  | Jellyfin.Api | POST | /Plugins/{pluginId}/{version}/Enable | Jellyfin.Api/Controllers/PluginsController.cs::EnablePlugin | Jellyfin.Api/Controllers/PluginsController.cs:69 | {pluginId}/{version}/Enable |
|  | Jellyfin.Api | POST | /Plugins/{pluginId}/{version}/Disable | Jellyfin.Api/Controllers/PluginsController.cs::DisablePlugin | Jellyfin.Api/Controllers/PluginsController.cs:92 | {pluginId}/{version}/Disable |
|  | Jellyfin.Api | DELETE | /Plugins/{pluginId}/{version} | Jellyfin.Api/Controllers/PluginsController.cs::UninstallPluginByVersion | Jellyfin.Api/Controllers/PluginsController.cs:115 | {pluginId}/{version} |
|  | Jellyfin.Api | DELETE | /Plugins/{pluginId} | Jellyfin.Api/Controllers/PluginsController.cs::UninstallPlugin | Jellyfin.Api/Controllers/PluginsController.cs:137 | {pluginId} |
|  | Jellyfin.Api | GET | /Plugins/{pluginId}/Configuration | Jellyfin.Api/Controllers/PluginsController.cs::GetPluginConfiguration | Jellyfin.Api/Controllers/PluginsController.cs:164 | {pluginId}/Configuration |
|  | Jellyfin.Api | POST | /Plugins/{pluginId}/Configuration | Jellyfin.Api/Controllers/PluginsController.cs::UpdatePluginConfiguration | Jellyfin.Api/Controllers/PluginsController.cs:188 | {pluginId}/Configuration |
|  | Jellyfin.Api | GET | /Plugins/{pluginId}/{version}/Image | Jellyfin.Api/Controllers/PluginsController.cs::GetPluginImage | Jellyfin.Api/Controllers/PluginsController.cs:217 | {pluginId}/{version}/Image |
|  | Jellyfin.Api | POST | /Plugins/{pluginId}/Manifest | Jellyfin.Api/Controllers/PluginsController.cs::GetPluginManifest | Jellyfin.Api/Controllers/PluginsController.cs:268 | {pluginId}/Manifest |
|  | Jellyfin.Api | GET | /QuickConnect/Enabled | Jellyfin.Api/Controllers/QuickConnectController.cs::GetQuickConnectEnabled | Jellyfin.Api/Controllers/QuickConnectController.cs:41 | Enabled |
|  | Jellyfin.Api | POST | /QuickConnect/Initiate | Jellyfin.Api/Controllers/QuickConnectController.cs::InitiateQuickConnect | Jellyfin.Api/Controllers/QuickConnectController.cs:54 | Initiate |
|  | Jellyfin.Api | GET | /QuickConnect/Connect | Jellyfin.Api/Controllers/QuickConnectController.cs::GetQuickConnectState | Jellyfin.Api/Controllers/QuickConnectController.cs:77 | Connect |
|  | Jellyfin.Api | POST | /QuickConnect/Authorize | Jellyfin.Api/Controllers/QuickConnectController.cs::AuthorizeQuickConnect | Jellyfin.Api/Controllers/QuickConnectController.cs:104 | Authorize |
|  | Jellyfin.Api | GET | /Items/{itemId}/RemoteImages | Jellyfin.Api/Controllers/RemoteImageController.cs::GetRemoteImages | Jellyfin.Api/Controllers/RemoteImageController.cs:62 | Items/{itemId}/RemoteImages |
|  | Jellyfin.Api | GET | /Items/{itemId}/RemoteImages/Providers | Jellyfin.Api/Controllers/RemoteImageController.cs::GetRemoteImageProviders | Jellyfin.Api/Controllers/RemoteImageController.cs:127 | Items/{itemId}/RemoteImages/Providers |
|  | Jellyfin.Api | POST | /Items/{itemId}/RemoteImages/Download | Jellyfin.Api/Controllers/RemoteImageController.cs::DownloadRemoteImage | Jellyfin.Api/Controllers/RemoteImageController.cs:151 | Items/{itemId}/RemoteImages/Download |
|  | Jellyfin.Api | GET | /ScheduledTasks | Jellyfin.Api/Controllers/ScheduledTasksController.cs::GetTasks | Jellyfin.Api/Controllers/ScheduledTasksController.cs:38 | HttpGet |
|  | Jellyfin.Api | GET | /ScheduledTasks/{taskId} | Jellyfin.Api/Controllers/ScheduledTasksController.cs::GetTask | Jellyfin.Api/Controllers/ScheduledTasksController.cs:72 | {taskId} |
|  | Jellyfin.Api | POST | /ScheduledTasks/Running/{taskId} | Jellyfin.Api/Controllers/ScheduledTasksController.cs::StartTask | Jellyfin.Api/Controllers/ScheduledTasksController.cs:95 | Running/{taskId} |
|  | Jellyfin.Api | DELETE | /ScheduledTasks/Running/{taskId} | Jellyfin.Api/Controllers/ScheduledTasksController.cs::StopTask | Jellyfin.Api/Controllers/ScheduledTasksController.cs:119 | Running/{taskId} |
|  | Jellyfin.Api | POST | /ScheduledTasks/{taskId}/Triggers | Jellyfin.Api/Controllers/ScheduledTasksController.cs::UpdateTask | Jellyfin.Api/Controllers/ScheduledTasksController.cs:144 | {taskId}/Triggers |
|  | Jellyfin.Api | GET | /Search/Hints | Jellyfin.Api/Controllers/SearchController.cs::GetSearchHints | Jellyfin.Api/Controllers/SearchController.cs:80 | HttpGet |
|  | Jellyfin.Api | GET | /Sessions | Jellyfin.Api/Controllers/SessionController.cs::GetSessions | Jellyfin.Api/Controllers/SessionController.cs:52 | Sessions |
|  | Jellyfin.Api | POST | /Sessions/{sessionId}/Viewing | Jellyfin.Api/Controllers/SessionController.cs::DisplayContent | Jellyfin.Api/Controllers/SessionController.cs:80 | Sessions/{sessionId}/Viewing |
|  | Jellyfin.Api | POST | /Sessions/{sessionId}/Playing | Jellyfin.Api/Controllers/SessionController.cs::Play | Jellyfin.Api/Controllers/SessionController.cs:119 | Sessions/{sessionId}/Playing |
|  | Jellyfin.Api | POST | /Sessions/{sessionId}/Playing/{command} | Jellyfin.Api/Controllers/SessionController.cs::SendPlaystateCommand | Jellyfin.Api/Controllers/SessionController.cs:162 | Sessions/{sessionId}/Playing/{command} |
|  | Jellyfin.Api | POST | /Sessions/{sessionId}/System/{command} | Jellyfin.Api/Controllers/SessionController.cs::SendSystemCommand | Jellyfin.Api/Controllers/SessionController.cs:193 | Sessions/{sessionId}/System/{command} |
|  | Jellyfin.Api | POST | /Sessions/{sessionId}/Command/{command} | Jellyfin.Api/Controllers/SessionController.cs::SendGeneralCommand | Jellyfin.Api/Controllers/SessionController.cs:219 | Sessions/{sessionId}/Command/{command} |
|  | Jellyfin.Api | POST | /Sessions/{sessionId}/Command | Jellyfin.Api/Controllers/SessionController.cs::SendFullGeneralCommand | Jellyfin.Api/Controllers/SessionController.cs:247 | Sessions/{sessionId}/Command |
|  | Jellyfin.Api | POST | /Sessions/{sessionId}/Message | Jellyfin.Api/Controllers/SessionController.cs::SendMessageCommand | Jellyfin.Api/Controllers/SessionController.cs:277 | Sessions/{sessionId}/Message |
|  | Jellyfin.Api | POST | /Sessions/{sessionId}/User/{userId} | Jellyfin.Api/Controllers/SessionController.cs::AddUserToSession | Jellyfin.Api/Controllers/SessionController.cs:306 | Sessions/{sessionId}/User/{userId} |
|  | Jellyfin.Api | DELETE | /Sessions/{sessionId}/User/{userId} | Jellyfin.Api/Controllers/SessionController.cs::RemoveUserFromSession | Jellyfin.Api/Controllers/SessionController.cs:327 | Sessions/{sessionId}/User/{userId} |
|  | Jellyfin.Api | POST | /Sessions/Capabilities | Jellyfin.Api/Controllers/SessionController.cs::PostCapabilities | Jellyfin.Api/Controllers/SessionController.cs:351 | Sessions/Capabilities |
|  | Jellyfin.Api | POST | /Sessions/Capabilities/Full | Jellyfin.Api/Controllers/SessionController.cs::PostFullCapabilities | Jellyfin.Api/Controllers/SessionController.cs:384 | Sessions/Capabilities/Full |
|  | Jellyfin.Api | POST | /Sessions/Viewing | Jellyfin.Api/Controllers/SessionController.cs::ReportViewing | Jellyfin.Api/Controllers/SessionController.cs:409 | Sessions/Viewing |
|  | Jellyfin.Api | POST | /Sessions/Logout | Jellyfin.Api/Controllers/SessionController.cs::ReportSessionEnded | Jellyfin.Api/Controllers/SessionController.cs:427 | Sessions/Logout |
|  | Jellyfin.Api | GET | /Auth/Providers | Jellyfin.Api/Controllers/SessionController.cs::GetAuthProviders | Jellyfin.Api/Controllers/SessionController.cs:441 | Auth/Providers |
|  | Jellyfin.Api | GET | /Auth/PasswordResetProviders | Jellyfin.Api/Controllers/SessionController.cs::GetPasswordResetProviders | Jellyfin.Api/Controllers/SessionController.cs:455 | Auth/PasswordResetProviders |
|  | Jellyfin.Api | POST | /Startup/Complete | Jellyfin.Api/Controllers/StartupController.cs::CompleteWizard | Jellyfin.Api/Controllers/StartupController.cs:40 | Complete |
|  | Jellyfin.Api | GET | /Startup/Configuration | Jellyfin.Api/Controllers/StartupController.cs::GetStartupConfiguration | Jellyfin.Api/Controllers/StartupController.cs:54 | Configuration |
|  | Jellyfin.Api | POST | /Startup/Configuration | Jellyfin.Api/Controllers/StartupController.cs::UpdateInitialConfiguration | Jellyfin.Api/Controllers/StartupController.cs:74 | Configuration |
|  | Jellyfin.Api | POST | /Startup/RemoteAccess | Jellyfin.Api/Controllers/StartupController.cs::SetRemoteAccess | Jellyfin.Api/Controllers/StartupController.cs:93 | RemoteAccess |
|  | Jellyfin.Api | GET | /Startup/User | Jellyfin.Api/Controllers/StartupController.cs::GetFirstUser | Jellyfin.Api/Controllers/StartupController.cs:109 | User |
|  | Jellyfin.Api | GET | /Startup/FirstUser | Jellyfin.Api/Controllers/StartupController.cs::GetFirstUser | Jellyfin.Api/Controllers/StartupController.cs:110 | FirstUser |
|  | Jellyfin.Api | POST | /Startup/User | Jellyfin.Api/Controllers/StartupController.cs::UpdateStartupUser | Jellyfin.Api/Controllers/StartupController.cs:133 | User |
|  | Jellyfin.Api | GET | /Studios | Jellyfin.Api/Controllers/StudiosController.cs::GetStudios | Jellyfin.Api/Controllers/StudiosController.cs:70 | HttpGet |
|  | Jellyfin.Api | GET | /Studios/{name} | Jellyfin.Api/Controllers/StudiosController.cs::GetStudio | Jellyfin.Api/Controllers/StudiosController.cs:145 | {name} |
|  | Jellyfin.Api | DELETE | /Videos/{itemId}/Subtitles/{index} | Jellyfin.Api/Controllers/SubtitleController.cs::DeleteSubtitle | Jellyfin.Api/Controllers/SubtitleController.cs:97 | Videos/{itemId}/Subtitles/{index} |
|  | Jellyfin.Api | GET | /Items/{itemId}/RemoteSearch/Subtitles/{language} | Jellyfin.Api/Controllers/SubtitleController.cs::SearchRemoteSubtitles | Jellyfin.Api/Controllers/SubtitleController.cs:124 | Items/{itemId}/RemoteSearch/Subtitles/{language} |
|  | Jellyfin.Api | POST | /Items/{itemId}/RemoteSearch/Subtitles/{subtitleId} | Jellyfin.Api/Controllers/SubtitleController.cs::DownloadRemoteSubtitles | Jellyfin.Api/Controllers/SubtitleController.cs:150 | Items/{itemId}/RemoteSearch/Subtitles/{subtitleId} |
|  | Jellyfin.Api | GET | /Providers/Subtitles/Subtitles/{subtitleId} | Jellyfin.Api/Controllers/SubtitleController.cs::GetRemoteSubtitles | Jellyfin.Api/Controllers/SubtitleController.cs:185 | Providers/Subtitles/Subtitles/{subtitleId} |
|  | Jellyfin.Api | GET | /Videos/{routeItemId}/{routeMediaSourceId}/Subtitles/{routeIndex}/Stream.{routeFormat} | Jellyfin.Api/Controllers/SubtitleController.cs::GetSubtitle | Jellyfin.Api/Controllers/SubtitleController.cs:215 | Videos/{routeItemId}/{routeMediaSourceId}/Subtitles/{routeIndex}/Stream.{routeFormat} |
|  | Jellyfin.Api | GET | /Videos/{routeItemId}/{routeMediaSourceId}/Subtitles/{routeIndex}/{routeStartPositionTicks}/Stream.{routeFormat} | Jellyfin.Api/Controllers/SubtitleController.cs::GetSubtitleWithTicks | Jellyfin.Api/Controllers/SubtitleController.cs:303 | Subtitles/{routeIndex}/{routeStartPositionTicks}/Stream.{routeFormat} |
|  | Jellyfin.Api | GET | /Videos/{itemId}/{mediaSourceId}/Subtitles/{index}/subtitles.m3u8 | Jellyfin.Api/Controllers/SubtitleController.cs::GetSubtitlePlaylist | Jellyfin.Api/Controllers/SubtitleController.cs:349 | Videos/{itemId}/{mediaSourceId}/Subtitles/{index}/subtitles.m3u8 |
|  | Jellyfin.Api | POST | /Videos/{itemId}/Subtitles | Jellyfin.Api/Controllers/SubtitleController.cs::UploadSubtitle | Jellyfin.Api/Controllers/SubtitleController.cs:459 | Videos/{itemId}/Subtitles |
|  | Jellyfin.Api | GET | /FallbackFont/Fonts | Jellyfin.Api/Controllers/SubtitleController.cs::GetFallbackFontList | Jellyfin.Api/Controllers/SubtitleController.cs:576 | FallbackFont/Fonts |
|  | Jellyfin.Api | GET | /FallbackFont/Fonts/{name} | Jellyfin.Api/Controllers/SubtitleController.cs::GetFallbackFont | Jellyfin.Api/Controllers/SubtitleController.cs:627 | FallbackFont/Fonts/{name} |
|  | Jellyfin.Api | GET | /Items/Suggestions | Jellyfin.Api/Controllers/SuggestionsController.cs::GetSuggestions | Jellyfin.Api/Controllers/SuggestionsController.cs:60 | Items/Suggestions |
|  | Jellyfin.Api | GET | /Users/{userId}/Suggestions | Jellyfin.Api/Controllers/SuggestionsController.cs::GetSuggestionsLegacy | Jellyfin.Api/Controllers/SuggestionsController.cs:114 | Users/{userId}/Suggestions |
|  | Jellyfin.Api | POST | /SyncPlay/New | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlayCreateGroup | Jellyfin.Api/Controllers/SyncPlayController.cs:54 | New |
|  | Jellyfin.Api | POST | /SyncPlay/Join | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlayJoinGroup | Jellyfin.Api/Controllers/SyncPlayController.cs:71 | Join |
|  | Jellyfin.Api | POST | /SyncPlay/Leave | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlayLeaveGroup | Jellyfin.Api/Controllers/SyncPlayController.cs:88 | Leave |
|  | Jellyfin.Api | GET | /SyncPlay/List | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlayGetGroups | Jellyfin.Api/Controllers/SyncPlayController.cs:104 | List |
|  | Jellyfin.Api | GET | /SyncPlay/{id} | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlayGetGroup | Jellyfin.Api/Controllers/SyncPlayController.cs:120 | {id:guid} |
|  | Jellyfin.Api | POST | /SyncPlay/SetNewQueue | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlaySetNewQueue | Jellyfin.Api/Controllers/SyncPlayController.cs:137 | SetNewQueue |
|  | Jellyfin.Api | POST | /SyncPlay/SetPlaylistItem | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlaySetPlaylistItem | Jellyfin.Api/Controllers/SyncPlayController.cs:158 | SetPlaylistItem |
|  | Jellyfin.Api | POST | /SyncPlay/RemoveFromPlaylist | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlayRemoveFromPlaylist | Jellyfin.Api/Controllers/SyncPlayController.cs:176 | RemoveFromPlaylist |
|  | Jellyfin.Api | POST | /SyncPlay/MovePlaylistItem | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlayMovePlaylistItem | Jellyfin.Api/Controllers/SyncPlayController.cs:194 | MovePlaylistItem |
|  | Jellyfin.Api | POST | /SyncPlay/Queue | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlayQueue | Jellyfin.Api/Controllers/SyncPlayController.cs:212 | Queue |
|  | Jellyfin.Api | POST | /SyncPlay/Unpause | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlayUnpause | Jellyfin.Api/Controllers/SyncPlayController.cs:229 | Unpause |
|  | Jellyfin.Api | POST | /SyncPlay/Pause | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlayPause | Jellyfin.Api/Controllers/SyncPlayController.cs:245 | Pause |
|  | Jellyfin.Api | POST | /SyncPlay/Stop | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlayStop | Jellyfin.Api/Controllers/SyncPlayController.cs:261 | Stop |
|  | Jellyfin.Api | POST | /SyncPlay/Seek | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlaySeek | Jellyfin.Api/Controllers/SyncPlayController.cs:278 | Seek |
|  | Jellyfin.Api | POST | /SyncPlay/Buffering | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlayBuffering | Jellyfin.Api/Controllers/SyncPlayController.cs:296 | Buffering |
|  | Jellyfin.Api | POST | /SyncPlay/Ready | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlayReady | Jellyfin.Api/Controllers/SyncPlayController.cs:318 | Ready |
|  | Jellyfin.Api | POST | /SyncPlay/SetIgnoreWait | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlaySetIgnoreWait | Jellyfin.Api/Controllers/SyncPlayController.cs:340 | SetIgnoreWait |
|  | Jellyfin.Api | POST | /SyncPlay/NextItem | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlayNextItem | Jellyfin.Api/Controllers/SyncPlayController.cs:358 | NextItem |
|  | Jellyfin.Api | POST | /SyncPlay/PreviousItem | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlayPreviousItem | Jellyfin.Api/Controllers/SyncPlayController.cs:376 | PreviousItem |
|  | Jellyfin.Api | POST | /SyncPlay/SetRepeatMode | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlaySetRepeatMode | Jellyfin.Api/Controllers/SyncPlayController.cs:394 | SetRepeatMode |
|  | Jellyfin.Api | POST | /SyncPlay/SetShuffleMode | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlaySetShuffleMode | Jellyfin.Api/Controllers/SyncPlayController.cs:412 | SetShuffleMode |
|  | Jellyfin.Api | POST | /SyncPlay/Ping | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlayPing | Jellyfin.Api/Controllers/SyncPlayController.cs:430 | Ping |
|  | Jellyfin.Api | GET | /System/Info | Jellyfin.Api/Controllers/SystemController.cs::GetSystemInfo | Jellyfin.Api/Controllers/SystemController.cs:67 | Info |
|  | Jellyfin.Api | GET | /System/Info/Storage | Jellyfin.Api/Controllers/SystemController.cs::GetSystemStorage | Jellyfin.Api/Controllers/SystemController.cs:80 | Info/Storage |
|  | Jellyfin.Api | GET | /System/Info/Public | Jellyfin.Api/Controllers/SystemController.cs::GetPublicSystemInfo | Jellyfin.Api/Controllers/SystemController.cs:92 | Info/Public |
|  | Jellyfin.Api | GET | /System/Ping | Jellyfin.Api/Controllers/SystemController.cs::PingSystem | Jellyfin.Api/Controllers/SystemController.cs:102 | Ping |
|  | Jellyfin.Api | POST | /System/Ping | Jellyfin.Api/Controllers/SystemController.cs::PingSystem | Jellyfin.Api/Controllers/SystemController.cs:103 | Ping |
|  | Jellyfin.Api | POST | /System/Restart | Jellyfin.Api/Controllers/SystemController.cs::RestartApplication | Jellyfin.Api/Controllers/SystemController.cs:114 | Restart |
|  | Jellyfin.Api | POST | /System/Shutdown | Jellyfin.Api/Controllers/SystemController.cs::ShutdownApplication | Jellyfin.Api/Controllers/SystemController.cs:130 | Shutdown |
|  | Jellyfin.Api | GET | /System/Logs | Jellyfin.Api/Controllers/SystemController.cs::GetServerLogs | Jellyfin.Api/Controllers/SystemController.cs:146 | Logs |
|  | Jellyfin.Api | GET | /System/Endpoint | Jellyfin.Api/Controllers/SystemController.cs::GetEndpointInfo | Jellyfin.Api/Controllers/SystemController.cs:185 | Endpoint |
|  | Jellyfin.Api | GET | /System/Logs/Log | Jellyfin.Api/Controllers/SystemController.cs::GetLogFile | Jellyfin.Api/Controllers/SystemController.cs:206 | Logs/Log |
|  | Jellyfin.Api | GET | /GetUtcTime | Jellyfin.Api/Controllers/TimeSyncController.cs::GetUtcTime | Jellyfin.Api/Controllers/TimeSyncController.cs:20 | GetUtcTime |
|  | Jellyfin.Api | GET | /Trailers | Jellyfin.Api/Controllers/TrailersController.cs::GetTrailers | Jellyfin.Api/Controllers/TrailersController.cs:123 | HttpGet |
|  | Jellyfin.Api | GET | /Videos/{itemId}/Trickplay/{width}/tiles.m3u8 | Jellyfin.Api/Controllers/TrickplayController.cs::GetTrickplayHlsPlaylist | Jellyfin.Api/Controllers/TrickplayController.cs:50 | Videos/{itemId}/Trickplay/{width}/tiles.m3u8 |
|  | Jellyfin.Api | GET | /Videos/{itemId}/Trickplay/{width}/{index}.jpg | Jellyfin.Api/Controllers/TrickplayController.cs::GetTrickplayTileImage | Jellyfin.Api/Controllers/TrickplayController.cs:79 | Videos/{itemId}/Trickplay/{width}/{index}.jpg |
|  | Jellyfin.Api | GET | /Shows/NextUp | Jellyfin.Api/Controllers/TvShowsController.cs::GetNextUp | Jellyfin.Api/Controllers/TvShowsController.cs:75 | NextUp |
|  | Jellyfin.Api | GET | /Shows/Upcoming | Jellyfin.Api/Controllers/TvShowsController.cs::GetUpcomingEpisodes | Jellyfin.Api/Controllers/TvShowsController.cs:138 | Upcoming |
|  | Jellyfin.Api | GET | /Shows/{seriesId}/Episodes | Jellyfin.Api/Controllers/TvShowsController.cs::GetEpisodes | Jellyfin.Api/Controllers/TvShowsController.cs:202 | {seriesId}/Episodes |
|  | Jellyfin.Api | GET | /Shows/{seriesId}/Seasons | Jellyfin.Api/Controllers/TvShowsController.cs::GetSeasons | Jellyfin.Api/Controllers/TvShowsController.cs:332 | {seriesId}/Seasons |
|  | Jellyfin.Api | GET | /Audio/{itemId}/universal | Jellyfin.Api/Controllers/UniversalAudioController.cs::GetUniversalAudioStream | Jellyfin.Api/Controllers/UniversalAudioController.cs:92 | Audio/{itemId}/universal |
|  | Jellyfin.Api | HEAD | /Audio/{itemId}/universal | Jellyfin.Api/Controllers/UniversalAudioController.cs::GetUniversalAudioStream | Jellyfin.Api/Controllers/UniversalAudioController.cs:93 | Audio/{itemId}/universal |
|  | Jellyfin.Api | GET | /Users | Jellyfin.Api/Controllers/UserController.cs::GetUsers | Jellyfin.Api/Controllers/UserController.cs:91 | HttpGet |
|  | Jellyfin.Api | GET | /Users/Public | Jellyfin.Api/Controllers/UserController.cs::GetPublicUsers | Jellyfin.Api/Controllers/UserController.cs:107 | Public |
|  | Jellyfin.Api | GET | /Users/{userId} | Jellyfin.Api/Controllers/UserController.cs::GetUserById | Jellyfin.Api/Controllers/UserController.cs:127 | {userId} |
|  | Jellyfin.Api | DELETE | /Users/{userId} | Jellyfin.Api/Controllers/UserController.cs::DeleteUser | Jellyfin.Api/Controllers/UserController.cs:151 | {userId} |
|  | Jellyfin.Api | POST | /Users/{userId}/Authenticate | Jellyfin.Api/Controllers/UserController.cs::AuthenticateUser | Jellyfin.Api/Controllers/UserController.cs:178 | {userId}/Authenticate |
|  | Jellyfin.Api | POST | /Users/AuthenticateByName | Jellyfin.Api/Controllers/UserController.cs::AuthenticateUserByName | Jellyfin.Api/Controllers/UserController.cs:209 | AuthenticateByName |
|  | Jellyfin.Api | POST | /Users/AuthenticateWithQuickConnect | Jellyfin.Api/Controllers/UserController.cs::AuthenticateWithQuickConnect | Jellyfin.Api/Controllers/UserController.cs:245 | AuthenticateWithQuickConnect |
|  | Jellyfin.Api | POST | /Users/Password | Jellyfin.Api/Controllers/UserController.cs::UpdateUserPassword | Jellyfin.Api/Controllers/UserController.cs:270 | Password |
|  | Jellyfin.Api | POST | /Users/{userId}/Password | Jellyfin.Api/Controllers/UserController.cs::UpdateUserPasswordLegacy | Jellyfin.Api/Controllers/UserController.cs:330 | {userId}/Password |
|  | Jellyfin.Api | POST | /Users | Jellyfin.Api/Controllers/UserController.cs::UpdateUser | Jellyfin.Api/Controllers/UserController.cs:351 | HttpPost |
|  | Jellyfin.Api | POST | /Users/{userId} | Jellyfin.Api/Controllers/UserController.cs::UpdateUserLegacy | Jellyfin.Api/Controllers/UserController.cs:391 | {userId} |
|  | Jellyfin.Api | POST | /Users/{userId}/Policy | Jellyfin.Api/Controllers/UserController.cs::UpdateUserPolicy | Jellyfin.Api/Controllers/UserController.cs:412 | {userId}/Policy |
|  | Jellyfin.Api | POST | /Users/Configuration | Jellyfin.Api/Controllers/UserController.cs::UpdateUserConfiguration | Jellyfin.Api/Controllers/UserController.cs:467 | Configuration |
|  | Jellyfin.Api | POST | /Users/{userId}/Configuration | Jellyfin.Api/Controllers/UserController.cs::UpdateUserConfigurationLegacy | Jellyfin.Api/Controllers/UserController.cs:500 | {userId}/Configuration |
|  | Jellyfin.Api | POST | /Users/New | Jellyfin.Api/Controllers/UserController.cs::CreateUserByName | Jellyfin.Api/Controllers/UserController.cs:517 | New |
|  | Jellyfin.Api | POST | /Users/ForgotPassword | Jellyfin.Api/Controllers/UserController.cs::ForgotPassword | Jellyfin.Api/Controllers/UserController.cs:541 | ForgotPassword |
|  | Jellyfin.Api | POST | /Users/ForgotPassword/Pin | Jellyfin.Api/Controllers/UserController.cs::ForgotPasswordPin | Jellyfin.Api/Controllers/UserController.cs:566 | ForgotPassword/Pin |
|  | Jellyfin.Api | GET | /Users/Me | Jellyfin.Api/Controllers/UserController.cs::GetCurrentUser | Jellyfin.Api/Controllers/UserController.cs:581 | Me |
|  | Jellyfin.Api | GET | /Items/{itemId} | Jellyfin.Api/Controllers/UserLibraryController.cs::GetItem | Jellyfin.Api/Controllers/UserLibraryController.cs:82 | Items/{itemId} |
|  | Jellyfin.Api | GET | /Users/{userId}/Items/{itemId} | Jellyfin.Api/Controllers/UserLibraryController.cs::GetItemLegacy | Jellyfin.Api/Controllers/UserLibraryController.cs:117 | Users/{userId}/Items/{itemId} |
|  | Jellyfin.Api | GET | /Items/Root | Jellyfin.Api/Controllers/UserLibraryController.cs::GetRootFolder | Jellyfin.Api/Controllers/UserLibraryController.cs:132 | Items/Root |
|  | Jellyfin.Api | GET | /Users/{userId}/Items/Root | Jellyfin.Api/Controllers/UserLibraryController.cs::GetRootFolderLegacy | Jellyfin.Api/Controllers/UserLibraryController.cs:154 | Users/{userId}/Items/Root |
|  | Jellyfin.Api | GET | /Items/{itemId}/Intros | Jellyfin.Api/Controllers/UserLibraryController.cs::GetIntros | Jellyfin.Api/Controllers/UserLibraryController.cs:169 | Items/{itemId}/Intros |
|  | Jellyfin.Api | GET | /Users/{userId}/Items/{itemId}/Intros | Jellyfin.Api/Controllers/UserLibraryController.cs::GetIntrosLegacy | Jellyfin.Api/Controllers/UserLibraryController.cs:204 | Users/{userId}/Items/{itemId}/Intros |
|  | Jellyfin.Api | POST | /UserFavoriteItems/{itemId} | Jellyfin.Api/Controllers/UserLibraryController.cs::MarkFavoriteItem | Jellyfin.Api/Controllers/UserLibraryController.cs:220 | UserFavoriteItems/{itemId} |
|  | Jellyfin.Api | POST | /Users/{userId}/FavoriteItems/{itemId} | Jellyfin.Api/Controllers/UserLibraryController.cs::MarkFavoriteItemLegacy | Jellyfin.Api/Controllers/UserLibraryController.cs:252 | Users/{userId}/FavoriteItems/{itemId} |
|  | Jellyfin.Api | DELETE | /UserFavoriteItems/{itemId} | Jellyfin.Api/Controllers/UserLibraryController.cs::UnmarkFavoriteItem | Jellyfin.Api/Controllers/UserLibraryController.cs:268 | UserFavoriteItems/{itemId} |
|  | Jellyfin.Api | DELETE | /Users/{userId}/FavoriteItems/{itemId} | Jellyfin.Api/Controllers/UserLibraryController.cs::UnmarkFavoriteItemLegacy | Jellyfin.Api/Controllers/UserLibraryController.cs:300 | Users/{userId}/FavoriteItems/{itemId} |
|  | Jellyfin.Api | DELETE | /UserItems/{itemId}/Rating | Jellyfin.Api/Controllers/UserLibraryController.cs::DeleteUserItemRating | Jellyfin.Api/Controllers/UserLibraryController.cs:316 | UserItems/{itemId}/Rating |
|  | Jellyfin.Api | DELETE | /Users/{userId}/Items/{itemId}/Rating | Jellyfin.Api/Controllers/UserLibraryController.cs::DeleteUserItemRatingLegacy | Jellyfin.Api/Controllers/UserLibraryController.cs:348 | Users/{userId}/Items/{itemId}/Rating |
|  | Jellyfin.Api | POST | /UserItems/{itemId}/Rating | Jellyfin.Api/Controllers/UserLibraryController.cs::UpdateUserItemRating | Jellyfin.Api/Controllers/UserLibraryController.cs:365 | UserItems/{itemId}/Rating |
|  | Jellyfin.Api | POST | /Users/{userId}/Items/{itemId}/Rating | Jellyfin.Api/Controllers/UserLibraryController.cs::UpdateUserItemRatingLegacy | Jellyfin.Api/Controllers/UserLibraryController.cs:399 | Users/{userId}/Items/{itemId}/Rating |
|  | Jellyfin.Api | GET | /Items/{itemId}/LocalTrailers | Jellyfin.Api/Controllers/UserLibraryController.cs::GetLocalTrailers | Jellyfin.Api/Controllers/UserLibraryController.cs:416 | Items/{itemId}/LocalTrailers |
|  | Jellyfin.Api | GET | /Users/{userId}/Items/{itemId}/LocalTrailers | Jellyfin.Api/Controllers/UserLibraryController.cs::GetLocalTrailersLegacy | Jellyfin.Api/Controllers/UserLibraryController.cs:450 | Users/{userId}/Items/{itemId}/LocalTrailers |
|  | Jellyfin.Api | GET | /Items/{itemId}/SpecialFeatures | Jellyfin.Api/Controllers/UserLibraryController.cs::GetSpecialFeatures | Jellyfin.Api/Controllers/UserLibraryController.cs:466 | Items/{itemId}/SpecialFeatures |
|  | Jellyfin.Api | GET | /Users/{userId}/Items/{itemId}/SpecialFeatures | Jellyfin.Api/Controllers/UserLibraryController.cs::GetSpecialFeaturesLegacy | Jellyfin.Api/Controllers/UserLibraryController.cs:502 | Users/{userId}/Items/{itemId}/SpecialFeatures |
|  | Jellyfin.Api | GET | /Items/Latest | Jellyfin.Api/Controllers/UserLibraryController.cs::GetLatestMedia | Jellyfin.Api/Controllers/UserLibraryController.cs:527 | Items/Latest |
|  | Jellyfin.Api | GET | /Users/{userId}/Items/Latest | Jellyfin.Api/Controllers/UserLibraryController.cs::GetLatestMediaLegacy | Jellyfin.Api/Controllers/UserLibraryController.cs:619 | Users/{userId}/Items/Latest |
|  | Jellyfin.Api | GET | /UserViews | Jellyfin.Api/Controllers/UserViewsController.cs::GetUserViews | Jellyfin.Api/Controllers/UserViewsController.cs:65 | UserViews |
|  | Jellyfin.Api | GET | /Users/{userId}/Views | Jellyfin.Api/Controllers/UserViewsController.cs::GetUserViewsLegacy | Jellyfin.Api/Controllers/UserViewsController.cs:107 | Users/{userId}/Views |
|  | Jellyfin.Api | GET | /UserViews/GroupingOptions | Jellyfin.Api/Controllers/UserViewsController.cs::GetGroupingOptions | Jellyfin.Api/Controllers/UserViewsController.cs:128 | UserViews/GroupingOptions |
|  | Jellyfin.Api | GET | /Users/{userId}/GroupingOptions | Jellyfin.Api/Controllers/UserViewsController.cs::GetGroupingOptionsLegacy | Jellyfin.Api/Controllers/UserViewsController.cs:163 | Users/{userId}/GroupingOptions |
|  | Jellyfin.Api | GET | /Videos/{videoId}/{mediaSourceId}/Attachments/{index} | Jellyfin.Api/Controllers/VideoAttachmentsController.cs::GetAttachment | Jellyfin.Api/Controllers/VideoAttachmentsController.cs:50 | {videoId}/{mediaSourceId}/Attachments/{index} |
|  | Jellyfin.Api | GET | /Videos/{itemId}/AdditionalParts | Jellyfin.Api/Controllers/VideosController.cs::GetAdditionalPart | Jellyfin.Api/Controllers/VideosController.cs:94 | {itemId}/AdditionalParts |
|  | Jellyfin.Api | DELETE | /Videos/{itemId}/AlternateSources | Jellyfin.Api/Controllers/VideosController.cs::DeleteAlternateSources | Jellyfin.Api/Controllers/VideosController.cs:139 | {itemId}/AlternateSources |
|  | Jellyfin.Api | POST | /Videos/MergeVersions | Jellyfin.Api/Controllers/VideosController.cs::MergeVersions | Jellyfin.Api/Controllers/VideosController.cs:183 | MergeVersions |
|  | Jellyfin.Api | GET | /Videos/{itemId}/stream | Jellyfin.Api/Controllers/VideosController.cs::GetVideoStream | Jellyfin.Api/Controllers/VideosController.cs:314 | {itemId}/stream |
|  | Jellyfin.Api | HEAD | /Videos/{itemId}/stream | Jellyfin.Api/Controllers/VideosController.cs::GetVideoStream | Jellyfin.Api/Controllers/VideosController.cs:315 | {itemId}/stream |
|  | Jellyfin.Api | GET | /Videos/{itemId}/stream.{container} | Jellyfin.Api/Controllers/VideosController.cs::GetVideoStreamByContainer | Jellyfin.Api/Controllers/VideosController.cs:552 | {itemId}/stream.{container} |
|  | Jellyfin.Api | HEAD | /Videos/{itemId}/stream.{container} | Jellyfin.Api/Controllers/VideosController.cs::GetVideoStreamByContainer | Jellyfin.Api/Controllers/VideosController.cs:553 | {itemId}/stream.{container} |
|  | Jellyfin.Api | GET | /Years | Jellyfin.Api/Controllers/YearsController.cs::GetYears | Jellyfin.Api/Controllers/YearsController.cs:72 | HttpGet |
|  | Jellyfin.Api | GET | /Years/{year} | Jellyfin.Api/Controllers/YearsController.cs::GetYear | Jellyfin.Api/Controllers/YearsController.cs:173 | {year} |
|  | MediaBrowser.Providers | GET | /Tmdb/ClientConfiguration | MediaBrowser.Providers/Plugins/Tmdb/Api/TmdbController.cs::TmdbClientConfiguration | MediaBrowser.Providers/Plugins/Tmdb/Api/TmdbController.cs:35 | ClientConfiguration |
| only when EnableMetrics is on | Jellyfin.Server | GET | /metrics | Jellyfin.Server/Startup.cs::MapMetrics | Jellyfin.Server/Startup.cs:253 | MapMetrics |
|  | Jellyfin.Server | GET | /health | Jellyfin.Server/HealthChecks/DbContextFactoryHealthCheck.cs::CheckHealthAsync | Jellyfin.Server/Startup.cs:256 |  |
| Swashbuckle middleware | Jellyfin.Server | GET | /api-docs/openapi.json | Jellyfin.Server/Extensions/ApiApplicationBuilderExtensions.cs::UseSwagger | Jellyfin.Server/Extensions/ApiApplicationBuilderExtensions.cs:39 | {documentName}/openapi.json |
| Swagger UI middleware | Jellyfin.Server | GET | /api-docs/swagger | Jellyfin.Server/Extensions/ApiApplicationBuilderExtensions.cs::UseSwaggerUI | Jellyfin.Server/Extensions/ApiApplicationBuilderExtensions.cs:50 | api-docs/swagger |
| ReDoc middleware | Jellyfin.Server | GET | /api-docs/redoc | Jellyfin.Server/Extensions/ApiApplicationBuilderExtensions.cs::UseReDoc | Jellyfin.Server/Extensions/ApiApplicationBuilderExtensions.cs:58 | api-docs/redoc |
| static files of the web client, when it is hosted | Jellyfin.Server | GET | /web/* | Jellyfin.Server/Startup.cs::UseStaticFiles | Jellyfin.Server/Startup.cs:217 | /web |
| startup server | Jellyfin.Server | GET | /health | Jellyfin.Server/ServerSetupApp/SetupServer.cs::SetupHealthcheck | Jellyfin.Server/ServerSetupApp/SetupServer.cs:135 |  |
| startup server | Jellyfin.Server | GET | /startup/logger | Jellyfin.Server/ServerSetupApp/SetupServer.cs::RunAsync | Jellyfin.Server/ServerSetupApp/SetupServer.cs:137 |  |
| startup server | Jellyfin.Server | GET | /System/Info/Public | Jellyfin.Server/ServerSetupApp/SetupServer.cs::RunAsync | Jellyfin.Server/ServerSetupApp/SetupServer.cs:160 |  |
| startup server: the startup page on any other path, status 503 | Jellyfin.Server | GET | /* | Jellyfin.Server/ServerSetupApp/SetupServer.cs::RunAsync | Jellyfin.Server/ServerSetupApp/SetupServer.cs:196 | app.Run |
| WebSocket upgrade on any path | Jellyfin.Api | GET | /* | Jellyfin.Api/Middleware/WebSocketHandlerMiddleware.cs::Invoke | Jellyfin.Server/Extensions/ApiApplicationBuilderExtensions.cs:109 | WebSocketHandlerMiddleware |
| controller of the tests | Jellyfin.Server.Integration.Tests | GET | /Encoder/UrlDecode | tests/Jellyfin.Server.Integration.Tests/Controllers/EncoderController.cs::EncoderController | tests/Jellyfin.Server.Integration.Tests/Controllers/EncoderController.cs:19 | UrlDecode |
| controller of the tests | Jellyfin.Server.Integration.Tests | GET | /Encoder/UrlArrayDecode | tests/Jellyfin.Server.Integration.Tests/Controllers/EncoderController.cs::EncoderController | tests/Jellyfin.Server.Integration.Tests/Controllers/EncoderController.cs:39 | UrlArrayDecode |

### page

| module | path | template | rendered_by |
| --- | --- | --- | --- |
| MediaBrowser.Providers | /web/ConfigurationPage?name=AudioDB | MediaBrowser.Providers/Plugins/AudioDb/Configuration/config.html | Jellyfin.Api/Controllers/DashboardController.cs::GetDashboardConfigurationPage |
| MediaBrowser.Providers | /web/ConfigurationPage?name=ListenBrainz Similarity Provider | MediaBrowser.Providers/Plugins/ListenBrainz/Configuration/config.html | Jellyfin.Api/Controllers/DashboardController.cs::GetDashboardConfigurationPage |
| MediaBrowser.Providers | /web/ConfigurationPage?name=MusicBrainz | MediaBrowser.Providers/Plugins/MusicBrainz/Configuration/config.html | Jellyfin.Api/Controllers/DashboardController.cs::GetDashboardConfigurationPage |
| MediaBrowser.Providers | /web/ConfigurationPage?name=OMDb | MediaBrowser.Providers/Plugins/Omdb/Configuration/config.html | Jellyfin.Api/Controllers/DashboardController.cs::GetDashboardConfigurationPage |
| MediaBrowser.Providers | /web/ConfigurationPage?name=Studio Images | MediaBrowser.Providers/Plugins/StudioImages/Configuration/config.html | Jellyfin.Api/Controllers/DashboardController.cs::GetDashboardConfigurationPage |
| MediaBrowser.Providers | /web/ConfigurationPage?name=TMDb | MediaBrowser.Providers/Plugins/Tmdb/Configuration/config.html | Jellyfin.Api/Controllers/DashboardController.cs::GetDashboardConfigurationPage |
| Jellyfin.Server | any path while the server starts | Jellyfin.Server/ServerSetupApp/index.mstemplate.html | Jellyfin.Server/ServerSetupApp/StartupUiRenderer.cs::RenderAsync |
| Jellyfin.Server | /api-docs/swagger |  | Jellyfin.Server/Extensions/ApiApplicationBuilderExtensions.cs:50 |
| Jellyfin.Server | /api-docs/redoc |  | Jellyfin.Server/Extensions/ApiApplicationBuilderExtensions.cs:58 |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| Jellyfin.Server | Jellyfin.Server/Program.cs::Main | Jellyfin.Server/Program.cs:72 | the jellyfin executable; options in StartupOptions; modes MediaServer, MigrateSystem and SeedSystem |
| Emby.Server.Implementations.Fuzz | fuzz/Emby.Server.Implementations.Fuzz/Program.cs::Main | fuzz/Emby.Server.Implementations.Fuzz/Program.cs:17 | started by afl-fuzz with the name of the case |
| Jellyfin.Api.Fuzz | fuzz/Jellyfin.Api.Fuzz/Program.cs::Main | fuzz/Jellyfin.Api.Fuzz/Program.cs:13 | started by afl-fuzz with the name of the case |
| Jellyfin.Database.Providers.Sqlite | src/Jellyfin.Database/Jellyfin.Database.Providers.Sqlite/Migrations/SqliteDesignTimeJellyfinDbFactory.cs::SqliteDesignTimeJellyfinDbFactory | src/Jellyfin.Database/Jellyfin.Database.Providers.Sqlite/Migrations/SqliteDesignTimeJellyfinDbFactory.cs:13 | design-time factory the dotnet ef tool calls |

### scheduled

| module | what | symbol | at | every | runs_in |
| --- | --- | --- | --- | --- | --- |
| Emby.Server.Implementations | RefreshLibrary: scan of the libraries | Emby.Server.Implementations/ScheduledTasks/Tasks/RefreshMediaLibraryTask.cs::ExecuteAsync | Emby.Server.Implementations/ScheduledTasks/Tasks/RefreshMediaLibraryTask.cs:57 | 12 hours |  |
| Emby.Server.Implementations | RefreshChapterImages | Emby.Server.Implementations/ScheduledTasks/Tasks/ChapterImagesTask.cs::ExecuteAsync | Emby.Server.Implementations/ScheduledTasks/Tasks/ChapterImagesTask.cs:83 | daily at 02:00, at most 4 hours |  |
| Emby.Server.Implementations | AudioNormalization | Emby.Server.Implementations/ScheduledTasks/Tasks/AudioNormalizationTask.cs::ExecuteAsync | Emby.Server.Implementations/ScheduledTasks/Tasks/AudioNormalizationTask.cs:80 | 24 hours |  |
| Emby.Server.Implementations | CleanActivityLog | Emby.Server.Implementations/ScheduledTasks/Tasks/CleanActivityLogTask.cs::ExecuteAsync | Emby.Server.Implementations/ScheduledTasks/Tasks/CleanActivityLogTask.cs:59 | no default trigger |  |
| Emby.Server.Implementations | CleanupUserDataTask | Emby.Server.Implementations/ScheduledTasks/Tasks/CleanupUserDataTask.cs::ExecuteAsync | Emby.Server.Implementations/ScheduledTasks/Tasks/CleanupUserDataTask.cs:52 | no default trigger |  |
| Emby.Server.Implementations | DeleteCacheFiles | Emby.Server.Implementations/ScheduledTasks/Tasks/DeleteCacheFileTask.cs::ExecuteAsync | Emby.Server.Implementations/ScheduledTasks/Tasks/DeleteCacheFileTask.cs:81 | 24 hours |  |
| Emby.Server.Implementations | CleanLogFiles | Emby.Server.Implementations/ScheduledTasks/Tasks/DeleteLogFileTask.cs::ExecuteAsync | Emby.Server.Implementations/ScheduledTasks/Tasks/DeleteLogFileTask.cs:71 | 24 hours |  |
| Emby.Server.Implementations | DeleteTranscodeFiles | Emby.Server.Implementations/ScheduledTasks/Tasks/DeleteTranscodeFileTask.cs::ExecuteAsync | Emby.Server.Implementations/ScheduledTasks/Tasks/DeleteTranscodeFileTask.cs:81 | start and 24 hours |  |
| Emby.Server.Implementations | TaskExtractMediaSegments | Emby.Server.Implementations/ScheduledTasks/Tasks/MediaSegmentExtractionTask.cs::ExecuteAsync | Emby.Server.Implementations/ScheduledTasks/Tasks/MediaSegmentExtractionTask.cs:55 | 12 hours |  |
| Emby.Server.Implementations | OptimizeDatabaseTask | Emby.Server.Implementations/ScheduledTasks/Tasks/OptimizeDatabaseTask.cs::ExecuteAsync | Emby.Server.Implementations/ScheduledTasks/Tasks/OptimizeDatabaseTask.cs:74 | 6 hours |  |
| Emby.Server.Implementations | RefreshPeople | Emby.Server.Implementations/ScheduledTasks/Tasks/PeopleValidationTask.cs::ExecuteAsync | Emby.Server.Implementations/ScheduledTasks/Tasks/PeopleValidationTask.cs:99 | 7 days |  |
| Emby.Server.Implementations | PluginUpdates | Emby.Server.Implementations/ScheduledTasks/Tasks/PluginUpdateTask.cs::ExecuteAsync | Emby.Server.Implementations/ScheduledTasks/Tasks/PluginUpdateTask.cs:75 | start and 24 hours |  |
| MediaBrowser.Providers | DownloadLyrics | MediaBrowser.Providers/Lyric/LyricScheduledTask.cs::ExecuteAsync | MediaBrowser.Providers/Lyric/LyricScheduledTask.cs:69 | 24 hours |  |
| MediaBrowser.Providers | DownloadSubtitles | MediaBrowser.Providers/MediaInfo/SubtitleScheduledTask.cs::ExecuteAsync | MediaBrowser.Providers/MediaInfo/SubtitleScheduledTask.cs:65 | 24 hours |  |
| MediaBrowser.Providers | TmdbRefreshUpcomingEpisodes | MediaBrowser.Providers/Plugins/Tmdb/TV/TmdbUpcomingEpisodesTask.cs::ExecuteAsync | MediaBrowser.Providers/Plugins/Tmdb/TV/TmdbUpcomingEpisodesTask.cs:77 | the number of days of MissingEpisodeRefreshIntervalDays |  |
| MediaBrowser.Providers | RefreshTrickplayImages | MediaBrowser.Providers/Trickplay/TrickplayImagesTask.cs::ExecuteAsync | MediaBrowser.Providers/Trickplay/TrickplayImagesTask.cs:73 | daily at 03:00 |  |
| MediaBrowser.Providers | MoveTrickplayImages | MediaBrowser.Providers/Trickplay/TrickplayMoveImagesTask.cs::ExecuteAsync | MediaBrowser.Providers/Trickplay/TrickplayMoveImagesTask.cs:61 | no default trigger |  |
| Jellyfin.LiveTv | RefreshInternetChannels | src/Jellyfin.LiveTv/Channels/RefreshChannelsScheduledTask.cs::ExecuteAsync | src/Jellyfin.LiveTv/Channels/RefreshChannelsScheduledTask.cs:64 | 24 hours |  |
| Jellyfin.LiveTv | RefreshGuide | src/Jellyfin.LiveTv/Guide/RefreshGuideScheduledTask.cs::ExecuteAsync | src/Jellyfin.LiveTv/Guide/RefreshGuideScheduledTask.cs:59 | 24 hours |  |
| Jellyfin.MediaEncoding.Hls | KeyframeExtraction | src/Jellyfin.MediaEncoding.Hls/ScheduledTasks/KeyframeExtractionScheduledTask.cs::ExecuteAsync | src/Jellyfin.MediaEncoding.Hls/ScheduledTasks/KeyframeExtractionScheduledTask.cs:53 | no default trigger |  |
| Emby.Server.Implementations | quiet-period timer of a changed path | Emby.Server.Implementations/IO/FileRefresher.cs::OnTimerCallback | Emby.Server.Implementations/IO/FileRefresher.cs:106 | LibraryMonitorDelay seconds after the last change, 60 by default |  |
| Emby.Server.Implementations | grouped notice of the library changes | Emby.Server.Implementations/EntryPoints/LibraryChangedNotifier.cs::LibraryUpdateTimerCallback | Emby.Server.Implementations/EntryPoints/LibraryChangedNotifier.cs:196 | once, after a delay from the first change |  |
| Emby.Server.Implementations | grouped notice of the user data changes | Emby.Server.Implementations/EntryPoints/UserDataChangeNotifier.cs::UserDataChangeNotifier | Emby.Server.Implementations/EntryPoints/UserDataChangeNotifier.cs:77 | once, after a delay from the first change |  |
| Jellyfin.LiveTv | start of a recording | src/Jellyfin.LiveTv/Timers/TimerManager.cs::TimerCallback | src/Jellyfin.LiveTv/Timers/TimerManager.cs:113 | once, at the start of each recording timer |  |
|  | CodeQL |  | .github/workflows/ci-codeql-analysis.yml:9 | 24 2 * * 4 | Github Actions |
|  | Stale Issue Labeler |  | .github/workflows/issue-stale.yml:5 | 30 1 * * * | Github Actions |
|  | Stale PR Check |  | .github/workflows/pull-request-stale.yaml:5 | 30 */12 * * * | Github Actions |

### event

| module | what | symbol | at | runs_in |
| --- | --- | --- | --- | --- |
| Emby.Server.Implementations | file system watcher of each library folder: created, deleted, renamed, changed | Emby.Server.Implementations/IO/LibraryMonitor.cs::OnWatcherChanged | Emby.Server.Implementations/IO/LibraryMonitor.cs:270 |  |
| Jellyfin.LiveTv | hosted service: recording timers and folders at start | src/Jellyfin.LiveTv/Recordings/RecordingsHost.cs::RecordingsHost | Jellyfin.Server/Startup.cs:153 |  |
| Jellyfin.Networking | hosted service: UDP discovery on port 7359 | src/Jellyfin.Networking/AutoDiscoveryHost.cs::AutoDiscoveryHost | Jellyfin.Server/Startup.cs:154 |  |
| MediaBrowser.XbmcMetadata | hosted service: NFO file written again when user data is saved | MediaBrowser.XbmcMetadata/NfoUserDataSaver.cs::NfoUserDataSaver | Jellyfin.Server/Startup.cs:155 |  |
| Emby.Server.Implementations | hosted service: notice of library changes | Emby.Server.Implementations/EntryPoints/LibraryChangedNotifier.cs::LibraryChangedNotifier | Jellyfin.Server/Startup.cs:156 |  |
| Emby.Server.Implementations | hosted service: notice of user data changes | Emby.Server.Implementations/EntryPoints/UserDataChangeNotifier.cs::UserDataChangeNotifier | Jellyfin.Server/Startup.cs:157 |  |
| Jellyfin.LiveTv | hosted service: notice of recording timers | src/Jellyfin.LiveTv/Recordings/RecordingNotifier.cs::RecordingNotifier | Jellyfin.Server/Startup.cs:158 |  |
| Jellyfin.Server.Implementations | hosted service: sign-out of devices no longer allowed | Jellyfin.Server.Implementations/Users/DeviceAccessHost.cs::DeviceAccessHost | Jellyfin.Server/Startup.cs:159 |  |
| Emby.Server.Implementations | WebSocket listener: session connection and keep-alive | Emby.Server.Implementations/Session/SessionWebSocketListener.cs::ProcessWebSocketConnectedAsync | Jellyfin.Server/CoreAppHost.cs:92 |  |
| Jellyfin.Api | WebSocket listener: activity log subscription | Jellyfin.Api/WebSocketListeners/ActivityLogWebSocketListener.cs::ActivityLogWebSocketListener | Jellyfin.Server/CoreAppHost.cs:93 |  |
| Jellyfin.Api | WebSocket listener: scheduled tasks subscription | Jellyfin.Api/WebSocketListeners/ScheduledTasksWebSocketListener.cs::ScheduledTasksWebSocketListener | Jellyfin.Server/CoreAppHost.cs:94 |  |
| Jellyfin.Api | WebSocket listener: sessions subscription | Jellyfin.Api/WebSocketListeners/SessionInfoWebSocketListener.cs::SessionInfoWebSocketListener | Jellyfin.Server/CoreAppHost.cs:95 |  |
| Jellyfin.Server.Implementations | LyricDownloadFailureEventArgs: LyricDownloadFailureLogger | Jellyfin.Server.Implementations/Events/Consumers/Library/LyricDownloadFailureLogger.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:34 |  |
| Jellyfin.Server.Implementations | SubtitleDownloadFailureEventArgs: SubtitleDownloadFailureLogger | Jellyfin.Server.Implementations/Events/Consumers/Library/SubtitleDownloadFailureLogger.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:35 |  |
| Jellyfin.Server.Implementations | AuthenticationRequestEventArgs: AuthenticationFailedLogger | Jellyfin.Server.Implementations/Events/Consumers/Security/AuthenticationFailedLogger.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:38 |  |
| Jellyfin.Server.Implementations | AuthenticationResultEventArgs: AuthenticationSucceededLogger | Jellyfin.Server.Implementations/Events/Consumers/Security/AuthenticationSucceededLogger.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:39 |  |
| Jellyfin.Server.Implementations | PlaybackStartEventArgs: PlaybackStartLogger | Jellyfin.Server.Implementations/Events/Consumers/Session/PlaybackStartLogger.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:42 |  |
| Jellyfin.Server.Implementations | PlaybackStopEventArgs: PlaybackStopLogger | Jellyfin.Server.Implementations/Events/Consumers/Session/PlaybackStopLogger.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:43 |  |
| Jellyfin.Server.Implementations | SessionEndedEventArgs: SessionEndedLogger | Jellyfin.Server.Implementations/Events/Consumers/Session/SessionEndedLogger.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:44 |  |
| Jellyfin.Server.Implementations | SessionStartedEventArgs: SessionStartedLogger | Jellyfin.Server.Implementations/Events/Consumers/Session/SessionStartedLogger.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:45 |  |
| Jellyfin.Server.Implementations | PendingRestartEventArgs: PendingRestartNotifier | Jellyfin.Server.Implementations/Events/Consumers/System/PendingRestartNotifier.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:48 |  |
| Jellyfin.Server.Implementations | TaskCompletionEventArgs: TaskCompletedLogger | Jellyfin.Server.Implementations/Events/Consumers/System/TaskCompletedLogger.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:49 |  |
| Jellyfin.Server.Implementations | TaskCompletionEventArgs: TaskCompletedNotifier | Jellyfin.Server.Implementations/Events/Consumers/System/TaskCompletedNotifier.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:50 |  |
| Jellyfin.Server.Implementations | PluginInstallationCancelledEventArgs: PluginInstallationCancelledNotifier | Jellyfin.Server.Implementations/Events/Consumers/Updates/PluginInstallationCancelledNotifier.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:53 |  |
| Jellyfin.Server.Implementations | InstallationFailedEventArgs: PluginInstallationFailedLogger | Jellyfin.Server.Implementations/Events/Consumers/Updates/PluginInstallationFailedLogger.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:54 |  |
| Jellyfin.Server.Implementations | InstallationFailedEventArgs: PluginInstallationFailedNotifier | Jellyfin.Server.Implementations/Events/Consumers/Updates/PluginInstallationFailedNotifier.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:55 |  |
| Jellyfin.Server.Implementations | PluginInstalledEventArgs: PluginInstalledLogger | Jellyfin.Server.Implementations/Events/Consumers/Updates/PluginInstalledLogger.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:56 |  |
| Jellyfin.Server.Implementations | PluginInstalledEventArgs: PluginInstalledNotifier | Jellyfin.Server.Implementations/Events/Consumers/Updates/PluginInstalledNotifier.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:57 |  |
| Jellyfin.Server.Implementations | PluginInstallingEventArgs: PluginInstallingNotifier | Jellyfin.Server.Implementations/Events/Consumers/Updates/PluginInstallingNotifier.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:58 |  |
| Jellyfin.Server.Implementations | PluginUninstalledEventArgs: PluginUninstalledLogger | Jellyfin.Server.Implementations/Events/Consumers/Updates/PluginUninstalledLogger.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:59 |  |
| Jellyfin.Server.Implementations | PluginUninstalledEventArgs: PluginUninstalledNotifier | Jellyfin.Server.Implementations/Events/Consumers/Updates/PluginUninstalledNotifier.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:60 |  |
| Jellyfin.Server.Implementations | PluginUpdatedEventArgs: PluginUpdatedLogger | Jellyfin.Server.Implementations/Events/Consumers/Updates/PluginUpdatedLogger.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:61 |  |
| Jellyfin.Server.Implementations | UserCreatedEventArgs: UserCreatedLogger | Jellyfin.Server.Implementations/Events/Consumers/Users/UserCreatedLogger.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:64 |  |
| Jellyfin.Server.Implementations | UserDeletedEventArgs: UserDeletedLogger | Jellyfin.Server.Implementations/Events/Consumers/Users/UserDeletedLogger.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:65 |  |
| Jellyfin.Server.Implementations | UserDeletedEventArgs: UserDeletedNotifier | Jellyfin.Server.Implementations/Events/Consumers/Users/UserDeletedNotifier.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:66 |  |
| Jellyfin.Server.Implementations | UserLockedOutEventArgs: UserLockedOutLogger | Jellyfin.Server.Implementations/Events/Consumers/Users/UserLockedOutLogger.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:67 |  |
| Jellyfin.Server.Implementations | UserPasswordChangedEventArgs: UserPasswordChangedLogger | Jellyfin.Server.Implementations/Events/Consumers/Users/UserPasswordChangedLogger.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:68 |  |
| Jellyfin.Server.Implementations | UserUpdatedEventArgs: UserUpdatedNotifier | Jellyfin.Server.Implementations/Events/Consumers/Users/UserUpdatedNotifier.cs::OnEvent | Jellyfin.Server.Implementations/Events/EventingServiceCollectionExtensions.cs:69 |  |
| Emby.Server.Implementations | post-scan task: dead items and playlists | Emby.Server.Implementations/Data/CleanDatabaseScheduledTask.cs::Run | Emby.Server.Implementations/Data/CleanDatabaseScheduledTask.cs:19 |  |
| Emby.Server.Implementations | post-scan task: database statistics | Emby.Server.Implementations/Data/RefreshDatabaseStatisticsPostScanTask.cs::Run | Emby.Server.Implementations/Data/RefreshDatabaseStatisticsPostScanTask.cs:16 |  |
| Emby.Server.Implementations | post-scan task: splash screen | Emby.Server.Implementations/Library/SplashscreenPostScanTask.cs::Run | Emby.Server.Implementations/Library/SplashscreenPostScanTask.cs:21 |  |
| Emby.Server.Implementations | post-scan task: artists | Emby.Server.Implementations/Library/Validators/ArtistsPostScanTask.cs::Run | Emby.Server.Implementations/Library/Validators/ArtistsPostScanTask.cs:13 |  |
| Emby.Server.Implementations | post-scan task: automatic collections | Emby.Server.Implementations/Library/Validators/CollectionPostScanTask.cs::Run | Emby.Server.Implementations/Library/Validators/CollectionPostScanTask.cs:19 |  |
| Emby.Server.Implementations | post-scan task: posters of the collections | Emby.Server.Implementations/Library/Validators/CollectionPosterVerifyPostScanTask.cs::Run | Emby.Server.Implementations/Library/Validators/CollectionPosterVerifyPostScanTask.cs:18 |  |
| Emby.Server.Implementations | post-scan task: genres | Emby.Server.Implementations/Library/Validators/GenresPostScanTask.cs::Run | Emby.Server.Implementations/Library/Validators/GenresPostScanTask.cs:13 |  |
| Emby.Server.Implementations | post-scan task: music genres | Emby.Server.Implementations/Library/Validators/MusicGenresPostScanTask.cs::Run | Emby.Server.Implementations/Library/Validators/MusicGenresPostScanTask.cs:13 |  |
| Emby.Server.Implementations | post-scan task: studios | Emby.Server.Implementations/Library/Validators/StudiosPostScanTask.cs::Run | Emby.Server.Implementations/Library/Validators/StudiosPostScanTask.cs:13 |  |
|  | Tests: push to master, pull request |  | .github/workflows/ci-tests.yml:15 | Github Actions |
|  | Format: push to master, pull request |  | .github/workflows/ci-format.yml:15 | Github Actions |
|  | ABI Compatibility: pull request |  | .github/workflows/ci-compat.yml:8 | Github Actions |
|  | CodeQL: push to master, pull request |  | .github/workflows/ci-codeql-analysis.yml:16 | Github Actions |
|  | Commands: comment on a pull request, label |  | .github/workflows/commands.yml:14 | Github Actions |
|  | OpenAPI Generate: called by the other OpenAPI workflows |  | .github/workflows/openapi-generate.yml:20 | Github Actions |
|  | OpenAPI Publish: push to master, tag v* |  | .github/workflows/openapi-merge.yml:10 | Github Actions |
|  | OpenAPI Check: pull request |  | .github/workflows/openapi-pull-request.yml:6 | Github Actions |
|  | OpenAPI Report: end of OpenAPI Check |  | .github/workflows/openapi-workflow-run.yml:11 | Github Actions |
|  | Auto bump_version: release published, manual |  | .github/workflows/release-bump-version.yaml:17 | Github Actions |
|  | Check Issue Template: issue |  | .github/workflows/issue-template-check.yml:7 | Github Actions |
|  | Project Automation: pull request, review |  | .github/workflows/project-automation.yml:4 | Github Actions |
|  | Merge Conflict Labeler: push, pull request |  | .github/workflows/pull-request-conflict.yml:12 | Github Actions |

### migration

| module | symbol | at |
| --- | --- | --- |
| Jellyfin.Server | Jellyfin.Server/Migrations/PreStartupRoutines/CreateNetworkConfiguration.cs::CreateNetworkConfiguration | Jellyfin.Server/Migrations/PreStartupRoutines/CreateNetworkConfiguration.cs:13 |
| Jellyfin.Server | Jellyfin.Server/Migrations/PreStartupRoutines/MigrateNetworkConfiguration.cs::MigrateNetworkConfiguration | Jellyfin.Server/Migrations/PreStartupRoutines/MigrateNetworkConfiguration.cs:16 |
| Jellyfin.Server | Jellyfin.Server/Migrations/PreStartupRoutines/MigrateMusicBrainzTimeout.cs::MigrateMusicBrainzTimeout | Jellyfin.Server/Migrations/PreStartupRoutines/MigrateMusicBrainzTimeout.cs:14 |
| Jellyfin.Server | Jellyfin.Server/Migrations/PreStartupRoutines/MigrateEncodingOptions.cs::MigrateEncodingOptions | Jellyfin.Server/Migrations/PreStartupRoutines/MigrateEncodingOptions.cs:15 |
| Jellyfin.Server | Jellyfin.Server/Migrations/PreStartupRoutines/RenameEnableGroupingIntoCollections.cs::RenameEnableGroupingIntoCollections | Jellyfin.Server/Migrations/PreStartupRoutines/RenameEnableGroupingIntoCollections.cs:14 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250420050000_DisableTranscodingThrottling.cs::DisableTranscodingThrottling | Jellyfin.Server/Migrations/Routines/20250420050000_DisableTranscodingThrottling.cs:12 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250420060000_CreateUserLoggingConfigFile.cs::CreateUserLoggingConfigFile | Jellyfin.Server/Migrations/Routines/20250420060000_CreateUserLoggingConfigFile.cs:17 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250420070000_MigrateActivityLogDb.cs::MigrateActivityLogDb | Jellyfin.Server/Migrations/Routines/20250420070000_MigrateActivityLogDb.cs:19 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250420080000_RemoveDuplicateExtras.cs::RemoveDuplicateExtras | Jellyfin.Server/Migrations/Routines/20250420080000_RemoveDuplicateExtras.cs:17 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250420090000_AddDefaultPluginRepository.cs::AddDefaultPluginRepository | Jellyfin.Server/Migrations/Routines/20250420090000_AddDefaultPluginRepository.cs:12 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250420100000_MigrateUserDb.cs::MigrateUserDb | Jellyfin.Server/Migrations/Routines/20250420100000_MigrateUserDb.cs:27 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250420110000_ReaddDefaultPluginRepository.cs::ReaddDefaultPluginRepository | Jellyfin.Server/Migrations/Routines/20250420110000_ReaddDefaultPluginRepository.cs:12 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250420120000_MigrateDisplayPreferencesDb.cs::MigrateDisplayPreferencesDb | Jellyfin.Server/Migrations/Routines/20250420120000_MigrateDisplayPreferencesDb.cs:25 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250420130000_RemoveDownloadImagesInAdvance.cs::RemoveDownloadImagesInAdvance | Jellyfin.Server/Migrations/Routines/20250420130000_RemoveDownloadImagesInAdvance.cs:13 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250420140000_MigrateAuthenticationDb.cs::MigrateAuthenticationDb | Jellyfin.Server/Migrations/Routines/20250420140000_MigrateAuthenticationDb.cs:21 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250420150000_FixPlaylistOwner.cs::FixPlaylistOwner | Jellyfin.Server/Migrations/Routines/20250420150000_FixPlaylistOwner.cs:17 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250420160000_AddDefaultCastReceivers.cs::AddDefaultCastReceivers | Jellyfin.Server/Migrations/Routines/20250420160000_AddDefaultCastReceivers.cs:12 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250420170000_UpdateDefaultPluginRepository.cs::UpdateDefaultPluginRepository | Jellyfin.Server/Migrations/Routines/20250420170000_UpdateDefaultPluginRepository.cs:11 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250420180000_FixAudioData.cs::FixAudioData | Jellyfin.Server/Migrations/Routines/20250420180000_FixAudioData.cs:16 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250420193000_MigrateLibraryDbCompatibilityCheck.cs::MigrateLibraryDbCompatibilityCheck | Jellyfin.Server/Migrations/Routines/20250420193000_MigrateLibraryDbCompatibilityCheck.cs:17 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250420200000_MigrateLibraryDb.cs::MigrateLibraryDb | Jellyfin.Server/Migrations/Routines/20250420200000_MigrateLibraryDb.cs:34 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250420210000_MoveExtractedFiles.cs::MoveExtractedFiles | Jellyfin.Server/Migrations/Routines/20250420210000_MoveExtractedFiles.cs:29 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250420230000_MoveTrickplayFiles.cs::MoveTrickplayFiles | Jellyfin.Server/Migrations/Routines/20250420230000_MoveTrickplayFiles.cs:21 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250420230000_RefreshInternalDateModified.cs::RefreshInternalDateModified | Jellyfin.Server/Migrations/Routines/20250420230000_RefreshInternalDateModified.cs:24 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250421000000_MigrateKeyframeData.cs::MigrateKeyframeData | Jellyfin.Server/Migrations/Routines/20250421000000_MigrateKeyframeData.cs:25 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250618010000_MigrateLibraryUserData.cs::MigrateLibraryUserData | Jellyfin.Server/Migrations/Routines/20250618010000_MigrateLibraryUserData.cs:21 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250620180000_FixDates.cs::FixDates | Jellyfin.Server/Migrations/Routines/20250620180000_FixDates.cs:16 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20250730215000_ReseedFolderFlag.cs::ReseedFolderFlag | Jellyfin.Server/Migrations/Routines/20250730215000_ReseedFolderFlag.cs:16 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20251009200000_CleanMusicArtist.cs::CleanMusicArtist | Jellyfin.Server/Migrations/Routines/20251009200000_CleanMusicArtist.cs:15 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20260113120000_MigrateLinkedChildren.cs::MigrateLinkedChildren | Jellyfin.Server/Migrations/Routines/20260113120000_MigrateLinkedChildren.cs:24 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20260113230000_CleanupOrphanedExtras.cs::CleanupOrphanedExtras | Jellyfin.Server/Migrations/Routines/20260113230000_CleanupOrphanedExtras.cs:27 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20260115120000_FixIncorrectOwnerIdRelationships.cs::FixIncorrectOwnerIdRelationships | Jellyfin.Server/Migrations/Routines/20260115120000_FixIncorrectOwnerIdRelationships.cs:21 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20260206200000_FixLibrarySubtitleDownloadLanguages.cs::FixLibrarySubtitleDownloadLanguages | Jellyfin.Server/Migrations/Routines/20260206200000_FixLibrarySubtitleDownloadLanguages.cs:17 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20260508120000_MergeDuplicateMusicArtists.cs::MergeDuplicateMusicArtists | Jellyfin.Server/Migrations/Routines/20260508120000_MergeDuplicateMusicArtists.cs:23 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20260508130000_MergeDuplicatePeople.cs::MergeDuplicatePeople | Jellyfin.Server/Migrations/Routines/20260508130000_MergeDuplicatePeople.cs:26 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20260522092304_UpdateNormalizedUsername.cs::UpdateNormalizedUsername | Jellyfin.Server/Migrations/Routines/20260522092304_UpdateNormalizedUsername.cs:13 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20260525010000_CleanupOrphanedExternalData.cs::CleanupOrphanedExternalData | Jellyfin.Server/Migrations/Routines/20260525010000_CleanupOrphanedExternalData.cs:22 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20260531160000_DisableLegacyAuthorization.cs::DisableLegacyAuthorization | Jellyfin.Server/Migrations/Routines/20260531160000_DisableLegacyAuthorization.cs:10 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20260610120000_RefreshCleanNamesAndValues.cs::RefreshCleanNamesAndValues | Jellyfin.Server/Migrations/Routines/20260610120000_RefreshCleanNamesAndValues.cs:17 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20260722120000_RefreshForcedSortNames.cs::RefreshForcedSortNames | Jellyfin.Server/Migrations/Routines/20260722120000_RefreshForcedSortNames.cs:19 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20260729120000_RestorePlaylistChildrenFromMetadata.cs::RestorePlaylistChildrenFromMetadata | Jellyfin.Server/Migrations/Routines/20260729120000_RestorePlaylistChildrenFromMetadata.cs:19 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20260821120000_RecomputeSeriesPresentationKey.cs::RecomputeSeriesPresentationKey | Jellyfin.Server/Migrations/Routines/20260821120000_RecomputeSeriesPresentationKey.cs:22 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20260825200000_ConsolidateLocalizedUserViews.cs::ConsolidateLocalizedUserViews | Jellyfin.Server/Migrations/Routines/20260825200000_ConsolidateLocalizedUserViews.cs:25 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20260831100000_EnableLocalSimilarityProviders.cs::EnableLocalSimilarityProviders | Jellyfin.Server/Migrations/Routines/20260831100000_EnableLocalSimilarityProviders.cs:20 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20260908120000_RepairAlternateVersionLinks.cs::RepairAlternateVersionLinks | Jellyfin.Server/Migrations/Routines/20260908120000_RepairAlternateVersionLinks.cs:18 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20260911120000_StripEmbeddedLinkedChildren.cs::StripEmbeddedLinkedChildren | Jellyfin.Server/Migrations/Routines/20260911120000_StripEmbeddedLinkedChildren.cs:12 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20260912120000_HarmonizeConflictingUserData.cs::HarmonizeConflictingUserData | Jellyfin.Server/Migrations/Routines/20260912120000_HarmonizeConflictingUserData.cs:17 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20260915104305_FixNullEncoderPreset.cs::FixNullEncoderPreset | Jellyfin.Server/Migrations/Routines/20260915104305_FixNullEncoderPreset.cs:18 |
| Jellyfin.Server | Jellyfin.Server/Migrations/Routines/20260915120000_MigrateRatingLevels.cs::MigrateRatingLevels | Jellyfin.Server/Migrations/Routines/20260915120000_MigrateRatingLevels.cs:15 |

### test

| module | at | runner | files |
| --- | --- | --- | --- |
| Jellyfin.Api.Tests | tests/Jellyfin.Api.Tests/Auth/CustomAuthenticationHandlerTests.cs:72 | xunit | 20 |
| Jellyfin.Common.Tests | tests/Jellyfin.Common.Tests/Crc32Tests.cs:10 | xunit | 2 |
| Jellyfin.Controller.Tests | tests/Jellyfin.Controller.Tests/BaseItemManagerTests.cs:14 | xunit | 18 |
| Jellyfin.Drawing.Skia.Tests | tests/Jellyfin.Drawing.Skia.Tests/SkiaEncoderResizeTests.cs:59 | xunit | 3 |
| Jellyfin.Extensions.Tests | tests/Jellyfin.Extensions.Tests/CopyToExtensionsTests.cs:20 | xunit | 17 |
| Jellyfin.LiveTv.Tests | tests/Jellyfin.LiveTv.Tests/HdHomerunHostTests.cs:47 | xunit | 11 |
| Jellyfin.MediaEncoding.Hls.Tests | tests/Jellyfin.MediaEncoding.Hls.Tests/Playlist/DynamicHlsPlaylistGeneratorTests.cs:10 | xunit | 1 |
| Jellyfin.MediaEncoding.Keyframes.Tests | tests/Jellyfin.MediaEncoding.Keyframes.Tests/FfProbe/FfProbeKeyframeExtractorTests.cs:9 | xunit | 1 |
| Jellyfin.MediaEncoding.Tests | tests/Jellyfin.MediaEncoding.Tests/Encoder/ApplePlatformHelperTests.cs:11 | xunit | 9 |
| Jellyfin.Model.Tests | tests/Jellyfin.Model.Tests/Cryptography/PasswordHashTests.cs:10 | xunit | 13 |
| Jellyfin.Naming.Tests | tests/Jellyfin.Naming.Tests/AudioBook/AudioBookFileInfoTests.cs:8 | xunit | 28 |
| Jellyfin.Networking.Tests | tests/Jellyfin.Networking.Tests/Configuration/NetworkConfigurationTests.cs:8 | xunit | 4 |
| Jellyfin.Providers.Tests | tests/Jellyfin.Providers.Tests/Books/ComicBookInfoProviderTests.cs:35 | xunit | 34 |
| Jellyfin.Server.Implementations.Tests | tests/Jellyfin.Server.Implementations.Tests/Cryptography/CryptographyProviderTests.cs:12 | xunit | 96 |
| Jellyfin.Server.Integration.Tests | tests/Jellyfin.Server.Integration.Tests/Controllers/ActivityLogControllerTests.cs:18 | xunit | 26 |
| Jellyfin.Server.Tests | tests/Jellyfin.Server.Tests/Migrations/CodeMigrationTests.cs:15 | xunit | 9 |
| Jellyfin.XbmcMetadata.Tests | tests/Jellyfin.XbmcMetadata.Tests/Location/MovieNfoLocationTests.cs:13 | xunit | 8 |

## 10. Routes and their callers

| module | method | path | from | what | caller | handler | join | address | sent_at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Jellyfin.Api | GET | /Plugins/{pluginId}/Configuration | MediaBrowser.Providers |  | MediaBrowser.Providers/Plugins/AudioDb/Configuration/config.html:31 | Jellyfin.Api/Controllers/PluginsController.cs::GetPluginConfiguration | ApiClient.getPluginConfiguration |  |  |
| Jellyfin.Api | GET | /Plugins/{pluginId}/Configuration | MediaBrowser.Providers |  | MediaBrowser.Providers/Plugins/AudioDb/Configuration/config.html:42 | Jellyfin.Api/Controllers/PluginsController.cs::GetPluginConfiguration | ApiClient.getPluginConfiguration |  |  |
| Jellyfin.Api | POST | /Plugins/{pluginId}/Configuration | MediaBrowser.Providers |  | MediaBrowser.Providers/Plugins/AudioDb/Configuration/config.html:45 | Jellyfin.Api/Controllers/PluginsController.cs::UpdatePluginConfiguration | ApiClient.updatePluginConfiguration |  |  |
| Jellyfin.Api | GET | /Plugins/{pluginId}/Configuration | MediaBrowser.Providers |  | MediaBrowser.Providers/Plugins/ListenBrainz/Configuration/config.html:62 | Jellyfin.Api/Controllers/PluginsController.cs::GetPluginConfiguration | ApiClient.getPluginConfiguration |  |  |
| Jellyfin.Api | GET | /Plugins/{pluginId}/Configuration | MediaBrowser.Providers |  | MediaBrowser.Providers/Plugins/ListenBrainz/Configuration/config.html:100 | Jellyfin.Api/Controllers/PluginsController.cs::GetPluginConfiguration | ApiClient.getPluginConfiguration |  |  |
| Jellyfin.Api | POST | /Plugins/{pluginId}/Configuration | MediaBrowser.Providers |  | MediaBrowser.Providers/Plugins/ListenBrainz/Configuration/config.html:106 | Jellyfin.Api/Controllers/PluginsController.cs::UpdatePluginConfiguration | ApiClient.updatePluginConfiguration |  |  |
| Jellyfin.Api | GET | /Plugins/{pluginId}/Configuration | MediaBrowser.Providers |  | MediaBrowser.Providers/Plugins/MusicBrainz/Configuration/config.html:39 | Jellyfin.Api/Controllers/PluginsController.cs::GetPluginConfiguration | ApiClient.getPluginConfiguration |  |  |
| Jellyfin.Api | GET | /Plugins/{pluginId}/Configuration | MediaBrowser.Providers |  | MediaBrowser.Providers/Plugins/MusicBrainz/Configuration/config.html:64 | Jellyfin.Api/Controllers/PluginsController.cs::GetPluginConfiguration | ApiClient.getPluginConfiguration |  |  |
| Jellyfin.Api | POST | /Plugins/{pluginId}/Configuration | MediaBrowser.Providers |  | MediaBrowser.Providers/Plugins/MusicBrainz/Configuration/config.html:69 | Jellyfin.Api/Controllers/PluginsController.cs::UpdatePluginConfiguration | ApiClient.updatePluginConfiguration |  |  |
| Jellyfin.Api | GET | /Plugins/{pluginId}/Configuration | MediaBrowser.Providers |  | MediaBrowser.Providers/Plugins/Omdb/Configuration/config.html:31 | Jellyfin.Api/Controllers/PluginsController.cs::GetPluginConfiguration | ApiClient.getPluginConfiguration |  |  |
| Jellyfin.Api | GET | /Plugins/{pluginId}/Configuration | MediaBrowser.Providers |  | MediaBrowser.Providers/Plugins/Omdb/Configuration/config.html:42 | Jellyfin.Api/Controllers/PluginsController.cs::GetPluginConfiguration | ApiClient.getPluginConfiguration |  |  |
| Jellyfin.Api | POST | /Plugins/{pluginId}/Configuration | MediaBrowser.Providers |  | MediaBrowser.Providers/Plugins/Omdb/Configuration/config.html:44 | Jellyfin.Api/Controllers/PluginsController.cs::UpdatePluginConfiguration | ApiClient.updatePluginConfiguration |  |  |
| Jellyfin.Api | GET | /Plugins/{pluginId}/Configuration | MediaBrowser.Providers |  | MediaBrowser.Providers/Plugins/StudioImages/Configuration/config.html:31 | Jellyfin.Api/Controllers/PluginsController.cs::GetPluginConfiguration | ApiClient.getPluginConfiguration |  |  |
| Jellyfin.Api | GET | /Plugins/{pluginId}/Configuration | MediaBrowser.Providers |  | MediaBrowser.Providers/Plugins/StudioImages/Configuration/config.html:47 | Jellyfin.Api/Controllers/PluginsController.cs::GetPluginConfiguration | ApiClient.getPluginConfiguration |  |  |
| Jellyfin.Api | POST | /Plugins/{pluginId}/Configuration | MediaBrowser.Providers |  | MediaBrowser.Providers/Plugins/StudioImages/Configuration/config.html:50 | Jellyfin.Api/Controllers/PluginsController.cs::UpdatePluginConfiguration | ApiClient.updatePluginConfiguration |  |  |
| Jellyfin.Api | GET | /Library/VirtualFolders | MediaBrowser.Providers |  | MediaBrowser.Providers/Plugins/Tmdb/Configuration/config.html:124 | Jellyfin.Api/Controllers/LibraryStructureController.cs::GetVirtualFolders | ApiClient.getVirtualFolders |  |  |
| MediaBrowser.Providers | GET | /Tmdb/ClientConfiguration | MediaBrowser.Providers |  | MediaBrowser.Providers/Plugins/Tmdb/Configuration/config.html:187 | MediaBrowser.Providers/Plugins/Tmdb/Api/TmdbController.cs::TmdbClientConfiguration |  | ApiClient.getUrl('tmdb/ClientConfiguration') |  |
| Jellyfin.Api | GET | /Plugins/{pluginId}/Configuration | MediaBrowser.Providers |  | MediaBrowser.Providers/Plugins/Tmdb/Configuration/config.html:206 | Jellyfin.Api/Controllers/PluginsController.cs::GetPluginConfiguration | ApiClient.getPluginConfiguration |  |  |
| Jellyfin.Api | GET | /Plugins/{pluginId}/Configuration | MediaBrowser.Providers |  | MediaBrowser.Providers/Plugins/Tmdb/Configuration/config.html:251 | Jellyfin.Api/Controllers/PluginsController.cs::GetPluginConfiguration | ApiClient.getPluginConfiguration |  |  |
| Jellyfin.Api | POST | /Plugins/{pluginId}/Configuration | MediaBrowser.Providers |  | MediaBrowser.Providers/Plugins/Tmdb/Configuration/config.html:277 | Jellyfin.Api/Controllers/PluginsController.cs::UpdatePluginConfiguration | ApiClient.updatePluginConfiguration |  |  |
| Jellyfin.Server | GET | /startup/logger | Jellyfin.Server |  | Jellyfin.Server/ServerSetupApp/index.mstemplate.html:491 | Jellyfin.Server/ServerSetupApp/SetupServer.cs::RunAsync |  |  |  |
| Jellyfin.Server | GET | /* | Jellyfin.Server |  | Jellyfin.Server/ServerSetupApp/index.mstemplate.html:549 | Jellyfin.Server/ServerSetupApp/SetupServer.cs::RunAsync |  | window.location.href |  |
| Jellyfin.Server | GET | /api-docs/openapi.json | Jellyfin.Server | the Swagger UI page loads the document | Jellyfin.Server/Extensions/ApiApplicationBuilderExtensions.cs:48 | Jellyfin.Server/Extensions/ApiApplicationBuilderExtensions.cs::UseSwagger |  |  |  |
| Jellyfin.Server | GET | /api-docs/openapi.json | Jellyfin.Server | the ReDoc page loads the document | Jellyfin.Server/Extensions/ApiApplicationBuilderExtensions.cs:56 | Jellyfin.Server/Extensions/ApiApplicationBuilderExtensions.cs::UseSwagger |  |  |  |
| Jellyfin.Api | GET | /Startup/User | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/AuthHelper.cs:25 | Jellyfin.Api/Controllers/StartupController.cs::GetFirstUser |  |  |  |
| Jellyfin.Api | POST | /Startup/Complete | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/AuthHelper.cs:28 | Jellyfin.Api/Controllers/StartupController.cs::CompleteWizard |  |  |  |
| Jellyfin.Api | POST | /Users/AuthenticateByName | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/AuthHelper.cs:31 | Jellyfin.Api/Controllers/UserController.cs::AuthenticateUserByName |  |  |  |
| Jellyfin.Api | GET | /Users/Me | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/AuthHelper.cs:51 | Jellyfin.Api/Controllers/UserController.cs::GetCurrentUser |  |  |  |
| Jellyfin.Api | GET | /Users/{userId}/Items/Root | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/AuthHelper.cs:66 | Jellyfin.Api/Controllers/UserLibraryController.cs::GetRootFolderLegacy |  |  |  |
| Jellyfin.Api | GET | /System/ActivityLog/Entries | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/ActivityLogControllerTests.cs:24 | Jellyfin.Api/Controllers/ActivityLogController.cs::GetLogEntries |  |  |  |
| Jellyfin.Api | GET | /Branding/Configuration | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/BrandingControllerTests.cs:28 | Jellyfin.Api/Controllers/BrandingController.cs::GetBrandingOptions |  |  |  |
| Jellyfin.Api | GET | /web/ConfigurationPage | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/DashboardControllerTests.cs:30 | Jellyfin.Api/Controllers/DashboardController.cs::GetDashboardConfigurationPage |  |  |  |
| Jellyfin.Api | GET | /web/ConfigurationPage | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/DashboardControllerTests.cs:40 | Jellyfin.Api/Controllers/DashboardController.cs::GetDashboardConfigurationPage |  |  |  |
| Jellyfin.Api | GET | /web/ConfigurationPage | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/DashboardControllerTests.cs:53 | Jellyfin.Api/Controllers/DashboardController.cs::GetDashboardConfigurationPage |  |  |  |
| Jellyfin.Api | GET | /web/ConfigurationPages | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/DashboardControllerTests.cs:64 | Jellyfin.Api/Controllers/DashboardController.cs::GetConfigurationPages |  |  |  |
| Jellyfin.Api | GET | /web/ConfigurationPages | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/DashboardControllerTests.cs:78 | Jellyfin.Api/Controllers/DashboardController.cs::GetConfigurationPages |  |  |  |
| Jellyfin.Api | GET | /Items | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/ItemsControllerTests.cs:31 | Jellyfin.Api/Controllers/ItemsController.cs::GetItems |  |  |  |
| Jellyfin.Api | POST | /Library/VirtualFolders | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryStructureControllerTests.cs:66 | Jellyfin.Api/Controllers/LibraryStructureController.cs::AddVirtualFolder |  |  |  |
| Jellyfin.Api | DELETE | /Library/VirtualFolders | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryStructureControllerTests.cs:73 | Jellyfin.Api/Controllers/LibraryStructureController.cs::RemoveVirtualFolder |  |  |  |
| Jellyfin.Api | POST | /Library/VirtualFolders | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryStructureControllerTests.cs:92 | Jellyfin.Api/Controllers/LibraryStructureController.cs::AddVirtualFolder |  |  |  |
| Jellyfin.Api | POST | /Library/VirtualFolders/LibraryOptions | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryStructureControllerTests.cs:109 | Jellyfin.Api/Controllers/LibraryStructureController.cs::UpdateLibraryOptions |  |  |  |
| Jellyfin.Api | POST | /Library/VirtualFolders | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryStructureControllerTests.cs:128 | Jellyfin.Api/Controllers/LibraryStructureController.cs::AddVirtualFolder |  |  |  |
| Jellyfin.Api | GET | /Library/VirtualFolders | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryStructureControllerTests.cs:133 | Jellyfin.Api/Controllers/LibraryStructureController.cs::GetVirtualFolders |  |  |  |
| Jellyfin.Api | POST | /Library/VirtualFolders/LibraryOptions | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryStructureControllerTests.cs:151 | Jellyfin.Api/Controllers/LibraryStructureController.cs::UpdateLibraryOptions |  |  |  |
| Jellyfin.Api | DELETE | /Library/VirtualFolders | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryStructureControllerTests.cs:162 | Jellyfin.Api/Controllers/LibraryStructureController.cs::RemoveVirtualFolder |  |  |  |
| Jellyfin.Api | DELETE | /Library/VirtualFolders | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryStructureControllerTests.cs:178 | Jellyfin.Api/Controllers/LibraryStructureController.cs::RemoveVirtualFolder |  |  |  |
| Jellyfin.Api | DELETE | /Library/VirtualFolders | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryStructureControllerTests.cs:225 | Jellyfin.Api/Controllers/LibraryStructureController.cs::RemoveVirtualFolder |  |  |  |
| Jellyfin.Api | POST | /Library/VirtualFolders | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryStructureControllerTests.cs:244 | Jellyfin.Api/Controllers/LibraryStructureController.cs::AddVirtualFolder |  |  |  |
| Jellyfin.Api | DELETE | /Library/VirtualFolders | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryStructureControllerTests.cs:302 | Jellyfin.Api/Controllers/LibraryStructureController.cs::RemoveVirtualFolder |  |  |  |
| Jellyfin.Api | POST | /Library/VirtualFolders | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryStructureControllerTests.cs:320 | Jellyfin.Api/Controllers/LibraryStructureController.cs::AddVirtualFolder |  |  |  |
| Jellyfin.Api | DELETE | /Library/VirtualFolders | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryStructureControllerTests.cs:343 | Jellyfin.Api/Controllers/LibraryStructureController.cs::RemoveVirtualFolder |  |  |  |
| Jellyfin.Api | POST | /LiveTv/TunerHosts | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LiveTvControllerTests.cs:35 | Jellyfin.Api/Controllers/LiveTvController.cs::AddTunerHost |  |  |  |
| Jellyfin.Api | POST | /LiveTv/TunerHosts | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LiveTvControllerTests.cs:52 | Jellyfin.Api/Controllers/LiveTvController.cs::AddTunerHost |  |  |  |
| Jellyfin.Api | POST | /LiveTv/TunerHosts | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LiveTvControllerTests.cs:75 | Jellyfin.Api/Controllers/LiveTvController.cs::AddTunerHost |  |  |  |
| Jellyfin.Api | POST | /LiveTv/TunerHosts | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LiveTvControllerTests.cs:92 | Jellyfin.Api/Controllers/LiveTvController.cs::AddTunerHost |  |  |  |
| Jellyfin.Api | GET | /Playback/BitrateTest | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/MediaInfoControllerTests.cs:25 | Jellyfin.Api/Controllers/MediaInfoController.cs::GetBitrateTestBytes |  |  |  |
| Jellyfin.Api | GET | /Playback/BitrateTest | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/MediaInfoControllerTests.cs:39 | Jellyfin.Api/Controllers/MediaInfoController.cs::GetBitrateTestBytes |  |  |  |
| Jellyfin.Api | GET | /Playback/BitrateTest | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/MediaInfoControllerTests.cs:56 | Jellyfin.Api/Controllers/MediaInfoController.cs::GetBitrateTestBytes |  |  |  |
| Jellyfin.Api | POST | /Library/VirtualFolders/Name | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/MediaStructureControllerTests.cs:32 | Jellyfin.Api/Controllers/LibraryStructureController.cs::RenameVirtualFolder |  |  |  |
| Jellyfin.Api | POST | /Library/VirtualFolders/Name | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/MediaStructureControllerTests.cs:44 | Jellyfin.Api/Controllers/LibraryStructureController.cs::RenameVirtualFolder |  |  |  |
| Jellyfin.Api | POST | /Library/VirtualFolders/Name | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/MediaStructureControllerTests.cs:56 | Jellyfin.Api/Controllers/LibraryStructureController.cs::RenameVirtualFolder |  |  |  |
| Jellyfin.Api | POST | /Library/VirtualFolders/Paths | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/MediaStructureControllerTests.cs:73 | Jellyfin.Api/Controllers/LibraryStructureController.cs::AddMediaPath |  |  |  |
| Jellyfin.Api | POST | /Library/VirtualFolders/Paths/Update | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/MediaStructureControllerTests.cs:90 | Jellyfin.Api/Controllers/LibraryStructureController.cs::UpdateMediaPath |  |  |  |
| Jellyfin.Api | DELETE | /Library/VirtualFolders/Paths | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/MediaStructureControllerTests.cs:101 | Jellyfin.Api/Controllers/LibraryStructureController.cs::RemoveMediaPath |  |  |  |
| Jellyfin.Api | DELETE | /Library/VirtualFolders/Paths | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/MediaStructureControllerTests.cs:112 | Jellyfin.Api/Controllers/LibraryStructureController.cs::RemoveMediaPath |  |  |  |
| Jellyfin.Api | GET | /MusicGenres/{genreName} | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/MusicGenreControllerTests.cs:23 | Jellyfin.Api/Controllers/MusicGenresController.cs::GetMusicGenre |  |  |  |
| Jellyfin.Api | GET | /Persons/{name} | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/PersonsControllerTests.cs:23 | Jellyfin.Api/Controllers/PersonsController.cs::GetPerson |  |  |  |
| Jellyfin.Api | DELETE | /Users/{userId}/PlayedItems/{itemId} | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/PlaystateControllerTests.cs:24 | Jellyfin.Api/Controllers/PlaystateController.cs::MarkUnplayedItemLegacy |  |  |  |
| Jellyfin.Api | POST | /Users/{userId}/PlayedItems/{itemId} | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/PlaystateControllerTests.cs:34 | Jellyfin.Api/Controllers/PlaystateController.cs::MarkPlayedItemLegacy |  |  |  |
| Jellyfin.Api | DELETE | /Users/{userId}/PlayedItems/{itemId} | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/PlaystateControllerTests.cs:46 | Jellyfin.Api/Controllers/PlaystateController.cs::MarkUnplayedItemLegacy |  |  |  |
| Jellyfin.Api | POST | /Users/{userId}/PlayedItems/{itemId} | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/PlaystateControllerTests.cs:58 | Jellyfin.Api/Controllers/PlaystateController.cs::MarkPlayedItemLegacy |  |  |  |
| Jellyfin.Api | GET | /Plugins | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/PluginsControllerTests.cs:27 | Jellyfin.Api/Controllers/PluginsController.cs::GetPlugins |  |  |  |
| Jellyfin.Api | GET | /Plugins | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/PluginsControllerTests.cs:38 | Jellyfin.Api/Controllers/PluginsController.cs::GetPlugins |  |  |  |
| Jellyfin.Api | POST | /Startup/Configuration | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/StartupControllerTests.cs:40 | Jellyfin.Api/Controllers/StartupController.cs::UpdateInitialConfiguration |  |  |  |
| Jellyfin.Api | GET | /Startup/Configuration | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/StartupControllerTests.cs:43 | Jellyfin.Api/Controllers/StartupController.cs::GetStartupConfiguration |  |  |  |
| Jellyfin.Api | GET | /Startup/User | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/StartupControllerTests.cs:60 | Jellyfin.Api/Controllers/StartupController.cs::GetFirstUser |  |  |  |
| Jellyfin.Api | POST | /Startup/User | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/StartupControllerTests.cs:83 | Jellyfin.Api/Controllers/StartupController.cs::UpdateStartupUser |  |  |  |
| Jellyfin.Api | GET | /Startup/User | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/StartupControllerTests.cs:86 | Jellyfin.Api/Controllers/StartupController.cs::GetFirstUser |  |  |  |
| Jellyfin.Api | POST | /Startup/Complete | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/StartupControllerTests.cs:102 | Jellyfin.Api/Controllers/StartupController.cs::CompleteWizard |  |  |  |
| Jellyfin.Api | GET | /Startup/User | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/StartupControllerTests.cs:112 | Jellyfin.Api/Controllers/StartupController.cs::GetFirstUser |  |  |  |
| Jellyfin.Api | GET | /SyncPlay/List | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/SyncPlayControllerTests.cs:21 | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlayGetGroups |  |  |  |
| Jellyfin.Api | GET | /SyncPlay/List | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/SyncPlayControllerTests.cs:32 | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlayGetGroups |  |  |  |
| Jellyfin.Api | GET | /SyncPlay/List | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/SyncPlayLostWebSocketTests.cs:125 | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlayGetGroups |  |  |  |
| Jellyfin.Api | POST | /Users/New | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/UserControllerTests.cs:32 | Jellyfin.Api/Controllers/UserController.cs::CreateUserByName |  |  |  |
| Jellyfin.Api | POST | /Users/{userId}/Password | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/UserControllerTests.cs:35 | Jellyfin.Api/Controllers/UserController.cs::UpdateUserPasswordLegacy |  |  |  |
| Jellyfin.Api | GET | /Users/Public | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/UserControllerTests.cs:43 | Jellyfin.Api/Controllers/UserController.cs::GetPublicUsers |  |  |  |
| Jellyfin.Api | GET | /Users | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/UserControllerTests.cs:58 | Jellyfin.Api/Controllers/UserController.cs::GetUsers |  |  |  |
| Jellyfin.Api | GET | /Users/{userId} | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/UserControllerTests.cs:175 | Jellyfin.Api/Controllers/UserController.cs::GetUserById |  |  |  |
| Jellyfin.Api | POST | /Users | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/UserControllerTests.cs:182 | Jellyfin.Api/Controllers/UserController.cs::UpdateUser |  |  |  |
| Jellyfin.Api | GET | /Users/{userId} | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/UserControllerTests.cs:185 | Jellyfin.Api/Controllers/UserController.cs::GetUserById |  |  |  |
| Jellyfin.Api | GET | /Users/{userId}/Items/Root | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/UserLibraryControllerTests.cs:31 | Jellyfin.Api/Controllers/UserLibraryController.cs::GetRootFolderLegacy |  |  |  |
| Jellyfin.Api | GET | /Users/{userId}/Items/{itemId} | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/UserLibraryControllerTests.cs:87 | Jellyfin.Api/Controllers/UserLibraryController.cs::GetItemLegacy |  |  |  |
| Jellyfin.Api | GET | /Users/{userId}/Items/{itemId}/Intros | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/UserLibraryControllerTests.cs:102 | Jellyfin.Api/Controllers/UserLibraryController.cs::GetIntrosLegacy |  |  |  |
| Jellyfin.Server.Integration.Tests | GET | /Encoder/UrlDecode | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/EncodedQueryStringTest.cs:30 | tests/Jellyfin.Server.Integration.Tests/Controllers/EncoderController.cs::EncoderController |  |  |  |
| Jellyfin.Server.Integration.Tests | GET | /Encoder/UrlArrayDecode | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/EncodedQueryStringTest.cs:43 | tests/Jellyfin.Server.Integration.Tests/Controllers/EncoderController.cs::EncoderController |  |  |  |
| Jellyfin.Server | GET | /api-docs/openapi.json | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/OpenApiSpecTests.cs:27 | Jellyfin.Server/Extensions/ApiApplicationBuilderExtensions.cs::UseSwagger |  |  |  |
| Jellyfin.Api | GET | /Branding/Css | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/BrandingControllerTests.cs:38 | Jellyfin.Api/Controllers/BrandingController.cs::GetBrandingCss |  |  | BrandingControllerTests.cs:46 |
| Jellyfin.Api | GET | /Branding/Css.css | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/BrandingControllerTests.cs:39 | Jellyfin.Api/Controllers/BrandingController.cs::GetBrandingCss |  |  | BrandingControllerTests.cs:46 |
| Jellyfin.Api | GET | /Users/{userId}/Items | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/ItemsControllerTests.cs:36 | Jellyfin.Api/Controllers/ItemsController.cs::GetItemsByUserIdLegacy |  |  | ItemsControllerTests.cs:43 |
| Jellyfin.Api | GET | /Users/{userId}/Items/Resume | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/ItemsControllerTests.cs:37 | Jellyfin.Api/Controllers/ItemsController.cs::GetResumeItemsLegacy |  |  | ItemsControllerTests.cs:43 |
| Jellyfin.Api | GET | /Items | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/ItemsControllerTests.cs:48 | Jellyfin.Api/Controllers/ItemsController.cs::GetItems |  |  | ItemsControllerTests.cs:58 |
| Jellyfin.Api | GET | /Users/{userId}/Items | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/ItemsControllerTests.cs:49 | Jellyfin.Api/Controllers/ItemsController.cs::GetItemsByUserIdLegacy |  |  | ItemsControllerTests.cs:58 |
| Jellyfin.Api | GET | /Users/{userId}/Items/Resume | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/ItemsControllerTests.cs:50 | Jellyfin.Api/Controllers/ItemsController.cs::GetResumeItemsLegacy |  |  | ItemsControllerTests.cs:58 |
| Jellyfin.Api | GET | /Items/{itemId}/File | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryControllerTests.cs:20 | Jellyfin.Api/Controllers/LibraryController.cs::GetFile |  |  | LibraryControllerTests.cs:38 |
| Jellyfin.Api | GET | /Items/{itemId}/ThemeSongs | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryControllerTests.cs:21 | Jellyfin.Api/Controllers/LibraryController.cs::GetThemeSongs |  |  | LibraryControllerTests.cs:38 |
| Jellyfin.Api | GET | /Items/{itemId}/ThemeVideos | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryControllerTests.cs:22 | Jellyfin.Api/Controllers/LibraryController.cs::GetThemeVideos |  |  | LibraryControllerTests.cs:38 |
| Jellyfin.Api | GET | /Items/{itemId}/ThemeMedia | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryControllerTests.cs:23 | Jellyfin.Api/Controllers/LibraryController.cs::GetThemeMedia |  |  | LibraryControllerTests.cs:38 |
| Jellyfin.Api | GET | /Items/{itemId}/Ancestors | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryControllerTests.cs:24 | Jellyfin.Api/Controllers/LibraryController.cs::GetAncestors |  |  | LibraryControllerTests.cs:38 |
| Jellyfin.Api | GET | /Items/{itemId}/Download | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryControllerTests.cs:25 | Jellyfin.Api/Controllers/LibraryController.cs::GetDownload |  |  | LibraryControllerTests.cs:38 |
| Jellyfin.Api | GET | /Items/{itemId}/Collections | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryControllerTests.cs:26 | Jellyfin.Api/Controllers/LibraryController.cs::GetItemCollections |  |  | LibraryControllerTests.cs:38 |
| Jellyfin.Api | GET | /Artists/{itemId}/Similar | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryControllerTests.cs:27 | Jellyfin.Api/Controllers/LibraryController.cs::GetSimilarItems |  |  | LibraryControllerTests.cs:38 |
| Jellyfin.Api | GET | /Items/{itemId}/Similar | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryControllerTests.cs:28 | Jellyfin.Api/Controllers/LibraryController.cs::GetSimilarItems |  |  | LibraryControllerTests.cs:38 |
| Jellyfin.Api | GET | /Albums/{itemId}/Similar | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryControllerTests.cs:29 | Jellyfin.Api/Controllers/LibraryController.cs::GetSimilarItems |  |  | LibraryControllerTests.cs:38 |
| Jellyfin.Api | GET | /Shows/{itemId}/Similar | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryControllerTests.cs:30 | Jellyfin.Api/Controllers/LibraryController.cs::GetSimilarItems |  |  | LibraryControllerTests.cs:38 |
| Jellyfin.Api | GET | /Movies/{itemId}/Similar | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryControllerTests.cs:31 | Jellyfin.Api/Controllers/LibraryController.cs::GetSimilarItems |  |  | LibraryControllerTests.cs:38 |
| Jellyfin.Api | GET | /Trailers/{itemId}/Similar | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryControllerTests.cs:32 | Jellyfin.Api/Controllers/LibraryController.cs::GetSimilarItems |  |  | LibraryControllerTests.cs:38 |
| Jellyfin.Api | DELETE | /Items/{itemId} | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryControllerTests.cs:43 | Jellyfin.Api/Controllers/LibraryController.cs::DeleteItem |  |  | LibraryControllerTests.cs:49 |
| Jellyfin.Api | DELETE | /Items | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryControllerTests.cs:44 | Jellyfin.Api/Controllers/LibraryController.cs::DeleteItems |  |  | LibraryControllerTests.cs:49 |
| Jellyfin.Api | DELETE | /Items/{itemId} | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryControllerTests.cs:54 | Jellyfin.Api/Controllers/LibraryController.cs::DeleteItem |  |  | LibraryControllerTests.cs:61 |
| Jellyfin.Api | DELETE | /Items | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryControllerTests.cs:55 | Jellyfin.Api/Controllers/LibraryController.cs::DeleteItems |  |  | LibraryControllerTests.cs:61 |
| Jellyfin.Api | POST | /Library/VirtualFolders/Name | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryStructureControllerTests.cs:194 | Jellyfin.Api/Controllers/LibraryStructureController.cs::RenameVirtualFolder |  |  |  |
| Jellyfin.Api | POST | /Library/VirtualFolders/Name | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryStructureControllerTests.cs:211 | Jellyfin.Api/Controllers/LibraryStructureController.cs::RenameVirtualFolder |  |  |  |
| Jellyfin.Api | POST | /Library/VirtualFolders/Name | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryStructureControllerTests.cs:270 | Jellyfin.Api/Controllers/LibraryStructureController.cs::RenameVirtualFolder |  |  |  |
| Jellyfin.Api | POST | /Library/VirtualFolders/Name | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/LibraryStructureControllerTests.cs:334 | Jellyfin.Api/Controllers/LibraryStructureController.cs::RenameVirtualFolder |  |  |  |
| Jellyfin.Api | GET | /Users/{userId}/Items/{itemId} | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/UserLibraryControllerTests.cs:45 | Jellyfin.Api/Controllers/UserLibraryController.cs::GetItemLegacy |  |  | UserLibraryControllerTests.cs:57 |
| Jellyfin.Api | GET | /Users/{userId}/Items/{itemId}/Intros | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/UserLibraryControllerTests.cs:46 | Jellyfin.Api/Controllers/UserLibraryController.cs::GetIntrosLegacy |  |  | UserLibraryControllerTests.cs:57 |
| Jellyfin.Api | GET | /Users/{userId}/Items/{itemId}/LocalTrailers | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/UserLibraryControllerTests.cs:47 | Jellyfin.Api/Controllers/UserLibraryController.cs::GetLocalTrailersLegacy |  |  | UserLibraryControllerTests.cs:57 |
| Jellyfin.Api | GET | /Users/{userId}/Items/{itemId}/SpecialFeatures | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/UserLibraryControllerTests.cs:48 | Jellyfin.Api/Controllers/UserLibraryController.cs::GetSpecialFeaturesLegacy |  |  | UserLibraryControllerTests.cs:57 |
| Jellyfin.Api | GET | /Users/{userId}/Items/{itemId} | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/UserLibraryControllerTests.cs:62 | Jellyfin.Api/Controllers/UserLibraryController.cs::GetItemLegacy |  |  | UserLibraryControllerTests.cs:74 |
| Jellyfin.Api | GET | /Users/{userId}/Items/{itemId}/Intros | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/UserLibraryControllerTests.cs:63 | Jellyfin.Api/Controllers/UserLibraryController.cs::GetIntrosLegacy |  |  | UserLibraryControllerTests.cs:74 |
| Jellyfin.Api | GET | /Users/{userId}/Items/{itemId}/LocalTrailers | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/UserLibraryControllerTests.cs:64 | Jellyfin.Api/Controllers/UserLibraryController.cs::GetLocalTrailersLegacy |  |  | UserLibraryControllerTests.cs:74 |
| Jellyfin.Api | GET | /Users/{userId}/Items/{itemId}/SpecialFeatures | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/UserLibraryControllerTests.cs:65 | Jellyfin.Api/Controllers/UserLibraryController.cs::GetSpecialFeaturesLegacy |  |  | UserLibraryControllerTests.cs:74 |
| Jellyfin.Api | GET | /Users/{userId}/Items/{itemId}/LocalTrailers | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/UserLibraryControllerTests.cs:109 | Jellyfin.Api/Controllers/UserLibraryController.cs::GetLocalTrailersLegacy |  |  | UserLibraryControllerTests.cs:119 (skipped test) |
| Jellyfin.Api | GET | /Users/{userId}/Items/{itemId}/SpecialFeatures | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/Controllers/UserLibraryControllerTests.cs:110 | Jellyfin.Api/Controllers/UserLibraryController.cs::GetSpecialFeaturesLegacy |  |  | UserLibraryControllerTests.cs:119 (skipped test) |
| Jellyfin.Api | POST | /SyncPlay/New | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/SyncPlayLostWebSocketTests.cs:56 | Jellyfin.Api/Controllers/SyncPlayController.cs::SyncPlayCreateGroup |  |  |  |
| Jellyfin.Api | GET | /* | Jellyfin.Server.Integration.Tests | WebSocket upgrade | tests/Jellyfin.Server.Integration.Tests/WebSocketTests.cs:24 | Jellyfin.Api/Middleware/WebSocketHandlerMiddleware.cs::Invoke |  |  |  |
| Jellyfin.Api | GET | /Startup/Configuration | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/StartOverTests.cs:40 | Jellyfin.Api/Controllers/StartupController.cs::GetStartupConfiguration |  |  |  |
| Jellyfin.Api | GET | /Startup/User | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/StartOverTests.cs:94 | Jellyfin.Api/Controllers/StartupController.cs::GetFirstUser |  |  |  |
| Jellyfin.Api | POST | /Startup/User | Jellyfin.Server.Integration.Tests |  | tests/Jellyfin.Server.Integration.Tests/StartOverTests.cs:100 | Jellyfin.Api/Controllers/StartupController.cs::UpdateStartupUser |  |  |  |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| TMDb | movie, through TMDbLib | MediaBrowser.Providers/Plugins/Tmdb/TmdbClientManager.cs:83 |
| TMDb | collection | MediaBrowser.Providers/Plugins/Tmdb/TmdbClientManager.cs:117 |
| TMDb | series | MediaBrowser.Providers/Plugins/Tmdb/TmdbClientManager.cs:157 |
| TMDb | episode groups of a series | MediaBrowser.Providers/Plugins/Tmdb/TmdbClientManager.cs:192 |
| TMDb | season | MediaBrowser.Providers/Plugins/Tmdb/TmdbClientManager.cs:226 |
| TMDb | episode | MediaBrowser.Providers/Plugins/Tmdb/TmdbClientManager.cs:275 |
| TMDb | person | MediaBrowser.Providers/Plugins/Tmdb/TmdbClientManager.cs:310 |
| TMDb | search by external id | MediaBrowser.Providers/Plugins/Tmdb/TmdbClientManager.cs:348 |
| TMDb | search of a series | MediaBrowser.Providers/Plugins/Tmdb/TmdbClientManager.cs:382 |
| TMDb | search of a movie | MediaBrowser.Providers/Plugins/Tmdb/TmdbClientManager.cs:453 |
| TMDb | client configuration | MediaBrowser.Providers/Plugins/Tmdb/TmdbClientManager.cs:682 |
| TMDb | GET of an image | MediaBrowser.Providers/Plugins/Tmdb/BoxSets/TmdbBoxSetImageProvider.cs:94 |
| TMDb | GET of an image | MediaBrowser.Providers/Plugins/Tmdb/BoxSets/TmdbBoxSetProvider.cs:147 |
| TMDb | GET of an image | MediaBrowser.Providers/Plugins/Tmdb/Movies/TmdbMovieImageProvider.cs:119 |
| TMDb | GET of an image | MediaBrowser.Providers/Plugins/Tmdb/Movies/TmdbMovieProvider.cs:398 |
| TMDb | GET of an image | MediaBrowser.Providers/Plugins/Tmdb/People/TmdbPersonImageProvider.cs:75 |
| TMDb | GET of an image | MediaBrowser.Providers/Plugins/Tmdb/People/TmdbPersonProvider.cs:149 |
| TMDb | GET of an image | MediaBrowser.Providers/Plugins/Tmdb/TV/TmdbEpisodeImageProvider.cs:92 |
| TMDb | GET of an image | MediaBrowser.Providers/Plugins/Tmdb/TV/TmdbEpisodeProvider.cs:327 |
| TMDb | GET of an image | MediaBrowser.Providers/Plugins/Tmdb/TV/TmdbSeasonImageProvider.cs:84 |
| TMDb | GET of an image | MediaBrowser.Providers/Plugins/Tmdb/TV/TmdbSeasonProvider.cs:181 |
| TMDb | GET of an image | MediaBrowser.Providers/Plugins/Tmdb/TV/TmdbSeriesImageProvider.cs:101 |
| TMDb | GET of an image | MediaBrowser.Providers/Plugins/Tmdb/TV/TmdbSeriesProvider.cs:456 |
| MusicBrainz | release by id | MediaBrowser.Providers/Plugins/MusicBrainz/MusicBrainzQueryExtensions.cs:62 |
| MusicBrainz | release group by id | MediaBrowser.Providers/Plugins/MusicBrainz/MusicBrainzQueryExtensions.cs:79 |
| MusicBrainz | artist by id | MediaBrowser.Providers/Plugins/MusicBrainz/MusicBrainzQueryExtensions.cs:96 |
| MusicBrainz | search of artists | MediaBrowser.Providers/Plugins/MusicBrainz/MusicBrainzQueryExtensions.cs:112 |
| MusicBrainz | search of releases | MediaBrowser.Providers/Plugins/MusicBrainz/MusicBrainzQueryExtensions.cs:127 |
| ListenBrainz | GET /similar-artists/json | MediaBrowser.Providers/Plugins/ListenBrainz/Api/ListenBrainzLabsClient.cs:64 |
| TheAudioDB | GET /album-mb.php | MediaBrowser.Providers/Plugins/AudioDb/AudioDbAlbumProvider.cs:191 |
| TheAudioDB | GET of an artist search | MediaBrowser.Providers/Plugins/AudioDb/AudioDbArtistProvider.cs:102 |
| TheAudioDB | GET of an artist by MusicBrainz id | MediaBrowser.Providers/Plugins/AudioDb/AudioDbArtistProvider.cs:318 |
| TheAudioDB | GET of an image | MediaBrowser.Providers/Plugins/AudioDb/AudioDbAlbumImageProvider.cs:104 |
| TheAudioDB | GET of an image | MediaBrowser.Providers/Plugins/AudioDb/AudioDbArtistImageProvider.cs:132 |
| OMDb | GET of a search | MediaBrowser.Providers/Plugins/Omdb/OmdbItemProvider.cs:137 |
| OMDb | GET of a movie or series by IMDb id | MediaBrowser.Providers/Plugins/Omdb/OmdbProvider.cs:335 |
| OMDb | GET of a season | MediaBrowser.Providers/Plugins/Omdb/OmdbProvider.cs:378 |
| OMDb | GET of an image | MediaBrowser.Providers/Plugins/Omdb/OmdbImageProvider.cs:72 |
| OMDb | GET of an image | MediaBrowser.Providers/Plugins/Omdb/OmdbItemProvider.cs:250 |
| GitHub | GET of a studio image | MediaBrowser.Providers/Plugins/StudioImages/StudiosImageProvider.cs:115 |
| GitHub | GET /thumbs.txt, the list of studios | MediaBrowser.Providers/Plugins/StudioImages/StudiosImageProvider.cs:135 |
| Schedules Direct | POST /schedules | src/Jellyfin.LiveTv/Listings/SchedulesDirect.cs:129 |
| Schedules Direct | POST /programs | src/Jellyfin.LiveTv/Listings/SchedulesDirect.cs:140 |
| Schedules Direct | POST /metadata/programs/ | src/Jellyfin.LiveTv/Listings/SchedulesDirect.cs:502 |
| Schedules Direct | GET /headends | src/Jellyfin.LiveTv/Listings/SchedulesDirect.cs:559 |
| Schedules Direct | POST /token | src/Jellyfin.LiveTv/Listings/SchedulesDirect.cs:775 |
| Schedules Direct | PUT /lineups/{id} | src/Jellyfin.LiveTv/Listings/SchedulesDirect.cs:801 |
| Schedules Direct | GET /lineups | src/Jellyfin.LiveTv/Listings/SchedulesDirect.cs:826 |
| Schedules Direct | GET /available/countries | src/Jellyfin.LiveTv/Listings/SchedulesDirect.cs:872 |
| Schedules Direct | GET /lineups/{id} | src/Jellyfin.LiveTv/Listings/SchedulesDirect.cs:1052 |
| XMLTV source | GET of the guide file | src/Jellyfin.LiveTv/Listings/XmlTvListingsProvider.cs:108 |
| M3U source | GET of the channel list | src/Jellyfin.LiveTv/TunerHosts/M3uParser.cs:65 |
| M3U source | HEAD of a stream, to learn its type | src/Jellyfin.LiveTv/TunerHosts/M3UTunerHost.cs:108 |
| M3U source | GET of a live stream (also of an HDHomeRun over HTTP) | src/Jellyfin.LiveTv/TunerHosts/SharedHttpStream.cs:59 |
| M3U source | GET of the stream being recorded | src/Jellyfin.LiveTv/IO/DirectRecorder.cs:85 |
| HDHomeRun tuner | GET /lineup.json | src/Jellyfin.LiveTv/TunerHosts/HdHomerun/HdHomerunHost.cs:77 |
| HDHomeRun tuner | GET /discover.json | src/Jellyfin.LiveTv/TunerHosts/HdHomerun/HdHomerunHost.cs:125 |
| HDHomeRun tuner | UDP broadcast on port 65001 | src/Jellyfin.LiveTv/TunerHosts/HdHomerun/HdHomerunHost.cs:500 |
| HDHomeRun tuner | TCP commands that start the stream | src/Jellyfin.LiveTv/TunerHosts/HdHomerun/HdHomerunUdpStream.cs:115 |
| Plugin repository | GET of the manifest of each repository | Emby.Server.Implementations/Updates/InstallationManager.cs:109 |
| Plugin repository | GET of a package | Emby.Server.Implementations/Updates/InstallationManager.cs:564 |
| Plugin repository | GET of the image of a plugin | Emby.Server.Implementations/Plugins/PluginManager.cs:463 |
| Remote metadata image URL | GET of an image at the address a metadata service gave | MediaBrowser.Providers/Manager/ProviderManager.cs:213 |
| Remote media source URL | GET of a remote media source, passed on to the client | Jellyfin.Api/Helpers/FileStreamResponseHelpers.cs:57 |
| Remote subtitle URL | GET of a remote subtitle | MediaBrowser.MediaEncoding/Subtitles/SubtitleEncoder.cs:176 |
| Remote subtitle URL | GET of a remote subtitle | MediaBrowser.MediaEncoding/Subtitles/SubtitleEncoder.cs:1023 |
| FFmpeg | FFprobe of a file | MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:550 |
| FFmpeg | extraction of an image | MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:803 |
| FFmpeg | extraction of images at an interval | MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:1066 |
| FFmpeg | version and features | MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:359 |
| FFmpeg | transcode | MediaBrowser.MediaEncoding/Transcoding/TranscodeManager.cs:492 |
| FFmpeg | extraction or conversion of subtitles | MediaBrowser.MediaEncoding/Subtitles/SubtitleEncoder.cs:898 |
| FFmpeg | extraction of attachments | MediaBrowser.MediaEncoding/Attachments/AttachmentExtractor.cs:172 |
| FFmpeg | recording of a channel | src/Jellyfin.LiveTv/IO/EncodedRecorder.cs:115 |
| FFmpeg | FFprobe of the keyframes | src/Jellyfin.MediaEncoding.Keyframes/FfProbe/FfProbeKeyframeExtractor.cs:23 |
| FFmpeg | measure of the loudness | Emby.Server.Implementations/ScheduledTasks/Tasks/AudioNormalizationTask.cs:246 |
| Configured post-processing command | the post-processing program the administrator chose for recordings | src/Jellyfin.LiveTv/Recordings/RecordingsManager.cs:828 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| jellyfin.db/Users | SQLite table, through Entity Framework Core | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:84 | entità | Jellyfin.Server.Implementations/Users/UserManager.cs::CreateUserAsync, Jellyfin.Server.Implementations/Users/UserManager.cs::UpdateUserAsync, Jellyfin.Server.Implementations/Users/UserManager.cs::DeleteUserAsync, Jellyfin.Server.Implementations/Users/UserManager.cs::ChangePassword, Jellyfin.Server.Implementations/Users/UserManager.cs::UpdatePolicyAsync, Jellyfin.Server.Implementations/Users/UserManager.cs::UpdateConfigurationAsync, Jellyfin.Server.Implementations/Users/UserManager.cs::InitializeAsync, Jellyfin.Server.Implementations/Users/UserManager.cs::RenameUser, Jellyfin.Server.Implementations/Users/UserManager.cs::AuthenticateUser, Jellyfin.Server.Implementations/Users/UserManager.cs::ClearProfileImageAsync | Jellyfin.Server.Implementations/Users/UserManager.cs::GetUsers, Jellyfin.Server.Implementations/Users/UserManager.cs::GetUserById, Jellyfin.Server.Implementations/Users/UserManager.cs::GetUserByName, Jellyfin.Server.Implementations/Users/UserManager.cs::AuthenticateUser, Jellyfin.Server.Implementations/Activity/ActivityManager.cs::GetPagedResultAsync |
| jellyfin.db/Permissions | SQLite table, owned by the user | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:74 | entità | Jellyfin.Server.Implementations/Users/UserManager.cs::UpdatePolicyAsync, Jellyfin.Server.Implementations/Users/UserManager.cs::UpdateUserAsync | Jellyfin.Server.Implementations/Users/UserManager.cs::GetUserById |
| jellyfin.db/Preferences | SQLite table, owned by the user | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:79 | entità | Jellyfin.Server.Implementations/Users/UserManager.cs::UpdateConfigurationAsync, Jellyfin.Server.Implementations/Users/UserManager.cs::UpdatePolicyAsync | Jellyfin.Server.Implementations/Users/UserManager.cs::GetUserById |
| jellyfin.db/AccessSchedules | SQLite table, owned by the user | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:29 | entità | Jellyfin.Server.Implementations/Users/UserManager.cs::UpdatePolicyAsync, Jellyfin.Server.Implementations/Users/UserManager.cs::UpdateUserAsync | Jellyfin.Server.Implementations/Users/UserManager.cs::GetUserById |
| jellyfin.db/ImageInfos | SQLite table, profile image of the user | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:59 | entità | Jellyfin.Server.Implementations/Users/UserManager.cs::UpdateUserAsync, Jellyfin.Server.Implementations/Users/UserManager.cs::ClearProfileImageAsync | Jellyfin.Server.Implementations/Users/UserManager.cs::GetUserById |
| jellyfin.db/Devices | SQLite table, copied in memory at start | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:44 | entità | Jellyfin.Server.Implementations/Devices/DeviceManager.cs::CreateDevice, Jellyfin.Server.Implementations/Devices/DeviceManager.cs::UpdateDevice, Jellyfin.Server.Implementations/Devices/DeviceManager.cs::DeleteDevice | Jellyfin.Server.Implementations/Devices/DeviceManager.cs::DeviceManager |
| jellyfin.db/DeviceOptions | SQLite table, copied in memory at start | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:49 | entità | Jellyfin.Server.Implementations/Devices/DeviceManager.cs::UpdateDeviceOptions | Jellyfin.Server.Implementations/Devices/DeviceManager.cs::DeviceManager, Jellyfin.Server.Implementations/Devices/DeviceManager.cs::UpdateDeviceOptions |
| jellyfin.db/ApiKeys | SQLite table | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:39 | entità | Jellyfin.Server.Implementations/Security/AuthenticationManager.cs::CreateApiKey, Jellyfin.Server.Implementations/Security/AuthenticationManager.cs::DeleteApiKey | Jellyfin.Server.Implementations/Security/AuthenticationManager.cs::GetApiKeys, Jellyfin.Server.Implementations/Security/AuthorizationContext.cs:195 |
| jellyfin.db/ActivityLogs | SQLite table | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:34 | entità | Jellyfin.Server.Implementations/Activity/ActivityManager.cs::CreateAsync, Jellyfin.Server.Implementations/Activity/ActivityManager.cs::CleanAsync | Jellyfin.Server.Implementations/Activity/ActivityManager.cs::GetPagedResultAsync |
| jellyfin.db/DisplayPreferences | SQLite table, with the home sections | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:54 | entità | Jellyfin.Server.Implementations/Users/DisplayPreferencesManager.cs::GetDisplayPreferences, Jellyfin.Server.Implementations/Users/DisplayPreferencesManager.cs::UpdateDisplayPreferences | Jellyfin.Server.Implementations/Users/DisplayPreferencesManager.cs::GetDisplayPreferences |
| jellyfin.db/ItemDisplayPreferences | SQLite table | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:64 | entità | Jellyfin.Server.Implementations/Users/DisplayPreferencesManager.cs::GetItemDisplayPreferences, Jellyfin.Server.Implementations/Users/DisplayPreferencesManager.cs::UpdateItemDisplayPreferences, Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs::DeleteItem | Jellyfin.Server.Implementations/Users/DisplayPreferencesManager.cs::GetItemDisplayPreferences, Jellyfin.Server.Implementations/Users/DisplayPreferencesManager.cs::ListItemDisplayPreferences |
| jellyfin.db/CustomItemDisplayPreferences | SQLite table | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:69 | entità | Jellyfin.Server.Implementations/Users/DisplayPreferencesManager.cs::SetCustomItemDisplayPreferences, Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs::DeleteItem | Jellyfin.Server.Implementations/Users/DisplayPreferencesManager.cs::ListCustomItemDisplayPreferences |
| jellyfin.db/BaseItems | SQLite table, every item of the library | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:114 | entità | Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs::SaveItems, Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs::DeleteItem | Jellyfin.Server.Implementations/Item/BaseItemRepository.Querying.cs::GetItems, Jellyfin.Server.Implementations/Item/BaseItemRepository.Querying.cs::GetItemList, Jellyfin.Server.Implementations/Item/BaseItemRepository.Querying.cs::GetItemIdsList, Jellyfin.Server.Implementations/Item/BaseItemRepository.Querying.cs::RetrieveItem, Jellyfin.Server.Implementations/Item/NextUpService.cs::GetNextUpEpisodesBatch, Jellyfin.Server.Implementations/Item/ItemCountService.cs::GetItemCounts, Emby.Server.Implementations/Library/Search/SqlSearchProvider.cs:118 |
| jellyfin.db/AncestorIds | SQLite table | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:104 | entità | Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs:461, Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs::DeleteItem | Jellyfin.Server.Implementations/Item/BaseItemRepository.QueryBuilding.cs:658, Jellyfin.Server.Implementations/Item/BaseItemRepository.TranslateQuery.cs:1097 |
| jellyfin.db/BaseItemProviders | SQLite table, external ids | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:154 | entità | Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs:483 | Jellyfin.Server.Implementations/Item/BaseItemMapper.cs |
| jellyfin.db/BaseItemImageInfos | SQLite table | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:159 | entità | Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs::SaveImagesAsync, Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs:352 | Jellyfin.Server.Implementations/Item/BaseItemMapper.cs:218 |
| jellyfin.db/BaseItemMetadataFields | SQLite table, locked fields | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:164 | entità | Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs:357 | Jellyfin.Server.Implementations/Item/BaseItemMapper.cs |
| jellyfin.db/BaseItemTrailerTypes | SQLite table | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:169 | entità | Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs::SaveItems | Jellyfin.Server.Implementations/Item/BaseItemMapper.cs |
| jellyfin.db/ItemValues | SQLite tables ItemValues and ItemValuesMap: genres, studios, tags, artists | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:124, src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:129 | entità | Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs:388, Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs::UpdateInheritedValues | Jellyfin.Server.Implementations/Item/BaseItemRepository.ByName.cs:164, Jellyfin.Server.Implementations/Item/BaseItemRepository.Querying.cs::GetQueryFiltersLegacy |
| jellyfin.db/LinkedChildren | SQLite table, items of collections and playlists, alternate versions | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:149 | entità | Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs:639, Jellyfin.Server.Implementations/Item/LinkedChildrenService.cs::UpsertLinkedChild, Jellyfin.Server.Implementations/Item/LinkedChildrenService.cs::RerouteLinkedChildren | Jellyfin.Server.Implementations/Item/LinkedChildrenService.cs::GetLinkedChildrenIds, Emby.Server.Implementations/Library/UserDataManager.cs:305 |
| jellyfin.db/UserData | SQLite table | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:99 | entità | Emby.Server.Implementations/Library/UserDataManager.cs::SaveUserData, Emby.Server.Implementations/Library/UserDataManager.cs::ResetPlaybackStreamSelections, Emby.Server.Implementations/ScheduledTasks/Tasks/CleanupUserDataTask.cs::ExecuteAsync, Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs::ReattachUserDataAsync, Jellyfin.Server.Implementations/Item/ItemPersistenceService.cs::DeleteItem | Emby.Server.Implementations/Library/UserDataManager.cs::GetUserData, Jellyfin.Server.Implementations/Item/NextUpService.cs::GetNextUpEpisodesBatch |
| jellyfin.db/Chapters | SQLite table | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:119 | entità | Jellyfin.Server.Implementations/Item/ChapterRepository.cs::SaveChapters, Jellyfin.Server.Implementations/Item/ChapterRepository.cs::DeleteChaptersAsync | Jellyfin.Server.Implementations/Item/ChapterRepository.cs::GetChapters, Jellyfin.Server.Implementations/Item/ChapterRepository.cs::GetChapter |
| jellyfin.db/MediaStreamInfos | SQLite table | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:134 | entità | Jellyfin.Server.Implementations/Item/MediaStreamRepository.cs::SaveMediaStreams | Jellyfin.Server.Implementations/Item/MediaStreamRepository.cs::GetMediaStreams, Jellyfin.Server.Implementations/Item/MediaStreamRepository.cs::GetMediaStreamLanguages |
| jellyfin.db/AttachmentStreamInfos | SQLite table | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:109 | entità | Jellyfin.Server.Implementations/Item/MediaAttachmentRepository.cs::SaveMediaAttachments | Jellyfin.Server.Implementations/Item/MediaAttachmentRepository.cs::GetMediaAttachments |
| jellyfin.db/Peoples | SQLite table | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:139 | entità | Jellyfin.Server.Implementations/Item/PeopleRepository.cs::UpdatePeople, Jellyfin.Server.Implementations/Item/PeopleRepository.cs::DeleteOrphanedCredits, Emby.Server.Implementations/ScheduledTasks/Tasks/PeopleValidationTask.cs::ExecuteAsync | Jellyfin.Server.Implementations/Item/PeopleRepository.cs::GetPeople, Jellyfin.Server.Implementations/Item/PeopleRepository.cs::GetPeopleNames |
| jellyfin.db/PeopleBaseItemMap | SQLite table | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:144 | entità | Jellyfin.Server.Implementations/Item/PeopleRepository.cs::UpdatePeople, Emby.Server.Implementations/ScheduledTasks/Tasks/PeopleValidationTask.cs::ExecuteAsync | Jellyfin.Server.Implementations/Item/PeopleRepository.cs::GetPeopleByItems, Jellyfin.Server.Implementations/Item/PeopleRepository.cs::GetPeopleNamesByItems |
| jellyfin.db/KeyframeData | SQLite table | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:174 | entità | Jellyfin.Server.Implementations/Item/KeyframeRepository.cs::SaveKeyframeDataAsync, Jellyfin.Server.Implementations/Item/KeyframeRepository.cs::DeleteKeyframeDataAsync | Jellyfin.Server.Implementations/Item/KeyframeRepository.cs::GetKeyframeData |
| jellyfin.db/MediaSegments | SQLite table | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:94 | entità | Jellyfin.Server.Implementations/MediaSegments/MediaSegmentManager.cs::CreateSegmentAsync, Jellyfin.Server.Implementations/MediaSegments/MediaSegmentManager.cs::DeleteSegmentAsync, Jellyfin.Server.Implementations/MediaSegments/MediaSegmentManager.cs::DeleteSegmentsAsync, Jellyfin.Server.Implementations/MediaSegments/MediaSegmentManager.cs::RunSegmentPluginProviders | Jellyfin.Server.Implementations/MediaSegments/MediaSegmentManager.cs::GetSegmentsAsync |
| jellyfin.db/TrickplayInfos | SQLite table | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:89 | entità | Jellyfin.Server.Implementations/Trickplay/TrickplayManager.cs::SaveTrickplayInfo, Jellyfin.Server.Implementations/Trickplay/TrickplayManager.cs::DeleteTrickplayDataAsync | Jellyfin.Server.Implementations/Trickplay/TrickplayManager.cs::GetTrickplayResolutions, Jellyfin.Server.Implementations/Trickplay/TrickplayManager.cs::GetTrickplayItemsAsync |
| configuration folder | XML files system.xml, network.xml, encoding.xml, livetv.xml, branding.xml, metadata.xml, xbmcmetadata.xml, database.xml and logging files | Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs:67 | filesystem | Emby.Server.Implementations/AppBase/BaseConfigurationManager.cs::SaveConfiguration, Jellyfin.Server/Helpers/StartupHelpers.cs::InitLoggingConfigFile | Emby.Server.Implementations/AppBase/BaseConfigurationManager.cs::GetConfiguration, Jellyfin.Server/Program.cs:408 |
| log folder | daily log files, FFmpeg logs, client logs | Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs:64, Jellyfin.Server/Resources/Configuration/logging.json:27 | filesystem | MediaBrowser.MediaEncoding/Transcoding/TranscodeManager.cs:466, MediaBrowser.Controller/ClientEvent/ClientEventLogger.cs::WriteDocumentAsync, Emby.Server.Implementations/ScheduledTasks/Tasks/DeleteLogFileTask.cs::ExecuteAsync | Jellyfin.Api/Controllers/SystemController.cs::GetServerLogs, Jellyfin.Api/Controllers/SystemController.cs::GetLogFile, Jellyfin.Server/ServerSetupApp/SetupServer.cs::RunAsync |
| cache folder | cached answers and resized images | Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs:73 | filesystem | src/Jellyfin.Drawing/ImageProcessor.cs::ProcessImage, src/Jellyfin.LiveTv/Listings/XmlTvListingsProvider.cs:68, MediaBrowser.Providers/Plugins/Omdb/OmdbProvider.cs:392, MediaBrowser.Providers/Plugins/AudioDb/AudioDbAlbumProvider.cs:192, Emby.Server.Implementations/Library/SimilarItems/SimilarItemsManager.cs::SaveSimilarItemsCacheAsync, Emby.Server.Implementations/ScheduledTasks/Tasks/DeleteCacheFileTask.cs::ExecuteAsync | src/Jellyfin.Drawing/ImageProcessor.cs::ProcessImage, src/Jellyfin.LiveTv/Listings/XmlTvListingsProvider.cs:68, MediaBrowser.Providers/Plugins/Omdb/OmdbProvider.cs:247, MediaBrowser.Providers/Plugins/AudioDb/AudioDbAlbumProvider.cs:72, Emby.Server.Implementations/Library/SimilarItems/SimilarItemsManager.cs::TryReadSimilarItemsCacheAsync |
| transcode folder | segments and temporary streams | MediaBrowser.MediaEncoding/Transcoding/TranscodeManager.cs:720 | filesystem | MediaBrowser.MediaEncoding/Transcoding/TranscodeManager.cs::StartFfMpeg, src/Jellyfin.LiveTv/TunerHosts/HdHomerun/HdHomerunUdpStream.cs::StartStreaming, src/Jellyfin.LiveTv/TunerHosts/SharedHttpStream.cs, Emby.Server.Implementations/ScheduledTasks/Tasks/DeleteTranscodeFileTask.cs::ExecuteAsync | Jellyfin.Api/Controllers/DynamicHlsController.cs::GetHlsVideoSegment, Jellyfin.Api/Controllers/HlsSegmentController.cs::GetHlsVideoSegmentLegacy |
| extracted subtitles and attachments | data/subtitles and data/attachments | Emby.Server.Implementations/Library/PathManager.cs:39, Emby.Server.Implementations/Library/PathManager.cs:41 | filesystem | MediaBrowser.MediaEncoding/Subtitles/SubtitleEncoder.cs::ExtractAllExtractableSubtitles, MediaBrowser.MediaEncoding/Attachments/AttachmentExtractor.cs::ExtractAllAttachments | MediaBrowser.MediaEncoding/Subtitles/SubtitleEncoder.cs::GetSubtitles, MediaBrowser.MediaEncoding/Attachments/AttachmentExtractor.cs::GetAttachment |
| trickplay folder | data/trickplay, or beside the media | Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs:79 | filesystem | Jellyfin.Server.Implementations/Trickplay/TrickplayManager.cs::CreateTiles, Jellyfin.Server.Implementations/Trickplay/TrickplayManager.cs::MoveGeneratedTrickplayDataAsync | Jellyfin.Api/Controllers/TrickplayController.cs::GetTrickplayTileImage |
| metadata folder | downloaded images and metadata | Emby.Server.Implementations/ServerApplicationPaths.cs:95 | filesystem | MediaBrowser.Providers/Manager/ImageSaver.cs::SaveImage | src/Jellyfin.Drawing/ImageProcessor.cs::ProcessImage |
| media folders | the person's media, with NFO files, images, subtitles and lyrics beside them | MediaBrowser.Controller/Entities/CollectionFolder.cs | filesystem | MediaBrowser.XbmcMetadata/Savers/BaseNfoSaver.cs::SaveAsync, MediaBrowser.Providers/Subtitles/SubtitleManager.cs::TrySaveToFiles, MediaBrowser.Providers/Lyric/LyricManager.cs:446, MediaBrowser.Providers/Manager/ImageSaver.cs::SaveImage, Emby.Server.Implementations/Library/LibraryManager.cs::DeleteItem | MediaBrowser.Controller/Entities/Folder.cs::GetFileSystemChildren, Jellyfin.Api/Helpers/FileStreamResponseHelpers.cs::GetStaticFileResult, MediaBrowser.Providers/Lyric/LyricManager.cs:283, MediaBrowser.LocalMetadata/Images/LocalImageProvider.cs::GetImages |
| library definitions folder | root/default/{library} with options.xml and shortcuts | Emby.Server.Implementations/ServerApplicationPaths.cs:50, MediaBrowser.Controller/Entities/CollectionFolder.cs:164 | filesystem | Emby.Server.Implementations/Library/LibraryManager.cs::AddVirtualFolder, Emby.Server.Implementations/Library/LibraryManager.cs::RemoveVirtualFolder, MediaBrowser.Controller/Entities/CollectionFolder.cs::SaveLibraryOptions | MediaBrowser.Controller/Entities/CollectionFolder.cs::GetLibraryOptions, Emby.Server.Implementations/Library/LibraryManager.cs::GetVirtualFolders |
| playlist and collection folders | data/playlists and data/collections | Emby.Server.Implementations/Playlists/PlaylistManager.cs:137, Emby.Server.Implementations/Collections/CollectionManager.cs:180 | filesystem | Emby.Server.Implementations/Playlists/PlaylistManager.cs::SavePlaylistFile, Emby.Server.Implementations/Playlists/PlaylistManager.cs::CreatePlaylist, Emby.Server.Implementations/Collections/CollectionManager.cs::CreateCollectionAsync | MediaBrowser.LocalMetadata/Parsers/PlaylistXmlParser.cs, MediaBrowser.LocalMetadata/Parsers/BoxSetXmlParser.cs |
| plugins folder | plugin assemblies, manifests and configurations | Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs:58 | filesystem | Emby.Server.Implementations/Updates/InstallationManager.cs:615, Emby.Server.Implementations/Plugins/PluginManager.cs::SaveManifest, MediaBrowser.Common/Plugins/BasePluginOfT.cs:150 | Emby.Server.Implementations/Plugins/PluginManager.cs::LoadFromAssemblyPath, Jellyfin.Api/Controllers/PluginsController.cs::GetPluginImage |
| backup folder | data/backups/*.zip | Emby.Server.Implementations/AppBase/BaseApplicationPaths.cs:82 | filesystem | Jellyfin.Server.Implementations/FullSystemBackup/BackupService.cs::CreateBackupAsync | Jellyfin.Server.Implementations/FullSystemBackup/BackupService.cs::RestoreBackupAsync, Jellyfin.Server.Implementations/FullSystemBackup/BackupService.cs::EnumerateBackups, Jellyfin.Server.Implementations/FullSystemBackup/BackupService.cs::GetBackupManifest |
| task files | config/ScheduledTasks triggers and data/ScheduledTasks results | Emby.Server.Implementations/ScheduledTasks/ScheduledTaskWorker.cs:405, Emby.Server.Implementations/ScheduledTasks/ScheduledTaskWorker.cs:414 | filesystem | Emby.Server.Implementations/ScheduledTasks/ScheduledTaskWorker.cs:125, Emby.Server.Implementations/ScheduledTasks/ScheduledTaskWorker.cs:491 | Emby.Server.Implementations/ScheduledTasks/ScheduledTaskWorker.cs:89, Emby.Server.Implementations/ScheduledTasks/ScheduledTaskWorker.cs::LoadTriggerSettings |
| timer files | data/livetv/timers.json and data/livetv/seriestimers.json | src/Jellyfin.LiveTv/Timers/TimerManager.cs:25, src/Jellyfin.LiveTv/Timers/SeriesTimerManager.cs:16 | filesystem | src/Jellyfin.LiveTv/Timers/ItemDataProvider.cs:74 | src/Jellyfin.LiveTv/Timers/ItemDataProvider.cs:51 |
| recordings folder | recorded programmes | src/Jellyfin.LiveTv/Recordings/RecordingsManager.cs:106 | filesystem | src/Jellyfin.LiveTv/IO/DirectRecorder.cs:91, src/Jellyfin.LiveTv/IO/EncodedRecorder.cs:115, src/Jellyfin.LiveTv/Recordings/RecordingsMetadataManager.cs::SaveRecordingMetadata | Jellyfin.Api/Controllers/LiveTvController.cs::GetLiveRecordingFile |
| password reset files | passwordreset*.json in the program data folder | Jellyfin.Server.Implementations/Users/DefaultPasswordResetProvider.cs:24 | filesystem | Jellyfin.Server.Implementations/Users/DefaultPasswordResetProvider.cs:116, Jellyfin.Server.Implementations/Users/DefaultPasswordResetProvider.cs:79 | Jellyfin.Server.Implementations/Users/DefaultPasswordResetProvider.cs:58 |
| quick connect requests | memory, expires | Emby.Server.Implementations/QuickConnect/QuickConnectManager.cs:33 | entità | Emby.Server.Implementations/QuickConnect/QuickConnectManager.cs::TryConnect, Emby.Server.Implementations/QuickConnect/QuickConnectManager.cs::AuthorizeRequest | Emby.Server.Implementations/QuickConnect/QuickConnectManager.cs::CheckRequestStatus, Emby.Server.Implementations/QuickConnect/QuickConnectManager.cs::GetAuthorizedRequest |
| active sessions | memory | Emby.Server.Implementations/Session/SessionManager.cs:158 | entità | Emby.Server.Implementations/Session/SessionManager.cs::LogSessionActivity, Emby.Server.Implementations/Session/SessionManager.cs::OnPlaybackStart | Emby.Server.Implementations/Session/SessionManager.cs::GetSession |
| SyncPlay groups | memory | Emby.Server.Implementations/SyncPlay/SyncPlayManager.cs | entità | Emby.Server.Implementations/SyncPlay/SyncPlayManager.cs::NewGroup, Emby.Server.Implementations/SyncPlay/SyncPlayManager.cs::LeaveGroup | Emby.Server.Implementations/SyncPlay/SyncPlayManager.cs::ListGroups, Emby.Server.Implementations/SyncPlay/SyncPlayManager.cs::HandleRequest |
| jellyfin.db/ItemValuesMap | SQLite table, through Entity Framework Core | src/Jellyfin.Database/Jellyfin.Database.Implementations/JellyfinDbContext.cs:124 | entità |  |  |

## 13. Configuration

| kind | declared_in | key | reads |
| --- | --- | --- | --- |
| environment, or --datadir | Jellyfin.Server/Helpers/StartupHelpers.cs:85 | JELLYFIN_DATA_DIR | Jellyfin.Server/Helpers/StartupHelpers.cs:85 |
| environment, or --configdir | Jellyfin.Server/Helpers/StartupHelpers.cs:90 | JELLYFIN_CONFIG_DIR | Jellyfin.Server/Helpers/StartupHelpers.cs:90 |
| environment, or --cachedir | Jellyfin.Server/Helpers/StartupHelpers.cs:106 | JELLYFIN_CACHE_DIR | Jellyfin.Server/Helpers/StartupHelpers.cs:106 |
| environment, or --webdir | Jellyfin.Server/Helpers/StartupHelpers.cs:119 | JELLYFIN_WEB_DIR | Jellyfin.Server/Helpers/StartupHelpers.cs:119 |
| environment, or --logdir; set by the program for the logging configuration | Jellyfin.Server/Helpers/StartupHelpers.cs:125, Jellyfin.Server/Program.cs:93 | JELLYFIN_LOG_DIR | Jellyfin.Server/Helpers/StartupHelpers.cs:125, Jellyfin.Server/Resources/Configuration/logging.json:27 |
| environment | Jellyfin.Server/Program.cs:184 | JELLYFIN_ENABLE_IIS | Jellyfin.Server/Program.cs:184 |
| environment | src/Jellyfin.Extensions/StringExtensions.cs:16 | JELLYFIN_TRANSLITERATOR_ID | src/Jellyfin.Extensions/StringExtensions.cs:16 |
| environment | Jellyfin.Server/Helpers/StartupHelpers.cs:160 | XDG_CACHE_HOME | Jellyfin.Server/Helpers/StartupHelpers.cs:160 |
| environment | Jellyfin.Server/Helpers/StartupHelpers.cs:188 | XDG_RUNTIME_DIR | Jellyfin.Server/Helpers/StartupHelpers.cs:188 |
| environment | src/Jellyfin.Database/Jellyfin.Database.Providers.Sqlite/SqliteDatabaseProvider.cs:204 | SQLITE_TMPDIR | src/Jellyfin.Database/Jellyfin.Database.Providers.Sqlite/SqliteDatabaseProvider.cs:204 |
| startup configuration: JELLYFIN_HOSTWEBCLIENT, or --nowebclient | MediaBrowser.Controller/Extensions/ConfigurationExtensions.cs:25, Emby.Server.Implementations/ConfigurationOptions.cs:16 | hostwebclient | Jellyfin.Server/Startup.cs:202, Jellyfin.Server/Program.cs:120, Jellyfin.Server/Program.cs:400 |
| startup configuration | MediaBrowser.Controller/Extensions/ConfigurationExtensions.cs:15, Emby.Server.Implementations/ConfigurationOptions.cs:17 | DefaultRedirectPath | Jellyfin.Api/Middleware/BaseUrlRedirectionMiddleware.cs |
| startup configuration: JELLYFIN_PublishedServerUrl, or --published-server-url | MediaBrowser.Controller/Extensions/ConfigurationExtensions.cs:20 | PublishedServerUrl | Emby.Server.Implementations/ApplicationHost.cs:191, src/Jellyfin.Networking/Manager/NetworkManager.cs:479 |
| startup configuration | MediaBrowser.Controller/Extensions/ConfigurationExtensions.cs:30, Emby.Server.Implementations/ConfigurationOptions.cs:18 | FFmpeg:probesize | MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:437, MediaBrowser.Controller/MediaEncoding/EncodingHelper.cs:7352 |
| startup configuration | MediaBrowser.Controller/Extensions/ConfigurationExtensions.cs:40, Emby.Server.Implementations/ConfigurationOptions.cs:19 | FFmpeg:analyzeduration | MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:436, MediaBrowser.Controller/MediaEncoding/EncodingHelper.cs:7336 |
| startup configuration: JELLYFIN_FFMPEG__NOVALIDATION | MediaBrowser.Controller/Extensions/ConfigurationExtensions.cs:35, Emby.Server.Implementations/ConfigurationOptions.cs:22 | FFmpeg:novalidation | MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:182 |
| startup configuration | MediaBrowser.Controller/Extensions/ConfigurationExtensions.cs:45, Emby.Server.Implementations/ConfigurationOptions.cs:23 | FFmpeg:imgExtractPerfTradeoff | MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:688 |
| startup configuration: JELLYFIN_FFMPEG, or --ffmpeg | MediaBrowser.Controller/Extensions/ConfigurationExtensions.cs:50 | ffmpeg | MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:127 |
| startup configuration | MediaBrowser.Controller/Extensions/ConfigurationExtensions.cs:55, Emby.Server.Implementations/ConfigurationOptions.cs:20 | kestrel:socket | Jellyfin.Server/Extensions/WebHostBuilderExtensions.cs:122, Jellyfin.Server/Program.cs:237 |
| startup configuration | MediaBrowser.Controller/Extensions/ConfigurationExtensions.cs:60 | kestrel:socketPath | Jellyfin.Server/Helpers/StartupHelpers.cs:182 |
| startup configuration | MediaBrowser.Controller/Extensions/ConfigurationExtensions.cs:65 | kestrel:socketPermissions | Jellyfin.Server/Helpers/StartupHelpers.cs:212 |
| startup configuration; only its accessor names it | MediaBrowser.Controller/Extensions/ConfigurationExtensions.cs:70, Emby.Server.Implementations/ConfigurationOptions.cs:21 | sqlite:cacheSize | MediaBrowser.Controller/Extensions/ConfigurationExtensions.cs:148 |
| startup configuration, or --nonetchange | MediaBrowser.Controller/Extensions/ConfigurationExtensions.cs:75, Emby.Server.Implementations/ConfigurationOptions.cs:24 | DetectNetworkChange | src/Jellyfin.Networking/Manager/NetworkManager.cs:93 |
| server configuration (system.xml) | MediaBrowser.Model/Configuration/ServerConfiguration.cs:70 | EnableMetrics | Jellyfin.Server/Startup.cs:242, Emby.Server.Implementations/ApplicationHost.cs:471 |
| server configuration (system.xml) | MediaBrowser.Model/Configuration/ServerConfiguration.cs:83 | QuickConnectAvailable | Emby.Server.Implementations/QuickConnect/QuickConnectManager.cs:58 |
| server configuration (system.xml), 60 seconds | MediaBrowser.Model/Configuration/ServerConfiguration.cs:172 | LibraryMonitorDelay | Emby.Server.Implementations/IO/FileRefresher.cs:79 |
| server configuration (system.xml) | MediaBrowser.Model/Configuration/ServerConfiguration.cs:215 | PluginRepositories | Emby.Server.Implementations/Updates/InstallationManager.cs:180, Jellyfin.Api/Controllers/PackageController.cs:167 |
| server configuration (system.xml) | Emby.Server.Implementations/ApplicationHost.cs:445 | IsStartupWizardCompleted | Emby.Server.Implementations/ApplicationHost.cs:445, Jellyfin.Server/Migrations/JellyfinMigrationService.cs:99 |
| network configuration (network.xml), 8096 | Emby.Server.Implementations/ApplicationHost.cs:477 | InternalHttpPort | Emby.Server.Implementations/ApplicationHost.cs:477, Jellyfin.Server/ServerSetupApp/SetupServer.cs:124 |
| network configuration (network.xml), 8920 | Emby.Server.Implementations/ApplicationHost.cs:478 | InternalHttpsPort | Emby.Server.Implementations/ApplicationHost.cs:478 |
| network configuration (network.xml) | Emby.Server.Implementations/ApplicationHost.cs:487 | CertificatePath | Emby.Server.Implementations/ApplicationHost.cs:487 |
| network configuration (network.xml) | Jellyfin.Server/Startup.cs:177 | BaseUrl | Jellyfin.Server/Startup.cs:177 |
| encoding configuration (encoding.xml) | MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:195 | EncoderAppPath | MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:195 |
| live TV configuration (livetv.xml) | src/Jellyfin.LiveTv/Recordings/RecordingsManager.cs:110 | RecordingPath | src/Jellyfin.LiveTv/Recordings/RecordingsManager.cs:110 |
| database configuration (database.xml), Jellyfin-SQLite by default | Jellyfin.Server.Implementations/Extensions/ServiceCollectionExtensions.cs:99 | DatabaseType | Jellyfin.Server.Implementations/Extensions/ServiceCollectionExtensions.cs:99 |
| logging.default.json and logging.json | Jellyfin.Server/Resources/Configuration/logging.json:2 | Serilog | Jellyfin.Server/Helpers/StartupHelpers.cs:265 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | whole_system | runner | scope | configured_in | needs | note | in_daodan | targets | from_docs | evidence | shell | env | also_in | before | port | port_in | surface | launcher | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests |  |  |  | . | dotnet, test, Jellyfin.slnx, --configuration, Release, --collect:"XPlat Code Coverage", --settings, tests/coverletArgs.runsettings, --verbosity, minimal | ci | dichiarato | .github/workflows/ci-tests.yml:31 | dotnet test Jellyfin.slnx | Runs the seventeen test projects with coverage, on Linux, macOS and Windows. | yes | xunit | integration | tests/coverletArgs.runsettings:6 | `{"tools": [{"name": "dotnet 10.0.x", "at": ".github/workflows/ci-tests.yml:27"}], "files": [{"name": "tests/coverletArgs.runsettings", "at": ".github/workflows/ci-tests.yml:34"}]}` | Sixteen projects are unit tests; Jellyfin.Server.Integration.Tests starts the server in process, with FFmpeg validation off. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | Jellyfin.Server.Integration.Tests |  |  | . | dotnet, test, tests/Jellyfin.Server.Integration.Tests/Jellyfin.Server.Integration.Tests.csproj, -c, Release, --filter, Jellyfin.Server.Integration.Tests.OpenApiSpecTests | ci | dichiarato | .github/workflows/openapi-generate.yml:36 | dotnet test tests/Jellyfin.Server.Integration.Tests | Runs the one test that writes the OpenAPI document of the server. |  | xunit | integration |  | `{"tools": [{"name": "dotnet 10.0.x", "at": ".github/workflows/openapi-generate.yml:33"}]}` | Its product, openapi.json, is what the OpenAPI workflows compare and publish. | not measured | Jellyfin.Server, Jellyfin.Api |  |  |  |  |  |  |  |  |  |  |  |
| tests | Jellyfin.Api.Tests |  |  | . | dotnet, test, ${workspaceFolder}/tests/Jellyfin.Api.Tests/Jellyfin.Api.Tests.csproj | project | dichiarato | .vscode/tasks.json:20 | Jellyfin.Api.Tests.csproj | The editor task that runs the tests of the API. |  | xunit | unit |  |  |  | not measured | Jellyfin.Api |  |  |  |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | dotnet, test | project | dichiarato | README.md:156 | `dotnet test` | Runs every test project of the solution. | yes | xunit | integration |  |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |
| tests | Jellyfin.Common.Tests |  |  | tests/Jellyfin.Common.Tests | dotnet, test | convention | dichiarato | tests/Jellyfin.Common.Tests/Jellyfin.Common.Tests.csproj:11 | xunit.v3 | Tests of MediaBrowser.Common and of the external id parsers. |  | xunit | unit |  |  |  | not measured | MediaBrowser.Common |  | tests/Jellyfin.Common.Tests/Crc32Tests.cs:10 |  |  |  |  |  |  |  |  |  |
| tests | Jellyfin.Controller.Tests |  |  | tests/Jellyfin.Controller.Tests | dotnet, test | convention | dichiarato | tests/Jellyfin.Controller.Tests/Jellyfin.Controller.Tests.csproj:12 | xunit.v3 | Tests of MediaBrowser.Controller. |  | xunit | unit |  |  |  | not measured | MediaBrowser.Controller |  | tests/Jellyfin.Controller.Tests/BaseItemManagerTests.cs:14 |  |  |  |  |  |  |  |  |  |
| tests | Jellyfin.Drawing.Skia.Tests |  |  | tests/Jellyfin.Drawing.Skia.Tests | dotnet, test | convention | dichiarato | tests/Jellyfin.Drawing.Skia.Tests/Jellyfin.Drawing.Skia.Tests.csproj:11 | xunit.v3 | Tests of the Skia encoder. |  | xunit | unit |  |  |  | not measured | Jellyfin.Drawing.Skia |  | tests/Jellyfin.Drawing.Skia.Tests/SkiaEncoderResizeTests.cs:59 |  |  |  |  |  |  |  |  |  |
| tests | Jellyfin.Extensions.Tests |  |  | tests/Jellyfin.Extensions.Tests | dotnet, test | convention | dichiarato | tests/Jellyfin.Extensions.Tests/Jellyfin.Extensions.Tests.csproj:9 | xunit.v3 | Tests of Jellyfin.Extensions. |  | xunit | unit |  |  |  | not measured | Jellyfin.Extensions |  | tests/Jellyfin.Extensions.Tests/CopyToExtensionsTests.cs:20 |  |  |  |  |  |  |  |  |  |
| tests | Jellyfin.LiveTv.Tests |  |  | tests/Jellyfin.LiveTv.Tests | dotnet, test | convention | dichiarato | tests/Jellyfin.LiveTv.Tests/Jellyfin.LiveTv.Tests.csproj:18 | xunit.v3 | Tests of Jellyfin.LiveTv. |  | xunit | unit |  |  |  | not measured | Jellyfin.LiveTv |  | tests/Jellyfin.LiveTv.Tests/HdHomerunHostTests.cs:47 |  |  |  |  |  |  |  |  |  |
| tests | Jellyfin.MediaEncoding.Hls.Tests |  |  | tests/Jellyfin.MediaEncoding.Hls.Tests | dotnet, test | convention | dichiarato | tests/Jellyfin.MediaEncoding.Hls.Tests/Jellyfin.MediaEncoding.Hls.Tests.csproj:9 | xunit.v3 | Tests of the HLS playlist generator. |  | xunit | unit |  |  |  | not measured | Jellyfin.MediaEncoding.Hls |  | tests/Jellyfin.MediaEncoding.Hls.Tests/Playlist/DynamicHlsPlaylistGeneratorTests.cs:10 |  |  |  |  |  |  |  |  |  |
| tests | Jellyfin.MediaEncoding.Keyframes.Tests |  |  | tests/Jellyfin.MediaEncoding.Keyframes.Tests | dotnet, test | convention | dichiarato | tests/Jellyfin.MediaEncoding.Keyframes.Tests/Jellyfin.MediaEncoding.Keyframes.Tests.csproj:9 | xunit.v3 | Tests of the keyframe extractors. |  | xunit | unit |  |  |  | not measured | Jellyfin.MediaEncoding.Keyframes |  | tests/Jellyfin.MediaEncoding.Keyframes.Tests/FfProbe/FfProbeKeyframeExtractorTests.cs:9 |  |  |  |  |  |  |  |  |  |
| tests | Jellyfin.MediaEncoding.Tests |  |  | tests/Jellyfin.MediaEncoding.Tests | dotnet, test | convention | dichiarato | tests/Jellyfin.MediaEncoding.Tests/Jellyfin.MediaEncoding.Tests.csproj:22 | xunit.v3 | Tests of MediaBrowser.MediaEncoding. |  | xunit | unit |  |  |  | not measured | MediaBrowser.MediaEncoding |  | tests/Jellyfin.MediaEncoding.Tests/Encoder/ApplePlatformHelperTests.cs:11 |  |  |  |  |  |  |  |  |  |
| tests | Jellyfin.Model.Tests |  |  | tests/Jellyfin.Model.Tests | dotnet, test | convention | dichiarato | tests/Jellyfin.Model.Tests/Jellyfin.Model.Tests.csproj:10 | xunit.v3 | Tests of MediaBrowser.Model. |  | xunit | unit |  |  |  | not measured | MediaBrowser.Model |  | tests/Jellyfin.Model.Tests/Cryptography/PasswordHashTests.cs:10 |  |  |  |  |  |  |  |  |  |
| tests | Jellyfin.Naming.Tests |  |  | tests/Jellyfin.Naming.Tests | dotnet, test | convention | dichiarato | tests/Jellyfin.Naming.Tests/Jellyfin.Naming.Tests.csproj:12 | xunit.v3 | Tests of Emby.Naming. |  | xunit | unit |  |  |  | not measured | Emby.Naming |  | tests/Jellyfin.Naming.Tests/AudioBook/AudioBookFileInfoTests.cs:8 |  |  |  |  |  |  |  |  |  |
| tests | Jellyfin.Networking.Tests |  |  | tests/Jellyfin.Networking.Tests | dotnet, test | convention | dichiarato | tests/Jellyfin.Networking.Tests/Jellyfin.Networking.Tests.csproj:11 | xunit.v3 | Tests of Jellyfin.Networking. |  | xunit | unit |  |  |  | not measured | Jellyfin.Networking |  | tests/Jellyfin.Networking.Tests/Configuration/NetworkConfigurationTests.cs:8 |  |  |  |  |  |  |  |  |  |
| tests | Jellyfin.Providers.Tests |  |  | tests/Jellyfin.Providers.Tests | dotnet, test | convention | dichiarato | tests/Jellyfin.Providers.Tests/Jellyfin.Providers.Tests.csproj:19 | xunit.v3 | Tests of MediaBrowser.Providers. |  | xunit | unit |  |  |  | not measured | MediaBrowser.Providers |  | tests/Jellyfin.Providers.Tests/Books/ComicBookInfoProviderTests.cs:35 |  |  |  |  |  |  |  |  |  |
| tests | Jellyfin.Server.Implementations.Tests |  |  | tests/Jellyfin.Server.Implementations.Tests | dotnet, test | convention | dichiarato | tests/Jellyfin.Server.Implementations.Tests/Jellyfin.Server.Implementations.Tests.csproj:21 | xunit.v3 | Tests of Emby.Server.Implementations and of Jellyfin.Server.Implementations. |  | xunit | unit |  |  |  | not measured | Emby.Server.Implementations, Jellyfin.Server.Implementations |  | tests/Jellyfin.Server.Implementations.Tests/Cryptography/CryptographyProviderTests.cs:12 |  |  |  |  |  |  |  |  |  |
| tests | Jellyfin.Server.Integration.Tests |  |  | tests/Jellyfin.Server.Integration.Tests | dotnet, test | convention | dichiarato | tests/Jellyfin.Server.Integration.Tests/Jellyfin.Server.Integration.Tests.csproj:13 | xunit.v3 | Starts the server in process and calls its routes. |  | xunit | integration |  |  | The factory sets JELLYFIN_FFMPEG__NOVALIDATION itself and uses a folder of the temporary directory. | not measured | Jellyfin.Server, Jellyfin.Api |  | tests/Jellyfin.Server.Integration.Tests/Controllers/ActivityLogControllerTests.cs:18 |  |  |  |  |  |  |  |  |  |
| tests | Jellyfin.Server.Tests |  |  | tests/Jellyfin.Server.Tests | dotnet, test | convention | dichiarato | tests/Jellyfin.Server.Tests/Jellyfin.Server.Tests.csproj:13 | xunit.v3 | Tests of Jellyfin.Server. |  | xunit | unit |  |  |  | not measured | Jellyfin.Server |  | tests/Jellyfin.Server.Tests/Migrations/CodeMigrationTests.cs:15 |  |  |  |  |  |  |  |  |  |
| tests | Jellyfin.XbmcMetadata.Tests |  |  | tests/Jellyfin.XbmcMetadata.Tests | dotnet, test | convention | dichiarato | tests/Jellyfin.XbmcMetadata.Tests/Jellyfin.XbmcMetadata.Tests.csproj:16 | xunit.v3 | Tests of MediaBrowser.XbmcMetadata. |  | xunit | unit |  |  |  | not measured | MediaBrowser.XbmcMetadata |  | tests/Jellyfin.XbmcMetadata.Tests/Location/MovieNfoLocationTests.cs:13 |  |  |  |  |  |  |  |  |  |
| starts | Emby.Server.Implementations.Fuzz |  |  | fuzz/Emby.Server.Implementations.Fuzz | fuzz.sh | project | dichiarato | fuzz/README.md:19 | Run the `fuzz.sh` | Builds, instruments and fuzzes one case of the server implementations. |  |  |  |  | `{"tools": [{"name": "AFL++", "at": "fuzz/README.md:5"}, {"name": "SharpFuzz.CommandLine", "at": "fuzz/README.md:15"}]}` | It takes the name of the case as a parameter: PathExtensions.TryReplaceSubPath or SqliteItemRepository.ItemImageInfoFromValueString. | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | Emby.Server.Implementations.Fuzz |  | fuzz/Emby.Server.Implementations.Fuzz/fuzz.sh | fuzz/Emby.Server.Implementations.Fuzz | dotnet, build, -c, Release, ../../Emby.Server.Implementations/Emby.Server.Implementations.csproj, --output, bin | project | dichiarato | fuzz/Emby.Server.Implementations.Fuzz/fuzz.sh:5 | --output bin | Builds the assembly to instrument. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Emby.Server.Implementations.Fuzz |  | fuzz/Emby.Server.Implementations.Fuzz/fuzz.sh | fuzz/Emby.Server.Implementations.Fuzz | sharpfuzz, bin/Emby.Server.Implementations.dll | project | dichiarato | fuzz/Emby.Server.Implementations.Fuzz/fuzz.sh:6 | sharpfuzz bin/ | Instruments the assembly. |  |  |  |  | `{"tools": [{"name": "SharpFuzz.CommandLine", "at": "fuzz/README.md:15"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Emby.Server.Implementations.Fuzz |  | fuzz/Emby.Server.Implementations.Fuzz/fuzz.sh | fuzz/Emby.Server.Implementations.Fuzz | cp, bin/Emby.Server.Implementations.dll, . | project | dichiarato | fuzz/Emby.Server.Implementations.Fuzz/fuzz.sh:7 | cp bin/ | Puts the instrumented assembly where the harness references it. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | Emby.Server.Implementations.Fuzz |  | fuzz/Emby.Server.Implementations.Fuzz/fuzz.sh | fuzz/Emby.Server.Implementations.Fuzz | dotnet, build | project | dichiarato | fuzz/Emby.Server.Implementations.Fuzz/fuzz.sh:9 | dotnet build | Builds the harness. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | Emby.Server.Implementations.Fuzz |  | fuzz/Emby.Server.Implementations.Fuzz/fuzz.sh | fuzz/Emby.Server.Implementations.Fuzz | afl-fuzz, -i, Testcases/$1, -o, Findings/$1, -t, 5000, ./bin/Debug/net10.0/Emby.Server.Implementations.Fuzz, $1 | project | dichiarato | fuzz/Emby.Server.Implementations.Fuzz/fuzz.sh:11 | afl-fuzz -i | Fuzzes one case. |  |  |  |  | `{"tools": [{"name": "AFL++", "at": "fuzz/README.md:5"}], "env": [{"name": "AFL_SKIP_BIN_CHECK", "at": "fuzz/Emby.Server.Implementations.Fuzz/fuzz.sh:11"}]}` |  | not measured |  |  |  | yes | `{"AFL_SKIP_BIN_CHECK": "1"}` |  |  |  |  |  |  |  |
| starts | Jellyfin.Api.Fuzz |  |  | fuzz/Jellyfin.Api.Fuzz | fuzz.sh | project | dichiarato | fuzz/README.md:19 | Run the `fuzz.sh` | Builds, instruments and fuzzes one case of the API. |  |  |  |  | `{"tools": [{"name": "AFL++", "at": "fuzz/README.md:5"}, {"name": "SharpFuzz.CommandLine", "at": "fuzz/README.md:15"}]}` | It takes the name of the case as a parameter: UrlDecodeQueryFeature. | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | Jellyfin.Api.Fuzz |  | fuzz/Jellyfin.Api.Fuzz/fuzz.sh | fuzz/Jellyfin.Api.Fuzz | dotnet, build, -c, Release, ../../Jellyfin.Api/Jellyfin.Api.csproj, --output, bin | project | dichiarato | fuzz/Jellyfin.Api.Fuzz/fuzz.sh:5 | --output bin | Builds the assembly to instrument. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Jellyfin.Api.Fuzz |  | fuzz/Jellyfin.Api.Fuzz/fuzz.sh | fuzz/Jellyfin.Api.Fuzz | sharpfuzz, bin/Jellyfin.Api.dll | project | dichiarato | fuzz/Jellyfin.Api.Fuzz/fuzz.sh:6 | sharpfuzz bin/ | Instruments the assembly. |  |  |  |  | `{"tools": [{"name": "SharpFuzz.CommandLine", "at": "fuzz/README.md:15"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Jellyfin.Api.Fuzz |  | fuzz/Jellyfin.Api.Fuzz/fuzz.sh | fuzz/Jellyfin.Api.Fuzz | cp, bin/Jellyfin.Api.dll, . | project | dichiarato | fuzz/Jellyfin.Api.Fuzz/fuzz.sh:7 | cp bin/ | Puts the instrumented assembly where the harness references it. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | Jellyfin.Api.Fuzz |  | fuzz/Jellyfin.Api.Fuzz/fuzz.sh | fuzz/Jellyfin.Api.Fuzz | dotnet, build | project | dichiarato | fuzz/Jellyfin.Api.Fuzz/fuzz.sh:9 | dotnet build | Builds the harness. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | Jellyfin.Api.Fuzz |  | fuzz/Jellyfin.Api.Fuzz/fuzz.sh | fuzz/Jellyfin.Api.Fuzz | afl-fuzz, -i, Testcases/$1, -o, Findings/$1, -t, 5000, ./bin/Debug/net10.0/Jellyfin.Api.Fuzz, $1 | project | dichiarato | fuzz/Jellyfin.Api.Fuzz/fuzz.sh:11 | afl-fuzz -i | Fuzzes one case. |  |  |  |  | `{"tools": [{"name": "AFL++", "at": "fuzz/README.md:5"}], "env": [{"name": "AFL_SKIP_BIN_CHECK", "at": "fuzz/Jellyfin.Api.Fuzz/fuzz.sh:11"}]}` |  | not measured |  |  |  | yes | `{"AFL_SKIP_BIN_CHECK": "1"}` |  |  |  |  |  |  |  |
| prepares | Emby.Server.Implementations.Fuzz |  |  | . | dotnet, tool, install, --global, SharpFuzz.CommandLine | project | dichiarato | fuzz/README.md:15 | dotnet tool install --global SharpFuzz.CommandLine | Installs the instrumenting tool of the fuzz projects. |  |  |  |  |  |  | not measured | Emby.Server.Implementations.Fuzz, Jellyfin.Api.Fuzz | yes |  |  |  |  |  |  |  |  |  |  |
| builds | Jellyfin.Server |  |  | . | dotnet, build, Jellyfin.Server, -o, ./out | ci | dichiarato | .github/workflows/ci-compat.yml:26 | dotnet build Jellyfin.Server -o ./out | Builds the server and everything it references, for the comparison of the public interface. |  |  |  |  | `{"tools": [{"name": "dotnet 10.0.x", "at": ".github/workflows/ci-compat.yml:22"}]}` |  | not measured |  |  |  |  |  | .github/workflows/ci-compat.yml:65 |  |  |  |  |  |  |
| builds | Jellyfin.Server |  |  | . | dotnet, build, ${workspaceFolder}/Jellyfin.Server/Jellyfin.Server.csproj | project | dichiarato | .vscode/tasks.json:10 | Jellyfin.Server.csproj | The editor task the debug configurations run first. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | dotnet, build | project | dichiarato | README.md:116 | dotnet build | Builds the solution. | yes |  |  |  | `{"tools": [{"name": "dotnet SDK 10", "at": "global.json:3"}]}` |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  |  | . | sudo, dotnet, restore | project | dichiarato | .devcontainer/devcontainer.json:7 | sudo dotnet restore | Restores the NuGet packages when the development container starts. | yes |  |  |  |  | One of four commands of postStartCommand, separated by semicolons. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  |  | . | sudo, dotnet, workload, update | project | dichiarato | .devcontainer/devcontainer.json:7 | sudo dotnet workload update | Updates the .NET workloads when the development container starts. | yes |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Jellyfin.Server |  |  | . | sudo, dotnet, dev-certs, https, --trust | project | dichiarato | .devcontainer/devcontainer.json:7 | dev-certs https --trust | Trusts the development HTTPS certificate when the development container starts. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Jellyfin.Server |  |  | . | sudo, bash, "./.devcontainer/install-ffmpeg.sh" | project | dichiarato | .devcontainer/devcontainer.json:7 | install-ffmpeg.sh | Installs the FFmpeg of Jellyfin when the development container starts. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Jellyfin.Server |  | .devcontainer/install-ffmpeg.sh | . | sudo, apt, install, jellyfin-ffmpeg7, -y | project | dichiarato | .devcontainer/install-ffmpeg.sh:32 | jellyfin-ffmpeg7 | Installs the FFmpeg package from the Jellyfin repository. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | `[{"root": ".", "argv": ["sudo", "apt", "install", "curl", "gnupg", "-y"], "declared_in": ".devcontainer/install-ffmpeg.sh:13"}, {"root": ".", "argv": ["sudo", "add-apt-repository", "universe", "-y"], "declared_in": ".devcontainer/install-ffmpeg.sh:15"}, {"root": ".", "argv": ["sudo", "apt", "update", "-y"], "declared_in": ".devcontainer/install-ffmpeg.sh:31"}]` |  |  |  |  |  |
| prepares | Jellyfin.Database.Providers.Sqlite |  |  | . | dotnet, tool, restore | convention | dichiarato | .config/dotnet-tools.json:5 | dotnet-ef | Installs the Entity Framework tool the manifest pins. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Jellyfin.Database.Providers.Sqlite |  |  | . | dotnet, ef, migrations, add, {MIGRATION_NAME}, --project, "src/Jellyfin.Database/Jellyfin.Database.Providers.Sqlite", --output-dir, Migrations, --, --migration-provider, Jellyfin-SQLite | project | dichiarato | src/Jellyfin.Database/readme.md:20 | dotnet ef migrations add {MIGRATION_NAME} | Generates a new migration of the SQLite database. |  |  |  | .config/dotnet-tools.json:5 | `{"tools": [{"name": "dotnet-ef", "at": ".config/dotnet-tools.json:5"}]}` |  | not measured |  | yes |  |  |  |  | `[{"root": ".", "argv": ["dotnet", "tool", "restore"], "declared_in": ".config/dotnet-tools.json:5"}]` |  |  |  |  |  |
| starts |  |  |  | . | dotnet, run, --project, Jellyfin.Server, --webdir, /absolute/path/to/jellyfin-web/dist | project | dichiarato | README.md:108 | dotnet run --project Jellyfin.Server | Starts the whole system: one process that holds the server, the jobs and the database. | yes |  |  |  | `{"tools": [{"name": "ffmpeg", "at": "README.md:65"}, {"name": "dotnet SDK 10", "at": "global.json:3"}], "files": [{"name": "the built jellyfin-web, from another repository", "at": "Jellyfin.Server/Program.cs:120"}]}` |  | not measured |  | yes |  |  |  |  |  | 8096 | MediaBrowser.Common/Net/NetworkConfiguration.cs:15 |  |  |  |
| starts | Jellyfin.Server | Web client |  | . | dotnet, run, --project, Jellyfin.Server, --webdir, /absolute/path/to/jellyfin-web/dist | project | dichiarato | README.md:108 | dotnet run --project Jellyfin.Server | Starts the server, which serves the web client under /web. |  |  |  | Jellyfin.Server/Properties/launchSettings.json:6 | `{"tools": [{"name": "ffmpeg", "at": "README.md:65"}, {"name": "dotnet SDK 10", "at": "global.json:3"}], "files": [{"name": "the built jellyfin-web, from another repository", "at": "Jellyfin.Server/Program.cs:120"}]}` |  | not measured |  | yes |  |  |  |  |  | 8096 | MediaBrowser.Common/Net/NetworkConfiguration.cs:15 | web |  |  |
| starts | Jellyfin.Server |  |  | Jellyfin.Server/bin/Debug/net10.0 | ./jellyfin | project | dichiarato | README.md:120 | ./jellyfin | Starts the built executable. |  |  |  |  | `{"tools": [{"name": "ffmpeg", "at": "README.md:65"}], "files": [{"name": "jellyfin-web beside the executable, or --nowebclient", "at": "Jellyfin.Server/Helpers/StartupHelpers.cs:122"}]}` |  | not measured |  | yes |  |  |  |  | `[{"root": ".", "argv": ["dotnet", "build"], "declared_in": "README.md:116"}]` | 8096 | MediaBrowser.Common/Net/NetworkConfiguration.cs:15 |  |  |  |
| starts | Jellyfin.Server | TMDb settings |  | . | dotnet, run, --project, Jellyfin.Server, --webdir, /absolute/path/to/jellyfin-web/dist | project | dichiarato | README.md:108 | dotnet run --project Jellyfin.Server | The page opens inside the web client, from the plugin list. |  |  |  |  |  |  | not measured |  | yes |  |  |  |  |  | 8096 | MediaBrowser.Common/Net/NetworkConfiguration.cs:15 | web |  |  |
| starts | Jellyfin.Server | MusicBrainz settings |  | . | dotnet, run, --project, Jellyfin.Server, --webdir, /absolute/path/to/jellyfin-web/dist | project | dichiarato | README.md:108 | dotnet run --project Jellyfin.Server | The page opens inside the web client, from the plugin list. |  |  |  |  |  |  | not measured |  | yes |  |  |  |  |  | 8096 | MediaBrowser.Common/Net/NetworkConfiguration.cs:15 | web |  |  |
| starts | Jellyfin.Server | ListenBrainz settings |  | . | dotnet, run, --project, Jellyfin.Server, --webdir, /absolute/path/to/jellyfin-web/dist | project | dichiarato | README.md:108 | dotnet run --project Jellyfin.Server | The page opens inside the web client, from the plugin list. |  |  |  |  |  |  | not measured |  | yes |  |  |  |  |  | 8096 | MediaBrowser.Common/Net/NetworkConfiguration.cs:15 | web |  |  |
| starts | Jellyfin.Server | TheAudioDB settings |  | . | dotnet, run, --project, Jellyfin.Server, --webdir, /absolute/path/to/jellyfin-web/dist | project | dichiarato | README.md:108 | dotnet run --project Jellyfin.Server | The page opens inside the web client, from the plugin list. |  |  |  |  |  |  | not measured |  | yes |  |  |  |  |  | 8096 | MediaBrowser.Common/Net/NetworkConfiguration.cs:15 | web |  |  |
| starts | Jellyfin.Server | OMDb settings |  | . | dotnet, run, --project, Jellyfin.Server, --webdir, /absolute/path/to/jellyfin-web/dist | project | dichiarato | README.md:108 | dotnet run --project Jellyfin.Server | The page opens inside the web client, from the plugin list. |  |  |  |  |  |  | not measured |  | yes |  |  |  |  |  | 8096 | MediaBrowser.Common/Net/NetworkConfiguration.cs:15 | web |  |  |
| starts | Jellyfin.Server | Studio images settings |  | . | dotnet, run, --project, Jellyfin.Server, --webdir, /absolute/path/to/jellyfin-web/dist | project | dichiarato | README.md:108 | dotnet run --project Jellyfin.Server | The page opens inside the web client, from the plugin list. |  |  |  |  |  |  | not measured |  | yes |  |  |  |  |  | 8096 | MediaBrowser.Common/Net/NetworkConfiguration.cs:15 | web |  |  |
| debug | Jellyfin.Server |  |  | Jellyfin.Server |  | project | dichiarato | .vscode/launch.json:5 | .NET Launch (console) | Debugs the server with the web client. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | `[{"root": ".", "argv": ["dotnet", "build", "${workspaceFolder}/Jellyfin.Server/Jellyfin.Server.csproj"], "declared_in": ".vscode/tasks.json:10"}]` |  |  |  | `{"tool": "vscode", "type": "coreclr", "request": "launch", "name": ".NET Launch (console)", "preLaunchTask": "build", "program": "${workspaceFolder}/Jellyfin.Server/bin/Debug/net10.0/jellyfin.dll", "args": []}` |  |
| debug | Jellyfin.Server |  |  | Jellyfin.Server |  | project | dichiarato | .vscode/launch.json:21 | .NET Launch (nowebclient) | Debugs the server without the web client. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | `[{"root": ".", "argv": ["dotnet", "build", "${workspaceFolder}/Jellyfin.Server/Jellyfin.Server.csproj"], "declared_in": ".vscode/tasks.json:10"}]` |  |  |  | `{"tool": "vscode", "type": "coreclr", "request": "launch", "name": ".NET Launch (nowebclient)", "preLaunchTask": "build", "program": "${workspaceFolder}/Jellyfin.Server/bin/Debug/net10.0/jellyfin.dll", "args": ["--nowebclient"]}` |  |
| debug | Jellyfin.Server |  |  | Jellyfin.Server |  | project | dichiarato | .vscode/launch.json:33 | ghcs .NET Launch | Debugs the server in a development container with the installed FFmpeg. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | `[{"root": ".", "argv": ["dotnet", "build", "${workspaceFolder}/Jellyfin.Server/Jellyfin.Server.csproj"], "declared_in": ".vscode/tasks.json:10"}]` |  |  |  | `{"tool": "vscode", "type": "coreclr", "request": "launch", "name": "ghcs .NET Launch (nowebclient, ffmpeg)", "preLaunchTask": "build", "program": "${workspaceFolder}/Jellyfin.Server/bin/Debug/net10.0/jellyfin.dll", "args": ["--nowebclient", "--ffmpeg", "/usr/lib/jellyfin-ffmpeg/ffmpeg"]}` |  |
| debug | Jellyfin.Server |  |  | . |  | project | dichiarato | .vscode/launch.json:45 | .NET Attach | Attaches the debugger to a running process. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | `{"tool": "vscode", "type": "coreclr", "request": "attach", "name": ".NET Attach", "processId": "${command:pickProcess}"}` | yes |
| debug | Jellyfin.Server |  |  | Jellyfin.Server |  | project | dichiarato | Jellyfin.Server/Properties/launchSettings.json:3 | Jellyfin.Server | The Visual Studio profile of the server with the web client. |  |  |  |  | `{"env": [{"name": "ASPNETCORE_ENVIRONMENT", "at": "Jellyfin.Server/Properties/launchSettings.json:8"}]}` |  | not measured |  |  |  |  | `{"ASPNETCORE_ENVIRONMENT": "Development"}` |  |  | 8096 | Jellyfin.Server/Properties/launchSettings.json:6 |  | `{"tool": "launchSettings", "type": "Project", "request": "launch", "name": "Jellyfin.Server", "applicationUrl": "http://localhost:8096", "launchBrowser": true}` |  |
| debug | Jellyfin.Server |  |  | Jellyfin.Server |  | project | dichiarato | Jellyfin.Server/Properties/launchSettings.json:11 | Jellyfin.Server (nowebclient) | The Visual Studio profile of the server without the web client. |  |  |  |  | `{"env": [{"name": "ASPNETCORE_ENVIRONMENT", "at": "Jellyfin.Server/Properties/launchSettings.json:14"}]}` |  | not measured |  |  |  |  | `{"ASPNETCORE_ENVIRONMENT": "Development"}` |  |  |  |  |  | `{"tool": "launchSettings", "type": "Project", "request": "launch", "name": "Jellyfin.Server (nowebclient)", "commandLineArgs": "--nowebclient"}` |  |
| debug | Jellyfin.Server | API documentation |  | Jellyfin.Server |  | project | dichiarato | Jellyfin.Server/Properties/launchSettings.json:18 | Jellyfin.Server (API Docs) | The Visual Studio profile that opens the API documentation. |  |  |  |  | `{"env": [{"name": "ASPNETCORE_ENVIRONMENT", "at": "Jellyfin.Server/Properties/launchSettings.json:24"}]}` |  | not measured |  |  |  |  | `{"ASPNETCORE_ENVIRONMENT": "Development"}` |  |  | 8096 | Jellyfin.Server/Properties/launchSettings.json:22 | web | `{"tool": "launchSettings", "type": "Project", "request": "launch", "name": "Jellyfin.Server (API Docs)", "commandLineArgs": "--nowebclient", "launchUrl": "api-docs/swagger"}` |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | port | port_in | rests_on | needs | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | Jellyfin.Server | API documentation | . | dotnet, run, --project, Jellyfin.Server, --launch-profile, Jellyfin.Server (API Docs) | proposal | proposto | Starts the server without the web client, with the API documentation. | the launch profile starts the server without the web client and opens api-docs/swagger; dotnet run takes a profile by name | web | 8096 | Jellyfin.Server/Properties/launchSettings.json:22 | Jellyfin.Server/Properties/launchSettings.json:18, README.md:108, Jellyfin.Server/Extensions/ApiApplicationBuilderExtensions.cs:50 | `{"tools": [{"name": "ffmpeg", "at": "README.md:65"}]}` | not measured |
| starts | Jellyfin.Server | Startup page | . | dotnet, run, --project, Jellyfin.Server, --launch-profile, Jellyfin.Server (nowebclient) | proposal | proposto | Starts the server without the web client; the startup page shows until the start ends. | the startup page answers on the same port while the server starts, or stays when the start fails | web | 8096 | MediaBrowser.Common/Net/NetworkConfiguration.cs:15 | Jellyfin.Server/Properties/launchSettings.json:11, Jellyfin.Server/Program.cs:105, README.md:108 | `{"tools": [{"name": "ffmpeg", "at": "README.md:65"}]}` | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| JELLYFIN_DATA_DIR | Folder of the program data; also --datadir. | no | Jellyfin.Server | starts, debug | Jellyfin.Server/Helpers/StartupHelpers.cs:85 | no |  | Jellyfin.Server/Helpers/StartupHelpers.cs:86 |  |
| JELLYFIN_CONFIG_DIR | Folder of the configuration; also --configdir. | no | Jellyfin.Server | starts, debug | Jellyfin.Server/Helpers/StartupHelpers.cs:90 | no |  | Jellyfin.Server/Helpers/StartupHelpers.cs:101 |  |
| JELLYFIN_CACHE_DIR | Folder of the cache; also --cachedir. | no | Jellyfin.Server | starts, debug | Jellyfin.Server/Helpers/StartupHelpers.cs:106 | no |  | Jellyfin.Server/Helpers/StartupHelpers.cs:115 |  |
| JELLYFIN_WEB_DIR | Folder of the built web client; also --webdir. Without its files the server stops, unless the web client is not hosted. | no | Jellyfin.Server | starts, debug | Jellyfin.Server/Helpers/StartupHelpers.cs:119 | no | web client | Jellyfin.Server/Helpers/StartupHelpers.cs:122 |  |
| JELLYFIN_LOG_DIR | Folder of the logs; also --logdir. The program sets it for the logging configuration. | no | Jellyfin.Server | starts, debug | Jellyfin.Server/Helpers/StartupHelpers.cs:125, Jellyfin.Server/Resources/Configuration/logging.json:27 | no |  | Jellyfin.Server/Program.cs:93 |  |
| JELLYFIN_ENABLE_IIS | Runs the server behind IIS. | no | Jellyfin.Server | starts | Jellyfin.Server/Program.cs:184 | no | hosting on IIS, unsupported |  |  |
| JELLYFIN_HOSTWEBCLIENT | Whether the server hosts the web client; also --nowebclient. | no | Jellyfin.Server | starts, debug | Jellyfin.Server/Program.cs:410, MediaBrowser.Controller/Extensions/ConfigurationExtensions.cs:25 | no | web client | Emby.Server.Implementations/ConfigurationOptions.cs:16 | `[{"where": "docs", "at": "README.md:169", "how": "literal"}]` |
| JELLYFIN_DEFAULTREDIRECTPATH | Where a request of the root is redirected. | no | Jellyfin.Api | starts | Jellyfin.Server/Program.cs:410, Jellyfin.Api/Middleware/BaseUrlRedirectionMiddleware.cs:68 | no |  | Emby.Server.Implementations/ConfigurationOptions.cs:17 |  |
| JELLYFIN_PublishedServerUrl | The address the server gives to clients; also --published-server-url. | no | Emby.Server.Implementations, Jellyfin.Networking | starts | Jellyfin.Server/Program.cs:410, Emby.Server.Implementations/ApplicationHost.cs:191, src/Jellyfin.Networking/Manager/NetworkManager.cs:479 | no | published address |  |  |
| JELLYFIN_FFMPEG | Path of FFmpeg; also --ffmpeg. By default the one of the configuration or of the PATH. | no | MediaBrowser.MediaEncoding | starts, debug | Jellyfin.Server/Program.cs:410, MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:127 | no |  | MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:200 |  |
| JELLYFIN_FFMPEG__PROBESIZE | Probe size given to FFmpeg. | no | MediaBrowser.MediaEncoding, MediaBrowser.Controller | starts | Jellyfin.Server/Program.cs:410, MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:437 | no |  | Emby.Server.Implementations/ConfigurationOptions.cs:18 |  |
| JELLYFIN_FFMPEG__ANALYZEDURATION | Analysis duration given to FFmpeg. | no | MediaBrowser.MediaEncoding, MediaBrowser.Controller | starts | Jellyfin.Server/Program.cs:410, MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:436 | no |  | Emby.Server.Implementations/ConfigurationOptions.cs:19 |  |
| JELLYFIN_FFMPEG__NOVALIDATION | Skips the search and check of FFmpeg at start; the integration tests set it. | no | MediaBrowser.MediaEncoding | tests, starts | Jellyfin.Server/Program.cs:410, MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:182 | no | start without FFmpeg | Emby.Server.Implementations/ConfigurationOptions.cs:22 | `[{"where": "script", "at": "tests/Jellyfin.Server.Integration.Tests/JellyfinApplicationFactory.cs:73", "how": "literal"}]` |
| JELLYFIN_FFMPEG__IMGEXTRACTPERFTRADEOFF | Faster, less exact image extraction. | no | MediaBrowser.MediaEncoding | starts | Jellyfin.Server/Program.cs:410, MediaBrowser.MediaEncoding/Encoder/MediaEncoder.cs:688 | no |  | Emby.Server.Implementations/ConfigurationOptions.cs:23 |  |
| JELLYFIN_KESTREL__SOCKET | Whether the server also listens on a Unix socket. | no | Jellyfin.Server | starts | Jellyfin.Server/Program.cs:410, Jellyfin.Server/Extensions/WebHostBuilderExtensions.cs:122 | no | listening on a Unix socket | Emby.Server.Implementations/ConfigurationOptions.cs:20 |  |
| JELLYFIN_KESTREL__SOCKETPATH | Path of the Unix socket. | no | Jellyfin.Server | starts | Jellyfin.Server/Program.cs:410, Jellyfin.Server/Helpers/StartupHelpers.cs:182 | no | listening on a Unix socket | Jellyfin.Server/Helpers/StartupHelpers.cs:186 |  |
| JELLYFIN_KESTREL__SOCKETPERMISSIONS | Permissions of the Unix socket. | no | Jellyfin.Server | starts | Jellyfin.Server/Program.cs:410, Jellyfin.Server/Helpers/StartupHelpers.cs:212 | no | listening on a Unix socket |  |  |
| JELLYFIN_SQLITE__CACHESIZE | SQLite cache size; only an accessor reads it, nothing calls the accessor. | no | MediaBrowser.Controller | starts | Jellyfin.Server/Program.cs:410, MediaBrowser.Controller/Extensions/ConfigurationExtensions.cs:148 | no |  | Emby.Server.Implementations/ConfigurationOptions.cs:21 |  |
| JELLYFIN_DETECTNETWORKCHANGE | Whether the server reacts to network changes; also --nonetchange. | no | Jellyfin.Networking | starts | Jellyfin.Server/Program.cs:410, src/Jellyfin.Networking/Manager/NetworkManager.cs:93 | no |  | Emby.Server.Implementations/ConfigurationOptions.cs:24 |  |
| JELLYFIN_TRANSLITERATOR_ID | The transliteration rule used to search names. | no | Jellyfin.Extensions | starts | src/Jellyfin.Extensions/StringExtensions.cs:16 | no |  | src/Jellyfin.Extensions/StringExtensions.cs:17 |  |
| XDG_CACHE_HOME | Base of the cache folder on Unix. | no | Jellyfin.Server | starts | Jellyfin.Server/Helpers/StartupHelpers.cs:160 | no |  | Jellyfin.Server/Helpers/StartupHelpers.cs:168 |  |
| XDG_RUNTIME_DIR | Folder of the Unix socket. | no | Jellyfin.Server | starts | Jellyfin.Server/Helpers/StartupHelpers.cs:188 | no | listening on a Unix socket | Jellyfin.Server/Helpers/StartupHelpers.cs:192 |  |
| SQLITE_TMPDIR | Where SQLite rebuilds the database; the code only writes it in the log. | no | Jellyfin.Database.Providers.Sqlite | starts | src/Jellyfin.Database/Jellyfin.Database.Providers.Sqlite/SqliteDatabaseProvider.cs:204 | no |  |  |  |
| ASPNETCORE_ENVIRONMENT | The ASP.NET Core environment. | no | Jellyfin.Server | starts, debug | Jellyfin.Server/Startup.cs:179, Jellyfin.Server/Extensions/WebHostBuilderExtensions.cs:88 | no | developer error page and development certificate |  | `[{"where": "script", "at": "Jellyfin.Server/Properties/launchSettings.json:8", "how": "literal"}, {"where": "script", "at": "Jellyfin.Server/Properties/launchSettings.json:14", "how": "literal"}, {"where": "script", "at": "Jellyfin.Server/Properties/launchSettings.json:24", "how": "literal"}]` |
| DOTNET_CLI_TELEMETRY_OPTOUT | Turns off the telemetry of the .NET command. | no |  | builds, tests, debug | .vscode/tasks.json:27, .vscode/launch.json:52 | no |  |  | `[{"where": "script", "at": ".vscode/tasks.json:27", "how": "literal"}, {"where": "script", "at": ".vscode/launch.json:52", "how": "literal"}]` |
| AFL_SKIP_BIN_CHECK | Lets afl-fuzz run a .NET program that is not instrumented itself. | no | Emby.Server.Implementations.Fuzz, Jellyfin.Api.Fuzz | starts | fuzz/Emby.Server.Implementations.Fuzz/fuzz.sh:11, fuzz/Jellyfin.Api.Fuzz/fuzz.sh:11 | yes |  |  | `[{"where": "script", "at": "fuzz/Emby.Server.Implementations.Fuzz/fuzz.sh:11", "how": "literal"}, {"where": "script", "at": "fuzz/Jellyfin.Api.Fuzz/fuzz.sh:11", "how": "literal"}]` |
| SDK_VERSION | The .NET SDK the CI installs. | no |  | tests | .github/workflows/ci-tests.yml:27, .github/workflows/ci-format.yml:22 | yes |  | .github/workflows/ci-tests.yml:12 | `[{"where": "ci", "at": ".github/workflows/ci-tests.yml:12", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci-format.yml:12", "how": "literal"}]` |
| JELLYFIN_VERSION | The version in the name of the published OpenAPI document. | no |  | release | .github/workflows/openapi-merge.yml:44, .github/workflows/openapi-merge.yml:105 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/openapi-merge.yml:30", "how": "reference"}, {"where": "ci", "at": ".github/workflows/openapi-merge.yml:91", "how": "reference"}]` |
| TAG_BRANCH | The branch whose version is raised. | no |  | release | .github/workflows/release-bump-version.yaml:26, .github/workflows/release-bump-version.yaml:71 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release-bump-version.yaml:21", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release-bump-version.yaml:65", "how": "reference"}]` |
| NEXT_VERSION | The next version. | no |  | release | .github/workflows/release-bump-version.yaml:51, .github/workflows/release-bump-version.yaml:74 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release-bump-version.yaml:48", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release-bump-version.yaml:66", "how": "reference"}]` |
| REPO_HOST | Address of the server that receives the OpenAPI documents; kept as a secret. | yes |  | release | .github/workflows/openapi-merge.yml:39, .github/workflows/openapi-merge.yml:100 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/openapi-merge.yml:39", "how": "secret"}]` |
| REPO_USER | User on that server; kept as a secret. | yes |  | release | .github/workflows/openapi-merge.yml:40, .github/workflows/openapi-merge.yml:101 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/openapi-merge.yml:40", "how": "secret"}]` |
| REPO_KEY | SSH key for that server. | yes |  | release | .github/workflows/openapi-merge.yml:41, .github/workflows/openapi-merge.yml:102 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/openapi-merge.yml:41", "how": "secret"}]` |
| JF_BOT_TOKEN | GitHub token of the project's bot, for comments, rebases and labels. | yes |  | release | .github/workflows/ci-compat.yml:132, .github/workflows/commands.yml:22, .github/workflows/openapi-workflow-run.yml:56 | yes | comments and labels of the project's bot |  | `[{"where": "ci", "at": ".github/workflows/ci-compat.yml:132", "how": "secret"}]` |
| GH_PROJECTS_TOKEN | GitHub token that updates the project board. | yes |  | release | .github/workflows/project-automation.yml:23 | yes | project board |  | `[{"where": "ci", "at": ".github/workflows/project-automation.yml:23", "how": "secret"}]` |
| GITHUB_TOKEN | GitHub token of the workflow. | yes |  | release | .github/workflows/openapi-workflow-run.yml:21, .github/workflows/commands.yml:35 | yes | OpenAPI report on a pull request |  | `[{"where": "ci", "at": ".github/workflows/openapi-workflow-run.yml:21", "how": "secret"}, {"where": "ci", "at": ".github/workflows/commands.yml:35", "how": "secret"}]` |
| GH_TOKEN | GitHub token of the triage scripts of another repository. | yes |  | release | .github/workflows/commands.yml:60, .github/workflows/issue-template-check.yml:30 | yes | triage scripts |  | `[{"where": "ci", "at": ".github/workflows/commands.yml:60", "how": "secret"}, {"where": "ci", "at": ".github/workflows/issue-template-check.yml:30", "how": "secret"}]` |
| GH_REPO | Repository the triage scripts work on. | no |  | release | .github/workflows/commands.yml:61, .github/workflows/issue-template-check.yml:31 | yes | triage scripts |  | `[{"where": "ci", "at": ".github/workflows/commands.yml:61", "how": "reference"}]` |
| ISSUE | Issue the triage scripts work on. | no |  | release | .github/workflows/commands.yml:62, .github/workflows/issue-template-check.yml:32 | yes | triage scripts |  | `[{"where": "ci", "at": ".github/workflows/commands.yml:62", "how": "reference"}]` |
| COMMENT_ID | Comment that asked for the rename. | no |  | release | .github/workflows/commands.yml:63 | yes | triage scripts |  | `[{"where": "ci", "at": ".github/workflows/commands.yml:63", "how": "reference"}]` |
| HEAD_REF | Branch of the pull request, to find its common ancestor. | no |  | builds | .github/workflows/ci-compat.yml:60 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/ci-compat.yml:56", "how": "reference"}]` |
| HEAD_SHA | Commit whose pull request is searched. | no |  | release | .github/workflows/openapi-workflow-run.yml:24 | yes | OpenAPI report on a pull request |  | `[{"where": "ci", "at": ".github/workflows/openapi-workflow-run.yml:22", "how": "reference"}]` |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Jellyfin.Server.Implementations | Web client | form | AuthenticateByName | The name and password of a user; at the first run the wizard creates the administrator, named as the system user, and sets the password. | Jellyfin.Api/Controllers/UserController.cs:209 | Jellyfin.Server.Implementations/Users/DefaultAuthenticationProvider.cs:77 | `{"from": "registration", "env": [], "at": "Jellyfin.Server.Implementations/Users/UserManager.cs:745"}` | Sign-in with name and password, First-run setup, Library browsing, Plugin settings change |
| Emby.Server.Implementations | Web client | token | Initiate | A code shown by the new client and approved by a user already signed in elsewhere. | Jellyfin.Api/Controllers/QuickConnectController.cs:54 | Emby.Server.Implementations/QuickConnect/QuickConnectManager.cs:178 | `{"from": "registration", "env": [], "at": "Jellyfin.Server.Implementations/Users/UserManager.cs:745"}` | Sign-in with Quick Connect |
| Jellyfin.Server.Implementations |  | token | "Token" | The access token a sign-in gave to the device, in the authorization header of each request and of the WebSocket. | Jellyfin.Server.Implementations/Security/AuthorizationContext.cs:90 | Jellyfin.Server.Implementations/Security/AuthorizationContext.cs:132 | `{"from": "registration", "env": [], "at": "Emby.Server.Implementations/Session/SessionManager.cs:1810"}` | Token check of a request, WebSocket connection |
| Jellyfin.Server.Implementations |  | api key | ApiKeys | A key an administrator created for another program; it has the administrator role. | Jellyfin.Server.Implementations/Security/AuthorizationContext.cs:195 | Jellyfin.Server.Implementations/Security/AuthorizationContext.cs:195 | `{"from": "registration", "env": [], "at": "Jellyfin.Api/Controllers/ApiKeyController.cs:54"}` | API key creation, Token check of a request |
| Jellyfin.Server.Implementations |  | form | AuthenticateByName | The integration tests read the first user the server creates and sign in with it. | Jellyfin.Api/Controllers/UserController.cs:209 | Jellyfin.Server.Implementations/Users/DefaultAuthenticationProvider.cs:77 | `{"from": "fixture", "env": [], "at": "tests/Jellyfin.Server.Integration.Tests/AuthHelper.cs:25"}` | tests of Jellyfin.Server.Integration.Tests |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| the controls and screens of the web client and of the other clients | they live in other repositories (jellyfin-web and the native clients); the flows start at the route the client calls |
| the sources of remote subtitles, remote lyrics, media segments and internet channels | the server only defines the interfaces and calls them; no class of this repository implements ISubtitleProvider, ILyricProvider, IMediaSegmentProvider or IChannel: they come from plugins installed at run time |
| where the log goes beside console and files | Graylog is only a package reference; the default logging.json names console and file, and an administrator adds the rest |
| the container image and the installers of the server | no Dockerfile is in this repository; the Unraid template names the image jellyfin/jellyfin, which another repository builds |
| the address of the server that receives the OpenAPI documents | it is a secret of the CI |
| IMDb, TheTVDB, YouTube, Zap2It, Comic Vine, Google Books, WorldCat as nodes | the code only writes links to them; it never calls them |
| which metadata service answers for which item in a refresh | the provider manager runs every enabled provider of the item type; the order and the choice are options of each library, so the arrows to the plugins are drawn together |
| the folders .vscode, .config, .devcontainer, deployment, .github/ISSUE_TEMPLATE and the root configuration files | development tooling, documentation and a template for Unraid: no running part |
| the workflows that label stale or conflicting issues and pull requests, rebase on a comment and update the project board | repository housekeeping; they touch no part of the product |
| the classes of src/Jellyfin.Database/Jellyfin.Database.Implementations/Entities/Libraries as entities | their tables are commented out in JellyfinDbContext: a schema that is not used yet |

### Of the graph

| what | class |
| --- | --- |
| of the 60 controllers of Jellyfin.Api, 26 take [Route("[controller]")] from BaseJellyfinApiController and 34 write their own class route (23 of them the empty one): the path of an action is the class route plus the template of its verb attribute, so the cited line holds only the template (its literal) | controller_token |
| the callers of almost every route are the web client and the native clients, in other repositories; joined here: the six plugin settings pages, the startup page, the Swagger and ReDoc pages and the in-process HTTP calls of the integration tests | unseen_callers |
| the settings pages call ApiClient.getPluginConfiguration, updatePluginConfiguration and getVirtualFolders: the code of ApiClient is in the web client, so the join to the route rests on the method name and on the route that has that meaning | client_library_outside |
| integration tests call four paths that no route has: DELETE /User/{id}, DELETE /Videos/{id}, GET /Users/{userId}/Items/{itemId}/Lyrics, and robots.txt, which a middleware redirects | route_without_handler |
| metadata, image, subtitle, lyric, segment, similar item, authentication and tuner providers are found by reflection (GetExports, GetExportTypes) or injected as collections: which class answers a call is decided at run time by the library options and by the installed plugins | dynamic_dispatch |
| plugins add their own controllers (GetApiPluginAssemblies); only the TMDb controller, built in, is in the source | plugin_routes |
| the WebSocket has no route: the middleware takes the upgrade on any path under the base URL; clients use /socket, which no file of this repository names | websocket_path |
| 56 Entity Framework migrations of the SQLite provider (files 2020 to 2026-10 in src/Jellyfin.Database/Jellyfin.Database.Providers.Sqlite/Migrations) are entry points of the database migration stage and are not listed one by one; the 49 code migrations are | not_enumerated |
| 1,554 lines with a Fact, Theory or Property attribute in 300 test files: one entry per project, with its first test and the number of test files | not_enumerated |
| the readers of BaseItems beyond the repository, the search and the validation task (queries reach it through IQueryable helpers in seven files of Jellyfin.Server.Implementations/Item); the migrations as writers of every table | not_enumerated |
| the API keys of TMDb (its settings can replace it), TheAudioDB and OMDb are constants of the source | secret_in_source |
| the 37 classes of Entities/Libraries are commented out of JellyfinDbContext and have no table | unused_schema |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| Emby.Photos | no test inside the project | no test project references it | no_tests |
| Jellyfin.Data | no test inside the project | no test project references it directly | no_tests |
| MediaBrowser.LocalMetadata | no test inside the project | no test project references it directly | no_tests |
| Jellyfin.CodeAnalysis | no test | no test project references it | no_tests |
| Jellyfin.Database.Implementations | no test inside the project | Jellyfin.Server.Implementations.Tests references it | no_tests |
| Jellyfin.Database.Providers.Sqlite | no test inside the project | no test project references it directly | no_tests |
| Jellyfin.Drawing | no test inside the project | no test project references it directly | no_tests |
| Jellyfin.Server | no test drives the Startup page, the API documentation, the TMDb, MusicBrainz, ListenBrainz, TheAudioDB, OMDb and Studio images settings or the Web client | the integration tests only call routes; the web client's tests are in its repository | no_ui_tests |
|  | the build, start and tests of the web client | it lives in github.com/jellyfin/jellyfin-web; the server needs its built files or --nowebclient | outside_repository |
|  | the container image jellyfin/jellyfin and the installers | the Unraid template names the image; its Dockerfile is in another repository | outside_repository |
|  | the scripts of the Commands and Check Issue Template workflows and the action of Project Automation | they are checked out from jellyfin/jellyfin-triage-script and jellyfin/jellyfin-packaging | outside_repository |
| Jellyfin.Server | dotnet format --verify-no-changes --verbosity minimal (.github/workflows/ci-format.yml:25), the ApiCompat tool (.github/workflows/ci-compat.yml:101), CodeQL (.github/workflows/ci-codeql-analysis.yml:41), the openapi-diff container (.github/workflows/openapi-pull-request.yml:75) and ./bump_version (.github/workflows/release-bump-version.yaml:51) | format, compatibility, analysis and release: none of the five kinds | other_kind |
| Jellyfin.Server | the startup modes --mode MigrateSystem and SeedSystem of the executable (Jellyfin.Server/Configuration/StartupMode.cs) | options of the program, written in no script | other_kind |
| MediaBrowser.Providers | MediaBrowser.Providers/Plugins/Tmdb/TmdbUtils.cs:35 | the default TMDb key is a constant; the TMDb settings can replace it | secret_in_source |
| MediaBrowser.Providers | MediaBrowser.Providers/Plugins/AudioDb/AudioDbArtistProvider.cs:32 | the TheAudioDB key is a constant | secret_in_source |
| MediaBrowser.Providers | MediaBrowser.Providers/Plugins/Omdb/OmdbProvider.cs:269 | the OMDb key is in the address constant | secret_in_source |
| MediaBrowser.XbmcMetadata | MediaBrowser.XbmcMetadata/Savers/SeriesNfoSaver.cs:73 | a key of TheTVDB is in the address written in the NFO files | secret_in_source |
| Jellyfin.Server.Integration.Tests | tests/Jellyfin.Server.Integration.Tests/Controllers/StartupControllerTests.cs:80 | a password of a test user is a literal | secret_in_source |
| Jellyfin.LiveTv | a Schedules Direct account, for the guide of that provider only | the provider signs in with the account the administrator types; no start and no test needs it | external_account_required |
| Jellyfin.Server | whether dotnet run --launch-profile opens the pages as the proposals say | the profiles are written for Visual Studio and nothing was run | not_established |
