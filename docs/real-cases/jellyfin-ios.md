# Jellyfin for iOS (`jellyfin-ios`)

Written by `python tests/references/case_pages.py` from the references in `examples/jellyfin-ios/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/jellyfin/jellyfin-ios |
| commit | 38cf41817f46cda9d3c24b81e8b4538894b2e363 |
| licence | MPL-2.0 |
| why | Expo and React Native iOS app with a committed ios/ Xcode project, a CocoaPods Podfile and a Gemfile for fastlane beside package.json |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 43 |
| flows | 38 |
| flow steps | 222 |
| modules | 3 |
| entry points | 144 |
| routes joined to callers | 0 |
| external calls | 11 |
| stores | 9 |
| declared commands | 21 |
| proposed commands | 0 |
| environment variables | 14 |
| of which secret | 4 |
| logins | 1 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Jellyfin for iOS | altro |  |  |  | The Jellyfin client for iPhone and iPad: an Expo and React Native app that wraps the web interface of a Jellyfin server the user names, and adds native players, downloads and settings. | . | `[{"at": "README.md:1", "has": "Jellyfin for iOS"}, {"at": "app.json:32", "has": "org.jellyfin.expo"}]` |  |  |  |  |  |
| User | attore | external |  |  | The person who uses the app: names a Jellyfin server, browses its web interface, downloads and plays media, changes the settings. |  | `[{"at": "components/ServerInput.js:111", "has": "onSubmitEditing"}]` | screens/AddServerScreen.js, screens/SettingsScreen.js, screens/DownloadScreen.tsx |  |  |  |  |
| Maintainer | attore | external |  |  | The person of the project who starts the release workflows by hand and runs the maintenance scripts. |  | `[{"at": ".github/workflows/publish-beta.yml:4", "has": "workflow_dispatch"}]` | .github/workflows/publish-beta.yml, .github/workflows/bump-version.yml, scripts/bump_version |  |  |  |  |
| Contributor | attore | external |  |  | Whoever pushes to master or opens a pull request, which starts the checks. |  | `[{"at": ".github/workflows/code-quality.yml:10", "has": "pull_request"}]` | .github/workflows/code-quality.yml |  |  |  |  |
| iPhone or iPad | dispositivo | external |  |  | The Apple device the app runs on: iOS is the only platform of app.json, tablets included. |  | `[{"at": "app.json:8", "has": "\"ios\""}, {"at": "app.json:30", "has": "\"supportsTablet\": true"}, {"at": "ios/Jellyfin/Info.plist:34", "has": "LSRequiresIPhoneOS"}]` | app.json, ios/Jellyfin/Info.plist, ios/Podfile |  |  |  |  |
| Jellyfin Server | servizio o API | external |  |  | The media server the user hosts and names by its address: it serves the web interface the app shows, the media streams and the files the app downloads. |  | `[{"at": "utils/ServerValidator.js:82", "has": "Jellyfin Server"}, {"at": "components/NativeShellWebView.tsx:212", "has": "server.urlString"}, {"at": "package.json:44", "has": "@jellyfin/sdk"}]` | utils/ServerValidator.js, components/NativeShellWebView.tsx, features/downloads/hooks/useDownloadHandler.ts, package.json | jellyfin | provider | media server: web interface, sign-in, media streams and downloadable files | its web interface loaded in a WebView with injected scripts, plus HTTP calls with fetch and @jellyfin/sdk |
| App Store Connect | servizio o API | external |  |  | Apple's service that receives the signed build and gives it to the TestFlight testers. |  | `[{"at": "fastlane/Fastfile:58", "has": "upload_to_testflight"}, {"at": "fastlane/Fastfile:40", "has": "app_store_connect_api_key"}]` | fastlane/Fastfile, fastlane/Appfile, .github/workflows/publish-beta.yml | app-store | provider | distribution of the beta builds to testers (TestFlight) | upload by fastlane with an App Store Connect API key |
| Github Actions | servizio o API | external |  |  | The runner of the repository's workflows: checks, scans, version bump and beta publication. |  | `[{"at": ".github/workflows/code-quality.yml:16", "has": "runs-on: ubuntu-latest"}, {"at": ".github/workflows/publish-beta.yml:23", "has": "runs-on: macos-26"}]` | .github/workflows | github.actions | provider | continuous integration and release runner | workflows started by pushes, pull requests, schedules and by hand |
| SonarCloud | servizio o API | external |  |  | The hosted analysis that receives the sources and the test coverage of each pull request. |  | `[{"at": "sonar-project.properties:1", "has": "jellyfin_jellyfin-expo"}, {"at": ".github/workflows/sonarcloud.yml:34", "has": "sonarqube-scan-action"}]` | sonar-project.properties, .github/workflows/sonarcloud.yml | sonarcloud | provider | code quality and coverage analysis of pull requests | scan action in CI with a token |
| Weblate | servizio o API | external |  |  | The Jellyfin project's translation site (translate.jellyfin.org), where every language but English is translated. |  | `[{"at": "CONTRIBUTING.md:30", "has": "Jellyfin Weblate instance"}, {"at": "constants/Links.js:41", "has": "translate.jellyfin.org"}]` | CONTRIBUTING.md, README.md, constants/Links.js |  | piattaforma di integrazione | source of the translations | translation commits to langs/, as the documentation says |
| Downloads folder | filesystem | external |  | iPhone or iPad | The folder Downloads/ in the app's document directory, shared with the Files app, where downloaded media files are written; older downloads sit in <server id>/<item id>/. |  | `[{"at": "models/DownloadModel.ts:42", "has": "DOWNLOADS_DIRECTORY = 'Downloads/'"}, {"at": "models/DownloadModel.ts:122", "has": "FileSystem.documentDirectory"}, {"at": "app.json:43", "has": "UIFileSharingEnabled"}]` | models/DownloadModel.ts:42, models/DownloadModel.ts:122, features/downloads/hooks/useDownloadHandler.ts:144, screens/DownloadScreen.tsx:52 |  |  |  |  |
| Mobile app | applicazione |  | Jellyfin for iOS | iPhone or iPad | The React Native app written in TypeScript and JavaScript: navigation, screens, the web view that hosts the server's web interface, native players, downloads, stores and translations. | App.js, index.js, i18n.ts, languages.ts, navigation, screens, components, features, hooks, stores, models, utils, constants, themes, types, langs, assets, __mocks__, app.json, package.json, babel.config.js, metro.config.js, jest.setup.js, tsconfig.json | `[{"at": "index.js:8", "has": "registerRootComponent(App)"}, {"at": "package.json:54", "has": "\"expo\""}, {"at": "package.json:79", "has": "\"react-native\""}]` |  |  |  |  |  |
| iOS project | altro |  | Jellyfin for iOS | iPhone or iPad | The committed Xcode project of the target Jellyfin (the Expo prebuild): the native binary that hosts the JavaScript bundle, with its Podfile, Info.plist and entitlements. | ios | `[{"at": "ios/Podfile:12", "has": "target 'Jellyfin'"}, {"at": "ios/Jellyfin/AppDelegate.mm:49", "has": "moduleName:@\"main\""}, {"at": "CONTRIBUTING.md:66", "has": "Expo prebuild for iOS"}]` |  |  |  |  |  |
| Build and release | altro |  | Jellyfin for iOS |  | What checks, versions and publishes the app: the GitHub workflows, the fastlane lane with its Gemfile, the maintenance scripts, the Sonar configuration and the patches, of which only boost1760.patch is applied, after the npm install. Renovate's configuration and the release notes categories are here too. | .github, fastlane, scripts, Gemfile, Gemfile.lock, sonar-project.properties, patches | `[{"at": "fastlane/Fastfile:22", "has": "lane :beta"}, {"at": ".github/workflows/code-quality.yml:1", "has": "Code quality"}, {"at": "package.json:5", "has": "patches/boost1760.patch"}]` |  |  |  |  |  |
| App root | funzionalità |  | Mobile app |  | The root component: waits for the stores, migrates the old MobX data, loads fonts, images and the scripts to inject, applies the theme and locks the screen orientation. | App.js, index.js, hooks/useHydrated.ts, hooks/useMobxMigration.ts, components/ThemeSwitcher.js, themes | `[{"at": "App.js:88", "has": "migrateStores()"}, {"at": "App.js:98", "has": "ScreenOrientation.lockAsync"}]` |  |  |  |  |  |
| Tab bar | schermata |  | Mobile app | iPhone or iPad | The navigation of the app: the bottom tabs Home, Downloads and Settings, with the badge of new downloads, and the stacks that choose between Add Server and the tabs. | navigation, hooks/useActiveServerHandler.ts, constants/Screens.ts | `[{"at": "navigation/TabNavigator.tsx:83", "has": "name={Screens.HomeTab}"}, {"at": "navigation/TabNavigator.tsx:91", "has": "name={Screens.DownloadsTab}"}, {"at": "navigation/TabNavigator.tsx:101", "has": "name={Screens.SettingsTab}"}]` |  |  |  |  |  |
| Add Server | schermata |  | Mobile app | iPhone or iPad | The first screen when no server is saved, and the screen opened from Settings: the logo and the field Server Address. | screens/AddServerScreen.js, components/ServerInput.js | `[{"at": "navigation/AppNavigator.tsx:63", "has": "headings.addServer"}, {"at": "components/ServerInput.js:82", "has": "server-input"}]` |  |  |  |  |  |
| What is Jellyfin? | schermata |  | Mobile app | iPhone or iPad | The help sheet opened from the question mark of Add Server: what Jellyfin is and a link to the guide for hosting a server. | screens/ServerHelpScreen.js | `[{"at": "langs/en.json:65", "has": "What is Jellyfin?"}, {"at": "screens/ServerHelpScreen.js:35", "has": "serverHelp.heading"}]` |  |  |  |  |  |
| Home | schermata |  | Mobile app | iPhone or iPad | The Home tab: a web view with pull to refresh that loads the web interface of the active server, injects the NativeShell scripts and handles the messages the page sends back. | screens/HomeScreen.js, components/NativeShellWebView.tsx, components/RefreshWebView.tsx | `[{"at": "screens/HomeScreen.js:161", "has": "<NativeShellWebView"}, {"at": "components/NativeShellWebView.tsx:212", "has": "source={{ uri: server.urlString }}"}, {"at": "components/NativeShellWebView.tsx:218", "has": "onMessage={onMessage}"}]` |  |  |  |  |  |
| NativeShell scripts | funzionalità |  | Mobile app | iPhone or iPad | The scripts injected into the server's web interface: window.NativeShell (app host, downloads, fullscreen, links, media session), the two player plugins and the router shim. They talk to the app with postMessage. | assets/js, utils/StaticScriptLoader.js | `[{"at": "assets/js/NativeShell.staticjs:35", "has": "window.NativeShell"}, {"at": "utils/StaticScriptLoader.js:27", "has": "NativeShell.staticjs"}, {"at": "metro.config.js:13", "has": "assetExts.push('staticjs')"}]` |  |  |  |  |  |
| Connection error | schermata |  | Mobile app | iPhone or iPad | The screen shown in place of Home when the server answers with an HTTP error: the code, the address and a retry button; it has no title. | screens/ErrorScreen.js, components/ErrorView.tsx | `[{"at": "navigation/HomeNavigator.tsx:38", "has": "name={Screens.ErrorScreen}"}, {"at": "screens/ErrorScreen.js:82", "has": "navigation.replace(Screens.HomeScreen)"}]` |  |  |  |  |  |
| Downloads | schermata |  | Mobile app | iPhone or iPad | The Downloads tab: the list of downloaded items with their status, a menu to play, open in Files, share or delete each, and an edit mode to delete several. | screens/DownloadScreen.tsx, features/downloads/components, features/downloads/utils/downloadItemActions.ts, features/downloads/constants/DownloadAction.ts, features/downloads/types, components/MenuViewButton | `[{"at": "navigation/TabNavigator.tsx:94", "has": "headings.downloads"}, {"at": "screens/DownloadScreen.tsx:222", "has": "<DownloadListItem"}]` |  |  |  |  |  |
| Settings | schermata |  | Mobile app | iPhone or iPad | The Settings tab: the saved servers, Add Server, the switches (keep awake, rotation lock, native video player, fMP4, transcoded downloads, tab labels, theme), the links, Reset Application and the app version. | screens/SettingsScreen.js, components/ServerListItem.js, components/SwitchListItem.js, components/ButtonListItem.js, components/BrowserListItem.js, components/AppInfoFooter.tsx, constants/Links.js | `[{"at": "navigation/SettingsNavigator.tsx:33", "has": "headings.settings"}, {"at": "screens/SettingsScreen.js:186", "has": "headings.servers"}]` |  |  |  |  |  |
| Developers, Developers, Developers! | schermata |  | Mobile app | iPhone or iPad | The developer settings, opened by a long press on the version in Settings: the switch of the experimental native audio player. | screens/DevSettingsScreen.js | `[{"at": "navigation/SettingsNavigator.tsx:40", "has": "Developers, Developers, Developers!"}, {"at": "screens/DevSettingsScreen.js:34", "has": "Native Audio Player"}]` |  |  |  |  |  |
| Native video player | schermata |  | Mobile app | iPhone or iPad | The fullscreen video player of the system (expo-av with native controls), used for the server's videos when the setting is on and for downloaded files. | components/VideoPlayer.js | `[{"at": "components/VideoPlayer.js:70", "has": "presentFullscreenPlayer"}, {"at": "components/VideoPlayer.js:93", "has": "useNativeControls"}]` |  |  |  |  |  |
| Native audio player | funzionalità |  | Mobile app | iPhone or iPad | The experimental audio player without a screen of its own (expo-av), which plays the server's audio streams in the background. | components/AudioPlayer.js | `[{"at": "components/AudioPlayer.js:47", "has": "Audio.Sound.createAsync"}, {"at": "components/AudioPlayer.js:24", "has": "staysActiveInBackground: true"}]` |  |  |  |  |  |
| Download manager | funzionalità |  | Mobile app |  | The hook that runs the pending downloads, at most three at a time: asks the server how to stream or transcode the item, downloads the file and updates the record. | features/downloads/hooks/useDownloadHandler.ts, features/downloads/utils/profile.ts, features/downloads/utils/file.ts, utils/File.ts | `[{"at": "features/downloads/hooks/useDownloadHandler.ts:32", "has": "MAX_CONCURRENT_DOWNLOADS = 3"}, {"at": "features/downloads/hooks/useDownloadHandler.ts:144", "has": "FileSystem.createDownloadResumable"}, {"at": "App.js:45", "has": "useDownloadHandler(isMigrated)"}]` |  |  |  |  |  |
| Server validation | funzionalità |  | Mobile app |  | The check of a server address: normalises the URL and asks the server its public system info, with a five second timeout. | utils/ServerValidator.js, utils/Fetch.js | `[{"at": "utils/ServerValidator.js:33", "has": "system/info/public"}, {"at": "utils/ServerValidator.js:82", "has": "responseJson.ProductName === 'Jellyfin Server'"}]` |  |  |  |  |  |
| Localization | funzionalità |  | Mobile app |  | The translations: one JSON file per language in langs/, the generated list languages.ts and the i18next setup that follows the device's locale. | i18n.ts, languages.ts, langs | `[{"at": "i18n.ts:22", "has": "resourcesToBackend"}, {"at": "languages.ts:12", "has": "require('./langs/af.json')"}]` |  |  |  |  |  |
| Local storage | database |  | Mobile app | iPhone or iPad | The key-value storage of the device (AsyncStorage), where the zustand stores persist as JSON under the keys ServerStore, SettingStore, DownloadStore and RootStore, beside the keys of the old MobX store and of its migration. | stores, hooks/useStores.ts | `[{"at": "stores/ServerStore.ts:92", "has": "createJSONStorage(() => AsyncStorage"}, {"at": "stores/DownloadStore.ts:130", "has": "AsyncStorage.setItem(name, str)"}]` |  |  |  |  |  |
| Server | entità |  | Local storage | Local storage | A saved server: generated id, URL and the public info last fetched (name, version). | models/ServerModel.ts, stores/ServerStore.ts, store:AsyncStorage/ServerStore | `[{"at": "stores/ServerStore.ts:36", "has": "STORE_NAME = 'ServerStore'"}, {"at": "models/ServerModel.ts:13", "has": "class ServerModel"}]` |  |  |  |  |  |
| Download | entità |  | Local storage | Local storage | A download: the item, the server URL, the API key taken from the download URL, the file name, the status (pending, downloading, complete, failed, missing) and whether it is new. | models/DownloadModel.ts, stores/DownloadStore.ts, features/downloads/constants/DownloadStatus.ts, utils/baseItem.ts, store:AsyncStorage/DownloadStore | `[{"at": "stores/DownloadStore.ts:50", "has": "STORE_NAME = 'DownloadStore'"}, {"at": "models/DownloadModel.ts:44", "has": "class DownloadModel"}]` |  |  |  |  |  |
| App settings | entità |  | Local storage | Local storage | The settings of the app: the active server, the switches of Settings and the theme. | stores/SettingStore.ts, store:AsyncStorage/SettingStore | `[{"at": "stores/SettingStore.ts:63", "has": "STORE_NAME = 'SettingStore'"}, {"at": "stores/SettingStore.ts:67", "has": "activeServer: 0"}]` |  |  |  |  |  |
| Device id | entità |  | Local storage | Local storage | The random id that names this installation to the server; the only persisted field of the root store, whose other fields (fullscreen, reload required) live in memory. | stores/RootStore.ts, store:AsyncStorage/RootStore | `[{"at": "stores/RootStore.ts:43", "has": "deviceId: uuidv4()"}, {"at": "stores/RootStore.ts:83", "has": "partialize: state => ({ deviceId: state.deviceId })"}]` |  |  |  |  |  |
| Playback state | entità |  | Mobile app |  | What the native players are playing, kept in memory only: media type, URI, backdrop, position, playing and finished flags, and the play-pause and stop requests. | stores/MediaStore.ts, utils/Time.ts | `[{"at": "stores/MediaStore.ts:57", "has": "STORE_NAME = 'MediaStore'"}, {"at": "stores/MediaStore.ts:71", "has": "useMediaStore = create"}]` |  |  |  |  |  |
| Code quality workflow | altro |  | Build and release |  | The workflow of every push and pull request to master: eslint, a Metro export for iOS, the TypeScript check and the Jest tests with coverage. | .github/workflows/code-quality.yml | `[{"at": ".github/workflows/code-quality.yml:33", "has": "npm run lint"}, {"at": ".github/workflows/code-quality.yml:96", "has": "npx jest --coverage"}]` |  |  |  |  |  |
| Beta publication | altro |  | Build and release |  | The workflow Publish Beta and the fastlane lane beta: signing setup, pod install, Release build of the scheme Jellyfin and, on request, upload to TestFlight. | .github/workflows/publish-beta.yml, fastlane, Gemfile, Gemfile.lock | `[{"at": ".github/workflows/publish-beta.yml:89", "has": "bundle exec fastlane beta"}, {"at": "fastlane/Fastfile:22", "has": "lane :beta"}]` |  |  |  |  |  |
| Version bump | altro |  | Build and release |  | The workflow Bump Version and the script bump_version: write the new version and build number in app.json, regenerate Info.plist with expo prebuild, update package.json and open a branch or a pull request. | .github/workflows/bump-version.yml, scripts/bump_version | `[{"at": ".github/workflows/bump-version.yml:48", "has": "npm run build -- --no-install"}, {"at": "scripts/bump_version:29", "has": ".expo.ios.buildNumber \|= $bv"}]` |  |  |  |  |  |
| SonarCloud scan | altro |  | Build and release |  | The workflow that runs after Code quality on a pull request: downloads the coverage artifact and sends the scan to SonarCloud. | .github/workflows/sonarcloud.yml, sonar-project.properties | `[{"at": ".github/workflows/sonarcloud.yml:5", "has": "workflows: [ \"Code quality\" ]"}, {"at": "sonar-project.properties:11", "has": "coverage/lcov.info"}]` |  |  |  |  |  |
| CodeQL scan | lavoro a orario |  | Build and release |  | The security analysis of the JavaScript sources, every Saturday and on pushes and pull requests to master. | .github/workflows/codeql-analysis.yml | `[{"at": ".github/workflows/codeql-analysis.yml:9", "has": "cron: '30 7 * * 6'"}, {"at": ".github/workflows/codeql-analysis.yml:29", "has": "security-extended"}]` |  |  |  |  |  |
| Stale issue check | lavoro a orario |  | Build and release |  | The daily job that marks as stale the question issues without comments for 120 days and closes them 21 days later. | .github/workflows/repo-stale.yaml | `[{"at": ".github/workflows/repo-stale.yaml:5", "has": "cron: '30 1 * * *'"}, {"at": ".github/workflows/repo-stale.yaml:16", "has": "days-before-stale: 120"}]` |  |  |  |  |  |
| Merge conflict labeller | altro |  | Build and release |  | The workflow that labels the pull requests with merge conflicts and comments on them. | .github/workflows/automation.yml | `[{"at": ".github/workflows/automation.yml:21", "has": "actions-label-merge-conflict"}]` |  |  |  |  |  |
| Language list generator | altro |  | Build and release |  | The script that rewrites languages.ts from the files of langs/, leaving out a language with fewer than two translated keys. | scripts/generate_langs.js | `[{"at": "scripts/generate_langs.js:43", "has": "languages.ts"}, {"at": "languages.ts:8", "has": "auto-generated by scripts/generate_langs.js"}]` |  |  |  |  |  |

## 4. Flows

### Server addition

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Settings, Add Server, Server validation, Jellyfin Server, Server, Tab bar, App settings, Home |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | types an address in the field Server Address and submits it with the keyboard |
| controllo dell'interfaccia | Settings | the button Add Server opens the screen when servers are already saved |

**Effects**

| node | what |
| --- | --- |
| Server | the server is saved in the list |
| App settings | the new server is the active one |
| Home | the web interface of the new server is shown |
| Add Server | a message under the field when the address is empty, invalid, unreachable or not a Jellyfin server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Add Server | navigation to Add Server, when the addition starts from Settings | attiva | screens/SettingsScreen.js:46 | navigation.navigate(Screens.AddServerScreen) |
| 2 | User | Add Server | server address, submitted | attiva | components/ServerInput.js:111 | onSubmitEditing={() => onAddServer()} |
| 3 | Add Server | Server validation | parsed URL of the server | chiama | components/ServerInput.js:63 | validateServer({ url }) |
| 4 | Server validation | Jellyfin Server | GET system/info/public | chiama | utils/ServerValidator.js:36 | fetchWithTimeout(infoUrl |
| 5 | Jellyfin Server | Server validation | public system info with the product name | trasferisce | utils/ServerValidator.js:82 | responseJson.ProductName |
| 6 | Server validation | Add Server | valid or not, with the reason | trasferisce | components/ServerInput.js:65 | validation.isValid |
| 7 | Add Server | Server | new server with a generated id and the URL | scrive | components/ServerInput.js:75 | serverStore.addServer({ url }) |
| 8 | Server | Tab bar | server list that grew | legge | hooks/useActiveServerHandler.ts:26 | serverCount < serverStore.servers.length |
| 9 | Tab bar | App settings | index of the new server as the active server | scrive | hooks/useActiveServerHandler.ts:31 | settingStore.set({ activeServer }) |
| 10 | Tab bar | Home | navigation to Home for the new server | attiva | hooks/useActiveServerHandler.ts:34 | navigation.replace( |
| 11 | Home | Jellyfin Server | request of the web interface at the new server's URL | chiama | components/NativeShellWebView.tsx:212 | source={{ uri: server.urlString }} |

### Server help

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Add Server, What is Jellyfin? |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | taps the question mark beside Server Address |

**Effects**

| node | what |
| --- | --- |
| What is Jellyfin? | the help sheet is shown |
| Add Server | shown again when the sheet is closed with OK |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Add Server | tap on the question mark | attiva | screens/AddServerScreen.js:64 | onPress={() => { |
| 2 | Add Server | What is Jellyfin? | navigation to the help sheet | attiva | screens/AddServerScreen.js:65 | navigation.navigate(Screens.ServerHelpScreen) |
| 3 | User | What is Jellyfin? | tap on OK | attiva | screens/ServerHelpScreen.js:52 | common.ok |
| 4 | What is Jellyfin? | Add Server | return to the screen below the sheet | attiva | screens/ServerHelpScreen.js:54 | navigation.goBack() |

### Web interface browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Tab bar, Home, Server, App settings, NativeShell scripts, Jellyfin Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | opens the Home tab, or presses it again to go to the home of the web interface |

**Effects**

| node | what |
| --- | --- |
| Home | the web interface of the active server is shown and used inside the web view, sign-in included |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Tab bar | tap on the Home tab | attiva | navigation/TabNavigator.tsx:83 | name={Screens.HomeTab} |
| 2 | Tab bar | Home | Home screen of the tab | attiva | navigation/HomeNavigator.tsx:35 | component={HomeScreen} |
| 3 | App settings | Home | index of the active server | legge | components/NativeShellWebView.tsx:40 | settingStore.activeServer |
| 4 | Server | Home | URL of the active server | legge | screens/HomeScreen.js:143 | serverStore.servers[settingStore.activeServer] |
| 5 | NativeShell scripts | Home | text of the scripts to inject | legge | components/NativeShellWebView.tsx:67 | StaticScriptLoader.scripts.NativeShell |
| 6 | Home | Jellyfin Server | request of the web interface at the server URL | chiama | components/NativeShellWebView.tsx:212 | source={{ uri: server.urlString }} |
| 7 | Home | NativeShell scripts | scripts injected into the page before its content loads, with app info, settings and device profile | trasferisce | components/NativeShellWebView.tsx:215 | injectedJavaScriptBeforeContentLoaded |
| 8 | Jellyfin Server | Home | pages of the web interface | trasferisce | screens/HomeScreen.js:209 | onLoadEnd |
| 9 | Home | NativeShell scripts | go home command for the web router, when the active Home tab is pressed | chiama | screens/HomeScreen.js:45 | window.ExpoRouterShim.home() |
| 10 | NativeShell scripts | Jellyfin Server | go home call on the router of the web interface | chiama | assets/js/ExpoRouterShim.staticjs:28 | router.goHome() |

### Web interface refresh

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Home, Playback state, Native video player, Native audio player, Jellyfin Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | pulls the web view down, outside fullscreen |

**Effects**

| node | what |
| --- | --- |
| Native video player | a video playing in the native player stops |
| Native audio player | an audio playing in the native player stops |
| Jellyfin Server | serves the page again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Home | pull to refresh | attiva | components/RefreshWebView.tsx:35 | onRefresh={onRefresh} |
| 2 | Home | Playback state | stop request for the native players | scrive | components/NativeShellWebView.tsx:86 | mediaStore.set({ shouldStop: true }) |
| 3 | Playback state | Native video player | stop request | legge | components/VideoPlayer.js:61 | mediaStore.shouldStop |
| 4 | Playback state | Native audio player | stop request | legge | components/AudioPlayer.js:97 | mediaStore.shouldStop |
| 5 | Home | Jellyfin Server | reload of the page | chiama | components/NativeShellWebView.tsx:89 | innerRef.current?.reload() |

### Server connection error

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Jellyfin Server, Home, Connection error, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Jellyfin Server | answers the page request of the web view with an HTTP error, or does not answer |
| controllo dell'interfaccia | User | presses the retry button or pulls to refresh |

**Effects**

| node | what |
| --- | --- |
| Connection error | an HTTP error is shown with its code and the address |
| Home | a failed load is shown with its code and the address, inside the web view; after a retry the web interface is loaded again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Jellyfin Server | Home | HTTP error status of the page load | trasferisce | screens/HomeScreen.js:202 | setHttpErrorStatus(state) |
| 2 | Home | Connection error | heading, message, error code and address | attiva | screens/HomeScreen.js:105 | navigation.replace(Screens.ErrorScreen |
| 3 | User | Connection error | tap on the retry button, or pull to refresh | attiva | screens/ErrorScreen.js:82 | onPress={() => navigation.replace(Screens.HomeScreen)} |
| 4 | Connection error | Home | return to Home, which loads again | attiva | screens/ErrorScreen.js:62 | navigation.replace(Screens.HomeScreen) |
| 5 | Jellyfin Server | Home | error code of a load that failed, shown inside the web view | trasferisce | screens/HomeScreen.js:174 | renderError={errorCode |
| 6 | User | Home | tap on the retry button of the error inside the web view | attiva | screens/HomeScreen.js:191 | onPress={() => webview.current?.reload()} |
| 7 | Home | Jellyfin Server | reload of the page | chiama | screens/HomeScreen.js:191 | webview.current?.reload() |

### Web view recovery

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | iPhone or iPad, Home, Jellyfin Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | iPhone or iPad | the system ends the content process of the web view |

**Effects**

| node | what |
| --- | --- |
| Jellyfin Server | serves the page again to the reloaded web view |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | iPhone or iPad | Home | end of the web view's content process | attiva | screens/HomeScreen.js:214 | onContentProcessDidTerminate |
| 2 | Home | Jellyfin Server | reload of the page | chiama | screens/HomeScreen.js:215 | webview.current?.reload() |

### Web console forwarding

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Jellyfin Server, NativeShell scripts, Home |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Jellyfin Server | the web interface writes to its console, or an error reaches window.onerror |

**Effects**

| node | what |
| --- | --- |
| Home | errors and warnings are written to the app's own console; debug, info and log lines are dropped |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Jellyfin Server | NativeShell scripts | console line of the web interface | chiama | assets/js/NativeShell.staticjs:27 | window.console = Object.assign(window.console |
| 2 | NativeShell scripts | Home | message console.error, console.warn and the others with the text | trasferisce | assets/js/NativeShell.staticjs:29 | postExpoEvent('console.error', text) |

### Server selection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Settings, App settings, Home, Jellyfin Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | taps a server in the list of Settings |

**Effects**

| node | what |
| --- | --- |
| App settings | the chosen server is the active one |
| Home | the web interface of the chosen server is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Settings | tap on a server of the list | attiva | components/ServerListItem.js:29 | onPress={() => onPress(index)} |
| 2 | Settings | App settings | index of the chosen server | scrive | screens/SettingsScreen.js:68 | settingStore.set({ activeServer: index }) |
| 3 | Settings | Home | navigation to the Home tab | attiva | screens/SettingsScreen.js:70 | navigation.navigate(Screens.HomeTab) |
| 4 | App settings | Home | index of the active server | legge | screens/HomeScreen.js:143 | settingStore.activeServer |
| 5 | Home | Jellyfin Server | request of the web interface at the chosen server's URL | chiama | components/NativeShellWebView.tsx:212 | source={{ uri: server.urlString }} |

### Server removal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Settings, Server, Tab bar, App settings, Home, Add Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | presses the trash button of a server and confirms |

**Effects**

| node | what |
| --- | --- |
| Server | the server is no longer in the list |
| Home | the first remaining server is shown |
| Add Server | shown when no server is left |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Settings | trash button, then the confirmation of the alert | attiva | components/ServerListItem.js:67 | onPress={() => onDelete(index)} |
| 2 | Settings | Server | index of the server to remove | scrive | screens/SettingsScreen.js:59 | serverStore.removeServer(index) |
| 3 | Server | Tab bar | server list that shrank | legge | hooks/useActiveServerHandler.ts:44 | serverCount > serverStore.servers.length |
| 4 | Tab bar | App settings | first server as the active one, or none | scrive | hooks/useActiveServerHandler.ts:50 | settingStore.set({ activeServer: 0 }) |
| 5 | Tab bar | Home | navigation to Home while servers remain | attiva | hooks/useActiveServerHandler.ts:52 | navigation.replace( |
| 6 | Tab bar | Add Server | navigation when no server is left | attiva | hooks/useActiveServerHandler.ts:65 | navigation.replace(Screens.AddServerScreen) |

### Server information refresh

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Tab bar, Settings, Server, Server validation, Jellyfin Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | opens the Settings tab for the first time, when its screen is mounted |

**Effects**

| node | what |
| --- | --- |
| Server | each server holds its latest public info and whether it is online |
| Settings | the list shows each server's name, version and address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Tab bar | tap on the Settings tab | attiva | navigation/TabNavigator.tsx:101 | name={Screens.SettingsTab} |
| 2 | Tab bar | Settings | Settings screen of the tab | attiva | navigation/SettingsNavigator.tsx:31 | component={SettingsScreen} |
| 3 | Settings | Server | request to refresh the info of every server | chiama | screens/SettingsScreen.js:38 | serverStore.fetchInfo() |
| 4 | Server | Server validation | URL of each server | chiama | models/ServerModel.ts:43 | fetchServerInfo(this) |
| 5 | Server validation | Jellyfin Server | GET system/info/public | chiama | utils/ServerValidator.js:36 | fetchWithTimeout(infoUrl |
| 6 | Jellyfin Server | Server validation | public system info | trasferisce | utils/ServerValidator.js:41 | response.json() |
| 7 | Server validation | Server | public system info, with the server name and version | trasferisce | models/ServerModel.ts:46 | this.info = info |
| 8 | Server | Settings | name, version and address of each server | legge | screens/SettingsScreen.js:187 | serverStore.servers.slice() |

### File download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Jellyfin Server, NativeShell scripts, Home, Download, App settings, Device id, Download manager, Downloads folder, Tab bar, Downloads |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Jellyfin Server | the web interface calls NativeShell.downloadFile when the user downloads an item in it |

**Effects**

| node | what |
| --- | --- |
| Downloads folder | the media file is saved |
| Download | the record ends as complete or failed |
| Tab bar | the Downloads tab shows the count of new downloads |
| Downloads | the item is listed with its status |
| Home | an alert when the message lacks the key, the file name or the item; nothing is added |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Jellyfin Server | NativeShell scripts | item, file name and URL to download, from the web interface | chiama | assets/js/NativeShell.staticjs:94 | downloadFile: function(item) |
| 2 | NativeShell scripts | Home | message downloadFile with the item | trasferisce | assets/js/NativeShell.staticjs:95 | postExpoEvent('downloadFile' |
| 3 | Home | Download | new pending download: item, server URL, API key, file name, URL | scrive | components/NativeShellWebView.tsx:139 | downloadStore.add(new DownloadModel( |
| 4 | Download | Download manager | pending downloads | legge | features/downloads/hooks/useDownloadHandler.ts:191 | download.status === DownloadStatus.Pending |
| 5 | App settings | Download manager | switch of the transcoded downloads | legge | features/downloads/hooks/useDownloadHandler.ts:127 | settingStore.isExperimentalDownloadsEnabled |
| 6 | Device id | Download manager | SDK client with the app name, the device name and the device id | legge | features/downloads/hooks/useDownloadHandler.ts:122 | rootStore.getSdk().createApi( |
| 7 | Download manager | Jellyfin Server | playback info request with the download device profile, when transcoded downloads are on | chiama | features/downloads/hooks/useDownloadHandler.ts:41 | getPostedPlaybackInfo |
| 8 | Jellyfin Server | Download manager | media sources of the item: direct stream, or the transcoding URL | trasferisce | features/downloads/hooks/useDownloadHandler.ts:49 | playbackInfo.MediaSources |
| 9 | Download manager | Jellyfin Server | GET of the stream, of the transcoding URL or of the original file | chiama | features/downloads/hooks/useDownloadHandler.ts:155 | resumable.downloadAsync() |
| 10 | Download manager | Downloads folder | downloaded media file | scrive | features/downloads/hooks/useDownloadHandler.ts:144 | FileSystem.createDownloadResumable( |
| 11 | Download manager | Jellyfin Server | playback stopped report, after a transcoded download | chiama | features/downloads/hooks/useDownloadHandler.ts:162 | reportPlaybackStopped |
| 12 | Download manager | Download | status downloading, then complete or failed | scrive | features/downloads/hooks/useDownloadHandler.ts:183 | downloadStore.update(download) |
| 13 | Download | Tab bar | count of new downloads | legge | navigation/TabNavigator.tsx:97 | downloadStore.getNewDownloadCount() |
| 14 | Download | Downloads | downloads with their status | legge | screens/DownloadScreen.tsx:243 | downloadStore.downloads.values() |

### Download list viewing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Tab bar, Downloads, Download |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | opens the Downloads tab |

**Effects**

| node | what |
| --- | --- |
| Downloads | the downloads are listed, or the message that there are none |
| Tab bar | the finished downloads no longer count in the badge of the tab |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Tab bar | tap on the Downloads tab | attiva | navigation/TabNavigator.tsx:91 | name={Screens.DownloadsTab} |
| 2 | Tab bar | Downloads | Downloads screen of the tab | attiva | navigation/TabNavigator.tsx:92 | component={DownloadScreen} |
| 3 | Download | Downloads | downloads with their status | legge | screens/DownloadScreen.tsx:243 | downloadStore.downloads.values() |
| 4 | Downloads | Download | each finished download marked as seen | scrive | screens/DownloadScreen.tsx:207 | downloadStore.update(download) |
| 5 | Download | Tab bar | count of new downloads | legge | navigation/TabNavigator.tsx:97 | downloadStore.getNewDownloadCount() |

### Unfinished download restart

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo, tecnico |
| nodes | App root, Local storage, Download, Download manager, Jellyfin Server, Downloads folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | App root | at launch, once the stores are hydrated and migrated |

**Effects**

| node | what |
| --- | --- |
| Downloads folder | the downloads that were pending or interrupted are fetched again from the start |
| Download | the record ends as complete or failed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Local storage | Download | saved downloads; one that was downloading becomes pending | legge | stores/DownloadStore.ts:90 | obj.status !== DownloadStatus.Downloading |
| 2 | App root | Download manager | permission to start, when the stores are migrated | attiva | App.js:45 | useDownloadHandler(isMigrated) |
| 3 | Download | Download manager | pending downloads | legge | features/downloads/hooks/useDownloadHandler.ts:191 | download.status === DownloadStatus.Pending |
| 4 | Download manager | Jellyfin Server | GET of the file | chiama | features/downloads/hooks/useDownloadHandler.ts:155 | resumable.downloadAsync() |
| 5 | Download manager | Downloads folder | downloaded media file | scrive | features/downloads/hooks/useDownloadHandler.ts:144 | FileSystem.createDownloadResumable( |
| 6 | Download manager | Download | status downloading, then complete or failed | scrive | features/downloads/hooks/useDownloadHandler.ts:183 | downloadStore.update(download) |

### Downloaded file playback

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Downloads, Downloads folder, Download, Playback state, Native video player |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | taps a completed download, or chooses Play in its menu |

**Effects**

| node | what |
| --- | --- |
| Native video player | the file plays fullscreen with the native controls |
| Download | the download is no longer new |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Downloads | tap on a completed download | attiva | features/downloads/components/DownloadListItem.tsx:55 | onPress={item.isComplete ? onItemPress : undefined} |
| 2 | Downloads folder | Downloads | whether the file is still there | legge | screens/DownloadScreen.tsx:115 | FileSystem.getInfoAsync(item.uri) |
| 3 | Downloads | Download | download marked as seen | scrive | screens/DownloadScreen.tsx:139 | downloadStore.update(item) |
| 4 | Downloads | Playback state | local file URI as a video to play | scrive | screens/DownloadScreen.tsx:140 | mediaStore.set({ |
| 5 | Playback state | Native video player | media type and URI | legge | components/VideoPlayer.js:36 | mediaStore.type === MediaType.Video |
| 6 | Downloads folder | Native video player | media file | legge | components/VideoPlayer.js:39 | uri: mediaStore.uri |

### Download deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Downloads, Downloads folder, Download |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | chooses Delete in a download's menu, or Edit, a selection and Delete, then confirms |

**Effects**

| node | what |
| --- | --- |
| Downloads folder | the file and its emptied parent folders are deleted |
| Download | the record is removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Downloads | Delete on the selected downloads, then the confirmation of the alert | attiva | screens/DownloadScreen.tsx:185 | onDeleteItems(selectedItems) |
| 2 | Downloads | Downloads folder | deletion of the file, then of each parent folder left empty | scrive | screens/DownloadScreen.tsx:52 | FileSystem.deleteAsync(download.uri |
| 3 | Downloads | Download | record to remove | scrive | screens/DownloadScreen.tsx:81 | downloadStore.delete(download) |

### Download sharing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Downloads, Downloads folder, iPhone or iPad |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | chooses Share or Open in Files in the menu of a completed download, or taps one that cannot play in the app |

**Effects**

| node | what |
| --- | --- |
| iPhone or iPad | the share sheet, or the Files app, opens on the file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Downloads | Share or Open in Files in the menu | attiva | features/downloads/utils/downloadItemActions.ts:43 | id: DownloadAction.Share |
| 2 | Downloads folder | Downloads | whether the file is still there | legge | screens/DownloadScreen.tsx:115 | FileSystem.getInfoAsync(item.uri) |
| 3 | Downloads | iPhone or iPad | file URI for the system share sheet | usa | screens/DownloadScreen.tsx:148 | Sharing.shareAsync(item.uri) |
| 4 | Downloads | iPhone or iPad | shareddocuments:// URI opened in the Files app | usa | screens/DownloadScreen.tsx:157 | Linking.openURL(uri) |

### Native video playback

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Jellyfin Server, NativeShell scripts, Home, App settings, Playback state, Native video player |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Jellyfin Server | the web interface starts a video through the NativeVideoPlayer plugin, which accepts it when the native video player setting is on |

**Effects**

| node | what |
| --- | --- |
| Native video player | the stream plays in the native fullscreen player |
| Jellyfin Server | the web interface receives the player's events: playing, pause, time update |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | App settings | Home | native video player and fMP4 switches, injected as ExpoAppSettings and ExpoVideoProfile | legge | components/NativeShellWebView.tsx:51 | isNativeVideoPlayerEnabled: ${settingStore.isNativeVideoPlayerEnabled} |
| 2 | Home | NativeShell scripts | ExpoAppSettings and ExpoVideoProfile, injected into the page | trasferisce | components/NativeShellWebView.tsx:50 | window.ExpoAppSettings = { |
| 3 | Jellyfin Server | NativeShell scripts | stream info of the video to play, from the web interface | chiama | assets/js/plugins/NativeVideoPlayer.staticjs:134 | play(streamInfo) |
| 4 | NativeShell scripts | Home | message ExpoVideoPlayer.play with URL, backdrop and start position | trasferisce | assets/js/plugins/NativeVideoPlayer.staticjs:135 | postExpoEvent(this.name + '.play', streamInfo) |
| 5 | Home | Playback state | media type, stream URI, backdrop URI and start position | scrive | components/NativeShellWebView.tsx:166 | mediaStore.set({ |
| 6 | Playback state | Native video player | media type and URI | legge | components/VideoPlayer.js:36 | mediaStore.type === MediaType.Video |
| 7 | Jellyfin Server | Native video player | video stream and backdrop image | trasferisce | components/VideoPlayer.js:39 | uri: mediaStore.uri |
| 8 | Native video player | Playback state | playing flag and position | scrive | components/VideoPlayer.js:101 | mediaStore.set({ |
| 9 | Playback state | Home | playback status | legge | screens/HomeScreen.js:68 | uri: mediaStore.uri |
| 10 | Home | NativeShell scripts | status report injected into the page | chiama | screens/HomeScreen.js:78 | window.ExpoVideoPlayer._reportStatus |
| 11 | NativeShell scripts | Jellyfin Server | player events triggered in the web interface | trasferisce | assets/js/plugins/NativeVideoPlayer.staticjs:82 | this.events.trigger(this, event) |

### Native audio playback

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Jellyfin Server, NativeShell scripts, Home, App settings, Playback state, Native audio player, iPhone or iPad |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Jellyfin Server | the web interface starts an audio item through the NativeAudioPlayer plugin, which accepts it when the experimental setting is on |

**Effects**

| node | what |
| --- | --- |
| iPhone or iPad | the audio plays, also in the background and in silent mode |
| Jellyfin Server | the web interface receives the player's events |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | App settings | Home | experimental native audio player switch, injected as ExpoAppSettings | legge | components/NativeShellWebView.tsx:52 | isExperimentalNativeAudioPlayerEnabled: ${settingStore.isExperimentalNativeAudioPlayerEnabled} |
| 2 | Home | NativeShell scripts | ExpoAppSettings and ExpoVideoProfile, injected into the page | trasferisce | components/NativeShellWebView.tsx:50 | window.ExpoAppSettings = { |
| 3 | Jellyfin Server | NativeShell scripts | stream info of the audio to play, from the web interface | chiama | assets/js/plugins/NativeAudioPlayer.staticjs:158 | play(streamInfo) |
| 4 | NativeShell scripts | Home | message ExpoAudioPlayer.play with URL and start position | trasferisce | assets/js/plugins/NativeAudioPlayer.staticjs:160 | postExpoEvent(this.name + '.play', streamInfo) |
| 5 | Home | Playback state | media type, stream URI and start position | scrive | components/NativeShellWebView.tsx:166 | mediaStore.set({ |
| 6 | Playback state | Native audio player | media type and URI | legge | components/AudioPlayer.js:75 | mediaStore.type === MediaType.Audio |
| 7 | Jellyfin Server | Native audio player | audio stream | trasferisce | components/AudioPlayer.js:47 | Audio.Sound.createAsync({ |
| 8 | Native audio player | iPhone or iPad | audio mode: stays active in the background, plays in silent mode | usa | components/AudioPlayer.js:23 | Audio.setAudioModeAsync({ |
| 9 | Native audio player | Playback state | finished and playing flags, position | scrive | components/AudioPlayer.js:65 | mediaStore.set({ |
| 10 | Playback state | Home | playback status | legge | screens/HomeScreen.js:68 | uri: mediaStore.uri |
| 11 | Home | NativeShell scripts | status report injected into the page | chiama | screens/HomeScreen.js:76 | window.ExpoAudioPlayer._reportStatus |
| 12 | NativeShell scripts | Jellyfin Server | player events triggered in the web interface | trasferisce | assets/js/plugins/NativeAudioPlayer.staticjs:101 | this.events.trigger(this, event) |

### Native playback control from the web interface

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Jellyfin Server, NativeShell scripts, Home, Playback state, Native video player, Native audio player |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Jellyfin Server | the web interface calls playPause or stop of a player plugin |

**Effects**

| node | what |
| --- | --- |
| Native video player | the video pauses, resumes, or its fullscreen player closes |
| Native audio player | the audio pauses, resumes or stops |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Jellyfin Server | NativeShell scripts | play-pause or stop call of the web interface | chiama | assets/js/plugins/NativeVideoPlayer.staticjs:148 | playPause() |
| 2 | NativeShell scripts | Home | message playPause or stop of the audio or of the video player | trasferisce | assets/js/plugins/NativeVideoPlayer.staticjs:149 | postExpoEvent(this.name + '.playPause') |
| 3 | Home | Playback state | play-pause request | scrive | components/NativeShellWebView.tsx:176 | mediaStore.set({ shouldPlayPause: true }) |
| 4 | Home | Playback state | stop request | scrive | components/NativeShellWebView.tsx:180 | mediaStore.set({ shouldStop: true }) |
| 5 | Playback state | Native video player | play-pause or stop request of a video | legge | components/VideoPlayer.js:49 | mediaStore.shouldPlayPause |
| 6 | Playback state | Native audio player | play-pause or stop request of an audio | legge | components/AudioPlayer.js:85 | mediaStore.shouldPlayPause |

### Native video player closing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Native video player, Playback state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | closes the fullscreen player with the native controls; the player closes itself when the video ends |

**Effects**

| node | what |
| --- | --- |
| Playback state | back to its initial values |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Native video player | native controls of the fullscreen player | attiva | components/VideoPlayer.js:93 | useNativeControls |
| 2 | Native video player | Playback state | reset when the player is dismissed | scrive | components/VideoPlayer.js:121 | mediaStore.reset() |

### Fullscreen switch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico, hardware |
| nodes | Jellyfin Server, NativeShell scripts, Home, Native video player, App settings, App root, Tab bar, iPhone or iPad |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Jellyfin Server | the player of the web interface enters or leaves fullscreen |
| evento del sistema operativo | Native video player | the native player is presented or dismissed |

**Effects**

| node | what |
| --- | --- |
| iPhone or iPad | with the rotation lock on, the screen turns to landscape in fullscreen and back to portrait after |
| Tab bar | the tab bar is hidden in fullscreen |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Jellyfin Server | NativeShell scripts | fullscreen request of the web player | chiama | assets/js/NativeShell.staticjs:98 | enableFullscreen: function() |
| 2 | NativeShell scripts | Home | message enableFullscreen or disableFullscreen | trasferisce | assets/js/NativeShell.staticjs:99 | postExpoEvent('enableFullscreen') |
| 3 | Home | App root | fullscreen flag of the root store | attiva | components/NativeShellWebView.tsx:101 | rootStore.set({ isFullscreen: true }) |
| 4 | Native video player | App root | fullscreen flag of the root store | attiva | components/VideoPlayer.js:110 | rootStore.set({ isFullscreen: true }) |
| 5 | Home | Tab bar | fullscreen flag of the root store, which hides the tab bar | attiva | components/NativeShellWebView.tsx:101 | rootStore.set({ isFullscreen: true }) |
| 6 | Native video player | Tab bar | fullscreen flag of the root store, which hides the tab bar | attiva | components/VideoPlayer.js:110 | rootStore.set({ isFullscreen: true }) |
| 7 | App settings | App root | rotation lock switch | legge | App.js:105 | settingStore.isRotationLockEnabled |
| 8 | App root | iPhone or iPad | orientation lock: landscape in fullscreen, portrait otherwise | usa | App.js:109 | ScreenOrientation.OrientationLock.LANDSCAPE_RIGHT |

### Screen keep-awake during playback

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico, hardware |
| nodes | Jellyfin Server, NativeShell scripts, Home, App settings, iPhone or iPad |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Jellyfin Server | the web interface updates or hides its media session |

**Effects**

| node | what |
| --- | --- |
| iPhone or iPad | the screen stays awake while media plays, and is released when the session hides |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Jellyfin Server | NativeShell scripts | media session update of the web player | chiama | assets/js/NativeShell.staticjs:120 | updateMediaSession: function(mediaInfo) |
| 2 | NativeShell scripts | Home | message updateMediaSession or hideMediaSession | trasferisce | assets/js/NativeShell.staticjs:121 | postExpoEvent('updateMediaSession' |
| 3 | App settings | Home | keep awake switch | legge | components/NativeShellWebView.tsx:154 | settingStore.isScreenLockEnabled |
| 4 | Home | iPhone or iPad | keep-awake activation, and its release | usa | components/NativeShellWebView.tsx:155 | activateKeepAwake() |

### External link opening

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Settings, What is Jellyfin?, Jellyfin Server, NativeShell scripts, Home, iPhone or iPad |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | taps a link of Settings, the version, or Learn more in the help sheet |
| messaggio | Jellyfin Server | the web interface asks to open an external URL |

**Effects**

| node | what |
| --- | --- |
| iPhone or iPad | the address opens in the in-app browser of the system |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Settings | tap on a link of the section Links, or on the version | attiva | components/BrowserListItem.js:17 | onPress={() => { |
| 2 | Settings | iPhone or iPad | address of a site of the project | usa | components/BrowserListItem.js:18 | openBrowser(item.url) |
| 3 | Settings | iPhone or iPad | address of the release notes of the running build | usa | components/AppInfoFooter.tsx:45 | openBrowser(getReleaseUrl( |
| 4 | User | What is Jellyfin? | tap on the Learn more button | attiva | screens/ServerHelpScreen.js:44 | serverHelp.learnMore |
| 5 | What is Jellyfin? | iPhone or iPad | address of the quick start guide | usa | screens/ServerHelpScreen.js:47 | openBrowser(QuickStartUrl) |
| 6 | Jellyfin Server | NativeShell scripts | external URL, from the web interface | chiama | assets/js/NativeShell.staticjs:113 | openUrl: function(url, target) |
| 7 | NativeShell scripts | Home | message openUrl | trasferisce | assets/js/NativeShell.staticjs:114 | postExpoEvent('openUrl' |
| 8 | Home | iPhone or iPad | address for the in-app browser | usa | components/NativeShellWebView.tsx:150 | openBrowser(data.url) |

### Setting change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Settings, Developers, Developers, Developers!, App settings, Home, App root, Tab bar, iPhone or iPad |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | flips a switch of Settings, or of the developer settings reached by a long press on the version |

**Effects**

| node | what |
| --- | --- |
| App settings | the value is saved |
| Home | the web view reloads after a change of the players or of the transcoded downloads |
| App root | the theme is applied |
| iPhone or iPad | the screen orientation is locked or released |
| Tab bar | the tab labels are shown or hidden |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Settings | new position of a switch | attiva | screens/SettingsScreen.js:114 | onValueChange: (value) => settingStore.set({ isScreenLockEnabled: value }) |
| 2 | Settings | App settings | new value of the setting | scrive | screens/SettingsScreen.js:140 | settingStore.set({ isNativeVideoPlayerEnabled: value }) |
| 3 | Settings | Home | reload request after a setting the web interface must read again | attiva | screens/SettingsScreen.js:141 | rootStore.set({ isReloadRequired: true }) |
| 4 | Settings | Developers, Developers, Developers! | navigation on a long press of the version | attiva | components/AppInfoFooter.tsx:46 | navigation.navigate(Screens.DevSettingsScreen) |
| 5 | Developers, Developers, Developers! | App settings | experimental native audio player switch | scrive | screens/DevSettingsScreen.js:41 | settingStore.set({ isExperimentalNativeAudioPlayerEnabled: value }) |
| 6 | Developers, Developers, Developers! | Home | reload request | attiva | screens/DevSettingsScreen.js:42 | rootStore.set({ isReloadRequired: true }) |
| 7 | App settings | App root | theme chosen, or the system's | legge | App.js:130 | settingStore.getTheme().Elements |
| 8 | App settings | Tab bar | tab labels switch | legge | navigation/TabNavigator.tsx:78 | settingStore.isTabLabelsEnabled |
| 9 | App settings | Home | player switches injected into the page at the next load | legge | components/NativeShellWebView.tsx:51 | settingStore.isNativeVideoPlayerEnabled |
| 10 | User | Developers, Developers, Developers! | new position of the switch | attiva | screens/DevSettingsScreen.js:40 | onValueChange: (value) => { |
| 11 | App settings | App root | rotation lock switch | legge | App.js:97 | settingStore.isRotationLockEnabled |
| 12 | App root | iPhone or iPad | portrait orientation lock, or its release | usa | App.js:98 | ScreenOrientation.lockAsync |

### System theme following

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | iPhone or iPad, App root, App settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | iPhone or iPad | the system appearance changes between light and dark, or is read at launch |

**Effects**

| node | what |
| --- | --- |
| App settings | the system's theme is saved |
| App root | the theme of the system is applied when its switch is on |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | iPhone or iPad | App root | color scheme of the system | legge | App.js:41 | useColorScheme() |
| 2 | App root | App settings | theme of the system | scrive | App.js:54 | systemThemeId: colorScheme |
| 3 | App settings | App root | theme of the system when its switch is on, else the chosen one | legge | components/ThemeSwitcher.js:20 | settingStore.getTheme() |

### Device identification

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Device id, Home, NativeShell scripts, Jellyfin Server, Download manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Device id | a random id is generated at the first launch and kept from then on |

**Effects**

| node | what |
| --- | --- |
| Jellyfin Server | the web interface and the app's own calls present the same app name, version, device name and device id |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Device id | Home | device id | legge | components/NativeShellWebView.tsx:46 | deviceId: '${rootStore.deviceId}' |
| 2 | Home | NativeShell scripts | ExpoAppInfo: app name, app version, device id, device name | trasferisce | components/NativeShellWebView.tsx:43 | window.ExpoAppInfo = { |
| 3 | NativeShell scripts | Jellyfin Server | device id and app info given to the web interface through AppHost | trasferisce | assets/js/NativeShell.staticjs:54 | return window.ExpoAppInfo.deviceId |
| 4 | Device id | Download manager | device id in the SDK client | legge | stores/RootStore.ts:71 | id: _get().deviceId |
| 5 | Download manager | Jellyfin Server | device id in the stream request of a download | trasferisce | features/downloads/hooks/useDownloadHandler.ts:69 | deviceId: api.deviceInfo.id |

### Access token reuse for downloads

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico, dati |
| nodes | Jellyfin Server, NativeShell scripts, Home, Download, Download manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Jellyfin Server | the web interface, where the user signed in, hands over a download URL that carries the session's API key |

**Effects**

| node | what |
| --- | --- |
| Download | the API key is kept in the download record, in the device's storage |
| Jellyfin Server | the app's own requests for the download are made with that key |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Jellyfin Server | NativeShell scripts | download URL with the API key in its query, from the web interface | chiama | assets/js/NativeShell.staticjs:94 | downloadFile: function(item) |
| 2 | NativeShell scripts | Home | message downloadFile with the URL | trasferisce | assets/js/NativeShell.staticjs:95 | postExpoEvent('downloadFile' |
| 3 | Home | Download | API key read from the query of the URL | scrive | components/NativeShellWebView.tsx:115 | url.searchParams.get(AUTHORIZATION_PARAMETER) |
| 4 | Download | Download manager | stored API key and server URL | legge | features/downloads/hooks/useDownloadHandler.ts:122 | download.apiKey |
| 5 | Download manager | Jellyfin Server | API key in the SDK client and in the stream URL | trasferisce | features/downloads/hooks/useDownloadHandler.ts:70 | ApiKey: download.apiKey |

### Application reset

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Settings, Playback state, Download, Server, App settings, Device id, Local storage, Add Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | presses Reset Application in Settings and confirms |

**Effects**

| node | what |
| --- | --- |
| Local storage | cleared; what the stores save after it starts from their initial values |
| Download | the list is empty; the files already downloaded stay on the device |
| Device id | a new random id replaces the old one |
| Add Server | the app is back to its first screen |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Settings | Reset Application button, then the confirmation of the alert | attiva | screens/SettingsScreen.js:250 | onPress: onResetApplication |
| 2 | Settings | Playback state | reset to the initial state | scrive | screens/SettingsScreen.js:83 | mediaStore.reset() |
| 3 | Settings | Download | emptied list of downloads | scrive | screens/SettingsScreen.js:84 | downloadStore.reset() |
| 4 | Settings | Server | emptied list of servers | scrive | screens/SettingsScreen.js:85 | serverStore.reset() |
| 5 | Settings | App settings | default settings | scrive | screens/SettingsScreen.js:86 | settingStore.reset() |
| 6 | Settings | Device id | new random device id | scrive | screens/SettingsScreen.js:87 | rootStore.reset() |
| 7 | Settings | Local storage | removal of every key | scrive | screens/SettingsScreen.js:89 | AsyncStorage.clear() |
| 8 | Settings | Add Server | navigation to the first screen | attiva | screens/SettingsScreen.js:92 | navigation.replace(Screens.AddServerScreen) |

### Legacy store migration

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico, dati |
| nodes | App root, Local storage, Device id, Download, Server, App settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | App root | at launch, once the stores are hydrated, when the migration version is below 2 and the old MobX state is there |

**Effects**

| node | what |
| --- | --- |
| Server | the servers of the old store are in the new one |
| Download | the downloads of the old store are in the new one |
| App settings | the settings of the old store are in the new one |
| Device id | the device id of the old store is kept |
| Local storage | the migration version is recorded; the old key stays |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Local storage | App root | old MobX state under the key __mobx_sync__, and the migration version | legge | hooks/useMobxMigration.ts:82 | AsyncStorage.getItem('__mobx_sync__') |
| 2 | App root | Device id | device id of the old store | scrive | hooks/useMobxMigration.ts:57 | rootStore.set({ deviceId: mobxStore.deviceId }) |
| 3 | App root | Download | downloads of the old store, as playable videos | scrive | hooks/useMobxMigration.ts:52 | downloadStore.set({ downloads }) |
| 4 | App root | Server | servers of the old store | scrive | hooks/useMobxMigration.ts:69 | serverStore.set({ servers }) |
| 5 | App root | App settings | each setting of the old store | scrive | hooks/useMobxMigration.ts:75 | settingStore.set({ [key]: mobxStore.settingStore[key] }) |
| 6 | App root | Local storage | migration version under the key __zustand_migrated__ | scrive | hooks/useMobxMigration.ts:99 | AsyncStorage.setItem(ZUSTAND_MIGRATED |

### Download record and file

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Download, Downloads folder, Downloads |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Downloads | any action on a download checks first that its file is still on disk |

**Effects**

| node | what |
| --- | --- |
| Download | the status becomes missing when the file is gone, and complete when it is back |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Download | Downloads folder | the same download: its record with status and path, and its file on disk | stessa informazione | models/DownloadModel.ts:155 | encodeURI(this.localPath + this.localFilename) |
| 2 | Downloads folder | Downloads | whether the file is still there | legge | screens/DownloadScreen.tsx:115 | FileSystem.getInfoAsync(item.uri) |
| 3 | Downloads | Download | status missing, or complete again | scrive | screens/DownloadScreen.tsx:118 | item.status = DownloadStatus.Missing |

### App launch

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | iOS project, App root, Local storage, NativeShell scripts, Server, Tab bar, Home, Add Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | iOS project | the app is opened on the device |

**Effects**

| node | what |
| --- | --- |
| Home | shown when a server is saved |
| Add Server | shown when no server is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | iOS project | App root | root component main of the JavaScript bundle | attiva | ios/Jellyfin/AppDelegate.mm:49 | moduleName:@"main" |
| 2 | Local storage | App root | persisted stores, once hydrated | legge | hooks/useHydrated.ts:25 | useRootStore.persist.onFinishHydration |
| 3 | NativeShell scripts | App root | text of the scripts to inject, read from the bundled assets | legge | App.js:76 | StaticScriptLoader.load() |
| 4 | App root | Tab bar | navigation tree, once the resources are loaded and the stores migrated | attiva | App.js:138 | <RootNavigator /> |
| 5 | Server | Tab bar | whether a server is saved | legge | navigation/AppNavigator.tsx:37 | hasSavedServer ? Screens.MainScreen : Screens.AddServerScreen |
| 6 | Tab bar | Home | initial route Main, with the tabs | attiva | navigation/AppNavigator.tsx:45 | component={TabNavigator} |
| 7 | Tab bar | Add Server | initial route when no server is saved | attiva | navigation/AppNavigator.tsx:60 | component={AddServerScreen} |

### Beta publication to TestFlight

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Beta publication, Mobile app, iOS project, App Store Connect |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | starts the workflow Publish Beta by hand, choosing whether to upload, the changelog and whether to notify the testers |

**Effects**

| node | what |
| --- | --- |
| App Store Connect | the signed build is in TestFlight, when the upload was chosen |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | manual run with upload, changelog and notify_testers | attiva | .github/workflows/publish-beta.yml:4 | workflow_dispatch |
| 2 | Github Actions | Beta publication | job on a macOS runner with the signing certificate, the provisioning profile and the API key | attiva | .github/workflows/publish-beta.yml:89 | bundle exec fastlane beta |
| 3 | Beta publication | iOS project | pod install, manual code signing and Release build of the scheme Jellyfin | usa | fastlane/Fastfile:51 | build_app( |
| 4 | Mobile app | iOS project | JavaScript bundle and assets embedded by the Xcode build phase | trasferisce | ios/Jellyfin.xcodeproj/project.pbxproj:224 | react-native-xcode.sh |
| 5 | Beta publication | App Store Connect | signed build for TestFlight | trasferisce | fastlane/Fastfile:58 | upload_to_testflight() |

### Code quality checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Contributor, Github Actions, Code quality workflow, Mobile app, SonarCloud scan, SonarCloud |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Contributor | pushes to master or opens or updates a pull request to master |

**Effects**

| node | what |
| --- | --- |
| Code quality workflow | the commit has the results of lint, Metro build, TypeScript and tests, and a coverage artifact |
| SonarCloud | the pull request is analysed with its coverage |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Github Actions | push or pull request to master | attiva | .github/workflows/code-quality.yml:10 | pull_request |
| 2 | Github Actions | Code quality workflow | four jobs: Lint, Metro Build, TypeScript Build, Test | attiva | .github/workflows/code-quality.yml:14 | eslint: |
| 3 | Mobile app | Code quality workflow | sources and tests, read by eslint, expo export, tsc and jest | legge | .github/workflows/code-quality.yml:96 | npx jest --coverage |
| 4 | Code quality workflow | SonarCloud scan | completion of the workflow on a pull request, and the coverage artifact | attiva | .github/workflows/sonarcloud.yml:5 | workflows: [ "Code quality" ] |
| 5 | SonarCloud scan | SonarCloud | sources and coverage of the pull request | trasferisce | .github/workflows/sonarcloud.yml:34 | sonarqube-scan-action |

### Version bump

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Version bump, Mobile app, iOS project |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | starts the workflow Bump Version by hand with the new build version |
| comando | Maintainer | scripts/bump_version <new_version>, which does the same on a local branch |

**Effects**

| node | what |
| --- | --- |
| Mobile app | app.json, package.json and package-lock.json carry the new version |
| iOS project | Info.plist carries the new version and build number |
| Version bump | a branch bump-<version> is pushed, with a pull request from the workflow |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | manual run with build_version | attiva | .github/workflows/bump-version.yml:4 | workflow_dispatch |
| 2 | Github Actions | Version bump | job on a macOS runner that runs the commands and opens the pull request | attiva | .github/workflows/bump-version.yml:43 | create-pr-action |
| 3 | Maintainer | Version bump | new build version, on the command line | attiva | scripts/bump_version:21 | build_version="$1" |
| 4 | Version bump | Mobile app | version and build number in app.json, version in package.json | scrive | .github/workflows/bump-version.yml:47 | .expo.ios.buildNumber \|= $bv |
| 5 | Version bump | iOS project | Info.plist regenerated by expo prebuild | scrive | .github/workflows/bump-version.yml:48 | npm run build -- --no-install |

### Security scan of the code

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Github Actions, CodeQL scan, Mobile app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | every Saturday at 07:30 UTC; also on pushes and pull requests to master |

**Effects**

| node | what |
| --- | --- |
| CodeQL scan | the analysis with the security-extended queries is reported to the repository |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CodeQL scan | weekly schedule | attiva | .github/workflows/codeql-analysis.yml:9 | cron: '30 7 * * 6' |
| 2 | Mobile app | CodeQL scan | JavaScript sources | legge | .github/workflows/codeql-analysis.yml:19 | language: [ 'javascript' ] |

### Stale issue closing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Github Actions, Stale issue check |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | every day at 01:30 UTC |

**Effects**

| node | what |
| --- | --- |
| Stale issue check | question issues without comments for 120 days are labelled stale and closed 21 days later |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Stale issue check | daily schedule | attiva | .github/workflows/repo-stale.yaml:5 | cron: '30 1 * * *' |

### Merge conflict labelling

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Contributor, Github Actions, Merge conflict labeller |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Contributor | pushes to master, or updates a pull request |

**Effects**

| node | what |
| --- | --- |
| Merge conflict labeller | the pull requests with conflicts have the label merge conflict and a comment |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Github Actions | push to master, or new commits on a pull request | attiva | .github/workflows/automation.yml:8 | types: [synchronize] |
| 2 | Github Actions | Merge conflict labeller | job with the label and the comment to leave | attiva | .github/workflows/automation.yml:21 | actions-label-merge-conflict |

### Translation update

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Weblate, Localization, Maintainer, Language list generator |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Weblate | translations made on Weblate reach langs/ |
| comando | Maintainer | runs scripts/generate_langs.js |

**Effects**

| node | what |
| --- | --- |
| Localization | langs/ holds the new strings and languages.ts lists the languages with enough translations |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Weblate | Localization | translated strings of every language but English | scrive | CONTRIBUTING.md:30 | Jellyfin Weblate instance |
| 2 | Maintainer | Language list generator | run of the script | attiva | scripts/generate_langs.js:1 | #!/usr/bin/env node |
| 3 | Localization | Language list generator | files of langs/ and how many keys each has | legge | scripts/generate_langs.js:33 | fs.readdirSync(langsDir) |
| 4 | Language list generator | Localization | languages.ts, the list of the languages | scrive | scripts/generate_langs.js:43 | fs.writeFileSync( |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |
| ruby-gemfile | . | Gemfile |
| cocoapods-podfile | ios | ios/Podfile |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| jellyfin-ios | module | app | ios | yes | . | npm | package.json | package-lock.json | javascript, typescript, shell | `[{"tool": "node", "version": ">=20.0.0", "declared_in": "package.json"}, {"tool": "node", "version": "20", "declared_in": ".nvmrc"}, {"tool": "npm", "version": null, "declared_in": ".npmrc"}]` | react-native, expojs, react, react-navigation, react-native-elements, zustand, i18next, react-i18next, axios, @jellyfin/sdk, react-native-webview, async-storage, react-native-gesture-handler, react-native-reanimated, react-native-safe-area-context, react-native-screens, react-native-menu, react-native-web, metro, jest, testinglibrary, jsdom, typescript, eslint, babel | `{"command": "expo start --dev-client", "declared_in": "package.json", "port": null}` | `{"command": "npx jest --coverage", "declared_in": ".github/workflows/code-quality.yml"}` | Expo React Native app for iOS that connects to a Jellyfin server and shows its web interface with native playback and settings. |
| Jellyfin | module | app | ios | yes | ios | cocoapods | ios/Podfile | ios/Podfile.lock | objective-c++, objective-c, swift | `[{"tool": "cocoapods", "version": "1.15.2", "declared_in": "ios/Podfile.lock"}, {"tool": "swift", "version": "5.0", "declared_in": "ios/Jellyfin.xcodeproj/project.pbxproj:329"}, {"tool": "ios", "version": "12.4", "declared_in": "ios/Podfile:8"}, {"tool": "xcode", "version": "26.6", "declared_in": "fastlane/Fastfile:33"}]` | react-native, expojs, cocoapods, xcode, uikit, javascriptcore | `{"command": "expo run:ios", "declared_in": "package.json", "port": null}` |  | Native iOS Xcode project with its CocoaPods that builds and hosts the React Native app. |
|  | support | tooling |  | no | . | bundler | Gemfile | Gemfile.lock | ruby | `[{"tool": "ruby", "version": "3.1", "declared_in": ".github/workflows/publish-beta.yml:32"}, {"tool": "bundler", "version": "2.5.23", "declared_in": "Gemfile.lock"}, {"tool": "fastlane", "version": "2.225.0", "declared_in": "Gemfile.lock"}, {"tool": "cocoapods", "version": "1.15.2", "declared_in": "Gemfile"}]` | fastlane, cocoapods, bundler |  |  | Bundler Gemfile of fastlane and CocoaPods, used by the beta release lane. |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| assets | Jellyfin | jellyfin-ios | ios/Jellyfin.xcodeproj/project.pbxproj:224, ios/Jellyfin/AppDelegate.mm:92 | ios/Jellyfin/AppDelegate.mm:94 | main.jsbundle made by the build phase Bundle React Native code and images; in Debug the bundle of index from the packager |
| dependency | Jellyfin | jellyfin-ios | ios/Podfile:1, ios/Podfile:2, ios/Podfile:3, ios/Podfile:14, ios/Podfile:21 | ios/Podfile:13 | pods resolved by node from the node_modules of package.json: expo, react-native and the autolinked native modules |
| codegen | jellyfin-ios | Jellyfin | package.json:9, app.json:28 | package.json:9 | expo prebuild writes ios/ from app.json |
| build-dependency | .@bundler | Jellyfin | fastlane/Fastfile:35, fastlane/Fastfile:52, fastlane/Fastfile:53 | fastlane/Fastfile:51 | the lane beta installs the pods and builds the scheme Jellyfin of the workspace |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
| Jellyfin Server | servizio o API | package.json:44, utils/ServerValidator.js:82 | jellyfin | utils/ServerValidator.js::fetchServerInfo, components/NativeShellWebView.tsx:212, features/downloads/hooks/useDownloadHandler.ts::getDownloadMetadata, features/downloads/hooks/useDownloadHandler.ts::downloadFile, stores/RootStore.ts:64, components/AudioPlayer.js:47, components/VideoPlayer.js:38, components/VideoPlayer.js:91 |
| App Store Connect | servizio o API | fastlane/Fastfile:40, fastlane/Appfile:1 | app-store | fastlane/Fastfile:40, fastlane/Fastfile:58 |
| Github Actions | servizio o API | .github/workflows | github.actions | .github/workflows/code-quality.yml, .github/workflows/publish-beta.yml, .github/workflows/bump-version.yml, .github/workflows/codeql-analysis.yml, .github/workflows/sonarcloud.yml, .github/workflows/automation.yml, .github/workflows/repo-stale.yaml |
| SonarCloud | servizio o API | sonar-project.properties:1 | sonarcloud | .github/workflows/sonarcloud.yml:34 |
| Weblate | servizio o API | CONTRIBUTING.md:30 |  | constants/Links.js:41 |

## 9. Entry points

### route

None.

### page

| module | template | rendered_by | route | title |
| --- | --- | --- | --- | --- |
| jellyfin-ios | screens/AddServerScreen.js | navigation/AppNavigator.tsx:59 | AddServer | Add Server |
| jellyfin-ios | screens/ServerHelpScreen.js | navigation/RootNavigator.tsx:38 | ServerHelpScreen | What is Jellyfin? |
| jellyfin-ios | navigation/TabNavigator.tsx | navigation/AppNavigator.tsx:44 | Main |  |
| jellyfin-ios | screens/HomeScreen.js | navigation/HomeNavigator.tsx:34 | Main/Home/HomeScreen | Home |
| jellyfin-ios | screens/ErrorScreen.js | navigation/HomeNavigator.tsx:38 | Main/Home/ErrorScreen |  |
| jellyfin-ios | screens/DownloadScreen.tsx | navigation/TabNavigator.tsx:91 | Main/Downloads | Downloads |
| jellyfin-ios | screens/SettingsScreen.js | navigation/SettingsNavigator.tsx:30 | Main/Settings/SettingsScreen | Settings |
| jellyfin-ios | screens/DevSettingsScreen.js | navigation/SettingsNavigator.tsx:37 | Main/Settings/DevSettingsScreen | Developers, Developers, Developers! |

### action

| label | in | at | does |
| --- | --- | --- | --- |
| Server Address (submit) | components/ServerInput.js | components/ServerInput.js:111 | validates the server, then serverStore.addServer |
| question mark of Server Address | screens/AddServerScreen.js | screens/AddServerScreen.js:64 | navigate ServerHelpScreen |
| Learn more about how to host your own server | screens/ServerHelpScreen.js | screens/ServerHelpScreen.js:46 | opens the quick start guide in the in-app browser |
| OK | screens/ServerHelpScreen.js | screens/ServerHelpScreen.js:53 | goes back |
| Home tab, when already active | screens/HomeScreen.js | screens/HomeScreen.js:40 | injects ExpoRouterShim.home() into the page |
| hardware back | screens/HomeScreen.js | screens/HomeScreen.js:57 | injects ExpoRouterShim.back() into the page (Android only) |
| pull to refresh of the web view | components/RefreshWebView.tsx | components/RefreshWebView.tsx:35 | asks the native players to stop and reloads the page (components/NativeShellWebView.tsx:81) |
| Try again? (load that failed) | screens/HomeScreen.js | screens/HomeScreen.js:191 | reloads the page |
| Try again? (HTTP error) | screens/ErrorScreen.js | screens/ErrorScreen.js:82 | replace HomeScreen |
| pull to refresh of the error | screens/ErrorScreen.js | screens/ErrorScreen.js:60 | replace HomeScreen |
| row of a download | features/downloads/components/DownloadListItem.tsx | features/downloads/components/DownloadListItem.tsx:55 | runs the first default action (play, or open in Files), or selects it in edit mode |
| checkbox of a download | features/downloads/components/DownloadListItem.tsx | features/downloads/components/DownloadListItem.tsx:60 | selects the download |
| Play, Open in Files, Share, Delete (menu of a download) | features/downloads/components/DownloadStatusIndicator.tsx | features/downloads/components/DownloadStatusIndicator.tsx:142 | screens/DownloadScreen.tsx onAction with the action's id |
| Edit | screens/DownloadScreen.tsx | screens/DownloadScreen.tsx:193 | enters the edit mode |
| Cancel | screens/DownloadScreen.tsx | screens/DownloadScreen.tsx:172 | leaves the edit mode |
| Delete (edit mode) | screens/DownloadScreen.tsx | screens/DownloadScreen.tsx:184 | asks for a confirmation |
| Delete {{downloadCount}} Downloads (alert) | screens/DownloadScreen.tsx | screens/DownloadScreen.tsx:99 | deletes the files and the records |
| row of a server | components/ServerListItem.js | components/ServerListItem.js:29 | makes it the active server and navigates Home |
| trash of a server | components/ServerListItem.js | components/ServerListItem.js:67 | asks for a confirmation |
| Delete (alert Delete Server) | screens/SettingsScreen.js | screens/SettingsScreen.js:57 | serverStore.removeServer |
| Add Server | screens/SettingsScreen.js | screens/SettingsScreen.js:197 | navigate AddServer |
| Keep Screen Awake | screens/SettingsScreen.js | screens/SettingsScreen.js:114 | settingStore.set isScreenLockEnabled |
| Rotation Lock | screens/SettingsScreen.js | screens/SettingsScreen.js:124 | settingStore.set isRotationLockEnabled |
| Use Native Video Player | screens/SettingsScreen.js | screens/SettingsScreen.js:139 | settingStore.set isNativeVideoPlayerEnabled and a reload of the page |
| Prefer fMP4 in HLS | screens/SettingsScreen.js | screens/SettingsScreen.js:151 | settingStore.set isFmp4Enabled and a reload of the page |
| Show Tab Labels | screens/SettingsScreen.js | screens/SettingsScreen.js:163 | settingStore.set isTabLabelsEnabled |
| Use System Theme | screens/SettingsScreen.js | screens/SettingsScreen.js:171 | settingStore.set isSystemThemeEnabled |
| Use Light Theme | screens/SettingsScreen.js | screens/SettingsScreen.js:181 | settingStore.set themeId |
| Transcoded Downloads | screens/SettingsScreen.js | screens/SettingsScreen.js:221 | settingStore.set isExperimentalDownloadsEnabled and a reload of the page |
| Jellyfin Website, Documentation, Source Code, Translate, Getting Help | components/BrowserListItem.js | components/BrowserListItem.js:17 | opens the link in the in-app browser |
| Reset Application | screens/SettingsScreen.js | screens/SettingsScreen.js:250 | asks for a confirmation |
| confirmation of the alert Reset Application | screens/SettingsScreen.js | screens/SettingsScreen.js:81 | resets the stores, clears AsyncStorage, replace AddServer |
| app version (tap) | components/AppInfoFooter.tsx | components/AppInfoFooter.tsx:45 | opens the release on GitHub in the in-app browser |
| app version (long press) | components/AppInfoFooter.tsx | components/AppInfoFooter.tsx:46 | navigate DevSettingsScreen |
| Native Audio Player | screens/DevSettingsScreen.js | screens/DevSettingsScreen.js:40 | settingStore.set isExperimentalNativeAudioPlayerEnabled and a reload of the page |

### navigation

| module | caller | route | handler |
| --- | --- | --- | --- |
| jellyfin-ios | screens/AddServerScreen.js:65 | ServerHelpScreen | navigation/RootNavigator.tsx:38 |
| jellyfin-ios | screens/SettingsScreen.js:46 | AddServer | navigation/AppNavigator.tsx:59 |
| jellyfin-ios | screens/SettingsScreen.js:69 | HomeScreen | navigation/HomeNavigator.tsx:34 |
| jellyfin-ios | screens/SettingsScreen.js:70 | Home | navigation/TabNavigator.tsx:83 |
| jellyfin-ios | screens/SettingsScreen.js:92 | AddServer | navigation/AppNavigator.tsx:59 |
| jellyfin-ios | screens/HomeScreen.js:105 | ErrorScreen | navigation/HomeNavigator.tsx:38 |
| jellyfin-ios | screens/ErrorScreen.js:62 | HomeScreen | navigation/HomeNavigator.tsx:34 |
| jellyfin-ios | screens/ErrorScreen.js:82 | HomeScreen | navigation/HomeNavigator.tsx:34 |
| jellyfin-ios | components/AppInfoFooter.tsx:46 | DevSettingsScreen | navigation/SettingsNavigator.tsx:37 |
| jellyfin-ios | hooks/useActiveServerHandler.ts:34 | Main | navigation/AppNavigator.tsx:44 |
| jellyfin-ios | hooks/useActiveServerHandler.ts:52 | Main | navigation/AppNavigator.tsx:44 |
| jellyfin-ios | hooks/useActiveServerHandler.ts:65 | AddServer | navigation/AppNavigator.tsx:59 |

### message

| module | message | at | caller |
| --- | --- | --- | --- |
| jellyfin-ios | AppHost.exit | components/NativeShellWebView.tsx:97 | assets/js/NativeShell.staticjs:63 |
| jellyfin-ios | enableFullscreen | components/NativeShellWebView.tsx:100 | assets/js/NativeShell.staticjs:99 |
| jellyfin-ios | disableFullscreen | components/NativeShellWebView.tsx:103 | assets/js/NativeShell.staticjs:103 |
| jellyfin-ios | downloadFile | components/NativeShellWebView.tsx:106 | assets/js/NativeShell.staticjs:95 |
| jellyfin-ios | openUrl | components/NativeShellWebView.tsx:148 | assets/js/NativeShell.staticjs:114 |
| jellyfin-ios | updateMediaSession | components/NativeShellWebView.tsx:152 | assets/js/NativeShell.staticjs:121 |
| jellyfin-ios | hideMediaSession | components/NativeShellWebView.tsx:158 | assets/js/NativeShell.staticjs:125 |
| jellyfin-ios | ExpoAudioPlayer.play | components/NativeShellWebView.tsx:164 | assets/js/plugins/NativeAudioPlayer.staticjs:160 |
| jellyfin-ios | ExpoVideoPlayer.play | components/NativeShellWebView.tsx:165 | assets/js/plugins/NativeVideoPlayer.staticjs:135 |
| jellyfin-ios | ExpoAudioPlayer.playPause | components/NativeShellWebView.tsx:174 | assets/js/plugins/NativeAudioPlayer.staticjs:174 |
| jellyfin-ios | ExpoVideoPlayer.playPause | components/NativeShellWebView.tsx:175 | assets/js/plugins/NativeVideoPlayer.staticjs:149 |
| jellyfin-ios | ExpoAudioPlayer.stop | components/NativeShellWebView.tsx:178 | assets/js/plugins/NativeAudioPlayer.staticjs:178 |
| jellyfin-ios | ExpoVideoPlayer.stop | components/NativeShellWebView.tsx:179 | assets/js/plugins/NativeVideoPlayer.staticjs:153 |
| jellyfin-ios | console.debug | components/NativeShellWebView.tsx:182 | assets/js/NativeShell.staticjs:28 |
| jellyfin-ios | console.error | components/NativeShellWebView.tsx:185 | assets/js/NativeShell.staticjs:29 |
| jellyfin-ios | console.info | components/NativeShellWebView.tsx:188 | assets/js/NativeShell.staticjs:30 |
| jellyfin-ios | console.log | components/NativeShellWebView.tsx:191 | assets/js/NativeShell.staticjs:31 |
| jellyfin-ios | console.warn | components/NativeShellWebView.tsx:194 | assets/js/NativeShell.staticjs:32 |
| jellyfin-ios | AppHost.init, appName, appVersion, deviceId, deviceName, getDefaultLayout, getDeviceProfile, supports (the default case: written to the console only) | components/NativeShellWebView.tsx:197 | assets/js/NativeShell.staticjs:38, assets/js/NativeShell.staticjs:43, assets/js/NativeShell.staticjs:48, assets/js/NativeShell.staticjs:53, assets/js/NativeShell.staticjs:58, assets/js/NativeShell.staticjs:67, assets/js/NativeShell.staticjs:78, assets/js/NativeShell.staticjs:86 |

### injected_call

| module | caller | calls | handler |
| --- | --- | --- | --- |
| jellyfin-ios | screens/HomeScreen.js:45 | window.ExpoRouterShim.home | assets/js/ExpoRouterShim.staticjs:25 |
| jellyfin-ios | screens/HomeScreen.js:53 | window.ExpoRouterShim.back | assets/js/ExpoRouterShim.staticjs:11 |
| jellyfin-ios | screens/HomeScreen.js:76 | window.ExpoAudioPlayer._reportStatus | assets/js/plugins/NativeAudioPlayer.staticjs:44 |
| jellyfin-ios | screens/HomeScreen.js:78 | window.ExpoVideoPlayer._reportStatus | assets/js/plugins/NativeVideoPlayer.staticjs:42 |

### main

| module | symbol | how |
| --- | --- | --- |
| jellyfin-ios | index.js::registerRootComponent | entry file of the bundle, registers App as the root component main |
| Jellyfin | ios/Jellyfin/main.m::main | native process entry: UIApplicationMain with AppDelegate |
| Jellyfin | ios/Jellyfin/AppDelegate.mm::didFinishLaunchingWithOptions | creates the React bridge and the root view of the module main |
| jellyfin-ios | fastlane/Fastfile::beta | fastlane lane of the platform ios |
| jellyfin-ios | scripts/generate_langs.js | maintenance script, started by hand |
| jellyfin-ios | scripts/bump_version | maintenance shell script, started by hand with the new version |

### scheduled

| module | what | at | runs_in |
| --- | --- | --- | --- |
|  | CodeQL analysis, Saturday at 07:30 UTC | .github/workflows/codeql-analysis.yml:9 | Github Actions |
|  | stale question issues, every day at 01:30 UTC | .github/workflows/repo-stale.yaml:5 | Github Actions |

### event

| module | what | at | runs_in |
| --- | --- | --- | --- |
| jellyfin-ios | hydration of the four persisted stores finished: migration of the MobX data and loading of the resources | App.js:86 | the app |
| jellyfin-ios | system color scheme changed | App.js:48 | the app |
| jellyfin-ios | the number of saved servers changed | hooks/useActiveServerHandler.ts:25 | the app |
| jellyfin-ios | the downloads changed: start of the pending ones, three at a time | features/downloads/hooks/useDownloadHandler.ts:210 | the app |
| jellyfin-ios | focus on the Downloads tab: finished downloads are no longer new | screens/DownloadScreen.tsx:201 | the app |
| jellyfin-ios | HTTP error of the web view | screens/HomeScreen.js:200 | the app |
| jellyfin-ios | the content process of the web view was ended | screens/HomeScreen.js:214 | the app |
| jellyfin-ios | playback status of the native video player | components/VideoPlayer.js:95 | the app |
| jellyfin-ios | fullscreen update of the native video player | components/VideoPlayer.js:106 | the app |
| jellyfin-ios | playback status of the native audio player | components/AudioPlayer.js:52 | the app |
| Jellyfin | URL opened with the scheme org.jellyfin.expo | ios/Jellyfin/AppDelegate.mm:99 | the app |
| Jellyfin | universal link | ios/Jellyfin/AppDelegate.mm:104 | the app |
| Jellyfin | remote notification delegates, forwarded to the superclass only | ios/Jellyfin/AppDelegate.mm:122 | the app |
|  | Code quality, on a push or a pull request to master | .github/workflows/code-quality.yml:7 | Github Actions |
|  | CodeQL, on a push or a pull request to master | .github/workflows/codeql-analysis.yml:3 | Github Actions |
|  | SonarCloud, after Code quality completes on a pull request | .github/workflows/sonarcloud.yml:4 | Github Actions |
|  | Automation, on a push to master or new commits on a pull request | .github/workflows/automation.yml:3 | Github Actions |
|  | Publish Beta, started by hand | .github/workflows/publish-beta.yml:4 | Github Actions |
|  | Bump Version, started by hand with the new version | .github/workflows/bump-version.yml:4 | Github Actions |
|  | Issue Stale Check, started by hand | .github/workflows/repo-stale.yaml:6 | Github Actions |

### test

| module | at | runner |
| --- | --- | --- |
| jellyfin-ios | components/__tests__/AppInfoFooter.test.js:35 | jest |
| jellyfin-ios | components/__tests__/AudioPlayer.test.js:12 | jest |
| jellyfin-ios | components/__tests__/BrowserListItem.test.js:19 | jest |
| jellyfin-ios | components/__tests__/ButtonListItem.test.js:11 | jest |
| jellyfin-ios | components/__tests__/ErrorView.test.js:12 | jest |
| jellyfin-ios | components/__tests__/NativeShellWebView.test.js:36 | jest |
| jellyfin-ios | components/__tests__/RefreshWebView.test.js:14 | jest |
| jellyfin-ios | components/__tests__/ServerInput.test.js:20 | jest |
| jellyfin-ios | components/__tests__/ServerListItem.test.js:14 | jest |
| jellyfin-ios | components/__tests__/SwitchListItem.test.js:11 | jest |
| jellyfin-ios | components/__tests__/ThemeSwitcher.test.js:15 | jest |
| jellyfin-ios | components/__tests__/VideoPlayer.test.js:12 | jest |
| jellyfin-ios | constants/__tests__/Links.test.js:10 | jest |
| jellyfin-ios | features/downloads/components/__tests__/DownloadListItem.test.js:17 | jest |
| jellyfin-ios | models/__tests__/DownloadModel.test.js:18 | jest |
| jellyfin-ios | models/__tests__/ServerModel.test.js:13 | jest |
| jellyfin-ios | screens/__tests__/AddServerScreen.test.js:14 | jest |
| jellyfin-ios | screens/__tests__/DevSettingsScreen.test.js:12 | jest |
| jellyfin-ios | screens/__tests__/DownloadScreen.test.js:64 | jest |
| jellyfin-ios | screens/__tests__/ErrorScreen.test.js:34 | jest |
| jellyfin-ios | screens/__tests__/HomeScreen.test.js:46 | jest |
| jellyfin-ios | screens/__tests__/LoadingScreen.test.js:12 | jest |
| jellyfin-ios | screens/__tests__/ServerHelpScreen.test.js:14 | jest |
| jellyfin-ios | screens/__tests__/SettingsScreen.test.js:32 | jest |
| jellyfin-ios | stores/__tests__/DownloadStore.test.js:40 | jest |
| jellyfin-ios | stores/__tests__/MediaStore.test.js:18 | jest |
| jellyfin-ios | stores/__tests__/RootStore.test.js:15 | jest |
| jellyfin-ios | stores/__tests__/ServerStore.test.js:36 | jest |
| jellyfin-ios | stores/__tests__/SettingStore.test.js:18 | jest |
| jellyfin-ios | utils/__tests__/Device.test.js:18 | jest |
| jellyfin-ios | utils/__tests__/Fetch.test.js:9 | jest |
| jellyfin-ios | utils/__tests__/File.test.js:13 | jest |
| jellyfin-ios | utils/__tests__/Icons.test.js:10 | jest |
| jellyfin-ios | utils/__tests__/ServerValidator.test.js:11 | jest |
| jellyfin-ios | utils/__tests__/StaticScriptLoader.test.js:14 | jest |
| jellyfin-ios | utils/__tests__/Time.test.js:8 | jest |
| jellyfin-ios | utils/__tests__/WebBrowser.test.js:13 | jest |
| jellyfin-ios | utils/__tests__/baseItem.test.js:13 | jest |

## 10. Routes and their callers

None.

## 11. Calls to external services

| method | path | to | what | caller | through |
| --- | --- | --- | --- | --- | --- |
| GET | /system/info/public | Jellyfin Server | the public info of a server, when it is added and when Settings opens; aborted after five seconds | utils/ServerValidator.js:36 | utils/Fetch.js:16 |
| GET | / | Jellyfin Server | the web interface at the server's URL, loaded by the web view | components/NativeShellWebView.tsx:212 |  |
|  |  | Jellyfin Server | SDK method getPostedPlaybackInfo of the media info API: the media sources of an item for the download profile, when transcoded downloads are on and the item is audio or video | features/downloads/hooks/useDownloadHandler.ts:40 |  |
| GET | /{Videos\|Audio}/{itemId}/stream.{container} | Jellyfin Server | the direct stream of an item saved as a file, the URL built at features/downloads/hooks/useDownloadHandler.ts:80 | features/downloads/hooks/useDownloadHandler.ts:155 |  |
| GET |  | Jellyfin Server | the transcoding URL the server answered, or the download URL the web interface gave | features/downloads/hooks/useDownloadHandler.ts:155 |  |
|  |  | Jellyfin Server | SDK method reportPlaybackStopped of the session API, after a transcoded download, so that the server cleans its temporary files | features/downloads/hooks/useDownloadHandler.ts:161 |  |
| GET |  | Jellyfin Server | the audio stream at the URL the web interface gave | components/AudioPlayer.js:47 |  |
| GET |  | Jellyfin Server | the video stream at the URL the web interface gave; a local file when a download is played | components/VideoPlayer.js:38 |  |
| GET |  | Jellyfin Server | the backdrop image shown before the video | components/VideoPlayer.js:91 |  |
|  |  | App Store Connect | upload of the build to TestFlight by the fastlane action, when the option upload is set | fastlane/Fastfile:58 |  |
|  |  | SonarCloud | scan of the sources and the coverage of a pull request by the scan action | .github/workflows/sonarcloud.yml:34 |  |

## 12. Stores

| store | kind | node_type | holds | writes | reads |
| --- | --- | --- | --- | --- | --- |
| AsyncStorage/ServerStore | zustand store persisted as JSON in AsyncStorage | entità | the saved servers: id, URL, public info, online flag | components/ServerInput.js:75, screens/SettingsScreen.js:38, screens/SettingsScreen.js:59, screens/SettingsScreen.js:85, hooks/useMobxMigration.ts:69, screens/SettingsScreen.js:89 | components/NativeShellWebView.tsx:40, hooks/useActiveServerHandler.ts::useActiveServerHandler, navigation/AppNavigator.tsx:27, screens/HomeScreen.js:143, screens/SettingsScreen.js:187 |
| AsyncStorage/SettingStore | zustand store persisted as JSON in AsyncStorage | entità | the active server's index, the switches of the settings, the theme chosen and the system's | App.js:53, hooks/useActiveServerHandler.ts:31, hooks/useActiveServerHandler.ts:50, hooks/useActiveServerHandler.ts:63, hooks/useMobxMigration.ts:75, screens/DevSettingsScreen.js:41, screens/SettingsScreen.js:68, screens/SettingsScreen.js:86, screens/SettingsScreen.js:114, screens/SettingsScreen.js:124, screens/SettingsScreen.js:140, screens/SettingsScreen.js:152, screens/SettingsScreen.js:163, screens/SettingsScreen.js:171, screens/SettingsScreen.js:181, screens/SettingsScreen.js:222, screens/SettingsScreen.js:89 | App.js:97, App.js:105, App.js:130, App.js:137, components/NativeShellWebView.tsx:40, components/NativeShellWebView.tsx:51, components/NativeShellWebView.tsx:52, components/NativeShellWebView.tsx:55, components/NativeShellWebView.tsx:154, components/NativeShellWebView.tsx:160, components/ThemeSwitcher.js:20, features/downloads/components/DownloadStatusIndicator.tsx:145, features/downloads/hooks/useDownloadHandler.ts:127, navigation/TabNavigator.tsx:68, navigation/TabNavigator.tsx:78, screens/AddServerScreen.js:40, screens/DevSettingsScreen.js:39, screens/HomeScreen.js:93, screens/HomeScreen.js:143, screens/SettingsScreen.js::getSections |
| AsyncStorage/DownloadStore | zustand store persisted as JSON in AsyncStorage, with its own storage object (stores/DownloadStore.ts:116) | entità | the downloads by server id and item id: item, server URL, API key, file name, download URL, status, new and playable flags | components/NativeShellWebView.tsx:139, features/downloads/hooks/useDownloadHandler.ts:115, features/downloads/hooks/useDownloadHandler.ts:183, hooks/useMobxMigration.ts:52, screens/DownloadScreen.tsx:81, screens/DownloadScreen.tsx:119, screens/DownloadScreen.tsx:130, screens/DownloadScreen.tsx:139, screens/DownloadScreen.tsx:207, screens/SettingsScreen.js:84, screens/SettingsScreen.js:89 | features/downloads/hooks/useDownloadHandler.ts:189, navigation/TabNavigator.tsx:97, screens/DownloadScreen.tsx:192, screens/DownloadScreen.tsx:203, screens/DownloadScreen.tsx:241, screens/DownloadScreen.tsx:243 |
| AsyncStorage/RootStore | zustand store of which only deviceId is persisted in AsyncStorage (stores/RootStore.ts:83) | entità | the device id; in memory the fullscreen, reload required and player closed by hand flags | hooks/useMobxMigration.ts:57, components/NativeShellWebView.tsx:101, components/NativeShellWebView.tsx:104, components/VideoPlayer.js:37, components/VideoPlayer.js:62, components/VideoPlayer.js:97, components/VideoPlayer.js:110, components/VideoPlayer.js:120, screens/DevSettingsScreen.js:42, screens/HomeScreen.js:98, screens/SettingsScreen.js:87, screens/SettingsScreen.js:141, screens/SettingsScreen.js:153, screens/SettingsScreen.js:223, screens/SettingsScreen.js:89 | App.js:106, App.js:135, components/NativeShellWebView.tsx:46, components/NativeShellWebView.tsx:83, features/downloads/hooks/useDownloadHandler.ts:122, navigation/AppNavigator.tsx:39, navigation/TabNavigator.tsx:64, screens/HomeScreen.js:67, screens/HomeScreen.js:96, screens/HomeScreen.js:127, screens/HomeScreen.js:150, screens/HomeScreen.js:153, stores/RootStore.ts:71 |
| AsyncStorage/__mobx_sync__ | key of AsyncStorage, written by older versions of the app | entità | the state of the old MobX store | screens/SettingsScreen.js:89 | hooks/useMobxMigration.ts:82 |
| AsyncStorage/__zustand_migrated__ | key of AsyncStorage | entità | the version of the migration already done | hooks/useMobxMigration.ts:99, screens/SettingsScreen.js:89 | hooks/useMobxMigration.ts:81 |
| memory/MediaStore | zustand store in memory, not persisted | entità | what the native players play: type, URI, backdrop, position, flags and requests | components/AudioPlayer.js:65, components/AudioPlayer.js:91, components/AudioPlayer.js:100, components/NativeShellWebView.tsx:86, components/NativeShellWebView.tsx:166, components/NativeShellWebView.tsx:176, components/NativeShellWebView.tsx:180, components/VideoPlayer.js:55, components/VideoPlayer.js:64, components/VideoPlayer.js:101, components/VideoPlayer.js:121, screens/DownloadScreen.tsx:140, screens/SettingsScreen.js:83 | components/AudioPlayer.js:61, components/AudioPlayer.js:75, components/AudioPlayer.js:85, components/AudioPlayer.js:97, components/VideoPlayer.js:36, components/VideoPlayer.js:49, components/VideoPlayer.js:61, components/VideoPlayer.js:91, screens/HomeScreen.js:65, screens/HomeScreen.js:68, screens/HomeScreen.js:75, screens/HomeScreen.js:77 |
| filesystem/Downloads | folder Downloads/ of the app's document directory | filesystem | the downloaded media files, by series or album; older ones under {serverId}/{itemId}/ | features/downloads/hooks/useDownloadHandler.ts:144, utils/File.ts:25, screens/DownloadScreen.tsx:52, screens/DownloadScreen.tsx:71 | components/VideoPlayer.js:39, screens/DownloadScreen.tsx:64, screens/DownloadScreen.tsx:68, screens/DownloadScreen.tsx:115, screens/DownloadScreen.tsx:148, screens/DownloadScreen.tsx:157, utils/File.ts:23 |
| memory/StaticScriptLoader.scripts | module object in memory | altro | the text of the four scripts injected into the web interface, read from the bundled assets | utils/StaticScriptLoader.js::load | components/NativeShellWebView.tsx:64, components/NativeShellWebView.tsx:65, components/NativeShellWebView.tsx:67, components/NativeShellWebView.tsx:69 |

## 13. Configuration

| kind | declared_in | key | value | reads |
| --- | --- | --- | --- | --- |
| framework configuration | app.json:7 | expo.platforms | ios |  |
| framework configuration | app.json:32, fastlane/Appfile:1, ios/Jellyfin.xcodeproj/project.pbxproj:326 | expo.ios.bundleIdentifier | org.jellyfin.expo |  |
| framework configuration | app.json:10, package.json:3, ios/Jellyfin/Info.plist:20 | expo.version | 1.8.1 | stores/RootStore.ts:67 |
| framework configuration | app.json:22, ios/Jellyfin/Supporting/Expo.plist:8 | expo.updates.enabled | no |  |
| framework configuration | ios/Podfile.properties.json:2 | expo.jsEngine | jsc | ios/Podfile:23 |
| framework configuration | ios/Jellyfin/Info.plist:40 | NSAllowsArbitraryLoads | yes |  |
| framework configuration | app.json:38, ios/Jellyfin/Info.plist:57 | UIBackgroundModes | audio, fetch |  |
| framework configuration | package.json:14 | jest.preset | jest-expo |  |
| framework configuration | metro.config.js:13 | resolver.assetExts | staticjs added | utils/StaticScriptLoader.js:24 |
| literal constant | features/downloads/hooks/useDownloadHandler.ts:32 | MAX_CONCURRENT_DOWNLOADS | 3 | features/downloads/hooks/useDownloadHandler.ts:195 |
| literal constant | utils/ServerValidator.js:11 | TIMEOUT_DURATION | 5000 | utils/ServerValidator.js:36 |
| literal constant | models/DownloadModel.ts:42 | DOWNLOADS_DIRECTORY | Downloads/ | models/DownloadModel.ts:136 |
| literal constant | hooks/useMobxMigration.ts:38 | ZUSTAND_MIGRATION_VERSION | 2 | hooks/useMobxMigration.ts:86, hooks/useMobxMigration.ts:99 |
| literal constant | constants/api.ts:13 | LEGACY_AUTHORIZATION_PARAMETER | name of the query parameter of older servers | components/NativeShellWebView.tsx:115 |
| environment keys, required by the lane | .github/workflows/publish-beta.yml:84, .github/workflows/publish-beta.yml:85, .github/workflows/publish-beta.yml:86 | APP_STORE_CONNECT_API_KEY_KEY_ID, APP_STORE_CONNECT_API_KEY_ISSUER_ID, APP_STORE_CONNECT_API_KEY_KEY |  | fastlane/Fastfile:25, fastlane/Fastfile:26, fastlane/Fastfile:27 |
| environment keys, required by the lane | .github/workflows/publish-beta.yml:79, .github/workflows/publish-beta.yml:80 | FL_CODE_SIGN_IDENTITY, FL_PROVISIONING_PROFILE_SPECIFIER |  | fastlane/Fastfile:28, fastlane/Fastfile:29 |
| environment key with a default | ios/Jellyfin.xcodeproj/project.pbxproj:284 | RCT_METRO_PORT | 8081 | ios/Jellyfin.xcodeproj/project.pbxproj:284 |
| environment key | ios/Jellyfin.xcodeproj/project.pbxproj:284 | RCT_NO_LAUNCH_PACKAGER |  | ios/Jellyfin.xcodeproj/project.pbxproj:284 |
| environment key | ios/.xcode.env | NODE_BINARY |  | ios/Jellyfin.xcodeproj/project.pbxproj:224, ios/Jellyfin.xcodeproj/project.pbxproj:284 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | targets | also_in | needs | note | in_daodan | from_docs | configured_in | shell | before | launcher | runner | scope | evidence | interactive | port | surface | whole_system | port_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | jellyfin-ios |  |  | . | npm, ci, --no-audit | ci | dichiarato | .github/workflows/code-quality.yml:30 | npm ci --no-audit | Installs the npm dependencies from the lockfile. | jellyfin-ios, Jellyfin | .github/workflows/code-quality.yml:51, .github/workflows/code-quality.yml:72, .github/workflows/code-quality.yml:93, .github/workflows/bump-version.yml:34, .github/workflows/publish-beta.yml:43 | `{"tools": [{"name": "node 20", "at": ".nvmrc:1"}]}` | It runs the script postinstall of package.json; the Podfile resolves its pods from the node_modules it makes (ios/Podfile:1). | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | jellyfin-ios |  |  | . | npm, install | project | dichiarato | README.md:49 | npm install | Installs the npm dependencies. |  |  | `{"tools": [{"name": "node >=20.0.0", "at": "package.json:126"}]}` |  | not measured | yes | package.json:1 |  |  |  |  |  |  |  |  |  |  |  |
| prepares | jellyfin-ios |  |  | . | git, apply, patches/boost1760.patch, \|\|, true | project | dichiarato | package.json:5 | git apply patches/boost1760.patch \|\| true | Corrects the download address of boost in the podspec of react-native, after the npm install. | Jellyfin |  | `{"files": [{"name": "patches/boost1760.patch", "at": "package.json:5"}], "tools": [{"name": "git", "at": "package.json:5"}]}` | npm runs it as postinstall; a failure of the patch is ignored. | not measured |  |  | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | jellyfin-ios |  |  | . | expo, prebuild, --platform, ios | project | dichiarato | package.json:9 | expo prebuild --platform ios | Generates the native project ios/ from app.json. | Jellyfin |  |  | The script is named build, but it compiles nothing: it writes the native project. | not measured |  |  |  | `[{"root": ".", "argv": ["npm", "ci", "--no-audit"], "declared_in": ".github/workflows/code-quality.yml:30"}]` |  |  |  |  |  |  |  |  |  |
| prepares | jellyfin-ios |  |  | . | npm, run, build, --, --no-install | ci | dichiarato | .github/workflows/bump-version.yml:48 | npm run build -- --no-install | Runs the prebuild without installing, to write the new version in Info.plist. | Jellyfin |  | `{"tools": [{"name": "node 20", "at": ".github/workflows/bump-version.yml:29"}]}` | The step before it on the same runner rewrites app.json with jq (.github/workflows/bump-version.yml:47). | not measured |  |  |  | `[{"root": ".", "argv": ["npm", "ci", "--no-audit"], "declared_in": ".github/workflows/bump-version.yml:34"}]` |  |  |  |  |  |  |  |  |  |
| prepares | jellyfin-ios |  | scripts/bump_version | . | npm, run, build, --, --no-install | project | dichiarato | scripts/bump_version:32 | npm run build -- --no-install | The same prebuild, as a line of the version script. | Jellyfin |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | jellyfin-ios |  |  | . | bundle, install | convention | dichiarato | Gemfile:1 | rubygems.org | Installs the gems: CocoaPods and fastlane. | jellyfin-ios, Jellyfin |  | `{"tools": [{"name": "ruby 3.1", "at": ".github/workflows/publish-beta.yml:32"}]}` | CI installs them through the step ruby/setup-ruby with bundler-cache, which writes no command. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Jellyfin |  | fastlane/Fastfile:22 | . |  | project | dichiarato | fastlane/Fastfile:35 | cocoapods( | Installs the pods in deployment mode, as an action of the lane beta. |  |  | `{"tools": [{"name": "cocoapods 1.15.2", "at": "Gemfile:3"}, {"name": "node", "at": "ios/Podfile:1"}], "files": [{"name": "node_modules", "at": "ios/Podfile:1"}]}` |  | not measured |  |  |  | `[{"root": ".", "argv": ["npm", "ci", "--no-audit"], "declared_in": ".github/workflows/publish-beta.yml:43"}]` | `{"tool": "fastlane", "type": "cocoapods", "request": "lane beta", "podfile": "ios", "deployment": true}` |  |  |  |  |  |  |  |  |
| prepares | Jellyfin |  |  | ios | pod, install | convention | dichiarato | ios/Podfile:12 | target 'Jellyfin' | Installs the pods and makes the Pods project of the workspace. |  |  | `{"tools": [{"name": "cocoapods 1.15.2", "at": "Gemfile:3"}, {"name": "node", "at": "ios/Podfile:1"}], "files": [{"name": "node_modules", "at": "ios/Podfile:1"}]}` | The Xcode phase that checks the lockfile names it in its error message (ios/Jellyfin.xcodeproj/project.pbxproj:245). | not measured |  |  |  | `[{"root": ".", "argv": ["npm", "ci", "--no-audit"], "declared_in": ".github/workflows/code-quality.yml:30"}]` |  |  |  |  |  |  |  |  |  |
| tests | jellyfin-ios |  |  | . | npx, jest, --coverage | ci | dichiarato | .github/workflows/code-quality.yml:96 | npx jest --coverage | Runs the 38 Jest test files with coverage. |  |  | `{"tools": [{"name": "node 20", "at": ".github/workflows/code-quality.yml:88"}]}` | Preset jest-expo (package.json:14), environment jsdom; native modules and fetch are mocked in jest.setup.js. | not measured |  |  |  | `[{"root": ".", "argv": ["npm", "ci", "--no-audit"], "declared_in": ".github/workflows/code-quality.yml:93"}]` |  | jest | unit | components/__tests__/VideoPlayer.test.js:12 |  |  |  |  |  |
| tests | jellyfin-ios |  |  | . | jest, --watchAll | project | dichiarato | package.json:11 | jest --watchAll | Runs every Jest test and runs them again at each change. |  |  |  |  | not measured |  |  |  | `[{"root": ".", "argv": ["npm", "ci", "--no-audit"], "declared_in": ".github/workflows/code-quality.yml:30"}]` |  | jest | unit |  | yes |  |  |  |  |
| starts | jellyfin-ios | Mobile app |  | . | expo, start, --dev-client | project | dichiarato | package.json:6 | expo start --dev-client | Starts the Metro bundler that serves the JavaScript to a native build of the app. |  |  | `{"tools": [{"name": "node >=20.0.0", "at": "package.json:126"}]}` | It shows nothing by itself: a Debug build of the module Jellyfin on a simulator or a device loads the bundle from it. The app goes past its first screen only with the address of a running Jellyfin server. | not measured |  |  |  | `[{"root": ".", "argv": ["npm", "ci", "--no-audit"], "declared_in": ".github/workflows/code-quality.yml:30"}]` |  |  |  |  |  |  | ios |  |  |
| starts |  | Mobile app |  | . | expo, run:ios | project | dichiarato | package.json:8 | expo run:ios | Builds the native app, starts the bundler and opens the app on a simulator or a device. |  |  | `{"tools": [{"name": "Xcode", "at": "fastlane/Fastfile:33"}, {"name": "node >=20.0.0", "at": "package.json:126"}]}` | Only on macOS. The app goes past its first screen only with the address of a running Jellyfin server. | not measured |  |  |  | `[{"root": ".", "argv": ["npm", "ci", "--no-audit"], "declared_in": ".github/workflows/code-quality.yml:30"}, {"root": "ios", "argv": ["pod", "install"], "declared_in": "ios/Podfile:12"}]` |  |  |  |  |  |  | ios | yes |  |
| starts | jellyfin-ios |  |  | . | expo, run:android | project | dichiarato | package.json:7 | expo run:android | Builds and opens the app on Android. |  |  |  | Declared, but app.json lists only the platform ios (app.json:7) and there is no android project. | not measured |  |  |  |  |  |  |  |  |  |  | android |  |  |
| starts | Jellyfin | Mobile app |  | ios | open, `$NODE_BINARY --print "require('path').dirname(require.resolve('react-native/package.json')) + '/scripts/launchPackager.command'"` | project | dichiarato | ios/Jellyfin.xcodeproj/project.pbxproj:284 | launchPackager.command | The build phase Start Packager of Xcode: opens the React Native packager when none answers on its port. | jellyfin-ios |  | `{"env": [{"name": "NODE_BINARY", "at": "ios/Jellyfin.xcodeproj/project.pbxproj:284"}, {"name": "RCT_METRO_PORT", "at": "ios/Jellyfin.xcodeproj/project.pbxproj:284"}, {"name": "RCT_NO_LAUNCH_PACKAGER", "at": "ios/Jellyfin.xcodeproj/project.pbxproj:284"}], "files": [{"name": "node_modules", "at": "ios/Jellyfin.xcodeproj/project.pbxproj:284"}]}` | The quotes are those of the shell; the project file escapes them. | not measured |  |  | yes |  |  |  |  |  |  | 8081 | ios |  | ios/Jellyfin.xcodeproj/project.pbxproj:284 |
| starts | Jellyfin | Mobile app |  | ios |  | project | dichiarato | ios/Jellyfin.xcodeproj/xcshareddata/xcschemes/Jellyfin.xcscheme:43 | LaunchAction | The Run of the scheme Jellyfin: builds the Debug configuration and opens the app. |  |  | `{"tools": [{"name": "Xcode", "at": "fastlane/Fastfile:33"}]}` |  | not measured |  |  |  | `[{"root": ".", "argv": ["npm", "ci", "--no-audit"], "declared_in": ".github/workflows/code-quality.yml:30"}, {"root": "ios", "argv": ["pod", "install"], "declared_in": "ios/Podfile:12"}]` | `{"tool": "Xcode", "type": "LaunchAction", "request": "launch", "scheme": "Jellyfin", "buildConfiguration": "Debug"}` |  |  |  |  |  | ios |  |  |
| debug | Jellyfin | Mobile app |  | ios |  | project | dichiarato | ios/Jellyfin.xcodeproj/xcshareddata/xcschemes/Jellyfin.xcscheme:45 | Xcode.DebuggerFoundation.Debugger.LLDB | The Run of the scheme Jellyfin under LLDB, for the native code. |  |  | `{"tools": [{"name": "Xcode", "at": "fastlane/Fastfile:33"}]}` |  | not measured |  |  |  | `[{"root": ".", "argv": ["npm", "ci", "--no-audit"], "declared_in": ".github/workflows/code-quality.yml:30"}, {"root": "ios", "argv": ["pod", "install"], "declared_in": "ios/Podfile:12"}]` | `{"tool": "Xcode", "type": "LaunchAction", "request": "launch", "scheme": "Jellyfin", "buildConfiguration": "Debug", "selectedDebuggerIdentifier": "Xcode.DebuggerFoundation.Debugger.LLDB"}` |  |  |  |  |  | ios |  |  |
| builds | jellyfin-ios |  |  | . | npx, expo, export, --platform, ios | ci | dichiarato | .github/workflows/code-quality.yml:54 | npx expo export --platform ios | Bundles the JavaScript and the assets for iOS with Metro. |  |  | `{"tools": [{"name": "node 20", "at": ".github/workflows/code-quality.yml:46"}]}` |  | not measured |  |  |  | `[{"root": ".", "argv": ["npm", "ci", "--no-audit"], "declared_in": ".github/workflows/code-quality.yml:51"}]` |  |  |  |  |  |  |  |  |  |
| builds | Jellyfin |  |  | ios | `"$NODE_BINARY" --print "require('path').dirname(require.resolve('react-native/package.json')) + '/scripts/react-native-xcode.sh'"` | project | dichiarato | ios/Jellyfin.xcodeproj/project.pbxproj:224 | react-native-xcode.sh | The build phase Bundle React Native code and images of Xcode: puts the JavaScript bundle in the app; a Debug build skips it. |  |  | `{"env": [{"name": "NODE_BINARY", "at": "ios/Jellyfin.xcodeproj/project.pbxproj:224"}], "files": [{"name": "node_modules", "at": "ios/Jellyfin.xcodeproj/project.pbxproj:224"}]}` | The quotes are those of the shell; the project file escapes them. | not measured |  |  | yes |  |  |  |  |  |  |  |  |  |  |
| builds | jellyfin-ios |  |  | . | bundle, exec, fastlane, beta, upload:${{ github.event.inputs.upload }} | ci | dichiarato | .github/workflows/publish-beta.yml:89 | bundle exec fastlane beta | Runs the lane beta: pods, signing, Release build and, when upload is true, the upload to TestFlight. | Jellyfin |  | `{"env": [{"name": "APP_STORE_CONNECT_API_KEY_KEY_ID", "at": "fastlane/Fastfile:25"}, {"name": "APP_STORE_CONNECT_API_KEY_ISSUER_ID", "at": "fastlane/Fastfile:26"}, {"name": "APP_STORE_CONNECT_API_KEY_KEY", "at": "fastlane/Fastfile:27"}, {"name": "FL_CODE_SIGN_IDENTITY", "at": "fastlane/Fastfile:28"}, {"name": "FL_PROVISIONING_PROFILE_SPECIFIER", "at": "fastlane/Fastfile:29"}, {"name": "PILOT_CHANGELOG", "at": ".github/workflows/publish-beta.yml:87"}, {"name": "PILOT_NOTIFY_EXTERNAL_TESTERS", "at": ".github/workflows/publish-beta.yml:88"}], "tools": [{"name": "ruby 3.1", "at": ".github/workflows/publish-beta.yml:32"}, {"name": "node 20", "at": ".github/workflows/publish-beta.yml:38"}, {"name": "Xcode 26.6", "at": "fastlane/Fastfile:33"}], "services": [{"name": "App Store Connect", "at": "fastlane/Fastfile:40"}]}` | The steps before it also import the signing certificate and the provisioning profile (.github/workflows/publish-beta.yml:45). Only on macOS. | not measured |  |  | yes | `[{"root": ".", "argv": ["npm", "ci", "--no-audit"], "declared_in": ".github/workflows/publish-beta.yml:43"}]` |  |  |  |  |  |  |  |  |  |
| builds | Jellyfin |  | fastlane/Fastfile:22 | . |  | project | dichiarato | fastlane/Fastfile:51 | build_app( | Builds the signed Release archive of the scheme Jellyfin, as an action of the lane beta. |  |  | `{"env": [{"name": "FL_CODE_SIGN_IDENTITY", "at": "fastlane/Fastfile:28"}, {"name": "FL_PROVISIONING_PROFILE_SPECIFIER", "at": "fastlane/Fastfile:29"}], "tools": [{"name": "Xcode 26.6", "at": "fastlane/Fastfile:33"}]}` |  | not measured |  |  |  |  | `{"tool": "fastlane", "type": "build_app", "request": "lane beta", "scheme": "Jellyfin", "workspace": "ios/Jellyfin.xcworkspace", "configuration": "Release"}` |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NODE_BINARY | The node executable that the build phases of Xcode run. | no | Jellyfin | builds, starts | ios/Jellyfin.xcodeproj/project.pbxproj:224, ios/Jellyfin.xcodeproj/project.pbxproj:284 | yes |  | `[{"where": "env file", "at": "ios/.xcode.env", "how": "literal"}]` |  |  |
| RCT_METRO_PORT | The port of the packager that the phase Start Packager looks for. | no | Jellyfin | starts | ios/Jellyfin.xcodeproj/project.pbxproj:284 | no | ios/Jellyfin.xcodeproj/project.pbxproj:284 |  |  |  |
| RCT_NO_LAUNCH_PACKAGER | When set, the phase Start Packager does nothing. | no | Jellyfin | starts | ios/Jellyfin.xcodeproj/project.pbxproj:284 | no |  |  | automatic start of the packager, off when it is set |  |
| APP_STORE_CONNECT_API_KEY_KEY_ID | The identifier of the App Store Connect API key. | no | .@bundler | builds, release | fastlane/Fastfile:25 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-beta.yml:84", "how": "secret"}]` |  | An identifier, which CI keeps as a secret. |
| APP_STORE_CONNECT_API_KEY_ISSUER_ID | The issuer of the App Store Connect API key. | no | .@bundler | builds, release | fastlane/Fastfile:26 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-beta.yml:85", "how": "secret"}]` |  | An identifier, which CI keeps as a secret. |
| APP_STORE_CONNECT_API_KEY_KEY | The private key of the App Store Connect API, in base64. | yes | .@bundler | builds, release | fastlane/Fastfile:27 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-beta.yml:86", "how": "secret"}]` |  |  |
| FL_CODE_SIGN_IDENTITY | The name of the code signing identity. | no | .@bundler, Jellyfin | builds, release | fastlane/Fastfile:28 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-beta.yml:79", "how": "secret"}]` |  | A name, which CI decodes from the secret CODE_SIGN_64. |
| FL_PROVISIONING_PROFILE_SPECIFIER | The name of the provisioning profile. | no | .@bundler, Jellyfin | builds, release | fastlane/Fastfile:29 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-beta.yml:80", "how": "secret"}]` |  | A name, which CI decodes from the secret PROFILE_NAME_64_EXPO. |
| PILOT_CHANGELOG | The changelog shown to the testers, an input of the workflow that fastlane reads itself. | no | jellyfin-ios | release | .github/workflows/publish-beta.yml:87 | no |  | `[{"where": "ci", "at": ".github/workflows/publish-beta.yml:87", "how": "reference"}]` | changelog of the TestFlight build |  |
| PILOT_NOTIFY_EXTERNAL_TESTERS | Whether the testers are notified, an input of the workflow that fastlane reads itself. | no | jellyfin-ios | release | .github/workflows/publish-beta.yml:88 | no |  | `[{"where": "ci", "at": ".github/workflows/publish-beta.yml:88", "how": "reference"}]` | notification of the external testers |  |
| BUILD_CERTIFICATE_BASE64 | The signing certificate with its private key, in base64. | yes |  | release | .github/workflows/publish-beta.yml:58 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-beta.yml:47", "how": "secret"}]` |  |  |
| BUILD_PROVISION_PROFILE_BASE64 | The provisioning profile, in base64. | no |  | release | .github/workflows/publish-beta.yml:59 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-beta.yml:48", "how": "secret"}]` |  | No credential in itself; CI keeps it as a secret. |
| KEYCHAIN_PASSWORD | The password of the temporary keychain of the runner. | yes |  | release | .github/workflows/publish-beta.yml:62, .github/workflows/publish-beta.yml:64, .github/workflows/publish-beta.yml:68 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-beta.yml:49", "how": "literal"}]` |  |  |
| P12_PASSWORD | The password of the signing certificate. | yes |  | release | .github/workflows/publish-beta.yml:67 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-beta.yml:50", "how": "secret"}]` |  |  |

