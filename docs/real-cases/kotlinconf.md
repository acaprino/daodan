# KotlinConf (`kotlinconf`)

Written by `python tests/references/case_pages.py` from the references in `examples/kotlinconf/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/JetBrains/kotlinconf-app |
| commit | 146e891c150cd1062c6f6c78847ea0aa17fb379d |
| licence | Apache-2.0 |
| why | Kotlin Multiplatform app (Android, iOS through Xcode and SwiftPM, desktop, Wasm/JS web) with a Ktor back end that embeds a Kotlin/JS admin front end, all in one Gradle build |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 87 |
| flows | 34 |
| flow steps | 151 |
| modules | 12 |
| entry points | 123 |
| routes joined to callers | 24 |
| external calls | 10 |
| stores | 26 |
| declared commands | 19 |
| proposed commands | 3 |
| environment variables | 9 |
| of which secret | 2 |
| logins | 3 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| KotlinConf | altro |  |  |  | The official app of the KotlinConf conference: one shared interface for Android, iOS, desktop and web, a Ktor backend with its database, and an admin panel the backend serves. | . | `[{"at": "settings.gradle.kts:3", "has": "rootProject.name = \"KotlinConfApp\""}]` |  |  |  |  |  |  |
| Attendee | attore | external |  |  | Who attends the conference and uses the app: reads the schedule, bookmarks sessions, votes and comments. |  | `[{"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:274", "has": "entry<ScheduleScreen>"}]` | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:274 |  |  |  |  |  |
| Administrator | attore | external |  |  | Who knows the admin token and reads votes and feedback in the admin panel. |  | `[{"at": "app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:94", "has": "Admin token"}]` | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:94 |  |  |  |  |  |
| Developer | attore | external |  |  | Who develops and releases the app: uses the developer menu and runs the release preparation. |  | `[{"at": "gradle/releases.gradle.kts:24", "has": "prepareRelease"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/DeveloperMenuScreen.kt:223", "has": "available only for testing purposes"}]` | gradle/releases.gradle.kts:24, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/DeveloperMenuScreen.kt:223 |  |  |  |  |  |
| Android phone | dispositivo | external |  |  | The Android device the app runs on (minSdk 28). |  | `[{"at": "app/androidApp/src/main/AndroidManifest.xml:27", "has": "android.intent.category.LAUNCHER"}]` | app/androidApp/src/main/AndroidManifest.xml:20, app/androidApp/build.gradle.kts:40 |  |  |  |  |  |
| iPhone or iPad | dispositivo | external |  |  | The iOS device the app runs on (device families 1 and 2, iOS 16 or later). |  | `[{"at": "app/iosApp/iosApp/Info.plist:34", "has": "UIDeviceFamily"}]` | app/iosApp/iosApp/Info.plist:34, app/iosApp/KotlinConf.xcodeproj/project.pbxproj:274 |  |  |  |  |  |
| Computer | dispositivo | external |  |  | The computer with a JVM the desktop app runs on. |  | `[{"at": "app/desktopApp/build.gradle.kts:19", "has": "compose.desktop"}]` | app/desktopApp/build.gradle.kts:19 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser that runs the web app (Wasm or JS) and the admin panel. |  | `[{"at": "app/webApp/build.gradle.kts:14", "has": "browser {"}]` | app/webApp/build.gradle.kts:14, app/adminApp/build.gradle.kts:14 |  |  |  |  |  |
| Sessionize | servizio o API | external |  |  | The service where the organisers keep sessions and speakers: the backend reads its All view and its images. |  | `[{"at": "backend/src/main/resources/application.yaml:14", "has": "sessionize.com/api/v2"}]` | backend/src/main/resources/application.yaml:14, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/SessionizeService.kt:53 | piattaforma di integrazione | source of the schedule and the speakers | scheduled API calls |  |  |
| Firebase Cloud Messaging | servizio o API | external |  |  | The service that delivers push notifications: the app subscribes to the topic ScheduleUpdates. |  | `[{"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:117", "has": "subscribeToTopic"}, {"at": "app/iosApp/iosApp/iOSApp.swift:43", "has": "FirebaseApp.configure()"}]` | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:113, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/AppInit.kt:60, app/androidApp/build.gradle.kts:7, app/iosApp/iosApp/iOSApp.swift:43 | provider | push notifications | topic subscription from the device | firebase.messaging |  |
| Postgres | database | external |  |  | The PostgreSQL server the backend connects to when DB0_HOST is set. |  | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt:43", "has": "jdbc:postgresql://"}]` | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt:43, backend/src/main/resources/application.yaml:24 | provider | production database | JDBC connection | postgresql |  |
| H2 database file | filesystem | external |  |  | The file ./kotlinconfg in the backend's working folder: the H2 database used when no host is configured. |  | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt:50", "has": "jdbc:h2:file:./kotlinconfg"}]` | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt:50 |  |  |  |  |  |
| Heroku | servizio o API | external |  |  | The platform for which Procfile and app.json describe the build and the start of the backend. |  | `[{"at": "app.json:6", "has": "Heroku will run"}, {"at": "Procfile:1", "has": "backend/build/libs/backend.jar"}]` | Procfile:1, app.json:7 | provider | hosting of the backend | deploy of the jar from the repository | heroku |  |
| Github Pages | servizio o API | external |  |  | The static site the workflow publishes the web app to. |  | `[{"at": ".github/workflows/web-deploy.yml:56", "has": "actions/deploy-pages"}]` | .github/workflows/web-deploy.yml:56 | provider | hosting of the web app | publication from a workflow | github.pages |  |
| Github Actions | servizio o API | external |  |  | The service that builds every app, runs the tests and publishes the web app. |  | `[{"at": ".github/workflows/build-all.yml:1", "has": "Build all apps"}]` | .github/workflows/build-all.yml:1, .github/workflows/web-deploy.yml:1 | provider | continuous integration | workflows started by pushes and pull requests | github.actions |  |
| App | applicazione |  | KotlinConf | Android phone, iPhone or iPad, Computer, Browser | The conference app: one Compose Multiplatform interface with its screens, logic and local store, started by four launcher modules, one per kind of device. | app/shared, app/ui-components, app/androidApp, app/desktopApp, app/webApp, app/iosApp | `[{"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/App.kt:20", "has": "fun App("}, {"at": "app/shared/build.gradle.kts:37", "has": "jvm()"}]` |  |  |  |  |  |  |
| Backend | servizio o API |  | KotlinConf | Heroku | The Ktor server: gives the schedule, the information and the documents of each year, collects consents, votes and feedback, and serves the admin panel. | backend/src/main/kotlin, backend/src/main/resources/application.yaml, backend/src/main/resources/logback.xml, backend/src/main/resources/years, backend/src/test, backend/build.gradle.kts, Procfile, app.json | `[{"at": "backend/src/main/resources/application.yaml:7", "has": "DiModuleKt.diModule"}, {"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/RoutesModule.kt:19", "has": "fun Application.routesModule()"}]` |  |  |  |  |  |  |
| Admin panel | applicazione |  | KotlinConf | Browser | The Compose HTML page the backend serves under /admin: with the admin token it shows the votes and the feedback of a year. | app/adminApp | `[{"at": "app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:60", "has": "KotlinConf Admin"}, {"at": "app/adminApp/build.gradle.kts:16", "has": "admin.js"}]` |  |  |  |  |  |  |
| Database | database |  | KotlinConf | Postgres, H2 database file | The backend's relational database, read and written with Exposed: users, consents, votes and feedback. | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt, backend/src/main/resources/db/migrations | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt:57", "has": "Database.connect(connectionPool)"}]` |  |  |  |  |  |  |
| Shared model | funzionalità |  | KotlinConf |  | The module :core: the serializable classes app, backend and admin panel exchange (conference, conference info, votes, configuration). | core | `[{"at": "core/src/commonMain/kotlin/org/jetbrains/kotlinconf/SharedModel.kt:8", "has": "class Conference("}, {"at": "backend/build.gradle.kts:25", "has": "project(\":core\")"}]` |  |  |  |  |  |  |
| Release script | funzionalità |  | KotlinConf |  | The Gradle tasks prepareRelease and updateVersion, which raise the version in the files of Android, iOS and the shared interface. | gradle/releases.gradle.kts | `[{"at": "gradle/releases.gradle.kts:33", "has": "tasks.register(\"updateVersion\")"}, {"at": "build.gradle.kts:34", "has": "gradle/releases.gradle.kts"}]` |  |  |  |  |  |  |
| User | entità |  | Database | Database | An installation of the app the backend knows: its id and the date it registered. | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema/Users.kt, store:database/Users | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema/Users.kt:6", "has": "object Users : Table()"}]` |  |  |  |  |  |  |
| Privacy consent | entità |  | Database | Database, Local store | A user's acceptance of the privacy notice for one year, kept in the database and, as a flag, in the app's local store. | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema/SignedPolicies.kt, store:database/SignedPolicies, store:settings/{year}_policySigned | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema/SignedPolicies.kt:9", "has": "object SignedPolicies : Table()"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt:47", "has": "key(\"policySigned\")"}]` |  |  |  |  |  |  |
| Vote | entità |  | Database | Database, Local store | The score (good, ok, bad) a user gives a session in a year, kept in the database and in the app's local store. | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema/Votes.kt, core/src/commonMain/kotlin/org/jetbrains/kotlinconf/SharedModel.kt::VoteInfo, store:database/Votes, store:settings/{year}_votes | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema/Votes.kt:7", "has": "object Votes : Table()"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt:53", "has": "key(\"votes\")"}]` |  |  |  |  |  |  |
| Feedback | entità |  | Database | Database | The free-text comment a user leaves on a session. | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema/Feedback.kt, core/src/commonMain/kotlin/org/jetbrains/kotlinconf/SharedModel.kt::FeedbackInfo, store:database/Feedback | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema/Feedback.kt:7", "has": "object Feedback : Table()"}]` |  |  |  |  |  |  |
| Applied migration | entità |  | Database | Database | The row that records a schema migration already run: version, name and date. | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema/MigrationRunner.kt::SchemaMigrations, store:database/schema_migrations | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema/MigrationRunner.kt:19", "has": "Table(\"schema_migrations\")"}]` |  |  |  |  |  |  |
| Schema migrations | funzionalità |  | Database |  | The runner that, when the repository is created, applies in order the numbered SQL files not yet recorded. | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema/MigrationRunner.kt, backend/src/main/resources/db/migrations | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema/MigrationRunner.kt:29", "has": "fun migrate("}]` |  |  |  |  |  |  |
| Schedule API | servizio o API |  | Backend |  | The route that gives the sessions and speakers of a year: from memory for the current year, from the archived file for the others. | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ScheduleRoutes.kt, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/ArchivedDataService.kt | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ScheduleRoutes.kt:28", "has": "get(\"conference\")"}]` |  |  |  |  |  | GET /{year}/conference |
| Conference info API | servizio o API |  | Backend |  | The routes of a year's information (days, partners, map data) and of the SVG files of logos and maps. | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ConferenceInfoRoutes.kt, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/ConferenceInfoService.kt, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/AssetService.kt | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ConferenceInfoRoutes.kt:31", "has": "get(\"conference-info\")"}]` |  |  |  |  |  | GET /{year}/conference-info, GET /{year}/partner-logos/{filename}, GET /{year}/maps/{filename} |
| Documents API | servizio o API |  | Backend |  | The route that gives a Markdown document of a year: notices, terms, code of conduct. | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/DocumentsRoutes.kt | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/DocumentsRoutes.kt:23", "has": "get(\"documents/{name}\")"}]` |  |  |  |  |  | GET /{year}/documents/{name} |
| Golden Kodee API | servizio o API |  | Backend |  | The route that gives the categories and nominees of a year's Golden Kodee awards. | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/GoldenKodeeRoutes.kt, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/GoldenKodeeService.kt | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/GoldenKodeeRoutes.kt:22", "has": "get(\"golden-kodee\")"}]` |  |  |  |  |  | GET /{year}/golden-kodee |
| Votes and feedback API | servizio o API |  | Backend |  | The routes a user reads their own votes with, votes a session and sends a comment. | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt::votingRoutes | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:40", "has": "route(\"vote\")"}, {"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:87", "has": "route(\"feedback\")"}]` |  |  |  |  |  | GET /{year}/vote, POST /{year}/vote, POST /{year}/feedback |
| Consent API | servizio o API |  | Backend |  | The routes that register a user with their consent for the year and say whether the consent is there. | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/UserRoutes.kt | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/UserRoutes.kt:24", "has": "post(\"sign\")"}]` |  |  |  |  |  | POST /{year}/sign, GET /{year}/sign |
| Admin API | servizio o API |  | Backend |  | The routes the admin token protects: forced synchronisation, simulated time, all the votes and all the feedback of a year. | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/AdminRoutes.kt, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/AdminDtos.kt, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/TimeRoutes.kt | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/AdminRoutes.kt:17", "has": "post(\"sessionizeSync\")"}, {"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:79", "has": "get(\"all\")"}]` |  |  |  |  |  | POST /sessionizeSync, POST /time/{timestamp}, GET /{year}/vote/all, GET /{year}/feedback/summary |
| Time and configuration API | servizio o API |  | Backend |  | The routes without a year: the server's time, the current year with the supported years, and the health check. | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/TimeRoutes.kt, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ConfigRoutes.kt, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/TimeService.kt, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/RoutesModule.kt | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/TimeRoutes.kt:21", "has": "get(\"time\")"}, {"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ConfigRoutes.kt:17", "has": "get(\"config\")"}, {"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/RoutesModule.kt:22", "has": "get(\"/healthz\")"}]` |  |  |  |  |  | GET /time, GET /config, GET /healthz |
| Image proxy | servizio o API |  | Backend |  | The route that forwards an image of Sessionize. | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ImageProxyRoutes.kt | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ImageProxyRoutes.kt:20", "has": "get(\"sessionize/image/{imageId}\")"}]` |  |  |  |  |  | GET /{year}/sessionize/image/{imageId} |
| Admin panel pages | servizio o API |  | Backend |  | The static files of the admin panel, taken from the resources admin/ packed into the backend. | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/AdminPanelRoutes.kt | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/AdminPanelRoutes.kt:11", "has": "staticResources(\"/admin\", \"admin\""}]` |  |  |  |  |  | GET /admin |
| Sessionize synchronisation | lavoro a orario |  | Backend |  | The loop that, from the creation of its service and then every sessionize.interval minutes, reads Sessionize, converts the data into the conference and keeps it in memory. | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/SessionizeService.kt, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/model/SessionizeData.kt | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/SessionizeService.kt:45", "has": "delay(sessionizeInterval.minutes)"}, {"at": "backend/src/main/resources/application.yaml:16", "has": "interval: 60"}]` |  |  |  |  |  |  |
| Data check at start | funzionalità |  | Backend |  | The module that at start checks archives, information, awards and documents of every supported year and writes the problems to the log. | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/StartupModule.kt | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/StartupModule.kt:10", "has": "fun Application.startupModule()"}]` |  |  |  |  |  |  |
| Token check | autenticazione |  | Backend |  | The plugin that reads the Bearer token and the two checks: the id of a registered user, or the admin token. | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/plugins/Authenticate.kt, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/utils.kt | `[{"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/plugins/Authenticate.kt:9", "has": "createRouteScopedPlugin(\"BearerChecker\")"}, {"at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/utils.kt:13", "has": "checkAdminKey"}]` |  |  |  |  |  |  |
| Android app | applicazione |  | App | Android phone | The module that starts the interface on Android: Application, MainActivity and the Google services. | app/androidApp | `[{"at": "app/androidApp/src/main/kotlin/org/jetbrains/kotlinconf/android/MainActivity.kt:39", "has": "App("}]` |  |  |  |  |  |  |
| iOS app | applicazione |  | App | iPhone or iPad | The Xcode project that starts the interface on iOS: the Swift delegate and the Kotlin functions it calls. | app/iosApp, app/shared/src/iosMain/kotlin/org/jetbrains/kotlinconf/main.ios.kt, app/shared/src/iosMain/kotlin/org/jetbrains/kotlinconf/IOSNotifications.kt | `[{"at": "app/iosApp/iosApp/ContentView.swift:6", "has": "Main_iosKt.MainViewController()"}]` |  |  |  |  |  |  |
| Desktop app | applicazione |  | App | Computer | The module that starts the interface in a Compose Desktop window. | app/desktopApp | `[{"at": "app/desktopApp/src/main/kotlin/org/jetbrains/kotlinconf/main.kt:41", "has": "App(graph)"}]` |  |  |  |  |  |  |
| Web app | applicazione |  | App | Browser, Github Pages | The module that starts the interface in the browser, in Wasm or in JS, inside index.html. | app/webApp | `[{"at": "app/webApp/src/webMain/kotlin/org/jetbrains/kotlinconf/main.kt:39", "has": "ComposeViewport"}]` |  |  |  |  |  |  |
| Privacy notice | schermata |  | App |  | The request of consent to the privacy notice: the first screen at the first start, and again before a vote without consent. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/AppPrivacyNoticePrompt.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/PrivacyNoticeViewModel.kt | `[{"at": "app/shared/src/commonMain/composeResources/values/strings.xml:65", "has": "privacy_notice_title\">Privacy notice"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:245", "has": "entry<StartPrivacyNoticeScreen>"}]` |  |  |  |  |  |  |
| Notifications | schermata |  | App |  | The second screen of the first start: the notification preferences and the permission to show them. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/StartNotificationsScreen.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/StartNotificationsViewModel.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/NotificationSettings.kt | `[{"at": "app/shared/src/commonMain/composeResources/values/strings.xml:74", "has": "notifications_title\">Notifications"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:266", "has": "entry<StartNotificationsScreen>"}]` |  |  |  |  |  |  |
| Schedule | schermata |  | App |  | The schedule by day and time slot, with search, filters and bookmarks: the main tab. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/ScheduleScreen.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/ScheduleViewModel.kt | `[{"at": "app/shared/src/commonMain/composeResources/values/strings.xml:7", "has": "nav_destination_schedule\">Schedule"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:274", "has": "entry<ScheduleScreen>"}]` |  |  |  |  |  |  |
| Session | schermata |  | Schedule |  | The detail of a session: description, speakers, room, bookmark, vote and comment. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SessionScreen.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SessionViewModel.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/Feedback.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/FeedbackViewModel.kt | `[{"at": "app/shared/src/commonMain/composeResources/values/strings.xml:124", "has": "session_title\">Session"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:338", "has": "entry<SessionScreen>"}]` |  |  |  |  |  |  |
| Speakers | schermata |  | App |  | The list of the speakers, with search. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SpeakersScreen.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SpeakersViewModel.kt | `[{"at": "app/shared/src/commonMain/composeResources/values/strings.xml:150", "has": "speakers_title\">Speakers"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:286", "has": "entry<SpeakersScreen>"}]` |  |  |  |  |  |  |
| Speaker | schermata |  | Speakers |  | The detail of a speaker with their sessions. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SpeakerDetailScreen.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SpeakerDetailViewModel.kt | `[{"at": "app/shared/src/commonMain/composeResources/values/strings.xml:159", "has": "speaker_detail_title\">Speaker"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:331", "has": "entry<SpeakerDetailScreen>"}]` |  |  |  |  |  |  |
| Golden Kodee | schermata |  | App |  | The categories and nominees of the Golden Kodee awards: the tab appears only when the data is there. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/GoldenKodeeScreen.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/GoldenKodeeViewModel.kt | `[{"at": "app/shared/src/commonMain/composeResources/values/strings.xml:14", "has": "golden_kodee_title\">Golden Kodee"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:292", "has": "entry<GoldenKodeeScreen>"}]` |  |  |  |  |  |  |
| Finalist | schermata |  | Golden Kodee |  | The detail of a nominee, finalist or winner, of a category. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/GoldenKodeeFinalistScreen.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/GoldenKodeeFinalistViewModel.kt | `[{"at": "app/shared/src/commonMain/composeResources/values/strings.xml:16", "has": "golden_kodee_finalist\">Finalist"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:300", "has": "entry<GoldenKodeeFinalistScreen>"}]` |  |  |  |  |  |  |
| Map | schermata |  | App |  | The map of the venue by floor, also opened on one room from a session. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/MapScreen.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/MapViewModel.kt | `[{"at": "app/shared/src/commonMain/composeResources/values/strings.xml:141", "has": "map_title\">Map"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:308", "has": "entry<MapScreen>"}]` |  |  |  |  |  |  |
| Info | schermata |  | App |  | The information menu: conference, venue, partners, code of conduct, settings, app and social links. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/InfoScreen.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/InfoViewModel.kt | `[{"at": "app/shared/src/commonMain/composeResources/values/strings.xml:30", "has": "info_title\">Info"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:315", "has": "entry<InfoScreen>"}]` |  |  |  |  |  |  |
| About the conference | schermata |  | Info |  | The presentation of the conference with the main events of its days. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/AboutConference.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/AboutConferenceViewModel.kt | `[{"at": "app/shared/src/commonMain/composeResources/values/strings.xml:41", "has": "about_conference_title\">About the conference"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:380", "has": "entry<AboutConferenceScreen>"}]` |  |  |  |  |  |  |
| Privacy notice for visitors | schermata |  | About the conference |  | The document of the privacy notice for the visitors of the conference. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/VisitorPrivacyNotice.kt | `[{"at": "app/shared/src/commonMain/composeResources/values/strings.xml:43", "has": "Privacy notice for visitors"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:396", "has": "entry<VisitorPrivacyNoticeScreen>"}]` |  |  |  |  |  |  |
| General Terms and Conditions | schermata |  | About the conference |  | The document of the general terms for the visitors of the conference. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/VisitorTermsOfUse.kt | `[{"at": "app/shared/src/commonMain/composeResources/values/strings.xml:86", "has": "general_terms\">General Terms and Conditions"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:405", "has": "entry<TermsOfUseScreen>"}]` |  |  |  |  |  |  |
| Partners | schermata |  | Info |  | The partners of the conference by level, with their logos. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/PartnersScreen.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/PartnersViewModel.kt | `[{"at": "app/shared/src/commonMain/composeResources/values/strings.xml:162", "has": "partners_title\">Partners"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:420", "has": "entry<PartnersScreen>"}]` |  |  |  |  |  |  |
| Partner | schermata |  | Partners |  | The detail of a partner: logo, name and description. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/PartnerDetailScreen.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/PartnerDetailViewModel.kt | `[{"at": "app/shared/src/commonMain/composeResources/values/strings.xml:174", "has": "partner_detail_title\">Partner"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:428", "has": "entry<PartnerDetailScreen>"}]` |  |  |  |  |  |  |
| Code of Conduct | schermata |  | Info |  | The document of the code of conduct, downloaded from the backend like the other documents. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/CodeOfConduct.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/DocumentsViewModel.kt | `[{"at": "app/shared/src/commonMain/composeResources/values/strings.xml:84", "has": "code_of_conduct\">Code of Conduct"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:390", "has": "entry<CodeOfConductScreen>"}]` |  |  |  |  |  |  |
| Settings | schermata |  | Info |  | The settings: colour theme and notification preferences. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SettingsScreen.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SettingsViewModel.kt | `[{"at": "app/shared/src/commonMain/composeResources/values/strings.xml:104", "has": "settings_title\">Settings"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:393", "has": "entry<SettingsScreen>"}]` |  |  |  |  |  |  |
| About the app | schermata |  | Info |  | The information about the app: repository, rating in the store, the app's documents, licenses and the hidden entry to the developer menu. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/AboutAppScreen.kt | `[{"at": "app/shared/src/commonMain/composeResources/values/strings.xml:19", "has": "about_app_title\">About the app"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:352", "has": "entry<AboutAppScreen>"}]` |  |  |  |  |  |  |
| KotlinConf App Privacy Notice | schermata |  | About the app |  | The document of the app's privacy notice. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/AppPrivacyNotice.kt | `[{"at": "app/shared/src/commonMain/composeResources/values/strings.xml:93", "has": "KotlinConf App Privacy Notice"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:399", "has": "entry<AppPrivacyNoticeScreen>"}]` |  |  |  |  |  |  |
| KotlinConf App Terms of Use | schermata |  | About the app |  | The document of the app's terms of use. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/AppTermsOfUse.kt | `[{"at": "app/shared/src/commonMain/composeResources/values/strings.xml:96", "has": "KotlinConf App Terms of Use"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:412", "has": "entry<AppTermsOfUseScreen>"}]` |  |  |  |  |  |  |
| Licenses | schermata |  | About the app |  | The libraries the app uses with their licenses, read from the file aboutlibraries.json packed in the resources. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/licenses | `[{"at": "app/shared/src/commonMain/composeResources/values/strings.xml:98", "has": "licenses_title\">Licenses"}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:365", "has": "entry<LicensesScreen>"}]` |  |  |  |  |  |  |
| Developer Menu | schermata |  | About the app |  | The testing menu that changes the app's flags: fake time, fake award data, debug logging. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/DeveloperMenuScreen.kt | `[{"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/DeveloperMenuScreen.kt:75", "has": "title = \"Developer Menu\""}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:444", "has": "entry<DeveloperMenuScreen>"}]` |  |  |  |  |  |  |
| Conference service | funzionalità |  | App |  | The singleton at the centre of the app: downloads the year's data, exposes agenda, speakers and information, and handles bookmarks, votes, consent, reminders and files. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt | `[{"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:47", "has": "class ConferenceService("}]` |  |  |  |  |  |  |
| Backend client | funzionalità |  | App |  | The two Ktor clients of the backend, without a year and with the year, and the choice of the address: production, or staging once the flags were changed. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/di/AppBindings.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/URLs.kt | `[{"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:35", "has": "class YearlyApi("}, {"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/di/AppBindings.kt:63", "has": "URLs.PRODUCTION_URL"}]` |  |  |  |  |  |  |
| Conference clock | funzionalità |  | App |  | The app's clock in the event's time zone, aligned to the backend's time, or fake for testing. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/TimeProvider.kt | `[{"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/TimeProvider.kt:34", "has": "class ServerBasedTimeProvider"}]` |  |  |  |  |  |  |
| Navigation | funzionalità |  | App |  | The typed routes, the five tabs and the passage between screens, also on the request of a notification. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation | `[{"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:105", "has": "fun NavHost("}]` |  |  |  |  |  |  |
| Local notifications | funzionalità |  | App |  | The service that schedules, shows and cancels notifications on the device, with one implementation per platform (an empty one on desktop). | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/LocalNotificationService.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/LocalNotificationId.kt, app/shared/src/androidMain/kotlin/org/jetbrains/kotlinconf/AndroidLocalNotificationService.kt, app/shared/src/iosMain/kotlin/org/jetbrains/kotlinconf/IOSLocalNotificationService.kt, app/shared/src/webMain/kotlin/org/jetbrains/kotlinconf/ServiceWorkerLocalNotificationService.kt, app/shared/src/jvmMain/kotlin/org/jetbrains/kotlinconf/EmptyLocalNotificationService.kt | `[{"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/LocalNotificationService.kt:5", "has": "interface LocalNotificationService"}]` |  |  |  |  |  |  |
| Push notifications | funzionalità |  | App |  | The start of KMPNotifier with Firebase and the listener of tapped notifications, which leads to the session named in the message. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/AppInit.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/PushNotificationConstants.kt | `[{"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/AppInit.kt:60", "has": "KMPNotifier.initialize(configuration, FirebasePush)"}]` |  |  |  |  |  |  |
| Local store | database |  | App |  | The app's key-value store on the device: SharedPreferences on Android, NSUserDefaults on iOS, the file files/store.properties on desktop, the browser's storage on the web. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorage.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorage.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/DefaultValues.kt, app/shared/src/jvmMain/kotlin/org/jetbrains/kotlinconf/storage/MultiplatformSettingsStorage.jvm.kt | `[{"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt:45", "has": "\"${year}_$name\""}, {"at": "app/shared/src/jvmMain/kotlin/org/jetbrains/kotlinconf/storage/MultiplatformSettingsStorage.jvm.kt:11", "has": "files/store.properties"}]` |  |  |  |  |  |  |
| Downloaded files | filesystem |  | App |  | The documents and maps downloaded from the backend: files in the folder files/<year> of the device; on the web, keys <year>_file_ in the browser's storage. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/AssetStorage.kt, app/shared/src/nonWebMain/kotlin/org/jetbrains/kotlinconf/storage/OkioAssetStorage.kt, app/shared/src/webMain/kotlin/org/jetbrains/kotlinconf/storage/SettingsAssetStorage.kt | `[{"at": "app/shared/src/nonWebMain/kotlin/org/jetbrains/kotlinconf/storage/OkioAssetStorage.kt:64", "has": "fileSystem.write(path)"}]` |  |  |  |  |  |  |
| Conference | entità |  | Local store | Local store | The sessions and speakers of a year, as the backend gives them and the app keeps them. | core/src/commonMain/kotlin/org/jetbrains/kotlinconf/SharedModel.kt::Conference, store:settings/{year}_conferenceCache | `[{"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt:48", "has": "key(\"conferenceCache\")"}]` |  |  |  |  |  |  |
| Conference info | entità |  | Local store | Local store | The days, partners, images and map data of a year. | core/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceInfo.kt::ConferenceInfo, store:settings/{year}_conferenceInfoCache | `[{"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt:49", "has": "key(\"conferenceInfoCache\")"}]` |  |  |  |  |  |  |
| Golden Kodee awards | entità |  | Local store | Local store | The categories of a year's Golden Kodee awards with their nominees. | core/src/commonMain/kotlin/org/jetbrains/kotlinconf/GoldenKodeeData.kt::GoldenKodeeData, store:settings/{year}_goldenKodeeCache | `[{"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt:50", "has": "key(\"goldenKodeeCache\")"}]` |  |  |  |  |  |  |
| Bookmark | entità |  | Local store | Local store | A session the user bookmarked (a favourite, in the code): it stays on the device only. | store:settings/{year}_favorites, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt::FAVORITES | `[{"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt:51", "has": "key(\"favorites\")"}]` |  |  |  |  |  |  |
| Notification settings | entità |  | Local store | Local store | The user's two preferences: session reminders and alerts about schedule updates. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/Model.kt::NotificationSettings, store:settings/{year}_notificationSettings | `[{"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt:52", "has": "key(\"notificationSettings\")"}]` |  |  |  |  |  |  |
| Installation id | entità |  | Local store | Local store | The random id generated at the first start, with the platform in front: the token the app presents to the backend. | store:settings/userId, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt::ensureUserId | `[{"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt:121", "has": "Uuid.random()"}]` |  |  |  |  |  |  |
| App configuration | entità |  | Local store | Local store | The current year and the supported years, as the backend declares them. | core/src/commonMain/kotlin/org/jetbrains/kotlinconf/SharedModel.kt::AppConfig, store:settings/config | `[{"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt:181", "has": "CONFIG = \"config\""}]` |  |  |  |  |  |  |
| Flags | entità |  | Local store | Local store | The options of the app's behaviour: they start from the platform's values and the developer menu changes them. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/flags, store:settings/flags | `[{"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/flags/Flags.kt:7", "has": "data class Flags("}]` |  |  |  |  |  |  |
| Theme | entità |  | Local store | Local store | The colour theme chosen: system, light or dark. | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/Model.kt::Theme, store:settings/theme | `[{"at": "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt:179", "has": "THEME = \"theme\""}]` |  |  |  |  |  |  |
| Load form | schermata |  | Admin panel |  | The header of the panel: admin token, year and the button Load data. | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt, app/adminApp/src/jsMain/resources/index.html | `[{"at": "app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:119", "has": "Load data"}]` |  |  |  |  |  |  |
| Overview | schermata |  | Admin panel |  | The table of the sessions with votes, rating and popularity, the feedback by talk and the CSV export. | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/OverviewScreen.kt, app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Aggregation.kt, app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Charts.kt, app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Csv.kt | `[{"at": "app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/OverviewScreen.kt:33", "has": "fun OverviewScreen("}]` |  |  |  |  |  |  |
| User detail | schermata |  | Admin panel |  | The votes and the feedback of one user, shown under a pseudonym. | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/UserScreen.kt, app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/PseudoNames.kt | `[{"at": "app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/UserScreen.kt:13", "has": "fun UserScreen("}]` |  |  |  |  |  |  |
| Admin client | funzionalità |  | Admin panel |  | The Ktor JS client that calls the backend at the page's origin with the Bearer token. | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/AdminApi.kt, app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/AdminModels.kt | `[{"at": "app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/AdminApi.kt:22", "has": "class AdminApi("}]` |  |  |  |  |  |  |

