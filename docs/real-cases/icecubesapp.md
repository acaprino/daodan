# Ice Cubes (`icecubesapp`)

Written by `python tests/references/case_pages.py` from the references in `examples/icecubesapp/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/Dimillian/IceCubesApp |
| commit | 98098b9c4b5928f89f338203193c2bf40ab7f38c |
| licence | AGPL-3.0-only |
| why | Native SwiftUI Mastodon client for iPhone, iPad, Mac Catalyst and visionOS, built from one Xcode project with five targets (app and four extensions) over thirteen local Swift packages, with no back end of its own: the case proves reading Xcode targets and SwiftPM packages as units, a project-level Package.resolved, extensions sharing a keychain, and external services reached only from client code (the user's Mastodon server, an unseen push and AI relay, DeepL, RevenueCat, TelemetryDeck). |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 55 |
| flows | 22 |
| flow steps | 81 |
| modules | 18 |
| entry points | 36 |
| routes joined to callers | 0 |
| external calls | 28 |
| stores | 4 |
| declared commands | 33 |
| proposed commands | 1 |
| environment variables | 3 |
| of which secret | 3 |
| logins | 2 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | where | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ice Cubes | altro |  |  |  | Native SwiftUI Mastodon client for iPhone, iPad, Mac (Catalyst) and Apple Vision Pro: an app with four extensions over thirteen local Swift packages; it has no server of its own besides an external relay for push notifications and image descriptions. | IceCubesApp, IceCubesAppIntents, IceCubesNotifications, IceCubesShareExtension, IceCubesActionExtension, IceCubesAppWidgetsExtension, Packages, IceCubesApp.xcodeproj, AlternateIcons, AppIcon.icon, ci_scripts, scripts, .github | `[{"at": "IceCubesApp/App/Main/IceCubesApp.swift:19", "has": "struct IceCubesApp: App"}, {"at": "IceCubesApp.xcodeproj/project.pbxproj:578", "has": "IceCubesApp"}]` |  |  |  |  |  |  |
| App | applicazione |  | Ice Cubes | iPhone and iPad, Mac, Apple Vision Pro | The Ice Cubes app target: tabs for timelines, notifications, explore, messages and profile, the post editor, settings and the App Intents, built from the IceCubesApp target and the local Swift packages. | IceCubesApp, IceCubesAppIntents, AlternateIcons, AppIcon.icon, Packages | `[{"at": "IceCubesApp.xcodeproj/project.pbxproj:468", "has": "name = IceCubesApp;"}, {"at": "IceCubesApp/App/Main/IceCubesApp.swift:18", "has": "@main"}]` |  |  |  |  |  |  |
| Notification service extension | funzionalità |  | Ice Cubes | iPhone and iPad, Mac, Apple Vision Pro | Notification service extension that decrypts the Web Push payload relayed by APNs, fetches the full notification from the user's server and turns it into a rich notification. | IceCubesNotifications | `[{"at": "IceCubesNotifications/Info.plist:15", "has": "com.apple.usernotifications.service"}, {"at": "IceCubesNotifications/NotificationService.swift:14", "has": "class NotificationService: UNNotificationServiceExtension"}]` |  |  |  |  |  |  |
| Share extension | schermata |  | Ice Cubes | iPhone and iPad, Mac | Share sheet extension that opens the post editor with the shared text, links or images. | IceCubesShareExtension | `[{"at": "IceCubesShareExtension/Info.plist:24", "has": "com.apple.share-services"}, {"at": "IceCubesShareExtension/ShareViewController.swift:30", "has": "StatusEditor.MainView(mode: .shareExtension(items: attachments))"}]` |  |  |  |  |  |  |
| Safari action extension | funzionalità |  | Ice Cubes | iPhone and iPad, Mac | Action extension for Safari that takes the URL of the open page, checks it is a Mastodon server and opens it in the app through an icecubesapp deep link. | IceCubesActionExtension | `[{"at": "IceCubesActionExtension/Info.plist:28", "has": "com.apple.services"}, {"at": "IceCubesActionExtension/ActionRequestHandler.swift:35", "has": "url.iceCubesAppDeepLink"}]` |  |  |  |  |  |  |
| Widgets | schermata |  | Ice Cubes | iPhone and iPad, Mac | Home screen widgets: latest posts, hashtag posts, list posts, mentions and account, each refreshed by WidgetKit from the user's server. | IceCubesAppWidgetsExtension, IceCubesAppIntents/AppAccountEntity.swift, IceCubesAppIntents/ListEntity.swift, IceCubesAppIntents/TimelineFilterEntity.swift | `[{"at": "IceCubesAppWidgetsExtension/IceCubesAppWidgetsExtensionBundle.swift:5", "has": "struct IceCubesAppWidgetsExtensionBundle: WidgetBundle"}, {"at": "IceCubesApp.xcodeproj/project.pbxproj:407", "has": "name = IceCubesAppWidgetsExtensionExtension;"}]` |  |  |  |  |  |  |
| SwiftData store | database |  | Ice Cubes | iPhone and iPad, Mac, Apple Vision Pro, Apple CloudKit | On-device SwiftData store (synced via iCloud CloudKit container iCloud.icecubesapp) of drafts, local timelines of other servers, tag groups, recent tags and notification metrics groups. | Packages/Models/Sources/Models/SwiftData | `[{"at": "IceCubesApp/App/Router/AppRegistry.swift:261", "has": "modelContainer(for: ["}, {"at": "Packages/Models/Sources/Models/SwiftData/Draft.swift:5", "has": "@Model public class Draft"}]` |  |  |  |  |  |  |
| Ice Cubes relay | servizio o API | unseen | Ice Cubes |  | The project's relay: it receives Mastodon Web Push deliveries and forwards them to APNs, and forwards image description requests to OpenAI. |  | `[{"at": "Packages/Env/Sources/Env/PushNotificationsService.swift:120", "has": "https://icecubesrelay.fly.dev"}, {"at": "Packages/NetworkClient/Sources/NetworkClient/OpenAIClient.swift:8", "has": "https://icecubesrelay.fly.dev/openai"}]` | https://icecubesrelay.fly.dev, a service of the project whose code is not in this repository |  |  |  |  |  |
| App lifecycle | funzionalità |  | App |  | The app entry point, application delegate and scenes: it starts analytics and RevenueCat, receives the APNs device token and starts or stops the live stream with the scene phase. | IceCubesApp/App/Main | `[{"at": "IceCubesApp/App/Main/IceCubesApp.swift:89", "has": "class AppDelegate: UIResponder, UIApplicationDelegate"}]` |  |  |  |  |  |  |
| Router | funzionalità |  | App |  | Navigation destinations, sheets and the handling of opened URLs and icecubesapp deep links. | IceCubesApp/App/Router, Packages/Env/Sources/Env/Router.swift | `[{"at": "Packages/Env/Sources/Env/Router.swift:138", "has": "public class RouterPath"}, {"at": "IceCubesApp/App/Router/SafariRouter.swift:44", "has": "routerPath.handleDeepLink(url: url)"}]` |  |  |  |  |  |  |
| Timeline | schermata |  | App | iPhone and iPad, Mac, Apple Vision Pro | The timeline tab: home, local, federated, trending, list, hashtag, tag group and remote server timelines, with the screen that adds a remote server timeline. | IceCubesApp/App/Tabs/Timeline, Packages/Timeline/Sources/Timeline/View, Packages/Timeline/Sources/Timeline/actors/TimelineStatusFetcher.swift, Packages/Timeline/Sources/Timeline/actors/TimelineDatasource.swift, Packages/Timeline/Sources/Timeline/TimelineFilter.swift, Packages/Timeline/Sources/Timeline/TimelineContentFilter.swift, Packages/Timeline/Sources/Timeline/TimelineUnreadStatusesObserver.swift | `[{"at": "Packages/Timeline/Sources/Timeline/View/TimelineView.swift:11", "has": "public struct TimelineView: View"}]` |  |  |  |  |  |  |
| Timeline cache | filesystem |  | App |  | Bodega SQLite files per account and timeline in the app's storage directory, holding the last loaded timeline items. | Packages/Timeline/Sources/Timeline/actors/TimelineCache.swift | `[{"at": "Packages/Timeline/Sources/Timeline/actors/TimelineCache.swift:22", "has": "SQLiteStorageEngine.default(appendingPath:"}]` |  |  |  |  |  |  |
| Notifications | schermata |  | App | iPhone and iPad, Mac, Apple Vision Pro | The notifications and mentions tab, with notification requests and per-account filtering. | IceCubesApp/App/Tabs/NotificationTab.swift, Packages/Notifications/Sources/Notifications | `[{"at": "Packages/Notifications/Sources/Notifications/List/NotificationsListView.swift:8", "has": "public struct NotificationsListView: View"}]` |  |  |  |  |  |  |
| Explore | schermata |  | App | iPhone and iPad, Mac, Apple Vision Pro | The explore tab: search, trending posts, tags, links and suggested accounts. | IceCubesApp/App/Tabs/ExploreTab.swift, Packages/Explore/Sources/Explore | `[{"at": "Packages/Explore/Sources/Explore/ExploreView.swift:10", "has": "public struct ExploreView: View"}]` |  |  |  |  |  |  |
| Messages | schermata |  | App | iPhone and iPad, Mac, Apple Vision Pro | The private conversations tab and the detail of a conversation. | IceCubesApp/App/Tabs/MessagesTab.swift, Packages/Conversations/Sources/Conversations | `[{"at": "Packages/Conversations/Sources/Conversations/List/ConversationsListView.swift:8", "has": "public struct ConversationsListView: View"}]` |  |  |  |  |  |  |
| Profile | schermata |  | App | iPhone and iPad, Mac, Apple Vision Pro | The profile tab and every account screen: detail, followers, edit profile, filters, metrics. | IceCubesApp/App/Tabs/ProfileTab.swift, Packages/Account/Sources/Account | `[{"at": "Packages/Account/Sources/Account/Detail/AccountDetailView.swift:10", "has": "public struct AccountDetailView: View"}]` |  |  |  |  |  |  |
| Lists | schermata |  | App | iPhone and iPad, Mac, Apple Vision Pro | Creating and editing Mastodon lists and adding accounts to them. | Packages/Lists/Sources/Lists | `[{"at": "Packages/Lists/Sources/Lists/Create/ListCreateView.swift:9", "has": "public struct ListCreateView: View"}]` |  |  |  |  |  |  |
| Post editor | schermata |  | App | iPhone and iPad, Mac, Apple Vision Pro | The editor of a new post, reply, quote or edit, with media, polls, drafts, autocomplete and generated image descriptions. | Packages/StatusKit/Sources/StatusKit/Editor | `[{"at": "Packages/StatusKit/Sources/StatusKit/Editor/MainView.swift:15", "has": "public struct MainView: View"}]` |  |  |  |  |  |  |
| Post detail | schermata |  | App | iPhone and iPad, Mac, Apple Vision Pro | The post rows shown in every list and the thread of one post, with actions, link cards, polls, edit history and translation. | Packages/StatusKit/Sources/StatusKit/Detail, Packages/StatusKit/Sources/StatusKit/Row, Packages/StatusKit/Sources/StatusKit/Poll, Packages/StatusKit/Sources/StatusKit/History, Packages/StatusKit/Sources/StatusKit/Embed, Packages/StatusKit/Sources/StatusKit/List, Packages/StatusKit/Sources/StatusKit/Share | `[{"at": "Packages/StatusKit/Sources/StatusKit/Detail/StatusDetailView.swift:8", "has": "public struct StatusDetailView: View"}]` |  |  |  |  |  |  |
| Media viewer | schermata |  | App | iPhone and iPad, Mac, Apple Vision Pro | Full screen viewer of images and videos with zoom, playback and sharing. | Packages/MediaUI/Sources/MediaUI | `[{"at": "Packages/MediaUI/Sources/MediaUI/MediaUIView.swift:8", "has": "public struct MediaUIView: View"}]` |  |  |  |  |  |  |
| Settings | schermata |  | App | iPhone and iPad, Mac, Apple Vision Pro | The settings tab: accounts, display, content, translation, tag groups, remote timelines, icons, support and about. | IceCubesApp/App/Tabs/Settings | `[{"at": "IceCubesApp/App/Tabs/Settings/SettingsTab.swift:14", "has": "struct SettingsTabs: View"}]` |  |  |  |  |  |  |
| Add account | schermata |  | Settings | iPhone and iPad, Mac, Apple Vision Pro | The sign-in screen: the user picks or types a Mastodon server and signs in with OAuth in a web authentication session. | IceCubesApp/App/Tabs/Settings/AddAccountsView.swift | `[{"at": "IceCubesApp/App/Tabs/Settings/AddAccountsView.swift:13", "has": "struct AddAccountView: View"}]` |  |  |  |  |  |  |
| Support Ice Cubes | schermata |  | Settings | iPhone and iPad, Mac, Apple Vision Pro | The tip jar and supporter subscription screen sold through RevenueCat. | IceCubesApp/App/Tabs/Settings/SupportAppView.swift | `[{"at": "IceCubesApp/App/Tabs/Settings/SupportAppView.swift:7", "has": "struct SupportAppView: View"}]` |  |  |  |  |  |  |
| Wishlist | schermata |  | Settings | iPhone and iPad, Apple Vision Pro | The feature wish list shown by WishKit, where users propose and vote features (not on Mac Catalyst). | IceCubesApp/App/Tabs/Settings/WishlistView.swift | `[{"at": "IceCubesApp/App/Tabs/Settings/WishlistView.swift:8", "has": "WishKit.FeedbackListView()"}]` |  |  |  |  |  |  |
| Tag group editor | schermata |  | Settings | iPhone and iPad, Mac, Apple Vision Pro | Creating or editing a tag group: a title, a symbol and the hashtags whose posts form one timeline. | IceCubesApp/App/Tabs/TagGroup | `[{"at": "IceCubesApp/App/Tabs/TagGroup/EditTagGroupView.swift:12", "has": "struct EditTagGroupView: View"}]` |  |  |  |  |  |  |
| Shortcuts and Siri actions | funzionalità |  | App |  | App Intents and App Shortcuts: post text or images, open a tab, and the account, list and timeline entities that widgets also use. | IceCubesAppIntents | `[{"at": "IceCubesAppIntents/AppShortcuts.swift:3", "has": "struct AppShortcuts: AppShortcutsProvider"}]` |  |  |  |  |  |  |
| Mastodon API client | funzionalità |  | App |  | The HTTP and WebSocket client of the Mastodon API with its endpoint enums, plus the small clients of instances.social, DeepL and the relay's OpenAI endpoint. | Packages/NetworkClient/Sources/NetworkClient | `[{"at": "Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift:10", "has": "public final class MastodonClient"}]` |  |  |  |  |  |  |
| Account manager | funzionalità |  | App |  | The signed-in accounts: it saves each account with its OAuth token in the shared keychain and keeps the current one. | Packages/AppAccount/Sources/AppAccount | `[{"at": "Packages/AppAccount/Sources/AppAccount/AppAccountsManager.swift:9", "has": "public class AppAccountsManager"}]` |  |  |  |  |  |  |
| Stream watcher | funzionalità |  | App |  | The Mastodon streaming WebSocket of the current account, publishing new posts, notifications and conversations to the screens. | Packages/Env/Sources/Env/StreamWatcher.swift | `[{"at": "Packages/Env/Sources/Env/StreamWatcher.swift:9", "has": "public class StreamWatcher"}]` |  |  |  |  |  |  |
| Push subscriptions | funzionalità |  | App |  | The Web Push subscriptions of every account on its server, pointing at the relay with the device token and the keys kept in the keychain. | Packages/Env/Sources/Env/PushNotificationsService.swift | `[{"at": "Packages/Env/Sources/Env/PushNotificationsService.swift:118", "has": "public class PushNotificationsService"}]` |  |  |  |  |  |  |
| Analytics | funzionalità |  | App |  | Usage signals sent to TelemetryDeck (app launched, account added and a few others). | Packages/Env/Sources/Env/Telemetry.swift | `[{"at": "Packages/Env/Sources/Env/Telemetry.swift:12", "has": "TelemetryDeck.signal(event"}]` |  |  |  |  |  |  |
| App account | entità |  | App | Keychain | A signed-in account: server, account name and OAuth token, stored as JSON in the keychain. | Packages/Models/Sources/Models/AppAccount.swift | `[{"at": "Packages/Models/Sources/Models/AppAccount.swift:4", "has": "public struct AppAccount: Codable"}]` |  |  |  |  |  |  |
| Draft | entità |  | SwiftData store | SwiftData store | A saved draft post. | Packages/Models/Sources/Models/SwiftData/Draft.swift | `[{"at": "Packages/Models/Sources/Models/SwiftData/Draft.swift:5", "has": "@Model public class Draft"}]` |  |  |  |  |  |  |
| Tag group | entità |  | SwiftData store | SwiftData store | A named group of hashtags shown as one timeline. | Packages/Models/Sources/Models/SwiftData/TagGroup.swift | `[{"at": "Packages/Models/Sources/Models/SwiftData/TagGroup.swift:5", "has": "@Model public class TagGroup"}]` |  |  |  |  |  |  |
| Local timeline | entità |  | SwiftData store | SwiftData store | Another Mastodon server whose local public timeline the user follows. | Packages/Models/Sources/Models/SwiftData/LocalTimeline.swift | `[{"at": "Packages/Models/Sources/Models/SwiftData/LocalTimeline.swift:5", "has": "@Model public class LocalTimeline"}]` |  |  |  |  |  |  |
| Recent tag | entità |  | SwiftData store | SwiftData store | A hashtag recently used in the editor, offered again by autocomplete. | Packages/Models/Sources/Models/SwiftData/RecentTag.swift | `[{"at": "Packages/Models/Sources/Models/SwiftData/RecentTag.swift:5", "has": "@Model public class RecentTag"}]` |  |  |  |  |  |  |
| Mastodon user | attore | external |  |  | A person with an account on a Mastodon server who reads, posts and manages it with Ice Cubes. |  | `[{"at": "IceCubesApp/App/Tabs/Settings/AddAccountsView.swift:188", "has": "account.add.sign-in"}]` |  | IceCubesApp/App/Tabs/Settings/AddAccountsView.swift:188 |  |  |  |  |
| Developer | attore | external |  |  | A contributor who builds the app from source and opens pull requests. |  | `[{"at": "README.md:158", "has": "cp IceCubesApp.xcconfig.template IceCubesApp.xcconfig"}]` |  | README.md:158, .github/workflows/validate_translations.yml:4 |  |  |  |  |
| iPhone and iPad | dispositivo | external |  |  | iOS and iPadOS devices and simulators the app and its extensions run on. |  | `[{"at": "IceCubesApp.xcodeproj/project.pbxproj:1105", "has": "iphoneos iphonesimulator"}]` |  | IceCubesApp.xcodeproj/project.pbxproj:1105, IceCubesApp.xcodeproj/project.pbxproj:1123 |  |  |  |  |
| Mac | dispositivo | external |  |  | A Mac running the app through Mac Catalyst. |  | `[{"at": "IceCubesApp.xcodeproj/project.pbxproj:1106", "has": "SUPPORTS_MACCATALYST = YES;"}]` |  | IceCubesApp.xcodeproj/project.pbxproj:1106, IceCubesApp.xcodeproj/project.pbxproj:1099 |  |  |  |  |
| Apple Vision Pro | dispositivo | external |  |  | visionOS devices and simulators (TARGETED_DEVICE_FAMILY 7). |  | `[{"at": "IceCubesApp.xcodeproj/project.pbxproj:1105", "has": "xros xrsimulator"}]` |  | IceCubesApp.xcodeproj/project.pbxproj:1105 |  |  |  |  |
| Keychain | filesystem | external |  |  | The iOS keychain, shared by the app and its extensions through a keychain access group: accounts with their OAuth tokens, push encryption keys and the user's DeepL key. |  | `[{"at": "Packages/AppAccount/Sources/AppAccount/AppAccount.swift:11", "has": "keychain.accessGroup = AppInfo.keychainGroup"}]` |  | Packages/AppAccount/Sources/AppAccount/AppAccount.swift:9, Packages/Env/Sources/Env/PushNotificationsService.swift:24, Packages/Env/Sources/Env/DeepLUserAPIHandler.swift:10 |  |  |  |  |
| Mastodon server | servizio o API | external |  |  | The Mastodon (or compatible) server of each signed-in account, chosen by the user. |  | `[{"at": "Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift:104", "has": "components.host = forceServer ?? server"}]` |  | Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift:104, Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift:153 | piattaforma di integrazione | the user's social network server: accounts, posts, timelines, notifications | REST API calls with an OAuth token, streaming WebSocket and Web Push subscriptions |  |
| instances.social | servizio o API | external |  |  | The public directory of Mastodon servers. |  | `[{"at": "Packages/NetworkClient/Sources/NetworkClient/InstanceSocialClient.swift:9", "has": "instances.social/api/1.0/instances/search"}]` |  | Packages/NetworkClient/Sources/NetworkClient/InstanceSocialClient.swift:8 | provider | directory of Mastodon servers suggested at sign-in | API calls with a bearer token |  |
| DeepL | servizio o API | external |  |  | DeepL's translation API, used when the user chose it and saved a key. |  | `[{"at": "Packages/NetworkClient/Sources/NetworkClient/DeepLClient.swift:12", "has": "deepl.com/v2/translate"}]` |  | Packages/NetworkClient/Sources/NetworkClient/DeepLClient.swift:12 | provider | translation of posts | API calls with the user's own DeepL key | deepl |
| OpenAI | servizio o API | external |  |  | OpenAI's model gpt-4o-mini, reached only through the relay's /openai endpoint. |  | `[{"at": "Packages/NetworkClient/Sources/NetworkClient/OpenAIClient.swift:38", "has": "gpt-4o-mini"}]` |  | Packages/NetworkClient/Sources/NetworkClient/OpenAIClient.swift:38 | provider | generation of image descriptions (alt text) | chat completion requests in OpenAI's format sent through the relay | openai |
| Apple Push Notification service | servizio o API | external |  |  | Apple's push service, which gives the app its device token and delivers the relayed notifications. |  | `[{"at": "IceCubesApp/App/Main/IceCubesApp.swift:107", "has": "didRegisterForRemoteNotificationsWithDeviceToken"}]` |  | IceCubesApp/App/Main/IceCubesApp.swift:107, IceCubesApp/App/IceCubesApp.entitlements | provider | delivery of push notifications to the device | device token registration and remote notifications | apple |
| Apple CloudKit | servizio o API | external |  |  | Apple's CloudKit service, declared in the app entitlements for syncing drafts, tag groups and remote timelines across devices. |  | `[{"at": "IceCubesApp/App/IceCubesApp.entitlements:9", "has": "iCloud.icecubesapp"}, {"at": "IceCubesApp/App/IceCubesApp.entitlements:13", "has": "CloudKit"}]` |  | IceCubesApp/App/IceCubesApp.entitlements:9, IceCubesApp/App/IceCubesApp.entitlements:13 | provider | iCloud sync of SwiftData models across the user's devices | automatic SwiftData sync via CloudKit container iCloud.icecubesapp | apple |
| RevenueCat | servizio o API | external |  |  | RevenueCat, which sells the tips and tells the app whether the user is a supporter. |  | `[{"at": "IceCubesApp/App/Tabs/Settings/SupportAppView.swift:112", "has": "Purchases.shared.purchase(product: product)"}]` |  | IceCubesApp/App/Main/IceCubesApp.swift:75, IceCubesApp/App/Tabs/Settings/SupportAppView.swift:112 | provider | in-app purchases of tips and the supporter subscription | RevenueCat SDK over StoreKit | revenuecat |
| WishKit | servizio o API | external |  |  | WishKit's hosted list of feature wishes and votes. |  | `[{"at": "IceCubesApp/App/Tabs/Settings/WishlistView.swift:8", "has": "WishKit.FeedbackListView()"}]` |  | IceCubesApp/App/Tabs/Settings/WishlistView.swift:8 | provider | feature wish board | WishKit SDK view |  |
| TelemetryDeck | servizio o API | external |  |  | TelemetryDeck, which receives the app's usage signals. |  | `[{"at": "Packages/Env/Sources/Env/Telemetry.swift:8", "has": "TelemetryDeck.initialize(config: config)"}]` |  | Packages/Env/Sources/Env/Telemetry.swift:8 | provider | privacy-oriented usage analytics | TelemetryDeck SDK signals |  |
| DuckDuckGo Icons | servizio o API | external |  |  | DuckDuckGo's favicon service. |  | `[{"at": "Packages/StatusKit/Sources/StatusKit/Row/Subviews/StatusRowCardView.swift:42", "has": "icons.duckduckgo.com/ip3/"}]` |  | Packages/StatusKit/Sources/StatusKit/Row/Subviews/StatusRowCardView.swift:42 | provider | favicons of link cards | image URL loaded by the row | duckduckgo-icons |
| Xcode Cloud | servizio o API | external |  |  | Apple's CI service; its workflows live in App Store Connect, only the hook scripts are in the repository. |  | `[{"at": "ci_scripts/ci_post_xcodebuild.sh:5", "has": "EmergeTools Upload"}]` |  | ci_scripts/ci_post_xcodebuild.sh:5, ci_scripts/ci_pre_xcodebuild.sh:1 | provider | cloud build and archive of the app | workflows configured outside the repository that run the ci_scripts hooks |  |
| Emerge Tools | servizio o API | external |  |  | Emerge Tools, which receives the zipped release archive. |  | `[{"at": "ci_scripts/ci_post_xcodebuild.sh:56", "has": "https://api.emergetools.com/upload"}]` |  | ci_scripts/ci_post_xcodebuild.sh:56 | provider | size analysis of release builds | upload API called from the post-build script |  |
| GitHub Actions | servizio o API | external |  |  | GitHub's CI, which runs SwiftPolyglot on the string catalogues of every pull request. |  | `[{"at": ".github/workflows/validate_translations.yml:1", "has": "name: Validate Translations"}]` |  | .github/workflows/validate_translations.yml:1 | provider | translation check on pull requests | workflow on pull request events | github.actions |

## 4. Flows

### Mastodon account sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Mastodon user, Add account, instances.social, Mastodon API client, Mastodon server, Account manager, Keychain |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mastodon user | Sign in button of the add account screen |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Keychain | account saved and made current |
| cambio di stato | Mastodon server | OAuth token issued to Ice Cubes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mastodon user | Add account | server name and tap on Sign in | attiva | IceCubesApp/App/Tabs/Settings/AddAccountsView.swift:179 | await signIn() |
| 2 | Add account | instances.social | typed server name, matching servers back | chiama | IceCubesApp/App/Tabs/Settings/AddAccountsView.swift:113 | instanceSocialClient.fetchInstances(keyword: instanceName) |
| 3 | Add account | Mastodon API client | server name; authorization URL and then the callback URL | chiama | IceCubesApp/App/Tabs/Settings/AddAccountsView.swift:287 | signInClient?.oauthURL() |
| 4 | Mastodon API client | Mastodon server | app registration, then the authorization code exchanged for an OAuth token | chiama | Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift:241 | endpoint: Oauth.token( |
| 5 | Add account | Account manager | new account: server, account name, OAuth token | chiama | IceCubesApp/App/Tabs/Settings/AddAccountsView.swift:308 | appAccountsManager.add( |
| 6 | Account manager | Keychain | account JSON with its OAuth token | scrive | Packages/AppAccount/Sources/AppAccount/AppAccount.swift:19 | withAccess: .accessibleAfterFirstUnlock |

### Home timeline reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mastodon user, Timeline, Timeline cache, Mastodon API client, Mastodon server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mastodon user | timeline tab or pull to refresh |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Timeline | newest posts with a gap marker for older ones |
| cambio di stato | Timeline cache | timeline cached for the next launch |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mastodon user | Timeline | opening the tab or pulling to refresh | attiva | Packages/Timeline/Sources/Timeline/View/TimelineView.swift:141 | viewModel.pullToRefresh() |
| 2 | Timeline cache | Timeline | cached timeline items shown first | legge | Packages/Timeline/Sources/Timeline/View/TimelineViewModel.swift:174 | cache.getItems(for: client.id |
| 3 | Timeline | Mastodon API client | timeline endpoint with since, max and min ids | chiama | Packages/Timeline/Sources/Timeline/actors/TimelineStatusFetcher.swift:31 | return try await client.get( |
| 4 | Mastodon API client | Mastodon server | GET timelines/home with the bearer token; posts back | chiama | Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift:153 | urlSession.data(for: request) |
| 5 | Timeline | Timeline cache | loaded timeline items | scrive | Packages/Timeline/Sources/Timeline/View/TimelineViewModel.swift:168 | cache.set(items: items |

### Timeline position sync

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico, dati |
| nodes | Timeline, Timeline cache, Mastodon API client, Mastodon server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Timeline | the home timeline disappears from screen |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Mastodon server | home marker saved, so another device can resume at the same post |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Timeline cache | Timeline | id of the latest seen home post | legge | Packages/Timeline/Sources/Timeline/View/TimelineViewModel.swift:610 | cache.getLatestSeenStatus(for: client |
| 2 | Timeline | Mastodon API client | home marker with the last read id | chiama | Packages/Timeline/Sources/Timeline/View/TimelineViewModel.swift:614 | Markers.markHome(lastReadId: id) |
| 3 | Mastodon API client | Mastodon server | POST markers | chiama | Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift:209 | urlSession.data(for: request) |

### Live timeline and notification updates

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | App lifecycle, Stream watcher, Mastodon API client, Mastodon server, Timeline, Notifications |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | App lifecycle | the scene becomes active |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Timeline | new posts inserted live |
| valore mostrato | Notifications | new notifications inserted live |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | App lifecycle | Stream watcher | streams to watch: user and direct | chiama | IceCubesApp/App/Main/IceCubesApp.swift:62 | watcher.watch(streams: [.user, .direct]) |
| 2 | Stream watcher | Mastodon API client | streaming endpoint and the server's streaming URL | chiama | Packages/Env/Sources/Env/StreamWatcher.swift:48 | client?.makeWebSocketTask( |
| 3 | Mastodon API client | Mastodon server | WebSocket opened with the access token as subprotocol | chiama | Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift:258 | webSocketTask(with: url, protocols: subprotocols) |
| 4 | Mastodon server | Stream watcher | stream events: new posts, notifications, conversations, edits, deletions | trasferisce | Packages/Env/Sources/Env/StreamWatcher.swift:87 | task?.receive(completionHandler: |
| 5 | Stream watcher | Timeline | latest stream event | legge | Packages/Timeline/Sources/Timeline/View/TimelineView.swift:148 | viewModel.handleEvent(event: latestEvent) |
| 6 | Stream watcher | Notifications | latest stream event | legge | Packages/Notifications/Sources/Notifications/List/NotificationsListView.swift:143 | watcher.latestEvent |

### Post publication

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mastodon user, Post editor, Mastodon API client, Mastodon server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mastodon user | Post button of the editor |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Mastodon server | post published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mastodon user | Post editor | tap on Post | attiva | Packages/StatusKit/Sources/StatusKit/Editor/ToolbarItems.swift:195 | model.postStatus() |
| 2 | Post editor | Mastodon API client | post text, media ids, poll, visibility, language | chiama | Packages/StatusKit/Sources/StatusKit/Editor/Services/PostingService.swift:80 | Statuses.postStatus(json: data) |
| 3 | Mastodon API client | Mastodon server | POST statuses | chiama | Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift:209 | urlSession.data(for: request) |

### Draft saving

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Mastodon user, Post editor, Draft |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mastodon user | save draft when closing the editor |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Draft | draft stored on the device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mastodon user | Post editor | choice to save the text as a draft | attiva | Packages/StatusKit/Sources/StatusKit/Editor/ToolbarItems.swift:93 | status.draft.save |
| 2 | Post editor | Draft | text of the post | scrive | Packages/StatusKit/Sources/StatusKit/Editor/ToolbarItems.swift:94 | context.insert(Draft( |
| 3 | Draft | Post editor | saved drafts offered in the editor | legge | Packages/StatusKit/Sources/StatusKit/Editor/Drafts/DraftsListView.swift:13 | Draft.creationDate |

### Image description generation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Mastodon user, Post editor, Mastodon API client, Ice Cubes relay, OpenAI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mastodon user | generate description button of the media editor |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Post editor | alt text filled with the generated description |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mastodon user | Post editor | tap on generate description of an uploaded image | attiva | Packages/StatusKit/Sources/StatusKit/Editor/Components/MediaEditView.swift:148 | generateDescription(url: url) |
| 2 | Post editor | Mastodon API client | URL of the uploaded image | chiama | Packages/StatusKit/Sources/StatusKit/Editor/Components/MediaEditView.swift:182 | .imageDescription(image: url) |
| 3 | Mastodon API client | Ice Cubes relay | vision request with the image URL; description back | chiama | Packages/NetworkClient/Sources/NetworkClient/OpenAIClient.swift:95 | URLSession.shared.data(for: request) |
| 4 | Ice Cubes relay | OpenAI | the same request for gpt-4o-mini | chiama | Packages/NetworkClient/Sources/NetworkClient/OpenAIClient.swift:38 | gpt-4o-mini |

### Post translation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mastodon user, Post detail, Keychain, Mastodon API client, DeepL, Mastodon server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mastodon user | Translate button of a post |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Post detail | translated text under the post |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mastodon user | Post detail | tap on Translate | attiva | Packages/StatusKit/Sources/StatusKit/Row/Subviews/StatusRowTranslateView.swift:47 | viewModel.translate(userLang: userLang) |
| 2 | Keychain | Post detail | the user's DeepL key | legge | Packages/StatusKit/Sources/StatusKit/Row/StatusRowViewModel.swift:473 | DeepLUserAPIHandler.readKey() |
| 3 | Post detail | Mastodon API client | post text and target language | chiama | Packages/StatusKit/Sources/StatusKit/Row/StatusRowViewModel.swift:441 | deepLClient.request( |
| 4 | Mastodon API client | DeepL | POST v2/translate with the key; translation back | chiama | Packages/NetworkClient/Sources/NetworkClient/DeepLClient.swift:49 | URLSession.shared.data(for: request) |
| 5 | Post detail | Mastodon API client | post id and language for the server's own translation | chiama | Packages/StatusKit/Sources/StatusKit/Row/StatusRowViewModel.swift:456 | Statuses.translate( |
| 6 | Mastodon API client | Mastodon server | POST statuses/:id/translate | chiama | Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift:209 | urlSession.data(for: request) |

### Link card favicon

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Post detail, DuckDuckGo Icons |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Post detail | a post with a link card is shown |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Post detail | favicon of the linked site on the card |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Post detail | DuckDuckGo Icons | host of the linked page; favicon back | chiama | Packages/StatusKit/Sources/StatusKit/Row/Subviews/StatusRowCardView.swift:42 | icons.duckduckgo.com/ip3/ |

### Tag group timeline

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Mastodon user, Tag group editor, Tag group, Timeline |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mastodon user | Save in the tag group editor |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Timeline | one timeline of the group's hashtags |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mastodon user | Tag group editor | title, symbol and hashtags, then Save | attiva | IceCubesApp/App/Tabs/TagGroup/EditTagGroupView.swift:71 | action: { save() } |
| 2 | Tag group editor | Tag group | the tag group | scrive | IceCubesApp/App/Tabs/TagGroup/EditTagGroupView.swift:89 | context.insert(tagGroup) |
| 3 | Tag group | Timeline | tag groups offered as timelines | legge | IceCubesApp/App/Tabs/Timeline/TimelineTab.swift:31 | TagGroup.creationDate |

### Remote server timeline

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Mastodon user, Timeline, instances.social, Local timeline |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mastodon user | add button of the remote timeline screen |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Timeline | the other server's local timeline in the timeline menu |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mastodon user | Timeline | name of another server to follow | attiva | IceCubesApp/App/Tabs/Timeline/AddRemoteTimelineView.swift:46 | Button { |
| 2 | Timeline | instances.social | typed server name; suggestions back | chiama | IceCubesApp/App/Tabs/Timeline/AddRemoteTimelineView.swift:85 | client.fetchInstances(keyword: instanceName) |
| 3 | Timeline | Local timeline | the server's name | scrive | IceCubesApp/App/Tabs/Timeline/AddRemoteTimelineView.swift:48 | context.insert(LocalTimeline(instance: instanceName)) |
| 4 | Local timeline | Timeline | saved remote servers offered as timelines | legge | IceCubesApp/App/Tabs/Timeline/TimelineTab.swift:30 | LocalTimeline.creationDate |

### Push notification subscription

| field | value |
| --- | --- |
| area | comunicazioni |
| types | tecnico |
| nodes | Apple Push Notification service, App lifecycle, Push subscriptions, Keychain, Mastodon API client, Mastodon server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Apple Push Notification service | the device registers for remote notifications |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Mastodon server | Web Push subscription pointing at the relay |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Apple Push Notification service | App lifecycle | device token | trasferisce | IceCubesApp/App/Main/IceCubesApp.swift:109 | PushNotificationsService.shared.pushToken = deviceToken |
| 2 | App lifecycle | Push subscriptions | accounts to subscribe | chiama | IceCubesApp/App/Main/IceCubesApp.swift:112 | updateSubscriptions(forceCreate: false) |
| 3 | Keychain | Push subscriptions | push private key and auth secret | legge | Packages/Env/Sources/Env/PushNotificationsService.swift:32 | keychain.get(Constants.keychainPrivateKey) |
| 4 | Push subscriptions | Mastodon API client | relay listener URL with the device token, public key, auth and alert choices | chiama | Packages/Env/Sources/Env/PushNotificationsService.swift:268 | endpoint: Push.createSub( |
| 5 | Mastodon API client | Mastodon server | POST push/subscription | chiama | Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift:209 | urlSession.data(for: request) |

### Push notification delivery

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo, hardware |
| nodes | Mastodon server, Ice Cubes relay, Apple Push Notification service, Notification service extension, Keychain, Mastodon API client, iPhone and iPad |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Mastodon server | a new mention, boost, favourite, follow, poll or post |

**Effects**

| kind | node | what |
| --- | --- | --- |
| comando a un dispositivo | iPhone and iPad | notification shown with the sender's avatar |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mastodon server | Ice Cubes relay | encrypted Web Push payload | trasferisce | Packages/Env/Sources/Env/PushNotificationsService.swift:260 | listenerURL += "/push/" |
| 2 | Ice Cubes relay | Apple Push Notification service | the encrypted payload for the device token | trasferisce | README.md:60 | proxy between Mastodon and APNS |
| 3 | Apple Push Notification service | Notification service extension | remote notification with the payload | attiva | IceCubesNotifications/NotificationService.swift:19 | override func didReceive( |
| 4 | Keychain | Notification service extension | push keys and signed-in accounts | legge | IceCubesNotifications/NotificationService.swift:41 | AppAccount.retrieveAll() |
| 5 | Notification service extension | Mastodon API client | notification id with the account's token | chiama | IceCubesNotifications/NotificationService.swift:167 | try await client.get( |
| 6 | Mastodon API client | Mastodon server | GET notifications/:id | chiama | Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift:153 | urlSession.data(for: request) |
| 7 | Notification service extension | iPhone and iPad | rich notification content | trasferisce | IceCubesNotifications/NotificationService.swift:31 | casted(content) |

### Home screen widget refresh

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | iPhone and iPad, Widgets, Account manager, Mastodon API client, Mastodon server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | iPhone and iPad | WidgetKit reloads the timeline at the end of the previous one |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Widgets | latest posts on the home screen |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | iPhone and iPad | Widgets | WidgetKit timeline request | attiva | IceCubesAppWidgetsExtension/LatestPostsWidget/LatestPostsWidget.swift:30 | func timeline(for configuration |
| 2 | Account manager | Widgets | signed-in accounts for the widget configuration | legge | IceCubesAppIntents/AppAccountEntity.swift:26 | AppAccountsManager.shared.availableAccounts |
| 3 | Widgets | Mastodon API client | timeline endpoint with limit 6 | chiama | IceCubesAppWidgetsExtension/Shared/SharedUtils.swift:17 | try await client.get( |
| 4 | Mastodon API client | Mastodon server | GET timelines | chiama | Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift:153 | urlSession.data(for: request) |

### Sharing to Ice Cubes

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mastodon user, Share extension, Account manager, Post editor, Mastodon API client, Mastodon server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mastodon user | share sheet of another app |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Mastodon server | post published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mastodon user | Share extension | Ice Cubes chosen in another app's share sheet | attiva | IceCubesShareExtension/ShareViewController.swift:12 | override func viewDidLoad() |
| 2 | Account manager | Share extension | current account | legge | IceCubesShareExtension/ShareViewController.swift:15 | AppAccountsManager.shared |
| 3 | Share extension | Post editor | shared text, URLs and images | chiama | IceCubesShareExtension/ShareViewController.swift:30 | .shareExtension(items: attachments) |
| 4 | Post editor | Mastodon API client | post with the shared content | chiama | Packages/StatusKit/Sources/StatusKit/Editor/Services/PostingService.swift:80 | Statuses.postStatus(json: data) |
| 5 | Mastodon API client | Mastodon server | POST statuses | chiama | Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift:209 | urlSession.data(for: request) |

### Mastodon link opening from Safari

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mastodon user, Safari action extension, Mastodon API client, Mastodon server, Router |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mastodon user | Ice Cubes action in Safari's share sheet |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Router | the post or profile opened in the app |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mastodon user | Safari action extension | URL of the page open in Safari | attiva | IceCubesActionExtension/Action.js:12 | document.URL |
| 2 | Safari action extension | Mastodon API client | host of the page to verify it is a Mastodon server | chiama | IceCubesActionExtension/ActionRequestHandler.swift:55 | MastodonClient(server: host, version: .v2).get( |
| 3 | Mastodon API client | Mastodon server | GET /api/v2/instance | chiama | Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift:153 | urlSession.data(for: request) |
| 4 | Safari action extension | Router | icecubesapp deep link to the post or profile | chiama | IceCubesActionExtension/ActionRequestHandler.swift:35 | url.iceCubesAppDeepLink |

### Posting from Shortcuts

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mastodon user, Shortcuts and Siri actions, Mastodon API client, Mastodon server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Mastodon user | a Shortcuts action or a Siri request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Mastodon server | post published without opening the app |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mastodon user | Shortcuts and Siri actions | post text, account and visibility from a shortcut or Siri | attiva | IceCubesAppIntents/InlinePostIntent.swift:55 | func perform() |
| 2 | Shortcuts and Siri actions | Mastodon API client | post text and visibility | chiama | IceCubesAppIntents/InlinePostIntent.swift:60 | Statuses.postStatus(json: status) |
| 3 | Mastodon API client | Mastodon server | POST statuses | chiama | Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift:209 | urlSession.data(for: request) |

### Supporter tip purchase

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Mastodon user, Support Ice Cubes, RevenueCat |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mastodon user | a purchase button of the support screen |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Support Ice Cubes | thank-you message after the purchase |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mastodon user | Support Ice Cubes | tap on a tip or the supporter subscription | attiva | IceCubesApp/App/Tabs/Settings/SupportAppView.swift:143 | await purchase(product: product) |
| 2 | Support Ice Cubes | RevenueCat | store product to buy; purchase result back | chiama | IceCubesApp/App/Tabs/Settings/SupportAppView.swift:112 | Purchases.shared.purchase(product: product) |

### Feature wish submission

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Mastodon user, Wishlist, WishKit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mastodon user | wish list row of the settings |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | WishKit | wish or vote recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mastodon user | Wishlist | opening the wish list from settings | attiva | IceCubesApp/App/Tabs/Settings/SettingsTab.swift:338 | WishlistView() |
| 2 | Wishlist | WishKit | wishes and votes | chiama | IceCubesApp/App/Tabs/Settings/WishlistView.swift:8 | WishKit.FeedbackListView() |

### Usage analytics

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | App lifecycle, Analytics, TelemetryDeck |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | App lifecycle | application did finish launching |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | TelemetryDeck | signal counted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | App lifecycle | Analytics | app.launched signal | chiama | IceCubesApp/App/Main/IceCubesApp.swift:98 | Telemetry.signal("app.launched") |
| 2 | Analytics | TelemetryDeck | event name and parameters | chiama | Packages/Env/Sources/Env/Telemetry.swift:12 | TelemetryDeck.signal(event, parameters: parameters) |

### Translation catalogue check

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, GitHub Actions, App |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Developer | pull request event |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | GitHub Actions | check passes or fails on missing translations |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GitHub Actions | pull request opened or updated | attiva | .github/workflows/validate_translations.yml:4 | pull_request: |
| 2 | App | GitHub Actions | string catalogues checked for 19 languages by SwiftPolyglot | legge | .github/workflows/validate_translations.yml:35 | swift run --package-path ./SwiftPolyglot swiftpolyglot |

### Release archive size upload

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Xcode Cloud, Emerge Tools |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Xcode Cloud | the EmergeTools Upload workflow finishes xcodebuild |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Emerge Tools | size analysis of the build |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Xcode Cloud | Emerge Tools | zipped release archive with branch, commit and pull request | chiama | ci_scripts/ci_post_xcodebuild.sh:56 | https://api.emergetools.com/upload |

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

| name | kind | path | manifest |
| --- | --- | --- | --- |
| IceCubesApp | xcode-target | . | IceCubesApp.xcodeproj/project.pbxproj |
| IceCubesActionExtension | xcode-target | . | IceCubesApp.xcodeproj/project.pbxproj |
| IceCubesNotifications | xcode-target | . | IceCubesApp.xcodeproj/project.pbxproj |
| IceCubesShareExtension | xcode-target | . | IceCubesApp.xcodeproj/project.pbxproj |
| IceCubesAppWidgetsExtensionExtension | xcode-target | . | IceCubesApp.xcodeproj/project.pbxproj |
|  | swift-package | Packages/Account | Packages/Account/Package.swift |
|  | swift-package | Packages/AppAccount | Packages/AppAccount/Package.swift |
|  | swift-package | Packages/Conversations | Packages/Conversations/Package.swift |
|  | swift-package | Packages/DesignSystem | Packages/DesignSystem/Package.swift |
|  | swift-package | Packages/Env | Packages/Env/Package.swift |
|  | swift-package | Packages/Explore | Packages/Explore/Package.swift |
|  | swift-package | Packages/Lists | Packages/Lists/Package.swift |
|  | swift-package | Packages/MediaUI | Packages/MediaUI/Package.swift |
|  | swift-package | Packages/Models | Packages/Models/Package.swift |
|  | swift-package | Packages/NetworkClient | Packages/NetworkClient/Package.swift |
|  | swift-package | Packages/Notifications | Packages/Notifications/Package.swift |
|  | swift-package | Packages/StatusKit | Packages/StatusKit/Package.swift |
|  | swift-package | Packages/Timeline | Packages/Timeline/Package.swift |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| IceCubesApp | module | app | ios | yes | . | xcodebuild | IceCubesApp.xcodeproj/project.pbxproj | IceCubesApp.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved | swift | `[{"tool": "swift", "version": "6.0", "declared_in": "IceCubesApp.xcodeproj/project.pbxproj:1122"}, {"tool": "ios", "version": "18.5", "declared_in": "IceCubesApp.xcodeproj/project.pbxproj:1096"}, {"tool": "macos", "version": "13.0", "declared_in": "IceCubesApp.xcodeproj/project.pbxproj:1099"}, {"tool": "xcode", "version": "14.0", "declared_in": "IceCubesApp.xcodeproj/project.pbxproj:542"}]` | swift, swiftui, swiftdata, cloudkit, app-intents, authentication-services, safari-services, webkit, usernotifications, observation, mac-catalyst, visionos, revenuecat, wishkit, keychain-swift, sfsafesymbols, storekit, apns | The Ice Cubes Mastodon client app in SwiftUI for iPhone, iPad, Mac Catalyst and visionOS, hosting the four extensions. |
| IceCubesActionExtension | module | plugin |  | no | . | xcodebuild | IceCubesApp.xcodeproj/project.pbxproj | IceCubesApp.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved | swift, javascript | `[{"tool": "swift", "version": "6.0", "declared_in": "IceCubesApp.xcodeproj/project.pbxproj:1232"}, {"tool": "ios", "version": "18.5", "declared_in": "IceCubesApp.xcodeproj/project.pbxproj:1215"}]` | swift, uikit, safari-action-extension | Safari action extension that opens the current page's Mastodon link in Ice Cubes. |
| IceCubesNotifications | module | plugin |  | no | . | xcodebuild | IceCubesApp.xcodeproj/project.pbxproj | IceCubesApp.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved | swift | `[{"tool": "swift", "version": "6.0", "declared_in": "IceCubesApp.xcodeproj/project.pbxproj:734"}, {"tool": "ios", "version": "18.5", "declared_in": "IceCubesApp.xcodeproj/project.pbxproj:716"}]` | swift, usernotifications, cryptokit, intents, keychain-swift | Notification service extension that decrypts and formats Mastodon push notifications. |
| IceCubesShareExtension | module | plugin |  | no | . | xcodebuild | IceCubesApp.xcodeproj/project.pbxproj | IceCubesApp.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved | swift | `[{"tool": "swift", "version": "6.0", "declared_in": "IceCubesApp.xcodeproj/project.pbxproj:885"}, {"tool": "ios", "version": "18.5", "declared_in": "IceCubesApp.xcodeproj/project.pbxproj:868"}]` | swift, uikit, swiftui, swiftdata, keychain-swift | Share extension that composes a Mastodon post from content shared by another app. |
| IceCubesAppWidgetsExtensionExtension | module | plugin |  | no | . | xcodebuild | IceCubesApp.xcodeproj/project.pbxproj | IceCubesApp.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved | swift | `[{"tool": "swift", "version": "6.0", "declared_in": "IceCubesApp.xcodeproj/project.pbxproj:811"}, {"tool": "ios", "version": "18.5", "declared_in": "IceCubesApp.xcodeproj/project.pbxproj:795"}]` | swift, swiftui, uikit, widgetkit, app-intents | WidgetKit extension with latest-posts, hashtag, list, mention and account widgets on the home screen. |
| Account | module | library |  | no | Packages/Account | swiftpm | Packages/Account/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Packages/Account/Package.swift:1"}, {"tool": "ios", "version": "18", "declared_in": "Packages/Account/Package.swift:10"}, {"tool": "visionos", "version": "1", "declared_in": "Packages/Account/Package.swift:11"}]` | swift, swiftui, swiftdata, charts, photosui, observation, buttonkit, wrappinghstack, xctest | Account profile, followers, following and account-management views. |
| AppAccount | module | library |  | no | Packages/AppAccount | swiftpm | Packages/AppAccount/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Packages/AppAccount/Package.swift:1"}, {"tool": "ios", "version": "18", "declared_in": "Packages/AppAccount/Package.swift:10"}, {"tool": "visionos", "version": "1", "declared_in": "Packages/AppAccount/Package.swift:11"}]` | swift, swiftui, observation, keychain-swift | The app's signed-in accounts: storage in the keychain, switching and the account picker. |
| Conversations | module | library |  | no | Packages/Conversations | swiftpm | Packages/Conversations/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Packages/Conversations/Package.swift:1"}, {"tool": "ios", "version": "18", "declared_in": "Packages/Conversations/Package.swift:10"}, {"tool": "visionos", "version": "1", "declared_in": "Packages/Conversations/Package.swift:11"}]` | swift, swiftui | Direct-message conversation list and detail views. |
| DesignSystem | module | library |  | no | Packages/DesignSystem | swiftpm | Packages/DesignSystem/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Packages/DesignSystem/Package.swift:1"}, {"tool": "ios", "version": "18", "declared_in": "Packages/DesignSystem/Package.swift:10"}, {"tool": "visionos", "version": "1", "declared_in": "Packages/DesignSystem/Package.swift:11"}]` | swift, swiftui, uikit, charts, nuke, emojitext, gifu | Themes, colors, fonts and reusable SwiftUI components of the app. |
| Env | module | library |  | no | Packages/Env | swiftpm | Packages/Env/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Packages/Env/Package.swift:1"}, {"tool": "ios", "version": "18", "declared_in": "Packages/Env/Package.swift:10"}, {"tool": "visionos", "version": "1", "declared_in": "Packages/Env/Package.swift:11"}]` | swift, swiftui, observation, combine, cryptokit, corehaptics, translation, keychain-swift, telemetrydeck, usernotifications, swift-testing, xctest | App-wide environment: router, current account and instance, preferences, push and telemetry services. |
| Explore | module | library |  | no | Packages/Explore | swiftpm | Packages/Explore/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Packages/Explore/Package.swift:1"}, {"tool": "ios", "version": "18", "declared_in": "Packages/Explore/Package.swift:10"}, {"tool": "visionos", "version": "1", "declared_in": "Packages/Explore/Package.swift:11"}]` | swift, swiftui | Explore screen: trending posts, tags, links and account search. |
| Lists | module | library |  | no | Packages/Lists | swiftpm | Packages/Lists/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Packages/Lists/Package.swift:1"}, {"tool": "ios", "version": "18", "declared_in": "Packages/Lists/Package.swift:10"}, {"tool": "visionos", "version": "1", "declared_in": "Packages/Lists/Package.swift:11"}]` | swift, swiftui, observation | Mastodon list management and list timeline views. |
| MediaUI | module | library |  | no | Packages/MediaUI | swiftpm | Packages/MediaUI/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Packages/MediaUI/Package.swift:1"}, {"tool": "ios", "version": "18", "declared_in": "Packages/MediaUI/Package.swift:10"}, {"tool": "visionos", "version": "1", "declared_in": "Packages/MediaUI/Package.swift:11"}]` | swift, swiftui, uikit, avkit | Media viewer with zoom, video playback and sharing. |
| Models | module | library |  | no | Packages/Models | swiftpm | Packages/Models/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Packages/Models/Package.swift:1"}, {"tool": "ios", "version": "18", "declared_in": "Packages/Models/Package.swift:10"}, {"tool": "visionos", "version": "1", "declared_in": "Packages/Models/Package.swift:11"}]` | swift, swiftui, swiftdata, swiftsoup, swift-testing | Data models of the Mastodon API entities. |
| NetworkClient | module | library |  | no | Packages/NetworkClient | swiftpm | Packages/NetworkClient/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Packages/NetworkClient/Package.swift:1"}, {"tool": "ios", "version": "18", "declared_in": "Packages/NetworkClient/Package.swift:10"}, {"tool": "visionos", "version": "1", "declared_in": "Packages/NetworkClient/Package.swift:11"}]` | swift, swiftui, observation, urlsession, websocket, mastodon-api, xctest | Mastodon API client over URLSession with endpoints, pagination and streaming. |
| Notifications | module | library |  | no | Packages/Notifications | swiftpm | Packages/Notifications/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Packages/Notifications/Package.swift:1"}, {"tool": "ios", "version": "18", "declared_in": "Packages/Notifications/Package.swift:10"}, {"tool": "visionos", "version": "1", "declared_in": "Packages/Notifications/Package.swift:11"}]` | swift, swiftui | Notification list views and their filtering. |
| StatusKit | module | library |  | no | Packages/StatusKit | swiftpm | Packages/StatusKit/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Packages/StatusKit/Package.swift:1"}, {"tool": "ios", "version": "18", "declared_in": "Packages/StatusKit/Package.swift:10"}, {"tool": "visionos", "version": "1", "declared_in": "Packages/StatusKit/Package.swift:11"}]` | swift, swiftui, swiftdata, uikit, observation, foundation-models, natural-language, storekit, photosui, avkit, lrucache, xctest | Status display, composer and editor components, with translation and AI helpers. |
| Timeline | module | library |  | no | Packages/Timeline | swiftpm | Packages/Timeline/Package.swift |  | swift | `[{"tool": "swift", "version": "6.2", "declared_in": "Packages/Timeline/Package.swift:1"}, {"tool": "ios", "version": "18", "declared_in": "Packages/Timeline/Package.swift:10"}, {"tool": "visionos", "version": "1", "declared_in": "Packages/Timeline/Package.swift:11"}]` | swift, swiftui, swiftdata, charts, observation, bodega, sqlite, swiftui-introspect, swift-testing, xctest | Timeline views with filtering, caching and unread tracking. |

