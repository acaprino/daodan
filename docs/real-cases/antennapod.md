# AntennaPod (`antennapod`)

Written by `python tests/references/case_pages.py` from the references in `examples/antennapod/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/AntennaPod/AntennaPod |
| commit | 08d5fba29907fdbe2f39e27afaa5b7b5873604a9 |
| licence | GPL-3.0-only AND MIT |
| why | AntennaPod is a multi-module Android and Wear OS podcast manager organized as a 38-project Gradle build (virtual root, Java phone/tablet/Android Auto app, Kotlin and Jetpack Compose Wear OS companion app, and 35 Android library modules across networking, feed/media/transcript parsing, Media3/Cast playback, SQLite/SharedPreferences storage, and UI) with free/play product flavors, WorkManager background jobs, gPodder.net and Nextcloud synchronization, Apple Podcasts/PodcastIndex/fyyd discovery, an uninitialized Git submodule for store metadata, and GitHub Actions CI with unit and Android emulator tests. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 51 |
| flows | 17 |
| flow steps | 88 |
| modules | 38 |
| entry points | 114 |
| routes joined to callers | 0 |
| external calls | 19 |
| stores | 5 |
| declared commands | 50 |
| proposed commands | 3 |
| environment variables | 11 |
| of which secret | 4 |
| logins | 3 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AntennaPod | altro |  |  |  | Open-source podcast manager for Android phones, tablets, Android Auto, and Wear OS: a 38-project Gradle build covering podcast discovery, RSS/Atom parsing, episode downloads, Media3 and Google Cast playback, gPodder.net and Nextcloud sync, SQLite storage, and CI automation. | app, app-wearos, event, model, system, net, parser, playback, storage, ui, scripts, config, gradle, .github, build.gradle, settings.gradle, common.gradle, playFlavor.gradle, mockitoAgent.gradle, gradle.properties | `[{"at": "settings.gradle:19", "has": "include ':app'"}, {"at": "settings.gradle:20", "has": "include ':app-wearos'"}]` |  |  |  |  |  |
| Android app | applicazione |  | AntennaPod | Android phone or tablet | The main Java Android application hosting screens for home, queue, subscriptions, discovery, audio/video playback, settings, statistics, Echo recap, home-screen widget, and the Play-flavor Wear OS message listener. | app, ui, event, model, system | `[{"at": "app/src/main/java/de/danoeh/antennapod/PodcastApp.java:12", "has": "public class PodcastApp extends Application"}, {"at": "app/src/main/AndroidManifest.xml:31", "has": "de.danoeh.antennapod.PodcastApp"}]` |  |  |  |  |  |
| Wear OS companion app | applicazione |  | AntennaPod | Wear OS watch | Non-standalone Kotlin and Jetpack Compose Wear OS companion application that browses subscriptions, queue, downloads, and episodes from the paired phone and remotely controls playback over the Wearable MessageClient. | app-wearos, net/sync/wear-interface | `[{"at": "app-wearos/src/main/AndroidManifest.xml:4", "has": "android.hardware.type.watch"}, {"at": "app-wearos/src/main/java/de/danoeh/antennapod/wearos/MainListActivity.kt:41", "has": "class MainListActivity : ComponentActivity()"}]` |  |  |  |  |  |
| Playback engine | servizio o API |  | AntennaPod | Android phone or tablet | Background media playback layer combining AndroidX Media3 ExoPlayer, MediaLibraryService for Android Auto and lockscreen controls, hardware media-button handling, and Play-flavor Google Cast support. | playback | `[{"at": "playback/service/src/main/java/de/danoeh/antennapod/playback/service/Media3PlaybackService.java:89", "has": "public class Media3PlaybackService extends MediaLibraryService"}]` |  |  |  |  |  |
| Download and feed service | servizio o API |  | AntennaPod | Android phone or tablet | Networking, TLS provider setup, RSS/Atom/media/transcript parsing, scheduled and manual feed refresh, local-folder feed scanning, and episode download and auto-download management. | net/download, net/common, net/ssl, parser | `[{"at": "net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/FeedUpdateWorker.java:49", "has": "public class FeedUpdateWorker extends Worker"}, {"at": "net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/episode/EpisodeDownloadWorker.java:45", "has": "public class EpisodeDownloadWorker extends Worker"}]` |  |  |  |  |  |
| Discovery client | funzionalità |  | AntennaPod |  | Directory search and top-chart clients for Apple Podcasts (iTunes), PodcastIndex, and fyyd. | net/discovery | `[{"at": "net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/ItunesPodcastSearcher.java:24", "has": "https://itunes.apple.com/search"}, {"at": "net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/PodcastIndexPodcastSearcher.java:29", "has": "https://api.podcastindex.org/api/1.0/search/byterm"}]` |  |  |  |  |  |
| Synchronization engine | servizio o API |  | AntennaPod | Android phone or tablet | Two-way subscription and episode-action synchronization queue and WorkManager worker supporting gPodder.net and Nextcloud GPodder Sync. | net/sync/service, net/sync/service-interface, net/sync/gpoddernet | `[{"at": "net/sync/service/src/main/java/de/danoeh/antennapod/net/sync/service/SyncService.java:54", "has": "public class SyncService extends Worker"}]` |  |  |  |  |  |
| Podcast database | database |  | AntennaPod | Android phone or tablet | Local SQLite database (Antennapod.db) holding feeds, episodes, media metadata, queue order, chapters, favorites, and download logs, with reader/writer DAOs and periodic maintenance. | storage/database, storage/database-maintenance-service | `[{"at": "storage/database/src/main/java/de/danoeh/antennapod/storage/database/PodDBAdapter.java:57", "has": "DATABASE_NAME = \"Antennapod.db\""}]` |  |  |  |  |  |
| Preferences and import/export storage | funzionalità |  | AntennaPod |  | SharedPreferences wrappers for user, playback, sleep-timer, and sync settings plus OPML/HTML/favorites/SQLite import, export, and Android Backup Agent support. | storage/preferences, storage/importexport | `[{"at": "storage/preferences/src/main/java/de/danoeh/antennapod/storage/preferences/UserPreferences.java:42", "has": "public abstract class UserPreferences"}, {"at": "storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/DatabaseExporter.java:24", "has": "exportToDocument"}]` |  |  |  |  |  |
| Build, CI and helper scripts | altro |  | AntennaPod |  | Gradle build scripts, version catalog, Checkstyle/SpotBugs/ktlint configs, GitHub Actions CI and issue/PR workflows, and maintainer scripts for screenshots, contributors, and changelogs. | .github, scripts, config, gradle, build.gradle, settings.gradle, common.gradle, playFlavor.gradle, mockitoAgent.gradle, gradle.properties | `[{"at": ".github/workflows/checks.yml:1", "has": "name: Checks"}, {"at": "gradle/libs.versions.toml:1", "has": "[versions]"}]` |  |  |  |  |  |
| Main screen and navigation | schermata |  | Android app | Android phone or tablet | Launcher entry activity, main navigation container with drawer/bottom bar, and customizable Home screen sections (Queue, Inbox, Subscriptions, Downloads, Surprise). | app/src/main/java/de/danoeh/antennapod/activity/SplashActivity.java, app/src/main/java/de/danoeh/antennapod/activity/MainActivity.java, app/src/main/java/de/danoeh/antennapod/ui/screen/drawer, app/src/main/java/de/danoeh/antennapod/ui/screen/home | `[{"at": "app/src/main/java/de/danoeh/antennapod/activity/MainActivity.java:477", "has": "public void loadFragment(String tag, Bundle args)"}, {"at": "app/src/main/java/de/danoeh/antennapod/ui/screen/home/HomeFragment.java:48", "has": "public class HomeFragment extends Fragment"}]` |  |  |  |  |  |
| Subscriptions and episode lists | schermata |  | Android app | Android phone or tablet | Screens for subscribed feeds, per-feed episode lists, episode details, playback queue, downloads, and episode action buttons (play, stream, download). | app/src/main/java/de/danoeh/antennapod/ui/screen/subscriptions, app/src/main/java/de/danoeh/antennapod/ui/screen/feed, app/src/main/java/de/danoeh/antennapod/ui/screen/episode, app/src/main/java/de/danoeh/antennapod/ui/screen/queue, app/src/main/java/de/danoeh/antennapod/ui/screen/AllEpisodesFragment.java, app/src/main/java/de/danoeh/antennapod/ui/screen/download, app/src/main/java/de/danoeh/antennapod/actionbutton | `[{"at": "app/src/main/java/de/danoeh/antennapod/ui/screen/queue/QueueFragment.java:79", "has": "public class QueueFragment extends Fragment"}, {"at": "app/src/main/java/de/danoeh/antennapod/ui/screen/subscriptions/SubscriptionFragment.java:60", "has": "public class SubscriptionFragment extends Fragment"}]` |  |  |  |  |  |
| Podcast search and discovery screen | schermata |  | Android app | Android phone or tablet | Add Podcast hub, country top-chart discovery grid, directory search screen, and online feed preview and subscription activity (including deep links and feed Basic auth dialog). | app/src/main/java/de/danoeh/antennapod/ui/screen/AddFeedFragment.java, app/src/main/java/de/danoeh/antennapod/ui/screen/onlinefeedview, ui/discovery | `[{"at": "app/src/main/java/de/danoeh/antennapod/ui/screen/AddFeedFragment.java:96", "has": "OnlineSearchFragment.newInstance(ItunesPodcastSearcher.class)"}, {"at": "ui/discovery/src/main/java/de/danoeh/antennapod/ui/discovery/DiscoveryFragment.java:185", "has": "ItunesTopListLoader loader = new ItunesTopListLoader"}]` |  |  |  |  |  |
| Audio and video player screen | schermata |  | Android app | Android phone or tablet | Bottom-sheet audio player with cover, show notes, chapters, transcripts, sleep timer, and speed controls, plus picture-in-picture video player activity. | app/src/main/java/de/danoeh/antennapod/ui/screen/playback, ui/chapters, ui/transcript | `[{"at": "app/src/main/java/de/danoeh/antennapod/ui/screen/playback/audio/AudioPlayerFragment.java:79", "has": "public class AudioPlayerFragment extends Fragment"}, {"at": "app/src/main/java/de/danoeh/antennapod/ui/screen/playback/video/Media3VideoPlayerActivity.java:55", "has": "public class Media3VideoPlayerActivity extends AppCompatActivity"}]` |  |  |  |  |  |
| Settings and synchronization screen | schermata |  | Android app | Android phone or tablet | Preferences activity hosting playback, downloads, UI, parental-control, import/export, OPML import, and gPodder.net/Nextcloud synchronization authentication dialogs. | app/src/main/java/de/danoeh/antennapod/ui/screen/preferences, ui/preferences, app/src/main/java/de/danoeh/antennapod/activity/OpmlImportActivity.java | `[{"at": "app/src/main/java/de/danoeh/antennapod/ui/screen/preferences/PreferenceActivity.java:32", "has": "public class PreferenceActivity extends ToolbarActivity"}, {"at": "ui/preferences/src/main/java/de/danoeh/antennapod/ui/preferences/screen/synchronization/SynchronizationPreferencesFragment.java:39", "has": "public class SynchronizationPreferencesFragment"}]` |  |  |  |  |  |
| Statistics and Echo screen | schermata |  | Android app | Android phone or tablet | Listening statistics charts across feeds and months, plus the annual AntennaPod Echo recap slides. | ui/statistics, ui/echo | `[{"at": "ui/statistics/src/main/java/de/danoeh/antennapod/ui/statistics/StatisticsFragment.java:59", "has": "public View onCreateView"}, {"at": "ui/echo/src/main/java/de/danoeh/antennapod/ui/echo/EchoActivity.java:48", "has": "protected void onCreate"}]` |  |  |  |  |  |
| Home screen widget | schermata |  | Android app | Android phone or tablet | Configurable Android home-screen AppWidget showing current episode art and playback controls, updated asynchronously by WidgetUpdaterWorker. | ui/widget | `[{"at": "ui/widget/src/main/AndroidManifest.xml:16", "has": "android:name=\".PlayerWidget\""}, {"at": "ui/widget/src/main/java/de/danoeh/antennapod/ui/widget/WidgetUpdaterWorker.java:17", "has": "public class WidgetUpdaterWorker extends Worker"}]` |  |  |  |  |  |
| Phone Wear OS listener | servizio o API |  | Android app | Android phone or tablet | Play-flavor WearableListenerService on the phone that answers watch data requests from SQLite and forwards watch play/pause/skip commands to Media3PlaybackService. | app/src/play/java/de/danoeh/antennapod/WearListenerService.java | `[{"at": "app/src/play/AndroidManifest.xml:10", "has": "android:name=\".WearListenerService\""}, {"at": "app/src/play/java/de/danoeh/antennapod/WearListenerService.java:65", "has": "public void onMessageReceived(MessageEvent event)"}]` |  |  |  |  |  |
| Watch browse and playback screens | schermata |  | Wear OS companion app | Wear OS watch | Wear OS Compose activities displaying now-playing status, subscriptions, queue, downloads, episode lists, episode details, and remote playback actions. | app-wearos/src/main/java/de/danoeh/antennapod/wearos/MainListActivity.kt, app-wearos/src/main/java/de/danoeh/antennapod/wearos/FeedListActivity.kt, app-wearos/src/main/java/de/danoeh/antennapod/wearos/EpisodeListActivity.kt, app-wearos/src/main/java/de/danoeh/antennapod/wearos/EpisodeDetailActivity.kt, app-wearos/src/main/java/de/danoeh/antennapod/wearos/EpisodeActionsActivity.kt | `[{"at": "app-wearos/src/main/java/de/danoeh/antennapod/wearos/MainListActivity.kt:42", "has": "override fun onCreate(savedInstanceState: Bundle?)"}, {"at": "app-wearos/src/main/AndroidManifest.xml:23", "has": "de.danoeh.antennapod.wearos.MainListActivity"}]` |  |  |  |  |  |
| Watch Wear OS sync service | servizio o API |  | Wear OS companion app | Wear OS watch | Watch-side Wearable message sender, listener service, in-memory WearDataRepository, and shared binary serializer for WearDataPaths messages. | app-wearos/src/main/java/de/danoeh/antennapod/wearos/sync, net/sync/wear-interface | `[{"at": "app-wearos/src/main/java/de/danoeh/antennapod/wearos/sync/WearMessageSender.kt:18", "has": "Wearable.getMessageClient(context).sendMessage"}, {"at": "app-wearos/src/main/java/de/danoeh/antennapod/wearos/sync/WearDataListenerService.kt:10", "has": "override fun onMessageReceived(event: MessageEvent)"}]` |  |  |  |  |  |
| Media3 playback service | servizio o API |  | Playback engine | Android phone or tablet | Foreground MediaLibraryService running ExoPlayer, managing playback state, sleep timers, playback history, queue advancement, and Android Auto MediaBrowser browsing. | playback/service, playback/base | `[{"at": "playback/service/src/main/AndroidManifest.xml:21", "has": "de.danoeh.antennapod.playback.service.Media3PlaybackService"}, {"at": "playback/service/src/main/java/de/danoeh/antennapod/playback/service/Media3PlaybackService.java:123", "has": "exoPlayer = ExoPlayerUtils.buildPlayer(this)"}]` |  |  |  |  |  |
| Google Cast integration | funzionalità |  | Playback engine |  | Play-flavor Google Cast wrapper and CastOptionsProvider (stubbed in the free flavor) that wraps ExoPlayer with Media3 CastPlayer for remote playback on Chromecast devices. | playback/cast | `[{"at": "playback/cast/src/play/java/de/danoeh/antennapod/playback/cast/CastPlayerWrapper.java:35", "has": "return new CastPlayer.Builder(context)"}, {"at": "playback/cast/src/play/java/de/danoeh/antennapod/playback/cast/CastOptionsProvider.java:18", "has": "public CastOptions getCastOptions"}]` |  |  |  |  |  |
| Scheduled feed update job | lavoro a orario |  | Download and feed service |  | When periodic refresh is enabled, WorkManager wakes the job hourly to check which feeds are due. The default feed refresh interval is 720 minutes. Manual one-time refresh is also supported. Due feeds are fetched via HttpDownloader or scanned from local folders, then stored in SQLite. | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed | `[{"at": "net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/FeedUpdateManagerImpl.java:49", "has": "PeriodicWorkRequest workRequest = new PeriodicWorkRequest.Builder("}, {"at": "net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/FeedUpdateWorker.java:64", "has": "public Result doWork()"}]` |  |  |  |  |  |
| Episode download worker | servizio o API |  | Download and feed service |  | WorkManager worker and AutoDownloadManager that download episode audio/video files with resume support, extract ID3/Vorbis chapters, and enforce cache cleanup. | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/episode | `[{"at": "net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/episode/EpisodeDownloadWorker.java:57", "has": "public Result doWork()"}, {"at": "net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/episode/autodownload/AutoDownloadManagerImpl.java:39", "has": "public Future<?> autodownloadUndownloadedItems"}]` |  |  |  |  |  |
| Feed and media parsers | funzionalità |  | Download and feed service |  | RSS 2.0, Atom, iTunes, Podcasting 2.0 namespace feed parser, ID3/Vorbis/MP4 chapter parser, and SRT/VTT/JSON transcript parsers. | parser/feed, parser/media, parser/transcript | `[{"at": "net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/remote/FeedParserTask.java:54", "has": "result = feedHandler.parseFeed(feed)"}, {"at": "ui/transcript/src/main/java/de/danoeh/antennapod/ui/transcript/TranscriptUtils.java:76", "has": "TranscriptParser.parse("}]` |  |  |  |  |  |
| Downloaded media files | filesystem |  | Download and feed service |  | Downloaded podcast audio and video files stored in app external/internal media storage for offline playback and chapter parsing. | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/remote/HttpDownloader.java | `[{"at": "net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/remote/HttpDownloader.java:140", "has": "out = new RandomAccessFile(destination, \"rw\")"}]` |  |  |  |  |  |
| Sync worker | servizio o API |  | Synchronization engine |  | WorkManager SyncService and persistent queue storage that upload queued subscription and episode actions and reconcile remote changes with SQLite. | net/sync/service | `[{"at": "net/sync/service/src/main/java/de/danoeh/antennapod/net/sync/service/SyncService.java:67", "has": "public Result doWork()"}, {"at": "net/sync/service/src/main/java/de/danoeh/antennapod/net/sync/service/SynchronizationQueueImpl.java:64", "has": "new OneTimeWorkRequest.Builder(SyncService.class)"}]` |  |  |  |  |  |
| gPodder and Nextcloud clients | funzionalità |  | Synchronization engine |  | OkHttp API clients for gPodder.net API v2 and Nextcloud GPodder Sync, including Nextcloud Login Flow v2 polling. | net/sync/gpoddernet | `[{"at": "net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/gpoddernet/GpodnetService.java:300", "has": "api/2/auth/%s/login.json"}, {"at": "net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/nextcloud/NextcloudLoginFlow.java:72", "has": "/index.php/login/v2"}]` |  |  |  |  |  |
| Feed | entità |  | Podcast database | Podcast database | Subscribed or previewed podcast feed record with URL, preferences, refresh state, and credentials. | model/src/main/java/de/danoeh/antennapod/model/feed/Feed.java, store:sqlite/Feeds | `[{"at": "storage/database/src/main/java/de/danoeh/antennapod/storage/database/PodDBAdapter.java:133", "has": "TABLE_NAME_FEEDS = \"Feeds\""}]` |  |  |  |  |  |
| Episode | entità |  | Podcast database | Podcast database | Podcast episode metadata, downloadable media attachment, playback position, chapters, favorites, and download log entries. | model/src/main/java/de/danoeh/antennapod/model/feed/FeedItem.java, model/src/main/java/de/danoeh/antennapod/model/feed/FeedMedia.java, store:sqlite/FeedItems, store:sqlite/FeedMedia, store:sqlite/SimpleChapters, store:sqlite/Favorites, store:sqlite/DownloadLog | `[{"at": "storage/database/src/main/java/de/danoeh/antennapod/storage/database/PodDBAdapter.java:134", "has": "TABLE_NAME_FEED_ITEMS = \"FeedItems\""}, {"at": "storage/database/src/main/java/de/danoeh/antennapod/storage/database/PodDBAdapter.java:136", "has": "TABLE_NAME_FEED_MEDIA = \"FeedMedia\""}]` |  |  |  |  |  |
| Queue | entità |  | Podcast database | Podcast database | Ordered playback queue referencing FeedItems for sequential playback. | storage/database/src/main/java/de/danoeh/antennapod/storage/database/DBWriter.java, store:sqlite/Queue | `[{"at": "storage/database/src/main/java/de/danoeh/antennapod/storage/database/PodDBAdapter.java:138", "has": "TABLE_NAME_QUEUE = \"Queue\""}]` |  |  |  |  |  |
| Database maintenance job | lavoro a orario |  | Podcast database |  | Periodic WorkManager job running every 3 days to purge old download-log entries from SQLite. | storage/database-maintenance-service | `[{"at": "storage/database-maintenance-service/src/main/java/de/danoeh/antennapod/storage/databasemaintenanceservice/DatabaseMaintenanceWorker.java:23", "has": "PeriodicWorkRequest workRequest = new PeriodicWorkRequest.Builder("}]` |  |  |  |  |  |
| SharedPreferences store | filesystem |  | Preferences and import/export storage |  | Android SharedPreferences XML files storing user settings, current playback state, sleep timer, and synchronization credentials. | storage/preferences | `[{"at": "storage/preferences/src/main/java/de/danoeh/antennapod/storage/preferences/PlaybackPreferences.java:75", "has": "PreferenceManager.getDefaultSharedPreferences(context)"}, {"at": "storage/preferences/src/main/java/de/danoeh/antennapod/storage/preferences/SynchronizationCredentials.java:19", "has": "context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE)"}]` |  |  |  |  |  |
| Automatic database backup job | lavoro a orario |  | Preferences and import/export storage |  | Periodic WorkManager job running every 3 days (when an export folder is configured) that writes a dated SQLite backup file. | storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/AutomaticDatabaseExportWorker.java, storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/DatabaseExporter.java | `[{"at": "storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/AutomaticDatabaseExportWorker.java:43", "has": "PeriodicWorkRequest workRequest = new PeriodicWorkRequest.Builder("}]` |  |  |  |  |  |
| OPML and backup files | filesystem |  | Preferences and import/export storage |  | User-selected OPML, HTML, favorites, and SQLite backup documents read or written via Android Storage Access Framework. | storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/OpmlWriter.java, storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/OpmlReader.java, storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/OpmlBackupAgent.java | `[{"at": "storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/AutomaticDatabaseExportWorker.java:76", "has": "AntennaPodBackup-%s.db"}, {"at": "storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/OpmlWriter.java:32", "has": "XmlSerializer xs = Xml.newSerializer()"}]` |  |  |  |  |  |
| CI workflow | altro |  | Build, CI and helper scripts |  | GitHub Actions pipeline validating the Gradle wrapper, XML formatting, Checkstyle, Android Lint, SpotBugs, ktlint, multi-variant unit tests, and Android emulator instrumented tests. | .github/workflows/checks.yml, .github/workflows/runEmulatorTests.sh, .github/workflows/errorPrinter.py | `[{"at": ".github/workflows/checks.yml:46", "has": "./gradlew checkstyle lint"}, {"at": ".github/workflows/checks.yml:98", "has": "./gradlew test${{ matrix.variant }}UnitTest"}]` |  |  |  |  |  |
| Release and repo automation | altro |  | Build, CI and helper scripts |  | Changelog generation workflow, contributor-list generator, Play Store screenshot automation script, and translation-threshold helper. | .github/workflows/create-changelog.yml, scripts | `[{"at": ".github/workflows/create-changelog.yml:41", "has": "python scripts/getChangelog.py"}, {"at": "scripts/createScreenshots.sh:29", "has": "./gradlew :app:installPlayDebug"}]` |  |  |  |  |  |
| Listener | attore | external |  |  | A person subscribing to, downloading, organizing, syncing, and listening to podcasts on Android, Android Auto, Wear OS, or Chromecast. |  | `[{"at": "app/src/main/java/de/danoeh/antennapod/ui/screen/AddFeedFragment.java:96", "has": "OnlineSearchFragment.newInstance(ItunesPodcastSearcher.class)"}]` | app/src/main/java/de/danoeh/antennapod/activity/MainActivity.java:141 |  |  |  |  |
| Developer | attore | external |  |  | A contributor building, testing, linting, or generating release changelogs and store screenshots for AntennaPod. |  | `[{"at": "AGENTS.md:34", "has": "./gradlew checkstyle lint"}]` | AGENTS.md:32 |  |  |  |  |
| Android phone or tablet | dispositivo | external |  |  | Primary Android device running the AntennaPod mobile application, SQLite database, Media3 playback service, WorkManager jobs, and home-screen widget. |  | `[{"at": "app/src/main/AndroidManifest.xml:16", "has": "<supports-screens"}]` | app/src/main/AndroidManifest.xml:16 |  |  |  |  |
| Wear OS watch | dispositivo | external |  |  | Paired Wear OS smartwatch running the companion app and communicating with the phone over Google Play Services Wearable Data Layer. |  | `[{"at": "app-wearos/src/main/AndroidManifest.xml:4", "has": "android.hardware.type.watch"}]` | app-wearos/src/main/AndroidManifest.xml:4 |  |  |  |  |
| Android Auto head unit | dispositivo | external |  |  | In-car Android Auto interface that browses podcasts and controls playback through AntennaPod's exported MediaLibraryService. |  | `[{"at": "app/src/main/res/xml/automotive_app_desc.xml:3", "has": "<uses name=\"media\"/>"}]` | app/src/main/res/xml/automotive_app_desc.xml:2 |  |  |  |  |
| Chromecast receiver | dispositivo | external |  |  | Google Cast receiver device playing remote podcast media sessions controlled by the Play-flavor CastPlayerWrapper. |  | `[{"at": "playback/cast/src/play/java/de/danoeh/antennapod/playback/cast/CastOptionsProvider.java:19", "has": "return new CastOptions.Builder()"}]` | playback/cast/src/play/java/de/danoeh/antennapod/playback/cast/CastOptionsProvider.java:18 |  |  |  |  |
| Podcast RSS and media servers | servizio o API | external |  |  | Third-party podcast publishers and CDNs serving feed XML documents, media files, JSON chapters, and episode transcripts. |  | `[{"at": "net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/remote/HttpDownloader.java:248", "has": "AntennapodHttpClient.getHttpClient()"}]` | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/remote/HttpDownloader.java:248 | piattaforma di integrazione | host podcast RSS/Atom feeds, audio and video enclosures, chapters, and transcripts | HTTP and HTTPS downloads via OkHttp |  |
| Apple Podcasts directory | servizio o API | external |  |  | Apple iTunes Search and RSS top-podcasts endpoints used for podcast search, lookup, and discovery charts. |  | `[{"at": "net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/ItunesPodcastSearcher.java:24", "has": "https://itunes.apple.com/search"}]` | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/ItunesPodcastSearcher.java:24 | piattaforma di integrazione | podcast search and country top-charts directory | HTTPS REST requests to itunes.apple.com | apple |
| PodcastIndex | servizio o API | external |  |  | PodcastIndex search API queried with SHA-1 signed API key headers from BuildConfig. |  | `[{"at": "net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/PodcastIndexPodcastSearcher.java:29", "has": "https://api.podcastindex.org/api/1.0/search/byterm"}]` | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/PodcastIndexPodcastSearcher.java:29 | piattaforma di integrazione | open podcast search directory | authenticated HTTPS REST calls to api.podcastindex.org |  |
| fyyd | servizio o API | external |  |  | fyyd podcast search API queried from the Add Podcast search screen. |  | `[{"at": "net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/FyydPodcastSearcher.java:22", "has": "https://api.fyyd.de/0.2/search/podcast"}]` | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/FyydPodcastSearcher.java:22 | piattaforma di integrazione | podcast search directory | HTTPS REST calls to api.fyyd.de |  |
| gPodder.net | servizio o API | external |  |  | gPodder.net or self-hosted gPodder-compatible server synchronizing subscriptions, devices, and episode play actions. |  | `[{"at": "net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/gpoddernet/GpodnetService.java:48", "has": "DEFAULT_BASE_HOST = \"gpodder.net\""}]` | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/gpoddernet/GpodnetService.java:48 | piattaforma di integrazione | podcast subscription and episode-action synchronization server | HTTP Basic authenticated REST API v2 |  |
| Nextcloud GPodder Sync | servizio o API | external |  |  | Nextcloud server running the gpoddersync app for authenticating via Login Flow v2 and syncing subscriptions and episode actions. |  | `[{"at": "net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/nextcloud/NextcloudSyncService.java:52", "has": "/index.php/apps/gpoddersync/subscriptions"}]` | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/nextcloud/NextcloudSyncService.java:52 | piattaforma di integrazione | self-hosted podcast subscription and episode-action synchronization | Login Flow v2 browser sign-in and REST API | nextcloud |
| Google Android Backup Service | servizio o API | external |  |  | Android cloud backup transport invoked by OpmlBackupAgent to back up and restore subscribed podcast feeds. |  | `[{"at": "app/src/main/AndroidManifest.xml:35", "has": "android:backupAgent=\".storage.importexport.OpmlBackupAgent\""}]` | app/src/main/AndroidManifest.xml:35 | provider | cloud OPML subscription backup and restore | Android BackupAgentHelper integration | google |
| GitHub | servizio o API | external |  |  | GitHub repository and Actions platform triggering builds/tests and serving pull-request and contributor data to release scripts. |  | `[{"at": ".github/workflows/checks.yml:4", "has": "pull_request:"}, {"at": "scripts/createContributors.py:16", "has": "https://api.github.com/repos/AntennaPod/AntennaPod/contributors"}]` | .github/workflows/checks.yml:4, scripts/getChangelog.py:16 | provider | source hosting, CI triggers, contributor stats, and changelog generation | GitHub Actions workflows and HTTPS REST/GraphQL API | github |

## 4. Flows

### Podcast search and subscription

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Listener, Podcast search and discovery screen, Discovery client, Apple Podcasts directory, PodcastIndex, fyyd, Podcast RSS and media servers, Feed and media parsers, Feed |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Listener | searching directories or opening a podcast feed link |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Feed | podcast feed saved to SQLite for preview or subscription |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | Podcast search and discovery screen | search query or discovery selection | attiva | app/src/main/java/de/danoeh/antennapod/ui/screen/AddFeedFragment.java:96 | OnlineSearchFragment.newInstance(ItunesPodcastSearcher.class) |
| 2 | Podcast search and discovery screen | Discovery client | directory search or top-chart request | chiama | ui/discovery/src/main/java/de/danoeh/antennapod/ui/discovery/OnlineSearchFragment.java:182 | searchProvider.search(query) |
| 3 | Discovery client | Apple Podcasts directory | iTunes search or top-list HTTPS request | chiama | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/ItunesPodcastSearcher.java:24 | https://itunes.apple.com/search |
| 4 | Discovery client | PodcastIndex | signed byterm search request | chiama | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/PodcastIndexPodcastSearcher.java:29 | https://api.podcastindex.org/api/1.0/search/byterm |
| 5 | Discovery client | fyyd | podcast search HTTPS request | chiama | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/FyydPodcastSearcher.java:22 | https://api.fyyd.de/0.2/search/podcast |
| 6 | Podcast search and discovery screen | Podcast RSS and media servers | feed XML download request | chiama | app/src/main/java/de/danoeh/antennapod/ui/screen/onlinefeedview/OnlineFeedViewActivity.java:265 | downloader.call(); |
| 7 | Podcast search and discovery screen | Feed and media parsers | downloaded feed file | chiama | app/src/main/java/de/danoeh/antennapod/ui/screen/onlinefeedview/OnlineFeedViewActivity.java:344 | handler.parseFeed(feed) |
| 8 | Podcast search and discovery screen | Feed | parsed feed and subscription preferences | scrive | app/src/main/java/de/danoeh/antennapod/ui/screen/onlinefeedview/OnlineFeedViewActivity.java:303 | FeedDatabaseWriter.updateFeed(this, feed, false) |

### Scheduled feed refresh and auto-download

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, dati |
| nodes | Android phone or tablet, Scheduled feed update job, Podcast RSS and media servers, Feed and media parsers, Feed, Episode, Episode download worker |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Android phone or tablet | WorkManager periodic feed update schedule |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Episode | new episodes inserted into SQLite |
| state change | Episode download worker | eligible new episodes queued for automatic download |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Android phone or tablet | Scheduled feed update job | hourly WorkManager schedule trigger | attiva | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/FeedUpdateManagerImpl.java:49 | PeriodicWorkRequest workRequest = new PeriodicWorkRequest.Builder( |
| 2 | Feed | Scheduled feed update job | subscribed feeds list | legge | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/FeedUpdateWorker.java:74 | toUpdate = DBReader.getFeedList() |
| 3 | Scheduled feed update job | Podcast RSS and media servers | conditional HTTP GET for feed XML | chiama | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/remote/HttpDownloader.java:250 | httpClient.newCall(httpReq.build()).execute() |
| 4 | Scheduled feed update job | Feed and media parsers | downloaded RSS/Atom document | chiama | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/remote/FeedParserTask.java:54 | result = feedHandler.parseFeed(feed) |
| 5 | Scheduled feed update job | Feed | updated feed metadata and redirect URLs | scrive | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/FeedUpdateWorker.java:241 | FeedDatabaseWriter.updateFeed( |
| 6 | Scheduled feed update job | Episode | newly discovered episodes and download log | scrive | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/FeedUpdateWorker.java:249 | DBWriter.addDownloadStatus(parserTask.getDownloadStatus()) |
| 7 | Scheduled feed update job | Episode download worker | auto-download request for new episodes | attiva | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/FeedUpdateWorker.java:116 | AutoDownloadManager.getInstance().autodownloadUndownloadedItems( |

### Episode download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Listener, Subscriptions and episode lists, Episode download worker, Episode, Podcast RSS and media servers, Downloaded media files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Listener | tapping download on an episode |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Downloaded media files | episode media file saved on device storage |
| state change | Episode | FeedMedia marked downloaded in SQLite |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | Subscriptions and episode lists | tap on episode download button | attiva | app/src/main/java/de/danoeh/antennapod/actionbutton/DownloadActionButton.java:64 | DownloadServiceInterface.get().downloadNow( |
| 2 | Subscriptions and episode lists | Episode download worker | OneTimeWorkRequest for episode media | attiva | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/DownloadServiceInterfaceImpl.java:50 | new OneTimeWorkRequest.Builder(EpisodeDownloadWorker.class) |
| 3 | Episode | Episode download worker | FeedMedia URL and destination metadata | legge | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/episode/EpisodeDownloadWorker.java:59 | FeedMedia media = DBReader.getFeedMedia(mediaId) |
| 4 | Episode download worker | Podcast RSS and media servers | HTTP range/full download request | chiama | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/remote/HttpDownloader.java:104 | Response response = newCall(httpReq) |
| 5 | Episode download worker | Downloaded media files | audio or video media bytes | scrive | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/remote/HttpDownloader.java:140 | out = new RandomAccessFile(destination, "rw") |
| 6 | Episode download worker | Episode | local file path, size, and download status | scrive | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/episode/EpisodeDownloadWorker.java:151 | DBWriter.setMediaDownloadInformation(media) |

### Audio and video playback

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Listener, Subscriptions and episode lists, Audio and video player screen, Media3 playback service, Episode, Queue, SharedPreferences store, Sync worker |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Listener | starting or controlling episode playback |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Episode | playback progress and history persisted in SQLite |
| state change | SharedPreferences store | active media and player status updated |
| state change | Sync worker | episode play action enqueued for remote sync |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | Subscriptions and episode lists | play or stream episode action | attiva | app/src/main/java/de/danoeh/antennapod/actionbutton/PlayActionButton.java:54 | new PlaybackServiceStarter(context, media).start() |
| 2 | Subscriptions and episode lists | Media3 playback service | start playback intent for FeedMedia | attiva | app/src/main/java/de/danoeh/antennapod/actionbutton/PlayActionButton.java:54 | new PlaybackServiceStarter(context, media).start() |
| 3 | Listener | Audio and video player screen | pause, seek, skip, or speed control | attiva | app/src/main/java/de/danoeh/antennapod/ui/screen/playback/audio/AudioPlayerFragment.java:207 | PlaybackController.bindToMedia3Service(getContext(), MediaController::pause) |
| 4 | Audio and video player screen | Media3 playback service | MediaController transport command | chiama | playback/service/src/main/java/de/danoeh/antennapod/playback/service/PlaybackController.java:23 | new MediaController.Builder(context, sessionToken).buildAsync() |
| 5 | Episode | Media3 playback service | episode media URI and saved position | legge | playback/service/src/main/java/de/danoeh/antennapod/playback/service/Media3PlaybackService.java:594 | return DBReader.getFeedMedia(mediaId) |
| 6 | Queue | Media3 playback service | next queued episode | legge | playback/service/src/main/java/de/danoeh/antennapod/playback/service/Media3PlaybackService.java:922 | FeedItem nextItem = DBReader.getNextInQueue(item) |
| 7 | Media3 playback service | SharedPreferences store | currently playing media ID and status | scrive | playback/service/src/main/java/de/danoeh/antennapod/playback/service/Media3PlaybackService.java:703 | PlaybackPreferences.writeMediaPlaying(currentPlayable) |
| 8 | Media3 playback service | Episode | played state, position, and playback history | scrive | playback/service/src/main/java/de/danoeh/antennapod/playback/service/Media3PlaybackService.java:778 | DBWriter.addItemToPlaybackHistory(media) |
| 9 | Media3 playback service | Sync worker | queued episode PLAY action | attiva | playback/service/src/main/java/de/danoeh/antennapod/playback/service/Media3PlaybackService.java:756 | SynchronizationQueue.getInstance().enqueueEpisodePlayed( |

### Chromecast playback casting

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, hardware |
| nodes | Listener, Media3 playback service, Google Cast integration, Chromecast receiver |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Listener | selecting a Google Cast device |
| avvio di un processo | Media3 playback service | wrapping ExoPlayer with CastPlayer on service creation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Chromecast receiver | podcast episode streamed and controlled on the Cast receiver |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | Google Cast integration | Cast route selection in toolbar | attiva | playback/cast/src/play/java/de/danoeh/antennapod/playback/cast/CastEnabledActivity.java:40 | CastButtonFactory.setUpMediaRouteButton |
| 2 | Media3 playback service | Google Cast integration | ExoPlayer wrapped in CastPlayer | chiama | playback/service/src/main/java/de/danoeh/antennapod/playback/service/Media3PlaybackService.java:139 | CastPlayerWrapper.wrap(exoPlayer, this) |
| 3 | Google Cast integration | Chromecast receiver | remote Cast media session and metadata | trasferisce | playback/cast/src/play/java/de/danoeh/antennapod/playback/cast/CastPlayerWrapper.java:32 | new RemoteCastPlayer.Builder(context) |

### Android Auto media browsing and playback

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, hardware |
| nodes | Android Auto head unit, Media3 playback service, Feed, Episode, Queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento hardware | Android Auto head unit | in-car MediaBrowser connection or voice search |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Media3 playback service | browsable podcast media items served to Android Auto |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Android Auto head unit | Media3 playback service | MediaBrowser library root, children, and voice search requests | chiama | playback/service/src/main/java/de/danoeh/antennapod/playback/service/internal/MediaLibrarySessionCallback.java:433 | public ListenableFuture<LibraryResult<ImmutableList<MediaItem>>> onGetChildren( |
| 2 | Feed | Media3 playback service | subscribed podcasts list | legge | playback/service/src/main/java/de/danoeh/antennapod/playback/service/internal/MediaLibrarySessionCallback.java:453 | Single.fromCallable(DBReader::getFeedList) |
| 3 | Queue | Media3 playback service | queued episodes | legge | playback/service/src/main/java/de/danoeh/antennapod/playback/service/internal/MediaLibrarySessionCallback.java:487 | case MEDIA_ID_QUEUE -> DBReader.getQueue() |
| 4 | Episode | Media3 playback service | downloaded and searched episodes | legge | playback/service/src/main/java/de/danoeh/antennapod/playback/service/internal/MediaLibrarySessionCallback.java:529 | DBReader.searchFeedItems(0, query, FeedItemFilter.unfiltered()) |

### Wear OS remote browsing and playback control

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, hardware |
| nodes | Listener, Watch browse and playback screens, Watch Wear OS sync service, Phone Wear OS listener, Queue, Feed, Media3 playback service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Listener | interacting with the Wear OS watch app |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Watch browse and playback screens | feeds, queue, and now-playing state rendered on the watch |
| state change | Media3 playback service | phone playback started, paused, skipped, or speed-adjusted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | Watch browse and playback screens | browse list or tap playback action on watch | attiva | app-wearos/src/main/java/de/danoeh/antennapod/wearos/MainListActivity.kt:67 | startActivity(Intent(this, FeedListActivity::class.java)) |
| 2 | Watch browse and playback screens | Watch Wear OS sync service | WearDataPaths request or control path | chiama | app-wearos/src/main/java/de/danoeh/antennapod/wearos/sync/WearMessageSender.kt:18 | Wearable.getMessageClient(context).sendMessage |
| 3 | Watch Wear OS sync service | Phone Wear OS listener | Wearable MessageClient message | trasferisce | app/src/play/java/de/danoeh/antennapod/WearListenerService.java:65 | public void onMessageReceived(MessageEvent event) |
| 4 | Queue | Phone Wear OS listener | serialized queue episodes | legge | app/src/play/java/de/danoeh/antennapod/WearListenerService.java:115 | WearSerializer.episodesToBytes(DBReader.getQueue()) |
| 5 | Feed | Phone Wear OS listener | serialized feed list | legge | app/src/play/java/de/danoeh/antennapod/WearListenerService.java:126 | WearSerializer.feedsToBytes(DBReader.getFeedList()) |
| 6 | Phone Wear OS listener | Media3 playback service | play, pause, skip, or speed command | attiva | app/src/play/java/de/danoeh/antennapod/WearListenerService.java:168 | new PlaybackServiceStarter(this, item.getMedia()).start() |
| 7 | Phone Wear OS listener | Watch Wear OS sync service | serialized feeds, episodes, or now-playing state | trasferisce | app/src/play/java/de/danoeh/antennapod/WearListenerService.java:173 | Wearable.getMessageClient(this).sendMessage(nodeId, path, payload) |
| 8 | Watch Wear OS sync service | Watch browse and playback screens | updated WearDataRepository StateFlow | trasferisce | app-wearos/src/main/java/de/danoeh/antennapod/wearos/sync/WearDataListenerService.kt:19 | WearDataRepository.updateNowPlaying( |

### Home screen widget playback update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Android phone or tablet, Home screen widget, SharedPreferences store, Episode |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Android phone or tablet | AppWidget update broadcast or playback state change |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Home screen widget | updated widget cover art, title, and playback controls |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Android phone or tablet | Home screen widget | APPWIDGET_UPDATE or FORCE_WIDGET_UPDATE broadcast | attiva | ui/widget/src/main/AndroidManifest.xml:19 | android.appwidget.action.APPWIDGET_UPDATE |
| 2 | SharedPreferences store | Home screen widget | currently playing FeedMedia ID | legge | ui/widget/src/main/java/de/danoeh/antennapod/ui/widget/WidgetUpdaterWorker.java:47 | PlaybackPreferences.getCurrentlyPlayingFeedMediaId() |
| 3 | Episode | Home screen widget | episode title, cover, position, and duration | legge | ui/widget/src/main/java/de/danoeh/antennapod/ui/widget/WidgetUpdaterWorker.java:47 | DBReader.getFeedMedia( |

### Listening statistics and Echo recap

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Listener, Statistics and Echo screen, Episode, Feed |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Listener | opening Statistics or AntennaPod Echo |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Statistics and Echo screen | listening time charts and annual Echo summary |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | Statistics and Echo screen | open Statistics or Echo recap | attiva | ui/statistics/src/main/java/de/danoeh/antennapod/ui/statistics/StatisticsFragment.java:115 | startActivity(new Intent(getContext(), EchoActivity.class)) |
| 2 | Episode | Statistics and Echo screen | played durations and playback timestamps | legge | ui/echo/src/main/java/de/danoeh/antennapod/ui/echo/EchoActivity.java:140 | DBReader.getStatistics( |
| 3 | Feed | Statistics and Echo screen | podcast titles and download totals | legge | storage/database/src/main/java/de/danoeh/antennapod/storage/database/PodDBAdapter.java:1308 | INNER JOIN " + TABLE_NAME_FEEDS |

### gPodder.net account sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Listener, Settings and synchronization screen, gPodder and Nextcloud clients, gPodder.net, SharedPreferences store, Sync worker |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Listener | signing in to gPodder.net in Synchronization settings |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | SharedPreferences store | gPodder credentials and device ID stored locally |
| state change | Sync worker | initial synchronization job enqueued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | Settings and synchronization screen | gPodder host URL, username, password, and device choice | attiva | ui/preferences/src/main/java/de/danoeh/antennapod/ui/preferences/screen/synchronization/GpodderAuthenticationFragment.java:152 | login.setOnClickListener( |
| 2 | Settings and synchronization screen | gPodder and Nextcloud clients | login and device list calls | chiama | ui/preferences/src/main/java/de/danoeh/antennapod/ui/preferences/screen/synchronization/GpodderAuthenticationFragment.java:169 | service.login() |
| 3 | gPodder and Nextcloud clients | gPodder.net | HTTP Basic POST to /api/2/auth/{user}/login.json and GET devices | chiama | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/gpoddernet/GpodnetService.java:300 | api/2/auth/%s/login.json |
| 4 | Settings and synchronization screen | SharedPreferences store | host URL, username, password, and device ID | scrive | ui/preferences/src/main/java/de/danoeh/antennapod/ui/preferences/screen/synchronization/GpodderAuthenticationFragment.java:301 | SynchronizationCredentials.setUsername(username) |
| 5 | Settings and synchronization screen | Sync worker | immediate initial sync trigger | attiva | ui/preferences/src/main/java/de/danoeh/antennapod/ui/preferences/screen/synchronization/GpodderAuthenticationFragment.java:278 | SynchronizationQueue.getInstance().syncImmediately() |

### Nextcloud Login Flow v2 sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Listener, Settings and synchronization screen, gPodder and Nextcloud clients, Nextcloud GPodder Sync, SharedPreferences store, Sync worker |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Listener | connecting a Nextcloud server in Synchronization settings |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | SharedPreferences store | Nextcloud app password and server saved locally |
| state change | Sync worker | full synchronization job enqueued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | Settings and synchronization screen | Nextcloud server URL | attiva | ui/preferences/src/main/java/de/danoeh/antennapod/ui/preferences/screen/synchronization/NextcloudAuthenticationFragment.java:46 | chooseHostButton.setOnClickListener |
| 2 | Settings and synchronization screen | gPodder and Nextcloud clients | start Nextcloud Login Flow v2 | chiama | ui/preferences/src/main/java/de/danoeh/antennapod/ui/preferences/screen/synchronization/NextcloudAuthenticationFragment.java:63 | nextcloudLoginFlow.start() |
| 3 | gPodder and Nextcloud clients | Nextcloud GPodder Sync | POST /index.php/login/v2, browser approval, and token polling | chiama | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/nextcloud/NextcloudLoginFlow.java:72 | /index.php/login/v2 |
| 4 | Settings and synchronization screen | SharedPreferences store | server URL, username, and generated app password | scrive | ui/preferences/src/main/java/de/danoeh/antennapod/ui/preferences/screen/synchronization/NextcloudAuthenticationFragment.java:96 | SynchronizationCredentials.setPassword(password) |
| 5 | Settings and synchronization screen | Sync worker | initial full synchronization request | attiva | ui/preferences/src/main/java/de/danoeh/antennapod/ui/preferences/screen/synchronization/NextcloudAuthenticationFragment.java:99 | SynchronizationQueue.getInstance().fullSync() |

### Subscription and episode-action synchronization

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo, dati |
| nodes | Sync worker, SharedPreferences store, Feed, Episode, gPodder and Nextcloud clients, gPodder.net, Nextcloud GPodder Sync |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Sync worker | WorkManager execution of SyncService after queued changes or user sync |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | gPodder.net | remote gPodder subscriptions and episode actions updated |
| state change | Nextcloud GPodder Sync | remote Nextcloud subscriptions and episode actions updated |
| state change | Episode | local playback states reconciled with remote actions |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | SharedPreferences store | Sync worker | active sync provider and credentials | legge | net/sync/service/src/main/java/de/danoeh/antennapod/net/sync/service/SyncService.java:68 | ISyncService activeSyncProvider = getActiveSyncProvider() |
| 2 | Feed | Sync worker | local subscription URLs | legge | net/sync/service/src/main/java/de/danoeh/antennapod/net/sync/service/SyncService.java:147 | DBReader.getFeedListDownloadUrls(true) |
| 3 | Episode | Sync worker | local episode play states | legge | net/sync/service/src/main/java/de/danoeh/antennapod/net/sync/service/SyncService.java:278 | DBReader.getFeedItemByGuidOrEpisodeUrl( |
| 4 | Sync worker | gPodder and Nextcloud clients | subscription and episode-action deltas | chiama | net/sync/service/src/main/java/de/danoeh/antennapod/net/sync/service/SyncService.java:80 | syncSubscriptions(activeSyncProvider) |
| 5 | gPodder and Nextcloud clients | gPodder.net | gPodder v2 subscription and episode action sync requests | chiama | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/gpoddernet/GpodnetService.java:190 | api/2/subscriptions/%s/%s.json |
| 6 | gPodder and Nextcloud clients | Nextcloud GPodder Sync | Nextcloud gpoddersync subscription and episode action requests | chiama | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/nextcloud/NextcloudSyncService.java:71 | /index.php/apps/gpoddersync/subscription_change/create |
| 7 | Sync worker | Feed | remote subscription removals | scrive | net/sync/service/src/main/java/de/danoeh/antennapod/net/sync/service/SyncService.java:184 | DBWriter.removeFeedWithDownloadUrl( |
| 8 | Sync worker | Episode | remote playback positions and played states | scrive | net/sync/service/src/main/java/de/danoeh/antennapod/net/sync/service/SyncService.java:307 | DBWriter.setItemList(updatedItems) |

### OPML import and export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Listener, Settings and synchronization screen, OPML and backup files, Feed, Scheduled feed update job, Google Android Backup Service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Listener | importing or exporting OPML/HTML/favorites in Import/Export settings |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | OPML and backup files | subscriptions written to user storage |
| state change | Scheduled feed update job | imported feeds queued for download |
| state change | Google Android Backup Service | OPML backup synced with Android Backup Service |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Listener | Settings and synchronization screen | select OPML file to import or export destination | attiva | app/src/main/java/de/danoeh/antennapod/ui/screen/preferences/ImportExportPreferencesFragment.java:90 | new Intent(getContext(), OpmlImportActivity.class) |
| 2 | OPML and backup files | Settings and synchronization screen | parsed OPML podcast outlines | legge | app/src/main/java/de/danoeh/antennapod/activity/OpmlImportActivity.java:232 | OpmlReader opmlReader = new OpmlReader() |
| 3 | Settings and synchronization screen | Scheduled feed update job | refresh newly imported feeds | attiva | app/src/main/java/de/danoeh/antennapod/activity/OpmlImportActivity.java:127 | FeedUpdateManager.getInstance().runOnce(this) |
| 4 | Feed | Settings and synchronization screen | subscribed podcast list for export | legge | app/src/main/java/de/danoeh/antennapod/ui/screen/preferences/ImportExportPreferencesFragment.java:365 | OpmlWriter.writeDocument(DBReader.getFeedList(), writer) |
| 5 | Settings and synchronization screen | OPML and backup files | OPML, HTML, or favorites document | scrive | storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/OpmlWriter.java:32 | XmlSerializer xs = Xml.newSerializer() |
| 6 | OPML and backup files | Google Android Backup Service | compressed OPML subscription backup | trasferisce | storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/OpmlBackupAgent.java:81 | OpmlWriter.writeDocument(DBReader.getFeedList(), writer) |

### Scheduled database backup and restore

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo, dati |
| nodes | Android phone or tablet, Automatic database backup job, SharedPreferences store, Podcast database, OPML and backup files, Settings and synchronization screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Android phone or tablet | 3-day periodic WorkManager backup trigger |
| controllo dell'interfaccia | Settings and synchronization screen | manual database export or restore |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | OPML and backup files | SQLite backup written to chosen document folder |
| state change | Podcast database | SQLite database replaced on restore |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Android phone or tablet | Automatic database backup job | 3-day WorkManager backup schedule | attiva | storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/AutomaticDatabaseExportWorker.java:43 | PeriodicWorkRequest workRequest = new PeriodicWorkRequest.Builder( |
| 2 | SharedPreferences store | Automatic database backup job | configured export folder URI | legge | storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/AutomaticDatabaseExportWorker.java:58 | UserPreferences.getAutomaticExportFolder() |
| 3 | Podcast database | Automatic database backup job | Antennapod.db SQLite snapshot | legge | storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/DatabaseExporter.java:46 | context.getDatabasePath(PodDBAdapter.DATABASE_NAME) |
| 4 | Automatic database backup job | OPML and backup files | dated AntennaPodBackup-YYYY-MM-DD.db file | scrive | storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/AutomaticDatabaseExportWorker.java:78 | documentFolder.createFile("application/x-sqlite3", filename) |
| 5 | OPML and backup files | Settings and synchronization screen | selected SQLite backup file for manual import | legge | app/src/main/java/de/danoeh/antennapod/ui/screen/preferences/ImportExportPreferencesFragment.java:262 | DatabaseExporter.importBackup(uri, getContext()) |
| 6 | Settings and synchronization screen | Podcast database | restored Antennapod.db file | scrive | storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/DatabaseExporter.java:90 | File currentDB = context.getDatabasePath(PodDBAdapter.DATABASE_NAME) |

### Scheduled database maintenance

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Android phone or tablet, Database maintenance job, Podcast database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Android phone or tablet | 3-day periodic WorkManager maintenance trigger |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Podcast database | stale DownloadLog entries pruned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Android phone or tablet | Database maintenance job | 3-day WorkManager maintenance schedule | attiva | storage/database-maintenance-service/src/main/java/de/danoeh/antennapod/storage/databasemaintenanceservice/DatabaseMaintenanceWorker.java:23 | PeriodicWorkRequest workRequest = new PeriodicWorkRequest.Builder( |
| 2 | Database maintenance job | Podcast database | deletion of old DownloadLog rows | scrive | storage/database-maintenance-service/src/main/java/de/danoeh/antennapod/storage/databasemaintenanceservice/DatabaseMaintenanceWorker.java:38 | adapter.clearOldDownloadLog() |

### Continuous integration and emulator testing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, CI workflow, Android app, Wear OS companion app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push or pull request on GitHub |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CI workflow | static analysis, unit test, emulator test status, and debug APK artifact |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | CI workflow | pull request or push to master/develop | attiva | .github/workflows/checks.yml:4 | pull_request: |
| 2 | CI workflow | Android app | checkstyle, lint, SpotBugs, variant builds, unit tests, and Android emulator Espresso tests | chiama | .github/workflows/checks.yml:98 | ./gradlew test${{ matrix.variant }}UnitTest |
| 3 | CI workflow | Wear OS companion app | ktlint, lint, and variant APK assembly | chiama | .github/workflows/checks.yml:95 | ./gradlew assemble${{ matrix.variant }} |

### Release changelog generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Release and repo automation, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | triggering the Create Changelog workflow |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Release and repo automation | changelog markdown artifact uploaded to GitHub Actions |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Release and repo automation | workflow_dispatch with base_ref and head_ref | attiva | .github/workflows/create-changelog.yml:4 | workflow_dispatch: |
| 2 | GitHub | Release and repo automation | merged PR metadata and labels via GitHub API | legge | scripts/getChangelog.py:33 | response = requests.post( |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| gradle-project | . | build.gradle |
| gradle-project | app | app/build.gradle |
| gradle-project | app-wearos | app-wearos/build.gradle |
| gradle-project | event | event/build.gradle |
| gradle-project | model | model/build.gradle |
| gradle-project | system | system/build.gradle |
| gradle-project | net/common | net/common/build.gradle |
| gradle-project | net/discovery | net/discovery/build.gradle |
| gradle-project | net/download/service-interface | net/download/service-interface/build.gradle |
| gradle-project | net/download/service | net/download/service/build.gradle |
| gradle-project | net/ssl | net/ssl/build.gradle |
| gradle-project | net/sync/gpoddernet | net/sync/gpoddernet/build.gradle |
| gradle-project | net/sync/service-interface | net/sync/service-interface/build.gradle |
| gradle-project | net/sync/service | net/sync/service/build.gradle |
| gradle-project | net/sync/wear-interface | net/sync/wear-interface/build.gradle |
| gradle-project | parser/feed | parser/feed/build.gradle |
| gradle-project | parser/media | parser/media/build.gradle |
| gradle-project | parser/transcript | parser/transcript/build.gradle |
| gradle-project | playback/base | playback/base/build.gradle |
| gradle-project | playback/cast | playback/cast/build.gradle |
| gradle-project | playback/service | playback/service/build.gradle |
| gradle-project | storage/database | storage/database/build.gradle |
| gradle-project | storage/database-maintenance-service | storage/database-maintenance-service/build.gradle |
| gradle-project | storage/importexport | storage/importexport/build.gradle |
| gradle-project | storage/preferences | storage/preferences/build.gradle |
| gradle-project | ui/app-start-intent | ui/app-start-intent/build.gradle |
| gradle-project | ui/chapters | ui/chapters/build.gradle |
| gradle-project | ui/common | ui/common/build.gradle |
| gradle-project | ui/discovery | ui/discovery/build.gradle |
| gradle-project | ui/echo | ui/echo/build.gradle |
| gradle-project | ui/episodes | ui/episodes/build.gradle |
| gradle-project | ui/glide | ui/glide/build.gradle |
| gradle-project | ui/i18n | ui/i18n/build.gradle |
| gradle-project | ui/notifications | ui/notifications/build.gradle |
| gradle-project | ui/preferences | ui/preferences/build.gradle |
| gradle-project | ui/statistics | ui/statistics/build.gradle |
| gradle-project | ui/widget | ui/widget/build.gradle |
| gradle-project | ui/transcript | ui/transcript/build.gradle |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| : |  | . | gradle | build.gradle |  | groovy, toml, yaml, shell, python | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "agp", "version": "9.0.1", "declared_in": "gradle/libs.versions.toml:2"}, {"tool": "kotlin", "version": "2.3.20", "declared_in": "gradle/libs.versions.toml:3"}]` | gradle, android-gradle-plugin, version-catalog, checkstyle, spotbugs, ktlint, github-actions | no | Gradle root of AntennaPod: declares the plugins, the shared Checkstyle and SpotBugs configuration and the 37 subprojects; it has no code of its own. |
| :app | android | app | gradle | app/build.gradle |  | css, groovy, java, xml | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-application, androidx-appcompat, androidx-core, androidx-fragment, androidx-media, androidx-preference, androidx-recyclerview, awaitility, checkstyle, commons-io, commons-lang3, espresso, eventbus, glide, gradle, gradle-play-publisher, jsoup, junit, material-design, media3, media3-session, media3-ui, nanohttpd, okhttp, product-flavors-free-play, robolectric, rxandroid, rxjava, spotbugs, storage-access-framework, view-binding, viewpager2, wearable-data-layer, workmanager | yes | The AntennaPod podcast manager for Android phones, tablets and Android Auto: activities, fragments and the application class, in free and play flavors. |
| :app-wearos | android | app-wearos | gradle | app-wearos/build.gradle |  | groovy, kotlin, xml | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "kotlin", "version": "2.3.20", "declared_in": "gradle/libs.versions.toml:3"}, {"tool": "android-min-sdk", "version": "25", "declared_in": "app-wearos/build.gradle:15"}]` | android, android-application, androidx-appcompat, androidx-core-ktx, androidx-lifecycle, checkstyle, gradle, jetpack-compose, junit, kotlin, kotlin-coroutines, ktlint, product-flavors-free-play, spotbugs, view-binding, wear-compose, wear-compose-material3, wear-os, wearable-data-layer | yes | The Wear OS companion app of AntennaPod, written in Kotlin with Compose for Wear OS, that shows and controls playback from the watch. |
| :event | library | event | gradle | event/build.gradle |  | groovy, java | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-core, checkstyle, gradle, spotbugs, view-binding | no | EventBus event classes exchanged between the modules (feed, download, queue, playback and sync events). |
| :model | library | model | gradle | model/build.gradle |  | groovy, java | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-media, checkstyle, commons-lang3, gradle, junit, mockito, spotbugs, view-binding | no | The data model of AntennaPod: feeds, feed items, media, chapters, download requests and results, playback state. |
| :system | library | system | gradle | system/build.gradle |  | groovy, java | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, checkstyle, commons-io, gradle, spotbugs, view-binding | no | System utilities: crash report writer, package and thread helpers. |
| :net:common | library | net/common | gradle | net/common/build.gradle |  | groovy, java, xml | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, checkstyle, gradle, junit, okhttp, product-flavors-free-play, robolectric, spotbugs, view-binding | no | Shared networking code: the OkHttp client, authorization and user agent interceptors, URL and network checks. |
| :net:discovery | library | net/discovery | gradle | net/discovery/build.gradle |  | groovy, java | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, checkstyle, gradle, okhttp, product-flavors-free-play, rxandroid, rxjava, spotbugs, view-binding | no | Podcast search clients for Apple Podcasts (iTunes), fyyd and PodcastIndex, and the top list loader. |
| :net:download:service-interface | library | net/download/service-interface | gradle | net/download/service-interface/build.gradle |  | groovy, java | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, checkstyle, commons-io, commons-lang3, gradle, junit, product-flavors-free-play, robolectric, spotbugs, view-binding | no | Interface of the download service: download request creation, feed update and auto-download managers with their stubs. |
| :net:download:service | library | net/download/service | gradle | net/download/service/build.gradle |  | groovy, java, xml | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-core, androidx-preference, awaitility, checkstyle, commons-io, commons-lang3, eventbus, glide, gradle, guava, junit, material-design, mockito, okhttp, product-flavors-free-play, robolectric, rxandroid, rxjava, spotbugs, storage-access-framework, view-binding, workmanager | no | The download service: WorkManager workers that download episodes and refresh feeds, automatic download and episode cleanup algorithms. |
| :net:ssl | library | net/ssl | gradle | net/ssl/build.gradle |  | groovy, java | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-appcompat, checkstyle, conscrypt, google-play-services, gradle, okhttp, product-flavors-free-play, spotbugs, view-binding | no | TLS setup for the HTTP client: security provider installer (Conscrypt or Play Services by flavor), backported CA certificates and trust managers. |
| :net:sync:gpoddernet | library | net/sync/gpoddernet | gradle | net/sync/gpoddernet/build.gradle |  | groovy, java | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-appcompat, checkstyle, commons-io, commons-lang3, gradle, junit, okhttp, rxandroid, rxjava, spotbugs, view-binding | no | Synchronization clients for gPodder.net and the Nextcloud GPodder Sync app. |
| :net:sync:service-interface | library | net/sync/service-interface | gradle | net/sync/service-interface/build.gradle |  | groovy, java | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, checkstyle, gradle, rxandroid, rxjava, spotbugs, view-binding | no | Interface of the synchronization service: episode actions, subscription changes and the synchronization queue. |
| :net:sync:service | library | net/sync/service | gradle | net/sync/service/build.gradle |  | groovy, java, xml | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-core, checkstyle, commons-lang3, eventbus, gradle, guava, junit, okhttp, product-flavors-free-play, rxandroid, rxjava, spotbugs, view-binding, workmanager | no | The synchronization service: the WorkManager job that syncs subscriptions and episode actions, and the queue storage. |
| :net:sync:wear-interface | library | net/sync/wear-interface | gradle | net/sync/wear-interface/build.gradle |  | groovy, java, xml | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, checkstyle, gradle, junit, robolectric, spotbugs, view-binding, wearable-data-layer | no | Data paths and serialization of the Wearable Data Layer messages shared by the phone app and the Wear OS app. |
| :parser:feed | library | parser/feed | gradle | parser/feed/build.gradle |  | groovy, java, xml | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-core, checkstyle, commons-io, commons-lang3, gradle, jsoup, junit, robolectric, spotbugs, view-binding | no | RSS and Atom feed parser with its namespace handlers (iTunes, Media, Podcasting 2.0) and the PodcastIndex chapter parser. |
| :parser:media | library | parser/media | gradle | parser/media/build.gradle |  | groovy, java | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, checkstyle, commons-io, gradle, junit, robolectric, spotbugs, view-binding | no | Readers of media file metadata and chapters: ID3, M4A and Vorbis comments. |
| :parser:transcript | library | parser/transcript | gradle | parser/transcript/build.gradle |  | groovy, java | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-core, checkstyle, commons-io, commons-lang3, gradle, jsoup, junit, robolectric, spotbugs, view-binding | no | Parsers of episode transcripts in JSON, SRT and VTT. |
| :playback:base | library | playback/base | gradle | playback/base/build.gradle |  | groovy, java | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-preference, checkstyle, exoplayer, glide, gradle, junit, media3-session, product-flavors-free-play, robolectric, spotbugs, view-binding | no | Base playback types shared by the players: player status, media item adapter, rewind-after-pause rules. |
| :playback:cast | library | playback/cast | gradle | playback/cast/build.gradle |  | groovy, java, xml | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-appcompat, checkstyle, eventbus, exoplayer, google-cast, gradle, media3-cast, mediarouter, product-flavors-free-play, spotbugs, view-binding | no | Chromecast support: the Cast-enabled activity and player wrapper in the play flavor, stubs in the free flavor. |
| :playback:service | library | playback/service | gradle | playback/service/build.gradle |  | groovy, java, xml | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-auto, android-library, androidx-appcompat, androidx-core, androidx-media, checkstyle, commons-lang3, eventbus, exoplayer, glide, gradle, junit, media3-session, media3-ui, mockito, product-flavors-free-play, robolectric, rxandroid, rxjava, spotbugs, view-binding | no | The Media3 playback service with its media session and library callback, playback controller and sleep timers. |
| :storage:database | library | storage/database | gradle | storage/database/build.gradle |  | groovy, java | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-core, checkstyle, commons-io, commons-lang3, eventbus, gradle, guava, junit, product-flavors-free-play, robolectric, spotbugs, sqlite, storage-access-framework, view-binding | no | The SQLite database of AntennaPod: schema and upgrades, readers and writers of feeds, episodes and the queue. |
| :storage:database-maintenance-service | library | storage/database-maintenance-service | gradle | storage/database-maintenance-service/build.gradle |  | groovy, java, xml | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-core, checkstyle, gradle, guava, product-flavors-free-play, spotbugs, view-binding, workmanager | no | The WorkManager worker that does periodic database maintenance. |
| :storage:importexport | library | storage/importexport | gradle | storage/importexport/build.gradle |  | groovy, html, java, xml | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-core, checkstyle, commons-io, eventbus, gradle, guava, junit, product-flavors-free-play, robolectric, rxandroid, rxjava, spotbugs, storage-access-framework, view-binding, workmanager | no | Import and export: OPML reader and writer, HTML and favorites export, database export and the automatic backup worker. |
| :storage:preferences | library | storage/preferences | gradle | storage/preferences/build.gradle |  | groovy, java, xml | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-fragment, androidx-preference, checkstyle, gradle, shared-preferences, spotbugs, view-binding | no | SharedPreferences access: user, playback, sleep timer and synchronization settings. |
| :ui:app-start-intent | library | ui/app-start-intent | gradle | ui/app-start-intent/build.gradle |  | groovy, java, xml | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, checkstyle, gradle, media3, media3-session, spotbugs, view-binding | no | Builders of the intents that open the app's activities (main, video player, online feed view, playback speed). |
| :ui:chapters | library | ui/chapters | gradle | ui/chapters/build.gradle |  | groovy, java | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, checkstyle, commons-io, commons-lang3, gradle, junit, okhttp, product-flavors-free-play, robolectric, spotbugs, view-binding | no | Chapter loading and merging from the feed, the media file and PodcastIndex chapter files. |
| :ui:common | library | ui/common | gradle | ui/common/build.gradle |  | groovy, java, xml | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-appcompat, checkstyle, commons-io, commons-lang3, gradle, junit, material-design, spotbugs, view-binding, viewpager2 | no | Shared Android UI code: views, dialogs, formatters and helpers used by the screens. |
| :ui:discovery | library | ui/discovery | gradle | ui/discovery/build.gradle |  | groovy, java, xml | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-appcompat, checkstyle, eventbus, glide, gradle, material-design, product-flavors-free-play, rxandroid, rxjava, spotbugs, view-binding | no | The podcast discovery and online search screens. |
| :ui:echo | library | ui/echo | gradle | ui/echo/build.gradle |  | groovy, java, xml | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-appcompat, checkstyle, glide, gradle, material-design, product-flavors-free-play, rxandroid, rxjava, spotbugs, view-binding | no | The AntennaPod Echo year-in-review screens. |
| :ui:episodes | library | ui/episodes | gradle | ui/episodes/build.gradle |  | groovy, java | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-appcompat, androidx-core, checkstyle, gradle, material-design, spotbugs, view-binding | no | Helpers for showing episodes: image resources, playback speed and time conversion. |
| :ui:glide | library | ui/glide | gradle | ui/glide/build.gradle |  | groovy, java | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, checkstyle, commons-io, glide, glide-okhttp, gradle, okhttp, product-flavors-free-play, spotbugs, view-binding | no | Glide image loading module: model loaders for covers, chapter images and placeholders over OkHttp. |
| :ui:i18n | library | ui/i18n | gradle | ui/i18n/build.gradle |  | groovy, xml | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, checkstyle, gradle, spotbugs, view-binding | no | The translated string resources of the app. |
| :ui:notifications | library | ui/notifications | gradle | ui/notifications/build.gradle |  | groovy, java, xml | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-core, checkstyle, gradle, spotbugs, view-binding | no | Notification channels and notification helpers. |
| :ui:preferences | library | ui/preferences | gradle | ui/preferences/build.gradle |  | groovy, java, xml | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-appcompat, androidx-fragment, androidx-preference, androidx-recyclerview, checkstyle, eventbus, glide, gradle, material-design, okhttp, product-flavors-free-play, rxandroid, rxjava, spotbugs, view-binding, workmanager | no | The settings screens and their preference widgets and dialogs. |
| :ui:statistics | library | ui/statistics | gradle | ui/statistics/build.gradle |  | groovy, java, xml | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-appcompat, androidx-core, androidx-fragment, androidx-recyclerview, checkstyle, eventbus, glide, gradle, material-design, product-flavors-free-play, rxandroid, rxjava, spotbugs, view-binding, viewpager2 | no | The statistics screens: playback, subscription, download and yearly statistics with their charts. |
| :ui:widget | library | ui/widget | gradle | ui/widget/build.gradle |  | groovy, java, xml | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, androidx-appcompat, checkstyle, glide, gradle, guava, media3, product-flavors-free-play, spotbugs, view-binding, workmanager | no | The home screen player widget, its configuration activity and updater worker. |
| :ui:transcript | library | ui/transcript | gradle | ui/transcript/build.gradle |  | groovy, java | `[{"tool": "gradle", "version": "9.3.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": "common.gradle:37"}, {"tool": "android-compile-sdk", "version": "36", "declared_in": "common.gradle:2"}, {"tool": "android-min-sdk", "version": "23", "declared_in": "common.gradle:6"}]` | android, android-library, checkstyle, commons-io, commons-lang3, gradle, okhttp, product-flavors-free-play, spotbugs, view-binding | no | Loading of an episode's transcript from its file or URL. |

## 7. Edges between modules

| kind | from | to | at | note |
| --- | --- | --- | --- | --- |
| dependency | :app | :event | app/build.gradle:60 |  |
| dependency | :app | :model | app/build.gradle:61 |  |
| dependency | :app | :net:common | app/build.gradle:62 |  |
| dependency | :app | :net:discovery | app/build.gradle:63 |  |
| dependency | :app | :net:download:service-interface | app/build.gradle:64 |  |
| dependency | :app | :net:download:service | app/build.gradle:65 |  |
| dependency | :app | :net:ssl | app/build.gradle:66 |  |
| dependency | :app | :net:sync:service | app/build.gradle:67 |  |
| dependency | :app | :net:sync:wear-interface | app/build.gradle:68 |  |
| dependency | :app | :parser:feed | app/build.gradle:69 |  |
| dependency | :app | :parser:transcript | app/build.gradle:70 |  |
| dependency | :app | :playback:base | app/build.gradle:71 |  |
| dependency | :app | :playback:cast | app/build.gradle:72 |  |
| dependency | :app | :storage:database | app/build.gradle:73 |  |
| dependency | :app | :storage:database-maintenance-service | app/build.gradle:74 |  |
| dependency | :app | :storage:importexport | app/build.gradle:75 |  |
| dependency | :app | :storage:preferences | app/build.gradle:76 |  |
| dependency | :app | :system | app/build.gradle:77 |  |
| dependency | :app | :ui:app-start-intent | app/build.gradle:78 |  |
| dependency | :app | :ui:common | app/build.gradle:79 |  |
| dependency | :app | :ui:discovery | app/build.gradle:80 |  |
| dependency | :app | :ui:echo | app/build.gradle:81 |  |
| dependency | :app | :ui:episodes | app/build.gradle:82 |  |
| dependency | :app | :ui:glide | app/build.gradle:83 |  |
| dependency | :app | :ui:i18n | app/build.gradle:84 |  |
| dependency | :app | :ui:notifications | app/build.gradle:85 |  |
| dependency | :app | :ui:widget | app/build.gradle:86 |  |
| dependency | :app | :ui:preferences | app/build.gradle:87 |  |
| dependency | :app | :ui:statistics | app/build.gradle:88 |  |
| dependency | :app | :net:sync:service-interface | app/build.gradle:89 |  |
| dependency | :app | :playback:service | app/build.gradle:90 |  |
| dependency | :app | :ui:chapters | app/build.gradle:91 |  |
| dependency | :app | :ui:transcript | app/build.gradle:92 |  |
| dependency | :app-wearos | :model | app-wearos/build.gradle:60 |  |
| dependency | :app-wearos | :ui:common | app-wearos/build.gradle:61 |  |
| dependency | :app-wearos | :ui:notifications | app-wearos/build.gradle:62 |  |
| dependency | :app-wearos | :net:sync:wear-interface | app-wearos/build.gradle:63 |  |
| dependency | :event | :model | event/build.gradle:11 |  |
| dependency | :system | :storage:preferences | system/build.gradle:11 |  |
| dependency | :net:common | :model | net/common/build.gradle:16 |  |
| dependency | :net:common | :net:ssl | net/common/build.gradle:17 |  |
| dependency | :net:common | :storage:preferences | net/common/build.gradle:18 |  |
| dependency | :net:discovery | :model | net/discovery/build.gradle:22 |  |
| dependency | :net:discovery | :net:common | net/discovery/build.gradle:23 |  |
| dependency | :net:discovery | :storage:preferences | net/discovery/build.gradle:24 |  |
| dependency | :net:discovery | :ui:i18n | net/discovery/build.gradle:25 |  |
| dependency | :net:download:service-interface | :model | net/download/service-interface/build.gradle:16 |  |
| dependency | :net:download:service-interface | :net:common | net/download/service-interface/build.gradle:17 |  |
| dependency | :net:download:service-interface | :storage:preferences | net/download/service-interface/build.gradle:18 |  |
| dependency | :net:download:service | :event | net/download/service/build.gradle:13 |  |
| dependency | :net:download:service | :model | net/download/service/build.gradle:14 |  |
| dependency | :net:download:service | :net:common | net/download/service/build.gradle:15 |  |
| dependency | :net:download:service | :net:download:service-interface | net/download/service/build.gradle:16 |  |
| dependency | :net:download:service | :net:sync:service-interface | net/download/service/build.gradle:17 |  |
| dependency | :net:download:service | :parser:media | net/download/service/build.gradle:18 |  |
| dependency | :net:download:service | :parser:feed | net/download/service/build.gradle:19 |  |
| dependency | :net:download:service | :storage:database | net/download/service/build.gradle:20 |  |
| dependency | :net:download:service | :ui:notifications | net/download/service/build.gradle:21 |  |
| dependency | :net:download:service | :storage:preferences | net/download/service/build.gradle:22 |  |
| dependency | :net:download:service | :ui:app-start-intent | net/download/service/build.gradle:23 |  |
| dependency | :net:download:service | :ui:chapters | net/download/service/build.gradle:24 |  |
| dependency | :net:download:service | :ui:transcript | net/download/service/build.gradle:25 |  |
| dependency | :net:sync:gpoddernet | :net:sync:service-interface | net/sync/gpoddernet/build.gradle:11 |  |
| dependency | :net:sync:service-interface | :model | net/sync/service-interface/build.gradle:11 |  |
| dependency | :net:sync:service-interface | :storage:preferences | net/sync/service-interface/build.gradle:12 |  |
| dependency | :net:sync:service | :event | net/sync/service/build.gradle:12 |  |
| dependency | :net:sync:service | :model | net/sync/service/build.gradle:13 |  |
| dependency | :net:sync:service | :net:common | net/sync/service/build.gradle:14 |  |
| dependency | :net:sync:service | :net:sync:gpoddernet | net/sync/service/build.gradle:15 |  |
| dependency | :net:sync:service | :net:sync:service-interface | net/sync/service/build.gradle:16 |  |
| dependency | :net:sync:service | :storage:database | net/sync/service/build.gradle:17 |  |
| dependency | :net:sync:service | :storage:preferences | net/sync/service/build.gradle:18 |  |
| dependency | :net:sync:service | :ui:notifications | net/sync/service/build.gradle:19 |  |
| dependency | :net:sync:service | :ui:i18n | net/sync/service/build.gradle:20 |  |
| dependency | :net:sync:service | :net:download:service-interface | net/sync/service/build.gradle:21 |  |
| dependency | :net:sync:wear-interface | :model | net/sync/wear-interface/build.gradle:11 |  |
| dependency | :parser:feed | :model | parser/feed/build.gradle:11 |  |
| dependency | :parser:media | :model | parser/media/build.gradle:11 |  |
| dependency | :parser:transcript | :model | parser/transcript/build.gradle:11 |  |
| dependency | :playback:base | :model | playback/base/build.gradle:12 |  |
| dependency | :playback:base | :system | playback/base/build.gradle:13 |  |
| dependency | :playback:base | :net:common | playback/base/build.gradle:14 |  |
| dependency | :playback:base | :ui:episodes | playback/base/build.gradle:15 |  |
| dependency | :playback:base | :storage:preferences | playback/base/build.gradle:22 |  |
| dependency | :playback:cast | :event | playback/cast/build.gradle:12 |  |
| dependency | :playback:cast | :model | playback/cast/build.gradle:13 |  |
| dependency | :playback:cast | :playback:base | playback/cast/build.gradle:14 |  |
| dependency | :playback:cast | :ui:episodes | playback/cast/build.gradle:15 |  |
| dependency | :playback:service | :event | playback/service/build.gradle:19 |  |
| dependency | :playback:service | :model | playback/service/build.gradle:20 |  |
| dependency | :playback:service | :net:common | playback/service/build.gradle:21 |  |
| dependency | :playback:service | :net:sync:service-interface | playback/service/build.gradle:22 |  |
| dependency | :playback:service | :playback:base | playback/service/build.gradle:23 |  |
| dependency | :playback:service | :playback:cast | playback/service/build.gradle:24 |  |
| dependency | :playback:service | :storage:database | playback/service/build.gradle:25 |  |
| dependency | :playback:service | :storage:preferences | playback/service/build.gradle:26 |  |
| dependency | :playback:service | :ui:app-start-intent | playback/service/build.gradle:27 |  |
| dependency | :playback:service | :ui:common | playback/service/build.gradle:28 |  |
| dependency | :playback:service | :ui:episodes | playback/service/build.gradle:29 |  |
| dependency | :playback:service | :ui:i18n | playback/service/build.gradle:30 |  |
| dependency | :playback:service | :ui:notifications | playback/service/build.gradle:31 |  |
| dependency | :playback:service | :ui:widget | playback/service/build.gradle:32 |  |
| dependency | :playback:service | :ui:chapters | playback/service/build.gradle:33 |  |
| dependency | :storage:database | :event | storage/database/build.gradle:16 |  |
| dependency | :storage:database | :model | storage/database/build.gradle:17 |  |
| dependency | :storage:database | :net:download:service-interface | storage/database/build.gradle:18 |  |
| dependency | :storage:database | :net:sync:service-interface | storage/database/build.gradle:19 |  |
| dependency | :storage:database | :storage:preferences | storage/database/build.gradle:20 |  |
| dependency | :storage:database | :system | storage/database/build.gradle:21 |  |
| dependency | :storage:database | :ui:app-start-intent | storage/database/build.gradle:22 |  |
| dependency | :storage:database | :parser:feed | storage/database/build.gradle:33 |  |
| dependency | :storage:database-maintenance-service | :storage:database | storage/database-maintenance-service/build.gradle:12 |  |
| dependency | :storage:database-maintenance-service | :ui:notifications | storage/database-maintenance-service/build.gradle:13 |  |
| dependency | :storage:importexport | :event | storage/importexport/build.gradle:12 |  |
| dependency | :storage:importexport | :storage:database | storage/importexport/build.gradle:13 |  |
| dependency | :storage:importexport | :storage:preferences | storage/importexport/build.gradle:14 |  |
| dependency | :storage:importexport | :ui:i18n | storage/importexport/build.gradle:15 |  |
| dependency | :storage:importexport | :ui:notifications | storage/importexport/build.gradle:16 |  |
| dependency | :storage:importexport | :model | storage/importexport/build.gradle:17 |  |
| dependency | :storage:importexport | :net:download:service-interface | storage/importexport/build.gradle:18 |  |
| dependency | :storage:preferences | :model | storage/preferences/build.gradle:15 |  |
| dependency | :ui:chapters | :model | ui/chapters/build.gradle:16 |  |
| dependency | :ui:chapters | :net:common | ui/chapters/build.gradle:17 |  |
| dependency | :ui:chapters | :parser:media | ui/chapters/build.gradle:18 |  |
| dependency | :ui:chapters | :parser:feed | ui/chapters/build.gradle:19 |  |
| dependency | :ui:chapters | :parser:transcript | ui/chapters/build.gradle:20 |  |
| dependency | :ui:chapters | :storage:database | ui/chapters/build.gradle:21 |  |
| dependency | :ui:common | :storage:preferences | ui/common/build.gradle:15 |  |
| dependency | :ui:common | :ui:i18n | ui/common/build.gradle:16 |  |
| dependency | :ui:discovery | :event | ui/discovery/build.gradle:12 |  |
| dependency | :ui:discovery | :model | ui/discovery/build.gradle:13 |  |
| dependency | :ui:discovery | :net:discovery | ui/discovery/build.gradle:14 |  |
| dependency | :ui:discovery | :storage:database | ui/discovery/build.gradle:15 |  |
| dependency | :ui:discovery | :ui:app-start-intent | ui/discovery/build.gradle:16 |  |
| dependency | :ui:discovery | :ui:common | ui/discovery/build.gradle:17 |  |
| dependency | :ui:echo | :model | ui/echo/build.gradle:16 |  |
| dependency | :ui:echo | :storage:database | ui/echo/build.gradle:17 |  |
| dependency | :ui:echo | :storage:preferences | ui/echo/build.gradle:18 |  |
| dependency | :ui:echo | :ui:common | ui/echo/build.gradle:19 |  |
| dependency | :ui:echo | :ui:episodes | ui/echo/build.gradle:20 |  |
| dependency | :ui:episodes | :model | ui/episodes/build.gradle:11 |  |
| dependency | :ui:episodes | :storage:preferences | ui/episodes/build.gradle:12 |  |
| dependency | :ui:episodes | :ui:common | ui/episodes/build.gradle:13 |  |
| dependency | :ui:glide | :model | ui/glide/build.gradle:12 |  |
| dependency | :ui:glide | :net:common | ui/glide/build.gradle:13 |  |
| dependency | :ui:notifications | :storage:preferences | ui/notifications/build.gradle:16 |  |
| dependency | :ui:notifications | :ui:i18n | ui/notifications/build.gradle:17 |  |
| dependency | :ui:preferences | :event | ui/preferences/build.gradle:27 |  |
| dependency | :ui:preferences | :model | ui/preferences/build.gradle:28 |  |
| dependency | :ui:preferences | :net:common | ui/preferences/build.gradle:29 |  |
| dependency | :ui:preferences | :net:sync:gpoddernet | ui/preferences/build.gradle:30 |  |
| dependency | :ui:preferences | :storage:preferences | ui/preferences/build.gradle:31 |  |
| dependency | :ui:preferences | :storage:importexport | ui/preferences/build.gradle:32 |  |
| dependency | :ui:preferences | :system | ui/preferences/build.gradle:33 |  |
| dependency | :ui:preferences | :ui:common | ui/preferences/build.gradle:34 |  |
| dependency | :ui:preferences | :ui:i18n | ui/preferences/build.gradle:35 |  |
| dependency | :ui:preferences | :net:sync:service-interface | ui/preferences/build.gradle:36 |  |
| dependency | :ui:preferences | :net:sync:service | ui/preferences/build.gradle:37 |  |
| dependency | :ui:statistics | :event | ui/statistics/build.gradle:16 |  |
| dependency | :ui:statistics | :model | ui/statistics/build.gradle:17 |  |
| dependency | :ui:statistics | :storage:database | ui/statistics/build.gradle:18 |  |
| dependency | :ui:statistics | :ui:app-start-intent | ui/statistics/build.gradle:19 |  |
| dependency | :ui:statistics | :ui:common | ui/statistics/build.gradle:20 |  |
| dependency | :ui:statistics | :ui:echo | ui/statistics/build.gradle:21 |  |
| dependency | :ui:widget | :model | ui/widget/build.gradle:21 |  |
| dependency | :ui:widget | :playback:base | ui/widget/build.gradle:22 |  |
| dependency | :ui:widget | :storage:preferences | ui/widget/build.gradle:23 |  |
| dependency | :ui:widget | :storage:database | ui/widget/build.gradle:24 |  |
| dependency | :ui:widget | :ui:app-start-intent | ui/widget/build.gradle:25 |  |
| dependency | :ui:widget | :ui:common | ui/widget/build.gradle:26 |  |
| dependency | :ui:widget | :ui:episodes | ui/widget/build.gradle:27 |  |
| dependency | :ui:widget | :ui:i18n | ui/widget/build.gradle:28 |  |
| dependency | :ui:widget | :ui:glide | ui/widget/build.gradle:29 |  |
| dependency | :ui:transcript | :model | ui/transcript/build.gradle:12 |  |
| dependency | :ui:transcript | :net:common | ui/transcript/build.gradle:13 |  |
| dependency | :ui:transcript | :parser:media | ui/transcript/build.gradle:14 |  |
| dependency | :ui:transcript | :parser:transcript | ui/transcript/build.gradle:15 |  |
| wear-message | :app-wearos | :app | app-wearos/src/main/java/de/danoeh/antennapod/wearos/sync/WearMessageSender.kt:18 | Wearable MessageClient messages on WearDataPaths |
| wear-message | :app | :app-wearos | app/src/play/java/de/danoeh/antennapod/WearListenerService.java:173 | Serialized feeds, episodes, and now-playing replies over Wearable MessageClient |
| media3-service | :app | :playback:service | playback/service/src/main/java/de/danoeh/antennapod/playback/service/PlaybackController.java:23 | MediaController binding to Media3PlaybackService |
| widget-broadcast | :playback:service | :ui:widget | ui/widget/src/main/AndroidManifest.xml:20 | AppWidget update broadcast and WidgetUpdaterWorker trigger |

## 8. External services and projects

| name | kind | type | declared_in | used_by | registry |
| --- | --- | --- | --- | --- | --- |
| Podcast RSS and media servers | http | servizio o API | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/remote/HttpDownloader.java:248 | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/remote/HttpDownloader.java::HttpDownloader, ui/chapters/src/main/java/de/danoeh/antennapod/ui/chapters/ChapterUtils.java::ChapterUtils, ui/transcript/src/main/java/de/danoeh/antennapod/ui/transcript/TranscriptUtils.java::TranscriptUtils |  |
| Apple Podcasts directory | http | servizio o API | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/ItunesPodcastSearcher.java:24, net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/ItunesTopListLoader.java:79 | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/ItunesPodcastSearcher.java::ItunesPodcastSearcher, net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/ItunesTopListLoader.java::ItunesTopListLoader | apple |
| PodcastIndex | http | servizio o API | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/PodcastIndexPodcastSearcher.java:29 | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/PodcastIndexPodcastSearcher.java::PodcastIndexPodcastSearcher |  |
| fyyd | http | servizio o API | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/FyydPodcastSearcher.java:22 | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/FyydPodcastSearcher.java::FyydPodcastSearcher |  |
| gPodder.net | http | servizio o API | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/gpoddernet/GpodnetService.java:48 | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/gpoddernet/GpodnetService.java::GpodnetService |  |
| Nextcloud GPodder Sync | http | servizio o API | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/nextcloud/NextcloudSyncService.java:52, net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/nextcloud/NextcloudLoginFlow.java:72 | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/nextcloud/NextcloudSyncService.java::NextcloudSyncService, net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/nextcloud/NextcloudLoginFlow.java::NextcloudLoginFlow | nextcloud |
| Chromecast receiver | cast | dispositivo | playback/cast/src/play/java/de/danoeh/antennapod/playback/cast/CastOptionsProvider.java:18 | playback/cast/src/play/java/de/danoeh/antennapod/playback/cast/CastPlayerWrapper.java::CastPlayerWrapper |  |
| Google Android Backup Service | backup | servizio o API | app/src/main/AndroidManifest.xml:35 | storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/OpmlBackupAgent.java::OpmlBackupAgent | google |
| GitHub | http | servizio o API | .github/workflows/checks.yml:4, scripts/getChangelog.py:16, scripts/createContributors.py:16 | scripts/getChangelog.py, scripts/createContributors.py | github |

## 9. Entry points

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| :app | app/src/main/java/de/danoeh/antennapod/PodcastApp.java::PodcastApp | app/src/main/java/de/danoeh/antennapod/PodcastApp.java:16 | Android Application.onCreate initializing EventBus, SQLite, preferences, SSL, download/feed/sync managers |
| :app | app/src/main/java/de/danoeh/antennapod/activity/SplashActivity.java::SplashActivity | app/src/main/AndroidManifest.xml:79 | Android LAUNCHER activity routing to MainActivity |
| :app-wearos | app-wearos/src/main/java/de/danoeh/antennapod/wearos/MainListActivity.kt::MainListActivity | app-wearos/src/main/AndroidManifest.xml:23 | Wear OS LAUNCHER activity |

### page

| name | module | at | handler |
| --- | --- | --- | --- |
| MainActivity | :app | app/src/main/AndroidManifest.xml:98 | app/src/main/java/de/danoeh/antennapod/activity/MainActivity.java::MainActivity |
| PreferenceActivity | :app | app/src/main/AndroidManifest.xml:133 | app/src/main/java/de/danoeh/antennapod/ui/screen/preferences/PreferenceActivity.java::PreferenceActivity |
| OpmlImportActivity | :app | app/src/main/AndroidManifest.xml:146 | app/src/main/java/de/danoeh/antennapod/activity/OpmlImportActivity.java::OpmlImportActivity |
| Media3VideoPlayerActivity | :app | app/src/main/AndroidManifest.xml:169 | app/src/main/java/de/danoeh/antennapod/ui/screen/playback/video/Media3VideoPlayerActivity.java::Media3VideoPlayerActivity |
| OnlineFeedViewActivity | :app | app/src/main/AndroidManifest.xml:182 | app/src/main/java/de/danoeh/antennapod/ui/screen/onlinefeedview/OnlineFeedViewActivity.java::OnlineFeedViewActivity |
| PlaybackSpeedDialogActivity | :app | app/src/main/AndroidManifest.xml:48 | app/src/main/java/de/danoeh/antennapod/ui/screen/playback/PlaybackSpeedDialogActivity.java::PlaybackSpeedDialogActivity |
| SelectSubscriptionActivity | :app | app/src/main/AndroidManifest.xml:256 | app/src/main/java/de/danoeh/antennapod/activity/SelectSubscriptionActivity.java::SelectSubscriptionActivity |
| EchoActivity | :ui:echo | ui/echo/src/main/AndroidManifest.xml:11 | ui/echo/src/main/java/de/danoeh/antennapod/ui/echo/EchoActivity.java::EchoActivity |
| WidgetConfigActivity | :ui:widget | ui/widget/src/main/AndroidManifest.xml:7 | ui/widget/src/main/java/de/danoeh/antennapod/ui/widget/WidgetConfigActivity.java::WidgetConfigActivity |
| MainListActivity | :app-wearos | app-wearos/src/main/AndroidManifest.xml:23 | app-wearos/src/main/java/de/danoeh/antennapod/wearos/MainListActivity.kt::MainListActivity |
| FeedListActivity | :app-wearos | app-wearos/src/main/AndroidManifest.xml:33 | app-wearos/src/main/java/de/danoeh/antennapod/wearos/FeedListActivity.kt::FeedListActivity |
| EpisodeListActivity | :app-wearos | app-wearos/src/main/AndroidManifest.xml:38 | app-wearos/src/main/java/de/danoeh/antennapod/wearos/EpisodeListActivity.kt::EpisodeListActivity |
| EpisodeDetailActivity | :app-wearos | app-wearos/src/main/AndroidManifest.xml:43 | app-wearos/src/main/java/de/danoeh/antennapod/wearos/EpisodeDetailActivity.kt::EpisodeDetailActivity |
| EpisodeActionsActivity | :app-wearos | app-wearos/src/main/AndroidManifest.xml:48 | app-wearos/src/main/java/de/danoeh/antennapod/wearos/EpisodeActionsActivity.kt::EpisodeActionsActivity |

### service

| name | module | at | handler |
| --- | --- | --- | --- |
| Media3PlaybackService | :playback:service | playback/service/src/main/AndroidManifest.xml:21 | playback/service/src/main/java/de/danoeh/antennapod/playback/service/Media3PlaybackService.java::Media3PlaybackService |
| WearListenerService | :app | app/src/play/AndroidManifest.xml:10 | app/src/play/java/de/danoeh/antennapod/WearListenerService.java::WearListenerService |
| WearDataListenerService | :app-wearos | app-wearos/src/main/AndroidManifest.xml:53 | app-wearos/src/main/java/de/danoeh/antennapod/wearos/sync/WearDataListenerService.kt::WearDataListenerService |
| OpmlBackupAgent | :storage:importexport | app/src/main/AndroidManifest.xml:35 | storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/OpmlBackupAgent.java::OpmlBackupAgent |

### scheduled

| name | module | schedule | at | handler |
| --- | --- | --- | --- | --- |
| FeedUpdateWorker | :net:download:service | every 1 hour (WorkManager PeriodicWorkRequest) | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/FeedUpdateManagerImpl.java:49 | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/FeedUpdateWorker.java::FeedUpdateWorker |
| DatabaseMaintenanceWorker | :storage:database-maintenance-service | every 3 days (WorkManager PeriodicWorkRequest) | storage/database-maintenance-service/src/main/java/de/danoeh/antennapod/storage/databasemaintenanceservice/DatabaseMaintenanceWorker.java:23 | storage/database-maintenance-service/src/main/java/de/danoeh/antennapod/storage/databasemaintenanceservice/DatabaseMaintenanceWorker.java::DatabaseMaintenanceWorker |
| AutomaticDatabaseExportWorker | :storage:importexport | every 3 days when export folder set (WorkManager PeriodicWorkRequest) | storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/AutomaticDatabaseExportWorker.java:43 | storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/AutomaticDatabaseExportWorker.java::AutomaticDatabaseExportWorker |

### worker

| name | module | at | handler |
| --- | --- | --- | --- |
| EpisodeDownloadWorker | :net:download:service | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/DownloadServiceInterfaceImpl.java:50 | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/episode/EpisodeDownloadWorker.java::EpisodeDownloadWorker |
| SyncService | :net:sync:service | net/sync/service/src/main/java/de/danoeh/antennapod/net/sync/service/SynchronizationQueueImpl.java:64 | net/sync/service/src/main/java/de/danoeh/antennapod/net/sync/service/SyncService.java::SyncService |
| WidgetUpdaterWorker | :ui:widget | ui/widget/src/main/java/de/danoeh/antennapod/ui/widget/WidgetUpdaterWorker.java:27 | ui/widget/src/main/java/de/danoeh/antennapod/ui/widget/WidgetUpdaterWorker.java::WidgetUpdaterWorker |

### event

| name | kind | module | at | handler |
| --- | --- | --- | --- | --- |
| FeedUpdateReceiver | broadcast_receiver | :net:download:service | net/download/service/src/main/AndroidManifest.xml:12 | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/FeedUpdateReceiver.java::FeedUpdateReceiver |
| ConnectivityActionReceiver | broadcast_receiver | :net:download:service | net/download/service/src/main/AndroidManifest.xml:18 | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/ConnectivityActionReceiver.java::ConnectivityActionReceiver |
| PowerConnectionReceiver | broadcast_receiver | :net:download:service | net/download/service/src/main/AndroidManifest.xml:26 | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/PowerConnectionReceiver.java::PowerConnectionReceiver |
| Media3MediaButtonReceiver | broadcast_receiver | :playback:service | playback/service/src/main/AndroidManifest.xml:35 | playback/service/src/main/java/de/danoeh/antennapod/playback/service/Media3MediaButtonReceiver.java::Media3MediaButtonReceiver |
| PlayerWidget | app_widget_provider | :ui:widget | ui/widget/src/main/AndroidManifest.xml:16 | ui/widget/src/main/java/de/danoeh/antennapod/ui/widget/PlayerWidget.java::PlayerWidget |

### deeplink

| module | scheme | at | handler |
| --- | --- | --- | --- |
| :app | https://antennapod.org/deeplink/main | app/src/main/AndroidManifest.xml:111 | app/src/main/java/de/danoeh/antennapod/activity/MainActivity.java::MainActivity |
| :app | https://antennapod.org/deeplink/search | app/src/main/AndroidManifest.xml:122 | app/src/main/java/de/danoeh/antennapod/activity/MainActivity.java::MainActivity |
| :app | https://antennapod.org/deeplink/subscribe | app/src/main/AndroidManifest.xml:226 | app/src/main/java/de/danoeh/antennapod/ui/screen/onlinefeedview/OnlineFeedViewActivity.java::OnlineFeedViewActivity |
| :app | itpc/pcast/feed/antennapod-subscribe | app/src/main/AndroidManifest.xml:213 | app/src/main/java/de/danoeh/antennapod/ui/screen/onlinefeedview/OnlineFeedViewActivity.java::OnlineFeedViewActivity |

### ipc

| module | method | declared_in | transport | handler | at |
| --- | --- | --- | --- | --- | --- |
| :app | WearDataPaths (/queue, /downloads, /episodes, /subscriptions, /feed_episodes/*, /play/*, /now_playing, /pause, /skip_forward, /skip_backward, /skip_episode, /next_playback_speed, /open_on_phone/*) | net/sync/wear-interface/src/main/java/de/danoeh/antennapod/net/sync/wearinterface/WearDataPaths.java:4 | Wearable MessageClient | app/src/play/java/de/danoeh/antennapod/WearListenerService.java::onMessageReceived | app/src/play/java/de/danoeh/antennapod/WearListenerService.java:65 |
| :playback:service | onGetLibraryRoot / onGetChildren / onSearch | playback/service/src/main/AndroidManifest.xml:28 | AndroidX Media3 MediaLibraryService / MediaBrowserService | playback/service/src/main/java/de/danoeh/antennapod/playback/service/internal/MediaLibrarySessionCallback.java::onGetChildren | playback/service/src/main/java/de/danoeh/antennapod/playback/service/internal/MediaLibrarySessionCallback.java:433 |

### test

| module | at | symbol | runner | scope | tests |
| --- | --- | --- | --- | --- | --- |
| :app | app/src/test/java/de/danoeh/antennapod/ui/cleaner/PlainTextLinksConverterTest.java:12 | app/src/test/java/de/danoeh/antennapod/ui/cleaner/PlainTextLinksConverterTest.java::PlainTextLinksConverterTest | junit | unit | 4 |
| :app | app/src/test/java/de/danoeh/antennapod/ui/cleaner/ShownotesCleanerTest.java:34 | app/src/test/java/de/danoeh/antennapod/ui/cleaner/ShownotesCleanerTest.java::ShownotesCleanerTest | robolectric | unit | 16 |
| :app | app/src/test/java/de/danoeh/antennapod/ui/screen/onlinefeedview/FeedDiscovererTest.java:94 | app/src/test/java/de/danoeh/antennapod/ui/screen/onlinefeedview/FeedDiscovererTest.java::FeedDiscovererTest | robolectric | unit | 7 |
| :app | app/src/androidTest/java/de/test/antennapod/dialogs/ShareDialogTest.java:63 | app/src/androidTest/java/de/test/antennapod/dialogs/ShareDialogTest.java::ShareDialogTest | espresso | instrumented | 1 |
| :app | app/src/androidTest/java/de/test/antennapod/service/download/HttpDownloaderTest.java:99 | app/src/androidTest/java/de/test/antennapod/service/download/HttpDownloaderTest.java::HttpDownloaderTest | android-junit-runner | instrumented | 9 |
| :app | app/src/androidTest/java/de/test/antennapod/service/playback/SleepTimerPreferencesTest.java:11 | app/src/androidTest/java/de/test/antennapod/service/playback/SleepTimerPreferencesTest.java::SleepTimerPreferencesTest | android-junit-runner | instrumented | 1 |
| :app | app/src/androidTest/java/de/test/antennapod/ui/AboutFragmentTest.java:25 | app/src/androidTest/java/de/test/antennapod/ui/AboutFragmentTest.java::AboutFragmentTest | espresso | instrumented | 4 |
| :app | app/src/androidTest/java/de/test/antennapod/ui/AddFeedFragmentTest.java:56 | app/src/androidTest/java/de/test/antennapod/ui/AddFeedFragmentTest.java::AddFeedFragmentTest | espresso | instrumented | 1 |
| :app | app/src/androidTest/java/de/test/antennapod/ui/BottomNavigationTest.java:58 | app/src/androidTest/java/de/test/antennapod/ui/BottomNavigationTest.java::BottomNavigationTest | espresso | instrumented | 1 |
| :app | app/src/androidTest/java/de/test/antennapod/ui/DownloadLogTest.java:68 | app/src/androidTest/java/de/test/antennapod/ui/DownloadLogTest.java::DownloadLogTest | espresso | instrumented | 5 |
| :app | app/src/androidTest/java/de/test/antennapod/ui/FeedSettingsTest.java:57 | app/src/androidTest/java/de/test/antennapod/ui/FeedSettingsTest.java::FeedSettingsTest | espresso | instrumented | 1 |
| :app | app/src/androidTest/java/de/test/antennapod/ui/NavigationDrawerTest.java:76 | app/src/androidTest/java/de/test/antennapod/ui/NavigationDrawerTest.java::NavigationDrawerTest | espresso | instrumented | 2 |
| :app | app/src/androidTest/java/de/test/antennapod/ui/PreferencesTest.java:70 | app/src/androidTest/java/de/test/antennapod/ui/PreferencesTest.java::PreferencesTest | espresso | instrumented | 22 |
| :app | app/src/androidTest/java/de/test/antennapod/ui/QueueFragmentTest.java:40 | app/src/androidTest/java/de/test/antennapod/ui/QueueFragmentTest.java::QueueFragmentTest | espresso | instrumented | 3 |
| :app | app/src/androidTest/java/de/test/antennapod/ui/SubscriptionFragmentTagsTest.java:76 | app/src/androidTest/java/de/test/antennapod/ui/SubscriptionFragmentTagsTest.java::SubscriptionFragmentTagsTest | espresso | instrumented | 5 |
| :app | app/src/androidTest/java/de/test/antennapod/ui/TextOnlyFeedsTest.java:54 | app/src/androidTest/java/de/test/antennapod/ui/TextOnlyFeedsTest.java::TextOnlyFeedsTest | espresso | instrumented | 1 |
| :app | app/src/androidTest/java/de/test/antennapod/ui/UITestUtilsTest.java:40 | app/src/androidTest/java/de/test/antennapod/ui/UITestUtilsTest.java::UITestUtilsTest | android-junit-runner | instrumented | 3 |
| :model | model/src/test/java/de/danoeh/antennapod/model/feed/FeedFilterTest.java:13 | model/src/test/java/de/danoeh/antennapod/model/feed/FeedFilterTest.java::FeedFilterTest | junit | unit | 7 |
| :model | model/src/test/java/de/danoeh/antennapod/model/feed/FeedItemFallbackLinkTest.java:44 | model/src/test/java/de/danoeh/antennapod/model/feed/FeedItemFallbackLinkTest.java::FeedItemFallbackLinkTest | junit | unit | 1 |
| :model | model/src/test/java/de/danoeh/antennapod/model/feed/FeedItemTest.java:27 | model/src/test/java/de/danoeh/antennapod/model/feed/FeedItemTest.java::FeedItemTest | junit | unit | 9 |
| :model | model/src/test/java/de/danoeh/antennapod/model/feed/FeedMediaTest.java:24 | model/src/test/java/de/danoeh/antennapod/model/feed/FeedMediaTest.java::FeedMediaTest | junit | unit | 3 |
| :model | model/src/test/java/de/danoeh/antennapod/model/feed/FeedTest.java:21 | model/src/test/java/de/danoeh/antennapod/model/feed/FeedTest.java::FeedTest | junit | unit | 5 |
| :model | model/src/test/java/de/danoeh/antennapod/model/VolumeAdaptionSettingTest.java:27 | model/src/test/java/de/danoeh/antennapod/model/VolumeAdaptionSettingTest.java::VolumeAdaptionSettingTest | junit | unit | 14 |
| :net:common | net/common/src/test/java/de/danoeh/antennapod/net/common/UriUtilTest.java:13 | net/common/src/test/java/de/danoeh/antennapod/net/common/UriUtilTest.java::UriUtilTest | junit | unit | 2 |
| :net:common | net/common/src/test/java/de/danoeh/antennapod/net/common/UrlCheckerTest.java:20 | net/common/src/test/java/de/danoeh/antennapod/net/common/UrlCheckerTest.java::UrlCheckerTest | robolectric | unit | 32 |
| :net:download:service-interface | net/download/service-interface/src/test/java/de/danoeh/antennapod/net/download/serviceinterface/DownloadRequestBuilderTest.java:20 | net/download/service-interface/src/test/java/de/danoeh/antennapod/net/download/serviceinterface/DownloadRequestBuilderTest.java::DownloadRequestBuilderTest | robolectric | unit | 4 |
| :net:download:service-interface | net/download/service-interface/src/test/java/de/danoeh/antennapod/net/download/serviceinterface/FilenameGeneratorTest.java:25 | net/download/service-interface/src/test/java/de/danoeh/antennapod/net/download/serviceinterface/FilenameGeneratorTest.java::FilenameGeneratorTest | robolectric | unit | 9 |
| :net:download:service | net/download/service/src/test/java/de/danoeh/antennapod/net/download/service/episode/autodownload/APCleanupAlgorithmTest.java:12 | net/download/service/src/test/java/de/danoeh/antennapod/net/download/service/episode/autodownload/APCleanupAlgorithmTest.java::APCleanupAlgorithmTest | junit | unit | 1 |
| :net:download:service | net/download/service/src/test/java/de/danoeh/antennapod/net/download/service/episode/autodownload/DbCleanupTests.java:107 | net/download/service/src/test/java/de/danoeh/antennapod/net/download/service/episode/autodownload/DbCleanupTests.java::DbCleanupTests | robolectric | unit | 5 |
| :net:download:service | net/download/service/src/test/java/de/danoeh/antennapod/net/download/service/episode/autodownload/DbNullCleanupAlgorithmTest.java:90 | net/download/service/src/test/java/de/danoeh/antennapod/net/download/service/episode/autodownload/DbNullCleanupAlgorithmTest.java::DbNullCleanupAlgorithmTest | robolectric | unit | 1 |
| :net:download:service | net/download/service/src/test/java/de/danoeh/antennapod/net/download/service/episode/autodownload/DbQueueCleanupAlgorithmTest.java:38 | net/download/service/src/test/java/de/danoeh/antennapod/net/download/service/episode/autodownload/DbQueueCleanupAlgorithmTest.java::DbQueueCleanupAlgorithmTest | robolectric | unit | 1 |
| :net:download:service | net/download/service/src/test/java/de/danoeh/antennapod/net/download/service/episode/autodownload/DbReaderTest.java:75 | net/download/service/src/test/java/de/danoeh/antennapod/net/download/service/episode/autodownload/DbReaderTest.java::DbReaderTest | robolectric | unit | 21 |
| :net:download:service | net/download/service/src/test/java/de/danoeh/antennapod/net/download/service/episode/autodownload/DbWriterTest.java:100 | net/download/service/src/test/java/de/danoeh/antennapod/net/download/service/episode/autodownload/DbWriterTest.java::DbWriterTest | robolectric | unit | 22 |
| :net:download:service | net/download/service/src/test/java/de/danoeh/antennapod/net/download/service/episode/autodownload/ExceptFavoriteCleanupAlgorithmTest.java:32 | net/download/service/src/test/java/de/danoeh/antennapod/net/download/service/episode/autodownload/ExceptFavoriteCleanupAlgorithmTest.java::ExceptFavoriteCleanupAlgorithmTest | robolectric | unit | 3 |
| :net:download:service | net/download/service/src/test/java/de/danoeh/antennapod/net/download/service/feed/local/LocalFeedUpdaterTest.java:101 | net/download/service/src/test/java/de/danoeh/antennapod/net/download/service/feed/local/LocalFeedUpdaterTest.java::LocalFeedUpdaterTest | robolectric | unit | 13 |
| :net:sync:gpoddernet | net/sync/gpoddernet/src/test/java/de/danoeh/antennapod/net/sync/HostnameParserTest.java:8 | net/sync/gpoddernet/src/test/java/de/danoeh/antennapod/net/sync/HostnameParserTest.java::HostnameParserTest | junit | unit | 4 |
| :net:sync:service | net/sync/service/src/test/java/de/danoeh/antennapod/net/sync/service/EpisodeActionFilterTest.java:20 | net/sync/service/src/test/java/de/danoeh/antennapod/net/sync/service/EpisodeActionFilterTest.java::EpisodeActionFilterTest | junit | unit | 5 |
| :net:sync:service | net/sync/service/src/test/java/de/danoeh/antennapod/net/sync/service/GuidValidatorTest.java:7 | net/sync/service/src/test/java/de/danoeh/antennapod/net/sync/service/GuidValidatorTest.java::GuidValidatorTest | junit | unit | 2 |
| :net:sync:wear-interface | net/sync/wear-interface/src/test/java/de/danoeh/antennapod/net/sync/wearinterface/WearSerializerTest.java:20 | net/sync/wear-interface/src/test/java/de/danoeh/antennapod/net/sync/wearinterface/WearSerializerTest.java::WearSerializerTest | robolectric | unit | 8 |
| :parser:feed | parser/feed/src/test/java/de/danoeh/antennapod/parser/feed/element/element/AtomTextTest.java:29 | parser/feed/src/test/java/de/danoeh/antennapod/parser/feed/element/element/AtomTextTest.java::AtomTextTest | robolectric | unit | 1 |
| :parser:feed | parser/feed/src/test/java/de/danoeh/antennapod/parser/feed/element/namespace/AtomParserTest.java:25 | parser/feed/src/test/java/de/danoeh/antennapod/parser/feed/element/namespace/AtomParserTest.java::AtomParserTest | robolectric | unit | 3 |
| :parser:feed | parser/feed/src/test/java/de/danoeh/antennapod/parser/feed/element/namespace/RssParserTest.java:26 | parser/feed/src/test/java/de/danoeh/antennapod/parser/feed/element/namespace/RssParserTest.java::RssParserTest | robolectric | unit | 7 |
| :parser:feed | parser/feed/src/test/java/de/danoeh/antennapod/parser/feed/element/util/DateUtilsTest.java:18 | parser/feed/src/test/java/de/danoeh/antennapod/parser/feed/element/util/DateUtilsTest.java::DateUtilsTest | junit | unit | 17 |
| :parser:feed | parser/feed/src/test/java/de/danoeh/antennapod/parser/feed/element/util/DurationParserTest.java:14 | parser/feed/src/test/java/de/danoeh/antennapod/parser/feed/element/util/DurationParserTest.java::DurationParserTest | junit | unit | 5 |
| :parser:media | parser/media/src/test/java/de/danoeh/antennapod/parser/media/id3/ChapterReaderTest.java:28 | parser/media/src/test/java/de/danoeh/antennapod/parser/media/id3/ChapterReaderTest.java::ChapterReaderTest | robolectric | unit | 10 |
| :parser:media | parser/media/src/test/java/de/danoeh/antennapod/parser/media/id3/Id3ReaderTest.java:21 | parser/media/src/test/java/de/danoeh/antennapod/parser/media/id3/Id3ReaderTest.java::Id3ReaderTest | robolectric | unit | 8 |
| :parser:media | parser/media/src/test/java/de/danoeh/antennapod/parser/media/id3/MetadataReaderTest.java:14 | parser/media/src/test/java/de/danoeh/antennapod/parser/media/id3/MetadataReaderTest.java::MetadataReaderTest | robolectric | unit | 6 |
| :parser:media | parser/media/src/test/java/de/danoeh/antennapod/parser/media/m4a/M4AChapterReaderTest.java:17 | parser/media/src/test/java/de/danoeh/antennapod/parser/media/m4a/M4AChapterReaderTest.java::M4AChapterReaderTest | robolectric | unit | 1 |
| :parser:media | parser/media/src/test/java/de/danoeh/antennapod/parser/media/m4a/M4AMetadataReaderTest.java:16 | parser/media/src/test/java/de/danoeh/antennapod/parser/media/m4a/M4AMetadataReaderTest.java::M4AMetadataReaderTest | robolectric | unit | 2 |
| :parser:media | parser/media/src/test/java/de/danoeh/antennapod/parser/media/MediaFormatDetectorTest.java:11 | parser/media/src/test/java/de/danoeh/antennapod/parser/media/MediaFormatDetectorTest.java::MediaFormatDetectorTest | junit | unit | 8 |
| :parser:media | parser/media/src/test/java/de/danoeh/antennapod/parser/media/vorbis/VorbisCommentChapterReaderTest.java:17 | parser/media/src/test/java/de/danoeh/antennapod/parser/media/vorbis/VorbisCommentChapterReaderTest.java::VorbisCommentChapterReaderTest | robolectric | unit | 5 |
| :parser:media | parser/media/src/test/java/de/danoeh/antennapod/parser/media/vorbis/VorbisCommentMetadataReaderTest.java:15 | parser/media/src/test/java/de/danoeh/antennapod/parser/media/vorbis/VorbisCommentMetadataReaderTest.java::VorbisCommentMetadataReaderTest | robolectric | unit | 6 |
| :parser:transcript | parser/transcript/src/test/java/de/danoeh/antennapod/parser/transcript/JsonTranscriptParserTest.java:20 | parser/transcript/src/test/java/de/danoeh/antennapod/parser/transcript/JsonTranscriptParserTest.java::JsonTranscriptParserTest | robolectric | unit | 2 |
| :parser:transcript | parser/transcript/src/test/java/de/danoeh/antennapod/parser/transcript/SrtTranscriptParserTest.java:21 | parser/transcript/src/test/java/de/danoeh/antennapod/parser/transcript/SrtTranscriptParserTest.java::SrtTranscriptParserTest | robolectric | unit | 4 |
| :parser:transcript | parser/transcript/src/test/java/de/danoeh/antennapod/parser/transcript/VttTranscriptParserTest.java:129 | parser/transcript/src/test/java/de/danoeh/antennapod/parser/transcript/VttTranscriptParserTest.java::VttTranscriptParserTest | robolectric | unit | 3 |
| :playback:base | playback/base/src/test/java/de/danoeh/antennapod/playback/base/MediaItemAdapterTest.java:41 | playback/base/src/test/java/de/danoeh/antennapod/playback/base/MediaItemAdapterTest.java::MediaItemAdapterTest | robolectric | unit | 3 |
| :playback:base | playback/base/src/test/java/de/danoeh/antennapod/playback/base/RewindAfterPauseUtilTest.java:12 | playback/base/src/test/java/de/danoeh/antennapod/playback/base/RewindAfterPauseUtilTest.java::RewindAfterPauseUtilTest | junit | unit | 6 |
| :playback:service | playback/service/src/test/java/de/danoeh/antennapod/playback/service/internal/ClockSleepTimerTest.java:43 | playback/service/src/test/java/de/danoeh/antennapod/playback/service/internal/ClockSleepTimerTest.java::ClockSleepTimerTest | robolectric | unit | 3 |
| :playback:service | playback/service/src/test/java/de/danoeh/antennapod/playback/service/internal/MediaLibrarySessionCallbackTest.java:55 | playback/service/src/test/java/de/danoeh/antennapod/playback/service/internal/MediaLibrarySessionCallbackTest.java::MediaLibrarySessionCallbackTest | robolectric | unit | 4 |
| :storage:database | storage/database/src/test/java/de/danoeh/antennapod/storage/database/FeedDatabaseWriterTest.java:49 | storage/database/src/test/java/de/danoeh/antennapod/storage/database/FeedDatabaseWriterTest.java::FeedDatabaseWriterTest | robolectric | unit | 11 |
| :storage:database | storage/database/src/test/java/de/danoeh/antennapod/storage/database/FeedItemDuplicateGuesserPoolTest.java:17 | storage/database/src/test/java/de/danoeh/antennapod/storage/database/FeedItemDuplicateGuesserPoolTest.java::FeedItemDuplicateGuesserPoolTest | junit | unit | 1 |
| :storage:database | storage/database/src/test/java/de/danoeh/antennapod/storage/database/FeedItemDuplicateGuesserTest.java:20 | storage/database/src/test/java/de/danoeh/antennapod/storage/database/FeedItemDuplicateGuesserTest.java::FeedItemDuplicateGuesserTest | junit | unit | 4 |
| :storage:database | storage/database/src/test/java/de/danoeh/antennapod/storage/database/FeedItemPermutorsTest.java:28 | storage/database/src/test/java/de/danoeh/antennapod/storage/database/FeedItemPermutorsTest.java::FeedItemPermutorsTest | robolectric | unit | 15 |
| :storage:database | storage/database/src/test/java/de/danoeh/antennapod/storage/database/ItemEnqueuePositionCalculatorTest.java:70 | storage/database/src/test/java/de/danoeh/antennapod/storage/database/ItemEnqueuePositionCalculatorTest.java::ItemEnqueuePositionCalculatorTest | junit | unit | 1 |
| :storage:database | storage/database/src/test/java/de/danoeh/antennapod/storage/database/mapper/FeedCursorMapperTest.java:40 | storage/database/src/test/java/de/danoeh/antennapod/storage/database/mapper/FeedCursorMapperTest.java::FeedCursorMapperTest | robolectric | unit | 1 |
| :storage:database | storage/database/src/test/java/de/danoeh/antennapod/storage/database/NonSubscribedFeedsCleanerTest.java:31 | storage/database/src/test/java/de/danoeh/antennapod/storage/database/NonSubscribedFeedsCleanerTest.java::NonSubscribedFeedsCleanerTest | robolectric | unit | 7 |
| :storage:database | storage/database/src/test/java/de/danoeh/antennapod/storage/database/ReleaseScheduleGuesserRealWorldTest.java:41 | storage/database/src/test/java/de/danoeh/antennapod/storage/database/ReleaseScheduleGuesserRealWorldTest.java::ReleaseScheduleGuesserRealWorldTest | junit | unit | 1 |
| :storage:database | storage/database/src/test/java/de/danoeh/antennapod/storage/database/ReleaseScheduleGuesserTest.java:35 | storage/database/src/test/java/de/danoeh/antennapod/storage/database/ReleaseScheduleGuesserTest.java::ReleaseScheduleGuesserTest | junit | unit | 10 |
| :storage:importexport | storage/importexport/src/test/java/de/danoeh/antennapod/storage/importexport/FavoritesWriterTest.java:19 | storage/importexport/src/test/java/de/danoeh/antennapod/storage/importexport/FavoritesWriterTest.java::FavoritesWriterTest | robolectric | unit | 1 |
| :storage:importexport | storage/importexport/src/test/java/de/danoeh/antennapod/storage/importexport/OpmlReaderTest.java:16 | storage/importexport/src/test/java/de/danoeh/antennapod/storage/importexport/OpmlReaderTest.java::OpmlReaderTest | robolectric | unit | 7 |
| :storage:importexport | storage/importexport/src/test/java/de/danoeh/antennapod/storage/importexport/OpmlWriterTest.java:23 | storage/importexport/src/test/java/de/danoeh/antennapod/storage/importexport/OpmlWriterTest.java::OpmlWriterTest | robolectric | unit | 3 |
| :ui:chapters | ui/chapters/src/test/java/de/danoeh/antennapod/ui/chapters/ChapterUtilsCacheTest.java:43 | ui/chapters/src/test/java/de/danoeh/antennapod/ui/chapters/ChapterUtilsCacheTest.java::ChapterUtilsCacheTest | robolectric | unit | 5 |
| :ui:chapters | ui/chapters/src/test/java/de/danoeh/antennapod/ui/chapters/ChapterUtilsTest.java:23 | ui/chapters/src/test/java/de/danoeh/antennapod/ui/chapters/ChapterUtilsTest.java::ChapterUtilsTest | robolectric | unit | 28 |
| :ui:common | ui/common/src/test/java/de/danoeh/antennapod/ui/common/ConverterTest.java:13 | ui/common/src/test/java/de/danoeh/antennapod/ui/common/ConverterTest.java::ConverterTest | junit | unit | 4 |

### workflow

| module | what | at |
| --- | --- | --- |
| : | CI pipeline: Gradle wrapper validation, XML formatting, Checkstyle, Android Lint, SpotBugs, ktlint, multi-variant unit tests, and Android emulator Espresso tests | .github/workflows/checks.yml:4 |
| : | Manual workflow_dispatch changelog generator via scripts/getChangelog.py | .github/workflows/create-changelog.yml:4 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | method | to | url | caller | at |
| --- | --- | --- | --- | --- | --- |
| http | GET | Apple Podcasts directory | https://itunes.apple.com/search | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/ItunesPodcastSearcher.java::ItunesPodcastSearcher | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/ItunesPodcastSearcher.java:24 |
| http | GET | Apple Podcasts directory | https://itunes.apple.com/lookup | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/ItunesPodcastSearcher.java::ItunesPodcastSearcher | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/ItunesPodcastSearcher.java:82 |
| http | GET | Apple Podcasts directory | https://itunes.apple.com/{country}/rss/toppodcasts/limit={limit}/explicit=true/json | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/ItunesTopListLoader.java::ItunesTopListLoader | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/ItunesTopListLoader.java:79 |
| http | GET | PodcastIndex | https://api.podcastindex.org/api/1.0/search/byterm | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/PodcastIndexPodcastSearcher.java::PodcastIndexPodcastSearcher | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/PodcastIndexPodcastSearcher.java:29 |
| http | GET | fyyd | https://api.fyyd.de/0.2/search/podcast | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/FyydPodcastSearcher.java::FyydPodcastSearcher | net/discovery/src/main/java/de/danoeh/antennapod/net/discovery/FyydPodcastSearcher.java:22 |
| http | POST | gPodder.net | https://{host}/api/2/auth/{username}/login.json | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/gpoddernet/GpodnetService.java::GpodnetService | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/gpoddernet/GpodnetService.java:300 |
| http | GET | gPodder.net | https://{host}/api/2/devices/{username}.json | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/gpoddernet/GpodnetService.java::GpodnetService | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/gpoddernet/GpodnetService.java:93 |
| http | GET/POST | gPodder.net | https://{host}/api/2/subscriptions/{username}/{deviceId}.json | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/gpoddernet/GpodnetService.java::GpodnetService | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/gpoddernet/GpodnetService.java:158 |
| http | GET/POST | gPodder.net | https://{host}/api/2/episodes/{username}.json | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/gpoddernet/GpodnetService.java::GpodnetService | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/gpoddernet/GpodnetService.java:235 |
| http | POST | Nextcloud GPodder Sync | https://{host}/index.php/login/v2 | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/nextcloud/NextcloudLoginFlow.java::NextcloudLoginFlow | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/nextcloud/NextcloudLoginFlow.java:72 |
| http | GET | Nextcloud GPodder Sync | https://{host}/index.php/apps/gpoddersync/subscriptions | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/nextcloud/NextcloudSyncService.java::NextcloudSyncService | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/nextcloud/NextcloudSyncService.java:52 |
| http | POST | Nextcloud GPodder Sync | https://{host}/index.php/apps/gpoddersync/subscription_change/create | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/nextcloud/NextcloudSyncService.java::NextcloudSyncService | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/nextcloud/NextcloudSyncService.java:71 |
| http | GET | Nextcloud GPodder Sync | https://{host}/index.php/apps/gpoddersync/episode_action | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/nextcloud/NextcloudSyncService.java::NextcloudSyncService | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/nextcloud/NextcloudSyncService.java:89 |
| http | POST | Nextcloud GPodder Sync | https://{host}/index.php/apps/gpoddersync/episode_action/create | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/nextcloud/NextcloudSyncService.java::NextcloudSyncService | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/nextcloud/NextcloudSyncService.java:124 |
| http | GET | Podcast RSS and media servers | {feed_or_media_url} | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/remote/HttpDownloader.java::HttpDownloader | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/remote/HttpDownloader.java:250 |
| http | GET | Podcast RSS and media servers | {chapters_url} | ui/chapters/src/main/java/de/danoeh/antennapod/ui/chapters/ChapterUtils.java::ChapterUtils | ui/chapters/src/main/java/de/danoeh/antennapod/ui/chapters/ChapterUtils.java:311 |
| http | GET | Podcast RSS and media servers | {transcript_url} | ui/transcript/src/main/java/de/danoeh/antennapod/ui/transcript/TranscriptUtils.java::TranscriptUtils | ui/transcript/src/main/java/de/danoeh/antennapod/ui/transcript/TranscriptUtils.java:42 |
| http | GET | GitHub | https://api.github.com/repos/AntennaPod/AntennaPod/contributors | scripts/createContributors.py | scripts/createContributors.py:16 |
| http | POST | GitHub | https://api.github.com/graphql | scripts/getChangelog.py | scripts/getChangelog.py:33 |

## 12. Stores

| store | kind | declared_in | database_name | tables | writes | reads | files | path_note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sqlite | sqlite | storage/database/src/main/java/de/danoeh/antennapod/storage/database/PodDBAdapter.java:57 | Antennapod.db | Feeds, FeedItems, FeedMedia, DownloadLog, Queue, SimpleChapters, Favorites | storage/database/src/main/java/de/danoeh/antennapod/storage/database/DBWriter.java, storage/database/src/main/java/de/danoeh/antennapod/storage/database/FeedDatabaseWriter.java, storage/database-maintenance-service/src/main/java/de/danoeh/antennapod/storage/databasemaintenanceservice/DatabaseMaintenanceWorker.java:38, storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/DatabaseExporter.java:90 | storage/database/src/main/java/de/danoeh/antennapod/storage/database/DBReader.java, storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/DatabaseExporter.java:46 |  |  |
| shared_preferences | android_shared_preferences | storage/preferences/src/main/java/de/danoeh/antennapod/storage/preferences/UserPreferences.java:42 |  |  | storage/preferences/src/main/java/de/danoeh/antennapod/storage/preferences/UserPreferences.java, storage/preferences/src/main/java/de/danoeh/antennapod/storage/preferences/PlaybackPreferences.java:107, storage/preferences/src/main/java/de/danoeh/antennapod/storage/preferences/SynchronizationCredentials.java:19 | storage/preferences/src/main/java/de/danoeh/antennapod/storage/preferences/UserPreferences.java, storage/preferences/src/main/java/de/danoeh/antennapod/storage/preferences/PlaybackPreferences.java:79, storage/preferences/src/main/java/de/danoeh/antennapod/storage/preferences/SynchronizationCredentials.java:19 | default SharedPreferences (UserPreferences, PlaybackPreferences, SleepTimerPreferences), gpodder.net (SynchronizationCredentials), synchronization (SynchronizationSettings), UsageStatistics |  |
| filesystem_media | filesystem | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/remote/HttpDownloader.java:53 |  |  | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/remote/HttpDownloader.java:140, net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/episode/EpisodeDownloadWorker.java:142 | playback/service/src/main/java/de/danoeh/antennapod/playback/service/Media3PlaybackService.java:123, ui/chapters/src/main/java/de/danoeh/antennapod/ui/chapters/ChapterUtils.java:130 |  | App external/internal media directory holding downloaded podcast audio and video files |
| filesystem_exports | filesystem | storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/AutomaticDatabaseExportWorker.java:76 |  |  | storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/OpmlWriter.java:32, storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/DatabaseExporter.java:24, storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/AutomaticDatabaseExportWorker.java:78 | storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/OpmlReader.java:27, storage/importexport/src/main/java/de/danoeh/antennapod/storage/importexport/DatabaseExporter.java:76 |  | User-selected SAF documents for OPML, HTML, favorites, and dated SQLite backups (AntennaPodBackup-YYYY-MM-DD.db) |
| wear_data_repository | memory | app-wearos/src/main/java/de/danoeh/antennapod/wearos/sync/WearDataRepository.kt |  |  | app-wearos/src/main/java/de/danoeh/antennapod/wearos/sync/WearDataListenerService.kt:16, app-wearos/src/main/java/de/danoeh/antennapod/wearos/sync/WearDataListenerService.kt:19 | app-wearos/src/main/java/de/danoeh/antennapod/wearos/MainViewModel.kt:28, app-wearos/src/main/java/de/danoeh/antennapod/wearos/FeedListViewModel.kt:33 |  | In-memory MutableStateFlow cache on Wear OS holding feeds, episodes, and now-playing payloads synced from phone |

## 13. Configuration

| name | at | keys | note |
| --- | --- | --- | --- |
| Gradle version catalog | gradle/libs.versions.toml:1 | agp, kotlin, media3, wear-compose, compose, glide, okhttp, espresso, androidx-test |  |
| Shared Android and static analysis build config | common.gradle:1 | compileSdk, minSdk, targetSdk, enableKotlin, sourceCompatibility, viewBinding, buildConfig, spotbugs, checkstyle |  |
| Product flavor dimensions | playFlavor.gradle:2 | free, play |  |
| Gradle build properties | app/build.gradle:23 | releaseStoreFile, releaseStorePassword, releaseKeyAlias, releaseKeyPassword, testBuildType, antennaPodPlayPublisherCredentials, podcastindexApiKey, podcastindexApiSecret |  |
| Gradle JVM and Android flags | gradle.properties:1 | android.onlyEnableUnitTestForTheTestedBuildType, android.nonTransitiveRClass, org.gradle.jvmargs |  |
| Checkstyle and SpotBugs rules | config/checkstyle/checkstyle.xml:1 |  | Checkstyle rules with suppressions.xml and SpotBugs excludeFilter config/spotbugs/exclude.xml |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | whole_system | shell | also_in | in_daodan | needs | note | before | targets | runner | scope | surface | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  |  |  | . | echo, "org.gradle.parallel=true", >>, local.properties | ci | dichiarato | .github/workflows/checks.yml:39 | org.gradle.parallel=true | Enables Gradle parallel project execution in local.properties before running checks or builds. | yes | yes | .github/workflows/checks.yml:89, .github/workflows/checks.yml:149, .github/workflows/copilot-setup-steps.yml:36 | not measured |  |  |  |  |  |  |  |  |
| prepares |  |  |  | . | keytool, -noprompt, -genkey, -v, -keystore, app/keystore, -alias, alias, -storepass:env, RELEASE_STORE_PASSWORD, -keypass:env, RELEASE_KEY_PASSWORD, -keyalg, RSA, -validity, 10, -dname, CN=antennapod.org, OU=dummy, O=dummy, L=dummy, S=dummy, C=US | ci | dichiarato | .github/workflows/checks.yml:92 | keytool -noprompt -genkey -v -keystore | Generates a temporary signing keystore for release variant builds. | yes |  | .github/workflows/checks.yml:152 | not measured | `{"env": [{"name": "RELEASE_STORE_PASSWORD", "at": "app/build.gradle:24"}, {"name": "RELEASE_KEY_PASSWORD", "at": "app/build.gradle:26"}], "tools": [{"name": "JDK 21 keytool", "at": ".github/workflows/checks.yml:80"}]}` | CI uses fixed dummy passwords. This reference accepts the same passwords via environment variables. |  |  |  |  |  |  |
| prepares | :app-wearos |  |  | . | cp, app/keystore, app-wearos/keystore | ci | dichiarato | .github/workflows/checks.yml:93 | cp app/keystore app-wearos/keystore | Copies the temporary signing keystore for the Wear OS build. |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | ./gradlew, assemble${{ matrix.variant }} | ci | dichiarato | .github/workflows/checks.yml:95 | ./gradlew assemble${{ matrix.variant }} | Assembles the PlayDebug, PlayRelease, and FreeRelease APKs and libraries across the Gradle workspace. | yes | yes |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 (Temurin) and Android SDK 36", "at": ".github/workflows/checks.yml:80"}]}` |  | `[{"root": ".", "argv": ["echo", "\"org.gradle.parallel=true\"", ">>", "local.properties"], "declared_in": ".github/workflows/checks.yml:89", "shell": true}, {"root": ".", "argv": ["keytool", "-noprompt", "-genkey", "-v", "-keystore", "app/keystore", "-alias", "alias", "-storepass:env", "RELEASE_STORE_PASSWORD", "-keypass:env", "RELEASE_KEY_PASSWORD", "-keyalg", "RSA", "-validity", "10", "-dname", "CN=antennapod.org, OU=dummy, O=dummy, L=dummy, S=dummy, C=US"], "declared_in": ".github/workflows/checks.yml:92"}, {"root": ".", "argv": ["cp", "app/keystore", "app-wearos/keystore"], "declared_in": ".github/workflows/checks.yml:93"}]` | : |  |  |  |  |
| tests |  |  |  | . | ./gradlew, test${{ matrix.variant }}UnitTest, test${{ matrix.base-variant }}UnitTest | ci | dichiarato | .github/workflows/checks.yml:98 | ./gradlew test${{ matrix.variant }}UnitTest | Runs JUnit and Robolectric unit test suites across all flavored and unflavored Gradle modules in CI. | yes | yes |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 (Temurin) and Android SDK 36", "at": ".github/workflows/checks.yml:80"}]}` |  | `[{"root": ".", "argv": ["echo", "\"org.gradle.parallel=true\"", ">>", "local.properties"], "declared_in": ".github/workflows/checks.yml:89", "shell": true}, {"root": ".", "argv": ["keytool", "-noprompt", "-genkey", "-v", "-keystore", "app/keystore", "-alias", "alias", "-storepass:env", "RELEASE_STORE_PASSWORD", "-keypass:env", "RELEASE_KEY_PASSWORD", "-keyalg", "RSA", "-validity", "10", "-dname", "CN=antennapod.org, OU=dummy, O=dummy, L=dummy, S=dummy, C=US"], "declared_in": ".github/workflows/checks.yml:92"}, {"root": ".", "argv": ["cp", "app/keystore", "app-wearos/keystore"], "declared_in": ".github/workflows/checks.yml:93"}]` |  | junit | unit |  |  |
| builds | :app |  |  | . | ./gradlew, assemblePlayDebugAndroidTest, -PtestBuildType=debug | ci | dichiarato | .github/workflows/checks.yml:155 | ./gradlew assemblePlayDebugAndroidTest -PtestBuildType=debug | Builds the debug Android instrumentation test APK for :app. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 and Android SDK 36", "at": ".github/workflows/checks.yml:140"}]}` |  | `[{"root": ".", "argv": ["echo", "\"org.gradle.parallel=true\"", ">>", "local.properties"], "declared_in": ".github/workflows/checks.yml:149", "shell": true}]` |  |  |  |  |  |
| builds | :app |  |  | . | ./gradlew, assemblePlayReleaseAndroidTest, -PtestBuildType=release | ci | dichiarato | .github/workflows/checks.yml:158 | ./gradlew assemblePlayReleaseAndroidTest -PtestBuildType=release | Builds the release Android instrumentation test APK for :app. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 and Android SDK 36", "at": ".github/workflows/checks.yml:140"}]}` |  | `[{"root": ".", "argv": ["echo", "\"org.gradle.parallel=true\"", ">>", "local.properties"], "declared_in": ".github/workflows/checks.yml:149", "shell": true}, {"root": ".", "argv": ["keytool", "-noprompt", "-genkey", "-v", "-keystore", "app/keystore", "-alias", "alias", "-storepass:env", "RELEASE_STORE_PASSWORD", "-keypass:env", "RELEASE_KEY_PASSWORD", "-keyalg", "RSA", "-validity", "10", "-dname", "CN=antennapod.org, OU=dummy, O=dummy, L=dummy, S=dummy, C=US"], "declared_in": ".github/workflows/checks.yml:152"}]` |  |  |  |  |  |
| tests | :app | Android app |  | . | bash, .github/workflows/runEmulatorTests.sh, ${{ matrix.version.build-type }} | ci | dichiarato | .github/workflows/checks.yml:174 | bash .github/workflows/runEmulatorTests.sh | Runs the :app Espresso instrumented UI test suite on an Android emulator with retry logic. |  | yes |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "Android Emulator (API 23/30/36 with KVM) and adb", "at": ".github/workflows/checks.yml:165"}]}` |  |  |  | espresso | ui | android |  |
| tests |  | Android app | .github/workflows/runEmulatorTests.sh | . | ./gradlew, connectedPlayDebugAndroidTest, connectedDebugAndroidTest, -PtestBuildType=debug | ci | dichiarato | .github/workflows/runEmulatorTests.sh:12 | ./gradlew connectedPlayDebugAndroidTest connectedDebugAndroidTest -PtestBuildType=debug | Runs Play debug instrumentation for the phone app and unflavored debug instrumentation across eligible modules on the Android emulator. | yes |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "Running Android emulator or device via adb", "at": ".github/workflows/runEmulatorTests.sh:4"}]}` |  |  |  | espresso | ui | android |  |
| tests | :app | Android app | .github/workflows/runEmulatorTests.sh | . | ./gradlew, connectedPlayReleaseAndroidTest, -PtestBuildType=release | ci | dichiarato | .github/workflows/runEmulatorTests.sh:10 | ./gradlew connectedPlayReleaseAndroidTest -PtestBuildType=release | Executes release Espresso and AndroidJUnitRunner instrumented UI tests on a connected Android emulator. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "Running Android emulator or device via adb", "at": ".github/workflows/runEmulatorTests.sh:4"}]}` |  |  |  | espresso | ui | android |  |
| builds | :app |  |  | . | ./gradlew, :app:installPlayDebug | project | dichiarato | scripts/createScreenshots.sh:29 | ./gradlew :app:installPlayDebug | Builds and installs the Play debug APK of the mobile app onto an attached Android device or emulator. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "Connected Android device or emulator with adb", "at": "scripts/createScreenshots.sh:28"}]}` |  |  |  |  |  |  |  |
| starts | :app | Android app |  | . | adb, shell, am, start, -n, de.danoeh.antennapod.debug/de.danoeh.antennapod.activity.MainActivity | project | dichiarato | scripts/createScreenshots.sh:30 | adb shell am start -n | Launches the AntennaPod debug Android app MainActivity on a connected device or emulator. |  |  |  | not measured | `{"tools": [{"name": "Android device or emulator reachable via adb", "at": "scripts/createScreenshots.sh:17"}]}` |  | `[{"root": ".", "argv": ["./gradlew", ":app:installPlayDebug"], "declared_in": "scripts/createScreenshots.sh:29"}]` |  |  |  | android |  |
| builds | :app-wearos |  |  | . | ./gradlew, :app-wearos:assemblePlayDebug | convention | dichiarato | app-wearos/build.gradle:2 | alias(libs.plugins.android.application) | Builds the Play debug APK of the Wear OS companion application. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 and Android SDK 36", "at": "common.gradle:2"}]}` |  |  |  |  |  |  |  |
| tests |  |  |  | . | ./gradlew, testPlayDebugUnitTest | project | dichiarato | CONTRIBUTING.md:73 | ./gradlew testPlayDebugUnitTest | Runs the Play debug unit test task across eligible Gradle projects. | yes |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 and Android SDK 36", "at": "common.gradle:37"}]}` |  |  |  | junit | unit |  |  |
| tests | :app |  |  | . | ./gradlew, :app:testPlayDebugUnitTest | project | dichiarato | CONTRIBUTING.md:74 | ./gradlew :app:testPlayDebugUnitTest | Runs the Gradle unit test suite for :app. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 and Android SDK 36", "at": "common.gradle:37"}]}` |  |  |  | robolectric | unit |  | app/src/test/java/de/danoeh/antennapod/ui/cleaner/PlainTextLinksConverterTest.java:12 |
| tests | :model |  |  | . | ./gradlew, :model:testDebugUnitTest | convention | dichiarato | model/build.gradle:2 | alias(libs.plugins.android.library) | Runs the Gradle unit test suite for :model. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 and Android SDK 36", "at": "common.gradle:37"}]}` |  |  |  | junit | unit |  | model/src/test/java/de/danoeh/antennapod/model/feed/FeedFilterTest.java:13 |
| tests | :net:common |  |  | . | ./gradlew, :net:common:testPlayDebugUnitTest | convention | dichiarato | net/common/build.gradle:2 | alias(libs.plugins.android.library) | Runs the Gradle unit test suite for :net:common. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 and Android SDK 36", "at": "common.gradle:37"}]}` |  |  |  | robolectric | unit |  | net/common/src/test/java/de/danoeh/antennapod/net/common/UriUtilTest.java:13 |
| tests | :net:download:service-interface |  |  | . | ./gradlew, :net:download:service-interface:testPlayDebugUnitTest | convention | dichiarato | net/download/service-interface/build.gradle:2 | alias(libs.plugins.android.library) | Runs the Gradle unit test suite for :net:download:service-interface. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 and Android SDK 36", "at": "common.gradle:37"}]}` |  |  |  | robolectric | unit |  | net/download/service-interface/src/test/java/de/danoeh/antennapod/net/download/serviceinterface/DownloadRequestBuilderTest.java:20 |
| tests | :net:download:service |  |  | . | ./gradlew, :net:download:service:testPlayDebugUnitTest | convention | dichiarato | net/download/service/build.gradle:2 | alias(libs.plugins.android.library) | Runs the Gradle unit test suite for :net:download:service. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 and Android SDK 36", "at": "common.gradle:37"}]}` |  |  |  | robolectric | unit |  | net/download/service/src/test/java/de/danoeh/antennapod/net/download/service/episode/autodownload/APCleanupAlgorithmTest.java:12 |
| tests | :net:sync:gpoddernet |  |  | . | ./gradlew, :net:sync:gpoddernet:testDebugUnitTest | convention | dichiarato | net/sync/gpoddernet/build.gradle:2 | alias(libs.plugins.android.library) | Runs the Gradle unit test suite for :net:sync:gpoddernet. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 and Android SDK 36", "at": "common.gradle:37"}]}` |  |  |  | junit | unit |  | net/sync/gpoddernet/src/test/java/de/danoeh/antennapod/net/sync/HostnameParserTest.java:8 |
| tests | :net:sync:service |  |  | . | ./gradlew, :net:sync:service:testPlayDebugUnitTest | convention | dichiarato | net/sync/service/build.gradle:2 | alias(libs.plugins.android.library) | Runs the Gradle unit test suite for :net:sync:service. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 and Android SDK 36", "at": "common.gradle:37"}]}` |  |  |  | junit | unit |  | net/sync/service/src/test/java/de/danoeh/antennapod/net/sync/service/EpisodeActionFilterTest.java:20 |
| tests | :net:sync:wear-interface |  |  | . | ./gradlew, :net:sync:wear-interface:testDebugUnitTest | convention | dichiarato | net/sync/wear-interface/build.gradle:2 | alias(libs.plugins.android.library) | Runs the Gradle unit test suite for :net:sync:wear-interface. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 and Android SDK 36", "at": "common.gradle:37"}]}` |  |  |  | robolectric | unit |  | net/sync/wear-interface/src/test/java/de/danoeh/antennapod/net/sync/wearinterface/WearSerializerTest.java:20 |
| tests | :parser:feed |  |  | . | ./gradlew, :parser:feed:testDebugUnitTest | convention | dichiarato | parser/feed/build.gradle:2 | alias(libs.plugins.android.library) | Runs the Gradle unit test suite for :parser:feed. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 and Android SDK 36", "at": "common.gradle:37"}]}` |  |  |  | robolectric | unit |  | parser/feed/src/test/java/de/danoeh/antennapod/parser/feed/element/element/AtomTextTest.java:29 |
| tests | :parser:media |  |  | . | ./gradlew, :parser:media:testDebugUnitTest | convention | dichiarato | parser/media/build.gradle:2 | alias(libs.plugins.android.library) | Runs the Gradle unit test suite for :parser:media. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 and Android SDK 36", "at": "common.gradle:37"}]}` |  |  |  | robolectric | unit |  | parser/media/src/test/java/de/danoeh/antennapod/parser/media/id3/ChapterReaderTest.java:28 |
| tests | :parser:transcript |  |  | . | ./gradlew, :parser:transcript:testDebugUnitTest | convention | dichiarato | parser/transcript/build.gradle:2 | alias(libs.plugins.android.library) | Runs the Gradle unit test suite for :parser:transcript. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 and Android SDK 36", "at": "common.gradle:37"}]}` |  |  |  | robolectric | unit |  | parser/transcript/src/test/java/de/danoeh/antennapod/parser/transcript/JsonTranscriptParserTest.java:20 |
| tests | :playback:base |  |  | . | ./gradlew, :playback:base:testPlayDebugUnitTest | convention | dichiarato | playback/base/build.gradle:2 | alias(libs.plugins.android.library) | Runs the Gradle unit test suite for :playback:base. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 and Android SDK 36", "at": "common.gradle:37"}]}` |  |  |  | robolectric | unit |  | playback/base/src/test/java/de/danoeh/antennapod/playback/base/MediaItemAdapterTest.java:41 |
| tests | :playback:service |  |  | . | ./gradlew, :playback:service:testPlayDebugUnitTest | convention | dichiarato | playback/service/build.gradle:2 | alias(libs.plugins.android.library) | Runs the Gradle unit test suite for :playback:service. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 and Android SDK 36", "at": "common.gradle:37"}]}` |  |  |  | robolectric | unit |  | playback/service/src/test/java/de/danoeh/antennapod/playback/service/internal/ClockSleepTimerTest.java:43 |
| tests | :storage:database |  |  | . | ./gradlew, :storage:database:testPlayDebugUnitTest | convention | dichiarato | storage/database/build.gradle:2 | alias(libs.plugins.android.library) | Runs the Gradle unit test suite for :storage:database. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 and Android SDK 36", "at": "common.gradle:37"}]}` |  |  |  | robolectric | unit |  | storage/database/src/test/java/de/danoeh/antennapod/storage/database/FeedDatabaseWriterTest.java:49 |
| tests | :storage:importexport |  |  | . | ./gradlew, :storage:importexport:testPlayDebugUnitTest | convention | dichiarato | storage/importexport/build.gradle:2 | alias(libs.plugins.android.library) | Runs the Gradle unit test suite for :storage:importexport. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 and Android SDK 36", "at": "common.gradle:37"}]}` |  |  |  | robolectric | unit |  | storage/importexport/src/test/java/de/danoeh/antennapod/storage/importexport/FavoritesWriterTest.java:19 |
| tests | :ui:chapters |  |  | . | ./gradlew, :ui:chapters:testPlayDebugUnitTest | convention | dichiarato | ui/chapters/build.gradle:2 | alias(libs.plugins.android.library) | Runs the Gradle unit test suite for :ui:chapters. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 and Android SDK 36", "at": "common.gradle:37"}]}` |  |  |  | robolectric | unit |  | ui/chapters/src/test/java/de/danoeh/antennapod/ui/chapters/ChapterUtilsCacheTest.java:43 |
| tests | :ui:common |  |  | . | ./gradlew, :ui:common:testDebugUnitTest | convention | dichiarato | ui/common/build.gradle:2 | alias(libs.plugins.android.library) | Runs the Gradle unit test suite for :ui:common. |  |  |  | not measured | `{"env": [{"name": "ANDROID_HOME", "at": "scripts/createScreenshots.sh:5"}], "tools": [{"name": "JDK 21 and Android SDK 36", "at": "common.gradle:37"}]}` |  |  |  | junit | unit |  | ui/common/src/test/java/de/danoeh/antennapod/ui/common/ConverterTest.java:13 |
| builds | :event |  |  | . | ./gradlew, :event:assemble | convention | dichiarato | settings.gradle:22 | include ':event' | Assembles the Android library; it has no tests and no start. |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | :system |  |  | . | ./gradlew, :system:assemble | convention | dichiarato | settings.gradle:24 | include ':system' | Assembles the Android library; it has no tests and no start. |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | :net:discovery |  |  | . | ./gradlew, :net:discovery:assemble | convention | dichiarato | settings.gradle:27 | include ':net:discovery' | Assembles the Android library; it has no tests and no start. |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | :net:ssl |  |  | . | ./gradlew, :net:ssl:assemble | convention | dichiarato | settings.gradle:30 | include ':net:ssl' | Assembles the Android library; it has no tests and no start. |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | :net:sync:service-interface |  |  | . | ./gradlew, :net:sync:service-interface:assemble | convention | dichiarato | settings.gradle:32 | include ':net:sync:service-interface' | Assembles the Android library; it has no tests and no start. |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | :playback:cast |  |  | . | ./gradlew, :playback:cast:assemble | convention | dichiarato | settings.gradle:41 | include ':playback:cast' | Assembles the Android library; it has no tests and no start. |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | :storage:database-maintenance-service |  |  | . | ./gradlew, :storage:database-maintenance-service:assemble | convention | dichiarato | settings.gradle:45 | include ':storage:database-maintenance-service' | Assembles the Android library; it has no tests and no start. |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | :storage:preferences |  |  | . | ./gradlew, :storage:preferences:assemble | convention | dichiarato | settings.gradle:47 | include ':storage:preferences' | Assembles the Android library; it has no tests and no start. |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | :ui:app-start-intent |  |  | . | ./gradlew, :ui:app-start-intent:assemble | convention | dichiarato | settings.gradle:49 | include ':ui:app-start-intent' | Assembles the Android library; it has no tests and no start. |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | :ui:discovery |  |  | . | ./gradlew, :ui:discovery:assemble | convention | dichiarato | settings.gradle:52 | include ':ui:discovery' | Assembles the Android library; it has no tests and no start. |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | :ui:echo |  |  | . | ./gradlew, :ui:echo:assemble | convention | dichiarato | settings.gradle:53 | include ':ui:echo' | Assembles the Android library; it has no tests and no start. |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | :ui:episodes |  |  | . | ./gradlew, :ui:episodes:assemble | convention | dichiarato | settings.gradle:54 | include ':ui:episodes' | Assembles the Android library; it has no tests and no start. |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | :ui:glide |  |  | . | ./gradlew, :ui:glide:assemble | convention | dichiarato | settings.gradle:55 | include ':ui:glide' | Assembles the Android library; it has no tests and no start. |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | :ui:i18n |  |  | . | ./gradlew, :ui:i18n:assemble | convention | dichiarato | settings.gradle:56 | include ':ui:i18n' | Assembles the Android library; it has no tests and no start. |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | :ui:notifications |  |  | . | ./gradlew, :ui:notifications:assemble | convention | dichiarato | settings.gradle:57 | include ':ui:notifications' | Assembles the Android library; it has no tests and no start. |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | :ui:preferences |  |  | . | ./gradlew, :ui:preferences:assemble | convention | dichiarato | settings.gradle:58 | include ':ui:preferences' | Assembles the Android library; it has no tests and no start. |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | :ui:statistics |  |  | . | ./gradlew, :ui:statistics:assemble | convention | dichiarato | settings.gradle:59 | include ':ui:statistics' | Assembles the Android library; it has no tests and no start. |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | :ui:widget |  |  | . | ./gradlew, :ui:widget:assemble | convention | dichiarato | settings.gradle:60 | include ':ui:widget' | Assembles the Android library; it has no tests and no start. |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | :ui:transcript |  |  | . | ./gradlew, :ui:transcript:assemble | convention | dichiarato | settings.gradle:61 | include ':ui:transcript' | Assembles the Android library; it has no tests and no start. |  |  |  | not measured |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | before | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | :app-wearos | Wear OS companion app | . | adb, shell, am, start, -n, de.danoeh.antennapod.debug/de.danoeh.antennapod.wearos.MainListActivity | proposal | proposto | Installs and launches the Wear OS companion app MainListActivity on a connected Wear OS watch or emulator. | No script starts the Wear OS companion APK; app-wearos/build.gradle declares applicationId de.danoeh.antennapod with .debug suffix and MainListActivity is the manifest LAUNCHER activity. | android | `[{"root": ".", "argv": ["./gradlew", ":app-wearos:installPlayDebug"], "declared_in": "app-wearos/build.gradle:2"}]` | app-wearos/build.gradle:14, app-wearos/build.gradle:34, app-wearos/src/main/AndroidManifest.xml:23 | not measured |
| debug | :app | Android app | . | adb, shell, am, start, -D, -n, de.danoeh.antennapod.debug/de.danoeh.antennapod.activity.MainActivity | proposal | proposto | Starts the AntennaPod debug app paused for JDWP debugger attachment. | Android debug builds support starting the activity waiting for a JDWP debugger via am start -D so Android Studio or jdb can attach over adb. | android |  | app/build.gradle:31, scripts/createScreenshots.sh:30 | not measured |
| debug | :app-wearos | Wear OS companion app | . | adb, shell, am, start, -D, -n, de.danoeh.antennapod.debug/de.danoeh.antennapod.wearos.MainListActivity | proposal | proposto | Starts the Wear OS companion debug app paused for JDWP debugger attachment. | Wear OS debug builds support JDWP attachment via am start -D on a connected Wear OS device or emulator. | android |  | app-wearos/build.gradle:33, app-wearos/src/main/AndroidManifest.xml:23 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ANDROID_HOME | Path to the Android SDK installation required by Android Gradle Plugin 9.0.1 and emulator scripts. | no | :app, :app-wearos | builds, tests, starts | scripts/createScreenshots.sh:5, scripts/createScreenshots.sh:16 | yes |  |  |  |
| JAVA_HOME | JDK installation directory (project requires JDK 21 in common.gradle and CI). | no | : | builds, tests | gradlew:121 | no | scripts/createScreenshots.sh:25 | `[{"where": "script", "at": "scripts/createScreenshots.sh:4", "how": "literal"}, {"where": "script", "at": "scripts/createScreenshots.sh:25", "how": "literal"}]` |  |
| RELEASE_STORE_PASSWORD | Env placeholder for the release signing keystore password passed to keytool in CI (.github/workflows/checks.yml:92); app/build.gradle:24 and app-wearos/build.gradle:26 read the Gradle property releaseStorePassword with a dummy literal fallback. | yes | :app, :app-wearos | builds, release | app/build.gradle:24, app-wearos/build.gradle:26 | no | app/build.gradle:24 | `[{"where": "ci", "at": ".github/workflows/checks.yml:92", "how": "literal"}]` | signed release APK keystore password (Gradle property releaseStorePassword) |
| RELEASE_KEY_PASSWORD | Env placeholder for the release signing private key password passed to keytool in CI (.github/workflows/checks.yml:92); app/build.gradle:26 and app-wearos/build.gradle:28 read the Gradle property releaseKeyPassword with a dummy literal fallback. | yes | :app, :app-wearos | builds, release | app/build.gradle:26, app-wearos/build.gradle:28 | no | app/build.gradle:26 | `[{"where": "ci", "at": ".github/workflows/checks.yml:92", "how": "literal"}]` | signed release APK key password (Gradle property releaseKeyPassword) |
| GITHUB_API_TOKEN | GitHub token used by scripts/getChangelog.py to query pull requests for release notes. | yes | : | release | scripts/getChangelog.py:16 | yes |  | `[{"where": "ci", "at": ".github/workflows/create-changelog.yml:38", "how": "secret"}]` |  |
| OWNER | GitHub repository owner for scripts/getChangelog.py (defaults to AntennaPod). | no | : | release | scripts/getChangelog.py:14 | no | scripts/getChangelog.py:14 | `[{"where": "ci", "at": ".github/workflows/create-changelog.yml:36", "how": "variable"}]` |  |
| REPO | GitHub repository name for scripts/getChangelog.py (defaults to AntennaPod). | no | : | release | scripts/getChangelog.py:15 | no | scripts/getChangelog.py:15 | `[{"where": "ci", "at": ".github/workflows/create-changelog.yml:37", "how": "variable"}]` |  |
| BASE | Base Git tag or ref for changelog generation. | no | : | release | scripts/getChangelog.py:17 | no | scripts/getChangelog.py:17 | `[{"where": "ci", "at": ".github/workflows/create-changelog.yml:39", "how": "variable"}]` |  |
| HEAD | Head Git tag or ref for changelog generation. | no | : | release | scripts/getChangelog.py:18 | no | scripts/getChangelog.py:18 | `[{"where": "ci", "at": ".github/workflows/create-changelog.yml:40", "how": "variable"}]` |  |
| NEED_REVIEW_REPLY_LABEL | GitHub label name inspected by scripts/getChangelog.py. | no | : | release | scripts/getChangelog.py:19 | no | scripts/getChangelog.py:19 |  |  |
| ANTENNAPOD_BOT_PAT | Personal access token used by GitHub Actions triage, milestone, and PR-convention workflows. | yes |  | release | .github/workflows/assign-milestone.yml:39, .github/workflows/pr-conventions.yml:17, .github/workflows/review-link-label.yml:18 | yes |  | `[{"where": "ci", "at": ".github/workflows/assign-milestone.yml:39", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | external | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Settings and synchronization screen | basic | login.setOnClickListener( | Optional HTTP Basic login to gPodder.net or a self-hosted gPodder server for syncing subscriptions and episode actions. | gPodder.net | ui/preferences/src/main/java/de/danoeh/antennapod/ui/preferences/screen/synchronization/GpodderAuthenticationFragment.java:152 | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/gpoddernet/GpodnetService.java:300 | `{"from": "external", "env": [], "at": null}` | gPodder.net account sign-in, Subscription and episode-action synchronization |
|  | Settings and synchronization screen | external provider | chooseHostButton.setOnClickListener | Optional Nextcloud Login Flow v2 browser authentication returning an app password for the Nextcloud gpoddersync app. | Nextcloud GPodder Sync | ui/preferences/src/main/java/de/danoeh/antennapod/ui/preferences/screen/synchronization/NextcloudAuthenticationFragment.java:46 | net/sync/gpoddernet/src/main/java/de/danoeh/antennapod/net/sync/nextcloud/NextcloudLoginFlow.java:72 | `{"from": "external", "env": [], "at": null}` | Nextcloud Login Flow v2 sign-in, Subscription and episode-action synchronization |
|  | Podcast search and discovery screen | basic | class FeedViewAuthenticationDialog extends AuthenticationDialog | Optional HTTP Basic credentials dialog prompted when subscribing to password-protected private podcast RSS feeds. | Podcast RSS and media servers | app/src/main/java/de/danoeh/antennapod/ui/screen/onlinefeedview/OnlineFeedViewActivity.java:503 | net/download/service/src/main/java/de/danoeh/antennapod/net/download/service/feed/remote/HttpDownloader.java:104 | `{"from": "external", "env": [], "at": null}` | Podcast search and subscription |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| store-metadata submodule is not owned by an internal node | Uninitialized Git submodule (https://github.com/AntennaPod/StoreMetadata.git) holding Play Store listings and release notes outside the checkout. |
| .idea/, root Markdown files, LICENSE, .editorconfig, .gitignore, .gitmodules, gradlew, and gradlew.bat are not owned by dedicated nodes | IDE formatting metadata, documentation, repository configuration, and Gradle wrapper launcher scripts. |
| Free vs Play product-flavor differences are collapsed onto the same nodes | The free flavor stubs Google Cast (playback/cast/src/free) and omits the Play-only Wear OS WearableListenerService (app/src/play) and Conscrypt/GMS SSL provider (net/ssl/src/play). |
| Local-folder virtual feeds, broadcast receivers (FeedUpdateReceiver, ConnectivityActionReceiver, PowerConnectionReceiver, Media3MediaButtonReceiver), and EventBus UI notifications are not drawn as separate flows | They are secondary triggers into the same Scheduled feed update job, Episode download worker, and Media3 playback service nodes. |
| Password-protected private podcast feeds (HTTP Basic auth in OnlineFeedViewActivity) and optional local parental-control password are not drawn as separate flows | Private-feed auth is an optional dialog inside Podcast search and subscription (OnlineFeedViewActivity.java:503), and parental control is a local UI preference lock rather than remote identity. |

### Of the graph

| what | why |
| --- | --- |
| no HTTP server routes (routes is empty) | AntennaPod is a native Android and Wear OS client application; its external interfaces are Android Activities, deep-link intent filters, Media3 MediaLibraryService, AppWidgetProvider, and Wearable MessageClient paths. |
| UI Fragments and dialogs inside :app and :ui:* are not individually listed in entry_points.page | MainActivity hosts dozens of Fragment screens (HomeFragment, QueueFragment, SubscriptionFragment, AllEpisodesFragment, AudioPlayerFragment, AddFeedFragment, DiscoveryFragment, StatisticsFragment, preference fragments); entry_points.page lists the 14 screen Android Activities (with launcher SplashActivity in entry_points.main). |
| DBReader/DBWriter call sites across every UI fragment are not exhaustively enumerated in stores.sqlite | All database reads and writes go through the centralized DBReader, DBWriter, and FeedDatabaseWriter DAOs in :storage:database, cited at the DAO level. |
| Gradle dependency lockfile is absent | No gradle.lockfile is committed; library versions are managed in gradle/libs.versions.toml and resolved dynamically from Google Maven and Maven Central. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | Virtual root : and 35 Android library modules are not started standalone | The modules :, :event, :model, :system, :net:common, :net:discovery, :net:download:service-interface, :net:download:service, :net:ssl, :net:sync:gpoddernet, :net:sync:service-interface, :net:sync:service, :net:sync:wear-interface, :parser:feed, :parser:media, :parser:transcript, :playback:base, :playback:cast, :playback:service, :storage:database, :storage:database-maintenance-service, :storage:importexport, :storage:preferences, :ui:app-start-intent, :ui:chapters, :ui:common, :ui:discovery, :ui:echo, :ui:episodes, :ui:glide, :ui:i18n, :ui:notifications, :ui:preferences, :ui:statistics, :ui:widget, :ui:transcript are Gradle build-root or Android library modules linked into :app and :app-wearos rather than standalone runnable processes. | not_started |
|  | 20 Gradle modules have no unit or instrumented test files | No src/test or src/androidTest test suites exist in :app-wearos, :event, :system, :net:discovery, :net:ssl, :net:sync:service-interface, :playback:cast, :storage:database-maintenance-service, :storage:preferences, :ui:app-start-intent, :ui:discovery, :ui:echo, :ui:episodes, :ui:glide, :ui:i18n, :ui:notifications, :ui:preferences, :ui:statistics, :ui:widget, :ui:transcript. | no_tests |
| :app-wearos | Wear OS companion app has no UI or instrumented tests | app-wearos/src has only src/main and no src/androidTest or Compose UI test suite. | no_ui_tests |
| : | Static analysis, formatting, diagram, translation, and changelog commands | Declared outside the five command kinds: ./gradlew checkstyle lint (.github/workflows/checks.yml:46), android-xml-formatter.jar (.github/workflows/checks.yml:43), ktlintCheck (app-wearos/build.gradle:55), python scripts/getChangelog.py (.github/workflows/create-changelog.yml:41), python scripts/createContributors.py, scripts/generateModuleDiagram.sh, scripts/generateTranslationThreshold.sh, and conditional Google Play publishing via com.github.triplet.play (app/build.gradle:146). | other_kind |
| :net:discovery | Fallback PodcastIndex API credentials, Android Backup API key, and dummy keystore passwords in source | net/discovery/build.gradle:15-16 sets fallback PodcastIndex BuildConfig key/secret when Gradle properties are absent; app/src/main/AndroidManifest.xml:68 sets com.google.android.backup.api_key; app/build.gradle:24,26, app-wearos/build.gradle:26,28, and .github/workflows/checks.yml:92,152 contain dummy keystore password literals. No secret values are copied. | secret_in_source |
| :net:sync:gpoddernet | External accounts required for sync, private feeds, and Play Store publishing | gPodder.net, Nextcloud GPodder Sync, and password-protected RSS feeds require external user credentials; Google Play publishing requires a service account credentials file passed via -PantennaPodPlayPublisherCredentials. | external_account_required |
|  | No joint startup command for the phone and Wear OS apps | The apps use the same debug application ID and require separate Android and Wear OS targets. The phone launch is declared in scripts/createScreenshots.sh; the Wear OS launcher is declared in app-wearos/src/main/AndroidManifest.xml. | not_established |
| :app-wearos | The Wear OS app has no tests. | No src/test or src/androidTest folder under app-wearos; its sources are only in app-wearos/src/main. | no_tests |
