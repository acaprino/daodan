# Ionic React Conference (`ionic-react-conference`)

Written by `python tests/references/case_pages.py` from the references in `examples/ionic-react-conference/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/ionic-team/ionic-react-conference-app |
| commit | 695f3e039d75fcd29026112e101d89e32a9fe731 |
| licence | MIT |
| why | Ionic React conference demo with Vite, client-side navigation, static schedule data and local Capacitor preferences. The same renderer runs in browsers and the checked-in Android and iOS shells. CI covers Vitest, Chromium browser tests and Capacitor synchronization. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 13 |
| flows | 4 |
| flow steps | 13 |
| modules | 5 |
| entry points | 10 |
| routes joined to callers | 0 |
| external calls | 1 |
| stores | 2 |
| declared commands | 18 |
| proposed commands | 4 |
| environment variables | 1 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | members | proof | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ionic React Conference | altro |  |  | Ionic React conference schedule, speakers, map, and account sample app. | . | `[{"at": "src/main.tsx:7", "has": "ReactDOM.createRoot"}]` |  |  |  |  |
| Ionic conference app | applicazione |  | Ionic React Conference | Ionic React application with browser-style routing and packaged web assets. | src/App.tsx, src/main.tsx, src/theme, capacitor.config.json | `[{"at": "src/main.tsx:7", "has": "ReactDOM.createRoot"}]` |  |  |  |  |
| Schedule and speaker screens | schermata |  | Ionic React Conference | Lists the static conference schedule and linked session and speaker details. | src/pages/MainTabs.tsx, src/pages/SchedulePage.tsx, src/pages/SessionDetail.tsx, src/pages/SpeakerList.tsx, src/pages/SpeakerDetail.tsx | `[{"at": "src/pages/MainTabs.tsx:24", "has": "path=\"schedule\""}]` |  |  |  |  |
| Demo profile and tutorial | schermata |  | Ionic React Conference | Tutorial and local demo profile with an in-app login flag rather than a remote account service. | src/pages/Login.tsx, src/pages/Signup.tsx, src/pages/Account.tsx, src/pages/Tutorial.tsx | `[{"at": "src/pages/Login.tsx:39", "has": "setIsLoggedIn(true)"}]` |  |  |  |  |
| Conference data and preferences | funzionalità |  | Ionic React Conference | Loads static JSON and reads or writes local Capacitor Preferences. | src/data | `[{"at": "src/data/dataApi.ts:19", "has": "Promise.all([fetch(dataUrl), fetch(locationsUrl)])"}]` |  |  |  |  |
| Conference data files | filesystem |  | Ionic React Conference | Bundled JSON containing the fictional sessions, speakers and venues. | public/assets/data | `[{"at": "src/data/dataApi.ts:9", "has": "/assets/data/data.json"}]` |  |  |  |  |
| Venue map | schermata |  | Ionic React Conference | Leaflet venue map positioned from bundled locations and drawn with public tile requests. | src/pages/MapView.tsx | `[{"at": "src/pages/MapView.tsx:61", "has": "L.tileLayer"}]` |  |  |  |  |
| Capacitor native shells | applicazione |  | Ionic React Conference | Android BridgeActivity and iOS app delegate load the built web application. | android, ios | `[{"at": "android/app/src/main/java/io/ionic/conference/react/MainActivity.java:5", "has": "extends BridgeActivity"}]` |  |  |  |  |
| CI validation and sync | altro |  | Ionic React Conference | Browser tests in CI and dependency-branch native project synchronization. | .github/workflows, e2e, playwright.config.ts, vite.config.ts | `[{"at": ".github/workflows/capacitor-sync.yml:38", "has": "npx cap sync"}]` |  |  |  |  |
| Conference demo visitor | attore | external |  | Browses the demo or uses the local profile controls. |  | `[{"at": "src/pages/SchedulePage.tsx:141", "has": "<SessionList schedule={schedule}"}]` |  |  |  |  |
| Device preferences | filesystem | external |  | Browser storage or operating-system local Preferences backing store. |  | `[{"at": "src/data/dataApi.ts:1", "has": "@capacitor/preferences"}]` |  |  |  |  |
| OpenStreetMap tiles | servizio o API | external |  | Provides the map background raster tiles. |  | `[{"at": "src/pages/MapView.tsx:61", "has": "tile.openstreetmap.org"}]` | provider | Map tiles for Leaflet venue view | HTTPS image tiles |  |
| Github Actions | servizio o API | external |  | Runs validation and Capacitor sync workflows. |  | `[{"at": ".github/workflows/CI.yml:5", "has": "name: Install Dependencies, Lint, Build and Test"}]` | provider | Build, browser test, and sync automation | GitHub Actions workflow | github.actions |

## 4. Flows

### Browse the conference schedule

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Conference demo visitor, Ionic conference app, Conference data and preferences, Conference data files, Schedule and speaker screens |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Conference demo visitor | Open the conference app |

**Effects**

| node | what |
| --- | --- |
| Schedule and speaker screens | Static schedule is available to browse |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference demo visitor | Ionic conference app | Open the React application | attiva | src/main.tsx:9 | <App /> |
| 2 | Ionic conference app | Conference data and preferences | Load conference data on startup | chiama | src/App.tsx:95 | loadConfData() |
| 3 | Conference data files | Conference data and preferences | Fetch the bundled schedule and locations JSON | legge | src/data/dataApi.ts:19 | fetch(dataUrl), fetch(locationsUrl) |
| 4 | Ionic conference app | Schedule and speaker screens | Route into the schedule tabs | chiama | src/pages/MainTabs.tsx:24 | <Route path="schedule" |

### Update the local demo profile

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Conference demo visitor, Demo profile and tutorial, Conference data and preferences, Device preferences |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Conference demo visitor | Submit the local demo form |

**Effects**

| node | what |
| --- | --- |
| Device preferences | Demo login state and username can be restored locally |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference demo visitor | Demo profile and tutorial | Submit the demo login form | attiva | src/pages/Login.tsx:34 | const onLogin |
| 2 | Demo profile and tutorial | Conference data and preferences | Update the demo sign-in flag and username | chiama | src/pages/Login.tsx:40 | setUsernameAction(login.username) |
| 3 | Conference data and preferences | Device preferences | Persist the local login flag | scrive | src/data/dataApi.ts:63 | Storage.set({ key: HAS_LOGGED_IN |
| 4 | Conference data and preferences | Device preferences | Persist user display name | scrive | src/data/dataApi.ts:77 | Storage.set({ key: USERNAME |

### Load venue map tiles

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Conference demo visitor, Venue map, OpenStreetMap tiles |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Conference demo visitor | Open the venue map |

**Effects**

| node | what |
| --- | --- |
| Venue map | Map background and venue markers render |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conference demo visitor | Venue map | Open the map tab | attiva | src/pages/MainTabs.tsx:29 | path="map" |
| 2 | Venue map | OpenStreetMap tiles | Load tiles for visible map coordinates | chiama | src/pages/MapView.tsx:61 | tile.openstreetmap.org |

### Validate and synchronize native app projects

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, CI validation and sync, Ionic conference app, Capacitor native shells |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Update Capacitor dependencies on a matching branch |

**Effects**

| node | what |
| --- | --- |
| Capacitor native shells | Android and iOS projects synchronized |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CI validation and sync | Run workflow on Capacitor dependency branches | attiva | .github/workflows/capacitor-sync.yml:9 | renovate/**capacitor** |
| 2 | CI validation and sync | Ionic conference app | Build the shared web bundle | chiama | .github/workflows/capacitor-sync.yml:36 | npm run build |
| 3 | CI validation and sync | Capacitor native shells | Synchronize built assets and native settings | scrive | .github/workflows/capacitor-sync.yml:38 | npx cap sync |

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
| npm-package | . | package.json |
| gradle-project | android | android/build.gradle |
| gradle-project | android/app | android/app/build.gradle |
| xcode-target | ios/App | ios/App/App.xcodeproj/project.pbxproj |
| swift-package | ios/App/CapApp-SPM | ios/App/CapApp-SPM/Package.swift |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ionic-react-conference-app | module | app | web | yes | . | npm | package.json | package-lock.json | typescript, tsx | react, ionic, vite, vitest, playwright, capacitor | Ionic React conference app built with Vite: schedule, speakers, map and session details from static data, with local preferences. |
| Android Gradle root | support | workspace |  | no | android | gradle | android/build.gradle |  | groovy | gradle, android-gradle-plugin | Root Gradle project of the Capacitor Android shell that includes the :app subproject. |
| :app | module | app | android | yes | android/app | gradle | android/app/build.gradle |  | java, xml, groovy | android, capacitor | Capacitor Android shell that runs the conference web app in a native WebView. |
| App | module | app | ios | yes | ios/App | xcode | ios/App/App.xcodeproj/project.pbxproj | ios/App/App.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved | swift | ios, xcode, capacitor | Capacitor iOS shell that runs the conference web app in a native WKWebView. |
| CapApp-SPM | support | config |  | no | ios/App/CapApp-SPM | swiftpm | ios/App/CapApp-SPM/Package.swift |  | swift | swift, swift-package-manager | Swift package managed by the Capacitor CLI that declares the iOS shell's Capacitor plugin dependencies, with a one-line placeholder source. |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| dependency | Android Gradle root | :app | android/settings.gradle:1 | gradle-include |
| assets | :app | ionic-react-conference-app | capacitor.config.json:6 | capacitor-web-assets |
| assets | App | ionic-react-conference-app | capacitor.config.json:6 | capacitor-web-assets |
| project-reference | App | CapApp-SPM | ios/App/App.xcodeproj/project.pbxproj:367 | swift-package-reference |
| dependency | CapApp-SPM | ionic-react-conference-app | ios/App/CapApp-SPM/Package.swift:15 | local-capacitor-plugin-dependencies |

## 8. External services and projects

| name | type | used_by | registry |
| --- | --- | --- | --- |
| OpenStreetMap tiles | servizio o API | src/pages/MapView.tsx:61 |  |
| Github Actions | servizio o API | .github/workflows/CI.yml:5, .github/workflows/capacitor-sync.yml:4 | github.actions |

## 9. Entry points

### main

| module | at | symbol |
| --- | --- | --- |
| ionic-react-conference-app | src/main.tsx:7 |  |
| :app | android/app/src/main/java/io/ionic/conference/react/MainActivity.java:5 | android/app/src/main/java/io/ionic/conference/react/MainActivity.java::MainActivity |
| App | ios/App/App/AppDelegate.swift:9 |  |

### page

| module | path | at | handler |
| --- | --- | --- | --- |
| ionic-react-conference-app | /tabs/schedule | src/pages/MainTabs.tsx:24 | src/pages/SchedulePage.tsx::SchedulePage |
| ionic-react-conference-app | /tabs/schedule/:id | src/pages/MainTabs.tsx:25 | src/pages/SessionDetail.tsx::SessionDetail |
| ionic-react-conference-app | /tabs/speakers | src/pages/MainTabs.tsx:26 | src/pages/SpeakerList.tsx |
| ionic-react-conference-app | /tabs/map | src/pages/MainTabs.tsx:29 | src/pages/MapView.tsx |
| ionic-react-conference-app | /login | src/App.tsx:120 | src/pages/Login.tsx::Login |

### test

| module | at |
| --- | --- |
| ionic-react-conference-app | vite.config.ts:9 |
| ionic-react-conference-app | playwright.config.ts:17 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | method | to | caller | url |
| --- | --- | --- | --- | --- |
| image tiles | GET | OpenStreetMap tiles | src/pages/MapView.tsx:61 | https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| conference_assets | bundled JSON | src/data/dataApi.ts:9 | src/data/dataApi.ts:19 |  |
| preferences | local Capacitor Preferences | src/data/dataApi.ts:1 | src/data/dataApi.ts:47, src/data/dataApi.ts:48, src/data/dataApi.ts:49 | src/data/dataApi.ts:63, src/data/dataApi.ts:67, src/data/dataApi.ts:77 |

## 13. Configuration

| name | at |
| --- | --- |
| Vite development port | vite.config.ts:8 |
| Browser tests choose development or production server on port 4314 | playwright.config.ts:29 |
| Capacitor web directory and app ID | capacitor.config.json:6 |
| Android SDK targets | android/variables.gradle:3 |
| iOS Swift package | ios/App/CapApp-SPM/Package.swift:6 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | needs | also_in | before | surface | port | port_in | scope | runner | env | note | whole_system | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | ionic-react-conference-app |  | . | npm, install, -g, ionic | project | dichiarato | README.md:40 | npm install -g ionic | Install the Ionic CLI as documented for ionic serve. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | ionic-react-conference-app |  | . | npm, install | project | dichiarato | README.md:54 | npm install | Install dependencies for local development. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | ionic-react-conference-app |  | . | npm, ci | ci | dichiarato | .github/workflows/CI.yml:27 | npm ci | Install exactly the npm lockfile dependencies. | not measured | `{"tools": [{"name": "Node.js 26", "at": ".nvmrc"}]}` | .github/workflows/CI.yml:45, .github/workflows/CI.yml:62, .github/workflows/capacitor-sync.yml:34 |  |  |  |  |  |  |  |  |  |  |
| prepares | ionic-react-conference-app |  | . | npx, playwright, install, --with-deps, chromium | ci | dichiarato | .github/workflows/CI.yml:64 | npx playwright install --with-deps chromium | Install Chromium and its dependencies for the browser test job. | not measured |  |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:27"}]` |  |  |  |  |  |  |  |  |  |
| starts | ionic-react-conference-app | Ionic conference app | . | ionic, serve | project | dichiarato | README.md:58 | ionic serve | Start the Ionic development server with Vite. | not measured |  |  | `[{"root": ".", "argv": ["npm", "install", "-g", "ionic"], "declared_in": "README.md:40"}, {"root": ".", "argv": ["npm", "install"], "declared_in": "README.md:54"}]` | web | 3000 | vite.config.ts:8 |  |  |  |  |  |  |
| starts | ionic-react-conference-app | Ionic conference app | . | npm, start | project | dichiarato | package.json:29 | "start": "npm run dev" | Start the local Vite development server via the npm alias. | not measured |  |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:27"}]` | web | 3000 | vite.config.ts:8 |  |  |  |  |  |  |
| starts | ionic-react-conference-app | Ionic conference app | . | npm, run, dev | project | dichiarato | package.json:30 | "dev": "vite" | Start Vite directly on the configured development port. | not measured |  |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:27"}]` | web | 3000 | vite.config.ts:8 |  |  |  |  |  |  |
| builds | ionic-react-conference-app | Ionic conference app | . | npm, run, build | ci | dichiarato | .github/workflows/CI.yml:47 | npm run build | Type-check the web project then build dist with Vite. | not measured |  | package.json:33, .github/workflows/capacitor-sync.yml:36 | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:27"}]` |  |  |  |  |  |  |  |  |  |
| builds | ionic-react-conference-app | Ionic conference app | . | npm, run, ionic:build | project | dichiarato | package.json:32 | "ionic:build": "tsc && vite build" | Build the same web bundle through the Ionic script. | not measured |  |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:27"}]` |  |  |  |  |  |  |  |  |  |
| starts | ionic-react-conference-app | Ionic conference app | . | npm, run, preview | project | dichiarato | package.json:34 | "preview": "vite preview" | Preview the already built web application. | not measured |  |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:27"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/capacitor-sync.yml:36"}]` | web |  |  |  |  |  |  |  |  |
| tests | ionic-react-conference-app |  | . | npm, run, test:unit | ci | dichiarato | .github/workflows/CI.yml:49 | npm run test:unit | Run Vitest unit and component tests in jsdom. | not measured |  | package.json:41 | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:27"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/capacitor-sync.yml:36"}]` |  |  |  | unit | vitest |  |  |  |  |
| tests | ionic-react-conference-app |  | . | npm, run, test:unit:watch | project | dichiarato | package.json:42 | "test:unit:watch": "vitest" | Watch the local Vitest suites. | not measured |  |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:27"}]` |  |  |  | unit | vitest |  |  |  |  |
| tests | ionic-react-conference-app | Ionic conference app | . | npm, run, test:e2e | ci | dichiarato | .github/workflows/CI.yml:66 | npm run test:e2e | Run Chromium browser tests with Pixel and iPhone profiles; Playwright builds and previews dist on port 4314 in CI. | not measured |  | package.json:43 | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:27"}, {"root": ".", "argv": ["npx", "playwright", "install", "--with-deps", "chromium"], "declared_in": ".github/workflows/CI.yml:64"}]` | web | 4314 | playwright.config.ts:3 | ui | playwright | `{"CI": "true"}` | Without CI, the config starts or reuses the Vite dev server on the same port. |  |  |
| tests | ionic-react-conference-app |  | . | npm, test | project | dichiarato | package.json:40 | "test": "npm run test:unit && npm run test:e2e" | Run both Vitest and Playwright through the aggregate npm script. | not measured |  |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:27"}, {"root": ".", "argv": ["npx", "playwright", "install", "--with-deps", "chromium"], "declared_in": ".github/workflows/CI.yml:64"}]` |  |  |  |  | vitest and playwright |  |  |  |  |
| prepares |  |  | . | npx, cap, sync | ci | dichiarato | .github/workflows/capacitor-sync.yml:38 | npx cap sync | Synchronize dist and npm-managed plugins into both native projects. | not measured | `{"tools": [{"name": "macOS with Xcode and Swift package support", "at": ".github/workflows/capacitor-sync.yml:40"}]}` |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:27"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/capacitor-sync.yml:36"}]` |  |  |  |  |  |  | The checked-in workflow uses macOS so it can also handle native iOS prerequisites. | yes |  |
| prepares | App |  | . | xcodebuild, -resolvePackageDependencies, -project, ios/App/App.xcodeproj | ci | dichiarato | .github/workflows/capacitor-sync.yml:40 | xcodebuild -resolvePackageDependencies | Resolve the Swift packages used by the iOS app. | not measured | `{"tools": [{"name": "macOS with Xcode and Swift package support", "at": ".github/workflows/capacitor-sync.yml:40"}]}` |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:27"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/capacitor-sync.yml:36"}, {"root": ".", "argv": ["npx", "cap", "sync"], "declared_in": ".github/workflows/capacitor-sync.yml:38"}]` |  |  |  |  |  |  |  |  |  |
| tests | :app |  | android | ./gradlew, :app:test | convention | dichiarato | android/settings.gradle:1 | include ':app' | Unit tests of the Android shell. | not measured | `{"tools": [{"name": "JDK 21", "at": "android/app/capacitor.build.gradle:5"}, {"name": "Android SDK 36", "at": "android/variables.gradle:3"}]}` |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:27"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/capacitor-sync.yml:36"}, {"root": ".", "argv": ["npx", "cap", "sync", "android"], "declared_in": ".github/workflows/capacitor-sync.yml:38"}]` |  |  |  | unit | junit |  |  |  | android/app/src/test/java/com/getcapacitor/myapp/ExampleUnitTest.java:14 |
| builds | :app |  | android | ./gradlew, :app:assemble | convention | dichiarato | android/settings.gradle:1 | include ':app' | Builds the Android shell with the synchronized web bundle. | not measured | `{"tools": [{"name": "JDK 21", "at": "android/app/capacitor.build.gradle:5"}, {"name": "Android SDK 36", "at": "android/variables.gradle:3"}]}` |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:27"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/capacitor-sync.yml:36"}, {"root": ".", "argv": ["npx", "cap", "sync", "android"], "declared_in": ".github/workflows/capacitor-sync.yml:38"}]` |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | in_daodan | surface | needs | launcher | before | runner | scope | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | :app | Capacitor native shells | android |  | proposal | proposto | Launch the synchronized native Android app from Android Studio on a device or emulator. | The checked-in Android app declares a launcher activity and has an Android Studio-ready Gradle directory. | android/app/src/main/AndroidManifest.xml:18, android/app/build.gradle:7, capacitor.config.json:6 | not measured | android | `{"tools": [{"name": "JDK 21", "at": "android/app/capacitor.build.gradle:5"}, {"name": "Android SDK 36", "at": "android/variables.gradle:3"}]}` | `{"tool": "android-studio", "project": "android", "module": ":app", "action": "run"}` | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:27"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/capacitor-sync.yml:36"}, {"root": ".", "argv": ["npx", "cap", "sync", "android"], "declared_in": ".github/workflows/capacitor-sync.yml:38"}]` |  |  |  |
| builds | App |  | . |  | proposal | proposto | Build the iOS App target through Xcode for the selected destination. | The Xcode App target depends on the Swift package and the synchronized assets. | ios/App/App.xcodeproj/project.pbxproj:95, ios/App/CapApp-SPM/Package.swift:6, .github/workflows/capacitor-sync.yml:40, capacitor.config.json:6 | not measured |  | `{"tools": [{"name": "macOS with Xcode and Swift package support", "at": ".github/workflows/capacitor-sync.yml:40"}]}` | `{"tool": "xcode", "project": "ios/App/App.xcodeproj", "target": "App", "action": "build"}` | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:27"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/capacitor-sync.yml:36"}, {"root": ".", "argv": ["npx", "cap", "sync", "ios"], "declared_in": ".github/workflows/capacitor-sync.yml:38"}]` |  |  |  |
| starts | App | Capacitor native shells | . |  | proposal | proposto | Launch the synchronized iOS app through Xcode on a simulator or compatible device. | The pinned Xcode project defines an App target whose delegate starts the Capacitor runtime. | ios/App/App.xcodeproj/project.pbxproj:95, ios/App/App/AppDelegate.swift:9, .github/workflows/capacitor-sync.yml:40, capacitor.config.json:6 | not measured | ios | `{"tools": [{"name": "macOS with Xcode and Swift package support", "at": ".github/workflows/capacitor-sync.yml:40"}]}` | `{"tool": "xcode", "project": "ios/App/App.xcodeproj", "target": "App", "action": "run"}` | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:27"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/capacitor-sync.yml:36"}, {"root": ".", "argv": ["npx", "cap", "sync", "ios"], "declared_in": ".github/workflows/capacitor-sync.yml:38"}]` |  |  |  |
| tests | :app |  | android | ./gradlew, :app:connectedDebugAndroidTest | proposal | proposto | Run the generated Android instrumented sample on a connected device or emulator. | The Android application declares AndroidJUnitRunner and contains an instrumented sample test. | android/app/src/androidTest/java/com/getcapacitor/myapp/ExampleInstrumentedTest.java, android/app/build.gradle:12, android/gradlew, capacitor.config.json:6, android/app/src/androidTest/java/com/getcapacitor/myapp/ExampleInstrumentedTest.java:24, android/app/build.gradle:7 | not measured |  | `{"tools": [{"name": "JDK 21", "at": "android/app/capacitor.build.gradle:5"}, {"name": "Android SDK 36", "at": "android/variables.gradle:3"}, {"name": "Connected Android device or emulator", "at": "android/app/build.gradle:12"}]}` |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/CI.yml:27"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/capacitor-sync.yml:36"}, {"root": ".", "argv": ["npx", "cap", "sync", "android"], "declared_in": ".github/workflows/capacitor-sync.yml:38"}]` | AndroidJUnitRunner | integration | The inherited sample asserts com.getcapacitor.app, but the configured application ID is io.ionic.conference.react. That assertion is expected to fail at this pin. |

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units | used_for |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CI | Selects the production build and preview webServer, CI reporters and retries. The local runner uses development Vite. | no | no | playwright.config.ts:29 |  | ionic-react-conference-app | tests |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Production account and push backend | The app is a fictional conference demo. The profile uses local preferences; the native Gradle configuration conditionally enables Google Services if configured separately. |
| Native app test coverage | Playwright runs browser simulations with Pixel and iPhone profiles. The Android instrumentation sample expects the template application ID rather than the configured app ID. |

### Of the graph

| what | why |
| --- | --- |
| Client-side routes rather than backend APIs | React Router uses the paths inside the browser and Capacitor WebView. The package does not declare a separate application backend. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| ionic-react-conference-app | No standalone debugger configuration is declared. | Vite and native IDEs expose normal development tools. CI declares browser checks and native synchronization. | no_debug |
| ionic-react-conference-app | No external account or sign-in is required for the demo. | The login form updates local Capacitor Preferences rather than a network identity service. | no_login |
| App | No dedicated iOS test target is declared. | Playwright's iPhone profile uses Chromium and does not exercise iOS native code. | no_tests |
| ionic-react-conference-app | Push services are not configured in the example. | The Android build conditionally uses separately supplied Google Services configuration. | not_established |
