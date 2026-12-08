# NetNewsWire (`netnewswire`)

Written by `python tests/references/case_pages.py` from the references in `examples/netnewswire/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/Ranchero-Software/NetNewsWire |
| commit | 43964754dcabd6b5eeaae9ea68ab20bd6bb2c8ce |
| licence | MIT (Themes/NewsFax.nnwtheme bundles the ModeSeven font under Freeware terms per Themes/NewsFax.nnwtheme/License.md) |
| why | Native Swift 6.2 macOS and iOS RSS/Atom/JSON Feed reader combining 8 Xcode targets (two apps, Safari/Share/Widget extensions, two XCTest bundles) with 17 local Swift packages, SQLite/FMDB persistence, CloudKit and multi-service sync (Feedbin, Feedly OAuth, Miniflux, NewsBlur, FreshRSS, Inoreader, BazQux, The Old Reader), Sparkle updates, AppleScript, App Intents, and GYB secret code generation. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 80 |
| flows | 22 |
| flow steps | 165 |
| modules | 25 |
| entry points | 40 |
| routes joined to callers | 6 |
| external calls | 20 |
| stores | 19 |
| declared commands | 31 |
| proposed commands | 3 |
| environment variables | 16 |
| of which secret | 9 |
| logins | 8 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NetNewsWire | altro |  |  |  | Open-source native Swift RSS, Atom, and JSON Feed reader for macOS and iOS with local storage, iCloud CloudKit sync, multi-service RSS sync, Safari/Share/Widget extensions, AppleScript, and App Intents. | Mac, iOS, Shared, Widget, Modules, Themes, Tests, AppleScript, Appcasts, NetNewsWire.xcodeproj, xcconfig, buildscripts, scripts, .github, setup.sh, NetNewsWire.xctestplan, NetNewsWire-CI.xctestplan, NetNewsWire-iOS.xctestplan | `[{"at": "Mac/AppDelegate.swift:26", "has": "let appName = \"NetNewsWire\""}, {"at": "NetNewsWire.xcodeproj/project.pbxproj:948", "has": "/* NetNewsWire */"}]` |  |  |  |  |  |
| macOS app | applicazione |  | NetNewsWire | macOS computer | AppKit and SwiftUI desktop application for macOS providing a three-pane RSS reader, preferences, OPML import/export, Sparkle updates, crash reporting, and AppleScript automation. | Mac, Shared, Themes | `[{"at": "Mac/AppDelegate.swift:31", "has": "final class AppDelegate: NSObject, NSApplicationDelegate"}, {"at": "NetNewsWire.xcodeproj/project.pbxproj:815", "has": "name = NetNewsWire;"}]` |  |  |  |  |  |
| iOS app | applicazione |  | NetNewsWire | iOS device | UIKit and SwiftUI iPhone and iPad RSS reader supporting background feed refresh, Siri App Intents, home screen quick actions, push-triggered CloudKit sync, and Home Screen widgets. | iOS, Shared, Themes | `[{"at": "iOS/AppDelegate.swift:24", "has": "final class AppDelegate: UIResponder, UIApplicationDelegate"}, {"at": "NetNewsWire.xcodeproj/project.pbxproj:770", "has": "name = \"NetNewsWire-iOS\";"}]` |  |  |  |  |  |
| Safari Subscribe to Feed extension | applicazione |  | NetNewsWire | macOS computer | macOS Safari app extension that adds a toolbar button to pass the active web page URL to NetNewsWire via the feed: URL scheme. | Mac/SafariExtension | `[{"at": "Mac/SafariExtension/SafariExtensionHandler.swift:17", "has": "final class SafariExtensionHandler: SFSafariExtensionHandler"}, {"at": "NetNewsWire.xcodeproj/project.pbxproj:744", "has": "name = \"Subscribe to Feed\";"}]` |  |  |  |  |  |
| macOS Share extension | applicazione |  | NetNewsWire | macOS computer | macOS system share sheet extension allowing users to queue a feed URL into any NetNewsWire account or folder through App Group shared files. | Mac/ShareExtension, Shared/ShareExtension | `[{"at": "Mac/ShareExtension/ShareViewController.swift:13", "has": "final class ShareViewController: NSViewController"}, {"at": "NetNewsWire.xcodeproj/project.pbxproj:680", "has": "name = \"NetNewsWire Share Extension\";"}]` |  |  |  |  |  |
| iOS Share extension | applicazione |  | NetNewsWire | iOS device | iOS share sheet extension allowing users to pick an account or folder and enqueue a web page URL for subscription in NetNewsWire. | iOS/ShareExtension, Shared/ShareExtension | `[{"at": "iOS/ShareExtension/ShareViewController.swift:16", "has": "final class ShareViewController: UINavigationController"}, {"at": "NetNewsWire.xcodeproj/project.pbxproj:703", "has": "name = \"NetNewsWire iOS Share Extension\";"}]` |  |  |  |  |  |
| iOS Widget extension | applicazione |  | NetNewsWire | iOS device | WidgetKit extension rendering Today, Unread, and Starred article widgets on iOS from App Group JSON snapshots and opening articles via nnw:// deep links. | Widget, Shared/Widget/WidgetData.swift, Shared/Widget/WidgetDataDecoder.swift, Shared/Widget/WidgetDeepLinks.swift | `[{"at": "Widget/WidgetBundle.swift:92", "has": "struct NetNewsWireWidgets: WidgetBundle"}, {"at": "NetNewsWire.xcodeproj/project.pbxproj:659", "has": "name = \"NetNewsWire iOS Widget Extension\";"}]` |  |  |  |  |  |
| Core sync and parsing engine | funzionalità |  | NetNewsWire |  | Suite of 17 local Swift packages implementing account management, sync service clients, RSS/Atom/JSON/OPML parsing, feed discovery, HTML metadata, image caching, and Keychain credentials. | Modules | `[{"at": "Modules/Account/Package.swift:5", "has": "name: \"Account\""}, {"at": "Modules/RSParser/Package.swift:5", "has": "name: \"RSParser\""}]` |  |  |  |  |  |
| Account articles database | database |  | NetNewsWire | SQLite | Per-account SQLite database (DB.sqlite3) storing downloaded articles, read/starred statuses, and an FTS4 full-text search index via FMDB. | Modules/ArticlesDatabase, Modules/Articles, Modules/RSDatabase | `[{"at": "Modules/Account/Sources/Account/Account.swift:327", "has": "DB.sqlite3"}, {"at": "Modules/ArticlesDatabase/Sources/ArticlesDatabase/ArticlesDatabase.swift:452", "has": "CREATE TABLE if not EXISTS articles"}]` |  |  |  |  |  |
| Sync status queue database | database |  | NetNewsWire | SQLite | Per-account SQLite queue database persisting pending read and starred status mutations until acknowledged by remote sync services. | Modules/SyncDatabase | `[{"at": "Modules/SyncDatabase/Sources/SyncDatabase/SyncDatabase.swift:90", "has": "CREATE TABLE if not EXISTS syncStatus"}]` |  |  |  |  |  |
| Account and feed settings database | database |  | NetNewsWire | SQLite | Per-account SQLite database (FeedSettings.db) and legacy AccountSettings.db storing per-feed URLs, HTTP conditional-GET headers, folder relationships, notification toggles, and reader-view flags. | Modules/Account/Sources/Account/FeedSettingsDatabase.swift, Modules/Account/Sources/Account/AccountSettingsDatabase.swift, Modules/Account/Sources/Account/FeedSettings.swift, Modules/Account/Sources/Account/AccountSettings.swift | `[{"at": "Modules/Account/Sources/Account/Account.swift:333", "has": "FeedSettings.db"}, {"at": "Modules/Account/Sources/Account/FeedSettingsDatabase.swift:275", "has": "CREATE TABLE IF NOT EXISTS feedSettings"}]` |  |  |  |  |  |
| HTML metadata cache database | database |  | NetNewsWire | SQLite | Shared SQLite database (HTMLMetadata.db) caching parsed page favicons, Apple touch icons, feed links, Open Graph images, and Twitter card images. | Modules/HTMLMetadata | `[{"at": "Modules/HTMLMetadata/Sources/HTMLMetadata/HTMLMetadataDatabase.swift:17", "has": "HTMLMetadata.db"}, {"at": "Modules/HTMLMetadata/Sources/HTMLMetadata/HTMLMetadataDatabase.swift:45", "has": "CREATE TABLE IF NOT EXISTS metadata"}]` |  |  |  |  |  |
| Image cache database | database |  | NetNewsWire | SQLite | Shared SQLite database (Images.db) tracking downloaded icon and thumbnail cache metadata, home-page icon mappings, conditional-GET validators, and negative failure caches. | Modules/Images/Sources/Images/ImageDatabase.swift, Modules/Images/Sources/Images/DownloadedImageTable.swift, Modules/Images/Sources/Images/DownloadFailureTable.swift, Modules/Images/Sources/Images/HomePageFaviconTable.swift, Modules/Images/Sources/Images/HomePageIconTable.swift | `[{"at": "Modules/Images/Sources/Images/ImageDatabase.swift:43", "has": "Images.db"}, {"at": "Modules/Images/Sources/Images/ImageDatabase.swift:40", "has": "CREATE TABLE IF NOT EXISTS downloadedImage"}]` |  |  |  |  |  |
| Error log database | database |  | NetNewsWire | SQLite | Shared SQLite database recording timestamped sync, network, and Keychain error entries for display in the Error Log window and view. | Modules/ErrorLog | `[{"at": "Modules/ErrorLog/Sources/ErrorLog/ErrorLogDatabase.swift:19", "has": "CREATE TABLE if not EXISTS errors"}]` |  |  |  |  |  |
| CI and build pipeline | funzionalità |  | NetNewsWire |  | GitHub Actions workflows, Xcode schemes and test plans, xcconfig layers, GYB secret code generator, SwiftLint checks, and local build/symbolication scripts. | .github, buildscripts, scripts, xcconfig, setup.sh, NetNewsWire.xcodeproj, NetNewsWire.xctestplan, NetNewsWire-CI.xctestplan, NetNewsWire-iOS.xctestplan, Tests | `[{"at": ".github/workflows/ci.yml:28", "has": "swiftlint lint --strict"}, {"at": "buildscripts/updateSecrets.sh:10", "has": "buildscripts/gyb"}]` |  |  |  |  |  |
| macOS main window | schermata |  | macOS app | macOS computer | Primary macOS three-pane window combining the feeds sidebar, article timeline with search field, WKWebView article reader, and theme/extractor toolbar controls. | Mac/MainWindow/MainWindowController.swift, Mac/MainWindow/Sidebar, Mac/MainWindow/Timeline, Mac/MainWindow/Detail, Mac/MainWindow/StatusBar | `[{"at": "Mac/MainWindow/MainWindowController.swift:486", "has": "func toggleArticleExtractor"}, {"at": "Mac/MainWindow/Timeline/TimelineViewController.swift:506", "has": "markArticles(Set([clickedArticle])"}]` |  |  |  |  |  |
| macOS Add Feed and Folder sheets | schermata |  | macOS app | macOS computer | Modal sheets on macOS for entering a feed or website URL, naming the subscription, choosing a target account or folder, and creating folders. | Mac/MainWindow/AddFeed, Mac/MainWindow/AddFolder | `[{"at": "Mac/MainWindow/AddFeed/AddFeedController.swift:51", "has": "func addFeedWindowController"}, {"at": "Mac/AppDelegate.swift:143", "has": "AddFeedController(hostWindow: window)"}]` |  |  |  |  |  |
| macOS OPML import and export sheets | schermata |  | macOS app | macOS computer | macOS dialogs and helpers for importing OPML subscription lists or legacy NetNewsWire 3 files and exporting account subscriptions as OPML. | Mac/MainWindow/OPML, Mac/MainWindow/NNW3, Shared/Exporters, Shared/Importers | `[{"at": "Mac/MainWindow/OPML/ImportOPMLWindowController.swift:86", "has": "func importOPML(account: Account)"}, {"at": "Mac/MainWindow/OPML/ExportOPMLWindowController.swift:104", "has": "OPMLExporter.OPMLString"}]` |  |  |  |  |  |
| macOS Preferences and Accounts windows | schermata |  | macOS app | macOS computer | macOS settings window for general, appearance, timeline, advanced preferences, and adding or configuring Local, iCloud, Feedbin, Feedly, Miniflux, NewsBlur, and Reader API accounts. | Mac/Preferences | `[{"at": "Mac/Preferences/Accounts/AccountsPreferencesViewController.swift:194", "has": "OAuthAccountAuthorizationOperation(accountType: .feedly)"}, {"at": "Mac/Preferences/Accounts/AccountsFeedbinWindowController.swift:95", "has": "Account.validateCredentials(type: .feedbin"}]` |  |  |  |  |  |
| macOS Inspector and diagnostic windows | schermata |  | macOS app | macOS computer | Secondary macOS utility windows displaying feed/folder inspectors, live activity, activity and error logs, account statistics, and CloudKit scan/cleanup tools. | Mac/Inspector, Mac/ActivityLog, Mac/ErrorLog, Mac/CurrentActivity, Mac/AccountStats, Mac/CloudKitStats, Mac/Dinosaurs, Mac/About | `[{"at": "Mac/AppDelegate.swift:222", "has": "InspectorWindowController.shouldOpenAtStartup"}, {"at": "Mac/AppDelegate.swift:834", "has": "func showCloudKitStats"}]` |  |  |  |  |  |
| macOS AppleScript interface | servizio o API |  | macOS app |  | AppleScript scripting dictionary (NetNewsWire.sdef), Apple Event URL handler (feed:, feeds:, x-netnewswire-feed:, netnewswire://theme/), and scriptable model bridges. | Mac/Scripting, AppleScript | `[{"at": "Mac/Scripting/AppDelegate+Scriptability.swift:46", "has": "NSAppleEventManager.shared().setEventHandler"}, {"at": "Mac/Resources/Info.plist:75", "has": "NetNewsWire.sdef"}]` |  |  |  |  |  |
| macOS Crash reporter | funzionalità |  | macOS app |  | PLCrashReporter integration that detects pending macOS crash logs at startup and submits formatted reports to Ranchero Software's crash endpoint. | Mac/CrashReporter | `[{"at": "Mac/CrashReporter/CrashReporter.swift:30", "has": "static func check(crashReporter: PLCrashReporter)"}, {"at": "Mac/CrashReporter/CrashReporter.swift:49", "has": "https://services.netnewswire.com/reportCrash.php"}]` |  |  |  |  |  |
| macOS Sparkle software updater | funzionalità |  | macOS app |  | Sparkle 2 updater configured in AppDelegate to check release and beta appcast XML feeds and install signed macOS updates. | Mac/AppDelegate.swift, Appcasts | `[{"at": "Mac/AppDelegate.swift:181", "has": "softwareUpdater = SPUUpdater"}, {"at": "Mac/Resources/Info.plist:81", "has": "https://ranchero.com/downloads/netnewswire-release.xml"}]` |  |  |  |  |  |
| macOS Feed refresh and status sync timers | lavoro a orario |  | macOS app |  | Periodic timers scheduling automatic account feed refreshes (AccountRefreshTimer) and 2-minute/30-minute article status sync runs (ArticleStatusSyncTimer). | Shared/Timer | `[{"at": "Shared/Timer/AccountRefreshTimer.swift:13", "has": "final class AccountRefreshTimer"}, {"at": "Shared/Timer/ArticleStatusSyncTimer.swift:12", "has": "final class ArticleStatusSyncTimer"}]` |  |  |  |  |  |
| macOS External app sharing commands | funzionalità |  | macOS app |  | Commands that launch and send selected NetNewsWire articles directly to MarsEdit and Micro.blog desktop apps via Apple Events. | Shared/ExtensionPoints | `[{"at": "Shared/ExtensionPoints/SendToMarsEditCommand.swift:13", "has": "final class SendToMarsEditCommand"}, {"at": "Shared/ExtensionPoints/SendToMicroBlogCommand.swift:15", "has": "final class SendToMicroBlogCommand"}]` |  |  |  |  |  |
| iOS Feeds sidebar screen | schermata |  | iOS app | iOS device | Primary iOS split-view sidebar displaying smart feeds, accounts, folders, feeds, unread badges, and URL/shortcut/notification navigation. | iOS/MainFeed, iOS/RootSplitViewController.swift, iOS/SceneCoordinator.swift, iOS/SceneDelegate.swift | `[{"at": "iOS/SceneDelegate.swift:24", "has": "RootSplitViewController"}, {"at": "iOS/SceneDelegate.swift:146", "has": "urlString.starts(with: \"feed:\")"}]` |  |  |  |  |  |
| iOS Timeline screen | schermata |  | iOS app | iOS device | iOS article list screen supporting pull-to-refresh, swipe read/star actions, unread filtering, and scoped full-text article search. | iOS/MainTimeline | `[{"at": "iOS/MainTimeline/MainTimelineViewController.swift:1012", "has": "func searchArticles"}]` |  |  |  |  |  |
| iOS Article reader screen | schermata |  | iOS app | iOS device | iOS WKWebView article reader with theme rendering, inline full-text reader extraction toggle, image viewer, and system share sheet. | iOS/Article | `[{"at": "iOS/Article/WebViewController.swift:725", "has": "func renderPage"}, {"at": "iOS/Article/WebViewController.swift:810", "has": "func startArticleExtractor()"}]` |  |  |  |  |  |
| iOS Add Feed and Folder screens | schermata |  | iOS app | iOS device | SwiftUI sheets on iOS for subscribing to a feed URL in a chosen account/folder and creating new folders. | iOS/Add | `[{"at": "iOS/Add/AddFeedView.swift:117", "has": "account.createFeed(url: url.absoluteString"}]` |  |  |  |  |  |
| iOS Settings and Account screens | schermata |  | iOS app | iOS device | iOS settings, account sign-in/OAuth forms, OPML import/export, theme picker, feed inspector, CloudKit stats, and activity/error log screens. | iOS/Settings, iOS/Account, iOS/Inspector, iOS/AccountStats, iOS/CurrentActivity | `[{"at": "iOS/Account/CredentialsAccountView.swift:157", "has": "Account.validateCredentials(type: accountType"}, {"at": "iOS/Settings/AddAccountView.swift:163", "has": "OAuthAccountAuthorizationOperation(accountType: accountType)"}]` |  |  |  |  |  |
| iOS Background feed refresh task | lavoro a orario |  | iOS app |  | BGTaskScheduler background app refresh job (com.ranchero.NetNewsWire.FeedRefresh) that refreshes feeds, prefetches icons, and regenerates widget snapshots. | iOS/AppDelegate.swift | `[{"at": "iOS/AppDelegate.swift:394", "has": "com.ranchero.NetNewsWire.FeedRefresh"}, {"at": "iOS/AppDelegate.swift:467", "has": "AccountManager.shared.refreshAll"}]` |  |  |  |  |  |
| iOS Add Feed App Intent | servizio o API |  | iOS app |  | Apple Shortcuts and Siri App Intent exposing an Add Feed action that writes a subscription request into the App Group queue file. | iOS/AppIntents | `[{"at": "iOS/AppIntents/AddFeedAppIntent.swift:12", "has": "struct AddFeedAppIntent: AppIntent"}, {"at": "iOS/AppIntents/AddFeedAppIntent.swift:69", "has": "ExtensionFeedAddRequestFile.save(request)"}]` |  |  |  |  |  |
| iOS Widget data encoder | funzionalità |  | iOS app |  | Encodes the latest Today, Unread, and Starred articles and icon images into App Group storage and signals WidgetKit to reload timelines. | Shared/Widget/WidgetDataEncoder.swift, Shared/Widget/WidgetData.swift | `[{"at": "Shared/Widget/WidgetDataEncoder.swift:39", "has": "widget-data.json"}]` |  |  |  |  |  |
| Article renderer and theme engine | funzionalità |  | NetNewsWire |  | Shared HTML/CSS/JS article rendering pipeline, custom WKURLSchemeHandler for cached images, bundled .nnwtheme themes, and remote theme downloader/installer. | Shared/Article Rendering, Shared/ArticleStyles, Themes | `[{"at": "Shared/Article Rendering/ArticleImageSchemeHandler.swift:24", "has": "final class ArticleImageSchemeHandler: NSObject, WKURLSchemeHandler"}, {"at": "Shared/ArticleStyles/ArticleThemeDownloader.swift:40", "has": "func downloadTheme(from url: URL)"}]` |  |  |  |  |  |
| Article extractor client | funzionalità |  | NetNewsWire |  | HMAC-SHA1 signed HTTP client calling Feedbin's Mercury extraction API to fetch full-article reader HTML for partial RSS feeds. | Shared/Article Extractor | `[{"at": "Shared/Article Extractor/ArticleExtractor.swift:39", "has": "https://extract.feedbin.com/parser"}]` |  |  |  |  |  |
| Smart feeds engine | funzionalità |  | NetNewsWire |  | Virtual smart feeds (Today, All Unread, Starred, Search) querying articles across active accounts and sorting timeline items. | Shared/SmartFeeds, Shared/Timeline | `[{"at": "Mac/AppDelegate.swift:738", "has": "func gotoToday"}, {"at": "Mac/AppDelegate.swift:743", "has": "func gotoAllUnread"}]` |  |  |  |  |  |
| Local notification manager | funzionalità |  | NetNewsWire |  | Posts local UNUserNotificationCenter alerts for newly arrived unread articles on subscribed feeds with Mark as Read and Mark as Starred quick actions. | Shared/UserNotifications | `[{"at": "Shared/UserNotifications/UserNotificationManager.swift:33", "has": "AccountDidDownloadArticles"}, {"at": "Shared/UserNotifications/UserNotificationManager.swift:47", "has": "sendNotification(feed: feed, article: article)"}]` |  |  |  |  |  |
| App Group shared container | filesystem |  | NetNewsWire |  | App Group container files (extension_containers.plist, extension_feed_add_request.plist, widget-data.json, widgetImages/) and shared UserDefaults mediating between main apps, extensions, and widgets. | Shared/ShareExtension, Shared/Widget, Shared/AppDefaults.swift | `[{"at": "Shared/ShareExtension/ExtensionContainersFile.swift:23", "has": "extension_containers.plist"}, {"at": "Shared/ShareExtension/ExtensionFeedAddRequestFile.swift:23", "has": "extension_feed_add_request.plist"}, {"at": "Shared/Widget/WidgetDataEncoder.swift:39", "has": "widget-data.json"}]` |  |  |  |  |  |
| OPML subscriptions file | filesystem |  | NetNewsWire |  | Per-account Subscriptions.opml file on disk storing the folder and feed subscription hierarchy for each account. | Modules/Account/Sources/Account/OPMLFile.swift | `[{"at": "Modules/Account/Sources/Account/Account.swift:259", "has": "Subscriptions.opml"}, {"at": "Modules/Account/Sources/Account/OPMLFile.swift:45", "has": "func save()"}]` |  |  |  |  |  |
| Article themes directory | filesystem |  | NetNewsWire |  | On-disk Themes folder watched via NSFilePresenter holding user-installed .nnwtheme bundles unzipped from downloaded archives or local files. | Shared/ArticleStyles/ArticleThemesManager.swift, Shared/ArticleStyles/ArticleThemeDownloader.swift | `[{"at": "Shared/ArticleStyles/ArticleThemesManager.swift:18", "has": "final class ArticleThemesManager: NSObject, NSFilePresenter"}, {"at": "Shared/ArticleStyles/ArticleThemeDownloader.swift:74", "has": "unzipFile(at: movedFileLocation)"}]` |  |  |  |  |  |
| Downloaded image disk cache | filesystem |  | NetNewsWire |  | BinaryDiskCache directory storing downloaded feed icons, favicons, author avatars, and article thumbnails with LRU eviction. | Modules/Images/Sources/Images/DownloadedImageCache.swift | `[{"at": "Modules/Images/Sources/Images/DownloadedImageCache.swift:479", "has": "static func saveToDisk(_ diskCache: BinaryDiskCache"}]` |  |  |  |  |  |
| Account manager | funzionalità |  | Core sync and parsing engine |  | Central coordinator owning all configured accounts, dispatching refreshes, status syncs, remote push notifications, unread counts, and iCloud key-value preference sync. | Modules/Account/Sources/Account/AccountManager.swift, Modules/Account/Sources/Account/Account.swift, Modules/Account/Sources/Account/Feed.swift, Modules/Account/Sources/Account/Folder.swift, Modules/ActivityLog, Modules/RSTree, Modules/RSCore | `[{"at": "Modules/Account/Sources/Account/AccountManager.swift:20", "has": "public static var shared = AccountManager()"}, {"at": "Modules/Account/Sources/Account/Account.swift:40", "has": "public enum AccountType"}]` |  |  |  |  |  |
| Local feed refresher | funzionalità |  | Core sync and parsing engine |  | Account delegate for On My Mac and On My iOS local accounts that downloads and parses subscribed feeds directly from publisher servers. | Modules/Account/Sources/Account/LocalAccount | `[{"at": "Modules/Account/Sources/Account/LocalAccount/LocalAccountDelegate.swift:46", "has": "func refreshAll() async throws"}, {"at": "Modules/Account/Sources/Account/LocalAccount/LocalAccountRefresher.swift:78", "has": "func refreshFeeds(_ feeds: Set<Feed>)"}]` |  |  |  |  |  |
| CloudKit sync delegate | funzionalità |  | Core sync and parsing engine |  | Synchronizes subscriptions, folders, unread/starred statuses, and optional article content across a user's Apple devices using CloudKit account and articles zones. | Modules/Account/Sources/Account/CloudKit, Modules/CloudKitSync | `[{"at": "Modules/Account/Sources/Account/CloudKit/CloudKitAccountDelegate.swift:115", "has": "CKContainer(identifier:"}, {"at": "Modules/Account/Sources/Account/CloudKit/CloudKitAccountDelegate.swift:144", "has": "func receiveRemoteNotification"}]` |  |  |  |  |  |
| Feedbin sync delegate | funzionalità |  | Core sync and parsing engine |  | Authenticates via HTTP Basic credentials and performs two-way sync of subscriptions, tags, entries, unread, and starred states with Feedbin API v2. | Modules/Account/Sources/Account/Feedbin | `[{"at": "Modules/Account/Sources/Account/Feedbin/FeedbinAPICaller.swift:33", "has": "https://api.feedbin.com/v2/"}, {"at": "Modules/Account/Sources/Account/Feedbin/FeedbinAccountDelegate.swift:70", "has": "func refreshAll() async throws"}]` |  |  |  |  |  |
| Feedly OAuth and sync delegate | funzionalità |  | Core sync and parsing engine |  | Handles ASWebAuthenticationSession OAuth 2.0 authorization (netnewswire://auth/feedly) and syncs collections, streams, and read/saved markers with Feedly Cloud. | Modules/Account/Sources/Account/Feedly | `[{"at": "Modules/Account/Sources/Account/Feedly/FeedlyAPICaller.swift:53", "has": "cloud.feedly.com"}, {"at": "Modules/Account/Sources/Account/Feedly/OAuthAuthorizationClient+Feedly.swift:19", "has": "netnewswire://auth/feedly"}]` |  |  |  |  |  |
| Miniflux sync delegate | funzionalità |  | Core sync and parsing engine |  | Authenticates with API token or HTTP Basic credentials against a user-specified Miniflux server to sync categories, feeds, and entry statuses. | Modules/Account/Sources/Account/Miniflux | `[{"at": "Modules/Account/Sources/Account/Miniflux/MinifluxAccountDelegate.swift:548", "has": "static func validateCredentials"}, {"at": "Modules/Account/Sources/Account/Miniflux/MinifluxAPICaller.swift:15", "has": "static let entriesPageSize = 500"}]` |  |  |  |  |  |
| NewsBlur sync delegate | funzionalità |  | Core sync and parsing engine |  | Authenticates with NewsBlur session cookies and synchronizes feeds, folders, stories, unread hashes, and starred items with newsblur.com. | Modules/Account/Sources/Account/NewsBlur, Modules/NewsBlur | `[{"at": "Modules/NewsBlur/Sources/NewsBlur/NewsBlurAPICaller.swift:17", "has": "https://www.newsblur.com/"}, {"at": "Modules/Account/Sources/Account/NewsBlur/NewsBlurAccountDelegate.swift:59", "has": "func refreshAll() async throws"}]` |  |  |  |  |  |
| Reader API sync delegate | funzionalità |  | Core sync and parsing engine |  | Google Reader-compatible sync delegate supporting FreshRSS, Inoreader, BazQux, The Old Reader, and generic self-hosted Reader API endpoints. | Modules/Account/Sources/Account/ReaderAPI | `[{"at": "Modules/Account/Sources/Account/ReaderAPI/ReaderAPIVariant.swift:10", "has": "public enum ReaderAPIVariant"}, {"at": "Modules/Account/Sources/Account/ReaderAPI/ReaderAPIAccountDelegate.swift:110", "has": "func refreshAll() async throws"}]` |  |  |  |  |  |
| Feed finder and parser | funzionalità |  | Core sync and parsing engine |  | HTTP downloader, HTML feed autodiscovery (FeedFinder), and XML/JSON/OPML/HTML parsers (RSParser) supporting RSS, Atom, and JSON Feed formats. | Modules/FeedFinder, Modules/RSParser, Modules/RSWeb | `[{"at": "Modules/FeedFinder/Sources/FeedFinder/FeedFinder.swift:40", "has": "public static func find(url: URL)"}, {"at": "Modules/Account/Sources/Account/LocalAccount/LocalAccountRefresher.swift:318", "has": "FeedParser.parse(parserData)"}]` |  |  |  |  |  |
| Icon and thumbnail pipeline | funzionalità |  | Core sync and parsing engine |  | Fetches site HTML metadata, favicons, feed icons, author avatars, and article thumbnails with conditional GET validation and disk/SQLite caching. | Modules/Images/Sources/Images/IconImageDownloader.swift, Modules/Images/Sources/Images/FaviconDownloader.swift, Modules/Images/Sources/Images/FeedIconDownloader.swift, Modules/Images/Sources/Images/ThumbnailDownloader.swift, Modules/Images/Sources/Images/AuthorAvatarDownloader.swift, Modules/HTMLMetadata/Sources/HTMLMetadata/HTMLMetadataDownloader.swift | `[{"at": "Modules/HTMLMetadata/Sources/HTMLMetadata/HTMLMetadataDownloader.swift:153", "has": "Downloader.shared.download(actualURL"}, {"at": "Modules/Images/Sources/Images/DownloadedImageCache.swift:312", "has": "Downloader.shared.download(imageURL"}]` |  |  |  |  |  |
| Keychain credentials manager | autenticazione |  | Core sync and parsing engine |  | Stores, retrieves, and removes sync account credentials (Basic, Reader API key, Miniflux token, OAuth tokens) in Apple Keychain and exposes build-time GYB-encoded OAuth/API client keys. | Modules/Secrets | `[{"at": "Modules/Secrets/Sources/Secrets/CredentialsManager.swift:46", "has": "public static func storeCredentials"}, {"at": "Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:5", "has": "MERCURY_CLIENT_ID"}]` |  |  |  |  |  |
| Article | entità |  | Account articles database | Account articles database | Normalized feed item (title, HTML/text content, links, dates, authors, attachments, thumbnail URL) stored in the per-account articles table. | Modules/Articles/Sources/Articles/Article.swift, Modules/ArticlesDatabase/Sources/ArticlesDatabase/ArticlesTable.swift, store:articles_db/articles | `[{"at": "Modules/ArticlesDatabase/Sources/ArticlesDatabase/ArticlesDatabase.swift:452", "has": "CREATE TABLE if not EXISTS articles"}]` |  |  |  |  |  |
| Article status | entità |  | Account articles database | Account articles database | Per-article read, starred, and arrival timestamp flags stored in the statuses table. | Modules/Articles/Sources/Articles/ArticleStatus.swift, Modules/ArticlesDatabase/Sources/ArticlesDatabase/StatusesTable.swift, store:articles_db/statuses | `[{"at": "Modules/ArticlesDatabase/Sources/ArticlesDatabase/ArticlesDatabase.swift:454", "has": "CREATE TABLE if not EXISTS statuses"}]` |  |  |  |  |  |
| Article search index | entità |  | Account articles database | Account articles database | SQLite FTS4 virtual table indexing article titles and stripped body text for instant full-text search. | Modules/ArticlesDatabase/Sources/ArticlesDatabase/SearchTable.swift, store:articles_db/search | `[{"at": "Modules/ArticlesDatabase/Sources/ArticlesDatabase/ArticlesDatabase.swift:460", "has": "CREATE VIRTUAL TABLE if not EXISTS search using fts4"}]` |  |  |  |  |  |
| Pending sync status | entità |  | Sync status queue database | Sync status queue database | Queued article status delta (articleID, key, flag, selected) awaiting upstream transmission to a sync service. | Modules/SyncDatabase/Sources/SyncDatabase/SyncStatus.swift, Modules/SyncDatabase/Sources/SyncDatabase/SyncStatusTable.swift, store:sync_db/syncStatus | `[{"at": "Modules/SyncDatabase/Sources/SyncDatabase/SyncDatabase.swift:90", "has": "CREATE TABLE if not EXISTS syncStatus"}]` |  |  |  |  |  |
| Feed settings | entità |  | Account and feed settings database | Account and feed settings database | Per-feed metadata row holding edited name, ETag/Last-Modified conditional-GET state, notification preference, reader-view toggle, and folder mappings. | Modules/Account/Sources/Account/FeedSettings.swift, Modules/Account/Sources/Account/FeedSettingsDatabase.swift, store:feed_settings_db/feedSettings | `[{"at": "Modules/Account/Sources/Account/FeedSettingsDatabase.swift:275", "has": "CREATE TABLE IF NOT EXISTS feedSettings"}]` |  |  |  |  |  |
| HTML metadata record | entità |  | HTML metadata cache database | HTML metadata cache database | Cached HTML head metadata per site URL including favicon URLs, Apple touch icons, feed links, and Open Graph image URLs. | Modules/HTMLMetadata/Sources/HTMLMetadata/HTMLMetadataRecord.swift, Modules/HTMLMetadata/Sources/HTMLMetadata/HTMLMetadataTable.swift, store:html_metadata_db/metadata | `[{"at": "Modules/HTMLMetadata/Sources/HTMLMetadata/HTMLMetadataDatabase.swift:45", "has": "CREATE TABLE IF NOT EXISTS metadata"}]` |  |  |  |  |  |
| Image metadata record | entità |  | Image cache database | Image cache database | SQLite rows indexing cached image dimensions, access times, HTTP validators, home-page icon links, and temporary download failure timestamps. | Modules/Images/Sources/Images/DownloadedImageTable.swift, Modules/Images/Sources/Images/HomePageFaviconTable.swift, Modules/Images/Sources/Images/HomePageIconTable.swift, Modules/Images/Sources/Images/DownloadFailureTable.swift, store:images_db/downloadedImage | `[{"at": "Modules/Images/Sources/Images/ImageDatabase.swift:40", "has": "CREATE TABLE IF NOT EXISTS downloadedImage"}]` |  |  |  |  |  |
| Error log entry | entità |  | Error log database | Error log database | Persisted error row capturing source, operation, source location, timestamp, and localized error message. | Modules/ErrorLog/Sources/ErrorLog/ErrorLogEntry.swift, Modules/ErrorLog/Sources/ErrorLog/ErrorLogTable.swift, store:error_log_db/errors | `[{"at": "Modules/ErrorLog/Sources/ErrorLog/ErrorLogDatabase.swift:19", "has": "CREATE TABLE if not EXISTS errors"}]` |  |  |  |  |  |
| Reader | attore | external |  |  | Person subscribing to feeds, reading and searching articles, managing sync accounts, and customizing themes on macOS or iOS. |  | `[{"at": "Mac/MainWindow/MainWindowController.swift:486", "has": "func toggleArticleExtractor"}]` | Mac/MainWindow/MainWindowController.swift:486, iOS/Add/AddFeedView.swift:117 |  |  |  |  |
| Developer | attore | external |  |  | Contributor configuring Xcode signing settings, linting Swift code, building targets, and running test plans. |  | `[{"at": "setup.sh:11", "has": "SharedXcodeSettings"}]` | setup.sh:11, buildscripts/build_and_test.sh:15 |  |  |  |  |
| macOS computer | dispositivo | external |  |  | Apple macOS 15+ desktop machine hosting the macOS app, Safari extension, and macOS Share extension. |  | `[{"at": "xcconfig/NetNewsWire_project.xcconfig:49", "has": "MACOSX_DEPLOYMENT_TARGET = 15.0"}]` | xcconfig/NetNewsWire_project.xcconfig:49, xcconfig/common/NetNewsWire_mac_target_common.xcconfig:11 |  |  |  |  |
| iOS device | dispositivo | external |  |  | Apple iPhone or iPad running iOS 18+ hosting the iOS app, iOS Share extension, and WidgetKit widgets. |  | `[{"at": "xcconfig/NetNewsWire_project.xcconfig:50", "has": "IPHONEOS_DEPLOYMENT_TARGET = 18.0"}]` | xcconfig/NetNewsWire_project.xcconfig:50, xcconfig/common/NetNewsWire_ios_target_common.xcconfig:9 |  |  |  |  |
| SQLite | database | external |  |  | Embedded SQLite database engine backing articles, statuses, FTS4 search, sync queue, feed settings, HTML metadata, image metadata, and error log databases. |  | `[{"at": "Modules/ArticlesDatabase/Sources/ArticlesDatabase/ArticlesDatabase.swift:460", "has": "CREATE VIRTUAL TABLE if not EXISTS search using fts4"}]` | Modules/RSDatabase/Sources/RSDatabaseObjC/FMDatabase.h:1, Modules/ArticlesDatabase/Sources/ArticlesDatabase/ArticlesDatabase.swift:452 | sqlite | provider | embedded relational and FTS4 database engine | in-process SQLite C API wrapped by vendored FMDB |
| Apple Keychain | autenticazione | external |  |  | macOS and iOS Keychain storing account passwords, API keys, Miniflux tokens, and Feedly OAuth tokens. |  | `[{"at": "Modules/Secrets/Sources/Secrets/CredentialsManager.swift:50", "has": "kSecAttrAccount as String"}]` | Modules/Secrets/Sources/Secrets/CredentialsManager.swift:46 |  | provider | operating system credential store | Security framework SecItem APIs with shared App Group keychain access |
| Apple CloudKit | servizio o API | external |  |  | Apple iCloud CloudKit private database container synchronizing feeds, folders, and article statuses across macOS and iOS devices. |  | `[{"at": "Modules/Account/Sources/Account/CloudKit/CloudKitAccountDelegate.swift:115", "has": "CKContainer(identifier:"}]` | Modules/Account/Sources/Account/CloudKit/CloudKitAccountDelegate.swift:115, Modules/Account/Sources/Account/AccountManager.swift:51 |  | piattaforma di integrazione | iCloud cross-device RSS synchronization and silent push delivery | CloudKit framework CKContainer zones, APNs remote notifications, and NSUbiquitousKeyValueStore |
| Apple User Notifications | servizio o API | external |  |  | macOS and iOS notification center presenting new-article alerts, Dock/app icon badges, and Mark as Read / Star quick actions. |  | `[{"at": "Shared/UserNotifications/UserNotificationManager.swift:59", "has": "UNUserNotificationCenter.current().removeDeliveredNotifications"}]` | Shared/UserNotifications/UserNotificationManager.swift:12, iOS/AppDelegate.swift:140 |  | provider | operating system notification and app badge delivery | UserNotifications framework UNUserNotificationCenter local requests and action callbacks |
| Apple Safari | servizio o API | external |  |  | Safari web browser on macOS invoking the Subscribe to Feed extension to send the current tab URL to NetNewsWire. |  | `[{"at": "Mac/SafariExtension/SafariExtensionHandler.swift:19", "has": "override func toolbarItemClicked"}]` | Mac/SafariExtension/SafariExtensionHandler.swift:9 |  | piattaforma di integrazione | macOS browser hosting the Subscribe to Feed toolbar extension | SafariServices SFSafariExtensionHandler active-page URL inspection and feed: URL opening |
| Feedbin | servizio o API | external |  |  | Feedbin v2 API synchronizing subscriptions, tags, entries, and unread/starred states. |  | `[{"at": "Modules/Account/Sources/Account/Feedbin/FeedbinAPICaller.swift:33", "has": "https://api.feedbin.com/v2/"}]` | Modules/Account/Sources/Account/Feedbin/FeedbinAPICaller.swift:33 |  | piattaforma di integrazione | hosted RSS synchronization service | REST JSON API over HTTPS with HTTP Basic authentication |
| Feedbin Article Extractor | servizio o API | external |  |  | Feedbin's hosted Mercury parser endpoint extracting clean full-article HTML for reader view mode. |  | `[{"at": "Shared/Article Extractor/ArticleExtractor.swift:39", "has": "https://extract.feedbin.com/parser"}]` | Shared/Article Extractor/ArticleExtractor.swift:39 |  | provider | server-side full-article HTML extractor (Mercury parser) | HMAC-SHA1 signed HTTPS GET requests with base64-encoded article URLs |
| Feedly | servizio o API | external |  |  | Feedly Cloud v3 API synchronizing collections, feeds, article streams, and read/saved markers. |  | `[{"at": "Modules/Account/Sources/Account/Feedly/FeedlyAPICaller.swift:53", "has": "cloud.feedly.com"}]` | Modules/Account/Sources/Account/Feedly/FeedlyAPICaller.swift:53, Modules/Account/Sources/Account/Feedly/OAuthAuthorizationClient+Feedly.swift:19 |  | piattaforma di integrazione | hosted RSS synchronization service | OAuth 2.0 authorization code flow via ASWebAuthenticationSession and REST JSON API |
| Miniflux server | servizio o API | external |  |  | User-configured Miniflux server instance synchronizing categories, feeds, and entry read/starred states. |  | `[{"at": "Modules/Account/Sources/Account/Miniflux/MinifluxAPICaller.swift:24", "has": "MinifluxVersion(2, 0, 49)"}]` | Modules/Account/Sources/Account/Miniflux/MinifluxAPICaller.swift:52 |  | piattaforma di integrazione | self-hosted or managed Miniflux RSS synchronization server | Miniflux v1 REST JSON API over HTTP/HTTPS with API token or HTTP Basic auth |
| NewsBlur | servizio o API | external |  |  | NewsBlur web service synchronizing feeds, folders, story hashes, and unread/starred status. |  | `[{"at": "Modules/NewsBlur/Sources/NewsBlur/NewsBlurAPICaller.swift:17", "has": "https://www.newsblur.com/"}]` | Modules/NewsBlur/Sources/NewsBlur/NewsBlurAPICaller.swift:17 |  | piattaforma di integrazione | hosted RSS synchronization service | HTTPS REST API authenticated via NewsBlur login session cookies |
| Reader API services | servizio o API | external |  |  | Hosted and self-hosted Google Reader API servers (FreshRSS, Inoreader, BazQux, The Old Reader) synchronized by ReaderAPIAccountDelegate. |  | `[{"at": "Modules/Account/Sources/Account/ReaderAPI/ReaderAPIVariant.swift:20", "has": "https://www.inoreader.com"}]` | Modules/Account/Sources/Account/ReaderAPI/ReaderAPIVariant.swift:20, Modules/Account/Sources/Account/ReaderAPI/ReaderAPIVariant.swift:22, Modules/Account/Sources/Account/ReaderAPI/ReaderAPIVariant.swift:24 |  | piattaforma di integrazione | Google Reader-compatible RSS sync servers (FreshRSS, Inoreader, BazQux, The Old Reader) | Google Reader HTTP API with ClientLogin auth token and Inoreader AppID/AppKey headers |
| Publisher web and feed servers | servizio o API | external |  |  | Arbitrary web publishers and feed hosts queried directly for feed XML/JSON, autodiscovery HTML, icons, thumbnails, and remote .nnwtheme archives. |  | `[{"at": "Modules/Account/Sources/Account/AccountManager.swift:22", "has": "https://netnewswire.blog/feed.xml"}]` | Modules/FeedFinder/Sources/FeedFinder/FeedFinder.swift:40, Modules/HTMLMetadata/Sources/HTMLMetadata/HTMLMetadataDownloader.swift:153, Shared/ArticleStyles/ArticleThemeDownloader.swift:50 |  | piattaforma di integrazione | origin servers hosting RSS/Atom/JSON feeds, HTML pages, favicons, thumbnails, and downloadable themes | HTTP/HTTPS GET requests with conditional ETag/Last-Modified headers |
| Ranchero Software Appcast | servizio o API | external |  |  | Ranchero Software HTTPS server hosting Sparkle appcast feeds (netnewswire-release.xml and netnewswire-beta.xml) and signed macOS update archives. |  | `[{"at": "Mac/Resources/Info.plist:81", "has": "https://ranchero.com/downloads/netnewswire-release.xml"}]` | Mac/Resources/Info.plist:50, Mac/Resources/Info.plist:81 |  | provider | macOS software update distribution feed | Sparkle HTTPS XML appcast polling (release and beta channels) |
| Ranchero Crash Reporter | servizio o API | external |  |  | Ranchero Software server endpoint receiving formatted PLCrashReporter crash logs from macOS installations. |  | `[{"at": "Mac/CrashReporter/CrashReporter.swift:49", "has": "https://services.netnewswire.com/reportCrash.php"}]` | Mac/CrashReporter/CrashReporter.swift:49 |  | provider | macOS crash report intake endpoint | HTTPS multipart/form-data POST from CrashReporter.sendCrashLogText |
| MarsEdit and Micro.blog | servizio o API | external |  |  | Third-party macOS blogging applications (MarsEdit and Micro.blog) that NetNewsWire invokes to compose posts from selected articles. |  | `[{"at": "Shared/ExtensionPoints/SendToMarsEditCommand.swift:18", "has": "com.red-sweater.marsedit5"}]` | Shared/ExtensionPoints/SendToMarsEditCommand.swift:18, Shared/ExtensionPoints/SendToMicroBlogCommand.swift:19 |  | piattaforma di integrazione | local macOS blogging apps receiving shared articles | macOS app launch and Apple Events dispatch via UserApp bundle identifiers |
| Github Actions | servizio o API | external |  |  | GitHub Actions macOS CI infrastructure running SwiftLint, macOS test plan, and iOS Simulator test plan on every push and pull request. |  | `[{"at": ".github/workflows/ci.yml:19", "has": "runs-on: macos-26"}]` | .github/workflows/ci.yml:19, .github/workflows/ci.yml:32, .github/workflows/ci.yml:77 | github.actions | provider | continuous integration runner for macOS and iOS builds, linting, and tests | Workflow triggers on push and pull_request running on macos-26 runners with Xcode 26.6 |

## 4. Flows

### Feedbin, Miniflux, NewsBlur, or Reader API account sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Reader, macOS Preferences and Accounts windows, iOS Settings and Account screens, Account manager, Feedbin sync delegate, Miniflux sync delegate, NewsBlur sync delegate, Reader API sync delegate, Keychain credentials manager, Feedbin, Miniflux server, NewsBlur, Reader API services, Apple Keychain |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | macOS Preferences and Accounts windows | Add Account sheet Submit button on macOS |
| controllo dell'interfaccia | iOS Settings and Account screens | Account sign-in form submit on iOS |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Apple Keychain | Validated account credentials and auth tokens saved in Keychain |
| state change | Account manager | New sync account created and registered for refreshing |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | macOS Preferences and Accounts windows | account credentials and optional server URL | attiva | Mac/Preferences/Accounts/AccountsFeedbinWindowController.swift:67 | func action |
| 2 | Reader | iOS Settings and Account screens | account credentials and optional server URL | attiva | iOS/Account/CredentialsAccountView.swift:129 | private func submit() |
| 3 | macOS Preferences and Accounts windows | Account manager | credential validation request | chiama | Mac/Preferences/Accounts/AccountsFeedbinWindowController.swift:95 | Account.validateCredentials |
| 4 | iOS Settings and Account screens | Account manager | credential validation request | chiama | iOS/Account/CredentialsAccountView.swift:157 | Account.validateCredentials |
| 5 | Account manager | Feedbin sync delegate | Feedbin Basic credentials | chiama | Modules/Account/Sources/Account/Feedbin/FeedbinAccountDelegate.swift:485 | static func validateCredentials |
| 6 | Feedbin sync delegate | Feedbin | GET /v2/authentication.json | chiama | Modules/Account/Sources/Account/Feedbin/FeedbinAPICaller.swift:56 | authentication.json |
| 7 | Account manager | Miniflux sync delegate | Miniflux API token or Basic credentials and endpoint | chiama | Modules/Account/Sources/Account/Miniflux/MinifluxAccountDelegate.swift:548 | static func validateCredentials |
| 8 | Miniflux sync delegate | Miniflux server | user and version verification request | chiama | Modules/Account/Sources/Account/Miniflux/MinifluxAPICaller.swift:75 | endpoint.appendingPathComponent("v1/me") |
| 9 | Account manager | NewsBlur sync delegate | NewsBlur username and password | chiama | Modules/Account/Sources/Account/NewsBlur/NewsBlurAccountDelegate.swift:533 | static func validateCredentials |
| 10 | NewsBlur sync delegate | NewsBlur | login request returning session cookie | chiama | Modules/NewsBlur/Sources/NewsBlur/NewsBlurAPICaller.swift:46 | requestData(endpoint: "api/login" |
| 11 | Account manager | Reader API sync delegate | Reader API credentials and variant host | chiama | Modules/Account/Sources/Account/ReaderAPI/ReaderAPIAccountDelegate.swift:693 | static func validateCredentials |
| 12 | Reader API sync delegate | Reader API services | ClientLogin authentication request | chiama | Modules/Account/Sources/Account/ReaderAPI/ReaderAPICaller.swift:112 | ReaderAPIEndpoints.login.rawValue |
| 13 | macOS Preferences and Accounts windows | Keychain credentials manager | validated credentials to persist | chiama | Mac/Preferences/Accounts/AccountsFeedbinWindowController.swift:108 | storeCredentials(validatedCredentials) |
| 14 | iOS Settings and Account screens | Keychain credentials manager | validated credentials to persist | chiama | iOS/Account/CredentialsAccountView.swift:188 | storeCredentials(validatedCredentials) |
| 15 | Keychain credentials manager | Apple Keychain | SecItemAdd credential record | scrive | Modules/Secrets/Sources/Secrets/CredentialsManager.swift:46 | public static func storeCredentials |

### Feedly OAuth sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Reader, macOS Preferences and Accounts windows, iOS Settings and Account screens, Feedly OAuth and sync delegate, Feedly, Keychain credentials manager, Apple Keychain, Account manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | macOS Preferences and Accounts windows | Add Feedly account button in macOS Preferences |
| controllo dell'interfaccia | iOS Settings and Account screens | Add Feedly account row in iOS Settings |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Apple Keychain | Feedly OAuth access and refresh tokens stored in Keychain |
| state change | Account manager | Authorized Feedly account created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | macOS Preferences and Accounts windows | selection of Feedly account type | attiva | Mac/Preferences/Accounts/AccountsPreferencesViewController.swift:194 | OAuthAccountAuthorizationOperation(accountType: .feedly) |
| 2 | Reader | iOS Settings and Account screens | selection of Feedly account type | attiva | iOS/Settings/AddAccountView.swift:163 | OAuthAccountAuthorizationOperation(accountType: accountType) |
| 3 | macOS Preferences and Accounts windows | Feedly OAuth and sync delegate | OAuth authorization start | chiama | Mac/Preferences/Accounts/AccountsPreferencesViewController.swift:194 | OAuthAccountAuthorizationOperation |
| 4 | iOS Settings and Account screens | Feedly OAuth and sync delegate | OAuth authorization start | chiama | iOS/Settings/AddAccountView.swift:163 | OAuthAccountAuthorizationOperation |
| 5 | Feedly OAuth and sync delegate | Feedly | ASWebAuthenticationSession authorization code and token exchange (netnewswire://auth/feedly) | chiama | Modules/Account/Sources/Account/Feedly/OAuthAuthorizationClient+Feedly.swift:19 | netnewswire://auth/feedly |
| 6 | Feedly OAuth and sync delegate | Keychain credentials manager | OAuth access and refresh tokens | chiama | Modules/Account/Sources/Account/Feedly/OAuthAccountAuthorizationOperation.swift:289 | storeCredentials(grant.accessToken) |
| 7 | Keychain credentials manager | Apple Keychain | OAuth token records | scrive | Modules/Secrets/Sources/Secrets/CredentialsManager.swift:46 | public static func storeCredentials |
| 8 | Feedly OAuth and sync delegate | Account manager | newly authorized Feedly account | chiama | Modules/Account/Sources/Account/Feedly/OAuthAccountAuthorizationOperation.swift:280 | AccountManager.shared.createAccount(type: accountType) |

### iCloud CloudKit account activation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Reader, macOS Preferences and Accounts windows, iOS Settings and Account screens, Account manager, CloudKit sync delegate, Apple CloudKit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | macOS Preferences and Accounts windows | Create iCloud account sheet button on macOS |
| controllo dell'interfaccia | iOS Settings and Account screens | Add iCloud account button on iOS |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Apple CloudKit | CloudKit Account and Articles zones initialized for iCloud sync |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | macOS Preferences and Accounts windows | enable iCloud account confirmation | attiva | Mac/Preferences/Accounts/AccountsAddCloudKitWindowController.swift:43 | func create(_ sender: Any) |
| 2 | Reader | iOS Settings and Account screens | add iCloud account tap | attiva | iOS/Account/CloudKitAccountView.swift:65 | private func addAccount() |
| 3 | macOS Preferences and Accounts windows | Account manager | createAccount(type: .cloudKit) | chiama | Mac/Preferences/Accounts/AccountsAddCloudKitWindowController.swift:65 | createAccount(type: .cloudKit) |
| 4 | iOS Settings and Account screens | Account manager | createAccount(type: .cloudKit) | chiama | iOS/Account/CloudKitAccountView.swift:76 | createAccount(type: .cloudKit) |
| 5 | Account manager | CloudKit sync delegate | delegate initialization | chiama | Modules/Account/Sources/Account/CloudKit/CloudKitAccountDelegate.swift:113 | static func makeContainer() |
| 6 | CloudKit sync delegate | Apple CloudKit | private database zone setup and subscription registration | chiama | Modules/Account/Sources/Account/CloudKit/CloudKitAccountDelegate.swift:115 | CKContainer(identifier: |

### Feed subscription and autodiscovery

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, macOS Add Feed and Folder sheets, iOS Add Feed and Folder screens, Account manager, Local feed refresher, Feed finder and parser, Publisher web and feed servers, OPML subscriptions file, Feed settings, Article, Article status |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | macOS Add Feed and Folder sheets | Add Feed modal submission on macOS |
| controllo dell'interfaccia | iOS Add Feed and Folder screens | Add Feed sheet submission on iOS |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | OPML subscriptions file | Feed added to Subscriptions.opml |
| state change | Feed settings | Feed metadata persisted in FeedSettings.db |
| state change | Article | Initial feed articles saved in DB.sqlite3 |
| state change | Article status | Initial unread statuses saved in DB.sqlite3 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | macOS Add Feed and Folder sheets | feed or website URL, title, and destination folder | attiva | Mac/MainWindow/AddFeed/AddFeedController.swift:51 | userEnteredURL url: URL |
| 2 | Reader | iOS Add Feed and Folder screens | feed URL, optional name, and container | attiva | iOS/Add/AddFeedView.swift:117 | account.createFeed(url: |
| 3 | macOS Add Feed and Folder sheets | Account manager | createFeed request | chiama | Mac/MainWindow/AddFeed/AddFeedController.swift:51 | func addFeedWindowController |
| 4 | iOS Add Feed and Folder screens | Account manager | createFeed request | chiama | iOS/Add/AddFeedView.swift:117 | account.createFeed(url: |
| 5 | Account manager | Local feed refresher | feed creation and validation | chiama | Modules/Account/Sources/Account/LocalAccount/LocalAccountDelegate.swift:90 | func createFeed(url urlString: String |
| 6 | Local feed refresher | Feed finder and parser | URL for HTML/feed autodiscovery | chiama | Modules/Account/Sources/Account/LocalAccount/LocalAccountDelegate.swift:197 | FeedFinder.find(url: url) |
| 7 | Feed finder and parser | Publisher web and feed servers | HTTP GET for web page and discovered feed document | chiama | Modules/FeedFinder/Sources/FeedFinder/FeedFinder.swift:40 | public static func find(url: URL) |
| 8 | Local feed refresher | OPML subscriptions file | updated Subscriptions.opml hierarchy | scrive | Modules/Account/Sources/Account/OPMLFile.swift:45 | func save() |
| 9 | Local feed refresher | Feed settings | feed URL, homePageURL, and HTTP headers | scrive | Modules/Account/Sources/Account/FeedSettingsDatabase.swift:275 | CREATE TABLE IF NOT EXISTS feedSettings |
| 10 | Local feed refresher | Article | initial parsed articles | scrive | Modules/Account/Sources/Account/LocalAccount/LocalAccountRefresher.swift:318 | FeedParser.parse(parserData) |
| 11 | Local feed refresher | Article status | initial unread status rows | scrive | Modules/ArticlesDatabase/Sources/ArticlesDatabase/ArticlesDatabase.swift:454 | CREATE TABLE if not EXISTS statuses |

### Local feed refresh and article ingestion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Reader, macOS main window, iOS Feeds sidebar screen, Account manager, Local feed refresher, Feed finder and parser, Publisher web and feed servers, Feed settings, Article, Article status, Article search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | macOS main window | Refresh menu/toolbar action on macOS |
| controllo dell'interfaccia | iOS Feeds sidebar screen | Manual pull-to-refresh on iOS |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Article | New and updated articles persisted in DB.sqlite3 |
| state change | Article status | Unread status rows inserted for new articles |
| state change | Article search index | FTS4 search index updated with new article text |
| state change | Feed settings | HTTP conditional-GET metadata refreshed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | macOS main window | Refresh All command | attiva | Mac/AppDelegate.swift:617 | func refreshAll |
| 2 | Reader | iOS Feeds sidebar screen | pull-to-refresh gesture | attiva | iOS/AppDelegate.swift:161 | func manualRefresh |
| 3 | macOS main window | Account manager | refreshAll request | chiama | Mac/AppDelegate.swift:617 | func refreshAll |
| 4 | iOS Feeds sidebar screen | Account manager | refreshAllWithoutWaiting request | chiama | iOS/AppDelegate.swift:166 | AccountManager.shared.refreshAllWithoutWaiting |
| 5 | Account manager | Local feed refresher | active local feeds to refresh | chiama | Modules/Account/Sources/Account/LocalAccount/LocalAccountDelegate.swift:46 | func refreshAll() async throws |
| 6 | Feed settings | Local feed refresher | saved ETag and Last-Modified conditional-GET headers | legge | Modules/Account/Sources/Account/FeedSettingsDatabase.swift:275 | conditionalGetInfoEtag |
| 7 | Local feed refresher | Feed finder and parser | feed URLs and downloaded XML/JSON payloads | chiama | Modules/Account/Sources/Account/LocalAccount/LocalAccountRefresher.swift:318 | FeedParser.parse(parserData) |
| 8 | Feed finder and parser | Publisher web and feed servers | conditional HTTP GET requests | chiama | Modules/Account/Sources/Account/LocalAccount/LocalAccountRefresher.swift:78 | func refreshFeeds |
| 9 | Local feed refresher | Article | new and updated article rows | scrive | Modules/ArticlesDatabase/Sources/ArticlesDatabase/ArticlesDatabase.swift:452 | CREATE TABLE if not EXISTS articles |
| 10 | Local feed refresher | Article status | unread arrival statuses for new articles | scrive | Modules/ArticlesDatabase/Sources/ArticlesDatabase/ArticlesDatabase.swift:454 | CREATE TABLE if not EXISTS statuses |
| 11 | Local feed refresher | Article search index | indexed article titles and body text | scrive | Modules/ArticlesDatabase/Sources/ArticlesDatabase/SearchTable.swift:83 | let name = "search" |
| 12 | Local feed refresher | Feed settings | updated ETag, Last-Modified, and lastCheckDate | scrive | Modules/Account/Sources/Account/FeedSettingsDatabase.swift:275 | lastResponseCode |

### Article reading, theme rendering, and full-text extraction

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, macOS main window, iOS Article reader screen, Article, Article status, Article renderer and theme engine, Article themes directory, Article extractor client, Feedbin Article Extractor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | macOS main window | Article selection and Reader View toolbar button on macOS |
| controllo dell'interfaccia | iOS Article reader screen | Article open and Reader View button on iOS |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Article status | Selected article marked read in statuses table |
| shown value | Article renderer and theme engine | Themed feed or extracted full-text HTML rendered in WKWebView |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | macOS main window | article selection and reader-view toggle | attiva | Mac/MainWindow/MainWindowController.swift:486 | func toggleArticleExtractor |
| 2 | Reader | iOS Article reader screen | article tap and reader-view toggle | attiva | iOS/Article/WebViewController.swift:340 | func toggleArticleExtractor() |
| 3 | Article | macOS main window | selected article content and link | legge | Mac/MainWindow/Detail/DetailWebViewController.swift:381 | ArticleThemesManager.shared.currentTheme |
| 4 | Article | iOS Article reader screen | selected article content and link | legge | iOS/Article/WebViewController.swift:725 | func renderPage |
| 5 | Article themes directory | Article renderer and theme engine | active .nnwtheme HTML template and CSS stylesheet | legge | Shared/ArticleStyles/ArticleThemesManager.swift:66 | var currentTheme: ArticleTheme |
| 6 | macOS main window | Article renderer and theme engine | article model for themed HTML rendering | chiama | Mac/MainWindow/Detail/DetailWebViewController.swift:381 | ArticleThemesManager.shared.currentTheme |
| 7 | iOS Article reader screen | Article renderer and theme engine | article model for themed HTML rendering | chiama | iOS/Article/WebViewController.swift:725 | func renderPage |
| 8 | macOS main window | Article extractor client | article URL for reader-view extraction | chiama | Mac/MainWindow/MainWindowController.swift:1771 | ArticleExtractor(link, delegate: self) |
| 9 | iOS Article reader screen | Article extractor client | article URL for reader-view extraction | chiama | iOS/Article/WebViewController.swift:812 | ArticleExtractor(link, delegate: self) |
| 10 | Article extractor client | Feedbin Article Extractor | HMAC-SHA1 signed extraction request with base64 URL | chiama | Shared/Article Extractor/ArticleExtractor.swift:39 | https://extract.feedbin.com/parser |
| 11 | macOS main window | Article status | mark opened article as read | scrive | Mac/MainWindow/Timeline/TimelineViewController.swift:1387 | markArticles(Set([article]) |

### Full-text article search and smart feeds browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, macOS main window, iOS Timeline screen, Smart feeds engine, Article search index, Article, Article status |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | macOS main window | macOS toolbar search field and smart feed sidebar items |
| controllo dell'interfaccia | iOS Timeline screen | iOS timeline search bar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Smart feeds engine | Filtered and sorted article list populated in the timeline |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | macOS main window | search query or Today/All Unread/Starred selection | attiva | Mac/MainWindow/MainWindowController.swift:770 | func searchFieldDidStartSearching |
| 2 | Reader | iOS Timeline screen | search query and scope selection | attiva | iOS/MainTimeline/MainTimelineViewController.swift:1319 | searchArticles(searchController.searchBar.text! |
| 3 | macOS main window | Smart feeds engine | smart feed or search query request | chiama | Mac/AppDelegate.swift:738 | func gotoToday |
| 4 | iOS Timeline screen | Smart feeds engine | scoped search query | chiama | iOS/MainTimeline/MainTimelineViewController.swift:1012 | func searchArticles |
| 5 | Article search index | Smart feeds engine | matching FTS4 article row IDs | legge | Modules/ArticlesDatabase/Sources/ArticlesDatabase/SearchTable.swift:83 | let name = "search" |
| 6 | Article | Smart feeds engine | matching article records | legge | Modules/ArticlesDatabase/Sources/ArticlesDatabase/ArticlesTable.swift:18 | final class ArticlesTable |
| 7 | Article status | Smart feeds engine | unread, today, and starred status filters | legge | Modules/ArticlesDatabase/Sources/ArticlesDatabase/StatusesTable.swift:22 | DatabaseTableName.statuses |

### Safari extension feed subscription

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Reader, Apple Safari, Safari Subscribe to Feed extension, macOS AppleScript interface, macOS Add Feed and Folder sheets |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Safari Subscribe to Feed extension | Safari toolbar button click |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | macOS Add Feed and Folder sheets | Add Feed sheet opens prefilled with the active Safari page URL |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Apple Safari | click on Subscribe to Feed toolbar button | attiva | Mac/SafariExtension/SafariExtensionHandler.swift:19 | func toolbarItemClicked |
| 2 | Apple Safari | Safari Subscribe to Feed extension | active browser window and tab page URL | chiama | Mac/SafariExtension/SafariExtensionHandler.swift:20 | activePageURL(in: window) |
| 3 | Safari Subscribe to Feed extension | macOS AppleScript interface | feed:<pageURL> custom URL scheme invocation | chiama | Mac/SafariExtension/SafariExtensionHandler.swift:24 | openFeedURL("feed:" + pageURL.absoluteString) |
| 4 | macOS AppleScript interface | macOS Add Feed and Folder sheets | normalized feed URL to prefill Add Feed sheet | chiama | Mac/Scripting/AppDelegate+Scriptability.swift:88 | self.addFeed(normalizedURLString) |

### Share extension and Siri App Intent feed queueing

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Reader, macOS Share extension, iOS Share extension, iOS Add Feed App Intent, App Group shared container, Account manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | macOS Share extension | macOS Share sheet Add Feed action |
| controllo dell'interfaccia | iOS Share extension | iOS Share sheet Add Feed action |
| comando | iOS Add Feed App Intent | Shortcuts/Siri AddFeedAppIntent execution |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | App Group shared container | Feed subscription request written to extension_feed_add_request.plist |
| state change | Account manager | Main app ingests queued request and subscribes to feed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | macOS Share extension | shared web page URL and chosen folder | attiva | Mac/ShareExtension/ShareViewController.swift:36 | override func loadView() |
| 2 | Reader | iOS Share extension | shared web page URL and chosen folder | attiva | iOS/ShareExtension/ShareViewController.swift:20 | ShareAddFeedViewController() |
| 3 | Reader | iOS Add Feed App Intent | Shortcuts/Siri Add Feed URL and account parameters | attiva | iOS/AppIntents/AddFeedAppIntent.swift:36 | func perform() async throws |
| 4 | App Group shared container | macOS Share extension | serialized accounts and folders list (extension_containers.plist) | legge | Mac/ShareExtension/ShareViewController.swift:39 | ExtensionContainersFile.read() |
| 5 | App Group shared container | iOS Share extension | serialized accounts and folders list (extension_containers.plist) | legge | Shared/ShareExtension/ExtensionContainersFile.swift:52 | static func read() |
| 6 | macOS Share extension | App Group shared container | queued feed add request (extension_feed_add_request.plist) | scrive | Shared/ShareExtension/ExtensionFeedAddRequestFile.swift:23 | extension_feed_add_request.plist |
| 7 | iOS Share extension | App Group shared container | queued feed add request (extension_feed_add_request.plist) | scrive | Shared/ShareExtension/ExtensionFeedAddRequestFile.swift:23 | extension_feed_add_request.plist |
| 8 | iOS Add Feed App Intent | App Group shared container | queued feed add request (extension_feed_add_request.plist) | scrive | iOS/AppIntents/AddFeedAppIntent.swift:69 | ExtensionFeedAddRequestFile.save(request) |
| 9 | App Group shared container | Account manager | NSFilePresenter notification delivering queued feed add requests | legge | Mac/AppDelegate.swift:247 | ExtensionFeedAddRequestFile.shared.start() |

### iCloud CloudKit two-way sync and silent push updates

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo, dati |
| nodes | Apple CloudKit, macOS app, iOS app, Account manager, CloudKit sync delegate, Pending sync status, Article, Article status, OPML subscriptions file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | macOS app | Silent APNs CloudKit notification delivered on macOS |
| messaggio | iOS app | Silent APNs CloudKit notification delivered on iOS |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Apple CloudKit | Local status mutations uploaded to CloudKit Articles zone |
| state change | Article | Remote CloudKit articles merged locally |
| state change | Article status | Remote read/starred states applied locally |
| state change | OPML subscriptions file | Synced folder/feed list persisted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Apple CloudKit | macOS app | silent APNs CloudKit zone-change notification | chiama | Mac/AppDelegate.swift:328 | didReceiveRemoteNotification userInfo |
| 2 | Apple CloudKit | iOS app | silent APNs CloudKit zone-change notification | chiama | iOS/AppDelegate.swift:116 | didReceiveRemoteNotification userInfo |
| 3 | macOS app | Account manager | remote push payload dispatch | chiama | Mac/AppDelegate.swift:330 | AccountManager.shared.receiveRemoteNotification |
| 4 | iOS app | Account manager | remote push payload dispatch | chiama | iOS/AppDelegate.swift:119 | AccountManager.shared.receiveRemoteNotification |
| 5 | Account manager | CloudKit sync delegate | zone fetch and status sync trigger | chiama | Modules/Account/Sources/Account/CloudKit/CloudKitAccountDelegate.swift:144 | func receiveRemoteNotification |
| 6 | Pending sync status | CloudKit sync delegate | queued local read and starred mutations | legge | Modules/SyncDatabase/Sources/SyncDatabase/SyncStatusTable.swift:20 | static func selectForProcessing |
| 7 | CloudKit sync delegate | Apple CloudKit | pushed article status records and zone change queries | chiama | Modules/Account/Sources/Account/CloudKit/CloudKitArticlesZone.swift:141 | func saveNewArticles |
| 8 | CloudKit sync delegate | Article | synced remote articles | scrive | Modules/Account/Sources/Account/CloudKit/CloudKitAccountDelegate.swift:162 | func refreshAll() async throws |
| 9 | CloudKit sync delegate | Article status | synced remote read and starred states | scrive | Modules/Account/Sources/Account/CloudKit/CloudKitAccountDelegate.swift:249 | func refreshArticleStatus() |
| 10 | CloudKit sync delegate | OPML subscriptions file | updated feed and folder hierarchy | scrive | Modules/Account/Sources/Account/CloudKit/CloudKitAccountZoneDelegate.swift:192 | container.addFeedToTreeAtTopLevel(feed) |

### Third-party RSS service synchronization

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo, dati |
| nodes | Account manager, Keychain credentials manager, Apple Keychain, Feedbin sync delegate, Feedly OAuth and sync delegate, Miniflux sync delegate, NewsBlur sync delegate, Reader API sync delegate, Feedbin, Feedly, Miniflux server, NewsBlur, Reader API services, Pending sync status, Article, Article status |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Account manager | Account refresh or article status sync initiated across configured third-party accounts |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Article | Remote articles ingested into DB.sqlite3 |
| state change | Article status | Read and starred states reconciled with remote services |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Apple Keychain | Keychain credentials manager | stored account credentials and OAuth tokens | legge | Modules/Secrets/Sources/Secrets/CredentialsManager.swift:107 | public static func retrieveCredentials |
| 2 | Keychain credentials manager | Account manager | retrieved sync credentials | legge | Modules/Secrets/Sources/Secrets/CredentialsManager.swift:155 | return Credentials(type: |
| 3 | Pending sync status | Feedbin sync delegate | queued read and starred mutations | legge | Modules/Account/Sources/Account/Feedbin/FeedbinAccountDelegate.swift:93 | func syncArticleStatus() |
| 4 | Account manager | Feedbin sync delegate | refreshAll and status sync dispatch | chiama | Modules/Account/Sources/Account/Feedbin/FeedbinAccountDelegate.swift:70 | func refreshAll() async throws |
| 5 | Feedbin sync delegate | Feedbin | subscriptions, entries, unread, and starred API v2 calls | chiama | Modules/Account/Sources/Account/Feedbin/FeedbinAPICaller.swift:33 | https://api.feedbin.com/v2/ |
| 6 | Account manager | Feedly OAuth and sync delegate | refreshAll and marker sync dispatch | chiama | Modules/Account/Sources/Account/Feedly/FeedlyAccountDelegate.swift:140 | func refreshAll() async throws |
| 7 | Feedly OAuth and sync delegate | Feedly | collections, stream contents, and markers API calls | chiama | Modules/Account/Sources/Account/Feedly/FeedlyAPICaller.swift:53 | cloud.feedly.com |
| 8 | Account manager | Miniflux sync delegate | refreshAll and entry status sync dispatch | chiama | Modules/Account/Sources/Account/Miniflux/MinifluxAccountDelegate.swift:109 | func sendArticleStatus() |
| 9 | Miniflux sync delegate | Miniflux server | Miniflux v1 feeds, categories, and entries API calls | chiama | Modules/Account/Sources/Account/Miniflux/MinifluxAPICaller.swift:15 | entriesPageSize = 500 |
| 10 | Account manager | NewsBlur sync delegate | refreshAll and story status sync dispatch | chiama | Modules/Account/Sources/Account/NewsBlur/NewsBlurAccountDelegate.swift:59 | func refreshAll() async throws |
| 11 | NewsBlur sync delegate | NewsBlur | feeds, unread story hashes, and river stories requests | chiama | Modules/NewsBlur/Sources/NewsBlur/NewsBlurAPICaller.swift:17 | https://www.newsblur.com/ |
| 12 | Account manager | Reader API sync delegate | refreshAll and edit-tag status sync dispatch | chiama | Modules/Account/Sources/Account/ReaderAPI/ReaderAPIAccountDelegate.swift:110 | func refreshAll() async throws |
| 13 | Reader API sync delegate | Reader API services | Google Reader subscription, stream, and edit-tag requests | chiama | Modules/Account/Sources/Account/ReaderAPI/ReaderAPICaller.swift:630 | ReaderAPIEndpoints.editTag |
| 14 | Feedbin sync delegate | Article | downloaded Feedbin articles | scrive | Modules/ArticlesDatabase/Sources/ArticlesDatabase/ArticlesDatabase.swift:452 | CREATE TABLE if not EXISTS articles |
| 15 | Feedly OAuth and sync delegate | Article status | synchronized read and starred states | scrive | Modules/Account/Sources/Account/Feedly/FeedlyAccountDelegate.swift:428 | func refreshArticleStatus() |
| 16 | Miniflux sync delegate | Article status | synchronized Miniflux read and starred states | scrive | Modules/Account/Sources/Account/Miniflux/MinifluxAccountDelegate.swift:165 | func refreshArticleStatus() |
| 17 | NewsBlur sync delegate | Article status | synchronized NewsBlur read and starred states | scrive | Modules/Account/Sources/Account/NewsBlur/NewsBlurAccountDelegate.swift:168 | func refreshArticleStatus() |
| 18 | Reader API sync delegate | Article status | synchronized Reader API read and starred states | scrive | Modules/Account/Sources/Account/ReaderAPI/ReaderAPIAccountDelegate.swift:280 | func refreshArticleStatus() |

### OPML subscription import and export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Reader, macOS OPML import and export sheets, Account manager, Local feed refresher, Feed finder and parser, OPML subscriptions file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | macOS OPML import and export sheets | File -> Import Subscriptions / Export Subscriptions menu items |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | OPML subscriptions file | Imported folders and feeds written to Subscriptions.opml |
| shown value | macOS OPML import and export sheets | Exported OPML XML written to user-chosen file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | macOS OPML import and export sheets | Import OPML or Export OPML menu selection and file path | attiva | Mac/AppDelegate.swift:663 | func importOPMLFromFile |
| 2 | macOS OPML import and export sheets | Account manager | selected OPML file URL or target account for export | chiama | Mac/MainWindow/OPML/ImportOPMLWindowController.swift:86 | func importOPML(account: Account) |
| 3 | Account manager | Local feed refresher | OPML import dispatch | chiama | Modules/Account/Sources/Account/LocalAccount/LocalAccountDelegate.swift:70 | func importOPML(opmlFile: URL) |
| 4 | Local feed refresher | Feed finder and parser | OPML XML bytes to parse into folders and feed items | chiama | Modules/Account/Sources/Account/OPMLFile.swift:90 | func parsedOPMLItems |
| 5 | Local feed refresher | OPML subscriptions file | merged Subscriptions.opml outline | scrive | Modules/Account/Sources/Account/OPMLFile.swift:45 | func save() |
| 6 | OPML subscriptions file | macOS OPML import and export sheets | serialized OPML XML document for user export | legge | Mac/MainWindow/OPML/ExportOPMLWindowController.swift:104 | OPMLExporter.OPMLString |

### iOS Home Screen widget snapshot refresh and deep linking

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo, funzionale, dati |
| nodes | iOS app, Article, iOS Widget data encoder, App Group shared container, iOS Widget extension, Reader, iOS Feeds sidebar screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | iOS app | iOS app enters background or finishes background refresh |
| controllo dell'interfaccia | iOS Widget extension | User taps an article or section in the iOS Home Screen widget |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | App Group shared container | Updated widget-data.json written for WidgetKit |
| shown value | iOS Feeds sidebar screen | Target smart feed and article opened via deep link |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | iOS app | iOS Widget data encoder | background transition or refresh completion trigger | chiama | iOS/AppDelegate.swift:188 | WidgetDataEncoder.shared?.encode() |
| 2 | Article | iOS Widget data encoder | latest Today, Unread, and Starred articles | legge | Shared/Widget/WidgetDataEncoder.swift:17 | final class WidgetDataEncoder |
| 3 | iOS Widget data encoder | App Group shared container | widget-data.json snapshot and widgetImages thumbnails | scrive | Shared/Widget/WidgetDataEncoder.swift:39 | widget-data.json |
| 4 | App Group shared container | iOS Widget extension | decoded WidgetData timeline entries | legge | Widget/TimelineProvider.swift:51 | WidgetDataDecoder.decodeWidgetData() |
| 5 | Reader | iOS Widget extension | tap on a widget article or smart feed | attiva | Widget/TimelineProvider.swift:45 | func getTimeline |
| 6 | iOS Widget extension | iOS Feeds sidebar screen | nnw:// deep link with smart feed and article id | chiama | iOS/SceneDelegate.swift:155 | WidgetDeepLink.unread |

### New-article local notifications and quick status actions

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo, funzionale |
| nodes | Account manager, Local notification manager, Apple User Notifications, Reader, macOS app, iOS app, Article status |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Account manager | New unread articles downloaded for a feed with notifications enabled |
| controllo dell'interfaccia | Apple User Notifications | User triggers Mark as Read or Mark as Starred on a delivered notification |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Apple User Notifications | Local OS alert banner presented for new article |
| state change | Article status | Notified article marked read or starred |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account manager | Local notification manager | AccountDidDownloadArticles notification with new unread articles | chiama | Shared/UserNotifications/UserNotificationManager.swift:33 | AccountDidDownloadArticles |
| 2 | Local notification manager | Apple User Notifications | UNNotificationRequest with feed title, article summary, and action category | chiama | Shared/UserNotifications/UserNotificationManager.swift:47 | sendNotification(feed: feed, article: article) |
| 3 | Reader | Apple User Notifications | tap on Mark as Read or Mark as Starred notification action | attiva | Shared/UserNotifications/UserNotificationManager.swift:20 | MARK_AS_READ |
| 4 | Apple User Notifications | macOS app | UNNotificationResponse action callback | chiama | Mac/AppDelegate.swift:1095 | func handleStatusNotification |
| 5 | Apple User Notifications | iOS app | UNNotificationResponse action callback | chiama | iOS/AppDelegate.swift:235 | UserNotificationManager.ActionIdentifier.markAsRead |
| 6 | macOS app | Article status | read or starred status update for notified article | scrive | Mac/AppDelegate.swift:1087 | func handleMarkAsRead |
| 7 | iOS app | Article status | read or starred status update for notified article | scrive | iOS/AppDelegate.swift:512 | account.markArticles(articleIDs: |

### Custom article theme download and installation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, macOS AppleScript interface, iOS Feeds sidebar screen, Article renderer and theme engine, Publisher web and feed servers, Article themes directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | macOS AppleScript interface | netnewswire://theme/ URL opened on macOS |
| rotta | iOS Feeds sidebar screen | netnewswire://theme/ URL opened on iOS |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Article themes directory | Downloaded .nnwtheme archive unpacked and registered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | macOS AppleScript interface | netnewswire://theme/add?url=... link or .nnwtheme file open | attiva | Mac/Scripting/AppDelegate+Scriptability.swift:56 | netnewswire://theme/ |
| 2 | Reader | iOS Feeds sidebar screen | netnewswire://theme/add?url=... link or .nnwtheme file open | attiva | iOS/SceneDelegate.swift:132 | urlComponents.host == "theme" |
| 3 | macOS AppleScript interface | Article renderer and theme engine | remote theme archive URL | chiama | Mac/Scripting/AppDelegate+Scriptability.swift:64 | ArticleThemeDownloader.shared.downloadTheme |
| 4 | iOS Feeds sidebar screen | Article renderer and theme engine | remote theme archive URL | chiama | iOS/SceneDelegate.swift:134 | ArticleThemeDownloader.shared.downloadTheme |
| 5 | Article renderer and theme engine | Publisher web and feed servers | HTTP/HTTPS GET for zipped .nnwtheme archive (max 10 MB) | chiama | Shared/ArticleStyles/ArticleThemeDownloader.swift:50 | Downloader.shared.download(url |
| 6 | Article renderer and theme engine | Article themes directory | unzipped .nnwtheme package installed on disk | scrive | Shared/ArticleStyles/ArticleThemeDownloader.swift:74 | unzipFile(at: movedFileLocation) |

### Article sharing to MarsEdit and Micro.blog

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Reader, macOS main window, macOS External app sharing commands, MarsEdit and Micro.blog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | macOS main window | Share -> MarsEdit or Micro.blog command on macOS |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | MarsEdit and Micro.blog | Target macOS blogging app launched with article draft |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | macOS main window | Send to MarsEdit or Send to Micro.blog menu selection | attiva | Shared/ExtensionPoints/SendToMarsEditCommand.swift:24 | func sendObject |
| 2 | macOS main window | macOS External app sharing commands | selected article pasteboard payload and text selection | chiama | Shared/ExtensionPoints/SendToMicroBlogCommand.swift:30 | func sendObject |
| 3 | macOS External app sharing commands | MarsEdit and Micro.blog | app launch and Apple Event draft post payload | chiama | Shared/ExtensionPoints/SendToMarsEditCommand.swift:37 | app.launchIfNeeded() |

### AppleScript feed and article automation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Reader, macOS AppleScript interface, Account manager, Article |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | macOS AppleScript interface | External AppleScript or osascript invocation targeting NetNewsWire.sdef |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Account manager | Scripted feed or folder created or removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | macOS AppleScript interface | AppleScript query, create, or delete command | attiva | Mac/Scripting/AppDelegate+Scriptability.swift:96 | override func performDefaultImplementation() |
| 2 | macOS AppleScript interface | Account manager | scriptable feed/folder creation, deletion, or selection query | chiama | Mac/Scripting/AppDelegate+Scriptability.swift:103 | ScriptableFeed.handleCreateElement |
| 3 | Article | macOS AppleScript interface | scriptable article properties (title, URL, authors, read/starred) | legge | Mac/Scripting/AppDelegate+Scriptability.swift:29 | scriptingCurrentArticle |

### Scheduled feed refresh, status sync, and iOS background refresh

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | macOS Feed refresh and status sync timers, iOS Background feed refresh task, Account manager, iOS Widget data encoder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | macOS Feed refresh and status sync timers | RunLoop Timer firing on configured refresh interval or 2m/30m sync interval |
| orario | iOS Background feed refresh task | iOS BGTaskScheduler executing com.ranchero.NetNewsWire.FeedRefresh |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Account manager | All active accounts refreshed and pending status changes flushed |
| state change | iOS Widget data encoder | Widget snapshot refreshed in background on iOS |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | macOS Feed refresh and status sync timers | Account manager | periodic AccountRefreshTimer and 2-minute ArticleStatusSyncTimer callbacks | chiama | Shared/Timer/AccountRefreshTimer.swift:27 | timedRefresh(nil) |
| 2 | iOS Background feed refresh task | Account manager | BGAppRefreshTask refreshAll invocation | chiama | iOS/AppDelegate.swift:467 | AccountManager.shared.refreshAll |
| 3 | iOS Background feed refresh task | iOS Widget data encoder | post-refresh encodeAndWait call | chiama | iOS/AppDelegate.swift:469 | WidgetDataEncoder.shared?.encodeAndWait() |

### Icon, favicon, HTML metadata, and thumbnail caching

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Icon and thumbnail pipeline, HTML metadata record, Image metadata record, Downloaded image disk cache, Publisher web and feed servers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Icon and thumbnail pipeline | Feed icon, favicon, avatar, or article thumbnail requested by sidebar, timeline, or background prefetch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | HTML metadata record | Site icon and Open Graph URLs cached in HTMLMetadata.db |
| state change | Image metadata record | Image metadata and LRU access dates updated in Images.db |
| state change | Downloaded image disk cache | Image binary stored on disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | HTML metadata record | Icon and thumbnail pipeline | cached site favicon, touch icon, and Open Graph image URLs | legge | Modules/HTMLMetadata/Sources/HTMLMetadata/HTMLMetadataDownloader.swift:84 | HTMLMetadataDatabase.shared.cachedRecord |
| 2 | Image metadata record | Icon and thumbnail pipeline | cached image validation headers and recent failure entries | legge | Modules/Images/Sources/Images/IconImageDownloader.swift:74 | ImageDatabase.shared.recentlyFailed |
| 3 | Icon and thumbnail pipeline | Publisher web and feed servers | HTTP GET for web page HTML, favicons, avatars, and thumbnails | chiama | Modules/Images/Sources/Images/DownloadedImageCache.swift:312 | Downloader.shared.download(imageURL |
| 4 | Icon and thumbnail pipeline | HTML metadata record | parsed HTML head metadata and HTTP status code | scrive | Modules/HTMLMetadata/Sources/HTMLMetadata/HTMLMetadataDownloader.swift:170 | HTMLMetadataDatabase.shared.save(record |
| 5 | Icon and thumbnail pipeline | Image metadata record | downloaded image dimensions, ETag, nextCheck, and access timestamp | scrive | Modules/Images/Sources/Images/DownloadedImageCache.swift:373 | ImageDatabase.shared.saveDownloadedImage |
| 6 | Icon and thumbnail pipeline | Downloaded image disk cache | scaled icon or thumbnail image bytes | scrive | Modules/Images/Sources/Images/DownloadedImageCache.swift:479 | static func saveToDisk(_ diskCache: BinaryDiskCache |

### macOS Sparkle software update check and crash report submission

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | macOS app, macOS Sparkle software updater, Ranchero Software Appcast, macOS Crash reporter, Ranchero Crash Reporter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | macOS app | macOS applicationDidFinishLaunching initializes Sparkle and checks pending crash reports |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Ranchero Software Appcast | Latest macOS release metadata checked |
| external message | Ranchero Crash Reporter | Pending crash report uploaded when approved or automatic |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | macOS app | macOS Sparkle software updater | updater startup or Check for Updates action | chiama | Mac/AppDelegate.swift:184 | softwareUpdater?.start() |
| 2 | macOS Sparkle software updater | Ranchero Software Appcast | HTTPS GET for release or beta appcast XML feed | chiama | Mac/Resources/Info.plist:81 | https://ranchero.com/downloads/netnewswire-release.xml |
| 3 | macOS app | macOS Crash reporter | startup check for pending PLCrashReporter crash dump | chiama | Mac/AppDelegate.swift:283 | CrashReporter.check(crashReporter: crashReporter) |
| 4 | macOS Crash reporter | Ranchero Crash Reporter | multipart/form-data POST with formatted crashlog text | chiama | Mac/CrashReporter/CrashReporter.swift:49 | https://services.netnewswire.com/reportCrash.php |

### Diagnostics, Error Log, and CloudKit cleanup inspection

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Reader, macOS Inspector and diagnostic windows, iOS Settings and Account screens, Error log entry, Account manager, CloudKit sync delegate, Apple CloudKit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | macOS Inspector and diagnostic windows | Window -> Error Log / CloudKit Stats menu items on macOS |
| controllo dell'interfaccia | iOS Settings and Account screens | Settings diagnostic rows on iOS |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | macOS Inspector and diagnostic windows | Error history and CloudKit statistics rendered |
| state change | Apple CloudKit | Orphaned CloudKit records purged when cleanup runs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | macOS Inspector and diagnostic windows | open Error Log, Account Stats, or CloudKit Stats window | attiva | Mac/AppDelegate.swift:578 | func showErrorLog |
| 2 | Reader | iOS Settings and Account screens | open Error Log, Account Stats, or CloudKit Stats screen | attiva | iOS/Settings/SettingsView.swift:59 | navigationRow(.errorLog, destination: .errorLog) |
| 3 | Error log entry | macOS Inspector and diagnostic windows | persisted sync and Keychain error records | legge | Modules/ErrorLog/Sources/ErrorLog/ErrorLogDatabase.swift:19 | CREATE TABLE if not EXISTS errors |
| 4 | Error log entry | iOS Settings and Account screens | persisted sync and Keychain error records | legge | Modules/ErrorLog/Sources/ErrorLog/ErrorLogTable.swift:14 | static let name = "errors" |
| 5 | macOS Inspector and diagnostic windows | Account manager | CloudKit cleanup trigger | chiama | Modules/Account/Sources/Account/Account.swift:1143 | public func cleanUpCloudKit |
| 6 | Account manager | CloudKit sync delegate | cleanUpCloudKit execution | chiama | Modules/Account/Sources/Account/CloudKit/CloudKitAccountDelegate.swift:756 | func cleanUpCloudKit |
| 7 | CloudKit sync delegate | Apple CloudKit | zone scan and stale CloudKit record deletion | chiama | Modules/Account/Sources/Account/CloudKit/CloudKitAccountDelegate.swift:756 | func cleanUpCloudKit |

### Continuous integration linting, secret generation, and macOS/iOS testing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI and build pipeline, Keychain credentials manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to main or pull_request triggering .github/workflows/ci.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Keychain credentials manager | SecretKey.swift generated for compilation |
| shown value | CI and build pipeline | SwiftLint, macOS NetNewsWire-CI, iOS NetNewsWire-iOS test suites, and zero-warning gate verified |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push to main or pull request | attiva | .github/workflows/ci.yml:4 | pull_request: |
| 2 | Github Actions | CI and build pipeline | SwiftLint, macOS test plan, and iOS Simulator test plan jobs on macos-26 | chiama | .github/workflows/ci.yml:28 | swiftlint lint --strict |
| 3 | CI and build pipeline | Keychain credentials manager | GYB code generation of SecretKey.swift from SecretKey.swift.gyb | scrive | .github/workflows/ci.yml:40 | ./buildscripts/updateSecrets.sh |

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
| xcode-target | . | NetNewsWire.xcodeproj/project.pbxproj |
| swift-package | Modules/Account | Modules/Account/Package.swift |
| swift-package | Modules/ActivityLog | Modules/ActivityLog/Package.swift |
| swift-package | Modules/Articles | Modules/Articles/Package.swift |
| swift-package | Modules/ArticlesDatabase | Modules/ArticlesDatabase/Package.swift |
| swift-package | Modules/CloudKitSync | Modules/CloudKitSync/Package.swift |
| swift-package | Modules/ErrorLog | Modules/ErrorLog/Package.swift |
| swift-package | Modules/FeedFinder | Modules/FeedFinder/Package.swift |
| swift-package | Modules/HTMLMetadata | Modules/HTMLMetadata/Package.swift |
| swift-package | Modules/Images | Modules/Images/Package.swift |
| swift-package | Modules/NewsBlur | Modules/NewsBlur/Package.swift |
| swift-package | Modules/RSCore | Modules/RSCore/Package.swift |
| swift-package | Modules/RSDatabase | Modules/RSDatabase/Package.swift |
| swift-package | Modules/RSParser | Modules/RSParser/Package.swift |
| swift-package | Modules/RSTree | Modules/RSTree/Package.swift |
| swift-package | Modules/RSWeb | Modules/RSWeb/Package.swift |
| swift-package | Modules/Secrets | Modules/Secrets/Package.swift |
| swift-package | Modules/SyncDatabase | Modules/SyncDatabase/Package.swift |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NetNewsWire | module | app | desktop | yes | . | xcodebuild | NetNewsWire.xcodeproj/project.pbxproj | NetNewsWire.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved | swift, objective-c, javascript, html, css, applescript, xml, json | `[{"tool": "swift", "version": "6.2", "declared_in": "xcconfig/NetNewsWire_project.xcconfig:54"}, {"tool": "xcode", "version": "26.6", "declared_in": ".github/workflows/ci.yml:43"}]` | swift, objective-c, appkit, swiftui, webkit, usernotifications, sparkle, plcrashreporter, zip, applescript, sqlite | The macOS feed reader app (RSS, Atom, JSON Feed), an AppKit application with AppleScript support and Sparkle updates. |
| NetNewsWireTests | support | test |  | no | . | xcodebuild | NetNewsWire.xcodeproj/project.pbxproj | NetNewsWire.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved | swift, applescript | `[{"tool": "swift", "version": "6.2", "declared_in": "xcconfig/NetNewsWire_project.xcconfig:54"}]` | swift, xctest, swift-testing, applescript | XCTest bundle of the macOS app: article rendering, formatting, timeline layout, sharing, theme and AppleScript tests. |
| NetNewsWire-iOS | module | app | ios | yes | . | xcodebuild | NetNewsWire.xcodeproj/project.pbxproj | NetNewsWire.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved | swift, objective-c, javascript, html, css, xml, json | `[{"tool": "swift", "version": "6.2", "declared_in": "xcconfig/NetNewsWire_project.xcconfig:54"}, {"tool": "xcode", "version": "26.6", "declared_in": ".github/workflows/ci.yml:88"}]` | swift, objective-c, uikit, swiftui, webkit, safariservices, widgetkit, backgroundtasks, appintents, usernotifications, zip, sqlite | The iOS feed reader app, a UIKit application with background refresh, App Intents and embedded Share and Widget extensions. |
| NetNewsWire-iOSTests | support | test |  | no | . | xcodebuild | NetNewsWire.xcodeproj/project.pbxproj | NetNewsWire.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "xcconfig/NetNewsWire_project.xcconfig:54"}]` | swift, swift-testing, uikit | Swift Testing bundle of the iOS app: activity item sources, defaults migration and label sizing. |
| Subscribe to Feed | module | plugin |  | no | . | xcodebuild | NetNewsWire.xcodeproj/project.pbxproj | NetNewsWire.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved | swift, xml | `[{"tool": "swift", "version": "6.2", "declared_in": "xcconfig/NetNewsWire_project.xcconfig:54"}]` | swift, safariservices | Safari app extension of the macOS app that subscribes to the feed of the current page. |
| NetNewsWire Share Extension | module | plugin |  | no | . | xcodebuild | NetNewsWire.xcodeproj/project.pbxproj | NetNewsWire.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved | swift, javascript, xml | `[{"tool": "swift", "version": "6.2", "declared_in": "xcconfig/NetNewsWire_project.xcconfig:54"}]` | swift, appkit | macOS Share extension that adds a shared page's feed to an account of NetNewsWire. |
| NetNewsWire iOS Share Extension | module | plugin |  | no | . | xcodebuild | NetNewsWire.xcodeproj/project.pbxproj | NetNewsWire.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved | swift, javascript, xml | `[{"tool": "swift", "version": "6.2", "declared_in": "xcconfig/NetNewsWire_project.xcconfig:54"}]` | swift, uikit | iOS Share extension that adds a shared page's feed to an account and folder of NetNewsWire. |
| NetNewsWire iOS Widget Extension | module | plugin |  | no | . | xcodebuild | NetNewsWire.xcodeproj/project.pbxproj | NetNewsWire.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved | swift, xml, json | `[{"tool": "swift", "version": "6.2", "declared_in": "xcconfig/NetNewsWire_project.xcconfig:54"}]` | swift, widgetkit, swiftui | WidgetKit extension of the iOS app that shows unread, today and starred articles on the home screen. |
| Account | module | library |  | no | Modules/Account | swift | Modules/Account/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Modules/Account/Package.swift:1"}]` | swift, swiftpm, cloudkit, authenticationservices, sqlite, xctest, swift-testing | Accounts, feeds and folders, with the sync delegates for local, CloudKit, Feedbin, Feedly, NewsBlur and Reader-compatible services. |
| ActivityLog | module | library |  | no | Modules/ActivityLog | swift | Modules/ActivityLog/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Modules/ActivityLog/Package.swift:1"}]` | swift, swiftpm, swift-testing | Records the app's activities (kind, owner, state, data size) for display. |
| Articles | module | library |  | no | Modules/Articles | swift | Modules/Articles/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Modules/Articles/Package.swift:1"}]` | swift, swiftpm, swift-testing | The article model: Article, ArticleStatus, Author and Attachment. |
| ArticlesDatabase | module | library |  | no | Modules/ArticlesDatabase | swift | Modules/ArticlesDatabase/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Modules/ArticlesDatabase/Package.swift:1"}]` | swift, swiftpm, sqlite, fts4, swift-testing | SQLite store of articles, statuses, authors and full-text search for an account. |
| CloudKitSync | module | library |  | no | Modules/CloudKitSync | swift | Modules/CloudKitSync/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Modules/CloudKitSync/Package.swift:1"}]` | swift, swiftpm, cloudkit, xctest | CloudKit zone operations, error handling and logging shared by iCloud sync. |
| ErrorLog | module | library |  | no | Modules/ErrorLog | swift | Modules/ErrorLog/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Modules/ErrorLog/Package.swift:1"}]` | swift, swiftpm, sqlite, swift-testing | SQLite-backed log of the errors the app shows to the user. |
| FeedFinder | module | library |  | no | Modules/FeedFinder | swift | Modules/FeedFinder/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Modules/FeedFinder/Package.swift:1"}]` | swift, swiftpm, xctest | Finds the feeds of a web page from its URL and HTML. |
| HTMLMetadata | module | library |  | no | Modules/HTMLMetadata | swift | Modules/HTMLMetadata/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Modules/HTMLMetadata/Package.swift:1"}]` | swift, swiftpm, sqlite | Downloads and caches in SQLite the HTML metadata of web pages. |
| Images | module | library |  | no | Modules/Images | swift | Modules/Images/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Modules/Images/Package.swift:1"}]` | swift, swiftpm, sqlite, swift-testing | Downloads and caches favicons, feed icons, author avatars and article thumbnails. |
| NewsBlur | module | library |  | no | Modules/NewsBlur | swift | Modules/NewsBlur/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Modules/NewsBlur/Package.swift:1"}]` | swift, swiftpm, xctest, swift-testing | Client of the NewsBlur API and its models. |
| RSCore | module | library |  | no | Modules/RSCore | swift | Modules/RSCore/Package.swift |  | swift, objective-c | `[{"tool": "swift", "version": "6.2", "declared_in": "Modules/RSCore/Package.swift:1"}]` | swift, objective-c, swiftpm, xctest, swift-testing | Shared Foundation, AppKit and UIKit utilities used by every other module. |
| RSDatabase | module | library |  | no | Modules/RSDatabase | swift | Modules/RSDatabase/Package.swift |  | swift, objective-c | `[{"tool": "swift", "version": "6.2", "declared_in": "Modules/RSDatabase/Package.swift:1"}]` | swift, objective-c, swiftpm, sqlite, fmdb, swift-testing | SQLite database queue and table helpers on top of FMDB. |
| RSParser | module | library |  | no | Modules/RSParser | swift | Modules/RSParser/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Modules/RSParser/Package.swift:1"}]` | swift, swiftpm, tidemark, rss, atom, jsonfeed, opml, xctest, swift-testing | Parsers for RSS, Atom, JSON Feed, OPML and HTML metadata. |
| RSTree | module | library |  | no | Modules/RSTree | swift | Modules/RSTree/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Modules/RSTree/Package.swift:1"}]` | swift, swiftpm | Tree of nodes and a tree controller for outline views such as the sidebar. |
| RSWeb | module | library |  | no | Modules/RSWeb | swift | Modules/RSWeb/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Modules/RSWeb/Package.swift:1"}]` | swift, swiftpm, xctest, swift-testing | HTTP downloading with conditional GET, caching and rate-limit handling. |
| Secrets | module | library |  | no | Modules/Secrets | swift | Modules/Secrets/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Modules/Secrets/Package.swift:1"}]` | swift, swiftpm, security-keychain, gyb | Credentials in the keychain and the service API keys generated at build time from a GYB template. |
| SyncDatabase | module | library |  | no | Modules/SyncDatabase | swift | Modules/SyncDatabase/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Modules/SyncDatabase/Package.swift:1"}]` | swift, swiftpm, sqlite, swift-testing | SQLite store of the article statuses that wait to be sent to a sync service. |