## 7. Edges between modules

| kind | from | to | at | via | note |
| --- | --- | --- | --- | --- | --- |
| embeds | IceCubesApp | IceCubesActionExtension | IceCubesApp.xcodeproj/project.pbxproj:100 | embeds_extension |  |
| embeds | IceCubesApp | IceCubesNotifications | IceCubesApp.xcodeproj/project.pbxproj:101 | embeds_extension |  |
| embeds | IceCubesApp | IceCubesShareExtension | IceCubesApp.xcodeproj/project.pbxproj:102 | embeds_extension |  |
| embeds | IceCubesApp | IceCubesAppWidgetsExtensionExtension | IceCubesApp.xcodeproj/project.pbxproj:103 | embeds_extension |  |
| project-reference | IceCubesApp | NetworkClient | IceCubesApp.xcodeproj/project.pbxproj:470 | package_product |  |
| project-reference | IceCubesApp | Timeline | IceCubesApp.xcodeproj/project.pbxproj:471 | package_product |  |
| project-reference | IceCubesApp | Account | IceCubesApp.xcodeproj/project.pbxproj:472 | package_product |  |
| project-reference | IceCubesApp | Models | IceCubesApp.xcodeproj/project.pbxproj:473 | package_product |  |
| project-reference | IceCubesApp | Notifications | IceCubesApp.xcodeproj/project.pbxproj:475 | package_product |  |
| project-reference | IceCubesApp | Env | IceCubesApp.xcodeproj/project.pbxproj:476 | package_product |  |
| project-reference | IceCubesApp | Explore | IceCubesApp.xcodeproj/project.pbxproj:477 | package_product |  |
| project-reference | IceCubesApp | Lists | IceCubesApp.xcodeproj/project.pbxproj:478 | package_product |  |
| project-reference | IceCubesApp | Conversations | IceCubesApp.xcodeproj/project.pbxproj:479 | package_product |  |
| project-reference | IceCubesApp | AppAccount | IceCubesApp.xcodeproj/project.pbxproj:480 | package_product |  |
| project-reference | IceCubesApp | StatusKit | IceCubesApp.xcodeproj/project.pbxproj:482 | package_product |  |
| project-reference | IceCubesNotifications | Env | IceCubesApp.xcodeproj/project.pbxproj:379 | package_product |  |
| project-reference | IceCubesNotifications | Models | IceCubesApp.xcodeproj/project.pbxproj:381 | package_product |  |
| project-reference | IceCubesNotifications | AppAccount | IceCubesApp.xcodeproj/project.pbxproj:382 | package_product |  |
| project-reference | IceCubesNotifications | Notifications | IceCubesApp.xcodeproj/project.pbxproj:383 | package_product |  |
| project-reference | IceCubesNotifications | DesignSystem | IceCubesApp.xcodeproj/project.pbxproj:384 | package_product |  |
| project-reference | IceCubesNotifications | Account | IceCubesApp.xcodeproj/project.pbxproj:385 | package_product |  |
| project-reference | IceCubesNotifications | StatusKit | IceCubesApp.xcodeproj/project.pbxproj:386 | package_product |  |
| project-reference | IceCubesAppWidgetsExtensionExtension | Account | IceCubesApp.xcodeproj/project.pbxproj:409 | package_product |  |
| project-reference | IceCubesAppWidgetsExtensionExtension | AppAccount | IceCubesApp.xcodeproj/project.pbxproj:410 | package_product |  |
| project-reference | IceCubesAppWidgetsExtensionExtension | Env | IceCubesApp.xcodeproj/project.pbxproj:411 | package_product |  |
| project-reference | IceCubesAppWidgetsExtensionExtension | Models | IceCubesApp.xcodeproj/project.pbxproj:412 | package_product |  |
| project-reference | IceCubesAppWidgetsExtensionExtension | NetworkClient | IceCubesApp.xcodeproj/project.pbxproj:413 | package_product |  |
| project-reference | IceCubesAppWidgetsExtensionExtension | Timeline | IceCubesApp.xcodeproj/project.pbxproj:414 | package_product |  |
| assets | IceCubesAppWidgetsExtensionExtension | IceCubesApp | IceCubesApp.xcodeproj/project.pbxproj:152 | shared_source_files | AppAccountEntity.swift, ListEntity.swift and TimelineFilterEntity.swift of IceCubesAppIntents are compiled into the widgets target through a membership exception |
| project-reference | IceCubesShareExtension | AppAccount | IceCubesApp.xcodeproj/project.pbxproj:435 | package_product |  |
| project-reference | IceCubesShareExtension | Account | IceCubesApp.xcodeproj/project.pbxproj:436 | package_product |  |
| project-reference | IceCubesShareExtension | Models | IceCubesApp.xcodeproj/project.pbxproj:437 | package_product |  |
| project-reference | IceCubesShareExtension | Env | IceCubesApp.xcodeproj/project.pbxproj:438 | package_product |  |
| project-reference | IceCubesShareExtension | DesignSystem | IceCubesApp.xcodeproj/project.pbxproj:439 | package_product |  |
| project-reference | IceCubesShareExtension | StatusKit | IceCubesApp.xcodeproj/project.pbxproj:440 | package_product |  |
| project-reference | IceCubesActionExtension | Models | IceCubesApp.xcodeproj/project.pbxproj:507 | package_product |  |
| project-reference | IceCubesActionExtension | NetworkClient | IceCubesApp.xcodeproj/project.pbxproj:508 | package_product |  |
| project-reference | Account | NetworkClient | Packages/Account/Package.swift:20 | swiftpm_path |  |
| project-reference | Account | Models | Packages/Account/Package.swift:21 | swiftpm_path |  |
| project-reference | Account | StatusKit | Packages/Account/Package.swift:22 | swiftpm_path |  |
| project-reference | Account | Env | Packages/Account/Package.swift:23 | swiftpm_path |  |
| project-reference | Account | DesignSystem | Packages/Account/Package.swift:24 | swiftpm_path |  |
| project-reference | AppAccount | NetworkClient | Packages/AppAccount/Package.swift:20 | swiftpm_path |  |
| project-reference | AppAccount | Models | Packages/AppAccount/Package.swift:21 | swiftpm_path |  |
| project-reference | AppAccount | Env | Packages/AppAccount/Package.swift:22 | swiftpm_path |  |
| project-reference | AppAccount | DesignSystem | Packages/AppAccount/Package.swift:23 | swiftpm_path |  |
| project-reference | Conversations | Models | Packages/Conversations/Package.swift:20 | swiftpm_path |  |
| project-reference | Conversations | NetworkClient | Packages/Conversations/Package.swift:21 | swiftpm_path |  |
| project-reference | Conversations | Env | Packages/Conversations/Package.swift:22 | swiftpm_path |  |
| project-reference | Conversations | DesignSystem | Packages/Conversations/Package.swift:23 | swiftpm_path |  |
| project-reference | Conversations | StatusKit | Packages/Conversations/Package.swift:24 | swiftpm_path |  |
| project-reference | DesignSystem | Models | Packages/DesignSystem/Package.swift:20 | swiftpm_path |  |
| project-reference | DesignSystem | Env | Packages/DesignSystem/Package.swift:21 | swiftpm_path |  |
| project-reference | Env | Models | Packages/Env/Package.swift:20 | swiftpm_path |  |
| project-reference | Env | NetworkClient | Packages/Env/Package.swift:21 | swiftpm_path |  |
| project-reference | Explore | Account | Packages/Explore/Package.swift:20 | swiftpm_path |  |
| project-reference | Explore | NetworkClient | Packages/Explore/Package.swift:21 | swiftpm_path |  |
| project-reference | Explore | Models | Packages/Explore/Package.swift:22 | swiftpm_path |  |
| project-reference | Explore | Env | Packages/Explore/Package.swift:23 | swiftpm_path |  |
| project-reference | Explore | StatusKit | Packages/Explore/Package.swift:24 | swiftpm_path |  |
| project-reference | Explore | DesignSystem | Packages/Explore/Package.swift:25 | swiftpm_path |  |
| project-reference | Lists | Account | Packages/Lists/Package.swift:20 | swiftpm_path |  |
| project-reference | Lists | NetworkClient | Packages/Lists/Package.swift:21 | swiftpm_path |  |
| project-reference | Lists | Models | Packages/Lists/Package.swift:22 | swiftpm_path |  |
| project-reference | Lists | Env | Packages/Lists/Package.swift:23 | swiftpm_path |  |
| project-reference | Lists | DesignSystem | Packages/Lists/Package.swift:24 | swiftpm_path |  |
| project-reference | MediaUI | Models | Packages/MediaUI/Package.swift:20 | swiftpm_path |  |
| project-reference | MediaUI | DesignSystem | Packages/MediaUI/Package.swift:21 | swiftpm_path |  |
| project-reference | NetworkClient | Models | Packages/NetworkClient/Package.swift:20 | swiftpm_path |  |
| project-reference | Notifications | NetworkClient | Packages/Notifications/Package.swift:20 | swiftpm_path |  |
| project-reference | Notifications | Models | Packages/Notifications/Package.swift:21 | swiftpm_path |  |
| project-reference | Notifications | Env | Packages/Notifications/Package.swift:22 | swiftpm_path |  |
| project-reference | Notifications | StatusKit | Packages/Notifications/Package.swift:23 | swiftpm_path |  |
| project-reference | Notifications | DesignSystem | Packages/Notifications/Package.swift:24 | swiftpm_path |  |
| project-reference | StatusKit | AppAccount | Packages/StatusKit/Package.swift:20 | swiftpm_path |  |
| project-reference | StatusKit | Models | Packages/StatusKit/Package.swift:21 | swiftpm_path |  |
| project-reference | StatusKit | MediaUI | Packages/StatusKit/Package.swift:22 | swiftpm_path |  |
| project-reference | StatusKit | NetworkClient | Packages/StatusKit/Package.swift:23 | swiftpm_path |  |
| project-reference | StatusKit | Env | Packages/StatusKit/Package.swift:24 | swiftpm_path |  |
| project-reference | StatusKit | DesignSystem | Packages/StatusKit/Package.swift:25 | swiftpm_path |  |
| project-reference | Timeline | NetworkClient | Packages/Timeline/Package.swift:20 | swiftpm_path |  |
| project-reference | Timeline | Models | Packages/Timeline/Package.swift:21 | swiftpm_path |  |
| project-reference | Timeline | Env | Packages/Timeline/Package.swift:22 | swiftpm_path |  |
| project-reference | Timeline | StatusKit | Packages/Timeline/Package.swift:23 | swiftpm_path |  |
| project-reference | Timeline | DesignSystem | Packages/Timeline/Package.swift:24 | swiftpm_path |  |