## 4. Flows

### Schedule lookup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Attendee, Schedule, Conference service, Backend client, Schedule API, Sessionize synchronisation, Conference |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Attendee | the retry button of Schedule |
| avvio di un processo | Conference service | at the start of the app, as soon as the local configuration gives the current year |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Conference | the conference saved in the local store, from which Schedule shows the agenda |
| value returned | Sessionize synchronisation | the conference in memory, given to the route |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Attendee | Schedule | request to reload the schedule | attiva | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/ScheduleScreen.kt:176 | viewModel.refresh() |
| 2 | Schedule | Conference service | request to load the data again | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/ScheduleViewModel.kt:335 | service.loadConferenceData() |
| 3 | Conference service | Backend client | request of the year's conference | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:198 | client.downloadConferenceData() |
| 4 | Backend client | Schedule API | GET /{year}/conference | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:46 | apiUrl("conference") |
| 5 | Sessionize synchronisation | Schedule API | conference held in memory | legge | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ScheduleRoutes.kt:30 | sessionize.getConferenceData() |
| 6 | Conference service | Conference | sessions and speakers | scrive | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:201 | storage.setConferenceCache(newData) |

### Vote on a session

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Attendee, Session, Conference service, Backend client, Votes and feedback API, Token check, User, Sessionize synchronisation, Vote |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Attendee | one of the three emotions in the feedback box of Session |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Vote | the vote saved on the device and in the database (inserted, changed or removed) |
| value returned | User | the user recognised |
| value returned | Sessionize synchronisation | the session, to refuse a vote before it starts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Attendee | Session | emotion chosen | attiva | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/Feedback.kt:225 | viewModel.selectEmotion(emotion) |
| 2 | Session | Conference service | session and score | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/FeedbackViewModel.kt:50 | service.vote(sessionId |
| 3 | Conference service | Vote | local votes updated | scrive | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:347 | storage.setVotes(localVotes) |
| 4 | Conference service | Backend client | session and score | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:349 | client.vote(sessionId, rating) |
| 5 | Backend client | Votes and feedback API | POST /{year}/vote | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:78 | apiUrl("vote") |
| 6 | Votes and feedback API | Token check | installation id as the token | chiama | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:55 | call.validatePrincipal(repository) |
| 7 | User | Token check | id to recognise | legge | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/utils.kt:22 | database.validateUser(principal.token) |
| 8 | Sessionize synchronisation | Votes and feedback API | session voted and its start time | legge | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:59 | sessionize.getConferenceData() |
| 9 | Votes and feedback API | Vote | the user's vote for the session | scrive | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:72 | repository.changeVote( |

### Comment on a session

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Attendee, Session, Conference service, Backend client, Votes and feedback API, Token check, User, Feedback |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Attendee | the sending of the comment in the feedback box of Session, after the vote |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Feedback | the comment saved in the database |
| value returned | User | the user recognised |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Attendee | Session | text of the comment | attiva | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/Feedback.kt:277 | viewModel.submitFeedbackWithComment(feedbackText) |
| 2 | Session | Conference service | session and text | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/FeedbackViewModel.kt:62 | service.sendFeedback(sessionId, comment) |
| 3 | Conference service | Backend client | session and text | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:355 | client.sendFeedback(sessionId, feedbackValue) |
| 4 | Backend client | Votes and feedback API | POST /{year}/feedback | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:86 | apiUrl("feedback") |
| 5 | Votes and feedback API | Token check | installation id as the token | chiama | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:96 | call.validatePrincipal(repository) |
| 6 | User | Token check | id to recognise | legge | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/utils.kt:22 | database.validateUser(principal.token) |
| 7 | Votes and feedback API | Feedback | the user's comment on the session | scrive | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:101 | repository.setFeedback( |

### Speaker lookup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Attendee, Speakers, Conference service, Conference, Speaker |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Attendee | the tab Speakers, the search and the tap on a speaker |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Speaker | the speaker with their sessions |
| value returned | Conference | the speakers that have a photo |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Attendee | Speakers | text searched | attiva | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SpeakersScreen.kt:74 | viewModel.setSearchText(searchText) |
| 2 | Conference service | Speakers | list of the speakers | legge | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SpeakersViewModel.kt:51 | service.speakers |
| 3 | Conference | Conference service | speakers of the saved conference | legge | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:146 | getConferenceCache() |
| 4 | Speakers | Speaker | speaker chosen | attiva | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:288 | navigator.add(SpeakerDetailScreen(it)) |

### Bookmarking of a session

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Attendee, Session, Conference service, Bookmark, Local notifications |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Attendee | the bookmark of a session, in Session, in Schedule or in Speaker |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bookmark | the session among the bookmarks, or removed |
| command to a device | Local notifications | the session's reminders scheduled or cancelled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Attendee | Session | bookmark set or removed | attiva | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SessionScreen.kt:206 | viewModel.toggleFavorite(it) |
| 2 | Session | Conference service | session and state of the bookmark | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SessionViewModel.kt:41 | service.setFavorite(sessionId, isBookmarked) |
| 3 | Conference service | Bookmark | set of the bookmarked sessions | scrive | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:382 | storage.setFavorites(favorites) |
| 4 | Conference service | Local notifications | reminders to schedule, or to cancel | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:389 | scheduleNotification( |

### Venue map lookup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Attendee, Map, Conference service, Downloaded files, Backend client, Conference info API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Attendee | the tab Map, or the room of a session |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Downloaded files | the floor files kept on the device, from which Map draws the map |
| value returned | Conference info API | the SVG file of the floor |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Attendee | Map | request to reload the map | attiva | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/MapScreen.kt:140 | viewModel.refresh() |
| 2 | Map | Conference service | paths of the floor files | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/MapViewModel.kt:64 | service.getAsset(it) |
| 3 | Downloaded files | Conference service | SVG file of the floor | legge | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:552 | storage.getAsset(path) |
| 4 | Conference service | Backend client | path of the missing file | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:570 | client.downloadAsset(path) |
| 5 | Backend client | Conference info API | GET /{year}/maps/{filename} | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:58 | apiUrl(path) |
| 6 | Conference service | Downloaded files | content of the downloaded file | scrive | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:573 | storage.setAsset(path, content) |

### Partner lookup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Attendee, Partners, Conference service, Conference info, Conference info API, Partner |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Attendee | the entry Our partners and then one partner |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Partner | logo, name and description of the partner |
| value returned | Conference info | the groups of partners |
| value returned | Conference info API | the SVG logo, at the address the backend wrote into the information |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Attendee | Partners | entry Our partners of Info | attiva | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:322 | navigator.add(PartnersScreen) |
| 2 | Conference service | Partners | groups of partners | legge | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/PartnersViewModel.kt:20 | service.conferenceInfo |
| 3 | Conference info | Conference service | saved information of the year | legge | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:160 | getConferenceInfoCache() |
| 4 | Partners | Conference info API | GET /{year}/partner-logos/{filename} for each logo | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/PartnersScreen.kt:97 | logoUrl = logoUrl |
| 5 | Partners | Partner | partner chosen | attiva | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:424 | navigator.add(PartnerDetailScreen(partnerId)) |

### Golden Kodee awards lookup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Attendee, Golden Kodee, Conference service, Golden Kodee awards, Finalist |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Attendee | the tab Golden Kodee and then a nominee |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Finalist | the nominee, finalist or winner |
| value returned | Golden Kodee awards | the categories with their nominees |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Attendee | Golden Kodee | tab Golden Kodee chosen | attiva | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavScaffold.kt:72 | nav_destination_golden_kodee |
| 2 | Conference service | Golden Kodee | categories and nominees | legge | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/GoldenKodeeViewModel.kt:20 | conferenceService.goldenKodeeData |
| 3 | Golden Kodee awards | Conference service | saved awards of the year | legge | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:169 | getGoldenKodeeCache() |
| 4 | Golden Kodee | Finalist | category and nominee chosen | attiva | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:295 | GoldenKodeeFinalistScreen(categoryId, nomineeId) |

### Reading of the code of conduct

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Attendee, Code of Conduct, Conference service, Downloaded files, Backend client, Documents API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Attendee | the entry Code of conduct; the other four document screens follow the same path with their own file |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Downloaded files | the Markdown text the screen shows |
| value returned | Documents API | the document of the year |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Attendee | Code of Conduct | entry Code of conduct of Info | attiva | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:323 | navigator.add(CodeOfConductScreen) |
| 2 | Code of Conduct | Conference service | path documents/code-of-conduct.md | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/DocumentsViewModel.kt:37 | service.getAsset(documentPath) |
| 3 | Downloaded files | Conference service | document already downloaded | legge | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:552 | storage.getAsset(path) |
| 4 | Conference service | Backend client | path of the missing document | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:570 | client.downloadAsset(path) |
| 5 | Backend client | Documents API | GET /{year}/documents/{name} | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:58 | apiUrl(path) |
| 6 | Conference service | Downloaded files | content of the downloaded document | scrive | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:573 | storage.setAsset(path, content) |

### Colour theme change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Attendee, Settings, Conference service, Theme |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Attendee | the selector Color theme of Settings |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Theme | the theme saved, which the app applies at once |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Attendee | Settings | theme chosen | attiva | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SettingsScreen.kt:62 | viewModel.setTheme(it) |
| 2 | Settings | Conference service | theme chosen | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SettingsViewModel.kt:29 | service.setTheme(theme) |
| 3 | Conference service | Theme | name of the theme | scrive | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:183 | applicationStorage.setTheme(theme) |

### Download of the current year's data

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Conference service, Backend client, Time and configuration API, App configuration, Conference info API, Conference info, Golden Kodee API, Golden Kodee awards, Documents API, Downloaded files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Conference service | at the start of the app it asks the backend for the configuration |
| cambio di un dato | Conference service | each time the local configuration changes it recreates the year's graph and downloads information, awards, conference, documents and maps |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | App configuration | the current year saved |
| state change | Conference info | the information of the year saved |
| state change | Golden Kodee awards | the awards of the year saved |
| state change | Downloaded files | documents and maps kept on the device |
| value returned | Time and configuration API | the configuration |
| value returned | Conference info API | the information of the year, with the whole addresses of the logos |
| value returned | Golden Kodee API | the awards of the year |
| value returned | Documents API | the documents of the year |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference service | Backend client | request of the configuration, then of the year's data | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:72 | appClient.getConfig() |
| 2 | Backend client | Time and configuration API | GET /config | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/ApplicationApi.kt:41 | apiUrl("config") |
| 3 | Conference service | App configuration | current year and supported years | scrive | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:75 | applicationStorage.setConfig(newConfig) |
| 4 | Backend client | Conference info API | GET /{year}/conference-info | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:50 | apiUrl("conference-info") |
| 5 | Conference service | Conference info | information of the year | scrive | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:192 | storage.setConferenceInfoCache(it) |
| 6 | Backend client | Golden Kodee API | GET /{year}/golden-kodee | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:54 | apiUrl("golden-kodee") |
| 7 | Conference service | Golden Kodee awards | awards of the year | scrive | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:195 | storage.setGoldenKodeeCache(it) |
| 8 | Backend client | Documents API | GET /{year}/documents/{name} for the five documents that are missing | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:58 | apiUrl(path) |
| 9 | Conference service | Downloaded files | documents and maps downloaded | scrive | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:536 | storage.setAsset(path, content) |

### Acceptance of the privacy notice

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Attendee, Privacy notice, Conference service, Installation id, Backend client, Consent API, User, Privacy consent |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Attendee | the button Accept of the consent request, at the first start or before a vote |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | the installation registered: from now its id counts as a token |
| state change | Privacy consent | the consent of the year in the database and the flag on the device |
| value returned | Installation id | the id sent to the backend |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Attendee | Privacy notice | button Accept | attiva | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/AppPrivacyNoticePrompt.kt:168 | viewModel.acceptPrivacyNotice(confirmationRequired) |
| 2 | Privacy notice | Conference service | acceptance | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/PrivacyNoticeViewModel.kt:64 | service.acceptPrivacyNotice() |
| 3 | Installation id | Conference service | id to register | legge | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:124 | applicationStorage.userId |
| 4 | Conference service | Backend client | installation id | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:262 | client.sign(userId.value) |
| 5 | Backend client | Consent API | POST /{year}/sign | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:64 | apiUrl("sign") |
| 6 | Consent API | User | id and date | scrive | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/UserRoutes.kt:33 | repository.createUser(userUUID, timestamp) |
| 7 | Consent API | Privacy consent | user, year and date | scrive | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/UserRoutes.kt:34 | repository.signPolicy(userUUID, year, timestamp) |
| 8 | Conference service | Privacy consent | consent given for the year | scrive | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:264 | storage.setPolicySigned(true) |

### Creation of the installation id

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Conference service, Local store, Installation id |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Conference service | the creation of the service at the start of the app; before it the store migrates or clears the old versions |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Installation id | the id saved on the device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference service | Local store | start of the store | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:69 | applicationStorage.initialize() |
| 2 | Local store | Installation id | platform and random UUID, when missing | scrive | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt:122 | settings.set(Keys.USER_ID, generatedUserId) |

### Consent check at start

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico |
| nodes | Conference service, Backend client, Consent API, Token check, User, Privacy consent |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Conference service | after the download of the year's data, when the device says the consent was given |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Privacy consent | the local flag removed when the backend answers that the consent is not there |
| value returned | User | the user recognised |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference service | Backend client | request of the consent's state | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:495 | client.getPolicySigned() |
| 2 | Backend client | Consent API | GET /{year}/sign | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:72 | apiUrl("sign") |
| 3 | Consent API | Token check | installation id as the token | chiama | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/UserRoutes.kt:41 | call.validatePrincipal(repository) |
| 4 | User | Token check | id to recognise | legge | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/utils.kt:22 | database.validateUser(principal.token) |
| 5 | Privacy consent | Consent API | the user's consent for the year | legge | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/UserRoutes.kt:43 | repository.isPolicySigned(principal.token, year) |
| 6 | Conference service | Privacy consent | flag cleared when the backend does not confirm | scrive | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:502 | storage.setPolicySigned(false) |

### Vote synchronisation at start

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico |
| nodes | Conference service, Backend client, Votes and feedback API, Token check, User, Vote |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Conference service | after the download of the year's data, when the consent is given |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Vote | the votes of the device and of the database aligned |
| value returned | User | the user recognised |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference service | Backend client | request of the user's votes, then the local votes that differ | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:469 | client.myVotes() |
| 2 | Backend client | Votes and feedback API | GET /{year}/vote | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:93 | apiUrl("vote") |
| 3 | Votes and feedback API | Token check | installation id as the token | chiama | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:43 | call.validatePrincipal(repository) |
| 4 | User | Token check | id to recognise | legge | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/utils.kt:22 | database.validateUser(principal.token) |
| 5 | Vote | Votes and feedback API | the user's votes of the year | legge | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:44 | repository.getVotes(principal.token, year) |
| 6 | Vote | Conference service | local votes saved on the device | legge | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:470 | storage.getVotes() |
| 7 | Backend client | Votes and feedback API | POST /{year}/vote for each local vote that differs | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:78 | apiUrl("vote") |
| 8 | Votes and feedback API | Vote | differing local votes written to the database | scrive | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:72 | repository.changeVote( |
| 9 | Conference service | Vote | merged votes, the local ones first | scrive | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:482 | storage.setVotes(mergedVotes) |

### Copy of the votes between device and server

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Local store, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Local store | a vote given in the app is written to the device first and then sent to the backend |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Database | the table Votes holds the same votes as the year's key votes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Local store | Database | the user's votes by session | stessa informazione | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:476 | localVote?.score != apiVote?.score |

### Schedule synchronisation from Sessionize

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Sessionize synchronisation, Sessionize |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Sessionize synchronisation | once when SessionizeService is created and then every sessionize.interval minutes (60 in the configuration); the service is a lazy Koin singleton, created when a route first asks for it |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Sessionize | sessions, speakers, rooms and categories, which the backend converts into the conference and keeps in memory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sessionize synchronisation | Sessionize | GET of the event's All view | chiama | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/SessionizeService.kt:53 | client.get(sessionizeUrl) |

### Sessionize image forwarding

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Image proxy, Sessionize synchronisation, Sessionize |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Image proxy | GET /{year}/sessionize/image/{imageId}: no caller in the repository |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Sessionize | the bytes of the image, which the route returns |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Image proxy | Sessionize synchronisation | id of the image | chiama | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ImageProxyRoutes.kt:25 | sessionize.fetchImage( |
| 2 | Sessionize synchronisation | Sessionize | GET of the image | chiama | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/SessionizeService.kt:64 | client.get("$imagesUrl/$imageId") |

### Choice of the notifications

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Attendee, Settings, Notifications, Conference service, Notification settings, Local notifications, Firebase Cloud Messaging |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Attendee | the notification switches, in Settings or in the screen Notifications of the first start |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Notification settings | the preferences saved |
| state change | Firebase Cloud Messaging | the device subscribed or not to the schedule alerts |
| command to a device | Local notifications | the permission asked and the reminders aligned to the choice |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Attendee | Settings | switches Session reminders and Schedule updates | attiva | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SettingsScreen.kt:73 | viewModel.setNotificationSettings(newSettings) |
| 2 | Settings | Conference service | new preferences | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SettingsViewModel.kt:34 | service.setNotificationSettings(settings) |
| 3 | Attendee | Notifications | the same switches at the first start | attiva | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/StartNotificationsScreen.kt:83 | viewModel.setNotificationSettings(it) |
| 4 | Notifications | Conference service | new preferences and request of the permission | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/StartNotificationsViewModel.kt:30 | service.setNotificationSettings(settings) |
| 5 | Conference service | Notification settings | preferences of the year | scrive | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:301 | storage.setNotificationSettings(settings) |
| 6 | Conference service | Local notifications | permission to ask; reminders of the bookmarks to reschedule or cancel | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:283 | localNotificationService.requestPermission() |
| 7 | Conference service | Firebase Cloud Messaging | subscription to the topic ScheduleUpdates, or removal | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:117 | notifier.subscribeToTopic(topic) |

### Reminder of a bookmarked session

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale, hardware |
| nodes | Conference service, Local notifications, Android phone, iPhone or iPad, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Conference service | a session becomes a bookmark, a bookmark changes time or room, or the reminders are turned on again |

**Effects**

| kind | node | what |
| --- | --- | --- |
| command to a device | Android phone | the notification five minutes before the start and the one at the end of the session |
| command to a device | iPhone or iPad | the same two notifications |
| command to a device | Browser | the notification shown by the service worker after the scheduled delay (service-worker.js:63-79; only the offline cache at lines 1-59 is commented out) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference service | Local notifications | title, room and time of the reminder | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:420 | localNotificationService.post( |
| 2 | Local notifications | Android phone | exact alarm that will show the notification | attiva | app/shared/src/androidMain/kotlin/org/jetbrains/kotlinconf/AndroidLocalNotificationService.kt:130 | alarmManager.setExactAndAllowWhileIdle( |
| 3 | Local notifications | iPhone or iPad | notification request at a calendar time | attiva | app/shared/src/iosMain/kotlin/org/jetbrains/kotlinconf/IOSLocalNotificationService.kt:75 | notificationCenter.addNotificationRequest(request) |
| 4 | Local notifications | Browser | message register-notification to the service worker | attiva | app/shared/src/webMain/kotlin/org/jetbrains/kotlinconf/ServiceWorkerLocalNotificationService.kt:56 | command: 'register-notification' |

### Opening of a session from a notification

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale, hardware |
| nodes | Android phone, iPhone or iPad, Firebase Cloud Messaging, Android app, iOS app, Push notifications, Navigation, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Android phone | a notification of the app tapped, local or push |
| evento del sistema operativo | iPhone or iPad | a notification of the app tapped, local or push |
| messaggio | Firebase Cloud Messaging | a push notification of the topic ScheduleUpdates; who publishes it is not in the repository |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Session | the session of the notification, opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Android phone | Android app | intent of the tapped notification | attiva | app/androidApp/src/main/kotlin/org/jetbrains/kotlinconf/android/MainActivity.kt:69 | intent.getStringExtra(EXTRA_LOCAL_NOTIFICATION_ID) |
| 2 | Android app | Navigation | id of the local notification | chiama | app/androidApp/src/main/kotlin/org/jetbrains/kotlinconf/android/MainActivity.kt:72 | navigateByLocalNotificationId(notificationId) |
| 3 | Android app | Push notifications | intent of a push notification | chiama | app/androidApp/src/main/kotlin/org/jetbrains/kotlinconf/android/MainActivity.kt:77 | KMPNotifier.onCreateOrOnNewIntent(intent) |
| 4 | iPhone or iPad | iOS app | the user's response to a notification | attiva | app/iosApp/iosApp/iOSApp.swift:34 | IOSNotificationsKt.handleNotificationResponse(response: response) |
| 5 | Firebase Cloud Messaging | iOS app | payload of a remote notification | attiva | app/iosApp/iosApp/iOSApp.swift:54 | IOSNotificationsKt.handleRemoteNotification(userInfo: userInfo) |
| 6 | iOS app | Navigation | id of the local notification | chiama | app/shared/src/iosMain/kotlin/org/jetbrains/kotlinconf/IOSNotifications.kt:16 | navigateByLocalNotificationId(notificationId) |
| 7 | iOS app | Push notifications | content of a push notification | chiama | app/shared/src/iosMain/kotlin/org/jetbrains/kotlinconf/IOSNotifications.kt:21 | KMPNotifier.onNotificationClicked(content) |
| 8 | Push notifications | Navigation | sessionId of the message | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/AppInit.kt:69 | navigateToSession(SessionId(sessionId)) |
| 9 | Navigation | Session | session to open on top of Schedule | attiva | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:86 | SessionScreen(sessionId) |

### Opening of the admin panel

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin panel pages, Load form |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Admin panel pages | GET /admin, opened by the administrator in the browser (AdminPanelRoutes.kt:11): the page is public, the data is not |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Load form | the form with token and year |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin panel pages | Load form | index.html and admin.js | trasferisce | app/adminApp/src/jsMain/resources/index.html:119 | /admin/admin.js |

### Analysis of votes and feedback

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Load form, Admin client, Schedule API, Admin API, Token check, Vote, Feedback, Overview, User detail |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the button Load data, with the token typed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Overview | the table of the sessions with votes and feedback |
| value shown | User detail | votes and feedback of one user |
| value returned | Token check | 401 when the token is not the admin token |
| value returned | Schedule API | the conference, for titles and speakers |
| value returned | Vote | the votes of the year |
| value returned | Feedback | the feedback of the year |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Load form | token, year and the button Load data | attiva | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:117 | onClick { onLoad() } |
| 2 | Load form | Admin client | token and year | chiama | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:47 | api.votes(year) |
| 3 | Admin client | Schedule API | GET /{year}/conference | chiama | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/AdminApi.kt:31 | $origin/$year/conference |
| 4 | Admin client | Admin API | GET /{year}/vote/all and GET /{year}/feedback/summary with the token | chiama | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/AdminApi.kt:33 | $origin/$year/vote/all |
| 5 | Admin API | Token check | admin token | chiama | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:81 | call.checkAdminKey(config.adminSecret) |
| 6 | Vote | Admin API | all the votes of the year with their user | legge | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:83 | repository.getAllVotes(year) |
| 7 | Feedback | Admin API | all the feedback of the year with its user | legge | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:114 | repository.getFeedbackSummary(year) |
| 8 | Load form | Overview | data aggregated by session | attiva | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:70 | Screen.Overview -> OverviewScreen( |
| 9 | Overview | User detail | user chosen from a comment | attiva | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:73 | onOpenUser = { screen = Screen.User(it) } |

### Export of the votes to CSV

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Overview, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the button Download CSV of Overview |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Browser | the CSV file of the visible rows, downloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Overview | button Download CSV | attiva | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/OverviewScreen.kt:81 | exportCsv(year, visible, data) |
| 2 | Overview | Browser | file kotlinconf-<year>-votes.csv | trasferisce | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Csv.kt:20 | anchor.click() |

### Forced schedule synchronisation

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Admin API, Token check, Sessionize synchronisation, Sessionize |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Admin API | POST /sessionizeSync with the admin token: no caller in the repository |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Sessionize | the updated conference, kept in memory |
| value returned | Token check | 401 when the token is not the admin token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin API | Token check | admin token | chiama | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/AdminRoutes.kt:18 | call.checkAdminKey(config.adminSecret) |
| 2 | Admin API | Sessionize synchronisation | request to synchronise now | chiama | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/AdminRoutes.kt:20 | synchronizeWithSessionize(config.sessionizeUrl) |
| 3 | Sessionize synchronisation | Sessionize | GET of the event's All view | chiama | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/SessionizeService.kt:53 | client.get(sessionizeUrl) |

### Simulation of the server time

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Admin API, Token check, Time and configuration API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Admin API | POST /time/{timestamp} with the admin token: no caller in the repository |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Time and configuration API | the time GET /time returns and with which the votes open |
| value returned | Token check | 401 when the token is not the admin token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin API | Token check | admin token | chiama | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/TimeRoutes.kt:25 | call.checkAdminKey(config.adminSecret) |
| 2 | Admin API | Time and configuration API | simulated instant, or null to go back to the real time | scrive | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/TimeRoutes.kt:34 | timeService.updateTime(time) |

### Clock alignment with the server

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Conference clock, Backend client, Time and configuration API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Conference clock | at the start of the app the conference service starts the clock, which then ticks every minute |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Time and configuration API | the server's time in milliseconds, from which the app computes the offset |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference clock | Backend client | request of the server's time | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/TimeProvider.kt:45 | client.getServerTime() |
| 2 | Backend client | Time and configuration API | GET /time | chiama | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/ApplicationApi.kt:36 | apiUrl("time") |

### Schema migration at the creation of the repository

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Database, Schema migrations, Applied migration, Privacy consent |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Database | the creation of the repository in the running backend: it connects to Postgres or to the H2 file and migrates; the repository is a lazy Koin singleton, created when a route first asks for it |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Applied migration | each SQL file run once and recorded |
| state change | Privacy consent | the schema brought to its last version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database | Schema migrations | start of the migrations after the connection | chiama | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt:60 | MigrationRunner.migrate() |
| 2 | Schema migrations | Applied migration | version, name and date of the migration | scrive | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema/MigrationRunner.kt:55 | SchemaMigrations.insert |
| 3 | Schema migrations | Privacy consent | table created and filled from the existing users | scrive | backend/src/main/resources/db/migrations/V004__add_year_and_signed_policies_again.sql:13 | CREATE TABLE IF NOT EXISTS SignedPolicies |

### Data check at server start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Data check at start, Schedule API, Conference info API, Golden Kodee API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Data check at start | the module startupModule, second in the list of application.yaml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Schedule API | the problems of the archives, written to the log |
| value returned | Conference info API | the problems of information, files and documents, written to the log |
| value returned | Golden Kodee API | the problems of the awards, written to the log |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Data check at start | Schedule API | archived years to check | chiama | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/StartupModule.kt:11 | validateArchives() |
| 2 | Data check at start | Conference info API | information, logos, maps and documents to check | chiama | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/StartupModule.kt:12 | validateConferenceInfo() |
| 3 | Data check at start | Golden Kodee API | awards to check | chiama | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/StartupModule.kt:13 | validateGoldenKodeeData() |

### Flag change from the developer menu

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Developer, Developer Menu, Flags, Backend client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | the menu hidden in About the app |
| avvio di un processo | Backend client | at the next start it chooses the staging address when the saved flags differ from the platform's |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Flags | the flags saved on the device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Developer Menu | switches and the button Save changes | attiva | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/DeveloperMenuScreen.kt:183 | Save changes |
| 2 | Developer Menu | Flags | flags chosen | scrive | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/DeveloperMenuScreen.kt:186 | flagsManager.updateFlags(flags) |
| 3 | Flags | Backend client | saved flags, to choose between staging and production | legge | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/di/AppBindings.kt:60 | applicationStorage.getFlagsBlocking() |

### Build and test on every change

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Desktop app, Android app, iOS app, Web app, Backend |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a pull request, or a push to main |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Desktop app | the jar and the result of the JVM tests |
| value returned | Android app | the debug APK |
| value returned | iOS app | the app for the simulator |
| value returned | Web app | the web distribution |
| value returned | Backend | the jar and the result of the tests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Desktop app | jar, JVM tests and release distributable | chiama | .github/workflows/build-all.yml:25 | ./gradlew :app:desktopApp:jar |
| 2 | Github Actions | Android app | debug build | chiama | .github/workflows/build-all.yml:55 | ./gradlew :app:androidApp:assembleDebug |
| 3 | Github Actions | iOS app | debug build for the simulator | chiama | .github/workflows/build-all.yml:71 | xcodebuild -scheme KotlinConfAppScheme |
| 4 | Github Actions | Web app | browser distribution | chiama | .github/workflows/build-all.yml:85 | ./gradlew :app:webApp:composeCompatibilityBrowserDistribution |
| 5 | Github Actions | Backend | jar and tests | chiama | .github/workflows/build-all.yml:101 | ./gradlew :backend:test |

### Publication of the web app

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Web app, Github Pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a push to main or to web |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Github Pages | the web app published |
| value returned | Web app | the distribution uploaded as an artifact |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Web app | browser distribution | chiama | .github/workflows/web-deploy.yml:24 | ./gradlew app:webApp:composeCompatibilityBrowserDistribution |
| 2 | Github Actions | Github Pages | folder productionExecutable | trasferisce | .github/workflows/web-deploy.yml:56 | actions/deploy-pages |

### Release preparation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Release script, Android app, iOS app, App |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Release script | ./gradlew prepareRelease, run by a developer (gradle/releases.gradle.kts:24) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Android app | the version raised in build.gradle.kts |
| state change | iOS app | the version raised in project.pbxproj and Info.plist |
| state change | App | the version shown and the file aboutlibraries.json written again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Release script | Android app | new versionCode and versionName | scrive | gradle/releases.gradle.kts:86 | androidBuildGradle.writeText |
| 2 | Release script | iOS app | version in the Xcode project and in Info.plist | scrive | gradle/releases.gradle.kts:91 | iosProjectFile.writeText |
| 3 | Release script | App | version.xml of the interface and library definitions | scrive | gradle/releases.gradle.kts:105 | sharedVersionXml.writeText |

### Bundling of the admin panel into the backend

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Admin panel, Admin panel pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Admin panel | the build of the backend: processResources takes the output of the panel's jsBrowserDistribution |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Admin panel pages | the panel inside the backend's jar |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin panel | Admin panel pages | bundle admin.js and index.html, under admin/ in the resources | trasferisce | backend/build.gradle.kts:91 | configuration = "adminDistribution" |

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
| gradle-project | . | build.gradle.kts |
| gradle-project | core | core/build.gradle.kts |
| gradle-project | backend | backend/build.gradle.kts |
| gradle-project | app/shared | app/shared/build.gradle.kts |
| gradle-project | app/ui-components | app/ui-components/build.gradle.kts |
| gradle-project | app/androidApp | app/androidApp/build.gradle.kts |
| gradle-project | app/desktopApp | app/desktopApp/build.gradle.kts |
| gradle-project | app/webApp | app/webApp/build.gradle.kts |
| gradle-project | app/adminApp | app/adminApp/build.gradle.kts |
| xcode-target | app/iosApp | app/iosApp/KotlinConf.xcodeproj/project.pbxproj |
| swift-package | app/iosApp/KotlinMultiplatformLinkedPackage | app/iosApp/KotlinMultiplatformLinkedPackage/Package.swift |
| swift-package | app/iosApp/KotlinMultiplatformLinkedPackage/subpackages/io_github_mirzemehdi_kmpnotifier_push_firebase_2_0_2 | app/iosApp/KotlinMultiplatformLinkedPackage/subpackages/io_github_mirzemehdi_kmpnotifier_push_firebase_2_0_2/Package.swift |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | note | description | targets | scheme |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| : | support | workspace |  | no | . | gradle | build.gradle.kts | kotlin-js-store/yarn.lock | kotlin, shell | `[{"tool": "gradle", "version": "9.9.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:4"}, {"tool": "java", "version": "21", "declared_in": ".github/workflows/build-all.yml:23"}, {"tool": "node", "version": "22.22.0", "declared_in": "build.gradle.kts:24"}]` | gradle, gradle version catalog, kotlin gradle plugin | virtual root: every plugin is applied with apply false; it pins Node.js for the JS and Wasm targets and applies gradle/releases.gradle.kts (tasks prepareRelease and updateVersion); the second lockfile is kotlin-js-store/wasm/yarn.lock | Virtual Gradle root that declares the plugins for all subprojects and holds the release tasks. |  |  |
| :core | module | library |  | no | core | gradle | core/build.gradle.kts |  | kotlin | `[{"tool": "java", "version": "21", "declared_in": "core/build.gradle.kts:47"}, {"tool": "kotlin", "version": "2.5.0-RC", "declared_in": "gradle/libs.versions.toml:25"}, {"tool": "android-sdk", "version": "37", "declared_in": "gradle/libs.versions.toml:4"}]` | kotlin-multiplatform, kotlinx-serialization, kotlinx-datetime, android |  | Kotlin Multiplatform library of the conference data models shared by the apps, the admin panel and the backend. | android, jvm, iosArm64, iosSimulatorArm64, wasmJs, js |  |
| :backend | module | service |  | yes | backend | gradle | backend/build.gradle.kts |  | kotlin, sql | `[{"tool": "java", "version": "21", "declared_in": ".github/workflows/build-all.yml:97"}, {"tool": "kotlin", "version": "2.5.0-RC", "declared_in": "gradle/libs.versions.toml:25"}]` | ktor, ktor client, netty, exposed, koin, kotlinx-serialization, hikaricp, postgresql, h2, logback, jib, kotlin-test, kotlin power-assert, junit platform |  | Ktor server that serves the conference data, votes and feedback APIs and hosts the admin panel under /admin. |  |  |
| :app:shared | module | library |  | no | app/shared | gradle | app/shared/build.gradle.kts |  | kotlin, markup | `[{"tool": "java", "version": "21", "declared_in": "app/shared/build.gradle.kts:149"}, {"tool": "kotlin", "version": "2.5.0-RC", "declared_in": "gradle/libs.versions.toml:25"}, {"tool": "android-sdk", "version": "37", "declared_in": "gradle/libs.versions.toml:4"}]` | kotlin-multiplatform, compose-multiplatform, android, metro, ktor client, kotlinx-coroutines, kotlinx-serialization, kotlinx-datetime, androidx navigation3, navigation3-browser, androidx lifecycle, androidx preference, coil, multiplatform-settings, kmpnotifier, firebase messaging, okio, androidsvg, doistx-normalize, @js-joda/timezone, kotlin-browser, aboutlibraries, kotlin-test, kotlin power-assert |  | Compose Multiplatform library with the screens, navigation, storage and API client of the KotlinConf app. | android, jvm, iosArm64, iosSimulatorArm64, wasmJs, js |  |
| :app:ui-components | module | library |  | no | app/ui-components | gradle | app/ui-components/build.gradle.kts |  | kotlin, markup | `[{"tool": "java", "version": "21", "declared_in": "app/ui-components/build.gradle.kts:81"}, {"tool": "kotlin", "version": "2.5.0-RC", "declared_in": "gradle/libs.versions.toml:25"}, {"tool": "android-sdk", "version": "37", "declared_in": "gradle/libs.versions.toml:4"}]` | kotlin-multiplatform, compose-multiplatform, android, coil, ktor client, multiplatform-markdown-renderer, androidx lifecycle |  | Compose Multiplatform library of the KotlinConf app's reusable UI components and theme. | android, jvm, iosArm64, iosSimulatorArm64, wasmJs, js |  |
| :app:androidApp | module | app | android | yes | app/androidApp | gradle | app/androidApp/build.gradle.kts |  | kotlin, markup | `[{"tool": "java", "version": "21", "declared_in": ".github/workflows/build-all.yml:53"}, {"tool": "android-sdk", "version": "37", "declared_in": "gradle/libs.versions.toml:4"}, {"tool": "android gradle plugin", "version": "9.3.3", "declared_in": "gradle/libs.versions.toml:3"}]` | android, compose-multiplatform, metro, google-services, firebase messaging, androidx activity, androidx splashscreen, androidx navigation3, proguard, junit |  | Android application that launches the shared KotlinConf Compose app. |  |  |
| :app:desktopApp | module | app | desktop | yes | app/desktopApp | gradle | app/desktopApp/build.gradle.kts |  | kotlin, markup | `[{"tool": "java", "version": "21", "declared_in": "app/desktopApp/build.gradle.kts:16"}, {"tool": "kotlin", "version": "2.5.0-RC", "declared_in": "gradle/libs.versions.toml:25"}]` | compose-multiplatform, compose desktop, metro, kotlinx-coroutines swing, proguard |  | Compose for Desktop application that launches the shared KotlinConf app on the JVM. |  |  |
| :app:webApp | module | app | web | yes | app/webApp | gradle | app/webApp/build.gradle.kts | kotlin-js-store/wasm/yarn.lock | kotlin, markup, javascript | `[{"tool": "node", "version": "22.22.0", "declared_in": "build.gradle.kts:24"}, {"tool": "kotlin", "version": "2.5.0-RC", "declared_in": "gradle/libs.versions.toml:25"}]` | kotlin-multiplatform, kotlin/wasm, kotlin/js, compose-multiplatform, metro, webpack, service worker |  | Kotlin/Wasm and Kotlin/JS browser application that launches the shared KotlinConf app. | wasmJs, js |  |
| :app:adminApp | module | app | web | yes | app/adminApp | gradle | app/adminApp/build.gradle.kts | kotlin-js-store/yarn.lock | kotlin, markup, css | `[{"tool": "node", "version": "22.22.0", "declared_in": "build.gradle.kts:24"}, {"tool": "kotlin", "version": "2.5.0-RC", "declared_in": "gradle/libs.versions.toml:25"}]` | kotlin-multiplatform, kotlin/js, compose html, ktor client, kotlinx-coroutines, kotlinx-serialization, webpack |  | Kotlin/JS Compose HTML admin panel bundled as admin.js and served by the backend under /admin. | js |  |
| iosApp | module | app | ios | yes | app/iosApp | xcode | app/iosApp/KotlinConf.xcodeproj/project.pbxproj | app/iosApp/KotlinConf.xcworkspace/xcshareddata/swiftpm/Package.resolved | swift | `[{"tool": "xcode", "version": "26.2", "declared_in": ".github/workflows/build-all.yml:69"}, {"tool": "swift", "version": "5.0", "declared_in": "app/iosApp/KotlinConf.xcodeproj/project.pbxproj:379"}, {"tool": "java", "version": "21", "declared_in": ".github/workflows/build-all.yml:67"}]` | swiftui, firebase ios sdk, kotlin-multiplatform framework shared, swift package manager |  | SwiftUI Xcode project that embeds the shared Kotlin framework as the KotlinConf iOS app. |  | KotlinConfAppScheme |
| KotlinMultiplatformLinkedPackage | support | config |  | no | app/iosApp/KotlinMultiplatformLinkedPackage | swiftpm | app/iosApp/KotlinMultiplatformLinkedPackage/Package.swift |  |  | `[{"tool": "swift", "version": "5.9", "declared_in": "app/iosApp/KotlinMultiplatformLinkedPackage/Package.swift:1"}]` | swift package manager | written by the Kotlin Gradle plugin for the SwiftPM dependencies of :app:shared: empty Objective-C stubs | Swift package generated by the Kotlin Gradle plugin to declare the SwiftPM dependencies of the shared module, with empty stubs. |  |  |
| io_github_mirzemehdi_kmpnotifier_push_firebase_2_0_2 | support | config |  | no | app/iosApp/KotlinMultiplatformLinkedPackage/subpackages/io_github_mirzemehdi_kmpnotifier_push_firebase_2_0_2 | swiftpm | app/iosApp/KotlinMultiplatformLinkedPackage/subpackages/io_github_mirzemehdi_kmpnotifier_push_firebase_2_0_2/Package.swift |  |  | `[{"tool": "swift", "version": "5.9", "declared_in": "app/iosApp/KotlinMultiplatformLinkedPackage/subpackages/io_github_mirzemehdi_kmpnotifier_push_firebase_2_0_2/Package.swift:1"}]` | swift package manager, firebase ios sdk | generated stub named after the Maven coordinate io.github.mirzemehdi:kmpnotifier-push-firebase:2.0.2; it asks for FirebaseMessaging | Generated Swift subpackage that declares the FirebaseMessaging dependency of kmpnotifier, with empty stubs. |  |  |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| project-reference | :backend | :core |  | backend/build.gradle.kts:25 | gradle project dependency |
| assets | :backend | :app:adminApp | app/adminApp/build.gradle.kts:46, backend/build.gradle.kts:95 | backend/build.gradle.kts:91 | configuration adminPanel takes adminDistribution (jsBrowserDistribution) into resources admin/ |
| project-reference | :app:shared | :core |  | app/shared/build.gradle.kts:57 | gradle project dependency |
| project-reference | :app:shared | :app:ui-components |  | app/shared/build.gradle.kts:58 | gradle project dependency |
| project-reference | :app:androidApp | :app:shared |  | app/androidApp/build.gradle.kts:18 | gradle project dependency |
| project-reference | :app:desktopApp | :app:shared |  | app/desktopApp/build.gradle.kts:10 | gradle project dependency |
| project-reference | :app:webApp | :app:shared |  | app/webApp/build.gradle.kts:32 | gradle project dependency |
| project-reference | :app:adminApp | :core |  | app/adminApp/build.gradle.kts:26 | gradle project dependency |
| dependency | iosApp | :app:shared | app/iosApp/KotlinConf.xcodeproj/project.pbxproj:205, app/shared/build.gradle.kts:48 | app/iosApp/iosApp/ContentView.swift:2 | the Compile Kotlin build phase runs ./gradlew :app:shared:embedAndSignAppleFrameworkForXcode; Swift imports the framework as shared |
| dependency | iosApp | KotlinMultiplatformLinkedPackage |  | app/iosApp/KotlinConf.xcodeproj/project.pbxproj:162 | local swift package |
| dependency | KotlinMultiplatformLinkedPackage | io_github_mirzemehdi_kmpnotifier_push_firebase_2_0_2 |  | app/iosApp/KotlinMultiplatformLinkedPackage/Package.swift:16 | local swift package |
| http | :app:shared | :backend | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/URLs.kt:6, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/URLs.kt:5 | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/di/AppBindings.kt:99 | URLs.PRODUCTION_URL, or URLs.STAGING_URL when the stored flags differ from the platform's; never a local address |
| http | :app:adminApp | :backend |  | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/AdminApi.kt:23 | window.location.origin: the backend that serves the page |

## 8. External services and projects

| name | type | declared_in | url | used_by | registry |
| --- | --- | --- | --- | --- | --- |
| Sessionize | servizio o API | backend/src/main/resources/application.yaml:14, backend/src/main/resources/application.yaml:15 | https://sessionize.com/api/v2/<event>/view/All and https://sessionize.com/image/ | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/SessionizeService.kt::SessionizeService.synchronizeWithSessionize, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/SessionizeService.kt::SessionizeService.fetchImage |  |
|  | servizio o API | gradle/libs.versions.toml:69, app/shared/build.gradle.kts:91, app/androidApp/build.gradle.kts:7, app/iosApp/KotlinConf.xcodeproj/project.pbxproj:461, app/iosApp/KotlinMultiplatformLinkedPackage/subpackages/io_github_mirzemehdi_kmpnotifier_push_firebase_2_0_2/Package.swift:26 |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/AppInit.kt::initNotifier, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:113, app/iosApp/iosApp/iOSApp.swift:43, app/iosApp/iosApp/iOSApp.swift:63, app/shared/src/iosMain/kotlin/org/jetbrains/kotlinconf/IOSNotifications.kt::handleRemoteNotification | firebase.messaging |
|  | database | backend/build.gradle.kts:51, gradle/libs.versions.toml:110, backend/src/main/resources/application.yaml:24 |  | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt::KotlinConfRepository | postgresql |
|  | database | backend/build.gradle.kts:50, gradle/libs.versions.toml:65 |  | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt:50, backend/src/test/kotlin/MigrationRunnerTest.kt::MigrationRunnerTest, backend/src/test/kotlin/MigrationV002Test.kt::MigrationV002Test | h2 |
|  | servizio o API | Procfile:1, app.json:5 |  |  | heroku |
|  | servizio o API | .github/workflows/web-deploy.yml:56, README.md:18 | https://jetbrains.github.io/kotlinconf-app/ |  | github.pages |
|  | servizio o API | .github/workflows/build-all.yml, .github/workflows/web-deploy.yml |  |  | github.actions |

## 9. Entry points

### route

| kind | module | method | path | handler | at | auth | literal | middleware | static | mounted_under |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | :backend | GET | /healthz | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/RoutesModule.kt::routesModule | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/RoutesModule.kt:22 | none |  |  |  |  |
|  | :backend | GET | /time | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/TimeRoutes.kt::timeRoutes | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/TimeRoutes.kt:21 | none | "time" |  |  |  |
|  | :backend | POST | /time/{timestamp} | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/TimeRoutes.kt::timeRoutes | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/TimeRoutes.kt:24 | admin token | "time/{timestamp}" | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/utils.kt::checkAdminKey |  |  |
|  | :backend | POST | /sessionizeSync | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/AdminRoutes.kt::adminRoutes | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/AdminRoutes.kt:17 | admin token | "sessionizeSync" | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/utils.kt::checkAdminKey |  |  |
| static resources of the classpath folder admin, index.html by default, and every path below | :backend | GET | /admin | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/AdminPanelRoutes.kt::adminPanelRoutes | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/AdminPanelRoutes.kt:11 | none |  |  | app/adminApp/src/jsMain/resources/index.html |  |
|  | :backend | GET | /config | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ConfigRoutes.kt::configRoutes | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ConfigRoutes.kt:17 | none | "config" |  |  |  |
|  | :backend | POST | /{year}/sign | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/UserRoutes.kt::userRoutes | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/UserRoutes.kt:24 | none: the body is the user id to register | post("sign") |  |  | /{year} |
|  | :backend | GET | /{year}/sign | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/UserRoutes.kt::userRoutes | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/UserRoutes.kt:39 | user token | get("sign") | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/utils.kt::validatePrincipal |  | /{year} |
|  | :backend | GET | /{year}/conference | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ScheduleRoutes.kt::scheduleRoutes | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ScheduleRoutes.kt:28 | none | get("conference") |  |  | /{year} |
|  | :backend | GET | /{year}/vote | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt::votingRoutes | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:41 | user token | get { | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/utils.kt::validatePrincipal |  | /{year} then route("vote") |
|  | :backend | POST | /{year}/vote | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt::votingRoutes | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:47 | user token; only for the current year | post { | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/utils.kt::validatePrincipal |  | /{year} then route("vote") |
|  | :backend | GET | /{year}/vote/all | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt::votingRoutes | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:79 | admin token | get("all") | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/utils.kt::checkAdminKey |  | /{year} then route("vote") |
|  | :backend | POST | /{year}/feedback | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt::votingRoutes | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:88 | user token; only for the current year | post { | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/utils.kt::validatePrincipal |  | /{year} then route("feedback") |
|  | :backend | GET | /{year}/feedback/summary | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt::votingRoutes | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:111 | admin token | get("summary") | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/utils.kt::checkAdminKey |  | /{year} then route("feedback") |
|  | :backend | GET | /{year}/sessionize/image/{imageId} | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ImageProxyRoutes.kt::imageProxyRoutes | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ImageProxyRoutes.kt:20 | none | "sessionize/image/{imageId}" |  |  | /{year} |
|  | :backend | GET | /{year}/conference-info | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ConferenceInfoRoutes.kt::conferenceInfoRoutes | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ConferenceInfoRoutes.kt:31 | none | "conference-info" |  |  | /{year} |
|  | :backend | GET | /{year}/partner-logos/{filename} | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ConferenceInfoRoutes.kt::conferenceInfoRoutes | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ConferenceInfoRoutes.kt:37 | none | "partner-logos/{filename}" |  |  | /{year} |
|  | :backend | GET | /{year}/maps/{filename} | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ConferenceInfoRoutes.kt::conferenceInfoRoutes | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ConferenceInfoRoutes.kt:44 | none | "maps/{filename}" |  |  | /{year} |
|  | :backend | GET | /{year}/golden-kodee | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/GoldenKodeeRoutes.kt::goldenKodeeRoutes | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/GoldenKodeeRoutes.kt:22 | none | "golden-kodee" |  |  | /{year} |
|  | :backend | GET | /{year}/documents/{name} | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/DocumentsRoutes.kt::documentsRoutes | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/DocumentsRoutes.kt:23 | none | "documents/{name}" |  |  | /{year} |

### page

| module | title | route | also | rendered_by | at | view_model | start | top_level | document | template |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| :app:shared | Privacy notice | StartPrivacyNoticeScreen | AppPrivacyNoticePrompt (NavHost.kt:435), with confirmation required | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/AppPrivacyNoticePrompt.kt::AppPrivacyNoticePrompt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:245 | PrivacyNoticeViewModel | the first screen until onboarding is complete |  |  |  |
| :app:shared | Notifications | StartNotificationsScreen |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/StartNotificationsScreen.kt::StartNotificationsScreen | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:266 | StartNotificationsViewModel |  |  |  |  |
| :app:shared | Schedule | ScheduleScreen |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/ScheduleScreen.kt::ScheduleScreen | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:274 | ScheduleViewModel | the first screen once onboarding is complete | yes |  |  |
| :app:shared | Speakers | SpeakersScreen |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SpeakersScreen.kt::SpeakersScreen | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:286 | SpeakersViewModel |  | yes |  |  |
| :app:shared | Golden Kodee | GoldenKodeeScreen |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/GoldenKodeeScreen.kt::GoldenKodeeScreen | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:292 | GoldenKodeeViewModel |  | yes |  |  |
| :app:shared | Golden Kodee (Finalist or Winner) | GoldenKodeeFinalistScreen(categoryId, nomineeId) |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/GoldenKodeeFinalistScreen.kt::GoldenKodeeFinalistScreen | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:300 | GoldenKodeeFinalistViewModel |  |  |  |  |
| :app:shared | Map | MapScreen |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/MapScreen.kt::MapScreen | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:308 | MapViewModel |  | yes |  |  |
| :app:shared | Map (one room) | NestedMapScreen(roomName) |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/MapScreen.kt::NestedMapScreen | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:451 | MapViewModel |  |  |  |  |
| :app:shared | Info | InfoScreen |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/InfoScreen.kt::InfoScreen | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:315 | InfoViewModel |  | yes |  |  |
| :app:shared | Speaker | SpeakerDetailScreen(speakerId) |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SpeakerDetailScreen.kt::SpeakerDetailScreen | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:331 | SpeakerDetailViewModel |  |  |  |  |
| :app:shared | Session | SessionScreen(sessionId) |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SessionScreen.kt::SessionScreen | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:338 | SessionViewModel, FeedbackViewModel |  |  |  |  |
| :app:shared | About the app | AboutAppScreen |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/AboutAppScreen.kt::AboutAppScreen | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:352 |  |  |  |  |  |
| :app:shared | Licenses | LicensesScreen |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/licenses/LicenseScreens.kt::LicensesScreen | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:365 | LicensesViewModel |  |  |  |  |
| :app:shared | {licenseName} | SingleLicenseScreen(licenseName, licenseText) |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/licenses/LicenseScreens.kt::SingleLicenseScreen | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:373 |  |  |  |  |  |
| :app:shared | About the conference | AboutConferenceScreen |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/AboutConference.kt::AboutConference | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:380 | AboutConferenceViewModel |  |  |  |  |
| :app:shared | Code of Conduct | CodeOfConductScreen |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/CodeOfConduct.kt::CodeOfConduct | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:390 | DocumentsViewModel |  |  | documents/code-of-conduct.md |  |
| :app:shared | Settings | SettingsScreen |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SettingsScreen.kt::SettingsScreen | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:393 | SettingsViewModel |  |  |  |  |
| :app:shared | Privacy Notice (KotlinConf 2025 Privacy Notice for Visitors) | VisitorPrivacyNoticeScreen |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/VisitorPrivacyNotice.kt::VisitorPrivacyNotice | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:396 | DocumentsViewModel |  |  |  |  |
| :app:shared | Privacy Notice (KotlinConf App Privacy Notice) | AppPrivacyNoticeScreen |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/AppPrivacyNotice.kt::AppPrivacyNotice | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:399 | DocumentsViewModel |  |  |  |  |
| :app:shared | General Terms and Conditions | TermsOfUseScreen |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/VisitorTermsOfUse.kt::VisitorTermsOfUse | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:405 | DocumentsViewModel |  |  |  |  |
| :app:shared | Terms of Use (KotlinConf App Terms of Use) | AppTermsOfUseScreen |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/AppTermsOfUse.kt::AppTermsOfUse | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:412 | DocumentsViewModel |  |  |  |  |
| :app:shared | Partners | PartnersScreen |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/PartnersScreen.kt::PartnersScreen | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:420 | PartnersViewModel |  |  |  |  |
| :app:shared | Partner | PartnerDetailScreen(partnerId) |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/PartnerDetailScreen.kt::PartnerDetailScreen | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:428 | PartnerDetailViewModel |  |  |  |  |
| :app:shared | Developer Menu | DeveloperMenuScreen(skipWarningDelay) |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/DeveloperMenuScreen.kt::DeveloperMenuScreen | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:444 |  |  |  |  |  |
| :app:adminApp | KotlinConf Admin | /admin |  | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt::AdminApp | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:60 |  |  |  |  | app/adminApp/src/jsMain/resources/index.html |
| :app:adminApp | Overview (state Screen.Overview, no address of its own) |  |  | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/OverviewScreen.kt::OverviewScreen | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:70 |  |  |  |  |  |
| :app:adminApp | User (state Screen.User, no address of its own) |  |  | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/UserScreen.kt::UserScreen | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:76 |  |  |  |  |  |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| Schedule (tab) | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavScaffold.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavScaffold.kt:60 | activates the top-level route ScheduleScreen |  |
| Speakers (tab) | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavScaffold.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavScaffold.kt:66 | activates the top-level route SpeakersScreen |  |
| Golden Kodee (tab) | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavScaffold.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavScaffold.kt:72 | activates the top-level route GoldenKodeeScreen; shown only when Golden Kodee data exists |  |
| Map (tab) | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavScaffold.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavScaffold.kt:78 | activates the top-level route MapScreen |  |
| Info (tab) | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavScaffold.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavScaffold.kt:84 | activates the top-level route InfoScreen |  |
| Accept | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/AppPrivacyNoticePrompt.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/AppPrivacyNoticePrompt.kt:168 | POST /{year}/sign with the installation id, then stores policySigned | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/PrivacyNoticeViewModel.kt::PrivacyNoticeViewModel.acceptPrivacyNotice |
| Reject | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/AppPrivacyNoticePrompt.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/AppPrivacyNoticePrompt.kt:163 | goes on without a consent (to Notifications, or to Schedule where notifications are not supported) |  |
| Let’s get started! | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/StartNotificationsScreen.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/StartNotificationsScreen.kt:95 | asks the notification permission, then opens Schedule | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/StartNotificationsViewModel.kt::StartNotificationsViewModel.requestNotificationPermissions |
| Session reminders / Schedule updates (switches, onboarding) | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/StartNotificationsScreen.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/StartNotificationsScreen.kt:83 | stores the notification settings; the stored value drives the Firebase topic subscription | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/StartNotificationsViewModel.kt::StartNotificationsViewModel.setNotificationSettings |
| Search and filters of Schedule | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/ScheduleScreen.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/ScheduleScreen.kt:144 | filters the agenda in memory | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/ScheduleViewModel.kt::ScheduleViewModel.setSearchParams |
| Retry (Schedule) | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/ScheduleScreen.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/ScheduleScreen.kt:176 | GET /{year}/conference-info, /{year}/golden-kodee and /{year}/conference again | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/ScheduleViewModel.kt::ScheduleViewModel.refresh |
| Bookmark of a session card (Schedule) | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/ScheduleScreen.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/ScheduleScreen.kt:231 | writes the favourites and schedules or cancels the local reminders | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/ScheduleViewModel.kt::ScheduleViewModel.onBookmark |
| Session card (Schedule) | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:280 | opens SessionScreen(sessionId) |  |
| Bookmark (Session) | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SessionScreen.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SessionScreen.kt:206 | writes the favourites and schedules or cancels the local reminders | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SessionViewModel.kt::SessionViewModel.toggleFavorite |
| How was the talk? (three emotions) | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/Feedback.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/Feedback.kt:225 | POST /{year}/vote when the policy is signed, otherwise opens the privacy prompt first | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/FeedbackViewModel.kt::FeedbackViewModel.selectEmotion |
| Send the comment | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/Feedback.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/Feedback.kt:277 | POST /{year}/feedback | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/FeedbackViewModel.kt::FeedbackViewModel.submitFeedbackWithComment |
| Watch the recording | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:345 | opens the session's videoUrl with the system's handler |  |
| Search (Speakers) | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SpeakersScreen.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SpeakersScreen.kt:74 | filters the speakers in memory | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SpeakersViewModel.kt::SpeakersViewModel.setSearchText |
| Retry (Map) | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/MapScreen.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/MapScreen.kt:140 | loads the conference data again and downloads the missing documents and maps | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/MapViewModel.kt::MapViewModel.refresh |
| How to find the venue | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:311 | opens the device's maps app on the venue address (geo: intent on Android) |  |
| Info menu: About the conference, About the app, Our partners, Code of conduct, Settings | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:319 | opens AboutConferenceScreen, AboutAppScreen, PartnersScreen, CodeOfConductScreen or SettingsScreen (lines 319 to 327) |  |
| Twitter, Slack, Bluesky | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:324 | opens an external address with the system's handler |  |
| Color theme | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SettingsScreen.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SettingsScreen.kt:62 | stores the theme | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SettingsViewModel.kt::SettingsViewModel.setTheme |
| Session reminders / Schedule updates (switches, Settings) | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SettingsScreen.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SettingsScreen.kt:73 | stores the notification settings, reschedules or cancels the reminders, asks the permission | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/SettingsViewModel.kt::SettingsViewModel.setNotificationSettings |
| GitHub repository, Rate the app, Made with Junie | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:356 | opens an external address with the system's handler (lines 356, 357, 361) |  |
| Hidden entry to the Developer Menu | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/AboutAppScreen.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/AboutAppScreen.kt:117 | opens DeveloperMenuScreen |  |
| Save changes (Developer Menu) | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/DeveloperMenuScreen.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/DeveloperMenuScreen.kt:183 | stores the flags | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/flags/FlagsManager.kt::FlagsManager.updateFlags |
| Reset all (Developer Menu) | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/DeveloperMenuScreen.kt | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/DeveloperMenuScreen.kt:173 | stores the platform's flags again | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/flags/FlagsManager.kt::FlagsManager.resetFlags |
| Load data | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:117 | GET /{year}/conference, GET /{year}/vote/all and GET /{year}/feedback/summary with the admin token | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt::AdminApp.load |
| Download CSV | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/OverviewScreen.kt | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/OverviewScreen.kt:81 | builds kotlinconf-<year>-votes.csv from the visible rows and downloads it in the browser | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/OverviewScreen.kt::exportCsv |
| Pseudonym of a user in a comment | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/OverviewScreen.kt | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:73 | shows the User screen of that user |  |
| ← Back to overview | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/UserScreen.kt | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/UserScreen.kt:18 | shows the Overview screen |  |

### main

| module | declared_in | symbol | how | then |
| --- | --- | --- | --- | --- |
| :backend | backend/src/main/resources/application.yaml:7 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/DiModule.kt::diModule | main class io.ktor.server.netty.EngineMain (backend/build.gradle.kts:12), a library class: it loads application.yaml and runs its four modules in order | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/StartupModule.kt::startupModule, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/PluginsModule.kt::pluginsSetup, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/RoutesModule.kt::routesModule |
| :app:androidApp | app/androidApp/src/main/AndroidManifest.xml:17 | app/androidApp/src/main/kotlin/org/jetbrains/kotlinconf/android/KotlinConfApplication.kt::KotlinConfApplication.onCreate | Android Application class: creates the Metro graph and calls initApp |  |
| :app:androidApp | app/androidApp/src/main/AndroidManifest.xml:20 | app/androidApp/src/main/kotlin/org/jetbrains/kotlinconf/android/MainActivity.kt::MainActivity.onCreate | launcher activity: setContent { App(appGraph) } |  |
| :app:desktopApp | app/desktopApp/build.gradle.kts:21 | app/desktopApp/src/main/kotlin/org/jetbrains/kotlinconf/main.kt::main | mainClass org.jetbrains.kotlinconf.MainKt of compose.desktop: one window with App(graph) |  |
| :app:webApp | app/webApp/src/webMain/resources/index.html:108 | app/webApp/src/webMain/kotlin/org/jetbrains/kotlinconf/main.kt::main | executable binary of the wasmJs and js targets, loaded by index.html as kotlinconf-app.js: ComposeViewport { App(appGraph) } |  |
| :app:adminApp | app/adminApp/src/jsMain/resources/index.html:119 | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt::main | executable binary of the js target, loaded by index.html as /admin/admin.js: renderComposable on #root |  |
| iosApp | app/iosApp/iosApp/iOSApp.swift:6 | app/iosApp/iosApp/iOSApp.swift::iOSApp | @main SwiftUI App; the AppDelegate configures Firebase and calls the Kotlin initApp (exported as Main_iosKt.doInitApp); ContentView hosts Main_iosKt.MainViewController() |  |
| :app:shared | app/iosApp/iosApp/ContentView.swift:6 | app/shared/src/iosMain/kotlin/org/jetbrains/kotlinconf/main.ios.kt::MainViewController | the Kotlin entry of the iOS framework shared, called from Swift |  |
| :app:shared |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/AppInit.kt::initApp | common start that every launcher calls before the interface: flags, logging and KMPNotifier with Firebase |  |
| :app:shared |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/App.kt::App | the root composable every launcher hosts |  |

### scheduled

| module | what | symbol | at | every | started_at |
| --- | --- | --- | --- | --- | --- |
| :backend | Sessionize sync: reads the event's All view and replaces the conference held in memory | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/SessionizeService.kt::SessionizeService.synchronizeWithSessionize | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/SessionizeService.kt:45 | sessionize.interval minutes (60 in application.yaml); the first run is when the service is created, and the service is a lazy Koin singleton: at the first request whose handler uses it, not shown to be at start | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/SessionizeService.kt:34 |
| :app:shared | clock tick: publishes the current event time, after one GET /time at start to compute the offset | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/TimeProvider.kt::ServerBasedTimeProvider.run | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/TimeProvider.kt:53 | 60 seconds while the app runs | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:105 |
| :app:shared | session reminders: an exact alarm (Android), a calendar trigger (iOS) or a delayed service-worker message (web) five minutes before a favourite session and at its end | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt::ConferenceService.scheduleNotification | app/shared/src/androidMain/kotlin/org/jetbrains/kotlinconf/AndroidLocalNotificationService.kt:130 | once per reminder, at the time the operating system keeps | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:420 |

### event

| module | declared_in | what | at | runs_in | symbol |
| --- | --- | --- | --- | --- | --- |
|  |  | Build all apps: on a pull request or a push to main, six jobs (desktop, desktop release, Android, iOS, web, backend) | .github/workflows/build-all.yml:2 | Github Actions |  |
|  |  | Publish Application on GitHub Pages: on a push to main or web | .github/workflows/web-deploy.yml:2 | Github Actions |  |
| :app:androidApp |  | a new intent reaches the activity (a notification tapped): local id to the navigation, anything else to KMPNotifier | app/androidApp/src/main/kotlin/org/jetbrains/kotlinconf/android/MainActivity.kt:60 |  | app/androidApp/src/main/kotlin/org/jetbrains/kotlinconf/android/MainActivity.kt::MainActivity.onNewIntent |
| :app:shared | app/shared/src/androidMain/AndroidManifest.xml:10 | the alarm of a scheduled reminder fires and the receiver shows the notification | app/shared/src/androidMain/kotlin/org/jetbrains/kotlinconf/AndroidLocalNotificationService.kt:197 |  | app/shared/src/androidMain/kotlin/org/jetbrains/kotlinconf/AndroidLocalNotificationService.kt::AlarmBroadcastReceiver.onReceive |
| iosApp |  | a notification is tapped, local or remote | app/iosApp/iosApp/iOSApp.swift:29 |  | app/iosApp/iosApp/iOSApp.swift::AppDelegate.userNotificationCenter |
| iosApp |  | a remote notification arrives: its payload goes to KMPNotifier | app/iosApp/iosApp/iOSApp.swift:50 |  | app/iosApp/iosApp/iOSApp.swift::AppDelegate.application |
| iosApp |  | a new APNs token: handed to Firebase Messaging | app/iosApp/iosApp/iOSApp.swift:59 |  | app/iosApp/iosApp/iOSApp.swift::AppDelegate.application |
| :app:shared |  | KMPNotifier listener: a push notification clicked, with a sessionId in its payload, opens that session | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/AppInit.kt:62 |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/AppInit.kt::initNotifier |
| :app:shared |  | the stored AppConfig changes: the year graph is recreated and the year's data, assets, policy status and votes are loaded | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:83 |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt::ConferenceService |
| :app:shared |  | the stored notification settings change: subscribe to or unsubscribe from the Firebase topic ScheduleUpdates | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:111 |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt::ConferenceService |
| :app:shared |  | a navigation request from a notification is received and the session opens | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:97 |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt::NotificationHandler |
| :app:webApp | app/webApp/src/webMain/resources/index.html:112 | service worker receives register-notification or cancel-notification message from ServiceWorkerLocalNotificationService and schedules or cancels self.registration.showNotification | app/webApp/src/webMain/resources/service-worker.js:63 |  |  |
| :backend |  | ApplicationStopped: closes Koin and with it the HTTP client | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/DiModule.kt:31 |  | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/DiModule.kt::diModule |
| :backend |  | creation of the repository (a lazy Koin singleton: at the first request whose handler uses it): connects to the database and runs the SQL migrations | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt:60 |  | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt::KotlinConfRepository |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| :backend | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/plugins/Authenticate.kt::BearerChecker | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/PluginsModule.kt:84 | on every call: a Bearer token becomes the call's principal, with no check; the handlers check it |
| :backend | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/PluginsModule.kt::pluginsSetup | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/PluginsModule.kt:47 | StatusPages: the project's exceptions become 503, 400, 401, 404 and 403; any other 500 |
| :backend | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/PluginsModule.kt::pluginsSetup | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/PluginsModule.kt:69 | CORS for any host, with credentials; AutoHeadResponse answers HEAD for every GET route |
| :app:shared | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt::YearlyApi.apiUrl | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:113 | on every year call of the app: adds Authorization: Bearer <installation id> when the id exists, Cache-Control: no-cache, and the year in front of the path |

### test

| module | at | runner | note |
| --- | --- | --- | --- |
| :backend | backend/src/test/kotlin/AdminVotesApiTest.kt:23 | gradle test (kotlin-test on JUnit Platform, ktor-server-test-host) |  |
| :backend | backend/src/test/kotlin/ApiTest.kt:13 | gradle test (kotlin-test on JUnit Platform, ktor-server-test-host) | the requests to /2025/conference create SessionizeService, which calls the real Sessionize address of test-application.yaml |
| :backend | backend/src/test/kotlin/DataValidationTest.kt:14 | gradle test (kotlin-test on JUnit Platform) |  |
| :backend | backend/src/test/kotlin/DocumentsApiTest.kt:13 | gradle test (kotlin-test on JUnit Platform, ktor-server-test-host) |  |
| :backend | backend/src/test/kotlin/GoldenKodeeApiTest.kt:15 | gradle test (kotlin-test on JUnit Platform, ktor-server-test-host) |  |
| :backend | backend/src/test/kotlin/MapsApiTest.kt:16 | gradle test (kotlin-test on JUnit Platform, ktor-server-test-host) |  |
| :backend | backend/src/test/kotlin/MigrationRunnerTest.kt:11 | gradle test (kotlin-test on JUnit Platform) |  |
| :backend | backend/src/test/kotlin/MigrationV002Test.kt:24 | gradle test (kotlin-test on JUnit Platform) |  |
| :backend | backend/src/test/kotlin/YearBasedApiTest.kt:26 | gradle test (kotlin-test on JUnit Platform, ktor-server-test-host) |  |
| :app:shared | app/shared/src/commonTest/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImplMigrationTest.kt:18 | gradle jvmTest (kotlin-test, common source set: also the other targets' test tasks) |  |
| :app:shared | app/shared/src/jvmTest/kotlin/org/jetbrains/kotlinconf/storage/OkioAssetStorageTest.kt:12 | gradle jvmTest (kotlin-test, JVM only) |  |

### job

| name | kind | module | at | does |
| --- | --- | --- | --- | --- |
| prepareRelease | task | : | gradle/releases.gradle.kts:24 | updateVersion, then :app:shared:exportLibraryDefinitions |
| updateVersion | task | : | gradle/releases.gradle.kts:33 | checks that Android, iOS and shared agree on the version, then writes the next one into four files |

## 10. Routes and their callers

| module | method | path | from | caller | handler | address | built_at | through | path_from | sent_by | sent_at | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| :backend | GET | /time | :app:shared | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/ApplicationApi.kt:36 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/TimeRoutes.kt::timeRoutes | {baseUrl}/time | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/ApplicationApi.kt:60 | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/TimeProvider.kt:45 |  |  |  |  |
| :backend | GET | /config | :app:shared | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/ApplicationApi.kt:41 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ConfigRoutes.kt::configRoutes | {baseUrl}/config | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/ApplicationApi.kt:60 | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:72 |  |  |  |  |
| :backend | GET | /{year}/conference | :app:shared | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:46 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ScheduleRoutes.kt::scheduleRoutes | {baseUrl}/{year}/conference | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:119 | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:198 |  |  |  |  |
| :backend | GET | /{year}/conference-info | :app:shared | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:50 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ConferenceInfoRoutes.kt::conferenceInfoRoutes | {baseUrl}/{year}/conference-info | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:119 | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:192 |  |  |  |  |
| :backend | GET | /{year}/golden-kodee | :app:shared | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:54 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/GoldenKodeeRoutes.kt::goldenKodeeRoutes | {baseUrl}/{year}/golden-kodee | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:119 | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:195 |  |  |  |  |
| :backend | GET | /{year}/documents/{name} | :app:shared | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:58 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/DocumentsRoutes.kt::documentsRoutes | {baseUrl}/{year}/{path}, the path a parameter: documents/<name>.md | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:119 | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:534, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:570 | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:513, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/CodeOfConduct.kt:22, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/PrivacyNoticeViewModel.kt:52 |  |  |  |
| :backend | GET | /{year}/maps/{filename} | :app:shared | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:58 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ConferenceInfoRoutes.kt::conferenceInfoRoutes | {baseUrl}/{year}/{path}, the path from the downloaded data: mapData.floors[].svgPathLight and svgPathDark (maps/<file>.svg) | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:119 | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:534, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:570, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/MapViewModel.kt:64 | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:521, backend/src/main/resources/years/2026/conference-info.json:262 |  |  |  |
| :backend | POST | /{year}/sign | :app:shared | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:63 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/UserRoutes.kt::userRoutes | {baseUrl}/{year}/sign | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:119 | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:262 |  |  |  |  |
| :backend | GET | /{year}/sign | :app:shared | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:72 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/UserRoutes.kt::userRoutes | {baseUrl}/{year}/sign | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:119 | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:495 |  |  |  |  |
| :backend | POST | /{year}/vote | :app:shared | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:77 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt::votingRoutes | {baseUrl}/{year}/vote | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:119 | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:349, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:477 |  |  |  |  |
| :backend | POST | /{year}/feedback | :app:shared | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:85 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt::votingRoutes | {baseUrl}/{year}/feedback | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:119 | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:355 |  |  |  |  |
| :backend | GET | /{year}/vote | :app:shared | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:93 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt::votingRoutes | {baseUrl}/{year}/vote | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:119 | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:469 |  |  |  |  |
| :backend | GET | /{year}/partner-logos/{filename} | :app:shared | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/PartnersScreen.kt:97 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ConferenceInfoRoutes.kt::conferenceInfoRoutes | the whole address is data: conference.baseUrl/{year}/partner-logos/<file>.svg, written by the backend into the conference info | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/ConferenceInfoService.kt:63 |  |  | Coil image loading in :app:ui-components (PartnerCard) |  |  |
| :backend | GET | /{year}/partner-logos/{filename} | :app:shared | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/PartnerDetailScreen.kt:48 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ConferenceInfoRoutes.kt::conferenceInfoRoutes | the whole address is data, as above | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/ConferenceInfoService.kt:63 |  |  | Coil image loading in :app:ui-components (NetworkImage) |  |  |
| :backend | GET | /{year}/partner-logos/{filename} | :app:shared | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/InfoScreen.kt:87 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ConferenceInfoRoutes.kt::conferenceInfoRoutes | the whole address is data: images.kotlinConfLight or kotlinConfDark, which the data keeps under partner-logos/ | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/ConferenceInfoService.kt:52 |  |  | Coil image loading |  |  |
| :backend | GET | /{year}/partner-logos/{filename} | :app:shared | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/AboutConference.kt:107 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ConferenceInfoRoutes.kt::conferenceInfoRoutes | the whole address is data: images.kotlinConfLight or kotlinConfDark | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/ConferenceInfoService.kt:52 |  |  | Coil image loading |  |  |
| :backend | GET | /{year}/conference | :app:adminApp | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/AdminApi.kt:31 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ScheduleRoutes.kt::scheduleRoutes | $origin/$year/conference |  | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:46 |  |  | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/AdminApi.kt:38 |  |
| :backend | GET | /{year}/vote/all | :app:adminApp | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/AdminApi.kt:33 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt::votingRoutes | $origin/$year/vote/all |  | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:47 |  |  | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/AdminApi.kt:38 |  |
| :backend | GET | /{year}/feedback/summary | :app:adminApp | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/AdminApi.kt:35 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt::votingRoutes | $origin/$year/feedback/summary |  | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:48 |  |  | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/AdminApi.kt:38 |  |
| :backend | GET | /admin | :app:adminApp | app/adminApp/src/jsMain/resources/index.html:119 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/AdminPanelRoutes.kt::adminPanelRoutes | /admin/admin.js, a file below the static mount |  |  |  |  |  |  |
| :backend | POST | /time/{timestamp} |  |  | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/TimeRoutes.kt::timeRoutes |  |  |  |  |  |  | no caller in the repository |
| :backend | POST | /sessionizeSync |  |  | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/AdminRoutes.kt::adminRoutes |  |  |  |  |  |  | no caller in the repository |
| :backend | GET | /{year}/sessionize/image/{imageId} |  |  | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ImageProxyRoutes.kt::imageProxyRoutes |  |  |  |  |  |  | no caller in the repository |
| :backend | GET | /healthz |  |  | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/RoutesModule.kt::routesModule |  |  |  |  |  |  | no caller in the repository: a health check for whoever hosts the backend |

## 11. Calls to external services

| method | path | to | what | caller | through |
| --- | --- | --- | --- | --- | --- |
| GET | /api/v2/<event>/view/All | Sessionize | the whole event (sessions, rooms, speakers, categories): when the service is created, then every sessionize.interval minutes, and on POST /sessionizeSync; the address is the configuration key sessionize.url | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/SessionizeService.kt:53 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/SessionizeService.kt:39 |
| GET | /image/{imageId} | Sessionize | one image, for GET /{year}/sessionize/image/{imageId}; the address is the configuration key sessionize.imagesUrl | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/SessionizeService.kt:64 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ImageProxyRoutes.kt:25 |
|  |  | firebase.messaging | KMPNotifier.initialize with FirebasePush: registers the device for push notifications, at the start of every launcher | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/AppInit.kt:60 |  |
|  |  | firebase.messaging | subscribeToTopic(ScheduleUpdates) when the setting scheduleUpdates is on | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:117 |  |
|  |  | firebase.messaging | unSubscribeFromTopic(ScheduleUpdates) when it is off | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:118 |  |
|  |  | firebase.messaging | FirebaseApp.configure() at launch, from GoogleService-Info.plist | app/iosApp/iosApp/iOSApp.swift:43 |  |
|  |  | firebase.messaging | hands the APNs device token to Firebase Messaging | app/iosApp/iosApp/iOSApp.swift:63 |  |
|  |  | postgresql | JDBC connection through a Hikari pool to jdbc:postgresql://{database.host}/{database.database}, when the host is not blank | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt:57 |  |
|  |  | h2 | otherwise an H2 file database in PostgreSQL mode, ./kotlinconfg in the working folder | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt:57 |  |
|  |  | github.pages | deploys the uploaded folder app/webApp/build/dist/composeWebCompatibility/productionExecutable | .github/workflows/web-deploy.yml:56 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| database/Users | sql table (Exposed), key uuid | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema/Users.kt:6, backend/src/main/resources/db/migrations/V001__initial_schema.sql:4 | entità | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt::KotlinConfRepository.createUser | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt::KotlinConfRepository.validateUser, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt::KotlinConfRepository.createUser, backend/src/main/resources/db/migrations/V004__add_year_and_signed_policies_again.sql:22 | `{"writes": ["backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/UserRoutes.kt:33"], "reads": ["backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/utils.kt::validatePrincipal"]}` |
| database/SignedPolicies | sql table (Exposed), key uuid and year; renamed to lowercase by V003 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema/SignedPolicies.kt:9, backend/src/main/resources/db/migrations/V002__add_year_and_signed_policies.sql:13, backend/src/main/resources/db/migrations/V004__add_year_and_signed_policies_again.sql:13 | entità | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt::KotlinConfRepository.signPolicy, backend/src/main/resources/db/migrations/V002__add_year_and_signed_policies.sql:21, backend/src/main/resources/db/migrations/V004__add_year_and_signed_policies_again.sql:21 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt::KotlinConfRepository.isPolicySigned, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt::KotlinConfRepository.signPolicy | `{"writes": ["backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/UserRoutes.kt:34"], "reads": ["backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/UserRoutes.kt:43"]}` |
| database/Votes | sql table (Exposed), key uuid and sessionId; year added by V002 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema/Votes.kt:7, backend/src/main/resources/db/migrations/V001__initial_schema.sql:12 | entità | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt::KotlinConfRepository.changeVote, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt::KotlinConfRepository.deleteVote, backend/src/main/resources/db/migrations/V002__add_year_and_signed_policies.sql:6 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt::KotlinConfRepository.getVotes, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt::KotlinConfRepository.getAllVotes, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt::KotlinConfRepository.changeVote | `{"writes": ["backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:72"], "reads": ["backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:44", "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:83"]}` |
| database/Feedback | sql table (Exposed), key uuid and sessionId; year added by V002 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema/Feedback.kt:7, backend/src/main/resources/db/migrations/V001__initial_schema.sql:23 | entità | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt::KotlinConfRepository.setFeedback, backend/src/main/resources/db/migrations/V002__add_year_and_signed_policies.sql:10 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt::KotlinConfRepository.getFeedbackSummary | `{"writes": ["backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:101"], "reads": ["backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:114"]}` |
| database/schema_migrations | sql table created by the migration runner itself | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema/MigrationRunner.kt:19 | entità | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema/MigrationRunner.kt::MigrationRunner.migrate | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema/MigrationRunner.kt::MigrationRunner.appliedVersions, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/schema/MigrationRunner.kt::MigrationRunner.currentVersion |  |
| h2 file/kotlinconfg | H2 database file ./kotlinconfg in the backend's working folder, used when database.host is blank | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt:50 | filesystem | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt::KotlinConfRepository | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt::KotlinConfRepository |  |
| backend memory/conference | in-memory MutableSharedFlow with replay 1: the conference converted from Sessionize | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/SessionizeService.kt:27 | entità | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/SessionizeService.kt::SessionizeService.synchronizeWithSessionize | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/SessionizeService.kt::SessionizeService.getConferenceData | `{"reads": ["backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/ScheduleRoutes.kt:30", "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:59"]}` |
| backend memory/simulated time | two volatile fields of TimeService | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/TimeService.kt:12 | entità | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/TimeService.kt::TimeService.updateTime | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/TimeService.kt::TimeService.now | `{"writes": ["backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/TimeRoutes.kt:34"], "reads": ["backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/TimeRoutes.kt:22", "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:62"]}` |
| backend memory/year caches | four in-memory ConcurrentHashMap caches of the resources of each year (archived conference, assets, conference info, Golden Kodee), filled on first read, never emptied | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/ArchivedDataService.kt:14, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/AssetService.kt:21, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/ConferenceInfoService.kt:17, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/GoldenKodeeService.kt:15 | entità | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/ArchivedDataService.kt::ArchivedDataService.getConferenceData, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/AssetService.kt::AssetService.getAsset, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/ConferenceInfoService.kt::ConferenceInfoService.getConferenceInfo, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/GoldenKodeeService.kt::GoldenKodeeService.getGoldenKodeeData | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/ArchivedDataService.kt::ArchivedDataService.getConferenceData, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/AssetService.kt::AssetService.getAsset, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/ConferenceInfoService.kt::ConferenceInfoService.getConferenceInfo, backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/services/GoldenKodeeService.kt::GoldenKodeeService.getGoldenKodeeData |  |
| settings/storageVersion | app settings key (multiplatform-settings): version of the stored layout | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt:176 | entità | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt::ApplicationStorageImpl.ensureCurrentVersion, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt::ApplicationStorageImpl.destructiveUpgrade | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt::ApplicationStorageImpl.ensureCurrentVersion |  |
| settings/userId | app settings key: the installation id, <platform>-<uuid>, sent as Bearer token | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt:177 | entità | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt::ApplicationStorageImpl.ensureUserId | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt:51, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:114, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:262 |  |
| settings/onboardingComplete | app settings key | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt:178 | entità | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt::ApplicationStorageImpl.setOnboardingComplete | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt::ApplicationStorageImpl.isOnboardingComplete | `{"writes": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:277"], "reads": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/App.kt:32"]}` |
| settings/theme | app settings key | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt:179 | entità | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt::ApplicationStorageImpl.setTheme | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt::ApplicationStorageImpl.getTheme | `{"writes": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:183"], "reads": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/App.kt:25"]}` |
| settings/flags | app settings key: the Flags object as JSON | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt:180 | entità | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt::ApplicationStorageImpl.setFlags | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt::ApplicationStorageImpl.getFlags, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt::ApplicationStorageImpl.getFlagsBlocking | `{"writes": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/flags/FlagsManager.kt::FlagsManager.updateFlags", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/flags/FlagsManager.kt::FlagsManager.resetFlags", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/flags/FlagsManager.kt::FlagsManager.initAndGetFlags"], "reads": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/di/AppBindings.kt:60", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/di/AppBindings.kt:111", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/flags/FlagsManager.kt:22"]}` |
| settings/config | app settings key: AppConfig as JSON (current year, supported years) | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt:181 | entità | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt::ApplicationStorageImpl.setConfig | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImpl.kt::ApplicationStorageImpl.getConfig | `{"writes": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:75"], "reads": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:81", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:176"]}` |
| settings/{year}_policySigned | app settings key, one per year | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt:47 | entità | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt::YearlyStorageImpl.setPolicySigned | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt::YearlyStorageImpl.isPolicySigned | `{"writes": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:264", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:502"], "reads": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:260", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:330", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:492"]}` |
| settings/{year}_conferenceCache | app settings key, one per year: Conference as JSON | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt:48 | entità | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt::YearlyStorageImpl.setConferenceCache | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt::YearlyStorageImpl.getConferenceCache | `{"writes": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:201"], "reads": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:128", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:146", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:199"]}` |
| settings/{year}_conferenceInfoCache | app settings key, one per year: ConferenceInfo as JSON | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt:49 | entità | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt::YearlyStorageImpl.setConferenceInfoCache | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt::YearlyStorageImpl.getConferenceInfoCache | `{"writes": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:192"], "reads": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:160", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:519"]}` |
| settings/{year}_goldenKodeeCache | app settings key, one per year: GoldenKodeeData as JSON | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt:50 | entità | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt::YearlyStorageImpl.setGoldenKodeeCache | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt::YearlyStorageImpl.getGoldenKodeeCache | `{"writes": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:195"], "reads": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:169"]}` |
| settings/{year}_favorites | app settings key, one per year: set of session ids | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt:51 | entità | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt::YearlyStorageImpl.setFavorites | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt::YearlyStorageImpl.getFavorites | `{"writes": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:216", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:382"], "reads": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:129", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:214", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:304", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:380"]}` |
| settings/{year}_notificationSettings | app settings key, one per year: NotificationSettings as JSON | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt:52 | entità | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt::YearlyStorageImpl.setNotificationSettings | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt::YearlyStorageImpl.getNotificationSettings | `{"writes": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:301"], "reads": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:109", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:287"]}` |
| settings/{year}_votes | app settings key, one per year: list of VoteInfo as JSON, the local copy of database/Votes for this installation | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt:53 | entità | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt::YearlyStorageImpl.setVotes | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/storage/YearlyStorageImpl.kt::YearlyStorageImpl.getVotes | `{"writes": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:347", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:482"], "reads": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:131", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:137", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:340", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:470"]}` |
| settings/{year}_file_{path} | app settings keys, web only: the downloaded documents and maps kept in the browser's storage | app/shared/src/webMain/kotlin/org/jetbrains/kotlinconf/storage/SettingsAssetStorage.kt:16 | entità | app/shared/src/webMain/kotlin/org/jetbrains/kotlinconf/storage/SettingsAssetStorage.kt::SettingsAssetStorage.write | app/shared/src/webMain/kotlin/org/jetbrains/kotlinconf/storage/SettingsAssetStorage.kt::SettingsAssetStorage.read | `{"writes": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:536", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:573"], "reads": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:524", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:552"]}` |
| files/{year}/{path} | files of the downloaded documents and maps, Android, iOS and desktop: under filesDir/files, Application Support/files, or the folder files of the working folder | app/shared/src/nonWebMain/kotlin/org/jetbrains/kotlinconf/storage/OkioAssetStorage.kt:28, app/shared/src/androidMain/kotlin/org/jetbrains/kotlinconf/di/AndroidBindings.kt:32, app/shared/src/iosMain/kotlin/org/jetbrains/kotlinconf/di/IosBindings.kt:35, app/shared/src/jvmMain/kotlin/org/jetbrains/kotlinconf/di/JvmBindings.kt:25 | filesystem | app/shared/src/nonWebMain/kotlin/org/jetbrains/kotlinconf/storage/OkioAssetStorage.kt::OkioAssetStorage.write | app/shared/src/nonWebMain/kotlin/org/jetbrains/kotlinconf/storage/OkioAssetStorage.kt::OkioAssetStorage.read | `{"writes": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:536", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:573"], "reads": ["app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:524", "app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:552"]}` |
| files/store.properties | desktop only: the properties file behind every settings key, in the folder files of the working folder | app/shared/src/jvmMain/kotlin/org/jetbrains/kotlinconf/storage/MultiplatformSettingsStorage.jvm.kt:11 | filesystem | app/shared/src/jvmMain/kotlin/org/jetbrains/kotlinconf/storage/MultiplatformSettingsStorage.jvm.kt::createSettings | app/shared/src/jvmMain/kotlin/org/jetbrains/kotlinconf/storage/MultiplatformSettingsStorage.jvm.kt::createSettings |  |
| browser localStorage/kc-admin-year | browser localStorage key of the admin panel: the year last loaded | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:131 | entità | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:40 | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:32 |  |

## 13. Configuration

| kind | declared_in | key | value | reads |
| --- | --- | --- | --- | --- |
| application.yaml key, read by Ktor's EngineMain; the Procfile overrides it with -port=$PORT | backend/src/main/resources/application.yaml:3, Procfile:1 | ktor.deployment.port | 8080 |  |
| application.yaml key, read by Ktor's EngineMain: the four module functions, in order | backend/src/main/resources/application.yaml:6 | ktor.application.modules |  |  |
| application.yaml key | backend/src/main/resources/application.yaml:14, backend/src/test/resources/test-application.yaml:13 | sessionize.url |  | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/utils/ConferenceConfig.kt:7 |
| application.yaml key | backend/src/main/resources/application.yaml:15 | sessionize.imagesUrl |  | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/utils/ConferenceConfig.kt:6 |
| application.yaml key, minutes | backend/src/main/resources/application.yaml:16 | sessionize.interval | 60 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/utils/ConferenceConfig.kt:8 |
| application.yaml key | backend/src/main/resources/application.yaml:19, backend/src/test/resources/test-application.yaml:18 | conference.currentYear | 2026 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/utils/ConferenceConfig.kt:12 |
| application.yaml key | backend/src/main/resources/application.yaml:20, backend/src/test/resources/test-application.yaml:19 | conference.supportedYears | 2025, 2026 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/utils/ConferenceConfig.kt:13 |
| application.yaml key from the environment variable CONFERENCE_BASE_URL, default http://localhost:8080: the prefix of the logo addresses the backend writes into the conference info | backend/src/main/resources/application.yaml:21 | conference.baseUrl |  | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/utils/ConferenceConfig.kt:16 |
| application.yaml key from the environment variable DB0_HOST, default blank: blank selects the H2 file | backend/src/main/resources/application.yaml:24 | database.host |  | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt:36 |
| application.yaml key from the environment variable DB0_USERNAME | backend/src/main/resources/application.yaml:25 | database.user |  | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt:44 |
| application.yaml key from the environment variable DB0_PASSWORD, a secret | backend/src/main/resources/application.yaml:26 | database.password |  | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt:45 |
| application.yaml key from the environment variable DB0_NAME | backend/src/main/resources/application.yaml:27 | database.database |  | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt:38 |
| application.yaml key | backend/src/main/resources/application.yaml:29 | database.poolSize | 5 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/repositories/KotlinConfRepository.kt:37 |
| application.yaml key: anything but production installs CallLogging | backend/src/main/resources/application.yaml:32, backend/src/test/resources/test-application.yaml:31 | service.environment | production | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/PluginsModule.kt:32 |
| application.yaml key from the environment variable ADMIN_SECRET, a secret with a default written in the file: the admin token | backend/src/main/resources/application.yaml:33, backend/src/test/resources/test-application.yaml:32 | service.secret |  | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/utils/ConferenceConfig.kt:10 |
| environment variable of the host (Heroku), read by the Procfile's command line | Procfile:1 | PORT |  | Procfile:1 |
| environment variable of the Heroku build, set by app.json | app.json:5 | GRADLE_TASK | -Dorg.gradle.project.INCLUDE_ANDROID=false :backend:build |  |
| Gradle property: its presence passes -Dio.ktor.development=true to :backend:run | gradle.properties:15 | development | true | backend/build.gradle.kts:14 |
| environment variable of the Xcode build: YES skips the Gradle call of the Compile Kotlin phase | app/iosApp/KotlinConf.xcodeproj/project.pbxproj:205 | OVERRIDE_KOTLIN_BUILD_IDE_SUPPORTED |  | app/iosApp/KotlinConf.xcodeproj/project.pbxproj:205 |
| literal constant, not an environment key: the backend the app calls | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/URLs.kt:6 | URLs.PRODUCTION_URL | https://kotlinconf-app-prod.labs.jb.gg | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/di/AppBindings.kt:63, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/navigation/NavHost.kt:189 |
| literal constant: the backend the app calls once the stored flags differ from the platform's | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/URLs.kt:5 | URLs.STAGING_URL | https://kotlin-conf-staging.labs.jb.gg | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/di/AppBindings.kt:62 |
| literal constants used only as labels: no code path selects them as the base address | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/URLs.kt:7, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/URLs.kt:8 | URLs.LOCAL_URL, URLs.ANDROID_LOCAL_URL | http://0.0.0.0:8080, http://10.0.2.2:8080 | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/AboutAppScreen.kt:167, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/screens/AboutAppScreen.kt:168 |
| literal constant: the Firebase topic | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/PushNotificationConstants.kt:4 | PushNotificationConstants.TOPIC_SCHEDULE_UPDATES | ScheduleUpdates | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/ConferenceService.kt:115 |
| literal constant shared by app and backend | core/src/commonMain/kotlin/org/jetbrains/kotlinconf/EventTimeZone.kt:5 | EVENT_TIME_ZONE | Europe/Berlin | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/VotingRoutes.kt:64, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/TimeProvider.kt:38 |
| the Flags each launcher passes to its graph: the defaults on Android, three changed on iOS, two on desktop, supportsNotifications from the browser on the web | app/androidApp/src/main/kotlin/org/jetbrains/kotlinconf/android/AndroidAppGraph.kt:18, app/shared/src/iosMain/kotlin/org/jetbrains/kotlinconf/main.ios.kt:26, app/desktopApp/src/main/kotlin/org/jetbrains/kotlinconf/main.kt:24, app/webApp/src/webMain/kotlin/org/jetbrains/kotlinconf/main.kt:24 | platformFlags |  | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/flags/FlagsManager.kt:18 |
| Firebase project files with keys, tracked and not opened for this reference | app/androidApp/build.gradle.kts:7, app/iosApp/iosApp/iOSApp.swift:43 | google-services.json, GoogleService-Info.plist |  |  |
| literal of the root build: the Node.js the Kotlin plugin downloads for the JS and Wasm targets | build.gradle.kts:24 | pinnedNodeVersion | 22.22.0 | build.gradle.kts:27, build.gradle.kts:30 |
| literal constants of the admin panel; the selectable years are a second literal list | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:131, app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:132 | PREF_YEAR, DEFAULT_YEAR | kc-admin-year, 2026 | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:32, app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:107 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | before | needs | evidence | note | in_daodan | from_docs | configured_in | also_in | port | port_in | surface | shell | launcher | targets |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | : |  |  | . | ./gradlew, jvmTest | ci | dichiarato | .github/workflows/build-all.yml:27 | ./gradlew jvmTest | Runs from the root the task jvmTest of every multiplatform module that has it. | gradle jvmTest | unit | `[{"root": ".", "argv": ["./gradlew", ":app:desktopApp:jar"], "declared_in": ".github/workflows/build-all.yml:25"}]` | `{"tools": [{"name": "JDK 21 (zulu)", "at": ".github/workflows/build-all.yml:20"}]}` | app/shared/src/commonTest/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImplMigrationTest.kt:18, app/shared/src/jvmTest/kotlin/org/jetbrains/kotlinconf/storage/OkioAssetStorageTest.kt:12 | A task called without a project path runs in every project that has it (:core, :app:ui-components, :app:shared): only :app:shared has test files, ten tests in two classes. | not measured |  |  |  |  |  |  |  |  |  |
| tests | :app:shared |  |  | . | ./gradlew, :app:shared:jvmTest | project | dichiarato | CLAUDE.md:25 | ./gradlew :app:shared:jvmTest | Runs on the JVM the tests of the shared interface: the migration of the local store and the file store. | gradle jvmTest | unit |  |  | app/shared/src/commonTest/kotlin/org/jetbrains/kotlinconf/storage/ApplicationStorageImplMigrationTest.kt:18, app/shared/src/jvmTest/kotlin/org/jetbrains/kotlinconf/storage/OkioAssetStorageTest.kt:12 | Only the documentation writes it; the CI runs the same tests with ./gradlew jvmTest from the root. | not measured | yes | app/shared/build.gradle.kts:96 |  |  |  |  |  |  |  |
| tests | :backend |  |  | . | ./gradlew, :backend:test | ci | dichiarato | .github/workflows/build-all.yml:101 | ./gradlew :backend:test | Runs the backend's tests on the JUnit Platform: the routes with ktor-server-test-host, the migrations on in-memory H2, the yearly data. | gradle test | integration | `[{"root": ".", "argv": ["./gradlew", ":backend:jar"], "declared_in": ".github/workflows/build-all.yml:99"}]` | `{"tools": [{"name": "JDK 21 (zulu)", "at": ".github/workflows/build-all.yml:94"}], "services": [{"name": "Sessionize", "at": "backend/src/test/resources/test-application.yaml:13"}], "files": [{"name": "backend/src/test/resources/test-application.yaml", "at": "backend/src/test/kotlin/ApiTest.kt:16"}]}` | backend/src/test/kotlin/ApiTest.kt:13, backend/src/test/kotlin/MigrationRunnerTest.kt:11 | The route tests start the application with test-application.yaml: the database is the H2 file in the working folder, and the conference of the current year is read from the real Sessionize, so the network is needed. The documentation (CLAUDE.md:22) writes the same command. | not measured |  | backend/build.gradle.kts:76 |  |  |  |  |  |  |  |
| starts | :backend |  |  | . | ./gradlew, :backend:run | project | dichiarato | README.md:31 | ./gradlew :backend:run | Starts the Ktor backend locally, with the H2 file database and the admin panel under /admin. |  |  |  | `{"services": [{"name": "Sessionize", "at": "backend/src/main/resources/application.yaml:14"}], "tools": [{"name": "JDK 21", "at": ".github/workflows/build-all.yml:97"}]}` |  | Without DB0_HOST it uses the file ./kotlinconfg; gradle.properties has development, so it starts with -Dio.ktor.development=true. The first request that uses it creates SessionizeService, which reads the conference from Sessionize: without the network GET /{year}/conference of the current year waits. The database is opened and migrated the same way, when a route first asks for the repository. The build includes the admin panel's JS bundle (:app:adminApp), which needs the Node.js the plugin downloads. | not measured | yes | backend/build.gradle.kts:12 | CLAUDE.md:19 | 8080 | backend/src/main/resources/application.yaml:3 |  |  |  |  |
| starts | :backend | Admin panel |  | . | ./gradlew, :backend:run | project | dichiarato | README.md:31 | ./gradlew :backend:run | Serves the admin panel at http://localhost:8080/admin: it is the same start as the backend. |  |  |  | `{"services": [{"name": "Sessionize", "at": "backend/src/main/resources/application.yaml:14"}]}` |  | The panel has no start of its own: it is packed into the backend's resources at build time and calls the origin of its page. | not measured | yes | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/AdminPanelRoutes.kt:11 | CLAUDE.md:19 | 8080 | backend/src/main/resources/application.yaml:3 | web |  |  |  |
| starts | :backend |  |  | . | java, -jar, backend/build/libs/backend.jar, -port=$PORT | project | dichiarato | Procfile:1 | java -jar backend/build/libs/backend.jar | Starts the backend's jar as Heroku's web process, on the port the platform gives. |  |  |  | `{"env": [{"name": "PORT", "at": "Procfile:1"}], "commands": [{"name": "-Dorg.gradle.project.INCLUDE_ANDROID=false :backend:build", "at": "app.json:7"}], "services": [{"name": "Sessionize", "at": "backend/src/main/resources/application.yaml:14"}]}` |  | The port is the variable PORT, not a number. No file of the repository shows that backend.jar carries its dependencies: the build file applies the Ktor plugin and configures Jib, and the runnable jar was not verified. | not measured |  |  |  |  | Procfile:1 |  | yes |  |  |
| starts | :app:desktopApp | App |  | . | ./gradlew, :app:desktopApp:hotRun, -DmainClass=org.jetbrains.kotlinconf.MainKt | project | dichiarato | README.md:29 | ./gradlew :app:desktopApp:hotRun | Starts the app in a desktop window with Compose's hot reload. |  |  |  | `{"tools": [{"name": "JDK 21", "at": "app/desktopApp/build.gradle.kts:16"}]}` |  | Only the documentation writes it. The app calls the production backend (AppBindings.kt:63), not a local one; it writes its store into the folder files of the working folder. | not measured | yes | app/desktopApp/build.gradle.kts:21 | CLAUDE.md:13 |  |  | desktop |  |  |  |
| starts | :app:webApp | App |  | . | ./gradlew, :app:webApp:wasmJsBrowserDevelopmentRun | project | dichiarato | README.md:30 | ./gradlew :app:webApp:wasmJsBrowserDevelopmentRun | Starts the web app in Wasm with webpack's development server. |  |  |  | `{"tools": [{"name": "Node.js 22.22.0, downloaded by the Kotlin plugin", "at": "build.gradle.kts:24"}]}` |  | Only the documentation writes it. The port is the development server's default: no file of the project names it. The app calls the production backend. | not measured | yes | app/webApp/build.gradle.kts:12 | CLAUDE.md:16 |  |  | web |  |  |  |
| starts | :app:androidApp | App |  | . |  | project | dichiarato | README.md:27 | app.androidApp | Starts the Android app from the IDE on an emulator or a phone. |  |  |  |  |  | The documentation names a run configuration of the IDE that is not in the repository (.idea/runConfigurations has no tracked file): no command words. | not measured | yes | app/androidApp/src/main/AndroidManifest.xml:20 | CLAUDE.md:34 |  |  | android |  | `{"tool": "IntelliJ IDEA or Android Studio", "type": "run configuration", "name": "app.androidApp"}` |  |
| starts | iosApp | App |  | app/iosApp |  | project | dichiarato | README.md:28 | KotlinConfAppScheme | Starts the iOS app from Xcode with the project's scheme, on a simulator or a device. |  |  |  | `{"tools": [{"name": "macOS with Xcode 26.2", "at": ".github/workflows/build-all.yml:69"}], "commands": [{"name": "./gradlew :app:shared:embedAndSignAppleFrameworkForXcode", "at": "app/iosApp/KotlinConf.xcodeproj/project.pbxproj:205"}]}` |  | The documentation names the scheme, not a command. | not measured | yes | app/iosApp/KotlinConf.xcodeproj/xcshareddata/xcschemes/KotlinConfAppScheme.xcscheme:31 | CLAUDE.md:34 |  |  | ios |  | `{"tool": "Xcode", "type": "scheme", "name": "KotlinConfAppScheme"}` |  |
| builds | :app:desktopApp |  |  | . | ./gradlew, :app:desktopApp:jar | ci | dichiarato | .github/workflows/build-all.yml:25 | ./gradlew :app:desktopApp:jar | Builds the jar of the desktop app. |  |  |  | `{"tools": [{"name": "JDK 21 (zulu)", "at": ".github/workflows/build-all.yml:20"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | :app:desktopApp |  |  | . | ./gradlew, :app:desktopApp:createReleaseDistributable, --stacktrace | ci | dichiarato | .github/workflows/build-all.yml:41 | ./gradlew :app:desktopApp:createReleaseDistributable --stacktrace | Builds the release distributable of the desktop app, shrunk with ProGuard. |  |  |  | `{"tools": [{"name": "JDK 21 (zulu)", "at": ".github/workflows/build-all.yml:36"}]}` |  |  | not measured |  | app/desktopApp/build.gradle.kts:23 |  |  |  |  |  |  |  |
| builds | :app:androidApp |  |  | . | ./gradlew, :app:androidApp:assembleDebug, --stacktrace | ci | dichiarato | .github/workflows/build-all.yml:55 | ./gradlew :app:androidApp:assembleDebug --stacktrace | Builds the debug APK of the Android app. |  |  |  | `{"tools": [{"name": "JDK 21 (zulu)", "at": ".github/workflows/build-all.yml:50"}, {"name": "Android SDK 37 (compileSdk, minor 2)", "at": "gradle/libs.versions.toml:4"}], "files": [{"name": "app/androidApp/google-services.json", "at": "app/androidApp/build.gradle.kts:7"}]}` |  | The file google-services.json the Google services plugin asks for is in the repository and was not opened. | not measured |  |  |  |  |  |  |  |  |  |
| builds | iosApp |  |  | . | cd, app/iosApp, &&, xcodebuild, -scheme, KotlinConfAppScheme, -configuration, Debug, -sdk, iphonesimulator, -arch, arm64, CODE_SIGNING_ALLOWED='NO' | ci | dichiarato | .github/workflows/build-all.yml:71 | xcodebuild -scheme KotlinConfAppScheme -configuration Debug | Builds the debug iOS app for the simulator, unsigned. |  |  | `[{"root": ".", "argv": ["sudo", "xcode-select", "-s", "/Applications/Xcode_26.2.app/Contents/Developer"], "declared_in": ".github/workflows/build-all.yml:69"}]` | `{"tools": [{"name": "macOS with Xcode 26.2", "at": ".github/workflows/build-all.yml:59"}, {"name": "JDK 21 (zulu)", "at": ".github/workflows/build-all.yml:64"}], "commands": [{"name": "./gradlew :app:shared:embedAndSignAppleFrameworkForXcode", "at": "app/iosApp/KotlinConf.xcodeproj/project.pbxproj:205"}]}` |  | The build phase Compile Kotlin of the Xcode project calls Gradle for the framework shared; Xcode resolves the Swift packages (firebase-ios-sdk) by itself. | not measured |  |  |  |  |  |  | yes |  |  |
| prepares | :app:shared |  | app/iosApp/KotlinConf.xcodeproj/project.pbxproj:205 | . | ./gradlew, :app:shared:embedAndSignAppleFrameworkForXcode | project | dichiarato | app/iosApp/KotlinConf.xcodeproj/project.pbxproj:205 | ./gradlew :app:shared:embedAndSignAppleFrameworkForXcode | Compiles the shared interface into the framework shared and puts it where Xcode links it. |  |  |  |  |  | It is a line of the script of the build phase Compile Kotlin, which first does cd "$SRCROOT/../..": it works only inside an Xcode build, which gives SRCROOT and the other settings. With OVERRIDE_KOTLIN_BUILD_IDE_SUPPORTED=YES the script exits without calling Gradle. | not measured |  | app/shared/build.gradle.kts:47 |  |  |  |  |  |  | iosApp |
| builds | :app:webApp |  |  | . | ./gradlew, :app:webApp:composeCompatibilityBrowserDistribution | ci | dichiarato | .github/workflows/build-all.yml:85 | ./gradlew :app:webApp:composeCompatibilityBrowserDistribution | Builds the web distribution of the app, Wasm with the JS fallback, in app/webApp/build/dist/composeWebCompatibility/productionExecutable. |  |  |  | `{"tools": [{"name": "JDK 21 (zulu)", "at": ".github/workflows/build-all.yml:80"}, {"name": "Node.js 22.22.0, downloaded by the Kotlin plugin", "at": "build.gradle.kts:24"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | :app:webApp |  |  | . | ./gradlew, app:webApp:composeCompatibilityBrowserDistribution | ci | dichiarato | .github/workflows/web-deploy.yml:24 | ./gradlew app:webApp:composeCompatibilityBrowserDistribution | Builds the same web distribution, in the workflow that publishes it to GitHub Pages. |  |  |  | `{"tools": [{"name": "JDK 21 (zulu)", "at": ".github/workflows/web-deploy.yml:15"}]}` |  | Other words for the same task: the project path without the leading colon. | not measured |  |  |  |  |  |  |  |  |  |
| builds | :backend |  |  | . | ./gradlew, :backend:jar | ci | dichiarato | .github/workflows/build-all.yml:99 | ./gradlew :backend:jar | Builds the backend's jar, with the admin panel's bundle inside. |  |  |  | `{"tools": [{"name": "JDK 21 (zulu)", "at": ".github/workflows/build-all.yml:94"}, {"name": "Node.js 22.22.0, downloaded by the Kotlin plugin", "at": "build.gradle.kts:24"}]}` |  | processResources takes the output of :app:adminApp:jsBrowserDistribution (backend/build.gradle.kts:94-97): the backend's build also builds the admin panel. | not measured |  |  |  |  |  |  |  |  |  |
| builds | :backend |  |  | . | -Dorg.gradle.project.INCLUDE_ANDROID=false, :backend:build | project | dichiarato | app.json:7 | -Dorg.gradle.project.INCLUDE_ANDROID=false :backend:build | The Gradle arguments Heroku builds the backend with. |  |  |  |  |  | It is the value of the variable GRADLE_TASK of app.json, not a whole command: whoever builds on Heroku passes it to Gradle. No build file reads the property INCLUDE_ANDROID. | not measured |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | before | rests_on | needs | in_daodan | whole_system | ports | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | :app:androidApp | App | . | adb, shell, am, start, -n, com.jetbrains.kotlinconf/org.jetbrains.kotlinconf.android.MainActivity | proposal | proposto | Installs the debug build on the device and opens the main activity. | The project declares no command that starts the Android app: installDebug is the Android plugin's task beside assembleDebug, which the CI uses, and the launcher activity with the application id gives the component to open. | android | `[{"root": ".", "argv": ["./gradlew", ":app:androidApp:installDebug"]}]` | app/androidApp/build.gradle.kts:40, app/androidApp/src/main/AndroidManifest.xml:20, .github/workflows/build-all.yml:55 | `{"tools": [{"name": "Android SDK 37 with an emulator or a connected device", "at": "gradle/libs.versions.toml:4"}]}` | not measured |  |  |  |
| starts |  |  | . | ./gradlew, :app:desktopApp:hotRun, -DmainClass=org.jetbrains.kotlinconf.MainKt | proposal | proposto | Starts the backend and then the desktop app. | No file starts everything together: the backend brings its H2 database and the admin panel with it, and the desktop app is the only interface of the app that starts with a documented command and without emulators. |  | `[{"root": ".", "argv": ["./gradlew", ":backend:run"], "declared_in": "README.md:31"}]` | README.md:31, README.md:29, backend/src/main/resources/application.yaml:3, app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/di/AppBindings.kt:63 |  | not measured | yes | `[{"service": "backend and admin panel", "port": 8080, "port_in": "backend/src/main/resources/application.yaml:3"}]` | The two parts start but do not talk to each other: the app chooses only between production and staging (AppBindings.kt:61-63) and has no way to point at localhost. Only the admin panel uses the local backend. |
| debug | :backend |  | . | ./gradlew, :backend:run, --debug-jvm | proposal | proposto | Starts the backend suspended, waiting for a JDWP debugger. | The project declares no debug configuration: the backend starts with the task run of Gradle's application plugin, a JavaExec, and for the JVM the documented convention is JDWP, which Gradle opens with --debug-jvm. |  |  | README.md:31, backend/build.gradle.kts:11, backend/build.gradle.kts:12 |  | not measured |  |  |  |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DB0_HOST | Host of the PostgreSQL server; when blank, the backend uses an H2 file database. | no | :backend | starts, tests | backend/src/main/resources/application.yaml:24, backend/src/test/resources/test-application.yaml:23 | no | PostgreSQL database instead of the H2 file | backend/src/main/resources/application.yaml:24, backend/src/test/resources/test-application.yaml:23 |  |
| DB0_USERNAME | User of the PostgreSQL database, used only when DB0_HOST is set. | no | :backend | starts, tests | backend/src/main/resources/application.yaml:25, backend/src/test/resources/test-application.yaml:24 | no | PostgreSQL database instead of the H2 file | backend/src/main/resources/application.yaml:25, backend/src/test/resources/test-application.yaml:24 |  |
| DB0_PASSWORD | Password of the PostgreSQL database, used only when DB0_HOST is set. | yes | :backend | starts, tests | backend/src/main/resources/application.yaml:26, backend/src/test/resources/test-application.yaml:25 | no | PostgreSQL database instead of the H2 file | backend/src/main/resources/application.yaml:26, backend/src/test/resources/test-application.yaml:25 |  |
| DB0_NAME | Name of the PostgreSQL database, used only when DB0_HOST is set. | no | :backend | starts, tests | backend/src/main/resources/application.yaml:27, backend/src/test/resources/test-application.yaml:26 | no | PostgreSQL database instead of the H2 file | backend/src/main/resources/application.yaml:27, backend/src/test/resources/test-application.yaml:26 |  |
| ADMIN_SECRET | The admin token the admin panel and the admin routes ask for; the configuration file writes a default value, and the tests' configuration writes another (test-application.yaml:32). | yes | :backend | starts, tests | backend/src/main/resources/application.yaml:33, backend/src/test/resources/test-application.yaml:32 | no |  | backend/src/main/resources/application.yaml:33, backend/src/test/resources/test-application.yaml:32 |  |
| CONFERENCE_BASE_URL | Public address of the backend, put in front of the logo paths in the conference info; without it, localhost:8080. | no | :backend | starts | backend/src/main/resources/application.yaml:21 | no | public addresses of the logos in the conference info | backend/src/main/resources/application.yaml:21 |  |
| PORT | Port the Procfile's web process listens on: the platform that runs it gives it. | no | :backend | starts | Procfile:1 | yes |  |  |  |
| GRADLE_TASK | Gradle arguments for the build of the backend on Heroku; app.json, Heroku's app manifest, writes its value. | no |  | builds | app.json:5 | no |  |  | `[{"where": "deployment", "at": "app.json:7", "how": "literal"}]` |
| OVERRIDE_KOTLIN_BUILD_IDE_SUPPORTED | With the value YES, the build phase Compile Kotlin of Xcode skips the call to Gradle. | no | iosApp | builds | app/iosApp/KotlinConf.xcodeproj/project.pbxproj:205 | no |  |  |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| :backend | Admin panel | token | Admin token | The admin token, typed into the panel and sent as Bearer: it is the value of service.secret, which the configuration takes from ADMIN_SECRET or from its default. | app/adminApp/src/jsMain/kotlin/org/jetbrains/kotlinconf/admin/Main.kt:94 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/utils.kt:15 | `{"from": "seed", "env": ["ADMIN_SECRET"], "at": "backend/src/main/resources/application.yaml:33"}` | Analysis of votes and feedback, Export of the votes to CSV, Forced schedule synchronisation, Simulation of the server time |
| :backend |  | token | private val adminToken | The admin token of the tests, equal to the default of the tests' configuration. | backend/src/test/kotlin/AdminVotesApiTest.kt:24 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/utils.kt:15 | `{"from": "fixture", "env": ["ADMIN_SECRET"], "at": "backend/src/test/resources/test-application.yaml:32"}` | tests of :backend |
| :backend | App | token | header(HttpHeaders.Authorization | The installation id, generated by the app and sent as Bearer: no credentials of a person, the backend recognises it once the user has accepted the privacy notice (POST /{year}/sign). | app/shared/src/commonMain/kotlin/org/jetbrains/kotlinconf/network/YearlyApi.kt:115 | backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/utils.kt:22 | `{"from": "registration", "env": [], "at": "backend/src/main/kotlin/org/jetbrains/kotlinconf/backend/routes/UserRoutes.kt:33"}` | Vote on a session, Comment on a session, Vote synchronisation at start, Consent check at start |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Who publishes the push notifications to the topic ScheduleUpdates. | The app subscribes to the topic (ConferenceService.kt:117) and handles the tap, but neither the backend nor anything else in the repository sends messages to Firebase: the sending happens outside the snapshot. |
| Where the production and staging backends really run (kotlinconf-app-prod.labs.jb.gg, kotlin-conf-staging.labs.jb.gg). | Procfile and app.json describe a deploy to Heroku and the build file configures Jib for an image, but no file ties those hosts to a platform: the node Heroku says only what the two files declare. |
| An app started locally does not talk to a backend started locally. | AppBindings.kt:61-63 chooses only between staging and production; URLs.LOCAL_URL and ANDROID_LOCAL_URL are used only as labels in AboutAppScreen.kt:167-168. No arrow ties the app to a local backend. |
| The routes POST /sessionizeSync, POST /time/{timestamp}, GET /{year}/sessionize/image/{imageId} and GET /healthz have no caller in the repository. | Neither the app nor the admin panel calls them: the speakers' photos come with the whole address Sessionize gives (photoUrl), the first two are called by hand with the admin token, the last by whoever hosts the backend. |
| The app's calls to the routes of documents, maps and logos have their path in data, not in code. | YearlyApi.downloadAsset receives the path (documents/..., maps/...) from ConferenceService.kt:512-521 and from the downloaded information; the logos are whole addresses the backend builds in ConferenceInfoService.kt:63-64 and Coil downloads. The arrows cite the line of the call; the tie to the route goes through the values. |
| The arrows between screens cite NavHost.kt, the navigation file, not the file of the screen they start from. | In this app a screen receives a function (onSpeaker, onPartnerDetail) and the destination is written only in the entry of NavHost.kt. |
| Links to the outside without a node: Google Play and the App Store (Rate the app), GitHub, kotlinconf.com, X, Slack, Bluesky, the Junie page, the device's maps app. | The app opens them with the system's address handler (NavHost.kt:324-326, 356-361, 385; MapHandler) and exchanges no data with them. |
| The Gradle module :app is not among the packages. | It is the intermediate project that include(":app:shared") creates: the folder app has no build file, so there is no manifest to cite. |
| Top-level folders and files without a node: gradle/wrapper and gradle/libs.versions.toml, gradlew and gradlew.bat, kotlin-js-store, .github, .devcontainer, .idea, docs, cleanup.sh. | Build tooling and the lockfiles of the npm packages of the JS and Wasm targets, configuration of CI and of the development environment, documentation: no flow of the product crosses them (the workflows are cited by the devops flows as evidence). |
| app/iosApp/KotlinMultiplatformLinkedPackage and its subpackage are inside the node iOS app without a node of their own. | They are Swift packages written by a tool (empty stubs that ask for firebase-ios-sdk), not parts a person names. |
| The files app/androidApp/google-services.json and app/iosApp/iosApp/GoogleService-Info.plist were not opened. | They carry Firebase keys: the tie to Firebase is cited from the googleServices plugin, FirebaseApp.configure() and AppInit.kt:60. |
| The data of each year (backend/src/main/resources/years) has no nodes of its own. | They are resources packed into the jar at build time and read from the classpath: they count as code of the groups of routes that serve them. |
| The conference the backend holds in memory is not a data node. | It lives in a MutableSharedFlow of SessionizeService (line 27), with no store on disk: the arrows that read it reach the node Sessionize synchronisation. |
| When the backend first reads Sessionize and when it migrates the database. | SessionizeService and KotlinConfRepository are Koin singletons declared with singleOf and reached with by inject() in the route functions; nothing creates them eagerly (startupModule resolves four other services). The source shows only that the loop and the migrations start when each is first resolved, which the dependency container decides at run time. |
| The screens do not repeat the devices in on. | The four devices are on the node App and on the four launcher modules; every screen runs on all of them. |
| Screen names are the titles the app shows; the nested map screen (NestedMapScreen) and the single license screen have no node of their own. | They show the same content as Map and Licenses for one room or one license; Finalist is named after the banner of the nominee screen, whose header title is Golden Kodee. |

### Of the graph

| what | class |
| --- | --- |
| Ktor routes are nested: route("/{year}") in RoutesModule.kt:31 mounts seven registration functions of other files, and inside VotingRoutes.kt route("vote") and route("feedback") mount bare get { } and post { }; no line holds a whole path, and the handler's line holds only its last piece or none | nested_route_prefix |
| every route handler is an anonymous lambda inside a Route extension function (timeRoutes, votingRoutes, ...): a route binds to the registering function and a line, not to a named handler | anonymous_handler |
| the comments above the registration functions and the project's CLAUDE.md name paths that are not registered (GET /conference-info without a year, /{year}/schedule, /admin/* as an API): the routes come only from the routing { } block | documented_route_not_registered |
| every call of the app goes through a private wrapper (apiUrl in ApplicationApi.kt:57 and YearlyApi.kt:113) that sets encodedPath = "$year/$path": the HTTP verb is on the caller's line, the path is an argument and the year a constructor value | wrapper_call |
| the paths of GET /{year}/documents/{name} and GET /{year}/maps/{filename} are values: a literal list in ConferenceService.kt:512-518, the document path of each documents screen, and svgPathLight/svgPathDark of the downloaded conference info; one call line (YearlyApi.kt:58) serves both routes | path_from_data |
| the addresses of GET /{year}/partner-logos/{filename} are whole URLs in the downloaded data: the backend prefixes conference.baseUrl and the year (ConferenceInfoService.kt:48-64) and Coil loads them from the screens; the join holds only through those values | path_from_data |
| the host of every call is chosen at run time: PRODUCTION_URL, or STAGING_URL when the stored flags differ from the platform's (AppBindings.kt:60-64); LOCAL_URL and ANDROID_LOCAL_URL are never selected, so an app started locally does not call a backend started locally | address_from_runtime_state |
| the admin panel calls the origin of its own page (window.location.origin): it joins the backend only because the backend serves it under /admin | address_from_runtime_state |
| the admin panel reaches the backend's jar through a Gradle configuration (adminDistribution consumed as adminPanel into processResources): the static mount /admin serves files that are in no source folder of :backend | build_time_assets |
| expect/actual and per-target source sets: getPlatformId, rememberMapHandler, getStoreUrl, the ObservableSettings behind every store, AssetStorage (OkioAssetStorage in nonWebMain, SettingsAssetStorage in webMain) and LocalNotificationService have one implementation per target; which one a call reaches depends on the target being built | platform_variant |
| who implements an interface is decided by dependency injection: Metro annotations in the app (@ContributesBinding, @Provides, @ContributesIntoMap for view models and Android components, a generated graph from createGraphFactory) and Koin singleOf in the backend; a call on an interface (YearlyStorage, AssetStorage, LocalNotificationService) has no static target | dependency_injection |
| pages are composable functions bound to typed routes in NavHost.kt (entry<Route> { Screen(...) }); a control is a lambda passed down as a parameter (onSession, onPartnerDetail), often through :app:ui-components, so an action's label, its place and its effect are in three files | ui_without_markup |
| screens get their data from StateFlow chains (settings key -> YearlyStorage flow -> ConferenceService StateFlow -> view model uiState -> collectAsStateWithLifecycle): a store read reaches a page through operators, not calls | reactive_chain |
| Swift calls Kotlin through the generated framework shared with mangled names: initApp() of main.ios.kt is Main_iosKt.doInitApp() in iOSApp.swift:44, handleNotificationResponse is IOSNotificationsKt.handleNotificationResponse | cross_language_call |
| generated code is not in the repository: the Compose resource accessors (Res.string.*, UiRes), the Metro graphs, the iOS framework; app/shared/src/commonMain/composeResources/files/aboutlibraries.json is a generated file that is tracked | generated_code |
| the yearly data (backend/src/main/resources/years: conference.json, conference-info.json, golden-kodee.json, documents, maps, partner logos) is read from the classpath with getResourceAsStream and a built path (/years/$year/...): data that works as code, not listed as a store | embedded_resources |
| nothing in the repository publishes to the Firebase topic ScheduleUpdates: the sender of the push notifications is outside the snapshot | unseen_part |
| four routes have no caller in the repository: POST /time/{timestamp}, POST /sessionizeSync, GET /{year}/sessionize/image/{imageId}, GET /healthz | route_without_caller |
| the calls the backend tests make to the routes through ktor-server-test-host (client.get("/2025/conference") and the like) are not listed among the callers | test_callers_not_listed |
| photoUrl of a speaker (Sessionize's profilePicture, passed on by the backend) and of a Golden Kodee nominee (golden-kodee.json) are whole addresses in data that Coil loads from the screens (SpeakersScreen.kt:160, SessionScreen.kt:156, SpeakerDetailScreen.kt:141, AboutConference.kt:183, GoldenKodeeScreen.kt:202, GoldenKodeeFinalistScreen.kt:122), and the session's videoUrl comes from Sessionize: the hosts those loads reach are data, not listed among the external calls | address_from_data |
| SessionizeService and KotlinConfRepository are Koin singletons (singleOf) reached with by inject() in the route functions, and nothing creates them eagerly: the Sessionize loop and the database migrations begin when each is first resolved, which the container decides at run time; the source does not show it to be at start | lazy_singleton |
| addresses opened with the system's handler (Google Play, App Store, GitHub, kotlinconf.com, X, Slack, Bluesky, Junie, the maps app) are not external calls of the program and are not listed | external_links |
| the database is PostgreSQL or an H2 file according to database.host at start; the migrations are SQL files discovered on the classpath by name (V<n>__<name>.sql) and run statement by statement, so the schema is in SQL and in the Exposed objects, which must agree by hand | schema_in_two_places |
| declared and not used: libs.ktor.server.swagger and libs.ktor.server.partial.content have no install in the backend sources; ktor-server-auth is used only for the call's principal; model/GitHubData.kt has no reader; the root build declares the plugin kotlinParcelize and no module applies it | declared_not_used |
| the module :app has no manifest and no sources; KotlinMultiplatformLinkedPackage and its subpackage are generated stubs with no entry point | module_without_code |
| app/androidApp/google-services.json and app/iosApp/iosApp/GoogleService-Info.plist hold Firebase keys and were not opened: the project id and the sender are not stated here | secret_file_not_read |
| where the backend runs: Procfile and app.json describe Heroku, the build file configures Jib, the app's constants name labs.jb.gg hosts; no file ties them together | deployment_not_in_repository |
| the versions of every toolchain and dependency are indirect: the build files name catalog accessors (libs.versions.*, libs.plugins.*) and gradle/libs.versions.toml holds the values; Kotlin's source sets and tasks exist only once the Gradle plugins evaluate the build | needs_build_evaluation |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| :core | The module :core has no tests. | No test file under core/; the documentation (CLAUDE.md:28) writes ./gradlew :core:jvmTest, which has nothing to run. | no_tests |
| :app:ui-components | The module :app:ui-components has no tests. | No test folder among its source sets. | no_tests |
| :app:androidApp | The module :app:androidApp has no tests. | The build file declares junit and an instrumentation runner (build.gradle.kts:28, 46), but there are no files under src/test or src/androidTest. | no_tests |
| :app:desktopApp | The module :app:desktopApp has no tests. | It holds only main.kt and its resources. | no_tests |
| :app:webApp | The module :app:webApp has no tests. | It holds only main.kt and the resources of the page. | no_tests |
| :app:adminApp | The module :app:adminApp has no tests. | No test source set; the routes it uses are tested by the backend's tests (AdminVotesApiTest). | no_tests |
| iosApp | The Xcode project has no tests. | The scheme has a TestAction with no test target and there are no Swift test files. | no_tests |
| :app:shared | The interface App has no tests that drive it, on any device. | The client's only tests are two classes of store tests; no Compose, Espresso, XCUITest or browser test. | no_ui_tests |
| :app:adminApp | The Admin panel has no interface tests. | No browser test in the repository. | no_ui_tests |
| :app:adminApp | The admin panel has no start of its own. | index.html loads /admin/admin.js and the client calls the origin of the page: it works only served by the backend under /admin. A development server of the module would give neither that path nor the routes. | not_started |
| :app:desktopApp | No debug configuration for the desktop app. | The project declares none; the documented task hotRun belongs to the Compose plugin and it was not verified that it takes --debug-jvm as a Gradle JavaExec does, so no proposal. | no_debug |
| :app:androidApp | No debug configuration for the Android app. | Debugging goes through the IDE; no tracked file configures it. | no_debug |
| :app:webApp | No debug configuration for the web app. | The project declares none and the runtime is the browser: no convention of attaching from a command line. | no_debug |
| iosApp | No debug configuration for the iOS app beyond the scheme. | The scheme's LaunchAction starts in Debug inside Xcode; no command. | no_debug |
| :app:webApp | The port of the web app's development server. | wasmJsBrowserDevelopmentRun uses the default of webpack's development server: the module's build.gradle.kts configures only the name of the output file. | port_not_declared |
| : | ./gradlew prepareRelease (release: raises the version on every platform and writes the library definitions again) and cleanup.sh (cleanup: deletes .idea, .gradle and the build folders and calls ./gradlew clean). | Declared in gradle/releases.gradle.kts:24 (documented in CLAUDE.md:31) and in cleanup.sh:3: neither is one of the five kinds. The last lines of cleanup.sh name iosApp folders that no longer exist at that path. | other_kind |
| :app:webApp | The publication of the web app to GitHub Pages: chmod of the produced folder, upload-pages-artifact and deploy-pages. | They are release steps of the workflow web-deploy.yml (lines 26-56), not one of the five kinds. | other_kind |
| :backend | A default value of the admin token is written in the configuration, after the variable ADMIN_SECRET. | backend/src/main/resources/application.yaml:33 and backend/src/test/resources/test-application.yaml:32 write a default for service.secret; a route comment (ImageProxyRoutes.kt:11) also writes a sample Bearer value. The values are not copied here. | secret_in_source |
| :app:androidApp | The declared start of Android and of iOS is a configuration of the IDE, not a command. | README.md:27-28 names app.androidApp and KotlinConfAppScheme; for Android there is a proposal, for iOS none: starting on a simulator asks for macOS, Xcode and steps (simctl) no file of the project fixes. | not_established |
| :app:shared | The app started locally does not use the backend started locally. | The address is production, or staging once the saved flags change (AppBindings.kt:61-63): no variable or flag points at localhost, so the whole-system start does not exercise the app against the local backend. | not_established |
| :backend | The backend's route tests call the real Sessionize; whether they pass without the network was not established. | test-application.yaml:13 gives a real address and ApiTest.kt:30 asks for the conference of the current year, which comes from there. | not_established |
| :app:androidApp | google-services.json and GoogleService-Info.plist were not opened. | They carry Firebase keys: the Android and iOS builds ask for them and they are tracked, but their names and values are not listed among the variables. | not_established |
| :app:desktopApp | Which plugin gives the task hotRun, and whether the Procfile's backend.jar is runnable by itself. | The build files apply only the Compose and Ktor plugins by catalog alias; resolving their tasks needs the build to be evaluated, which only a run in the container can do. | not_established |