## 7. Edges between modules

| kind | from | to | declared_in | via |
| --- | --- | --- | --- | --- |
| project-reference | NetNewsWire | Subscribe to Feed | NetNewsWire.xcodeproj/project.pbxproj:1235 | xcode-target-dependency |
| project-reference | NetNewsWire | NetNewsWire Share Extension | NetNewsWire.xcodeproj/project.pbxproj:1220 | xcode-target-dependency |
| project-reference | NetNewsWireTests | NetNewsWire | NetNewsWire.xcodeproj/project.pbxproj:1240 | xcode-target-dependency |
| project-reference | NetNewsWire-iOS | NetNewsWire iOS Share Extension | NetNewsWire.xcodeproj/project.pbxproj:1225 | xcode-target-dependency |
| project-reference | NetNewsWire-iOS | NetNewsWire iOS Widget Extension | NetNewsWire.xcodeproj/project.pbxproj:1215 | xcode-target-dependency |
| project-reference | NetNewsWire-iOSTests | NetNewsWire-iOS | NetNewsWire.xcodeproj/project.pbxproj:1230 | xcode-target-dependency |
| project-reference | NetNewsWire | Account | NetNewsWire.xcodeproj/project.pbxproj:817 | xcode-local-package-dependency |
| project-reference | NetNewsWire | ErrorLog | NetNewsWire.xcodeproj/project.pbxproj:818 | xcode-local-package-dependency |
| project-reference | NetNewsWire | Secrets | NetNewsWire.xcodeproj/project.pbxproj:819 | xcode-local-package-dependency |
| project-reference | NetNewsWire | Articles | NetNewsWire.xcodeproj/project.pbxproj:822 | xcode-local-package-dependency |
| project-reference | NetNewsWire | ArticlesDatabase | NetNewsWire.xcodeproj/project.pbxproj:823 | xcode-local-package-dependency |
| project-reference | NetNewsWire | SyncDatabase | NetNewsWire.xcodeproj/project.pbxproj:824 | xcode-local-package-dependency |
| project-reference | NetNewsWire | RSWeb | NetNewsWire.xcodeproj/project.pbxproj:826 | xcode-local-package-dependency |
| project-reference | NetNewsWire | HTMLMetadata | NetNewsWire.xcodeproj/project.pbxproj:827 | xcode-local-package-dependency |
| project-reference | NetNewsWire | ActivityLog | NetNewsWire.xcodeproj/project.pbxproj:828 | xcode-local-package-dependency |
| project-reference | NetNewsWire | Images | NetNewsWire.xcodeproj/project.pbxproj:829 | xcode-local-package-dependency |
| project-reference | NetNewsWire | RSParser | NetNewsWire.xcodeproj/project.pbxproj:830 | xcode-local-package-dependency |
| project-reference | NetNewsWire | RSCore | NetNewsWire.xcodeproj/project.pbxproj:831 | xcode-local-package-dependency |
| project-reference | NetNewsWire | RSTree | NetNewsWire.xcodeproj/project.pbxproj:833 | xcode-local-package-dependency |
| project-reference | NetNewsWire | RSDatabase | NetNewsWire.xcodeproj/project.pbxproj:834 | xcode-local-package-dependency |
| project-reference | NetNewsWire-iOS | Account | NetNewsWire.xcodeproj/project.pbxproj:772 | xcode-local-package-dependency |
| project-reference | NetNewsWire-iOS | ErrorLog | NetNewsWire.xcodeproj/project.pbxproj:773 | xcode-local-package-dependency |
| project-reference | NetNewsWire-iOS | Articles | NetNewsWire.xcodeproj/project.pbxproj:774 | xcode-local-package-dependency |
| project-reference | NetNewsWire-iOS | ArticlesDatabase | NetNewsWire.xcodeproj/project.pbxproj:775 | xcode-local-package-dependency |
| project-reference | NetNewsWire-iOS | Secrets | NetNewsWire.xcodeproj/project.pbxproj:776 | xcode-local-package-dependency |
| project-reference | NetNewsWire-iOS | SyncDatabase | NetNewsWire.xcodeproj/project.pbxproj:777 | xcode-local-package-dependency |
| project-reference | NetNewsWire-iOS | RSWeb | NetNewsWire.xcodeproj/project.pbxproj:779 | xcode-local-package-dependency |
| project-reference | NetNewsWire-iOS | HTMLMetadata | NetNewsWire.xcodeproj/project.pbxproj:780 | xcode-local-package-dependency |
| project-reference | NetNewsWire-iOS | ActivityLog | NetNewsWire.xcodeproj/project.pbxproj:781 | xcode-local-package-dependency |
| project-reference | NetNewsWire-iOS | Images | NetNewsWire.xcodeproj/project.pbxproj:782 | xcode-local-package-dependency |
| project-reference | NetNewsWire-iOS | RSParser | NetNewsWire.xcodeproj/project.pbxproj:783 | xcode-local-package-dependency |
| project-reference | NetNewsWire-iOS | RSCore | NetNewsWire.xcodeproj/project.pbxproj:784 | xcode-local-package-dependency |
| project-reference | NetNewsWire-iOS | RSTree | NetNewsWire.xcodeproj/project.pbxproj:785 | xcode-local-package-dependency |
| project-reference | NetNewsWire-iOS | RSDatabase | NetNewsWire.xcodeproj/project.pbxproj:786 | xcode-local-package-dependency |
| project-reference | NetNewsWire Share Extension | Account | NetNewsWire.xcodeproj/project.pbxproj:682 | xcode-local-package-dependency |
| project-reference | NetNewsWire Share Extension | RSCore | NetNewsWire.xcodeproj/project.pbxproj:683 | xcode-local-package-dependency |
| project-reference | NetNewsWire iOS Share Extension | Account | NetNewsWire.xcodeproj/project.pbxproj:705 | xcode-local-package-dependency |
| project-reference | NetNewsWire iOS Share Extension | RSCore | NetNewsWire.xcodeproj/project.pbxproj:706 | xcode-local-package-dependency |
| project-reference | NetNewsWire iOS Share Extension | RSTree | NetNewsWire.xcodeproj/project.pbxproj:707 | xcode-local-package-dependency |
| project-reference | NetNewsWire iOS Share Extension | Images | NetNewsWire.xcodeproj/project.pbxproj:708 | xcode-local-package-dependency |
| project-reference | NetNewsWire iOS Widget Extension | RSWeb | NetNewsWire.xcodeproj/project.pbxproj:661 | xcode-local-package-dependency |
| project-reference | NetNewsWireTests | Articles | NetNewsWire.xcodeproj/project.pbxproj:860 | xcode-local-package-dependency |
| project-reference | NetNewsWireTests | RSCore | NetNewsWire.xcodeproj/project.pbxproj:861 | xcode-local-package-dependency |
| project-reference | NetNewsWireTests | RSParser | NetNewsWire.xcodeproj/project.pbxproj:862 | xcode-local-package-dependency |
| project-reference | Account | ActivityLog | Modules/Account/Package.swift:14 | swift-package-path-dependency |
| project-reference | Account | Articles | Modules/Account/Package.swift:15 | swift-package-path-dependency |
| project-reference | Account | ArticlesDatabase | Modules/Account/Package.swift:16 | swift-package-path-dependency |
| project-reference | Account | CloudKitSync | Modules/Account/Package.swift:17 | swift-package-path-dependency |
| project-reference | Account | FeedFinder | Modules/Account/Package.swift:18 | swift-package-path-dependency |
| project-reference | Account | Secrets | Modules/Account/Package.swift:19 | swift-package-path-dependency |
| project-reference | Account | ErrorLog | Modules/Account/Package.swift:20 | swift-package-path-dependency |
| project-reference | Account | SyncDatabase | Modules/Account/Package.swift:21 | swift-package-path-dependency |
| project-reference | Account | RSWeb | Modules/Account/Package.swift:22 | swift-package-path-dependency |
| project-reference | Account | RSParser | Modules/Account/Package.swift:23 | swift-package-path-dependency |
| project-reference | Account | RSCore | Modules/Account/Package.swift:24 | swift-package-path-dependency |
| project-reference | Account | RSDatabase | Modules/Account/Package.swift:25 | swift-package-path-dependency |
| project-reference | Account | NewsBlur | Modules/Account/Package.swift:26 | swift-package-path-dependency |
| project-reference | Articles | RSCore | Modules/Articles/Package.swift:14 | swift-package-path-dependency |
| project-reference | ArticlesDatabase | Articles | Modules/ArticlesDatabase/Package.swift:14 | swift-package-path-dependency |
| project-reference | ArticlesDatabase | RSCore | Modules/ArticlesDatabase/Package.swift:15 | swift-package-path-dependency |
| project-reference | ArticlesDatabase | RSParser | Modules/ArticlesDatabase/Package.swift:16 | swift-package-path-dependency |
| project-reference | ArticlesDatabase | RSDatabase | Modules/ArticlesDatabase/Package.swift:17 | swift-package-path-dependency |
| project-reference | CloudKitSync | RSCore | Modules/CloudKitSync/Package.swift:14 | swift-package-path-dependency |
| project-reference | ErrorLog | RSCore | Modules/ErrorLog/Package.swift:14 | swift-package-path-dependency |
| project-reference | ErrorLog | RSDatabase | Modules/ErrorLog/Package.swift:15 | swift-package-path-dependency |
| project-reference | FeedFinder | RSWeb | Modules/FeedFinder/Package.swift:14 | swift-package-path-dependency |
| project-reference | FeedFinder | RSParser | Modules/FeedFinder/Package.swift:15 | swift-package-path-dependency |
| project-reference | FeedFinder | RSCore | Modules/FeedFinder/Package.swift:16 | swift-package-path-dependency |
| project-reference | FeedFinder | ActivityLog | Modules/FeedFinder/Package.swift:17 | swift-package-path-dependency |
| project-reference | HTMLMetadata | RSCore | Modules/HTMLMetadata/Package.swift:14 | swift-package-path-dependency |
| project-reference | HTMLMetadata | RSDatabase | Modules/HTMLMetadata/Package.swift:15 | swift-package-path-dependency |
| project-reference | HTMLMetadata | RSParser | Modules/HTMLMetadata/Package.swift:16 | swift-package-path-dependency |
| project-reference | HTMLMetadata | RSWeb | Modules/HTMLMetadata/Package.swift:17 | swift-package-path-dependency |
| project-reference | HTMLMetadata | ActivityLog | Modules/HTMLMetadata/Package.swift:18 | swift-package-path-dependency |
| project-reference | Images | RSCore | Modules/Images/Package.swift:14 | swift-package-path-dependency |
| project-reference | Images | RSDatabase | Modules/Images/Package.swift:15 | swift-package-path-dependency |
| project-reference | Images | RSParser | Modules/Images/Package.swift:16 | swift-package-path-dependency |
| project-reference | Images | RSWeb | Modules/Images/Package.swift:17 | swift-package-path-dependency |
| project-reference | Images | Account | Modules/Images/Package.swift:18 | swift-package-path-dependency |
| project-reference | Images | Articles | Modules/Images/Package.swift:19 | swift-package-path-dependency |
| project-reference | Images | HTMLMetadata | Modules/Images/Package.swift:20 | swift-package-path-dependency |
| project-reference | Images | ActivityLog | Modules/Images/Package.swift:21 | swift-package-path-dependency |
| project-reference | NewsBlur | Secrets | Modules/NewsBlur/Package.swift:14 | swift-package-path-dependency |
| project-reference | NewsBlur | RSWeb | Modules/NewsBlur/Package.swift:15 | swift-package-path-dependency |
| project-reference | NewsBlur | RSParser | Modules/NewsBlur/Package.swift:16 | swift-package-path-dependency |
| project-reference | NewsBlur | RSCore | Modules/NewsBlur/Package.swift:17 | swift-package-path-dependency |
| project-reference | RSParser | RSCore | Modules/RSParser/Package.swift:15 | swift-package-path-dependency |
| project-reference | RSWeb | RSParser | Modules/RSWeb/Package.swift:14 | swift-package-path-dependency |
| project-reference | RSWeb | RSCore | Modules/RSWeb/Package.swift:15 | swift-package-path-dependency |
| project-reference | Secrets | ErrorLog | Modules/Secrets/Package.swift:15 | swift-package-path-dependency |
| project-reference | Secrets | RSCore | Modules/Secrets/Package.swift:16 | swift-package-path-dependency |
| project-reference | SyncDatabase | Articles | Modules/SyncDatabase/Package.swift:14 | swift-package-path-dependency |
| project-reference | SyncDatabase | RSCore | Modules/SyncDatabase/Package.swift:15 | swift-package-path-dependency |
| project-reference | SyncDatabase | RSDatabase | Modules/SyncDatabase/Package.swift:16 | swift-package-path-dependency |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
| SQLite | database | Modules/ArticlesDatabase/Sources/ArticlesDatabase/ArticlesDatabase.swift:452, Modules/RSDatabase/Sources/RSDatabaseObjC/FMDatabase.h:1 | sqlite | Modules/ArticlesDatabase/Sources/ArticlesDatabase/ArticlesDatabase.swift::ArticlesDatabase, Modules/SyncDatabase/Sources/SyncDatabase/SyncDatabase.swift::SyncDatabase, Modules/Account/Sources/Account/FeedSettingsDatabase.swift::FeedSettingsDatabase, Modules/HTMLMetadata/Sources/HTMLMetadata/HTMLMetadataDatabase.swift::HTMLMetadataDatabase, Modules/Images/Sources/Images/ImageDatabase.swift::ImageDatabase, Modules/ErrorLog/Sources/ErrorLog/ErrorLogDatabase.swift::ErrorLogDatabase |
| Apple Keychain | autenticazione | Modules/Secrets/Sources/Secrets/CredentialsManager.swift:46 |  | Modules/Secrets/Sources/Secrets/CredentialsManager.swift::CredentialsManager |
| Apple CloudKit | servizio o API | Modules/Account/Sources/Account/CloudKit/CloudKitAccountDelegate.swift:115, Modules/Account/Sources/Account/AccountManager.swift:51 |  | Modules/Account/Sources/Account/CloudKit/CloudKitAccountDelegate.swift::CloudKitAccountDelegate, Modules/Account/Sources/Account/CloudKit/CloudKitAccountZone.swift::CloudKitAccountZone, Modules/Account/Sources/Account/CloudKit/CloudKitArticlesZone.swift::CloudKitArticlesZone |
| Apple User Notifications | servizio o API | Shared/UserNotifications/UserNotificationManager.swift:12 |  | Shared/UserNotifications/UserNotificationManager.swift::UserNotificationManager, Mac/AppDelegate.swift::AppDelegate, iOS/AppDelegate.swift::AppDelegate |
| Apple Safari | servizio o API | Mac/SafariExtension/SafariExtensionHandler.swift:9 |  | Mac/SafariExtension/SafariExtensionHandler.swift::SafariExtensionHandler |
| Feedbin | servizio o API | Modules/Account/Sources/Account/Feedbin/FeedbinAPICaller.swift:33 |  | Modules/Account/Sources/Account/Feedbin/FeedbinAPICaller.swift::FeedbinAPICaller, Modules/Account/Sources/Account/Feedbin/FeedbinAccountDelegate.swift::FeedbinAccountDelegate |
| Feedbin Article Extractor | servizio o API | Mac/MainWindow/MainWindowController.swift:1771, iOS/Article/WebViewController.swift:812 |  | Mac/MainWindow/MainWindowController.swift::MainWindowController, iOS/Article/WebViewController.swift::WebViewController |
| Feedly | servizio o API | Modules/Account/Sources/Account/Feedly/FeedlyAPICaller.swift:53, Modules/Account/Sources/Account/Feedly/OAuthAuthorizationClient+Feedly.swift:19 |  | Modules/Account/Sources/Account/Feedly/FeedlyAPICaller.swift::FeedlyAPICaller, Modules/Account/Sources/Account/Feedly/FeedlyAccountDelegate.swift::FeedlyAccountDelegate |
| Miniflux server | servizio o API | Modules/Account/Sources/Account/Miniflux/MinifluxAPICaller.swift:52 |  | Modules/Account/Sources/Account/Miniflux/MinifluxAPICaller.swift::MinifluxAPICaller, Modules/Account/Sources/Account/Miniflux/MinifluxAccountDelegate.swift::MinifluxAccountDelegate |
| NewsBlur | servizio o API | Modules/NewsBlur/Sources/NewsBlur/NewsBlurAPICaller.swift:17 |  | Modules/NewsBlur/Sources/NewsBlur/NewsBlurAPICaller.swift::NewsBlurAPICaller, Modules/Account/Sources/Account/NewsBlur/NewsBlurAccountDelegate.swift::NewsBlurAccountDelegate |
| Reader API services | servizio o API | Modules/Account/Sources/Account/ReaderAPI/ReaderAPIVariant.swift:20, Modules/Account/Sources/Account/ReaderAPI/ReaderAPIVariant.swift:22, Modules/Account/Sources/Account/ReaderAPI/ReaderAPIVariant.swift:24 |  | Modules/Account/Sources/Account/ReaderAPI/ReaderAPICaller.swift::ReaderAPICaller, Modules/Account/Sources/Account/ReaderAPI/ReaderAPIAccountDelegate.swift::ReaderAPIAccountDelegate |
| Publisher web and feed servers | servizio o API | Modules/FeedFinder/Sources/FeedFinder/FeedFinder.swift:40, Modules/HTMLMetadata/Sources/HTMLMetadata/HTMLMetadataDownloader.swift:153 |  | Modules/Account/Sources/Account/LocalAccount/LocalAccountRefresher.swift::LocalAccountRefresher, Modules/FeedFinder/Sources/FeedFinder/FeedFinder.swift::FeedFinder, Modules/Images/Sources/Images/DownloadedImageCache.swift::DownloadedImageCache, Shared/ArticleStyles/ArticleThemeDownloader.swift::ArticleThemeDownloader |
| Ranchero Software Appcast | servizio o API | Mac/Resources/Info.plist:81, Mac/Resources/Info.plist:50 |  | Mac/AppDelegate.swift::AppDelegate |
| Ranchero Crash Reporter | servizio o API | Mac/CrashReporter/CrashReporter.swift:49 |  | Mac/CrashReporter/CrashReporter.swift::CrashReporter |
| MarsEdit and Micro.blog | servizio o API | Shared/ExtensionPoints/SendToMarsEditCommand.swift:18, Shared/ExtensionPoints/SendToMicroBlogCommand.swift:19 |  | Shared/ExtensionPoints/SendToMarsEditCommand.swift::SendToMarsEditCommand, Shared/ExtensionPoints/SendToMicroBlogCommand.swift::SendToMicroBlogCommand |
| Github Actions | servizio o API | .github/workflows/ci.yml:19 | github.actions | .github/workflows/ci.yml |