## 17. Logins

| unit | interface | method | has | what | external | at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Home | token | url.searchParams.get(AUTHORIZATION_PARAMETER) | The app takes the session token of the web interface from a download URL and uses it for its own requests to the server. | Jellyfin Server | components/NativeShellWebView.tsx:115 | `{"from": "external", "env": [], "at": "features/downloads/hooks/useDownloadHandler.ts:122"}` | File download, Access token reuse for downloads |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The web interface the app shows (jellyfin-web) and the sign-in of the user. | It is served by the user's Jellyfin server and is not in this repository: every arrow from Jellyfin Server to NativeShell scripts cites the function the scripts offer, not the call, which is in the web interface; no sign-in flow is drawn. |
| The paths of the server's API that the download manager calls through @jellyfin/sdk (playback info, playback stopped). | The source names the SDK methods getPostedPlaybackInfo and reportPlaybackStopped; the HTTP paths are inside the dependency, which the checkout does not hold. |
| How the translations of Weblate reach langs/. | Only CONTRIBUTING.md and README.md say it; no configuration of Weblate is in the repository and the checkout holds a single commit, so the arrow Weblate to Localization cites the documentation. |
| screens/LoadingScreen.js has no node. | No navigator and no screen imports it, only its own test: it is a member of Mobile app and of no flow. |
| An Android device. | package.json has the script android and several files branch on Platform.OS for Android, but app.json lists only the platform ios and there is no android project: no Android device node is drawn. |
| Renovate and the release notes categories (.github/release.yaml). | Repository housekeeping: configuration files only, with no arrow into a part of the product, and Renovate's preset is in another repository (jellyfin/.github). They are members of Build and release and have no node or flow of their own. |
| How the web interface learns that the native video player was closed or that the video ended. | mediaStore.reset() empties the media type with the URI (components/VideoPlayer.js:121), and screens/HomeScreen.js:75-79 reports a status only while the type is Audio or Video: the branch of the plugin for a null URI (playbackManager.stop, event stopped) is never reached from the source read, so no arrow to the web interface is drawn. |
| What applies patches/xcode15.patch and patches/xcode26.patch. | No file names them: package.json applies only boost1760.patch. Their changes to ios/Podfile are already in its committed text; those to ios/Podfile.lock were not compared. |
| What the camera and microphone permissions, the push notification entitlement and the background mode fetch are for. | Info.plist, app.json and Jellyfin.entitlements declare them, and no file of the repository uses the camera, the microphone, notifications or background fetch; the web interface inside the web view may. |
| The test target JellyfinTests of the Xcode scheme. | ios/Jellyfin.xcodeproj/xcshareddata/xcschemes/Jellyfin.xcscheme names it as testable, and the repository has no such target folder or test file. |
| The top-level folder .vscode and the root files .editorconfig, .eslintrc.json, .gitattributes, .gitignore, .npmrc, .nvmrc, .watchmanconfig, LICENSE, README.md, CONTRIBUTING.md and package-lock.json. | Editor settings, tool configuration, documentation and a lockfile: tooling owned by no node. |
| Whether Expo's over-the-air updates reach exp.host. | ios/Jellyfin/Supporting/Expo.plist names an update URL, but updates are disabled there and in app.json, and the app does not depend on expo-updates: no external node is drawn. |

