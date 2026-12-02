# Ionic Conference App (`ionic-conference`)

Written by `python tests/references/case_pages.py` from the references in `examples/ionic-conference/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/ionic-team/ionic-conference-app |
| commit | 189c41561fdcce7825cef5645797827a89d072d0 |
| licence | MIT |
| why | Hybrid Angular, Ionic, and Capacitor conference application targeting web (PWA), Android (Gradle/WebView), and iOS (Xcode/SwiftPM/WKWebView), with client-side Capacitor Preferences storage, Leaflet/OpenStreetMap venue map, Gravatar avatar, Vitest unit tests, and Playwright end-to-end tests. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 54 |
| flows | 22 |
| flow steps | 143 |
| modules | 5 |
| entry points | 113 |
| routes joined to callers | 42 |
| external calls | 10 |
| stores | 8 |
| declared commands | 22 |
| proposed commands | 4 |
| environment variables | 2 |
| of which secret | 1 |
| logins | 1 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | routes | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ionic Conference App | altro |  |  |  | Hybrid Angular, Ionic, and Capacitor demo conference application targeting web browsers (PWA), Android WebView, and iOS WKWebView, together with Vitest unit tests, Playwright E2E tests, and GitHub Actions automation. | . | `[{"at": "package.json:2", "has": "ionic-angular-conference-app"}, {"at": "capacitor.config.ts:4", "has": "io.ionic.conference.angular"}]` |  |  |  |  |  |  |
| Web app | applicazione |  | Ionic Conference App | Browser, Android shell, iOS shell | Single-page Angular 22 and Ionic 9 application built into www and served directly to browsers as a PWA or embedded inside the Capacitor native shells. | src, angular.json, ionic.config.json, capacitor.config.ts, ngsw-config.json, package.json, package-lock.json, tsconfig.json, tsconfig.app.json, tsconfig.spec.json | `[{"at": "src/main.ts:24", "has": "bootstrapApplication(AppComponent"}, {"at": "angular.json:79", "has": "\"base\": \"www\""}]` | src/index.html:1, capacitor.config.ts:6, android/app/src/main/res/layout/activity_main.xml:9, ios/App/App/SceneDelegate.swift:11 |  |  |  |  |  |
| Android shell | applicazione |  | Ionic Conference App | Android device | Native Android Capacitor wrapper built with Gradle that hosts the compiled web bundle in a WebView and bridges native plugins. | android | `[{"at": "android/app/build.gradle:7", "has": "io.ionic.conference.angular"}, {"at": "android/app/src/main/java/io/ionic/conference/angular/MainActivity.java:5", "has": "extends BridgeActivity"}]` |  |  |  |  |  |  |
| iOS shell | applicazione |  | Ionic Conference App | iOS device | Native iOS Capacitor wrapper built with Xcode and Swift Package Manager that hosts the compiled web bundle in a WKWebView and bridges native plugins. | ios | `[{"at": "ios/App/App/SceneDelegate.swift:11", "has": "CAPBridgeViewController()"}, {"at": "ios/App/CapApp-SPM/Package.swift:6", "has": "name: \"CapApp-SPM\""}]` |  |  |  |  |  |  |
| End-to-end tests | altro |  | Ionic Conference App | Browser | Playwright browser test suite that starts the Angular dev server on port 4312 and exercises user journeys in Pixel 7 and iPhone 15 Chromium viewports. | e2e, playwright.config.ts, tsconfig.e2e.json | `[{"at": "playwright.config.ts:3", "has": "http://localhost:4312"}, {"at": "playwright.config.ts:6", "has": "testDir: './e2e'"}]` |  |  |  |  |  |  |
| Repository automation | altro |  | Ionic Conference App |  | GitHub Actions CI and Capacitor sync workflows, Renovate dependency schedule, and Ionitron issue triage rules. | .github, renovate.json | `[{"at": ".github/workflows/CI.yml:5", "has": "Install Dependencies, Lint, Build and Test"}, {"at": ".github/workflows/capacitor-sync.yml:4", "has": "name: Capacitor Sync"}]` |  |  |  |  |  |  |
| App shell and side menu | schermata |  | Web app | Browser, Android shell, iOS shell | Root split-pane layout with side navigation menu, dark mode toggle, tutorial launcher, logout trigger, native splash/status bar initialization, and PWA update toast. | src/index.html, src/main.ts, src/global.scss, src/theme/variables.scss, src/app/app.scss, src/app/app.routes.ts, src/app/app.component.ts, src/app/app.component.html, src/app/app.component.scss | `[{"at": "src/app/app.component.ts:67", "has": "export class AppComponent"}, {"at": "src/app/app.component.html:2", "has": "ion-split-pane"}]` | src/index.html:27, capacitor.config.ts:6 |  |  |  |  |  |
| Tabs navigation | schermata |  | Web app | Browser, Android shell, iOS shell | Bottom tab bar shell switching between Schedule, Speakers, Map, and About. | src/app/pages/tabs-page/routes.ts, src/app/pages/tabs-page/tabs-page.ts, src/app/pages/tabs-page/tabs-page.html, src/app/pages/tabs-page/tabs-page.scss | `[{"at": "src/app/pages/tabs-page/routes.ts:7", "has": "path: 'tabs'"}, {"at": "src/app/pages/tabs-page/tabs-page.html:2", "has": "ion-tab-bar"}]` | src/app/pages/tabs-page/tabs-page.html:1, capacitor.config.ts:6 | GET /app/tabs |  |  |  |  |
| Tutorial | schermata |  | Web app | Browser, Android shell, iOS shell | Four-slide onboarding carousel with Skip and Continue buttons that marks the tutorial complete in Preferences and enters the Schedule. | src/app/pages/tutorial/tutorial.ts, src/app/pages/tutorial/tutorial.html, src/app/pages/tutorial/tutorial.scss | `[{"at": "src/app/pages/tutorial/tutorial.ts:14", "has": "export class TutorialPage"}, {"at": "src/app/pages/tutorial/tutorial.html:4", "has": "startApp()"}]` | src/app/app.routes.ts:36, capacitor.config.ts:6 | GET /tutorial |  |  |  |  |
| Schedule | schermata |  | Web app | Browser, Android shell, iOS shell | Conference timeline grouped by time with search bar, All and Favorites segments, sliding favorite actions, track filter button, and demo social share FAB. | src/app/pages/schedule/schedule.ts, src/app/pages/schedule/schedule.html, src/app/pages/schedule/schedule.scss | `[{"at": "src/app/pages/schedule/schedule.ts:77", "has": "export class SchedulePage"}, {"at": "src/app/pages/schedule/schedule.html:13", "has": "<ion-title>Schedule</ion-title>"}]` | src/app/pages/tabs-page/routes.ts:11, capacitor.config.ts:6 | GET /app/tabs/schedule |  |  |  |  |
| Filter Sessions | schermata |  | Web app | Browser, Android shell, iOS shell | Modal sheet opened from Schedule allowing the attendee to toggle, reset, select all, or deselect conference tracks. | src/app/pages/schedule-filter/schedule-filter.ts, src/app/pages/schedule-filter/schedule-filter.html, src/app/pages/schedule-filter/schedule-filter.scss | `[{"at": "src/app/pages/schedule-filter/schedule-filter.ts:58", "has": "export class ScheduleFilterPage"}, {"at": "src/app/pages/schedule-filter/schedule-filter.html:11", "has": "Filter Sessions"}]` | src/app/pages/schedule/schedule.ts:151, capacitor.config.ts:6 |  |  |  |  |  |
| Session Detail | schermata |  | Web app | Browser, Android shell, iOS shell | Detailed session screen showing title, track badges, description, time, room, favorite toggle, link-copy share sheet, and console-logged placeholder actions. | src/app/pages/session-detail/session-detail.ts, src/app/pages/session-detail/session-detail.html, src/app/pages/session-detail/session-detail.scss | `[{"at": "src/app/pages/session-detail/session-detail.ts:43", "has": "export class SessionDetailPage"}, {"at": "src/app/pages/session-detail/session-detail.ts:60", "has": "paramMap.get('sessionId')"}]` | src/app/pages/tabs-page/routes.ts:18, capacitor.config.ts:6 | GET /app/tabs/schedule/session/:sessionId, GET /app/tabs/speakers/session/:sessionId |  |  |  |  |
| Speakers | schermata |  | Web app | Browser, Android shell, iOS shell | Grid of conference speaker cards linking to each speaker's profile and scheduled sessions. | src/app/pages/speaker-list/speaker-list.ts, src/app/pages/speaker-list/speaker-list.html, src/app/pages/speaker-list/speaker-list.scss | `[{"at": "src/app/pages/speaker-list/speaker-list.ts:49", "has": "export class SpeakerListPage"}, {"at": "src/app/pages/speaker-list/speaker-list.html:6", "has": "<ion-title>Speakers</ion-title>"}]` | src/app/pages/tabs-page/routes.ts:24, capacitor.config.ts:6 | GET /app/tabs/speakers |  |  |  |  |
| Speaker Detail | schermata |  | Web app | Browser, Android shell, iOS shell | Speaker biography screen with profile photo, contact action sheet (email and phone), share sheet (Twitter link copy), and external social profile chips. | src/app/pages/speaker-detail/speaker-detail.ts, src/app/pages/speaker-detail/speaker-detail.html, src/app/pages/speaker-detail/speaker-detail.scss | `[{"at": "src/app/pages/speaker-detail/speaker-detail.ts:48", "has": "export class SpeakerDetailPage"}, {"at": "src/app/pages/speaker-detail/speaker-detail.ts:69", "has": "paramMap.get('speakerId')"}]` | src/app/pages/tabs-page/routes.ts:35, capacitor.config.ts:6 | GET /app/tabs/speakers/speaker-details/:speakerId |  |  |  |  |
| Map | schermata |  | Web app | Browser, Android shell, iOS shell | Interactive Leaflet map displaying Madison conference venue markers with popups over OpenStreetMap tiles. | src/app/pages/map/map.ts, src/app/pages/map/map.html, src/app/pages/map/map.scss, src/app/pages/map/map-dark-style.js | `[{"at": "src/app/pages/map/map.ts:31", "has": "export class MapPage"}, {"at": "src/app/pages/map/map.ts:102", "has": "tile.openstreetmap.org"}]` | src/app/pages/tabs-page/routes.ts:41, capacitor.config.ts:6 | GET /app/tabs/map |  |  |  |  |
| About | schermata |  | Web app | Browser, Android shell, iOS shell | Conference overview screen with city location selector, date popover, demo Wi-Fi credentials, and an options popover linking to Ionic docs, GitHub, and Support. | src/app/pages/about/about.ts, src/app/pages/about/about.html, src/app/pages/about/about.scss, src/app/pages/about-popover/about-popover.ts | `[{"at": "src/app/pages/about/about.ts:53", "has": "export class AboutPage"}, {"at": "src/app/pages/about-popover/about-popover.ts:28", "has": "export class PopoverPage"}]` | src/app/pages/tabs-page/routes.ts:45, capacitor.config.ts:6 | GET /app/tabs/about |  |  |  |  |
| Login | schermata |  | Web app | Browser, Android shell, iOS shell | Client-side demo login screen requiring non-empty username and password inputs without server verification, plus a link to Signup. | src/app/pages/login/login.ts, src/app/pages/login/login.html, src/app/pages/login/login.scss | `[{"at": "src/app/pages/login/login.ts:39", "has": "export class LoginPage"}, {"at": "src/app/pages/login/login.html:7", "has": "<ion-title>Login</ion-title>"}]` | src/app/app.routes.ts:24, capacitor.config.ts:6 | GET /login |  |  |  |  |
| Signup | schermata |  | Web app | Browser, Android shell, iOS shell | Client-side demo registration screen creating a local session for any non-empty username and password. | src/app/pages/signup/signup.ts, src/app/pages/signup/signup.html, src/app/pages/signup/signup.scss | `[{"at": "src/app/pages/signup/signup.ts:39", "has": "export class SignupPage"}, {"at": "src/app/pages/signup/signup.html:6", "has": "<ion-title>Signup</ion-title>"}]` | src/app/app.routes.ts:28, capacitor.config.ts:6 | GET /signup |  |  |  |  |
| Account | schermata |  | Web app | Browser, Android shell, iOS shell | Protected user profile screen displaying the stored username and default Gravatar image, with an alert to change username, a Support link, Logout, and stubbed picture/password actions. | src/app/pages/account/account.ts, src/app/pages/account/account.html, src/app/pages/account/account.scss | `[{"at": "src/app/pages/account/account.ts:26", "has": "export class AccountPage"}, {"at": "src/app/pages/account/account.html:6", "has": "<ion-title>Account</ion-title>"}]` | src/app/app.routes.ts:14, capacitor.config.ts:6 | GET /account |  |  |  |  |
| Support | schermata |  | Web app | Browser, Android shell, iOS shell | Demo support message form that informs the user nothing is sent, resets with a confirmation toast on submit, and asks before leaving with an unsent message. | src/app/pages/support/support.ts, src/app/pages/support/support.html, src/app/pages/support/support.scss | `[{"at": "src/app/pages/support/support.ts:39", "has": "export class SupportPage"}, {"at": "src/app/pages/support/support.html:6", "has": "<ion-title>Support</ion-title>"}]` | src/app/app.routes.ts:19, capacitor.config.ts:6 | GET /support |  |  |  |  |
| Conference data service | funzionalità |  | Web app |  | Loads and caches assets/data/data.json via HttpClient, links speakers to sessions, filters the daily schedule by query, tracks, and favorites, and provides speakers, tracks, and map data. | src/app/providers/conference.service.ts, src/app/interfaces/conference.interfaces.ts | `[{"at": "src/app/providers/conference.service.ts:22", "has": "export class ConferenceService"}, {"at": "src/app/providers/conference.service.ts:31", "has": "assets/data/data.json"}]` |  |  |  |  |  |  |
| Location service | funzionalità |  | Web app |  | Maps venue coordinates from ConferenceService into an observable BehaviorSubject with a fallback Monona Terrace Convention Center entry on error. | src/app/providers/location.service.ts | `[{"at": "src/app/providers/location.service.ts:12", "has": "export class LocationService"}, {"at": "src/app/providers/location.service.ts:20", "has": "this.conference.load()"}]` |  |  |  |  |  |  |
| User session service | autenticazione |  | Web app |  | Persists demo login and username state in Capacitor Preferences, dispatches window user:login/signup/logout events, and stores favorited session names in memory. | src/app/providers/user.service.ts, src/app/interfaces/user-options.ts | `[{"at": "src/app/providers/user.service.ts:7", "has": "export class UserService"}, {"at": "src/app/providers/user.service.ts:28", "has": "Preferences.set"}]` |  |  |  |  |  |  |
| Route guards | funzionalità |  | Web app |  | Angular functional route guards that skip the tutorial once seen, redirect unauthenticated visits to /account toward /login, and prompt before leaving Support with unsent text. | src/app/providers/check-tutorial.guard.ts, src/app/providers/check-logged-in.guard.ts, src/app/providers/can-deactivate-support.guard.ts | `[{"at": "src/app/providers/check-tutorial.guard.ts:7", "has": "checkTutorialGuard"}, {"at": "src/app/providers/check-logged-in.guard.ts:7", "has": "checkLoggedInGuard"}, {"at": "src/app/providers/can-deactivate-support.guard.ts:7", "has": "canDeactivateSupportPage"}]` |  |  |  |  |  |  |
| Service worker | funzionalità |  | Web app |  | Angular PWA service worker configuration and web app manifest that prefetch app shell files and lazily cache assets in production builds. | ngsw-config.json, src/manifest.webmanifest | `[{"at": "src/main.ts:33", "has": "ngsw-worker.js"}, {"at": "ngsw-config.json:6", "has": "\"name\": \"app\""}]` |  |  |  |  |  |  |
| Conference catalog | filesystem |  | Web app |  | Bundled static conference dataset (schedule, speakers, tracks, map locations) and media images served as runtime assets under /assets. | src/assets/data/data.json, src/assets | `[{"at": "angular.json:64", "has": "\"input\": \"src/assets\""}, {"at": "src/assets/data/data.json:2", "has": "\"schedule\":"}]` |  |  |  |  |  |  |
| Device preferences store | database |  | Web app | Browser, Android shell, iOS shell | Capacitor Preferences key-value store (browser localStorage, Android SharedPreferences, iOS UserDefaults) holding client-side session and onboarding flags. | store:capacitor-preferences/hasLoggedIn, store:capacitor-preferences/username, store:capacitor-preferences/ion_did_tutorial | `[{"at": "src/app/providers/user.service.ts:2", "has": "@capacitor/preferences"}, {"at": "src/app/pages/tutorial/tutorial.ts:3", "has": "@capacitor/preferences"}]` | src/app/providers/user.service.ts:2, capacitor.config.ts:6 |  |  |  |  |  |
| User session | entità |  | Device preferences store | Device preferences store | Persisted demo authentication state consisting of the hasLoggedIn flag and username string. | store:capacitor-preferences/hasLoggedIn, store:capacitor-preferences/username | `[{"at": "src/app/providers/user.service.ts:9", "has": "HAS_LOGGED_IN = 'hasLoggedIn'"}, {"at": "src/app/providers/user.service.ts:52", "has": "key: 'username'"}]` | src/app/providers/user.service.ts:28, src/app/providers/user.service.ts:52 |  |  |  |  |  |
| Tutorial state | entità |  | Device preferences store | Device preferences store | Persisted boolean string ion_did_tutorial recording whether the attendee has already completed or skipped the onboarding tutorial. | store:capacitor-preferences/ion_did_tutorial | `[{"at": "src/app/pages/tutorial/tutorial.ts:30", "has": "key: 'ion_did_tutorial'"}, {"at": "src/app/providers/check-tutorial.guard.ts:10", "has": "key: 'ion_did_tutorial'"}]` | src/app/pages/tutorial/tutorial.ts:30, src/app/providers/check-tutorial.guard.ts:10 |  |  |  |  |  |
| Favorite sessions | entità |  | Web app | Web app | In-memory list of favorited conference session names held on UserService for the lifetime of the running session (not persisted to Preferences). | src/app/providers/user.service.ts::UserService.favorites, store:memory/favorites | `[{"at": "src/app/providers/user.service.ts:8", "has": "favorites: string[] = [];"}]` | src/app/providers/user.service.ts:8 |  |  |  |  |  |
| Unit tests | altro |  | Web app |  | Vitest and jsdom unit test suite verifying components, pages, guards, and services. | src/test-setup.ts, vitest.config.mts, src/app/app.component.spec.ts, src/app/pages/account/account.spec.ts, src/app/pages/login/login.spec.ts, src/app/pages/schedule/schedule.spec.ts, src/app/pages/schedule-filter/schedule-filter.spec.ts, src/app/pages/session-detail/session-detail.spec.ts, src/app/pages/signup/signup.spec.ts, src/app/pages/speaker-detail/speaker-detail.spec.ts, src/app/pages/speaker-list/speaker-list.spec.ts, src/app/pages/support/support.spec.ts, src/app/pages/tabs-page/tabs-page.spec.ts, src/app/pages/tutorial/tutorial.spec.ts, src/app/providers/can-deactivate-support.guard.spec.ts, src/app/providers/check-logged-in.guard.spec.ts, src/app/providers/check-tutorial.guard.spec.ts, src/app/providers/conference.service.spec.ts, src/app/providers/location.service.spec.ts, src/app/providers/user.service.spec.ts | `[{"at": "angular.json:124", "has": "@angular/build:unit-test"}, {"at": "vitest.config.mts:1", "has": "vitest/config"}]` |  |  |  |  |  |  |
| Android WebView host | schermata |  | Android shell | Android device | Android launcher Activity (MainActivity extending Capacitor BridgeActivity) mounting a full-screen WebView with splash resources and FileProvider. | android/app/src/main/java/io/ionic/conference/angular/MainActivity.java, android/app/src/main/AndroidManifest.xml, android/app/src/main/res | `[{"at": "android/app/src/main/AndroidManifest.xml:12", "has": "android:name=\".MainActivity\""}, {"at": "android/app/src/main/res/layout/activity_main.xml:9", "has": "<WebView"}]` |  |  |  |  |  |  |
| Android Gradle build | altro |  | Android shell |  | Gradle 8.14.3 wrapper and build scripts configuring the Android application and linking Capacitor Android plugin subprojects. | android/build.gradle, android/settings.gradle, android/variables.gradle, android/capacitor.settings.gradle, android/gradle.properties, android/gradle, android/gradlew, android/gradlew.bat, android/app/build.gradle, android/app/capacitor.build.gradle, android/app/proguard-rules.pro | `[{"at": "android/build.gradle:10", "has": "com.android.tools.build:gradle:8.13.0"}, {"at": "android/gradle/wrapper/gradle-wrapper.properties:3", "has": "gradle-8.14.3-all.zip"}]` |  |  |  |  |  |  |
| Android tests | altro |  | Android shell |  | Capacitor template JUnit unit test and AndroidX Espresso instrumented test inside the Android app module. | android/app/src/test, android/app/src/androidTest | `[{"at": "android/app/src/test/java/com/getcapacitor/myapp/ExampleUnitTest.java:12", "has": "class ExampleUnitTest"}, {"at": "android/app/src/androidTest/java/com/getcapacitor/myapp/ExampleInstrumentedTest.java:17", "has": "class ExampleInstrumentedTest"}]` |  |  |  |  |  |  |
| iOS WebView host | schermata |  | iOS shell | iOS device | iOS UIKit host (AppDelegate and SceneDelegate) presenting CAPBridgeViewController with storyboard, launch screen, Info.plist, and image assets. | ios/App/App | `[{"at": "ios/App/App/AppDelegate.swift:5", "has": "class AppDelegate"}, {"at": "ios/App/App/SceneDelegate.swift:11", "has": "CAPBridgeViewController()"}]` |  |  |  |  |  |  |
| iOS Capacitor Swift package | altro |  | iOS shell |  | Xcode project and Capacitor-managed local SwiftPM package (CapApp-SPM) linking capacitor-swift-pm and Capacitor plugin packages. | ios/App/CapApp-SPM, ios/App/App.xcodeproj, ios/debug.xcconfig | `[{"at": "ios/App/CapApp-SPM/Package.swift:14", "has": "capacitor-swift-pm.git"}, {"at": "ios/App/App.xcodeproj/project.pbxproj:97", "has": "CapApp-SPM"}]` |  |  |  |  |  |  |
| CI workflow | altro |  | Repository automation | Github Actions | Pull-request workflow running ESLint/Stylelint/Prettier/e2e typecheck on Linux, production build and Vitest tests on Windows and macOS, and Playwright E2E tests on Linux. | .github/workflows/CI.yml | `[{"at": ".github/workflows/CI.yml:7", "has": "on: [pull_request]"}, {"at": ".github/workflows/CI.yml:66", "has": "npm run test:e2e"}]` |  |  |  |  |  |  |
| Capacitor sync workflow | altro |  | Repository automation | Github Actions | macOS workflow triggered on Renovate Capacitor branches that builds the web app, runs npx cap sync and xcodebuild package resolution, and pushes updated native files. | .github/workflows/capacitor-sync.yml | `[{"at": ".github/workflows/capacitor-sync.yml:38", "has": "npx cap sync"}, {"at": ".github/workflows/capacitor-sync.yml:40", "has": "xcodebuild -resolvePackageDependencies"}]` |  |  |  |  |  |  |
| Renovate configuration | lavoro a orario |  | Repository automation | Renovate | Scheduled dependency update configuration running weekly on Mondays and monthly on the 1st for Angular while pinning Capacitor packages and ignoring native directories. | renovate.json | `[{"at": "renovate.json:10", "has": "\"schedule\": [\"* 6-10 * * 1\"]"}, {"at": "renovate.json:79", "has": "\"rangeStrategy\": \"pin\""}]` |  |  |  |  |  |  |
| Issue bot configuration | altro |  | Repository automation |  | Ionitron issue triage, auto-close, lock, stale cleanup, and cross-repository routing settings alongside contributor guidelines. | .github/ionic-issue-bot.yml, .github/CODEOWNERS, .github/CONTRIBUTING.md, .github/ISSUE_TEMPLATE.md | `[{"at": ".github/ionic-issue-bot.yml:1", "has": "triage:"}, {"at": ".github/ionic-issue-bot.yml:45", "has": "stale:"}]` |  |  |  |  |  |  |
| Conference attendee | attore | external |  |  | Person using the conference app to browse sessions, speakers, and venue map, favorite talks, toggle dark mode, and test local demo login and support forms. |  | `[{"at": "src/app/pages/tutorial/tutorial.html:18", "has": "ionic conference app"}]` | src/app/pages/schedule/schedule.html:13, src/app/pages/login/login.html:7 |  |  |  |  |  |
| Developer | attore | external |  |  | Engineer developing, testing, building, and syncing the Angular web app and its Android and iOS Capacitor projects. |  | `[{"at": "README.md:61", "has": "ionic serve"}]` | README.md:57, package.json:9 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | Desktop or mobile web browser rendering the Angular/Ionic PWA, storing Capacitor Preferences in localStorage, and hosting Playwright E2E runs. |  | `[{"at": "src/index.html:9", "has": "width=device-width"}, {"at": "playwright.config.ts:18", "has": "Pixel 7"}]` | src/index.html:9, playwright.config.ts:17 |  |  |  |  |  |
| Android device | dispositivo | external |  |  | Android phone or tablet (API 24+) running the Capacitor Android WebView application. |  | `[{"at": "android/variables.gradle:2", "has": "minSdkVersion = 24"}]` | android/app/src/main/AndroidManifest.xml:18, android/variables.gradle:2 |  |  |  |  |  |
| iOS device | dispositivo | external |  |  | iPhone or iPad (iOS 15+) running the Capacitor iOS WKWebView application. |  | `[{"at": "ios/App/CapApp-SPM/Package.swift:7", "has": "platforms: [.iOS(.v15)]"}]` | ios/App/App/Info.plist:25, ios/App/CapApp-SPM/Package.swift:7 |  |  |  |  |  |
| OpenStreetMap | servizio o API | external |  |  | Public OpenStreetMap tile servers supplying map imagery for the conference venue map. |  | `[{"at": "src/app/pages/map/map.ts:102", "has": "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"}]` | src/app/pages/map/map.ts:102 |  | provider | map tile server | HTTPS PNG tile requests issued by Leaflet |  |
| unpkg | servizio o API | external |  |  | Public npm CDN serving the Leaflet 1.9.4 default marker icon and shadow PNGs on the Map page. |  | `[{"at": "src/app/pages/map/map.ts:92", "has": "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png"}]` | src/app/pages/map/map.ts:92, src/app/pages/map/map.ts:96 |  | provider | CDN for Leaflet marker icon assets | HTTPS image requests issued by Leaflet |  |
| Gravatar | servizio o API | external |  |  | Gravatar avatar endpoint serving the default 140px mystery-person avatar on the Account page. |  | `[{"at": "src/app/pages/account/account.html:14", "has": "https://www.gravatar.com/avatar?d=mm&s=140"}]` | src/app/pages/account/account.html:14 |  | provider | default user avatar image | HTTPS image loaded by the Account screen | gravatar |
| Github Actions | servizio o API | external |  |  | GitHub Actions hosted Ubuntu, Windows, and macOS runners executing lint, build, test, and Capacitor sync jobs. |  | `[{"at": ".github/workflows/CI.yml:18", "has": "runs-on: ubuntu-latest"}, {"at": ".github/workflows/capacitor-sync.yml:22", "has": "runs-on: macOS-latest"}]` | .github/workflows/CI.yml, .github/workflows/capacitor-sync.yml |  | provider | CI and Capacitor sync workflow runner | workflow files executed on pull requests and Renovate branches | github.actions |
| Renovate | servizio o API | external |  |  | Dependency update bot opening grouped PRs for Ionic, Angular, Capacitor, Leaflet, testing, and linting packages. |  | `[{"at": "renovate.json:2", "has": "renovate-schema.json"}]` | renovate.json |  | provider | automated dependency updater | scheduled pull requests configured by renovate.json | renovate |
| GitHub | servizio o API | external |  |  | Hosts this repository and ionic-team/capacitor-swift-pm.git fetched by Swift Package Manager for iOS builds. |  | `[{"at": "ios/App/CapApp-SPM/Package.swift:14", "has": "https://github.com/ionic-team/capacitor-swift-pm.git"}]` | ios/App/CapApp-SPM/Package.swift:14, .github/workflows/capacitor-sync.yml:51 |  | provider | Git repository host and SwiftPM package source | Git push from workflow and SwiftPM remote fetch | github |
| npm | servizio o API | external |  |  | Public npm registry supplying Angular, Ionic, Capacitor, Leaflet, Vitest, Playwright, and lint packages. |  | `[{"at": ".github/workflows/CI.yml:27", "has": "run: npm ci"}]` | package.json, package-lock.json, .github/workflows/CI.yml:27 |  | provider | JavaScript package registry | package installation by npm ci and npm install | npm |
| Google Maven | servizio o API | external |  |  | Google Maven repository supplying the Android Gradle Plugin, Google Services plugin, and AndroidX libraries. |  | `[{"at": "android/build.gradle:6", "has": "google()"}]` | android/build.gradle:6, android/build.gradle:22 |  | provider | Android Gradle plugin and AndroidX artifact repository | Gradle dependency resolution |  |
| Maven Central | servizio o API | external |  |  | Maven Central repository supplying JUnit and transitive JVM build dependencies for Android builds. |  | `[{"at": "android/build.gradle:7", "has": "mavenCentral()"}]` | android/build.gradle:7, android/build.gradle:23 |  | provider | JVM and JUnit artifact repository | Gradle dependency resolution |  |

## 4. Flows

### Onboarding tutorial and initial routing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Conference attendee, Route guards, Tutorial state, Tutorial, Schedule |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Route guards | initial navigation to / redirecting to /tutorial |
| controllo dell'interfaccia | Tutorial | Skip and Continue buttons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Tutorial state | ion_did_tutorial persisted as 'true' |
| shown value | Schedule | Schedule tab opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference attendee | Route guards | initial visit to / redirected to /tutorial | attiva | src/app/app.routes.ts:10 | redirectTo: '/tutorial' |
| 2 | Tutorial state | Route guards | ion_did_tutorial completion flag | legge | src/app/providers/check-tutorial.guard.ts:10 | Preferences.get({ key: 'ion_did_tutorial' }) |
| 3 | Route guards | Schedule | redirect to /app/tabs/schedule when already completed | chiama | src/app/providers/check-tutorial.guard.ts:14 | router.navigate(['/app', 'tabs', 'schedule']) |
| 4 | Route guards | Tutorial | route match when tutorial has not been seen | chiama | src/app/app.routes.ts:38 | canMatch: [checkTutorialGuard] |
| 5 | Tutorial state | Tutorial | ion_did_tutorial check on view enter | legge | src/app/pages/tutorial/tutorial.ts:34 | Preferences.get({ key: 'ion_did_tutorial' }) |
| 6 | Conference attendee | Tutorial | tap on Skip or Continue | attiva | src/app/pages/tutorial/tutorial.html:4 | startApp() |
| 7 | Tutorial | Schedule | navigation to /app/tabs/schedule | chiama | src/app/pages/tutorial/tutorial.ts:29 | navigateByUrl('/app/tabs/schedule' |
| 8 | Tutorial | Tutorial state | ion_did_tutorial = 'true' | scrive | src/app/pages/tutorial/tutorial.ts:30 | Preferences.set({ key: 'ion_did_tutorial', value: 'true' }) |

### Conference schedule browsing and search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Conference attendee, Tabs navigation, Schedule, Conference data service, Conference catalog, Favorite sessions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tabs navigation | Schedule tab button |
| controllo dell'interfaccia | Schedule | search bar input and All/Favorites segment |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Schedule | sessions grouped by time or empty state header |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference attendee | Tabs navigation | selection of Schedule tab | attiva | src/app/pages/tabs-page/tabs-page.html:3 | tab="schedule" |
| 2 | Tabs navigation | Schedule | route activation for /app/tabs/schedule | chiama | src/app/pages/tabs-page/routes.ts:15 | SchedulePage |
| 3 | Schedule | Conference data service | day index, search query, excluded tracks, and All/Favorites segment | chiama | src/app/pages/schedule/schedule.ts:137 | getTimeline(this.dayIndex |
| 4 | Conference catalog | Conference data service | assets/data/data.json schedule and speakers | legge | src/app/providers/conference.service.ts:31 | assets/data/data.json |
| 5 | Favorite sessions | Conference data service | favorite match when segment is favorites | legge | src/app/providers/conference.service.ts:135 | this.user.hasFavorite(session.name) |
| 6 | Conference data service | Schedule | sorted and filtered time groups | trasferisce | src/app/pages/schedule/schedule.ts:145 | this.groups.set([...data.groups]) |
| 7 | Schedule | Conference attendee | filtered conference session list | trasferisce | src/app/pages/schedule/schedule.html:72 | {{session.name}} |

### Schedule track filtering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Conference attendee, Schedule, Filter Sessions, Conference data service, Conference catalog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Schedule | Filter toolbar button |
| controllo dell'interfaccia | Filter Sessions | track checkboxes and Done button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Schedule | schedule filtered to selected tracks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference attendee | Schedule | tap on Filter button | attiva | src/app/pages/schedule/schedule.html:29 | presentFilter() |
| 2 | Schedule | Filter Sessions | modal creation with current excluded track names | chiama | src/app/pages/schedule/schedule.ts:151 | component: ScheduleFilterPage |
| 3 | Filter Sessions | Conference data service | request for all conference tracks | chiama | src/app/pages/schedule-filter/schedule-filter.ts:91 | confService.getTracks() |
| 4 | Conference catalog | Conference data service | tracks list from data.json | legge | src/app/providers/conference.service.ts:151 | data.tracks |
| 5 | Conference data service | Filter Sessions | alphabetically sorted track checkboxes | trasferisce | src/app/pages/schedule-filter/schedule-filter.ts:99 | this.tracks.set(filterTracks) |
| 6 | Conference attendee | Filter Sessions | track selections and tap on Done | attiva | src/app/pages/schedule-filter/schedule-filter.html:14 | applyFilters() |
| 7 | Filter Sessions | Schedule | excluded track names returned on modal dismiss | trasferisce | src/app/pages/schedule-filter/schedule-filter.ts:119 | this.modalCtrl.dismiss(data) |
| 8 | Schedule | Conference data service | timeline refresh with updated excluded tracks | chiama | src/app/pages/schedule/schedule.ts:160 | this.updateSchedule() |

### Session detail viewing and favoriting

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Conference attendee, Schedule, Session Detail, Conference data service, Conference catalog, User session service, Favorite sessions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Schedule | session list item and sliding Favorite/Remove buttons |
| controllo dell'interfaccia | Session Detail | favorite star button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Favorite sessions | session added to or removed from in-memory favorites |
| shown value | Session Detail | session details and updated star icon |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference attendee | Schedule | tap on a session or swipe Favorite/Remove option | attiva | src/app/pages/schedule/schedule.html:70 | /app/tabs/schedule/session/{{session.id}} |
| 2 | Schedule | Session Detail | navigation with sessionId route parameter | chiama | src/app/pages/tabs-page/routes.ts:18 | session/:sessionId |
| 3 | Session Detail | Conference data service | request conference data to resolve sessionId | chiama | src/app/pages/session-detail/session-detail.ts:58 | this.confService.load() |
| 4 | Conference catalog | Conference data service | session metadata from data.json | legge | src/app/providers/conference.service.ts:31 | assets/data/data.json |
| 5 | Favorite sessions | User session service | check whether session name is favorited | legge | src/app/providers/user.service.ts:13 | this.favorites.indexOf(sessionName) |
| 6 | User session service | Session Detail | current favorite flag | trasferisce | src/app/pages/session-detail/session-detail.ts:67 | this.userService.hasFavorite(session.name) |
| 7 | Conference attendee | Session Detail | tap on favorite star icon | attiva | src/app/pages/session-detail/session-detail.html:7 | toggleFavorite() |
| 8 | Session Detail | User session service | add or remove session favorite | chiama | src/app/pages/session-detail/session-detail.ts:95 | this.userService.addFavorite(sessionName) |
| 9 | Schedule | User session service | add or remove session favorite from sliding item | chiama | src/app/pages/schedule/schedule.ts:170 | this.user.addFavorite(sessionData.name) |
| 10 | User session service | Favorite sessions | in-memory favorites array update | scrive | src/app/providers/user.service.ts:17 | this.favorites.push(sessionName) |

### Speaker directory and profile viewing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Conference attendee, Tabs navigation, Speakers, Speaker Detail, Conference data service, Conference catalog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tabs navigation | Speakers tab button |
| controllo dell'interfaccia | Speakers | speaker card and About links |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Speakers | grid of speakers and their talks |
| shown value | Speaker Detail | speaker biography and links |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference attendee | Tabs navigation | selection of Speakers tab | attiva | src/app/pages/tabs-page/tabs-page.html:8 | tab="speakers" |
| 2 | Tabs navigation | Speakers | route activation for /app/tabs/speakers | chiama | src/app/pages/tabs-page/routes.ts:28 | SpeakerListPage |
| 3 | Speakers | Conference data service | request for speakers with linked sessions | chiama | src/app/pages/speaker-list/speaker-list.ts:55 | this.confData.getSpeakers() |
| 4 | Conference catalog | Conference data service | speakers array linked to sessions in data.json | legge | src/app/providers/conference.service.ts:50 | data.speakers.find |
| 5 | Conference data service | Speakers | list of speakers and their sessions | trasferisce | src/app/pages/speaker-list/speaker-list.ts:56 | this.speakers.set(speakers) |
| 6 | Conference attendee | Speakers | tap on speaker header or About link | attiva | src/app/pages/speaker-list/speaker-list.html:27 | /app/tabs/speakers/speaker-details/{{speaker.id}} |
| 7 | Speakers | Speaker Detail | navigation with speakerId route parameter | chiama | src/app/pages/tabs-page/routes.ts:35 | speaker-details/:speakerId |
| 8 | Speaker Detail | Conference data service | load conference data to find speakerId | chiama | src/app/pages/speaker-detail/speaker-detail.ts:68 | this.confService.load() |
| 9 | Speaker Detail | Conference attendee | speaker biography, profile image, and social links | trasferisce | src/app/pages/speaker-detail/speaker-detail.html:33 | speaker()?.about |

### Venue map display with external tiles and marker icons

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | Conference attendee, Tabs navigation, Map, Location service, Conference data service, Conference catalog, OpenStreetMap, unpkg |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tabs navigation | Map tab button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Map | Leaflet map centered on Monona Terrace with venue markers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference attendee | Tabs navigation | selection of Map tab | attiva | src/app/pages/tabs-page/tabs-page.html:13 | tab="map" |
| 2 | Tabs navigation | Map | route activation for /app/tabs/map | chiama | src/app/pages/tabs-page/routes.ts:42 | MapPage |
| 3 | Map | Location service | load venue coordinates | chiama | src/app/pages/map/map.ts:42 | loadLocations() |
| 4 | Location service | Conference data service | request cached conference data | chiama | src/app/providers/location.service.ts:20 | this.conference.load() |
| 5 | Conference catalog | Conference data service | map venue coordinates from data.json | legge | src/app/providers/conference.service.ts:31 | assets/data/data.json |
| 6 | Location service | Map | center coordinate and venue markers | trasferisce | src/app/pages/map/map.ts:78 | getCenterLocation() |
| 7 | Map | OpenStreetMap | HTTPS tile requests for the venue map | usa | src/app/pages/map/map.ts:102 | tile.openstreetmap.org |
| 8 | Map | unpkg | Leaflet marker icon and shadow PNGs | usa | src/app/pages/map/map.ts:92 | unpkg.com/leaflet@1.9.4 |
| 9 | Map | Conference attendee | interactive Leaflet map with venue popups | trasferisce | src/app/pages/map/map.ts:112 | bindPopup |

### Conference information and about options

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Conference attendee, Tabs navigation, About, Conference catalog, Support, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tabs navigation | About tab button |
| controllo dell'interfaccia | About | Location select, Date popover, and More options popover |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | About | updated city banner, date, and Wi-Fi year |
| shown value | Support | Support screen opened when chosen from popover |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference attendee | Tabs navigation | selection of About tab | attiva | src/app/pages/tabs-page/tabs-page.html:18 | tab="about" |
| 2 | Tabs navigation | About | route activation for /app/tabs/about | chiama | src/app/pages/tabs-page/routes.ts:49 | AboutPage |
| 3 | Conference catalog | About | city banner images under /assets/img/about/ | legge | src/app/pages/about/about.scss:40 | /assets/img/about/madison.jpg |
| 4 | Conference attendee | About | location selection, date pick, or options popover tap | attiva | src/app/pages/about/about.html:8 | presentPopover($event) |
| 5 | About | Support | navigation to /support from options popover | chiama | src/app/pages/about-popover/about-popover.ts:33 | this.router.navigate(['/support']) |
| 6 | About | Browser | opening Ionic docs, showcase, or GitHub URL in new window | chiama | src/app/pages/about-popover/about-popover.ts:38 | window.open(url, '_blank') |

### Local demo sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Conference attendee, App shell and side menu, Login, User session service, User session, Schedule |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | Login form submission |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User session | hasLoggedIn and username persisted in Capacitor Preferences |
| shown value | App shell and side menu | menu switches to logged-in items |
| shown value | Schedule | Schedule tab displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference attendee | App shell and side menu | tap on Login menu item | attiva | src/app/app.component.html:43 | routerLink="/login" |
| 2 | App shell and side menu | Login | navigation to /login | chiama | src/app/app.routes.ts:25 | LoginPage |
| 3 | Conference attendee | Login | username and non-empty password submission | attiva | src/app/pages/login/login.html:48 | onLogin(loginForm) |
| 4 | Login | User session service | username to persist as logged in | chiama | src/app/pages/login/login.ts:50 | this.user.login(this.login.username) |
| 5 | User session service | User session | hasLoggedIn = 'true' and username | scrive | src/app/providers/user.service.ts:28 | Preferences.set({ key: this.HAS_LOGGED_IN |
| 6 | User session service | App shell and side menu | user:login window custom event | attiva | src/app/providers/user.service.ts:30 | new CustomEvent('user:login') |
| 7 | Login | Schedule | redirect to /app/tabs/schedule | chiama | src/app/pages/login/login.ts:51 | navigateByUrl('/app/tabs/schedule') |

### Local demo registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Conference attendee, App shell and side menu, Signup, User session service, User session, Schedule |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signup | Create button on Signup form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User session | hasLoggedIn and username persisted in Capacitor Preferences |
| shown value | Schedule | Schedule tab displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference attendee | App shell and side menu | tap on Signup menu item | attiva | src/app/app.component.html:57 | routerLink="/signup" |
| 2 | App shell and side menu | Signup | navigation to /signup | chiama | src/app/app.routes.ts:29 | SignupPage |
| 3 | Conference attendee | Signup | username and non-empty password submission | attiva | src/app/pages/signup/signup.html:45 | onSignup(signupForm) |
| 4 | Signup | User session service | new demo username | chiama | src/app/pages/signup/signup.ts:50 | this.userService.signup(this.signup.username) |
| 5 | User session service | User session | hasLoggedIn = 'true' and username | scrive | src/app/providers/user.service.ts:35 | Preferences.set({ key: this.HAS_LOGGED_IN |
| 6 | User session service | App shell and side menu | user:signup window custom event | attiva | src/app/providers/user.service.ts:37 | new CustomEvent('user:signup') |
| 7 | Signup | Schedule | redirect to /app/tabs/schedule | chiama | src/app/pages/signup/signup.ts:51 | navigateByUrl('/app/tabs/schedule') |

### Account access guard and profile update

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, dati |
| nodes | Conference attendee, Route guards, User session service, User session, Login, Account, Gravatar |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Route guards | GET /account protected by checkLoggedInGuard |
| controllo dell'interfaccia | Account | Change Username alert confirmation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Login | Login page when unauthenticated |
| shown value | Account | Account profile with Gravatar image and updated username |
| state change | User session | username updated in Capacitor Preferences |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference attendee | Route guards | navigation to /account | attiva | src/app/app.routes.ts:16 | canActivate: [checkLoggedInGuard] |
| 2 | Route guards | User session service | login state check | chiama | src/app/providers/check-logged-in.guard.ts:12 | user.isLoggedIn() |
| 3 | User session | User session service | hasLoggedIn flag | legge | src/app/providers/user.service.ts:62 | Preferences.get({ key: this.HAS_LOGGED_IN }) |
| 4 | Route guards | Login | redirect to /login when logged out | chiama | src/app/providers/check-logged-in.guard.ts:16 | router.parseUrl('/login') |
| 5 | Route guards | Account | route activation when logged in | chiama | src/app/providers/check-logged-in.guard.ts:13 | return true; |
| 6 | Account | User session service | request for stored username | chiama | src/app/pages/account/account.ts:71 | this.user.getUsername() |
| 7 | User session | User session service | stored username value | legge | src/app/providers/user.service.ts:56 | Preferences.get({ key: 'username' }) |
| 8 | Account | Gravatar | default avatar image request | usa | src/app/pages/account/account.html:14 | https://www.gravatar.com/avatar?d=mm&s=140 |
| 9 | Conference attendee | Account | tap Change Username and submit alert input | attiva | src/app/pages/account/account.html:25 | changeUsername() |
| 10 | Account | User session service | new username | chiama | src/app/pages/account/account.ts:54 | this.user.setUsername(data.username) |
| 11 | User session service | User session | updated username in Preferences | scrive | src/app/providers/user.service.ts:52 | Preferences.set({ key: 'username', value: username }) |

### Sign-out from menu or account

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Conference attendee, App shell and side menu, Account, User session service, User session, Schedule, Login |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App shell and side menu | side menu Logout item |
| controllo dell'interfaccia | Account | Account page Logout item |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User session | hasLoggedIn and username removed from Preferences |
| shown value | Schedule | Schedule shown after menu logout |
| shown value | Login | Login shown after Account logout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference attendee | App shell and side menu | tap Logout in side menu | attiva | src/app/app.component.html:36 | logout() |
| 2 | App shell and side menu | User session service | clear session request | chiama | src/app/app.component.ts:178 | this.userService.logout() |
| 3 | App shell and side menu | Schedule | navigation to /app/tabs/schedule | chiama | src/app/app.component.ts:179 | navigateByUrl('/app/tabs/schedule') |
| 4 | Conference attendee | Account | tap Logout on Account screen | attiva | src/app/pages/account/account.html:28 | logout() |
| 5 | Account | User session service | clear session request | chiama | src/app/pages/account/account.ts:81 | this.user.logout() |
| 6 | Account | Login | navigation to /login | chiama | src/app/pages/account/account.ts:82 | navigateByUrl('/login') |
| 7 | User session service | User session | removal of hasLoggedIn and username keys | scrive | src/app/providers/user.service.ts:42 | Preferences.remove({ key: this.HAS_LOGGED_IN }) |
| 8 | User session service | App shell and side menu | user:logout window custom event | attiva | src/app/providers/user.service.ts:47 | new CustomEvent('user:logout') |

### Dark mode theme toggle

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Conference attendee, App shell and side menu, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App shell and side menu | Dark Mode toggle in side menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser | dark theme class toggled on document root |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference attendee | App shell and side menu | toggle Dark Mode switch in side menu | attiva | src/app/app.component.html:66 | toggleDarkMode() |
| 2 | App shell and side menu | Browser | ion-palette-dark CSS class on documentElement | scrive | src/app/app.component.ts:198 | ion-palette-dark |

### Tutorial replay from side menu

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Conference attendee, App shell and side menu, Tutorial state, Tutorial |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App shell and side menu | Show Tutorial menu item |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Tutorial state | ion_did_tutorial reset to 'false' |
| shown value | Tutorial | onboarding carousel reopened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference attendee | App shell and side menu | tap Show Tutorial in side menu | attiva | src/app/app.component.html:73 | openTutorial() |
| 2 | Tutorial state | App shell and side menu | existing ion_did_tutorial value saved for rollback | legge | src/app/app.component.ts:184 | Preferences.get({ key: 'ion_did_tutorial' }) |
| 3 | App shell and side menu | Tutorial state | ion_did_tutorial set to 'false' (or restored if navigation cancels) | scrive | src/app/app.component.ts:185 | value: 'false' |
| 4 | App shell and side menu | Tutorial | navigation to /tutorial | chiama | src/app/app.component.ts:188 | navigateByUrl('/tutorial') |

### Support form submission and leave confirmation

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Conference attendee, App shell and side menu, Support, Route guards |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Support | Submit button and navigation away from /support |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Support | form cleared and confirmation toast shown (no network call) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference attendee | App shell and side menu | tap Support menu item | attiva | src/app/app.component.html:29 | routerLink="/support" |
| 2 | App shell and side menu | Support | navigation to /support | chiama | src/app/app.routes.ts:20 | SupportPage |
| 3 | Conference attendee | Support | support message form submission | attiva | src/app/pages/support/support.html:16 | submit(submitForm) |
| 4 | Support | Conference attendee | demo notice toast and confirmation toast | trasferisce | src/app/pages/support/support.ts:67 | Your support request has been sent. |
| 5 | Support | Route guards | deactivate check on navigation away with unsent text | chiama | src/app/app.routes.ts:21 | canDeactivateSupportPage |
| 6 | Route guards | Conference attendee | Leave this page confirmation alert | trasferisce | src/app/providers/can-deactivate-support.guard.ts:15 | Leave this page? |

### Speaker contact and profile sharing

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Conference attendee, Speaker Detail, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Speaker Detail | Contact, Share, and social chip controls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser | mailto:/tel:/social link opened or speaker Twitter URL copied to clipboard |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference attendee | Speaker Detail | tap Contact, Share, or social profile chip | attiva | src/app/pages/speaker-detail/speaker-detail.html:10 | openContact(speaker) |
| 2 | Speaker Detail | Browser | mailto:/tel: launch, Twitter clipboard copy, or external social window | chiama | src/app/pages/speaker-detail/speaker-detail.ts:118 | window.open('mailto:' + speaker.email) |

### Session link sharing

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Conference attendee, Session Detail, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Session Detail | Share action sheet Copy Link option |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser | current session URL written to clipboard |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference attendee | Session Detail | tap Share button and Copy Link | attiva | src/app/pages/session-detail/session-detail.html:14 | shareSession() |
| 2 | Session Detail | Browser | current session URL copied to clipboard | chiama | src/app/pages/session-detail/session-detail.ts:113 | navigator.clipboard.writeText(link) |

### Simulated social sharing from schedule

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Conference attendee, Schedule |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Schedule | Share FAB Vimeo, Instagram, Twitter, and Facebook buttons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Schedule | 1-second loading indicator with no outbound network request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference attendee | Schedule | tap social share FAB network button | attiva | src/app/pages/schedule/schedule.html:98 | openSocial('Vimeo') |
| 2 | Schedule | Conference attendee | simulated 1-second Posting loading indicator | trasferisce | src/app/pages/schedule/schedule.ts:224 | Posting to |

### Hybrid application startup and native splash handoff

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, hardware |
| nodes | Android device, Android WebView host, iOS device, iOS WebView host, App shell and side menu, User session service, User session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Android WebView host | Android LAUNCHER intent on MainActivity |
| evento del sistema operativo | iOS WebView host | iOS UIScene willConnectTo |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | App shell and side menu | native splash screen and status bar hidden and login menu initialized |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Android device | Android WebView host | launcher MAIN intent | attiva | android/app/src/main/AndroidManifest.xml:18 | android.intent.action.MAIN |
| 2 | Android WebView host | App shell and side menu | Capacitor BridgeActivity loads www bundle in WebView | chiama | android/app/src/main/java/io/ionic/conference/angular/MainActivity.java:5 | extends BridgeActivity |
| 3 | iOS device | iOS WebView host | UIKit window scene launch | attiva | ios/App/App/SceneDelegate.swift:11 | CAPBridgeViewController() |
| 4 | iOS WebView host | App shell and side menu | Capacitor loads www bundle in WKWebView | chiama | capacitor.config.ts:6 | webDir: 'www' |
| 5 | App shell and side menu | User session service | startup login state check | chiama | src/app/app.component.ts:152 | this.userService.isLoggedIn() |
| 6 | User session | User session service | persisted hasLoggedIn flag | legge | src/app/providers/user.service.ts:62 | Preferences.get({ key: this.HAS_LOGGED_IN }) |
| 7 | App shell and side menu | Android WebView host | StatusBar.hide and SplashScreen.hide on hybrid platform | chiama | src/app/app.component.ts:145 | StatusBar.hide() |
| 8 | App shell and side menu | iOS WebView host | StatusBar.hide and SplashScreen.hide on hybrid platform | chiama | src/app/app.component.ts:146 | SplashScreen.hide() |

### Service worker update notification

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, operativo |
| nodes | Service worker, App shell and side menu, Conference attendee, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Service worker | SwUpdate.versionUpdates event in production PWA |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser | updated service worker activated and page reloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Service worker | App shell and side menu | versionUpdates notification from ngsw-worker.js | attiva | src/app/app.component.ts:121 | this.swUpdate.versionUpdates.subscribe |
| 2 | App shell and side menu | Conference attendee | Update available toast with Reload button | trasferisce | src/app/app.component.ts:123 | Update available! |
| 3 | Conference attendee | App shell and side menu | toast dismissal | attiva | src/app/app.component.ts:136 | onDidDismiss() |
| 4 | App shell and side menu | Service worker | activateUpdate call | chiama | src/app/app.component.ts:137 | this.swUpdate.activateUpdate() |
| 5 | App shell and side menu | Browser | page reload | chiama | src/app/app.component.ts:138 | window.location.reload() |

### Pull-request lint, build, unit, and E2E verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI workflow, npm, Web app, Unit tests, End-to-end tests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflow | pull_request trigger on CI.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CI workflow | lint, build, unit, and Playwright E2E check status plus HTML report artifact |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | pull request event | attiva | .github/workflows/CI.yml:7 | on: [pull_request] |
| 2 | Github Actions | CI workflow | dispatch of lint, test, and e2e jobs | attiva | .github/workflows/CI.yml:15 | lint: |
| 3 | CI workflow | npm | npm ci locked dependency install | usa | .github/workflows/CI.yml:27 | run: npm ci |
| 4 | CI workflow | Web app | lint checks and production Angular build | chiama | .github/workflows/CI.yml:47 | npm run build -- --configuration=production |
| 5 | CI workflow | Unit tests | Vitest unit test run on Windows and macOS | chiama | .github/workflows/CI.yml:49 | run: npm run test:unit |
| 6 | CI workflow | End-to-end tests | Playwright Chromium test run on Ubuntu | chiama | .github/workflows/CI.yml:66 | run: npm run test:e2e |
| 7 | End-to-end tests | Web app | production Angular dev server on port 4312 driven by browser tests | chiama | playwright.config.ts:29 | --port 4312 |

### Automated Capacitor native project sync

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Renovate configuration, Renovate, GitHub, Github Actions, Capacitor sync workflow, npm, Web app, Android Gradle build, iOS Capacitor Swift package |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Renovate configuration | Monday 6-10am ET Renovate schedule |
| evento del repository | Capacitor sync workflow | push to renovate/**capacitor** branch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | synced android/ and ios/ changes pushed to the Renovate branch |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Renovate configuration | Renovate | weekly schedule and pinned @capacitor/** package rules | legge | renovate.json:10 | "schedule": ["* 6-10 * * 1"] |
| 2 | Renovate | GitHub | push to renovate/**capacitor** branch | scrive | .github/workflows/capacitor-sync.yml:9 | renovate/**capacitor** |
| 3 | GitHub | Github Actions | branch push trigger | attiva | .github/workflows/capacitor-sync.yml:7 | push: |
| 4 | Github Actions | Capacitor sync workflow | sync job started on macOS-latest | attiva | .github/workflows/capacitor-sync.yml:22 | runs-on: macOS-latest |
| 5 | Capacitor sync workflow | npm | npm ci package installation | usa | .github/workflows/capacitor-sync.yml:34 | run: npm ci |
| 6 | Capacitor sync workflow | Web app | Angular web bundle build | chiama | .github/workflows/capacitor-sync.yml:36 | run: npm run build |
| 7 | Capacitor sync workflow | Android Gradle build | regenerated Android Capacitor settings and plugin references | scrive | .github/workflows/capacitor-sync.yml:38 | run: npx cap sync |
| 8 | Capacitor sync workflow | iOS Capacitor Swift package | regenerated CapApp-SPM and resolved Package.resolved | scrive | .github/workflows/capacitor-sync.yml:40 | xcodebuild -resolvePackageDependencies |
| 9 | iOS Capacitor Swift package | GitHub | fetch capacitor-swift-pm.git exact 8.6.2 | usa | ios/App/CapApp-SPM/Package.swift:14 | capacitor-swift-pm.git |
| 10 | Capacitor sync workflow | GitHub | committed android and ios native project updates | scrive | .github/workflows/capacitor-sync.yml:51 | git push |

### Android native build and test

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Android Gradle build, Google Maven, Maven Central, Android WebView host, Android tests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Android Gradle build | Gradle wrapper invocation in android/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Android WebView host | Android APK assembled after npx cap sync |
| returned value | Android tests | unit and instrumented test results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Android Gradle build | Gradle wrapper build or test invocation | attiva | android/gradlew:1 | #!/bin/sh |
| 2 | Android Gradle build | Google Maven | Android Gradle plugin and AndroidX libraries | usa | android/build.gradle:6 | google() |
| 3 | Android Gradle build | Maven Central | JUnit and JVM dependencies | usa | android/build.gradle:7 | mavenCentral() |
| 4 | Android Gradle build | Android WebView host | compiled Android application package | scrive | android/app/build.gradle:1 | com.android.application |
| 5 | Android Gradle build | Android tests | JUnit and AndroidJUnitRunner test execution | chiama | android/app/build.gradle:12 | AndroidJUnitRunner |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |
| angular-project | . | angular.json |
| gradle-project | android | android/build.gradle |
| gradle-project | android/app | android/app/build.gradle |
| xcode-target | ios/App | ios/App/App.xcodeproj/project.pbxproj |
| swift-package | ios/App/CapApp-SPM | ios/App/CapApp-SPM/Package.swift |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | build | lint | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ionic-angular-conference-app | . | npm | package.json | package-lock.json | typescript, javascript, html, scss | `[{"tool": "node", "version": "26", "declared_in": ".nvmrc"}, {"tool": "node", "version": "^22.22.3 \|\| ^24.15.0 \|\| >=26.0.0", "declared_in": "package.json"}]` | angular, ionic, ionicons, capacitorjs, leaflet, rxjs, typescript, sass, pwa, vitest, jsdom, playwright, eslint, prettier, stylelint, npm, github.actions, renovate | `{"command": "ng serve", "declared_in": "package.json", "port": null}` | `{"command": "ng build", "declared_in": "package.json"}` | `{"command": "npm run eslint && npm run lint:sass && npm run typecheck:e2e && npm run prettier -- --check", "declared_in": "package.json"}` | `{"command": "npm run test:unit && npm run test:e2e", "declared_in": "package.json", "runner": "vitest+playwright"}` |
| : | android | gradle | android/build.gradle |  | groovy, shell, batchfile | `[{"tool": "gradle", "version": "8.14.3", "declared_in": "android/gradle/wrapper/gradle-wrapper.properties"}]` | gradle, android, capacitorjs, google-services |  |  |  |  |
| :app | android/app | gradle | android/app/build.gradle |  | java, groovy, xml | `[{"tool": "java", "version": "21", "declared_in": "android/app/capacitor.build.gradle"}]` | android, androidx, capacitorjs, gradle, java, junit, espresso |  | `{"command": "./gradlew assembleDebug", "declared_in": "android/app/build.gradle"}` |  | `{"command": "./gradlew testDebugUnitTest", "declared_in": "android/app/build.gradle", "runner": "junit", "source": "convention"}` |
| App | ios/App | xcode | ios/App/App.xcodeproj/project.pbxproj | ios/App/App.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved | swift, xml | `[{"tool": "swift", "version": "5.0", "declared_in": "ios/App/App.xcodeproj/project.pbxproj"}]` | ios, swift, uikit, xcode, swiftpm, capacitorjs |  |  |  |  |
| CapApp-SPM | ios/App/CapApp-SPM | swiftpm | ios/App/CapApp-SPM/Package.swift | ios/App/App.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved | swift | `[{"tool": "swift", "version": "5.9", "declared_in": "ios/App/CapApp-SPM/Package.swift"}]` | ios, swift, swiftpm, capacitorjs |  |  |  |  |

## 7. Edges between modules

| kind | from | to | at | note |
| --- | --- | --- | --- | --- |
| gradle-subproject | : | :app | android/settings.gradle:1 |  |
| swiftpm-local-package | App | CapApp-SPM | ios/App/App.xcodeproj/project.pbxproj:365 |  |
| capacitor-web-bundle | :app | ionic-angular-conference-app | capacitor.config.ts:6 | npx cap sync copies www/ from angular.json into android/app/src/main/assets/public |
| capacitor-web-bundle | App | ionic-angular-conference-app | capacitor.config.ts:6 | npx cap sync copies www/ from angular.json into ios/App/App/public |

## 8. External services and projects

| name | type | declared_in | url | used_by | registry |
| --- | --- | --- | --- | --- | --- |
| OpenStreetMap | servizio o API | src/app/pages/map/map.ts:102 | https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png | src/app/pages/map/map.ts::MapPage.initializeMap |  |
| unpkg | servizio o API | src/app/pages/map/map.ts:92, src/app/pages/map/map.ts:96 | https://unpkg.com | src/app/pages/map/map.ts::MapPage.initializeMap |  |
| Gravatar | servizio o API | src/app/pages/account/account.html:14 | https://www.gravatar.com/avatar?d=mm&s=140 | src/app/pages/account/account.html | gravatar |
| Github Actions | servizio o API | .github/workflows/CI.yml, .github/workflows/capacitor-sync.yml |  |  | github.actions |
| Renovate | servizio o API | renovate.json |  |  | renovate |
| GitHub | servizio o API | ios/App/CapApp-SPM/Package.swift:14, .github/workflows/capacitor-sync.yml:51 | https://github.com | ios/App/CapApp-SPM/Package.swift, .github/workflows/capacitor-sync.yml | github |
| npm | servizio o API | package.json, package-lock.json, .github/workflows/CI.yml:27 |  | .github/workflows/CI.yml, .github/workflows/capacitor-sync.yml | npm |
| Google Maven | servizio o API | android/build.gradle:6, android/build.gradle:22 |  | android/build.gradle, android/app/build.gradle |  |
| Maven Central | servizio o API | android/build.gradle:7, android/build.gradle:23 |  | android/build.gradle, android/app/build.gradle |  |

## 9. Entry points

### route

| kind | module | method | path | literal | handler | at | middleware | auth | prefix_at | static |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| redirect to /tutorial | ionic-angular-conference-app | GET | / | path: '' |  | src/app/app.routes.ts:9 |  |  |  |  |
| client page | ionic-angular-conference-app | GET | /tutorial | tutorial | src/app/pages/tutorial/tutorial.ts::TutorialPage | src/app/app.routes.ts:36 | src/app/providers/check-tutorial.guard.ts::checkTutorialGuard |  |  |  |
| client page | ionic-angular-conference-app | GET | /account | account | src/app/pages/account/account.ts::AccountPage | src/app/app.routes.ts:14 | src/app/providers/check-logged-in.guard.ts::checkLoggedInGuard | client-side Preferences hasLoggedIn |  |  |
| client page | ionic-angular-conference-app | GET | /support | support | src/app/pages/support/support.ts::SupportPage | src/app/app.routes.ts:19 | src/app/providers/can-deactivate-support.guard.ts::canDeactivateSupportPage |  |  |  |
| client page | ionic-angular-conference-app | GET | /login | login | src/app/pages/login/login.ts::LoginPage | src/app/app.routes.ts:24 |  |  |  |  |
| client page | ionic-angular-conference-app | GET | /signup | signup | src/app/pages/signup/signup.ts::SignupPage | src/app/app.routes.ts:28 |  |  |  |  |
| redirect to /app/tabs/schedule | ionic-angular-conference-app | GET | /app/tabs | redirectTo: '/app/tabs/schedule' | src/app/pages/tabs-page/tabs-page.ts::TabsPage | src/app/pages/tabs-page/routes.ts:55 |  |  | src/app/app.routes.ts:32 |  |
| client page | ionic-angular-conference-app | GET | /app/tabs/schedule | schedule | src/app/pages/schedule/schedule.ts::SchedulePage | src/app/pages/tabs-page/routes.ts:11 |  |  | src/app/app.routes.ts:32 |  |
| client page | ionic-angular-conference-app | GET | /app/tabs/schedule/session/:sessionId | session/:sessionId | src/app/pages/session-detail/session-detail.ts::SessionDetailPage | src/app/pages/tabs-page/routes.ts:18 |  |  | src/app/app.routes.ts:32 |  |
| client page | ionic-angular-conference-app | GET | /app/tabs/speakers | speakers | src/app/pages/speaker-list/speaker-list.ts::SpeakerListPage | src/app/pages/tabs-page/routes.ts:24 |  |  | src/app/app.routes.ts:32 |  |
| client page | ionic-angular-conference-app | GET | /app/tabs/speakers/session/:sessionId | session/:sessionId | src/app/pages/session-detail/session-detail.ts::SessionDetailPage | src/app/pages/tabs-page/routes.ts:31 |  |  | src/app/app.routes.ts:32 |  |
| client page | ionic-angular-conference-app | GET | /app/tabs/speakers/speaker-details/:speakerId | speaker-details/:speakerId | src/app/pages/speaker-detail/speaker-detail.ts::SpeakerDetailPage | src/app/pages/tabs-page/routes.ts:35 |  |  | src/app/app.routes.ts:32 |  |
| client page | ionic-angular-conference-app | GET | /app/tabs/map | map | src/app/pages/map/map.ts::MapPage | src/app/pages/tabs-page/routes.ts:41 |  |  | src/app/app.routes.ts:32 |  |
| client page | ionic-angular-conference-app | GET | /app/tabs/about | about | src/app/pages/about/about.ts::AboutPage | src/app/pages/tabs-page/routes.ts:45 |  |  | src/app/app.routes.ts:32 |  |
| static data asset | ionic-angular-conference-app | GET | /assets/data/data.json | "input": "src/assets" |  | angular.json:64 |  |  |  | src/assets/data/data.json |

### page

| kind | module | template | route | title | rendered_by | layout | opened_by | also | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | ionic-angular-conference-app | src/app/pages/tutorial/tutorial.html | /tutorial | Welcome to ICA | src/app/pages/tutorial/tutorial.ts::TutorialPage |  |  |  |  |
|  | ionic-angular-conference-app | src/app/pages/schedule/schedule.html | /app/tabs/schedule | Schedule | src/app/pages/schedule/schedule.ts::SchedulePage | TabsPage |  |  |  |
| modal | ionic-angular-conference-app | src/app/pages/schedule-filter/schedule-filter.html |  | Filter Sessions | src/app/pages/schedule-filter/schedule-filter.ts::ScheduleFilterPage |  | src/app/pages/schedule/schedule.ts::SchedulePage.presentFilter |  |  |
|  | ionic-angular-conference-app | src/app/pages/session-detail/session-detail.html | /app/tabs/schedule/session/:sessionId | {session.name} | src/app/pages/session-detail/session-detail.ts::SessionDetailPage | TabsPage |  | /app/tabs/speakers/session/:sessionId |  |
|  | ionic-angular-conference-app | src/app/pages/speaker-list/speaker-list.html | /app/tabs/speakers | Speakers | src/app/pages/speaker-list/speaker-list.ts::SpeakerListPage | TabsPage |  |  |  |
|  | ionic-angular-conference-app | src/app/pages/speaker-detail/speaker-detail.html | /app/tabs/speakers/speaker-details/:speakerId | {speaker.name} | src/app/pages/speaker-detail/speaker-detail.ts::SpeakerDetailPage | TabsPage |  |  |  |
|  | ionic-angular-conference-app | src/app/pages/map/map.ts | /app/tabs/map | Map | src/app/pages/map/map.ts::MapPage | TabsPage |  |  | inline template; src/app/pages/map/map.html is unused |
|  | ionic-angular-conference-app | src/app/pages/about/about.html | /app/tabs/about | About | src/app/pages/about/about.ts::AboutPage | TabsPage |  |  |  |
| popover | ionic-angular-conference-app | src/app/pages/about-popover/about-popover.ts |  |  | src/app/pages/about-popover/about-popover.ts::PopoverPage |  | src/app/pages/about/about.ts::AboutPage.presentPopover |  |  |
|  | ionic-angular-conference-app | src/app/pages/login/login.html | /login | Login | src/app/pages/login/login.ts::LoginPage |  |  |  |  |
|  | ionic-angular-conference-app | src/app/pages/signup/signup.html | /signup | Signup | src/app/pages/signup/signup.ts::SignupPage |  |  |  |  |
|  | ionic-angular-conference-app | src/app/pages/account/account.html | /account | Account | src/app/pages/account/account.ts::AccountPage |  |  |  |  |
|  | ionic-angular-conference-app | src/app/pages/support/support.html | /support | Support | src/app/pages/support/support.ts::SupportPage |  |  |  |  |

### layout

| module | template | symbol | at | title |
| --- | --- | --- | --- | --- |
| ionic-angular-conference-app | src/app/app.component.html | src/app/app.component.ts::AppComponent | src/app/app.component.ts:67 | Ionic Conference App |
| ionic-angular-conference-app | src/app/pages/tabs-page/tabs-page.html | src/app/pages/tabs-page/tabs-page.ts::TabsPage | src/app/pages/tabs-page/tabs-page.ts:11 |  |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| Schedule / Speakers / Map / About (side menu) | src/app/app.component.html | src/app/app.component.html:9 | navigates to /app/tabs/schedule, /app/tabs/speakers, /app/tabs/map, or /app/tabs/about |  |
| Account (side menu) | src/app/app.component.html | src/app/app.component.html:22 | navigates to /account (when logged in) |  |
| Support (side menu, logged in) | src/app/app.component.html | src/app/app.component.html:29 | navigates to /support |  |
| Logout (side menu) | src/app/app.component.html | src/app/app.component.html:36 | clears Preferences session and navigates to /app/tabs/schedule | src/app/app.component.ts::AppComponent.logout |
| Login (side menu) | src/app/app.component.html | src/app/app.component.html:43 | navigates to /login (when logged out) |  |
| Support (side menu, logged out) | src/app/app.component.html | src/app/app.component.html:50 | navigates to /support |  |
| Signup (side menu) | src/app/app.component.html | src/app/app.component.html:57 | navigates to /signup (when logged out) |  |
| Dark Mode | src/app/app.component.html | src/app/app.component.html:66 | toggles ion-palette-dark on documentElement | src/app/app.component.ts::AppComponent.toggleDarkMode |
| Show Tutorial | src/app/app.component.html | src/app/app.component.html:73 | sets ion_did_tutorial='false' and navigates to /tutorial | src/app/app.component.ts::AppComponent.openTutorial |
| Schedule tab | src/app/pages/tabs-page/tabs-page.html | src/app/pages/tabs-page/tabs-page.html:3 | opens /app/tabs/schedule |  |
| Speakers tab | src/app/pages/tabs-page/tabs-page.html | src/app/pages/tabs-page/tabs-page.html:8 | opens /app/tabs/speakers |  |
| Map tab | src/app/pages/tabs-page/tabs-page.html | src/app/pages/tabs-page/tabs-page.html:13 | opens /app/tabs/map |  |
| About tab | src/app/pages/tabs-page/tabs-page.html | src/app/pages/tabs-page/tabs-page.html:18 | opens /app/tabs/about |  |
| Skip | src/app/pages/tutorial/tutorial.html | src/app/pages/tutorial/tutorial.html:4 | navigates to /app/tabs/schedule and sets ion_did_tutorial='true' | src/app/pages/tutorial/tutorial.ts::TutorialPage.startApp |
| Continue | src/app/pages/tutorial/tutorial.html | src/app/pages/tutorial/tutorial.html:44 | navigates to /app/tabs/schedule and sets ion_did_tutorial='true' | src/app/pages/tutorial/tutorial.ts::TutorialPage.startApp |
| All / Favorites segment | src/app/pages/schedule/schedule.html | src/app/pages/schedule/schedule.html:8 | switches timeline between all and favorited sessions | src/app/pages/schedule/schedule.ts::SchedulePage.updateSchedule |
| Search | src/app/pages/schedule/schedule.html | src/app/pages/schedule/schedule.html:15 | filters timeline by session name | src/app/pages/schedule/schedule.ts::SchedulePage.updateSchedule |
| Filter | src/app/pages/schedule/schedule.html | src/app/pages/schedule/schedule.html:29 | opens Filter Sessions modal | src/app/pages/schedule/schedule.ts::SchedulePage.presentFilter |
| Session item | src/app/pages/schedule/schedule.html | src/app/pages/schedule/schedule.html:70 | navigates to /app/tabs/schedule/session/:sessionId |  |
| Favorite (swipe) | src/app/pages/schedule/schedule.html | src/app/pages/schedule/schedule.html:78 | adds session to favorites or prompts to remove | src/app/pages/schedule/schedule.ts::SchedulePage.addFavorite |
| Remove (swipe) | src/app/pages/schedule/schedule.html | src/app/pages/schedule/schedule.html:80 | prompts to remove session from favorites | src/app/pages/schedule/schedule.ts::SchedulePage.removeFavorite |
| Share FAB (Vimeo / Instagram / Twitter / Facebook) | src/app/pages/schedule/schedule.html | src/app/pages/schedule/schedule.html:98 | displays simulated 1-second Posting loading spinner | src/app/pages/schedule/schedule.ts::SchedulePage.openSocial |
| Cancel / Reset / Done / Select All / Deselect All | src/app/pages/schedule-filter/schedule-filter.html | src/app/pages/schedule-filter/schedule-filter.html:14 | updates or dismisses excluded conference tracks | src/app/pages/schedule-filter/schedule-filter.ts::ScheduleFilterPage.applyFilters |
| Favorite star (Session Detail) | src/app/pages/session-detail/session-detail.html | src/app/pages/session-detail/session-detail.html:7 | toggles session in UserService.favorites | src/app/pages/session-detail/session-detail.ts::SessionDetailPage.toggleFavorite |
| Share (Session Detail) | src/app/pages/session-detail/session-detail.html | src/app/pages/session-detail/session-detail.html:14 | opens share sheet copying window.location.href to clipboard | src/app/pages/session-detail/session-detail.ts::SessionDetailPage.shareSession |
| Watch / Add to Calendar / Mark as Unwatched / Download Video / Leave Feedback | src/app/pages/session-detail/session-detail.html | src/app/pages/session-detail/session-detail.html:38 | logs placeholder action name to console | src/app/pages/session-detail/session-detail.ts::SessionDetailPage.sessionClick |
| Speaker header / About speaker | src/app/pages/speaker-list/speaker-list.html | src/app/pages/speaker-list/speaker-list.html:27 | navigates to /app/tabs/speakers/speaker-details/:speakerId |  |
| Speaker session link | src/app/pages/speaker-list/speaker-list.html | src/app/pages/speaker-list/speaker-list.html:42 | navigates to /app/tabs/speakers/session/:sessionId |  |
| Contact (Speaker Detail) | src/app/pages/speaker-detail/speaker-detail.html | src/app/pages/speaker-detail/speaker-detail.html:10 | opens action sheet with mailto: and tel: links | src/app/pages/speaker-detail/speaker-detail.ts::SpeakerDetailPage.openContact |
| Share (Speaker Detail) | src/app/pages/speaker-detail/speaker-detail.html | src/app/pages/speaker-detail/speaker-detail.html:13 | opens action sheet copying Twitter URL to clipboard | src/app/pages/speaker-detail/speaker-detail.ts::SpeakerDetailPage.openSpeakerShare |
| Twitter / GitHub / Instagram chips | src/app/pages/speaker-detail/speaker-detail.html | src/app/pages/speaker-detail/speaker-detail.html:42 | opens external Twitter, GitHub, or Instagram profile via window.open | src/app/pages/speaker-detail/speaker-detail.ts::SpeakerDetailPage.openExternalUrl |
| More options (About) | src/app/pages/about/about.html | src/app/pages/about/about.html:8 | opens PopoverPage with Ionic links and Support shortcut | src/app/pages/about/about.ts::AboutPage.presentPopover |
| Location select / Date picker (About) | src/app/pages/about/about.html | src/app/pages/about/about.html:38 | switches displayed conference city banner, date, and Wi-Fi year |  |
| Learn Ionic / Documentation / Showcase / GitHub Repo | src/app/pages/about-popover/about-popover.ts | src/app/pages/about-popover/about-popover.ts:8 | opens external ionicframework.com or github.com link via window.open | src/app/pages/about-popover/about-popover.ts::PopoverPage.close |
| Support (About popover) | src/app/pages/about-popover/about-popover.ts | src/app/pages/about-popover/about-popover.ts:20 | navigates to /support | src/app/pages/about-popover/about-popover.ts::PopoverPage.support |
| Login submit | src/app/pages/login/login.html | src/app/pages/login/login.html:48 | persists demo login in Preferences and navigates to /app/tabs/schedule | src/app/pages/login/login.ts::LoginPage.onLogin |
| Signup button (Login page) | src/app/pages/login/login.html | src/app/pages/login/login.html:51 | navigates to /signup | src/app/pages/login/login.ts::LoginPage.onSignup |
| Create (Signup submit) | src/app/pages/signup/signup.html | src/app/pages/signup/signup.html:45 | persists demo signup in Preferences and navigates to /app/tabs/schedule | src/app/pages/signup/signup.ts::SignupPage.onSignup |
| Update Picture / Change Password | src/app/pages/account/account.html | src/app/pages/account/account.html:24 | logs placeholder click to console | src/app/pages/account/account.ts::AccountPage.updatePicture |
| Change Username | src/app/pages/account/account.html | src/app/pages/account/account.html:25 | prompts for username and saves it in Preferences | src/app/pages/account/account.ts::AccountPage.changeUsername |
| Support (Account page) | src/app/pages/account/account.html | src/app/pages/account/account.html:27 | navigates to /support | src/app/pages/account/account.ts::AccountPage.support |
| Logout (Account page) | src/app/pages/account/account.html | src/app/pages/account/account.html:28 | clears Preferences session and navigates to /login | src/app/pages/account/account.ts::AccountPage.logout |
| Submit (Support page) | src/app/pages/support/support.html | src/app/pages/support/support.html:16 | resets form and shows confirmation toast without network call | src/app/pages/support/support.ts::SupportPage.submit |

### main

| module | what | symbol | at |
| --- | --- | --- | --- |
| ionic-angular-conference-app | bootstraps standalone Angular/Ionic app, router, HttpClient, and service worker | src/main.ts::bootstrapApplication | src/main.ts:24 |
| :app | Android Capacitor launcher BridgeActivity | android/app/src/main/java/io/ionic/conference/angular/MainActivity.java::MainActivity | android/app/src/main/java/io/ionic/conference/angular/MainActivity.java:5 |
| App | iOS UIApplicationMain delegate | ios/App/App/AppDelegate.swift::AppDelegate | ios/App/App/AppDelegate.swift:5 |
| App | iOS UISceneDelegate mounting CAPBridgeViewController | ios/App/App/SceneDelegate.swift::SceneDelegate | ios/App/App/SceneDelegate.swift:4 |

### event

| name | module | what | handler | at |
| --- | --- | --- | --- | --- |
| user:login | ionic-angular-conference-app |  | src/app/app.component.ts::AppComponent.listenForLoginEvents | src/app/app.component.ts:164 |
| user:signup | ionic-angular-conference-app |  | src/app/app.component.ts::AppComponent.listenForLoginEvents | src/app/app.component.ts:168 |
| user:logout | ionic-angular-conference-app |  | src/app/app.component.ts::AppComponent.listenForLoginEvents | src/app/app.component.ts:172 |
| swUpdate.versionUpdates | ionic-angular-conference-app |  | src/app/app.component.ts::AppComponent.ngOnInit | src/app/app.component.ts:121 |
| platform.ready | ionic-angular-conference-app |  | src/app/app.component.ts::AppComponent.initializeApp | src/app/app.component.ts:143 |
| pull_request | ionic-angular-conference-app | GitHub Actions CI trigger |  | .github/workflows/CI.yml:7 |
| push (renovate/**capacitor**) | ionic-angular-conference-app | GitHub Actions Capacitor sync trigger |  | .github/workflows/capacitor-sync.yml:7 |

### scheduled

| name | module | schedule | at |
| --- | --- | --- | --- |
| Renovate dependency updates | ionic-angular-conference-app | * 6-10 * * 1 (America/New_York) | renovate.json:10 |
| Renovate lockfile maintenance | ionic-angular-conference-app | before 4am on monday | renovate.json:18 |
| Renovate Angular monthly group | ionic-angular-conference-app | * 6-10 1 * * (America/New_York) | renovate.json:34 |

### test

| module | runner | at |
| --- | --- | --- |
| ionic-angular-conference-app | vitest | src/app/app.component.spec.ts |
| ionic-angular-conference-app | vitest | src/app/pages/account/account.spec.ts |
| ionic-angular-conference-app | vitest | src/app/pages/login/login.spec.ts |
| ionic-angular-conference-app | vitest | src/app/pages/schedule/schedule.spec.ts |
| ionic-angular-conference-app | vitest | src/app/pages/schedule-filter/schedule-filter.spec.ts |
| ionic-angular-conference-app | vitest | src/app/pages/session-detail/session-detail.spec.ts |
| ionic-angular-conference-app | vitest | src/app/pages/signup/signup.spec.ts |
| ionic-angular-conference-app | vitest | src/app/pages/speaker-detail/speaker-detail.spec.ts |
| ionic-angular-conference-app | vitest | src/app/pages/speaker-list/speaker-list.spec.ts |
| ionic-angular-conference-app | vitest | src/app/pages/support/support.spec.ts |
| ionic-angular-conference-app | vitest | src/app/pages/tabs-page/tabs-page.spec.ts |
| ionic-angular-conference-app | vitest | src/app/pages/tutorial/tutorial.spec.ts |
| ionic-angular-conference-app | vitest | src/app/providers/can-deactivate-support.guard.spec.ts |
| ionic-angular-conference-app | vitest | src/app/providers/check-logged-in.guard.spec.ts |
| ionic-angular-conference-app | vitest | src/app/providers/check-tutorial.guard.spec.ts |
| ionic-angular-conference-app | vitest | src/app/providers/conference.service.spec.ts |
| ionic-angular-conference-app | vitest | src/app/providers/location.service.spec.ts |
| ionic-angular-conference-app | vitest | src/app/providers/user.service.spec.ts |
| ionic-angular-conference-app | playwright | e2e/account.spec.ts |
| ionic-angular-conference-app | playwright | e2e/navigation.spec.ts |
| ionic-angular-conference-app | playwright | e2e/schedule.spec.ts |
| ionic-angular-conference-app | playwright | e2e/session-detail.spec.ts |
| ionic-angular-conference-app | playwright | e2e/speakers.spec.ts |
| ionic-angular-conference-app | playwright | e2e/tutorial.spec.ts |
| :app | junit | android/app/src/test/java/com/getcapacitor/myapp/ExampleUnitTest.java |
| :app | espresso | android/app/src/androidTest/java/com/getcapacitor/myapp/ExampleInstrumentedTest.java |

## 10. Routes and their callers

| kind | module | method | path | caller | handler |
| --- | --- | --- | --- | --- | --- |
| HttpClient.get static asset | ionic-angular-conference-app | GET | /assets/data/data.json | src/app/providers/conference.service.ts:31 |  |
| e2e navigation | ionic-angular-conference-app | GET | / | e2e/tutorial.spec.ts:16 |  |
| redirect | ionic-angular-conference-app | GET | /tutorial | src/app/app.routes.ts:10 | src/app/pages/tutorial/tutorial.ts::TutorialPage |
| router navigation | ionic-angular-conference-app | GET | /tutorial | src/app/app.component.ts:188 | src/app/pages/tutorial/tutorial.ts::TutorialPage |
| side menu link | ionic-angular-conference-app | GET | /app/tabs/schedule | src/app/app.component.ts:78 | src/app/pages/schedule/schedule.ts::SchedulePage |
| tab button | ionic-angular-conference-app | GET | /app/tabs/schedule | src/app/pages/tabs-page/tabs-page.html:3 | src/app/pages/schedule/schedule.ts::SchedulePage |
| redirect | ionic-angular-conference-app | GET | /app/tabs/schedule | src/app/pages/tabs-page/routes.ts:55 | src/app/pages/schedule/schedule.ts::SchedulePage |
| guard redirect | ionic-angular-conference-app | GET | /app/tabs/schedule | src/app/providers/check-tutorial.guard.ts:14 | src/app/pages/schedule/schedule.ts::SchedulePage |
| router navigation | ionic-angular-conference-app | GET | /app/tabs/schedule | src/app/pages/tutorial/tutorial.ts:29 | src/app/pages/schedule/schedule.ts::SchedulePage |
| redirect | ionic-angular-conference-app | GET | /app/tabs/schedule | src/app/pages/tutorial/tutorial.ts:36 | src/app/pages/schedule/schedule.ts::SchedulePage |
| router navigation | ionic-angular-conference-app | GET | /app/tabs/schedule | src/app/pages/login/login.ts:51 | src/app/pages/schedule/schedule.ts::SchedulePage |
| router navigation | ionic-angular-conference-app | GET | /app/tabs/schedule | src/app/pages/signup/signup.ts:51 | src/app/pages/schedule/schedule.ts::SchedulePage |
| router navigation | ionic-angular-conference-app | GET | /app/tabs/schedule | src/app/app.component.ts:179 | src/app/pages/schedule/schedule.ts::SchedulePage |
| back button defaultHref | ionic-angular-conference-app | GET | /app/tabs/schedule | src/app/pages/session-detail/session-detail.ts:79 | src/app/pages/schedule/schedule.ts::SchedulePage |
| e2e navigation | ionic-angular-conference-app | GET | /app/tabs/schedule | e2e/helpers.ts:24 | src/app/pages/schedule/schedule.ts::SchedulePage |
| routerLink | ionic-angular-conference-app | GET | /app/tabs/schedule/session/:sessionId | src/app/pages/schedule/schedule.html:70 | src/app/pages/session-detail/session-detail.ts::SessionDetailPage |
| e2e navigation | ionic-angular-conference-app | GET | /app/tabs/schedule/session/:sessionId | e2e/session-detail.spec.ts:34 | src/app/pages/session-detail/session-detail.ts::SessionDetailPage |
| side menu link | ionic-angular-conference-app | GET | /app/tabs/speakers | src/app/app.component.ts:83 | src/app/pages/speaker-list/speaker-list.ts::SpeakerListPage |
| tab button | ionic-angular-conference-app | GET | /app/tabs/speakers | src/app/pages/tabs-page/tabs-page.html:8 | src/app/pages/speaker-list/speaker-list.ts::SpeakerListPage |
| back button defaultHref | ionic-angular-conference-app | GET | /app/tabs/speakers | src/app/pages/speaker-detail/speaker-detail.html:5 | src/app/pages/speaker-list/speaker-list.ts::SpeakerListPage |
| routerLink | ionic-angular-conference-app | GET | /app/tabs/speakers/session/:sessionId | src/app/pages/speaker-list/speaker-list.html:42 | src/app/pages/session-detail/session-detail.ts::SessionDetailPage |
| routerLink | ionic-angular-conference-app | GET | /app/tabs/speakers/speaker-details/:speakerId | src/app/pages/speaker-list/speaker-list.html:27 | src/app/pages/speaker-detail/speaker-detail.ts::SpeakerDetailPage |
| routerLink | ionic-angular-conference-app | GET | /app/tabs/speakers/speaker-details/:speakerId | src/app/pages/speaker-list/speaker-list.html:49 | src/app/pages/speaker-detail/speaker-detail.ts::SpeakerDetailPage |
| side menu link | ionic-angular-conference-app | GET | /app/tabs/map | src/app/app.component.ts:88 | src/app/pages/map/map.ts::MapPage |
| tab button | ionic-angular-conference-app | GET | /app/tabs/map | src/app/pages/tabs-page/tabs-page.html:13 | src/app/pages/map/map.ts::MapPage |
| e2e navigation | ionic-angular-conference-app | GET | /app/tabs/map | e2e/navigation.spec.ts:90 | src/app/pages/map/map.ts::MapPage |
| side menu link | ionic-angular-conference-app | GET | /app/tabs/about | src/app/app.component.ts:93 | src/app/pages/about/about.ts::AboutPage |
| tab button | ionic-angular-conference-app | GET | /app/tabs/about | src/app/pages/tabs-page/tabs-page.html:18 | src/app/pages/about/about.ts::AboutPage |
| e2e navigation | ionic-angular-conference-app | GET | /app/tabs/about | e2e/navigation.spec.ts:103 | src/app/pages/about/about.ts::AboutPage |
| routerLink | ionic-angular-conference-app | GET | /login | src/app/app.component.html:43 | src/app/pages/login/login.ts::LoginPage |
| guard redirect | ionic-angular-conference-app | GET | /login | src/app/providers/check-logged-in.guard.ts:16 | src/app/pages/login/login.ts::LoginPage |
| router navigation | ionic-angular-conference-app | GET | /login | src/app/pages/account/account.ts:82 | src/app/pages/login/login.ts::LoginPage |
| e2e navigation | ionic-angular-conference-app | GET | /login | e2e/helpers.ts:44 | src/app/pages/login/login.ts::LoginPage |
| routerLink | ionic-angular-conference-app | GET | /signup | src/app/app.component.html:57 | src/app/pages/signup/signup.ts::SignupPage |
| router navigation | ionic-angular-conference-app | GET | /signup | src/app/pages/login/login.ts:59 | src/app/pages/signup/signup.ts::SignupPage |
| e2e navigation | ionic-angular-conference-app | GET | /signup | e2e/account.spec.ts:177 | src/app/pages/signup/signup.ts::SignupPage |
| routerLink | ionic-angular-conference-app | GET | /account | src/app/app.component.html:22 | src/app/pages/account/account.ts::AccountPage |
| e2e navigation | ionic-angular-conference-app | GET | /account | e2e/account.spec.ts:66 | src/app/pages/account/account.ts::AccountPage |
| routerLink | ionic-angular-conference-app | GET | /support | src/app/app.component.html:29 | src/app/pages/support/support.ts::SupportPage |
| routerLink | ionic-angular-conference-app | GET | /support | src/app/app.component.html:50 | src/app/pages/support/support.ts::SupportPage |
| router navigation | ionic-angular-conference-app | GET | /support | src/app/pages/account/account.ts:86 | src/app/pages/support/support.ts::SupportPage |
| router navigation | ionic-angular-conference-app | GET | /support | src/app/pages/about-popover/about-popover.ts:33 | src/app/pages/support/support.ts::SupportPage |

## 11. Calls to external services

| method | path | to | what | caller |
| --- | --- | --- | --- | --- |
| GET | /{z}/{x}/{y}.png | OpenStreetMap | Leaflet tile layer imagery for the Madison venue map | src/app/pages/map/map.ts:102 |
| GET | /leaflet@1.9.4/dist/images/marker-icon.png | unpkg | Leaflet default marker icon PNG | src/app/pages/map/map.ts:92 |
| GET | /leaflet@1.9.4/dist/images/marker-shadow.png | unpkg | Leaflet default marker shadow PNG | src/app/pages/map/map.ts:96 |
| GET | /avatar?d=mm&s=140 | Gravatar | Default 140px mystery-person avatar image on Account page | src/app/pages/account/account.html:14 |
|  |  | npm | installs locked npm packages via npm ci | .github/workflows/CI.yml:27 |
|  |  | npm | installs locked npm packages via npm ci | .github/workflows/capacitor-sync.yml:34 |
|  |  | GitHub | SwiftPM dependency fetch of ionic-team/capacitor-swift-pm.git exact 8.6.2 | ios/App/CapApp-SPM/Package.swift:14 |
|  |  | GitHub | pushes synced android/ and ios/ changes back to the Renovate branch | .github/workflows/capacitor-sync.yml:51 |
|  |  | Google Maven | resolves Android Gradle Plugin, Google Services plugin, and AndroidX artifacts | android/build.gradle:6 |
|  |  | Maven Central | resolves JUnit and JVM build dependencies | android/build.gradle:7 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| capacitor-preferences/hasLoggedIn | Capacitor Preferences key (localStorage on web, SharedPreferences on Android, UserDefaults on iOS) | src/app/providers/user.service.ts:9 | entità | src/app/providers/user.service.ts::UserService.login, src/app/providers/user.service.ts::UserService.signup, src/app/providers/user.service.ts::UserService.logout | src/app/providers/user.service.ts::UserService.isLoggedIn | `{"writes": ["src/app/pages/login/login.ts::LoginPage.onLogin", "src/app/pages/signup/signup.ts::SignupPage.onSignup", "src/app/pages/account/account.ts::AccountPage.logout", "src/app/app.component.ts::AppComponent.logout"], "reads": ["src/app/app.component.ts::AppComponent.checkLoginStatus", "src/app/providers/check-logged-in.guard.ts::checkLoggedInGuard"]}` |
| capacitor-preferences/username | Capacitor Preferences key | src/app/providers/user.service.ts:52 | entità | src/app/providers/user.service.ts::UserService.setUsername, src/app/providers/user.service.ts::UserService.logout | src/app/providers/user.service.ts::UserService.getUsername | `{"writes": ["src/app/providers/user.service.ts::UserService.login", "src/app/providers/user.service.ts::UserService.signup", "src/app/pages/account/account.ts::AccountPage.changeUsername"], "reads": ["src/app/pages/account/account.ts::AccountPage.getUsername"]}` |
| capacitor-preferences/ion_did_tutorial | Capacitor Preferences key | src/app/pages/tutorial/tutorial.ts:30, src/app/providers/check-tutorial.guard.ts:10 | entità | src/app/pages/tutorial/tutorial.ts::TutorialPage.startApp, src/app/app.component.ts::AppComponent.openTutorial | src/app/providers/check-tutorial.guard.ts::checkTutorialGuard, src/app/pages/tutorial/tutorial.ts::TutorialPage.ionViewWillEnter, src/app/app.component.ts::AppComponent.openTutorial |  |
| memory/favorites | In-memory string array on UserService (not persisted across reloads) | src/app/providers/user.service.ts:8 | entità | src/app/providers/user.service.ts::UserService.addFavorite, src/app/providers/user.service.ts::UserService.removeFavorite | src/app/providers/user.service.ts::UserService.hasFavorite | `{"writes": ["src/app/pages/schedule/schedule.ts::SchedulePage.addFavorite", "src/app/pages/schedule/schedule.ts::SchedulePage.removeFavorite", "src/app/pages/session-detail/session-detail.ts::SessionDetailPage.toggleFavorite"], "reads": ["src/app/providers/conference.service.ts::ConferenceService.filterSession", "src/app/pages/schedule/schedule.ts::SchedulePage.addFavorite", "src/app/pages/session-detail/session-detail.ts::SessionDetailPage.ionViewWillEnter", "src/app/pages/session-detail/session-detail.ts::SessionDetailPage.toggleFavorite"]}` |
| memory/conference-data-cache | In-memory cached ConferenceData object on ConferenceService | src/app/providers/conference.service.ts:25 | entità | src/app/providers/conference.service.ts::ConferenceService.processData | src/app/providers/conference.service.ts::ConferenceService.load |  |
| memory/locations-subject | RxJS BehaviorSubject<Location[]> on LocationService | src/app/providers/location.service.ts:15 | entità | src/app/providers/location.service.ts::LocationService.loadLocations | src/app/providers/location.service.ts::LocationService.getLocations, src/app/providers/location.service.ts::LocationService.getCenterLocation |  |
| assets/data.json | Static JSON conference catalog bundled under www/assets/data/data.json | src/assets/data/data.json, angular.json:64 | filesystem |  | src/app/providers/conference.service.ts::ConferenceService.load |  |
| dom/dark-mode-class | CSS class ion-palette-dark on document.documentElement and ion-app (in-memory only) | src/app/app.component.ts:98, src/app/app.component.html:1 | entità | src/app/app.component.ts::AppComponent.toggleDarkMode, src/app/app.component.html:1 | src/global.scss:45 |  |

## 13. Configuration

| kind | declared_in | key | reads | note | value |
| --- | --- | --- | --- | --- | --- |
|  | playwright.config.ts:8 | CI | playwright.config.ts:8, playwright.config.ts:9, playwright.config.ts:10, playwright.config.ts:29, playwright.config.ts:31 | switches Playwright retries, reporters, production Angular serve configuration, and reuseExistingServer |  |
| GitHub Actions repository secret | .github/workflows/capacitor-sync.yml:28 | IONITRON_GITHUB_TOKEN | .github/workflows/capacitor-sync.yml:28 |  |  |
| Angular build-time file replacement constant | src/environments/environment.ts:6, src/environments/environment.prod.ts:2, angular.json:41 | environment.production | src/main.ts:20, src/main.ts:34 |  |  |
| Capacitor appId, appName, webDir, and SplashScreen plugin configuration | capacitor.config.ts:3 | capacitor.config.ts |  |  |  |
| Xcode build setting | ios/debug.xcconfig:1 | CAPACITOR_DEBUG | ios/App/App/Info.plist:5 |  | true |
| Gradle ext version properties for Android SDK and AndroidX/JUnit/Espresso | android/variables.gradle:1 | android/variables.gradle | android/build.gradle:18, android/app/build.gradle:5, android/app/build.gradle:35 |  |  |
| optional uncommitted Android Firebase config file | android/app/build.gradle:48 | google-services.json | android/app/build.gradle:49 |  |  |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | also_in | needs | in_daodan | from_docs | before | targets | configured_in | port | surface | note | port_in | runner | scope | interactive | shell | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | ionic-angular-conference-app |  | . | npm, ci | ci | dichiarato | .github/workflows/CI.yml:27 | run: npm ci | Installs exact locked npm dependencies from package-lock.json in CI. | .github/workflows/CI.yml:45, .github/workflows/CI.yml:62, .github/workflows/capacitor-sync.yml:34 | `{"files": [{"name": "package.json", "at": ".github/workflows/CI.yml:27"}, {"name": "package-lock.json", "at": ".github/workflows/CI.yml:27"}], "tools": [{"name": "node", "at": ".github/workflows/CI.yml:25"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | ionic-angular-conference-app |  | . | npm, install | project | dichiarato | README.md:57 | npm install | Installs npm dependencies locally as documented in README.md. |  | `{"files": [{"name": "package.json", "at": "README.md:57"}], "tools": [{"name": "node", "at": "README.md:35"}]}` | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | ionic-angular-conference-app |  | . | npx, playwright, install, --with-deps, chromium | ci | dichiarato | .github/workflows/CI.yml:64 | npx playwright install --with-deps chromium | Installs Playwright's Chromium browser binary and Linux system dependencies in CI. |  | `{"commands": [{"name": "npm ci", "at": ".github/workflows/CI.yml:62"}]}` | not measured |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:62"}]` |  |  |  |  |  |  |  |  |  |  |  |
| prepares | ionic-angular-conference-app |  | . | npx, playwright, install, chromium | project | dichiarato | .github/CONTRIBUTING.md:69 | npx playwright install chromium | Installs Playwright's Chromium browser binary for local E2E runs. |  | `{"commands": [{"name": "npm install", "at": "README.md:57"}]}` | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | ionic-angular-conference-app |  | . | npx, cap, sync | ci | dichiarato | .github/workflows/capacitor-sync.yml:38 | run: npx cap sync | Copies the built www bundle into android/ and ios/ and regenerates Capacitor native plugin manifests. |  | `{"files": [{"name": "capacitor.config.ts", "at": "capacitor.config.ts:3"}], "commands": [{"name": "npm ci", "at": ".github/workflows/capacitor-sync.yml:34"}, {"name": "npm run build", "at": ".github/workflows/capacitor-sync.yml:36"}]}` | not measured |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/capacitor-sync.yml:34"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/capacitor-sync.yml:36"}]` | :app, App, CapApp-SPM |  |  |  |  |  |  |  |  |  |  |
| prepares | App |  | . | xcodebuild, -resolvePackageDependencies, -project, ios/App/App.xcodeproj | ci | dichiarato | .github/workflows/capacitor-sync.yml:40 | xcodebuild -resolvePackageDependencies -project ios/App/App.xcodeproj | Resolves Swift Package Manager dependencies for the iOS Xcode project and updates Package.resolved on macOS. |  | `{"tools": [{"name": "xcodebuild", "at": ".github/workflows/capacitor-sync.yml:40"}], "commands": [{"name": "npx cap sync", "at": ".github/workflows/capacitor-sync.yml:38"}]}` | not measured |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/capacitor-sync.yml:34"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/capacitor-sync.yml:36"}, {"root": ".", "argv": ["npx", "cap", "sync"], "declared_in": ".github/workflows/capacitor-sync.yml:38"}]` | App, CapApp-SPM |  |  |  |  |  |  |  |  |  |  |
| builds | ionic-angular-conference-app |  | . | npm, run, build, --, --configuration=production | ci | dichiarato | .github/workflows/CI.yml:47 | npm run build -- --configuration=production | Builds the optimized production Angular PWA bundle into www/ with service worker enabled. |  | `{"commands": [{"name": "npm ci", "at": ".github/workflows/CI.yml:45"}]}` | not measured |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:45"}]` |  | angular.json:26 |  |  |  |  |  |  |  |  |  |
| builds | ionic-angular-conference-app |  | . | npm, run, build | ci | dichiarato | .github/workflows/capacitor-sync.yml:36 | run: npm run build | Builds the default Angular web bundle into www/ before Capacitor sync. |  | `{"commands": [{"name": "npm ci", "at": ".github/workflows/capacitor-sync.yml:34"}]}` | not measured |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/capacitor-sync.yml:34"}]` |  | angular.json:14 |  |  |  |  |  |  |  |  |  |
| builds | ionic-angular-conference-app |  | . | ng, build | project | dichiarato | package.json:10 | "build": "ng build" | Compiles the Angular application into www/. |  | `{"commands": [{"name": "npm install", "at": "README.md:57"}]}` | not measured |  |  |  | angular.json:14 |  |  |  |  |  |  |  |  |  |
| builds | :app |  | android | ./gradlew, assembleDebug | convention | dichiarato | android/app/build.gradle:1 | apply plugin: 'com.android.application' | Assembles the debug Android APK with the Gradle wrapper after Capacitor sync. |  | `{"tools": [{"name": "java", "at": "android/app/capacitor.build.gradle:5"}, {"name": "android-sdk", "at": "android/variables.gradle:3"}], "commands": [{"name": "npx cap sync", "at": ".github/workflows/capacitor-sync.yml:38"}]}` | not measured |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/capacitor-sync.yml:34"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/capacitor-sync.yml:36"}, {"root": ".", "argv": ["npx", "cap", "sync"], "declared_in": ".github/workflows/capacitor-sync.yml:38"}]` |  |  |  |  |  |  |  |  |  |  |  |
| starts | ionic-angular-conference-app | Web app | . | ng, serve | project | dichiarato | package.json:9 | "start": "ng serve" | Starts the Angular development server for the Web app. |  | `{"commands": [{"name": "npm install", "at": "README.md:57"}]}` | not measured |  |  |  | angular.json:110 |  | web | No project file declares ng serve's default port (4200). |  |  |  |  |  |  |
| starts | ionic-angular-conference-app | Web app | . | npm, start, --, --port, 4312 | project | dichiarato | playwright.config.ts:29 | npm start -- --port 4312 | Starts the local Angular development server on port 4312 for Playwright E2E tests. |  | `{"commands": [{"name": "npm install", "at": "README.md:57"}]}` | not measured |  |  |  | angular.json:110 | 4312 | web |  | playwright.config.ts:3 |  |  |  |  |  |
| starts | ionic-angular-conference-app | Web app | . | npm, start, --, --port, 4312, --configuration=production | project | dichiarato | playwright.config.ts:29 | --configuration=production | Starts the Angular dev server with the production build configuration on port 4312 when CI is set. |  | `{"env": [{"name": "CI", "at": "playwright.config.ts:29"}], "commands": [{"name": "npm ci", "at": ".github/workflows/CI.yml:62"}]}` | not measured |  |  |  | angular.json:114 | 4312 | web |  | playwright.config.ts:3 |  |  |  |  |  |
| starts | ionic-angular-conference-app | Web app | . | ionic, serve | project | dichiarato | README.md:61 | ionic serve | Starts the Ionic CLI development server on http://localhost:8100 as documented in README.md. |  | `{"tools": [{"name": "@ionic/cli", "at": "README.md:39"}], "commands": [{"name": "npm install", "at": "README.md:57"}]}` | not measured | yes |  |  | ionic.config.json:2 | 8100 | web |  | README.md:65 |  |  |  |  |  |
| tests | ionic-angular-conference-app |  | . | npm, run, test:unit | ci | dichiarato | .github/workflows/CI.yml:49 | run: npm run test:unit | Runs the Vitest unit test suite in CI on Windows and macOS. |  | `{"commands": [{"name": "npm ci", "at": ".github/workflows/CI.yml:45"}]}` | not measured |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:45"}, {"root": ".", "argv": ["npm", "run", "build", "--", "--configuration=production"], "declared_in": ".github/workflows/CI.yml:47"}]` |  | vitest.config.mts:3 |  |  |  |  | vitest | unit |  |  |  |
| tests | ionic-angular-conference-app |  | . | ng, test, --no-watch | project | dichiarato | package.json:18 | "test:unit": "ng test --no-watch" | Runs the 18 Angular/Vitest unit test suites once under jsdom. |  | `{"commands": [{"name": "npm install", "at": "README.md:57"}]}` | not measured |  |  |  | angular.json:124 |  |  |  |  | vitest | unit |  |  |  |
| tests | ionic-angular-conference-app |  | . | ng, test, --watch | project | dichiarato | package.json:19 | "test:unit:watch": "ng test --watch" | Runs the Angular/Vitest unit test suites in watch mode. |  | `{"commands": [{"name": "npm install", "at": "README.md:57"}]}` | not measured |  |  |  | angular.json:124 |  |  |  |  | vitest | unit | yes |  |  |
| tests | ionic-angular-conference-app | Web app | . | npm, run, test:e2e | ci | dichiarato | .github/workflows/CI.yml:66 | run: npm run test:e2e | Runs the Playwright E2E test suite in CI against the production Angular dev server on port 4312. |  | `{"env": [{"name": "CI", "at": "playwright.config.ts:29"}], "commands": [{"name": "npm ci", "at": ".github/workflows/CI.yml:62"}, {"name": "npx playwright install --with-deps chromium", "at": ".github/workflows/CI.yml:64"}]}` | not measured |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:62"}, {"root": ".", "argv": ["npx", "playwright", "install", "--with-deps", "chromium"], "declared_in": ".github/workflows/CI.yml:64"}]` |  | playwright.config.ts:5 | 4312 | web |  | playwright.config.ts:3 | playwright | ui |  |  |  |
| tests | ionic-angular-conference-app | Web app | . | playwright, test | project | dichiarato | package.json:20 | "test:e2e": "playwright test" | Starts the Angular dev server on port 4312 and runs the 6 Playwright E2E specs in Mobile Chrome and Mobile Chrome (iOS mode). |  | `{"commands": [{"name": "npm install", "at": "README.md:57"}, {"name": "npx playwright install chromium", "at": ".github/CONTRIBUTING.md:69"}]}` | not measured |  |  |  | playwright.config.ts:5 | 4312 | web |  | playwright.config.ts:3 | playwright | ui |  |  |  |
| tests | ionic-angular-conference-app | Web app | . | npm, run, test:unit, &&, npm, run, test:e2e | project | dichiarato | package.json:17 | "test": "npm run test:unit && npm run test:e2e" | Runs all Vitest unit tests followed by all Playwright E2E tests. |  | `{"commands": [{"name": "npm install", "at": "README.md:57"}, {"name": "npx playwright install chromium", "at": ".github/CONTRIBUTING.md:69"}]}` | not measured |  |  |  |  | 4312 | web |  | playwright.config.ts:3 | vitest+playwright | ui |  | yes |  |
| tests | :app |  | android | ./gradlew, testDebugUnitTest | convention | dichiarato | android/app/build.gradle:39 | testImplementation "junit:junit:$junitVersion" | Runs the template Android JVM unit test via Gradle. |  | `{"tools": [{"name": "java", "at": "android/app/capacitor.build.gradle:5"}, {"name": "android-sdk", "at": "android/variables.gradle:3"}], "commands": [{"name": "npx cap sync", "at": ".github/workflows/capacitor-sync.yml:38"}]}` | not measured |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/capacitor-sync.yml:34"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/capacitor-sync.yml:36"}, {"root": ".", "argv": ["npx", "cap", "sync"], "declared_in": ".github/workflows/capacitor-sync.yml:38"}]` |  |  |  |  |  |  | junit | unit |  |  | android/app/src/test/java/com/getcapacitor/myapp/ExampleUnitTest.java:14 |
| tests | :app | Android shell | android | ./gradlew, connectedDebugAndroidTest | convention | dichiarato | android/app/build.gradle:12 | androidx.test.runner.AndroidJUnitRunner | Runs the template Android instrumented test on an Android device or emulator. |  | `{"tools": [{"name": "java", "at": "android/app/capacitor.build.gradle:5"}, {"name": "android-sdk", "at": "android/variables.gradle:3"}], "commands": [{"name": "npx cap sync", "at": ".github/workflows/capacitor-sync.yml:38"}]}` | not measured |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/capacitor-sync.yml:34"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/capacitor-sync.yml:36"}, {"root": ".", "argv": ["npx", "cap", "sync"], "declared_in": ".github/workflows/capacitor-sync.yml:38"}]` |  |  |  | android | ExampleInstrumentedTest.java:24 still asserts the Capacitor default package name com.getcapacitor.app instead of io.ionic.conference.angular. |  | espresso | ui |  |  | android/app/src/androidTest/java/com/getcapacitor/myapp/ExampleInstrumentedTest.java:19 |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | before | needs | rests_on | in_daodan | port | surface | whole_system | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| builds | App |  | ios/App | xcodebuild, -project, App.xcodeproj, -scheme, App, -configuration, Debug, -sdk, iphonesimulator, build | proposal | proposto | Builds the iOS Capacitor App target for the iOS Simulator on macOS. | No file declares an iOS build command; the Xcode project defines native target App targeting iOS 15+ and requires macOS with Xcode. | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/capacitor-sync.yml:34"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/capacitor-sync.yml:36"}, {"root": ".", "argv": ["npx", "cap", "sync"], "declared_in": ".github/workflows/capacitor-sync.yml:38"}, {"root": ".", "argv": ["xcodebuild", "-resolvePackageDependencies", "-project", "ios/App/App.xcodeproj"], "declared_in": ".github/workflows/capacitor-sync.yml:40"}]` | `{"tools": [{"name": "xcodebuild", "at": ".github/workflows/capacitor-sync.yml:40"}], "commands": [{"name": "npx cap sync", "at": ".github/workflows/capacitor-sync.yml:38"}]}` | ios/App/App.xcodeproj/project.pbxproj:95, ios/App/CapApp-SPM/Package.swift:7, .github/workflows/capacitor-sync.yml:40 | not measured |  |  |  |  |
| starts | :app | Android shell | . | npx, cap, run, android | proposal | proposto | Builds and launches the Capacitor Android shell on a connected Android device or emulator. | No project file declares an Android launch command; @capacitor/cli and @capacitor/android are declared and npx cap run android is Capacitor's documented CLI command. | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/capacitor-sync.yml:34"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/capacitor-sync.yml:36"}, {"root": ".", "argv": ["npx", "cap", "sync"], "declared_in": ".github/workflows/capacitor-sync.yml:38"}]` | `{"tools": [{"name": "java", "at": "android/app/capacitor.build.gradle:5"}, {"name": "android-sdk", "at": "android/variables.gradle:3"}], "commands": [{"name": "npx cap sync", "at": ".github/workflows/capacitor-sync.yml:38"}]}` | package.json:37, package.json:59, capacitor.config.ts:4, android/app/build.gradle:7 | not measured |  | android |  |  |
| starts | App | iOS shell | . | npx, cap, run, ios | proposal | proposto | Builds and launches the Capacitor iOS shell on an iOS simulator or device on macOS. | No project file declares an iOS launch command; @capacitor/cli and @capacitor/ios are declared and npx cap run ios is Capacitor's documented CLI command on macOS. | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/capacitor-sync.yml:34"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/capacitor-sync.yml:36"}, {"root": ".", "argv": ["npx", "cap", "sync"], "declared_in": ".github/workflows/capacitor-sync.yml:38"}]` | `{"tools": [{"name": "xcodebuild", "at": ".github/workflows/capacitor-sync.yml:40"}], "commands": [{"name": "npx cap sync", "at": ".github/workflows/capacitor-sync.yml:38"}]}` | package.json:41, package.json:59, capacitor.config.ts:4, ios/App/App.xcodeproj/project.pbxproj:312 | not measured |  | ios |  |  |
| starts |  | Web app | . | npm, start | proposal | proposto | Starts the whole Conference Web app locally via the Angular development server. | The app is a self-contained client-side SPA with no backend server; installing npm dependencies and running npm start launches the entire local web application. | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:27"}]` | `{"commands": [{"name": "npm ci", "at": ".github/workflows/CI.yml:27"}]}` | package.json:9, src/main.ts:24, src/assets/data/data.json | not measured |  | web | yes | Map tiles (OpenStreetMap), marker icons (unpkg), and default Account avatar (Gravatar) require outbound HTTPS access. |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CI | Switches Playwright from local dev mode to CI production-build verification mode. | no | ionic-angular-conference-app | tests, starts | playwright.config.ts:8, playwright.config.ts:9, playwright.config.ts:10, playwright.config.ts:29, playwright.config.ts:31 | no | CI mode in Playwright (forbidOnly, 2 retries, GitHub+HTML reports, production Angular build) |  |  |
| IONITRON_GITHUB_TOKEN | GitHub personal/bot token allowing the Capacitor Sync workflow to push regenerated native files to Renovate branches. | yes |  | release | .github/workflows/capacitor-sync.yml:28 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/capacitor-sync.yml:28", "how": "secret"}]` |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ionic-angular-conference-app | Web app | form | <form #loginForm="ngForm" novalidate> | Client-side demo login form accepting any non-empty username and password without backend verification (stores only hasLoggedIn and username in Capacitor Preferences). | src/app/pages/login/login.html:17 | src/app/pages/login/login.ts:49 | `{"from": "registration", "env": [], "at": "src/app/pages/signup/signup.ts:50"}` | Account access guard and profile update, Sign-out from menu or account |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level assets/ folder (icon and splash source PNGs) and root tooling/docs files (README.md, LICENSE, .editorconfig, .gitattributes, .gitignore, .nvmrc, .prettierignore, .stylelintrc.yml, eslint.config.js, .vscode/extensions.json) | Source brand images for Capacitor asset generation, documentation, and editor/linter configuration outside runtime flows (covered by root node '.'). |
| Push notifications claimed in README.md and conditional google-services plugin in android/app/build.gradle | No push notification plugin or code is installed or invoked in src/; android/app/build.gradle only applies com.google.gms.google-services if an uncommitted google-services.json file is provided. |
| Live Vercel demo host referenced in README.md:11 | No vercel.json or deployment workflow exists in this repository, so deployment configuration lives outside the checkout. |
| Unused files src/app/pages/map/map.html and src/app/pages/map/map-dark-style.js | MapPage declares an inline template in map.ts and never imports map-dark-style.js, so neither file participates in runtime flows. |
| Capacitor native plugin bridges (@capacitor/app, @capacitor/haptics, @capacitor/keyboard) declared in package.json, android/app/capacitor.build.gradle, and ios/App/CapApp-SPM/Package.swift | Installed and linked into the native shells by Capacitor but not directly imported by application TypeScript code in src/ (only Preferences, SplashScreen, and StatusBar are imported). |
| Duplicate Angular service worker registration in src/main.ts | src/main.ts registers ngsw-worker.js both via ServiceWorkerModule.register and provideServiceWorker. |
| Backend persistence and server authentication | This is a self-contained demo application with no backend API; login, signup, support submission, and social share buttons are simulated locally. |