## 9. Entry points

### main

| module | symbol | at |
| --- | --- | --- |
| NetNewsWire | Mac/AppDelegate.swift::AppDelegate | Mac/AppDelegate.swift:30 |
| NetNewsWire-iOS | iOS/AppDelegate.swift::AppDelegate | iOS/AppDelegate.swift:23 |
| NetNewsWire iOS Widget Extension | Widget/WidgetBundle.swift::NetNewsWireWidgets | Widget/WidgetBundle.swift:91 |

### extension

| module | symbol | at |
| --- | --- | --- |
| Subscribe to Feed | Mac/SafariExtension/SafariExtensionHandler.swift::SafariExtensionHandler | Mac/SafariExtension/SafariExtensionHandler.swift:17 |
| NetNewsWire Share Extension | Mac/ShareExtension/ShareViewController.swift::ShareViewController | Mac/ShareExtension/ShareViewController.swift:13 |
| NetNewsWire iOS Share Extension | iOS/ShareExtension/ShareViewController.swift::ShareViewController | iOS/ShareExtension/ShareViewController.swift:16 |

### app_intent

| module | symbol | at |
| --- | --- | --- |
| NetNewsWire-iOS | iOS/AppIntents/AddFeedAppIntent.swift::AddFeedAppIntent | iOS/AppIntents/AddFeedAppIntent.swift:12 |