## 8. External services and projects

| name | type | declared_in | url | used_by | note | registry |
| --- | --- | --- | --- | --- | --- | --- |
| Mastodon server | servizio o API | Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift:104, Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift:108, Packages/Models/Sources/Models/App/App.swift:10 | https://<server>/api/v1/... and wss://<streaming host>/api/v1/streaming | Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift::get, Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift::post, Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift::mediaUpload, Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift::makeWebSocketTask | the server is the one of each signed-in account; mastodon.social is only the default of the signed-out client |  |
| Ice Cubes relay | servizio o API | Packages/Env/Sources/Env/PushNotificationsService.swift:120, Packages/NetworkClient/Sources/NetworkClient/OpenAIClient.swift:8 | https://icecubesrelay.fly.dev | Packages/Env/Sources/Env/PushNotificationsService.swift::updateSubscription, Packages/NetworkClient/Sources/NetworkClient/OpenAIClient.swift::request | the project's own relay hosted on Fly.io; its code is not in the repository | flyio |
| OpenAI | servizio o API | Packages/NetworkClient/Sources/NetworkClient/OpenAIClient.swift:38 | https://icecubesrelay.fly.dev/openai | Packages/NetworkClient/Sources/NetworkClient/OpenAIClient.swift::request | reached only through the relay | openai |
| DeepL | servizio o API | Packages/NetworkClient/Sources/NetworkClient/DeepLClient.swift:12 | https://api.deepl.com/v2/translate and https://api-free.deepl.com/v2/translate | Packages/NetworkClient/Sources/NetworkClient/DeepLClient.swift::request |  | deepl |
| instances.social | servizio o API | Packages/NetworkClient/Sources/NetworkClient/InstanceSocialClient.swift:8, Packages/NetworkClient/Sources/NetworkClient/InstanceSocialClient.swift:9 | https://instances.social/api/1.0/instances | Packages/NetworkClient/Sources/NetworkClient/InstanceSocialClient.swift::fetchInstances |  |  |
| Apple Push Notification service | servizio o API | IceCubesApp/App/IceCubesApp.entitlements, Packages/Env/Sources/Env/PushNotificationsService.swift:145 |  | IceCubesApp/App/Main/IceCubesApp.swift::AppDelegate, IceCubesNotifications/NotificationService.swift::NotificationService |  | apple |
| Apple CloudKit | servizio o API | IceCubesApp/App/IceCubesApp.entitlements:9, IceCubesApp/App/IceCubesApp.entitlements:13 |  | IceCubesApp/App/Router/AppRegistry.swift::withModelContainer |  | apple |
| RevenueCat | servizio o API | IceCubesApp.xcodeproj/project.pbxproj:1337, IceCubesApp/App/Main/IceCubesApp.swift:76 |  | IceCubesApp/App/Main/IceCubesApp.swift::setupRevenueCat, IceCubesApp/App/Tabs/Settings/SupportAppView.swift::purchase |  | revenuecat |
| WishKit | servizio o API | IceCubesApp.xcodeproj/project.pbxproj:1345, IceCubesApp/App/Main/IceCubesApp.swift:100 |  | IceCubesApp/App/Tabs/Settings/WishlistView.swift::WishlistView |  |  |
| TelemetryDeck | servizio o API | Packages/Env/Package.swift:23, Packages/Env/Sources/Env/Telemetry.swift:7 |  | Packages/Env/Sources/Env/Telemetry.swift::signal |  |  |
| DuckDuckGo Icons | servizio o API | Packages/StatusKit/Sources/StatusKit/Row/Subviews/StatusRowCardView.swift:42 | https://icons.duckduckgo.com/ip3/<host>.ico | Packages/StatusKit/Sources/StatusKit/Row/Subviews/StatusRowCardView.swift::StatusRowCardView |  | duckduckgo-icons |
| Emerge Tools | servizio o API | ci_scripts/ci_post_xcodebuild.sh:56 | https://api.emergetools.com/upload | ci_scripts/ci_post_xcodebuild.sh |  |  |
| Xcode Cloud | servizio o API | ci_scripts/ci_post_xcodebuild.sh:5, ci_scripts/ci_pre_xcodebuild.sh:1 |  | ci_scripts/ci_post_xcodebuild.sh, ci_scripts/ci_pre_xcodebuild.sh |  |  |
| GitHub Actions | servizio o API | .github/workflows/validate_translations.yml:1 |  | .github/workflows/validate_translations.yml |  | github.actions |

