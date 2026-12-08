# Wikipedia iOS (`wikipedia-ios`)

Written by `python tests/references/case_pages.py` from the references in `examples/wikipedia-ios/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/wikimedia/wikipedia-ios |
| commit | 13a5863a501f800b07c2d511a3688a55817f7f83 |
| licence | MIT |
| why | Native Wikipedia iOS client. The public article uses mobile HTML inside WKWebView, with shared Swift packages and Xcode unit and UI-test schemes. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 13 |
| flows | 5 |
| flow steps | 19 |
| modules | 12 |
| entry points | 9 |
| routes joined to callers | 0 |
| external calls | 1 |
| stores | 1 |
| declared commands | 21 |
| proposed commands | 0 |
| environment variables | 10 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | members | proof | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Wikipedia iOS | altro |  |  | Official Wikipedia iOS reader application and supporting frameworks. | . | `[{"at": "Wikipedia/Code/AppDelegate.swift:25", "has": "WMFAppViewController()"}]` |  |  |  |  |
| Reader | attore | external |  | Selects an article in the iOS app. |  | `[{"at": "WikipediaUITests/HomeUITests.swift:89", "has": "openResult(named: searchTerm)"}]` |  |  |  |  |
| Wikipedia iOS reader | applicazione |  | Wikipedia iOS | The app delegate constructs the top-level controller and launches the native reader. | Wikipedia | `[{"at": "Wikipedia/Code/AppDelegate.swift:25", "has": "WMFAppViewController()"}]` |  |  |  |  |
| Article screen | schermata |  | Wikipedia iOS | The article coordinator opens the UIKit screen, whose controller loads a WebKit article. | Wikipedia/Code/ArticleViewController.swift, Wikipedia/Code/ArticleCoordinator.swift | `[{"at": "Wikipedia/Code/ArticleCoordinator.swift:220", "has": "ArticleViewController(articleURL:"}]` |  |  |  |  |
| Article request builder | funzionalità |  | Wikipedia iOS | Builds the title and optional revision mobile HTML request based on the configured wiki. | Wikipedia/Code/ArticleFetcher.swift, WMF Framework/Configuration.swift | `[{"at": "Wikipedia/Code/ArticleFetcher.swift:288", "has": "[\"page\", \"mobile-html\", percentEncodedTitle]"}]` |  |  |  |  |
| Article WebKit view | funzionalità |  | Wikipedia iOS | WKWebView loads a custom-scheme request and renders the HTML with local CSS and JavaScript. | Wikipedia/assets, Wikipedia/Code/ArticleViewController.swift | `[{"at": "Wikipedia/Code/ArticleViewController.swift:917", "has": "webView.load(request)"}]` |  |  |  |  |
| Article URL scheme handler | funzionalità |  | Wikipedia iOS | Converts the custom WebKit URL into the transport URL and streams response bytes back while the scheme task is active. | Wikipedia/Code/SchemeHandler/SchemeHandler.swift | `[{"at": "Wikipedia/Code/SchemeHandler/SchemeHandler.swift:268", "has": "session.dataTask(with: request, callback: callback)"}]` |  |  |  |  |
| Wikipedia Page Content Service | servizio o API | external |  | Provides rendered mobile HTML for a Wikipedia article in its language wiki. |  | `[{"at": "WMF Framework/Configuration.swift:244", "has": "https://en.wikipedia.org/api/rest_v1/"}]` | wikipedia | provider | Public Wikipedia article content | HTTPS GET |
| iOS developer | attore | external |  | Opens the project and chooses a simulator and shared scheme. |  | `[{"at": "README.md:19", "has": "Wikipedia.xcodeproj"}]` |  |  |  |  |
| Xcode project and simulator | funzionalità |  | Wikipedia iOS | Xcode opens the project, resolves Swift packages and builds the selected target for the simulator. | Wikipedia.xcodeproj | `[{"at": "Wikipedia.xcodeproj/xcshareddata/xcschemes/Wikipedia.xcscheme:18", "has": "BuildableName = \"Wikipedia.app\""}]` |  |  |  |  |
| Shared WMF libraries | funzionalità |  | Wikipedia iOS | The app imports shared UI, data, localization and support modules; extensions reuse shared functionality. | WMF Framework, WMFComponents, WMFData, WMFLocalizations, WMFTestKitchen | `[{"at": "Wikipedia/Code/ArticleViewController.swift:4", "has": "import WMFComponents"}]` |  |  |  |  |
| Github Actions | servizio o API | external |  | Pinned GitHub Actions run unit tests, fixture-backed UI tests and a live smoke subset. |  | `[{"at": ".github/workflows/run_unit_tests.yml:1", "has": "Run Unit Tests"}]` | github.actions | provider | iOS simulator checks | GitHub Actions workflows |
| XCTest plans and fixtures | funzionalità |  | Wikipedia iOS | Unit and UI test plans select test targets and configurations. Test builds can inject fixture transport before shared data controllers initialize. | Test Plans, WikipediaUITests, WikipediaUnitTests | `[{"at": "Wikipedia/Code/AppDelegate.swift:32", "has": "TestNetworkFixtureInterceptor.configureBasicServiceIfNeeded()"}]` |  |  |  |  |

## 4. Flows

### Open an article in the iOS reader

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Reader, Wikipedia iOS reader, Article screen, Article request builder, Article WebKit view |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | The reader opens an article, for example by selecting a search result. |

**Effects**

| node | what |
| --- | --- |
| Article screen | The article view loads the selected title with a WebKit request. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Wikipedia iOS reader | Select a search result as exercised in the app UI test | attiva | WikipediaUITests/HomeUITests.swift:89 | openResult(named: searchTerm) |
| 2 | Wikipedia iOS reader | Article screen | Construct the article screen for its URL | attiva | Wikipedia/Code/ArticleCoordinator.swift:220 | ArticleViewController(articleURL: articleURL |
| 3 | Article screen | Article request builder | Resolve the mobile HTML request | chiama | Wikipedia/Code/ArticleViewController.swift:903 | fetcher.mobileHTMLRequest( |
| 4 | Article screen | Article WebKit view | Load the request in the WebKit view | chiama | Wikipedia/Code/ArticleViewController.swift:917 | webView.load(request) |

### Load public article HTML

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | Article WebKit view, Article URL scheme handler, Wikipedia Page Content Service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Article WebKit view | The WebKit custom URL scheme handler receives the article request. |

**Effects**

| node | what |
| --- | --- |
| Article WebKit view | The view receives mobile HTML bytes and renders them with bundled article styling and scripts. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Article WebKit view | Article URL scheme handler | Handle the custom-scheme WebKit task | chiama | Wikipedia/Code/SchemeHandler/SchemeHandler.swift:34 | start urlSchemeTask: WKURLSchemeTask |
| 2 | Article URL scheme handler | Wikipedia Page Content Service | Send the resulting request through the session transport | chiama | Wikipedia/Code/SchemeHandler/SchemeHandler.swift:268 | session.dataTask(with: request, callback: callback) |
| 3 | Wikipedia Page Content Service | Article URL scheme handler | Deliver the content data to the task callback | trasferisce | Wikipedia/Code/SchemeHandler/SchemeHandler.swift:212 | urlSchemeTask.didReceive(data) |
| 4 | Article URL scheme handler | Article WebKit view | Finish streaming content to the WebKit task | trasferisce | Wikipedia/Code/SchemeHandler/SchemeHandler.swift:228 | urlSchemeTask.didFinish() |

### Run the app on a development simulator

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | iOS developer, Xcode project and simulator, Wikipedia iOS reader, Shared WMF libraries |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | iOS developer | After setup the developer opens the project, selects the Wikipedia scheme and runs it against an iOS Simulator. |

**Effects**

| node | what |
| --- | --- |
| Wikipedia iOS reader | The selected simulator launches the Wikipedia application with its shared modules. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | iOS developer | Xcode project and simulator | Open the Xcode project and select the main scheme | attiva | README.md:19 | iOS Simulator |
| 2 | Xcode project and simulator | Wikipedia iOS reader | Build and run the Wikipedia app target | attiva | Wikipedia.xcodeproj/xcshareddata/xcschemes/Wikipedia.xcscheme:108 | BuildableName = "Wikipedia.app" |
| 3 | Wikipedia iOS reader | Shared WMF libraries | Use the shared framework and packages from the native article screen | chiama | Wikipedia/Code/ArticleViewController.swift:4 | import WMFComponents |

### Build unit-test products and test on the simulator

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Xcode project and simulator, XCTest plans and fixtures |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | The pinned unit-test workflow runs for configured pull requests, scheduled main builds or manual dispatch. |

**Effects**

| node | what |
| --- | --- |
| XCTest plans and fixtures | The app, WMFComponents and WMFData unit tests run after their test builds on a shared simulator. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Xcode project and simulator | Select the simulator and defer boot until after the builds | attiva | .github/workflows/run_unit_tests.yml:73 | boot: "false" |
| 2 | Github Actions | Xcode project and simulator | Build each scheme's products | attiva | .github/actions/unit-test-scheme/action.yml:71 | xcodebuild build-for-testing |
| 3 | Xcode project and simulator | XCTest plans and fixtures | Run the previously compiled products | attiva | .github/actions/unit-test-scheme/action.yml:99 | xcodebuild test-without-building |

### Validate UI behaviour with fixtures or live smoke tests

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Xcode project and simulator, XCTest plans and fixtures, Wikipedia iOS reader, Wikipedia Page Content Service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Run the nightly or manual standard UI lane, or the limited live E2E lane. |

**Effects**

| node | what |
| --- | --- |
| XCTest plans and fixtures | The fixture lane checks app behavior against recorded data. The live smoke lane selects explicit test identifiers. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Xcode project and simulator | Run the UI scheme with its selected test plan | attiva | .github/workflows/run_ui_tests.yml:54 | -testPlan UITests |
| 2 | Xcode project and simulator | XCTest plans and fixtures | Select the deterministic English configuration | attiva | .github/workflows/run_ui_tests.yml:17 | UI_TEST_CONFIGURATION: "English (Light)" |
| 3 | XCTest plans and fixtures | Wikipedia iOS reader | Intercept the app's requests under the fixture profile | attiva | Wikipedia/Code/TestNetworkFixtures/TestNetworkFixtureInterceptor.swift:19 | TestNetworkFixtureHTTPClientProvider(profile: profile) |
| 4 | Github Actions | XCTest plans and fixtures | Use the separate English live-network test profile | attiva | .github/workflows/run_e2e_ui_tests.yml:19 | UI_TEST_CONFIGURATION: "English (Light, E2E)" |
| 5 | XCTest plans and fixtures | Wikipedia Page Content Service | Exercise live Wikipedia search and article rendering in the selected smoke case | chiama | WikipediaUITests/HomeUITests.swift:89 | openResult(named: searchTerm) |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| xcode-target | Wikipedia | Wikipedia.xcodeproj/project.pbxproj |
| xcode-target | WMF Framework | Wikipedia.xcodeproj/project.pbxproj |
| xcode-target | WikipediaUnitTests | Wikipedia.xcodeproj/project.pbxproj |
| xcode-target | WikipediaUITests | Wikipedia.xcodeproj/project.pbxproj |
| xcode-target | Widgets | Wikipedia.xcodeproj/project.pbxproj |
| xcode-target | ContinueReadingWidget | Wikipedia.xcodeproj/project.pbxproj |
| xcode-target | NotificationServiceExtension | Wikipedia.xcodeproj/project.pbxproj |
| xcode-target | Wikipedia Stickers | Wikipedia.xcodeproj/project.pbxproj |
| swift-package | WMFComponents | WMFComponents/Package.swift |
| swift-package | WMFData | WMFData/Package.swift |
| swift-package | WMFLocalizations | WMFLocalizations/Package.swift |
| swift-package | WMFTestKitchen | WMFTestKitchen/Package.swift |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Wikipedia | module | app | ios | yes | Wikipedia | xcode | Wikipedia.xcodeproj/project.pbxproj | Wikipedia.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved | swift, objective-c | swift, xcode, uikit, swiftui, webkit | The official Wikipedia iOS app, a UIKit and SwiftUI application that reads, searches, saves and edits Wikipedia articles. |
| WMF | module | library |  | no | . | xcode | Wikipedia.xcodeproj/project.pbxproj |  | swift, objective-c | swift, xcode | WMF framework with the app logic shared between the main app and its extensions: networking, article cache, reading lists, configuration. |
| WikipediaUnitTests | support | test |  | no | WikipediaUnitTests | xcode | Wikipedia.xcodeproj/project.pbxproj |  | swift | swift, xcode, xctest | XCTest bundle with the unit tests of the app and of the WMF framework. |
| WikipediaUITests | support | test |  | no | WikipediaUITests | xcode | Wikipedia.xcodeproj/project.pbxproj |  | swift | swift, xcode, xctest | XCUITest bundle that drives the app in the simulator through the UITests test plan. |
| WidgetsExtension | module | plugin |  | no | Widgets | xcode | Wikipedia.xcodeproj/project.pbxproj |  | swift | swift, xcode, widgetkit | WidgetKit extension with the app's home screen widgets (featured article, top read, on this day, picture of the day). |
| ContinueReadingWidget | module | plugin |  | no | ContinueReadingWidget | xcode | Wikipedia.xcodeproj/project.pbxproj |  | swift | swift, xcode | Today extension that shows the article the user was last reading. |
| NotificationServiceExtension | module | plugin |  | no | NotificationServiceExtension | xcode | Wikipedia.xcodeproj/project.pbxproj |  | swift | swift, xcode | Notification service extension that enriches the app's push notifications before display. |
| Wikipedia Stickers | support | config |  | no | . | xcode | Wikipedia.xcodeproj/project.pbxproj |  | swift | swift, xcode | iMessage sticker pack of Wikipedia stickers: an asset catalog and an Info.plist, no code. |
| WMFComponents | module | library |  | no | WMFComponents | swiftpm | WMFComponents/Package.swift | Wikipedia.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved | swift | swift, swiftpm | Swift package of the app's SwiftUI and UIKit components and screens. |
| WMFData | module | library |  | no | WMFData | swiftpm | WMFData/Package.swift |  | swift | swift, swiftpm | Swift package of the data layer: data controllers, network services and stores, with mocks and test support. |
| WMFLocalizations | module | library |  | no | WMFLocalizations | swiftpm | WMFLocalizations/Package.swift |  | swift | swift, swiftpm | Swift package that resolves the app's localized strings, native and from translatewiki. |
| WMFTestKitchen | module | library |  | no | WMFTestKitchen | swiftpm | WMFTestKitchen/Package.swift |  | swift | swift, swiftpm | Swift package client of Wikimedia's Test Kitchen: instrumentation events, experiments and stream configuration. |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| dependency | Wikipedia | WMF | Wikipedia/Code/ArticleViewController.swift:1 | imports |
| dependency | Wikipedia | WMFComponents | Wikipedia/Code/ArticleViewController.swift:4 | imports |
| dependency | Wikipedia | WMFData | Wikipedia/Code/ArticleViewController.swift:5 | imports |
| dependency | Wikipedia | WMFLocalizations | Wikipedia/Code/ArticleViewController.swift:6 | imports |
| dependency | Wikipedia | WMFTestKitchen | Wikipedia/Code/ArticleViewController.swift:8 | imports |
| dependency | WMFComponents | WMFData | WMFComponents/Package.swift:16 | local-package |
| dependency | WMFComponents | WMFLocalizations | WMFComponents/Package.swift:17 | local-package |
| dependency | WMFData | WMFTestKitchen | WMFData/Package.swift:20 | local-package |
| tests | WikipediaUITests | Wikipedia | Wikipedia.xcodeproj/xcshareddata/xcschemes/WikipediaUITests.xcscheme:75 | tests-host |
| tests | WikipediaUnitTests | Wikipedia | Wikipedia.xcodeproj/xcshareddata/xcschemes/Wikipedia.xcscheme:18 | tests-host |
| dependency | ContinueReadingWidget | WMF | ContinueReadingWidget/WMFTodayContinueReadingWidgetViewController.swift:3 | imports |
| dependency | NotificationServiceExtension | WMF | NotificationServiceExtension/NotificationService.swift:2 | imports |

## 8. External services and projects

| name | type | registry | used_by |
| --- | --- | --- | --- |
| Github Actions | servizio o API | github.actions | .github/workflows/run_unit_tests.yml:1, .github/workflows/run_ui_tests.yml:1, .github/workflows/run_e2e_ui_tests.yml:1 |
| Wikipedia Page Content Service | servizio o API | wikipedia | Wikipedia/Code/ArticleFetcher.swift:294, Wikipedia/Code/SchemeHandler/SchemeHandler.swift:268 |

## 9. Entry points

### main

| name | module | at |
| --- | --- | --- |
| UIKit launch | Wikipedia | Wikipedia/Code/AppDelegate.swift:27 |
| Open an article | Wikipedia | Wikipedia/Code/ArticleCoordinator.swift:220 |
| WidgetKit bundle | WidgetsExtension | Widgets/Extension/Widgets.swift:5 |
| Continue Reading widget | ContinueReadingWidget | ContinueReadingWidget/WMFTodayContinueReadingWidgetViewController.swift |
| Notification service extension | NotificationServiceExtension | NotificationServiceExtension/NotificationService.swift:6 |

### test

| module | at |
| --- | --- |
| WikipediaUnitTests | WikipediaUnitTests/Code/ArticleViewControllerTests.swift:20 |
| WikipediaUITests | WikipediaUITests/HomeUITests.swift:79 |
| WMFComponents | WMFComponents/.swiftpm/xcode/xcshareddata/xcschemes/WMFComponents.xcscheme:33 |
| WMFData | WMFData/.swiftpm/xcode/xcshareddata/xcschemes/WMFData.xcscheme:33 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | to | caller | operation |
| --- | --- | --- | --- |
| HTTPS GET | Wikipedia Page Content Service | Wikipedia/Code/SchemeHandler/SchemeHandler.swift:268 | Load the language wiki's REST mobile HTML for the article title. The data callback forwards bytes to WKWebView. |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| Article WebKit session tasks | in-memory request map | Wikipedia/Code/SchemeHandler/SchemeHandler.swift:19 | Wikipedia/Code/SchemeHandler/SchemeHandler.swift:89 | Wikipedia/Code/SchemeHandler/SchemeHandler.swift:269 |

## 13. Configuration

| name | at |
| --- | --- |
| Xcode internal workspace | Wikipedia.xcodeproj/project.xcworkspace/contents.xcworkspacedata:5 |
| Swift package resolution | Wikipedia.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved |
| Wikipedia application scheme | Wikipedia.xcodeproj/xcshareddata/xcschemes/Wikipedia.xcscheme:108 |
| Application unit-test plan | Wikipedia.xcodeproj/xcshareddata/xcschemes/Wikipedia.xcscheme:46 |
| UI test plan | Wikipedia.xcodeproj/xcshareddata/xcschemes/WikipediaUITests.xcscheme:42 |
| Fixture configuration | .github/workflows/run_ui_tests.yml:17 |
| CI Xcode 27.1 | .github/workflows/run_unit_tests.yml:18 |
| CI iOS runtime 27.0 | .github/workflows/run_unit_tests.yml:19 |
| Build the Public Page Content Service URL | Wikipedia/Code/ArticleFetcher.swift:294 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | whole_system | from_docs | also_in | needs | shell | before | launcher | configured_in | surface | runner | scope | targets | env | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  |  | . | ./scripts/setup | project | dichiarato | README.md:15 | ./scripts/setup | Run contributor setup at the repository root. Setup installs tools, configures Git hooks and updates local bundle settings. | not measured | yes | yes | scripts/setup:4, scripts/setup:5, scripts/setup:6 | `{"tools": [{"name": "macOS with Xcode", "at": "README.md:14"}, {"name": "iOS Simulator", "at": "README.md:19"}]}` |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | sudo, xcode-select, -switch, /Applications/Xcode_${XCODE_VERSION}.app | ci | dichiarato | .github/actions/prepare-simulator/action.yml:43 | sudo xcode-select -switch | Select the Xcode version supplied by the test workflow on its macOS runner. | not measured | yes |  | .github/workflows/run_unit_tests.yml:68, .github/workflows/run_ui_tests.yml:42 | `{"tools": [{"name": "Xcode 27.1", "at": ".github/workflows/run_unit_tests.yml:18"}, {"name": "iOS 27.0 runtime", "at": ".github/workflows/run_unit_tests.yml:19"}, {"name": "iPhone 17 simulator", "at": ".github/workflows/run_unit_tests.yml:20"}]}` | yes |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | xcrun, simctl, list, devices, available | ci | dichiarato | .github/actions/prepare-simulator/action.yml:56 | xcrun simctl list devices available | List available devices before resolving an Xcode test destination. | not measured | yes |  |  | `{"tools": [{"name": "Xcode 27.1", "at": ".github/workflows/run_unit_tests.yml:18"}, {"name": "iOS 27.0 runtime", "at": ".github/workflows/run_unit_tests.yml:19"}, {"name": "iPhone 17 simulator", "at": ".github/workflows/run_unit_tests.yml:20"}]}` |  | `[{"argv": ["sudo", "xcode-select", "-switch", "/Applications/Xcode_${XCODE_VERSION}.app"], "declared_in": ".github/actions/prepare-simulator/action.yml:43", "root": ".", "shell": true}]` |  |  |  |  |  |  |  |  |
| prepares |  |  | . | xcrun, simctl, bootstatus, ${SIMULATOR_UDID}, -b | ci | dichiarato | .github/actions/unit-test-scheme/action.yml:93 | xcrun simctl bootstatus | After compiling the unit schemes, wait for the selected simulator to finish booting. | not measured | yes |  | .github/actions/unit-test-scheme/action.yml:92 | `{"tools": [{"name": "Xcode 27.1", "at": ".github/workflows/run_unit_tests.yml:18"}, {"name": "iOS 27.0 runtime", "at": ".github/workflows/run_unit_tests.yml:19"}, {"name": "iPhone 17 simulator", "at": ".github/workflows/run_unit_tests.yml:20"}]}` | yes |  |  |  |  |  |  |  |  |  |
| starts | Wikipedia | Wikipedia iOS reader | . |  | project | dichiarato | README.md:19 | iOS Simulator | Open the project in Xcode and run the Wikipedia scheme on an iOS Simulator. | not measured |  | yes |  | `{"tools": [{"name": "macOS with Xcode", "at": "README.md:14"}, {"name": "iOS Simulator", "at": "README.md:19"}]}` |  | `[{"argv": ["./scripts/setup"], "declared_in": "README.md:15", "root": "."}]` | `{"tool": "Xcode", "type": "Product > Run", "project": "Wikipedia.xcodeproj", "scheme": "Wikipedia", "target": "Wikipedia", "destination": "iOS Simulator"}` | Wikipedia.xcodeproj/xcshareddata/xcschemes/Wikipedia.xcscheme:92 | ios |  |  |  |  |  |
| debug | Wikipedia | Wikipedia iOS reader | . |  | project | dichiarato | Wikipedia.xcodeproj/xcshareddata/xcschemes/Wikipedia.xcscheme:94 | selectedDebuggerIdentifier = "Xcode.DebuggerFoundation.Debugger.LLDB" | Run the Wikipedia app on the simulator with the shared Debug launch action and LLDB. | not measured |  |  |  | `{"tools": [{"name": "macOS with Xcode", "at": "README.md:14"}, {"name": "iOS Simulator", "at": "README.md:19"}]}` |  | `[{"argv": ["./scripts/setup"], "declared_in": "README.md:15", "root": "."}]` | `{"tool": "Xcode", "type": "Debug with LLDB", "project": "Wikipedia.xcodeproj", "scheme": "Wikipedia", "configuration": "Debug", "destination": "iOS Simulator"}` |  | ios |  |  |  |  |  |
| tests | WikipediaUnitTests | Wikipedia iOS reader | . |  | project | dichiarato | README.md:56 | Cmd+U | Run the Wikipedia scheme's unit tests in Xcode using the documented en-US simulator language and region. | not measured |  | yes |  | `{"tools": [{"name": "macOS with Xcode", "at": "README.md:14"}, {"name": "iOS Simulator", "at": "README.md:19"}]}` |  | `[{"argv": ["./scripts/setup"], "declared_in": "README.md:15", "root": "."}]` | `{"tool": "Xcode", "type": "Product > Test (Command-U)", "project": "Wikipedia.xcodeproj", "scheme": "Wikipedia", "test_plan": "Wikipedia"}` | Wikipedia.xcodeproj/xcshareddata/xcschemes/Wikipedia.xcscheme:46 |  | XCTest / Swift Testing | unit | Wikipedia, WMF |  |  |
| builds | Wikipedia | Wikipedia iOS reader | . | xcodebuild, build-for-testing, -scheme, Wikipedia, -project, Wikipedia.xcodeproj, -onlyUsePackageVersionsFromResolvedFile, -destination, generic/platform=iOS Simulator, COMPILATION_CACHE_ENABLE_CACHING=YES, ARCHS=arm64, ONLY_ACTIVE_ARCH=YES, SWIFT_OPTIMIZATION_LEVEL=-Onone, SWIFT_COMPILATION_MODE=singlefile, GCC_OPTIMIZATION_LEVEL=0, COMPILER_INDEX_STORE_ENABLE=NO | ci | dichiarato | .github/actions/unit-test-scheme/action.yml:71 | xcodebuild build-for-testing | Compile the Wikipedia test products for a generic iOS Simulator before the shared simulator boots. | not measured |  |  | .github/workflows/run_unit_tests.yml:93 | `{"tools": [{"name": "Xcode 27.1", "at": ".github/workflows/run_unit_tests.yml:18"}, {"name": "iOS 27.0 runtime", "at": ".github/workflows/run_unit_tests.yml:19"}, {"name": "iPhone 17 simulator", "at": ".github/workflows/run_unit_tests.yml:20"}, {"name": "xcpretty", "at": ".github/actions/unit-test-scheme/action.yml:77"}]}` |  | `[{"argv": ["sudo", "xcode-select", "-switch", "/Applications/Xcode_${XCODE_VERSION}.app"], "declared_in": ".github/actions/prepare-simulator/action.yml:43", "root": ".", "shell": true}, {"argv": ["xcrun", "simctl", "list", "devices", "available"], "declared_in": ".github/actions/prepare-simulator/action.yml:56", "root": "."}]` |  |  |  |  |  | WidgetsExtension, ContinueReadingWidget, NotificationServiceExtension |  |  |
| tests | WikipediaUnitTests | Wikipedia iOS reader | . | xcodebuild, test-without-building, -scheme, Wikipedia, -project, Wikipedia.xcodeproj, -onlyUsePackageVersionsFromResolvedFile, -destination, ${DESTINATION}, -resultBundlePath, Wikipedia_TestResults, COMPILATION_CACHE_ENABLE_CACHING=YES, ARCHS=arm64, ONLY_ACTIVE_ARCH=YES, SWIFT_OPTIMIZATION_LEVEL=-Onone, SWIFT_COMPILATION_MODE=singlefile, GCC_OPTIMIZATION_LEVEL=0, COMPILER_INDEX_STORE_ENABLE=NO | ci | dichiarato | .github/actions/unit-test-scheme/action.yml:99 | xcodebuild test-without-building | Run the built Wikipedia tests on the shared CI simulator. | not measured |  |  | .github/workflows/run_unit_tests.yml:129 | `{"tools": [{"name": "Xcode 27.1", "at": ".github/workflows/run_unit_tests.yml:18"}, {"name": "iOS 27.0 runtime", "at": ".github/workflows/run_unit_tests.yml:19"}, {"name": "iPhone 17 simulator", "at": ".github/workflows/run_unit_tests.yml:20"}, {"name": "xcpretty", "at": ".github/actions/unit-test-scheme/action.yml:77"}]}` | yes | `[{"argv": ["xcodebuild", "build-for-testing", "-scheme", "Wikipedia", "-project", "Wikipedia.xcodeproj", "-onlyUsePackageVersionsFromResolvedFile", "-destination", "generic/platform=iOS Simulator", "COMPILATION_CACHE_ENABLE_CACHING=YES", "ARCHS=arm64", "ONLY_ACTIVE_ARCH=YES", "SWIFT_OPTIMIZATION_LEVEL=-Onone", "SWIFT_COMPILATION_MODE=singlefile", "GCC_OPTIMIZATION_LEVEL=0", "COMPILER_INDEX_STORE_ENABLE=NO"], "declared_in": ".github/actions/unit-test-scheme/action.yml:71", "root": "."}, {"argv": ["xcrun", "simctl", "bootstatus", "${SIMULATOR_UDID}", "-b"], "declared_in": ".github/actions/unit-test-scheme/action.yml:93", "root": ".", "shell": true}]` |  |  |  | XCTest / Swift Testing | unit | Wikipedia, WMF |  |  |
| builds | WMFComponents | Wikipedia iOS reader | . | xcodebuild, build-for-testing, -scheme, WMFComponents, -project, Wikipedia.xcodeproj, -onlyUsePackageVersionsFromResolvedFile, -destination, generic/platform=iOS Simulator, ARCHS=arm64, ONLY_ACTIVE_ARCH=YES, SWIFT_OPTIMIZATION_LEVEL=-Onone, SWIFT_COMPILATION_MODE=singlefile, GCC_OPTIMIZATION_LEVEL=0, COMPILER_INDEX_STORE_ENABLE=NO | ci | dichiarato | .github/actions/unit-test-scheme/action.yml:71 | xcodebuild build-for-testing | Compile the WMFComponents test products for a generic iOS Simulator before the shared simulator boots. | not measured |  |  | .github/workflows/run_unit_tests.yml:103 | `{"tools": [{"name": "Xcode 27.1", "at": ".github/workflows/run_unit_tests.yml:18"}, {"name": "iOS 27.0 runtime", "at": ".github/workflows/run_unit_tests.yml:19"}, {"name": "iPhone 17 simulator", "at": ".github/workflows/run_unit_tests.yml:20"}, {"name": "xcpretty", "at": ".github/actions/unit-test-scheme/action.yml:77"}]}` |  | `[{"argv": ["sudo", "xcode-select", "-switch", "/Applications/Xcode_${XCODE_VERSION}.app"], "declared_in": ".github/actions/prepare-simulator/action.yml:43", "root": ".", "shell": true}, {"argv": ["xcrun", "simctl", "list", "devices", "available"], "declared_in": ".github/actions/prepare-simulator/action.yml:56", "root": "."}]` |  |  |  |  |  |  |  |  |
| tests | WMFComponents | Wikipedia iOS reader | . | xcodebuild, test-without-building, -scheme, WMFComponents, -project, Wikipedia.xcodeproj, -onlyUsePackageVersionsFromResolvedFile, -destination, ${DESTINATION}, -resultBundlePath, WMFComponents_TestResults, ARCHS=arm64, ONLY_ACTIVE_ARCH=YES, SWIFT_OPTIMIZATION_LEVEL=-Onone, SWIFT_COMPILATION_MODE=singlefile, GCC_OPTIMIZATION_LEVEL=0, COMPILER_INDEX_STORE_ENABLE=NO | ci | dichiarato | .github/actions/unit-test-scheme/action.yml:99 | xcodebuild test-without-building | Run the built WMFComponents tests on the shared CI simulator. | not measured |  |  | .github/workflows/run_unit_tests.yml:140 | `{"tools": [{"name": "Xcode 27.1", "at": ".github/workflows/run_unit_tests.yml:18"}, {"name": "iOS 27.0 runtime", "at": ".github/workflows/run_unit_tests.yml:19"}, {"name": "iPhone 17 simulator", "at": ".github/workflows/run_unit_tests.yml:20"}, {"name": "xcpretty", "at": ".github/actions/unit-test-scheme/action.yml:77"}]}` | yes | `[{"argv": ["xcodebuild", "build-for-testing", "-scheme", "WMFComponents", "-project", "Wikipedia.xcodeproj", "-onlyUsePackageVersionsFromResolvedFile", "-destination", "generic/platform=iOS Simulator", "ARCHS=arm64", "ONLY_ACTIVE_ARCH=YES", "SWIFT_OPTIMIZATION_LEVEL=-Onone", "SWIFT_COMPILATION_MODE=singlefile", "GCC_OPTIMIZATION_LEVEL=0", "COMPILER_INDEX_STORE_ENABLE=NO"], "declared_in": ".github/actions/unit-test-scheme/action.yml:71", "root": "."}, {"argv": ["xcrun", "simctl", "bootstatus", "${SIMULATOR_UDID}", "-b"], "declared_in": ".github/actions/unit-test-scheme/action.yml:93", "root": ".", "shell": true}]` |  |  |  | XCTest / Swift Testing | unit |  |  |  |
| builds | WMFData | Wikipedia iOS reader | . | xcodebuild, build-for-testing, -scheme, WMFData, -project, Wikipedia.xcodeproj, -onlyUsePackageVersionsFromResolvedFile, -destination, generic/platform=iOS Simulator, ARCHS=arm64, ONLY_ACTIVE_ARCH=YES, SWIFT_OPTIMIZATION_LEVEL=-Onone, SWIFT_COMPILATION_MODE=singlefile, GCC_OPTIMIZATION_LEVEL=0, COMPILER_INDEX_STORE_ENABLE=NO | ci | dichiarato | .github/actions/unit-test-scheme/action.yml:71 | xcodebuild build-for-testing | Compile the WMFData test products for a generic iOS Simulator before the shared simulator boots. | not measured |  |  | .github/workflows/run_unit_tests.yml:112 | `{"tools": [{"name": "Xcode 27.1", "at": ".github/workflows/run_unit_tests.yml:18"}, {"name": "iOS 27.0 runtime", "at": ".github/workflows/run_unit_tests.yml:19"}, {"name": "iPhone 17 simulator", "at": ".github/workflows/run_unit_tests.yml:20"}, {"name": "xcpretty", "at": ".github/actions/unit-test-scheme/action.yml:77"}]}` |  | `[{"argv": ["sudo", "xcode-select", "-switch", "/Applications/Xcode_${XCODE_VERSION}.app"], "declared_in": ".github/actions/prepare-simulator/action.yml:43", "root": ".", "shell": true}, {"argv": ["xcrun", "simctl", "list", "devices", "available"], "declared_in": ".github/actions/prepare-simulator/action.yml:56", "root": "."}]` |  |  |  |  |  |  |  |  |
| tests | WMFData | Wikipedia iOS reader | . | xcodebuild, test-without-building, -scheme, WMFData, -project, Wikipedia.xcodeproj, -onlyUsePackageVersionsFromResolvedFile, -destination, ${DESTINATION}, -resultBundlePath, WMFData_TestResults, ARCHS=arm64, ONLY_ACTIVE_ARCH=YES, SWIFT_OPTIMIZATION_LEVEL=-Onone, SWIFT_COMPILATION_MODE=singlefile, GCC_OPTIMIZATION_LEVEL=0, COMPILER_INDEX_STORE_ENABLE=NO | ci | dichiarato | .github/actions/unit-test-scheme/action.yml:99 | xcodebuild test-without-building | Run the built WMFData tests on the shared CI simulator. | not measured |  |  | .github/workflows/run_unit_tests.yml:156 | `{"tools": [{"name": "Xcode 27.1", "at": ".github/workflows/run_unit_tests.yml:18"}, {"name": "iOS 27.0 runtime", "at": ".github/workflows/run_unit_tests.yml:19"}, {"name": "iPhone 17 simulator", "at": ".github/workflows/run_unit_tests.yml:20"}, {"name": "xcpretty", "at": ".github/actions/unit-test-scheme/action.yml:77"}]}` | yes | `[{"argv": ["xcodebuild", "build-for-testing", "-scheme", "WMFData", "-project", "Wikipedia.xcodeproj", "-onlyUsePackageVersionsFromResolvedFile", "-destination", "generic/platform=iOS Simulator", "ARCHS=arm64", "ONLY_ACTIVE_ARCH=YES", "SWIFT_OPTIMIZATION_LEVEL=-Onone", "SWIFT_COMPILATION_MODE=singlefile", "GCC_OPTIMIZATION_LEVEL=0", "COMPILER_INDEX_STORE_ENABLE=NO"], "declared_in": ".github/actions/unit-test-scheme/action.yml:71", "root": "."}, {"argv": ["xcrun", "simctl", "bootstatus", "${SIMULATOR_UDID}", "-b"], "declared_in": ".github/actions/unit-test-scheme/action.yml:93", "root": ".", "shell": true}, {"argv": ["scripts/lint-wmfdata-test-fixtures.sh"], "declared_in": ".github/workflows/run_unit_tests.yml:149", "root": "."}]` |  |  |  | XCTest / Swift Testing | unit |  |  |  |
| tests | WikipediaUITests | Wikipedia iOS reader | . | xcodebuild, test, -scheme, WikipediaUITests, -project, Wikipedia.xcodeproj, -onlyUsePackageVersionsFromResolvedFile, -testPlan, UITests, -only-test-configuration, ${UI_TEST_CONFIGURATION}, -destination, ${{ steps.simulator.outputs.destination }}, -resultBundlePath, WikipediaUITests_TestResults | ci | dichiarato | .github/workflows/run_ui_tests.yml:50 | xcodebuild test | Execute the UI scheme. Run the fixture-backed English Light UI configuration. | not measured |  |  |  | `{"tools": [{"name": "Xcode 27.1", "at": ".github/workflows/run_unit_tests.yml:18"}, {"name": "iOS 27.0 runtime", "at": ".github/workflows/run_unit_tests.yml:19"}, {"name": "iPhone 17 simulator", "at": ".github/workflows/run_unit_tests.yml:20"}, {"name": "xcpretty", "at": ".github/actions/unit-test-scheme/action.yml:77"}]}` | yes | `[{"argv": ["sudo", "xcode-select", "-switch", "/Applications/Xcode_${XCODE_VERSION}.app"], "declared_in": ".github/actions/prepare-simulator/action.yml:43", "root": ".", "shell": true}, {"argv": ["xcrun", "simctl", "list", "devices", "available"], "declared_in": ".github/actions/prepare-simulator/action.yml:56", "root": "."}]` |  | Wikipedia.xcodeproj/xcshareddata/xcschemes/WikipediaUITests.xcscheme:42 | ios | XCTest | ui | Wikipedia | `{"UI_TEST_CONFIGURATION": "English (Light)"}` |  |
| tests | WikipediaUITests | Wikipedia iOS reader | . | xcodebuild, test, -scheme, WikipediaUITests, -project, Wikipedia.xcodeproj, -onlyUsePackageVersionsFromResolvedFile, -testPlan, UITests, -only-test-configuration, ${UI_TEST_CONFIGURATION}, -only-testing:${UI_TEST_CLASS}, -destination, ${{ steps.simulator.outputs.destination }}, -resultBundlePath, SavedUITests_TestResults | ci | dichiarato | .github/workflows/run_saved_ui_tests.yml:70 | xcodebuild test | Execute the UI scheme. Run the fixture-backed Saved tab test class. | not measured |  |  |  | `{"tools": [{"name": "Xcode 27.1", "at": ".github/workflows/run_unit_tests.yml:18"}, {"name": "iOS 27.0 runtime", "at": ".github/workflows/run_unit_tests.yml:19"}, {"name": "iPhone 17 simulator", "at": ".github/workflows/run_unit_tests.yml:20"}, {"name": "xcpretty", "at": ".github/actions/unit-test-scheme/action.yml:77"}]}` | yes | `[{"argv": ["sudo", "xcode-select", "-switch", "/Applications/Xcode_${XCODE_VERSION}.app"], "declared_in": ".github/actions/prepare-simulator/action.yml:43", "root": ".", "shell": true}, {"argv": ["xcrun", "simctl", "list", "devices", "available"], "declared_in": ".github/actions/prepare-simulator/action.yml:56", "root": "."}]` |  | Wikipedia.xcodeproj/xcshareddata/xcschemes/WikipediaUITests.xcscheme:42 | ios | XCTest | ui | Wikipedia | `{"UI_TEST_CONFIGURATION": "English (Light)", "UI_TEST_CLASS": "WikipediaUITests/SavedUITests"}` |  |
| tests | WikipediaUITests | Wikipedia iOS reader | . | xcodebuild, test, -scheme, WikipediaUITests, -project, Wikipedia.xcodeproj, -onlyUsePackageVersionsFromResolvedFile, -testPlan, UITests, -only-test-configuration, ${UI_TEST_CONFIGURATION}, ${only_testing_args[@]}, -destination, ${{ steps.simulator.outputs.destination }}, -resultBundlePath, WikipediaUITests_E2E_TestResults | ci | dichiarato | .github/workflows/run_e2e_ui_tests.yml:77 | xcodebuild test | Execute the UI scheme. Run live-network smoke tests selected by WikipediaUITests/E2ESmokeTests.txt. | not measured |  |  |  | `{"tools": [{"name": "Xcode 27.1", "at": ".github/workflows/run_unit_tests.yml:18"}, {"name": "iOS 27.0 runtime", "at": ".github/workflows/run_unit_tests.yml:19"}, {"name": "iPhone 17 simulator", "at": ".github/workflows/run_unit_tests.yml:20"}, {"name": "xcpretty", "at": ".github/actions/unit-test-scheme/action.yml:77"}], "services": [{"name": "Wikipedia public content and search", "at": "Wikipedia/Code/ArticleFetcher.swift:294"}]}` | yes | `[{"argv": ["sudo", "xcode-select", "-switch", "/Applications/Xcode_${XCODE_VERSION}.app"], "declared_in": ".github/actions/prepare-simulator/action.yml:43", "root": ".", "shell": true}, {"argv": ["xcrun", "simctl", "list", "devices", "available"], "declared_in": ".github/actions/prepare-simulator/action.yml:56", "root": "."}]` |  | Wikipedia.xcodeproj/xcshareddata/xcschemes/WikipediaUITests.xcscheme:42 | ios | XCTest | ui | Wikipedia | `{"UI_TEST_CONFIGURATION": "English (Light, E2E)"}` |  |
| builds | WikipediaUITests | Wikipedia iOS reader | . | xcodebuild, build-for-testing, -scheme, WikipediaUITests, -project, Wikipedia.xcodeproj, -onlyUsePackageVersionsFromResolvedFile, -testPlan, UITests, -destination, ${{ steps.simulator.outputs.destination }}, -testProductsPath, WikipediaUITests.xctestproducts | ci | dichiarato | .github/workflows/run_full_ui_test_plan.yml:53 | xcodebuild build-for-testing | Build and archive the complete UI test products once for the full-plan workflow. | not measured |  |  |  | `{"tools": [{"name": "Xcode 27.1", "at": ".github/workflows/run_unit_tests.yml:18"}, {"name": "iOS 27.0 runtime", "at": ".github/workflows/run_unit_tests.yml:19"}, {"name": "iPhone 17 simulator", "at": ".github/workflows/run_unit_tests.yml:20"}, {"name": "xcpretty", "at": ".github/actions/unit-test-scheme/action.yml:77"}]}` | yes | `[{"argv": ["sudo", "xcode-select", "-switch", "/Applications/Xcode_${XCODE_VERSION}.app"], "declared_in": ".github/actions/prepare-simulator/action.yml:43", "root": ".", "shell": true}, {"argv": ["xcrun", "simctl", "list", "devices", "available"], "declared_in": ".github/actions/prepare-simulator/action.yml:56", "root": "."}]` |  | Wikipedia.xcodeproj/xcshareddata/xcschemes/WikipediaUITests.xcscheme:42 |  |  |  |  |  |  |
| tests | WikipediaUITests | Wikipedia iOS reader | . | xcodebuild, test-without-building, -only-test-configuration, ${UI_TEST_CONFIGURATION}, -destination, ${{ steps.simulator.outputs.destination }}, -testProductsPath, WikipediaUITests.xctestproducts, -resultBundlePath, ${RESULT_BUNDLE_PATH} | ci | dichiarato | .github/workflows/run_full_ui_test_plan.yml:115 | xcodebuild test-without-building | Run one matrix configuration from the uploaded UI test products. The checked-in test plan lists English (Light), English (Light, E2E), Hebrew (Sepia), German (Dark), Vietnamese (Black). | not measured |  |  |  | `{"tools": [{"name": "Xcode 27.1", "at": ".github/workflows/run_unit_tests.yml:18"}, {"name": "iOS 27.0 runtime", "at": ".github/workflows/run_unit_tests.yml:19"}, {"name": "iPhone 17 simulator", "at": ".github/workflows/run_unit_tests.yml:20"}, {"name": "xcpretty", "at": ".github/actions/unit-test-scheme/action.yml:77"}]}` | yes | `[{"argv": ["xcodebuild", "build-for-testing", "-scheme", "WikipediaUITests", "-project", "Wikipedia.xcodeproj", "-onlyUsePackageVersionsFromResolvedFile", "-testPlan", "UITests", "-destination", "${{ steps.simulator.outputs.destination }}", "-testProductsPath", "WikipediaUITests.xctestproducts"], "declared_in": ".github/workflows/run_full_ui_test_plan.yml:53", "root": ".", "shell": true}, {"argv": ["sudo", "xcode-select", "-switch", "/Applications/Xcode_${XCODE_VERSION}.app"], "declared_in": ".github/actions/prepare-simulator/action.yml:43", "root": ".", "shell": true}, {"argv": ["xcrun", "simctl", "list", "devices", "available"], "declared_in": ".github/actions/prepare-simulator/action.yml:56", "root": "."}]` |  | Wikipedia.xcodeproj/xcshareddata/xcschemes/WikipediaUITests.xcscheme:30 | ios | XCTest | ui | Wikipedia |  |  |
| builds | WMFComponents |  | . | xcodebuild, build, -scheme, ${BUILD_SCHEME}, -project, Wikipedia.xcodeproj, -onlyUsePackageVersionsFromResolvedFile, -destination, ${{ steps.simulator.outputs.destination }}, SWIFT_STRICT_CONCURRENCY=complete | ci | dichiarato | .github/workflows/strict_concurrency_check.yml:72 | xcodebuild build | Compile the WMFComponents scheme with strict concurrency and collect warnings for the two named packages. | not measured |  |  |  | `{"tools": [{"name": "Xcode 27.1", "at": ".github/workflows/run_unit_tests.yml:18"}, {"name": "iOS 27.0 runtime", "at": ".github/workflows/run_unit_tests.yml:19"}, {"name": "iPhone 17 simulator", "at": ".github/workflows/run_unit_tests.yml:20"}]}` | yes | `[{"argv": ["sudo", "xcode-select", "-switch", "/Applications/Xcode_${XCODE_VERSION}.app"], "declared_in": ".github/actions/prepare-simulator/action.yml:43", "root": ".", "shell": true}, {"argv": ["xcrun", "simctl", "list", "devices", "available"], "declared_in": ".github/actions/prepare-simulator/action.yml:56", "root": "."}]` |  |  |  |  |  |  | `{"BUILD_SCHEME": "WMFComponents"}` |  |
| tests | WMFLocalizations |  | WMFLocalizations | swift, test | convention | dichiarato | WMFLocalizations/Package.swift:32 | name: "WMFLocalizationsTests" | Unit tests of the localization package. | not measured |  |  |  |  |  |  |  |  |  | XCTest | unit |  |  | WMFLocalizations/Tests/WMFLocalizationsTests/WMFLocalizationsTests.swift:7 |
| tests | WMFTestKitchen |  | WMFTestKitchen | swift, test | convention | dichiarato | WMFTestKitchen/Package.swift:21 | name: "WMFTestKitchenTests" | Unit tests of the Test Kitchen client package. | not measured |  |  |  |  |  |  |  |  |  | XCTest | unit |  |  | WMFTestKitchen/Tests/WMFTestKitchenTests/WMFTestKitchenTests.swift:6 |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | units | secret | required | used_for | read_in | default_in |
| --- | --- | --- | --- | --- | --- | --- | --- |
| XCODE_VERSION | CI selects Xcode 27.1. | Wikipedia, WikipediaUITests | no | no | prepares, tests, builds | .github/actions/prepare-simulator/action.yml:43 | .github/workflows/run_unit_tests.yml:18 |
| IOS_VERSION | CI uses the iOS 27.0 simulator runtime. | Wikipedia, WikipediaUITests | no | no | prepares, tests, builds | .github/actions/prepare-simulator/action.yml:66 | .github/workflows/run_unit_tests.yml:19 |
| SIMULATOR_NAME | The pinned device name is iPhone 17. | Wikipedia, WikipediaUITests | no | no | prepares, tests, builds | .github/actions/prepare-simulator/action.yml:68 | .github/workflows/run_unit_tests.yml:20 |
| SCHEME | The unit wrapper takes the scheme from its input. | Wikipedia, WMFData, WMFComponents | no | no | builds, tests | .github/actions/unit-test-scheme/action.yml:72, .github/actions/unit-test-scheme/action.yml:100 |  |
| DESTINATION | Destination output supplied by the simulator setup action. | WikipediaUnitTests, WMFData, WMFComponents | no | no | tests | .github/actions/unit-test-scheme/action.yml:103 |  |
| SIMULATOR_UDID | Optional device identifier used to boot after unit compilation. | WikipediaUnitTests, WMFData, WMFComponents | no | no | prepares, tests | .github/actions/unit-test-scheme/action.yml:92 |  |
| UI_TEST_CONFIGURATION | The workflow or matrix supplies the test-plan configuration for the fixture or live lane. | WikipediaUITests | no | no | tests | .github/workflows/run_ui_tests.yml:55, .github/workflows/run_e2e_ui_tests.yml:82, .github/workflows/run_saved_ui_tests.yml:75, .github/workflows/run_full_ui_test_plan.yml:116 | .github/workflows/run_ui_tests.yml:17 |
| UI_TEST_CLASS | The Saved workflow selects the SavedUITests class. | WikipediaUITests | no | no | tests | .github/workflows/run_saved_ui_tests.yml:76 | .github/workflows/run_saved_ui_tests.yml:28 |
| RESULT_BUNDLE_PATH | The full UI matrix suffixes result bundles by configuration ID. | WikipediaUITests | no | no | tests | .github/workflows/run_full_ui_test_plan.yml:119 | .github/workflows/run_full_ui_test_plan.yml:86 |
| BUILD_SCHEME | The strict-concurrency build selects WMFComponents. | WMFComponents | no | no | builds | .github/workflows/strict_concurrency_check.yml:73 | .github/workflows/strict_concurrency_check.yml:36 |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Three source paths absent in the Windows export | Windows could not materialize three tracked source paths in the exact blob export: WMFData/Sources/WMFData/Data Controllers/History /WMFHistoryDataController.swift, Wikipedia/Code/Array<UITextField>+WMFAllFieldsFilled.swift, Wikipedia/Code/String?+WMFExtras.swift. |

### Of the graph

| what | why |
| --- | --- |
| Three paths unavailable in the Windows export | Windows could not materialize three tracked source paths in the exact blob export: WMFData/Sources/WMFData/Data Controllers/History /WMFHistoryDataController.swift, Wikipedia/Code/Array<UITextField>+WMFAllFieldsFilled.swift, Wikipedia/Code/String?+WMFExtras.swift. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| Wikipedia | Public article reading account | The mapped mobile HTML route serves public articles. Signed-in editing and other account features are outside this flow. | no_login |
| Wikipedia | macOS toolchain and simulator | Xcode and the simulated iOS runtime are required. The Windows export was used for static evidence. | outside_repository |
|  | Static unused-code and fixture checks. | README.md:27 invokes Periphery and .github/workflows/run_unit_tests.yml:149 checks fixture conventions. The Xcode test invocations are recorded separately. | other_kind |
