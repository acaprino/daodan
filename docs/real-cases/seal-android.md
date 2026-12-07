# Seal (`seal-android`)

Written by `python tests/references/case_pages.py` from the references in `examples/seal-android/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/JunkFood02/Seal |
| commit | 5a4f5fb920e668424b4ffffa321d36f269c2e019 |
| licence | GPL-3.0-only (root LICENSE; README.md also states a name/trademark restriction for derivative downloader apps); vendored color/src/main/java/io/material/ and app/src/main/java/com/junkfood/seal/ui/common/motion/{MaterialSharedAxis,MotionConstants}.kt are Apache-2.0 |
| why | Native Android Jetpack Compose and Material 3 video/audio downloader wrapping embedded yt-dlp, FFmpeg, and aria2c via youtubedl-android; multi-module Gradle build (:app, :color, :buildSrc) with version catalog, product flavors, KSP Room SQLite database, MMKV store, foreground service, share-intent overlay activity, and WebView cookie extraction. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 56 |
| flows | 22 |
| flow steps | 140 |
| modules | 4 |
| entry points | 42 |
| routes joined to callers | 0 |
| external calls | 16 |
| stores | 14 |
| declared commands | 8 |
| proposed commands | 3 |
| environment variables | 8 |
| of which secret | 6 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Seal | altro |  |  |  | Open-source Android video and audio downloader built with Jetpack Compose and Material 3 around embedded yt-dlp, FFmpeg, and aria2c. | app, color, buildSrc, build.gradle.kts, settings.gradle.kts, gradle.properties, gradle, gradlew, gradlew.bat, .github/workflows | `[{"at": "settings.gradle.kts:19", "has": "rootProject.name = \"Seal\""}, {"at": "app/build.gradle.kts:47", "has": "applicationId = \"com.junkfood.seal\""}]` |  |  |  |  |  |
| User | attore | external |  |  | Android device user downloading media, running custom yt-dlp commands, managing download history, cookies, templates, and app settings. |  | `[{"at": "app/src/main/AndroidManifest.xml:88", "has": "android.intent.action.MAIN"}]` | app/src/main/java/com/junkfood/seal/MainActivity.kt:24, app/src/main/java/com/junkfood/seal/QuickDownloadActivity.kt:41 |  |  |  |  |
| Maintainer | attore | external |  |  | Developer or contributor opening pull requests and triggering manual signed release APK builds. |  | `[{"at": ".github/workflows/android.yml:4", "has": "workflow_dispatch:"}]` | .github/workflows/android.yml:4, .github/workflows/android_ci.yml:4 |  |  |  |  |
| Android phone | dispositivo | external |  |  | Android device (API 24-35) running the Seal APK, delivering share/view intents, notifications, clipboard, package installer, and Storage Access Framework dialogs. |  | `[{"at": "app/build.gradle.kts:48", "has": "minSdk = 24"}, {"at": "app/build.gradle.kts:49", "has": "targetSdk = 35"}]` | app/build.gradle.kts:29, app/src/main/AndroidManifest.xml:31 |  |  |  |  |
| Android application | applicazione |  | Seal | Android phone | Main Jetpack Compose Android application hosting UI screens, download queues, embedded yt-dlp/FFmpeg/aria2c execution, foreground service, and local storage access. | app | `[{"at": "app/build.gradle.kts:8", "has": "alias(libs.plugins.android.application)"}, {"at": "app/src/main/AndroidManifest.xml:32", "has": "android:name=\".App\""}]` |  |  |  |  |  |
| Monet color library | funzionalità |  | Seal |  | Android library module implementing Material You HCT color math and dynamic Monet tonal palettes for SealTheme. | color | `[{"at": "color/build.gradle.kts:19", "has": "namespace = \"com.junkfood.seal.color\""}, {"at": "app/build.gradle.kts:162", "has": "implementation(project(\":color\"))"}]` |  |  |  |  |  |
| Local Room database | database |  | Seal | Android phone | Room SQLite database (app_database, schema version 5) persisting download history, custom command templates, cookie profiles, and option shortcuts. | app/src/main/java/com/junkfood/seal/database/AppDatabase.kt, app/src/main/java/com/junkfood/seal/database/VideoInfoDao.kt, app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt, app/schemas | `[{"at": "app/src/main/java/com/junkfood/seal/database/AppDatabase.kt:19", "has": "version = 5"}, {"at": "app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt:18", "has": "DATABASE_NAME = \"app_database\""}]` |  |  |  |  |  |
| Downloaded video record | entità |  | Local Room database | Local Room database | Metadata record of a downloaded video or audio file including title, author, source URL, thumbnail URL, file path, and yt-dlp extractor. | app/src/main/java/com/junkfood/seal/database/objects/DownloadedVideoInfo.kt, store:app_database/DownloadedVideoInfo | `[{"at": "app/src/main/java/com/junkfood/seal/database/objects/DownloadedVideoInfo.kt:11", "has": "data class DownloadedVideoInfo"}]` |  |  |  |  |  |
| Command template | entità |  | Local Room database | Local Room database | Named yt-dlp CLI argument template saved by the user for custom command execution. | app/src/main/java/com/junkfood/seal/database/objects/CommandTemplate.kt, store:app_database/CommandTemplate | `[{"at": "app/src/main/java/com/junkfood/seal/database/objects/CommandTemplate.kt:9", "has": "data class CommandTemplate"}]` |  |  |  |  |  |
| Cookie profile | entità |  | Local Room database | Local Room database | Website URL and cookie profile entry used to open the embedded WebView and collect authentication cookies for yt-dlp. | app/src/main/java/com/junkfood/seal/database/objects/CookieProfile.kt, store:app_database/CookieProfile | `[{"at": "app/src/main/java/com/junkfood/seal/database/objects/CookieProfile.kt:9", "has": "data class CookieProfile"}]` |  |  |  |  |  |
| Option shortcut | entità |  | Local Room database | Local Room database | Reusable yt-dlp command-line flag chip inserted quickly while editing a command template. | app/src/main/java/com/junkfood/seal/database/objects/OptionShortcut.kt, store:app_database/OptionShortcut | `[{"at": "app/src/main/java/com/junkfood/seal/database/objects/OptionShortcut.kt:9", "has": "data class OptionShortcut"}]` |  |  |  |  |  |
| Preferences and task backup store | database |  | Seal | Android phone | Tencent MMKV key-value store persisting download settings, theme choices, update channels, saved links, and serialized pending download queue backups. | app/src/main/java/com/junkfood/seal/util/PreferenceUtil.kt | `[{"at": "app/src/main/java/com/junkfood/seal/App.kt:60", "has": "MMKV.initialize(this)"}, {"at": "app/src/main/java/com/junkfood/seal/util/PreferenceUtil.kt:185", "has": "const val TASK_LIST = \"task_list\""}]` |  |  |  |  |  |
| App preference | entità |  | Preferences and task backup store | Preferences and task backup store | User configuration keys stored in MMKV covering download format, directories, network/proxy, subtitles, SponsorBlock, theme, and update channels. | app/src/main/java/com/junkfood/seal/util/PreferenceUtil.kt, store:mmkv/preferences | `[{"at": "app/src/main/java/com/junkfood/seal/util/PreferenceUtil.kt:55", "has": "const val VIDEO_DIRECTORY = \"download_dir\""}]` |  |  |  |  |  |
| Task queue backup | entità |  | Preferences and task backup store | Preferences and task backup store | JSON-serialized map of non-completed DownloaderV2 tasks persisted under MMKV key task_list for restoration on app restart. | app/src/main/java/com/junkfood/seal/download/Task.kt, store:mmkv/task_list | `[{"at": "app/src/main/java/com/junkfood/seal/util/PreferenceUtil.kt:441", "has": "fun encodeTaskListBackup"}]` |  |  |  |  |  |
| Build and release toolchain | funzionalità |  | Seal |  | Gradle multi-project build configuration, version computation in buildSrc, version catalog, and GitHub Actions CI/release/sponsor workflows. | buildSrc, build.gradle.kts, settings.gradle.kts, gradle.properties, gradle, gradlew, gradlew.bat, .github/workflows | `[{"at": "buildSrc/src/main/kotlin/Version.kt:59", "has": "val currentVersion: Version"}, {"at": ".github/workflows/android_ci.yml:29", "has": "./gradlew buildGenericRelease"}]` |  |  |  |  |  |
| Application bootstrap | funzionalità |  | Android application |  | Application subclass initializing MMKV, Koin dependency injection, embedded YoutubeDL/FFmpeg/Aria2c libraries, notification channels, cookies file sync, and crash handler. | app/src/main/java/com/junkfood/seal/App.kt, app/src/main/AndroidManifest.xml, app/src/main/res/values, app/src/main/res/drawable, app/src/main/res/mipmap-anydpi-v26 | `[{"at": "app/src/main/java/com/junkfood/seal/App.kt:57", "has": "class App : Application()"}, {"at": "app/src/main/java/com/junkfood/seal/App.kt:91", "has": "YoutubeDL.init(this@App)"}]` |  |  |  |  |  |
| Main navigation shell | schermata |  | Android application | Android phone | Main launcher activity, adaptive navigation drawer/rail, Jetpack Compose NavHost, Material 3 theme wrapper, and shared UI components. | app/src/main/java/com/junkfood/seal/MainActivity.kt, app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt, app/src/main/java/com/junkfood/seal/ui/page/NavigationDrawer.kt, app/src/main/java/com/junkfood/seal/ui/common, app/src/main/java/com/junkfood/seal/ui/component, app/src/main/java/com/junkfood/seal/ui/theme, app/src/main/java/com/junkfood/seal/ui/svg | `[{"at": "app/src/main/java/com/junkfood/seal/MainActivity.kt:24", "has": "class MainActivity : AppCompatActivity()"}, {"at": "app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:141", "has": "NavHost("}]` |  |  |  |  |  |
| Downloads queue screen | schermata |  | Android application | Android phone | Home screen listing active, canceled, failed, and finished download tasks with status filters, progress cards, retry/cancel controls, and file open/share actions. | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/DownloadPageV2.kt, app/src/main/java/com/junkfood/seal/ui/page/downloadv2/VideoCardV2.kt, app/src/main/java/com/junkfood/seal/ui/page/downloadv2/ActionSheet.kt, app/src/main/java/com/junkfood/seal/ui/page/downloadv2/TopBarNestedScrollConnection.kt | `[{"at": "app/src/main/java/com/junkfood/seal/ui/page/downloadv2/DownloadPageV2.kt:197", "has": "fun DownloadPageV2("}]` |  |  |  |  |  |
| Download configuration sheet | schermata |  | Android application | Android phone | Modal bottom sheet for entering or pasting URLs, choosing video/audio/playlist/command mode, adjusting quick presets, and dispatching fetch or download actions. | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/DownloadDialogV2.kt, app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/DownloadDialogViewModel.kt, app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/InputUrlDialog.kt | `[{"at": "app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/DownloadDialogV2.kt:190", "has": "fun DownloadDialog("}, {"at": "app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/DownloadDialogViewModel.kt:22", "has": "class DownloadDialogViewModel"}]` |  |  |  |  |  |
| Format selection screen | schermata |  | Android application | Android phone | Full-screen sheet displaying extracted yt-dlp streams for picking exact video/audio format IDs, subtitles, time-range clips, chapter splitting, and custom titles. | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/FormatPage.kt | `[{"at": "app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/FormatPage.kt:167", "has": "TaskFactory.createWithConfigurations("}]` |  |  |  |  |  |
| Playlist selection screen | schermata |  | Android application | Android phone | Full-screen sheet for selecting individual entries from a fetched playlist and batch-enqueuing them with chosen audio or video preferences. | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/PlaylistSelectionPage.kt | `[{"at": "app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/PlaylistSelectionPage.kt:85", "has": "fun PlaylistSelectionPage("}]` |  |  |  |  |  |
| Quick download overlay | schermata |  | Android application | Android phone | Transparent dialog-themed activity invoked from Android SEND/VIEW share intents to configure and start a download without opening the main app task. | app/src/main/java/com/junkfood/seal/QuickDownloadActivity.kt | `[{"at": "app/src/main/java/com/junkfood/seal/QuickDownloadActivity.kt:41", "has": "class QuickDownloadActivity : ComponentActivity()"}, {"at": "app/src/main/AndroidManifest.xml:48", "has": "android:name=\".QuickDownloadActivity\""}]` |  |  |  |  |  |
| Download history screen | schermata |  | Android application | Android phone | Searchable and filterable media download history screen supporting file playback, sharing, deletion, and JSON or URL-list backup import/export. | app/src/main/java/com/junkfood/seal/ui/page/videolist | `[{"at": "app/src/main/java/com/junkfood/seal/ui/page/videolist/VideoListPage.kt:137", "has": "fun VideoListPage("}, {"at": "app/src/main/java/com/junkfood/seal/ui/page/videolist/VideoListViewModel.kt:27", "has": "class VideoListViewModel"}]` |  |  |  |  |  |
| Custom command tasks screen | schermata |  | Android application | Android phone | Screen listing custom yt-dlp command runs and their real-time stdout/stderr log detail view with copy, cancel, and restart controls. | app/src/main/java/com/junkfood/seal/ui/page/command | `[{"at": "app/src/main/java/com/junkfood/seal/ui/page/command/TaskListPage.kt:87", "has": "fun TaskListPage("}, {"at": "app/src/main/java/com/junkfood/seal/ui/page/command/TaskLogPage.kt:56", "has": "fun TaskLogPage("}]` |  |  |  |  |  |
| Settings hub screen | schermata |  | Android application | Android phone | Top-level settings menu linking to all preference categories and prompting to disable Android battery optimization. | app/src/main/java/com/junkfood/seal/ui/page/settings/SettingsPage.kt, app/src/main/java/com/junkfood/seal/ui/page/settings/BasePreferencePage.kt, app/src/main/java/com/junkfood/seal/ui/page/WelcomeDialog.kt | `[{"at": "app/src/main/java/com/junkfood/seal/ui/page/settings/SettingsPage.kt:64", "has": "fun SettingsPage("}]` |  |  |  |  |  |
| General and format settings | schermata |  | Android application | Android phone | Settings screens configuring general download behavior, yt-dlp auto-update interval/channel, SponsorBlock, audio/video codecs, resolution, and subtitle options. | app/src/main/java/com/junkfood/seal/ui/page/settings/general, app/src/main/java/com/junkfood/seal/ui/page/settings/format | `[{"at": "app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:200", "has": "GeneralDownloadPreferences("}, {"at": "app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:205", "has": "DownloadFormatPreferences("}]` |  |  |  |  |  |
| Download directory settings | schermata |  | Android application | Android phone | Settings screen selecting video, audio, custom command, and SD card SAF output directories, filename output templates, archive mode, and temporary file cleanup. | app/src/main/java/com/junkfood/seal/ui/page/settings/directory | `[{"at": "app/src/main/java/com/junkfood/seal/ui/page/settings/directory/DownloadDirectoryPreferences.kt:203", "has": "App.updateDownloadDir(uri, editingDirectory)"}]` |  |  |  |  |  |
| Network and cookies settings | schermata |  | Android application | Android phone | Settings screens managing rate limits, concurrent fragments, aria2c, proxy URL, IPv4 forcing, cookie profiles, and Netscape cookie file export. | app/src/main/java/com/junkfood/seal/ui/page/settings/network/NetworkPreferences.kt, app/src/main/java/com/junkfood/seal/ui/page/settings/network/NetworkSettingDialogs.kt, app/src/main/java/com/junkfood/seal/ui/page/settings/network/CookieProfilesPage.kt, app/src/main/java/com/junkfood/seal/ui/page/settings/network/CookiesViewModel.kt | `[{"at": "app/src/main/java/com/junkfood/seal/ui/page/settings/network/CookieProfilesPage.kt:106", "has": "fun CookieProfilePage("}, {"at": "app/src/main/java/com/junkfood/seal/ui/page/settings/network/CookiesViewModel.kt:13", "has": "class CookiesViewModel"}]` |  |  |  |  |  |
| Cookie sign-in WebView | schermata |  | Android application | Android phone | Embedded Android WebView allowing the user to sign in to third-party media sites so session cookies are captured into Android's WebView cookie store. | app/src/main/java/com/junkfood/seal/ui/page/settings/network/WebViewPage.kt | `[{"at": "app/src/main/java/com/junkfood/seal/ui/page/settings/network/WebViewPage.kt:80", "has": "fun WebViewPage("}]` |  |  |  |  |  |
| Command templates settings | schermata |  | Android application | Android phone | Screens for creating, editing, deleting, selecting, and importing/exporting custom yt-dlp command templates and option shortcuts. | app/src/main/java/com/junkfood/seal/ui/page/settings/command | `[{"at": "app/src/main/java/com/junkfood/seal/ui/page/settings/command/TemplateListPage.kt:94", "has": "fun TemplateListPage("}, {"at": "app/src/main/java/com/junkfood/seal/ui/page/settings/command/TemplateEditPage.kt:72", "has": "fun TemplateEditPage("}]` |  |  |  |  |  |
| Appearance and interaction settings | schermata |  | Android application | Android phone | Settings screens customizing Monet seed colors, palette styles, dynamic color, dark/high-contrast theme, app display locale, and download dialog interaction defaults. | app/src/main/java/com/junkfood/seal/ui/page/settings/appearance, app/src/main/java/com/junkfood/seal/ui/page/settings/interaction, app/src/main/java/com/junkfood/seal/util/LanguageSettings.kt | `[{"at": "app/src/main/java/com/junkfood/seal/ui/page/settings/appearance/AppearancePreferences.kt:95", "has": "fun AppearancePreferences("}, {"at": "app/src/main/java/com/junkfood/seal/util/LanguageSettings.kt:114", "has": "fun setLanguage("}]` |  |  |  |  |  |
| Troubleshooting screen | schermata |  | Android application | Android phone | Diagnostic settings screen providing manual yt-dlp update trigger, issue tracker links, cookies shortcut, and restrict-filenames toggle. | app/src/main/java/com/junkfood/seal/ui/page/settings/troubleshooting | `[{"at": "app/src/main/java/com/junkfood/seal/ui/page/settings/troubleshooting/TroubleshootingPage.kt:52", "has": "fun TroubleShootingPage("}]` |  |  |  |  |  |
| About and updates screens | schermata |  | Android application | Android phone | About, Credits, Auto-update channel settings, update dialog, and startup auto-update composables for Seal APK and yt-dlp binary updates. | app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt, app/src/main/java/com/junkfood/seal/ui/page/settings/about/CreditsPage.kt, app/src/main/java/com/junkfood/seal/ui/page/settings/about/UpdatePage.kt, app/src/main/java/com/junkfood/seal/ui/page/UpdateDialog.kt, app/src/main/java/com/junkfood/seal/ui/page/AppUpdater.kt, app/src/main/java/com/junkfood/seal/ui/page/YtdlpUpdater.kt | `[{"at": "app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt:69", "has": "fun AboutPage("}, {"at": "app/src/main/java/com/junkfood/seal/ui/page/AppUpdater.kt:29", "has": "fun AppUpdater()"}]` |  |  |  |  |  |
| Sponsors screen | schermata |  | Android application | Android phone | Sponsors screen fetching maintainer sponsorship tiers from GitHub GraphQL API and linking users to GitHub Sponsors. | app/src/main/java/com/junkfood/seal/ui/page/settings/about/SponsorPage.kt, app/src/main/java/com/junkfood/seal/util/SponsorData.kt, app/src/main/java/com/junkfood/seal/util/SponsorUtil.kt | `[{"at": "app/src/main/java/com/junkfood/seal/ui/page/settings/about/SponsorPage.kt:95", "has": "fun SponsorsPage("}, {"at": "app/src/main/java/com/junkfood/seal/util/SponsorUtil.kt:41", "has": "fun getSponsors()"}]` |  |  |  |  |  |
| Crash report screen | schermata |  | Android application | Android phone | Dedicated activity displaying unhandled exception stack traces with version/device report and copy-and-exit action. | app/src/main/java/com/junkfood/seal/CrashReportActivity.kt | `[{"at": "app/src/main/java/com/junkfood/seal/CrashReportActivity.kt:33", "has": "class CrashReportActivity : ComponentActivity()"}]` |  |  |  |  |  |
| Legacy download screen | schermata |  | Android application | Android phone | Legacy v1 download screen and HomePageViewModel retained in the repository while AppEntry routes Route.HOME to DownloadPageV2. | app/src/main/java/com/junkfood/seal/ui/page/download | `[{"at": "app/src/main/java/com/junkfood/seal/ui/page/download/DownloadPage.kt:129", "has": "fun DownloadPage("}, {"at": "app/src/main/java/com/junkfood/seal/App.kt:69", "has": "viewModel { HomePageViewModel() }"}]` |  |  |  |  |  |
| Download queue engine | coda |  | Android application |  | In-memory concurrent task scheduler (MAX_CONCURRENCY=3) managing fetch, download, custom command, cancellation, restart, MMKV queue persistence, and foreground service lifecycle. | app/src/main/java/com/junkfood/seal/download | `[{"at": "app/src/main/java/com/junkfood/seal/download/DownloaderV2.kt:96", "has": "class DownloaderV2Impl"}, {"at": "app/src/main/java/com/junkfood/seal/download/DownloaderV2.kt:43", "has": "MAX_CONCURRENCY = 3"}]` |  |  |  |  |  |
| Legacy downloader and command runner | funzionalità |  | Android application |  | Singleton state holder tracking background custom command tasks, live stdout/stderr output, cancellation, and yt-dlp update state. | app/src/main/java/com/junkfood/seal/Downloader.kt | `[{"at": "app/src/main/java/com/junkfood/seal/Downloader.kt:39", "has": "object Downloader"}, {"at": "app/src/main/java/com/junkfood/seal/Downloader.kt:158", "has": "val mutableTaskList ="}]` |  |  |  |  |  |
| yt-dlp execution engine | funzionalità |  | Android application |  | Core wrapper around embedded youtubedl-android (yt-dlp, FFmpeg, aria2c) building CLI options, fetching media/playlist JSON, running downloads/custom commands, and exporting WebView cookies. | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt, app/src/main/java/com/junkfood/seal/util/VideoInfo.kt, app/src/main/java/com/junkfood/seal/util/DateTimeUtil.kt, app/src/main/java/com/junkfood/seal/util/TextUtil.kt | `[{"at": "app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:47", "has": "object DownloadUtil"}, {"at": "app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:800", "has": "YoutubeDL.getInstance()"}]` |  |  |  |  |  |
| Foreground download service | servizio o API |  | Android application |  | Bound Android foreground service (specialUse) displaying a persistent notification while downloads or custom commands are active. | app/src/main/java/com/junkfood/seal/DownloadService.kt | `[{"at": "app/src/main/java/com/junkfood/seal/DownloadService.kt:16", "has": "class DownloadService : Service()"}, {"at": "app/src/main/java/com/junkfood/seal/DownloadService.kt:24", "has": "startForeground(SERVICE_NOTIFICATION_ID, notification)"}]` |  |  |  |  |  |
| Notification controller and action receiver | funzionalità |  | Android application |  | Notification channel and progress/completion/error manager paired with a BroadcastReceiver handling Cancel and Copy Error Report notification actions. | app/src/main/java/com/junkfood/seal/util/NotificationUtil.kt, app/src/main/java/com/junkfood/seal/NotificationActionReceiver.kt | `[{"at": "app/src/main/java/com/junkfood/seal/util/NotificationUtil.kt:30", "has": "object NotificationUtil"}, {"at": "app/src/main/java/com/junkfood/seal/NotificationActionReceiver.kt:16", "has": "class NotificationActionReceiver : BroadcastReceiver()"}]` |  |  |  |  |  |
| Backup and file manager | funzionalità |  | Android application |  | File system and backup utility handling MediaScanner indexing, FileProvider open/share intents, SAF SD card moves, JSON/URL history and template serialization, and temp file cleanup. | app/src/main/java/com/junkfood/seal/util/FileUtil.kt, app/src/main/java/com/junkfood/seal/database/backup, app/src/main/res/xml/provider_paths.xml | `[{"at": "app/src/main/java/com/junkfood/seal/util/FileUtil.kt:25", "has": "object FileUtil"}, {"at": "app/src/main/java/com/junkfood/seal/database/backup/BackupUtil.kt:14", "has": "object BackupUtil"}]` |  |  |  |  |  |
| App and yt-dlp updater | funzionalità |  | Android application |  | Self-updater checking GitHub Releases for new Seal APKs, streaming ABI-matched APK downloads, launching Android PackageInstaller, and updating the embedded yt-dlp binary. | app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt | `[{"at": "app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt:32", "has": "object UpdateUtil"}, {"at": "app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt:64", "has": "YoutubeDL.getInstance()"}]` |  |  |  |  |  |
| Downloaded media folder | filesystem | external |  | Android phone | On-device public Downloads/Seal (and Audio, custom command, or hidden .Seal private) directories where downloaded media, subtitles, and thumbnails are written. |  | `[{"at": "app/src/main/java/com/junkfood/seal/util/FileUtil.kt:198", "has": "Environment.DIRECTORY_DOWNLOADS), \"Seal\""}]` | app/src/main/java/com/junkfood/seal/util/FileUtil.kt:197, app/src/main/java/com/junkfood/seal/util/FileUtil.kt:201 |  |  |  |  |
| SD card SAF storage | filesystem | external |  | Android phone | User-authorized external SD card document tree accessed through Android Storage Access Framework (DocumentsContract) after temporary download. |  | `[{"at": "app/src/main/java/com/junkfood/seal/util/FileUtil.kt:147", "has": "DocumentsContract.createDocument("}]` | app/src/main/java/com/junkfood/seal/util/FileUtil.kt:130, app/src/main/java/com/junkfood/seal/App.kt:188 |  |  |  |  |
| Cache and config files | filesystem | external |  | Android phone | App cache and temporary storage holding generated cookies.txt, yt-dlp config*.txt files, and staging temp folders. |  | `[{"at": "app/src/main/java/com/junkfood/seal/util/FileUtil.kt:182", "has": "File(getConfigDirectory(), \"cookies.txt\")"}]` | app/src/main/java/com/junkfood/seal/util/FileUtil.kt:178, app/src/main/java/com/junkfood/seal/util/FileUtil.kt:184 |  |  |  |  |
| Download archive file | filesystem | external |  | Android phone | App-internal filesDir/archive.txt file recording previously downloaded extractor and video IDs for yt-dlp --download-archive deduplication. |  | `[{"at": "app/src/main/java/com/junkfood/seal/util/FileUtil.kt:193", "has": "filesDir.createEmptyFile(\"archive.txt\")"}]` | app/src/main/java/com/junkfood/seal/util/FileUtil.kt:193, app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:704 |  |  |  |  |
| WebView cookie store | filesystem | external |  | Android phone | Android Chromium WebView SQLite cookie database (app_webview/Default/Cookies) read in read-only mode to generate Netscape cookies.txt. |  | `[{"at": "app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:381", "has": "app_webview/Default/Cookies"}]` | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:380, app/src/main/java/com/junkfood/seal/ui/page/settings/network/WebViewPage.kt:85 |  |  |  |  |
| Downloaded update APK | filesystem | external |  | Android phone | App external files directory apk/latest.apk staging self-downloaded Seal release APKs for installation and cleanup. |  | `[{"at": "app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt:105", "has": "File(getExternalFilesDir(\"apk\"), \"latest.apk\")"}]` | app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt:105 |  |  |  |  |
| Media hosting platforms | servizio o API | external |  |  | Third-party video, audio, and playlist platforms (such as YouTube and other yt-dlp extractors) queried for metadata, media streams, subtitles, and session cookies. |  | `[{"at": "app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:172", "has": "youtube:skip=translated_subs"}]` | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:135, app/src/main/java/com/junkfood/seal/ui/page/settings/network/WebViewPage.kt:88 | piattaforma di integrazione | video and audio hosting websites supported by yt-dlp | HTTPS metadata extraction, media stream downloads via yt-dlp/aria2c, and WebView login |  |
| SponsorBlock API | servizio o API | external |  |  | External SponsorBlock service queried by yt-dlp to identify and strip sponsor or non-music segments during video download. |  | `[{"at": "app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:752", "has": "addOption(\"--sponsorblock-remove\", sponsorBlockCategory)"}]` | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:752, app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:806 | provider | crowd-sourced video sponsor segment timestamps | HTTPS queries executed by yt-dlp when --sponsorblock-remove is enabled |  |
| GitHub | servizio o API | external |  |  | GitHub APIs and web pages supplying Seal APK releases, yt-dlp release updates, maintainer sponsor tiers, and issue tracking. |  | `[{"at": "app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt:49", "has": "https://api.github.com/repos/${OWNER}/${REPO}/releases"}, {"at": "app/src/main/java/com/junkfood/seal/util/SponsorUtil.kt:31", "has": "https://api.github.com/graphql"}]` | app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt:49, app/src/main/java/com/junkfood/seal/util/SponsorUtil.kt:31 | provider | app release distribution, yt-dlp binary updates, sponsors data, and issue tracker | HTTPS REST Releases API, GraphQL Sponsors API, and browser links | github |
| Github Actions | servizio o API | external |  |  | GitHub Actions automation running PR Gradle builds, manual signed release APK builds, monthly sponsors README updates, and issue handlers. |  | `[{"at": ".github/workflows/android_ci.yml:1", "has": "name: Android CI"}, {"at": ".github/workflows/android.yml:1", "has": "name: Build Release APK"}]` | .github/workflows/android_ci.yml:1, .github/workflows/android.yml:1, .github/workflows/sponsor.yml:1 | provider | continuous integration, APK release signing, sponsors sync, and issue triage | GitHub Actions YAML workflows triggered by PRs, manual dispatch, schedules, and issues | github.actions |
| Telegram | servizio o API | external |  |  | Official Seal Telegram channel linked from the About screen. |  | `[{"at": "app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt:62", "has": "https://t.me/seal_app"}]` | app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt:62 | piattaforma di integrazione | community announcements channel | external URI opened in browser or Telegram app | telegram |
| Matrix | servizio o API | external |  |  | Official Seal Matrix space linked from the About screen. |  | `[{"at": "app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt:63", "has": "https://matrix.to/#/#seal-space:matrix.org"}]` | app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt:63 | piattaforma di integrazione | community discussion space | external URI opened in browser or Matrix client | matrix |
| Weblate | servizio o API | external |  |  | Hosted Weblate project linked from the Display Language screen for community translation contributions. |  | `[{"at": "app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt:59", "has": "https://hosted.weblate.org/engage/seal/"}]` | app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt:59, app/src/main/java/com/junkfood/seal/ui/page/settings/appearance/LanguagesPage.kt:174 | piattaforma di integrazione | community translation platform | external URI opened in browser from Languages screen |  |

## 4. Flows

### WebView cookie capture and export

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, dati |
| nodes | User, Network and cookies settings, Cookie profile, Cookie sign-in WebView, Media hosting platforms, WebView cookie store, yt-dlp execution engine, Cache and config files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network and cookies settings | Add cookie profile and open embedded WebView on Route.COOKIE_PROFILE |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cookie profile | CookieProfile row persisted in Room database |
| state change | Cache and config files | Netscape cookies.txt written to cacheDir for yt-dlp --cookies |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Network and cookies settings | cookie profile creation and website URL | attiva | app/src/main/java/com/junkfood/seal/ui/page/settings/network/CookieProfilesPage.kt:106 | fun CookieProfilePage( |
| 2 | Network and cookies settings | Cookie profile | new or updated cookie profile record | scrive | app/src/main/java/com/junkfood/seal/ui/page/settings/network/CookiesViewModel.kt:63 | DatabaseUtil.insertCookieProfile(profile) |
| 3 | Cookie profile | Network and cookies settings | saved cookie profiles list | legge | app/src/main/java/com/junkfood/seal/ui/page/settings/network/CookiesViewModel.kt:23 | DatabaseUtil.getCookiesFlow() |
| 4 | Network and cookies settings | Cookie sign-in WebView | navigation to target website sign-in page | chiama | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:251 | onNavigateTo(Route.COOKIE_GENERATOR_WEBVIEW) |
| 5 | Cookie sign-in WebView | Media hosting platforms | interactive sign-in HTTP requests in embedded WebView | chiama | app/src/main/java/com/junkfood/seal/ui/page/settings/network/WebViewPage.kt:88 | rememberWebViewState(websiteUrl) |
| 6 | Cookie sign-in WebView | WebView cookie store | flushed third-party session cookies | scrive | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:259 | CookieManager.getInstance().flush() |
| 7 | WebView cookie store | yt-dlp execution engine | SQLite cookie rows queried read-only | legge | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:380 | SQLiteDatabase.openDatabase( |
| 8 | Network and cookies settings | yt-dlp execution engine | request to extract cookies from WebView SQLite store | chiama | app/src/main/java/com/junkfood/seal/ui/page/settings/network/CookieProfilesPage.kt:137 | DownloadUtil.getCookieListFromDatabase() |
| 9 | Network and cookies settings | Cache and config files | Netscape-formatted cookies.txt file | scrive | app/src/main/java/com/junkfood/seal/ui/page/settings/network/CookieProfilesPage.kt:139 | FileUtil.writeContentToFile(it.toCookiesFileContent(), context.getCookiesFile()) |

### Quick preset media download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Downloads queue screen, Download configuration sheet, App preference, Download queue engine, Foreground download service, yt-dlp execution engine, Download archive file, Media hosting platforms, Downloaded media folder, Backup and file manager, Downloaded video record, Notification controller and action receiver |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Downloads queue screen | Download FAB and DownloadWithPreset action in DownloadDialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Downloaded media folder | Media file written to Downloads/Seal and indexed in Android media library |
| state change | Downloaded video record | DownloadedVideoInfo entry inserted unless private mode is active |
| external message | Notification controller and action receiver | Completion notification posted with open-file PendingIntent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Downloads queue screen | tap on floating action button to start a download | attiva | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/DownloadPageV2.kt:214 | dialogViewModel.postAction(Action.ShowSheet()) |
| 2 | Downloads queue screen | Download configuration sheet | open modal sheet for URL input and preset configuration | chiama | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/DownloadPageV2.kt:214 | Action.ShowSheet() |
| 3 | App preference | Download configuration sheet | saved default format, directory, subtitle, and network preferences | legge | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:299 | fun createFromPreferences() |
| 4 | Download configuration sheet | Download queue engine | enqueued download tasks with URL list and preferences | chiama | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/DownloadDialogViewModel.kt:181 | urlList.forEach { downloader.enqueue(Task(url = it, preferences = preferences)) } |
| 5 | Download queue engine | Foreground download service | bind foreground service while active tasks > 0 | chiama | app/src/main/java/com/junkfood/seal/download/DownloaderV2.kt:107 | if (it > 0) App.startService() else App.stopService() |
| 6 | Download queue engine | yt-dlp execution engine | metadata fetch and video/audio download invocation | chiama | app/src/main/java/com/junkfood/seal/download/DownloaderV2.kt:289 | DownloadUtil.downloadVideo( |
| 7 | Download archive file | yt-dlp execution engine | previously downloaded extractor and video IDs | legge | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:705 | val archiveFileContent = archiveFile.readText() |
| 8 | yt-dlp execution engine | Media hosting platforms | yt-dlp metadata and media stream HTTP requests | chiama | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:800 | YoutubeDL.getInstance() |
| 9 | yt-dlp execution engine | Downloaded media folder | downloaded media, subtitles, and thumbnails | scrive | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:766 | addOption("-P", pathBuilder.toString()) |
| 10 | yt-dlp execution engine | Backup and file manager | media scanner request for newly downloaded files | chiama | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:857 | FileUtil.scanFileToMediaLibraryPostDownload( |
| 11 | yt-dlp execution engine | Downloaded video record | downloaded video metadata and local path | scrive | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:633 | DatabaseUtil.insertInfo(videoInfo.toDownloadedVideoInfo(videoPath = it)) |
| 12 | Download queue engine | Notification controller and action receiver | download progress and completion notification updates | chiama | app/src/main/java/com/junkfood/seal/download/DownloaderV2.kt:320 | NotificationUtil.finishNotification( |

### Custom format and clip download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Download configuration sheet, yt-dlp execution engine, Media hosting platforms, Format selection screen, Download queue engine, Downloaded media folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Download configuration sheet | FetchFormats action when format selection is enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Downloaded media folder | Selected stream formats, subtitles, or clips saved on device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Download configuration sheet | URL and request to inspect available formats | attiva | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/DownloadDialogV2.kt:658 | Action.FetchFormats( |
| 2 | Download configuration sheet | yt-dlp execution engine | single-JSON video metadata fetch request | chiama | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/DownloadDialogViewModel.kt:154 | DownloadUtil.fetchVideoInfoFromUrl( |
| 3 | yt-dlp execution engine | Media hosting platforms | yt-dlp --dump-single-json metadata query | chiama | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:135 | YoutubeDL.getInstance().execute(request, taskKey, null) |
| 4 | Download configuration sheet | Format selection screen | fetched VideoInfo streams, subtitles, and chapters | chiama | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/DownloadDialogViewModel.kt:162 | SelectionState.FormatSelection(info = info) |
| 5 | User | Format selection screen | selected format IDs, subtitle tracks, clip sections, chapter split, and title override | attiva | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/FormatPage.kt:167 | TaskFactory.createWithConfigurations( |
| 6 | Format selection screen | Download queue engine | configured ReadyWithInfo TaskWithState | chiama | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/FormatPage.kt:166 | downloader.enqueue( |
| 7 | Download queue engine | yt-dlp execution engine | download call with explicit -f format IDs, --download-sections, and --split-chapters | chiama | app/src/main/java/com/junkfood/seal/download/DownloaderV2.kt:289 | DownloadUtil.downloadVideo( |
| 8 | yt-dlp execution engine | Downloaded media folder | clipped, chapter-split, or custom-formatted media files | scrive | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:771 | "--download-sections", |

### Playlist selection and batch download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Download configuration sheet, yt-dlp execution engine, Media hosting platforms, Playlist selection screen, Download queue engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Download configuration sheet | Playlist mode selection and FetchPlaylist submit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Download queue engine | Selected playlist items queued for concurrent download |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Download configuration sheet | playlist URL and FetchPlaylist action | attiva | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/DownloadDialogV2.kt:655 | onActionPost(Action.FetchPlaylist(url = url, preferences = preferences)) |
| 2 | Download configuration sheet | yt-dlp execution engine | flat-playlist metadata query | chiama | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/DownloadDialogViewModel.kt:120 | DownloadUtil.getPlaylistOrVideoInfo( |
| 3 | yt-dlp execution engine | Media hosting platforms | yt-dlp --flat-playlist --dump-single-json request | chiama | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:120 | execute(request, playlistURL) |
| 4 | Download configuration sheet | Playlist selection screen | decoded PlaylistResult entry list | chiama | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/DownloadDialogViewModel.kt:129 | SelectionState.PlaylistSelection(result = info) |
| 5 | User | Playlist selection screen | selected playlist entry indices and audio/video mode | attiva | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/PlaylistSelectionPage.kt:271 | TaskFactory.createWithPlaylistResult( |
| 6 | Playlist selection screen | Download queue engine | batch of indexed Playlist TaskWithState items | chiama | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/PlaylistSelectionPage.kt:155 | .forEach(downloader::enqueue) |
| 7 | Download queue engine | yt-dlp execution engine | per-index video info fetch and download scheduling | chiama | app/src/main/java/com/junkfood/seal/download/DownloaderV2.kt:254 | DownloadUtil.fetchVideoInfoFromUrl( |

### External share-intent quick download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | User, Android phone, Quick download overlay, Main navigation shell, Foreground download service, Download configuration sheet, Download queue engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Quick download overlay | Android ACTION_SEND (text/plain) or ACTION_VIEW (http/https video/audio) intent |
| evento del sistema operativo | Main navigation shell | Android ACTION_SEND or ACTION_VIEW intent routed to MainActivity |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Download queue engine | Shared URL configured and enqueued without leaving source app |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Android phone | share URL or open media link from another app | attiva | app/src/main/AndroidManifest.xml:55 | android.intent.action.SEND |
| 2 | Android phone | Quick download overlay | ACTION_SEND text/plain or ACTION_VIEW media URL intent | chiama | app/src/main/java/com/junkfood/seal/QuickDownloadActivity.kt:68 | intent.getSharedURL()?.let { sharedUrlCached = it } |
| 3 | Android phone | Main navigation shell | ACTION_SEND or ACTION_VIEW intent delivered to MainActivity.onNewIntent | chiama | app/src/main/java/com/junkfood/seal/MainActivity.kt:54 | val url = intent.getSharedURL() |
| 4 | Quick download overlay | Foreground download service | early foreground service bind to keep overlay session alive | chiama | app/src/main/java/com/junkfood/seal/QuickDownloadActivity.kt:74 | App.startService() |
| 5 | Quick download overlay | Download configuration sheet | ShowSheet action pre-populated with extracted URL | chiama | app/src/main/java/com/junkfood/seal/QuickDownloadActivity.kt:96 | viewModel.postAction(Action.ShowSheet(listOf(sharedUrlCached))) |
| 6 | Main navigation shell | Download configuration sheet | ShowSheet action with shared URL on MainActivity | chiama | app/src/main/java/com/junkfood/seal/MainActivity.kt:56 | dialogViewModel.postAction(DownloadDialogViewModel.Action.ShowSheet(listOf(url))) |
| 7 | Download configuration sheet | Download queue engine | enqueued task from shared URL | chiama | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/DownloadDialogViewModel.kt:181 | downloader.enqueue(Task(url = it, preferences = preferences)) |

### Custom yt-dlp command execution and log inspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Command template, Download configuration sheet, Download queue engine, Custom command tasks screen, Legacy downloader and command runner, yt-dlp execution engine, Cache and config files, Media hosting platforms |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Download configuration sheet | Command tab RunCommand action |
| controllo dell'interfaccia | Custom command tasks screen | TaskListPage and TaskLogPage restart/inspect controls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cache and config files | Temporary yt-dlp config file written from CommandTemplate |
| external message | Media hosting platforms | Custom yt-dlp command executed against specified URLs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Command template | Download configuration sheet | saved custom yt-dlp argument templates | legge | app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt:40 | fun getTemplateFlow() = dao.getTemplateFlow() |
| 2 | User | Download configuration sheet | URL and chosen command template | attiva | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/DownloadDialogV2.kt:674 | Action.RunCommand(url = url, template = template, preferences = preferences) |
| 3 | Download configuration sheet | Download queue engine | enqueued CustomCommand task | chiama | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/DownloadDialogViewModel.kt:196 | downloader.enqueue(task) |
| 4 | Download queue engine | yt-dlp execution engine | custom command execution request | chiama | app/src/main/java/com/junkfood/seal/download/DownloaderV2.kt:405 | DownloadUtil.executeCustomCommandTask(url, id, template, preferences) |
| 5 | User | Custom command tasks screen | inspect log, cancel, or restart custom command task | attiva | app/src/main/java/com/junkfood/seal/ui/page/command/TaskLogPage.kt:121 | label = stringResource(id = R.string.restart), |
| 6 | Legacy downloader and command runner | Custom command tasks screen | live custom command task status and stdout/stderr output | legge | app/src/main/java/com/junkfood/seal/ui/page/command/TaskLogPage.kt:59 | Downloader.mutableTaskList.values.find |
| 7 | Custom command tasks screen | Legacy downloader and command runner | restart or cancel command task | chiama | app/src/main/java/com/junkfood/seal/ui/page/command/TaskLogPage.kt:123 | onRestart() |
| 8 | Legacy downloader and command runner | yt-dlp execution engine | background custom command execution | chiama | app/src/main/java/com/junkfood/seal/Downloader.kt:118 | DownloadUtil.executeCommandInBackground(url, template) |
| 9 | yt-dlp execution engine | Cache and config files | template CLI arguments written to config.txt for --config-locations | scrive | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:901 | FileUtil.writeContentToFile(template.template, context.getConfigFile()) |
| 10 | yt-dlp execution engine | Media hosting platforms | custom yt-dlp command execution against target URLs | chiama | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:911 | YoutubeDL.getInstance() |

### Download history browsing, playback, and deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Download history screen, Downloads queue screen, Downloaded video record, Backup and file manager, Downloaded media folder, Android phone |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Download history screen | Search, filter, open, or delete items on Route.DOWNLOADS |
| controllo dell'interfaccia | Downloads queue screen | OpenFile or ShareFile action on a finished download card |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Downloaded video record | Removed history items deleted from SQLite |
| state change | Downloaded media folder | Media file deleted from disk when deleteFile is checked |
| external message | Android phone | External Android media player or share sheet launched |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Download history screen | search query, type/extractor filter, or item deletion selection | attiva | app/src/main/java/com/junkfood/seal/ui/page/videolist/VideoListPage.kt:539 | viewModel.deleteDownloadHistory(listOf(currentVideoInfo), deleteFile = deleteFile) |
| 2 | Downloaded video record | Download history screen | reactive Flow of DownloadedVideoInfo history entries | legge | app/src/main/java/com/junkfood/seal/ui/page/videolist/VideoListViewModel.kt:34 | DatabaseUtil.getDownloadHistoryFlow() |
| 3 | Download history screen | Downloaded video record | delete selected history entries from Room | scrive | app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt:63 | dao.deleteInfoList(infoList) |
| 4 | Download history screen | Backup and file manager | optional local media file deletion request | chiama | app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt:64 | if (deleteFile) FileUtil.deleteFile(info.videoPath) |
| 5 | Backup and file manager | Downloaded media folder | file or DocumentFile deletion on storage | scrive | app/src/main/java/com/junkfood/seal/util/FileUtil.kt:103 | if (!File(path).delete()) DocumentFile.fromSingleUri |
| 6 | User | Downloads queue screen | open or share completed download file | attiva | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/DownloadPageV2.kt:235 | FileUtil.openFile(path = it) |
| 7 | Downloads queue screen | Backup and file manager | FileProvider URI and ACTION_VIEW or ACTION_SEND intent request | chiama | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/DownloadPageV2.kt:246 | FileUtil.createIntentForSharingFile(action.filePath) |
| 8 | Backup and file manager | Android phone | startActivity chooser or media player intent with read URI grant | chiama | app/src/main/java/com/junkfood/seal/util/FileUtil.kt:37 | createIntentForOpeningFile(this)?.run { context.startActivity(this) } |

### Download history backup export and import

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Download history screen, Downloaded video record, Backup and file manager, Android phone |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Download history screen | ExportDialog and ImportDialog actions on Route.DOWNLOADS |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Android phone | Backup JSON or URL list saved to user-chosen file or clipboard |
| state change | Downloaded video record | Non-duplicate history entries inserted into Room |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Download history screen | choose JSON or URL-list export or import from file/clipboard | attiva | app/src/main/java/com/junkfood/seal/ui/page/videolist/VideoListPage.kt:607 | ExportDialog(onDismissRequest = |
| 2 | Downloaded video record | Download history screen | selected or filtered download history records | legge | app/src/main/java/com/junkfood/seal/ui/page/videolist/VideoListViewModel.kt:34 | DatabaseUtil.getDownloadHistoryFlow() |
| 3 | Download history screen | Backup and file manager | serialize Backup JSON or URL list, or decode imported JSON | chiama | app/src/main/java/com/junkfood/seal/ui/page/videolist/VideoListPage.kt:661 | BackupUtil.BackupType.DownloadHistory -> reversed().toJsonString() |
| 4 | Download history screen | Android phone | exported backup written via SAF CreateDocument or clipboard | scrive | app/src/main/java/com/junkfood/seal/ui/page/videolist/VideoListPage.kt:592 | it.write(backupString.toByteArray()) |
| 5 | Android phone | Download history screen | imported backup text read via GetContent URI or clipboard | legge | app/src/main/java/com/junkfood/seal/ui/page/videolist/VideoListPage.kt:629 | viewModel.importBackupFromUri(context, uri) |
| 6 | Download history screen | Downloaded video record | deduplicated imported DownloadedVideoInfo records | scrive | app/src/main/java/com/junkfood/seal/ui/page/videolist/VideoListViewModel.kt:118 | DatabaseUtil.importBackup( |

### Command template and shortcut management and backup

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Command templates settings, Command template, Option shortcut, Backup and file manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Command templates settings | TemplateListPage and TemplateEditPage CRUD and import/export menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Command template | CommandTemplate rows created, updated, deleted, or imported |
| state change | Option shortcut | OptionShortcut rows imported or updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Command templates settings | create, edit, delete, or import/export command templates and shortcuts | attiva | app/src/main/java/com/junkfood/seal/ui/page/settings/command/TemplateEditPage.kt:108 | if (id == 0) DatabaseUtil.insertTemplate(this) |
| 2 | Command template | Command templates settings | saved CommandTemplate list | legge | app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt:40 | fun getTemplateFlow() = dao.getTemplateFlow() |
| 3 | Option shortcut | Command templates settings | saved OptionShortcut chips | legge | app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt:44 | fun getShortcuts() = dao.getOptionShortcuts() |
| 4 | Command templates settings | Command template | inserted, updated, or deleted template rows | scrive | app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt:72 | dao.insertTemplate(commandTemplate) |
| 5 | Command templates settings | Backup and file manager | JSON export or clipboard import of templates and shortcuts | chiama | app/src/main/java/com/junkfood/seal/ui/page/settings/command/TemplateListPage.kt:182 | AnnotatedString(BackupUtil.exportTemplatesToJson()) |
| 6 | Command template | Backup and file manager | saved CommandTemplate rows read for JSON export | legge | app/src/main/java/com/junkfood/seal/database/backup/BackupUtil.kt:22 | templates = DatabaseUtil.getTemplateList(), |
| 7 | Command templates settings | Option shortcut | imported option shortcuts batch via DatabaseUtil.importTemplatesFromJson | scrive | app/src/main/java/com/junkfood/seal/ui/page/settings/command/TemplateListPage.kt:197 | DatabaseUtil.importTemplatesFromJson(it) |

### Pending task queue backup and restoration

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico, dati |
| nodes | Download queue engine, Task queue backup |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Download queue engine | DownloaderV2Impl init restores task_list and observes snapshotFlow changes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Task queue backup | Active and failed tasks persisted in MMKV across app restarts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Download queue engine | Task queue backup | JSON-serialized non-completed Task-to-State map | scrive | app/src/main/java/com/junkfood/seal/download/DownloaderV2.kt:119 | PreferenceUtil.encodeTaskListBackup(it) |
| 2 | Task queue backup | Download queue engine | restored pending/canceled tasks on engine initialization | legge | app/src/main/java/com/junkfood/seal/download/DownloaderV2.kt:126 | PreferenceUtil.decodeTaskListBackup() |
| 3 | Task queue backup | Download queue engine | pending task map mirrored between MMKV task_list key and in-memory SnapshotStateMap | stessa informazione | app/src/main/java/com/junkfood/seal/util/PreferenceUtil.kt:441 | fun encodeTaskListBackup(map: Map<Task, Task.State>) |

### SponsorBlock segment removal

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, operativo |
| nodes | App preference, yt-dlp execution engine, SponsorBlock API, Downloaded media folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | yt-dlp execution engine | downloadVideo invoked with sponsorBlock enabled in DownloadPreferences |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Downloaded media folder | Saved video has SponsorBlock segments cut by FFmpeg |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | App preference | yt-dlp execution engine | SponsorBlock toggle and selected segment categories | legge | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:317 | sponsorBlock = SPONSORBLOCK.getBoolean() |
| 2 | yt-dlp execution engine | SponsorBlock API | video ID segment lookup via yt-dlp --sponsorblock-remove | chiama | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:752 | addOption("--sponsorblock-remove", sponsorBlockCategory) |
| 3 | yt-dlp execution engine | Downloaded media folder | video post-processed with sponsor segments removed (or fallback if API unreachable) | scrive | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:810 | onFinishDownloading( |

### SD card Storage Access Framework export

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, hardware |
| nodes | User, Download directory settings, App preference, yt-dlp execution engine, Cache and config files, Backup and file manager, SD card SAF storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Download directory settings | SD card directory picker with persistable URI permission |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | SD card SAF storage | Downloaded media written to SD card via ContentResolver and temp dir deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Download directory settings | SD card tree URI chosen via Android document picker | attiva | app/src/main/java/com/junkfood/seal/ui/page/settings/directory/DownloadDirectoryPreferences.kt:203 | App.updateDownloadDir(uri, editingDirectory) |
| 2 | Download directory settings | App preference | persisted SAF tree URI string under sd_card_uri | scrive | app/src/main/java/com/junkfood/seal/App.kt:194 | PreferenceUtil.encodeString(SDCARD_URI, uri.toString()) |
| 3 | App preference | yt-dlp execution engine | SD card enabled flag and tree URI | legge | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:336 | sdcard = SDCARD_DOWNLOAD.getBoolean() |
| 4 | yt-dlp execution engine | Cache and config files | media staged in external temporary folder before SAF transfer | scrive | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:764 | addOption("-P", context.getSdcardTempDir(videoInfo.id).absolutePath) |
| 5 | yt-dlp execution engine | Backup and file manager | moveFilesToSdcard transfer call | chiama | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:843 | moveFilesToSdcard( |
| 6 | Cache and config files | Backup and file manager | staged file input stream read for copying | legge | app/src/main/java/com/junkfood/seal/util/FileUtil.kt:154 | val inputStream = it.inputStream() |
| 7 | Backup and file manager | SD card SAF storage | DocumentsContract document creation and byte stream copy | scrive | app/src/main/java/com/junkfood/seal/util/FileUtil.kt:147 | DocumentsContract.createDocument( |

### GitHub Sponsors directory fetch and contribution link

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | User, About and updates screens, Sponsors screen, GitHub, Android phone |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | About and updates screens | Sponsor item in AboutPage opening SponsorsPage |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Sponsors screen | Categorized Supporters, Backers, and Sponsors grid displayed |
| external message | Android phone | System browser opened to GitHub Sponsors page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | About and updates screens | tap on Sponsor menu item | attiva | app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt:145 | onNavigateToDonatePage() |
| 2 | About and updates screens | Sponsors screen | navigation to Route.DONATE | chiama | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:218 | animatedComposable(Route.DONATE) { SponsorsPage(onNavigateBack) } |
| 3 | Sponsors screen | GitHub | GraphQL sponsorshipsAsMaintainer query with bearer token | chiama | app/src/main/java/com/junkfood/seal/ui/page/settings/about/SponsorPage.kt:124 | SponsorUtil.getSponsors() |
| 4 | GitHub | Sponsors screen | JSON list of sponsor accounts, social links, and monthly dollar tiers | legge | app/src/main/java/com/junkfood/seal/util/SponsorUtil.kt:46 | .decodeFromString<SponsorData>( |
| 5 | Sponsors screen | Android phone | external browser URI for GitHub Sponsors checkout page | chiama | app/src/main/java/com/junkfood/seal/ui/page/settings/about/SponsorPage.kt:260 | uriHandler.openUri("https://github.com/sponsors/JunkFood02") |

### Community and translation portal links

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, About and updates screens, Appearance and interaction settings, Telegram, Matrix, Weblate |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | About and updates screens | Telegram and Matrix rows in AboutPage |
| controllo dell'interfaccia | Appearance and interaction settings | Translation contribution link in LanguagesPage |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Telegram | Seal Telegram channel opened |
| external message | Matrix | Seal Matrix space opened |
| external message | Weblate | Hosted Weblate project opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | About and updates screens | tap on Telegram channel or Matrix space preference item | attiva | app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt:154 | openUrl(telegramChannelUrl) |
| 2 | About and updates screens | Telegram | external URI launch to https://t.me/seal_app | chiama | app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt:62 | https://t.me/seal_app |
| 3 | About and updates screens | Matrix | external URI launch to https://matrix.to/#/#seal-space:matrix.org | chiama | app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt:163 | openUrl(matrixSpaceUrl) |
| 4 | User | Appearance and interaction settings | tap on Translate link in LanguagesPage | attiva | app/src/main/java/com/junkfood/seal/ui/page/settings/appearance/LanguagesPage.kt:174 | uriHandler.openUri(weblate) |
| 5 | Appearance and interaction settings | Weblate | external URI launch to hosted Weblate translation project | chiama | app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt:59 | https://hosted.weblate.org/engage/seal/ |

### Download progress notifications and broadcast actions

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo, funzionale |
| nodes | User, Download queue engine, Notification controller and action receiver, Android phone, Legacy downloader and command runner |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Download queue engine | Progress callback emitting progressPercentage during download |
| evento del sistema operativo | Notification controller and action receiver | BroadcastReceiver.onReceive from Android notification action |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Android phone | Ongoing progress or error notification displayed or dismissed |
| state change | Download queue engine | Running yt-dlp process destroyed and task marked Canceled |
| state change | Legacy downloader and command runner | Legacy custom command task marked Canceled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Download queue engine | Notification controller and action receiver | download percentage, status text, and taskId for notification update | chiama | app/src/main/java/com/junkfood/seal/download/DownloaderV2.kt:299 | NotificationUtil.notifyProgress( |
| 2 | Notification controller and action receiver | Android phone | NotificationCompat notification posted with Cancel or Copy Error PendingIntent | scrive | app/src/main/java/com/junkfood/seal/util/NotificationUtil.kt:104 | notificationManager.notify(notificationId, build()) |
| 3 | User | Android phone | tap on Cancel or Copy Error Report action button in notification shade | attiva | app/src/main/java/com/junkfood/seal/util/NotificationUtil.kt:102 | addAction(R.drawable.outline_cancel_24, context.getString(R.string.cancel), it) |
| 4 | Android phone | Notification controller and action receiver | broadcast intent carrying ACTION_CANCEL_TASK or ACTION_ERROR_REPORT | chiama | app/src/main/java/com/junkfood/seal/NotificationActionReceiver.kt:33 | override fun onReceive(context: Context?, intent: Intent?) |
| 5 | Notification controller and action receiver | Download queue engine | cancel active taskId and destroy yt-dlp subprocess | chiama | app/src/main/java/com/junkfood/seal/NotificationActionReceiver.kt:54 | val res = downloader.cancel(taskId) |
| 6 | Notification controller and action receiver | Legacy downloader and command runner | fallback custom-command task cancellation | chiama | app/src/main/java/com/junkfood/seal/NotificationActionReceiver.kt:60 | Downloader.onProcessCanceled(taskId) |

### Application startup initialization and outdated APK cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, operativo |
| nodes | Android phone, Application bootstrap, Preferences and task backup store, yt-dlp execution engine, WebView cookie store, Cache and config files, App and yt-dlp updater, Downloaded update APK, Notification controller and action receiver |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Application bootstrap | Android launches App.onCreate |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Preferences and task backup store | MMKV initialized and default download directories resolved |
| state change | Cache and config files | cookies.txt refreshed from WebView store |
| state change | Downloaded update APK | Obsolete latest.apk removed |
| state change | Notification controller and action receiver | Notification channels registered with Android |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Android phone | Application bootstrap | Android Application.onCreate lifecycle start | attiva | app/src/main/java/com/junkfood/seal/App.kt:58 | override fun onCreate() |
| 2 | Application bootstrap | Preferences and task backup store | MMKV native storage initialization | chiama | app/src/main/java/com/junkfood/seal/App.kt:60 | MMKV.initialize(this) |
| 3 | Application bootstrap | yt-dlp execution engine | background initialization of YoutubeDL, FFmpeg, and Aria2c | chiama | app/src/main/java/com/junkfood/seal/App.kt:91 | YoutubeDL.init(this@App) |
| 4 | WebView cookie store | yt-dlp execution engine | existing WebView SQLite cookies exported on startup | legge | app/src/main/java/com/junkfood/seal/App.kt:94 | DownloadUtil.getCookiesContentFromDatabase() |
| 5 | Application bootstrap | Cache and config files | synchronized cookies.txt file written to cacheDir | scrive | app/src/main/java/com/junkfood/seal/App.kt:95 | FileUtil.writeContentToFile(it, getCookiesFile()) |
| 6 | Application bootstrap | App and yt-dlp updater | outdated cached APK cleanup check | chiama | app/src/main/java/com/junkfood/seal/App.kt:97 | UpdateUtil.deleteOutdatedApk() |
| 7 | App and yt-dlp updater | Downloaded update APK | delete latest.apk if version <= installed version | scrive | app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt:137 | apkFile.delete() |
| 8 | Application bootstrap | Notification controller and action receiver | create download and foreground service notification channels (API 26+) | chiama | app/src/main/java/com/junkfood/seal/App.kt:109 | NotificationUtil.createNotificationChannel() |

### Seal APK update check and installation

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, funzionale |
| nodes | User, Main navigation shell, About and updates screens, App and yt-dlp updater, GitHub, Downloaded update APK, Android phone |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Main navigation shell | AppUpdater LaunchedEffect on non-F-Droid builds when auto-update is enabled |
| controllo dell'interfaccia | About and updates screens | Check for updates button on UpdatePage |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Downloaded update APK | ABI-matched APK downloaded to apk/latest.apk |
| external message | Android phone | Android package installer opened for APK upgrade |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Main navigation shell | About and updates screens | startup auto-update check via AppUpdater composable | chiama | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:181 | AppUpdater() |
| 2 | User | About and updates screens | manual check-for-updates tap or update confirmation | attiva | app/src/main/java/com/junkfood/seal/ui/page/settings/about/UpdatePage.kt:146 | UpdateUtil.checkForUpdate()?.let |
| 3 | About and updates screens | App and yt-dlp updater | release version check and ABI-matched APK download request | chiama | app/src/main/java/com/junkfood/seal/ui/page/AppUpdater.kt:89 | UpdateUtil.downloadApk(release = release) |
| 4 | App and yt-dlp updater | GitHub | OkHttp GET /repos/JunkFood02/Seal/releases and APK asset download | chiama | app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt:78 | client.newCall(requestForReleases).execute() |
| 5 | App and yt-dlp updater | Downloaded update APK | streamed release APK written to external apk/latest.apk | scrive | app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt:174 | responseBody.downloadFileWithProgress(context.getLatestApk()) |
| 6 | App and yt-dlp updater | Android phone | ACTION_VIEW package-archive intent with FileProvider URI | chiama | app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt:119 | startActivity(intent) |

### Embedded yt-dlp binary update

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, funzionale |
| nodes | User, Main navigation shell, About and updates screens, Troubleshooting screen, App and yt-dlp updater, GitHub, App preference |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Main navigation shell | YtdlpUpdater LaunchedEffect when update interval has elapsed |
| controllo dell'interfaccia | Troubleshooting screen | Update yt-dlp item in TroubleshootingPage |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | App preference | YT_DLP_VERSION and YT_DLP_UPDATE_TIME updated in MMKV |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Main navigation shell | About and updates screens | periodic auto-update check via YtdlpUpdater composable | chiama | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:182 | YtdlpUpdater() |
| 2 | About and updates screens | App and yt-dlp updater | background yt-dlp update call when interval elapsed | chiama | app/src/main/java/com/junkfood/seal/ui/page/YtdlpUpdater.kt:44 | withContext(Dispatchers.IO) { UpdateUtil.updateYtDlp() } |
| 3 | User | Troubleshooting screen | manual tap on Update yt-dlp | attiva | app/src/main/java/com/junkfood/seal/ui/page/settings/troubleshooting/TroubleshootingPage.kt:127 | UpdateUtil.updateYtDlp() |
| 4 | Troubleshooting screen | App and yt-dlp updater | manual yt-dlp update invocation | chiama | app/src/main/java/com/junkfood/seal/ui/page/settings/troubleshooting/TroubleshootingPage.kt:127 | UpdateUtil.updateYtDlp() |
| 5 | App and yt-dlp updater | GitHub | youtubedl-android stable or nightly release fetch | chiama | app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt:65 | .updateYoutubeDL(appContext = context, updateChannel = channel) |
| 6 | App and yt-dlp updater | App preference | updated yt-dlp version string and last-update timestamp | scrive | app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt:69 | PreferenceUtil.encodeString(YT_DLP_VERSION, it) |

### Temporary files and cache cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | User, Download directory settings, Backup and file manager, Cache and config files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Download directory settings | Clear temporary files confirmation button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cache and config files | Temporary files removed and deleted file count shown in snackbar |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Download directory settings | confirm clear temporary files dialog | attiva | app/src/main/java/com/junkfood/seal/ui/page/settings/directory/DownloadDirectoryPreferences.kt:383 | onClick = { showClearTempDialog = true } |
| 2 | Download directory settings | Backup and file manager | clearTempFiles calls for config, external temp, SD card temp, and internal temp directories | chiama | app/src/main/java/com/junkfood/seal/ui/page/settings/directory/DownloadDirectoryPreferences.kt:408 | FileUtil.clearTempFiles(context.getConfigDirectory()) |
| 3 | Backup and file manager | Cache and config files | recursive deletion of non-hidden temporary files | scrive | app/src/main/java/com/junkfood/seal/util/FileUtil.kt:172 | if (it.delete()) count++ |

### Uncaught crash capture and reporting

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | User, Android phone, Application bootstrap, Crash report screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Application bootstrap | Default uncaught exception handler or init catch block |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Crash report screen | Formatted version report and stack trace displayed |
| state change | Android phone | Crash report copied to clipboard and app tasks closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Android phone | Application bootstrap | uncaught JVM exception or native init failure | attiva | app/src/main/java/com/junkfood/seal/App.kt:111 | Thread.setDefaultUncaughtExceptionHandler { _, e -> startCrashReportActivity(e) } |
| 2 | Application bootstrap | Crash report screen | version report and stack trace passed in error_report intent extra | chiama | app/src/main/java/com/junkfood/seal/App.kt:117 | Intent(this, CrashReportActivity::class.java) |
| 3 | User | Crash report screen | tap Copy and Exit button | attiva | app/src/main/java/com/junkfood/seal/CrashReportActivity.kt:46 | CrashReportPage(errorMessage = errorMessage) |
| 4 | Crash report screen | Android phone | stack trace copied to system clipboard before finishAffinity | scrive | app/src/main/java/com/junkfood/seal/CrashReportActivity.kt:47 | clipboardManager.setText(AnnotatedString(errorMessage)) |

### Dynamic Material You Monet theming

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale, tecnico |
| nodes | User, Appearance and interaction settings, Monet color library, App preference, Main navigation shell |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Appearance and interaction settings | Color swatch, dynamic color switch, and dark theme controls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | App preference | Theme seed color, palette style, and dark mode saved in MMKV |
| shown value | Main navigation shell | App UI recomposed with generated Material 3 color scheme |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Appearance and interaction settings | selection of seed color, palette style, dynamic color, or dark theme | attiva | app/src/main/java/com/junkfood/seal/ui/page/settings/appearance/AppearancePreferences.kt:202 | onClick = { PreferenceUtil.switchDynamicColor() } |
| 2 | Appearance and interaction settings | Monet color library | HCT tonal palette preview computation | chiama | app/src/main/java/com/junkfood/seal/ui/page/settings/appearance/AppearancePreferences.kt:88 | Hct.from(it, 40.0, 40.0) |
| 3 | Appearance and interaction settings | App preference | persisted seed color ARGB, palette style index, and dark mode setting | scrive | app/src/main/java/com/junkfood/seal/ui/page/settings/appearance/AppearancePreferences.kt:249 | PreferenceUtil.modifyThemeSeedColor(color.toArgb(), index) |
| 4 | App preference | Main navigation shell | reactive dark theme, high-contrast, and seed color settings | legge | app/src/main/java/com/junkfood/seal/MainActivity.kt:42 | darkTheme = LocalDarkTheme.current.isDarkTheme() |
| 5 | Main navigation shell | Monet color library | dynamicColorScheme generation for Material 3 theme | chiama | app/src/main/java/com/junkfood/seal/ui/theme/Theme.kt:61 | dynamicColorScheme(!darkTheme) |

### Pull-request CI build and manual signed release APK workflow

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Build and release toolchain, Android application, Monet color library, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | PR targeting main (android_ci.yml) or manual workflow_dispatch (android.yml) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | CI build status reported and signed-apks artifact uploaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | pull request to main or manual workflow_dispatch trigger | attiva | .github/workflows/android_ci.yml:4 | pull_request: |
| 2 | Github Actions | Build and release toolchain | ./gradlew buildGenericRelease (PR CI) or gradle assembleRelease (manual release) | chiama | .github/workflows/android_ci.yml:29 | ./gradlew buildGenericRelease |
| 3 | Build and release toolchain | Android application | compile :app APK variants with currentVersion from buildSrc | chiama | app/build.gradle.kts:25 | val baseVersionName = currentVersion.name |
| 4 | Build and release toolchain | Monet color library | compile :color Android library dependency | chiama | app/build.gradle.kts:162 | implementation(project(":color")) |
| 5 | Github Actions | GitHub | signed release APK artifact upload | scrive | .github/workflows/android.yml:39 | uses: actions/upload-artifact@v4 |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | yes |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| gradle-project | . | build.gradle.kts |
| gradle-project | app | app/build.gradle.kts |
| gradle-project | color | color/build.gradle.kts |
| gradle-project | buildSrc | buildSrc/build.gradle.kts |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies |
| --- | --- | --- | --- | --- | --- | --- | --- |
| : | . | gradle | build.gradle.kts |  | kotlin, yaml, toml, shell, batchfile, properties | `[{"tool": "gradle", "version": "8.10.2", "declared_in": "gradle/wrapper/gradle-wrapper.properties:4"}, {"tool": "java", "version": "21", "declared_in": ".github/workflows/android_ci.yml:18"}, {"tool": "java", "version": "21", "declared_in": ".github/workflows/android.yml:17"}]` | gradle, kotlin, android-gradle-plugin, ksp, compose-compiler, room, ktfmt, github-actions |
| :app | app | gradle | app/build.gradle.kts |  | kotlin, xml, json, proguard | `[{"tool": "java", "version": "21", "declared_in": "app/build.gradle.kts:159"}, {"tool": "android-sdk", "version": "35", "declared_in": "app/build.gradle.kts:29"}, {"tool": "kotlin", "version": "2.0.20", "declared_in": "gradle/libs.versions.toml:23"}]` | kotlin, android, jetpack-compose, material3, androidx-navigation-compose, androidx-room, ksp, koin, kotlinx-serialization, kotlinx-coroutines, okhttp, coil, accompanist, mmkv, youtubedl-android, ffmpeg, aria2c, junit4, espresso, ktfmt |
| :color | color | gradle | color/build.gradle.kts |  | kotlin, proguard | `[{"tool": "java", "version": "21", "declared_in": "color/build.gradle.kts:12"}, {"tool": "java", "version": "1.8", "declared_in": "color/build.gradle.kts:8"}, {"tool": "android-sdk", "version": "34", "declared_in": "color/build.gradle.kts:15"}]` | kotlin, android, jetpack-compose, material3, monet, material-color-utilities |
| :buildSrc | buildSrc | gradle | buildSrc/build.gradle.kts |  | kotlin | `[{"tool": "java", "version": "21", "declared_in": "buildSrc/build.gradle.kts:13"}]` | kotlin, gradle-kotlin-dsl |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| gradle-workspace-member | : | :app | settings.gradle.kts:20 |
| gradle-workspace-member | : | :color | settings.gradle.kts:21 |
| gradle-project-dependency | :app | :color | app/build.gradle.kts:162 |
| gradle-buildsrc-convention | :app | :buildSrc | app/build.gradle.kts:25 |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | app/src/main/java/com/junkfood/seal/database/AppDatabase.kt:11, app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:380 | sqlite | app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil, app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt::getCookieListFromDatabase |
|  | servizio o API | app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt:49, app/src/main/java/com/junkfood/seal/util/SponsorUtil.kt:31 | github | app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt::UpdateUtil, app/src/main/java/com/junkfood/seal/util/SponsorUtil.kt::SponsorUtil, app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt::AboutPage, app/src/main/java/com/junkfood/seal/ui/page/settings/troubleshooting/TroubleshootingPage.kt::TroubleShootingPage |
|  | servizio o API | .github/workflows/android_ci.yml:1, .github/workflows/android.yml:1, .github/workflows/sponsor.yml:1, .github/workflows/close-stale-issues.yml:1, .github/workflows/Issue-Handler.yaml:1 | github.actions | .github/workflows/android_ci.yml, .github/workflows/android.yml, .github/workflows/sponsor.yml |
|  | servizio o API | app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt:62 | telegram | app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt::AboutPage |
|  | servizio o API | app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt:63 | matrix | app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt::AboutPage |
| Media hosting platforms | servizio o API | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:135, app/src/main/java/com/junkfood/seal/ui/page/settings/network/WebViewPage.kt:88 |  | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt::DownloadUtil, app/src/main/java/com/junkfood/seal/ui/page/settings/network/WebViewPage.kt::WebViewPage |
| SponsorBlock API | servizio o API | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:752 |  | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt::downloadVideo |
| Weblate | servizio o API | app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt:59 |  | app/src/main/java/com/junkfood/seal/ui/page/settings/appearance/LanguagesPage.kt:174 |

## 9. Entry points

### main

| kind | module | symbol | at |
| --- | --- | --- | --- |
| android-application | :app | app/src/main/java/com/junkfood/seal/App.kt::App | app/src/main/AndroidManifest.xml:32 |
| android-activity | :app | app/src/main/java/com/junkfood/seal/MainActivity.kt::MainActivity | app/src/main/AndroidManifest.xml:81 |
| android-activity | :app | app/src/main/java/com/junkfood/seal/QuickDownloadActivity.kt::QuickDownloadActivity | app/src/main/AndroidManifest.xml:48 |
| android-activity | :app | app/src/main/java/com/junkfood/seal/CrashReportActivity.kt::CrashReportActivity | app/src/main/AndroidManifest.xml:43 |
| android-service | :app | app/src/main/java/com/junkfood/seal/DownloadService.kt::DownloadService | app/src/main/AndroidManifest.xml:75 |
| android-receiver | :app | app/src/main/java/com/junkfood/seal/NotificationActionReceiver.kt::NotificationActionReceiver | app/src/main/AndroidManifest.xml:131 |
| android-provider | :app |  | app/src/main/AndroidManifest.xml:121 |

### page

| module | route | symbol | at |
| --- | --- | --- | --- |
| :app | home | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/DownloadPageV2.kt::DownloadPageV2 | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:146 |
| :app | download_history | app/src/main/java/com/junkfood/seal/ui/page/videolist/VideoListPage.kt::VideoListPage | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:155 |
| :app | task_list | app/src/main/java/com/junkfood/seal/ui/page/command/TaskListPage.kt::TaskListPage | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:156 |
| :app | task_log/{task_hashcode} | app/src/main/java/com/junkfood/seal/ui/page/command/TaskLogPage.kt::TaskLogPage | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:162 |
| :app | settings_page | app/src/main/java/com/junkfood/seal/ui/page/settings/SettingsPage.kt::SettingsPage | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:196 |
| :app | download_directory | app/src/main/java/com/junkfood/seal/ui/page/settings/directory/DownloadDirectoryPreferences.kt::DownloadDirectoryPreferences | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:193 |
| :app | general_download_preferences | app/src/main/java/com/junkfood/seal/ui/page/settings/general/GeneralDownloadPreferences.kt::GeneralDownloadPreferences | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:199 |
| :app | download_format | app/src/main/java/com/junkfood/seal/ui/page/settings/format/DownloadFormatPreferences.kt::DownloadFormatPreferences | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:204 |
| :app | subtitle_preferences | app/src/main/java/com/junkfood/seal/ui/page/settings/format/SubtitlePreference.kt::SubtitlePreference | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:209 |
| :app | about | app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt::AboutPage | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:210 |
| :app | donate | app/src/main/java/com/junkfood/seal/ui/page/settings/about/SponsorPage.kt::SponsorsPage | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:218 |
| :app | credits | app/src/main/java/com/junkfood/seal/ui/page/settings/about/CreditsPage.kt::CreditsPage | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:219 |
| :app | auto_update | app/src/main/java/com/junkfood/seal/ui/page/settings/about/UpdatePage.kt::UpdatePage | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:220 |
| :app | appearance | app/src/main/java/com/junkfood/seal/ui/page/settings/appearance/AppearancePreferences.kt::AppearancePreferences | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:221 |
| :app | interaction | app/src/main/java/com/junkfood/seal/ui/page/settings/interaction/InteractionPreferencePage.kt::InteractionPreferencePage | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:224 |
| :app | languages | app/src/main/java/com/junkfood/seal/ui/page/settings/appearance/LanguagesPage.kt::LanguagePage | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:225 |
| :app | template | app/src/main/java/com/junkfood/seal/ui/page/settings/command/TemplateListPage.kt::TemplateListPage | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:229 |
| :app | template_edit/{template_id} | app/src/main/java/com/junkfood/seal/ui/page/settings/command/TemplateEditPage.kt::TemplateEditPage | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:234 |
| :app | dark_theme | app/src/main/java/com/junkfood/seal/ui/page/settings/appearance/DarkThemePreferences.kt::DarkThemePreferences | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:240 |
| :app | network_preferences | app/src/main/java/com/junkfood/seal/ui/page/settings/network/NetworkPreferences.kt::NetworkPreferences | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:241 |
| :app | cookie_profile | app/src/main/java/com/junkfood/seal/ui/page/settings/network/CookieProfilesPage.kt::CookieProfilePage | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:248 |
| :app | cookie_webview | app/src/main/java/com/junkfood/seal/ui/page/settings/network/WebViewPage.kt::WebViewPage | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:256 |
| :app | troubleshooting | app/src/main/java/com/junkfood/seal/ui/page/settings/troubleshooting/TroubleshootingPage.kt::TroubleShootingPage | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:262 |
| :app | modal:format_selection | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/FormatPage.kt::FormatPage | app/src/main/java/com/junkfood/seal/QuickDownloadActivity.kt:146 |
| :app | modal:playlist_selection | app/src/main/java/com/junkfood/seal/ui/page/downloadv2/configure/PlaylistSelectionPage.kt::PlaylistSelectionPage | app/src/main/java/com/junkfood/seal/QuickDownloadActivity.kt:156 |

### event

| name | module | handler | at |
| --- | --- | --- | --- |
| ACTION_SEND / ACTION_VIEW (QuickDownloadActivity) | :app | app/src/main/java/com/junkfood/seal/QuickDownloadActivity.kt::QuickDownloadActivity.onCreate | app/src/main/AndroidManifest.xml:55 |
| ACTION_SEND / ACTION_VIEW (MainActivity) | :app | app/src/main/java/com/junkfood/seal/MainActivity.kt::MainActivity.onNewIntent | app/src/main/AndroidManifest.xml:93 |
| NotificationActionReceiver broadcast | :app | app/src/main/java/com/junkfood/seal/NotificationActionReceiver.kt::NotificationActionReceiver.onReceive | app/src/main/java/com/junkfood/seal/NotificationActionReceiver.kt:33 |
| UncaughtExceptionHandler | :app | app/src/main/java/com/junkfood/seal/App.kt::App.startCrashReportActivity | app/src/main/java/com/junkfood/seal/App.kt:111 |
| AppUpdater startup check | :app | app/src/main/java/com/junkfood/seal/ui/page/AppUpdater.kt::AppUpdater | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:181 |
| YtdlpUpdater periodic check | :app | app/src/main/java/com/junkfood/seal/ui/page/YtdlpUpdater.kt::YtdlpUpdater | app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt:182 |

### scheduled

| name | module | schedule | at |
| --- | --- | --- | --- |
| Generate Sponsors README | : | 30 15 25 * * | .github/workflows/sponsor.yml:5 |
| Close stale issues and PRs | : | 0 0 1 * * | .github/workflows/close-stale-issues.yml:4 |

### test

| module | runner | scope | symbol | at |
| --- | --- | --- | --- | --- |
| :app | junit4 | unit | app/src/test/java/com/junkfood/seal/ExampleUnitTest.kt::ExampleUnitTest | app/src/test/java/com/junkfood/seal/ExampleUnitTest.kt:12 |
| :app | androidx-test | ui | app/src/androidTest/java/com/junkfood/seal/ExampleInstrumentedTest.kt::ExampleInstrumentedTest | app/src/androidTest/java/com/junkfood/seal/ExampleInstrumentedTest.kt:15 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| github | OkHttp GET https://api.github.com/repos/JunkFood02/Seal/releases to check for newer Seal APK releases | app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt:78 |
| github | OkHttp download of ABI-matched Seal release APK from GitHub Releases browser_download_url | app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt:172 |
| github | YoutubeDL.updateYoutubeDL downloading latest stable or nightly yt-dlp binary from GitHub Releases | app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt:65 |
| github | OkHttp POST https://api.github.com/graphql querying maintainer sponsorships | app/src/main/java/com/junkfood/seal/util/SponsorUtil.kt:47 |
| Media hosting platforms | yt-dlp --flat-playlist --dump-single-json metadata extraction | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:120 |
| Media hosting platforms | yt-dlp single video metadata and stream format inspection | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:135 |
| Media hosting platforms | yt-dlp and optional aria2c media, subtitle, and thumbnail download | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:801 |
| Media hosting platforms | yt-dlp custom command template execution (DownloaderV2) | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:912 |
| Media hosting platforms | yt-dlp custom command template execution (legacy background runner) | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:954 |
| SponsorBlock API | yt-dlp --sponsorblock-remove API lookup for sponsor segments | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:752 |
| Media hosting platforms | Embedded WebView navigation for third-party site login to capture session cookies | app/src/main/java/com/junkfood/seal/ui/page/settings/network/WebViewPage.kt:88 |
| telegram | External URI open to https://t.me/seal_app | app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt:154 |
| matrix | External URI open to https://matrix.to/#/#seal-space:matrix.org | app/src/main/java/com/junkfood/seal/ui/page/settings/about/AboutPage.kt:163 |
| Weblate | External URI open to https://hosted.weblate.org/engage/seal/ | app/src/main/java/com/junkfood/seal/ui/page/settings/appearance/LanguagesPage.kt:174 |
| github | External URI open to https://github.com/sponsors/JunkFood02 | app/src/main/java/com/junkfood/seal/ui/page/settings/about/SponsorPage.kt:260 |
| github | External URI open to Seal and yt-dlp GitHub issue trackers | app/src/main/java/com/junkfood/seal/ui/page/settings/troubleshooting/TroubleshootingPage.kt:78 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| app_database/DownloadedVideoInfo | SQLite table (Room) | app/src/main/java/com/junkfood/seal/database/objects/DownloadedVideoInfo.kt:11, app/src/main/java/com/junkfood/seal/database/AppDatabase.kt:14 | entità | app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.insertInfo, app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.deleteInfoList, app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.deleteInfoById, app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.importBackup | app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.getDownloadHistoryFlow, app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.getInfoById, app/src/main/java/com/junkfood/seal/ui/page/videolist/VideoListViewModel.kt::VideoListViewModel |
| app_database/CommandTemplate | SQLite table (Room) | app/src/main/java/com/junkfood/seal/database/objects/CommandTemplate.kt:9, app/src/main/java/com/junkfood/seal/database/AppDatabase.kt:15 | entità | app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.insertTemplate, app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.updateTemplate, app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.deleteTemplateById, app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.deleteTemplates, app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.importBackup | app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.getTemplateFlow, app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.getTemplateList, app/src/main/java/com/junkfood/seal/database/backup/BackupUtil.kt::BackupUtil.exportTemplatesToJson |
| app_database/CookieProfile | SQLite table (Room) | app/src/main/java/com/junkfood/seal/database/objects/CookieProfile.kt:9, app/src/main/java/com/junkfood/seal/database/AppDatabase.kt:16 | entità | app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.insertCookieProfile, app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.updateCookieProfile, app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.deleteCookieProfile | app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.getCookiesFlow, app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.getCookieById, app/src/main/java/com/junkfood/seal/ui/page/settings/network/CookiesViewModel.kt::CookiesViewModel |
| app_database/OptionShortcut | SQLite table (Room) | app/src/main/java/com/junkfood/seal/database/objects/OptionShortcut.kt:9, app/src/main/java/com/junkfood/seal/database/AppDatabase.kt:17 | entità | app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.insertShortcut, app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.deleteShortcut, app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.importBackup | app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.getShortcuts, app/src/main/java/com/junkfood/seal/util/DatabaseUtil.kt::DatabaseUtil.getShortcutList, app/src/main/java/com/junkfood/seal/database/backup/BackupUtil.kt::BackupUtil.exportTemplatesToJson |
| mmkv/preferences | MMKV key-value store | app/src/main/java/com/junkfood/seal/App.kt:60, app/src/main/java/com/junkfood/seal/util/PreferenceUtil.kt:35 | entità | app/src/main/java/com/junkfood/seal/App.kt::App.updateDownloadDir, app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt::UpdateUtil.updateYtDlp, app/src/main/java/com/junkfood/seal/ui/page/settings/appearance/AppearancePreferences.kt::ColorButton, app/src/main/java/com/junkfood/seal/ui/page/settings/about/UpdatePage.kt::UpdatePage | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt::createFromPreferences, app/src/main/java/com/junkfood/seal/MainActivity.kt::MainActivity.onCreate, app/src/main/java/com/junkfood/seal/ui/page/YtdlpUpdater.kt::YtdlpUpdater |
| mmkv/task_list | MMKV JSON entry | app/src/main/java/com/junkfood/seal/util/PreferenceUtil.kt:185 | entità | app/src/main/java/com/junkfood/seal/download/DownloaderV2.kt::DownloaderV2Impl | app/src/main/java/com/junkfood/seal/download/DownloaderV2.kt::DownloaderV2Impl.enqueueFromBackup |
| mmkv/saved_links | MMKV string set | app/src/main/java/com/junkfood/seal/util/PreferenceUtil.kt:186 | entità | app/src/main/java/com/junkfood/seal/util/PreferenceUtil.kt::updateSavedLinks | app/src/main/java/com/junkfood/seal/util/PreferenceUtil.kt::getSavedLinks |
| webview_sqlite/cookies | Chromium WebView SQLite database | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt:381 | filesystem | app/src/main/java/com/junkfood/seal/ui/page/settings/network/WebViewPage.kt::WebViewPage, app/src/main/java/com/junkfood/seal/ui/page/AppEntry.kt::settingsGraph | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt::getCookieListFromDatabase |
| filesystem/downloads_seal | Android external downloads folder | app/src/main/java/com/junkfood/seal/util/FileUtil.kt:197, app/src/main/java/com/junkfood/seal/util/FileUtil.kt:201 | filesystem | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt::downloadVideo, app/src/main/java/com/junkfood/seal/util/FileUtil.kt::deleteFile | app/src/main/java/com/junkfood/seal/util/FileUtil.kt::scanFileToMediaLibraryPostDownload, app/src/main/java/com/junkfood/seal/util/FileUtil.kt::openFile |
| filesystem/sdcard_saf | Android SAF DocumentTree | app/src/main/java/com/junkfood/seal/util/FileUtil.kt:130 | filesystem | app/src/main/java/com/junkfood/seal/util/FileUtil.kt::moveFilesToSdcard, app/src/main/java/com/junkfood/seal/util/FileUtil.kt::deleteFile | app/src/main/java/com/junkfood/seal/util/FileUtil.kt::openFile |
| filesystem/cache_cookies_txt | Netscape cookie file in cacheDir | app/src/main/java/com/junkfood/seal/util/FileUtil.kt:182 | filesystem | app/src/main/java/com/junkfood/seal/App.kt::App.onCreate, app/src/main/java/com/junkfood/seal/ui/page/settings/network/CookieProfilesPage.kt::CookieProfilePage | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt::enableCookies |
| filesystem/cache_config_txt | Temporary yt-dlp config file in cacheDir | app/src/main/java/com/junkfood/seal/util/FileUtil.kt:180 | filesystem | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt::executeCustomCommandTask, app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt::executeCommandInBackground, app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt::addOptionsForAudioDownloads | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt::executeCustomCommandTask, app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt::executeCommandInBackground |
| filesystem/archive_txt | yt-dlp download archive file | app/src/main/java/com/junkfood/seal/util/FileUtil.kt:193 | filesystem | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt::useDownloadArchive | app/src/main/java/com/junkfood/seal/util/DownloadUtil.kt::downloadVideo |
| filesystem/latest_apk | Cached release APK in external files dir | app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt:105 | filesystem | app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt::downloadApk, app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt::deleteOutdatedApk | app/src/main/java/com/junkfood/seal/util/UpdateUtil.kt::installLatestApk |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| gradle.properties:24 | ABI_FILTERS | app/build.gradle.kts:21 |
| app/build.gradle.kts:19 | noSplits | app/build.gradle.kts:19 |
| app/build.gradle.kts:17 | keystore.properties (keyAlias, keyPassword, storeFile, storePassword) | app/build.gradle.kts:36, app/build.gradle.kts:37, app/build.gradle.kts:38, app/build.gradle.kts:39 |
| .github/workflows/android.yml:33 | SIGNING_KEY | .github/workflows/android.yml:33 |
| .github/workflows/android.yml:34 | ALIAS | .github/workflows/android.yml:34 |
| .github/workflows/android.yml:35 | KEY_STORE_PASSWORD | .github/workflows/android.yml:35 |
| .github/workflows/android.yml:36 | KEY_PASSWORD | .github/workflows/android.yml:36 |
| .github/workflows/sponsor.yml:18, .github/workflows/sponsor.yml:26 | PAT | .github/workflows/sponsor.yml:18, .github/workflows/sponsor.yml:26 |
| .github/workflows/Issue-Handler.yaml:32 | GITHUB_TOKEN | .github/workflows/Issue-Handler.yaml:32 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | targets | needs | in_daodan | before | note | runner | scope | evidence | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | : |  | . | chmod, +x, gradlew | ci | dichiarato | .github/workflows/android_ci.yml:27 | chmod +x gradlew | Makes the Gradle wrapper script executable before invoking Gradle tasks in CI. | :, :app, :color, :buildSrc | `{"files": [{"name": "gradlew", "at": "gradlew"}]}` | not measured |  |  |  |  |  |  |
| builds | : |  | . | ./gradlew, buildGenericRelease | ci | dichiarato | .github/workflows/android_ci.yml:29 | ./gradlew buildGenericRelease | Builds and checks the genericRelease variant (including :app, :color, and :buildSrc) in pull-request CI. |  | `{"files": [{"name": "gradlew", "at": "gradlew"}], "tools": [{"name": "java", "at": ".github/workflows/android_ci.yml:18"}, {"name": "android-sdk", "at": ".github/workflows/android_ci.yml:23"}, {"name": "gradle", "at": ".github/workflows/android_ci.yml:25"}]}` | not measured | `[{"root": ".", "argv": ["chmod", "+x", "gradlew"], "declared_in": ".github/workflows/android_ci.yml:27"}]` |  |  |  |  |  |
| builds | : |  | . | gradle, assembleRelease | ci | dichiarato | .github/workflows/android.yml:26 | gradle assembleRelease | Assembles release APKs for all product flavors (generic, githubPreview, fdroid) in the manual release workflow before APK signing. |  | `{"tools": [{"name": "java", "at": ".github/workflows/android.yml:17"}, {"name": "android-sdk", "at": ".github/workflows/android.yml:22"}, {"name": "gradle", "at": ".github/workflows/android.yml:24"}]}` | not measured |  | The subsequent CI step signs app/build/outputs/apk/release using ilharp/sign-android-release@nightly with GitHub secrets SIGNING_KEY, ALIAS, KEY_STORE_PASSWORD, and KEY_PASSWORD. |  |  |  |  |
| builds | :app |  | . | ./gradlew, :app:assembleGenericDebug | convention | dichiarato | app/build.gradle.kts:8 | alias(libs.plugins.android.application) | Builds the default genericDebug Android APK for the :app module via the Android Gradle Plugin convention task. |  | `{"env": [{"name": "ABI_FILTERS", "at": "app/build.gradle.kts:21"}], "files": [{"name": "gradlew", "at": "gradlew"}], "tools": [{"name": "java", "at": "app/build.gradle.kts:159"}, {"name": "android-sdk", "at": "app/build.gradle.kts:29"}, {"name": "gradle", "at": "gradle/wrapper/gradle-wrapper.properties:4"}]}` | not measured |  | Product flavors in publishChannel dimension are generic (default), githubPreview, and fdroid; pass -PnoSplits to disable per-ABI APK splitting. |  |  |  |  |
| builds | :color |  | . | ./gradlew, :color:assembleRelease | convention | dichiarato | color/build.gradle.kts:2 | alias(libs.plugins.android.library) | Builds the :color Android library AAR module via the Android Gradle Plugin convention task. |  | `{"files": [{"name": "gradlew", "at": "gradlew"}], "tools": [{"name": "java", "at": "color/build.gradle.kts:12"}, {"name": "android-sdk", "at": "color/build.gradle.kts:15"}, {"name": "gradle", "at": "gradle/wrapper/gradle-wrapper.properties:4"}]}` | not measured |  |  |  |  |  |  |
| builds | :buildSrc |  | buildSrc | ../gradlew, build | convention | dichiarato | buildSrc/build.gradle.kts:1 | plugins { `kotlin-dsl` } | Compiles the Gradle kotlin-dsl buildSrc convention project (Version.kt). |  | `{"files": [{"name": "gradlew", "at": "gradlew"}], "tools": [{"name": "java", "at": "buildSrc/build.gradle.kts:13"}, {"name": "gradle", "at": "gradle/wrapper/gradle-wrapper.properties:4"}]}` | not measured |  |  |  |  |  |  |
| tests | :app |  | . | ./gradlew, :app:testGenericDebugUnitTest | convention | dichiarato | app/build.gradle.kts:189 | testImplementation(libs.junit4) | Runs local JVM JUnit4 unit tests for the :app genericDebug variant. |  | `{"files": [{"name": "gradlew", "at": "gradlew"}], "tools": [{"name": "java", "at": "app/build.gradle.kts:159"}, {"name": "android-sdk", "at": "app/build.gradle.kts:29"}, {"name": "gradle", "at": "gradle/wrapper/gradle-wrapper.properties:4"}]}` | not measured |  |  | junit4 | unit | app/src/test/java/com/junkfood/seal/ExampleUnitTest.kt:12 |  |
| tests | :app | Android application | . | ./gradlew, :app:connectedGenericDebugAndroidTest | convention | dichiarato | app/build.gradle.kts:54 | testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner" | Runs AndroidJUnit4 instrumented tests on a connected Android device or emulator. |  | `{"files": [{"name": "gradlew", "at": "gradlew"}], "tools": [{"name": "java", "at": "app/build.gradle.kts:159"}, {"name": "android-sdk", "at": "app/build.gradle.kts:29"}, {"name": "gradle", "at": "gradle/wrapper/gradle-wrapper.properties:4"}]}` | not measured |  | ExampleInstrumentedTest.kt:20 asserts packageName == "com.junkfood.Seal", whereas app/build.gradle.kts sets applicationId = "com.junkfood.seal" plus ".debug" for debug builds. | androidx-test | ui | app/src/androidTest/java/com/junkfood/seal/ExampleInstrumentedTest.kt:15 | android |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | port | before | needs | rests_on | in_daodan | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | :app | Android application | . | adb, shell, am, start, -n, com.junkfood.seal.debug/com.junkfood.seal.MainActivity | proposal | proposto | Installs the Seal genericDebug APK onto an Android device or emulator and launches MainActivity. | No start command is declared in the repository; installing the default genericDebug APK via Gradle and starting MainActivity via adb is the standard Android launch sequence. | android |  | `[{"root": ".", "argv": ["./gradlew", ":app:installGenericDebug"], "declared_in": "app/build.gradle.kts:8"}]` | `{"tools": [{"name": "java", "at": "app/build.gradle.kts:159"}, {"name": "android-sdk", "at": "app/build.gradle.kts:29"}, {"name": "adb", "at": "app/src/main/AndroidManifest.xml:81"}]}` | app/build.gradle.kts:47, app/build.gradle.kts:111, app/build.gradle.kts:120, app/src/main/AndroidManifest.xml:81 | not measured |  |
| starts |  | Android application | . | adb, shell, am, start, -n, com.junkfood.seal.debug/com.junkfood.seal.MainActivity | proposal | proposto | Starts the entire Seal Android application on a connected Android device or emulator. | Seal is a standalone Android app with no backend services; building and installing :app (which compiles :color and :buildSrc) and launching MainActivity runs the complete system. | android |  | `[{"root": ".", "argv": ["./gradlew", ":app:installGenericDebug"], "declared_in": "app/build.gradle.kts:8"}]` | `{"tools": [{"name": "java", "at": "app/build.gradle.kts:159"}, {"name": "android-sdk", "at": "app/build.gradle.kts:29"}, {"name": "adb", "at": "app/src/main/AndroidManifest.xml:81"}]}` | settings.gradle.kts:20, app/build.gradle.kts:47, app/build.gradle.kts:111, app/src/main/AndroidManifest.xml:81 | not measured | yes |
| debug | :app | Android application | . | adb, shell, am, start, -D, -n, com.junkfood.seal.debug/com.junkfood.seal.MainActivity | proposal | proposto | Launches Seal genericDebug waiting for a JDWP debugger attachment on an Android device or emulator. | No debug command or launch file is declared; launching the debuggable genericDebug APK with adb am start -D pauses startup for a JDWP/Android Studio debugger attachment. | android |  | `[{"root": ".", "argv": ["./gradlew", ":app:installGenericDebug"], "declared_in": "app/build.gradle.kts:8"}]` | `{"tools": [{"name": "java", "at": "app/build.gradle.kts:159"}, {"name": "android-sdk", "at": "app/build.gradle.kts:29"}, {"name": "adb", "at": "app/src/main/AndroidManifest.xml:81"}]}` | app/build.gradle.kts:47, app/build.gradle.kts:111, app/src/main/AndroidManifest.xml:81 | not measured |  |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ABI_FILTERS | Gradle property listing semicolon-separated Android ABIs (default arm64-v8a) used for NDK abiFilters when -PnoSplits is set. | no | :app | builds | app/build.gradle.kts:21 | no | gradle.properties:24 | `[{"where": "script", "at": "gradle.properties:24", "how": "literal"}]` |  |
| noSplits | Optional Gradle project property (-PnoSplits) disabling per-ABI APK splits. | no | :app | builds | app/build.gradle.kts:19 | no |  |  | single-APK build without per-ABI splits |
| SIGNING_KEY | Base64-encoded Android release signing keystore passed to ilharp/sign-android-release in the manual release workflow. | yes | : | release | .github/workflows/android.yml:33 | yes |  | `[{"where": "ci", "at": ".github/workflows/android.yml:33", "how": "secret"}]` |  |
| ALIAS | Key alias inside the Android release signing keystore used by the manual release APK workflow. | yes | : | release | .github/workflows/android.yml:34 | yes |  | `[{"where": "ci", "at": ".github/workflows/android.yml:34", "how": "secret"}]` |  |
| KEY_STORE_PASSWORD | Password protecting the Android release signing keystore in the manual release APK workflow. | yes | : | release | .github/workflows/android.yml:35 | yes |  | `[{"where": "ci", "at": ".github/workflows/android.yml:35", "how": "secret"}]` |  |
| KEY_PASSWORD | Private key password inside the Android release signing keystore in the manual release APK workflow. | yes | : | release | .github/workflows/android.yml:36 | yes |  | `[{"where": "ci", "at": ".github/workflows/android.yml:36", "how": "secret"}]` |  |
| PAT | GitHub personal access token used by the scheduled sponsor.yml workflow to query GitHub Sponsors and push README updates. | yes | : | release | .github/workflows/sponsor.yml:18, .github/workflows/sponsor.yml:26 | yes |  | `[{"where": "ci", "at": ".github/workflows/sponsor.yml:18", "how": "secret"}, {"where": "ci", "at": ".github/workflows/sponsor.yml:26", "how": "secret"}]` |  |
| GITHUB_TOKEN | GitHub Actions token used by Issue-Handler.yaml to comment on and triage opened repository issues. | yes | : | release | .github/workflows/Issue-Handler.yaml:32 | yes |  | `[{"where": "ci", "at": ".github/workflows/Issue-Handler.yaml:32", "how": "secret"}]` |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level documentation, store metadata, and IDE folders (README.md, CHANGELOG.md, CONTRIBUTING.md, CODE_OF_CONDUCT.md, LICENSE, translations/, fastlane/, .idea/, .github/ISSUE_TEMPLATE/, .github/FUNDING.yml) are not runtime node members | Documentation, translated READMEs, F-Droid/Play fastlane store listings and screenshots, and Android Studio IDE settings do not execute at runtime. |
| Embedded Python/yt-dlp, FFmpeg, and aria2c native binaries inside youtubedl-android are external prebuilt Maven dependencies | Seal delegates actual media extraction, transcoding, and multi-connection HTTP downloads to io.github.junkfood02.youtubedl-android artifacts whose internals live outside this repository. |
| app/src/main/java/com/junkfood/seal/ui/page/download/ (Legacy download screen) is unreferenced by AppEntry.kt | AppEntry.kt binds Route.HOME exclusively to DownloadPageV2, leaving DownloadPage.kt unreachable at runtime even though HomePageViewModel remains registered in App.kt Koin module. |

### Of the graph

| what | class |
| --- | --- |
| routes is empty because Seal is a native Android client application with no HTTP server endpoints; in-app navigation uses Jetpack Compose Navigation routes (listed under entry_points.page) and Android intents (listed under entry_points.event). | client_only_app |
| Over 60 individual MMKV preference keys declared in PreferenceUtil.kt are grouped under the single store entry mmkv/preferences rather than enumerated individually. | large_surface_not_enumerated |
| Internal HTTP calls performed by embedded Python/yt-dlp, FFmpeg, and aria2c inside io.github.junkfood02.youtubedl-android live in external prebuilt Maven dependencies outside this checkout. | external_binary_internals |
| Legacy DownloadPage (app/src/main/java/com/junkfood/seal/ui/page/download/DownloadPage.kt) is not registered in AppEntry.kt NavHost and is therefore omitted from active entry_points.page. | unreachable_code |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| :app | Seal has no built-in user authentication or login flow | The app runs locally on an Android device without Seal accounts; Cookie sign-in WebView only opens third-party media sites so users can optionally capture external session cookies for yt-dlp. | no_login |
| :app | Obfuscated GitHub bearer token embedded in app/src/main/java/com/junkfood/seal/util/SponsorUtil.kt:14-21 and sent as Authorization header at line 33 | SponsorUtil decodes three Base64 string constants into a GitHub token to query https://api.github.com/graphql instead of reading a secret from configuration; value is omitted. | secret_in_source |
| : | Root Gradle project (:) declares no test sources or test runner of its own | Only :app contains test sources under app/src/test and app/src/androidTest. | no_tests |
| :color | Library module :color has no unit or instrumented tests | color/src contains only main sources and no test or androidTest source sets. | no_tests |
| :buildSrc | Build-logic module :buildSrc has no test sources | buildSrc/src contains only main/kotlin/Version.kt. | no_tests |
| : | Root Gradle project (:) is a multi-module build aggregator, not a runnable process | build.gradle.kts declares only plugin aliases and a clean task. | not_started |
| :color | Module :color is an Android library consumed by :app, not a standalone executable | color/build.gradle.kts applies com.android.library with no launcher activity. | not_started |
| :buildSrc | Module :buildSrc is a Gradle build-time kotlin-dsl module, not a runtime service | buildSrc/build.gradle.kts provides Version.kt only during Gradle configuration. | not_started |
| : | No debug command for root Gradle aggregator (:) | The root module does not run as a standalone process. | no_debug |
| :color | No standalone debug command for :color library module | It is compiled into :app and debugged through the :app Android process. | no_debug |
| :buildSrc | No debug command declared for :buildSrc | buildSrc executes only during Gradle build configuration. | no_debug |
| : | Root build declares clean task (build.gradle.kts:18) and non-build maintenance workflows (sponsor.yml, close-stale-issues.yml, Issue-Handler.yaml) | Cleanup, README sponsor syncing, and issue triage are outside the five command kinds. | other_kind |
| :app | Module :app applies com.ncorti.ktfmt.gradle formatting plugin (app/build.gradle.kts:14,157) and CI runs APK release signing (android.yml:30) | Code formatting and release signing are outside the five command kinds. | other_kind |
| :app | Local release signing configuration reads optional root keystore.properties (app/build.gradle.kts:17,31-39) | keystore.properties is gitignored and absent from the checkout; when absent, debug and release builds skip the githubPublish signingConfig. | not_established |