## 9. Entry points

### route

None.

### main

| module | symbol | at | note |
| --- | --- | --- | --- |
| IceCubesApp | IceCubesApp/App/Main/IceCubesApp.swift::IceCubesApp | IceCubesApp/App/Main/IceCubesApp.swift:18 |  |
| IceCubesAppWidgetsExtensionExtension | IceCubesAppWidgetsExtension/IceCubesAppWidgetsExtensionBundle.swift::IceCubesAppWidgetsExtensionBundle | IceCubesAppWidgetsExtension/IceCubesAppWidgetsExtensionBundle.swift:4 |  |
| IceCubesNotifications | IceCubesNotifications/NotificationService.swift::NotificationService | IceCubesNotifications/Info.plist:17 | NSExtensionPrincipalClass of a notification service extension |
| IceCubesShareExtension | IceCubesShareExtension/ShareViewController.swift::ShareViewController | IceCubesShareExtension/Info.plist:26 | NSExtensionPrincipalClass of a share extension |
| IceCubesActionExtension | IceCubesActionExtension/ActionRequestHandler.swift::ActionRequestHandler | IceCubesActionExtension/Info.plist:30 | NSExtensionPrincipalClass of an action extension; Action.js runs in Safari |

### screen

| module | title | handler | at |
| --- | --- | --- | --- |
| IceCubesApp | Timeline | IceCubesApp/App/Tabs/Timeline/TimelineTab.swift::TimelineTab | IceCubesApp/App/Tabs/Tabs.swift:131 |
| IceCubesApp | Notifications | IceCubesApp/App/Tabs/NotificationTab.swift::NotificationsTab | IceCubesApp/App/Tabs/Tabs.swift:139 |
| IceCubesApp | Explore | IceCubesApp/App/Tabs/ExploreTab.swift::ExploreTab | IceCubesApp/App/Tabs/Tabs.swift:143 |
| IceCubesApp | Messages | IceCubesApp/App/Tabs/MessagesTab.swift::MessagesTab | IceCubesApp/App/Tabs/Tabs.swift:146 |
| IceCubesApp | Settings | IceCubesApp/App/Tabs/Settings/SettingsTab.swift::SettingsTabs | IceCubesApp/App/Tabs/Tabs.swift:148 |
| IceCubesApp | Profile | IceCubesApp/App/Tabs/ProfileTab.swift::ProfileTab | IceCubesApp/App/Tabs/Tabs.swift:150 |
| IceCubesApp | Router destinations (account, post, conversation, hashtag, list, followers and more) | IceCubesApp/App/Router/AppRegistry.swift::withAppRouter | IceCubesApp/App/Router/AppRegistry.swift:65 |
| IceCubesApp | Sheets (post editor, add account, lists, settings, support, report) | IceCubesApp/App/Router/AppRegistry.swift::withSheetDestinations | IceCubesApp/App/Router/AppRegistry.swift:150 |