### applescript

| module | symbol | at |
| --- | --- | --- |
| NetNewsWire | Mac/Scripting/AppDelegate+Scriptability.swift::NetNewsWireCreateElementCommand | Mac/Scripting/AppDelegate+Scriptability.swift:93 |
| NetNewsWire | Mac/Scripting/AppDelegate+Scriptability.swift::NetNewsWireDeleteCommand | Mac/Scripting/AppDelegate+Scriptability.swift:121 |

### route

| module | method | path | literal | handler | at |
| --- | --- | --- | --- | --- | --- |
| NetNewsWire | URL | netnewswire://theme/ | netnewswire://theme/ | Mac/Scripting/AppDelegate+Scriptability.swift::AppDelegate.getURL | Mac/Scripting/AppDelegate+Scriptability.swift:56 |
| NetNewsWire | URL | x-netnewswire-feed: | x-netnewswire-feed: | Mac/Scripting/AppDelegate+Scriptability.swift::AppDelegate.getURL | Mac/Scripting/AppDelegate+Scriptability.swift:76 |
| NetNewsWire | URL | feed: | feed: | Mac/Scripting/AppDelegate+Scriptability.swift::AppDelegate.getURL | Mac/Scripting/AppDelegate+Scriptability.swift:78 |
| NetNewsWire-iOS | URL | feed: | feed: | iOS/SceneDelegate.swift::SceneDelegate.scene | iOS/SceneDelegate.swift:146 |
| NetNewsWire-iOS | URL | feeds: | feeds: | iOS/SceneDelegate.swift::SceneDelegate.scene | iOS/SceneDelegate.swift:146 |
| NetNewsWire-iOS | URL | netnewswire://theme | netnewswire | iOS/SceneDelegate.swift::SceneDelegate.scene | iOS/SceneDelegate.swift:132 |
| NetNewsWire-iOS | URL | nnw://showunread | WidgetDeepLink.unread | iOS/SceneDelegate.swift::SceneDelegate.scene | iOS/SceneDelegate.swift:155 |
| NetNewsWire-iOS | URL | nnw://showtoday | WidgetDeepLink.today | iOS/SceneDelegate.swift::SceneDelegate.scene | iOS/SceneDelegate.swift:174 |
| NetNewsWire-iOS | URL | nnw://showstarred | WidgetDeepLink.starred | iOS/SceneDelegate.swift::SceneDelegate.scene | iOS/SceneDelegate.swift:193 |
| Account | URL | netnewswire://auth/feedly | netnewswire://auth/feedly | Modules/Account/Sources/Account/Feedly/OAuthAccountAuthorizationOperation.swift::OAuthAccountAuthorizationOperation | Modules/Account/Sources/Account/Feedly/OAuthAuthorizationClient+Feedly.swift:19 |