### Of the graph

| what | class |
| --- | --- |
| the app offers no HTTP route, so route and routes are empty: its screens are names of React Navigation, joined in entry_points.navigation | no_routes |
| the web interface in the web view is served by the user's Jellyfin server and is not in the repository: who calls window.NativeShell and the player plugins is not known, and only the messages of the injected scripts are joined to their cases | outside_repository |
| the messages of the player plugins have computed names (this.name + '.play'): the join to the cases ExpoAudioPlayer.* and ExpoVideoPlayer.* follows the literal of this.name in each constructor | dynamic_name |
| the calls from the app into the page are text given to injectJavaScript (screens/HomeScreen.js:45, 53, 76, 78), and the scripts are .staticjs assets read as text: no import or call of the project joins them | text_injection |
| the method and path of getPostedPlaybackInfo and reportPlaybackStopped are inside @jellyfin/sdk, which the checkout does not hold | generated_client |
| the host of every call to the server is the URL a person types, saved in ServerStore and copied into each download: no file names it | dynamic_host |
| the transcoding URL comes from the server's answer, the download URL and the media URLs from the web interface: their paths are known only at run time | dynamic_path |
| mediaStore.reset() on the dismissal of the native video player empties the media type with the URI, and screens/HomeScreen.js:75-79 reports only for Audio and Video: the branch of the plugin for a null URI is never reached from the source read | note |
| screens/LoadingScreen.js is imported only by its test: no navigator registers it | unreached |
| navigation.replace(Screens.HomeScreen) and navigation.replace(Screens.AddServerScreen) of SettingsScreen name screens of another navigator: which navigator handles them is React Navigation's, at run time | framework_behaviour |
| Info.plist declares the URL scheme org.jellyfin.expo and AppDelegate forwards opened URLs and universal links, but NavigationContainer has no linking configuration and no file listens to a URL: where one leads is not established | deep_link |
| components/MenuViewButton has index.tsx and index.ios.tsx: the one caller imports index.ios by name, so index.tsx is reached by no import | platform_file |
| the scheme Jellyfin names the test target JellyfinTests, which the Xcode project does not have | missing_target |
| the pods come from node_modules through node run inside the Podfile, with autolinking: the list is in ios/Podfile.lock, not in the Podfile | executed_configuration |
| react-native-web, react-dom, the script android and the browserslist target Android are declared, while app.json targets only ios | note |
| the links opened in the in-app browser (jellyfin.org, translate.jellyfin.org, GitHub) are actions, not calls of the app: they have no external call | note |
| patches/xcode15.patch and patches/xcode26.patch are applied by no file; their changes are already in ios/Podfile | note |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| jellyfin-ios | No test drives the interface Mobile app on a device or a simulator. | The only runner is Jest, with rendered components and mocked native modules; no Detox, Maestro or XCUITest file is tracked. | no_ui_tests |
| Jellyfin | No test of the native project. | The scheme names the test target JellyfinTests (ios/Jellyfin.xcodeproj/xcshareddata/xcschemes/Jellyfin.xcscheme:36), but the project has one native target, Jellyfin, and no test file. | no_tests |
| jellyfin-ios | No debug command for the JavaScript. | No launch configuration is tracked (.vscode holds only settings and extensions), and attaching to the JavaScript goes through the developer menu of the app on the device, not through a command. | no_debug |
| jellyfin-ios | The port of expo start and of expo run:ios. | The scripts write none and neither metro.config.js nor app.json sets it; 8081 is written only in the Xcode phase Start Packager (ios/Jellyfin.xcodeproj/project.pbxproj:284), for the packager it opens. | port_not_declared |
| jellyfin-ios | The command that regenerates languages.ts. | languages.ts:8 says scripts/generate_langs.js makes it and the script names node as its interpreter (scripts/generate_langs.js:1), but no file writes the command; the generated file is committed. | not_established |
| Jellyfin | The variables that Xcode gives its build phases (PODS_ROOT, PROJECT_DIR, CONFIGURATION and the like) and those of the CI runner (RUNNER_TEMP, GITHUB_ENV, the version of .github/workflows/bump-version.yml:40). | Xcode, GitHub Actions and the workflow itself set them: they are not in environment, since nobody gives them a value. | not_established |
|  | The variables of the SonarCloud scan (SONAR_TOKEN, GITHUB_TOKEN) and the secret JF_BOT_TOKEN of the housekeeping workflows and of the version pull request. | None is read when the project is tested, started, built, prepared or debugged (.github/workflows/sonarcloud.yml:36, .github/workflows/bump-version.yml:61): they are not in environment. | not_established |
| Jellyfin | ios/.xcode.env, a tracked shell file that exports NODE_BINARY. | Its name is listed in environment; the value is not copied. | environment_file |
|  | The password of the temporary keychain is a literal of the workflow: .github/workflows/publish-beta.yml:49. | It protects a keychain that lives as long as the runner. | secret_in_source |
| jellyfin-ios | The lane beta needs an Apple developer account: an App Store Connect API key, a signing certificate and a provisioning profile. | fastlane/Fastfile:23 stops without the variables, and the values are secrets of the CI. | external_account_required |
| jellyfin-ios | Past Add Server the app needs a running Jellyfin server, and an account on it to sign in to the web interface. | The address is typed by a person and checked against the server (utils/ServerValidator.js:82); no file of the project starts a server or names one for tests. | external_account_required |
| jellyfin-ios | No account for the sign-in of the web interface shown in Home. | The accounts are those of the user's own server. | no_test_account |
| jellyfin-ios | The sign-in of a person: where the form is and which methods it offers. | It is in the web interface that the server gives to the web view (components/NativeShellWebView.tsx:212); no page of the project asks for credentials, so no login of method form is written. | outside_repository |
|  | The Renovate preset github>jellyfin/.github//renovate-presets/nodejs. | .github/renovate.json:4 extends it from another repository. | outside_repository |
| jellyfin-ios | npm run lint (eslint ".", package.json:10, .github/workflows/code-quality.yml:33), npx tsc --noEmit (.github/workflows/code-quality.yml:75), scripts/bump_version and the commands of the workflow Bump Version (jq on app.json, npm version, git add), the SonarCloud and CodeQL scans. | Lint, type check, release and analysis. | other_kind |
| .@bundler | The release part of the lane beta (upload_to_testflight, fastlane/Fastfile:58) and the signing steps of the workflow (security create-keychain, security import and the others, .github/workflows/publish-beta.yml:61 to 75). | Release: they have no use in a local run or a test. | other_kind |