### action

| kind | module | handler | at |
| --- | --- | --- | --- |
| app shortcut | IceCubesApp | IceCubesAppIntents/AppShortcuts.swift::AppShortcuts | IceCubesAppIntents/AppShortcuts.swift:3 |
| app intent | IceCubesApp | IceCubesAppIntents/PostIntent.swift::PostIntent | IceCubesAppIntents/PostIntent.swift:4 |
| app intent | IceCubesApp | IceCubesAppIntents/InlinePostIntent.swift::InlinePostIntent | IceCubesAppIntents/InlinePostIntent.swift:38 |
| app intent | IceCubesApp | IceCubesAppIntents/PostImageIntent.swift::PostImageIntent | IceCubesAppIntents/PostImageIntent.swift:4 |
| app intent | IceCubesApp | IceCubesAppIntents/InlinePostImageIntent.swift::InlinePostImageIntent | IceCubesAppIntents/InlinePostImageIntent.swift:11 |
| app intent | IceCubesApp | IceCubesAppIntents/TabIntent.swift::TabIntent | IceCubesAppIntents/TabIntent.swift:78 |

### event

| module | declared_in | event | handler | at |
| --- | --- | --- | --- | --- |
| IceCubesApp |  | APNs device token | IceCubesApp/App/Main/IceCubesApp.swift::AppDelegate | IceCubesApp/App/Main/IceCubesApp.swift:107 |
| IceCubesApp |  | scene phase change | IceCubesApp/App/Main/IceCubesApp.swift::handleScenePhase | IceCubesApp/App/Main/IceCubesApp.swift:57 |
| IceCubesApp | IceCubesApp/Info.plist:14 | opened URL or icecubesapp deep link | IceCubesApp/App/Router/SafariRouter.swift::withSafariRouter | IceCubesApp/App/Router/SafariRouter.swift:38 |
| IceCubesNotifications |  | remote notification received | IceCubesNotifications/NotificationService.swift::didReceive | IceCubesNotifications/NotificationService.swift:19 |
| IceCubesShareExtension |  | share sheet item | IceCubesShareExtension/ShareViewController.swift::viewDidLoad | IceCubesShareExtension/ShareViewController.swift:12 |
| IceCubesActionExtension |  | Safari action | IceCubesActionExtension/ActionRequestHandler.swift::beginRequest | IceCubesActionExtension/ActionRequestHandler.swift:26 |

### scheduled

| module | what | handler | at |
| --- | --- | --- | --- |
| IceCubesAppWidgetsExtensionExtension | LatestPostsWidget timeline, reloaded at its end | IceCubesAppWidgetsExtension/LatestPostsWidget/LatestPostsWidget.swift::timeline | IceCubesAppWidgetsExtension/LatestPostsWidget/LatestPostsWidget.swift:30 |
| IceCubesAppWidgetsExtensionExtension | HashtagPostsWidget timeline | IceCubesAppWidgetsExtension/HashtagPostsWidget/HashtagPostsWidget.swift | IceCubesAppWidgetsExtension/HashtagPostsWidget/HashtagPostsWidget.swift |
| IceCubesAppWidgetsExtensionExtension | ListsPostWidget timeline | IceCubesAppWidgetsExtension/ListsWidget/ListsWidget.swift | IceCubesAppWidgetsExtension/ListsWidget/ListsWidget.swift |
| IceCubesAppWidgetsExtensionExtension | MentionsWidget timeline | IceCubesAppWidgetsExtension/MentionWidget/MentionWidget.swift | IceCubesAppWidgetsExtension/MentionWidget/MentionWidget.swift |
| IceCubesAppWidgetsExtensionExtension | AccountWidget timeline | IceCubesAppWidgetsExtension/AccountWidget/AccountWidget.swift::timeline | IceCubesAppWidgetsExtension/AccountWidget/AccountWidget.swift:20 |

### test