### scheduled

| module | symbol | at |
| --- | --- | --- |
| NetNewsWire | Shared/Timer/AccountRefreshTimer.swift::AccountRefreshTimer | Shared/Timer/AccountRefreshTimer.swift:13 |
| NetNewsWire | Shared/Timer/ArticleStatusSyncTimer.swift::ArticleStatusSyncTimer | Shared/Timer/ArticleStatusSyncTimer.swift:12 |
| NetNewsWire-iOS | iOS/AppDelegate.swift::AppDelegate.performBackgroundFeedRefresh | iOS/AppDelegate.swift:394 |

### push_notification

| module | symbol | at |
| --- | --- | --- |
| NetNewsWire | Mac/AppDelegate.swift::AppDelegate.application | Mac/AppDelegate.swift:328 |
| NetNewsWire-iOS | iOS/AppDelegate.swift::AppDelegate.application | iOS/AppDelegate.swift:116 |

### test

| module | at |
| --- | --- |
| NetNewsWireTests | NetNewsWire-CI.xctestplan:41 |
| NetNewsWire-iOSTests | NetNewsWire-iOS.xctestplan:24 |
| Account | Modules/Account/Package.swift:52 |
| ActivityLog | Modules/ActivityLog/Package.swift:25 |
| Articles | Modules/Articles/Package.swift:27 |
| ArticlesDatabase | Modules/ArticlesDatabase/Package.swift:34 |
| CloudKitSync | Modules/CloudKitSync/Package.swift:28 |
| ErrorLog | Modules/ErrorLog/Package.swift:31 |
| FeedFinder | Modules/FeedFinder/Package.swift:35 |
| Images | Modules/Images/Package.swift:43 |
| NewsBlur | Modules/NewsBlur/Package.swift:30 |
| RSCore | Modules/RSCore/Package.swift:40 |
| RSDatabase | Modules/RSDatabase/Package.swift:33 |
| RSParser | Modules/RSParser/Package.swift:27 |
| RSWeb | Modules/RSWeb/Package.swift:31 |
| SyncDatabase | Modules/SyncDatabase/Package.swift:33 |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| NetNewsWire | URL | feed: | Mac/SafariExtension/SafariExtensionHandler.swift:24 | Mac/Scripting/AppDelegate+Scriptability.swift::AppDelegate.getURL |
| NetNewsWire-iOS | URL | nnw://showunread | Shared/Widget/WidgetDeepLinks.swift:24 | iOS/SceneDelegate.swift::SceneDelegate.scene |
| NetNewsWire-iOS | URL | nnw://showtoday | Shared/Widget/WidgetDeepLinks.swift:30 | iOS/SceneDelegate.swift::SceneDelegate.scene |
| NetNewsWire-iOS | URL | nnw://showstarred | Shared/Widget/WidgetDeepLinks.swift:36 | iOS/SceneDelegate.swift::SceneDelegate.scene |
| Account | URL | netnewswire://auth/feedly | Mac/Preferences/Accounts/AccountsPreferencesViewController.swift:194 | Modules/Account/Sources/Account/Feedly/OAuthAccountAuthorizationOperation.swift::OAuthAccountAuthorizationOperation |
| Account | URL | netnewswire://auth/feedly | iOS/Settings/AddAccountView.swift:163 | Modules/Account/Sources/Account/Feedly/OAuthAccountAuthorizationOperation.swift::OAuthAccountAuthorizationOperation |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| Apple CloudKit | Private database CKContainer zone synchronization for feeds, folders, and article statuses | Modules/Account/Sources/Account/CloudKit/CloudKitAccountDelegate.swift:115 |
| Apple CloudKit | NSUbiquitousKeyValueStore sync for unread article content sync preference | Modules/Account/Sources/Account/AccountManager.swift:51 |
| Feedbin | HTTPS REST JSON API v2 sync of subscriptions, tags, entries, and read/starred status | Modules/Account/Sources/Account/Feedbin/FeedbinAPICaller.swift:33 |
| Feedbin Article Extractor | HMAC-SHA1 signed GET request to extract.feedbin.com/parser for macOS reader view | Mac/MainWindow/MainWindowController.swift:1771 |
| Feedbin Article Extractor | HMAC-SHA1 signed GET request to extract.feedbin.com/parser for iOS reader view | iOS/Article/WebViewController.swift:812 |
| Feedly | OAuth 2.0 authenticated Feedly Cloud v3 REST API calls | Modules/Account/Sources/Account/Feedly/FeedlyAPICaller.swift:53 |
| Miniflux server | Miniflux v1 REST API calls to user-configured endpoint | Modules/Account/Sources/Account/Miniflux/MinifluxAPICaller.swift:52 |
| NewsBlur | Session-authenticated HTTPS API calls to newsblur.com | Modules/NewsBlur/Sources/NewsBlur/NewsBlurAPICaller.swift:17 |
| Reader API services | Google Reader API calls to FreshRSS, Inoreader, BazQux, or The Old Reader | Modules/Account/Sources/Account/ReaderAPI/ReaderAPICaller.swift:630 |
| Publisher web and feed servers | HTTP GET feed autodiscovery from publisher HTML pages | Modules/FeedFinder/Sources/FeedFinder/FeedFinder.swift:40 |
| Publisher web and feed servers | Conditional HTTP GET feed downloads for local accounts | Modules/Account/Sources/Account/LocalAccount/LocalAccountRefresher.swift:78 |
| Publisher web and feed servers | HTTP GET site HTML metadata for favicons and Open Graph images | Modules/HTMLMetadata/Sources/HTMLMetadata/HTMLMetadataDownloader.swift:153 |
| Publisher web and feed servers | HTTP GET image downloads for favicons, avatars, and thumbnails | Modules/Images/Sources/Images/DownloadedImageCache.swift:312 |
| Publisher web and feed servers | HTTP GET download of remote zipped .nnwtheme bundles | Shared/ArticleStyles/ArticleThemeDownloader.swift:50 |
| Ranchero Software Appcast | Sparkle 2 appcast XML update check on macOS | Mac/AppDelegate.swift:184 |
| Ranchero Crash Reporter | Multipart POST of formatted PLCrashReporter crash log | Mac/CrashReporter/CrashReporter.swift:49 |
| Apple Keychain | SecItemAdd/SecItemCopyMatching/SecItemDelete credential operations | Modules/Secrets/Sources/Secrets/CredentialsManager.swift:46 |
| Apple User Notifications | Local UNUserNotificationCenter alert scheduling and badge management | Shared/UserNotifications/UserNotificationManager.swift:47 |
| MarsEdit and Micro.blog | Launches MarsEdit and sends selected article via Apple Events | Shared/ExtensionPoints/SendToMarsEditCommand.swift:37 |
| MarsEdit and Micro.blog | Launches Micro.blog and sends selected article via Apple Events | Shared/ExtensionPoints/SendToMicroBlogCommand.swift:39 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| articles_db/articles | SQLite table | Modules/ArticlesDatabase/Sources/ArticlesDatabase/ArticlesDatabase.swift:452 | entità | Modules/ArticlesDatabase/Sources/ArticlesDatabase/ArticlesTable.swift::ArticlesTable, Modules/Account/Sources/Account/LocalAccount/LocalAccountRefresher.swift::LocalAccountRefresher | Modules/ArticlesDatabase/Sources/ArticlesDatabase/ArticlesTable.swift::ArticlesTable, Shared/Widget/WidgetDataEncoder.swift::WidgetDataEncoder |
| articles_db/statuses | SQLite table | Modules/ArticlesDatabase/Sources/ArticlesDatabase/ArticlesDatabase.swift:454 | entità | Modules/ArticlesDatabase/Sources/ArticlesDatabase/StatusesTable.swift::StatusesTable, Mac/MainWindow/Timeline/TimelineViewController.swift::TimelineViewController, iOS/AppDelegate.swift::AppDelegate | Modules/ArticlesDatabase/Sources/ArticlesDatabase/StatusesTable.swift::StatusesTable |
| articles_db/search | SQLite FTS4 virtual table | Modules/ArticlesDatabase/Sources/ArticlesDatabase/ArticlesDatabase.swift:460 | entità | Modules/ArticlesDatabase/Sources/ArticlesDatabase/SearchTable.swift::SearchTable | Modules/ArticlesDatabase/Sources/ArticlesDatabase/SearchTable.swift::SearchTable, iOS/MainTimeline/MainTimelineViewController.swift::MainTimelineViewController |
| sync_db/syncStatus | SQLite table | Modules/SyncDatabase/Sources/SyncDatabase/SyncDatabase.swift:90 | entità | Modules/SyncDatabase/Sources/SyncDatabase/SyncStatusTable.swift::SyncStatusTable, Modules/Account/Sources/Account/CloudKit/CloudKitAccountDelegate.swift::CloudKitAccountDelegate, Modules/Account/Sources/Account/Feedbin/FeedbinAccountDelegate.swift::FeedbinAccountDelegate | Modules/SyncDatabase/Sources/SyncDatabase/SyncStatusTable.swift::SyncStatusTable |
| feed_settings_db/feedSettings | SQLite table | Modules/Account/Sources/Account/FeedSettingsDatabase.swift:275 | entità | Modules/Account/Sources/Account/FeedSettingsDatabase.swift::FeedSettingsDatabase | Modules/Account/Sources/Account/FeedSettingsDatabase.swift::FeedSettingsDatabase, Modules/Account/Sources/Account/LocalAccount/LocalAccountRefresher.swift::LocalAccountRefresher |
| account_settings_db/accountSettings | SQLite table (legacy migration read) | Modules/Account/Sources/Account/AccountSettingsDatabase.swift:37 | entità |  | Modules/Account/Sources/Account/AccountSettingsDatabase.swift::AccountSettingsDatabase, Modules/Account/Sources/Account/AccountSettings.swift::AccountSettings |
| html_metadata_db/metadata | SQLite table | Modules/HTMLMetadata/Sources/HTMLMetadata/HTMLMetadataDatabase.swift:45 | entità | Modules/HTMLMetadata/Sources/HTMLMetadata/HTMLMetadataDatabase.swift::HTMLMetadataDatabase | Modules/HTMLMetadata/Sources/HTMLMetadata/HTMLMetadataDatabase.swift::HTMLMetadataDatabase, Modules/HTMLMetadata/Sources/HTMLMetadata/HTMLMetadataDownloader.swift::HTMLMetadataDownloader |
| images_db/downloadedImage | SQLite table | Modules/Images/Sources/Images/ImageDatabase.swift:40 | entità | Modules/Images/Sources/Images/ImageDatabase.swift::ImageDatabase, Modules/Images/Sources/Images/DownloadedImageCache.swift::DownloadedImageCache | Modules/Images/Sources/Images/ImageDatabase.swift::ImageDatabase, Modules/Images/Sources/Images/DownloadedImageCache.swift::DownloadedImageCache |
| images_db/downloadFailure | SQLite table | Modules/Images/Sources/Images/ImageDatabase.swift:37 | entità | Modules/Images/Sources/Images/IconImageDownloader.swift::IconImageDownloader, Modules/Images/Sources/Images/DownloadedImageCache.swift::DownloadedImageCache | Modules/Images/Sources/Images/IconImageDownloader.swift::IconImageDownloader, Modules/Images/Sources/Images/FaviconDownloader.swift::FaviconDownloader |
| images_db/homePageFavicon | SQLite table | Modules/Images/Sources/Images/ImageDatabase.swift:38 | entità | Modules/Images/Sources/Images/FaviconDownloader.swift::FaviconDownloader | Modules/Images/Sources/Images/FaviconDownloader.swift::FaviconDownloader |
| images_db/homePageIcon | SQLite table | Modules/Images/Sources/Images/ImageDatabase.swift:39 | entità | Modules/Images/Sources/Images/HomePageIconDownloader.swift::HomePageIconDownloader | Modules/Images/Sources/Images/HomePageIconDownloader.swift::HomePageIconDownloader |
| error_log_db/errors | SQLite table | Modules/ErrorLog/Sources/ErrorLog/ErrorLogDatabase.swift:19 | entità | Modules/ErrorLog/Sources/ErrorLog/ErrorLogDatabase.swift::ErrorLogDatabase, Modules/Secrets/Sources/Secrets/CredentialsManager.swift::CredentialsManager | Modules/ErrorLog/Sources/ErrorLog/ErrorLogDatabase.swift::ErrorLogDatabase |
| fs/Subscriptions.opml | OPML XML file | Modules/Account/Sources/Account/Account.swift:259 | filesystem | Modules/Account/Sources/Account/OPMLFile.swift::OPMLFile | Modules/Account/Sources/Account/OPMLFile.swift::OPMLFile, Mac/MainWindow/OPML/ExportOPMLWindowController.swift::ExportOPMLWindowController |
| app_group/extension_containers.plist | App Group plist file | Shared/ShareExtension/ExtensionContainersFile.swift:23 | filesystem | Shared/ShareExtension/ExtensionContainersFile.swift::ExtensionContainersFile | Shared/ShareExtension/ExtensionContainersFile.swift::ExtensionContainersFile, Mac/ShareExtension/ShareViewController.swift::ShareViewController |
| app_group/extension_feed_add_request.plist | App Group plist queue file | Shared/ShareExtension/ExtensionFeedAddRequestFile.swift:23 | filesystem | Shared/ShareExtension/ExtensionFeedAddRequestFile.swift::ExtensionFeedAddRequestFile, iOS/AppIntents/AddFeedAppIntent.swift::AddFeedAppIntent | Shared/ShareExtension/ExtensionFeedAddRequestFile.swift::ExtensionFeedAddRequestFile |
| app_group/widget-data.json | App Group JSON snapshot | Shared/Widget/WidgetDataEncoder.swift:39 | filesystem | Shared/Widget/WidgetDataEncoder.swift::WidgetDataEncoder | Widget/TimelineProvider.swift::Provider |
| fs/themes | Themes folder (.nnwtheme bundles) | Shared/ArticleStyles/ArticleThemesManager.swift:18 | filesystem | Shared/ArticleStyles/ArticleThemeDownloader.swift::ArticleThemeDownloader | Shared/ArticleStyles/ArticleThemesManager.swift::ArticleThemesManager |
| fs/image_disk_cache | BinaryDiskCache directory | Modules/Images/Sources/Images/DownloadedImageCache.swift:479 | filesystem | Modules/Images/Sources/Images/DownloadedImageCache.swift::DownloadedImageCache | Modules/Images/Sources/Images/DownloadedImageCache.swift::DownloadedImageCache |
| keychain/credentials | Apple Keychain items | Modules/Secrets/Sources/Secrets/CredentialsManager.swift:46 | autenticazione | Modules/Secrets/Sources/Secrets/CredentialsManager.swift::CredentialsManager | Modules/Secrets/Sources/Secrets/CredentialsManager.swift::CredentialsManager |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:5 | MERCURY_CLIENT_ID | Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:30 |
| Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:5 | MERCURY_CLIENT_SECRET | Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:30 |
| Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:5 | FEEDLY_CLIENT_ID | Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:30 |
| Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:5 | FEEDLY_CLIENT_SECRET | Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:30 |
| Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:5 | INOREADER_APP_ID | Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:30 |
| Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:5 | INOREADER_APP_KEY | Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:30 |
| Modules/Account/Sources/Account/Feedly/FeedlyAccountDelegate.swift:64 | FEEDLY_DEV_ACCESS_TOKEN | Modules/Account/Sources/Account/Feedly/FeedlyAccountDelegate.swift:64 |
| Modules/RSCore/Sources/RSCore/Platform.swift:32 | XCTestConfigurationFilePath | Modules/RSCore/Sources/RSCore/Platform.swift:32, Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:59 |
| Mac/Resources/Info.plist:80 | SUFeedURL | Mac/AppDelegate.swift:171 |
| Mac/Resources/Info.plist:49 | FeedURLForTestBuilds | Mac/AppDelegate.swift:172 |
| Mac/Resources/Info.plist:5, iOS/Resources/Info.plist:5 | AppGroup | Shared/ShareExtension/ExtensionFeedAddRequestFile.swift:21, Shared/Widget/WidgetDataEncoder.swift:29 |
| buildscripts/ci-build.sh:12 | ENCRYPTION_SECRET | buildscripts/ci-build.sh:12 |
| buildscripts/ci-build.sh:23 | KEY_SECRET | buildscripts/ci-build.sh:23 |
| .github/workflows/ci.yml:40 | PROJECT_DIR | NetNewsWire.xcodeproj/xcshareddata/xcschemes/NetNewsWire.xcscheme:13, buildscripts/updateSecrets.sh:5 |
| buildscripts/quiet_build_and_test.sh:22 | OS_ACTIVITY_MODE | buildscripts/quiet_build_and_test.sh:22 |
| buildscripts/ci-build.sh:40 | SCHEME | buildscripts/ci-build.sh:40 |
| buildscripts/ci-build.sh:40 | DESTINATION | buildscripts/ci-build.sh:40 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | targets | shell | also_in | needs | in_daodan | interactive | whole_system | runner | scope | configured_in | before | note | surface | launcher | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | Secrets |  |  | . | PROJECT_DIR="$GITHUB_WORKSPACE", ./buildscripts/updateSecrets.sh | ci | dichiarato | .github/workflows/ci.yml:40 | PROJECT_DIR="$GITHUB_WORKSPACE" ./buildscripts/updateSecrets.sh | Generates gitignored Modules/Secrets/Sources/Secrets/SecretKey.swift from SecretKey.swift.gyb in CI before compiling macOS or iOS targets. | Secrets, NetNewsWire, NetNewsWire-iOS, Account, NewsBlur | yes | .github/workflows/ci.yml:85 | `{"env": [{"name": "GITHUB_WORKSPACE", "at": ".github/workflows/ci.yml:40"}, {"name": "PROJECT_DIR", "at": ".github/workflows/ci.yml:40"}], "files": [{"name": "Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb", "at": "Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:1"}, {"name": "buildscripts/gyb", "at": "buildscripts/updateSecrets.sh:10"}], "tools": [{"name": "python3", "at": "buildscripts/gyb:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | Secrets |  |  | . | ./buildscripts/updateSecrets.sh | project | dichiarato | NetNewsWire.xcodeproj/xcshareddata/xcschemes/NetNewsWire.xcscheme:13 | ${PROJECT_DIR}/buildscripts/updateSecrets.sh | Xcode scheme BuildAction PreAction that runs GYB to generate SecretKey.swift from SecretKey.swift.gyb before local builds. | Secrets, NetNewsWire, NetNewsWire-iOS, Account, NewsBlur | yes | NetNewsWire.xcodeproj/xcshareddata/xcschemes/NetNewsWire-iOS.xcscheme:13 | `{"env": [{"name": "PROJECT_DIR", "at": "NetNewsWire.xcodeproj/xcshareddata/xcschemes/NetNewsWire.xcscheme:13"}], "files": [{"name": "Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb", "at": "Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:1"}], "tools": [{"name": "python3", "at": "buildscripts/gyb:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | NetNewsWire |  |  | . | ./setup.sh | project | dichiarato | setup.sh:11 | SharedXcodeSettings | Interactively prompts for Apple Developer Team ID and organization identifier and writes ../SharedXcodeSettings/DeveloperSettings.xcconfig outside the repository. | NetNewsWire, NetNewsWire-iOS |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | xcodebuild, -project, NetNewsWire.xcodeproj, -scheme, NetNewsWire, -testPlan, NetNewsWire-CI, -xcconfig, .github/macos-ci-no-signing.xcconfig, -destination, platform=macOS,arch=arm64, -resultBundlePath, $result_bundle, test | ci | dichiarato | .github/workflows/ci.yml:55 | xcodebuild \ | Runs the macOS NetNewsWire-CI test plan (NetNewsWireTests minus ScriptingTests plus 11 Swift package test targets) without code signing in CI. | NetNewsWire, RSParser, RSCore, Account, RSDatabase, RSWeb, ErrorLog, Articles, ActivityLog, ArticlesDatabase, SyncDatabase, FeedFinder | yes |  | `{"env": [{"name": "RUNNER_TEMP", "at": ".github/workflows/ci.yml:50"}, {"name": "GITHUB_WORKSPACE", "at": ".github/workflows/ci.yml:40"}], "tools": [{"name": "xcodebuild", "at": ".github/workflows/ci.yml:55"}, {"name": "xcbeautify", "at": ".github/workflows/ci.yml:62"}]}` | not measured |  | yes | xctest | unit | NetNewsWire-CI.xctestplan:1 | `[{"root": ".", "argv": ["PROJECT_DIR=\"$GITHUB_WORKSPACE\"", "./buildscripts/updateSecrets.sh"], "declared_in": ".github/workflows/ci.yml:40"}, {"root": ".", "argv": ["sudo", "xcode-select", "-s", "/Applications/Xcode_26.6.app/Contents/Developer"], "declared_in": ".github/workflows/ci.yml:43"}]` | CI pipes output through xcbeautify and validates zero project warnings with ./buildscripts/fail_on_warnings.sh. |  |  |  |
| tests | NetNewsWire-iOSTests |  |  | . | xcodebuild, -project, NetNewsWire.xcodeproj, -scheme, NetNewsWire-iOS, -testPlan, NetNewsWire-iOS, -xcconfig, .github/ios-ci-no-signing.xcconfig, -destination, platform=iOS Simulator,name=iPhone 17, OTHER_SWIFT_FLAGS=$(inherited) -DDEBUG -DSKIP_APP_GROUP_ACCESS, -resultBundlePath, $result_bundle, test | ci | dichiarato | .github/workflows/ci.yml:100 | xcodebuild \ | Runs the iOS Simulator test plan (NetNewsWire-iOSTests) with App Group access skipped and no code signing in CI. | NetNewsWire-iOS | yes |  | `{"env": [{"name": "RUNNER_TEMP", "at": ".github/workflows/ci.yml:95"}, {"name": "GITHUB_WORKSPACE", "at": ".github/workflows/ci.yml:85"}], "tools": [{"name": "xcodebuild", "at": ".github/workflows/ci.yml:100"}, {"name": "xcbeautify", "at": ".github/workflows/ci.yml:108"}]}` | not measured |  |  | swift-testing | unit | NetNewsWire-iOS.xctestplan:1 | `[{"root": ".", "argv": ["PROJECT_DIR=\"$GITHUB_WORKSPACE\"", "./buildscripts/updateSecrets.sh"], "declared_in": ".github/workflows/ci.yml:85"}, {"root": ".", "argv": ["sudo", "xcode-select", "-s", "/Applications/Xcode_26.6.app/Contents/Developer"], "declared_in": ".github/workflows/ci.yml:88"}]` |  |  |  |  |
| builds |  |  |  | . | ./buildscripts/build_and_test.sh | project | dichiarato | buildscripts/build_and_test.sh:15 | xcodebuild \ | Clean-builds both the macOS and iOS schemes and then executes the macOS test suite. |  |  | buildscripts/quiet_build_and_test.sh:15 | `{"tools": [{"name": "xcodebuild", "at": "buildscripts/build_and_test.sh:15"}, {"name": "xcbeautify", "at": "buildscripts/build_and_test.sh:19"}]}` | not measured |  | yes |  |  |  |  |  |  |  |  |
| builds | NetNewsWire |  | buildscripts/build_and_test.sh:15 | . | xcodebuild, -project, $PROJECT_PATH, -scheme, NetNewsWire, -destination, platform=macOS,arch=arm64, clean, build | project | dichiarato | buildscripts/build_and_test.sh:15 | xcodebuild \ | Clean-builds the macOS NetNewsWire app target (including embedded Safari and Share extensions) for arm64. | Subscribe to Feed, NetNewsWire Share Extension | yes | buildscripts/quiet_build_and_test.sh:15 | `{"tools": [{"name": "xcodebuild", "at": "buildscripts/build_and_test.sh:15"}, {"name": "xcbeautify", "at": "buildscripts/build_and_test.sh:19"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | NetNewsWire-iOS |  | buildscripts/build_and_test.sh:22 | . | xcodebuild, -project, $PROJECT_PATH, -scheme, NetNewsWire-iOS, -destination, platform=iOS Simulator,name=iPhone 17, clean, build | project | dichiarato | buildscripts/build_and_test.sh:22 | xcodebuild \ | Clean-builds the iOS NetNewsWire-iOS app target (including Share and Widget extensions) for iOS Simulator. | NetNewsWire iOS Share Extension, NetNewsWire iOS Widget Extension | yes | buildscripts/quiet_build_and_test.sh:22 | `{"tools": [{"name": "xcodebuild", "at": "buildscripts/build_and_test.sh:22"}, {"name": "xcbeautify", "at": "buildscripts/build_and_test.sh:26"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | NetNewsWireTests |  | buildscripts/build_and_test.sh:31 | . | xcodebuild, -project, $PROJECT_PATH, -scheme, NetNewsWire, -destination, platform=macOS,arch=arm64, test | project | dichiarato | buildscripts/build_and_test.sh:31 | xcodebuild \ | Runs the full local macOS NetNewsWire test plan (NetNewsWireTests including ScriptingTests plus 12 Swift package test targets including ImagesTests). | NetNewsWire, RSWeb, RSCore, ErrorLog, Account, RSDatabase, ActivityLog, RSParser, Articles, ArticlesDatabase, SyncDatabase, FeedFinder, Images | yes | buildscripts/quiet_build_and_test.sh:31 | `{"tools": [{"name": "xcodebuild", "at": "buildscripts/build_and_test.sh:31"}, {"name": "xcbeautify", "at": "buildscripts/build_and_test.sh:35"}]}` | not measured |  |  | xctest | unit | NetNewsWire.xctestplan:1 |  |  |  |  |  |
| builds | NetNewsWire |  | buildscripts/build-local-test.sh:14 | . | xcodebuild, -project, $PROJECT_PATH, -scheme, NetNewsWire, -destination, platform=macOS, ARCHS=x86_64 arm64, ONLY_ACTIVE_ARCH=NO, build | project | dichiarato | buildscripts/build-local-test.sh:14 | xcodebuild \ | Builds a universal x86_64 + arm64 Debug macOS app bundle and copies it to ~/Desktop. |  | yes |  | `{"tools": [{"name": "xcodebuild", "at": "buildscripts/build-local-test.sh:14"}, {"name": "xcbeautify", "at": "buildscripts/build-local-test.sh:20"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | NetNewsWire |  | buildscripts/build-local-test-release-config.sh:23 | . | xcodebuild, -project, $PROJECT_PATH, -scheme, NetNewsWire, -configuration, Release, -destination, generic/platform=macOS, -archivePath, $ARCHIVE_PATH, -allowProvisioningUpdates, archive | project | dichiarato | buildscripts/build-local-test-release-config.sh:23 | xcodebuild \ | Archives a Release build of macOS NetNewsWire and exports a Developer ID-signed .app bundle. |  | yes |  | `{"tools": [{"name": "xcodebuild", "at": "buildscripts/build-local-test-release-config.sh:23"}, {"name": "xcbeautify", "at": "buildscripts/build-local-test-release-config.sh:30"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| builds |  |  | buildscripts/ci-build.sh:40 | . | xcodebuild, -scheme, $SCHEME, build, -destination, $DESTINATION, -showBuildTimingSummary, -allowProvisioningUpdates | project | dichiarato | buildscripts/ci-build.sh:40 | xcodebuild -scheme $SCHEME build | Legacy signed CI build script that decrypts certificates and provisioning profiles into a temporary keychain before invoking xcodebuild. |  | yes |  | `{"env": [{"name": "ENCRYPTION_SECRET", "at": "buildscripts/ci-build.sh:12"}, {"name": "KEY_SECRET", "at": "buildscripts/ci-build.sh:23"}, {"name": "SCHEME", "at": "buildscripts/ci-build.sh:40"}, {"name": "DESTINATION", "at": "buildscripts/ci-build.sh:40"}], "tools": [{"name": "xcodebuild", "at": "buildscripts/ci-build.sh:40"}]}` | not measured |  | yes |  |  |  |  |  |  |  |  |
| debug | NetNewsWire | macOS app |  | . |  | project | dichiarato | NetNewsWire.xcodeproj/xcshareddata/xcschemes/NetNewsWire.xcscheme:112 | Xcode.DebuggerFoundation.Debugger.LLDB | Launches and debugs the macOS NetNewsWire.app target under LLDB via the shared NetNewsWire Xcode scheme. |  |  |  |  | not measured |  |  |  |  |  |  |  | desktop | `{"tool": "xcode", "scheme": "NetNewsWire", "debugger": "Xcode.DebuggerFoundation.Debugger.LLDB", "configuration": "Debug"}` |  |
| debug | NetNewsWire-iOS | iOS app |  | . |  | project | dichiarato | NetNewsWire.xcodeproj/xcshareddata/xcschemes/NetNewsWire-iOS.xcscheme:69 | Xcode.DebuggerFoundation.Debugger.LLDB | Launches and debugs the iOS NetNewsWire.app target under LLDB via the shared NetNewsWire-iOS Xcode scheme. |  |  |  |  | not measured |  |  |  |  |  |  |  | ios | `{"tool": "xcode", "scheme": "NetNewsWire-iOS", "debugger": "Xcode.DebuggerFoundation.Debugger.LLDB", "configuration": "Debug"}` |  |
| tests | Account |  |  | Modules/Account | swift, test | convention | dichiarato | Modules/Account/Package.swift:52 | name: "AccountTests" | Runs AccountTests for the local Account Swift package. |  |  |  |  | not measured |  |  | swift test | unit |  | `[{"root": ".", "argv": ["./buildscripts/updateSecrets.sh"], "declared_in": "NetNewsWire.xcodeproj/xcshareddata/xcschemes/NetNewsWire.xcscheme:13"}]` |  |  |  | Modules/Account/Tests/AccountTests/AccountCredentialsTest.swift |
| tests | ActivityLog |  |  | Modules/ActivityLog | swift, test | convention | dichiarato | Modules/ActivityLog/Package.swift:25 | name: "ActivityLogTests" | Runs ActivityLogTests for the local ActivityLog Swift package. |  |  |  |  | not measured |  |  | swift test | unit |  |  |  |  |  | Modules/ActivityLog/Tests/ActivityLogTests/ActivityLogTests.swift |
| tests | Articles |  |  | Modules/Articles | swift, test | convention | dichiarato | Modules/Articles/Package.swift:27 | name: "ArticlesTests" | Runs ArticlesTests for the local Articles Swift package. |  |  |  |  | not measured |  |  | swift test | unit |  |  |  |  |  | Modules/Articles/Tests/ArticlesTests/AttachmentTests.swift |
| tests | ArticlesDatabase |  |  | Modules/ArticlesDatabase | swift, test | convention | dichiarato | Modules/ArticlesDatabase/Package.swift:34 | name: "ArticlesDatabaseTests" | Runs ArticlesDatabaseTests for the local ArticlesDatabase Swift package. |  |  |  |  | not measured |  |  | swift test | unit |  |  |  |  |  | Modules/ArticlesDatabase/Tests/ArticlesDatabaseTests/ArticleUpdateTests.swift |
| tests | CloudKitSync |  |  | Modules/CloudKitSync | swift, test | convention | dichiarato | Modules/CloudKitSync/Package.swift:28 | name: "CloudKitSyncTests" | Runs CloudKitSyncTests for the local CloudKitSync Swift package (not included in the Xcode test plans). |  |  |  |  | not measured |  |  | swift test | unit |  |  |  |  |  | Modules/CloudKitSync/Tests/CloudKitSyncTests/CloudKitSyncTests.swift |
| tests | ErrorLog |  |  | Modules/ErrorLog | swift, test | convention | dichiarato | Modules/ErrorLog/Package.swift:31 | name: "ErrorLogTests" | Runs ErrorLogTests for the local ErrorLog Swift package. |  |  |  |  | not measured |  |  | swift test | unit |  |  |  |  |  | Modules/ErrorLog/Tests/ErrorLogTests/ErrorLogDatabaseTests.swift |
| tests | FeedFinder |  |  | Modules/FeedFinder | swift, test | convention | dichiarato | Modules/FeedFinder/Package.swift:35 | name: "FeedFinderTests" | Runs FeedFinderTests for the local FeedFinder Swift package. |  |  |  |  | not measured |  |  | swift test | unit |  |  |  |  |  | Modules/FeedFinder/Tests/FeedFinderTests/FeedFinderTests.swift |
| tests | Images |  |  | Modules/Images | swift, test | convention | dichiarato | Modules/Images/Package.swift:43 | name: "ImagesTests" | Runs ImagesTests for the local Images Swift package (in NetNewsWire.xctestplan, omitted from NetNewsWire-CI.xctestplan). |  |  |  |  | not measured |  |  | swift test | unit |  | `[{"root": ".", "argv": ["./buildscripts/updateSecrets.sh"], "declared_in": "NetNewsWire.xcodeproj/xcshareddata/xcschemes/NetNewsWire.xcscheme:13"}]` |  |  |  | Modules/Images/Tests/ImagesTests/ArticleThumbnailFinderTests.swift |
| tests | NewsBlur |  |  | Modules/NewsBlur | swift, test | convention | dichiarato | Modules/NewsBlur/Package.swift:30 | name: "NewsBlurTests" | Runs NewsBlurTests for the local NewsBlur Swift package (not included in the Xcode test plans). |  |  |  |  | not measured |  |  | swift test | unit |  | `[{"root": ".", "argv": ["./buildscripts/updateSecrets.sh"], "declared_in": "NetNewsWire.xcodeproj/xcshareddata/xcschemes/NetNewsWire.xcscheme:13"}]` |  |  |  | Modules/NewsBlur/Tests/NewsBlurTests/NewsBlurStoryTests.swift |
| tests | RSCore |  |  | Modules/RSCore | swift, test | convention | dichiarato | Modules/RSCore/Package.swift:40 | name: "RSCoreTests" | Runs RSCoreTests for the local RSCore Swift package. |  |  |  |  | not measured |  |  | swift test | unit |  |  |  |  |  | Modules/RSCore/Tests/RSCoreTests/CGImageLuminanceTests.swift |
| tests | RSDatabase |  |  | Modules/RSDatabase | swift, test | convention | dichiarato | Modules/RSDatabase/Package.swift:33 | name: "RSDatabaseTests" | Runs RSDatabaseTests for the local RSDatabase Swift package. |  |  |  |  | not measured |  |  | swift test | unit |  |  |  |  |  | Modules/RSDatabase/Tests/RSDatabaseTests/DatabaseTests.swift |
| tests | RSParser |  |  | Modules/RSParser | swift, test | convention | dichiarato | Modules/RSParser/Package.swift:27 | name: "RSParserTests" | Runs RSParserTests for the local RSParser Swift package. |  |  |  |  | not measured |  |  | swift test | unit |  |  |  |  |  | Modules/RSParser/Tests/RSParserTests/Feeds/FeedParserTypePerformanceTests.swift |
| tests | RSWeb |  |  | Modules/RSWeb | swift, test | convention | dichiarato | Modules/RSWeb/Package.swift:31 | name: "RSWebTests" | Runs RSWebTests for the local RSWeb Swift package. |  |  |  |  | not measured |  |  | swift test | unit |  |  |  |  |  | Modules/RSWeb/Tests/RSWebTests/DictionaryTests.swift |
| tests | SyncDatabase |  |  | Modules/SyncDatabase | swift, test | convention | dichiarato | Modules/SyncDatabase/Package.swift:33 | name: "SyncDatabaseTests" | Runs SyncDatabaseTests for the local SyncDatabase Swift package. |  |  |  |  | not measured |  |  | swift test | unit |  |  |  |  |  | Modules/SyncDatabase/Tests/SyncDatabaseTests/SyncStatusTableTests.swift |
| builds | HTMLMetadata |  |  | Modules/HTMLMetadata | swift, build | convention | dichiarato | Modules/HTMLMetadata/Package.swift:22 | name: "HTMLMetadata" | Compiles the package; it has no test target. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | RSTree |  |  | Modules/RSTree | swift, build | convention | dichiarato | Modules/RSTree/Package.swift:15 | name: "RSTree" | Compiles the package; it has no test target. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | Secrets |  |  | Modules/Secrets | swift, build | convention | dichiarato | Modules/Secrets/Package.swift:20 | name: "Secrets" | Compiles the package; it has no test target. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | shell | before | rests_on | in_daodan | note | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | NetNewsWire | macOS app | . | open, $BUILT_PRODUCTS_DIR/NetNewsWire.app | proposal | proposto | Builds and launches the macOS NetNewsWire desktop application bundle. | No CLI run command is declared; build-local-test.sh resolves BUILT_PRODUCTS_DIR/NetNewsWire.app and macOS launches .app bundles via open. | desktop | yes | `[{"root": ".", "argv": ["./buildscripts/updateSecrets.sh"], "declared_in": "NetNewsWire.xcodeproj/xcshareddata/xcschemes/NetNewsWire.xcscheme:13"}, {"root": ".", "argv": ["xcodebuild", "-project", "NetNewsWire.xcodeproj", "-scheme", "NetNewsWire", "-destination", "platform=macOS,arch=arm64", "build"], "declared_in": "buildscripts/build_and_test.sh:15"}]` | Mac/AppDelegate.swift:30, NetNewsWire.xcodeproj/xcshareddata/xcschemes/NetNewsWire.xcscheme:18, buildscripts/build-local-test.sh:30 | not measured |  |  |
| starts | NetNewsWire-iOS | iOS app | . | xcrun, simctl, launch, booted, com.ranchero.NetNewsWire.iOS | proposal | proposto | Builds, installs, and launches the NetNewsWire iOS app inside a booted iOS Simulator. | No CLI start command is declared; iOS Simulator launches built .app bundles using xcrun simctl install and launch with the bundle identifier from NetNewsWire_iOSapp_target.xcconfig. | ios |  | `[{"root": ".", "argv": ["./buildscripts/updateSecrets.sh"], "declared_in": "NetNewsWire.xcodeproj/xcshareddata/xcschemes/NetNewsWire-iOS.xcscheme:13"}, {"root": ".", "argv": ["xcodebuild", "-project", "NetNewsWire.xcodeproj", "-scheme", "NetNewsWire-iOS", "-destination", "platform=iOS Simulator,name=iPhone 17", "build"], "declared_in": "buildscripts/build_and_test.sh:22"}, {"root": ".", "argv": ["xcrun", "simctl", "install", "booted", "$BUILT_PRODUCTS_DIR/NetNewsWire.app"], "declared_in": null, "rests_on": ["NetNewsWire.xcodeproj/xcshareddata/xcschemes/NetNewsWire-iOS.xcscheme:18"]}]` | iOS/AppDelegate.swift:23, NetNewsWire.xcodeproj/xcshareddata/xcschemes/NetNewsWire-iOS.xcscheme:18, xcconfig/NetNewsWire_iOSapp_target.xcconfig:8 | not measured | Bundle ID varies by ORGANIZATION_IDENTIFIER and Debug/Release suffix (e.g. com.ranchero.NetNewsWire.iOS or local developer org ID from setup.sh). |  |
| starts |  | macOS app | . | open, $BUILT_PRODUCTS_DIR/NetNewsWire.app | proposal | proposto | Builds and launches the self-contained macOS NetNewsWire application and its embedded extensions. | NetNewsWire is a standalone native client without backend containers; building and opening the macOS app bundle starts the desktop app together with its embedded Safari and Share extensions. | desktop | yes | `[{"root": ".", "argv": ["./buildscripts/updateSecrets.sh"], "declared_in": "NetNewsWire.xcodeproj/xcshareddata/xcschemes/NetNewsWire.xcscheme:13"}, {"root": ".", "argv": ["xcodebuild", "-project", "NetNewsWire.xcodeproj", "-scheme", "NetNewsWire", "-destination", "platform=macOS,arch=arm64", "build"], "declared_in": "buildscripts/build_and_test.sh:15"}]` | Mac/AppDelegate.swift:30, NetNewsWire.xcodeproj/project.pbxproj:808, NetNewsWire.xcodeproj/project.pbxproj:809 | not measured |  | yes |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MERCURY_CLIENT_ID | Client ID obfuscated into generated SecretKey.swift by GYB for signing Feedbin Article Extractor requests (defaults to empty string). | yes | Secrets, NetNewsWire, NetNewsWire-iOS | prepares, builds, starts | Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:30 | no | Feedbin Mercury article extractor | Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:30 |  |
| MERCURY_CLIENT_SECRET | HMAC-SHA1 signing secret obfuscated into generated SecretKey.swift for Feedbin Article Extractor requests (defaults to empty string). | yes | Secrets, NetNewsWire, NetNewsWire-iOS | prepares, builds, starts | Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:30 | no | Feedbin Mercury article extractor | Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:30 |  |
| FEEDLY_CLIENT_ID | Feedly OAuth 2.0 client ID obfuscated into generated SecretKey.swift by GYB (defaults to empty string). | yes | Secrets, Account | prepares, builds, starts | Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:30 | no | Feedly OAuth sign-in | Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:30 |  |
| FEEDLY_CLIENT_SECRET | Feedly OAuth 2.0 client secret obfuscated into generated SecretKey.swift by GYB (defaults to empty string). | yes | Secrets, Account | prepares, builds, starts | Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:30 | no | Feedly OAuth sign-in | Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:30 |  |
| INOREADER_APP_ID | Inoreader API App ID obfuscated into generated SecretKey.swift by GYB (defaults to empty string). | yes | Secrets, Account | prepares, builds, starts | Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:30 | no | Inoreader Reader API sync | Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:30 |  |
| INOREADER_APP_KEY | Inoreader API App Key obfuscated into generated SecretKey.swift by GYB (defaults to empty string). | yes | Secrets, Account | prepares, builds, starts | Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:30 | no | Inoreader Reader API sync | Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:30 |  |
| FEEDLY_DEV_ACCESS_TOKEN | Optional Debug-only Feedly developer access token overriding stored OAuth credentials when testing Feedly sync. | yes | Account | starts, debug | Modules/Account/Sources/Account/Feedly/FeedlyAccountDelegate.swift:64 | no | Feedly debug developer token override |  |  |
| XCTestConfigurationFilePath | XCTest runtime indicator checked by Platform.isRunningUnitTests and SecretKey to suppress live startup/secret behavior during unit tests. | no | RSCore, Secrets | tests | Modules/RSCore/Sources/RSCore/Platform.swift:32, Modules/Secrets/Sources/Secrets/SecretKey.swift.gyb:59 | no |  |  |  |
| PROJECT_DIR | Repository root path supplied by Xcode or CI to locate buildscripts/updateSecrets.sh (defaults in updateSecrets.sh to parent of buildscripts). | no | Secrets | prepares, builds, tests | NetNewsWire.xcodeproj/xcshareddata/xcschemes/NetNewsWire.xcscheme:13, NetNewsWire.xcodeproj/xcshareddata/xcschemes/NetNewsWire-iOS.xcscheme:13, buildscripts/updateSecrets.sh:5 | no |  | buildscripts/updateSecrets.sh:5 | `[{"where": "ci", "at": ".github/workflows/ci.yml:40", "how": "reference"}, {"where": "ci", "at": ".github/workflows/ci.yml:85", "how": "reference"}]` |
| GITHUB_WORKSPACE | GitHub Actions checkout directory passed as PROJECT_DIR when running buildscripts/updateSecrets.sh in CI. | no |  | prepares, tests | .github/workflows/ci.yml:40, .github/workflows/ci.yml:85 | yes |  |  |  |
| RUNNER_TEMP | GitHub Actions runner temporary directory storing .xcresult bundles and xcodebuild logs. | no |  | tests | .github/workflows/ci.yml:50, .github/workflows/ci.yml:95 | yes |  |  |  |
| OS_ACTIVITY_MODE | Set to disable in quiet_build_and_test.sh to suppress verbose Apple OS activity logging during builds and tests. | no | NetNewsWire-iOS, NetNewsWireTests | builds, tests | buildscripts/quiet_build_and_test.sh:22, buildscripts/quiet_build_and_test.sh:31 | no |  |  | `[{"where": "script", "at": "buildscripts/quiet_build_and_test.sh:22", "how": "literal"}, {"where": "script", "at": "buildscripts/quiet_build_and_test.sh:31", "how": "literal"}]` |
| ENCRYPTION_SECRET | Passphrase used by legacy buildscripts/ci-build.sh to decrypt encrypted signing certificates and provisioning profiles. | yes |  | builds, release | buildscripts/ci-build.sh:12 | yes |  |  |  |
| KEY_SECRET | Password unlocking the mac-dist.p12 signing key imported into the temporary CI keychain in buildscripts/ci-build.sh. | yes |  | builds, release | buildscripts/ci-build.sh:23 | yes |  |  |  |
| SCHEME | Xcode scheme name passed to xcodebuild by legacy buildscripts/ci-build.sh. | no |  | builds | buildscripts/ci-build.sh:40 | yes |  |  |  |
| DESTINATION | Xcode build destination string passed to xcodebuild by legacy buildscripts/ci-build.sh. | no |  | builds | buildscripts/ci-build.sh:40 | yes |  |  |  |

## 17. Logins

| unit | interface | method | has | what | external | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Account | macOS Preferences and Accounts windows | basic | Account.validateCredentials(type: .feedbin | Optional Feedbin account sign-in using email and password validated against https://api.feedbin.com/v2/authentication.json. | Feedbin | Mac/Preferences/Accounts/AccountsFeedbinWindowController.swift:95 | Modules/Account/Sources/Account/Feedbin/FeedbinAPICaller.swift:56 | `{"from": "external", "env": []}` | Feedbin, Miniflux, NewsBlur, or Reader API account sign-in, Third-party RSS service synchronization |
| Account | macOS Preferences and Accounts windows | external provider | OAuthAccountAuthorizationOperation(accountType: .feedly) | Optional Feedly Cloud OAuth 2.0 sign-in via ASWebAuthenticationSession redirecting to netnewswire://auth/feedly. | Feedly | Mac/Preferences/Accounts/AccountsPreferencesViewController.swift:194 | Modules/Account/Sources/Account/Feedly/OAuthAuthorizationClient+Feedly.swift:19 | `{"from": "external", "env": ["FEEDLY_CLIENT_ID", "FEEDLY_CLIENT_SECRET", "FEEDLY_DEV_ACCESS_TOKEN"]}` | Feedly OAuth sign-in, Third-party RSS service synchronization |
| Account | macOS Preferences and Accounts windows | api key | Account.validateCredentials(type: .miniflux | Optional Miniflux server sign-in using an API token or HTTP Basic credentials against a user-specified endpoint. | Miniflux server | Mac/Preferences/Accounts/AccountsMinifluxWindowController.swift:143 | Modules/Account/Sources/Account/Miniflux/MinifluxAccountDelegate.swift:548 | `{"from": "external", "env": []}` | Feedbin, Miniflux, NewsBlur, or Reader API account sign-in, Third-party RSS service synchronization |
| Account | macOS Preferences and Accounts windows | form | Account.validateCredentials(type: .newsBlur | Optional NewsBlur username/password sign-in returning a session cookie from https://www.newsblur.com/. | NewsBlur | Mac/Preferences/Accounts/AccountsNewsBlurWindowController.swift:93 | Modules/Account/Sources/Account/NewsBlur/NewsBlurAccountDelegate.swift:533 | `{"from": "external", "env": []}` | Feedbin, Miniflux, NewsBlur, or Reader API account sign-in, Third-party RSS service synchronization |
| Account | macOS Preferences and Accounts windows | form | Account.validateCredentials(type: accountType | Optional Google Reader API sign-in for FreshRSS, Inoreader, BazQux, or The Old Reader. | Reader API services | Mac/Preferences/Accounts/AccountsReaderAPIWindowController.swift:148 | Modules/Account/Sources/Account/ReaderAPI/ReaderAPIAccountDelegate.swift:693 | `{"from": "external", "env": ["INOREADER_APP_ID", "INOREADER_APP_KEY"]}` | Feedbin, Miniflux, NewsBlur, or Reader API account sign-in, Third-party RSS service synchronization |
| Account | iOS Settings and Account screens | form | Account.validateCredentials(type: accountType | Optional iOS credential sign-in sheet supporting Feedbin, NewsBlur, FreshRSS, Inoreader, BazQux, and The Old Reader. | Feedbin | iOS/Account/CredentialsAccountView.swift:157 | Modules/Account/Sources/Account/Feedbin/FeedbinAccountDelegate.swift:485 | `{"from": "external", "env": []}` | Feedbin, Miniflux, NewsBlur, or Reader API account sign-in, Third-party RSS service synchronization |
| Account | iOS Settings and Account screens | api key | Account.validateCredentials(type: .miniflux | Optional iOS Miniflux server sign-in view accepting an API token or HTTP Basic credentials against a user-specified endpoint. | Miniflux server | iOS/Account/MinifluxAccountView.swift:118 | Modules/Account/Sources/Account/Miniflux/MinifluxAccountDelegate.swift:548 | `{"from": "external", "env": []}` | Feedbin, Miniflux, NewsBlur, or Reader API account sign-in, Third-party RSS service synchronization |
| Account | iOS Settings and Account screens | external provider | OAuthAccountAuthorizationOperation(accountType: accountType) | Optional iOS Feedly OAuth 2.0 sign-in via ASWebAuthenticationSession. | Feedly | iOS/Settings/AddAccountView.swift:163 | Modules/Account/Sources/Account/Feedly/OAuthAuthorizationClient+Feedly.swift:19 | `{"from": "external", "env": ["FEEDLY_CLIENT_ID", "FEEDLY_CLIENT_SECRET", "FEEDLY_DEV_ACCESS_TOKEN"]}` | Feedly OAuth sign-in, Third-party RSS service synchronization |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level documentation folders and root prose files (Technotes/, AppStore/, README.md, CLAUDE.md, CONTRIBUTING.md, CODE_OF_CONDUCT.md, LICENSE) are not runtime node members | Documentation, App Store marketing text/screenshots (partially sparse-excluded on Windows due to quotes in screenshot folder names), and legal notices. |
| Modules/Secrets/Sources/Secrets/SecretKey.swift is absent from the checkout | Gitignored generated Swift source produced at build time from SecretKey.swift.gyb by buildscripts/updateSecrets.sh. |
| Optional external xcconfig files ../../SharedXcodeSettings/ProjectSettings.xcconfig and DeveloperSettings.xcconfig live outside the repository | Created per-developer outside the checkout by setup.sh so personal Apple Developer Team IDs are not committed. |

### Of the graph

| what | class |
| --- | --- |
| Files under space-containing paths (Shared/Article Extractor/ArticleExtractor.swift, Shared/Article Rendering/*, Widget/Widget Views/*, NetNewsWire iOS Share Extension.xcscheme) cannot be cited directly in PLACES fields because real_references.py PLACE regex forbids spaces | checker_path_constraint |
| 136 individual test files across Tests/ and Modules/*/Tests/ were summarized at target/test-plan granularity in entry_points.test rather than enumerated file by file | large_surface_not_enumerated |
| Modules/Secrets/Sources/Secrets/SecretKey.swift is generated at build time from SecretKey.swift.gyb by buildscripts/updateSecrets.sh and is absent from git | generated_at_build_time |
| AppStore/NetNewsWire7/Screenshots/ is excluded from the Windows NTFS sparse checkout because upstream folder names contain double quotes (6.1") | sparse_checkout_exclusion |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| HTMLMetadata | Modules/HTMLMetadata declares no testTarget | Modules/HTMLMetadata/Package.swift contains only a single library target. | no_tests |
| RSTree | Modules/RSTree declares no testTarget | Modules/RSTree/Package.swift contains only a single library target. | no_tests |
| Secrets | Modules/Secrets declares no testTarget | Modules/Secrets/Package.swift contains only the Secrets library target. | no_tests |
| Subscribe to Feed | App extension targets (Subscribe to Feed, NetNewsWire Share Extension, NetNewsWire iOS Share Extension, NetNewsWire iOS Widget Extension) have no dedicated test targets | NetNewsWire.xcodeproj defines only NetNewsWireTests and NetNewsWire-iOSTests. | no_tests |
| NetNewsWire | macOS app has no XCUITest target | Tests/NetNewsWireTests contains unit, performance, and AppleScript tests, with no UI automation test bundle. | no_ui_tests |
| NetNewsWire-iOS | iOS app has no XCUITest target | Tests/NetNewsWire-iOSTests contains only three Swift Testing unit test files. | no_ui_tests |
| NetNewsWire | Linting, warning enforcement, build-setting audit, formatting, localization checks, crash symbolication, and deployment scripts are outside the five command kinds | Includes swiftlint lint --strict (.github/workflows/ci.yml:28), buildscripts/fail_on_warnings.sh, buildscripts/VerifyNoBS.swift, buildscripts/clean_swift_whitespace.sh, scripts/check_localization_comments.py, scripts/symbolicate_crash.sh, scripts/cleanPrefsAndData, and buildscripts/copy_to_intel.sh. | other_kind |
| NetNewsWire | Literal Apple Developer Team IDs appear in xcconfig/common/NetNewsWire_codesigning_common.xcconfig:8 and NetNewsWire.xcodeproj/project.pbxproj (TargetAttributes DevelopmentTeam entries at lines 886, 891, 896, 901, 912, and 923), and a literal temporary keychain password appears in buildscripts/ci-build.sh:19 and :24 | Hardcoded team identifier and temporary CI keychain password values are committed directly rather than read from environment variables; no values were printed or copied. | secret_in_source |
| Account | Third-party sync accounts (Apple iCloud CloudKit, Feedbin, Feedly, Miniflux, NewsBlur, FreshRSS, Inoreader, BazQux, The Old Reader) and Feedbin Extract/OAuth developer keys require external accounts | Local On My Mac / On My iOS accounts work without any login, whereas remote sync services and Mercury extraction require user accounts or provider-issued API secrets. | external_account_required |
| NetNewsWire | Optional xcconfig files ../../SharedXcodeSettings/ProjectSettings.xcconfig and DeveloperSettings.xcconfig live outside the repository | Included optionally via #include? in xcconfig/NetNewsWire_project.xcconfig:1 and generated locally outside the checkout by setup.sh. | outside_repository |
