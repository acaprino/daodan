# Wonderous (`flutter-wonderous`)

Written by `python tests/references/case_pages.py` from the references in `examples/flutter-wonderous/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/gskinnerTeam/flutter-wonderous-app |
| commit | 30ccc36a276223ebbb85dbb290d6ff2facf001ed |
| licence | MIT |
| why | Flutter/Dart multi-platform mobile (Android, iOS with WidgetKit home widget extension), web (WASM/CanvasKit), and desktop (macOS, Windows) cultural showcase app with GoRouter navigation, local SharedPreferences and iOS App Group persistence, Met Museum/wonderous.info/Google Maps/YouTube integrations, and native platform host builds (Gradle, Xcode/CocoaPods, CMake). |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 48 |
| flows | 16 |
| flow steps | 106 |
| modules | 8 |
| entry points | 75 |
| routes joined to callers | 26 |
| external calls | 31 |
| stores | 5 |
| declared commands | 13 |
| proposed commands | 3 |
| environment variables | 7 |
| of which secret | 3 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Wonderous | altro |  |  |  | Multi-platform Flutter cultural showcase app exploring eight world wonders, paired with an iOS WidgetKit home screen widget, local preferences storage, offline content-authoring helpers, and web deployment workflows. | . | `[{"at": "pubspec.yaml:2", "has": "Explore the famous wonders of the world."}]` |  |  |  |  |  |  |
| Wonderous App | applicazione |  | Wonderous | Android phone or tablet, iPhone or iPad, Browser, Mac, Windows PC | The cross-platform Flutter application with GoRouter navigation, bundled wonder and localization data, interactive galleries and timelines, embedded maps and videos, and platform hosts for Android, iOS, web, macOS, and Windows. | lib, web, android, ios/Runner, macos, windows, assets, pubspec.yaml, l10n.yaml, flutter_native_splash.yaml | `[{"at": "lib/main.dart:28", "has": "runApp(WondersApp())"}, {"at": "pubspec.yaml:1", "has": "name: wonders"}]` |  |  |  |  |  |  |
| iOS Home Widget | applicazione |  | Wonderous | iPhone or iPad | Native SwiftUI WidgetKit extension packaged inside the iOS app that displays artifact collection progress and the latest discovered artifact, deep-linking back into the Collection screen. | ios/WonderousWidget, ios/WonderousWidgetExtension.entitlements | `[{"at": "ios/WonderousWidget/WonderousWidgetBundle.swift:8", "has": "struct WonderousWidgetBundle"}]` |  |  |  |  |  |  |
| Device Preferences Store | database |  | Wonderous | Android phone or tablet, iPhone or iPad, Browser, Mac, Windows PC | Local platform SharedPreferences key-value store serialized as JSON strings with throttled saves. | lib/logic/common/json_prefs_file.dart, lib/logic/common/save_load_mixin.dart | `[{"at": "lib/logic/common/json_prefs_file.dart:10", "has": "SharedPreferences.getInstance()"}]` |  |  |  |  |  |  |
| iOS App Group Store | database |  | Wonderous | iPhone or iPad | Shared iOS App Group UserDefaults suite (group.com.gskinner.flutter.wonders.widget) bridging Flutter collectible progress to the native WidgetKit extension. | lib/logic/native_widget_service.dart, ios/Runner/Runner.entitlements, ios/WonderousWidgetExtension.entitlements, ios/WonderousWidget/WonderousWidget.swift | `[{"at": "lib/logic/native_widget_service.dart:6", "has": "group.com.gskinner.flutter.wonders.widget"}, {"at": "ios/WonderousWidget/WonderousWidget.swift:45", "has": "group.com.gskinner.flutter.wonders.widget"}]` |  |  |  |  |  |  |
| Developer content tools | altro |  | Wonderous |  | Offline Dart helper screens, standalone HTML Met API generators, Unsplash download client, and Python wrapper scripts for generating icons, splash assets, and static content mirrors. | lib/_tools, lib/logic/unsplash_service.dart, tools, py | `[{"at": "tools/README.md:1", "has": "helper tools that are not compiled"}, {"at": "py/icon-builder.py:3", "has": "icons_launcher:create"}]` |  |  |  |  |  |  |
| Web deployment workflows | altro |  | Wonderous | Github Actions | Manual-dispatch GitHub Actions workflows that build Flutter Web (WASM or CanvasKit) and deploy via SFTP to staging.wonderous.app and wonderous.app. | .github/workflows | `[{"at": ".github/workflows/build_web.yml:1", "has": "Build Flutter Web"}, {"at": ".github/workflows/build_and_deploy_web_production.yml:1", "has": "Build and Deploy to Production"}]` |  |  |  |  |  |  |
| App Settings | entità |  | Device Preferences Store | Device Preferences Store | Persisted user preferences under settings.dat: onboarding completion flag, selected locale, last viewed wonder index, search panel state, and search message dismissal. | lib/logic/settings_logic.dart, store:shared_preferences/settings.dat | `[{"at": "lib/logic/settings_logic.dart:7", "has": "settings.dat"}]` |  |  |  |  |  |  |
| Collectible Progress | entità |  | Device Preferences Store | Device Preferences Store | Persisted map under collectibles.dat recording each of the 24 collectible artifacts as lost, discovered, or explored. | lib/logic/collectibles_logic.dart, lib/logic/data/collectible_data.dart, store:shared_preferences/collectibles.dat | `[{"at": "lib/logic/collectibles_logic.dart:11", "has": "collectibles.dat"}]` |  |  |  |  |  |  |
| Home Widget Snapshot | entità |  | iOS App Group Store | iOS App Group Store | Shared widget payload holding discoveredCount, lastDiscoveredTitle, lastDiscoveredSubTitle, and base64-encoded lastDiscoveredImageData. | lib/logic/native_widget_service.dart, store:ios_app_group/discoveredCount, store:ios_app_group/lastDiscoveredTitle, store:ios_app_group/lastDiscoveredSubTitle, store:ios_app_group/lastDiscoveredImageData | `[{"at": "lib/logic/collectibles_logic.dart:59", "has": "discoveredCount"}, {"at": "ios/WonderousWidget/WonderousWidget.swift:47", "has": "lastDiscoveredTitle"}]` |  |  |  |  |  |  |
| App Bootstrap and Router | funzionalità |  | Wonderous App |  | Registers GetIt singletons, initializes splash/window/refresh-rate/WASM settings, loads persisted state and catalogs, and dispatches GoRouter routes and deep links. | lib/main.dart, lib/router.dart, lib/logic/app_logic.dart, lib/ui/app_scaffold.dart, lib/logic/common/web_wasm_info.dart, lib/logic/common/web_wasm_info_stub.dart, lib/logic/common/web_wasm_info_web.dart, web/index.html | `[{"at": "lib/logic/app_logic.dart:37", "has": "Future<void> bootstrap()"}, {"at": "lib/router.dart:64", "has": "final appRouter = GoRouter("}]` |  |  |  |  |  |  |
| Settings Controller | funzionalità |  | Wonderous App |  | Reactive controller exposing persisted user settings and coordinating locale changes with catalog re-initialization. | lib/logic/settings_logic.dart | `[{"at": "lib/logic/settings_logic.dart:5", "has": "class SettingsLogic"}]` |  |  |  |  |  |  |
| Catalog and Localization Logic | funzionalità |  | Wonderous App |  | Provides bundled localized descriptions for eight wonders, timeline events, highlighted artifacts, per-wonder search catalogs, curated Unsplash collection IDs, and en/zh translations. | lib/logic/wonders_logic.dart, lib/logic/timeline_logic.dart, lib/logic/unsplash_logic.dart, lib/logic/locale_logic.dart, lib/logic/data/wonder_data.dart, lib/logic/data/wonder_type.dart, lib/logic/data/wonders_data, lib/logic/data/timeline_data.dart, lib/logic/data/highlight_data.dart, lib/logic/data/unsplash_photo_data.dart, lib/l10n | `[{"at": "lib/logic/wonders_logic.dart:24", "has": "void init()"}, {"at": "lib/logic/locale_logic.dart:14", "has": "Future<void> load()"}]` |  |  |  |  |  |  |
| Artifact Data Service | funzionalità |  | Wonderous App |  | Fetches and caches artifact JSON records in memory from either the self-hosted www.wonderous.info mirror or the Met Museum Collection API. | lib/logic/artifact_api_logic.dart, lib/logic/artifact_api_service.dart, lib/logic/common/http_client.dart, lib/logic/data/artifact_data.dart | `[{"at": "lib/logic/artifact_api_logic.dart:14", "has": "Future<ArtifactData?> getArtifactByID"}, {"at": "lib/logic/artifact_api_service.dart:8", "has": "getMetObjectByID"}]` |  |  |  |  |  |  |
| Collectibles and Widget Sync | funzionalità |  | Wonderous App |  | Manages collectible discovery, exploration, and reset states, persists them to SharedPreferences, and on iOS syncs counts, metadata, and thumbnail bytes to the App Group widget store. | lib/logic/collectibles_logic.dart, lib/logic/native_widget_service.dart | `[{"at": "lib/logic/collectibles_logic.dart:37", "has": "void setState(String id, int state)"}, {"at": "lib/logic/native_widget_service.dart:24", "has": "Future<bool?> markDirty()"}]` |  |  |  |  |  |  |
| Welcome | schermata |  | Wonderous App | Android phone or tablet, iPhone or iPad, Browser, Mac, Windows PC | Three-slide first-run onboarding experience introducing the app before entering Wonders Home. | lib/ui/screens/intro | `[{"at": "lib/ui/screens/intro/intro_screen.dart:14", "has": "class IntroScreen"}, {"at": "lib/router.dart:78", "has": "ScreenPaths.intro"}]` | GET /welcome |  |  |  |  |  |
| Wonders Home | schermata |  | Wonderous App | Android phone or tablet, iPhone or iPad, Browser, Mac, Windows PC | Horizontal parallax carousel showcasing the eight wonders with menu access and vertical swipe-up into Wonder Details. | lib/ui/screens/home | `[{"at": "lib/ui/screens/home/wonders_home_screen.dart:24", "has": "class HomeScreen"}, {"at": "lib/router.dart:80", "has": "ScreenPaths.home"}]` | GET /home |  |  |  |  |  |
| Home Menu | schermata |  | Wonderous App | Android phone or tablet, iPhone or iPad, Browser, Mac, Windows PC | Fullscreen modal menu providing direct wonder switching, English/Chinese locale toggle, Global Timeline and Collection navigation, and About dialog with external credit links. | lib/ui/screens/home_menu, lib/ui/common/controls/locale_switcher.dart, lib/ui/common/modals/fullscreen_web_view.dart | `[{"at": "lib/ui/screens/home_menu/home_menu.dart:16", "has": "class HomeMenu"}, {"at": "lib/ui/common/controls/locale_switcher.dart:3", "has": "class LocaleSwitcher"}]` |  |  |  |  |  |  |
| Wonder Details | schermata |  | Wonderous App | Android phone or tablet, iPhone or iPad, Browser, Mac, Windows PC | Four-tab shell screen hosting Editorial, Photo Gallery, Artifact Carousel, and Wonder Events for one wonder. | lib/ui/screens/wonder_details | `[{"at": "lib/ui/screens/wonder_details/wonders_details_screen.dart:10", "has": "class WonderDetailsScreen"}, {"at": "lib/router.dart:86", "has": "'wonder/:detailsType'"}]` | GET /home/wonder/:detailsType |  |  |  |  |  |
| Wonder Editorial | schermata |  | Wonder Details | Android phone or tablet, iPhone or iPad, Browser, Mac, Windows PC | Scrolling editorial article covering history, construction, and geography with hidden collectibles, YouTube preview thumbnail, and inline Google Maps thumbnail on mobile and web. | lib/ui/screens/editorial | `[{"at": "lib/ui/screens/editorial/editorial_screen.dart:43", "has": "class WonderEditorialScreen"}]` |  |  |  |  |  |  |
| Photo Gallery | schermata |  | Wonder Details | Android phone or tablet, iPhone or iPad, Browser, Mac, Windows PC | Interactive 5x5 photo grid displaying mirrored Unsplash photos from www.wonderous.info, one hidden collectible, and a fullscreen zoomable image viewer. | lib/ui/screens/photo_gallery, lib/ui/common/unsplash_photo.dart, lib/ui/common/modals/fullscreen_url_img_viewer.dart | `[{"at": "lib/ui/screens/photo_gallery/photo_gallery.dart:17", "has": "class PhotoGallery"}]` |  |  |  |  |  |  |
| Artifact Carousel | schermata |  | Wonder Details | Android phone or tablet, iPhone or iPad, Browser, Mac, Windows PC | Highlighted artifacts carousel for the active wonder linking to Artifact Details and Artifact Search. | lib/ui/screens/artifact/artifact_carousel | `[{"at": "lib/ui/screens/artifact/artifact_carousel/artifact_carousel_screen.dart:16", "has": "class ArtifactCarouselScreen"}]` |  |  |  |  |  |  |
| Wonder Events | schermata |  | Wonder Details | Android phone or tablet, iPhone or iPad, Browser, Mac, Windows PC | Per-wonder chronological events view with one hidden collectible and navigation to the Global Timeline. | lib/ui/screens/wonder_events | `[{"at": "lib/ui/screens/wonder_events/wonder_events.dart:23", "has": "class WonderEvents"}]` |  |  |  |  |  |  |
| Artifact Search | schermata |  | Wonderous App | Android phone or tablet, iPhone or iPad, Browser, Mac, Windows PC | Local keyword and era range search over bundled wonder artifact catalogs with staggered thumbnails from www.wonderous.info. | lib/ui/screens/artifact/artifact_search | `[{"at": "lib/ui/screens/artifact/artifact_search/artifact_search_screen.dart:17", "has": "class ArtifactSearchScreen"}, {"at": "lib/router.dart:107", "has": "'search/:searchType'"}]` | GET /home/wonder/:detailsType/search/:searchType |  |  |  |  |  |
| Artifact Details | schermata |  | Wonderous App | Android phone or tablet, iPhone or iPad, Browser, Mac, Windows PC | Displays full artifact metadata and zoomable image fetched from the self-hosted www.wonderous.info Met mirror. | lib/ui/screens/artifact/artifact_details | `[{"at": "lib/ui/screens/artifact/artifact_details/artifact_details_screen.dart:14", "has": "class ArtifactDetailsScreen"}, {"at": "lib/router.dart:48", "has": "'artifact/:artifactId'"}]` | GET /home/wonder/:detailsType/artifact/:artifactId, GET /home/wonder/:detailsType/search/:searchType/artifact/:artifactId, GET /home/collection/artifact/:artifactId, GET /home/wonder/:detailsType/collection/artifact/:artifactId |  |  |  |  |  |
| Global Timeline | schermata |  | Wonderous App | Android phone or tablet, iPhone or iPad, Browser, Mac, Windows PC | Zoomable global timeline from 3000 BCE to 2200 CE showing all eight wonders alongside world history events and a bottom scrubber. | lib/ui/screens/timeline | `[{"at": "lib/ui/screens/timeline/timeline_screen.dart:34", "has": "class TimelineScreen"}, {"at": "lib/router.dart:53", "has": "'timeline'"}]` | GET /home/timeline, GET /home/wonder/:detailsType/timeline |  |  |  |  |  |
| Collection | schermata |  | Wonderous App | Android phone or tablet, iPhone or iPad, Browser, Mac, Windows PC | Grid of all 24 collectible artifacts grouped by wonder showing lost, newly discovered, and explored states, with debug-only reset. | lib/ui/screens/collection | `[{"at": "lib/ui/screens/collection/collection_screen.dart:21", "has": "class CollectionScreen"}, {"at": "lib/router.dart:58", "has": "'collection'"}]` | GET /home/collection, GET /home/wonder/:detailsType/collection |  |  |  |  |  |
| Collectible Found | schermata |  | Wonderous App | Android phone or tablet, iPhone or iPad, Browser, Mac, Windows PC | Celebratory fullscreen dialog triggered on finding a hidden collectible, showing its preview image and linking to the Collection screen. | lib/ui/screens/collectible_found, lib/ui/common/collectible_item.dart, lib/ui/common/hidden_collectible.dart | `[{"at": "lib/ui/screens/collectible_found/collectible_found_screen.dart:16", "has": "class CollectibleFoundScreen"}, {"at": "lib/ui/common/collectible_item.dart:23", "has": "CollectibleFoundScreen("}]` |  |  |  |  |  |  |
| Fullscreen Video Viewer | schermata |  | Wonderous App | Android phone or tablet, iPhone or iPad, Browser | Fullscreen embedded YouTube video player (privacy-enhanced mode) active on mobile and web, showing a placeholder on desktop. | lib/ui/common/modals/fullscreen_video_viewer.dart | `[{"at": "lib/ui/common/modals/fullscreen_video_viewer.dart:8", "has": "class FullscreenVideoViewer"}, {"at": "lib/router.dart:101", "has": "'video/:videoId'"}]` | GET /home/wonder/:detailsType/video/:videoId |  |  |  |  |  |
| Fullscreen Maps Viewer | schermata |  | Wonderous App | Android phone or tablet, iPhone or iPad, Browser | Fullscreen hybrid Google Maps screen centered on the wonder coordinates with a custom advanced marker. | lib/ui/common/modals/fullscreen_maps_viewer.dart, lib/ui/common/google_maps_marker.dart | `[{"at": "lib/ui/common/modals/fullscreen_maps_viewer.dart:7", "has": "class FullscreenMapsViewer"}, {"at": "lib/router.dart:120", "has": "'maps/:mapsType'"}]` | GET /home/wonder/:detailsType/maps/:mapsType |  |  |  |  |  |
| Page Not Found | schermata |  | Wonderous App | Android phone or tablet, iPhone or iPad, Browser, Mac, Windows PC | Fallback error screen rendered by GoRouter for unmatched routes with a button returning to Wonders Home. | lib/ui/screens/page_not_found | `[{"at": "lib/ui/screens/page_not_found/page_not_found.dart:6", "has": "class PageNotFound"}, {"at": "lib/router.dart:67", "has": "PageNotFound("}]` |  |  |  |  |  |  |
| Wonderous Home Screen Widget | schermata |  | iOS Home Widget | iPhone or iPad | Small, medium, and large iOS WidgetKit views rendering collection completion percentage, latest artifact title/subtitle/image, and a tap deep link to the Collection screen. | ios/WonderousWidget/WonderousWidgetView.swift, ios/WonderousWidget/WonderWidgetViewComponents.swift, ios/WonderousWidget/WonderousWidget.swift, ios/WonderousWidget/WonderousWidgetBundle.swift | `[{"at": "ios/WonderousWidget/WonderousWidgetView.swift:6", "has": "struct WonderousWidgetView"}]` |  |  |  |  |  |  |
| User | attore | external |  |  | A person exploring the eight world wonders, galleries, timelines, maps, videos, and hidden artifacts. |  | `[{"at": "README.md:10", "has": "Wonderous will educate and entertain"}]` |  | lib/ui/screens/home/wonders_home_screen.dart:24, lib/ui/screens/intro/intro_screen.dart:14 |  |  |  |  |
| Maintainer | attore | external |  |  | A developer or maintainer triggering web build/deploy workflows or running offline content and asset helpers. |  | `[{"at": ".github/workflows/build_and_deploy_web_production.yml:4", "has": "workflow_dispatch"}]` |  | .github/workflows/build_and_deploy_web_production.yml:4, py/icon-builder.py:3 |  |  |  |  |
| Android phone or tablet | dispositivo | external |  |  | An Android mobile device running the compiled Flutter Android application. |  | `[{"at": "android/app/build.gradle.kts:23", "has": "com.gskinner.flutter.wonders"}]` |  | android/app/build.gradle.kts:23, android/app/src/main/AndroidManifest.xml:4 | android |  |  |  |
| iPhone or iPad | dispositivo | external |  |  | An iOS device running the Flutter app and its native WidgetKit home screen widget. |  | `[{"at": "ios/Podfile:2", "has": "platform :ios, '16.0'"}]` |  | ios/Podfile:2, ios/Runner/Info.plist:12, ios/WonderousWidget/WonderousWidget.swift:17 |  |  |  |  |
| Browser | dispositivo | external |  |  | A web browser running the Flutter Web WASM or CanvasKit bundle. |  | `[{"at": "web/index.html:130", "has": "_flutter.loader.load"}]` |  | web/index.html:5, web/manifest.json:2 |  |  |  |  |
| Mac | dispositivo | external |  |  | A macOS computer running the desktop Flutter application. |  | `[{"at": "macos/Podfile:1", "has": "platform :osx, '10.14'"}]` |  | macos/Podfile:1, macos/Runner/MainFlutterWindow.swift:4 |  |  |  |  |
| Windows PC | dispositivo | external |  |  | A Windows computer running the Win32 C++ Flutter host application. |  | `[{"at": "windows/CMakeLists.txt:7", "has": "flutter_wonders_app"}]` |  | windows/CMakeLists.txt:7, windows/runner/main.cpp:30 |  |  |  |  |
| www.wonderous.info | servizio o API | external |  |  | gskinner's self-hosted static content server delivering mirrored Met Museum JSON and images, resized Unsplash gallery images, and YouTube preview thumbnails. |  | `[{"at": "lib/logic/artifact_api_service.dart:6", "has": "https://www.wonderous.info/met"}, {"at": "lib/logic/data/unsplash_photo_data.dart:25", "has": "https://www.wonderous.info/unsplash/"}]` |  | lib/logic/artifact_api_service.dart:6, lib/logic/data/artifact_data.dart:17, lib/logic/data/unsplash_photo_data.dart:25, lib/ui/screens/editorial/widgets/_scrolling_content.dart:174 |  | provider | self-hosted static mirror for artifact JSON, artifact photos, Unsplash photos, and YouTube thumbnails | HTTPS GET requests |
| The Metropolitan Museum of Art Collection API | servizio o API | external |  |  | Public Met Museum Open Access Collection REST API queried on iOS when refreshing the Home Widget snapshot and used by offline catalog-authoring helpers. |  | `[{"at": "lib/logic/artifact_api_service.dart:5", "has": "https://collectionapi.metmuseum.org/public/collection/v1"}]` |  | lib/logic/artifact_api_service.dart:5, lib/_tools/artifact_download_helper.dart:106, lib/_tools/artifact_search_helper.dart:416, tools/CollectibleData_helper.html:98 |  | piattaforma di integrazione | authoritative source of cultural artifact metadata | HTTPS REST GET requests |
| Google Maps | servizio o API | external |  |  | Google Maps platform rendering inline editorial location previews and fullscreen hybrid wonder maps on Android, iOS, and web. |  | `[{"at": "lib/ui/common/modals/fullscreen_maps_viewer.dart:20", "has": "GoogleMap("}, {"at": "android/app/src/main/AndroidManifest.xml:10", "has": "com.google.android.geo.API_KEY"}]` |  | lib/ui/common/modals/fullscreen_maps_viewer.dart:20, lib/ui/screens/editorial/widgets/_scrolling_content.dart:286, android/app/src/main/AndroidManifest.xml:10, ios/Runner/AppDelegate.swift:11, web/index.html:23 | gcp.maps | provider | interactive satellite and hybrid map tiles for wonder locations | Maps SDK on Android and iOS and Maps JavaScript API on web |
| Youtube | servizio o API | external |  |  | YouTube privacy-enhanced video player embedded inside Fullscreen Video Viewer on mobile and web. |  | `[{"at": "lib/ui/common/modals/fullscreen_video_viewer.dart:37", "has": "youtube-nocookie.com"}]` |  | lib/ui/common/modals/fullscreen_video_viewer.dart:25, lib/ui/common/modals/fullscreen_video_viewer.dart:37 | youtube | provider | embedded video streaming for wonder documentaries | privacy-enhanced iframe player via youtube-nocookie.com |
| Unsplash | servizio o API | external |  |  | Unsplash API used offline by UnsplashDownloadService to download resized wonder photo collections for hosting on www.wonderous.info. |  | `[{"at": "lib/logic/unsplash_service.dart:9", "has": "UnsplashClient("}]` |  | lib/logic/unsplash_service.dart:9, lib/_tools/unsplash_download_service.dart:17 | unsplash | piattaforma di integrazione | upstream photography collections downloaded offline by developer tools and linked in credits | REST API via unsplash_client in offline helper tools |
| External documentation and credit sites | servizio o API | external |  |  | External websites linked from AboutDialogContent: flutter.dev, gskinner.com, flutter.gskinner.com, GitHub repository, Met Open Access policy, and Unsplash collections. |  | `[{"at": "lib/ui/screens/home_menu/about_dialog_content.dart:15", "has": "launchUrl(Uri.parse(url))"}, {"at": "lib/ui/common/modals/fullscreen_web_view.dart:11", "has": "loadRequest(Uri.parse(url))"}]` |  | lib/ui/screens/home_menu/about_dialog_content.dart:15, lib/ui/screens/home_menu/about_dialog_content.dart:67, lib/ui/common/modals/fullscreen_web_view.dart:11 |  | piattaforma di integrazione | external web pages linked from the About dialog | in-app WebView on mobile and system browser launch on web and desktop |
| Github Actions | servizio o API | external |  |  | GitHub Actions runners executing Flutter Web compilation and SFTP uploads. |  | `[{"at": ".github/workflows/build_web.yml:21", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/build_web.yml:21, .github/workflows/build_and_deploy_web_staging.yml:23, .github/workflows/build_and_deploy_web_production.yml:15 | github.actions | provider | runner of web build and SFTP deployment workflows | workflow_dispatch and reusable workflow calls |
| SFTP web host | servizio o API | external |  |  | Remote SFTP server serving staging.wonderous.app/web and wonderous.app/web. |  | `[{"at": ".github/workflows/build_and_deploy_web_production.yml:28", "has": "wlixcc/SFTP-Deploy-Action@v1.2.4"}]` |  | .github/workflows/build_and_deploy_web_staging.yml:36, .github/workflows/build_and_deploy_web_production.yml:28 |  | provider | staging and production static hosting for Flutter Web | SFTP upload via wlixcc/SFTP-Deploy-Action with repository secrets |
| pub.dev | servizio o API | external |  |  | Official Dart package repository supplying dependencies during CI builds and local setup. |  | `[{"at": ".github/workflows/build_web.yml:34", "has": "flutter pub get"}]` |  | .github/workflows/build_web.yml:34, pubspec.lock:1 |  | provider | Dart and Flutter package registry | HTTPS package resolution via flutter pub get |

## 4. Flows

### App startup and initial routing

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | User, App Bootstrap and Router, Settings Controller, App Settings, Catalog and Localization Logic, Collectibles and Widget Sync, Collectible Progress, Welcome, Wonders Home |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | App Bootstrap and Router | main() and AppLogic.bootstrap() |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Welcome | onboarding carousel shown on first run |
| shown value | Wonders Home | home showcase or initial deep-link route opened on subsequent runs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | App Bootstrap and Router | app launch or deep-link URL | attiva | lib/main.dart:16 | void main() async |
| 2 | App Bootstrap and Router | Settings Controller | request to load persisted settings | chiama | lib/logic/app_logic.dart:69 | await settingsLogic.load() |
| 3 | App Settings | Settings Controller | serialized settings JSON | legge | lib/logic/common/save_load_mixin.dart:10 | await _file.load() |
| 4 | App Bootstrap and Router | Catalog and Localization Logic | locale load and wonder/timeline initialization | chiama | lib/logic/app_logic.dart:72 | await localeLogic.load() |
| 5 | App Bootstrap and Router | Collectibles and Widget Sync | widget setup and collectible state load | chiama | lib/logic/app_logic.dart:81 | collectiblesLogic.init() |
| 6 | Collectible Progress | Collectibles and Widget Sync | serialized collectible states map | legge | lib/logic/app_logic.dart:82 | await collectiblesLogic.load() |
| 7 | App Bootstrap and Router | Welcome | initial route when onboarding is incomplete | chiama | lib/logic/app_logic.dart:98 | appRouter.go(ScreenPaths.intro) |
| 8 | App Bootstrap and Router | Wonders Home | initial route or preserved deep link when onboarding is complete | chiama | lib/logic/app_logic.dart:101 | appRouter.go(initialDeeplink ?? ScreenPaths.home) |

### Onboarding completion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Welcome, Settings Controller, App Settings, Wonders Home |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Welcome | next/complete button on the third intro slide |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | App Settings | hasCompletedOnboarding persisted as true |
| shown value | Wonders Home | main wonder carousel displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Welcome | navigation to final onboarding slide and completion tap | attiva | lib/ui/screens/intro/intro_screen.dart:110 | _handleIntroCompletePressed() |
| 2 | Welcome | Settings Controller | hasCompletedOnboarding set to true | chiama | lib/ui/screens/intro/intro_screen.dart:46 | settingsLogic.hasCompletedOnboarding.value = true |
| 3 | Settings Controller | App Settings | updated settings JSON | scrive | lib/logic/settings_logic.dart:9 | addListener(scheduleSave) |
| 4 | Welcome | Wonders Home | navigation to /home replacing /welcome in history | chiama | lib/ui/screens/intro/intro_screen.dart:48 | context.go(ScreenPaths.home) |

### Wonder browsing and editorial reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Wonders Home, Settings Controller, App Settings, Wonder Details, Wonder Editorial, Catalog and Localization Logic, www.wonderous.info, Google Maps |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Wonders Home | swipe/arrow navigation to open Wonder Details |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | App Settings | lastWonderIndex updated in settings.dat |
| shown value | Wonder Editorial | localized editorial view with video thumbnail and inline map |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Wonders Home | horizontal swipe or selector interaction | attiva | lib/ui/screens/home/wonders_home_screen.dart:73 | void _handlePageChanged |
| 2 | App Settings | Wonders Home | previously viewed wonder index | legge | lib/ui/screens/home/wonders_home_screen.dart:66 | settingsLogic.prevWonderIndex.value |
| 3 | Wonders Home | Settings Controller | selected wonder index | chiama | lib/ui/screens/home/wonders_home_screen.dart:80 | settingsLogic.prevWonderIndex.value = _wonderIndex |
| 4 | Settings Controller | App Settings | persisted lastWonderIndex | scrive | lib/logic/settings_logic.dart:41 | 'lastWonderIndex': prevWonderIndex.value |
| 5 | Wonders Home | Wonder Details | selected wonder type and tab index 0 | chiama | lib/ui/screens/home/wonders_home_screen.dart:132 | ScreenPaths.wonderDetails(currentWonder.type, tabIndex: 0) |
| 6 | Wonder Details | Wonder Editorial | selected WonderData | chiama | lib/ui/screens/wonder_details/wonders_details_screen.dart:80 | WonderEditorialScreen(wonder |
| 7 | Catalog and Localization Logic | Wonder Details | localized wonder article, quotes, coordinates, and video ID | legge | lib/ui/screens/wonder_details/wonders_details_screen.dart:67 | wondersLogic.getData(widget.type) |
| 8 | Wonder Editorial | www.wonderous.info | YouTube preview thumbnail request | chiama | lib/ui/screens/editorial/widgets/_scrolling_content.dart:174 | https://www.wonderous.info/youtube/$id.jpg |
| 9 | Wonder Editorial | Google Maps | wonder latitude and longitude for inline map preview (mobile and web) | chiama | lib/ui/screens/editorial/widgets/_scrolling_content.dart:286 | googleMap.GoogleMap( |
| 10 | Wonder Editorial | User | illustrated editorial narrative, quotes, video preview, and map preview | trasferisce | lib/ui/screens/editorial/widgets/_scrolling_content.dart:101 | buildText(data.historyInfo1, true) |

### Wonder photo gallery viewing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Wonder Details, Photo Gallery, Catalog and Localization Logic, www.wonderous.info |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Wonder Details | Photos tab and image tap |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Photo Gallery | mirrored Unsplash photography displayed in grid and fullscreen viewer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Wonder Details | tap on Photos tab | attiva | lib/ui/screens/wonder_details/wonders_details_screen.dart:52 | void _handleTabTapped(int index) |
| 2 | Wonder Details | Photo Gallery | wonder Unsplash collection ID and type | chiama | lib/ui/screens/wonder_details/wonders_details_screen.dart:81 | PhotoGallery(collectionId: wonder.unsplashCollectionId |
| 3 | Catalog and Localization Logic | Photo Gallery | curated list of 24 photo IDs | legge | lib/ui/screens/photo_gallery/photo_gallery.dart:56 | unsplashLogic.getCollectionPhotos(widget.collectionId) |
| 4 | Photo Gallery | www.wonderous.info | sized JPEG requests for grid and fullscreen zoom viewer | chiama | lib/ui/common/unsplash_photo.dart:23 | UnsplashPhotoData.getSelfHostedUrl(id, size) |
| 5 | Photo Gallery | User | 5x5 interactive photo grid and zoomable fullscreen gallery | trasferisce | lib/ui/screens/photo_gallery/photo_gallery.dart:157 | FullscreenUrlImgViewer(urls: urls, index: _index) |

### Artifact browsing and local search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Wonder Details, Artifact Carousel, Artifact Search, Catalog and Localization Logic, Settings Controller, App Settings, www.wonderous.info, Artifact Details |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Wonder Details | Artifacts tab |
| rotta | Artifact Search | GET /home/wonder/:detailsType/search/:searchType |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | App Settings | isSearchPanelOpen and hasDismissedSearchMessage persisted |
| shown value | Artifact Details | artifact detail route opened for tapped item |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Wonder Details | tap on Artifacts tab | attiva | lib/ui/screens/wonder_details/wonders_details_screen.dart:82 | ArtifactCarouselScreen(type: wonder.type |
| 2 | Wonder Details | Artifact Carousel | wonder type | chiama | lib/ui/screens/wonder_details/wonders_details_screen.dart:82 | ArtifactCarouselScreen(type: wonder.type |
| 3 | Catalog and Localization Logic | Artifact Carousel | curated highlighted artifacts list | legge | lib/ui/screens/artifact/artifact_carousel/artifact_carousel_screen.dart:33 | HighlightData.forWonder(widget.type) |
| 4 | Artifact Carousel | www.wonderous.info | highlight artifact image requests | chiama | lib/ui/screens/artifact/artifact_carousel/artifact_carousel_screen.dart:89 | _artifacts[value].imageUrl |
| 5 | Artifact Carousel | Artifact Search | navigation to /search/:searchType | chiama | lib/ui/screens/artifact/artifact_carousel/artifact_carousel_screen.dart:43 | context.go(ScreenPaths.search(widget.type)) |
| 6 | Catalog and Localization Logic | Artifact Search | bundled per-wonder SearchData catalog | legge | lib/ui/screens/artifact/artifact_search/artifact_search_screen.dart:76 | wonder.searchData |
| 7 | App Settings | Artifact Search | saved search panel open state and dismissed banner flag | legge | lib/ui/screens/artifact/artifact_search/artifact_search_screen.dart:32 | settingsLogic.isSearchPanelOpen.value |
| 8 | Artifact Search | Settings Controller | updated search panel toggle or banner dismissal | chiama | lib/ui/screens/artifact/artifact_search/artifact_search_screen.dart:71 | settingsLogic.isSearchPanelOpen.value = panelController.value |
| 9 | Settings Controller | App Settings | persisted search UI preferences | scrive | lib/logic/settings_logic.dart:40 | 'isSearchPanelOpen': isSearchPanelOpen.value |
| 10 | Artifact Search | www.wonderous.info | small artifact thumbnail requests | chiama | lib/ui/screens/artifact/artifact_search/widgets/_result_tile.dart:13 | NetworkImage(data.imageUrlSmall) |
| 11 | Artifact Carousel | Artifact Details | selected highlight artifact ID | chiama | lib/ui/screens/artifact/artifact_carousel/artifact_carousel_screen.dart:49 | ScreenPaths.artifact(data.artifactId) |
| 12 | Artifact Search | Artifact Details | selected search result artifact ID | chiama | lib/ui/screens/artifact/artifact_search/artifact_search_screen.dart:68 | ScreenPaths.artifact(o.id.toString()) |

### Artifact detail retrieval

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Artifact Details, Artifact Data Service, www.wonderous.info |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Artifact Details | artifact/:artifactId |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Artifact Details | cached artifact metadata and image displayed, or not-found error state |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Artifact Details | navigation to artifact detail route | attiva | lib/router.dart:48 | 'artifact/:artifactId' |
| 2 | Artifact Details | Artifact Data Service | artifact ID lookup with selfHosted=true | chiama | lib/ui/screens/artifact/artifact_details/artifact_details_screen.dart:23 | artifactLogic.getArtifactByID(widget.artifactId, selfHosted: true) |
| 3 | Artifact Data Service | www.wonderous.info | HTTPS GET /met/{id}.json | chiama | lib/logic/artifact_api_service.dart:14 | HttpClient.send('$_baseSelfHostedUrl/$id.json') |
| 4 | Artifact Details | www.wonderous.info | HTTPS GET /met/{id}.jpg for primary and fullscreen zoom images | chiama | lib/ui/screens/artifact/artifact_details/widgets/_artifact_image_btn.dart:33 | NetworkImage(data.selfHostedImageUrl) |
| 5 | Artifact Details | User | artifact title, date, culture, medium, dimensions, and fullscreen image | trasferisce | lib/ui/screens/artifact/artifact_details/artifact_details_screen.dart:46 | _InfoColumn(data: data) |

### Wonder video playback

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Wonder Editorial, Fullscreen Video Viewer, Youtube |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Wonder Editorial | YouTube thumbnail play button |
| rotta | Fullscreen Video Viewer | GET /home/wonder/:detailsType/video/:videoId |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Fullscreen Video Viewer | embedded YouTube video played on mobile/web (placeholder on desktop) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Wonder Editorial | tap on embedded video thumbnail | attiva | lib/ui/screens/editorial/widgets/_scrolling_content.dart:188 | onPressed: handlePressed |
| 2 | Wonder Editorial | Fullscreen Video Viewer | navigation to /video/:videoId | chiama | lib/ui/screens/editorial/widgets/_scrolling_content.dart:179 | context.go(ScreenPaths.video(id)) |
| 3 | Fullscreen Video Viewer | Youtube | privacy-enhanced video cue request for video ID (mobile and web) | chiama | lib/ui/common/modals/fullscreen_video_viewer.dart:37 | youtube-nocookie.com/v/${widget.id} |
| 4 | Fullscreen Video Viewer | User | fullscreen YouTube player with caption and keyboard playback controls | trasferisce | lib/ui/common/modals/fullscreen_video_viewer.dart:90 | YoutubePlayer( |

### Interactive wonder map exploration

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Wonder Editorial, Fullscreen Maps Viewer, Catalog and Localization Logic, Google Maps |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Wonder Editorial | inline Google Maps thumbnail |
| rotta | Fullscreen Maps Viewer | GET /home/wonder/:detailsType/maps/:mapsType |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Fullscreen Maps Viewer | fullscreen Google Maps hybrid view centered on the wonder |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Wonder Editorial | tap on inline map preview | attiva | lib/ui/screens/editorial/widgets/_scrolling_content.dart:263 | onPressed: handlePressed |
| 2 | Wonder Editorial | Fullscreen Maps Viewer | navigation to /maps/:mapsType | chiama | lib/ui/screens/editorial/widgets/_scrolling_content.dart:251 | context.go(ScreenPaths.maps(widget.data.type)) |
| 3 | Catalog and Localization Logic | Fullscreen Maps Viewer | wonder latitude and longitude | legge | lib/ui/common/modals/fullscreen_maps_viewer.dart:11 | wondersLogic.getData(type) |
| 4 | Fullscreen Maps Viewer | Google Maps | hybrid map camera position and advanced marker | chiama | lib/ui/common/modals/fullscreen_maps_viewer.dart:20 | GoogleMap( |
| 5 | Fullscreen Maps Viewer | User | interactive fullscreen hybrid satellite map | trasferisce | lib/ui/common/modals/fullscreen_maps_viewer.dart:22 | mapType: MapType.hybrid |

### Global timeline exploration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Home Menu, Wonder Events, Global Timeline, Catalog and Localization Logic |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Home Menu | Explore the Timeline button |
| controllo dell'interfaccia | Wonder Events | Global Timeline header button |
| rotta | Global Timeline | GET /home/timeline or /home/wonder/:detailsType/timeline |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Global Timeline | interactive historical timeline focused on the active wonder |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Home Menu | tap on Explore the Timeline | attiva | lib/ui/screens/home_menu/home_menu.dart:144 | _handleTimelinePressed(context) |
| 2 | Home Menu | Global Timeline | navigation to /home/timeline with active wonder | chiama | lib/ui/screens/home_menu/home_menu.dart:46 | ScreenPaths.timeline(widget.data.type) |
| 3 | User | Wonder Events | tap on open global timeline button | attiva | lib/ui/screens/wonder_events/wonder_events.dart:71 | onPressed: handleTimelineBtnPressed |
| 4 | Wonder Events | Global Timeline | navigation to /home/wonder/:detailsType/timeline | chiama | lib/ui/screens/wonder_events/wonder_events.dart:40 | ScreenPaths.timeline(widget.type) |
| 5 | Catalog and Localization Logic | Global Timeline | merged global history events and wonder construction dates | legge | lib/logic/timeline_logic.dart:9 | GlobalEventsData().globalEvents |
| 6 | Global Timeline | User | scrollable and pinch-zoomable era timeline with bottom scrubber | trasferisce | lib/ui/screens/timeline/timeline_screen.dart:68 | _ScrollingViewport( |

### Collectible discovery and iOS widget update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | User, Wonder Editorial, Photo Gallery, Wonder Events, Collectible Found, Collectibles and Widget Sync, Collectible Progress, Artifact Data Service, The Metropolitan Museum of Art Collection API, www.wonderous.info, Home Widget Snapshot, Wonderous Home Screen Widget |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Wonder Editorial | hidden collectible widget in editorial |
| controllo dell'interfaccia | Photo Gallery | hidden collectible tile in photo grid |
| controllo dell'interfaccia | Wonder Events | hidden collectible below wonder events |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Collectible Progress | collectible saved as discovered in collectibles.dat |
| state change | Home Widget Snapshot | iOS App Group UserDefaults updated with latest discovered artifact |
| state change | Wonderous Home Screen Widget | iOS WidgetKit timeline marked dirty for refresh |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Wonder Editorial | tap on hidden collectible in article | attiva | lib/ui/screens/editorial/widgets/_scrolling_content.dart:78 | HiddenCollectible( |
| 2 | User | Photo Gallery | tap on hidden collectible in photo grid | attiva | lib/ui/screens/photo_gallery/photo_gallery.dart:285 | HiddenCollectible( |
| 3 | User | Wonder Events | tap on hidden collectible below events list | attiva | lib/ui/screens/wonder_events/widgets/_events_list.dart:87 | HiddenCollectible(widget.data.type |
| 4 | Wonder Editorial | Collectible Found | selected hidden collectible | chiama | lib/ui/common/collectible_item.dart:24 | showFullscreenDialogRoute(context, screen |
| 5 | Photo Gallery | Collectible Found | selected hidden collectible | chiama | lib/ui/common/collectible_item.dart:24 | showFullscreenDialogRoute(context, screen |
| 6 | Wonder Events | Collectible Found | selected hidden collectible | chiama | lib/ui/common/collectible_item.dart:24 | showFullscreenDialogRoute(context, screen |
| 7 | Collectible Found | www.wonderous.info | prefetched artifact image request | chiama | lib/ui/common/collectible_item.dart:13 | NetworkImage(collectible.imageUrl) |
| 8 | Collectible Found | Collectibles and Widget Sync | collectible ID marked discovered | chiama | lib/ui/common/collectible_item.dart:29 | collectiblesLogic.setState(collectible.id, CollectibleState.discovered) |
| 9 | Collectibles and Widget Sync | Collectible Progress | updated statesById JSON saved to collectibles.dat | scrive | lib/logic/collectibles_logic.dart:49 | scheduleSave() |
| 10 | Collectibles and Widget Sync | Artifact Data Service | artifact ID lookup for iOS widget date subtitle (selfHosted=false) | chiama | lib/logic/collectibles_logic.dart:111 | artifactLogic.getArtifactByID(id) |
| 11 | Artifact Data Service | The Metropolitan Museum of Art Collection API | HTTPS GET /public/collection/v1/objects/{id} | chiama | lib/logic/artifact_api_service.dart:9 | HttpClient.send('$_baseMETUrl/objects/$id') |
| 12 | Collectibles and Widget Sync | www.wonderous.info | HTTPS GET small artifact thumbnail bytes for base64 encoding on iOS | chiama | lib/logic/collectibles_logic.dart:119 | http.readBytes(Uri.parse(imageUrl)) |
| 13 | Collectibles and Widget Sync | Home Widget Snapshot | discoveredCount, lastDiscoveredTitle, lastDiscoveredSubTitle, and base64 image | scrive | lib/logic/collectibles_logic.dart:123 | save<String>('lastDiscoveredImageData' |
| 14 | Collectibles and Widget Sync | Wonderous Home Screen Widget | WidgetKit reload trigger via home_widget | attiva | lib/logic/native_widget_service.dart:26 | HomeWidget.updateWidget(iOSName: _iosAppName) |

### Collection inspection and debug reset

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Home Menu, Collectible Found, Collection, Collectibles and Widget Sync, Collectible Progress, Home Widget Snapshot, www.wonderous.info, Artifact Details |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Home Menu | View your Collection button |
| controllo dell'interfaccia | Collectible Found | View Collection button |
| rotta | Collection | GET /home/collection or /home/wonder/:detailsType/collection |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Collectible Progress | opened item marked explored or all collectibles reset to lost in debug mode |
| state change | Home Widget Snapshot | iOS App Group snapshot cleared when reset |
| shown value | Artifact Details | artifact details opened for tapped collectible |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Home Menu | tap on View your Collection | attiva | lib/ui/screens/home_menu/home_menu.dart:149 | _handleCollectionPressed(context) |
| 2 | Home Menu | Collection | navigation to /home/collection | chiama | lib/ui/screens/home_menu/home_menu.dart:44 | ScreenPaths.collection('') |
| 3 | Collectible Found | Collection | navigation to /collection?id={collectibleId} | chiama | lib/ui/screens/collectible_found/collectible_found_screen.dart:249 | ScreenPaths.collection(collectible.id) |
| 4 | Collectible Progress | Collection | lost, discovered, and explored states for 24 collectibles | legge | lib/ui/screens/collection/collection_screen.dart:63 | watchX((CollectiblesLogic o) => o.statesById) |
| 5 | Collection | www.wonderous.info | small thumbnail requests for discovered collectibles | chiama | lib/ui/screens/collection/widgets/_collectible_image.dart:61 | NetworkImage(collectible.imageUrlSmall) |
| 6 | Collection | Artifact Details | selected collectible artifact ID | chiama | lib/ui/screens/collection/widgets/_collection_list_card.dart:18 | ScreenPaths.artifact(collectible.artifactId) |
| 7 | Collection | Collectibles and Widget Sync | mark opened collectible as explored, or reset all states in debug mode | chiama | lib/ui/screens/collection/widgets/_collection_list_card.dart:21 | collectiblesLogic.setState(collectible.id, CollectibleState.explored) |
| 8 | Collectibles and Widget Sync | Collectible Progress | updated explored status or reset map persisted to collectibles.dat | scrive | lib/logic/collectibles_logic.dart:97 | scheduleSave() |
| 9 | Collectibles and Widget Sync | Home Widget Snapshot | cleared widget snapshot on reset | scrive | lib/logic/collectibles_logic.dart:94 | _updateNativeHomeWidgetData() |

### iOS Home Widget rendering and deep-link

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | iPhone or iPad, Wonderous Home Screen Widget, Home Widget Snapshot, User, App Bootstrap and Router, Collection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Wonderous Home Screen Widget | WidgetKit getTimeline/getSnapshot refresh |
| controllo dell'interfaccia | Wonderous Home Screen Widget | widget tap launching wonderous:///home/collection |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Wonderous Home Screen Widget | rendered iOS home screen widget |
| shown value | Collection | Flutter Collection screen opened via deep link |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | iPhone or iPad | Wonderous Home Screen Widget | WidgetKit timeline snapshot request | attiva | ios/WonderousWidget/WonderousWidget.swift:43 | func getSnapshot( |
| 2 | Home Widget Snapshot | Wonderous Home Screen Widget | discoveredCount, lastDiscoveredTitle, lastDiscoveredSubTitle, and base64 image | legge | ios/WonderousWidget/WonderousWidget.swift:46 | userDefaults?.integer(forKey: "discoveredCount") |
| 3 | Wonderous Home Screen Widget | User | progress percentage gauge and latest discovered artifact card | trasferisce | ios/WonderousWidget/WonderousWidgetView.swift:51 | ProgressView(value: progressPct) |
| 4 | User | Wonderous Home Screen Widget | tap on home screen widget | attiva | ios/WonderousWidget/WonderousWidgetView.swift:72 | wonderous:///home/collection |
| 5 | Wonderous Home Screen Widget | App Bootstrap and Router | deep-link URL wonderous:///home/collection | chiama | ios/WonderousWidget/WonderousWidgetView.swift:72 | .widgetURL(URL(string: "wonderous:///home/collection")) |
| 6 | App Bootstrap and Router | Collection | routed /home/collection destination | chiama | lib/router.dart:84 | _collectionRoute |

### Language switching and About links

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Wonders Home, Home Menu, Settings Controller, App Settings, Catalog and Localization Logic, External documentation and credit sites |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Home Menu | LocaleSwitcher button and About dialog links |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | App Settings | currentLocale saved in settings.dat |
| shown value | External documentation and credit sites | external page opened in browser or in-app WebView |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Wonders Home | tap on top-left menu icon | attiva | lib/ui/screens/home/wonders_home_screen.dart:412 | onBack: _handleOpenMenuPressed |
| 2 | Wonders Home | Home Menu | fullscreen modal dialog for active wonder | chiama | lib/ui/screens/home/wonders_home_screen.dart:89 | HomeMenu(data: currentWonder) |
| 3 | Home Menu | Settings Controller | toggled locale (en or zh) | chiama | lib/ui/common/controls/locale_switcher.dart:11 | settingsLogic.changeLocale(newLocale) |
| 4 | Settings Controller | App Settings | persisted currentLocale language code | scrive | lib/logic/settings_logic.dart:18 | currentLocale.value = value.languageCode |
| 5 | Settings Controller | Catalog and Localization Logic | reload AppLocalizations strings, wonders, and timeline | chiama | lib/logic/settings_logic.dart:19 | await localeLogic.loadIfChanged(value) |
| 6 | Home Menu | External documentation and credit sites | external credit URL opened via url_launcher (web/desktop) or FullscreenWebView (mobile) | chiama | lib/ui/screens/home_menu/about_dialog_content.dart:15 | launchUrl(Uri.parse(url)) |

### Web build and SFTP deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Web deployment workflows, pub.dev, SFTP web host |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Web deployment workflows | manual workflow_dispatch on build_web.yml, staging, or production workflows |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | SFTP web host | staging.wonderous.app/web or wonderous.app/web updated with built Flutter Web assets |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | manual workflow_dispatch trigger with optional wasm flag | attiva | .github/workflows/build_and_deploy_web_staging.yml:4 | workflow_dispatch |
| 2 | Github Actions | Web deployment workflows | reusable build_web.yml and deploy jobs on ubuntu-latest | chiama | .github/workflows/build_and_deploy_web_production.yml:11 | uses: ./.github/workflows/build_web.yml |
| 3 | Web deployment workflows | pub.dev | Flutter package dependency download (flutter pub get) | chiama | .github/workflows/build_web.yml:34 | flutter pub get |
| 4 | Web deployment workflows | SFTP web host | compiled build/web bundle with rewritten /web/ base href uploaded over SFTP | scrive | .github/workflows/build_and_deploy_web_production.yml:28 | wlixcc/SFTP-Deploy-Action@v1.2.4 |

### Offline content catalog and asset generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Developer content tools, The Metropolitan Museum of Art Collection API, Unsplash |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer content tools | manual execution of lib/_tools helpers, tools/*.html, or py/*.py |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Developer content tools | generated Dart data snippets, resized offline images, or regenerated icons/splash assets |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Developer content tools | manual invocation of HTML helpers, Dart download helpers, or Python asset builders | attiva | tools/CollectibleData_helper.html:11 | builds the CollectibleData list |
| 2 | Developer content tools | The Metropolitan Museum of Art Collection API | artifact search and object JSON queries to generate Dart catalogs and self-hosted mirror files | chiama | lib/_tools/artifact_download_helper.dart:106 | https://collectionapi.metmuseum.org/public/collection/v1/objects/$id |
| 3 | Developer content tools | Unsplash | collection photo ID and raw image downloads via UnsplashService | chiama | lib/_tools/unsplash_download_service.dart:39 | _unsplash.loadCollectionPhotos(data.unsplashCollectionId) |

### Unmatched route fallback

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale, tecnico |
| nodes | User, App Bootstrap and Router, Page Not Found, Wonders Home |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | App Bootstrap and Router | any URI unmatched by GoRouter routes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Page Not Found | error screen showing the invalid path on desktop |
| shown value | Wonders Home | home screen restored after tapping Back |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | App Bootstrap and Router | navigation to an unknown URL or deep link | attiva | lib/router.dart:67 | errorPageBuilder |
| 2 | App Bootstrap and Router | Page Not Found | unmatched URI string | chiama | lib/router.dart:67 | PageNotFound(state.uri.toString()) |
| 3 | Page Not Found | User | not-found message and return-home button | trasferisce | lib/ui/screens/page_not_found/page_not_found.dart:29 | $strings.pageNotFoundMessage |
| 4 | User | Page Not Found | tap on Back button | attiva | lib/ui/screens/page_not_found/page_not_found.dart:39 | onPressed: handleHomePressed |
| 5 | Page Not Found | Wonders Home | navigation back to /home | chiama | lib/ui/screens/page_not_found/page_not_found.dart:13 | context.go(ScreenPaths.home) |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| pub-package | . | pubspec.yaml |
| gradle-project | android | android/build.gradle.kts |
| gradle-project | android/app | android/app/build.gradle.kts |
| xcode-project | ios | ios/Runner.xcodeproj/project.pbxproj |
| xcode-project | macos | macos/Runner.xcodeproj/project.pbxproj |
| cmake-project | windows | windows/CMakeLists.txt |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | aggregates | targets |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| wonders | . | pub | pubspec.yaml | pubspec.lock | dart, html, json, yaml | `[{"tool": "dart", "version": "^3.12.0", "declared_in": "pubspec.yaml"}, {"tool": "flutter", "version": "^3.44.0", "declared_in": "pubspec.yaml"}, {"tool": "flutter", "version": "3.47.1", "declared_in": ".github/workflows/build_web.yml"}]` | dart, pub, flutter, go_router, get_it, get_it_mixin, provider, google_maps_flutter, youtube_player_iframe, webview_flutter, url_launcher, shared_preferences, home_widget, http, flutter_animate, flutter_svg, flutter_staggered_grid_view, flutter_native_splash, flutter_displaymode, desktop_window, package_info_plus, path_provider, internet_connection_checker, intl, flutter_localizations, unsplash_client, drop_cap_text, icons_launcher, flutter_lints, dependency_validator, wasm, canvaskit | `{"command": "flutter run -d chrome --wasm", "declared_in": "README.md:38", "port": null}` |  |  |  |
|  | android | gradle | android/settings.gradle.kts |  | kotlin | `[{"tool": "gradle", "version": "8.14.4", "declared_in": "android/gradle/wrapper/gradle-wrapper.properties"}]` | gradle, kotlin-dsl, flutter |  |  | :app |  |
| :app | android/app | gradle | android/app/build.gradle.kts |  | kotlin, xml | `[{"tool": "gradle", "version": "8.14.4", "declared_in": "android/gradle/wrapper/gradle-wrapper.properties"}, {"tool": "java", "version": "17", "declared_in": "android/app/build.gradle.kts"}, {"tool": "android-ndk", "version": "28.2.13676358", "declared_in": "android/app/build.gradle.kts"}]` | android, gradle, kotlin, flutter, google-maps-android-sdk |  |  |  |  |
|  | ios | xcode | ios/Runner.xcodeproj/project.pbxproj | ios/Podfile.lock | swift, ruby, objective-c | `[{"tool": "ruby", "version": "2.7.5", "declared_in": "ios/.ruby-version"}, {"tool": "swift", "version": "5.0", "declared_in": "ios/Runner.xcodeproj/project.pbxproj"}, {"tool": "cocoapods", "version": "1.16.2", "declared_in": "ios/Podfile.lock"}]` | swift, swiftui, widgetkit, xcode, cocoapods, flutter, google-maps-ios-sdk |  |  |  | Runner, WonderousWidgetExtension, wondersUITests |
|  | macos | xcode | macos/Runner.xcodeproj/project.pbxproj | macos/Podfile.lock | swift, ruby | `[{"tool": "swift", "version": "5.0", "declared_in": "macos/Runner.xcodeproj/project.pbxproj"}, {"tool": "cocoapods", "version": "1.15.0", "declared_in": "macos/Podfile.lock"}]` | swift, xcode, cocoapods, flutter |  |  |  | Runner |
| flutter_wonders_app | windows | cmake | windows/CMakeLists.txt |  | cpp, cmake | `[{"tool": "cmake", "version": "3.14", "declared_in": "windows/CMakeLists.txt"}]` | cpp, cmake, win32, flutter |  |  |  |  |
|  | py | python |  |  | python |  | python, flutter |  |  |  |  |
|  | tools | html |  |  | html, javascript |  | html, javascript |  |  |  |  |

## 7. Edges between modules

| kind | from | to | at |
| --- | --- | --- | --- |
| gradle include | android | :app | android/settings.gradle.kts:25 |
| flutter source | :app | wonders | android/app/build.gradle.kts:52 |
| flutter plugin and asset host | ios | wonders | ios/Podfile:34 |
| App Group UserDefaults sync via home_widget | wonders | ios | lib/logic/native_widget_service.dart:13 |
| WidgetKit deep link to /home/collection | ios | wonders | ios/WonderousWidget/WonderousWidgetView.swift:72 |
| flutter plugin host | macos | wonders | macos/Podfile:33 |
| flutter Dart project embed | flutter_wonders_app | wonders | windows/runner/main.cpp:20 |
| asset generation wrapper scripts | py | wonders | py/icon-builder.py:3 |

## 8. External services and projects

| name | type | declared_in | url | used_by | registry | reached_at_runtime |
| --- | --- | --- | --- | --- | --- | --- |
| www.wonderous.info | servizio o API | lib/logic/artifact_api_service.dart:6, lib/logic/data/artifact_data.dart:17, lib/logic/data/unsplash_photo_data.dart:25, lib/ui/screens/editorial/widgets/_scrolling_content.dart:174 | https://www.wonderous.info | lib/logic/artifact_api_service.dart::ArtifactAPIService.getSelfHostedObjectByID, lib/ui/common/unsplash_photo.dart::UnsplashPhoto, lib/ui/screens/photo_gallery/photo_gallery.dart::_PhotoGalleryState._handleImageTapped, lib/ui/screens/editorial/widgets/_scrolling_content.dart::_YouTubeThumbnail, lib/ui/screens/artifact/artifact_carousel/artifact_carousel_screen.dart::ArtifactCarouselScreen, lib/ui/screens/artifact/artifact_carousel/widgets/_collapsing_carousel_item.dart::_DoubleBorderImage, lib/ui/screens/artifact/artifact_details/widgets/_artifact_image_btn.dart::_ArtifactImageBtn, lib/ui/screens/artifact/artifact_search/widgets/_result_tile.dart::_ResultTile, lib/ui/screens/collection/widgets/_collectible_image.dart::_CollectibleImage, lib/ui/common/collectible_item.dart::CollectibleItem, lib/logic/collectibles_logic.dart::CollectiblesLogic._updateNativeHomeWidgetData |  |  |
| The Metropolitan Museum of Art Collection API | servizio o API | lib/logic/artifact_api_service.dart:5, lib/_tools/artifact_download_helper.dart:106, lib/_tools/artifact_search_helper.dart:416, tools/CollectibleData_helper.html:98, tools/HighlightsData_helper.html:119 | https://collectionapi.metmuseum.org/public/collection/v1 | lib/logic/artifact_api_service.dart::ArtifactAPIService.getMetObjectByID, lib/logic/collectibles_logic.dart::CollectiblesLogic._updateNativeHomeWidgetData, lib/_tools/artifact_download_helper.dart::ArtifactDownloadHelper, lib/_tools/artifact_search_helper.dart::ArtifactSearchHelper, tools/CollectibleData_helper.html, tools/HighlightsData_helper.html |  |  |
|  | servizio o API | pubspec.yaml:35, android/app/src/main/AndroidManifest.xml:10, ios/Runner/AppDelegate.swift:11, web/index.html:23 | https://maps.googleapis.com/maps/api/js | lib/ui/common/modals/fullscreen_maps_viewer.dart::FullscreenMapsViewer, lib/ui/screens/editorial/widgets/_scrolling_content.dart::_MapsThumbnail | gcp.maps |  |
|  | servizio o API | pubspec.yaml:57, lib/ui/common/modals/fullscreen_video_viewer.dart:37 | https://www.youtube-nocookie.com | lib/ui/common/modals/fullscreen_video_viewer.dart::FullscreenVideoViewer | youtube |  |
|  | servizio o API | pubspec.yaml:54, lib/logic/unsplash_service.dart:9 |  | lib/logic/unsplash_service.dart::UnsplashService, lib/_tools/unsplash_download_service.dart::UnsplashDownloadService | unsplash | no |
| External documentation and credit sites | servizio o API | lib/ui/screens/home_menu/about_dialog_content.dart:67 |  | lib/ui/screens/home_menu/about_dialog_content.dart::AboutDialogContent, lib/ui/common/modals/fullscreen_web_view.dart::FullscreenWebView |  |  |
|  | servizio o API | .github/workflows/build_web.yml:1, .github/workflows/build_and_deploy_web_staging.yml:1, .github/workflows/build_and_deploy_web_production.yml:1 |  |  | github.actions |  |
| SFTP web host | servizio o API | .github/workflows/build_and_deploy_web_staging.yml:36, .github/workflows/build_and_deploy_web_production.yml:28 |  |  |  |  |
| pub.dev | servizio o API | .github/workflows/build_web.yml:34, pubspec.lock:1 | https://pub.dev |  |  |  |

## 9. Entry points

### main

| module | what | symbol | at |
| --- | --- | --- | --- |
| wonders |  | lib/main.dart::main | lib/main.dart:16 |
| wonders | Flutter Web WASM/CanvasKit bootstrap loader |  | web/index.html:130 |
| :app |  | android/app/src/main/kotlin/com/gskinner/flutter/wonders/MainActivity.kt::MainActivity | android/app/src/main/kotlin/com/gskinner/flutter/wonders/MainActivity.kt:5 |
| ios |  | ios/Runner/AppDelegate.swift::AppDelegate | ios/Runner/AppDelegate.swift:6 |
| ios |  | ios/WonderousWidget/WonderousWidgetBundle.swift::WonderousWidgetBundle | ios/WonderousWidget/WonderousWidgetBundle.swift:8 |
| macos |  | macos/Runner/AppDelegate.swift::AppDelegate | macos/Runner/AppDelegate.swift:5 |
| flutter_wonders_app |  | windows/runner/main.cpp::wWinMain | windows/runner/main.cpp:8 |
| py | build_runner wrapper script |  | py/builder.py:3 |
| py | icons_launcher wrapper script |  | py/icon-builder.py:3 |
| py | flutter_native_splash wrapper script |  | py/splash-builder.py:3 |

### route

| kind | module | method | path | literal | handler | at |
| --- | --- | --- | --- | --- | --- | --- |
| client GoRoute (splash placeholder) | wonders | GET | / | ScreenPaths.splash | lib/router.dart::appRouter | lib/router.dart:75 |
| client GoRoute | wonders | GET | /welcome | ScreenPaths.intro | lib/ui/screens/intro/intro_screen.dart::IntroScreen | lib/router.dart:78 |
| client GoRoute | wonders | GET | /home | ScreenPaths.home | lib/ui/screens/home/wonders_home_screen.dart::HomeScreen | lib/router.dart:80 |
| client GoRoute | wonders | GET | /home/timeline | _timelineRoute | lib/ui/screens/timeline/timeline_screen.dart::TimelineScreen | lib/router.dart:83 |
| client GoRoute | wonders | GET | /home/collection | _collectionRoute | lib/ui/screens/collection/collection_screen.dart::CollectionScreen | lib/router.dart:84 |
| client GoRoute (nested under _collectionRoute at lib/router.dart:60) | wonders | GET | /home/collection/artifact/:artifactId | artifact/:artifactId | lib/ui/screens/artifact/artifact_details/artifact_details_screen.dart::ArtifactDetailsScreen | lib/router.dart:48 |
| client GoRoute | wonders | GET | /home/wonder/:detailsType | wonder/:detailsType | lib/ui/screens/wonder_details/wonders_details_screen.dart::WonderDetailsScreen | lib/router.dart:86 |
| client GoRoute | wonders | GET | /home/wonder/:detailsType/timeline | _timelineRoute | lib/ui/screens/timeline/timeline_screen.dart::TimelineScreen | lib/router.dart:97 |
| client GoRoute | wonders | GET | /home/wonder/:detailsType/collection | _collectionRoute | lib/ui/screens/collection/collection_screen.dart::CollectionScreen | lib/router.dart:98 |
| client GoRoute (nested under _collectionRoute at lib/router.dart:60) | wonders | GET | /home/wonder/:detailsType/collection/artifact/:artifactId | artifact/:artifactId | lib/ui/screens/artifact/artifact_details/artifact_details_screen.dart::ArtifactDetailsScreen | lib/router.dart:48 |
| client GoRoute | wonders | GET | /home/wonder/:detailsType/artifact/:artifactId | _artifactRoute | lib/ui/screens/artifact/artifact_details/artifact_details_screen.dart::ArtifactDetailsScreen | lib/router.dart:99 |
| client GoRoute | wonders | GET | /home/wonder/:detailsType/video/:videoId | video/:videoId | lib/ui/common/modals/fullscreen_video_viewer.dart::FullscreenVideoViewer | lib/router.dart:101 |
| client GoRoute | wonders | GET | /home/wonder/:detailsType/search/:searchType | search/:searchType | lib/ui/screens/artifact/artifact_search/artifact_search_screen.dart::ArtifactSearchScreen | lib/router.dart:107 |
| client GoRoute | wonders | GET | /home/wonder/:detailsType/search/:searchType/artifact/:artifactId | _artifactRoute | lib/ui/screens/artifact/artifact_details/artifact_details_screen.dart::ArtifactDetailsScreen | lib/router.dart:114 |
| client GoRoute | wonders | GET | /home/wonder/:detailsType/maps/:mapsType | maps/:mapsType | lib/ui/common/modals/fullscreen_maps_viewer.dart::FullscreenMapsViewer | lib/router.dart:120 |

### page

| kind | module | symbol | at | route |
| --- | --- | --- | --- | --- |
|  | wonders | lib/ui/screens/intro/intro_screen.dart::IntroScreen | lib/ui/screens/intro/intro_screen.dart:14 | /welcome |
|  | wonders | lib/ui/screens/home/wonders_home_screen.dart::HomeScreen | lib/ui/screens/home/wonders_home_screen.dart:24 | /home |
| fullscreen dialog | wonders | lib/ui/screens/home_menu/home_menu.dart::HomeMenu | lib/ui/screens/home_menu/home_menu.dart:16 |  |
|  | wonders | lib/ui/screens/wonder_details/wonders_details_screen.dart::WonderDetailsScreen | lib/ui/screens/wonder_details/wonders_details_screen.dart:10 | /home/wonder/:detailsType |
| tab 0 | wonders | lib/ui/screens/editorial/editorial_screen.dart::WonderEditorialScreen | lib/ui/screens/editorial/editorial_screen.dart:43 | /home/wonder/:detailsType?t=0 |
| tab 1 | wonders | lib/ui/screens/photo_gallery/photo_gallery.dart::PhotoGallery | lib/ui/screens/photo_gallery/photo_gallery.dart:17 | /home/wonder/:detailsType?t=1 |
| tab 2 | wonders | lib/ui/screens/artifact/artifact_carousel/artifact_carousel_screen.dart::ArtifactCarouselScreen | lib/ui/screens/artifact/artifact_carousel/artifact_carousel_screen.dart:16 | /home/wonder/:detailsType?t=2 |
| tab 3 | wonders | lib/ui/screens/wonder_events/wonder_events.dart::WonderEvents | lib/ui/screens/wonder_events/wonder_events.dart:23 | /home/wonder/:detailsType?t=3 |
|  | wonders | lib/ui/screens/artifact/artifact_search/artifact_search_screen.dart::ArtifactSearchScreen | lib/ui/screens/artifact/artifact_search/artifact_search_screen.dart:17 | /home/wonder/:detailsType/search/:searchType |
|  | wonders | lib/ui/screens/artifact/artifact_details/artifact_details_screen.dart::ArtifactDetailsScreen | lib/ui/screens/artifact/artifact_details/artifact_details_screen.dart:14 | artifact/:artifactId |
|  | wonders | lib/ui/screens/timeline/timeline_screen.dart::TimelineScreen | lib/ui/screens/timeline/timeline_screen.dart:34 | /home/timeline |
|  | wonders | lib/ui/screens/collection/collection_screen.dart::CollectionScreen | lib/ui/screens/collection/collection_screen.dart:21 | /home/collection |
| fullscreen dialog | wonders | lib/ui/screens/collectible_found/collectible_found_screen.dart::CollectibleFoundScreen | lib/ui/screens/collectible_found/collectible_found_screen.dart:16 |  |
| fullscreen dialog | wonders | lib/ui/common/modals/fullscreen_url_img_viewer.dart::FullscreenUrlImgViewer | lib/ui/common/modals/fullscreen_url_img_viewer.dart:10 |  |
|  | wonders | lib/ui/common/modals/fullscreen_video_viewer.dart::FullscreenVideoViewer | lib/ui/common/modals/fullscreen_video_viewer.dart:8 | /home/wonder/:detailsType/video/:videoId |
|  | wonders | lib/ui/common/modals/fullscreen_maps_viewer.dart::FullscreenMapsViewer | lib/ui/common/modals/fullscreen_maps_viewer.dart:7 | /home/wonder/:detailsType/maps/:mapsType |
| mobile webview dialog | wonders | lib/ui/common/modals/fullscreen_web_view.dart::FullscreenWebView | lib/ui/common/modals/fullscreen_web_view.dart:4 |  |
| error page | wonders | lib/ui/screens/page_not_found/page_not_found.dart::PageNotFound | lib/ui/screens/page_not_found/page_not_found.dart:6 |  |
| iOS WidgetKit view | ios | ios/WonderousWidget/WonderousWidgetView.swift::WonderousWidgetView | ios/WonderousWidget/WonderousWidgetView.swift:6 |  |

### action

| module | label | in | at | does |
| --- | --- | --- | --- | --- |
| wonders | Complete onboarding | lib/ui/screens/intro/intro_screen.dart | lib/ui/screens/intro/intro_screen.dart:44 | sets hasCompletedOnboarding=true and navigates to /home |
| wonders | Open Home Menu | lib/ui/screens/home/wonders_home_screen.dart | lib/ui/screens/home/wonders_home_screen.dart:85 | opens fullscreen HomeMenu modal |
| wonders | Open Wonder Details | lib/ui/screens/home/wonders_home_screen.dart | lib/ui/screens/home/wonders_home_screen.dart:130 | navigates to /home/wonder/:detailsType?t=0 |
| wonders | Switch locale | lib/ui/common/controls/locale_switcher.dart | lib/ui/common/controls/locale_switcher.dart:9 | toggles en/zh locale and re-initializes wonders and timeline |
| wonders | Explore the Timeline (menu) | lib/ui/screens/home_menu/home_menu.dart | lib/ui/screens/home_menu/home_menu.dart:46 | navigates to /home/timeline?type= |
| wonders | View your Collection (menu) | lib/ui/screens/home_menu/home_menu.dart | lib/ui/screens/home_menu/home_menu.dart:44 | navigates to /home/collection |
| wonders | About Wonderous | lib/ui/screens/home_menu/home_menu.dart | lib/ui/screens/home_menu/home_menu.dart:27 | shows About dialog with external links |
| wonders | Switch Wonder Details tab | lib/ui/screens/wonder_details/wonders_details_screen.dart | lib/ui/screens/wonder_details/wonders_details_screen.dart:52 | updates /home/wonder/:detailsType?t=tabIndex |
| wonders | Play wonder video | lib/ui/screens/editorial/widgets/_scrolling_content.dart | lib/ui/screens/editorial/widgets/_scrolling_content.dart:179 | navigates to /video/:videoId |
| wonders | Open fullscreen map | lib/ui/screens/editorial/widgets/_scrolling_content.dart | lib/ui/screens/editorial/widgets/_scrolling_content.dart:251 | navigates to /maps/:mapsType |
| wonders | Open fullscreen photo | lib/ui/screens/photo_gallery/photo_gallery.dart | lib/ui/screens/photo_gallery/photo_gallery.dart:155 | opens FullscreenUrlImgViewer modal |
| wonders | Browse artifacts | lib/ui/screens/artifact/artifact_carousel/artifact_carousel_screen.dart | lib/ui/screens/artifact/artifact_carousel/artifact_carousel_screen.dart:43 | navigates to /search/:searchType |
| wonders | Open artifact from carousel | lib/ui/screens/artifact/artifact_carousel/artifact_carousel_screen.dart | lib/ui/screens/artifact/artifact_carousel/artifact_carousel_screen.dart:49 | navigates to /artifact/:artifactId |
| wonders | Filter artifacts by query and era | lib/ui/screens/artifact/artifact_search/artifact_search_screen.dart | lib/ui/screens/artifact/artifact_search/artifact_search_screen.dart:57 | filters bundled SearchData by keyword and year range |
| wonders | Open artifact from search | lib/ui/screens/artifact/artifact_search/artifact_search_screen.dart | lib/ui/screens/artifact/artifact_search/artifact_search_screen.dart:68 | navigates to /artifact/:artifactId |
| wonders | Discover hidden collectible | lib/ui/common/collectible_item.dart | lib/ui/common/collectible_item.dart:22 | opens CollectibleFoundScreen, saves discovered state, updates iOS widget |
| wonders | View Collection (celebration) | lib/ui/screens/collectible_found/collectible_found_screen.dart | lib/ui/screens/collectible_found/collectible_found_screen.dart:247 | navigates to /collection?id= |
| wonders | Inspect collected artifact | lib/ui/screens/collection/widgets/_collection_list_card.dart | lib/ui/screens/collection/widgets/_collection_list_card.dart:17 | navigates to /artifact/:artifactId and marks explored |
| wonders | Reset collection (debug only) | lib/ui/screens/collection/collection_screen.dart | lib/ui/screens/collection/collection_screen.dart:52 | resets all 24 collectibles to lost and clears iOS widget snapshot |
| wonders | Open Global Timeline (events) | lib/ui/screens/wonder_events/wonder_events.dart | lib/ui/screens/wonder_events/wonder_events.dart:40 | navigates to /timeline?type= |
| wonders | Return home from 404 | lib/ui/screens/page_not_found/page_not_found.dart | lib/ui/screens/page_not_found/page_not_found.dart:13 | navigates to /home |
| ios | Tap iOS Home Widget | ios/WonderousWidget/WonderousWidgetView.swift | ios/WonderousWidget/WonderousWidgetView.swift:72 | opens deep link wonderous:///home/collection |

### event

| module | what | symbol | at |
| --- | --- | --- | --- |
| wonders | GoRouter global redirect guard | lib/router.dart::_handleRedirect | lib/router.dart:167 |
| wonders | GoRouter error page builder | lib/router.dart::appRouter | lib/router.dart:67 |
| wonders | Web image precaching on dependency change | lib/main.dart::_WondersAppState.didChangeDependencies | lib/main.dart:47 |
| wonders | Throttled save trigger on settings ValueNotifiers | lib/logic/settings_logic.dart::SettingsLogic | lib/logic/settings_logic.dart:9 |
| wonders | Discovered/explored count and iOS widget counter sync | lib/logic/collectibles_logic.dart::CollectiblesLogic._updateCounts | lib/logic/collectibles_logic.dart:52 |
| ios | WidgetKit timeline refresh callback | ios/WonderousWidget/WonderousWidget.swift::WonderousTimelineProvider.getTimeline | ios/WonderousWidget/WonderousWidget.swift:61 |

### workflow

| module | what | at |
| --- | --- | --- |
| wonders | Reusable Flutter Web build (WASM or CanvasKit) | .github/workflows/build_web.yml:1 |
| wonders | Staging Flutter Web build and SFTP deploy | .github/workflows/build_and_deploy_web_staging.yml:1 |
| wonders | Production Flutter Web build and SFTP deploy | .github/workflows/build_and_deploy_web_production.yml:1 |

### test

None.

## 10. Routes and their callers

| kind | module | method | path | caller | handler |
| --- | --- | --- | --- | --- | --- |
| redirect while bootstrapping | wonders | GET | / | lib/router.dart:172 | lib/router.dart::appRouter |
|  | wonders | GET | /welcome | lib/logic/app_logic.dart:98 | lib/ui/screens/intro/intro_screen.dart::IntroScreen |
|  | wonders | GET | /home | lib/logic/app_logic.dart:101 | lib/ui/screens/home/wonders_home_screen.dart::HomeScreen |
| redirect after bootstrap | wonders | GET | /home | lib/router.dart:176 | lib/ui/screens/home/wonders_home_screen.dart::HomeScreen |
| redirect when onboarding complete | wonders | GET | /home | lib/router.dart:183 | lib/ui/screens/home/wonders_home_screen.dart::HomeScreen |
|  | wonders | GET | /home | lib/ui/screens/intro/intro_screen.dart:48 | lib/ui/screens/home/wonders_home_screen.dart::HomeScreen |
|  | wonders | GET | /home | lib/ui/screens/editorial/editorial_screen.dart:76 | lib/ui/screens/home/wonders_home_screen.dart::HomeScreen |
|  | wonders | GET | /home | lib/ui/screens/wonder_details/wonder_details_tab_menu.dart:165 | lib/ui/screens/home/wonders_home_screen.dart::HomeScreen |
|  | wonders | GET | /home | lib/ui/screens/page_not_found/page_not_found.dart:13 | lib/ui/screens/home/wonders_home_screen.dart::HomeScreen |
|  | wonders | GET | /home | lib/ui/common/controls/circle_buttons.dart:137 | lib/ui/screens/home/wonders_home_screen.dart::HomeScreen |
|  | wonders | GET | /home | lib/ui/common/controls/circle_buttons.dart:154 | lib/ui/screens/home/wonders_home_screen.dart::HomeScreen |
|  | wonders | GET | /home/wonder/:detailsType | lib/ui/screens/home/wonders_home_screen.dart:132 | lib/ui/screens/wonder_details/wonders_details_screen.dart::WonderDetailsScreen |
|  | wonders | GET | /home/wonder/:detailsType | lib/ui/screens/wonder_details/wonders_details_screen.dart:54 | lib/ui/screens/wonder_details/wonders_details_screen.dart::WonderDetailsScreen |
|  | wonders | GET | /home/timeline | lib/ui/screens/home_menu/home_menu.dart:46 | lib/ui/screens/timeline/timeline_screen.dart::TimelineScreen |
|  | wonders | GET | /home/wonder/:detailsType/timeline | lib/ui/screens/wonder_events/wonder_events.dart:40 | lib/ui/screens/timeline/timeline_screen.dart::TimelineScreen |
|  | wonders | GET | /home/wonder/:detailsType/timeline | lib/ui/screens/wonder_events/widgets/_timeline_btn.dart:10 | lib/ui/screens/timeline/timeline_screen.dart::TimelineScreen |
|  | wonders | GET | /home/collection | lib/ui/screens/home_menu/home_menu.dart:44 | lib/ui/screens/collection/collection_screen.dart::CollectionScreen |
| iOS WidgetKit deep link (wonderous:///home/collection) | ios | GET | /home/collection | ios/WonderousWidget/WonderousWidgetView.swift:72 | lib/ui/screens/collection/collection_screen.dart::CollectionScreen |
|  | wonders | GET | /home/wonder/:detailsType/collection | lib/ui/screens/collectible_found/collectible_found_screen.dart:249 | lib/ui/screens/collection/collection_screen.dart::CollectionScreen |
|  | wonders | GET | /home/wonder/:detailsType/video/:videoId | lib/ui/screens/editorial/widgets/_scrolling_content.dart:179 | lib/ui/common/modals/fullscreen_video_viewer.dart::FullscreenVideoViewer |
|  | wonders | GET | /home/wonder/:detailsType/maps/:mapsType | lib/ui/screens/editorial/widgets/_scrolling_content.dart:251 | lib/ui/common/modals/fullscreen_maps_viewer.dart::FullscreenMapsViewer |
|  | wonders | GET | /home/wonder/:detailsType/search/:searchType | lib/ui/screens/artifact/artifact_carousel/artifact_carousel_screen.dart:43 | lib/ui/screens/artifact/artifact_search/artifact_search_screen.dart::ArtifactSearchScreen |
|  | wonders | GET | /home/wonder/:detailsType/artifact/:artifactId | lib/ui/screens/artifact/artifact_carousel/artifact_carousel_screen.dart:49 | lib/ui/screens/artifact/artifact_details/artifact_details_screen.dart::ArtifactDetailsScreen |
|  | wonders | GET | /home/wonder/:detailsType/search/:searchType/artifact/:artifactId | lib/ui/screens/artifact/artifact_search/artifact_search_screen.dart:68 | lib/ui/screens/artifact/artifact_details/artifact_details_screen.dart::ArtifactDetailsScreen |
|  | wonders | GET | /home/collection/artifact/:artifactId | lib/ui/screens/collection/widgets/_collection_list_card.dart:18 | lib/ui/screens/artifact/artifact_details/artifact_details_screen.dart::ArtifactDetailsScreen |
|  | wonders | GET | /home/wonder/:detailsType/collection/artifact/:artifactId | lib/ui/screens/collection/widgets/_collection_list_card.dart:18 | lib/ui/screens/artifact/artifact_details/artifact_details_screen.dart::ArtifactDetailsScreen |

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
| GET | /met/{id}.json | www.wonderous.info | fetches mirrored Met artifact JSON metadata | lib/logic/artifact_api_service.dart:14 | lib/ui/screens/artifact/artifact_details/artifact_details_screen.dart:23 |
| GET | /met/{id}.jpg | www.wonderous.info | loads full-resolution artifact image | lib/ui/screens/artifact/artifact_details/widgets/_artifact_image_btn.dart:33 |  |
| GET | /met/{id}.jpg | www.wonderous.info | loads blurred background artifact image | lib/ui/screens/artifact/artifact_carousel/artifact_carousel_screen.dart:89 |  |
| GET | /met/{id}_600.jpg | www.wonderous.info | loads small carousel card artifact image | lib/ui/screens/artifact/artifact_carousel/widgets/_collapsing_carousel_item.dart:94 |  |
| GET | /met/{id}.jpg | www.wonderous.info | prefetches collectible artifact image before discovery modal | lib/ui/common/collectible_item.dart:13 |  |
| GET | /met/{id}_600.jpg | www.wonderous.info | loads small artifact thumbnail in search grid | lib/ui/screens/artifact/artifact_search/widgets/_result_tile.dart:13 |  |
| GET | /met/{id}_600.jpg | www.wonderous.info | loads small artifact thumbnail in Collection grid | lib/ui/screens/collection/widgets/_collectible_image.dart:61 |  |
| GET | /met/{id}_600.jpg | www.wonderous.info | downloads artifact thumbnail bytes on iOS to base64-encode for Home Widget | lib/logic/collectibles_logic.dart:119 |  |
| GET | /unsplash/{id}-{size}.jpg | www.wonderous.info | loads mirrored Unsplash photo in Photo Gallery grid | lib/ui/common/unsplash_photo.dart:23 |  |
| GET | /unsplash/{id}-{size}.jpg | www.wonderous.info | loads XL mirrored Unsplash photo in FullscreenUrlImgViewer | lib/ui/screens/photo_gallery/photo_gallery.dart:153 |  |
| GET | /youtube/{id}.jpg | www.wonderous.info | loads mirrored YouTube thumbnail in editorial view | lib/ui/screens/editorial/widgets/_scrolling_content.dart:191 |  |
| GET | /public/collection/v1/objects/{id} | The Metropolitan Museum of Art Collection API | fetches artifact object metadata on iOS widget update | lib/logic/artifact_api_service.dart:9 | lib/logic/collectibles_logic.dart:111 |
| GET | /public/collection/v1/objects/{id} | The Metropolitan Museum of Art Collection API | offline helper downloading Met JSON metadata | lib/_tools/artifact_download_helper.dart:106 |  |
| GET |  | The Metropolitan Museum of Art Collection API | offline helper downloading Met primaryImage bytes | lib/_tools/artifact_download_helper.dart:141 |  |
| GET | /public/collection/v1/search | The Metropolitan Museum of Art Collection API | offline helper querying Met artifact IDs | lib/_tools/artifact_search_helper.dart:108 |  |
| GET | /public/collection/v1/objects/{id} | The Metropolitan Museum of Art Collection API | offline helper hydrating Met search catalog records | lib/_tools/artifact_search_helper.dart:143 |  |
| GET | /public/collection/v1/objects/{id} | The Metropolitan Museum of Art Collection API | browser helper generating CollectibleData Dart code | tools/CollectibleData_helper.html:98 |  |
| GET | /public/collection/v1/objects/{id} | The Metropolitan Museum of Art Collection API | browser helper generating HighlightData Dart code | tools/HighlightsData_helper.html:119 |  |
|  |  | gcp.maps | renders fullscreen hybrid Google Map for selected wonder | lib/ui/common/modals/fullscreen_maps_viewer.dart:20 |  |
|  |  | gcp.maps | renders inline Google Map preview in editorial view (mobile and web) | lib/ui/screens/editorial/widgets/_scrolling_content.dart:286 |  |
| GET | /maps/api/js | gcp.maps | loads Google Maps JavaScript API on web | web/index.html:23 |  |
|  |  | gcp.maps | configures Google Maps iOS SDK API key at app launch | ios/Runner/AppDelegate.swift:11 |  |
| GET | /v/{videoId} | youtube | cues privacy-enhanced YouTube iframe player | lib/ui/common/modals/fullscreen_video_viewer.dart:37 |  |
|  |  | unsplash | offline helper fetching Unsplash collection photo IDs | lib/logic/unsplash_service.dart:19 | lib/_tools/unsplash_download_service.dart:39 |
|  |  | unsplash | offline helper fetching Unsplash raw photo metadata | lib/logic/unsplash_service.dart:26 | lib/_tools/unsplash_download_service.dart:17 |
| GET |  | unsplash | offline helper downloading resized Unsplash image bytes | lib/_tools/unsplash_download_service.dart:27 |  |
|  |  | External documentation and credit sites | opens external URLs via url_launcher on web and desktop | lib/ui/screens/home_menu/about_dialog_content.dart:15 |  |
|  |  | External documentation and credit sites | loads external About dialog URLs inside in-app WebView on mobile | lib/ui/common/modals/fullscreen_web_view.dart:11 | lib/ui/screens/home_menu/about_dialog_content.dart:17 |
|  |  | pub.dev | resolves Dart and Flutter dependencies in CI | .github/workflows/build_web.yml:34 |  |
|  |  | SFTP web host | deploys compiled Flutter Web bundle to staging.wonderous.app/web | .github/workflows/build_and_deploy_web_staging.yml:36 |  |
|  |  | SFTP web host | deploys compiled Flutter Web bundle to wonderous.app/web | .github/workflows/build_and_deploy_web_production.yml:28 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| shared_preferences/settings.dat | SharedPreferences JSON string | lib/logic/settings_logic.dart:7, lib/logic/common/json_prefs_file.dart:10 | entità | lib/logic/common/json_prefs_file.dart::JsonPrefsFile.save, lib/logic/settings_logic.dart::SettingsLogic.toJson, lib/logic/settings_logic.dart::SettingsLogic.changeLocale, lib/logic/locale_logic.dart::LocaleLogic.load, lib/ui/screens/intro/intro_screen.dart::_IntroScreenState._handleIntroCompletePressed, lib/ui/screens/home/wonders_home_screen.dart::_HomeScreenState._handlePageChanged, lib/ui/screens/artifact/artifact_search/artifact_search_screen.dart::_ArtifactSearchScreenState._handlePanelControllerChanged, lib/ui/screens/artifact/artifact_search/widgets/_results_grid.dart:65 | lib/logic/common/json_prefs_file.dart::JsonPrefsFile.load, lib/logic/settings_logic.dart::SettingsLogic.copyFromJson, lib/logic/app_logic.dart::AppLogic.bootstrap, lib/logic/locale_logic.dart::LocaleLogic.load, lib/router.dart::_handleRedirect, lib/ui/screens/home/wonders_home_screen.dart::_HomeScreenState.initState, lib/ui/screens/artifact/artifact_search/artifact_search_screen.dart::_ArtifactSearchScreenState, lib/ui/screens/artifact/artifact_search/widgets/_results_grid.dart:61 |
| shared_preferences/collectibles.dat | SharedPreferences JSON map of artifactId to CollectibleState | lib/logic/collectibles_logic.dart:11, lib/logic/common/json_prefs_file.dart:10 | entità | lib/logic/common/json_prefs_file.dart::JsonPrefsFile.save, lib/logic/collectibles_logic.dart::CollectiblesLogic.setState, lib/logic/collectibles_logic.dart::CollectiblesLogic.reset | lib/logic/common/json_prefs_file.dart::JsonPrefsFile.load, lib/logic/collectibles_logic.dart::CollectiblesLogic.copyFromJson, lib/logic/app_logic.dart::AppLogic.bootstrap, lib/ui/screens/collection/collection_screen.dart::_CollectionScreenState.build, lib/ui/screens/photo_gallery/photo_gallery.dart::_PhotoGalleryState._checkCollectibleIndex, lib/ui/common/collectible_item.dart::CollectibleItem.build |
| ios_app_group/group.com.gskinner.flutter.wonders.widget | iOS App Group UserDefaults suite (discoveredCount, lastDiscoveredTitle, lastDiscoveredSubTitle, lastDiscoveredImageData) | lib/logic/native_widget_service.dart:6, ios/Runner/Runner.entitlements:9, ios/WonderousWidgetExtension.entitlements:9, ios/WonderousWidget/WonderousWidget.swift:45 | entità | lib/logic/native_widget_service.dart::NativeWidgetService.save, lib/logic/collectibles_logic.dart::CollectiblesLogic._updateCounts, lib/logic/collectibles_logic.dart::CollectiblesLogic._updateNativeHomeWidgetData | ios/WonderousWidget/WonderousWidget.swift::WonderousTimelineProvider.getSnapshot |
| memory/artifact_cache | in-memory HashMap<String, ArtifactData?> cache | lib/logic/artifact_api_logic.dart:9 | entità | lib/logic/artifact_api_logic.dart::ArtifactAPILogic.getArtifactByID | lib/logic/artifact_api_logic.dart::ArtifactAPILogic.getArtifactByID |
| filesystem/dev_downloads | application documents output paths written/read by offline dev helpers (met_collectibles/, unsplash_images/, and *_search_data.dart) | lib/_tools/artifact_download_helper.dart:42, lib/_tools/artifact_search_helper.dart:247, lib/_tools/unsplash_download_service.dart:20 | filesystem | lib/_tools/artifact_download_helper.dart::ArtifactDownloadHelper, lib/_tools/artifact_search_helper.dart::ArtifactSearchHelper, lib/_tools/unsplash_download_service.dart::UnsplashDownloadService | lib/_tools/artifact_download_helper.dart::ArtifactDownloadHelper |

## 13. Configuration

| kind | declared_in | key | reads | value |
| --- | --- | --- | --- | --- |
| Dart compile-time environment flag | lib/logic/app_logic.dart:48 | dart.tool.dart2wasm | lib/logic/app_logic.dart:48 |  |
| web URL query parameter | web/index.html:105 | wasm | web/index.html:105, lib/logic/common/web_wasm_info_web.dart:5 |  |
| web URL query parameter (canvaskit, wimp, skwasm-st) | web/index.html:104 | mode | web/index.html:123 |  |
| Flutter web base href placeholder | web/index.html:19 | FLUTTER_BASE_HREF | web/index.html:19 |  |
| hardcoded Android Google Maps API key (value omitted) | android/app/src/main/AndroidManifest.xml:10 | com.google.android.geo.API_KEY |  |  |
| hardcoded iOS Google Maps API key (value omitted) | ios/Runner/AppDelegate.swift:11 | GMSServices.provideAPIKey |  |  |
| hardcoded web Google Maps API key query parameter (value omitted) | web/index.html:23 | Google Maps JS API key |  |  |
| hardcoded offline dev-tool Unsplash credential (value omitted) | lib/logic/unsplash_service.dart:5 | unsplashAccessKey | lib/logic/unsplash_service.dart:12 |  |
| hardcoded offline dev-tool Unsplash credential (value omitted) | lib/logic/unsplash_service.dart:6 | unsplashSecretKey | lib/logic/unsplash_service.dart:13 |  |
| Ruby ENV flag in Podfiles | ios/Podfile:5, macos/Podfile:4 | COCOAPODS_DISABLE_STATS |  | true |
| GitHub Actions workflow env | .github/workflows/build_and_deploy_web_staging.yml:13, .github/workflows/build_and_deploy_web_production.yml:7 | BASE_HREF | .github/workflows/build_and_deploy_web_staging.yml:33, .github/workflows/build_and_deploy_web_production.yml:25 | web |
| GitHub Actions workflow env | .github/workflows/build_and_deploy_web_staging.yml:14, .github/workflows/build_and_deploy_web_production.yml:8 | REMOTE_DIR | .github/workflows/build_and_deploy_web_staging.yml:42, .github/workflows/build_and_deploy_web_production.yml:34 |  |
| GitHub Actions repository secret | .github/workflows/build_and_deploy_web_staging.yml:38, .github/workflows/build_and_deploy_web_production.yml:30 | FTP_SERVER |  |  |
| GitHub Actions repository secret | .github/workflows/build_and_deploy_web_staging.yml:39, .github/workflows/build_and_deploy_web_production.yml:31 | FTP_USERNAME |  |  |
| GitHub Actions repository secret | .github/workflows/build_and_deploy_web_staging.yml:40, .github/workflows/build_and_deploy_web_production.yml:32 | FTP_PASSWORD |  |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | needs | in_daodan | targets | shell | also_in | note | before | from_docs | port | surface | launcher |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | wonders |  |  | . | flutter, pub, get | ci | dichiarato | .github/workflows/build_web.yml:34 | flutter pub get | Installs Dart and Flutter package dependencies and triggers Flutter localization code generation. | `{"files": [{"name": "pubspec.yaml", "at": "pubspec.yaml:1"}], "tools": [{"name": "Flutter 3.47.1", "at": ".github/workflows/build_web.yml:30"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| prepares | wonders |  |  | . | flutter, config, --enable-web | ci | dichiarato | .github/workflows/build_web.yml:37 | flutter config --enable-web | Enables the Flutter Web build target in the local Flutter SDK configuration. | `{"tools": [{"name": "Flutter 3.47.1", "at": ".github/workflows/build_web.yml:30"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| prepares | py |  | py/icon-builder.py | . | flutter, pub, get, &&, flutter, pub, run, icons_launcher:create | project | dichiarato | py/icon-builder.py:3 | flutter pub get && flutter pub run icons_launcher:create | Installs dependencies and regenerates web, Android, iOS, and macOS app launcher icons. | `{"files": [{"name": "pubspec.yaml", "at": "pubspec.yaml:64"}], "tools": [{"name": "Flutter ^3.44.0", "at": "pubspec.yaml:8"}]}` | not measured | wonders | yes |  |  |  |  |  |  |  |
| prepares | py |  | py/splash-builder.py | . | flutter, pub, run, flutter_native_splash:create | project | dichiarato | py/splash-builder.py:3 | flutter pub run flutter_native_splash:create | Regenerates native Android, iOS, and Web splash screen assets from flutter_native_splash.yaml. | `{"files": [{"name": "flutter_native_splash.yaml", "at": "flutter_native_splash.yaml:1"}], "commands": [{"name": "flutter pub get", "at": ".github/workflows/build_web.yml:34"}]}` | not measured | wonders |  | flutter_native_splash.yaml:5 |  |  |  |  |  |  |
| prepares | py |  | py/builder.py | . | flutter, pub, run, build_runner, build, --delete-conflicting-outputs | project | dichiarato | py/builder.py:3 | flutter pub run build_runner build --delete-conflicting-outputs | Legacy wrapper script invoking Dart build_runner code generation. | `{"commands": [{"name": "flutter pub get", "at": ".github/workflows/build_web.yml:34"}]}` | not measured | wonders |  |  | build_runner is no longer listed in pubspec.yaml, so this legacy script requires adding build_runner to run. |  |  |  |  |  |
| builds | wonders | Wonderous App |  | . | flutter, build, web, --wasm | ci | dichiarato | .github/workflows/build_web.yml:41 | flutter build web --wasm | Compiles the Flutter Web application with WebAssembly (SKWASM) enabled into build/web. | `{"tools": [{"name": "Flutter 3.47.1", "at": ".github/workflows/build_web.yml:30"}]}` | not measured |  |  |  |  | `[{"root": ".", "argv": ["flutter", "pub", "get"], "declared_in": ".github/workflows/build_web.yml:34"}, {"root": ".", "argv": ["flutter", "config", "--enable-web"], "declared_in": ".github/workflows/build_web.yml:37"}]` |  |  |  |  |
| builds | wonders | Wonderous App |  | . | flutter, build, web, --no-wasm-dry-run | ci | dichiarato | .github/workflows/build_web.yml:45 | flutter build web --no-wasm-dry-run | Compiles the Flutter Web application without WebAssembly (JavaScript/CanvasKit fallback) into build/web. | `{"tools": [{"name": "Flutter 3.47.1", "at": ".github/workflows/build_web.yml:30"}]}` | not measured |  |  |  |  | `[{"root": ".", "argv": ["flutter", "pub", "get"], "declared_in": ".github/workflows/build_web.yml:34"}, {"root": ".", "argv": ["flutter", "config", "--enable-web"], "declared_in": ".github/workflows/build_web.yml:37"}]` |  |  |  |  |
| starts | wonders | Wonderous App |  | . | flutter, run, -d, android | project | dichiarato | README.md:34 | flutter run -d android | Builds and launches Wonderous on an attached Android device or emulator. | `{"tools": [{"name": "Flutter ^3.44.0", "at": "pubspec.yaml:8"}, {"name": "Android SDK and emulator or device", "at": "android/app/build.gradle.kts:13"}]}` | not measured |  |  |  |  | `[{"root": ".", "argv": ["flutter", "pub", "get"], "declared_in": ".github/workflows/build_web.yml:34"}]` | yes |  | android |  |
| starts | wonders | Wonderous App |  | . | flutter, run, -d, ios | project | dichiarato | README.md:33 | flutter run -d ios | Builds and launches Wonderous and its embedded WonderousWidgetExtension on an iOS simulator or device. | `{"tools": [{"name": "Flutter ^3.44.0", "at": "pubspec.yaml:8"}, {"name": "Xcode and CocoaPods on macOS", "at": "ios/Podfile:2"}]}` | not measured |  |  |  |  | `[{"root": ".", "argv": ["flutter", "pub", "get"], "declared_in": ".github/workflows/build_web.yml:34"}]` | yes |  | ios |  |
| starts | wonders | Wonderous App |  | . | flutter, run, -d, chrome, --wasm | project | dichiarato | README.md:38 | flutter run -d chrome --wasm | Starts the Flutter Web development server with WASM enabled and opens Wonderous in Chrome. | `{"tools": [{"name": "Flutter ^3.44.0", "at": "pubspec.yaml:8"}, {"name": "Google Chrome", "at": "README.md:38"}]}` | not measured |  |  |  |  | `[{"root": ".", "argv": ["flutter", "pub", "get"], "declared_in": ".github/workflows/build_web.yml:34"}, {"root": ".", "argv": ["flutter", "config", "--enable-web"], "declared_in": ".github/workflows/build_web.yml:37"}]` | yes |  | web |  |
| debug | wonders | Wonderous App |  | . |  | project | dichiarato | .vscode/launch.json:8 | "name": "flutter-wonders-app" | Launches Wonderous in VS Code debug mode on the active Flutter target device. |  | not measured |  |  |  | No fixed target platform is configured in launch.json; VS Code runs against whichever Android, iOS, web, or desktop Flutter device is selected. |  |  |  |  | `{"tool": "vscode", "type": "dart", "request": "launch", "name": "flutter-wonders-app"}` |
| debug | wonders | Wonderous App |  | . |  | project | dichiarato | .vscode/launch.json:13 | "name": "flutter-wonders-app (profile mode)" | Launches Wonderous in VS Code profile mode for performance tracing. |  | not measured |  |  |  |  |  |  |  |  | `{"tool": "vscode", "type": "dart", "request": "launch", "name": "flutter-wonders-app (profile mode)", "flutterMode": "profile"}` |
| debug | wonders | Wonderous App |  | . |  | project | dichiarato | .vscode/launch.json:19 | "name": "flutter-wonders-app (release mode)" | Launches Wonderous in VS Code release mode. |  | not measured |  |  |  |  |  |  |  |  | `{"tool": "vscode", "type": "dart", "request": "launch", "name": "flutter-wonders-app (release mode)", "flutterMode": "release"}` |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | surface | before | needs | rests_on | in_daodan | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | wonders | Wonderous App | . | flutter, run, -d, macos | proposal | proposto | Builds and launches Wonderous as a native macOS desktop window. | The repository configures a macOS Flutter host target (macos/Runner.xcodeproj and macos/Podfile), so flutter run -d macos is the standard desktop start. |  | desktop | `[{"root": ".", "argv": ["flutter", "pub", "get"], "declared_in": ".github/workflows/build_web.yml:34"}]` | `{"tools": [{"name": "Flutter ^3.44.0", "at": "pubspec.yaml:8"}, {"name": "Xcode and CocoaPods on macOS", "at": "macos/Podfile:1"}]}` | pubspec.yaml:1, macos/Podfile:1, macos/Runner/MainFlutterWindow.swift:4 | not measured |  |
| starts | wonders | Wonderous App | . | flutter, run, -d, windows | proposal | proposto | Builds and launches Wonderous as a native Windows desktop window. | The repository includes a Win32 CMake Flutter runner target (windows/CMakeLists.txt), so flutter run -d windows is the standard Windows desktop start. |  | windows | `[{"root": ".", "argv": ["flutter", "pub", "get"], "declared_in": ".github/workflows/build_web.yml:34"}]` | `{"tools": [{"name": "Flutter ^3.44.0", "at": "pubspec.yaml:8"}, {"name": "CMake >= 3.14 and MSVC toolchain", "at": "windows/CMakeLists.txt:2"}]}` | pubspec.yaml:1, windows/CMakeLists.txt:7, windows/runner/main.cpp:8 | not measured |  |
| starts |  | Wonderous App | . | flutter, run, -d, chrome, --wasm | proposal | proposto | Starts the whole Wonderous client application on Chrome with WASM. | Wonderous is a standalone client application with no local backend server; running the Flutter Web target in Chrome exercises the entire cross-platform UI in a single process. |  | web | `[{"root": ".", "argv": ["flutter", "pub", "get"], "declared_in": ".github/workflows/build_web.yml:34"}, {"root": ".", "argv": ["flutter", "config", "--enable-web"], "declared_in": ".github/workflows/build_web.yml:37"}]` | `{"tools": [{"name": "Flutter ^3.44.0", "at": "pubspec.yaml:8"}, {"name": "Google Chrome", "at": "README.md:38"}]}` | README.md:38, lib/main.dart:16, web/index.html:130 | not measured | yes |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FTP_SERVER | SFTP host address for staging and production Flutter Web deployment. | yes |  | release | .github/workflows/build_and_deploy_web_staging.yml:38, .github/workflows/build_and_deploy_web_production.yml:30 | yes |  | `[{"where": "ci", "at": ".github/workflows/build_and_deploy_web_staging.yml:38", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build_and_deploy_web_production.yml:30", "how": "secret"}]` |
| FTP_USERNAME | SFTP login username for web deployment workflows. | yes |  | release | .github/workflows/build_and_deploy_web_staging.yml:39, .github/workflows/build_and_deploy_web_production.yml:31 | yes |  | `[{"where": "ci", "at": ".github/workflows/build_and_deploy_web_staging.yml:39", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build_and_deploy_web_production.yml:31", "how": "secret"}]` |
| FTP_PASSWORD | SFTP login password for web deployment workflows. | yes |  | release | .github/workflows/build_and_deploy_web_staging.yml:40, .github/workflows/build_and_deploy_web_production.yml:32 | yes |  | `[{"where": "ci", "at": ".github/workflows/build_and_deploy_web_staging.yml:40", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build_and_deploy_web_production.yml:32", "how": "secret"}]` |
| BASE_HREF | Subpath injected into build/web/index.html base href prior to SFTP deployment. | no |  | release | .github/workflows/build_and_deploy_web_staging.yml:33, .github/workflows/build_and_deploy_web_production.yml:25 | no | .github/workflows/build_and_deploy_web_staging.yml:13 | `[{"where": "ci", "at": ".github/workflows/build_and_deploy_web_staging.yml:13", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build_and_deploy_web_production.yml:7", "how": "literal"}]` |
| REMOTE_DIR | Remote SFTP target directory (staging.wonderous.app or wonderous.app). | no |  | release | .github/workflows/build_and_deploy_web_staging.yml:42, .github/workflows/build_and_deploy_web_production.yml:34 | no | .github/workflows/build_and_deploy_web_staging.yml:14 | `[{"where": "ci", "at": ".github/workflows/build_and_deploy_web_staging.yml:14", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build_and_deploy_web_production.yml:8", "how": "literal"}]` |
| COCOAPODS_DISABLE_STATS | Disables synchronous CocoaPods analytics during iOS and macOS builds. | no | ios, macos | prepares, builds | ios/Podfile:5, macos/Podfile:4 | no | ios/Podfile:5 | `[{"where": "script", "at": "ios/Podfile:5", "how": "literal"}, {"where": "script", "at": "macos/Podfile:4", "how": "literal"}]` |
| FLUTTER_BASE_HREF | Base href placeholder substituted by flutter build web (defaulting to / unless --base-href is passed). | no | wonders | builds | web/index.html:19 | no |  |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| .vscode editor configuration (.vscode/launch.json, .vscode/settings.json) | IDE launch and formatting settings, not runtime system components |
| android/app/.cxx committed NDK build cache (168 files) | Generated CMake/Ninja build artifacts accidentally tracked in git, not source code |
| Root documentation and lint metadata (README.md, LICENSE, release_notes.txt, analysis_options.yaml, .metadata, .gitignore) | Repository documentation and tooling configuration rather than runtime parts |
| iOS custom URL scheme registration for wonderous:///home/collection | ios/WonderousWidget/WonderousWidgetView.swift:72 links to wonderous:///home/collection and ios/Runner/Info.plist:5 sets FlutterDeepLinkingEnabled=true, but no CFBundleURLTypes scheme entry is declared in ios/Runner/Info.plist |
| Unused ScreenPaths.settings constant (lib/router.dart:20) and unregistered UnsplashService getter (lib/logic/unsplash_logic.dart:8) | Dead references: /settings has no GoRoute in appRouter, and UnsplashService is not registered in registerSingletons() in lib/main.dart |
| Unused aps-environment entitlement in ios/Runner/Runner.entitlements:5 | Push notification entitlement is present in the entitlements plist, but no push notification plugin or handler exists in the codebase |
| Desktop limitations for Maps and Video | Google Maps inline preview returns SizedBox.shrink() on desktop (lib/ui/screens/editorial/widgets/_scrolling_content.dart:252) and FullscreenVideoViewer renders Placeholder() on desktop (lib/ui/common/modals/fullscreen_video_viewer.dart:94) |

### Of the graph

| what | class |
| --- | --- |
| GoRouter client-side nested routes are composed dynamically via ScreenPaths._appendToCurrentPath (lib/router.dart:33) and shared route getters (_timelineRoute, _collectionRoute, _artifactRoute) | dynamic_url |
| ScreenPaths.settings (lib/router.dart:20) has no GoRoute registered in appRouter and no callers | no_caller_in_repository |
| UnsplashLogic.service (lib/logic/unsplash_logic.dart:8) looks up UnsplashService from GetIt, but registerSingletons() in lib/main.dart never registers UnsplashService; runtime photos use www.wonderous.info/unsplash/ | no_caller_in_repository |
| WonderousWidgetView.swift:72 sets widgetURL to wonderous:///home/collection, while ios/Runner/Info.plist enables FlutterDeepLinkingEnabled without declaring a CFBundleURLTypes scheme for wonderous | note |
| ios/WonderousWidget/WonderousWidget.swift:32 defines unused typo constant discoveredCountKey = 'dicoveredCount' while line 46 correctly reads 'discoveredCount' | note |
| No Dart unit or widget tests exist in the repository (no test/ folder, no flutter_test dependency), and ios/Runner.xcodeproj/project.pbxproj defines an empty wondersUITests target with no source files | no_tests |
| android/app/.cxx contains 168 committed generated CMake/Ninja build cache files that are excluded from source analysis | generated_files |
| Hardcoded Google Maps API keys (AndroidManifest.xml:11, AppDelegate.swift:11, web/index.html:23) and Unsplash dev-tool keys (lib/logic/unsplash_service.dart:5-6) were masked and their literal values were not read | secret_in_source |
| FullscreenMapsViewer, inline editorial GoogleMap, and FullscreenVideoViewer depend on external Google Maps / YouTube services and API keys at runtime; desktop skips inline maps and shows a video Placeholder | needs_live_service |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | Wonderous has no user accounts or authentication flow | All app screens, local preferences, and public content mirrors operate anonymously without sign-in. | no_login |
| wonders | No Dart unit or widget tests exist in wonders | The repository has no test/ directory and no flutter_test dev_dependency in pubspec.yaml. | no_tests |
| wonders | No automated UI or integration tests exist for Wonderous App or iOS Home Widget | Neither integration_test/ nor any browser/mobile UI test suite is present in the checkout. | no_ui_tests |
| android | No Gradle tests exist in android | android/ holds only the Flutter Android host build configuration. | no_tests |
| :app | No Android instrumented or JVM unit tests exist in :app | android/app/src/ contains only main, debug, and profile manifests and MainActivity.kt. | no_tests |
| ios | No runnable XCTest/XCUITest source files exist in ios | ios/Runner.xcodeproj/project.pbxproj defines a wondersUITests target, but no test source files are tracked in ios/. | no_tests |
| macos | No macOS native tests exist in macos | macos/ holds only the Flutter macOS host Runner. | no_tests |
| flutter_wonders_app | No Windows C++ tests exist in windows | windows/ holds only the Flutter Win32 host runner. | no_tests |
| py | No tests exist for helper scripts under py/ | py/ contains three one-line os.system wrapper scripts. | no_tests |
| tools | No tests exist for static HTML helpers under tools/ | tools/ contains standalone browser helper pages. | no_tests |
| android | Gradle root project android is not started directly | Built and launched through flutter run -d android from the wonders root. | not_started |
| :app | Android Gradle module :app is not started directly | Built and launched through flutter run -d android from the wonders root. | not_started |
| ios | Xcode project ios is not started directly via CLI | Built and launched through flutter run -d ios from the wonders root (which also embeds WonderousWidgetExtension). | not_started |
| macos | Xcode project macos is not started directly via CLI | Built and launched through flutter run -d macos from the wonders root. | not_started |
| flutter_wonders_app | Windows CMake runner is not started directly before Flutter build | Built and launched through flutter run -d windows from the wonders root. | not_started |
| py | Helper scripts under py/ are one-shot asset generators, not a service | Each script invokes a flutter pub run build/generator command and exits. | not_started |
| tools | Static HTML helpers under tools/ have no dev server | They are opened directly in a browser by developers to generate Dart catalog code. | not_started |
| android | No standalone debug command for android Gradle root | Debugging attaches through Flutter/VS Code launch configurations on wonders. | no_debug |
| :app | No standalone debug command for :app | Debugging attaches through Flutter/VS Code launch configurations on wonders. | no_debug |
| ios | No standalone CLI debug command for ios or WonderousWidgetExtension | Native Swift debugging requires Xcode on macOS; Dart debugging attaches via Flutter/VS Code on wonders. | no_debug |
| macos | No standalone CLI debug command for macos | Debugging attaches through Flutter/VS Code launch configurations on wonders. | no_debug |
| flutter_wonders_app | No standalone CLI debug command for Windows C++ runner | Debugging attaches through Flutter/VS Code launch configurations on wonders. | no_debug |
| py | No debug command for py/ | One-line wrapper scripts are not started as services. | no_debug |
| tools | No debug command for tools/ | Static HTML helper files have no server runtime. | no_debug |
| wonders | Listening port of flutter run -d chrome --wasm | No file declares --web-port; Flutter allocates an ephemeral localhost port at startup. | port_not_declared |
| :app | Hardcoded Google Maps API key in android/app/src/main/AndroidManifest.xml:11 | The API key is committed as a literal XML meta-data value instead of being injected from an environment variable; its value was masked and not copied. | secret_in_source |
| ios | Hardcoded Google Maps API key in ios/Runner/AppDelegate.swift:11 | GMSServices.provideAPIKey holds a literal API key in source; its value was masked and not copied. | secret_in_source |
| wonders | Hardcoded Google Maps JavaScript API key in web/index.html:23 | The Maps JS script tag embeds a literal key= query parameter; its value was masked and not copied. | secret_in_source |
| wonders | Hardcoded Unsplash API access and secret keys in lib/logic/unsplash_service.dart:5 and lib/logic/unsplash_service.dart:6 | Offline dev-tool credentials are committed as Dart string literals; their values were masked and not copied. | secret_in_source |
| wonders | SDK setup commands in README.md:29-30 (flutter channel stable, flutter upgrade), splash removal comment in flutter_native_splash.yaml:7 (flutter pub run flutter_native_splash:remove), and SFTP release deployment steps in .github/workflows/build_and_deploy_web_staging.yml:33-43 and .github/workflows/build_and_deploy_web_production.yml:25-35 | SDK management, asset teardown, and SFTP release deployment fall outside the five command kinds. | other_kind |
| py | Whether py/builder.py still succeeds on this commit | py/builder.py:3 runs flutter pub run build_runner build --delete-conflicting-outputs, but build_runner is absent from pubspec.yaml. | not_established |
