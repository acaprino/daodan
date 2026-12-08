# PeopleInSpace (`peopleinspace`)

Written by `python tests/references/case_pages.py` from the references in `examples/peopleinspace/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/joreilly/PeopleInSpace |
| commit | 2db46a039837989b3a9337a56bab832318c05fa4 |
| licence | Apache-2.0 |
| why | Kotlin Multiplatform sample with Android, Wear OS, desktop, Wasm web, a Ktor backend, an MCP server, a SwiftUI app and a WinUI app, each with its own UI framework |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 59 |
| flows | 21 |
| flow steps | 113 |
| modules | 12 |
| entry points | 101 |
| routes joined to callers | 1 |
| external calls | 9 |
| stores | 8 |
| declared commands | 37 |
| proposed commands | 5 |
| environment variables | 11 |
| of which secret | 1 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PeopleInSpace | altro |  |  |  | A Kotlin Multiplatform sample that shows who is in space right now and where the International Space Station is: six client apps over one shared module, a small Ktor backend and an MCP server. | . | `[{"at": "settings.gradle.kts:22", "has": "rootProject.name = \"PeopleInSpace\""}]` |  |  |  |  |  |  |
| User | attore | external |  |  | The person who opens one of the apps, a widget or the watch tile. |  | `[{"at": "app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/ui/PeopleInSpaceApp.kt:69", "has": "onClick = { currentDestination = it }"}]` | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/ui/PeopleInSpaceApp.kt:69, PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift:7, windows/WinUiApp/MainPage.xaml:13 |  |  |  |  |  |
| Android phone | dispositivo | external |  |  | The Android phone or tablet that runs the Android app and its home screen widgets. |  | `[{"at": "app/build.gradle.kts:2", "has": "com.android.application"}]` | app/build.gradle.kts:2, app/src/main/AndroidManifest.xml:22 |  |  |  |  |  |
| Wear OS watch | dispositivo | external |  |  | The Wear OS watch that runs the standalone watch app and its tile. |  | `[{"at": "wearApp/src/main/AndroidManifest.xml:8", "has": "android.hardware.type.watch"}]` | wearApp/src/main/AndroidManifest.xml:8, wearApp/src/main/AndroidManifest.xml:22 |  |  |  |  |  |
| iPhone | dispositivo | external |  |  | The iPhone or iPad (device families 1 and 2, iOS 18) that runs the SwiftUI app. |  | `[{"at": "PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI.xcodeproj/project.pbxproj:433", "has": "SDKROOT = iphoneos"}]` | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI.xcodeproj/project.pbxproj:433, PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI.xcodeproj/project.pbxproj:524 |  |  |  |  |  |
| Desktop computer | dispositivo | external |  |  | The computer with a JVM that runs the Compose for Desktop app. |  | `[{"at": "compose-desktop/build.gradle.kts:12", "has": "compose.desktop.currentOs"}]` | compose-desktop/build.gradle.kts:12 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that runs the Kotlin/Wasm app and shows the backend's API docs. |  | `[{"at": "compose-web/build.gradle.kts:19", "has": "browser {"}]` | compose-web/build.gradle.kts:19, compose-web/src/wasmJsMain/resources/index.html:25 |  |  |  |  |  |
| Windows PC | dispositivo | external |  |  | The 64-bit Windows computer that runs the WinUI 3 app. |  | `[{"at": "windows/WinUiApp/PeopleInSpace.Windows.WinUiApp.csproj:3", "has": "net10.0-windows10.0.19041.0"}]` | windows/WinUiApp/PeopleInSpace.Windows.WinUiApp.csproj:3, windows/WinUiApp/PeopleInSpace.Windows.WinUiApp.csproj:4 |  |  |  |  |  |
| The Space Devs API | servizio o API | external |  |  | The Launch Library 2 API of The Space Devs: the astronauts in space and the active space stations. |  | `[{"at": "backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt:47", "has": "https://ll.thespacedevs.com/2.2.0"}]` | backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt:47, backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt:71 | space-devs | provider | source of the people currently in space | API calls from the backend, cached for an hour |  |
| Where the ISS At API | servizio o API | external |  |  | The wheretheiss.at API that gives the current latitude and longitude of the ISS. |  | `[{"at": "common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:28", "has": "https://api.wheretheiss.at"}]` | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:28, common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:31 | where-the-iss-at | provider | current position of the ISS | API calls, repeated every ten seconds while a screen watches |  |
| Astroviewer | servizio o API | external |  |  | The astroviewer.net web service that gives the coming orbit of the ISS. |  | `[{"at": "common/src/commonMain/kotlin/dev/johnoreilly/common/remote/AstroviewerApi.kt:19", "has": "https://www.astroviewer.net/iss/ws"}]` | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/AstroviewerApi.kt:19, common/src/commonMain/kotlin/dev/johnoreilly/common/remote/AstroviewerApi.kt:21 |  | provider | predicted orbit of the ISS | API calls |  |
| OpenStreetMap | servizio o API | external |  |  | The OpenStreetMap tile servers the osmdroid library downloads the map from, on Android and Wear OS. |  | `[{"at": "wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/map/IssMap.kt:63", "has": "TileSourceFactory.MAPNIK"}]` | gradle/libs.versions.toml:13, common/src/androidMain/kotlin/dev/johnoreilly/common/ui/ISSMapView.android.kt:42, wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/map/IssMap.kt:63, app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/Fetch.kt:47 |  | provider | map tiles | tiles downloaded by the osmdroid library |  |
| Apple Maps | servizio o API | external |  |  | The map MapKit draws under the ISS marker in the iOS app. |  | `[{"at": "PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/NativeISSMapView.swift:19", "has": "Map(coordinateRegion"}]` | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/NativeISSMapView.swift:3, PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/NativeISSMapView.swift:19 | apple.maps | provider | map of the ISS position on iOS | MapKit view |  |
| Google App Engine | servizio o API | external |  |  | The Google Cloud service the backend's fat jar is deployed to. |  | `[{"at": "backend/src/jvmMain/appengine/app.yaml:2", "has": "runtime: java21"}]` | backend/src/jvmMain/appengine/app.yaml:2, README.md:137 | gcp.appengine | provider | hosting of the backend | deployment of the fat jar with gcloud |  |
| Github Actions | servizio o API | external |  |  | The CI that builds and tests every client on pull requests and pushes to main, and publishes the web app by hand. |  | `[{"at": ".github/workflows/android.yml:18", "has": "runs-on: ubuntu-26.04"}]` | .github/workflows/android.yml:1, .github/workflows/wearos.yml:1, .github/workflows/ios.yml:1, .github/workflows/web.yml:1, .github/workflows/windows.yml:1, .github/workflows/compose-ui-tests.yml:1, .github/workflows/build-and-publish-web.yml:1 | github.actions | provider | continuous integration | workflows started by pushes, pull requests and by hand |  |
| Github Pages | servizio o API | external |  |  | The static hosting the production build of the web app is pushed to, on the gh-pages branch. |  | `[{"at": ".github/workflows/build-and-publish-web.yml:41", "has": "branch: gh-pages"}]` | .github/workflows/build-and-publish-web.yml:37, .github/workflows/build-and-publish-web.yml:41 | github.pages | provider | hosting of the web app | push of the build to the gh-pages branch |  |
| MCP client | servizio o API | external |  |  | An assistant that speaks the Model Context Protocol (the README plugs the server into Claude Desktop) and calls the server's tool. |  | `[{"at": "mcp-server/src/main/kotlin/server.kt:64", "has": "StdioServerTransport("}]` | mcp-server/src/main/kotlin/server.kt:64, mcp-server/src/main/kotlin/server.kt:88, README.md:183 |  | piattaforma di integrazione | assistant that asks for the people in space | Model Context Protocol over standard input and output, or over SSE |  |
| Map tile cache | filesystem | external |  |  | The folder in the app's cache directory where osmdroid keeps downloaded map tiles (osm on the phone, osmdroid on the watch). |  | `[{"at": "app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/PeopleInSpaceApplication.kt:26", "has": "osmdroidTileCache"}]` | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/PeopleInSpaceApplication.kt:26, wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/map/IssMap.kt:55 |  |  |  |  |  |
| Map library preferences | filesystem | external |  |  | The shared preferences file osmdroid of the Android app, from which the map library loads its settings before a widget draws a map. |  | `[{"at": "app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/Fetch.kt:52", "has": "getSharedPreferences(\"osmdroid\""}]` | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/Fetch.kt:52, app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/remotecompose/util/GeoUtils.kt:123 |  |  |  |  |  |
| Local app data folder | filesystem | external |  |  | The folder PeopleInSpace under %LOCALAPPDATA% that the Windows app creates and hands to the shared client for its database file. |  | `[{"at": "windows/WinUiApp/App.xaml.cs:16", "has": "SpecialFolder.LocalApplicationData"}]` | windows/WinUiApp/App.xaml.cs:16, windows/WinUiApp/App.xaml.cs:17 |  |  |  |  |  |
| Android app | applicazione |  | PeopleInSpace | Android phone | The Jetpack Compose app for Android: people list with details, ISS position, and three home screen widgets. | app | `[{"at": "app/src/main/AndroidManifest.xml:18", "has": "android:name=\".MainActivity\""}]` |  |  |  |  |  |  |
| Wear OS app | applicazione |  | PeopleInSpace | Wear OS watch | The standalone Compose for Wear OS app: people list, person details, ISS map and a tile. | wearApp | `[{"at": "wearApp/src/main/AndroidManifest.xml:26", "has": "peopleinspace.MainActivity"}]` |  |  |  |  |  |  |
| iOS app | applicazione |  | PeopleInSpace | iPhone | The SwiftUI app, which reaches the shared Kotlin code through Swift Export (the ios-export umbrella module). | PeopleInSpaceSwiftUI, ios-export | `[{"at": "PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/iOSApp.swift:5", "has": "struct iOSApp: App"}]` |  |  |  |  |  |  |
| Desktop app | applicazione |  | PeopleInSpace | Desktop computer | The Compose for Desktop app: one window with the people list and the details of the selected person. | compose-desktop | `[{"at": "compose-desktop/src/main/kotlin/main.kt:72", "has": "fun main() = application {"}]` |  |  |  |  |  |  |
| Web app | applicazione |  | PeopleInSpace | Browser | The Compose Multiplatform app compiled to Kotlin/Wasm: the people list and the details of the selected person, with the cache in an sql.js worker. | compose-web | `[{"at": "compose-web/src/wasmJsMain/kotlin/Main.kt:62", "has": "ComposeViewport("}]` |  |  |  |  |  |  |
| Windows app | applicazione |  | PeopleInSpace | Windows PC | The WinUI 3 app in C#, which uses the shared Kotlin code as the NuGet package PeopleInSpace.Kotlin. | windows | `[{"at": "windows/WinUiApp/App.xaml.cs:12", "has": "OnLaunched"}]` |  |  |  |  |  |  |
| Backend | servizio o API |  | PeopleInSpace | Google App Engine | The Ktor server (Netty, port from PORT or 8080) that serves the people list to the clients and relays the ISS position. | backend | `[{"at": "backend/src/jvmMain/kotlin/Server.kt:33", "has": "embeddedServer(Netty, port)"}]` |  |  |  |  |  | GET /astros.json, GET /iss-now.json, GET /astros_local.json, GET /docs |
| MCP server | servizio o API |  | PeopleInSpace |  | The Model Context Protocol server on the shared code: SSE on port 3001 by default, or standard input and output with --stdio. | mcp-server | `[{"at": "mcp-server/src/main/kotlin/main.kt:18", "has": "run sse mcp server"}]` |  |  |  |  |  |  |
| Common module | funzionalità |  | PeopleInSpace |  | The shared Kotlin Multiplatform module every client and server uses: repository, API clients, view models, shared Compose UI, Koin wiring and the client exported to Windows. | common | `[{"at": "common/build.gradle.kts:9", "has": "libs.plugins.kotlinMultiplatform"}]` |  |  |  |  |  |  |
| People cache | database |  | PeopleInSpace | Android phone, Wear OS watch, iPhone, Desktop computer, Browser, Windows PC | The local SQLite database defined with SQLDelight in the db module: the file peopleinspace-v3.db on Android, Wear OS, iOS and Windows, in memory on the JVM (desktop, MCP server) and in an sql.js worker in the browser. | db, common/src/commonMain/kotlin/dev/johnoreilly/common/db/DatabaseName.kt | `[{"at": "db/build.gradle.kts:56", "has": "create(\"PeopleInSpaceDatabase\")"}, {"at": "common/src/commonMain/kotlin/dev/johnoreilly/common/db/DatabaseName.kt:12", "has": "peopleinspace-v3.db"}]` |  |  |  |  |  |  |
| People In Space (Android) | schermata |  | Android app | Android phone | The list of the people in space with photo, craft and nationality, with pull to refresh; the list pane of the People destination. | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/personlist | `[{"at": "app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/personlist/PersonListScreen.kt:94", "has": "R.string.people_in_space"}]` |  |  |  |  |  |  |
| Person details (Android) | schermata |  | Android app | Android phone | The detail pane titled with the person's name: photo, craft, nationality and biography. | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/persondetails | `[{"at": "app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/persondetails/PersonDetailsScreen.kt:47", "has": "fun PersonDetailsRoute"}]` |  |  |  |  |  |  |
| ISS Position (Android) | schermata |  | Android app | Android phone | The ISS Position destination: a top bar around the shared ISS position content. | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/issposition | `[{"at": "app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/issposition/ISSPositionScreen.kt:23", "has": "R.string.iss_position"}]` |  |  |  |  |  |  |
| People in Space widget | schermata |  | Android app | Android phone | The Glance home screen widget that lists the names of the people in space. | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/PeopleInSpaceWidget.kt, app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/PeopleInSpaceWidgetReceiver.kt, app/src/main/res/xml/widget_info.xml | `[{"at": "app/src/main/AndroidManifest.xml:34", "has": "android:label=\"People in Space\""}]` |  |  |  |  |  |  |
| ISS Map widget | schermata |  | Android app | Android phone | The Glance home screen widget that shows a map image with the station at its current position. | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/ISSMapWidget.kt, app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/ISSMapWidgetReceiver.kt, app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/Fetch.kt, app/src/main/res/xml/iss_widget_info.xml | `[{"at": "app/src/main/AndroidManifest.xml:46", "has": "android:label=\"ISS Map\""}]` |  |  |  |  |  |  |
| ISS Map (RC) widget | schermata |  | Android app | Android phone | The Remote Compose home screen widget that draws the orbit of the station on a map, from five minutes ago to fifteen minutes ahead; its receiver is enabled only from Android API 36. | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/remotecompose, app/src/main/res/xml/rc_peopleinspace_info.xml | `[{"at": "app/src/main/AndroidManifest.xml:59", "has": "ISS Map (RC)"}, {"at": "app/src/main/res/values-v36/bools.xml:5", "has": "remotecompose_appwidget_available\">true"}]` |  |  |  |  |  |  |
| Remote Compose test screen | schermata |  | Android app | Android phone | The activity of the debug build that previews the Remote Compose orbit card full screen; it has no launcher entry. | app/src/debug | `[{"at": "app/src/debug/AndroidManifest.xml:6", "has": "RemoteComposeTestActivity"}]` |  |  |  |  |  |  |
| People in Space (Wear OS) | schermata |  | Wear OS app | Wear OS watch | The start screen of the watch app: the list of people, with an edge button that opens the ISS map. | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/list | `[{"at": "wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/list/PersonListScreen.kt:101", "has": "Text(\"People in Space\")"}]` |  |  |  |  |  |  |
| Person details (Wear OS) | schermata |  | Wear OS app | Wear OS watch | The watch screen with the photo, name, craft, nationality and biography of one person. | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/person | `[{"at": "wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/person/PersonDetailsScreen.kt:34", "has": "fun PersonDetailsScreen("}]` |  |  |  |  |  |  |
| ISS Map (Wear OS) | schermata |  | Wear OS app | Wear OS watch | The watch screen with an osmdroid map centred on the station. | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/map | `[{"at": "wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/map/IssMap.kt:34", "has": "fun IssMapScreen("}]` |  |  |  |  |  |  |
| People in Space tile | schermata |  | Wear OS app | Wear OS watch | The Wear OS tile with a button for each of the first four people (six on a large screen) and a Home edge button, which open the app through deep links. | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/tile | `[{"at": "wearApp/src/main/AndroidManifest.xml:49", "has": "tile.PeopleInSpaceTile"}]` |  |  |  |  |  |  |
| People In Space (iOS) | schermata |  | iOS app | iPhone | The People tab: the list column of a split view, with loading and error states and a refresh button. | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift::PeopleListScreen | `[{"at": "PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift:40", "has": "navigationBarTitle(Text(\"People In Space\"))"}]` |  |  |  |  |  |  |
| Person details (iOS) | schermata |  | iOS app | iPhone | The detail column: name, craft, photo, nationality and biography of the selected person. | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift::PersonDetailsScreen | `[{"at": "PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift:208", "has": "struct PersonDetailsScreen: View"}]` |  |  |  |  |  |  |
| ISS Position (iOS) | schermata |  | iOS app | iPhone | The ISS Position tab: the shared Compose content in a view controller, with the map supplied natively by MapKit. | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ISSPositionScreen.swift, PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/NativeISSMapView.swift, PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/NativeViewFactory.swift | `[{"at": "PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ISSPositionScreen.swift:15", "has": "Text(\"ISS Position\")"}]` |  |  |  |  |  |  |
| People In Space (desktop) | schermata |  | Desktop app | Desktop computer | The one window of the desktop app: the people list on the left, the details of the selected person on the right. | compose-desktop/src/main/kotlin/main.kt | `[{"at": "compose-desktop/src/main/kotlin/main.kt:89", "has": "title = \"People In Space\""}]` |  |  |  |  |  |  |
| People In Space (web) | schermata |  | Web app | Browser | The one page of the web app: the Astronauts list on the left, the details of the selected astronaut on the right. | compose-web/src/wasmJsMain/kotlin/Main.kt, compose-web/src/wasmJsMain/resources/index.html | `[{"at": "compose-web/src/wasmJsMain/kotlin/Main.kt:81", "has": "\"People In Space\""}]` |  |  |  |  |  |  |
| People in Space (Windows) | schermata |  | Windows app | Windows PC | The People section of the main page: crew list, the selected crew member's details, a Refresh button and an error bar. | windows/WinUiApp/MainPage.xaml::PeopleSection, windows/WinUiApp/PeopleInSpaceViewModel.cs | `[{"at": "windows/WinUiApp/MainPage.xaml:27", "has": "Text=\"People in Space\""}]` |  |  |  |  |  |  |
| International Space Station (Windows) | schermata |  | Windows app | Windows PC | The ISS section of the main page: the live coordinates of the station as text. | windows/WinUiApp/MainPage.xaml::IssSection, windows/WinUiApp/PeopleInSpaceViewModel.cs | `[{"at": "windows/WinUiApp/MainPage.xaml:92", "has": "International Space Station"}]` |  |  |  |  |  |  |
| People endpoints | servizio o API |  | Backend |  | The two routes that answer the people list: the live one from The Space Devs and a fixed list of three names. | backend/src/jvmMain/kotlin/Server.kt | `[{"at": "backend/src/jvmMain/kotlin/Server.kt:57", "has": "get(\"/astros.json\")"}, {"at": "backend/src/jvmMain/kotlin/Server.kt:82", "has": "get(\"/astros_local.json\")"}]` |  |  |  |  |  | GET /astros.json, GET /astros_local.json |
| ISS position endpoint | servizio o API |  | Backend |  | The route that relays the current position of the ISS. | backend/src/jvmMain/kotlin/Server.kt | `[{"at": "backend/src/jvmMain/kotlin/Server.kt:70", "has": "get(\"/iss-now.json\")"}]` |  |  |  |  |  | GET /iss-now.json |
| API docs | schermata |  | Backend | Browser | The Swagger UI page of the PeopleinSpace API that the backend serves at /docs. | backend/src/jvmMain/kotlin/Server.kt | `[{"at": "backend/src/jvmMain/kotlin/Server.kt:53", "has": "swaggerUI(\"/docs\")"}]` |  |  |  |  |  | GET /docs |
| Space Devs people repository | funzionalità |  | Backend |  | The backend's source of the people list: two calls to The Space Devs, the result kept in memory for an hour, a snapshot in the source as fallback. | backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt, backend/src/jvmMain/kotlin/PeopleData.kt | `[{"at": "backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt:41", "has": "class SpaceDevsPeopleRepository("}, {"at": "backend/src/jvmMain/kotlin/PeopleData.kt:5", "has": "val currentPeopleInSpace"}]` |  |  |  |  |  |  |
| get-people-in-space tool | servizio o API |  | MCP server |  | The one MCP tool: it answers the names of the people in space from the shared repository. | mcp-server/src/main/kotlin/server.kt::configureServer | `[{"at": "mcp-server/src/main/kotlin/server.kt:40", "has": "name = \"get-people-in-space\""}]` |  |  |  |  |  |  |
| People repository | funzionalità |  | Common module |  | The single repository of the shared code: it refreshes the local cache from the network at start and on request, exposes the cached people as a flow and polls the ISS position. | common/src/commonMain/kotlin/dev/johnoreilly/common/repository | `[{"at": "common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt:37", "has": "class PeopleInSpaceRepository("}]` |  |  |  |  |  |  |
| Remote API clients | funzionalità |  | Common module |  | The Ktor clients of the shared code: PeopleInSpaceApi (the backend's people list and wheretheiss.at) and AstroviewerApi (the predicted orbit). | common/src/commonMain/kotlin/dev/johnoreilly/common/remote | `[{"at": "common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:26", "has": "class PeopleInSpaceApi"}, {"at": "common/src/commonMain/kotlin/dev/johnoreilly/common/remote/AstroviewerApi.kt:18", "has": "class AstroviewerApi"}]` |  |  |  |  |  |  |
| View models | funzionalità |  | Common module |  | The shared view models (people list, ISS position) of the Android, iOS and shared Compose screens, and the projection of the repository's flows into one UI state. | common/src/commonMain/kotlin/dev/johnoreilly/common/viewmodel, common/src/nonWindowsMain/kotlin/dev/johnoreilly/common/viewmodel | `[{"at": "common/src/nonWindowsMain/kotlin/dev/johnoreilly/common/viewmodel/PersonListViewModel.kt:13", "has": "class PersonListViewModel"}]` |  |  |  |  |  |  |
| ISS position content | schermata |  | Common module | Android phone, iPhone | The shared Compose Multiplatform content of the ISS position screens: the latitude and longitude card and a map that each platform supplies (osmdroid on Android, MapKit on iOS, nothing on JVM and Wasm). | common/src/nonWindowsMain/kotlin/dev/johnoreilly/common/ui, common/src/androidMain/kotlin/dev/johnoreilly/common/ui, common/src/iOSMain/kotlin/com/surrus/common/ui, common/src/jvmMain/kotlin/dev/johnoreilly/commom/ui, common/src/wasmJsMain/kotlin/com/surrus/common/ui | `[{"at": "common/src/nonWindowsMain/kotlin/dev/johnoreilly/common/ui/ISSPositionContent.kt:45", "has": "ISS Current Location"}]` |  |  |  |  |  |  |
| Windows client | funzionalità |  | Common module |  | PeopleInSpaceClient, the self-contained entry of the shared data layer for Windows (MinGW), exported through the NuGet package: it owns its HTTP client, SQLite driver and repository, without Koin. | common/src/mingwX64Main | `[{"at": "common/src/mingwX64Main/kotlin/dev/johnoreilly/common/windows/PeopleInSpaceClient.kt:35", "has": "class PeopleInSpaceClient("}]` |  |  |  |  |  |  |
| Person | entità |  | People cache | People cache | A person in space: name, craft, photo URL, biography and nationality; the class Assignment in code, the table People in the cache. | db/src/commonMain/sqldelight/com/dev/johnoreilly/peopleinspace/PeopleInSpace.sq, common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt::Assignment, store:peopleinspace-v3.db/People | `[{"at": "db/src/commonMain/sqldelight/com/dev/johnoreilly/peopleinspace/PeopleInSpace.sq:1", "has": "CREATE TABLE IF NOT EXISTS People("}, {"at": "common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:14", "has": "data class Assignment("}]` |  |  |  |  |  |  |

## 4. Flows

### People list display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, People In Space (Android), People In Space (iOS), People in Space (Wear OS), People In Space (desktop), People In Space (web), People in Space (Windows), View models, Windows client, People repository, Person |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | People In Space (Android) | opening the app, or the People item of the navigation bar |
| controllo dell'interfaccia | People In Space (iOS) | opening the app, or the People tab |
| controllo dell'interfaccia | People in Space (Wear OS) | opening the watch app |
| controllo dell'interfaccia | People In Space (desktop) | opening the desktop app |
| controllo dell'interfaccia | People In Space (web) | opening the page |
| controllo dell'interfaccia | People in Space (Windows) | opening the app, or the People item of the navigation bar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | People In Space (Android) | the people with photo, craft and nationality, or a loading or error state |
| valore mostrato | People In Space (iOS) | the people with photo, craft and nationality, or a loading or error state |
| valore mostrato | People in Space (Wear OS) | the people with photo and craft |
| valore mostrato | People In Space (desktop) | the people with photo, craft and nationality |
| valore mostrato | People In Space (web) | the people with photo, craft and nationality |
| valore mostrato | People in Space (Windows) | the people sorted by name, with photo and craft |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | People In Space (Android) | opening of the app or of the People destination | usa | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/ui/PeopleInSpaceApp.kt:80 | PersonListRoute |
| 2 | View models | People In Space (Android) | people list state | legge | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/personlist/PersonListScreen.kt:65 | viewModel.uiState.collectAsStateWithLifecycle() |
| 3 | User | People In Space (iOS) | opening of the app or of the People tab | usa | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift:8 | PeopleListScreen() |
| 4 | View models | People In Space (iOS) | people list state | legge | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift:77 | Observing(viewModel.uiState) |
| 5 | People repository | View models | cached people, sync state and last error, combined into one state | legge | common/src/nonWindowsMain/kotlin/dev/johnoreilly/common/viewmodel/PersonListViewModel.kt:17 | peopleInSpaceRepository.personListUiState() |
| 6 | User | People in Space (Wear OS) | opening of the watch app | usa | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/PeopleInSpaceApp.kt:22 | startDestination = Screen.PersonList.route |
| 7 | People repository | People in Space (Wear OS) | cached people | legge | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/list/PersonListViewModel.kt:12 | peopleInSpaceRepository.fetchPeopleAsFlow() |
| 8 | User | People In Space (desktop) | opening of the desktop app | usa | compose-desktop/src/main/kotlin/main.kt:86 | Window( |
| 9 | People repository | People In Space (desktop) | cached people | legge | compose-desktop/src/main/kotlin/main.kt:79 | fetchPeopleAsFlow().collectAsState |
| 10 | User | People In Space (web) | opening of the page | usa | compose-web/src/wasmJsMain/kotlin/Main.kt:62 | ComposeViewport( |
| 11 | People repository | People In Space (web) | cached people | legge | compose-web/src/wasmJsMain/kotlin/Main.kt:64 | fetchPeopleAsFlow().collectAsState |
| 12 | User | People in Space (Windows) | opening of the app or of the People item | usa | windows/WinUiApp/MainPage.xaml:13 | Tag="people" IsSelected="True" |
| 13 | Windows client | People in Space (Windows) | people list state | legge | windows/WinUiApp/PeopleInSpaceViewModel.cs:79 | _client.PeopleState |
| 14 | People repository | Windows client | cached people, sync state and last error, combined into one state | legge | common/src/mingwX64Main/kotlin/dev/johnoreilly/common/windows/PeopleInSpaceClient.kt:62 | repository.personListUiState() |
| 15 | Person | People repository | rows of the People table, as a flow | legge | common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt:75 | peopleInSpaceQueries.selectAll( |

### People synchronisation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | User, People In Space (Android), People in Space (Windows), View models, Windows client, People repository, Remote API clients, People endpoints, Space Devs people repository, The Space Devs API, Person, Local app data folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | People repository | the init block of the repository, the first time a client resolves it |
| controllo dell'interfaccia | People In Space (Android) | pull to refresh on the list |
| controllo dell'interfaccia | People in Space (Windows) | the Refresh button, or Retry on the error bar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Local app data folder | the database file of the Windows app |
| cambio di stato | Person | the People table replaced by the fresh list; on a failure the old rows stay and the error is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows client | Local app data folder | the database file peopleinspace-v3.db, in the folder the Windows app passes | scrive | common/src/mingwX64Main/kotlin/dev/johnoreilly/common/windows/PeopleInSpaceClient.kt:48 | basePath = databaseDirectory(storageDirectory) |
| 2 | User | People In Space (Android) | pull to refresh | usa | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/personlist/PersonListScreen.kt:152 | pullRefresh(refreshState) |
| 3 | People In Space (Android) | View models | refresh request | chiama | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/personlist/PersonListScreen.kt:68 | viewModel.refresh() |
| 4 | View models | People repository | refresh request | chiama | common/src/nonWindowsMain/kotlin/dev/johnoreilly/common/viewmodel/PersonListViewModel.kt:22 | peopleInSpaceRepository.fetchAndStorePeople() |
| 5 | User | People in Space (Windows) | Refresh button, or Retry on the error bar | usa | windows/WinUiApp/MainPage.xaml:30 | ViewModel.RefreshCommand |
| 6 | People in Space (Windows) | Windows client | refresh request | chiama | windows/WinUiApp/PeopleInSpaceViewModel.cs:70 | _client.RefreshAsync |
| 7 | Windows client | People repository | refresh request | chiama | common/src/mingwX64Main/kotlin/dev/johnoreilly/common/windows/PeopleInSpaceClient.kt:71 | repository.fetchAndStorePeople() |
| 8 | People repository | Remote API clients | request of the people list | chiama | common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt:96 | peopleInSpaceApi.fetchPeople() |
| 9 | Remote API clients | People endpoints | GET /astros.json on the deployed backend | chiama | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:30 | $baseUrl/astros.json |
| 10 | People endpoints | Space Devs people repository | current people, from the hourly cache | chiama | backend/src/jvmMain/kotlin/Server.kt:58 | peopleRepository.currentPeople() |
| 11 | Space Devs people repository | The Space Devs API | astronauts in space, then the active space stations | chiama | backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt:71 | $baseUrl/astronaut/ |
| 12 | People repository | Person | all rows deleted, then one row per person | scrive | common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt:103 | peopleInSpaceQueries.insertItem( |

### Person details display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, People In Space (Android), Person details (Android), View models, People in Space (Wear OS), Person details (Wear OS), People repository, People In Space (iOS), Person details (iOS), People In Space (desktop), People In Space (web), People in Space (Windows), Person |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | People In Space (Android) | tap on a person's card |
| controllo dell'interfaccia | People in Space (Wear OS) | tap on a person's card |
| controllo dell'interfaccia | People In Space (iOS) | tap on a person's row |
| controllo dell'interfaccia | People In Space (desktop) | click on a person's card |
| controllo dell'interfaccia | People In Space (web) | click on a person's row |
| controllo dell'interfaccia | People in Space (Windows) | selection of a row of the crew list |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Person details (Android) | photo, craft, nationality and biography of the person |
| valore mostrato | Person details (Wear OS) | photo, name, craft, nationality and biography of the person |
| valore mostrato | Person details (iOS) | name, craft, photo, nationality and biography of the person |
| valore mostrato | People In Space (desktop) | the details pane of the selected person |
| valore mostrato | People In Space (web) | the details pane of the selected astronaut |
| valore mostrato | People in Space (Windows) | the crew member pane: picture, name, craft, nationality and biography |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | People In Space (Android) | tap on a person | usa | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/personlist/PersonListScreen.kt:207 | clickable(onClick = { personSelected(person) }) |
| 2 | People In Space (Android) | Person details (Android) | name of the person | attiva | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/ui/PeopleInSpaceApp.kt:82 | navigator.navigateTo(ListDetailPaneScaffoldRole.Detail, person.name) |
| 3 | View models | Person details (Android) | the person, looked up by name in the list state | legge | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/persondetails/PersonDetailsScreen.kt:49 | viewModel.uiState.collectAsStateWithLifecycle() |
| 4 | People repository | View models | cached people | legge | common/src/nonWindowsMain/kotlin/dev/johnoreilly/common/viewmodel/PersonListViewModel.kt:17 | peopleInSpaceRepository.personListUiState() |
| 5 | User | People in Space (Wear OS) | tap on a person | usa | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/list/PersonListScreen.kt:129 | onClick = { personSelected(person) } |
| 6 | People in Space (Wear OS) | Person details (Wear OS) | name of the person, in the navigation route | attiva | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/PeopleInSpaceApp.kt:31 | navController.navigate(Screen.PersonDetails.route |
| 7 | People repository | Person details (Wear OS) | the person, found by name among the cached people | legge | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/person/PersonDetailsViewModel.kt:14 | peopleInSpaceRepository.fetchPeopleAsFlow().map |
| 8 | User | People In Space (iOS) | tap on a person | usa | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift:116 | NavigationLink(value: person) |
| 9 | People In Space (iOS) | Person details (iOS) | the selected person | attiva | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift:54 | PersonDetailsScreen(person: selectedPerson) |
| 10 | User | People In Space (desktop) | click on a person | usa | compose-desktop/src/main/kotlin/main.kt:192 | clickable(onClick = { personSelected(person) }) |
| 11 | User | People In Space (web) | click on a person | usa | compose-web/src/wasmJsMain/kotlin/Main.kt:207 | clickable(onClick = { personSelected(person) }) |
| 12 | User | People in Space (Windows) | selection of a row of the list | usa | windows/WinUiApp/MainPage.xaml:49 | ViewModel.SelectedPerson, Mode=TwoWay |
| 13 | Person | People repository | rows of the People table, as a flow | legge | common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt:75 | peopleInSpaceQueries.selectAll( |

### ISS position display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, ISS Position (Android), ISS Position (iOS), ISS position content, View models, ISS Map (Wear OS), International Space Station (Windows), Windows client, People repository, Remote API clients, Where the ISS At API, OpenStreetMap, Apple Maps, Map tile cache, Android app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | ISS Position (Android) | the ISS Position item of the navigation bar |
| controllo dell'interfaccia | ISS Position (iOS) | the ISS Position tab |
| controllo dell'interfaccia | ISS Map (Wear OS) | the ISS Map edge button of the people list |
| controllo dell'interfaccia | International Space Station (Windows) | the ISS item of the navigation bar; the Windows client polls from its creation |
| orario | People repository | a new request 10 seconds after the last one (POLL_INTERVAL), for as long as a screen collects the flow (on Windows as long as the client lives) |
| avvio di un processo | Android app | the start of the app process, which sets the tile cache folder |
| evento del sistema operativo | ISS Map (Wear OS) | the deep link peopleinspace://peopleinspace.dev/issMap, which no code of the project opens |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | ISS Position (Android) | latitude and longitude, and a marker on an OpenStreetMap map |
| valore mostrato | ISS Position (iOS) | latitude and longitude, and a pin on an Apple map |
| valore mostrato | ISS Map (Wear OS) | a map centred on the station with a marker |
| cambio di stato | Map tile cache | the tile folder of the phone or of the watch |
| valore mostrato | International Space Station (Windows) | the coordinates as text |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | ISS Position (Android) | ISS Position item of the navigation bar | usa | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/ui/PeopleInSpaceApp.kt:100 | ISSPositionRoute() |
| 2 | ISS Position (Android) | ISS position content | the shared view model of the position | chiama | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/issposition/ISSPositionScreen.kt:32 | ISSPositionContent(viewModel) |
| 3 | User | ISS Position (iOS) | ISS Position tab | usa | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift:12 | ISSPositionScreen() |
| 4 | ISS Position (iOS) | ISS position content | the shared view model and the native view factory | chiama | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ISSPositionScreen.swift:25 | ui.ISSPositionContentViewController( |
| 5 | View models | ISS position content | latitude and longitude | legge | common/src/nonWindowsMain/kotlin/dev/johnoreilly/common/ui/ISSPositionContent.kt:31 | viewModel.position.collectAsStateWithLifecycle() |
| 6 | People repository | View models | stream of positions | legge | common/src/nonWindowsMain/kotlin/dev/johnoreilly/common/viewmodel/ISSPositionViewModel.kt:17 | peopleInSpaceRepository.pollISSPosition() |
| 7 | ISS position content | OpenStreetMap | map tiles around the position, on Android | usa | common/src/androidMain/kotlin/dev/johnoreilly/common/ui/ISSMapView.android.kt:42 | OpenStreetMap( |
| 8 | ISS position content | ISS Position (iOS) | request of the native map view, on iOS | chiama | common/src/iOSMain/kotlin/com/surrus/common/ui/ISSMapView.ios.kt:31 | factory.createISSMapView(viewModel) |
| 9 | View models | ISS Position (iOS) | latitude and longitude for the native map pin | legge | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/NativeISSMapView.swift:10 | Observing(viewModel.position) |
| 10 | ISS Position (iOS) | Apple Maps | map region and pin of the position | usa | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/NativeISSMapView.swift:19 | Map(coordinateRegion: regionBinding |
| 11 | User | ISS Map (Wear OS) | ISS Map edge button of the list | usa | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/PeopleInSpaceApp.kt:34 | navController.navigate(Screen.IssMap.route) |
| 12 | People repository | ISS Map (Wear OS) | stream of positions | legge | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/map/MapViewModel.kt:12 | peopleInSpaceRepository.pollISSPosition() |
| 13 | ISS Map (Wear OS) | OpenStreetMap | map tiles around the position | usa | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/map/IssMap.kt:63 | setTileSource(TileSourceFactory.MAPNIK) |
| 14 | Android app | Map tile cache | the folder, created at start and set as the tile cache of the map library | scrive | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/PeopleInSpaceApplication.kt:26 | File(cacheDir, "osm") |
| 15 | ISS Map (Wear OS) | Map tile cache | downloaded tiles, up to 50 MB | scrive | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/map/IssMap.kt:55 | osmdroidTileCache |
| 16 | User | International Space Station (Windows) | ISS item of the navigation bar | usa | windows/WinUiApp/MainPage.xaml:14 | Tag="iss" |
| 17 | Windows client | International Space Station (Windows) | position state | legge | windows/WinUiApp/PeopleInSpaceViewModel.cs:108 | _client.IssState |
| 18 | People repository | Windows client | stream of positions | legge | common/src/mingwX64Main/kotlin/dev/johnoreilly/common/windows/PeopleInSpaceClient.kt:66 | repository.issPositionUiState() |
| 19 | People repository | Remote API clients | request of the current position, every 10 seconds | chiama | common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt:130 | peopleInSpaceApi.fetchISSPosition() |
| 20 | Remote API clients | Where the ISS At API | GET /v1/satellites/25544 | chiama | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:31 | $baseIssPositionUrl/v1/satellites/25544 |

### Astronaut text share

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Person details (iOS), iPhone |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Person details (iOS) | the share button of the toolbar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | iPhone | the share sheet of iOS with the text |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Person details (iOS) | tap on the share button | usa | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift:375 | ShareLink(item: shareText) |
| 2 | Person details (iOS) | iPhone | a line of text with the name, craft and nationality, for the share sheet | trasferisce | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift:213 | let shareText |

### ISS position relay by the backend

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | ISS position endpoint, Remote API clients, Where the ISS At API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | ISS position endpoint | GET /iss-now.json |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | ISS position endpoint | latitude and longitude as JSON |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | ISS position endpoint | Remote API clients | request of the current position | chiama | backend/src/jvmMain/kotlin/Server.kt:71 | peopleInSpaceApi.fetchISSPosition() |
| 2 | Remote API clients | Where the ISS At API | GET /v1/satellites/25544 | chiama | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:31 | $baseIssPositionUrl/v1/satellites/25544 |

### API docs display

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, API docs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API docs | GET /docs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | API docs | the Swagger UI of the PeopleinSpace API, with the described routes /astros.json and /iss-now.json |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | API docs | opening of /docs in a browser | usa | backend/src/jvmMain/kotlin/Server.kt:53 | swaggerUI("/docs") |

### People widget update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | User, People in Space widget, People repository, Person, People In Space (Android) |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | People in Space widget | the APPWIDGET_UPDATE broadcast the home screen sends to PeopleInSpaceWidgetReceiver |
| controllo dell'interfaccia | People in Space widget | a tap on the widget |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | People in Space widget | the names of the people in space under the title People in Space |
| valore mostrato | People In Space (Android) | the app opened by a tap on the widget |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | People repository | People in Space widget | the first value of the cached people | legge | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/PeopleInSpaceWidget.kt:41 | repository.fetchPeopleAsFlow().first() |
| 2 | Person | People repository | rows of the People table, as a flow | legge | common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt:75 | peopleInSpaceQueries.selectAll( |
| 3 | User | People in Space widget | tap on the widget | usa | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/PeopleInSpaceWidget.kt:47 | .clickable( |
| 4 | People in Space widget | People In Space (Android) | start of the main activity | attiva | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/PeopleInSpaceWidget.kt:48 | actionStartActivity<MainActivity>() |

### ISS map widget update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | User, ISS Map widget, People repository, Remote API clients, Where the ISS At API, OpenStreetMap, Map library preferences, People In Space (Android) |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | ISS Map widget | updatePeriodMillis 10000 of iss_widget_info.xml, delivered as the APPWIDGET_UPDATE broadcast to ISSMapWidgetReceiver |
| controllo dell'interfaccia | ISS Map widget | a tap on the widget |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | ISS Map widget | a map image with the station marker |
| valore mostrato | People In Space (Android) | the app opened by a tap on the widget |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | People repository | ISS Map widget | the first position of the poll | legge | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/Fetch.kt:28 | repository.pollISSPosition().first() |
| 2 | People repository | Remote API clients | request of the current position | chiama | common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt:130 | peopleInSpaceApi.fetchISSPosition() |
| 3 | Remote API clients | Where the ISS At API | GET /v1/satellites/25544 | chiama | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:31 | $baseIssPositionUrl/v1/satellites/25544 |
| 4 | ISS Map widget | OpenStreetMap | map tiles for the snapshot | usa | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/Fetch.kt:47 | TileSourceFactory.DEFAULT_TILE_SOURCE |
| 5 | Map library preferences | ISS Map widget | settings of the map library | legge | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/Fetch.kt:52 | getSharedPreferences("osmdroid" |
| 6 | User | ISS Map widget | tap on the widget | usa | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/ISSMapWidget.kt:34 | clickable( |
| 7 | ISS Map widget | People In Space (Android) | start of the main activity | attiva | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/ISSMapWidget.kt:35 | actionStartActivity<MainActivity>() |

### ISS orbit widget update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | ISS Map (RC) widget, Remote Compose test screen, People repository, Remote API clients, Astroviewer, OpenStreetMap, Map library preferences |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | ISS Map (RC) widget | updatePeriodMillis 86400000 of rc_peopleinspace_info.xml, delivered as the APPWIDGET_UPDATE broadcast, from Android API 36 |
| comando | Remote Compose test screen | the exported debug activity started by hand from a tool: no screen and no launcher entry opens it |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | ISS Map (RC) widget | a Remote Compose document with the map, the orbit from five minutes ago to fifteen minutes ahead and the moving station |
| valore mostrato | Remote Compose test screen | the same card as a preview |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | People repository | ISS Map (RC) widget | predicted orbit points | legge | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/remotecompose/PeopleInSpaceWidgetReceiver.kt:42 | repository.fetchISSFuturePosition() |
| 2 | People repository | Remote Compose test screen | predicted orbit points | legge | app/src/debug/java/dev/johnoreilly/peopleinspace/peopleinspace/remotecompose/RemoteComposeTestActivity.kt:56 | repository.fetchISSFuturePosition() |
| 3 | People repository | Remote API clients | request of the predicted orbit | chiama | common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt:123 | astroviewerApi.fetchISSFuturePositions() |
| 4 | Remote API clients | Astroviewer | GET /iss/ws/orbit.php?sat=25544 | chiama | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/AstroviewerApi.kt:21 | $baseUrl/orbit.php?sat=25544 |
| 5 | ISS Map (RC) widget | OpenStreetMap | map tiles for the area of the orbit | usa | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/remotecompose/util/GeoUtils.kt:126 | TileSourceFactory.DEFAULT_TILE_SOURCE |
| 6 | Map library preferences | ISS Map (RC) widget | settings of the map library | legge | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/remotecompose/util/GeoUtils.kt:123 | getSharedPreferences("osmdroid" |
| 7 | Remote Compose test screen | ISS Map (RC) widget | orbit points, for the same map image and card | chiama | app/src/debug/java/dev/johnoreilly/peopleinspace/peopleinspace/remotecompose/RemoteComposeTestActivity.kt:55 | fetchMapBitmapInRange( |

### People tile display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | User, People in Space tile, People repository, Person, Person details (Wear OS), People in Space (Wear OS) |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | People in Space tile | a tile request from the watch, bound through BIND_TILE_PROVIDER |
| controllo dell'interfaccia | People in Space tile | a tap on a person's button or on the Home edge button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | People in Space tile | a button for each of the first four people (six on a large screen) and the Home edge button |
| valore mostrato | Person details (Wear OS) | the details screen opened by the deep link of the person's button |
| valore mostrato | People in Space (Wear OS) | the list opened by the deep link of the Home edge button |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | People repository | People in Space tile | the first value of the cached people | legge | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/tile/PeopleInSpaceTile.kt:34 | repository.fetchPeopleAsFlow().first() |
| 2 | Person | People repository | rows of the People table, as a flow | legge | common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt:75 | peopleInSpaceQueries.selectAll( |
| 3 | User | People in Space tile | tap on a person's button or on the edge button | usa | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/tile/PeopleInSpaceList.kt:127 | personIntent(person, context) |
| 4 | People in Space tile | Person details (Wear OS) | deep link peopleinspace://peopleinspace.dev/personList/ with the person's name between braces | attiva | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/tile/PeopleInSpaceList.kt:176 | DEEPLINK_URI + "personList/{ |
| 5 | People in Space tile | People in Space (Wear OS) | deep link peopleinspace://peopleinspace.dev/personList | attiva | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/tile/PeopleInSpaceList.kt:190 | ${DEEPLINK_URI}personList |

### People list for an assistant

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | MCP client, get-people-in-space tool, People repository, Person |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | get-people-in-space tool | the MCP tool get-people-in-space, called over standard input and output or over SSE |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | MCP client | one text content per person, with the name |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | MCP client | get-people-in-space tool | call of the tool get-people-in-space | chiama | mcp-server/src/main/kotlin/server.kt:39 | server.addTool( |
| 2 | People repository | get-people-in-space tool | the first value of the cached people | legge | mcp-server/src/main/kotlin/server.kt:43 | peopleInSpaceRepository.fetchPeopleAsFlow().first() |
| 3 | Person | People repository | rows of the People table, as a flow | legge | common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt:75 | peopleInSpaceQueries.selectAll( |

### People list copies

| field | value |
| --- | --- |
| area | funzioni principali |
| types | dati |
| nodes | The Space Devs API, Space Devs people repository, Person |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Space Devs people repository | a refresh of the backend's cache, at most once an hour |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Person | each device keeps the list it fetched last, until its next synchronisation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | The Space Devs API | Space Devs people repository | the people in space, kept in the backend's memory for an hour (and as a dated snapshot in PeopleData.kt) | stessa informazione | backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt:58 | cached = fetchPeople() |
| 2 | Space Devs people repository | Person | the people in space, copied to the People table of every device | stessa informazione | db/src/commonMain/sqldelight/com/dev/johnoreilly/peopleinspace/PeopleInSpace.sq:10 | INSERT OR REPLACE INTO People |

### Android build and test

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Android app, People In Space (Android), ISS Position (Android) |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a pull request, or a push to main (android.yml) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Android app | the debug APK built and tested, a screenshot of the list as an artifact |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Android app | debug build | attiva | .github/workflows/android.yml:33 | ./gradlew :app:assembleDebug |
| 2 | Github Actions | Android app | unit tests on the JVM with Robolectric | attiva | .github/workflows/android.yml:36 | ./gradlew :app:test |
| 3 | Github Actions | ISS Position (Android) | Maestro flow on an emulator, which opens this destination too | attiva | maestro/PeopleInSpace.flow:9 | tapOn: "ISS Position" |
| 4 | Github Actions | People In Space (Android) | Maestro flow on an emulator | attiva | .github/workflows/android.yml:89 | maestro test --debug-output maestro-debug |

### Wear OS build and test

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Wear OS app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a pull request, or a push to main (wearos.yml) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Wear OS app | the debug build and its test results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Wear OS app | debug build | attiva | .github/workflows/wearos.yml:33 | ./gradlew :wearApp:assembleDebug |
| 2 | Github Actions | Wear OS app | Compose tests on the JVM with Robolectric | attiva | .github/workflows/wearos.yml:37 | ./gradlew :wearApp:testDebugUnitTest |

### iOS build and test

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Common module, iOS app, People In Space (iOS), ISS Position (iOS) |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a pull request, a push to main, or a start by hand (ios.yml) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | iOS app | the simulator build tested, a screenshot of the list as an artifact |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Common module | shared tests on an iOS simulator | attiva | .github/workflows/ios.yml:39 | ./gradlew :common:iosSimulatorArm64Test |
| 2 | Github Actions | iOS app | debug build for the simulator | attiva | .github/workflows/ios.yml:49 | xcodebuild -workspace |
| 3 | iOS app | Common module | Swift export of the shared code, run by the Xcode build phase | usa | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI.xcodeproj/project.pbxproj:276 | ./gradlew :ios-export:embedSwiftExportForXcode |
| 4 | Github Actions | ISS Position (iOS) | Maestro flow on a simulator, which opens this tab too | attiva | maestro/PeopleInSpace.flow:9 | tapOn: "ISS Position" |
| 5 | Github Actions | People In Space (iOS) | Maestro flow on a simulator | attiva | .github/workflows/ios.yml:78 | maestro --device "$UDID" test |

### Web build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a pull request, or a push to main (web.yml) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Web app | the web app assembled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Web app | assembly of the Wasm app | attiva | .github/workflows/web.yml:33 | ./gradlew :compose-web:assemble |

### Windows build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Windows client, Windows app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a pull request, or a push to main (windows.yml) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Windows app | the NuGet package and the WinUI build output as artifacts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Windows client | native library and C# bindings packed as the NuGet package PeopleInSpace.Kotlin | attiva | .github/workflows/windows.yml:57 | :common:packNuget |
| 2 | Windows app | Windows client | the package PeopleInSpace.Kotlin from the local feed | usa | windows/WinUiApp/PeopleInSpace.Windows.WinUiApp.csproj:19 | PackageReference Include="PeopleInSpace.Kotlin" |
| 3 | Github Actions | Windows app | restore and release build of the WinUI solution | attiva | .github/workflows/windows.yml:72 | dotnet build windows\PeopleInSpace.Windows.sln |

### Shared UI tests

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, ISS position content, View models |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a pull request, or a push to main or master (compose-ui-tests.yml) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | ISS position content | the test report published on the pull request |
| evento emesso | View models | UiStateFlowsTest run and reported under the same *Ui* filter |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | ISS position content | Compose Multiplatform UI tests on the JVM | attiva | .github/workflows/compose-ui-tests.yml:46 | ./gradlew :common:jvmTest --tests |
| 2 | Github Actions | View models | UI state flow tests matched by --tests "*Ui*" | attiva | common/src/commonTest/kotlin/dev/johnoreilly/common/viewmodel/UiStateFlowsTest.kt:25 | class UiStateFlowsTest |

### Web publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Web app, Github Pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Github Actions | workflow_dispatch: the workflow Build and Publish Web started by hand |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Github Pages | the gh-pages branch holds the new build |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Web app | production build of the Wasm app | attiva | .github/workflows/build-and-publish-web.yml:29 | ./gradlew :compose-web:wasmJsBrowserDistribution |
| 2 | Web app | Github Pages | the built site, pushed to the gh-pages branch | trasferisce | .github/workflows/build-and-publish-web.yml:42 | folder: compose-web/build/dist/wasmJs/productionExecutable |

### Backend deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Backend, Google App Engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Backend | ./gradlew :backend:shadowJar, then gcloud app deploy with the app.yaml, by hand (README.md:136) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Google App Engine | the service default runs the new jar on Java 21 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Backend | Google App Engine | the fat jar backend-all.jar with its app.yaml | trasferisce | backend/src/jvmMain/appengine/app.yaml:4 | java -Xmx64m -jar backend-all.jar |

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
| gradle-root | . | settings.gradle.kts |
| gradle-project | app | app/build.gradle.kts |
| gradle-project | wearApp | wearApp/build.gradle.kts |
| gradle-project | compose-desktop | compose-desktop/build.gradle.kts |
| gradle-project | compose-web | compose-web/build.gradle.kts |
| gradle-project | common | common/build.gradle.kts |
| gradle-project | db | db/build.gradle.kts |
| gradle-project | ios-export | ios-export/build.gradle.kts |
| gradle-project | backend | backend/build.gradle.kts |
| gradle-project | mcp-server | mcp-server/build.gradle.kts |
| xcode-project | PeopleInSpaceSwiftUI | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI.xcodeproj/project.pbxproj |
| dotnet-project | windows/WinUiApp | windows/WinUiApp/PeopleInSpace.Windows.WinUiApp.csproj |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | aggregates | languages | toolchains | technologies | start | test | description | targets | solution |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PeopleInSpace | support | workspace |  | no | . | gradle | settings.gradle.kts | kotlin-js-store/wasm/yarn.lock | :app, :wearApp, :compose-desktop, :compose-web, :common, :db, :ios-export, :backend, :mcp-server | kotlin | `[{"tool": "gradle", "version": "9.6.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties"}, {"tool": "kotlin", "version": "2.5.0-Beta2", "declared_in": "gradle/libs.versions.toml"}, {"tool": "android gradle plugin", "version": "9.5.1", "declared_in": "gradle/libs.versions.toml"}]` | gradle, yarn |  |  | Root Gradle project that includes the Kotlin Multiplatform clients, the shared modules, the backend and the MCP server. |  |  |
| :app | module | app | android | yes | app | gradle | app/build.gradle.kts |  |  | kotlin, markup | `[{"tool": "java", "version": "17", "declared_in": "app/build.gradle.kts"}, {"tool": "android sdk", "version": "compileSdk 37, minSdk 24, targetSdk 36", "declared_in": "gradle/libs.versions.toml"}]` | android, jetpack-compose, material3, androidx-navigation-compose, androidx-lifecycle, glance, remote-compose, osmdroid, kotlinx-serialization, koin, coil, ktor, junit, robolectric, maestro, gradle | `{"command": "./gradlew :app:installDebug", "declared_in": "README.md"}` | `{"command": "./gradlew :app:test", "declared_in": ".github/workflows/android.yml"}` | Android app in Jetpack Compose that shows the people in space and the position of the ISS, with widgets. |  |  |
| :wearApp | module | app | android | yes | wearApp | gradle | wearApp/build.gradle.kts |  |  | kotlin, markup | `[{"tool": "java", "version": "17", "declared_in": "wearApp/build.gradle.kts"}, {"tool": "android sdk", "version": "compileSdk 37, minSdk 26, targetSdk 33", "declared_in": "gradle/libs.versions.toml"}]` | android, compose-for-wear-os, jetpack-compose, wear-tiles, protolayout, horologist, osmdroid, koin, coil, ktor, okhttp, junit, robolectric, gradle | `{"command": "./gradlew :wearApp:installDebug", "declared_in": "README.md"}` | `{"command": "./gradlew :wearApp:testDebugUnitTest", "declared_in": ".github/workflows/wearos.yml"}` | Wear OS app in Compose for Wear OS that shows the people in space, the ISS map and tiles. |  |  |
| :compose-desktop | module | app | desktop | yes | compose-desktop | gradle | compose-desktop/build.gradle.kts |  |  | kotlin |  | compose-multiplatform, coil, ktor, gradle | `{"command": "./gradlew :compose-desktop:run", "declared_in": "README.md"}` |  | Compose Multiplatform desktop app that shows the people in space and the ISS position. |  |  |
| :compose-web | module | app | web | yes | compose-web | gradle | compose-web/build.gradle.kts | kotlin-js-store/wasm/yarn.lock |  | kotlin, markup, javascript |  | kotlin-multiplatform, kotlin-wasm, compose-multiplatform, kotlinx-serialization, coil, ktor, webpack, yarn, gradle | `{"command": "./gradlew :compose-web:wasmJsBrowserDevelopmentRun", "declared_in": "README.md", "port": null}` |  | Compose Multiplatform web app compiled to Kotlin/Wasm that shows the people in space in the browser. |  |  |
| :common | module | library |  | no | common | gradle | common/build.gradle.kts |  |  | kotlin, markup | `[{"tool": "java", "version": "17", "declared_in": "common/build.gradle.kts"}, {"tool": "android sdk", "version": "compileSdk 37, minSdk 24", "declared_in": "common/build.gradle.kts"}]` | kotlin-multiplatform, android, kotlin-wasm, compose-multiplatform, androidx-lifecycle, kotlinx-coroutines, kotlinx-serialization, ktor, koin, sqldelight, osmdroid, kermit, slf4j, swift-export, kotlin-native-nuget, kotlin-test, gradle |  | `{"command": "./gradlew :common:jvmTest", "declared_in": "README.md"}` | Shared Kotlin Multiplatform module with the API client, the repository, the view models and shared Compose UI used by every client. | iosArm64, iosSimulatorArm64, mingwX64, android, jvm, wasmJs |  |
| :db | module | library |  | no | db | gradle | db/build.gradle.kts |  |  | kotlin, sql | `[{"tool": "java", "version": "17", "declared_in": "db/build.gradle.kts"}, {"tool": "android sdk", "version": "compileSdk 37, minSdk 24", "declared_in": "db/build.gradle.kts"}]` | kotlin-multiplatform, android, kotlin-wasm, sqldelight, sqlite, sql.js, webpack, gradle |  |  | Kotlin Multiplatform SQLDelight database module that caches the people and positions on each platform. | iosArm64, iosSimulatorArm64, mingwX64, jvm, android, wasmJs |  |
| :ios-export | support | config |  | no | ios-export | gradle | ios-export/build.gradle.kts |  |  | kotlin |  | kotlin-multiplatform, swift-export, gradle |  |  | Build file with no code that exports :common to Swift as the Shared module of the iOS app. | iosArm64, iosSimulatorArm64 |  |
| :backend | module | service |  | yes | backend | gradle | backend/build.gradle.kts |  |  | kotlin | `[{"tool": "java", "version": "JVM target 21", "declared_in": "backend/build.gradle.kts"}, {"tool": "java", "version": "21", "declared_in": "backend/src/jvmMain/appengine/app.yaml"}]` | kotlin-multiplatform, ktor, netty, kotlinx-coroutines, kotlinx-serialization, swagger, openapi, logback, shadow, kotlin-test, gradle | `{"command": "./gradlew :backend:run", "declared_in": "README.md", "port": 8080}` | `{"command": "./gradlew :backend:jvmTest", "declared_in": "backend/build.gradle.kts:45", "runner": "kotlin.test", "source": "convention"}` | Ktor server that serves the people in space and the ISS position as JSON, with a Swagger UI. |  |  |
| :mcp-server | module | service |  | yes | mcp-server | gradle | mcp-server/build.gradle.kts |  |  | kotlin | `[{"tool": "java", "version": "17", "declared_in": "mcp-server/build.gradle.kts"}]` | ktor, koin, kotlinx-serialization, mcp, shadow, gradle | `{"command": "java -jar <path-to-repo>/mcp-server/build/libs/serverAll.jar --stdio", "declared_in": "README.md", "port": null, "note": "--stdio opens no port; with no argument the SSE server listens on 3001"}` |  | Model Context Protocol server that exposes the people in space and the ISS position to AI clients over stdio or SSE. |  |  |
| PeopleInSpaceSwiftUI | module | app | ios | yes | PeopleInSpaceSwiftUI | xcode | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI.xcodeproj/project.pbxproj |  |  | swift | `[{"tool": "ios", "version": "18.0", "declared_in": "PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI.xcodeproj/project.pbxproj"}, {"tool": "swift", "version": "5.0", "declared_in": "PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI.xcodeproj/project.pbxproj"}]` | swiftui, mapkit, uikit, swift-export, sqlite, maestro, xcode |  | `{"command": "maestro --device \"$UDID\" test --debug-output maestro-debug -e APP_ID=dev.johnoreilly.peopleinspace maestro/PeopleInSpace.flow", "declared_in": ".github/workflows/ios.yml"}` | SwiftUI iOS app that shows the people in space and the ISS on a map, using the shared Kotlin code. |  |  |
| PeopleInSpace.Windows.WinUiApp | module | app | windows | yes | windows/WinUiApp | dotnet | windows/WinUiApp/PeopleInSpace.Windows.WinUiApp.csproj |  |  | csharp, xaml | `[{"tool": "dotnet", "version": "net10.0-windows10.0.19041.0", "declared_in": "windows/WinUiApp/PeopleInSpace.Windows.WinUiApp.csproj"}]` | winui, windows-app-sdk, dotnet, nuget | `{"command": "dotnet run --project windows\\WinUiApp\\PeopleInSpace.Windows.WinUiApp.csproj --configuration Debug -p:Platform=x64", "declared_in": "windows/README.md"}` |  | WinUI 3 Windows app that shows the people in space through the shared Kotlin code packed as a native NuGet package. |  | windows/PeopleInSpace.Windows.sln |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| dependency | :app | :common |  | app/build.gradle.kts:114 | implementation(projects.common) |
| dependency | :wearApp | :common |  | wearApp/build.gradle.kts:108 | implementation(projects.common) |
| dependency | :compose-desktop | :common |  | compose-desktop/build.gradle.kts:16 | implementation(projects.common) |
| dependency | :compose-web | :common |  | compose-web/build.gradle.kts:36 | implementation(projects.common) |
| dependency | :backend | :common |  | backend/build.gradle.kts:42 | implementation(projects.common) |
| dependency | :mcp-server | :common |  | mcp-server/build.gradle.kts:14 | implementation(projects.common) |
| dependency | :ios-export | :common |  | ios-export/build.gradle.kts:21 | api(projects.common), exported to Swift |
| dependency | :common | :db |  | common/build.gradle.kts:111 | implementation(projects.db) |
| dependency | PeopleInSpaceSwiftUI | :ios-export |  | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI.xcodeproj/project.pbxproj:276 | the build phase of the target runs ./gradlew :ios-export:embedSwiftExportForXcode |
| dependency | PeopleInSpaceSwiftUI | :common | common/build.gradle.kts:23 | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift:2 | import Common, the Swift module name of :common |
| dependency | PeopleInSpace.Windows.WinUiApp | :common | common/build.gradle.kts:166, windows/NuGet.config:4, windows/Directory.Build.props:4 | windows/WinUiApp/PeopleInSpace.Windows.WinUiApp.csproj:19 | PackageReference PeopleInSpace.Kotlin, packed by :common:packNuget in common/build/nuget and served by the local feed |
| http | :common | :backend | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:27 | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:30 | https://people-in-space-proxy.ew.r.appspot.com/astros.json, a literal address; that it is this backend rests on the README |

## 8. External services and projects

| name | type | declared_in | registry | url | used_by |
| --- | --- | --- | --- | --- | --- |
| The Space Devs API | servizio o API | backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt:47 | space-devs | https://ll.thespacedevs.com/2.2.0 | backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt::SpaceDevsPeopleRepository.fetchPeople |
| Where the ISS At API | servizio o API | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:28 | where-the-iss-at | https://api.wheretheiss.at | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt::PeopleInSpaceApi.fetchISSPosition |
| Astroviewer | servizio o API | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/AstroviewerApi.kt:19 |  | https://www.astroviewer.net/iss/ws | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/AstroviewerApi.kt::AstroviewerApi.fetchISSFuturePositions |
| OpenStreetMap | servizio o API | gradle/libs.versions.toml:13, gradle/libs.versions.toml:14, app/build.gradle.kts:56, wearApp/build.gradle.kts:65, common/build.gradle.kts:128 |  |  | common/src/androidMain/kotlin/dev/johnoreilly/common/ui/ISSMapView.android.kt::ISSMapView, wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/map/IssMap.kt::IssMap, app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/Fetch.kt::fetchMapBitmap, app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/remotecompose/util/GeoUtils.kt::fetchMapBitmapInRange |
| Apple Maps | servizio o API | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/NativeISSMapView.swift:3 | apple.maps |  | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/NativeISSMapView.swift::NativeISSMapView |
| Google App Engine | servizio o API | backend/src/jvmMain/appengine/app.yaml:2, README.md:137 | gcp.appengine |  |  |
| Github Actions | servizio o API | .github/workflows/android.yml, .github/workflows/wearos.yml, .github/workflows/ios.yml, .github/workflows/web.yml, .github/workflows/windows.yml, .github/workflows/compose-ui-tests.yml, .github/workflows/build-and-publish-web.yml | github.actions |  |  |
| Github Pages | servizio o API | .github/workflows/build-and-publish-web.yml:38 | github.pages |  |  |
| Renovate | servizio o API | renovate.json | renovate |  |  |
| MCP client | servizio o API | README.md:183 |  |  | mcp-server/src/main/kotlin/server.kt:39 |

## 9. Entry points

### route

| module | method | path | handler | at | note |
| --- | --- | --- | --- | --- | --- |
| :backend | GET | /docs | backend/src/jvmMain/kotlin/Server.kt::main | backend/src/jvmMain/kotlin/Server.kt:53 | Swagger UI, mounted by the Ktor plugin |
| :backend | GET | /astros.json | backend/src/jvmMain/kotlin/Server.kt::main | backend/src/jvmMain/kotlin/Server.kt:57 |  |
| :backend | GET | /iss-now.json | backend/src/jvmMain/kotlin/Server.kt::main | backend/src/jvmMain/kotlin/Server.kt:70 |  |
| :backend | GET | /astros_local.json | backend/src/jvmMain/kotlin/Server.kt::main | backend/src/jvmMain/kotlin/Server.kt:82 | a fixed list of three names |

### tool

| name | module | handler | at | does | transports |
| --- | --- | --- | --- | --- | --- |
| get-people-in-space | :mcp-server | mcp-server/src/main/kotlin/server.kt::configureServer | mcp-server/src/main/kotlin/server.kt:40 | answers the names of the cached people | sse, stdio |

### page

| module | symbol | rendered_by | title | note | route | template |
| --- | --- | --- | --- | --- | --- | --- |
| :app | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/personlist/PersonListScreen.kt::PersonListRoute | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/ui/PeopleInSpaceApp.kt:80 | People In Space |  |  |  |
| :app | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/persondetails/PersonDetailsScreen.kt::PersonDetailsRoute | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/ui/PeopleInSpaceApp.kt:88 | {personName} |  |  |  |
| :app | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/issposition/ISSPositionScreen.kt::ISSPositionRoute | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/ui/PeopleInSpaceApp.kt:100 | ISS Position |  |  |  |
| :app | app/src/debug/java/dev/johnoreilly/peopleinspace/peopleinspace/remotecompose/RemoteComposeTestActivity.kt::RemoteComposeTestActivity | app/src/debug/AndroidManifest.xml:6 | PeopleInSpace | debug build only, no launcher entry |  |  |
| :common | common/src/nonWindowsMain/kotlin/dev/johnoreilly/common/ui/ISSPositionContent.kt::ISSPositionContent | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/issposition/ISSPositionScreen.kt:32, common/src/iOSMain/kotlin/com/surrus/common/ui/SharedViewControllers.kt:21 | ISS Current Location | shared content, on Android and iOS |  |  |
| :wearApp | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/list/PersonListScreen.kt::PersonListScreen | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/PeopleInSpaceApp.kt:28 | People in Space |  | personList |  |
| :wearApp | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/person/PersonDetailsScreen.kt::PersonDetailsScreen | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/PeopleInSpaceApp.kt:53 | {person.name} |  | personDetails/{personName} |  |
| :wearApp | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/map/IssMap.kt::IssMapScreen | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/PeopleInSpaceApp.kt:63 |  |  | issMap |  |
| PeopleInSpaceSwiftUI | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift::PeopleListScreen | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift:8 | People In Space |  |  |  |
| PeopleInSpaceSwiftUI | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift::PersonDetailsScreen | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift:54 | {person.name} |  |  |  |
| PeopleInSpaceSwiftUI | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ISSPositionScreen.swift::ISSPositionScreen | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift:12 | ISS Position |  |  |  |
| :compose-desktop | compose-desktop/src/main/kotlin/main.kt::main | compose-desktop/src/main/kotlin/main.kt:86 | People In Space |  |  |  |
| :compose-web | compose-web/src/wasmJsMain/kotlin/Main.kt::main | compose-web/src/wasmJsMain/kotlin/Main.kt:62 | PeopleInSpace with Kotlin/Wasm |  |  | compose-web/src/wasmJsMain/resources/index.html |
| PeopleInSpace.Windows.WinUiApp | windows/WinUiApp/MainPage.xaml::PeopleSection | windows/WinUiApp/MainWindow.cs:16 | People in Space |  |  |  |
| PeopleInSpace.Windows.WinUiApp | windows/WinUiApp/MainPage.xaml::IssSection | windows/WinUiApp/MainWindow.cs:16 | International Space Station |  |  |  |

### widget

| module | what | symbol | at |
| --- | --- | --- | --- |
| :app | People in Space (Glance) | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/PeopleInSpaceWidget.kt::PeopleInSpaceWidget.provideGlance | app/src/main/AndroidManifest.xml:33 |
| :app | ISS Map (Glance) | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/ISSMapWidget.kt::ISSMapWidget.provideGlance | app/src/main/AndroidManifest.xml:45 |
| :app | ISS Map (RC) (Remote Compose, enabled from API 36) | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/remotecompose/PeopleInSpaceWidgetReceiver.kt::PeopleInSpaceWidgetReceiver.update | app/src/main/AndroidManifest.xml:58 |
| :wearApp | People in Space tile | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/tile/PeopleInSpaceTile.kt::PeopleInSpaceTile.tileRequest | wearApp/src/main/AndroidManifest.xml:49 |

### action

| module | label | in | at | does | handler |
| --- | --- | --- | --- | --- | --- |
| :app | People, ISS Position (navigation items) | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/ui/PeopleInSpaceApp.kt | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/ui/PeopleInSpaceApp.kt:69 | shows the destination |  |
| :app | Back (system) | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/ui/PeopleInSpaceApp.kt | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/ui/PeopleInSpaceApp.kt:50 | returns from the details to the list |  |
| :app | pull to refresh | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/personlist/PersonListScreen.kt | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/personlist/PersonListScreen.kt:89 | PersonListViewModel.refresh, then GET /astros.json |  |
| :app | person card | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/personlist/PersonListScreen.kt | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/personlist/PersonListScreen.kt:207 | opens the details pane of the person |  |
| :app | Back (arrow) | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/persondetails/PersonDetailsScreen.kt | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/persondetails/PersonDetailsScreen.kt:75 | returns to the list |  |
| :app | People in Space widget | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/PeopleInSpaceWidget.kt | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/PeopleInSpaceWidget.kt:48 | starts MainActivity |  |
| :app | ISS Map widget | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/ISSMapWidget.kt | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/ISSMapWidget.kt:35 | starts MainActivity |  |
| :wearApp | person card | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/list/PersonListScreen.kt | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/list/PersonListScreen.kt:129 | navigates to personDetails/{name} |  |
| :wearApp | ISS Map (edge button) | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/list/PersonListScreen.kt | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/list/PersonListScreen.kt:79 | navigates to issMap |  |
| :wearApp | {person.name} (tile button) | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/tile/PeopleInSpaceList.kt | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/tile/PeopleInSpaceList.kt:135 | deep link peopleinspace://peopleinspace.dev/personList/{name}, with the braces written in the link |  |
| :wearApp | Home (tile edge button) | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/tile/PeopleInSpaceList.kt | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/tile/PeopleInSpaceList.kt:112 | deep link peopleinspace://peopleinspace.dev/personList |  |
| PeopleInSpaceSwiftUI | People (tab) | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift:10 | shows PeopleListScreen |  |
| PeopleInSpaceSwiftUI | ISS Position (tab) | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift:14 | shows ISSPositionScreen |  |
| PeopleInSpaceSwiftUI | refresh (arrow) | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift:44 | asks for the view model again; nothing is fetched |  |
| PeopleInSpaceSwiftUI | Try Again | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift:97 | asks for the view model again; nothing is fetched |  |
| PeopleInSpaceSwiftUI | person row | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift:116 | selects the person and shows the details |  |
| PeopleInSpaceSwiftUI | share | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/ContentView.swift:375 | opens the share sheet with a line of text |  |
| :compose-desktop | person row | compose-desktop/src/main/kotlin/main.kt | compose-desktop/src/main/kotlin/main.kt:192 | shows the details of the person |  |
| :compose-web | person row | compose-web/src/wasmJsMain/kotlin/Main.kt | compose-web/src/wasmJsMain/kotlin/Main.kt:207 | shows the details of the person |  |
| PeopleInSpace.Windows.WinUiApp | People, ISS (navigation items) | windows/WinUiApp/MainPage.xaml | windows/WinUiApp/MainPage.xaml:11 | shows one of the two sections | windows/WinUiApp/MainPage.xaml.cs::MainPage.OnNavigationItemInvoked |
| PeopleInSpace.Windows.WinUiApp | Refresh | windows/WinUiApp/MainPage.xaml | windows/WinUiApp/MainPage.xaml:30 | PeopleInSpaceClient.refresh, then GET /astros.json | windows/WinUiApp/PeopleInSpaceViewModel.cs::PeopleInSpaceViewModel.RefreshAsync |
| PeopleInSpace.Windows.WinUiApp | Retry | windows/WinUiApp/MainPage.xaml | windows/WinUiApp/MainPage.xaml:41 | the same as Refresh | windows/WinUiApp/PeopleInSpaceViewModel.cs::PeopleInSpaceViewModel.RefreshAsync |
| PeopleInSpace.Windows.WinUiApp | row of the crew list | windows/WinUiApp/MainPage.xaml | windows/WinUiApp/MainPage.xaml:49 | shows the details of the person |  |

### main

| module | symbol | how |
| --- | --- | --- |
| :app | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/MainActivity.kt::MainActivity.onCreate | launcher activity |
| :app | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/PeopleInSpaceApplication.kt::PeopleInSpaceApplication.onCreate | Android application class: tile cache of the map library, Koin |
| :app | app/src/debug/java/dev/johnoreilly/peopleinspace/peopleinspace/remotecompose/RemoteComposeTestActivity.kt::RemoteComposeTestActivity.onCreate | exported activity of the debug build, started by hand |
| :wearApp | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/MainActivity.kt::MainActivity.onCreate | launcher activity of the watch app |
| :wearApp | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/PeopleInSpaceApplication.kt::PeopleInSpaceApplication.onCreate | Android application class: Koin with the watch's own modules |
| PeopleInSpaceSwiftUI | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/iOSApp.swift::iOSApp | @main of the SwiftUI app; starts Koin |
| :compose-desktop | compose-desktop/src/main/kotlin/main.kt::main | MainKt, main class of the application plugin |
| :compose-web | compose-web/src/wasmJsMain/kotlin/Main.kt::main | main of the Wasm executable, loaded by index.html as peopleinspace.js |
| PeopleInSpace.Windows.WinUiApp | windows/WinUiApp/App.xaml.cs::App.OnLaunched | WinUI application |
| :backend | backend/src/jvmMain/kotlin/Server.kt::main | ServerKt: main class of the JVM executable and of the shadow jar |
| :mcp-server | mcp-server/src/main/kotlin/main.kt::main | MainKt: --sse-server (default, port 3001 or the second argument) or --stdio |
| :common | common/src/jvmMain/kotlin/dev/johnoreilly/commom/Main.kt::main | console program that prints the people list; no file starts it |

### scheduled

| module | what | symbol | at |
| --- | --- | --- | --- |
| :common | position poll: a request of the ISS position, then a wait of 10 seconds, for as long as the flow is collected | common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt::PeopleInSpaceRepository.pollISSPosition | common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt:141 |
| :app | update of the ISS Map widget, updatePeriodMillis 10000 | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/ISSMapWidget.kt::ISSMapWidget.provideGlance | app/src/main/res/xml/iss_widget_info.xml:6 |
| :app | update of the ISS Map (RC) widget, updatePeriodMillis 86400000 | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/remotecompose/PeopleInSpaceWidgetReceiver.kt::PeopleInSpaceWidgetReceiver.update | app/src/main/res/xml/rc_peopleinspace_info.xml:7 |

### event

| module | what | at | handler | runs_in |
| --- | --- | --- | --- | --- |
| :common | creation of the repository: schema of the cache, then the first fetch of the people | common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt:57 |  |  |
| :app | APPWIDGET_UPDATE broadcast to the People in Space widget | app/src/main/AndroidManifest.xml:37 | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/PeopleInSpaceWidgetReceiver.kt::PeopleInSpaceWidgetReceiver |  |
| :app | APPWIDGET_UPDATE broadcast to the ISS Map widget | app/src/main/AndroidManifest.xml:49 | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/ISSMapWidgetReceiver.kt::ISSMapWidgetReceiver |  |
| :app | APPWIDGET_UPDATE broadcast to the ISS Map (RC) widget | app/src/main/AndroidManifest.xml:64 | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/remotecompose/util/AsyncAppWidgetReceiver.kt::AsyncAppWidgetReceiver.onUpdate |  |
| :app | deep link peopleinspace://person, which opens the start destination | app/src/main/AndroidManifest.xml:29 | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/MainActivity.kt::MainActivity.onCreate |  |
| :wearApp | tile request of the watch, through BIND_TILE_PROVIDER | wearApp/src/main/AndroidManifest.xml:55 | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/tile/PeopleInSpaceTile.kt::PeopleInSpaceTile.tileRequest |  |
| :wearApp | deep link peopleinspace://peopleinspace.dev/personList | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/PeopleInSpaceApp.kt:26 | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/list/PersonListScreen.kt::PersonListScreen |  |
| :wearApp | deep link peopleinspace://peopleinspace.dev/personList/{personName} | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/PeopleInSpaceApp.kt:47 | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/person/PersonDetailsScreen.kt::PersonDetailsScreen |  |
| :wearApp | deep link peopleinspace://peopleinspace.dev/issMap | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/PeopleInSpaceApp.kt:61 | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/map/IssMap.kt::IssMapScreen |  |
| PeopleInSpace.Windows.WinUiApp | main page loaded: the two state flows are collected | windows/WinUiApp/MainPage.xaml.cs:16 | windows/WinUiApp/PeopleInSpaceViewModel.cs::PeopleInSpaceViewModel.Start |  |
| PeopleInSpace.Windows.WinUiApp | window closed: the view model and the Kotlin client are disposed | windows/WinUiApp/MainWindow.cs:17 | windows/WinUiApp/MainWindow.cs::MainWindow.OnClosed |  |
|  | Android CI, on a pull request or a push to main | .github/workflows/android.yml:4 |  | Github Actions |
|  | Wear OS CI, on a pull request or a push to main | .github/workflows/wearos.yml:4 |  | Github Actions |
|  | iOS CI, on a pull request, a push to main or by hand | .github/workflows/ios.yml:4 |  | Github Actions |
|  | Web CI, on a pull request or a push to main | .github/workflows/web.yml:4 |  | Github Actions |
|  | Windows CI, on a pull request or a push to main | .github/workflows/windows.yml:4 |  | Github Actions |
|  | Compose UI Tests, on a pull request or a push to main or master | .github/workflows/compose-ui-tests.yml:7 |  | Github Actions |
|  | Build and Publish Web, by hand | .github/workflows/build-and-publish-web.yml:4 |  | Github Actions |

### test

| module | at | runner | note |
| --- | --- | --- | --- |
| :app | app/src/test/java/dev/johnoreilly/peopleinspace/peopleinspace/PeopleInSpaceTest.kt:26 | junit4 with robolectric |  |
| :wearApp | wearApp/src/test/java/dev/johnoreilly/peopleinspace/peopleinspace/wear/PeopleInSpaceTest.kt:40 | junit4 with robolectric |  |
| :wearApp | wearApp/src/test/java/dev/johnoreilly/peopleinspace/peopleinspace/wear/PeopleInSpaceTest.kt:53 | junit4 with robolectric |  |
| :backend | backend/src/jvmTest/kotlin/SpaceDevsPeopleRepositoryTest.kt:34 | kotlin.test |  |
| :backend | backend/src/jvmTest/kotlin/SpaceDevsPeopleRepositoryTest.kt:48 | kotlin.test |  |
| :backend | backend/src/jvmTest/kotlin/SpaceDevsPeopleRepositoryTest.kt:60 | kotlin.test |  |
| :backend | backend/src/jvmTest/kotlin/SpaceDevsPeopleRepositoryTest.kt:66 | kotlin.test |  |
| :common | common/src/commonTest/kotlin/dev/johnoreilly/common/viewmodel/UiStateFlowsTest.kt:27 | kotlin.test |  |
| :common | common/src/commonTest/kotlin/dev/johnoreilly/common/viewmodel/UiStateFlowsTest.kt:37 | kotlin.test |  |
| :common | common/src/commonTest/kotlin/dev/johnoreilly/common/viewmodel/UiStateFlowsTest.kt:69 | kotlin.test |  |
| :common | common/src/commonTest/kotlin/dev/johnoreilly/common/viewmodel/UiStateFlowsTest.kt:81 | kotlin.test |  |
| :common | common/src/commonTest/kotlin/dev/johnoreilly/common/viewmodel/UiStateFlowsTest.kt:102 | kotlin.test |  |
| :common | common/src/nonWindowsTest/kotlin/com/surrus/peopleinspace/ui/ComposeMultiplatformUiTests.kt:23 | kotlin.test with the Compose Multiplatform UI test |  |
| :common | common/src/nonWindowsTest/kotlin/com/surrus/peopleinspace/ui/ComposeMultiplatformUiTests.kt:44 | kotlin.test with the Compose Multiplatform UI test |  |
| :common | common/src/nonWindowsTest/kotlin/com/surrus/peopleinspace/ui/ComposeMultiplatformUiTests.kt:65 | kotlin.test with the Compose Multiplatform UI test |  |
| :common | common/src/nonWindowsTest/kotlin/com/surrus/peopleinspace/ui/ISSPositionUiTests.kt:21 | kotlin.test with the Compose Multiplatform UI test |  |
| :common | common/src/nonWindowsTest/kotlin/com/surrus/peopleinspace/ui/ISSPositionUiTests.kt:39 | kotlin.test with the Compose Multiplatform UI test |  |
| :common | common/src/nonWindowsTest/kotlin/com/surrus/peopleinspace/ui/ISSPositionUiTests.kt:57 | kotlin.test with the Compose Multiplatform UI test |  |
| :common | common/src/nonWindowsTest/kotlin/com/surrus/peopleinspace/ui/ISSPositionUiTests.kt:74 | kotlin.test with the Compose Multiplatform UI test |  |
| :common | common/src/nonWindowsTest/kotlin/com/surrus/peopleinspace/ui/ISSPositionUiTests.kt:91 | kotlin.test with the Compose Multiplatform UI test |  |
|  | maestro/PeopleInSpace.flow:4 | maestro | one flow shared by the Android and iOS apps |

## 10. Routes and their callers

| module | method | path | from | caller | handler | address | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| :backend | GET | /astros.json | :common | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:30 | backend/src/jvmMain/kotlin/Server.kt::main | https://people-in-space-proxy.ew.r.appspot.com/astros.json | joined by method and path; that the literal address is this backend rests on the README (lines 76 and 97) |

## 11. Calls to external services

| method | path | to | what | caller |
| --- | --- | --- | --- | --- |
| GET | /2.2.0/astronaut/ | space-devs | people in space, detailed, at most 100 | backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt:71 |
| GET | /2.2.0/spacestation/ | space-devs | active space stations with their crews, at most 20 | backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt:79 |
| GET | /v1/satellites/25544 | where-the-iss-at | current latitude and longitude of the ISS | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:31 |
| GET | /iss/ws/orbit.php?sat=25544 | Astroviewer | predicted orbit of the ISS | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/AstroviewerApi.kt:21 |
|  |  | OpenStreetMap | map tiles of the Android ISS position screen, through osm-android-compose | common/src/androidMain/kotlin/dev/johnoreilly/common/ui/ISSMapView.android.kt:42 |
|  |  | OpenStreetMap | map tiles of the Wear OS ISS map, through osmdroid | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/map/IssMap.kt:63 |
|  |  | OpenStreetMap | map tiles of the ISS Map widget, through osmdroid | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/Fetch.kt:55 |
|  |  | OpenStreetMap | map tiles of the ISS Map (RC) widget and of its debug screen, through osmdroid | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/remotecompose/util/GeoUtils.kt:126 |
|  |  | apple.maps | map under the ISS pin, through MapKit | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI/NativeISSMapView.swift:19 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | note |
| --- | --- | --- | --- | --- | --- | --- |
| peopleinspace-v3.db/People | SQLite table defined with SQLDelight: a file on Android, Wear OS, iOS and Windows, in memory on the JVM, in an sql.js worker in the browser | db/src/commonMain/sqldelight/com/dev/johnoreilly/peopleinspace/PeopleInSpace.sq:1, db/src/commonMain/sqldelight/com/dev/johnoreilly/peopleinspace/1.sqm:1, db/src/commonMain/sqldelight/com/dev/johnoreilly/peopleinspace/2.sqm:1, common/src/commonMain/kotlin/dev/johnoreilly/common/db/DatabaseName.kt:12, common/src/androidMain/kotlin/dev/johnoreilly/common/di/Koin.android.kt:30, common/src/iOSMain/kotlin/com/surrus/common/di/Koin.ios.kt:26, common/src/jvmMain/kotlin/dev/johnoreilly/commom/di/Koin.jvm.kt:26, common/src/wasmJsMain/kotlin/com/surrus/common/di/Koin.wasmJs.kt:25, common/src/mingwX64Main/kotlin/dev/johnoreilly/common/windows/PeopleInSpaceClient.kt:42 | entità | common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt::PeopleInSpaceRepository.fetchAndStorePeople | common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt::PeopleInSpaceRepository.fetchPeopleAsFlow |  |
| peopleinspace.db | SQLite file of earlier versions, only deleted, on Android and Wear OS | common/src/commonMain/kotlin/dev/johnoreilly/common/db/DatabaseName.kt:15 | database | common/src/androidMain/kotlin/dev/johnoreilly/common/di/Koin.android.kt:29 |  |  |
| repository state/people sync | in-memory StateFlows of the repository: first synchronisation done, synchronisation running, last error | common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt:48, common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt:51, common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt:54 | entità | common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt::PeopleInSpaceRepository.fetchAndStorePeople, common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt:66, common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt:69 | common/src/commonMain/kotlin/dev/johnoreilly/common/viewmodel/UiStateFlows.kt::personListUiState |  |
| backend memory/people | in-memory field of the backend, refreshed after one hour, or 15 minutes after a failure; a snapshot in the source is the fallback | backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt:51, backend/src/jvmMain/kotlin/PeopleData.kt:5 | entità | backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt::SpaceDevsPeopleRepository.currentPeople | backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt::SpaceDevsPeopleRepository.currentPeople |  |
| app cache/osm | folder of downloaded map tiles in the cache directory of the Android app | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/PeopleInSpaceApplication.kt:26 | filesystem | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/PeopleInSpaceApplication.kt::PeopleInSpaceApplication.onCreate |  | the project creates the folder; the tiles are written and read by the osmdroid library |
| wear cache/osmdroid | folder of downloaded map tiles in the cache directory of the Wear OS app, at most 50 MB | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/map/IssMap.kt:55 | filesystem | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/map/IssMap.kt::IssMap |  | the project creates the folder; the tiles are written and read by the osmdroid library |
| shared preferences/osmdroid | Android shared preferences with the settings of the map library | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/Fetch.kt:52, app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/remotecompose/util/GeoUtils.kt:123 | filesystem |  | app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/glance/Fetch.kt::fetchMapBitmap, app/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/remotecompose/util/GeoUtils.kt::fetchMapBitmapInRange |  |
| %LOCALAPPDATA%/PeopleInSpace | folder of the Windows app that holds the database file | windows/WinUiApp/App.xaml.cs:16 | filesystem | windows/WinUiApp/App.xaml.cs::App.OnLaunched, common/src/mingwX64Main/kotlin/dev/johnoreilly/common/windows/PeopleInSpaceClient.kt:48 | common/src/mingwX64Main/kotlin/dev/johnoreilly/common/windows/PeopleInSpaceClient.kt:48 |  |

## 13. Configuration

| kind | declared_in | key | value | reads |
| --- | --- | --- | --- | --- |
| environment variable | backend/src/jvmMain/kotlin/Server.kt:32 | PORT | 8080 by default | backend/src/jvmMain/kotlin/Server.kt:32 |
| environment variable of the build, on Windows | common/build.gradle.kts:214 | KONAN_DATA_DIR |  | common/build.gradle.kts:214 |
| environment variable of the Xcode build | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI.xcodeproj/project.pbxproj:276 | OVERRIDE_KOTLIN_BUILD_IDE_SUPPORTED |  | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI.xcodeproj/project.pbxproj:259, PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI.xcodeproj/project.pbxproj:276 |
| variable of the Maestro flow, passed with -e | .github/workflows/android.yml:89, .github/workflows/ios.yml:78 | APP_ID |  | maestro/PeopleInSpace.flow:2 |
| MSBuild property written by :common:packNuget in build/PeopleInSpace.KotlinVersions.props | windows/Directory.Build.props:4 | PeopleInSpaceKotlinVersion |  | windows/WinUiApp/PeopleInSpace.Windows.WinUiApp.csproj:19 |
| command-line arguments | mcp-server/src/main/kotlin/main.kt:15, mcp-server/src/main/kotlin/main.kt:16 | mode and port of the MCP server | --sse-server and 3001 by default | mcp-server/src/main/kotlin/main.kt::main |
| literal, set again by the backend | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:27, backend/src/jvmMain/kotlin/Server.kt:26 | baseUrl (people) | https://people-in-space-proxy.ew.r.appspot.com | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:30 |
| literal | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:28 | baseIssPositionUrl | https://api.wheretheiss.at | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:31 |
| literal | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/AstroviewerApi.kt:19 | baseUrl (orbit) | https://www.astroviewer.net/iss/ws | common/src/commonMain/kotlin/dev/johnoreilly/common/remote/AstroviewerApi.kt:21 |
| literal default of a constructor parameter | backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt:47 | baseUrl (The Space Devs) | https://ll.thespacedevs.com/2.2.0 | backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt:71, backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt:79 |
| literal defaults of constructor parameters | backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt:45, backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt:46 | cacheTtl, retryAfterFailure | 1 hour, 15 minutes | backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt:59, backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt:64 |
| literal constant | common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt:147 | POLL_INTERVAL | 10000 ms | common/src/commonMain/kotlin/dev/johnoreilly/common/repository/PeopleInSpaceRepository.kt:141 |
| literal constant | common/src/commonMain/kotlin/dev/johnoreilly/common/db/DatabaseName.kt:12 | DATABASE_NAME | peopleinspace-v3.db | common/src/androidMain/kotlin/dev/johnoreilly/common/di/Koin.android.kt:30, common/src/iOSMain/kotlin/com/surrus/common/di/Koin.ios.kt:26, common/src/mingwX64Main/kotlin/dev/johnoreilly/common/windows/PeopleInSpaceClient.kt:44 |
| literal constant | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/MainActivity.kt:18, wearApp/src/main/AndroidManifest.xml:43 | DEEPLINK_URI | peopleinspace://peopleinspace.dev/ | wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/PeopleInSpaceApp.kt:26, wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/PeopleInSpaceApp.kt:47, wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/PeopleInSpaceApp.kt:61, wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/tile/PeopleInSpaceList.kt:176, wearApp/src/main/java/dev/johnoreilly/peopleinspace/peopleinspace/tile/PeopleInSpaceList.kt:190 |
| Android resource by API level | app/src/main/res/values/bools.xml:5, app/src/main/res/values-v36/bools.xml:5 | remotecompose_appwidget_available | false, true from API 36 | app/src/main/AndroidManifest.xml:60 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | before | needs | note | in_daodan | surface | from_docs | configured_in | evidence | shell | port | port_in | also_in | targets |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | :app |  |  | . | ./gradlew, :app:test | ci | dichiarato | .github/workflows/android.yml:36 | ./gradlew :app:test | Runs the Compose test of the Android app on the JVM with Robolectric. | junit | unit | `[{"root": ".", "argv": ["./gradlew", "kotlinUpgradeYarnLock"], "declared_in": ".github/workflows/android.yml:30"}, {"root": ".", "argv": ["./gradlew", ":app:assembleDebug"], "declared_in": ".github/workflows/android.yml:33"}]` | `{"tools": [{"name": "JDK 17", "at": ".github/workflows/android.yml:26"}, {"name": "Gradle", "at": ".github/workflows/android.yml:27"}]}` | Only the debug variant's tests are enabled (app/build.gradle.kts:122). | not measured |  |  |  |  |  |  |  |  |  |
| tests | :app | Android app |  | . | maestro, test, --debug-output, maestro-debug, -e, APP_ID=dev.johnoreilly.peopleinspace, maestro/PeopleInSpace.flow | ci | dichiarato | .github/workflows/android.yml:89 | maestro test --debug-output maestro-debug | Drives the Android app on an emulator with the Maestro flow shared with iOS. | maestro | ui | `[{"root": ".", "argv": ["./gradlew", ":app:assembleDebug"], "declared_in": ".github/workflows/android.yml:60"}, {"root": ".", "argv": ["adb", "install", "app/build/outputs/apk/debug/app-debug.apk"], "declared_in": ".github/workflows/android.yml:88"}]` | `{"tools": [{"name": "JDK 17", "at": ".github/workflows/android.yml:48"}, {"name": "Gradle", "at": ".github/workflows/android.yml:49"}, {"name": "Maestro 2.11.0", "at": ".github/workflows/android.yml:70"}, {"name": "Android emulator, API 32 x86_64", "at": ".github/workflows/android.yml:80"}, {"name": "KVM", "at": ".github/workflows/android.yml:55"}], "services": [{"name": "the deployed backend (the people list comes from a live API)", "at": "maestro/PeopleInSpace.flow:17"}], "env": [{"name": "APP_ID", "at": "maestro/PeopleInSpace.flow:2"}]}` |  | not measured | android |  |  |  |  |  |  |  |  |
| tests | :app | Android app |  | . | maestro, test, -e, APP_ID=dev.johnoreilly.peopleinspace, maestro/PeopleInSpace.flow | project | dichiarato | README.md:129 | maestro test -e APP_ID=dev.johnoreilly.peopleinspace | Runs the shared Maestro flow on the connected device. | maestro | ui |  | `{"tools": [{"name": "Maestro", "at": "README.md:127"}], "services": [{"name": "the deployed backend (the people list comes from a live API)", "at": "maestro/PeopleInSpace.flow:17"}], "env": [{"name": "APP_ID", "at": "maestro/PeopleInSpace.flow:2"}], "commands": [{"name": "./gradlew :app:installDebug", "at": "README.md:118"}]}` | The same words drive the iOS app when the connected device is an iOS simulator with that app installed. | not measured | android | yes | maestro/PeopleInSpace.flow:2 |  |  |  |  |  |  |
| tests | :wearApp |  |  | . | ./gradlew, :wearApp:testDebugUnitTest | ci | dichiarato | .github/workflows/wearos.yml:37 | ./gradlew :wearApp:testDebugUnitTest | Runs the Compose tests of the watch app on the JVM with Robolectric. | junit | unit | `[{"root": ".", "argv": ["./gradlew", ":wearApp:assembleDebug"], "declared_in": ".github/workflows/wearos.yml:33"}]` | `{"tools": [{"name": "JDK 17", "at": ".github/workflows/wearos.yml:28"}, {"name": "Gradle", "at": ".github/workflows/wearos.yml:30"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| tests | :common |  |  | . | ./gradlew, :common:jvmTest, --tests, *Ui*, --no-daemon, --stacktrace | ci | dichiarato | .github/workflows/compose-ui-tests.yml:46 | :common:jvmTest --tests "*Ui*" | Runs the Compose Multiplatform UI tests of the shared code on the JVM. | kotlin.test | unit | `[{"root": ".", "argv": ["chmod", "+x", "gradlew"], "declared_in": ".github/workflows/compose-ui-tests.yml:43"}]` | `{"tools": [{"name": "JDK 17", "at": ".github/workflows/compose-ui-tests.yml:35"}, {"name": "Gradle", "at": ".github/workflows/compose-ui-tests.yml:38"}]}` | The filter is written in quotes; the class UiStateFlowsTest holds Ui too, so it is selected with the interface tests. | not measured |  |  |  |  |  |  |  |  |  |
| tests | :common |  |  | . | ./gradlew, :common:jvmTest | project | dichiarato | README.md:127 | ./gradlew :common:jvmTest | Runs all the shared tests on the JVM. | kotlin.test | unit |  | `{"tools": [{"name": "JDK 17", "at": "README.md:116"}]}` |  | not measured |  | yes | common/build.gradle.kts:139 |  |  |  |  |  |  |
| tests | :common |  |  | . | ./gradlew, :common:iosSimulatorArm64Test | ci | dichiarato | .github/workflows/ios.yml:39 | ./gradlew :common:iosSimulatorArm64Test | Runs the shared tests on an iOS simulator. | kotlin.test | unit |  | `{"tools": [{"name": "JDK 17", "at": ".github/workflows/ios.yml:26"}, {"name": "Gradle", "at": ".github/workflows/ios.yml:27"}, {"name": "macOS 26", "at": ".github/workflows/ios.yml:19"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| tests | :backend |  |  | . | ./gradlew, :backend:jvmTest | convention | dichiarato | backend/build.gradle.kts:45 | jvmTest.dependencies | Runs the tests of the backend's people repository, with a mock HTTP engine. | kotlin.test | unit |  | `{"tools": [{"name": "JDK 21", "at": "backend/build.gradle.kts:14"}]}` | jvmTest is the task the Kotlin Multiplatform plugin gives the jvm target; no CI workflow runs it. | not measured |  |  |  | backend/src/jvmTest/kotlin/SpaceDevsPeopleRepositoryTest.kt:34 |  |  |  |  |  |
| tests | PeopleInSpaceSwiftUI | iOS app |  | . | maestro, --device, $UDID, test, --debug-output, maestro-debug, -e, APP_ID=dev.johnoreilly.peopleinspace, maestro/PeopleInSpace.flow | ci | dichiarato | .github/workflows/ios.yml:78 | maestro --device "$UDID" test | Drives the iOS app on a simulator with the Maestro flow shared with Android. | maestro | ui | `[{"root": ".", "argv": ["xcodebuild", "-workspace", "PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI.xcodeproj/project.xcworkspace", "-configuration", "Debug", "-scheme", "PeopleInSpaceSwiftUI", "-sdk", "iphonesimulator", "ARCHS=arm64", "EXCLUDED_ARCHS=x86_64", "-derivedDataPath", "build/dd"], "declared_in": ".github/workflows/ios.yml:49"}, {"root": ".", "argv": ["xcrun", "simctl", "boot", "$UDID"], "declared_in": ".github/workflows/ios.yml:75"}, {"root": ".", "argv": ["xcrun", "simctl", "bootstatus", "$UDID"], "declared_in": ".github/workflows/ios.yml:76"}, {"root": ".", "argv": ["xcrun", "simctl", "install", "$UDID", "build/dd/Build/Products/Debug-iphonesimulator/PeopleInSpaceSwiftUI.app"], "declared_in": ".github/workflows/ios.yml:77"}]` | `{"tools": [{"name": "macOS 26", "at": ".github/workflows/ios.yml:19"}, {"name": "JDK 17", "at": ".github/workflows/ios.yml:26"}, {"name": "Gradle", "at": ".github/workflows/ios.yml:27"}, {"name": "Maestro 2.11.0", "at": ".github/workflows/ios.yml:60"}], "services": [{"name": "the deployed backend (the people list comes from a live API)", "at": "maestro/PeopleInSpace.flow:17"}], "env": [{"name": "APP_ID", "at": "maestro/PeopleInSpace.flow:2"}, {"name": "MAESTRO_DRIVER_STARTUP_TIMEOUT", "at": ".github/workflows/ios.yml:72"}]}` | UDID is a variable of the step, the last available iPhone simulator (ios.yml:74). No surface: Daodan's list has none for iOS. | not measured | ios |  |  |  | yes |  |  |  |  |
| starts | :app | Android app |  | . | ./gradlew, :app:installDebug | project | dichiarato | README.md:118 | ./gradlew :app:installDebug | Builds and installs the Android app on the connected device. |  |  |  | `{"tools": [{"name": "JDK 17", "at": "README.md:116"}, {"name": "Android Studio", "at": "README.md:116"}, {"name": "an Android device or emulator, API 24 or newer", "at": "gradle/libs.versions.toml:50"}], "services": [{"name": "the deployed backend", "at": "common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:27"}]}` | It installs and does not launch: the README gives it as the alternative to the app run configuration of Android Studio; the launcher activity is MainActivity (app/src/main/AndroidManifest.xml:18). | not measured | android | yes | app/build.gradle.kts:2 |  |  |  |  |  |  |
| starts | :wearApp | Wear OS app |  | . | ./gradlew, :wearApp:installDebug | project | dichiarato | README.md:119 | ./gradlew :wearApp:installDebug | Builds and installs the watch app on the connected watch. |  |  |  | `{"tools": [{"name": "JDK 17", "at": "README.md:116"}, {"name": "Android Studio", "at": "README.md:116"}, {"name": "a Wear OS watch or emulator, API 26 or newer", "at": "gradle/libs.versions.toml:53"}], "services": [{"name": "the deployed backend", "at": "common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:27"}]}` | It installs and does not launch. No surface: Daodan's list has none for Wear OS. | not measured | android | yes | wearApp/build.gradle.kts:2 |  |  |  |  |  |  |
| starts | :compose-desktop | Desktop app |  | . | ./gradlew, :compose-desktop:run | project | dichiarato | README.md:121 | ./gradlew :compose-desktop:run | Starts the Compose for Desktop app in a window. |  |  |  | `{"tools": [{"name": "JDK 17", "at": "README.md:116"}], "services": [{"name": "the deployed backend", "at": "common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:27"}]}` |  | not measured | desktop | yes | compose-desktop/build.gradle.kts:20 |  |  |  |  |  |  |
| starts | :compose-web | Web app |  | . | ./gradlew, :compose-web:wasmJsBrowserDevelopmentRun | project | dichiarato | README.md:122 | ./gradlew :compose-web:wasmJsBrowserDevelopmentRun | Starts the webpack development server with the Wasm app. |  |  |  | `{"tools": [{"name": "JDK 17", "at": "README.md:116"}], "services": [{"name": "the deployed backend", "at": "common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:27"}]}` |  | not measured | web | yes | compose-web/build.gradle.kts:19 |  |  |  |  |  |  |
| starts | PeopleInSpace.Windows.WinUiApp | Windows app |  | . | dotnet, run, --project, windows\WinUiApp\PeopleInSpace.Windows.WinUiApp.csproj, --configuration, Debug, -p:Platform=x64 | project | dichiarato | windows/README.md:54 | dotnet run --project | Builds and starts the WinUI 3 app. |  |  | `[{"root": ".", "argv": [".\\gradlew.bat", ":common:packNuget"], "declared_in": "windows/README.md:41"}, {"root": ".", "argv": ["dotnet", "restore", "windows\\PeopleInSpace.Windows.sln"], "declared_in": "windows/README.md:42"}]` | `{"tools": [{"name": "JDK 17", "at": "windows/README.md:12"}, {"name": ".NET 10 SDK", "at": "windows/README.md:13"}, {"name": "Windows 10 SDK 10.0.19041.0 or newer", "at": "windows/README.md:14"}, {"name": "Windows App SDK runtime", "at": "windows/README.md:15"}, {"name": "MSYS2 with mingw-w64-x86_64-sqlite3", "at": "windows/README.md:16"}], "files": [{"name": "common/build/mingw-sqlite/libsqlite3.a", "at": "windows/README.md:29"}], "services": [{"name": "the deployed backend", "at": "common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:27"}]}` | The README asks for the Windows App SDK 1.8 runtime, the project references Microsoft.WindowsAppSDK 2.6.5 (csproj:16). | not measured | windows | yes | windows/WinUiApp/PeopleInSpace.Windows.WinUiApp.csproj:6 |  |  |  |  |  |  |
| starts | :backend | API docs |  | . | ./gradlew, :backend:run | project | dichiarato | README.md:125 | ./gradlew :backend:run | Starts the Ktor backend, with its Swagger UI at /docs. |  |  |  | `{"tools": [{"name": "JDK 21", "at": "backend/build.gradle.kts:14"}], "services": [{"name": "The Space Devs API (a snapshot answers when it fails)", "at": "backend/src/jvmMain/kotlin/SpaceDevsPeopleRepository.kt:47"}, {"name": "Where the ISS At API, for /iss-now.json", "at": "common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:28"}], "env": [{"name": "PORT", "at": "backend/src/jvmMain/kotlin/Server.kt:32"}]}` | The README opens port 9090; the code listens on PORT or 8080. | not measured |  | yes | backend/build.gradle.kts:18 |  |  | 8080 | backend/src/jvmMain/kotlin/Server.kt:32 |  |  |
| starts | :backend | API docs |  | backend/build/libs | java, -Xmx64m, -jar, backend-all.jar | project | dichiarato | backend/src/jvmMain/appengine/app.yaml:4 | java -Xmx64m -jar backend-all.jar | Starts the backend's fat jar, as App Engine does. |  |  |  | `{"commands": [{"name": "./gradlew :backend:shadowJar", "at": "README.md:136"}], "tools": [{"name": "Java 21", "at": "backend/src/jvmMain/appengine/app.yaml:2"}], "env": [{"name": "PORT", "at": "backend/src/jvmMain/kotlin/Server.kt:32"}]}` | The entry point of app.yaml; on this checkout the jar is written in backend/build/libs (README.md:137). | not measured |  |  |  |  |  | 8080 | backend/src/jvmMain/kotlin/Server.kt:32 |  |  |
| starts | :mcp-server |  |  | . | java, -jar, <path-to-repo>/mcp-server/build/libs/serverAll.jar, --stdio | project | dichiarato | README.md:193 | mcp-server/build/libs/serverAll.jar | Starts the MCP server on standard input and output, for an assistant. |  |  |  | `{"commands": [{"name": "gradle shadowJar", "at": "README.md:183"}], "tools": [{"name": "JDK 17", "at": "mcp-server/build.gradle.kts:19"}], "services": [{"name": "the deployed backend", "at": "common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:27"}]}` | The words are the command and args of the assistant's configuration (README.md:190 to 195); --stdio opens no port. | not measured |  | yes | mcp-server/build.gradle.kts:28 |  |  |  |  |  |  |
| starts | :mcp-server |  |  | . | ./gradlew, :mcp-server:run | convention | dichiarato | mcp-server/build.gradle.kts:24 | mainClass = "MainKt" | Starts the MCP server over SSE, its default mode. |  |  |  | `{"tools": [{"name": "JDK 17", "at": "mcp-server/build.gradle.kts:19"}], "services": [{"name": "the deployed backend", "at": "common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:27"}]}` | run is the task of the application plugin (mcp-server/build.gradle.kts:5). | not measured |  |  |  |  |  | 3001 | mcp-server/src/main/kotlin/main.kt:16 |  |  |
| builds | :app |  |  | . | ./gradlew, :app:assembleDebug | ci | dichiarato | .github/workflows/android.yml:33 | ./gradlew :app:assembleDebug | Builds the debug APK of the Android app. |  |  | `[{"root": ".", "argv": ["./gradlew", "kotlinUpgradeYarnLock"], "declared_in": ".github/workflows/android.yml:30"}]` | `{"tools": [{"name": "JDK 17", "at": ".github/workflows/android.yml:26"}, {"name": "Gradle", "at": ".github/workflows/android.yml:27"}]}` |  | not measured |  |  |  |  |  |  |  | .github/workflows/android.yml:60 |  |
| builds | :wearApp |  |  | . | ./gradlew, :wearApp:assembleDebug | ci | dichiarato | .github/workflows/wearos.yml:33 | ./gradlew :wearApp:assembleDebug | Builds the debug APK of the watch app. |  |  |  | `{"tools": [{"name": "JDK 17", "at": ".github/workflows/wearos.yml:28"}, {"name": "Gradle", "at": ".github/workflows/wearos.yml:30"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | :compose-web |  |  | . | ./gradlew, :compose-web:assemble | ci | dichiarato | .github/workflows/web.yml:33 | ./gradlew :compose-web:assemble | Assembles the Wasm web app. |  |  | `[{"root": ".", "argv": ["./gradlew", "kotlinUpgradeYarnLock"], "declared_in": ".github/workflows/web.yml:30"}]` | `{"tools": [{"name": "JDK 17", "at": ".github/workflows/web.yml:26"}, {"name": "Gradle", "at": ".github/workflows/web.yml:27"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | :compose-web |  |  | . | ./gradlew, :compose-web:wasmJsBrowserDistribution | ci | dichiarato | .github/workflows/build-and-publish-web.yml:29 | ./gradlew :compose-web:wasmJsBrowserDistribution | Builds the production distribution of the web app, in compose-web/build/dist/wasmJs/productionExecutable. |  |  |  | `{"tools": [{"name": "JDK 17", "at": ".github/workflows/build-and-publish-web.yml:24"}, {"name": "Gradle", "at": ".github/workflows/build-and-publish-web.yml:26"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | PeopleInSpaceSwiftUI |  |  | . | xcodebuild, -workspace, PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI.xcodeproj/project.xcworkspace, -configuration, Debug, -scheme, PeopleInSpaceSwiftUI, -sdk, iphonesimulator, ARCHS=arm64, EXCLUDED_ARCHS=x86_64, -derivedDataPath, build/dd | ci | dichiarato | .github/workflows/ios.yml:49 | xcodebuild -workspace | Builds the iOS app for the simulator; its build phase exports the shared Kotlin code to Swift. |  |  | `[{"root": ".", "argv": ["./gradlew", ":common:iosSimulatorArm64Test"], "declared_in": ".github/workflows/ios.yml:39"}]` | `{"tools": [{"name": "macOS 26", "at": ".github/workflows/ios.yml:19"}, {"name": "JDK 17", "at": ".github/workflows/ios.yml:26"}, {"name": "Gradle", "at": ".github/workflows/ios.yml:27"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | :common |  |  | . | .\gradlew.bat, :common:packNuget, --no-daemon, --stacktrace | ci | dichiarato | .github/workflows/windows.yml:57 | :common:packNuget --no-daemon --stacktrace | Builds the Windows native library and packs it with its C# bindings as the NuGet package PeopleInSpace.Kotlin, which the WinUI app needs. |  |  | `[{"root": ".", "argv": ["mkdir", "-p", "common/build/mingw-sqlite"], "declared_in": ".github/workflows/windows.yml:48"}, {"root": ".", "argv": ["cp", "/mingw64/lib/libsqlite3.a", "common/build/mingw-sqlite/libsqlite3.a"], "declared_in": ".github/workflows/windows.yml:49"}]` | `{"tools": [{"name": "Windows", "at": ".github/workflows/windows.yml:19"}, {"name": "JDK 17", "at": ".github/workflows/windows.yml:33"}, {"name": "Gradle", "at": ".github/workflows/windows.yml:36"}, {"name": "MSYS2 with mingw-w64-x86_64-sqlite3", "at": ".github/workflows/windows.yml:41"}], "env": [{"name": "KONAN_DATA_DIR", "at": "common/build.gradle.kts:214"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | :common |  |  | . | .\gradlew.bat, :common:packNuget | project | dichiarato | windows/README.md:41 | :common:packNuget | Packs the NuGet package PeopleInSpace.Kotlin, on Windows. |  |  |  | `{"tools": [{"name": "JDK 17", "at": "windows/README.md:12"}, {"name": "MSYS2 with mingw-w64-x86_64-sqlite3", "at": "windows/README.md:16"}], "files": [{"name": "common/build/mingw-sqlite/libsqlite3.a", "at": "windows/README.md:29"}], "env": [{"name": "KONAN_DATA_DIR", "at": "common/build.gradle.kts:214"}]}` |  | not measured |  | yes | common/build.gradle.kts:164 |  |  |  |  |  |  |
| builds | PeopleInSpace.Windows.WinUiApp |  |  | . | dotnet, build, windows\PeopleInSpace.Windows.sln, --configuration, Release, -p:Platform=x64, --no-restore | ci | dichiarato | .github/workflows/windows.yml:72 | dotnet build windows\PeopleInSpace.Windows.sln | Builds the WinUI solution in release for x64. |  |  | `[{"root": ".", "argv": [".\\gradlew.bat", ":common:packNuget", "--no-daemon", "--stacktrace"], "declared_in": ".github/workflows/windows.yml:57"}, {"root": ".", "argv": ["dotnet", "restore", "windows\\PeopleInSpace.Windows.sln"], "declared_in": ".github/workflows/windows.yml:69"}]` | `{"tools": [{"name": "Windows", "at": ".github/workflows/windows.yml:19"}, {"name": ".NET 10", "at": ".github/workflows/windows.yml:54"}], "env": [{"name": "NUGET_PACKAGES", "at": ".github/workflows/windows.yml:23"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | :backend |  |  | . | ./gradlew, :backend:shadowJar | project | dichiarato | README.md:136 | ./gradlew :backend:shadowJar | Builds the backend's fat jar, backend/build/libs/backend-all.jar. |  |  |  |  |  | not measured |  | yes | backend/build.gradle.kts:53 |  |  |  |  |  |  |
| builds | :mcp-server |  |  | . | gradle, shadowJar | project | dichiarato | README.md:183 | run gradle `shadowJar` task | Builds the MCP server's fat jar, mcp-server/build/libs/serverAll.jar. |  |  |  |  | The README writes the task in a sentence; from the root the same name also builds the backend's jar. | not measured |  | yes | mcp-server/build.gradle.kts:27 |  |  |  |  |  |  |
| prepares | PeopleInSpace |  |  | . | ./gradlew, kotlinUpgradeYarnLock | ci | dichiarato | .github/workflows/web.yml:30 | ./gradlew kotlinUpgradeYarnLock | Updates the yarn lock of the Kotlin web tooling before the build. |  |  |  | `{"tools": [{"name": "JDK 17", "at": ".github/workflows/web.yml:26"}, {"name": "Gradle", "at": ".github/workflows/web.yml:27"}]}` |  | not measured |  |  |  |  |  |  |  | .github/workflows/android.yml:30 | :compose-web, :db |
| prepares | :ios-export |  | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI.xcodeproj/project.pbxproj | . | ./gradlew, :ios-export:embedSwiftExportForXcode | project | dichiarato | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI.xcodeproj/project.pbxproj:276 | ./gradlew :ios-export:embedSwiftExportForXcode | Generates the Swift modules of the shared Kotlin code for the iOS app. |  |  |  | `{"env": [{"name": "OVERRIDE_KOTLIN_BUILD_IDE_SUPPORTED", "at": "PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI.xcodeproj/project.pbxproj:276"}], "tools": [{"name": "Xcode", "at": "README.md:116"}]}` | A build phase of Xcode: it runs inside xcodebuild, with the variables Xcode sets. | not measured |  |  |  |  |  |  |  | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI.xcodeproj/project.pbxproj:259 | PeopleInSpaceSwiftUI |
| prepares | PeopleInSpace.Windows.WinUiApp |  |  | . | dotnet, restore, windows\PeopleInSpace.Windows.sln | ci | dichiarato | .github/workflows/windows.yml:69 | dotnet restore windows\PeopleInSpace.Windows.sln | Restores the packages of the WinUI solution, with the local PeopleInSpace.Kotlin. |  |  | `[{"root": ".", "argv": [".\\gradlew.bat", ":common:packNuget", "--no-daemon", "--stacktrace"], "declared_in": ".github/workflows/windows.yml:57"}]` | `{"tools": [{"name": ".NET 10", "at": ".github/workflows/windows.yml:54"}], "env": [{"name": "NUGET_PACKAGES", "at": ".github/workflows/windows.yml:23"}], "files": [{"name": "build/PeopleInSpace.KotlinVersions.props, written by packNuget", "at": "windows/Directory.Build.props:4"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | :common |  |  | . | mkdir, -p, common/build/mingw-sqlite | ci | dichiarato | .github/workflows/windows.yml:48 | mkdir -p common/build/mingw-sqlite | Creates the folder of the static SQLite the Windows library links. |  |  |  | `{"tools": [{"name": "MSYS2", "at": ".github/workflows/windows.yml:39"}]}` | Runs in the MSYS2 shell (windows.yml:46). | not measured |  |  |  |  |  |  |  |  |  |
| prepares | :common |  |  | . | cp, /mingw64/lib/libsqlite3.a, common/build/mingw-sqlite/libsqlite3.a | ci | dichiarato | .github/workflows/windows.yml:49 | cp /mingw64/lib/libsqlite3.a | Stages the static SQLite the Windows library links. |  |  | `[{"root": ".", "argv": ["mkdir", "-p", "common/build/mingw-sqlite"], "declared_in": ".github/workflows/windows.yml:48"}]` | `{"tools": [{"name": "MSYS2 with mingw-w64-x86_64-sqlite3", "at": ".github/workflows/windows.yml:41"}]}` | Runs in the MSYS2 shell (windows.yml:46). | not measured |  |  |  |  |  |  |  |  |  |
| prepares | :common |  |  | . | pacman, -S, --needed, mingw-w64-x86_64-sqlite3 | project | dichiarato | windows/README.md:24 | pacman -S --needed mingw-w64-x86_64-sqlite3 | Installs the MinGW SQLite package, from an MSYS2 shell. |  |  |  | `{"tools": [{"name": "MSYS2", "at": "windows/README.md:16"}]}` |  | not measured |  | yes |  |  |  |  |  |  |  |
| prepares | :common |  |  | . | New-Item, -ItemType, Directory, -Force, common\build\mingw-sqlite, \|, Out-Null | project | dichiarato | windows/README.md:28 | New-Item -ItemType Directory -Force common\build\mingw-sqlite | Creates the folder of the static SQLite, from PowerShell. |  |  |  |  |  | not measured |  | yes |  |  | yes |  |  |  |  |
| prepares | :common |  |  | . | Copy-Item, C:\msys64\mingw64\lib\libsqlite3.a, common\build\mingw-sqlite\libsqlite3.a | project | dichiarato | windows/README.md:29 | Copy-Item C:\msys64\mingw64\lib\libsqlite3.a | Stages the static SQLite the Windows library links, from PowerShell. |  |  | `[{"root": ".", "argv": ["pacman", "-S", "--needed", "mingw-w64-x86_64-sqlite3"], "declared_in": "windows/README.md:24"}, {"root": ".", "argv": ["New-Item", "-ItemType", "Directory", "-Force", "common\\build\\mingw-sqlite"], "declared_in": "windows/README.md:28"}]` |  |  | not measured |  | yes |  |  | yes |  |  |  |  |
| prepares | PeopleInSpace.Windows.WinUiApp |  |  | . | Get-ChildItem, windows\obj\packages\microsoft.windowsappsdk.runtime\*\tools\MSIX\win10-x64\*.msix, \|, ForEach-Object, {, Add-AppxPackage, $_.FullName, } | project | dichiarato | windows/README.md:52 | Get-ChildItem windows\obj\packages\microsoft.windowsappsdk.runtime | Registers the Windows App SDK runtime once, from PowerShell. |  |  | `[{"root": ".", "argv": ["dotnet", "restore", "windows\\PeopleInSpace.Windows.sln"], "declared_in": "windows/README.md:42"}]` |  | The command goes on to windows/README.md:53. | not measured |  | yes |  |  | yes |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | before | rests_on | needs | note | in_daodan | surface | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | PeopleInSpaceSwiftUI | iOS app | . | xcrun, simctl, launch, booted, dev.johnoreilly.peopleinspace | proposal | proposto | Starts the iOS app on the booted simulator. | The README only says to open the project in Xcode and run it; CI builds, boots and installs on a simulator, and simctl launch starts an installed app by the bundle identifier of the target. | `[{"root": ".", "argv": ["xcodebuild", "-workspace", "PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI.xcodeproj/project.xcworkspace", "-configuration", "Debug", "-scheme", "PeopleInSpaceSwiftUI", "-sdk", "iphonesimulator", "ARCHS=arm64", "EXCLUDED_ARCHS=x86_64", "-derivedDataPath", "build/dd"], "declared_in": ".github/workflows/ios.yml:49"}, {"root": ".", "argv": ["xcrun", "simctl", "boot", "$UDID"], "declared_in": ".github/workflows/ios.yml:75"}, {"root": ".", "argv": ["xcrun", "simctl", "install", "$UDID", "build/dd/Build/Products/Debug-iphonesimulator/PeopleInSpaceSwiftUI.app"], "declared_in": ".github/workflows/ios.yml:77"}]` | .github/workflows/ios.yml:49, .github/workflows/ios.yml:75, .github/workflows/ios.yml:77, PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI.xcodeproj/project.pbxproj:518, README.md:120 | `{"tools": [{"name": "Xcode", "at": "README.md:116"}, {"name": "JDK 17", "at": "README.md:116"}], "services": [{"name": "the deployed backend", "at": "common/src/commonMain/kotlin/dev/johnoreilly/common/remote/PeopleInSpaceApi.kt:27"}]}` | No surface: Daodan's list has none for iOS. | not measured | ios |  |
| starts |  |  | . | ./gradlew, :compose-web:wasmJsBrowserDevelopmentRun | proposal | proposto | Starts the backend, the MCP server and the clients one after the other, the web app last. | No file starts everything together; the parts have one start each and none needs another one running on the same machine. | `[{"root": ".", "argv": ["./gradlew", ":backend:run"], "declared_in": "README.md:125"}, {"root": ".", "argv": ["./gradlew", ":mcp-server:run"], "declared_in": "mcp-server/build.gradle.kts:24"}, {"root": ".", "argv": ["./gradlew", ":app:installDebug"], "declared_in": "README.md:118"}, {"root": ".", "argv": ["./gradlew", ":wearApp:installDebug"], "declared_in": "README.md:119"}, {"root": ".", "argv": ["./gradlew", ":compose-desktop:run"], "declared_in": "README.md:121"}]` | README.md:118, README.md:119, README.md:121, README.md:122, README.md:125, mcp-server/build.gradle.kts:24 |  | The starts of backend, MCP server and desktop stay running, each in its own terminal. The clients and the MCP server call the literal https://people-in-space-proxy.ew.r.appspot.com (PeopleInSpaceApi.kt:27) and not a local backend. The iOS app needs macOS and the WinUI app needs Windows, so they are not in the list. | not measured |  | yes |
| debug | :compose-desktop | Desktop app | . | ./gradlew, :compose-desktop:run, --debug-jvm | proposal | proposto | Starts the desktop app waiting for a debugger. | run is the JavaExec task of the application plugin and --debug-jvm is Gradle's documented option that starts it waiting for a JDWP debugger. |  | README.md:121, compose-desktop/build.gradle.kts:5 |  |  | not measured | desktop |  |
| debug | :mcp-server |  | . | ./gradlew, :mcp-server:run, --debug-jvm | proposal | proposto | Starts the MCP server waiting for a debugger. | run is the JavaExec task of the application plugin and --debug-jvm is Gradle's documented option that starts it waiting for a JDWP debugger. |  | mcp-server/build.gradle.kts:5, mcp-server/build.gradle.kts:24 |  |  | not measured |  |  |
| debug | :backend | API docs | backend/build/libs | java, -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=5005, -Xmx64m, -jar, backend-all.jar | proposal | proposto | Starts the backend's fat jar with a JDWP port. | The fat jar is started by java in app.yaml and JDWP is the JVM's documented way to attach a debugger. | `[{"root": ".", "argv": ["./gradlew", ":backend:shadowJar"], "declared_in": "README.md:136"}]` | backend/src/jvmMain/appengine/app.yaml:4, README.md:136, README.md:137 | `{"env": [{"name": "PORT", "at": "backend/src/jvmMain/kotlin/Server.kt:32"}]}` |  | not measured |  |  |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PORT | The port the backend listens on, 8080 without it. | no | :backend | starts, debug | backend/src/jvmMain/kotlin/Server.kt:32 | no | backend/src/jvmMain/kotlin/Server.kt:32 |  |
| KONAN_DATA_DIR | The folder of the Kotlin/Native toolchain, read on Windows to copy libssp.a. | no | :common | builds | common/build.gradle.kts:214 | no | common/build.gradle.kts:214 | `[{"where": "docs", "at": "windows/README.md:69", "how": "empty"}]` |
| OVERRIDE_KOTLIN_BUILD_IDE_SUPPORTED | With the value YES the Xcode build skips the Gradle export of the shared code. | no | PeopleInSpaceSwiftUI | builds, prepares | PeopleInSpaceSwiftUI/PeopleInSpaceSwiftUI.xcodeproj/project.pbxproj:276 | no |  |  |
| NUGET_PACKAGES | The folder NuGet restores packages into, set by CI inside the checkout; NuGet reads it. | no | PeopleInSpace.Windows.WinUiApp | builds, prepares | .github/workflows/windows.yml:23 | no |  | `[{"where": "ci", "at": ".github/workflows/windows.yml:23", "how": "reference"}]` |
| MAESTRO_VERSION | The version of Maestro the CI downloads. | no | :app, PeopleInSpaceSwiftUI | tests | .github/workflows/android.yml:70, .github/workflows/ios.yml:60 | yes |  | `[{"where": "ci", "at": ".github/workflows/android.yml:77", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ios.yml:67", "how": "literal"}]` |
| MAESTRO_DRIVER_STARTUP_TIMEOUT | How long Maestro waits for its iOS driver; Maestro reads it. | no | PeopleInSpaceSwiftUI | tests | .github/workflows/ios.yml:72 | no |  | `[{"where": "ci", "at": ".github/workflows/ios.yml:72", "how": "literal"}]` |
| APP_ID | The identifier of the app the Maestro flow opens, passed with -e. | no | :app, PeopleInSpaceSwiftUI | tests | maestro/PeopleInSpace.flow:2 | yes |  | `[{"where": "ci", "at": ".github/workflows/android.yml:89", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ios.yml:78", "how": "literal"}, {"where": "docs", "at": "README.md:129", "how": "literal"}]` |
| GITHUB_TOKEN | The token of the workflow that pushes the web build to the gh-pages branch. | yes | :compose-web | release | .github/workflows/build-and-publish-web.yml:40 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-and-publish-web.yml:40", "how": "secret"}]` |
| JAVA_HOME | The JDK the Gradle wrapper runs on; without it the wrapper takes java from the path. | no | PeopleInSpace | tests, starts, builds, prepares, debug | gradlew:120 | no |  |  |
| JAVA_OPTS | Options of the JVM for the Gradle wrapper. | no | PeopleInSpace | tests, starts, builds, prepares, debug | gradlew:242 | no |  |  |
| GRADLE_OPTS | Options of the JVM for the Gradle wrapper. | no | PeopleInSpace | tests, starts, builds, prepares, debug | gradlew:242 | no |  |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Where the backend the clients call is deployed: the arrow from the Remote API clients to the People endpoints. | The clients call the literal https://people-in-space-proxy.ew.r.appspot.com (PeopleInSpaceApi.kt:27) and the only deployment file is app.yaml for App Engine; no file holds the project id, so that this address is this backend rests on the README (lines 76 and 97) and on the equal path /astros.json. |
| The hosts of the astronaut photos (Coil's AsyncImage on Android, Wear OS, desktop and web, SwiftUI's AsyncImage, a BitmapImage on Windows). | The URL of each photo comes in the data from The Space Devs (the snapshot in PeopleData.kt names thespacedevs-prod.nyc3.digitaloceanspaces.com): no line of the project names a host, so no node is drawn. |
| Open Notify (http://api.open-notify.org), which the backend sets as base address of the people client at Server.kt:26. | The backend never calls fetchPeople, the only request that uses that address (its position request goes to wheretheiss.at), so no call to Open Notify exists and no node is drawn. |
| Who calls GET /iss-now.json, GET /astros_local.json and GET /docs of the backend. | No code of the repository requests them; the README opens /astros_local.json in a browser, on port 9090 while the code listens on PORT or 8080. |
| A refresh from the network in the iOS app. | The refresh and Try Again buttons only ask Koin for a view model again (ContentView.swift:46 and 99), no Swift line calls refresh(), and a new PersonListViewModel only subscribes to the flows of the single repository (PersonListViewModel.kt:17, PeopleInSpaceRepository.kt:36), which fetches when it is created: the buttons fetch nothing, so the iOS app is not an entry of People synchronisation beyond its start. |
| The deep link peopleinspace://person declared for the Android app's MainActivity (app/src/main/AndroidManifest.xml:29). | No code of the Android app reads the intent: the link opens the app on its start destination, and no flow is drawn for it. |
| The paths of the MCP server's SSE transport. | The routes are registered by the SDK's mcp { } block (mcp-server/src/main/kotlin/server.kt:89): no line of the project writes a path. |
| The second Xcode target PeopleInSpaceMac and the Embed Watch Content and Embed Foundation Extensions phases of the iOS target. | The Mac target compiles one tracked file, ISSPositionScreen.swift (project.pbxproj:285), which belongs to the iOS app; its folder PeopleInSpaceMac (entitlements, project.pbxproj:311) and any entry point are not in the checkout, no CI job builds it, and the two embed phases of the iOS target name parts with no sources: no macOS, watchOS or widget part is drawn. |
| Whether the gh-pages branch is served, and at which address. | The workflow only pushes the build to the branch; the Pages settings live in the repository's settings on GitHub. |
| Folders owned by no node: .github (the CI workflows the devops flows cite), maestro (the UI flow shared by the Android and iOS apps), gradle (version catalog and wrapper), kotlin-js-store (the yarn lock of the Wasm tooling), .junie (guidelines for a coding agent), screenshots (images of the README). | Tooling, generated lock files and documentation: no part of the running product. |
| Parts of the Common module with no node of their own: the Koin wiring (di folders), the console main of common/src/jvmMain/kotlin/dev/johnoreilly/commom/Main.kt, and common/common.podspec. | The wiring is plumbing between the nodes; Main.kt prints the people list on the console, the README names it among the targets (line 13), and no file of the project starts it; the podspec is a leftover of a CocoaPods integration the build file no longer configures. |
| Whether a tap on a person's button of the Wear OS tile shows that person. | The deep link holds the name between literal braces (PeopleInSpaceList.kt:176) while the details screen looks the name up by equality (PersonDetailsViewModel.kt:15): by reading, the screen opens and finds nobody, but the link was not followed. |
| The photos of the people in the Wear OS tile. | The tile builds an image request per person with no address (PeopleInSpaceTile.kt:46) and its buttons show only names (PeopleInSpaceList.kt:134): no download is drawn. |
| The deep link peopleinspace://peopleinspace.dev/issMap of the Wear OS app (and the other two links, from outside the app). | The navigation declares it and the manifest accepts it from any app, and no code of the project opens it: it is an entry of ISS position display with no caller. |
| Which cache folder the map snapshots of the two map widgets use. | The app sets osm as the tile cache at start (PeopleInSpaceApplication.kt:26), then the widget code loads the library's settings from its preferences (Fetch.kt:50, GeoUtils.kt:120), which the library may use to set another folder: no line of the project says which one holds. |
| The user's own location on the iOS map. | The map asks to show it (NativeISSMapView.swift:19, showsUserLocation) and Info.plist holds no location usage text: whether iOS ever shows it could not be established, so no flow is drawn. |
| The worker compose-web/src/wasmJsMain/resources/sqljs.worker.js. | No line of the project names it: the web database driver is created with the default worker of the npm package @cashapp/sqldelight-sqljs-worker (Koin.wasmJs.kt:25, db/build.gradle.kts:47). |
| Renovate, configured by renovate.json. | Only the configuration is in the repository: where and when it runs is not, so it is in graph.json as an external and has no node here. |

### Of the graph

| what | class |
| --- | --- |
| the client of the people list calls a literal https address, not a name the project configures: that it is the backend module rests on the README and on the equal path /astros.json | deployed_address |
| fetchISSPosition calls /v1/satellites/25544 of wheretheiss.at, also when the backend calls it to answer /iss-now.json: joined to a route of the backend it is false; the README (lines 17 to 19) says the position is served through the backend, the code and README line 97 say otherwise | forbidden_link |
| GET /iss-now.json, GET /astros_local.json and GET /docs of the backend have no caller in the repository | no_caller |
| the backend sets baseUrl of the people client to http://api.open-notify.org (Server.kt:26) and never calls fetchPeople: no call to Open Notify exists | overridden_constant |
| the paths of the MCP server's SSE transport are registered by the SDK's mcp block (server.kt:89): no line of the project writes them | sdk_routes |
| the handlers of the backend's routes and of the MCP tool are lambdas inside main and configureServer: each binds to the enclosing function | anonymous_handler |
| the repository, the API clients and the platform modules are wired by Koin annotations and its compiler plugin: a call through PeopleInSpaceRepositoryInterface reaches PeopleInSpaceRepository by that wiring, not by a line; the Windows client builds the same graph by hand | dependency_injection |
| ISSMapView, NativeModule and ContextWrapper are expect declarations of the nonWindows source set with one actual per target: which one runs depends on the target | expect_actual |
| the Swift names (di, remote, viewmodel, ui, personListViewModel) are generated from :common by Swift Export during the Xcode build: they are in no tracked file, so the Swift calls bind by name only | swift_export |
| the C# classes PeopleInSpaceClient, PersonListUiState, IssPositionUiState, Assignment and IssPosition are generated by :common:packNuget in a NuGet package that is not tracked: the C# calls bind by name only (RefreshAsync is the suspend function refresh) | generated_binding |
| peopleInSpaceQueries and PeopleInSpaceDatabase are generated by SQLDelight from PeopleInSpace.sq: selectAll, insertItem and deleteAll bind to the labels of that file | generated_queries |
| the photos of the people are loaded from the URL in the data (Coil's AsyncImage on Android, Wear OS, desktop and web, SwiftUI's AsyncImage, BitmapImage on Windows): no line names the host | dynamic_host |
| the map tiles are downloaded and cached by osmdroid and the Apple map is drawn by MapKit: no line of the project holds the address of a tile | library_access |
| no line of code uses compose-web/src/wasmJsMain/resources/sqljs.worker.js and common/common.podspec; the two files of app glance/util are commented out | unused_file |
| the Xcode target PeopleInSpaceMac compiles only ISSPositionScreen.swift and its own folder is not in the checkout: it is not a module here | partial_target |
| the registries the builds download from (Google, Maven Central, the Gradle plugin portal, androidx.dev snapshots, nuget.org, the yarn registry) are not listed as externals | package_registries |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | No part of the system asks a person or a client to sign in. | The backend's routes, the MCP server and the clients hold no identity check; the Authorization header is only allowed by CORS (Server.kt:43). | no_login |
| :compose-web | The port of the web development server. | It is the default of the webpack development server the Kotlin plugin starts; no file of the project names it. | port_not_declared |
| :backend | Whether ./gradlew :backend:run names a task. | The README writes it, but the module applies no application plugin and declares a JVM executable of the multiplatform plugin (backend/build.gradle.kts:16), whose run task has a name of its own: only a Gradle run can say what run resolves to. | not_established |
| :backend | The JDK the backend needs. | The README asks for JDK 17 (line 116), the module compiles for JVM 21 (backend/build.gradle.kts:14) with no toolchain, App Engine runs Java 21 (app.yaml:2), and no CI workflow builds or tests it. | not_established |
| :common | The build task :common:compileDebugSources of .junie/guidelines.md (line 6). | Only those instructions write it, as a task and not as a command; the module's Android target is a multiplatform library with no debug variant in the build file. | not_established |
| :common | The task syncFramework that common/common.podspec runs. | The build file does not apply the CocoaPods plugin that gives the task: the podspec is a leftover. | not_established |
| :app | The location of the Android SDK the Gradle builds need. | local.properties is ignored by git (.gitignore:16) and no tracked file names the variable of the SDK. | not_established |
| :backend | The Google Cloud project and the credentials of gcloud app deploy. | Only app.yaml and the command of the README (line 137) are in the repository. | outside_repository |
| :compose-web | The settings of GitHub Pages. | The workflow pushes the branch gh-pages; whether and where it is served is in the settings of the repository on GitHub. | outside_repository |
| :backend | gcloud app deploy backend/build/libs/backend-all.jar --appyaml=backend/src/jvmMain/appengine/app.yaml (README.md:137). | A release. | other_kind |
| :compose-web | The sed that rewrites /sql-wasm.wasm in the built files (build-and-publish-web.yml:35) and the deploy to GitHub Pages (line 38). | Steps of a release. | other_kind |
| :common | The PowerShell check that the NuGet package holds runtimes/win-x64/native/kn_peopleinspace_kotlin.dll (windows.yml:61). | A check of a build output in CI. | other_kind |
| :app | The tasks of the Gradle versions plugin (app/build.gradle.kts:4). | A report of dependency updates; no file runs it. | other_kind |
| :compose-desktop | The desktop app has no tests. | The module holds one source file, main.kt. | no_tests |
| :compose-web | The web app has no tests. | The module has only the wasmJsMain sources. | no_tests |
| :db | The database module has no tests. | The module has only the commonMain sources and the SQLDelight files. | no_tests |
| :mcp-server | The MCP server has no tests. | The module has only its two main sources and no test dependency. | no_tests |
| PeopleInSpace.Windows.WinUiApp | The Windows app has no tests. | The solution has one project, and windows/LIMITATIONS.md (line 60) says there are no automated UI tests. | no_tests |
| PeopleInSpaceSwiftUI | The iOS app has only the Maestro flow. | The Xcode project has two application targets and no test target. | no_unit_tests |
| :wearApp | Wear OS app: no test on a watch or an emulator. | Its Compose tests run on the JVM with Robolectric (wearos.yml:35) and are written here as unit tests. | no_ui_tests |
| :compose-desktop | Desktop app. | The module has no tests; the shared Compose tests of :common cover only the coordinate card, which the desktop app does not show. | no_ui_tests |
| :compose-web | Web app. | The module has no tests and no browser test is declared. | no_ui_tests |
| PeopleInSpace.Windows.WinUiApp | Windows app. | windows/LIMITATIONS.md (line 60) says there are no automated UI tests. | no_ui_tests |
| :backend | API docs. | The backend's tests cover the people repository only. | no_ui_tests |
| :app | No debug command. | The debugger attaches from Android Studio; no file declares a command. | no_debug |
| :wearApp | No debug command. | The debugger attaches from Android Studio; no file declares a command. | no_debug |
| :compose-web | No debug command. | The app runs in the browser, whose own tools debug it. | no_debug |
| PeopleInSpaceSwiftUI | No debug command. | The debugger attaches from Xcode; no file declares a command and no shared scheme is tracked. | no_debug |
| PeopleInSpace.Windows.WinUiApp | No debug command. | No launch configuration is tracked and .NET has no command-line attach among the conventions used here. | no_debug |