### Of the graph

| what | class |
| --- | --- |
| tabs routes under /app/tabs/* are split across src/app/app.routes.ts ('app') and lazy-loaded src/app/pages/tabs-page/routes.ts ('tabs' and children) | prefix_elsewhere |
| ScheduleFilterPage (modal) and PopoverPage (popover) are instantiated imperatively via Ionic ModalController and PopoverController rather than Angular router paths | indirect_call |
| login, signup, and logout updates propagate from UserService to AppComponent through untyped window CustomEvent names ('user:login', 'user:signup', 'user:logout') | dynamic_dispatch |
| UserService.HAS_SEEN_TUTORIAL ('hasSeenTutorial' at src/app/providers/user.service.ts:10) is declared but never used; tutorial completion actually uses the literal key 'ion_did_tutorial' | note |
| src/app/pages/map/map.html and src/app/pages/map/map-dark-style.js are unused because MapPage declares an inline template and never imports darkStyle | no_caller_in_repository |
| ConferenceService.getMap() (src/app/providers/conference.service.ts:154) has no runtime caller; LocationService.loadLocations() calls conference.load() directly | no_caller_in_repository |
| @capacitor/app, @capacitor/haptics, and @capacitor/keyboard are installed and linked into Android Gradle and iOS CapApp-SPM but are never imported in src/ | no_caller_in_repository |
| Android Gradle (android/capacitor.settings.gradle, android/app/capacitor.build.gradle) and iOS SwiftPM (ios/App/CapApp-SPM/Package.swift) reference local plugin packages in node_modules/@capacitor/* and gitignored android/capacitor-cordova-android-plugins that only exist after npm install and npx cap sync | generated_outside_checkout |
| Playwright E2E tests abort OpenStreetMap/unpkg network requests (e2e/navigation.spec.ts:89) and fulfill external Ionic/GitHub popup URLs (e2e/navigation.spec.ts:148) so the suite stays offline; observing live tiles and Gravatar avatars requires internet access | needs_live_service |
| src/main.ts registers the Angular service worker ngsw-worker.js twice (ServiceWorkerModule.register at line 33 and provideServiceWorker at line 37) | note |
| android/app/build.gradle:48 conditionally applies com.google.gms.google-services only when an uncommitted google-services.json file exists | note |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| ionic-angular-conference-app | ng (package.json:8), lint (package.json:11, .github/workflows/CI.yml:29), typecheck:e2e (package.json:12), lint:sass (package.json:13), lint:fix (package.json:14), eslint (package.json:15), prettier (package.json:16), and extract-i18n (angular.json:92) | Linting, formatting, type-checking, CLI passthrough, and i18n extraction are outside the five command kinds. | other_kind |
| : | ./gradlew clean (android/build.gradle:27) | Clean task is outside the five command kinds. | other_kind |
| ionic-angular-conference-app | port of ng serve / npm start | Neither package.json:9 nor angular.json:110 sets a port (Angular CLI defaults to 4200; playwright.config.ts passes --port 4312 explicitly, and README.md documents ionic serve on 8100). | port_not_declared |
| : | Gradle root project android/ is not started directly | Only its :app subproject builds and runs the Android application. | not_started |
| : | Gradle root project android/ has no tests of its own | Android unit and instrumented tests live inside subproject :app. | no_tests |
| CapApp-SPM | local SwiftPM library CapApp-SPM is not started directly | It is a Capacitor plugin wrapper library linked into Xcode target App. | not_started |
| CapApp-SPM | CapApp-SPM has no SwiftPM test target | ios/App/CapApp-SPM/Package.swift defines only one library target. | no_tests |
| App | iOS Xcode project has no unit test target | ios/App/App.xcodeproj/project.pbxproj defines only the App application target. | no_tests |
| App | iOS shell has no XCUITest or native UI test suite | Playwright E2E tests emulate iPhone 15 in Chromium (web iOS mode) rather than launching the native iOS WKWebView app. | no_ui_tests |
| ionic-angular-conference-app | no debug configuration or command is declared for Web app | There is no .vscode/launch.json or inspector script; Angular generates source maps (angular.json:83) for browser DevTools. | no_debug |
| : | Gradle root project has no debug command | Virtual Gradle root project is not executed as a runtime process. | no_debug |
| :app | no debug command is declared for Android shell | Native Android and WebView debugging relies on Android Studio or Chrome DevTools via adb. | no_debug |
| App | no debug command is declared for iOS shell | Native iOS and WKWebView debugging relies on Xcode and Safari Web Inspector on macOS (enabled by CAPACITOR_DEBUG in ios/debug.xcconfig:1). | no_debug |
| CapApp-SPM | SwiftPM library CapApp-SPM has no debug command | Library target linked into the iOS App. | no_debug |
| ionic-angular-conference-app | test password inputs in src/app/pages/login/login.spec.ts:47, src/app/pages/signup/signup.spec.ts:47, e2e/helpers.ts:46, and e2e/account.spec.ts:45, plus fictional demo Wi-Fi password in src/app/pages/about/about.html:71 | Hard-coded dummy strings used for client-side demo form validation and About UI display; values were not copied. | secret_in_source |
| ionic-angular-conference-app | Vercel deployment command and configuration for the live demo linked in README.md:11 | No vercel.json or deployment workflow exists in the repository. | outside_repository |
| :app | native Android and iOS build/test execution requires npm install, npm run build, and npx cap sync plus Android SDK or macOS Xcode | Gitignored node_modules/@capacitor/* and android/capacitor-cordova-android-plugins are absent from a fresh checkout and CI only runs web lint, build, unit, and Playwright E2E tests. | not_established |