| module | target | at | files | note |
| --- | --- | --- | --- | --- |
| Account | AccountTests | Packages/Account/Package.swift:46 | Packages/Account/Tests/AccountTests |  |
| Env | EnvTests | Packages/Env/Package.swift:39 | Packages/Env/Tests | no Tests/EnvTests folder; the one file is Packages/Env/Tests/RouterTests.swift |
| Models | ModelsTests | Packages/Models/Package.swift:33 | Packages/Models/Tests/ModelsTests |  |
| NetworkClient | NetworkClientTests | Packages/NetworkClient/Package.swift:33 | Packages/NetworkClient/Tests/NetworkClientTests |  |
| StatusKit | StatusKitTests | Packages/StatusKit/Package.swift:46 | Packages/StatusKit/Tests/StatusKitTests |  |
| Timeline | TimelineTests | Packages/Timeline/Package.swift:46 | Packages/Timeline/Tests/TimelineTests |  |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | method | to | what | url | caller | at | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| http | POST | Mastodon server |  | /api/v1/apps | Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift::oauthURL | Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift:226 |  |
| http | POST | Mastodon server |  | /oauth/token | Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift::continueOauthFlow | Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift:241 |  |
| browser_open |  | Mastodon server |  | /oauth/authorize | IceCubesApp/App/Tabs/Settings/AddAccountsView.swift::signIn | IceCubesApp/App/Tabs/Settings/AddAccountsView.swift:288 | web authentication session with the icecubesapp callback scheme |
| http | GET | Mastodon server |  | /api/v1/accounts/verify_credentials | IceCubesApp/App/Tabs/Settings/AddAccountsView.swift::continueSignIn | IceCubesApp/App/Tabs/Settings/AddAccountsView.swift:306 |  |
| http | GET | Mastodon server |  | /api/v1/timelines/{home,public,list,tag,link} | Packages/Timeline/Sources/Timeline/actors/TimelineStatusFetcher.swift::fetchFirstPage | Packages/Timeline/Sources/Timeline/actors/TimelineStatusFetcher.swift:31 |  |
| http | GET | Mastodon server |  | /api/v1/timelines/* | IceCubesAppWidgetsExtension/Shared/SharedUtils.swift::loadStatuses | IceCubesAppWidgetsExtension/Shared/SharedUtils.swift:17 |  |
| http | GET | Mastodon server |  | /api/v1/markers | Packages/Timeline/Sources/Timeline/View/TimelineViewModel.swift::fetchMarker | Packages/Timeline/Sources/Timeline/View/TimelineViewModel.swift:600 |  |
| http | POST | Mastodon server |  | /api/v1/markers | Packages/Timeline/Sources/Timeline/View/TimelineViewModel.swift::saveMarker | Packages/Timeline/Sources/Timeline/View/TimelineViewModel.swift:614 |  |
| http | POST | Mastodon server |  | /api/v1/statuses | Packages/StatusKit/Sources/StatusKit/Editor/Services/PostingService.swift::postStatus | Packages/StatusKit/Sources/StatusKit/Editor/Services/PostingService.swift:80 |  |
| http | PUT | Mastodon server |  | /api/v1/statuses/{id} | Packages/StatusKit/Sources/StatusKit/Editor/Services/PostingService.swift::editStatus | Packages/StatusKit/Sources/StatusKit/Editor/Services/PostingService.swift:84 |  |
| http | POST | Mastodon server |  | /api/v1/statuses | IceCubesAppIntents/InlinePostIntent.swift::perform | IceCubesAppIntents/InlinePostIntent.swift:60 |  |
| http | POST | Mastodon server |  | /api/v1/statuses/{id}/translate | Packages/StatusKit/Sources/StatusKit/Row/StatusRowViewModel.swift::translateWithInstance | Packages/StatusKit/Sources/StatusKit/Row/StatusRowViewModel.swift:456 |  |
| http | GET | Mastodon server |  | /api/v1/notifications | Packages/Notifications/Sources/Notifications/List/NotificationsListDataSource.swift::fetchNotifications | Packages/Notifications/Sources/Notifications/List/NotificationsListDataSource.swift:124 |  |
| http | GET | Mastodon server |  | /api/v1/notifications/{id} | IceCubesNotifications/NotificationService.swift::toRemoteNotification | IceCubesNotifications/NotificationService.swift:167 |  |
| http | POST | Mastodon server |  | /api/v1/push/subscription | Packages/Env/Sources/Env/PushNotificationsService.swift::updateSubscription | Packages/Env/Sources/Env/PushNotificationsService.swift:268 |  |
| http | GET | Mastodon server |  | /api/v2/instance | IceCubesActionExtension/ActionRequestHandler.swift::isMastodonInstance | IceCubesActionExtension/ActionRequestHandler.swift:55 |  |
| websocket | GET | Mastodon server |  | wss://<server>/api/v1/streaming | Packages/Env/Sources/Env/StreamWatcher.swift::connect | Packages/Env/Sources/Env/StreamWatcher.swift:48 |  |
| http | GET | instances.social |  | https://instances.social/api/1.0/instances/search | IceCubesApp/App/Tabs/Settings/AddAccountsView.swift::AddAccountView | IceCubesApp/App/Tabs/Settings/AddAccountsView.swift:113 |  |
| http | GET | instances.social |  | https://instances.social/api/1.0/instances/list | IceCubesApp/App/Tabs/Timeline/AddRemoteTimelineView.swift::AddRemoteTimelineView | IceCubesApp/App/Tabs/Timeline/AddRemoteTimelineView.swift:85 |  |
| http | POST | DeepL |  | https://api.deepl.com/v2/translate | Packages/NetworkClient/Sources/NetworkClient/DeepLClient.swift::request | Packages/NetworkClient/Sources/NetworkClient/DeepLClient.swift:49 |  |
| http | POST | Ice Cubes relay |  | https://icecubesrelay.fly.dev/openai | Packages/NetworkClient/Sources/NetworkClient/OpenAIClient.swift::request | Packages/NetworkClient/Sources/NetworkClient/OpenAIClient.swift:95 |  |
| sdk |  | Apple Push Notification service | registerForRemoteNotifications |  | Packages/Env/Sources/Env/PushNotificationsService.swift::requestPushNotifications | Packages/Env/Sources/Env/PushNotificationsService.swift:145 |  |
| sdk |  | RevenueCat | Purchases.shared.getCustomerInfo: supporter entitlement |  | IceCubesApp/App/Main/IceCubesApp.swift::setupRevenueCat | IceCubesApp/App/Main/IceCubesApp.swift:77 |  |
| sdk |  | RevenueCat | Purchases.shared.purchase: tip or subscription |  | IceCubesApp/App/Tabs/Settings/SupportAppView.swift::purchase | IceCubesApp/App/Tabs/Settings/SupportAppView.swift:112 |  |
| sdk |  | WishKit | WishKit.FeedbackListView |  | IceCubesApp/App/Tabs/Settings/WishlistView.swift::WishlistView | IceCubesApp/App/Tabs/Settings/WishlistView.swift:8 |  |
| sdk |  | TelemetryDeck | TelemetryDeck.signal |  | Packages/Env/Sources/Env/Telemetry.swift::signal | Packages/Env/Sources/Env/Telemetry.swift:12 |  |
| http | GET | DuckDuckGo Icons |  | https://icons.duckduckgo.com/ip3/<host>.ico | Packages/StatusKit/Sources/StatusKit/Row/Subviews/StatusRowCardView.swift::StatusRowCardView | Packages/StatusKit/Sources/StatusKit/Row/Subviews/StatusRowCardView.swift:42 |  |
| http | POST | Emerge Tools |  | https://api.emergetools.com/upload | ci_scripts/ci_post_xcodebuild.sh | ci_scripts/ci_post_xcodebuild.sh:56 |  |

## 12. Stores

| store | kind | declared_in | holds | writes | reads |
| --- | --- | --- | --- | --- | --- |
| keychain | iOS keychain shared through a keychain access group | Packages/Models/Sources/Models/App/App.swift:11, IceCubesApp/App/IceCubesApp.entitlements:29 | signed-in accounts with their OAuth tokens, the Web Push private key and auth secret, the user's DeepL key | Packages/AppAccount/Sources/AppAccount/AppAccount.swift:19, Packages/Env/Sources/Env/PushNotificationsService.swift:39, Packages/Env/Sources/Env/PushNotificationsService.swift:72, Packages/Env/Sources/Env/DeepLUserAPIHandler.swift:20 | Packages/AppAccount/Sources/AppAccount/AppAccount.swift:32, Packages/Env/Sources/Env/PushNotificationsService.swift:32, Packages/Env/Sources/Env/PushNotificationsService.swift:66, Packages/Env/Sources/Env/DeepLUserAPIHandler.swift:38, IceCubesNotifications/NotificationService.swift:41 |
| swiftdata | SwiftData store (SQLite) of the app | IceCubesApp/App/Router/AppRegistry.swift:261, Packages/Models/Sources/Models/SwiftData | Draft, LocalTimeline, TagGroup, RecentTag, MetricsNotificationGroup | Packages/StatusKit/Sources/StatusKit/Editor/ToolbarItems.swift:94, IceCubesApp/App/Tabs/TagGroup/EditTagGroupView.swift:89, IceCubesApp/App/Tabs/Timeline/AddRemoteTimelineView.swift:48, Packages/StatusKit/Sources/StatusKit/Editor/Components/AutoComplete/ExpandedView.swift:79, Packages/Account/Sources/Account/Metrics/AccountMetricsStore.swift:52 | Packages/StatusKit/Sources/StatusKit/Editor/Drafts/DraftsListView.swift:13, IceCubesApp/App/Tabs/Timeline/TimelineTab.swift:30, IceCubesApp/App/Tabs/Timeline/TimelineTab.swift:31, IceCubesApp/App/Main/AppView.swift:36, Packages/StatusKit/Sources/StatusKit/Editor/Components/AutoComplete/RecentTagsView.swift:15 |
| timeline-cache | filesystem: Bodega SQLite files per account and timeline | Packages/Timeline/Sources/Timeline/actors/TimelineCache.swift:20 | the last loaded items of each timeline, with gaps | Packages/Timeline/Sources/Timeline/actors/TimelineCache.swift:68, Packages/Timeline/Sources/Timeline/View/TimelineViewModel.swift:168 | Packages/Timeline/Sources/Timeline/actors/TimelineCache.swift:75, Packages/Timeline/Sources/Timeline/View/TimelineViewModel.swift:174 |
| user-defaults | UserDefaults through @AppStorage, standard and the app group suite | Packages/Env/Sources/Env/UserPreferences.swift:10, IceCubesApp/App/IceCubesApp.entitlements:21 | preferences, theme, tab order, last timeline filter, the current account id | Packages/Env/Sources/Env/UserPreferences.swift:10, Packages/DesignSystem/Sources/DesignSystem/Theme.swift:22, Packages/AppAccount/Sources/AppAccount/AppAccountsManager.swift:10 | Packages/Env/Sources/Env/UserPreferences.swift:10, IceCubesApp/App/Tabs/Timeline/TimelineTab.swift:28, IceCubesApp/App/Tabs/Tabs.swift:389 |

## 13. Configuration

| name | at | keys | note |
| --- | --- | --- | --- |
| IceCubesApp.xcconfig (from the template) | IceCubesApp.xcconfig.template:1 | DEVELOPMENT_TEAM, BUNDLE_ID_PREFIX | the project's Debug configuration reads IceCubesApp.xcconfig (IceCubesApp.xcodeproj/project.pbxproj:929), which is not committed; README.md:158 says to copy the template |
| IceCubesApp-release.xcconfig | IceCubesApp-release.xcconfig:1 | DEVELOPMENT_TEAM, BUNDLE_ID_PREFIX | base of the project's Release configuration (IceCubesApp.xcodeproj/project.pbxproj:997) |
| AppInfo constants | Packages/Models/Sources/Models/App/App.swift:5 | clientName, scheme, scopes, weblink, revenueCatKey, defaultServer, keychainGroup |  |
| URL scheme | IceCubesApp/Info.plist:12 | CFBundleURLSchemes | icecubesapp, used as OAuth callback and deep link |
| App entitlements | IceCubesApp/App/IceCubesApp.entitlements:5 | aps-environment, com.apple.developer.icloud-container-identifiers, com.apple.developer.icloud-services, com.apple.security.application-groups, keychain-access-groups |  |
| SwiftFormat | .swiftformat |  |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | targets | from_docs | configured_in | needs | note | in_daodan | shell | before | runner | scope | evidence | surface | port | launcher | whole_system | env |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | IceCubesApp |  |  | . | cp, IceCubesApp.xcconfig.template, IceCubesApp.xcconfig | project | dichiarato | README.md:158 | cp IceCubesApp.xcconfig.template IceCubesApp.xcconfig | Creates the uncommitted IceCubesApp.xcconfig required by the Debug configuration before building. | IceCubesApp, IceCubesActionExtension, IceCubesNotifications, IceCubesShareExtension, IceCubesAppWidgetsExtensionExtension | yes | IceCubesApp.xcodeproj/project.pbxproj:929 | `{"files": [{"name": "IceCubesApp.xcconfig.template", "at": "README.md:158"}]}` | README.md:161 says to fill in DEVELOPMENT_TEAM and BUNDLE_ID_PREFIX inside IceCubesApp.xcconfig. | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | IceCubesApp |  |  | . | xcodebuild, -resolvePackageDependencies, -project, IceCubesApp.xcodeproj, -scheme, IceCubesApp | convention | dichiarato | IceCubesApp.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:3 | "pins" : [ | Resolves all pinned remote SwiftPM dependencies for IceCubesApp and its thirteen local Swift packages. | IceCubesApp, IceCubesActionExtension, IceCubesNotifications, IceCubesShareExtension, IceCubesAppWidgetsExtensionExtension, Account, AppAccount, Conversations, DesignSystem, Env, Explore, Lists, MediaUI, Models, NetworkClient, Notifications, StatusKit, Timeline |  |  | `{"files": [{"name": "IceCubesApp.xcodeproj/project.pbxproj", "at": "IceCubesApp.xcodeproj/project.pbxproj:578"}, {"name": "IceCubesApp.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved", "at": "IceCubesApp.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:1"}], "tools": [{"name": "xcodebuild", "at": "scripts/launch_sim.sh:29"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | IceCubesApp |  | ci_scripts/ci_pre_xcodebuild.sh | IceCubesApp | plutil, -replace, OPENAI_SECRET, -string, $OPENAI_SECRET, Secret.plist | ci | dichiarato | ci_scripts/ci_pre_xcodebuild.sh:4 | plutil -replace OPENAI_SECRET -string $OPENAI_SECRET Secret.plist | Writes OPENAI_SECRET into IceCubesApp/Secret.plist during the Xcode Cloud pre-xcodebuild hook. |  |  |  | `{"env": [{"name": "OPENAI_SECRET", "at": "ci_scripts/ci_pre_xcodebuild.sh:4"}], "tools": [{"name": "plutil", "at": "ci_scripts/ci_pre_xcodebuild.sh:4"}]}` | Secret.plist is not committed in the repository and no Swift file reads it at this commit; local builds do not run ci_pre_xcodebuild.sh. | not measured | yes |  |  |  |  |  |  |  |  |  |
| prepares | IceCubesApp |  | ci_scripts/ci_pre_xcodebuild.sh | IceCubesApp | plutil, -replace, DEEPL_SECRET, -string, $DEEPL_SECRET, Secret.plist | ci | dichiarato | ci_scripts/ci_pre_xcodebuild.sh:5 | plutil -replace DEEPL_SECRET -string $DEEPL_SECRET Secret.plist | Writes DEEPL_SECRET into IceCubesApp/Secret.plist during the Xcode Cloud pre-xcodebuild hook. |  |  |  | `{"env": [{"name": "DEEPL_SECRET", "at": "ci_scripts/ci_pre_xcodebuild.sh:5"}], "tools": [{"name": "plutil", "at": "ci_scripts/ci_pre_xcodebuild.sh:5"}]}` | Secret.plist is not committed in the repository and no Swift file reads it at this commit; the app reads a user-entered DeepL key from the keychain instead. | not measured | yes |  |  |  |  |  |  |  |  |  |
| builds | IceCubesApp |  | scripts/launch_sim.sh | . | xcodebuild, -project, "${PROJECT}", -scheme, "${SCHEME}", -destination, "${DESTINATION}", -derivedDataPath, "${DERIVED_DATA}", build | project | dichiarato | scripts/launch_sim.sh:37 | xcodebuild | Builds IceCubesApp and its four embedded extensions for the iOS Simulator into build/sim inside launch_sim.sh. | IceCubesApp, IceCubesActionExtension, IceCubesNotifications, IceCubesShareExtension, IceCubesAppWidgetsExtensionExtension |  |  | `{"files": [{"name": "IceCubesApp.xcconfig", "at": "IceCubesApp.xcodeproj/project.pbxproj:929"}], "tools": [{"name": "xcodebuild", "at": "scripts/launch_sim.sh:37"}, {"name": "iOS Simulator (iPhone Air)", "at": "scripts/launch_sim.sh:7"}]}` | scripts/launch_sim.sh:5-9 sets PROJECT=IceCubesApp.xcodeproj, SCHEME=IceCubesApp, SIMULATOR_NAME='iPhone Air', DESTINATION='platform=iOS Simulator,name=${SIMULATOR_NAME},OS=latest', DERIVED_DATA=build/sim; lines 29-34 run the same build piped to xcpretty when available. | not measured | yes | `[{"root": ".", "argv": ["cp", "IceCubesApp.xcconfig.template", "IceCubesApp.xcconfig"], "declared_in": "README.md:158"}, {"root": ".", "argv": ["xcodebuild", "-resolvePackageDependencies", "-project", "IceCubesApp.xcodeproj", "-scheme", "IceCubesApp"], "declared_in": "IceCubesApp.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:3"}]` |  |  |  |  |  |  |  |  |
| builds | IceCubesApp |  |  | . | xcodebuild, -project, IceCubesApp.xcodeproj, -scheme, IceCubesApp, -destination, platform=macOS,variant=Mac Catalyst, -configuration, Debug, build | convention | dichiarato | IceCubesApp.xcodeproj/xcshareddata/xcschemes/IceCubesApp.xcscheme:5 | <BuildAction | Builds the IceCubesApp target for macOS via Mac Catalyst (Debug configuration). |  |  |  | `{"files": [{"name": "IceCubesApp.xcconfig", "at": "IceCubesApp.xcodeproj/project.pbxproj:929"}], "tools": [{"name": "xcodebuild", "at": "IceCubesApp.xcodeproj/project.pbxproj:578"}, {"name": "macOS 13.0+ (Mac Catalyst)", "at": "IceCubesApp.xcodeproj/project.pbxproj:1099"}]}` | SUPPORTS_MACCATALYST = YES at IceCubesApp.xcodeproj/project.pbxproj:1106; CLAUDE.md:171 also documents building the macOS destination via XcodeBuildMCP. | not measured |  | `[{"root": ".", "argv": ["cp", "IceCubesApp.xcconfig.template", "IceCubesApp.xcconfig"], "declared_in": "README.md:158"}, {"root": ".", "argv": ["xcodebuild", "-resolvePackageDependencies", "-project", "IceCubesApp.xcodeproj", "-scheme", "IceCubesApp"], "declared_in": "IceCubesApp.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:3"}]` |  |  |  |  |  |  |  |  |
| builds | IceCubesActionExtension |  |  | . | xcodebuild, -project, IceCubesApp.xcodeproj, -scheme, IceCubesActionExtension, -configuration, Debug, build | convention | dichiarato | IceCubesApp.xcodeproj/xcshareddata/xcschemes/IceCubesActionExtension.xcscheme:6 | <BuildAction | Builds the Safari action extension target together with its host IceCubesApp bundle. |  |  |  | `{"files": [{"name": "IceCubesApp.xcconfig", "at": "IceCubesApp.xcodeproj/project.pbxproj:929"}], "tools": [{"name": "xcodebuild", "at": "IceCubesApp.xcodeproj/project.pbxproj:578"}]}` |  | not measured |  | `[{"root": ".", "argv": ["cp", "IceCubesApp.xcconfig.template", "IceCubesApp.xcconfig"], "declared_in": "README.md:158"}]` |  |  |  |  |  |  |  |  |
| builds | IceCubesNotifications |  |  | . | xcodebuild, -project, IceCubesApp.xcodeproj, -scheme, IceCubesNotifications, -configuration, Debug, build | convention | dichiarato | IceCubesApp.xcodeproj/xcshareddata/xcschemes/IceCubesNotifications.xcscheme:6 | <BuildAction | Builds the notification service extension target together with its host IceCubesApp bundle. |  |  |  | `{"files": [{"name": "IceCubesApp.xcconfig", "at": "IceCubesApp.xcodeproj/project.pbxproj:929"}], "tools": [{"name": "xcodebuild", "at": "IceCubesApp.xcodeproj/project.pbxproj:578"}]}` |  | not measured |  | `[{"root": ".", "argv": ["cp", "IceCubesApp.xcconfig.template", "IceCubesApp.xcconfig"], "declared_in": "README.md:158"}]` |  |  |  |  |  |  |  |  |
| builds | IceCubesShareExtension |  |  | . | xcodebuild, -project, IceCubesApp.xcodeproj, -scheme, IceCubesShareExtension, -configuration, Debug, build | convention | dichiarato | IceCubesApp.xcodeproj/xcshareddata/xcschemes/IceCubesShareExtension.xcscheme:6 | <BuildAction | Builds the share sheet extension target together with its host IceCubesApp bundle. |  |  |  | `{"files": [{"name": "IceCubesApp.xcconfig", "at": "IceCubesApp.xcodeproj/project.pbxproj:929"}], "tools": [{"name": "xcodebuild", "at": "IceCubesApp.xcodeproj/project.pbxproj:578"}]}` |  | not measured |  | `[{"root": ".", "argv": ["cp", "IceCubesApp.xcconfig.template", "IceCubesApp.xcconfig"], "declared_in": "README.md:158"}]` |  |  |  |  |  |  |  |  |
| builds | IceCubesAppWidgetsExtensionExtension |  |  | . | xcodebuild, -project, IceCubesApp.xcodeproj, -scheme, IceCubesAppWidgetsExtensionExtension, -configuration, Debug, build | convention | dichiarato | IceCubesApp.xcodeproj/xcshareddata/xcschemes/IceCubesAppWidgetsExtensionExtension.xcscheme:6 | <BuildAction | Builds the WidgetKit home screen widgets extension target together with its host IceCubesApp bundle. |  |  |  | `{"files": [{"name": "IceCubesApp.xcconfig", "at": "IceCubesApp.xcodeproj/project.pbxproj:929"}], "tools": [{"name": "xcodebuild", "at": "IceCubesApp.xcodeproj/project.pbxproj:578"}]}` |  | not measured |  | `[{"root": ".", "argv": ["cp", "IceCubesApp.xcconfig.template", "IceCubesApp.xcconfig"], "declared_in": "README.md:158"}]` |  |  |  |  |  |  |  |  |
| tests | Account |  |  | Packages/Account | xcodebuild, test, -scheme, AccountTests, -destination, platform=iOS Simulator,name=iPhone Air,OS=latest | convention | dichiarato | Packages/Account/.swiftpm/xcode/xcshareddata/xcschemes/AccountTests.xcscheme:9 | <TestAction | Runs the AccountTests XCTest suite for the Account Swift package on an iOS Simulator. |  |  |  | `{"tools": [{"name": "xcodebuild", "at": "Packages/Account/Package.swift:10"}, {"name": "iOS Simulator", "at": "CLAUDE.md:26"}]}` | CLAUDE.md:26 runs the same scheme via XcodeBuildMCP; plain swift test fails on macOS because Package.swift:10-11 targets iOS 18 and visionOS 1 only. | not measured |  |  | xctest | unit | Packages/Account/Tests/AccountTests/AccountMetricsStoreTests.swift:10 |  |  |  |  |  |
| tests | Env |  |  | Packages/Env | xcodebuild, test, -scheme, Env, -destination, platform=iOS Simulator,name=iPhone Air,OS=latest | convention | dichiarato | Packages/Env/Package.swift:38 | .testTarget( | Runs the EnvTests Swift Testing suite for the Env Swift package on an iOS Simulator. |  |  |  | `{"tools": [{"name": "xcodebuild", "at": "Packages/Env/Package.swift:10"}, {"name": "iOS Simulator", "at": "CLAUDE.md:30"}]}` | RouterTests.swift imports Testing (and XCTest) and uses @Test, but sits directly under Packages/Env/Tests/ instead of Packages/Env/Tests/EnvTests/; no EnvTests.xcscheme is committed (only Env.xcscheme, whose TestAction at lines 25-31 has no Testables), though CLAUDE.md:30 names scheme EnvTests. | not measured |  |  | swift-testing | unit | Packages/Env/Tests/RouterTests.swift:8 |  |  |  |  |  |
| tests | Models |  |  | Packages/Models | xcodebuild, test, -scheme, ModelsTests, -destination, platform=iOS Simulator,name=iPhone Air,OS=latest | convention | dichiarato | Packages/Models/.swiftpm/xcode/xcshareddata/xcschemes/ModelsTests.xcscheme:9 | <TestAction | Runs the ModelsTests Swift Testing suite (four test files) on an iOS Simulator. |  |  |  | `{"tools": [{"name": "xcodebuild", "at": "Packages/Models/Package.swift:10"}, {"name": "iOS Simulator", "at": "CLAUDE.md:27"}]}` | CLAUDE.md:27 runs the same scheme via XcodeBuildMCP; Package.swift:10-11 targets iOS 18 and visionOS 1 only. | not measured |  |  | swift-testing | unit | Packages/Models/Tests/ModelsTests/QuoteTests.swift:6 |  |  |  |  |  |
| tests | NetworkClient |  |  | Packages/NetworkClient | xcodebuild, test, -scheme, NetworkClient, -destination, platform=iOS Simulator,name=iPhone Air,OS=latest | convention | dichiarato | Packages/NetworkClient/Package.swift:32 | .testTarget( | Runs the NetworkClientTests XCTest suite (pagination and instance suggestions) on an iOS Simulator. |  |  |  | `{"tools": [{"name": "xcodebuild", "at": "Packages/NetworkClient/Package.swift:10"}, {"name": "iOS Simulator", "at": "CLAUDE.md:28"}]}` | Packages/NetworkClient/.swiftpm/xcode/xcshareddata/xcschemes/NetworkTests.xcscheme:22 references a non-existent BlueprintName NetworkTests instead of NetworkClientTests (declared in Package.swift:33), and CLAUDE.md:28 cites scheme NetworkTests. | not measured |  |  | xctest | unit | Packages/NetworkClient/Tests/NetworkClientTests/AccountsPaginationTests.swift:5 |  |  |  |  |  |
| tests | StatusKit |  |  | Packages/StatusKit | xcodebuild, test, -scheme, StatusKitTests, -destination, platform=iOS Simulator,name=iPhone Air,OS=latest | convention | dichiarato | Packages/StatusKit/.swiftpm/xcode/xcshareddata/xcschemes/StatusKitTests.xcscheme:9 | <TestAction | Runs the StatusKitTests XCTest suite (nine editor and posting service test files) on an iOS Simulator. |  |  |  | `{"tools": [{"name": "xcodebuild", "at": "Packages/StatusKit/Package.swift:10"}, {"name": "iOS Simulator", "at": "Packages/StatusKit/Package.swift:10"}]}` | Imports UIKit in test files and targets iOS 18 / visionOS 1 only (Packages/StatusKit/Package.swift:10-11). | not measured |  |  | xctest | unit | Packages/StatusKit/Tests/StatusKitTests/PostingServiceTests.swift:9 |  |  |  |  |  |
| tests | Timeline |  |  | Packages/Timeline | xcodebuild, test, -scheme, TimelineTests, -destination, platform=iOS Simulator,name=iPhone Air,OS=latest | convention | dichiarato | Packages/Timeline/.swiftpm/xcode/xcshareddata/xcschemes/TimelineTests.xcscheme:9 | <TestAction | Runs the TimelineTests Swift Testing suite (three test files) on an iOS Simulator. |  |  |  | `{"tools": [{"name": "xcodebuild", "at": "Packages/Timeline/Package.swift:10"}, {"name": "iOS Simulator", "at": "CLAUDE.md:29"}]}` | TimelineViewModelTests.swift imports both Testing and XCTest with @Test functions; CLAUDE.md:29 runs the same scheme via XcodeBuildMCP. | not measured |  |  | swift-testing | unit | Packages/Timeline/Tests/TimelineTests/TimelineFilterTests.swift:11 |  |  |  |  |  |
| starts | IceCubesApp | App |  | . | scripts/launch_sim.sh | project | dichiarato | scripts/launch_sim.sh:1 | #!/usr/bin/env bash | Boots an iOS Simulator, builds IceCubesApp (with all four embedded extensions), installs the app bundle and launches it. |  |  |  | `{"files": [{"name": "IceCubesApp.xcconfig", "at": "IceCubesApp.xcodeproj/project.pbxproj:929"}], "tools": [{"name": "xcodebuild", "at": "scripts/launch_sim.sh:29"}, {"name": "xcrun simctl", "at": "scripts/launch_sim.sh:12"}, {"name": "iOS Simulator (iPhone Air)", "at": "scripts/launch_sim.sh:7"}]}` | Opens signed-out browsing public timelines on mastodon.social; interactive timelines, posting, notifications and extensions require signing in to a Mastodon account via OAuth. | not measured |  | `[{"root": ".", "argv": ["cp", "IceCubesApp.xcconfig.template", "IceCubesApp.xcconfig"], "declared_in": "README.md:158"}]` |  |  |  | ios |  |  |  |  |
| starts | IceCubesApp | App | scripts/launch_sim.sh | . | xcrun, simctl, launch, booted, "${BUNDLE_ID}" | project | dichiarato | scripts/launch_sim.sh:64 | xcrun simctl launch booted "${BUNDLE_ID}" | Launches the installed IceCubesApp bundle on the booted iOS Simulator inside launch_sim.sh. |  |  |  | `{"tools": [{"name": "xcrun simctl", "at": "scripts/launch_sim.sh:64"}]}` |  | not measured | yes | `[{"root": ".", "argv": ["xcrun", "simctl", "install", "booted", "\"${APP_PATH}\""], "declared_in": "scripts/launch_sim.sh:61"}]` |  |  |  | ios |  |  |  |  |
| starts | IceCubesApp | App |  | . |  | project | dichiarato | IceCubesApp.xcodeproj/xcshareddata/xcschemes/IceCubesApp.xcscheme:33 | <LaunchAction | Runs the shared IceCubesApp Xcode scheme in Debug configuration on iPhone, iPad, Mac Catalyst or Apple Vision Pro. |  |  |  | `{"files": [{"name": "IceCubesApp.xcconfig", "at": "IceCubesApp.xcodeproj/project.pbxproj:929"}], "tools": [{"name": "Xcode", "at": "IceCubesApp.xcodeproj/project.pbxproj:542"}]}` |  | not measured |  | `[{"root": ".", "argv": ["cp", "IceCubesApp.xcconfig.template", "IceCubesApp.xcconfig"], "declared_in": "README.md:158"}]` |  |  |  | ios |  | `{"tool": "Xcode", "type": "LaunchAction", "request": "launch", "scheme": "IceCubesApp", "buildConfiguration": "Debug", "product": "Ice Cubes.app"}` |  |  |
| starts |  | App |  | . | scripts/launch_sim.sh | project | dichiarato | scripts/launch_sim.sh:1 | #!/usr/bin/env bash | Starts the complete local Ice Cubes system on an iOS Simulator: IceCubesApp with all four embedded extensions and thirteen local Swift packages. |  |  |  | `{"files": [{"name": "IceCubesApp.xcconfig", "at": "IceCubesApp.xcodeproj/project.pbxproj:929"}], "tools": [{"name": "xcodebuild", "at": "scripts/launch_sim.sh:29"}, {"name": "xcrun simctl", "at": "scripts/launch_sim.sh:12"}, {"name": "iOS Simulator (iPhone Air)", "at": "scripts/launch_sim.sh:7"}]}` | Ice Cubes has no local backend server; it connects directly to the user's Mastodon server and external services (plus the unseen relay at icecubesrelay.fly.dev for push notifications and AI alt text). | not measured |  | `[{"root": ".", "argv": ["cp", "IceCubesApp.xcconfig.template", "IceCubesApp.xcconfig"], "declared_in": "README.md:158"}]` |  |  |  | ios |  |  | yes |  |
| starts | IceCubesShareExtension | Share extension |  | . |  | project | dichiarato | IceCubesApp.xcodeproj/xcshareddata/xcschemes/IceCubesShareExtension.xcscheme:47 | <LaunchAction | Launches the iOS Share extension via Xcode by prompting for a host app (askForAppToLaunch = Yes) after installing Ice Cubes.app. |  |  |  | `{"files": [{"name": "IceCubesApp.xcconfig", "at": "IceCubesApp.xcodeproj/project.pbxproj:929"}], "tools": [{"name": "Xcode", "at": "IceCubesApp.xcodeproj/project.pbxproj:542"}]}` | An iOS share extension does not run standalone; in normal use it is activated from another app's share sheet. | not measured |  | `[{"root": ".", "argv": ["cp", "IceCubesApp.xcconfig.template", "IceCubesApp.xcconfig"], "declared_in": "README.md:158"}]` |  |  |  | ios |  | `{"tool": "Xcode", "type": "LaunchAction", "request": "launch", "scheme": "IceCubesShareExtension", "buildConfiguration": "Debug", "product": "IceCubesShareExtension.appex", "host": "Ice Cubes.app"}` |  |  |
| starts | IceCubesAppWidgetsExtensionExtension | Widgets |  | . |  | project | dichiarato | IceCubesApp.xcodeproj/xcshareddata/xcschemes/IceCubesAppWidgetsExtensionExtension.xcscheme:48 | <LaunchAction | Launches the WidgetKit home screen widgets extension in Xcode with its default timeline preview settings. |  |  |  | `{"files": [{"name": "IceCubesApp.xcconfig", "at": "IceCubesApp.xcodeproj/project.pbxproj:929"}], "tools": [{"name": "Xcode", "at": "IceCubesApp.xcodeproj/project.pbxproj:542"}]}` | Runs embedded in Ice Cubes.app and rendered by WidgetKit on the iOS home screen. | not measured |  | `[{"root": ".", "argv": ["cp", "IceCubesApp.xcconfig.template", "IceCubesApp.xcconfig"], "declared_in": "README.md:158"}]` |  |  |  | ios |  | `{"tool": "Xcode", "type": "LaunchAction", "request": "launch", "scheme": "IceCubesAppWidgetsExtensionExtension", "buildConfiguration": "Debug", "product": "IceCubesAppWidgetsExtensionExtension.appex", "host": "Ice Cubes.app"}` |  | `{"_XCWidgetKind": "", "_XCWidgetDefaultView": "timeline", "_XCWidgetFamily": "systemMedium"}` |
| starts | IceCubesActionExtension |  |  | . |  | project | dichiarato | IceCubesApp.xcodeproj/xcshareddata/xcschemes/IceCubesActionExtension.xcscheme:47 | <LaunchAction | Launches the Safari action extension via Xcode by prompting for a host app (typically Safari) after installing Ice Cubes.app. |  |  |  | `{"files": [{"name": "IceCubesApp.xcconfig", "at": "IceCubesApp.xcodeproj/project.pbxproj:929"}], "tools": [{"name": "Xcode", "at": "IceCubesApp.xcodeproj/project.pbxproj:542"}]}` |  | not measured |  | `[{"root": ".", "argv": ["cp", "IceCubesApp.xcconfig.template", "IceCubesApp.xcconfig"], "declared_in": "README.md:158"}]` |  |  |  |  |  | `{"tool": "Xcode", "type": "LaunchAction", "request": "launch", "scheme": "IceCubesActionExtension", "buildConfiguration": "Debug", "product": "IceCubesActionExtension.appex", "host": "Ice Cubes.app"}` |  |  |
| starts | IceCubesNotifications |  |  | . |  | project | dichiarato | IceCubesApp.xcodeproj/xcshareddata/xcschemes/IceCubesNotifications.xcscheme:47 | <LaunchAction | Launches the notification service extension via Xcode against a host app to intercept incoming remote push notifications. |  |  |  | `{"files": [{"name": "IceCubesApp.xcconfig", "at": "IceCubesApp.xcodeproj/project.pbxproj:929"}], "tools": [{"name": "Xcode", "at": "IceCubesApp.xcodeproj/project.pbxproj:542"}]}` | IceCubesNotifications.xcscheme:62 contains a developer-specific hardcoded simulator RemotePath under /Users/dimillian/. | not measured |  | `[{"root": ".", "argv": ["cp", "IceCubesApp.xcconfig.template", "IceCubesApp.xcconfig"], "declared_in": "README.md:158"}]` |  |  |  |  |  | `{"tool": "Xcode", "type": "LaunchAction", "request": "launch", "scheme": "IceCubesNotifications", "buildConfiguration": "Debug", "product": "IceCubesNotifications.appex", "host": "Ice Cubes.app"}` |  |  |
| debug | IceCubesApp | App |  | . |  | project | dichiarato | IceCubesApp.xcodeproj/xcshareddata/xcschemes/IceCubesApp.xcscheme:35 | Xcode.DebuggerFoundation.Debugger.LLDB | Builds and launches IceCubesApp under LLDB in Xcode using the shared IceCubesApp scheme. |  |  |  | `{"files": [{"name": "IceCubesApp.xcconfig", "at": "IceCubesApp.xcodeproj/project.pbxproj:929"}], "tools": [{"name": "Xcode", "at": "IceCubesApp.xcodeproj/project.pbxproj:542"}]}` | Attaches LLDB for iOS Simulator, iOS device, Mac Catalyst (desktop) or visionOS depending on the destination selected in Xcode. | not measured |  | `[{"root": ".", "argv": ["cp", "IceCubesApp.xcconfig.template", "IceCubesApp.xcconfig"], "declared_in": "README.md:158"}]` |  |  |  | ios |  | `{"tool": "Xcode", "type": "LaunchAction", "request": "launch", "scheme": "IceCubesApp", "buildConfiguration": "Debug", "selectedDebuggerIdentifier": "Xcode.DebuggerFoundation.Debugger.LLDB", "selectedLauncherIdentifier": "Xcode.DebuggerFoundation.Launcher.LLDB", "product": "Ice Cubes.app"}` |  |  |
| debug | IceCubesApp | App |  | . |  | project | dichiarato | .vscode/launch.json:8 | "type": "sweetpad-lldb" | Builds, launches and attaches LLDB to IceCubesApp from VS Code through the SweetPad extension. |  |  |  | `{"files": [{"name": "IceCubesApp.xcconfig", "at": "IceCubesApp.xcodeproj/project.pbxproj:929"}], "tools": [{"name": "SweetPad VS Code extension", "at": ".vscode/launch.json:8"}, {"name": "Xcode", "at": "IceCubesApp.xcodeproj/project.pbxproj:542"}]}` |  | not measured |  | `[{"root": ".", "argv": ["cp", "IceCubesApp.xcconfig.template", "IceCubesApp.xcconfig"], "declared_in": "README.md:158"}]` |  |  |  | ios |  | `{"tool": "vscode", "type": "sweetpad-lldb", "request": "launch", "name": "Debug", "preLaunchTask": "sweetpad: launch"}` |  |  |
| builds | AppAccount |  |  | Packages/AppAccount | xcodebuild, build, -scheme, AppAccount, -destination, platform=iOS Simulator,name=iPhone Air,OS=latest | convention | dichiarato | Packages/AppAccount/Package.swift:27 | name: "AppAccount" | Compiles the AppAccount Swift package for the iOS Simulator; it has no test target. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | Conversations |  |  | Packages/Conversations | xcodebuild, build, -scheme, Conversations, -destination, platform=iOS Simulator,name=iPhone Air,OS=latest | convention | dichiarato | Packages/Conversations/Package.swift:28 | name: "Conversations" | Compiles the Conversations Swift package for the iOS Simulator; it has no test target. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | DesignSystem |  |  | Packages/DesignSystem | xcodebuild, build, -scheme, DesignSystem, -destination, platform=iOS Simulator,name=iPhone Air,OS=latest | convention | dichiarato | Packages/DesignSystem/Package.swift:28 | name: "DesignSystem" | Compiles the DesignSystem Swift package for the iOS Simulator; it has no test target. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | Explore |  |  | Packages/Explore | xcodebuild, build, -scheme, Explore, -destination, platform=iOS Simulator,name=iPhone Air,OS=latest | convention | dichiarato | Packages/Explore/Package.swift:29 | name: "Explore" | Compiles the Explore Swift package for the iOS Simulator; it has no test target. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | Lists |  |  | Packages/Lists | xcodebuild, build, -scheme, Lists, -destination, platform=iOS Simulator,name=iPhone Air,OS=latest | convention | dichiarato | Packages/Lists/Package.swift:28 | name: "Lists" | Compiles the Lists Swift package for the iOS Simulator; it has no test target. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | MediaUI |  |  | Packages/MediaUI | xcodebuild, build, -scheme, MediaUI, -destination, platform=iOS Simulator,name=iPhone Air,OS=latest | convention | dichiarato | Packages/MediaUI/Package.swift:25 | name: "MediaUI" | Compiles the MediaUI Swift package for the iOS Simulator; it has no test target. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | Notifications |  |  | Packages/Notifications | xcodebuild, build, -scheme, Notifications, -destination, platform=iOS Simulator,name=iPhone Air,OS=latest | convention | dichiarato | Packages/Notifications/Package.swift:28 | name: "Notifications" | Compiles the Notifications Swift package for the iOS Simulator; it has no test target. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | port | before | needs | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | IceCubesApp | App | . | open, build/mac/Build/Products/Debug-maccatalyst/Ice Cubes.app | proposal | proposto | Builds and launches Ice Cubes as a macOS desktop application via Mac Catalyst. | No CLI script launches the macOS build; project.pbxproj enables SUPPORTS_MACCATALYST = YES and IceCubesApp.xcscheme builds Ice Cubes.app, so building for Mac Catalyst into a derivedDataPath and opening the bundle starts the macOS desktop app. | desktop |  | `[{"root": ".", "argv": ["cp", "IceCubesApp.xcconfig.template", "IceCubesApp.xcconfig"], "declared_in": "README.md:158"}, {"root": ".", "argv": ["xcodebuild", "-project", "IceCubesApp.xcodeproj", "-scheme", "IceCubesApp", "-destination", "platform=macOS,variant=Mac Catalyst", "-configuration", "Debug", "-derivedDataPath", "build/mac", "build"], "declared_in": "IceCubesApp.xcodeproj/xcshareddata/xcschemes/IceCubesApp.xcscheme:5"}]` | `{"files": [{"name": "IceCubesApp.xcconfig", "at": "IceCubesApp.xcodeproj/project.pbxproj:929"}], "tools": [{"name": "xcodebuild", "at": "IceCubesApp.xcodeproj/project.pbxproj:578"}, {"name": "macOS 13.0+", "at": "IceCubesApp.xcodeproj/project.pbxproj:1099"}]}` | IceCubesApp.xcodeproj/project.pbxproj:1106, IceCubesApp.xcodeproj/xcshareddata/xcschemes/IceCubesApp.xcscheme:18, IceCubesApp/App/Main/IceCubesApp.swift:18 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OPENAI_SECRET | Secret written into IceCubesApp/Secret.plist by the Xcode Cloud pre-xcodebuild hook; no Swift file reads Secret.plist at this commit. | yes | IceCubesApp | prepares, release | ci_scripts/ci_pre_xcodebuild.sh:4 | no | Xcode Cloud Secret.plist OpenAI key injection (unread by Swift code at this commit) |  |  |
| DEEPL_SECRET | Secret written into IceCubesApp/Secret.plist by the Xcode Cloud pre-xcodebuild hook; the app reads a user-entered DeepL key from the keychain instead. | yes | IceCubesApp | prepares, release | ci_scripts/ci_pre_xcodebuild.sh:5 | no | Xcode Cloud Secret.plist DeepL key injection (unread by Swift code at this commit) |  |  |
| EMERGE_API_KEY | API token sent as X-API-Token to Emerge Tools when uploading the zipped release archive in the Xcode Cloud EmergeTools Upload workflow. | yes | IceCubesApp | release | ci_scripts/ci_post_xcodebuild.sh:13, ci_scripts/ci_post_xcodebuild.sh:59 | yes |  |  |  |

## 17. Logins

| unit | interface | method | has | what | external | at | checked_at | account | needed_for | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Add account | external provider | webAuthenticationSession.authenticate( | Mastodon OAuth 2.0 sign-in through ASWebAuthenticationSession (callback scheme icecubesapp://), exchanging the code for an access token stored in the shared keychain. | Mastodon server | IceCubesApp/App/Tabs/Settings/AddAccountsView.swift:288 | Packages/NetworkClient/Sources/NetworkClient/MastodonClient.swift:241 | `{"from": "external", "env": [], "at": "IceCubesApp/App/Tabs/Settings/AddAccountsView.swift:308"}` | Home timeline reading, Timeline position sync, Live timeline and notification updates, Post publication, Push notification subscription, Push notification delivery, Home screen widget refresh, Sharing to Ice Cubes, Posting from Shortcuts | Without signing in, the app still opens with signed-out public timelines on mastodon.social; personal timelines, posting, streaming, push notifications, widgets and extensions require a signed-in Mastodon account. |
|  | Settings | api key | SecureField("settings.translation.user-api-key", text: $apiKey) | Optional user-supplied DeepL Free or Pro API key entered in Translation settings and saved to the shared keychain for DeepL post translation. | DeepL | IceCubesApp/App/Tabs/Settings/TranslationSettingsView.swift:18 | Packages/NetworkClient/Sources/NetworkClient/DeepLClient.swift:49 | `{"from": "external", "env": [], "at": "IceCubesApp/App/Tabs/Settings/TranslationSettingsView.swift:137"}` | Post translation | Only required when DeepL is selected in Translation settings (or used as fallback); Mastodon instance translation and on-device Apple Translation work without a DeepL key (Packages/StatusKit/Sources/StatusKit/Row/StatusRowViewModel.swift:415-483). |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| the code of Ice Cubes relay and its forwarding to APNs and to OpenAI | the relay at icecubesrelay.fly.dev is not in this repository; the arrows relay -> APNs and relay -> OpenAI are declared from README.md:60 and from the OpenAI model the client sends (OpenAIClient.swift:38), not from code |
| Xcode Cloud workflows: which workflows build, test or archive and with which schemes | they are configured in App Store Connect; only the ci_scripts hooks are in the repository |
| the other Mastodon calls of Explore, Messages, Profile, Lists, Notifications and post actions (favourite, boost, bookmark, follow, report, polls, lists, filters) | each is one more GET or POST through the Mastodon API client like the flows drawn; about 110 endpoint cases in 23 files of Packages/NetworkClient/Sources/NetworkClient/Endpoint were not drawn one by one |
| Images/ and screenshots.pco/ | images of the README and screenshot projects: documentation media, not code |
| .vscode/ | editor configuration of the SweetPad extension (a debug launcher and the formatter), tooling |
| the Secret.plist that ci_scripts/ci_pre_xcodebuild.sh fills with OPENAI_SECRET and DEEPL_SECRET | the file is not in the repository and no Swift file reads it at this commit; no flow uses it |
| the shared app group user defaults (UserPreferences, Theme, AppStorage keys) and the notification metrics group of the SwiftData store | preferences are read and written by most screens and were not modelled as a node with flows |

### Of the graph

| what | why |
| --- | --- |
| no route is offered: the project is a client app with no server | all HTTP traffic goes out to the user's Mastodon server and to external services, listed under external_calls; entry points are the app, its scenes, App Intents, widgets and extensions |
| Mastodon endpoints not enumerated one by one | about 110 endpoint cases in 23 files of Packages/NetworkClient/Sources/NetworkClient/Endpoint (Accounts 26, Statuses 18, Notifications 14, and others) and their callers in the feature packages; external_calls lists the calls of the drawn flows |
| the relay's own routes (/push/<token>/<account>, /openai) | the relay's code is outside the repository; only the URLs the client builds are known |
| credentials written in the source | a RevenueCat public API key (Packages/Models/Sources/Models/App/App.swift:9), a WishKit key (IceCubesApp/App/Main/IceCubesApp.swift:100), a TelemetryDeck app id (Packages/Env/Sources/Env/Telemetry.swift:7) and an instances.social bearer token (Packages/NetworkClient/Sources/NetworkClient/InstanceSocialClient.swift:6); values not copied |
| user-defaults readers and writers not enumerated | about 60 @AppStorage properties across Env, DesignSystem and the app; only the declaring places are listed |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| IceCubesApp | No unit or integration tests exist for IceCubesApp or the four embedded app extension targets (IceCubesActionExtension, IceCubesNotifications, IceCubesShareExtension, IceCubesAppWidgetsExtensionExtension). | IceCubesApp.xcodeproj/project.pbxproj declares no test target and all five shared Xcode schemes have empty TestAction blocks. | no_tests |
|  | No tests exist in the seven local SwiftPM packages AppAccount, Conversations, DesignSystem, Explore, Lists, MediaUI and Notifications. | None of their Package.swift manifests declares a .testTarget and none has a Tests folder. | no_tests |
| IceCubesApp | No UI tests drive App, Share extension or Widgets on a simulator or device. | No XCUITest target or UI test suite exists in IceCubesApp.xcodeproj. | no_ui_tests |
|  | No standalone LLDB debug command or launch configuration exists for the four app extensions (IceCubesActionExtension, IceCubesNotifications, IceCubesShareExtension, IceCubesAppWidgetsExtensionExtension) or for the thirteen library SwiftPM packages. | All four extension schemes leave selectedDebuggerIdentifier empty (PosixSpawn launcher without LLDB), and the thirteen Swift packages are libraries not started on their own. | no_debug |
| IceCubesApp | Translation validation in .github/workflows/validate_translations.yml:30-35 (git clone SwiftPolyglot, swift build --package-path ./SwiftPolyglot --configuration release, swift run --package-path ./SwiftPolyglot swiftpolyglot "en,eu,..."), Emerge Tools release archive upload in ci_scripts/ci_post_xcodebuild.sh:16-65 (brew install jq, zip -r --symlinks, curl to https://api.emergetools.com/upload), and SwiftFormat formatting (.swiftformat:1, CLAUDE.md:34, .vscode/settings.json:3). | Localization checks, release size uploads and code formatting are none of the five command kinds. | other_kind |
|  | Third-party service credentials committed in Swift source: RevenueCat public API key (Packages/Models/Sources/Models/App/App.swift:9 and IceCubesApp/App/Main/IceCubesApp.swift:76), WishKit key (IceCubesApp/App/Main/IceCubesApp.swift:100), TelemetryDeck app ID (Packages/Env/Sources/Env/Telemetry.swift:7) and an instances.social bearer token (Packages/NetworkClient/Sources/NetworkClient/InstanceSocialClient.swift:6). | Values are embedded in source files instead of being supplied via environment variables; no secret values were copied. | secret_in_source |
| IceCubesApp | No test Mastodon account (or mock Mastodon server) and no test DeepL API key are provided in the repository. | Signing in through Add account requires a real account on a user-chosen Mastodon server, and DeepL translation requires a user-supplied DeepL API key. | no_test_account |
| IceCubesApp | Interactive app flows require an external Mastodon account; signed local builds require an Apple Developer DEVELOPMENT_TEAM in IceCubesApp.xcconfig (README.md:161); the Xcode Cloud EmergeTools Upload workflow requires an Emerge Tools API key (EMERGE_API_KEY). | None of these external accounts or team credentials can be provisioned from the checkout alone. | external_account_required |
| IceCubesApp | Xcode Cloud workflow definitions (triggers, schemes, archive steps and secret environment bindings for ci_scripts/ci_pre_xcodebuild.sh and ci_scripts/ci_post_xcodebuild.sh) and the Ice Cubes push/AI relay service at https://icecubesrelay.fly.dev. | Xcode Cloud workflows are configured in App Store Connect and the relay code lives in a separate repository outside this checkout. | outside_repository |
|  | Building, running or testing IceCubesApp and its Swift packages inside a Linux container. | All five Xcode targets (objectVersion 70, SWIFT_VERSION 6.0) and thirteen Swift packages (swift-tools-version 6.2) declare iOS 18+ / visionOS 1+ / Mac Catalyst platforms and import Apple frameworks (SwiftUI, UIKit, SwiftData, WidgetKit, AppIntents), requiring macOS with Xcode and iOS Simulator. | not_established |
| IceCubesApp | Platform-supplied Xcode Cloud variables (CI_WORKFLOW, CI_ARCHIVE_PATH, CI_BRANCH, CI_COMMIT, CI_PULL_REQUEST_NUMBER, CI_PULL_REQUEST_TARGET_COMMIT in ci_scripts/ci_post_xcodebuild.sh) and Xcode WidgetKit preview variables (_XCWidgetKind, _XCWidgetDefaultView, _XCWidgetFamily in IceCubesAppWidgetsExtensionExtension.xcscheme:71-85). | Xcode Cloud and Xcode supply these values automatically rather than a person running the project locally, so they are not listed in environment. | not_established |
| Env | Env test target layout and scheme are broken. | Packages/Env/Tests/RouterTests.swift sits outside Tests/EnvTests declared at Package.swift:38-41, and Env.xcscheme:25-31 has a TestAction with no testables. | not_established |
| NetworkClient | Shared test scheme names a missing target. | NetworkTests.xcscheme:22 references NetworkTests while Package.swift:33 declares NetworkClientTests. | not_established |
