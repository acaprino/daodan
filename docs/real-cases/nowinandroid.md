# Now in Android (`nowinandroid`)

Written by `python tests/references/case_pages.py` from the references in `examples/nowinandroid/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/android/nowinandroid |
| commit | 2982e63cb691ad49cd009aab43dc206fee6699c2 |
| licence | Apache-2.0 |
| why | Now in Android is Google's fully modularised Jetpack Compose news reader for Android (Gradle multi-project with an included convention-plugin build, demo/prod flavors, Room, Proto DataStore, WorkManager sync and Firebase), and the case proves that Daodan maps an offline-first mobile app whose backend is outside the repository, whose dependencies are computed by convention plugins and whose only runnable targets are APKs on a device. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 47 |
| flows | 23 |
| flow steps | 121 |
| modules | 38 |
| entry points | 33 |
| routes joined to callers | 0 |
| external calls | 9 |
| stores | 8 |
| declared commands | 30 |
| proposed commands | 5 |
| environment variables | 8 |
| of which secret | 2 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | where | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Now in Android | altro |  |  |  | Android news reader for Android developers, written in Kotlin with Jetpack Compose: a phone app with offline-first content sync, a UI component catalog app, benchmarks, custom lint checks, Gradle convention plugins and CI pipelines. | app, app-nia-catalog, benchmarks, core, feature, sync, lint, ui-test-hilt-manifest, build-logic, build.gradle.kts, settings.gradle.kts, gradle, gradle.properties, compose_compiler_config.conf, spotless, .github, kokoro, build_android_release.sh, tools, .run | `[{"at": "settings.gradle.kts:45", "has": "rootProject.name = \"nowinandroid\""}, {"at": "app/src/main/res/values/strings.xml:18", "has": "Now in Android"}]` |  |  |  |  |  |  |
| Android app | applicazione |  | Now in Android | Android phone | The Now in Android phone app (module :app with the feature and core modules it assembles), in a demo flavor that reads bundled JSON and a prod flavor that calls the backend and Firebase. | app, feature, sync/work, core/analytics, core/common, core/data, core/datastore, core/datastore-proto, core/domain, core/model, core/navigation, core/network, core/notifications | `[{"at": "app/build.gradle.kts:33", "has": "applicationId = \"com.google.samples.apps.nowinandroid\""}, {"at": "app/src/main/AndroidManifest.xml:44", "has": ".MainActivity"}]` |  |  |  |  |  |  |
| App shell and navigation | funzionalità |  | Android app | Android phone | Application class, main activity, top-level navigation (For you, Saved, Interests), top app bar with search and settings, theming from the user preferences and deep-link handling. | app/src/main, core/navigation | `[{"at": "app/src/main/kotlin/com/google/samples/apps/nowinandroid/NiaApplication.kt:34", "has": "class NiaApplication"}, {"at": "app/src/main/kotlin/com/google/samples/apps/nowinandroid/ui/NiaApp.kt:261", "has": "forYouEntry(navigator)"}]` |  |  |  |  |  |  |
| For you | schermata |  | Android app | Android phone | Home screen: onboarding topic selection, then the feed of news of the followed topics, with bookmarking and deep-linked news. | feature/foryou/api, feature/foryou/impl/src/main | `[{"at": "feature/foryou/api/src/main/res/values/strings.xml:18", "has": "For you"}, {"at": "feature/foryou/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/foryou/impl/ForYouViewModel.kt:91", "has": "observeAllForFollowedTopics"}]` |  |  |  |  |  |  |
| Saved | schermata |  | Android app | Android phone | List of the bookmarked news, with removal and undo. | feature/bookmarks/api, feature/bookmarks/impl/src/main | `[{"at": "feature/bookmarks/api/src/main/res/values/strings.xml:18", "has": "Saved"}, {"at": "feature/bookmarks/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/bookmarks/impl/BookmarksViewModel.kt:48", "has": "observeAllBookmarked"}]` |  |  |  |  |  |  |
| Interests | schermata |  | Android app | Android phone | List of all topics with follow buttons, shown list-detail beside the selected topic. | feature/interests/api, feature/interests/impl/src/main | `[{"at": "feature/interests/api/src/main/res/values/strings.xml:18", "has": "Interests"}, {"at": "feature/interests/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/interests/impl/InterestsScreen.kt:48", "has": "followTopic = viewModel::followTopic"}]` |  |  |  |  |  |  |
| Topic page | schermata |  | Android app | Android phone | Detail of one topic: description, follow toggle and its news. | feature/topic/api, feature/topic/impl/src/main | `[{"at": "feature/topic/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/topic/impl/TopicScreen.kt:92", "has": "onFollowClick = viewModel::followTopicToggle"}]` |  |  |  |  |  |  |
| Search | schermata |  | Android app | Android phone | Full-text search over news and topics, with recent queries. | feature/search/api, feature/search/impl/src/main | `[{"at": "feature/search/api/src/main/res/values/strings.xml:18", "has": "Search"}, {"at": "feature/search/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/search/impl/SearchViewModel.kt:104", "has": "fun onSearchTriggered"}]` |  |  |  |  |  |  |
| Settings | schermata |  | Android app | Android phone | Settings dialog: theme brand, dynamic color, dark mode, and links to licences and policies. | feature/settings/impl/src/main | `[{"at": "feature/settings/impl/src/main/res/values/strings.xml:20", "has": "Settings"}, {"at": "feature/settings/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/settings/impl/SettingsDialog.kt:82", "has": "viewModel::updateThemeBrand"}]` |  |  |  |  |  |  |
| Data repositories | funzionalità |  | Android app |  | Offline-first repositories and use cases: they read news, topics and searches from the local database, user data from the preferences file, and sync both from the network data source. | core/data/src/main, core/domain/src/main, core/model, core/common/src/main | `[{"at": "core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstNewsRepository.kt:48", "has": "class OfflineFirstNewsRepository"}, {"at": "core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:34", "has": "niaPreferencesDataSource.userData"}]` |  |  |  |  |  |  |
| Network data source | funzionalità |  | Android app |  | Source of topics, news and change lists: Retrofit calls to BACKEND_URL in the prod flavor, the bundled news.json and topics.json assets in the demo flavor; also builds the Coil image loader. | core/network/src/main, core/network/src/demo, core/network/src/prod | `[{"at": "core/network/src/prod/kotlin/com/google/samples/apps/nowinandroid/core/network/di/FlavoredNetworkModule.kt:31", "has": "RetrofitNiaNetwork"}, {"at": "core/network/src/demo/kotlin/com/google/samples/apps/nowinandroid/core/network/di/FlavoredNetworkModule.kt:31", "has": "DemoNiaNetworkDataSource"}]` |  |  |  |  |  |  |
| Sync worker | coda |  | Android app |  | WorkManager unique work SyncWorkName that syncs topics and news, refills the search index and, in prod, listens to Firebase Cloud Messaging sync messages. | sync/work/src/main, sync/work/src/demo, sync/work/src/prod | `[{"at": "sync/work/src/main/kotlin/com/google/samples/apps/nowinandroid/sync/workers/SyncWorker.kt:51", "has": "class SyncWorker"}, {"at": "sync/work/src/main/kotlin/com/google/samples/apps/nowinandroid/sync/initializers/SyncInitializer.kt:40", "has": "SyncWorkName"}]` |  |  |  |  |  |  |
| News notifications | funzionalità |  | Android app |  | System-tray notifications for newly synced news of followed topics (prod flavor; the demo flavor binds a no-op notifier), each linking back into the app. | core/notifications | `[{"at": "core/notifications/src/prod/kotlin/com/google/samples/apps/nowinandroid/core/notifications/NotificationsModule.kt:29", "has": "SystemTrayNotifier"}, {"at": "core/notifications/src/main/kotlin/com/google/samples/apps/nowinandroid/core/notifications/SystemTrayNotifier.kt:98", "has": "notificationManager.notify("}]` |  |  |  |  |  |  |
| Analytics | funzionalità |  | Android app |  | Analytics events of the app: Firebase Analytics in the prod flavor, a stub that logs in the demo flavor. | core/analytics | `[{"at": "core/analytics/src/prod/kotlin/com/google/samples/apps/nowinandroid/core/analytics/AnalyticsModule.kt:33", "has": "FirebaseAnalyticsHelper"}, {"at": "core/analytics/src/demo/kotlin/com/google/samples/apps/nowinandroid/core/analytics/AnalyticsModule.kt:28", "has": "StubAnalyticsHelper"}]` |  |  |  |  |  |  |
| User preferences file | filesystem |  | Android app | Android phone | Proto DataStore file user_preferences.pb in the app's private storage. | core/datastore/src/main, core/datastore-proto | `[{"at": "core/datastore/src/main/kotlin/com/google/samples/apps/nowinandroid/core/datastore/di/DataStoreModule.kt:57", "has": "user_preferences.pb"}]` |  |  |  |  |  |  |
| User preferences | entità |  | User preferences file | User preferences file | Followed topics, bookmarked and viewed news, theme brand, dark mode, dynamic color, onboarding state and the change-list versions of the last sync. | core/datastore-proto/src/main/proto/com/google/samples/apps/nowinandroid/data/user_preferences.proto, core/datastore/src/main/kotlin/com/google/samples/apps/nowinandroid/core/datastore/NiaPreferencesDataSource.kt, store:user_preferences.pb/UserPreferences | `[{"at": "core/datastore/src/main/kotlin/com/google/samples/apps/nowinandroid/core/datastore/NiaPreferencesDataSource.kt:37", "has": "followedTopics = it.followedTopicIdsMap.keys"}]` |  |  |  |  |  |  |
| Local database | database |  | Now in Android | Android phone | Room (SQLite) database nia-database, schema version 14, with FTS tables for search. | core/database | `[{"at": "core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/di/DatabaseModule.kt:39", "has": "nia-database"}, {"at": "core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/NiaDatabase.kt:45", "has": "version = 14"}]` |  |  |  |  |  |  |
| News resource | entità |  | Local database | Local database | A news item (article, video, post) with its URL, header image and topics. | core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/model/NewsResourceEntity.kt, core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/model/NewsResourceTopicCrossRef.kt, core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/dao/NewsResourceDao.kt, store:nia-database/news_resources, store:nia-database/news_resources_topics | `[{"at": "core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/model/NewsResourceEntity.kt:29", "has": "tableName = \"news_resources\""}]` |  |  |  |  |  |  |
| Topic | entità |  | Local database | Local database | A topic a reader can follow. | core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/model/TopicEntity.kt, core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/dao/TopicDao.kt, store:nia-database/topics | `[{"at": "core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/model/TopicEntity.kt:29", "has": "tableName = \"topics\""}]` |  |  |  |  |  |  |
| Recent search query | entità |  | Local database | Local database | A search query the reader ran, with its date. | core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/model/RecentSearchQueryEntity.kt, core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/dao/RecentSearchQueryDao.kt, store:nia-database/recentSearchQueries | `[{"at": "core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/model/RecentSearchQueryEntity.kt:28", "has": "recentSearchQueries"}]` |  |  |  |  |  |  |
| Search index | entità |  | Local database | Local database | FTS4 copies of the news and topic texts that search matches against. | core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/model/NewsResourceFtsEntity.kt, core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/model/TopicFtsEntity.kt, core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/dao/NewsResourceFtsDao.kt, core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/dao/TopicFtsDao.kt, store:nia-database/newsResourcesFts, store:nia-database/topicsFts | `[{"at": "core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/model/NewsResourceFtsEntity.kt:26", "has": "newsResourcesFts"}]` |  |  |  |  |  |  |
| Design system | funzionalità |  | Now in Android |  | Theme, icons and Nia components, and the shared news feed and cards (which open articles in a Chrome Custom Tab), used by the app and the catalog. | core/designsystem/src/main, core/ui/src/main | `[{"at": "core/ui/src/main/kotlin/com/google/samples/apps/nowinandroid/core/ui/NewsFeed.kt:95", "has": "fun launchCustomChromeTab"}]` |  |  |  |  |  |  |
| UI catalog app | applicazione |  | Now in Android | Android phone | Standalone app NiA Catalog that lists the design-system components. | app-nia-catalog | `[{"at": "app-nia-catalog/build.gradle.kts:41", "has": "com.google.samples.apps.niacatalog"}, {"at": "app-nia-catalog/src/main/res/values/strings.xml:18", "has": "NiA Catalog"}]` |  |  |  |  |  |  |
| Component catalog | schermata |  | UI catalog app | Android phone | The single scrolling screen of buttons, chips, toggles, tabs and navigation components. | app-nia-catalog/src/main/kotlin/com/google/samples/apps/niacatalog/ui/Catalog.kt | `[{"at": "app-nia-catalog/src/main/kotlin/com/google/samples/apps/niacatalog/NiaCatalogActivity.kt:31", "has": "setContent { NiaCatalog() }"}]` |  |  |  |  |  |  |
| Benchmarks | altro |  | Now in Android |  | Macrobenchmark test module targeting :app: startup, scrolling and recomposition benchmarks and the baseline profile generators, run on the Gradle managed device pixel6Api33. | benchmarks | `[{"at": "benchmarks/build.gradle.kts:56", "has": "targetProjectPath = \":app\""}]` |  |  |  |  |  |  |
| Test doubles and test utilities | altro |  | Now in Android |  | Hilt test runner, fake and test repositories, in-memory DataStore, never-syncing sync manager and Roborazzi screenshot helpers used by the tests. | core/testing, core/data-test, core/datastore-test, core/screenshot-testing, sync/sync-test, ui-test-hilt-manifest | `[{"at": "app/build.gradle.kts:38", "has": "NiaTestRunner"}]` |  |  |  |  |  |  |
| Custom lint checks | altro |  | Now in Android |  | Android Lint rules of the project (design-system usage, test method names), published through :core:designsystem. | lint | `[{"at": "core/designsystem/build.gradle.kts:29", "has": "lintPublish(projects.lint)"}]` |  |  |  |  |  |  |
| Build logic | altro |  | Now in Android |  | Gradle settings, version catalog and the included build of nowinandroid.* convention plugins (flavors, Compose, Hilt, Room, Firebase, Jacoco, lint, Spotless, managed devices). | build-logic, build.gradle.kts, settings.gradle.kts, gradle, gradle.properties, compose_compiler_config.conf, spotless | `[{"at": "settings.gradle.kts:18", "has": "includeBuild(\"build-logic\")"}]` |  |  |  |  |  |  |
| CI pipelines | altro |  | Now in Android |  | GitHub Actions workflows (build, nightly baseline profiles, release), Kokoro build scripts, the prod release script and the git hooks. | .github/workflows, .github/ci-gradle.properties, kokoro, build_android_release.sh, tools | `[{"at": ".github/workflows/Build.yaml:1", "has": "name: Build"}, {"at": "kokoro/build.sh:47", "has": "./gradlew"}]` |  |  |  |  |  |  |
| Reader | attore | external |  |  | A person who reads Android developer news in the app. |  | `[{"at": "app/src/main/AndroidManifest.xml:48", "has": "android.intent.action.MAIN"}]` | app/src/main/AndroidManifest.xml:48 |  |  |  |  |  |
| Developer | attore | external |  |  | A contributor or release engineer who runs Gradle tasks, the catalog app and the release script. |  | `[{"at": "build_android_release.sh:40", "has": ":app:assembleProdRelease"}]` | build_android_release.sh:40, app-nia-catalog/src/main/AndroidManifest.xml |  |  |  |  |  |
| Android phone | dispositivo | external |  |  | An Android device (minSdk 24, targetSdk 36) that runs the app and the catalog and shows their notifications. |  | `[{"at": "build-logic/convention/src/main/kotlin/AndroidApplicationConventionPlugin.kt:38", "has": "targetSdk = 36"}]` | build-logic/convention/src/main/kotlin/AndroidApplicationConventionPlugin.kt:38, build-logic/convention/src/main/kotlin/com/google/samples/apps/nowinandroid/KotlinAndroid.kt:41 |  |  |  |  |  |
| Android emulator | dispositivo | external |  |  | x86_64 emulators of CI and the Gradle managed devices on which instrumented tests and benchmarks run. |  | `[{"at": ".github/workflows/Build.yaml:240", "has": "reactivecircus/android-emulator-runner"}, {"at": "benchmarks/build.gradle.kts:49", "has": "pixel6Api33"}]` | .github/workflows/Build.yaml:240, benchmarks/build.gradle.kts:49 |  |  |  |  |  |
| Now in Android backend | servizio o API | unseen |  |  | Content backend of the prod flavor: topics, news resources and their change lists. |  | `[{"at": "core/network/src/main/kotlin/com/google/samples/apps/nowinandroid/core/network/retrofit/RetrofitNiaNetwork.kt:61", "has": "BuildConfig.BACKEND_URL"}, {"at": "README.md:39", "has": "not currently publicly available"}]` |  | a server at the BACKEND_URL of an untracked local.properties (core/network/build.gradle.kts:56); README.md:39 says it is not publicly available |  |  |  |  |
| Content websites | servizio o API | external |  |  | The web pages and images of the news, on hosts named only by the content data. |  | `[{"at": "core/ui/src/main/kotlin/com/google/samples/apps/nowinandroid/core/ui/NewsFeed.kt:102", "has": "customTabsIntent.launchUrl(context, uri)"}]` | core/ui/src/main/kotlin/com/google/samples/apps/nowinandroid/core/ui/NewsFeed.kt:102, core/network/src/main/kotlin/com/google/samples/apps/nowinandroid/core/network/di/NetworkModule.kt:82 |  | piattaforma di integrazione | the articles, videos and images that news resources point to | URL opened in a Chrome Custom Tab; header images fetched by the Coil image loader |  |
| Firebase Analytics | servizio o API | external |  |  | Receives the app's analytics events in the prod flavor. |  | `[{"at": "core/analytics/src/prod/kotlin/com/google/samples/apps/nowinandroid/core/analytics/FirebaseAnalyticsHelper.kt:31", "has": "firebaseAnalytics.logEvent(event.type)"}]` | core/analytics/src/prod/kotlin/com/google/samples/apps/nowinandroid/core/analytics/FirebaseAnalyticsHelper.kt:31, core/analytics/build.gradle.kts:30 |  | provider | usage analytics of the prod flavor | Firebase SDK events | firebase.analytics |
| Firebase Cloud Messaging | servizio o API | external |  |  | Delivers the sync messages of the topic /topics/sync to the prod app. |  | `[{"at": "sync/work/src/prod/kotlin/com/google/samples/apps/nowinandroid/sync/services/SyncNotificationsService.kt:25", "has": "/topics/sync"}]` | sync/work/src/prod/kotlin/com/google/samples/apps/nowinandroid/sync/status/FirebaseSyncSubscriber.kt:32, sync/work/src/prod/AndroidManifest.xml:24, sync/work/build.gradle.kts:39 |  | provider | push trigger for content sync | topic subscription from the SDK and a FirebaseMessagingService | firebase.messaging |
| Firebase Crashlytics | servizio o API | external |  |  | Collects crashes of the app. |  | `[{"at": "build-logic/convention/src/main/kotlin/AndroidApplicationFirebaseConventionPlugin.kt:32", "has": "com.google.firebase.crashlytics"}]` | build-logic/convention/src/main/kotlin/AndroidApplicationFirebaseConventionPlugin.kt:32, build-logic/convention/src/main/kotlin/AndroidApplicationFirebaseConventionPlugin.kt:48 |  | provider | crash reporting | Gradle plugin and SDK added by the Firebase convention plugin; mapping upload disabled | firebase |
| Firebase Performance Monitoring | servizio o API | external |  |  | Collects performance traces of the app. |  | `[{"at": "build-logic/convention/src/main/kotlin/AndroidApplicationFirebaseConventionPlugin.kt:31", "has": "com.google.firebase.firebase-perf"}]` | build-logic/convention/src/main/kotlin/AndroidApplicationFirebaseConventionPlugin.kt:31, build-logic/convention/src/main/kotlin/AndroidApplicationFirebaseConventionPlugin.kt:38 |  | provider | performance monitoring | Gradle plugin and SDK added by the Firebase convention plugin | firebase |
| Firebase Test Lab | servizio o API | external |  |  | Runs the instrumented test APKs on real and virtual devices for Kokoro builds. |  | `[{"at": "kokoro/build.sh:66", "has": "gcloud firebase test android run"}]` | kokoro/build.sh:66 |  | provider | device farm for instrumented tests | gcloud firebase test android run from the Kokoro script | firebase |
| Github Actions | servizio o API | external |  |  | Runs the build, test, baseline-profile and release workflows. |  | `[{"at": ".github/workflows/Build.yaml:17", "has": "runs-on: ubuntu-latest"}]` | .github/workflows/Build.yaml:3, .github/workflows/NightlyBaselineProfiles.yaml:5, .github/workflows/Release.yml:5 |  | provider | CI runner | workflow files triggered by pushes, pull requests, tags, a schedule and manual dispatch | github.actions |
| GitHub | servizio o API | external |  |  | Hosts android/nowinandroid, receives CI auto-commits on pull requests and the draft releases with the demo APK. |  | `[{"at": ".github/workflows/Release.yml:11", "has": "android/nowinandroid"}]` | .github/workflows/Build.yaml:73, .github/workflows/Release.yml:65 |  | provider | repository host, pull requests and releases | git pushes from CI actions and the create-release and upload-release-asset actions | github |
| GitHub CodeQL code scanning | servizio o API | external |  |  | Receives the lint reports of :app, :app-nia-catalog and :lint as SARIF. |  | `[{"at": ".github/workflows/Build.yaml:171", "has": "upload-sarif"}]` | .github/workflows/Build.yaml:171 |  | provider | code scanning results | SARIF upload with github/codeql-action/upload-sarif | github.codeql |
| Develocity build scans | servizio o API | external |  |  | Receives a Gradle build scan of every CI build. |  | `[{"at": ".github/workflows/Build.yaml:44", "has": "gradle.com/terms-of-service"}]` | .github/workflows/Build.yaml:43 |  | provider | Gradle build scans | build-scan-publish of gradle/actions/setup-gradle | develocity |
| Kokoro | servizio o API | external |  |  | Runs kokoro/build.sh and kokoro/nightly.sh. |  | `[{"at": "kokoro/presubmit.cfg:2", "has": "nowinandroid/kokoro/build.sh"}]` | kokoro/presubmit.cfg:2, kokoro/continuous.cfg:2, kokoro/nightly.cfg:2 |  | provider | Google-internal CI for presubmit, continuous and nightly builds | build_file entries of kokoro/*.cfg |  |
| Renovate | servizio o API | external |  |  | Opens pull requests that bump the versions of the catalog. |  | `[{"at": ".github/renovate.json:4", "has": "renovate-config"}]` | .github/renovate.json:4 |  | provider | dependency update pull requests | Renovate app configured by .github/renovate.json, extending a shared configuration | renovate |
| Release prebuilts | filesystem | unseen |  |  | Private google-services.json and local.properties copied in by the prod release script. |  | `[{"at": "build_android_release.sh:31", "has": "nowinandroid-prebuilts/google-services.json"}, {"at": "build_android_release.sh:34", "has": "nowinandroid-prebuilts/local.properties"}]` |  | ../nowinandroid-prebuilts beside the checkout (build_android_release.sh:31) |  |  |  |  |

## 4. Flows

### For you news feed

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, App shell and navigation, For you, Data repositories, News resource, User preferences |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | opens the app or taps For you |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | For you | feed of the news of the followed topics |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | App shell and navigation | tap on the For you tab | attiva | app/src/main/kotlin/com/google/samples/apps/nowinandroid/ui/NiaApp.kt:170 | navigator.navigate(navKey) |
| 2 | App shell and navigation | For you | For you navigation entry | chiama | app/src/main/kotlin/com/google/samples/apps/nowinandroid/ui/NiaApp.kt:261 | forYouEntry(navigator) |
| 3 | For you | Data repositories | request for the news of followed topics | chiama | feature/foryou/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/foryou/impl/ForYouViewModel.kt:91 | observeAllForFollowedTopics() |
| 4 | User preferences | Data repositories | followed topics, bookmarks and viewed news | legge | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:34 | niaPreferencesDataSource.userData |
| 5 | News resource | Data repositories | news resources with their topics | legge | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstNewsRepository.kt:58 | newsResourceDao.getNewsResources( |
| 6 | Data repositories | For you | user news resources of the followed topics | legge | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/CompositeUserNewsResourceRepository.kt:52 | observeAllForFollowedTopics |

### Onboarding completion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, For you, Data repositories, User preferences, Analytics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | confirms the onboarding |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User preferences | onboarding no longer shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | For you | Done button after choosing topics | attiva | feature/foryou/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/foryou/impl/ForYouScreen.kt:129 | saveFollowedTopics = viewModel::dismissOnboarding |
| 2 | For you | Data repositories | onboarding hidden | chiama | feature/foryou/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/foryou/impl/ForYouViewModel.kt:149 | setShouldHideOnboarding(true) |
| 3 | Data repositories | User preferences | shouldHideOnboarding flag | scrive | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:72 | setShouldHideOnboarding(shouldHideOnboarding) |
| 4 | Data repositories | Analytics | onboarding state changed event | chiama | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:73 | logOnboardingStateChanged |

### Topic follow

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, For you, Interests, Topic page, Search, Data repositories, User preferences, Analytics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | follows or unfollows a topic from For you, Interests, Topic or Search |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User preferences | followed topics updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | For you | topic chip toggled during onboarding | attiva | feature/foryou/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/foryou/impl/ForYouScreen.kt:127 | viewModel::updateTopicSelection |
| 2 | Reader | Interests | follow button of a topic | attiva | feature/interests/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/interests/impl/InterestsScreen.kt:48 | viewModel::followTopic |
| 3 | Reader | Topic page | follow toggle of the topic | attiva | feature/topic/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/topic/impl/TopicScreen.kt:92 | viewModel::followTopicToggle |
| 4 | Reader | Search | follow button of a topic in the results | attiva | feature/search/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/search/impl/SearchScreen.kt:119 | searchViewModel::followTopic |
| 5 | For you | Data repositories | topic id and followed flag | chiama | feature/foryou/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/foryou/impl/ForYouViewModel.kt:118 | setTopicIdFollowed(topicId, isChecked) |
| 6 | Interests | Data repositories | topic id and followed flag | chiama | feature/interests/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/interests/impl/InterestsViewModel.kt:68 | setTopicIdFollowed(followedTopicId, followed) |
| 7 | Topic page | Data repositories | topic id and followed flag | chiama | feature/topic/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/topic/impl/TopicViewModel.kt:73 | setTopicIdFollowed(topicId, followed) |
| 8 | Search | Data repositories | topic id and followed flag | chiama | feature/search/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/search/impl/SearchViewModel.kt:126 | setTopicIdFollowed(followedTopicId, followed) |
| 9 | Data repositories | User preferences | followed topic ids | scrive | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:41 | niaPreferencesDataSource.setTopicIdFollowed |
| 10 | Data repositories | Analytics | topic follow toggled event | chiama | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:42 | logTopicFollowToggled |

### News bookmark

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, For you, Topic page, Search, Saved, Data repositories, User preferences, Analytics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | bookmarks or unbookmarks a news |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User preferences | bookmarked news updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | For you | bookmark toggle of a news card | attiva | feature/foryou/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/foryou/impl/ForYouScreen.kt:130 | viewModel::updateNewsResourceSaved |
| 2 | Reader | Topic page | bookmark toggle of a news card | attiva | feature/topic/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/topic/impl/TopicScreen.kt:93 | viewModel::bookmarkNews |
| 3 | Reader | Search | bookmark toggle of a news result | attiva | feature/search/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/search/impl/SearchScreen.kt:117 | searchViewModel::setNewsResourceBookmarked |
| 4 | Reader | Saved | removal of a saved news | attiva | feature/bookmarks/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/bookmarks/impl/BookmarksScreen.kt:90 | viewModel::removeFromSavedResources |
| 5 | For you | Data repositories | news id and bookmarked flag | chiama | feature/foryou/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/foryou/impl/ForYouViewModel.kt:124 | setNewsResourceBookmarked(newsResourceId, isChecked) |
| 6 | Topic page | Data repositories | news id and bookmarked flag | chiama | feature/topic/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/topic/impl/TopicViewModel.kt:79 | setNewsResourceBookmarked(newsResourceId, bookmarked) |
| 7 | Search | Data repositories | news id and bookmarked flag | chiama | feature/search/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/search/impl/SearchViewModel.kt:120 | setNewsResourceBookmarked(newsResourceId, isChecked) |
| 8 | Saved | Data repositories | news id unbookmarked | chiama | feature/bookmarks/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/bookmarks/impl/BookmarksViewModel.kt:61 | setNewsResourceBookmarked(newsResourceId, false) |
| 9 | Data repositories | User preferences | bookmarked news ids | scrive | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:46 | niaPreferencesDataSource.setNewsResourceBookmarked |
| 10 | Data repositories | Analytics | bookmark toggled event | chiama | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:47 | logNewsResourceBookmarkToggled |

### Saved news list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, App shell and navigation, Saved, Data repositories, User preferences, News resource |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | taps Saved |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Saved | list of saved news |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | App shell and navigation | tap on the Saved tab | attiva | app/src/main/kotlin/com/google/samples/apps/nowinandroid/ui/NiaApp.kt:170 | navigator.navigate(navKey) |
| 2 | App shell and navigation | Saved | Saved navigation entry | chiama | app/src/main/kotlin/com/google/samples/apps/nowinandroid/ui/NiaApp.kt:262 | bookmarksEntry(navigator) |
| 3 | Saved | Data repositories | request for the bookmarked news | chiama | feature/bookmarks/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/bookmarks/impl/BookmarksViewModel.kt:48 | observeAllBookmarked() |
| 4 | User preferences | Data repositories | bookmarked news ids | legge | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:34 | niaPreferencesDataSource.userData |
| 5 | News resource | Data repositories | the bookmarked news resources | legge | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstNewsRepository.kt:58 | newsResourceDao.getNewsResources( |
| 6 | Data repositories | Saved | bookmarked user news resources | legge | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/CompositeUserNewsResourceRepository.kt:61 | observeAllBookmarked |

### Topic detail

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Interests, Topic page, Data repositories, Topic, News resource |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | taps a topic in Interests |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Topic page | topic description, follow state and news |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Interests | tap on a topic | attiva | feature/interests/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/interests/impl/InterestsScreen.kt:51 | viewModel.onTopicClick(it) |
| 2 | Interests | Topic page | topic id of the detail pane | chiama | feature/interests/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/interests/impl/navigation/InterestsEntryProvider.kt:43 | navigator::navigateToTopic |
| 3 | Topic page | Data repositories | request for the topic and its news | chiama | feature/topic/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/topic/impl/TopicViewModel.kt:108 | topicsRepository.getTopic( |
| 4 | Topic | Data repositories | the topic | legge | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstTopicsRepository.kt:47 | topicDao.getTopicEntity(id) |
| 5 | News resource | Data repositories | news of the topic | legge | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstNewsRepository.kt:58 | newsResourceDao.getNewsResources( |
| 6 | Data repositories | Topic page | topic, its news and the follow state | legge | feature/topic/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/topic/impl/TopicViewModel.kt:142 | userNewsResourceRepository.observeAll( |

### Article opening

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Design system, Content websites, For you, Data repositories, User preferences, Analytics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | taps a news card in a feed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Content websites | article shown in a Custom Tab |
| cambio di stato | User preferences | news marked viewed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Design system | tap on a news card | attiva | core/ui/src/main/kotlin/com/google/samples/apps/nowinandroid/core/ui/NewsFeed.kt:74 | launchCustomChromeTab(context, Uri.parse(userNewsResource.url) |
| 2 | Design system | Content websites | article URL in a Chrome Custom Tab | chiama | core/ui/src/main/kotlin/com/google/samples/apps/nowinandroid/core/ui/NewsFeed.kt:102 | customTabsIntent.launchUrl(context, uri) |
| 3 | Design system | Analytics | news resource opened event | chiama | core/ui/src/main/kotlin/com/google/samples/apps/nowinandroid/core/ui/NewsFeed.kt:71 | analyticsHelper.logNewsResourceOpened( |
| 4 | Design system | For you | id of the opened news | chiama | core/ui/src/main/kotlin/com/google/samples/apps/nowinandroid/core/ui/NewsFeed.kt:76 | onNewsResourceViewed(userNewsResource.id) |
| 5 | For you | Data repositories | news id marked viewed | chiama | feature/foryou/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/foryou/impl/ForYouViewModel.kt:130 | setNewsResourceViewed(newsResourceId, viewed) |
| 6 | Data repositories | User preferences | viewed news ids | scrive | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:54 | niaPreferencesDataSource.setNewsResourceViewed |

### Content search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Search, Data repositories, Search index, News resource, Topic, Recent search query, Analytics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | submits a query in Search |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Search | matching topics and news |
| cambio di stato | Recent search query | query saved among the recent searches |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Search | search query submitted | attiva | feature/search/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/search/impl/SearchScreen.kt:115 | searchViewModel::onSearchTriggered |
| 2 | Search | Data repositories | search query | chiama | feature/search/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/search/impl/SearchViewModel.kt:65 | getSearchContentsUseCase(query) |
| 3 | Search index | Data repositories | ids of matching news and topics | legge | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/DefaultSearchContentsRepository.kt:64 | newsResourceFtsDao.searchAllNewsResources |
| 4 | News resource | Data repositories | matching news resources | legge | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/DefaultSearchContentsRepository.kt:71 | newsResourceDao.getNewsResources(useFilterNewsIds = true |
| 5 | Topic | Data repositories | matching topics | legge | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/DefaultSearchContentsRepository.kt:76 | topicDao::getTopicEntities |
| 6 | Search | Data repositories | query to remember | chiama | feature/search/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/search/impl/SearchViewModel.kt:107 | insertOrReplaceRecentSearch(searchQuery = query) |
| 7 | Data repositories | Recent search query | query and date | scrive | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/DefaultRecentSearchRepository.kt:32 | insertOrReplaceRecentSearchQuery |
| 8 | Search | Analytics | search triggered event | chiama | feature/search/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/search/impl/SearchViewModel.kt:109 | logEventSearchTriggered |

### Theme settings

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, App shell and navigation, Settings, Data repositories, User preferences, Analytics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | opens Settings and changes a theme option |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | App shell and navigation | app redrawn with the chosen theme |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | App shell and navigation | tap on the settings action | attiva | app/src/main/kotlin/com/google/samples/apps/nowinandroid/ui/NiaApp.kt:128 | showSettingsDialog = true |
| 2 | App shell and navigation | Settings | settings dialog shown | chiama | app/src/main/kotlin/com/google/samples/apps/nowinandroid/ui/NiaApp.kt:154 | SettingsDialog( |
| 3 | Settings | Data repositories | theme brand, dark mode or dynamic color choice | chiama | feature/settings/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/settings/impl/SettingsViewModel.kt:58 | userDataRepository.setThemeBrand(themeBrand) |
| 4 | Data repositories | User preferences | theme settings | scrive | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:57 | niaPreferencesDataSource.setThemeBrand |
| 5 | Data repositories | Analytics | theme changed event | chiama | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:58 | logThemeChanged |
| 6 | User preferences | Data repositories | theme brand, dark mode and dynamic color | legge | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:34 | niaPreferencesDataSource.userData |
| 7 | Data repositories | App shell and navigation | theme brand, dark mode and dynamic color | legge | app/src/main/kotlin/com/google/samples/apps/nowinandroid/MainActivityViewModel.kt:38 | userDataRepository.userData.map |

### Component catalog browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Component catalog, Design system |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Developer | starts the catalog app |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Component catalog | list of styled components |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Component catalog | launch of NiA Catalog | attiva | app-nia-catalog/src/main/kotlin/com/google/samples/apps/niacatalog/NiaCatalogActivity.kt:31 | setContent { NiaCatalog() } |
| 2 | Component catalog | Design system | components rendered with sample states | chiama | app-nia-catalog/src/main/kotlin/com/google/samples/apps/niacatalog/ui/Catalog.kt:41 | core.designsystem.component.NiaButton |

### Content sync

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | App shell and navigation, Sync worker, User preferences, Data repositories, Network data source, Now in Android backend, Topic, News resource, Search index, News notifications, Android phone, Analytics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | App shell and navigation | Application.onCreate enqueues the sync work |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | News resource | local news up to date |
| cambio di stato | Topic | local topics up to date |
| cambio di stato | Search index | search index refilled |
| comando a un dispositivo | Android phone | notification of new news (prod) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | App shell and navigation | Sync worker | unique startup sync work | attiva | app/src/main/kotlin/com/google/samples/apps/nowinandroid/NiaApplication.kt:47 | Sync.initialize(context = this) |
| 2 | Sync worker | Analytics | sync started and finished events | chiama | sync/work/src/main/kotlin/com/google/samples/apps/nowinandroid/sync/workers/SyncWorker.kt:68 | analyticsHelper.logSyncStarted() |
| 3 | User preferences | Sync worker | change-list versions of the last sync | legge | sync/work/src/main/kotlin/com/google/samples/apps/nowinandroid/sync/workers/SyncWorker.kt:90 | niaPreferences.getChangeListVersions() |
| 4 | Sync worker | Data repositories | sync of topics and news | chiama | sync/work/src/main/kotlin/com/google/samples/apps/nowinandroid/sync/workers/SyncWorker.kt:74 | topicRepository.sync() |
| 5 | Data repositories | Network data source | change list after the current version, then items by id | chiama | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstNewsRepository.kt:72 | network.getNewsResourceChangeList(after = currentVersion) |
| 6 | Network data source | Now in Android backend | GET changelists/topics, changelists/newsresources, topics and newsresources (prod flavor) | chiama | core/network/src/main/kotlin/com/google/samples/apps/nowinandroid/core/network/retrofit/RetrofitNiaNetwork.kt:82 | .baseUrl(NIA_BASE_URL) |
| 7 | Data repositories | Topic | changed topics | scrive | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstTopicsRepository.kt:61 | topicDao.upsertTopics( |
| 8 | Data repositories | News resource | changed news resources and their topic links | scrive | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstNewsRepository.kt:114 | newsResourceDao.upsertNewsResources( |
| 9 | Sync worker | User preferences | latest change-list versions | scrive | sync/work/src/main/kotlin/com/google/samples/apps/nowinandroid/sync/workers/SyncWorker.kt:94 | niaPreferences.updateChangeListVersion(update) |
| 10 | Data repositories | Search index | news and topic texts | scrive | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/DefaultSearchContentsRepository.kt:49 | newsResourceFtsDao.insertAll( |
| 11 | Data repositories | News notifications | newly added news of followed topics | chiama | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstNewsRepository.kt:138 | notifier.postNewsNotifications( |
| 12 | News notifications | Android phone | news notifications in the system tray | chiama | core/notifications/src/main/kotlin/com/google/samples/apps/nowinandroid/core/notifications/SystemTrayNotifier.kt:98 | notificationManager.notify( |

### Push sync request

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Sync worker, Firebase Cloud Messaging |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Firebase Cloud Messaging | push message on the sync topic |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Sync worker | sync work enqueued again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sync worker | Firebase Cloud Messaging | subscription to the sync topic | chiama | sync/work/src/prod/kotlin/com/google/samples/apps/nowinandroid/sync/status/FirebaseSyncSubscriber.kt:32 | .subscribeToTopic(SYNC_TOPIC) |
| 2 | Firebase Cloud Messaging | Sync worker | message from /topics/sync | attiva | sync/work/src/prod/kotlin/com/google/samples/apps/nowinandroid/sync/services/SyncNotificationsService.kt:35 | syncManager.requestSync() |

### News notification opening

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Reader, Android phone, App shell and navigation, For you, Data repositories, User preferences, Analytics, Content websites |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Reader | taps a notification of new news |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Content websites | the linked article opened in a Custom Tab |
| cambio di stato | User preferences | news marked viewed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Android phone | tap on a news notification | attiva | core/notifications/src/main/kotlin/com/google/samples/apps/nowinandroid/core/notifications/SystemTrayNotifier.kt:74 | setContentIntent(newsPendingIntent(newsResource)) |
| 2 | Android phone | App shell and navigation | deep link with the news id | attiva | app/src/main/kotlin/com/google/samples/apps/nowinandroid/MainActivity.kt:146 | intent.data?.let |
| 3 | App shell and navigation | For you | For you key with the linked news id | chiama | app/src/main/kotlin/com/google/samples/apps/nowinandroid/MainActivity.kt:158 | deepLinkKey = deepLinkKey |
| 4 | For you | Analytics | deep link opened event | chiama | feature/foryou/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/foryou/impl/ForYouViewModel.kt:138 | logNewsDeepLinkOpen |
| 5 | For you | Data repositories | linked news marked viewed | chiama | feature/foryou/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/foryou/impl/ForYouViewModel.kt:140 | setNewsResourceViewed( |
| 6 | Data repositories | User preferences | viewed news ids | scrive | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:54 | niaPreferencesDataSource.setNewsResourceViewed |
| 7 | For you | Content websites | URL of the linked news in a Chrome Custom Tab | chiama | feature/foryou/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/foryou/impl/ForYouScreen.kt:473 | launchCustomChromeTab( |

### Usage analytics

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Data repositories, Search, Analytics, Firebase Analytics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Data repositories | a user action changes the preferences |
| controllo dell'interfaccia | Search | a search is run |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Firebase Analytics | event logged (prod flavor only) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Data repositories | Analytics | user action events | chiama | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:42 | analyticsHelper.logTopicFollowToggled |
| 2 | Search | Analytics | search events | chiama | feature/search/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/search/impl/SearchViewModel.kt:109 | analyticsHelper.logEventSearchTriggered |
| 3 | Analytics | Firebase Analytics | event type and truncated parameters | chiama | core/analytics/src/prod/kotlin/com/google/samples/apps/nowinandroid/core/analytics/FirebaseAnalyticsHelper.kt:31 | firebaseAnalytics.logEvent(event.type) |

### Crash and performance reporting

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Android app, Firebase Crashlytics, Firebase Performance Monitoring |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Android app | the app process starts the Firebase SDKs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Firebase Crashlytics | crash recorded |
| evento emesso | Firebase Performance Monitoring | traces recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Android app | Firebase Crashlytics | crash reports | chiama | build-logic/convention/src/main/kotlin/AndroidApplicationFirebaseConventionPlugin.kt:48 | firebase.crashlytics |
| 2 | Android app | Firebase Performance Monitoring | performance traces | chiama | build-logic/convention/src/main/kotlin/AndroidApplicationFirebaseConventionPlugin.kt:38 | firebase.performance |

### Pull request checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Github Actions, Build logic, Android app, Custom lint checks, GitHub CodeQL code scanning, Develocity build scans |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push to main, pull request or manual dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | GitHub | check result and auto-commits |
| cambio di stato | GitHub CodeQL code scanning | lint findings |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Github Actions | push to main or pull request | attiva | .github/workflows/Build.yaml:8 | pull_request: |
| 2 | Github Actions | Build logic | check of the convention plugins, Spotless, Dependency Guard and module graphs | chiama | .github/workflows/Build.yaml:48 | ./gradlew :build-logic:convention:check |
| 3 | Github Actions | Android app | Roborazzi screenshot tests, local tests and APKs of every variant | chiama | .github/workflows/Build.yaml:134 | ./gradlew testDemoDebug :lint:test |
| 4 | Github Actions | Custom lint checks | lint of :app, :app-nia-catalog and :lint | chiama | .github/workflows/Build.yaml:160 | :lint:lint |
| 5 | Github Actions | GitHub CodeQL code scanning | SARIF lint reports | scrive | .github/workflows/Build.yaml:171 | upload-sarif |
| 6 | Github Actions | GitHub | auto-commits of new screenshots, baselines and graphs on the pull request | scrive | .github/workflows/Build.yaml:125 | git-auto-commit-action |
| 7 | Github Actions | Develocity build scans | Gradle build scan | scrive | .github/workflows/Build.yaml:43 | build-scan-publish: true |

### Instrumented tests on emulators

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, hardware |
| nodes | GitHub, Github Actions, Android emulator, Android app, Test doubles and test utilities |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push to main or pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Android emulator | instrumented test reports |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Github Actions | push to main or pull request | attiva | .github/workflows/Build.yaml:5 | push: |
| 2 | Github Actions | Android emulator | emulator of API 26 and 34 | chiama | .github/workflows/Build.yaml:240 | reactivecircus/android-emulator-runner@v2 |
| 3 | Github Actions | Android app | connectedDemoDebugAndroidTest of every module | chiama | .github/workflows/Build.yaml:247 | connectedDemoDebugAndroidTest |
| 4 | Android app | Test doubles and test utilities | Hilt test runner and test doubles | usa | app/build.gradle.kts:38 | NiaTestRunner |

### Nightly baseline profile generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Github Actions, Benchmarks, Android emulator, Android app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | cron 42 4 * * * |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Android app | APKs built with fresh baseline profiles |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Benchmarks | setup of the managed device pixel6Api33 | chiama | .github/workflows/NightlyBaselineProfiles.yaml:57 | :benchmarks:pixel6Api33Setup |
| 2 | Benchmarks | Android emulator | Gradle managed device Pixel 6, API 33 | usa | benchmarks/build.gradle.kts:49 | create("pixel6Api33") |
| 3 | Benchmarks | Android app | UI automation of the target app | chiama | benchmarks/build.gradle.kts:56 | targetProjectPath = ":app" |
| 4 | Github Actions | Android app | all variants built with generated baseline profiles | chiama | .github/workflows/NightlyBaselineProfiles.yaml:63 | ./gradlew :app:assemble |

### Demo APK release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Github Actions, Benchmarks, Android app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push of a v* tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | GitHub | draft GitHub release with the demo APK |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Github Actions | tag v* | attiva | .github/workflows/Release.yml:7 | 'v*' |
| 2 | Github Actions | Benchmarks | setup of the managed device | chiama | .github/workflows/Release.yml:51 | :benchmarks:pixel6Api33Setup |
| 3 | Github Actions | Android app | demo release APK with baseline profile | chiama | .github/workflows/Release.yml:57 | :app:assembleDemoRelease |
| 4 | Github Actions | GitHub | draft release with app-demo-release.apk | scrive | .github/workflows/Release.yml:80 | app-demo-release.apk |

### Kokoro build and device tests

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Kokoro, CI pipelines, Android app, Firebase Test Lab |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Kokoro | presubmit, continuous or nightly Kokoro job |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Firebase Test Lab | instrumented test results on Nexus and Pixel devices |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Kokoro | CI pipelines | presubmit, continuous or nightly job | attiva | kokoro/presubmit.cfg:2 | kokoro/build.sh |
| 2 | CI pipelines | Android app | build, test APKs and demo debug APK | chiama | kokoro/build.sh:47 | build |
| 3 | CI pipelines | Firebase Test Lab | app-demo-debug.apk and each test APK | chiama | kokoro/build.sh:66 | gcloud firebase test android run |

### Production release bundle

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, CI pipelines, Release prebuilts, Android app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | runs build_android_release.sh |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Android app | app-prod-release.apk, .aab and mapping copied to DIST_DIR |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CI pipelines | run of the release script | attiva | build_android_release.sh:40 | $DIR/gradlew |
| 2 | Release prebuilts | CI pipelines | google-services.json and local.properties | legge | build_android_release.sh:31 | cp $DIR/../nowinandroid-prebuilts/google-services.json |
| 3 | CI pipelines | Android app | prod release APK, AAB and R8 mapping | chiama | build_android_release.sh:40 | :app:bundleProdRelease |

### Dependency update

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Build logic, Renovate, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Renovate | Renovate's own schedule, set in the shared configuration |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | GitHub | dependency update pull request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Build logic | Renovate | versions of the catalog | legge | gradle/libs.versions.toml:1 | [versions] |
| 2 | Renovate | GitHub | pull requests against main | scrive | .github/renovate.json:7 | main |

### News resource copies

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | Now in Android backend, Network data source, News resource, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Now in Android backend | a news resource changes on the backend |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Search index | search copy of the news |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Now in Android backend | News resource | the same news resource as network model and Room entity | stessa informazione | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/model/NewsResource.kt:27 | fun NetworkNewsResource.asEntity() |
| 2 | Network data source | News resource | the demo news of news.json | stessa informazione | core/network/src/main/kotlin/com/google/samples/apps/nowinandroid/core/network/demo/DemoNiaNetworkDataSource.kt:79 | news.json |
| 3 | News resource | Search index | title and content copied into the FTS table | stessa informazione | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/DefaultSearchContentsRepository.kt:49 | newsResourceFtsDao.insertAll( |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| gradle-project | . | build.gradle.kts |
| gradle-project | app | app/build.gradle.kts |
| gradle-project | app-nia-catalog | app-nia-catalog/build.gradle.kts |
| gradle-project | benchmarks | benchmarks/build.gradle.kts |
| gradle-project | core/analytics | core/analytics/build.gradle.kts |
| gradle-project | core/common | core/common/build.gradle.kts |
| gradle-project | core/data | core/data/build.gradle.kts |
| gradle-project | core/data-test | core/data-test/build.gradle.kts |
| gradle-project | core/database | core/database/build.gradle.kts |
| gradle-project | core/datastore | core/datastore/build.gradle.kts |
| gradle-project | core/datastore-proto | core/datastore-proto/build.gradle.kts |
| gradle-project | core/datastore-test | core/datastore-test/build.gradle.kts |
| gradle-project | core/designsystem | core/designsystem/build.gradle.kts |
| gradle-project | core/domain | core/domain/build.gradle.kts |
| gradle-project | core/model | core/model/build.gradle.kts |
| gradle-project | core/navigation | core/navigation/build.gradle.kts |
| gradle-project | core/network | core/network/build.gradle.kts |
| gradle-project | core/notifications | core/notifications/build.gradle.kts |
| gradle-project | core/screenshot-testing | core/screenshot-testing/build.gradle.kts |
| gradle-project | core/testing | core/testing/build.gradle.kts |
| gradle-project | core/ui | core/ui/build.gradle.kts |
| gradle-project | feature/bookmarks/api | feature/bookmarks/api/build.gradle.kts |
| gradle-project | feature/bookmarks/impl | feature/bookmarks/impl/build.gradle.kts |
| gradle-project | feature/foryou/api | feature/foryou/api/build.gradle.kts |
| gradle-project | feature/foryou/impl | feature/foryou/impl/build.gradle.kts |
| gradle-project | feature/interests/api | feature/interests/api/build.gradle.kts |
| gradle-project | feature/interests/impl | feature/interests/impl/build.gradle.kts |
| gradle-project | feature/search/api | feature/search/api/build.gradle.kts |
| gradle-project | feature/search/impl | feature/search/impl/build.gradle.kts |
| gradle-project | feature/settings/impl | feature/settings/impl/build.gradle.kts |
| gradle-project | feature/topic/api | feature/topic/api/build.gradle.kts |
| gradle-project | feature/topic/impl | feature/topic/impl/build.gradle.kts |
| gradle-project | lint | lint/build.gradle.kts |
| gradle-project | sync/sync-test | sync/sync-test/build.gradle.kts |
| gradle-project | sync/work | sync/work/build.gradle.kts |
| gradle-project | ui-test-hilt-manifest | ui-test-hilt-manifest/build.gradle.kts |
| gradle-project | build-logic/convention | build-logic/convention/build.gradle.kts |
| gradle-project | build-logic | build-logic/settings.gradle.kts |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| : | support | workspace |  | no | . | gradle | build.gradle.kts |  | kotlin, toml, properties, yaml, shell | `[{"tool": "gradle", "version": "9.7.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:4"}, {"tool": "java", "version": "17 or later", "declared_in": "settings.gradle.kts:85"}, {"tool": "java", "version": "21 (zulu)", "declared_in": ".github/workflows/Build.yaml:37"}, {"tool": "java", "version": "17 (zulu)", "declared_in": ".github/workflows/Release.yml:34"}, {"tool": "java", "version": "17 (zulu)", "declared_in": ".github/workflows/NightlyBaselineProfiles.yaml:37"}, {"tool": "java", "version": "openjdk-17", "declared_in": "kokoro/build.sh:40"}]` | gradle, gradle-version-catalog, android-gradle-plugin, kotlin-gradle-plugin, ksp, hilt, room, spotless, dependency-guard, roborazzi, baseline-profile, firebase, oss-licenses, github.actions, kokoro, renovate, develocity | Gradle root of Now in Android: applies the root convention plugin, declares the plugins of the subprojects and includes the build-logic build; no product code of its own. |
| :app | module | app | android | yes | app | gradle | app/build.gradle.kts |  | kotlin, xml | `[{"tool": "android-sdk", "version": "compileSdk 37, targetSdk 36, minSdk 24", "declared_in": "build-logic/convention/src/main/kotlin/com/google/samples/apps/nowinandroid/KotlinAndroid.kt:38"}]` | android, kotlin, jetpack-compose, material3, material3-adaptive, navigation3, hilt, ksp, coil, kotlinx-serialization, kotlinx-coroutines, splashscreen, profileinstaller, baseline-profile, jankstats, firebase-analytics, firebase-crashlytics, firebase-performance, oss-licenses, dependency-guard, jacoco, robolectric, roborazzi, espresso, compose-ui-test, junit, r8 | The Now in Android app: a Jetpack Compose news reader for Android with For You, Interests, Bookmarks, Search and Settings screens, in demo and prod flavors. |
| :app-nia-catalog | support | example |  | no | app-nia-catalog | gradle | app-nia-catalog/build.gradle.kts |  | kotlin, xml |  | android, kotlin, jetpack-compose, activity-compose, dependency-guard | Catalog app that shows the components of the Now in Android design system on a device. |
| :benchmarks | support | benchmark |  | no | benchmarks | gradle | benchmarks/build.gradle.kts |  | kotlin, xml |  | android, kotlin, macrobenchmark, baseline-profile, uiautomator, androidx-test, espresso, gradle-managed-devices | Macrobenchmarks and baseline profile generators run against :app on a managed device. |
| :core:analytics | module | library |  | no | core/analytics | gradle | core/analytics/build.gradle.kts |  | kotlin, xml |  | android, kotlin, jetpack-compose, hilt, firebase-analytics | Analytics helper interface with a Firebase Analytics implementation in prod and a logging stub in demo. |
| :core:common | module | library |  | no | core/common | gradle | core/common/build.gradle.kts |  | kotlin |  | kotlin-jvm, kotlinx-coroutines, hilt, junit, turbine, kotlinx-coroutines-test | Shared Kotlin code: coroutine dispatchers and scopes, the Result wrapper and their Hilt modules. |
| :core:data | module | library |  | no | core/data | gradle | core/data/build.gradle.kts |  | kotlin, xml |  | android, kotlin, hilt, kotlinx-serialization, kotlinx-datetime, kotlinx-coroutines, jacoco, junit | Repositories that sync news, topics and user data between the network, the Room database and the DataStore. |
| :core:data-test | support | test |  | no | core/data-test | gradle | core/data-test/build.gradle.kts |  | kotlin, xml |  | android, kotlin, hilt-testing | Fake repositories and a Hilt test module that replace :core:data in tests. |
| :core:database | module | library |  | no | core/database | gradle | core/database/build.gradle.kts |  | kotlin, xml, json |  | android, kotlin, room, sqlite, fts4, ksp, hilt, kotlinx-datetime, jacoco, androidx-test | The Room database of news resources and topics with its DAOs, full-text search tables and migrations. |
| :core:datastore | module | library |  | no | core/datastore | gradle | core/datastore/build.gradle.kts |  | kotlin, xml |  | android, kotlin, datastore, protobuf-kotlin-lite, hilt, jacoco, junit | Proto DataStore of the user preferences, with its serializer and data source. |
| :core:datastore-proto | module | library |  | no | core/datastore-proto | gradle | core/datastore-proto/build.gradle.kts |  | protobuf, kotlin |  | protobuf, protoc, protobuf-kotlin-lite, kotlin-jvm | Protocol Buffers schema of the user preferences, compiled to Kotlin lite classes. |
| :core:datastore-test | support | test |  | no | core/datastore-test | gradle | core/datastore-test/build.gradle.kts |  | kotlin, xml |  | android, kotlin, datastore, hilt-testing | In-memory DataStore and Hilt test module that replace :core:datastore in tests. |
| :core:designsystem | module | library |  | no | core/designsystem | gradle | core/designsystem/build.gradle.kts |  | kotlin, xml |  | android, kotlin, jetpack-compose, material3, coil, roborazzi, robolectric, jacoco, android-lint, material3-adaptive, compose-ui-test, hilt-testing | The Now in Android design system: Compose theme, colors, typography, icons and components. |
| :core:domain | module | library |  | no | core/domain | gradle | core/domain/build.gradle.kts |  | kotlin, xml |  | android, kotlin, javax-inject, kotlinx-coroutines, jacoco, junit | Use cases that combine repositories: followable topics, user news resources, search contents and recent searches. |
| :core:model | module | library |  | no | core/model | gradle | core/model/build.gradle.kts |  | kotlin |  | kotlin-jvm, kotlinx-datetime | Kotlin data classes of the domain model: news resources, topics, user data and preferences. |
| :core:navigation | module | library |  | no | core/navigation | gradle | core/navigation/build.gradle.kts |  | kotlin |  | android, kotlin, navigation3, jetpack-compose, kotlinx-serialization, hilt, junit, lifecycle-viewmodel, savedstate, truth | Navigation 3 state and navigator shared by the app and the feature modules. |
| :core:network | module | library |  | no | core/network | gradle | core/network/build.gradle.kts |  | kotlin, xml, json |  | android, kotlin, retrofit, okhttp, kotlinx-serialization, kotlinx-datetime, coil, hilt, jacoco, junit | Network data source of news and topics: a Retrofit client in prod and a demo source reading bundled JSON. |
| :core:notifications | module | library |  | no | core/notifications | gradle | core/notifications/build.gradle.kts |  | kotlin, xml |  | android, kotlin, androidx-core, hilt | Notifier that posts news notifications to the system tray, with a no-op variant in demo. |
| :core:screenshot-testing | support | test |  | no | core/screenshot-testing | gradle | core/screenshot-testing/build.gradle.kts |  | kotlin, xml |  | android, kotlin, jetpack-compose, roborazzi, robolectric, compose-ui-test, activity-compose, roborazzi-accessibility-check | Helpers for Roborazzi screenshot tests across themes, devices and font scales. |
| :core:testing | support | test |  | no | core/testing | gradle | core/testing/build.gradle.kts |  | kotlin, xml |  | android, kotlin, hilt-testing, kotlinx-coroutines-test, junit, androidx-test | Test support shared by the modules: test dispatchers, rules, the Hilt test runner and test data. |
| :core:ui | module | library |  | no | core/ui | gradle | core/ui/build.gradle.kts |  | kotlin, xml |  | android, kotlin, jetpack-compose, coil, androidx-browser, jankstats, jacoco, compose-ui-test | Compose UI shared by the features: news resource cards, feeds, analytics and JankStats helpers. |
| :feature:foryou:api | module | library |  | no | feature/foryou/api | gradle | feature/foryou/api/build.gradle.kts |  | kotlin, xml |  | android, kotlin, navigation3, kotlinx-serialization | Navigation key of the For You screen. |
| :feature:foryou:impl | module | library |  | no | feature/foryou/impl | gradle | feature/foryou/impl/build.gradle.kts |  | kotlin |  | android, kotlin, jetpack-compose, hilt, lifecycle-viewmodel, navigation3, accompanist-permissions, roborazzi, robolectric, compose-ui-test, junit, activity-compose, hilt-testing | The For You screen: onboarding with topic selection and the personalised news feed, with its view model. |
| :feature:interests:api | module | library |  | no | feature/interests/api | gradle | feature/interests/api/build.gradle.kts |  | kotlin, xml |  | android, kotlin, navigation3, kotlinx-serialization | Navigation key of the Interests screen. |
| :feature:interests:impl | module | library |  | no | feature/interests/impl | gradle | feature/interests/impl/build.gradle.kts |  | kotlin |  | android, kotlin, jetpack-compose, material3-adaptive, hilt, lifecycle-viewmodel, navigation3, robolectric, compose-ui-test, jacoco, junit, espresso, hilt-testing, navigation-testing | The Interests screen that lists topics to follow, with its view model and adaptive list-detail layout. |
| :feature:bookmarks:api | module | library |  | no | feature/bookmarks/api | gradle | feature/bookmarks/api/build.gradle.kts |  | kotlin, xml |  | android, kotlin, navigation3, kotlinx-serialization | Navigation key of the Bookmarks screen. |
| :feature:bookmarks:impl | module | library |  | no | feature/bookmarks/impl | gradle | feature/bookmarks/impl/build.gradle.kts |  | kotlin, xml |  | android, kotlin, jetpack-compose, hilt, lifecycle-viewmodel, navigation3, compose-ui-test, junit | The Bookmarks screen of saved news resources, with its view model. |
| :feature:topic:api | module | library |  | no | feature/topic/api | gradle | feature/topic/api/build.gradle.kts |  | kotlin, xml |  | android, kotlin, jetpack-compose, hilt, navigation3, kotlinx-serialization | Navigation key and entry of the Topic screen. |
| :feature:topic:impl | module | library |  | no | feature/topic/impl | gradle | feature/topic/impl/build.gradle.kts |  | kotlin |  | android, kotlin, jetpack-compose, hilt, lifecycle-viewmodel, navigation3, compose-ui-test, jacoco, junit | The Topic screen with a topic's details and news, with its view model. |
| :feature:search:api | module | library |  | no | feature/search/api | gradle | feature/search/api/build.gradle.kts |  | kotlin, xml |  | android, kotlin, navigation3, kotlinx-serialization | Navigation key of the Search screen. |
| :feature:search:impl | module | library |  | no | feature/search/impl | gradle | feature/search/impl/build.gradle.kts |  | kotlin |  | android, kotlin, jetpack-compose, hilt, lifecycle-viewmodel, navigation3, compose-ui-test, jacoco, junit | The Search screen over news and topics with recent queries, with its view model. |
| :feature:settings:impl | module | library |  | no | feature/settings/impl | gradle | feature/settings/impl/build.gradle.kts |  | kotlin, xml |  | android, kotlin, jetpack-compose, hilt, lifecycle-viewmodel, oss-licenses, compose-ui-test, jacoco, junit, appcompat | The Settings dialog for theme, dynamic color and dark mode, with links to licenses and policies. |
| :lint | module | plugin |  | no | lint | gradle | lint/build.gradle.kts |  | kotlin | `[{"tool": "java", "version": "17", "declared_in": "lint/build.gradle.kts:26"}]` | kotlin-jvm, android-lint-api, lint-tests, junit | Custom Android Lint rules of the project (design system usage, test method names) with their issue registry. |
| :sync:work | module | library |  | no | sync/work | gradle | sync/work/build.gradle.kts |  | kotlin, xml |  | android, kotlin, workmanager, hilt-work, hilt, firebase-cloud-messaging, kotlinx-coroutines, jacoco, work-testing, hilt-testing | WorkManager sync: the worker that syncs repositories, its initializer and the Firebase Cloud Messaging subscriber in prod. |
| :sync:sync-test | support | test |  | no | sync/sync-test | gradle | sync/sync-test/build.gradle.kts |  | kotlin, xml |  | android, kotlin, hilt-testing | Hilt test module with a sync manager that never syncs, for tests. |
| :ui-test-hilt-manifest | support | test |  | no | ui-test-hilt-manifest | gradle | ui-test-hilt-manifest/build.gradle.kts |  | kotlin, xml |  | android, kotlin, hilt | Android manifest with a Hilt component activity used by Compose UI tests. |
| :build-logic | support | tooling |  | no | build-logic | gradle | build-logic/settings.gradle.kts |  | kotlin |  | gradle, gradle-version-catalog | The included build that holds the convention plugins; settings and properties only. |
| :build-logic:convention | module | plugin |  | no | build-logic/convention | gradle | build-logic/convention/build.gradle.kts |  | kotlin | `[{"tool": "java", "version": "17", "declared_in": "build-logic/convention/build.gradle.kts:29"}]` | gradle-kotlin-dsl, gradle-plugin-development, android-gradle-plugin, kotlin-gradle-plugin, compose-compiler-gradle-plugin, ksp, room-gradle-plugin, firebase-crashlytics-gradle, firebase-perf-plugin, spotless, jacoco, gradle-managed-devices, android-lint, truth | Gradle convention plugins that configure the Android applications, libraries, features, Compose, Hilt, Room, Jacoco and lint for the subprojects. |

## 7. Edges between modules

| kind | from | to | at | via | scope |
| --- | --- | --- | --- | --- | --- |
| build-dependency | : | :build-logic | settings.gradle.kts:18 | included-build |  |
| dependency | :app | :feature:interests:api | app/build.gradle.kts:69 | project-dependency | implementation |
| dependency | :app | :feature:interests:impl | app/build.gradle.kts:70 | project-dependency | implementation |
| dependency | :app | :feature:foryou:api | app/build.gradle.kts:71 | project-dependency | implementation |
| dependency | :app | :feature:foryou:impl | app/build.gradle.kts:72 | project-dependency | implementation |
| dependency | :app | :feature:bookmarks:api | app/build.gradle.kts:73 | project-dependency | implementation |
| dependency | :app | :feature:bookmarks:impl | app/build.gradle.kts:74 | project-dependency | implementation |
| dependency | :app | :feature:topic:api | app/build.gradle.kts:75 | project-dependency | implementation |
| dependency | :app | :feature:topic:impl | app/build.gradle.kts:76 | project-dependency | implementation |
| dependency | :app | :feature:search:api | app/build.gradle.kts:77 | project-dependency | implementation |
| dependency | :app | :feature:search:impl | app/build.gradle.kts:78 | project-dependency | implementation |
| dependency | :app | :feature:settings:impl | app/build.gradle.kts:79 | project-dependency | implementation |
| dependency | :app | :core:common | app/build.gradle.kts:81 | project-dependency | implementation |
| dependency | :app | :core:ui | app/build.gradle.kts:82 | project-dependency | implementation |
| dependency | :app | :core:designsystem | app/build.gradle.kts:83 | project-dependency | implementation |
| dependency | :app | :core:data | app/build.gradle.kts:84 | project-dependency | implementation |
| dependency | :app | :core:model | app/build.gradle.kts:85 | project-dependency | implementation |
| dependency | :app | :core:analytics | app/build.gradle.kts:86 | project-dependency | implementation |
| dependency | :app | :core:notifications | app/build.gradle.kts:87 | project-dependency | implementation |
| dependency | :app | :sync:work | app/build.gradle.kts:88 | project-dependency | implementation |
| dependency | :app | :ui-test-hilt-manifest | app/build.gradle.kts:113 | project-dependency | debugImplementation |
| tests | :app | :core:data-test | app/build.gradle.kts:117 | test-dependency | testImplementation |
| tests | :app | :core:datastore-test | app/build.gradle.kts:118 | test-dependency | testImplementation |
| tests | :app | :sync:sync-test | app/build.gradle.kts:120 | test-dependency | testImplementation |
| tests | :app | :core:screenshot-testing | app/build.gradle.kts:126 | test-dependency | testDemoImplementation |
| tests | :app | :core:testing | app/build.gradle.kts:127 | test-dependency | testDemoImplementation |
| tests | :app | :core:testing | app/build.gradle.kts:129 | android-test-dependency | androidTestImplementation |
| tests | :app | :core:data-test | app/build.gradle.kts:130 | android-test-dependency | androidTestImplementation |
| tests | :app | :core:datastore-test | app/build.gradle.kts:131 | android-test-dependency | androidTestImplementation |
| dependency | :app | :benchmarks | app/build.gradle.kts:137 | baseline-profile-producer | baselineProfile |
| dependency | :app-nia-catalog | :core:designsystem | app-nia-catalog/build.gradle.kts:70 | project-dependency | implementation |
| dependency | :app-nia-catalog | :core:ui | app-nia-catalog/build.gradle.kts:71 | project-dependency | implementation |
| tests | :benchmarks | :app | benchmarks/build.gradle.kts:56 | test-target | targetProjectPath |
| dependency | :core:data | :core:common | core/data/build.gradle.kts:29 | project-dependency | api |
| dependency | :core:data | :core:database | core/data/build.gradle.kts:30 | project-dependency | api |
| dependency | :core:data | :core:datastore | core/data/build.gradle.kts:31 | project-dependency | api |
| dependency | :core:data | :core:network | core/data/build.gradle.kts:32 | project-dependency | api |
| dependency | :core:data | :core:analytics | core/data/build.gradle.kts:34 | project-dependency | implementation |
| dependency | :core:data | :core:notifications | core/data/build.gradle.kts:35 | project-dependency | implementation |
| tests | :core:data | :core:datastore-test | core/data/build.gradle.kts:39 | test-dependency | testImplementation |
| tests | :core:data | :core:testing | core/data/build.gradle.kts:40 | test-dependency | testImplementation |
| dependency | :core:data-test | :core:data | core/data-test/build.gradle.kts:26 | project-dependency | api |
| dependency | :core:database | :core:model | core/database/build.gradle.kts:29 | project-dependency | api |
| dependency | :core:datastore | :core:datastore-proto | core/datastore/build.gradle.kts:32 | project-dependency | api |
| dependency | :core:datastore | :core:model | core/datastore/build.gradle.kts:33 | project-dependency | api |
| dependency | :core:datastore | :core:common | core/datastore/build.gradle.kts:35 | project-dependency | implementation |
| tests | :core:datastore | :core:datastore-test | core/datastore/build.gradle.kts:37 | test-dependency | testImplementation |
| dependency | :core:datastore-test | :core:common | core/datastore-test/build.gradle.kts:27 | project-dependency | implementation |
| dependency | :core:datastore-test | :core:datastore | core/datastore-test/build.gradle.kts:28 | project-dependency | implementation |
| dependency | :core:designsystem | :lint | core/designsystem/build.gradle.kts:29 | lint-publish | lintPublish |
| tests | :core:designsystem | :core:screenshot-testing | core/designsystem/build.gradle.kts:47 | test-dependency | testImplementation |
| dependency | :core:domain | :core:data | core/domain/build.gradle.kts:27 | project-dependency | api |
| dependency | :core:domain | :core:model | core/domain/build.gradle.kts:28 | project-dependency | api |
| tests | :core:domain | :core:testing | core/domain/build.gradle.kts:32 | test-dependency | testImplementation |
| dependency | :core:network | :core:common | core/network/build.gradle.kts:38 | project-dependency | api |
| dependency | :core:network | :core:model | core/network/build.gradle.kts:39 | project-dependency | api |
| dependency | :core:notifications | :core:model | core/notifications/build.gradle.kts:26 | project-dependency | api |
| dependency | :core:notifications | :core:common | core/notifications/build.gradle.kts:28 | project-dependency | implementation |
| dependency | :core:screenshot-testing | :core:designsystem | core/screenshot-testing/build.gradle.kts:33 | project-dependency | implementation |
| dependency | :core:testing | :core:analytics | core/testing/build.gradle.kts:27 | project-dependency | api |
| dependency | :core:testing | :core:common | core/testing/build.gradle.kts:28 | project-dependency | api |
| dependency | :core:testing | :core:data | core/testing/build.gradle.kts:29 | project-dependency | api |
| dependency | :core:testing | :core:model | core/testing/build.gradle.kts:30 | project-dependency | api |
| dependency | :core:testing | :core:notifications | core/testing/build.gradle.kts:31 | project-dependency | api |
| dependency | :core:ui | :core:analytics | core/ui/build.gradle.kts:28 | project-dependency | api |
| dependency | :core:ui | :core:designsystem | core/ui/build.gradle.kts:29 | project-dependency | api |
| dependency | :core:ui | :core:model | core/ui/build.gradle.kts:30 | project-dependency | api |
| tests | :core:ui | :core:testing | core/ui/build.gradle.kts:37 | android-test-dependency | androidTestImplementation |
| dependency | :feature:foryou:api | :core:navigation | feature/foryou/api/build.gradle.kts:26 | project-dependency | api |
| config | :feature:interests:api | :core:navigation | build-logic/convention/src/main/kotlin/AndroidFeatureApiConventionPlugin.kt:29 | convention-dependency | api |
| config | :feature:bookmarks:api | :core:navigation | build-logic/convention/src/main/kotlin/AndroidFeatureApiConventionPlugin.kt:29 | convention-dependency | api |
| config | :feature:topic:api | :core:navigation | build-logic/convention/src/main/kotlin/AndroidFeatureApiConventionPlugin.kt:29 | convention-dependency | api |
| config | :feature:search:api | :core:navigation | build-logic/convention/src/main/kotlin/AndroidFeatureApiConventionPlugin.kt:29 | convention-dependency | api |
| dependency | :feature:search:api | :core:domain | feature/search/api/build.gradle.kts:26 | project-dependency | implementation |
| config | :feature:topic:api | :core:ui | build-logic/convention/src/main/kotlin/AndroidFeatureImplConventionPlugin.kt:38 | convention-dependency | implementation |
| config | :feature:topic:api | :core:designsystem | build-logic/convention/src/main/kotlin/AndroidFeatureImplConventionPlugin.kt:39 | convention-dependency | implementation |
| dependency | :feature:bookmarks:impl | :core:data | feature/bookmarks/impl/build.gradle.kts:27 | project-dependency | implementation |
| dependency | :feature:bookmarks:impl | :feature:bookmarks:api | feature/bookmarks/impl/build.gradle.kts:28 | project-dependency | implementation |
| dependency | :feature:bookmarks:impl | :feature:topic:api | feature/bookmarks/impl/build.gradle.kts:29 | project-dependency | implementation |
| tests | :feature:bookmarks:impl | :core:testing | feature/bookmarks/impl/build.gradle.kts:31 | test-dependency | testImplementation |
| tests | :feature:bookmarks:impl | :core:testing | feature/bookmarks/impl/build.gradle.kts:34 | android-test-dependency | androidTestImplementation |
| config | :feature:bookmarks:impl | :core:ui | build-logic/convention/src/main/kotlin/AndroidFeatureImplConventionPlugin.kt:38 | convention-dependency | implementation |
| config | :feature:bookmarks:impl | :core:designsystem | build-logic/convention/src/main/kotlin/AndroidFeatureImplConventionPlugin.kt:39 | convention-dependency | implementation |
| dependency | :feature:foryou:impl | :core:domain | feature/foryou/impl/build.gradle.kts:30 | project-dependency | implementation |
| dependency | :feature:foryou:impl | :core:notifications | feature/foryou/impl/build.gradle.kts:31 | project-dependency | implementation |
| dependency | :feature:foryou:impl | :feature:foryou:api | feature/foryou/impl/build.gradle.kts:32 | project-dependency | implementation |
| dependency | :feature:foryou:impl | :feature:topic:api | feature/foryou/impl/build.gradle.kts:33 | project-dependency | implementation |
| tests | :feature:foryou:impl | :core:testing | feature/foryou/impl/build.gradle.kts:38 | test-dependency | testImplementation |
| tests | :feature:foryou:impl | :core:screenshot-testing | feature/foryou/impl/build.gradle.kts:39 | test-dependency | testDemoImplementation |
| tests | :feature:foryou:impl | :core:testing | feature/foryou/impl/build.gradle.kts:42 | android-test-dependency | androidTestImplementation |
| config | :feature:foryou:impl | :core:ui | build-logic/convention/src/main/kotlin/AndroidFeatureImplConventionPlugin.kt:38 | convention-dependency | implementation |
| config | :feature:foryou:impl | :core:designsystem | build-logic/convention/src/main/kotlin/AndroidFeatureImplConventionPlugin.kt:39 | convention-dependency | implementation |
| dependency | :feature:interests:impl | :core:domain | feature/interests/impl/build.gradle.kts:28 | project-dependency | implementation |
| dependency | :feature:interests:impl | :feature:topic:api | feature/interests/impl/build.gradle.kts:29 | project-dependency | implementation |
| dependency | :feature:interests:impl | :feature:interests:api | feature/interests/impl/build.gradle.kts:30 | project-dependency | implementation |
| tests | :feature:interests:impl | :core:testing | feature/interests/impl/build.gradle.kts:37 | test-dependency | testImplementation |
| tests | :feature:interests:impl | :core:data-test | feature/interests/impl/build.gradle.kts:38 | test-dependency | testImplementation |
| tests | :feature:interests:impl | :ui-test-hilt-manifest | feature/interests/impl/build.gradle.kts:43 | test-dependency | testImplementation |
| tests | :feature:interests:impl | :feature:topic:impl | feature/interests/impl/build.gradle.kts:44 | test-dependency | testImplementation |
| tests | :feature:interests:impl | :core:testing | feature/interests/impl/build.gradle.kts:48 | android-test-dependency | androidTestImplementation |
| config | :feature:interests:impl | :core:ui | build-logic/convention/src/main/kotlin/AndroidFeatureImplConventionPlugin.kt:38 | convention-dependency | implementation |
| config | :feature:interests:impl | :core:designsystem | build-logic/convention/src/main/kotlin/AndroidFeatureImplConventionPlugin.kt:39 | convention-dependency | implementation |
| dependency | :feature:search:impl | :core:domain | feature/search/impl/build.gradle.kts:28 | project-dependency | implementation |
| dependency | :feature:search:impl | :feature:interests:api | feature/search/impl/build.gradle.kts:29 | project-dependency | implementation |
| dependency | :feature:search:impl | :feature:search:api | feature/search/impl/build.gradle.kts:30 | project-dependency | implementation |
| dependency | :feature:search:impl | :feature:topic:api | feature/search/impl/build.gradle.kts:31 | project-dependency | implementation |
| tests | :feature:search:impl | :core:testing | feature/search/impl/build.gradle.kts:33 | test-dependency | testImplementation |
| tests | :feature:search:impl | :core:testing | feature/search/impl/build.gradle.kts:36 | android-test-dependency | androidTestImplementation |
| config | :feature:search:impl | :core:ui | build-logic/convention/src/main/kotlin/AndroidFeatureImplConventionPlugin.kt:38 | convention-dependency | implementation |
| config | :feature:search:impl | :core:designsystem | build-logic/convention/src/main/kotlin/AndroidFeatureImplConventionPlugin.kt:39 | convention-dependency | implementation |
| dependency | :feature:settings:impl | :core:data | feature/settings/impl/build.gradle.kts:30 | project-dependency | implementation |
| tests | :feature:settings:impl | :core:testing | feature/settings/impl/build.gradle.kts:32 | test-dependency | testImplementation |
| config | :feature:settings:impl | :core:ui | build-logic/convention/src/main/kotlin/AndroidFeatureImplConventionPlugin.kt:38 | convention-dependency | implementation |
| config | :feature:settings:impl | :core:designsystem | build-logic/convention/src/main/kotlin/AndroidFeatureImplConventionPlugin.kt:39 | convention-dependency | implementation |
| dependency | :feature:topic:impl | :core:data | feature/topic/impl/build.gradle.kts:28 | project-dependency | implementation |
| dependency | :feature:topic:impl | :feature:topic:api | feature/topic/impl/build.gradle.kts:29 | project-dependency | implementation |
| tests | :feature:topic:impl | :core:testing | feature/topic/impl/build.gradle.kts:33 | test-dependency | testImplementation |
| tests | :feature:topic:impl | :core:testing | feature/topic/impl/build.gradle.kts:37 | android-test-dependency | androidTestImplementation |
| config | :feature:topic:impl | :core:ui | build-logic/convention/src/main/kotlin/AndroidFeatureImplConventionPlugin.kt:38 | convention-dependency | implementation |
| config | :feature:topic:impl | :core:designsystem | build-logic/convention/src/main/kotlin/AndroidFeatureImplConventionPlugin.kt:39 | convention-dependency | implementation |
| dependency | :sync:sync-test | :core:data | sync/sync-test/build.gradle.kts:27 | project-dependency | implementation |
| dependency | :sync:sync-test | :sync:work | sync/sync-test/build.gradle.kts:28 | project-dependency | implementation |
| dependency | :sync:work | :core:analytics | sync/work/build.gradle.kts:35 | project-dependency | implementation |
| dependency | :sync:work | :core:data | sync/work/build.gradle.kts:36 | project-dependency | implementation |
| dependency | :sync:work | :core:notifications | sync/work/build.gradle.kts:37 | project-dependency | implementation |
| tests | :sync:work | :core:testing | sync/work/build.gradle.kts:45 | android-test-dependency | androidTestImplementation |

## 8. External services and projects

| name | type | declared_in | url | used_by | registry |
| --- | --- | --- | --- | --- | --- |
| Now in Android backend | servizio o API | core/network/build.gradle.kts:56, core/network/build.gradle.kts:57 | BACKEND_URL of local.properties, default http://example.com | core/network/src/main/kotlin/com/google/samples/apps/nowinandroid/core/network/retrofit/RetrofitNiaNetwork.kt::RetrofitNiaNetwork |  |
|  | database | core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/di/DatabaseModule.kt:36 |  | core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/di/DatabaseModule.kt::providesNiaDatabase | sqlite |
|  | servizio o API | core/analytics/build.gradle.kts:30, build-logic/convention/src/main/kotlin/AndroidApplicationFirebaseConventionPlugin.kt:37 |  | core/analytics/src/prod/kotlin/com/google/samples/apps/nowinandroid/core/analytics/FirebaseAnalyticsHelper.kt::FirebaseAnalyticsHelper | firebase.analytics |
|  | servizio o API | sync/work/build.gradle.kts:39, sync/work/src/prod/AndroidManifest.xml:24 |  | sync/work/src/prod/kotlin/com/google/samples/apps/nowinandroid/sync/status/FirebaseSyncSubscriber.kt::FirebaseSyncSubscriber, sync/work/src/prod/kotlin/com/google/samples/apps/nowinandroid/sync/services/SyncNotificationsService.kt::SyncNotificationsService | firebase.messaging |
| Firebase Crashlytics | servizio o API | build-logic/convention/src/main/kotlin/AndroidApplicationFirebaseConventionPlugin.kt:32, build-logic/convention/src/main/kotlin/AndroidApplicationFirebaseConventionPlugin.kt:48 |  | app/build.gradle.kts:23 | firebase |
| Firebase Performance Monitoring | servizio o API | build-logic/convention/src/main/kotlin/AndroidApplicationFirebaseConventionPlugin.kt:31, build-logic/convention/src/main/kotlin/AndroidApplicationFirebaseConventionPlugin.kt:38 |  | app/build.gradle.kts:23 | firebase |
| Firebase Test Lab | servizio o API | kokoro/build.sh:66 |  | kokoro/build.sh:89 | firebase |
| Content websites | servizio o API | core/ui/src/main/kotlin/com/google/samples/apps/nowinandroid/core/ui/NewsFeed.kt:102, core/network/src/main/kotlin/com/google/samples/apps/nowinandroid/core/network/di/NetworkModule.kt:82 | the url and headerImageUrl of each news resource | core/ui/src/main/kotlin/com/google/samples/apps/nowinandroid/core/ui/NewsFeed.kt::launchCustomChromeTab, core/network/src/main/kotlin/com/google/samples/apps/nowinandroid/core/network/di/NetworkModule.kt::imageLoader |  |
|  | servizio o API | .github/workflows/Build.yaml:1, .github/workflows/NightlyBaselineProfiles.yaml:1, .github/workflows/Release.yml:1 |  | .github/workflows | github.actions |
|  | servizio o API | .github/workflows/Release.yml:65, .github/workflows/Build.yaml:73 |  | .github/workflows/Release.yml, .github/workflows/Build.yaml | github |
|  | servizio o API | .github/workflows/Build.yaml:171 |  | .github/workflows/Build.yaml | github.codeql |
|  | servizio o API | .github/workflows/Build.yaml:43 |  | .github/workflows/Build.yaml | develocity |
|  | servizio o API | .github/renovate.json:4 |  | .github/renovate.json | renovate |
| Kokoro | servizio o API | kokoro/presubmit.cfg:2, kokoro/continuous.cfg:2, kokoro/nightly.cfg:2 |  | kokoro/build.sh, kokoro/nightly.sh |  |

## 9. Entry points

### route

None.

### main

| module | declared_in | symbol | at | how |
| --- | --- | --- | --- | --- |
| :app | app/src/main/AndroidManifest.xml:32 | app/src/main/kotlin/com/google/samples/apps/nowinandroid/NiaApplication.kt::NiaApplication | app/src/main/kotlin/com/google/samples/apps/nowinandroid/NiaApplication.kt:34 | Hilt Application that starts the sync work and the image loader |
| :app | app/src/main/AndroidManifest.xml:44 | app/src/main/kotlin/com/google/samples/apps/nowinandroid/MainActivity.kt::MainActivity | app/src/main/kotlin/com/google/samples/apps/nowinandroid/MainActivity.kt:66 | MAIN/LAUNCHER activity, also the target of the https deep links |
| :app-nia-catalog | app-nia-catalog/src/main/AndroidManifest.xml:26 | app-nia-catalog/src/main/kotlin/com/google/samples/apps/niacatalog/NiaCatalogActivity.kt::NiaCatalogActivity | app-nia-catalog/src/main/kotlin/com/google/samples/apps/niacatalog/NiaCatalogActivity.kt:25 | launcher activity of the catalog |
| :ui-test-hilt-manifest | ui-test-hilt-manifest/src/main/AndroidManifest.xml:24 | ui-test-hilt-manifest/src/main/kotlin/com/google/samples/apps/nowinandroid/uitesthiltmanifest/HiltComponentActivity.kt::HiltComponentActivity | ui-test-hilt-manifest/src/main/kotlin/com/google/samples/apps/nowinandroid/uitesthiltmanifest/HiltComponentActivity.kt:27 | empty Hilt activity hosting Compose UI tests |
| :core:testing | app/build.gradle.kts:38 | core/testing/src/main/kotlin/com/google/samples/apps/nowinandroid/core/testing/NiaTestRunner.kt::NiaTestRunner | core/testing/src/main/kotlin/com/google/samples/apps/nowinandroid/core/testing/NiaTestRunner.kt:27 | instrumentation runner that boots HiltTestApplication |

### page

| module | title | navigation_route | rendered_by | at | view_model |
| --- | --- | --- | --- | --- | --- |
| :feature:foryou:impl | For you | ForYouNavKey | feature/foryou/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/foryou/impl/ForYouScreen.kt::ForYouScreen | feature/foryou/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/foryou/impl/navigation/ForYouEntryProvider.kt:29 | feature/foryou/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/foryou/impl/ForYouViewModel.kt::ForYouViewModel |
| :feature:bookmarks:impl | Saved | BookmarksNavKey | feature/bookmarks/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/bookmarks/impl/BookmarksScreen.kt::BookmarksScreen | feature/bookmarks/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/bookmarks/impl/navigation/BookmarksEntryProvider.kt:31 | feature/bookmarks/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/bookmarks/impl/BookmarksViewModel.kt::BookmarksViewModel |
| :feature:interests:impl | Interests | InterestsNavKey | feature/interests/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/interests/impl/InterestsScreen.kt::InterestsScreen | feature/interests/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/interests/impl/navigation/InterestsEntryProvider.kt:33 | feature/interests/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/interests/impl/InterestsViewModel.kt::InterestsViewModel |
| :feature:topic:impl | Topic (the topic's name) | TopicNavKey(id) | feature/topic/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/topic/impl/TopicScreen.kt::TopicScreen | feature/topic/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/topic/impl/navigation/TopicEntryProvider.kt:33 | feature/topic/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/topic/impl/TopicViewModel.kt::TopicViewModel |
| :feature:search:impl | Search | SearchNavKey | feature/search/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/search/impl/SearchScreen.kt::SearchScreen | feature/search/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/search/impl/navigation/SearchEntryProvider.kt:28 | feature/search/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/search/impl/SearchViewModel.kt::SearchViewModel |
| :feature:settings:impl | Settings | dialog shown by NiaApp, not a navigation key | feature/settings/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/settings/impl/SettingsDialog.kt::SettingsDialog | app/src/main/kotlin/com/google/samples/apps/nowinandroid/ui/NiaApp.kt:154 | feature/settings/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/settings/impl/SettingsViewModel.kt::SettingsViewModel |
| :app-nia-catalog | NiA Catalog |  | app-nia-catalog/src/main/kotlin/com/google/samples/apps/niacatalog/ui/Catalog.kt::NiaCatalog | app-nia-catalog/src/main/kotlin/com/google/samples/apps/niacatalog/NiaCatalogActivity.kt:31 |  |

### event

| module | declared_in | what | handler | at |
| --- | --- | --- | --- | --- |
| :app | core/notifications/src/main/kotlin/com/google/samples/apps/nowinandroid/core/notifications/SystemTrayNotifier.kt:50 | https deep link https://www.nowinandroid.apps.samples.google.com/foryou/{linkedNewsResourceId}, opened by the news notifications | app/src/main/kotlin/com/google/samples/apps/nowinandroid/MainActivity.kt::MainActivity | app/src/main/AndroidManifest.xml:58 |
| :sync:work | sync/work/src/prod/AndroidManifest.xml:21 | Firebase Cloud Messaging message from /topics/sync (prod flavor) | sync/work/src/prod/kotlin/com/google/samples/apps/nowinandroid/sync/services/SyncNotificationsService.kt::SyncNotificationsService | sync/work/src/prod/kotlin/com/google/samples/apps/nowinandroid/sync/services/SyncNotificationsService.kt:33 |

### job

| module | declared_in | what | handler | at |
| --- | --- | --- | --- | --- |
| :sync:work | app/src/main/kotlin/com/google/samples/apps/nowinandroid/NiaApplication.kt:47 | WorkManager unique work SyncWorkName (expedited, needs a network), enqueued at app start and on a sync request | sync/work/src/main/kotlin/com/google/samples/apps/nowinandroid/sync/workers/SyncWorker.kt::SyncWorker | sync/work/src/main/kotlin/com/google/samples/apps/nowinandroid/sync/initializers/SyncInitializer.kt:30 |

### scheduled

| module | what | at |
| --- | --- | --- |
| : | GitHub Actions nightly baseline profile generation, cron 42 4 * * * | .github/workflows/NightlyBaselineProfiles.yaml:6 |

### plugin

| module | what | symbol | at |
| --- | --- | --- | --- |
| :build-logic:convention | nowinandroid.android.application.compose | build-logic/convention/src/main/kotlin/AndroidApplicationComposeConventionPlugin.kt::AndroidApplicationComposeConventionPlugin | build-logic/convention/build.gradle.kts:62 |
| :build-logic:convention | nowinandroid.android.application | build-logic/convention/src/main/kotlin/AndroidApplicationConventionPlugin.kt::AndroidApplicationConventionPlugin | build-logic/convention/build.gradle.kts:66 |
| :build-logic:convention | nowinandroid.android.application.jacoco | build-logic/convention/src/main/kotlin/AndroidApplicationJacocoConventionPlugin.kt::AndroidApplicationJacocoConventionPlugin | build-logic/convention/build.gradle.kts:70 |
| :build-logic:convention | nowinandroid.android.library.compose | build-logic/convention/src/main/kotlin/AndroidLibraryComposeConventionPlugin.kt::AndroidLibraryComposeConventionPlugin | build-logic/convention/build.gradle.kts:74 |
| :build-logic:convention | nowinandroid.android.library | build-logic/convention/src/main/kotlin/AndroidLibraryConventionPlugin.kt::AndroidLibraryConventionPlugin | build-logic/convention/build.gradle.kts:78 |
| :build-logic:convention | nowinandroid.android.feature.impl | build-logic/convention/src/main/kotlin/AndroidFeatureImplConventionPlugin.kt::AndroidFeatureImplConventionPlugin | build-logic/convention/build.gradle.kts:82 |
| :build-logic:convention | nowinandroid.android.feature.api | build-logic/convention/src/main/kotlin/AndroidFeatureApiConventionPlugin.kt::AndroidFeatureApiConventionPlugin | build-logic/convention/build.gradle.kts:86 |
| :build-logic:convention | nowinandroid.android.library.jacoco | build-logic/convention/src/main/kotlin/AndroidLibraryJacocoConventionPlugin.kt::AndroidLibraryJacocoConventionPlugin | build-logic/convention/build.gradle.kts:90 |
| :build-logic:convention | nowinandroid.android.test | build-logic/convention/src/main/kotlin/AndroidTestConventionPlugin.kt::AndroidTestConventionPlugin | build-logic/convention/build.gradle.kts:94 |
| :build-logic:convention | nowinandroid.hilt | build-logic/convention/src/main/kotlin/HiltConventionPlugin.kt::HiltConventionPlugin | build-logic/convention/build.gradle.kts:98 |
| :build-logic:convention | nowinandroid.android.room | build-logic/convention/src/main/kotlin/AndroidRoomConventionPlugin.kt::AndroidRoomConventionPlugin | build-logic/convention/build.gradle.kts:102 |
| :build-logic:convention | nowinandroid.android.application.firebase | build-logic/convention/src/main/kotlin/AndroidApplicationFirebaseConventionPlugin.kt::AndroidApplicationFirebaseConventionPlugin | build-logic/convention/build.gradle.kts:106 |
| :build-logic:convention | nowinandroid.android.application.flavors | build-logic/convention/src/main/kotlin/AndroidApplicationFlavorsConventionPlugin.kt::AndroidApplicationFlavorsConventionPlugin | build-logic/convention/build.gradle.kts:110 |
| :build-logic:convention | nowinandroid.android.lint | build-logic/convention/src/main/kotlin/AndroidLintConventionPlugin.kt::AndroidLintConventionPlugin | build-logic/convention/build.gradle.kts:114 |
| :build-logic:convention | nowinandroid.jvm.library | build-logic/convention/src/main/kotlin/JvmLibraryConventionPlugin.kt::JvmLibraryConventionPlugin | build-logic/convention/build.gradle.kts:118 |
| :build-logic:convention | nowinandroid.root | build-logic/convention/src/main/kotlin/RootPlugin.kt::RootPlugin | build-logic/convention/build.gradle.kts:122 |
| :lint | Android Lint issue registry loaded by the lint runner | lint/src/main/kotlin/com/google/samples/apps/nowinandroid/lint/NiaIssueRegistry.kt::NiaIssueRegistry | lint/src/main/resources/META-INF/services/com.android.tools.lint.client.api.IssueRegistry:17 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
| GET | /topics | Now in Android backend | topics, optionally filtered by id | core/network/src/main/kotlin/com/google/samples/apps/nowinandroid/core/network/retrofit/RetrofitNiaNetwork.kt:40 | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstTopicsRepository.kt:60 |
| GET | /newsresources | Now in Android backend | news resources by id, in batches of 40 | core/network/src/main/kotlin/com/google/samples/apps/nowinandroid/core/network/retrofit/RetrofitNiaNetwork.kt:45 | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstNewsRepository.kt:104 |
| GET | /changelists/topics | Now in Android backend | topic change list after a version | core/network/src/main/kotlin/com/google/samples/apps/nowinandroid/core/network/retrofit/RetrofitNiaNetwork.kt:50 | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstTopicsRepository.kt:53 |
| GET | /changelists/newsresources | Now in Android backend | news change list after a version | core/network/src/main/kotlin/com/google/samples/apps/nowinandroid/core/network/retrofit/RetrofitNiaNetwork.kt:55 | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstNewsRepository.kt:72 |
|  |  | firebase.analytics | analytics event with parameters truncated to 40 and 100 characters | core/analytics/src/prod/kotlin/com/google/samples/apps/nowinandroid/core/analytics/FirebaseAnalyticsHelper.kt:31 | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:42, feature/search/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/search/impl/SearchViewModel.kt:109, sync/work/src/main/kotlin/com/google/samples/apps/nowinandroid/sync/workers/SyncWorker.kt:68 |
|  |  | firebase.messaging | subscription to the topic sync | sync/work/src/prod/kotlin/com/google/samples/apps/nowinandroid/sync/status/FirebaseSyncSubscriber.kt:32 | sync/work/src/main/kotlin/com/google/samples/apps/nowinandroid/sync/workers/SyncWorker.kt:70 |
|  |  | Content websites | article URL opened in a Chrome Custom Tab | core/ui/src/main/kotlin/com/google/samples/apps/nowinandroid/core/ui/NewsFeed.kt:102 | core/ui/src/main/kotlin/com/google/samples/apps/nowinandroid/core/ui/NewsFeed.kt:74, core/ui/src/main/kotlin/com/google/samples/apps/nowinandroid/core/ui/NewsResourceCardList.kt:60, feature/foryou/impl/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/foryou/impl/ForYouScreen.kt:473 |
|  |  | sqlite | opens or creates the Room database nia-database on the device | core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/di/DatabaseModule.kt:36 |  |
|  |  | Firebase Test Lab | instrumentation run of the demo debug APK with one test APK | kokoro/build.sh:66 | kokoro/build.sh:89 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| nia-database/news_resources | Room SQLite table | core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/model/NewsResourceEntity.kt:29, core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/NiaDatabase.kt:38 | entità | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstNewsRepository.kt:114, core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstNewsRepository.kt:77 | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstNewsRepository.kt:58, core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstNewsRepository.kt:84, core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/DefaultSearchContentsRepository.kt:71, core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/DefaultSearchContentsRepository.kt:50 |
| nia-database/news_resources_topics | Room SQLite cross-reference table | core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/model/NewsResourceTopicCrossRef.kt:28 | entità | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstNewsRepository.kt:119 | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstNewsRepository.kt:58 |
| nia-database/topics | Room SQLite table | core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/model/TopicEntity.kt:29 | entità | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstTopicsRepository.kt:61, core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstTopicsRepository.kt:58, core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstNewsRepository.kt:108 | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstTopicsRepository.kt:43, core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstTopicsRepository.kt:47, core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/DefaultSearchContentsRepository.kt:76, core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/DefaultSearchContentsRepository.kt:57 |
| nia-database/newsResourcesFts | Room FTS4 table | core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/model/NewsResourceFtsEntity.kt:26 | entità | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/DefaultSearchContentsRepository.kt:49 | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/DefaultSearchContentsRepository.kt:64, core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/DefaultSearchContentsRepository.kt:87 |
| nia-database/topicsFts | Room FTS4 table | core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/model/TopicFtsEntity.kt:26 | entità | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/DefaultSearchContentsRepository.kt:57 | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/DefaultSearchContentsRepository.kt:65, core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/DefaultSearchContentsRepository.kt:88 |
| nia-database/recentSearchQueries | Room SQLite table | core/database/src/main/kotlin/com/google/samples/apps/nowinandroid/core/database/model/RecentSearchQueryEntity.kt:28 | entità | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/DefaultRecentSearchRepository.kt:32, core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/DefaultRecentSearchRepository.kt:45 | core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/DefaultRecentSearchRepository.kt:41 |
| user_preferences.pb/UserPreferences | Proto DataStore file in the app's files directory | core/datastore/src/main/kotlin/com/google/samples/apps/nowinandroid/core/datastore/di/DataStoreModule.kt:57, core/datastore-proto/src/main/proto/com/google/samples/apps/nowinandroid/data/user_preferences.proto | entità | core/datastore/src/main/kotlin/com/google/samples/apps/nowinandroid/core/datastore/NiaPreferencesDataSource.kt:64, core/datastore/src/main/kotlin/com/google/samples/apps/nowinandroid/core/datastore/NiaPreferencesDataSource.kt:169, core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:41, core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:46, core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:54, core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:57, core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:72, core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstNewsRepository.kt:99, sync/work/src/main/kotlin/com/google/samples/apps/nowinandroid/sync/workers/SyncWorker.kt:94 | core/datastore/src/main/kotlin/com/google/samples/apps/nowinandroid/core/datastore/NiaPreferencesDataSource.kt:32, core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstUserDataRepository.kt:34, core/data/src/main/kotlin/com/google/samples/apps/nowinandroid/core/data/repository/OfflineFirstNewsRepository.kt:79, sync/work/src/main/kotlin/com/google/samples/apps/nowinandroid/sync/workers/SyncWorker.kt:90 |
| WorkManager/SyncWorkName | WorkManager unique one-time work, policy KEEP | sync/work/src/main/kotlin/com/google/samples/apps/nowinandroid/sync/initializers/SyncInitializer.kt:40 | coda | sync/work/src/main/kotlin/com/google/samples/apps/nowinandroid/sync/initializers/SyncInitializer.kt:30, sync/work/src/main/kotlin/com/google/samples/apps/nowinandroid/sync/status/WorkManagerSyncManager.kt:47 | sync/work/src/main/kotlin/com/google/samples/apps/nowinandroid/sync/status/WorkManagerSyncManager.kt:40, sync/work/src/main/kotlin/com/google/samples/apps/nowinandroid/sync/workers/SyncWorker.kt:66 |

## 13. Configuration

| kind | declared_in | key | reads | value | note |
| --- | --- | --- | --- | --- | --- |
| key of the untracked local.properties at the root, turned into BuildConfig.BACKEND_URL | core/network/build.gradle.kts:56 | BACKEND_URL | core/network/src/main/kotlin/com/google/samples/apps/nowinandroid/core/network/retrofit/RetrofitNiaNetwork.kt:61 | http://example.com when local.properties or the key is missing |  |
| Gradle property | app/build.gradle.kts:46 | minifyWithR8 | app/build.gradle.kts:47 | yes | CI passes -PminifyWithR8=false |
| Gradle property | build-logic/convention/src/main/kotlin/com/google/samples/apps/nowinandroid/KotlinAndroid.kt:80 | warningsAsErrors | build-logic/convention/src/main/kotlin/com/google/samples/apps/nowinandroid/KotlinAndroid.kt:89 | no |  |
| Gradle property | build-logic/convention/src/main/kotlin/com/google/samples/apps/nowinandroid/AndroidCompose.kt:55 | enableComposeCompilerMetrics |  |  |  |
| Gradle property | build-logic/convention/src/main/kotlin/com/google/samples/apps/nowinandroid/AndroidCompose.kt:59 | enableComposeCompilerReports |  |  |  |
| Gradle property of the module-graph task | build-logic/convention/src/main/kotlin/com/google/samples/apps/nowinandroid/Graph.kt:57 | graph.ignoredProjects |  |  |  |
| Gradle property of the module-graph task | build-logic/convention/src/main/kotlin/com/google/samples/apps/nowinandroid/Graph.kt:61 | graph.supportedConfigurations |  |  |  |
| Gradle property read by the Roborazzi plugin | gradle.properties:60 | roborazzi.test.verify |  | yes |  |
| file of Compose stability rules | build-logic/convention/src/main/kotlin/com/google/samples/apps/nowinandroid/AndroidCompose.kt:65 | compose_compiler_config.conf |  |  |  |
| product flavors of every Android module | build-logic/convention/src/main/kotlin/com/google/samples/apps/nowinandroid/NiaFlavor.kt:35, build-logic/convention/src/main/kotlin/com/google/samples/apps/nowinandroid/NiaFlavor.kt:36 | contentType flavors demo and prod | build-logic/convention/src/main/kotlin/AndroidLibraryConventionPlugin.kt:44 |  |  |
| Firebase configuration read by the google-services Gradle plugin; committed with api_key values that were not read | build-logic/convention/src/main/kotlin/AndroidApplicationFirebaseConventionPlugin.kt:30 | app/google-services.json |  |  |  |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | also_in | in_daodan | before | needs | whole_system | note | runner | scope | targets | evidence | surface | shell | from_docs | configured_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | : |  | . | cp, .github/ci-gradle.properties, ~/.gradle/gradle.properties | ci | dichiarato | .github/workflows/Build.yaml:31 | cp .github/ci-gradle.properties ~/.gradle/gradle.properties | Installs the CI Gradle properties (no daemon, configuration cache, isolated projects, three workers) as the user's Gradle properties. | .github/workflows/Build.yaml:223, .github/workflows/Release.yml:28, .github/workflows/NightlyBaselineProfiles.yaml:31 | not measured | `[{"root": ".", "argv": ["mkdir", "-p", "~/.gradle"], "declared_in": ".github/workflows/Build.yaml:31"}]` |  |  |  |  |  |  |  |  |  |  |  |
| prepares | : |  | . | sdkmanager, --licenses | ci | dichiarato | .github/workflows/Release.yml:48 | yes \| sdkmanager --licenses \|\| true | Accepts the Android SDK licences before the managed-device and release builds. | .github/workflows/NightlyBaselineProfiles.yaml:51 | not measured |  | `{"tools": [{"name": "android-actions/setup-android@v3", "at": ".github/workflows/Release.yml:45"}]}` |  |  |  |  |  |  |  |  |  |  |
| prepares | :benchmarks |  | . | ./gradlew, :benchmarks:pixel6Api33Setup, --info, -Pandroid.experimental.testOptions.managedDevices.emulator.showKernelLogging=true, -Pandroid.testoptions.manageddevices.emulator.gpu="swiftshader_indirect" | ci | dichiarato | .github/workflows/Release.yml:51 | :benchmarks:pixel6Api33Setup | Downloads the system image and creates the Gradle managed device pixel6Api33 (Pixel 6, API 33, aosp) used to generate baseline profiles. | .github/workflows/NightlyBaselineProfiles.yaml:57 | not measured |  | `{"tools": [{"name": "android-actions/setup-android@v3", "at": ".github/workflows/Release.yml:45"}, {"name": "KVM", "at": ".github/workflows/Release.yml:16"}]}` |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | ./gradlew, recordRoborazziDemoDebug | ci | dichiarato | .github/workflows/Build.yaml:122 | ./gradlew recordRoborazziDemoDebug | Records new reference screenshots of every Roborazzi test of the demoDebug variant; README.md:115 tells to run it before the local tests on a non-Linux machine. |  | not measured |  |  | yes | In CI it runs only on a pull request whose screenshot verification failed, and the new PNG files are auto-committed. |  |  |  |  |  |  |  |  |
| prepares | : |  | . | ${ANDROID_HOME}/tools/bin/sdkmanager, build-tools;30.0.3 | project | dichiarato | kokoro/build.sh:33 | sdkmanager "build-tools;30.0.3" | Installs Android build-tools 30.0.3 on the Kokoro machine. |  | not measured |  | `{"env": [{"name": "ANDROID_HOME", "at": "kokoro/build.sh:31"}]}` |  |  |  |  |  |  |  |  |  |  |
| prepares | : |  | . | sudo, apt-get, install, -y, openjdk-17-jdk | project | dichiarato | kokoro/build.sh:40 | sudo apt-get install -y openjdk-17-jdk | Installs JDK 17 on the Kokoro machine. |  | not measured | `[{"root": ".", "argv": ["sudo", "apt-get", "update"], "declared_in": "kokoro/build.sh:39"}]` |  |  |  |  |  |  |  |  |  |  |  |
| tests |  |  | . | ./gradlew, testDemoDebug, :lint:test | ci | dichiarato | .github/workflows/Build.yaml:134 | ./gradlew testDemoDebug :lint:test | Runs the JVM unit tests of the demoDebug variant in every module, and the tests of the custom lint checks. |  | not measured | `[{"root": ".", "argv": ["mkdir", "-p", "~/.gradle"], "declared_in": ".github/workflows/Build.yaml:31"}, {"root": ".", "argv": ["cp", ".github/ci-gradle.properties", "~/.gradle/gradle.properties"], "declared_in": ".github/workflows/Build.yaml:31"}, {"root": ".", "argv": ["./gradlew", "verifyRoborazziDemoDebug"], "declared_in": ".github/workflows/Build.yaml:106"}]` | `{"tools": [{"name": "actions/setup-java@v5 (zulu 21)", "at": ".github/workflows/Build.yaml:34"}, {"name": "gradle/actions/setup-gradle@v4", "at": ".github/workflows/Build.yaml:40"}]}` | yes | Covers the test source sets of :app (testDemo), :core:data, :core:datastore, :core:designsystem, :core:domain, :core:navigation, :core:network, the six feature impl modules and :lint. The JVM module :core:common has only a test task, not testDemoDebugUnitTest, so this command does not run its tests (see its own entry). README.md:114 documents testDemoDebug and warns against ./gradlew test (README.md:119). | junit4 (Gradle unit test tasks, with Robolectric and Roborazzi) | unit | :app, :core:data, :core:datastore, :core:designsystem, :core:domain, :core:navigation, :core:network, :feature:foryou:impl, :feature:interests:impl, :feature:bookmarks:impl, :feature:topic:impl, :feature:search:impl, :feature:settings:impl, :lint |  |  |  |  |  |
| tests | :core:common |  | . | ./gradlew, :core:common:test | convention | dichiarato | core/common/build.gradle.kts:17 | alias(libs.plugins.nowinandroid.jvm.library) | Runs the JVM unit test of the Result wrapper of :core:common, a Kotlin JVM library without Android variants. |  | not measured |  |  |  | Gradle's test task of the Kotlin JVM plugin applied by JvmLibraryConventionPlugin.kt:28; the CI's testDemoDebug does not reach it, ./gradlew check (tools/pre-push:91) and build (kokoro/build.sh:47) do. | junit4 | unit |  | core/common/src/test/kotlin/com/google/samples/apps/nowinandroid/core/common/result/ResultKtTest.kt |  |  |  |  |
| tests |  |  | . | ./gradlew, verifyRoborazziDemoDebug | ci | dichiarato | .github/workflows/Build.yaml:106 | ./gradlew verifyRoborazziDemoDebug | Renders the screenshot tests of :app, :core:designsystem and :feature:foryou:impl on the JVM and compares them with the committed PNG files. |  | not measured | `[{"root": ".", "argv": ["mkdir", "-p", "~/.gradle"], "declared_in": ".github/workflows/Build.yaml:31"}, {"root": ".", "argv": ["cp", ".github/ci-gradle.properties", "~/.gradle/gradle.properties"], "declared_in": ".github/workflows/Build.yaml:31"}]` |  | yes | No device: Robolectric renders the Compose UI. The committed screenshots are recorded on Linux (README.md:144). | roborazzi (Robolectric) | ui |  |  |  |  |  |  |
| tests |  | Android app | . | ./gradlew, connectedDemoDebugAndroidTest, --daemon | ci | dichiarato | .github/workflows/Build.yaml:247 | ./gradlew connectedDemoDebugAndroidTest --daemon | Builds and runs the instrumented tests of the demoDebug variant on a connected emulator. |  | not measured | `[{"root": ".", "argv": ["mkdir", "-p", "~/.gradle"], "declared_in": ".github/workflows/Build.yaml:223"}, {"root": ".", "argv": ["cp", ".github/ci-gradle.properties", "~/.gradle/gradle.properties"], "declared_in": ".github/workflows/Build.yaml:223"}]` | `{"tools": [{"name": "reactivecircus/android-emulator-runner@v2 (API 26 and 34, x86_64)", "at": ".github/workflows/Build.yaml:240"}, {"name": "KVM", "at": ".github/workflows/Build.yaml:212"}, {"name": "actions/setup-java@v5 (zulu 21)", "at": ".github/workflows/Build.yaml:226"}]}` | yes | Covers the androidTest source sets of :app, :core:database, :core:ui, the six feature impl modules and :sync:work. README.md:116 documents the same task. | androidx.test AndroidJUnitRunner (NiaTestRunner in :app and :sync:work) | ui | :app, :core:database, :core:ui, :sync:work, :feature:foryou:impl, :feature:interests:impl, :feature:bookmarks:impl, :feature:topic:impl, :feature:search:impl, :feature:settings:impl |  | android |  |  |  |
| tests |  |  | . | ./gradlew, check | project | dichiarato | tools/pre-push:91 | ./gradlew check | Git pre-push hook that runs every check before a push of refs/for/ (Gerrit) branches. |  | not measured |  |  | yes | tools/setup.sh:13 installs the hook; it runs only for pushes to refs/for/*. | gradle check (unit tests, lint and Spotless) | unit |  |  |  |  |  |  |
| tests | :app | Android app | . | gcloud, firebase, test, android, run, --type, instrumentation, --app, app/build/outputs/apk/demo/debug/app-demo-debug.apk, --test, $testApk, --device-ids, $deviceIds, --os-version-ids, $osVersionIds, --locales, en, --timeout, 300 | project | dichiarato | kokoro/build.sh:66 | gcloud firebase test android run | Runs the demo debug app with each test APK on Firebase Test Lab devices, three tries per APK, in parallel. |  | not measured | `[{"root": ".", "argv": ["./gradlew", "\"${GRADLE_FLAGS[@]}\"", "build"], "declared_in": "kokoro/build.sh:47"}, {"root": ".", "argv": ["./gradlew", "assembleAndroidTest"], "declared_in": "kokoro/build.sh:50"}, {"root": ".", "argv": ["./gradlew", "assembleDebug"], "declared_in": "kokoro/build.sh:51"}, {"root": ".", "argv": ["./gradlew", "-q", "demoDebugPrintTestApk"], "declared_in": "kokoro/build.sh:82"}]` | `{"env": [{"name": "KOKORO_ARTIFACTS_DIR", "at": "kokoro/build.sh:36"}], "tools": [{"name": "gcloud with a Firebase project", "at": "kokoro/build.sh:66"}]}` |  | $deviceIds and $osVersionIds are the script's arguments with defaults Nexus5,Pixel2,Pixel3,Nexus9 and 27,30 (kokoro/build.sh:22-23); kokoro/nightly.sh:29 passes other devices. $testApk comes from demoDebugPrintTestApk. | Firebase Test Lab instrumentation | ui |  |  | android | yes |  |  |
| builds | :app |  | . | ./gradlew, :app:assemble, -PminifyWithR8=false | ci | dichiarato | .github/workflows/Build.yaml:137 | ./gradlew :app:assemble -PminifyWithR8=false | Builds the APKs of every flavor and build type of the app, without R8 minification. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | :app |  | . | ./gradlew, :app:assembleDemoRelease, -Pandroid.testInstrumentationRunnerArguments.androidx.benchmark.enabledRules=BaselineProfile, -Pandroid.testoptions.manageddevices.emulator.gpu="swiftshader_indirect", -Pandroid.experimental.testOptions.managedDevices.emulator.showKernelLogging=true, -Pandroid.experimental.androidTest.numManagedDeviceShards=1, -Pandroid.experimental.testOptions.managedDevices.maxConcurrentDevices=1 | ci | dichiarato | .github/workflows/Release.yml:57 | ./gradlew :app:assembleDemoRelease | Builds the demo release APK, generating its baseline profile on the managed device first; the release workflow then uploads it to a draft GitHub release. |  | not measured | `[{"root": ".", "argv": ["sdkmanager", "--licenses"], "declared_in": ".github/workflows/Release.yml:48"}, {"root": ".", "argv": ["./gradlew", ":benchmarks:pixel6Api33Setup", "--info", "-Pandroid.experimental.testOptions.managedDevices.emulator.showKernelLogging=true", "-Pandroid.testoptions.manageddevices.emulator.gpu=\"swiftshader_indirect\""], "declared_in": ".github/workflows/Release.yml:51"}]` | `{"tools": [{"name": "actions/setup-java@v5 (zulu 17)", "at": ".github/workflows/Release.yml:31"}, {"name": "KVM", "at": ".github/workflows/Release.yml:16"}]}` |  |  |  |  |  |  |  |  |  |  |
| builds | :app |  | . | ./gradlew, :app:assemble, -Pandroid.testInstrumentationRunnerArguments.androidx.benchmark.enabledRules=baselineprofile, -Pandroid.testoptions.manageddevices.emulator.gpu="swiftshader_indirect", -Pandroid.experimental.testOptions.managedDevices.emulator.showKernelLogging=true | ci | dichiarato | .github/workflows/NightlyBaselineProfiles.yaml:63 | ./gradlew :app:assemble | Nightly build of every app variant with baseline profiles generated on the managed device. |  | not measured | `[{"root": ".", "argv": ["./gradlew", ":build-logic:convention:check"], "declared_in": ".github/workflows/NightlyBaselineProfiles.yaml:54"}, {"root": ".", "argv": ["./gradlew", ":benchmarks:pixel6Api33Setup", "--info", "-Pandroid.experimental.testOptions.managedDevices.emulator.showKernelLogging=true", "-Pandroid.testoptions.manageddevices.emulator.gpu=\"swiftshader_indirect\""], "declared_in": ".github/workflows/NightlyBaselineProfiles.yaml:57"}]` |  |  |  |  |  |  |  |  |  |  |  |
| builds | :app |  | . | $DIR/gradlew, :app:clean, :app:assembleProdRelease, :app:bundleProdRelease, ${GRADLE_PARAMS} | project | dichiarato | build_android_release.sh:40 | :app:assembleProdRelease :app:bundleProdRelease | Builds the prod release APK and app bundle with the private Firebase configuration and backend URL, and copies them and the R8 mapping to DIST_DIR. |  | not measured | `[{"root": ".", "argv": ["cp", "$DIR/../nowinandroid-prebuilts/google-services.json", "$DIR/app"], "declared_in": "build_android_release.sh:31"}, {"root": ".", "argv": ["cp", "$DIR/../nowinandroid-prebuilts/local.properties", "$DIR"], "declared_in": "build_android_release.sh:34"}]` | `{"env": [{"name": "DIST_DIR", "at": "build_android_release.sh:44"}, {"name": "JAVA_HOME", "at": "build_android_release.sh:24"}, {"name": "ANDROID_HOME", "at": "build_android_release.sh:27"}], "files": [{"name": "../nowinandroid-prebuilts/google-services.json", "at": "build_android_release.sh:31"}, {"name": "../nowinandroid-prebuilts/local.properties", "at": "build_android_release.sh:34"}]}` |  | GRADLE_PARAMS is " --stacktrace -Puse-google-services" (build_android_release.sh:39); no build file reads use-google-services. |  |  |  |  |  | yes |  |  |
| builds |  |  | . | ./gradlew, "${GRADLE_FLAGS[@]}", build | project | dichiarato | kokoro/build.sh:47 | build | Kokoro build: assembles every module and runs its checks, with --debug --stacktrace when GRADLE_DEBUG is set. |  | not measured |  | `{"env": [{"name": "GRADLE_DEBUG", "at": "kokoro/build.sh:26"}, {"name": "KOKORO_ARTIFACTS_DIR", "at": "kokoro/build.sh:36"}, {"name": "JAVA_HOME", "at": "kokoro/build.sh:45"}]}` | yes |  |  |  |  |  |  | yes |  |  |
| builds |  |  | . | ./gradlew, assembleAndroidTest | project | dichiarato | kokoro/build.sh:50 | ./gradlew assembleAndroidTest | Builds the instrumented test APKs of every module for Firebase Test Lab. |  | not measured |  |  | yes |  |  |  |  |  |  |  |  |  |
| builds |  |  | . | ./gradlew, assembleDebug | project | dichiarato | kokoro/build.sh:51 | ./gradlew assembleDebug | Builds the debug APKs, among them app-demo-debug.apk used by Firebase Test Lab. |  | not measured |  |  | yes |  |  |  |  |  |  |  |  |  |
| builds |  |  | . | ./gradlew, assembleRelease, -PenableComposeCompilerMetrics=true, -PenableComposeCompilerReports=true | project | dichiarato | README.md:196 | ./gradlew assembleRelease -PenableComposeCompilerMetrics=true | Release build that also writes the Compose compiler metrics and reports. |  | not measured |  |  | yes |  |  |  |  |  |  |  | yes | build-logic/convention/src/main/kotlin/com/google/samples/apps/nowinandroid/AndroidCompose.kt:55 |
| builds | :core:analytics |  | . | ./gradlew, :core:analytics:assemble | convention | dichiarato | settings.gradle.kts:51 | include(":core:analytics") | Compiles and packages the :core:analytics library, which has no tests. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | :core:datastore-proto |  | . | ./gradlew, :core:datastore-proto:assemble | convention | dichiarato | settings.gradle.kts:57 | include(":core:datastore-proto") | Compiles and packages the :core:datastore-proto library, which has no tests. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | :core:model |  | . | ./gradlew, :core:model:assemble | convention | dichiarato | settings.gradle.kts:61 | include(":core:model") | Compiles and packages the :core:model library, which has no tests. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | :core:notifications |  | . | ./gradlew, :core:notifications:assemble | convention | dichiarato | settings.gradle.kts:64 | include(":core:notifications") | Compiles and packages the :core:notifications library, which has no tests. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | :feature:foryou:api |  | . | ./gradlew, :feature:foryou:api:assemble | convention | dichiarato | settings.gradle.kts:69 | include(":feature:foryou:api") | Compiles and packages the :feature:foryou:api library, which has no tests. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | :feature:interests:api |  | . | ./gradlew, :feature:interests:api:assemble | convention | dichiarato | settings.gradle.kts:71 | include(":feature:interests:api") | Compiles and packages the :feature:interests:api library, which has no tests. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | :feature:bookmarks:api |  | . | ./gradlew, :feature:bookmarks:api:assemble | convention | dichiarato | settings.gradle.kts:73 | include(":feature:bookmarks:api") | Compiles and packages the :feature:bookmarks:api library, which has no tests. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | :feature:topic:api |  | . | ./gradlew, :feature:topic:api:assemble | convention | dichiarato | settings.gradle.kts:75 | include(":feature:topic:api") | Compiles and packages the :feature:topic:api library, which has no tests. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | :feature:search:api |  | . | ./gradlew, :feature:search:api:assemble | convention | dichiarato | settings.gradle.kts:77 | include(":feature:search:api") | Compiles and packages the :feature:search:api library, which has no tests. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | :build-logic:convention |  | . | ./gradlew, :build-logic:convention:assemble | convention | dichiarato | build-logic/settings.gradle.kts:43 | include(":convention") | Compiles and packages the convention plugins of the included build, which have no tests. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | before | rests_on | needs | note | in_daodan | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | :app | Android app | . | adb, shell, am, start, -n, com.google.samples.apps.nowinandroid.demo.debug/com.google.samples.apps.nowinandroid.MainActivity | proposal | proposto | Installs and launches the demo debug app, which reads its content from the bundled JSON assets; every screen (For you, Saved, Interests, Topic page, Search, Settings) is reached inside it. | README.md says to run the demoDebug variant of app from Android Studio; outside the IDE that is AGP's install task for the variant and an am start of the launcher activity, whose id gets the .demo and .debug suffixes. | android | `[{"root": ".", "argv": ["./gradlew", ":app:installDemoDebug"]}]` | app/build.gradle.kts:33, build-logic/convention/src/main/kotlin/com/google/samples/apps/nowinandroid/NiaFlavor.kt:35, build-logic/convention/src/main/kotlin/com/google/samples/apps/nowinandroid/NiaBuildType.kt:23, app/build.gradle.kts:43, app/src/main/AndroidManifest.xml:44, README.md:39 | `{"tools": [{"name": "Android SDK platform-tools (adb) and a device or emulator", "at": "build-logic/convention/src/main/kotlin/AndroidApplicationConventionPlugin.kt:38"}]}` | The prod flavor needs BACKEND_URL in local.properties and a backend that is not public (README.md:39). | not measured |  |
| starts |  | Android app | . | adb, shell, am, start, -n, com.google.samples.apps.nowinandroid.demo.debug/com.google.samples.apps.nowinandroid.MainActivity | proposal | proposto | Installs and launches the demo debug app as the whole system; the catalog app is a separate developer tool. | No file starts the system together; the whole runnable system is the demo debug app, which runs in one process on the device with its own Room database and bundled demo data, because the prod backend is outside the repository. | android | `[{"root": ".", "argv": ["./gradlew", ":app:installDemoDebug"]}]` | app/build.gradle.kts:33, build-logic/convention/src/main/kotlin/com/google/samples/apps/nowinandroid/NiaFlavor.kt:35, build-logic/convention/src/main/kotlin/com/google/samples/apps/nowinandroid/NiaBuildType.kt:23, core/network/src/demo/kotlin/com/google/samples/apps/nowinandroid/core/network/di/FlavoredNetworkModule.kt:31, README.md:39 |  |  | not measured | yes |
| starts | :app-nia-catalog | UI catalog app | . | adb, shell, am, start, -n, com.google.samples.apps.niacatalog/com.google.samples.apps.niacatalog.NiaCatalogActivity | proposal | proposto | Installs and launches the NiA Catalog app with the design-system components. | The catalog is a standalone application module without flavors (missingDimensionStrategy picks demo) and without an id suffix; AGP's installDebug and an am start of its launcher activity run it. | android | `[{"root": ".", "argv": ["./gradlew", ":app-nia-catalog:installDebug"]}]` | app-nia-catalog/build.gradle.kts:41, app-nia-catalog/build.gradle.kts:47, app-nia-catalog/src/main/AndroidManifest.xml:26, app-nia-catalog/README.md |  |  | not measured |  |
| debug | :app | Android app | . | adb, shell, am, start, -D, -n, com.google.samples.apps.nowinandroid.demo.debug/com.google.samples.apps.nowinandroid.MainActivity | proposal | proposto | Starts the demo debug app waiting for a JDWP debugger. | Android apps are debugged over JDWP; am start -D starts the debuggable demoDebug app and waits for a debugger (Android Studio or jdb through adb forward). | android | `[{"root": ".", "argv": ["./gradlew", ":app:installDemoDebug"]}]` | app/build.gradle.kts:33, app/build.gradle.kts:43, app/src/main/AndroidManifest.xml:44 |  |  | not measured |  |
| debug | :app-nia-catalog | UI catalog app | . | adb, shell, am, start, -D, -n, com.google.samples.apps.niacatalog/com.google.samples.apps.niacatalog.NiaCatalogActivity | proposal | proposto | Starts the catalog app waiting for a JDWP debugger. | Same JDWP convention as the app: the debug build type is debuggable and am start -D waits for a debugger. | android | `[{"root": ".", "argv": ["./gradlew", ":app-nia-catalog:installDebug"]}]` | app-nia-catalog/build.gradle.kts:41, app-nia-catalog/src/main/AndroidManifest.xml:26 |  |  | not measured |  |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BACKEND_URL | Key of the untracked local.properties (not a process variable) that becomes BuildConfig.BACKEND_URL, the base URL of the prod network data source. | no | :core:network | builds | core/network/build.gradle.kts:56 | no | content from the prod backend | core/network/build.gradle.kts:57 | `[{"where": "script", "at": "build_android_release.sh:34", "how": "reference"}]` |
| ANDROID_HOME | Location of the Android SDK. | no | : | prepares, builds, tests, release | kokoro/build.sh:33, build_android_release.sh:28 | yes |  |  | `[{"where": "script", "at": "kokoro/build.sh:31", "how": "literal"}, {"where": "script", "at": "build_android_release.sh:27", "how": "literal"}]` |
| JAVA_HOME | JDK used by Gradle in the Kokoro and release scripts. | no | : | builds, tests, release | build_android_release.sh:25 | yes |  |  | `[{"where": "script", "at": "kokoro/build.sh:45", "how": "literal"}, {"where": "script", "at": "build_android_release.sh:24", "how": "literal"}]` |
| DIST_DIR | Folder where the release script copies the prod APK, bundle and mapping; given by the caller of the script. | no | :app | release | build_android_release.sh:44, build_android_release.sh:46, build_android_release.sh:48 | yes |  |  |  |
| KOKORO_ARTIFACTS_DIR | Checkout folder given by the Kokoro runner. | no | : | builds, tests | kokoro/build.sh:36, kokoro/nightly.sh:29 | yes |  |  |  |
| GRADLE_DEBUG | When set, the Kokoro build runs Gradle with --debug --stacktrace. | no | : | builds | kokoro/build.sh:26 | no | Gradle --debug --stacktrace output |  |  |
| GRADLE_ENCRYPTION_KEY | Key with which gradle/actions/setup-gradle encrypts the cached configuration cache. | yes |  | builds, tests, release | .github/workflows/Build.yaml:42, .github/workflows/Build.yaml:234, .github/workflows/NightlyBaselineProfiles.yaml:42, .github/workflows/Release.yml:39 | no | encrypted Gradle configuration cache in the CI cache |  | `[{"where": "ci", "at": ".github/workflows/Build.yaml:42", "how": "secret"}]` |
| GITHUB_TOKEN | Token of the workflow run that creates the draft release, uploads the APK and posts the coverage report. | yes |  | release, tests | .github/workflows/Release.yml:67, .github/workflows/Release.yml:77, .github/workflows/Build.yaml:276 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/Release.yml:67", "how": "secret"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The intermediate Gradle projects :core, :feature, :feature:* and :sync | settings.gradle.kts creates them by including their children; they have no build file and no code, so they are packages of the toolchain without a node of their own (their folders are owned by the nodes of their children) |
| The code and API contract of the Now in Android backend | the server is outside the repository; only its four GET routes are known from RetrofitNiaNetwork.kt, and README.md:39 says it is not public |
| Who publishes the Firebase Cloud Messaging messages on /topics/sync | the sender is outside the repository (presumably the backend); the app only subscribes and reacts |
| The sync notification shown while the sync worker runs in the foreground | SyncWorkHelpers.kt builds it for getForegroundInfo; it is a side effect of the expedited work, not modelled as a flow |
| The Roborazzi screenshot tests, Jacoco coverage, Spotless, Dependency Guard, badging and module-graph tasks | they are steps of the Pull request checks flow folded into its arrows to Build logic and Android app, not separate flows |
| .run/Generate Demo Baseline Profile.run.xml | it runs :benchmark:pixel6Api31atdDemoBenchmarkAndroidTest; Gradle's name abbreviation resolves :benchmark to :benchmarks, but no managed device pixel6Api31atd exists at this commit (GradleManagedDevices.kt:30-32 declares pixel4api30aospatd, pixel6api31aosp and pixelcapi30aospatd, benchmarks/build.gradle.kts:49 adds pixel6Api33) |
| The Renovate configuration local>android/.github:renovate-config | it lives in another repository, outside the checkout |
| feature/foryou/src/test/screenshots/ | screenshots under the intermediate project :feature:foryou, which has no build file; no test writes or reads them at this commit |
| docs/, the README files and .idea/ | documentation and IDE settings, not parts of the running system |

### Of the graph

| what | class |
| --- | --- |
| the Hilt bindings of the network, analytics, notifier and sync subscriber change with the flavor source sets (demo and prod); the graph cites both, but which runs depends on the variant built | build_variant |
| the four GET routes of the backend have no provider in the repository: they are external calls, not routes | no_provider_in_repository |
| every Android module gets its compileSdk 37, minSdk 24, Java 11 target, flavors, managed devices and dependencies (Hilt, desugaring, junit, kotlin-test, tracing) from the convention plugins; only :app carries the SDK toolchain here | computed_by_build_logic |
| the unit and instrumented test classes (about 60 files under src/test, src/testDemo and src/androidTest) are not listed as entry points | not_enumerated |
| the benchmark and baseline profile tests of :benchmarks (11 classes) are not listed as entry points | not_enumerated |
| Coil loads header images and topic icons from URLs carried by the content data; the hosts are not named in the repository | dynamic_url |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | The app has no sign-in | No screen, route or module checks an identity; the reader is anonymous and all user data stays on the device. | no_login |
|  | :core:database, :core:ui and :sync:work have only instrumented tests | Their only test source set is src/androidTest. | no_unit_tests |
| : | ./gradlew spotlessCheck (Build.yaml:51), ./gradlew dependencyGuard (Build.yaml:56), ./gradlew dependencyGuardBaseline (Build.yaml:70), ./gradlew graphUpdate (Build.yaml:81), ./gradlew :app:lintProdRelease :app-nia-catalog:lintRelease :lint:lint (Build.yaml:160), ./gradlew :app:checkProdReleaseBadging (Build.yaml:191), ./gradlew createDemoDebugCombinedCoverageReport (Build.yaml:257), the spotlessApply run configuration (.run/spotlessApply.run.xml:12) and tools/setup.sh, which installs the git hooks | Format, lint, dependency baselines, module graphs, badging, coverage and git hooks are none of the five kinds. | other_kind |
| :build-logic:convention | ./gradlew :build-logic:convention:check (Build.yaml:48, NightlyBaselineProfiles.yaml:54) | The convention build has no tests; its check validates the plugins strictly and runs lint. | other_kind |
| :benchmarks | .run/Generate Demo Baseline Profile.run.xml runs :benchmark:pixel6Api31atdDemoBenchmarkAndroidTest --rerun --enable-display | Gradle's name abbreviation resolves :benchmark to :benchmarks (settings.gradle.kts:50), but no managed device pixel6Api31atd exists: GradleManagedDevices.kt:30-32 declares pixel4api30aospatd, pixel6api31aosp and pixelcapi30aospatd, and benchmarks/build.gradle.kts:49 adds pixel6Api33, so the task cannot exist at this commit. | not_established |
|  | AGENTS.md:36 documents ./gradlew pixel6api31aospDebugAndroidTest, pixel4api30aospatdDebugAndroidTest and pixelcapi30aospatdDebugAndroidTest | The devices exist (GradleManagedDevices.kt:30-32), but every Android module has the demo and prod flavors, so its managed-device test tasks are named with the variant (DemoDebug, ProdDebug); whether Gradle's name matching resolves the documented names was not established without running Gradle. | not_established |
|  | ./gradlew testDemoDebugUnitTest -Proborazzi.test.verify=false and ./gradlew createDemoDebugCombinedCoverageReport in the androidTest job (Build.yaml:252, Build.yaml:257) | Both run only if matrix.api-level == 30, but the matrix is [26, 34] (Build.yaml:198), so they never run. | not_established |
| :app | The Firebase Test Lab run of kokoro/build.sh:66 | gcloud needs credentials of a Google Cloud project with Firebase Test Lab, which the Kokoro machine provides. | external_account_required |
| :app | The prod flavor with real content, analytics, crash reports and push sync | It needs the non-public backend at BACKEND_URL and the Firebase project of ../nowinandroid-prebuilts/google-services.json. | external_account_required |
| :app | ../nowinandroid-prebuilts/google-services.json and local.properties used by build_android_release.sh:31 and :34 | The prebuilts folder lives beside the checkout, not in it. | outside_repository |
|  | The Kokoro job definitions and the Renovate configuration local>android/.github:renovate-config | kokoro/*.cfg only name the build_file; the Renovate rules extend a configuration in another repository (.github/renovate.json:4). | outside_repository |
| :app | app/google-services.json holds Firebase api_key and current_key entries (lines 16 to 113) | The Firebase client configuration is committed instead of coming from a variable; its values were not read. | secret_in_source |
