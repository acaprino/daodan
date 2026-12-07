# Mattermost Mobile (`mattermost-mobile`)

Written by `python tests/references/case_pages.py` from the references in `examples/mattermost-mobile/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/mattermost/mattermost-mobile |
| commit | b8b7310b5f88ffb924ae9321a8450127b8b1599d |
| licence | Apache-2.0 |
| why | React Native and Expo app with a committed Gradle project, an Xcode project with three targets, an e2e Detox package and a Maestro suite; frameworks reach the native units only through plugins and the Podfile |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 206 |
| flows | 91 |
| flow steps | 503 |
| modules | 16 |
| entry points | 448 |
| routes joined to callers | 156 |
| external calls | 327 |
| stores | 54 |
| declared commands | 99 |
| proposed commands | 2 |
| environment variables | 256 |
| of which secret | 33 |
| logins | 7 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | where | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Mattermost Mobile | altro |  |  |  | The Mattermost client for Android and iOS, with its share extensions, its native parts, its end-to-end suites and its release tooling. | package.json, index.tsx, app.json | `[{"at": "package.json:2", "has": "mattermost-mobile"}]` |  |  |  |  |  |  |  |
| User | attore | external |  |  | A person who reads and writes messages, calls and works on checklists in the app. |  | `[{"at": "app/screens/server/form.tsx:278", "has": "onPress={onConnect}"}]` | app/screens/server/form.tsx:278 |  |  |  |  |  |  |
| Call host | attore | external |  |  | The participant who mutes, removes or records in a call. |  | `[{"at": "app/products/calls/actions/calls.ts:727", "has": "client.hostMute("}]` | app/products/calls/actions/calls.ts:727 |  |  |  |  |  |  |
| Contributor | attore | external |  |  | A person who opens pull requests and runs the suites. |  | `[{"at": ".github/workflows/ci.yml:7", "has": "pull_request"}]` | .github/workflows/ci.yml:7 |  |  |  |  |  |  |
| Release engineer | attore | external |  |  | A person who pushes the build branches and the release tags. |  | `[{"at": ".github/workflows/build-android-release.yml:7", "has": "build-release-"}]` | .github/workflows/build-android-release.yml:7 |  |  |  |  |  |  |
| Android phone | dispositivo | external |  |  | The Android device that runs the app; tablets and foldables run the same package. |  | `[{"at": "android/app/build.gradle:113", "has": "com.mattermost.rnbeta"}]` | android/app/build.gradle:113 |  |  |  |  |  |  |
| iPhone | dispositivo | external |  |  | The iPhone that runs the app (device family 1). |  | `[{"at": "ios/Mattermost.xcodeproj/project.pbxproj:2076", "has": "TARGETED_DEVICE_FAMILY"}]` | ios/Mattermost.xcodeproj/project.pbxproj:2076 |  |  |  |  |  |  |
| iPad | dispositivo | external |  |  | The iPad that runs the app (device family 2). |  | `[{"at": "ios/Mattermost.xcodeproj/project.pbxproj:2076", "has": "\"1,2\""}]` | ios/Mattermost.xcodeproj/project.pbxproj:2076 |  |  |  |  |  |  |
| Camera | dispositivo | external |  |  | The camera of the device, for photos and videos to attach. |  | `[{"at": "android/app/src/main/AndroidManifest.xml:11", "has": "android.permission.CAMERA"}]` | android/app/src/main/AndroidManifest.xml:11, ios/Mattermost/Info.plist:64 |  |  |  |  |  |  |
| Microphone and speaker | dispositivo | external |  |  | The audio input and output of a call: earpiece, speaker, wired or Bluetooth headset. |  | `[{"at": "android/app/src/main/AndroidManifest.xml:20", "has": "RECORD_AUDIO"}]` | android/app/src/main/AndroidManifest.xml:20, ios/Mattermost/Info.plist:70 |  |  |  |  |  |  |
| Hardware keyboard | dispositivo | external |  |  | A physical keyboard attached to the device, whose Enter and shortcut keys drive the composer. |  | `[{"at": "android/app/src/main/java/com/mattermost/rnbeta/MainActivity.kt:80", "has": "dispatchKeyEvent"}]` | android/app/src/main/java/com/mattermost/rnbeta/MainActivity.kt:80 |  |  |  |  |  |  |
| Android emulator | dispositivo | external |  |  | The Pixel 8 emulator on which the suites drive the app. |  | `[{"at": "detox/.detoxrc.json:49", "has": "android.emulator"}]` | detox/.detoxrc.json:49 |  |  |  |  |  |  |
| iOS simulator | dispositivo | external |  |  | The iPhone and iPad simulators on which the suites drive the app. |  | `[{"at": "detox/.detoxrc.json:31", "has": "ios.simulator"}]` | detox/.detoxrc.json:31 |  |  |  |  |  |  |
| Keychain | filesystem | external |  | Android phone, iPhone, iPad | The credential store of the operating system, where the session token and the pre-shared secret of each server live. |  | `[{"at": "app/init/credentials.ts:130", "has": "KeyChain.setInternetCredentials"}]` | app/init/credentials.ts:130 |  |  |  |  |  |  |
| Photo library | filesystem | external |  | Android phone, iPhone, iPad | The photos of the device, from which attachments are picked and to which images are saved. |  | `[{"at": "app/screens/gallery/footer/download_with_action/index.tsx:215", "has": "CameraRoll.saveAsset"}]` | app/screens/gallery/footer/download_with_action/index.tsx:215 |  |  |  |  |  |  |
| Mattermost Server | servizio o API | external |  |  | The server each user adds by address; it also serves the Calls, Playbooks, Agents, Apps and NPS plugins. |  | `[{"at": "app/client/rest/tracking.ts:69", "has": "/api/v4"}]` | app/client/rest/tracking.ts:69, app/client/websocket/index.ts:100 | mattermost | provider | the user's own server: accounts, channels, messages, files and plugins | REST API v4, plugin APIs and a websocket |  |  |
| LiveKit | servizio o API | external |  |  | The room server a call connects to when the Calls plugin uses LiveKit. |  | `[{"at": "app/products/calls/connection/livekit/connection.ts:504", "has": "room.connect("}]` | app/products/calls/connection/livekit/connection.ts:504 | livekit | provider | media server of the calls | WebRTC room opened with a session that the Mattermost Server issues |  |  |
| Firebase Cloud Messaging | servizio o API | external |  |  | Delivers the push notifications to the Android app. |  | `[{"at": "android/app/build.gradle:216", "has": "firebase-messaging"}]` | android/app/build.gradle:216 | firebase.messaging | provider | push notifications on Android | device registration and data messages |  |  |
| Apple Push Notification service | servizio o API | external |  |  | Delivers the push notifications and the call pushes to the iOS app. |  | `[{"at": "ios/Mattermost/Mattermost.entitlements:5", "has": "aps-environment"}]` | ios/Mattermost/Mattermost.entitlements:5 |  | provider | push and VoIP notifications on iOS | device registration, remote notifications and PushKit |  |  |
| Sentry | servizio o API | external |  |  | Receives the errors of the app and of the iOS extensions when a build enables it. |  | `[{"at": "app/utils/sentry.ts:50", "has": "Sentry.init("}]` | app/utils/sentry.ts:50, ios/ErrorReporting/Sentry.swift:16 | sentry | provider | crash and error reports | SDK events and debug symbols uploaded at build time |  |  |
| Microsoft Intune | autenticazione | external |  |  | Enrols the app and enforces its policies on internal iOS builds. |  | `[{"at": "app/managers/intune_manager/index.ts:81", "has": "Intune.login("}]` | app/managers/intune_manager/index.ts:81, ios/Podfile:90 | microsoft | provider | mobile application management and native Entra sign-in | MAM and MSAL SDKs of a private native module |  |  |
| Identity provider | autenticazione | external |  |  | The provider that the server sends the user to. |  | `[{"at": "app/screens/sso/sso_authentication.tsx:75", "has": "openAuthSessionAsync("}]` | app/constants/sso.ts:15, app/screens/sso/sso_authentication.tsx:75 |  | provider | single sign-on chosen by the server: SAML, GitLab, Google, Entra ID or OpenID | the server's login address opened in the browser and a redirect back to the app |  |  |
| App Store Connect | servizio o API | external |  |  | Receives the signed iOS builds. |  | `[{"at": "fastlane/Fastfile:1141", "has": "pilot("}]` | fastlane/Fastfile:1141 | app-store | provider | TestFlight distribution of the iOS builds | fastlane pilot with an API key |  |  |
| Google Play | servizio o API | external |  |  | Receives the signed Android builds. |  | `[{"at": "fastlane/Fastfile:1189", "has": "supply("}]` | fastlane/Fastfile:1189 |  | provider | distribution of the Android builds | fastlane supply with a service account |  |  |
| AWS S3 | database | external |  |  | Holds the packages of each build and the reports of the suites. |  | `[{"at": "fastlane/Fastfile:326", "has": "upload_file("}]` | fastlane/Fastfile:326, detox/utils/artifacts.js:26 | aws.s3 | provider | storage of the built packages and of the test reports | AWS SDK uploads |  |  |
| GitHub | servizio o API | external |  |  | Holds the releases with the unsigned packages and the SBOM. |  | `[{"at": "fastlane/Fastfile:394", "has": "set_github_release("}]` | fastlane/Fastfile:394 | github | provider | repository, pull requests and releases | GitHub API and gh CLI |  |  |
| Github Actions | servizio o API | external |  |  | Runs the checks, the builds and the end-to-end suites. |  | `[{"at": ".github/workflows/ci.yml:1", "has": "name: ci"}]` | .github/workflows/ci.yml:1 | github.actions | provider | runner of every workflow | workflow files in the repository |  |  |
| GitHub CodeQL | servizio o API | external |  |  | Analyses the code on pushes and pull requests to master and every Sunday. |  | `[{"at": ".github/workflows/codeql-analysis.yml:32", "has": "codeql-action/init"}]` | .github/workflows/codeql-analysis.yml:32 | github.codeql | provider | security analysis of the code | GitHub action |  |  |
| Snyk | servizio o API | external |  |  | Makes the CycloneDX files of the iOS and Android dependencies. |  | `[{"at": ".github/workflows/github-release.yml:68", "has": "snyk sbom"}]` | .github/workflows/github-release.yml:68 | snyk | provider | software bill of materials of a release | snyk CLI in a workflow |  |  |
| Cloudflare Tunnel | servizio o API | external |  |  | Lets the test Mattermost Server call the webhook test server. |  | `[{"at": "detox/scripts/start_webhook_sidecar.sh:192", "has": "tunnel --no-autoupdate run"}]` | detox/scripts/start_webhook_sidecar.sh:192 | cloudflare | provider | public address of the webhook test server | cloudflared tunnel started by the suite |  |  |
| Zephyr Scale | servizio o API | external |  |  | Receives the test cycle and the executions of a run. |  | `[{"at": "detox/utils/test_cases.js:104", "has": "api.zephyrscale.smartbear.com"}]` | detox/utils/test_cases.js:104 |  | provider | register of the manual and automated test executions | REST API calls |  |  |
| Mattermost Test IO | servizio o API | external |  |  | Receives the results of the Detox and Maestro shards and gives the run's verdict. |  | `[{"at": "detox/utils/tsio-report-status.js:7", "has": "test-io.test.mattermost.com"}]` | detox/utils/tsio-report-status.js:7 |  | provider | collector of the end-to-end results | HTTP reports signed with the workflow identity |  |  |
| Matterwick | servizio o API | external |  |  | Creates the test servers of a pull request or a release and dispatches the suites with their addresses. |  | `[{"at": ".github/workflows/cmt-provisioner.yml:19", "has": "matterwick will handle provisioning"}]` | .github/workflows/e2e-detox-pr.yml:1, .github/workflows/cmt-provisioner.yml:19 |  | provider | provisioner of the test servers | starts the end-to-end workflow by workflow_dispatch |  |  |
| Mattermost test server | servizio o API | external |  |  | A Mattermost server made for one run. |  | `[{"at": "detox/e2e/global_setup.js:225", "has": "system/ping"}]` | detox/e2e/global_setup.js:225 | mattermost | provider | server that the suites seed and drive | REST API v4 of a provisioned server |  |  |
| Release channel webhook | servizio o API | external |  |  | Receives the install links of each build. |  | `[{"at": "fastlane/Fastfile:1079", "has": "send_message_to_mattermost"}]` | fastlane/Fastfile:1080 |  | provider | announcement of a finished build in a Mattermost channel | incoming webhook |  |  |
| Anthropic | servizio o API | external |  |  | Reads a pull request and says which documentation pages it touches. |  | `[{"at": ".github/workflows/docs-impact-review.yml:49", "has": "claude-code-action"}]` | .github/workflows/docs-impact-review.yml:49 | anthropic | provider | review of the documentation impact of a pull request | Claude Code action in a workflow |  |  |
| Mobile app | applicazione |  | Mattermost Mobile | Android phone, iPhone, iPad | The React Native and Expo app: its screens, its state and its clients. | app, index.tsx | `[{"at": "index.tsx:70", "has": "registerComponent('Mattermost'"}]` |  |  |  |  |  |  |  |
| Launch | funzionalità |  | Mobile app |  | Opens the databases and the clients, then chooses the first screen from the stored session, a link or a notification. | app/init/app.ts, app/init/launch.ts, app/init/credentials.ts, app/init/credentials_migration.ts, app/routes/index.tsx, app/routes/_layout.tsx | `[{"at": "app/init/app.ts:42", "has": "export async function initialize"}]` |  |  |  |  |  |  |  |
| Deep links | funzionalità |  | Mobile app |  | Reads the addresses that open the app and leads to the channel, message, checklist or sign-in they name. | app/utils/deep_link, app/routes/+native-intent.ts, app/constants/deep_linking.ts | `[{"at": "app/utils/deep_link/index.ts:46", "has": "handleDeepLink"}]` |  |  |  |  |  |  |  |
| Server actions | funzionalità |  | Mobile app |  | The operations that call the server and store its answers, of the app and of its products. | app/actions/remote, app/products/agents/actions/remote, app/products/calls/actions, app/products/playbooks/actions/remote | `[{"at": "app/actions/remote/post.ts:75", "has": "export async function createPost"}]` |  |  |  |  |  |  |  |
| Local actions | funzionalità |  | Mobile app |  | The operations on the local databases alone. | app/actions/local, app/actions/app, app/products/playbooks/actions/local, app/products/agents/actions/local | `[{"at": "app/actions/local/draft.ts:141", "has": "updateDraftMessage"}]` |  |  |  |  |  |  |  |
| REST client | funzionalità |  | Mobile app |  | One client per server over the native network module, with the routes of the server and of its plugins. | app/client/rest, app/managers/network_manager.ts, app/products/agents/client, app/products/calls/client, app/products/playbooks/client | `[{"at": "app/client/rest/tracking.ts:395", "has": "doFetchWithTracking"}]` |  |  |  |  |  |  |  |
| WebSocket client | funzionalità |  | Mobile app |  | One connection per server, opened and closed with the network and the state of the app. | app/client/websocket, app/managers/websocket_manager.ts | `[{"at": "app/managers/websocket_manager.ts:104", "has": "new WebSocketClient("}]` |  |  |  |  |  |  |  |
| Live events | coda |  | Mobile app |  | Consumes the events of the websocket and stores what they change. | app/actions/websocket, app/products/agents/actions/websocket, app/products/playbooks/actions/websocket, app/products/calls/connection/websocket_event_handlers.ts | `[{"at": "app/actions/websocket/event.ts:44", "has": "handleWebSocketEvent"}]` |  |  |  |  |  |  |  |
| Status polling | lavoro a orario |  | Mobile app |  | Asks the status of the known users at a fixed interval while a server is connected. | app/managers/websocket_manager.ts::startPeriodicStatusUpdates | `[{"at": "app/managers/websocket_manager.ts:241", "has": "setInterval(getStatusForUsers"}]` |  |  |  |  |  |  |  |
| Database manager | funzionalità |  | Mobile app |  | Opens, migrates, recovers and deletes the databases. | app/database/manager, app/database/migration, app/database/recovery, app/database/operator | `[{"at": "app/database/manager/index.ts:143", "has": "createServerDatabase"}]` |  |  |  |  |  |  |  |
| Push notifications | funzionalità |  | Mobile app |  | Registers the device and handles the notifications received or tapped. | app/init/push_notifications.ts, app/actions/remote/notifications.ts, app/utils/notification | `[{"at": "app/init/push_notifications.ts:58", "has": "PushNotificationsSingleton"}]` |  |  |  |  |  |  |  |
| Session manager | funzionalità |  | Mobile app |  | Ends a session, warns before it expires and shows what comes next. | app/managers/session_manager.ts, app/actions/local/session | `[{"at": "app/managers/session_manager.ts:62", "has": "Events.SERVER_LOGOUT"}]` |  |  |  |  |  |  |  |
| Security manager | funzionalità |  | Mobile app |  | Enforces jailbreak detection, biometrics, screen-capture and Intune policies per server. | app/managers/security_manager, app/managers/intune_manager, app/init/managed_app.ts | `[{"at": "app/managers/security_manager/index.ts:497", "has": "isDeviceJailbroken"}]` |  |  |  |  |  |  |  |
| Ephemeral mode | funzionalità |  | Mobile app |  | Wipes the local data of a server after too long offline and keeps the audit queue of the wipes. | app/managers/ephemeral_mode_manager, app/actions/local/ephemeral_mode | `[{"at": "app/managers/ephemeral_mode_manager/index.ts:553", "has": "runWipe"}]` |  |  |  |  |  |  |  |
| Cache clean-up | funzionalità |  | Ephemeral mode |  | Deletes old messages and files when the server sets a number of days; it runs after a connection when enough time has passed. | app/actions/local/ephemeral_mode/cleanup.ts | `[{"at": "app/actions/local/ephemeral_mode/cleanup.ts:257", "has": "autoCacheCleanup"}]` |  |  |  |  |  |  |  |
| Performance metrics | funzionalità |  | Mobile app |  | Measures load and network times and sends them in batches. | app/managers/performance_metrics_manager, app/managers/network_performance_manager.ts | `[{"at": "app/managers/performance_metrics_manager/index.ts:75", "has": "addToBatch"}]` |  |  |  |  |  |  |  |
| Error reporting | funzionalità |  | Mobile app |  | Catches the errors of the app and reports them. | app/utils/error_handling.ts, app/utils/sentry.ts | `[{"at": "app/utils/error_handling.ts:35", "has": "setGlobalHandler"}]` |  |  |  |  |  |  |  |
| Upload manager | funzionalità |  | Mobile app |  | Uploads the files of a draft and keeps their progress. | app/managers/draft_upload_manager, app/utils/file | `[{"at": "app/managers/draft_upload_manager/index.ts:39", "has": "prepareUpload"}]` |  |  |  |  |  |  |  |
| Apps and dialogs | funzionalità |  | Mobile app |  | Holds the bindings of the Apps plugin and the interactive dialogs the server opens. | app/managers/apps_manager.ts, app/managers/integrations_manager.ts | `[{"at": "app/managers/integrations_manager.ts:87", "has": "setDialog"}]` |  |  |  |  |  |  |  |
| Session attributes | funzionalità |  | Mobile app |  | Collects the device and network attributes a server's access policies ask for and adds them to the requests. | app/managers/session_attributes_manager, app/actions/remote/session_attributes.ts | `[{"at": "app/managers/session_attributes_manager/index.ts:55", "has": "syncStaticValues"}]` |  |  |  |  |  |  |  |
| Interface state | funzionalità |  | Mobile app |  | The in-memory stores, hooks, contexts, queries and texts shared by the screens. | app/store, app/hooks, app/context, app/queries, app/helpers, app/i18n, app/constants, app/utils, app/keyboard, types | `[{"at": "app/store/navigation_store.ts:1", "has": "Copyright"}]` |  |  |  |  |  |  |  |
| File cache | filesystem |  | Mobile app | Android phone, iPhone, iPad | The files and images downloaded from a server, in the cache folder of the app. | app/utils/file/index.ts | `[{"at": "app/utils/file/index.ts:443", "has": "Paths.cache.uri"}]` |  |  |  |  |  |  |  |
| App logs | filesystem |  | Mobile app | Android phone, iPhone, iPad | Up to five log files that the app writes and the user can attach to a report. | index.tsx, app/utils/log.ts | `[{"at": "index.tsx:25", "has": "TurboLogger.configure"}]` |  |  |  |  |  |  |  |
| Sign-in | funzionalità |  | Mobile app |  | The screens that add a server and open a session. | app/screens/server, app/screens/login, app/screens/sso, app/screens/mfa, app/screens/forgot_password, app/screens/onboarding | `[{"at": "app/routes/(unauthenticated)/_layout.tsx:50", "has": "Screens.SERVER"}]` |  |  |  |  |  |  |  |
| Onboarding | schermata |  | Sign-in | Android phone, iPhone, iPad | The introduction shown once when the build enables it. | app/screens/onboarding, app/routes/(unauthenticated)/onboarding.tsx | `[{"at": "app/routes/(unauthenticated)/onboarding.tsx:8", "has": "@screens/onboarding"}]` |  |  |  |  |  |  |  |
| Connect to a server | schermata |  | Sign-in | Android phone, iPhone, iPad | Asks the address and the display name of a server, and its pre-shared secret. | app/screens/server, app/routes/(unauthenticated)/server.tsx | `[{"at": "app/routes/(unauthenticated)/server.tsx:10", "has": "@screens/server"}]` |  |  |  |  |  |  |  |
| Log In to Your Account | schermata |  | Sign-in | Android phone, iPhone, iPad | The form with user and password and the single sign-on buttons. | app/screens/login, app/routes/(unauthenticated)/login.tsx | `[{"at": "app/routes/(unauthenticated)/login.tsx:11", "has": "@screens/login"}]` |  |  |  |  |  |  |  |
| Single sign-on | schermata |  | Sign-in | Android phone, iPhone, iPad | Opens the identity provider and waits for its redirect. | app/screens/sso, app/routes/(unauthenticated)/sso.tsx | `[{"at": "app/routes/(unauthenticated)/sso.tsx:12", "has": "@screens/sso"}]` |  |  |  |  |  |  |  |
| Multi-factor authentication | schermata |  | Sign-in | Android phone, iPhone, iPad | Asks the code of the second factor. | app/screens/mfa, app/routes/(unauthenticated)/mfa.tsx | `[{"at": "app/routes/(unauthenticated)/mfa.tsx:9", "has": "@screens/mfa"}]` |  |  |  |  |  |  |  |
| Reset Your Password | schermata |  | Sign-in | Android phone, iPhone, iPad | Asks the email to which the server sends the reset link. | app/screens/forgot_password, app/routes/(unauthenticated)/forgot_password.tsx | `[{"at": "app/routes/(unauthenticated)/forgot_password.tsx:9", "has": "@screens/forgot_password"}]` |  |  |  |  |  |  |  |
| Home | funzionalità |  | Mobile app |  | The five tabs and the screens for servers and teams. | app/screens/home, app/routes/(authenticated)/(home) | `[{"at": "app/routes/(authenticated)/(home)/_layout.tsx:40", "has": "title: 'Home'"}]` |  |  |  |  |  |  |  |
| Channel list | schermata |  | Home | Android phone, iPhone, iPad | The Home tab: servers, teams, categories and channels. | app/screens/home/channel_list, app/components/team_sidebar, app/routes/(authenticated)/(home)/channel_list.tsx | `[{"at": "app/routes/(authenticated)/(home)/channel_list.tsx:7", "has": "@screens/home/channel_list"}]` |  |  |  |  |  |  |  |
| Search | schermata |  | Home | Android phone, iPhone, iPad | Searches messages and files of a team or of all teams. | app/screens/home/search, app/routes/(authenticated)/(home)/search.tsx | `[{"at": "app/routes/(authenticated)/(home)/search.tsx:6", "has": "@screens/home/search"}]` |  |  |  |  |  |  |  |
| Recent Mentions | schermata |  | Home | Android phone, iPhone, iPad | The messages that mention the user. | app/screens/home/recent_mentions, app/routes/(authenticated)/(home)/mentions.tsx | `[{"at": "app/routes/(authenticated)/(home)/mentions.tsx:6", "has": "recent_mentions"}]` |  |  |  |  |  |  |  |
| Saved Messages | schermata |  | Home | Android phone, iPhone, iPad | The messages the user saved. | app/screens/home/saved_messages, app/routes/(authenticated)/(home)/saved_messages.tsx | `[{"at": "app/routes/(authenticated)/(home)/saved_messages.tsx:6", "has": "saved_messages"}]` |  |  |  |  |  |  |  |
| Account | schermata |  | Home | Android phone, iPhone, iPad | The user's presence, status, profile, settings and log out. | app/screens/home/account, app/routes/(authenticated)/(home)/account.tsx | `[{"at": "app/routes/(authenticated)/(home)/account.tsx:6", "has": "@screens/home/account"}]` |  |  |  |  |  |  |  |
| Select a team | schermata |  | Home | Android phone, iPhone, iPad | Shown to a user without a team, with the teams to join. | app/screens/select_team, app/routes/(authenticated)/select_team.tsx | `[{"at": "app/routes/(authenticated)/select_team.tsx:5", "has": "@screens/select_team"}]` |  |  |  |  |  |  |  |
| Join Another Team | schermata |  | Home | Android phone, iPhone, iPad | The other teams the user can join. | app/screens/join_team, app/routes/(modals)/join_team.tsx | `[{"at": "app/routes/(modals)/join_team.tsx:21", "has": "Join Another Team"}]` |  |  |  |  |  |  |  |
| Invite | schermata |  | Home | Android phone, iPhone, iPad | Invites people and guests to the team. | app/screens/invite, app/routes/(modals)/invite.tsx | `[{"at": "app/routes/(modals)/invite.tsx:8", "has": "@screens/invite"}]` |  |  |  |  |  |  |  |
| Edit Server | schermata |  | Home | Android phone, iPhone, iPad | Changes the display name and the secret of a server. | app/screens/edit_server, app/routes/(modals)/edit_server.tsx | `[{"at": "app/routes/(modals)/edit_server.tsx:22", "has": "Edit Server"}]` |  |  |  |  |  |  |  |
| Data erased | schermata |  | Home | Android phone, iPhone, iPad | Says that the local data of a server was wiped and lets the user reconnect. | app/screens/data_erased, app/routes/(authenticated)/data_erased.tsx | `[{"at": "app/routes/(authenticated)/data_erased.tsx:4", "has": "@screens/data_erased"}]` |  |  |  |  |  |  |  |
| Terms of Service | schermata |  | Home | Android phone, iPhone, iPad | The terms of the server to accept or decline. | app/screens/terms_of_service, app/routes/(bottom_sheet)/terms_of_service.tsx | `[{"at": "app/routes/(bottom_sheet)/terms_of_service.tsx:7", "has": "@screens/terms_of_service"}]` |  |  |  |  |  |  |  |
| Channels | funzionalità |  | Mobile app |  | The screens of a channel, of its settings and of finding or making one. | app/screens/channel, app/screens/channel_info, app/components/channel_actions, app/components/channel_bookmarks | `[{"at": "app/routes/(authenticated)/channel.tsx:4", "has": "@screens/channel"}]` |  |  |  |  |  |  |  |
| Channel | schermata |  | Channels | Android phone, iPhone, iPad | The messages of a channel, with its header, its bookmarks and the composer. | app/screens/channel, app/components/channel_bookmarks, app/routes/(authenticated)/channel.tsx | `[{"at": "app/routes/(authenticated)/channel.tsx:4", "has": "@screens/channel"}]` |  |  |  |  |  |  |  |
| Find Channels | schermata |  | Channels | Android phone, iPhone, iPad | Switches to a channel or a person by name. | app/screens/find_channels, app/routes/(modals)/find_channels.tsx | `[{"at": "app/routes/(modals)/find_channels.tsx:21", "has": "Find Channels"}]` |  |  |  |  |  |  |  |
| Browse channels | schermata |  | Channels | Android phone, iPhone, iPad | The public, archived and shared channels of the team. | app/screens/browse_channels, app/routes/(modals)/(browse_channels)/index.tsx | `[{"at": "app/routes/(modals)/(browse_channels)/index.tsx:19", "has": "Browse channels"}]` |  |  |  |  |  |  |  |
| New channel | schermata |  | Channels | Android phone, iPhone, iPad | Creates a channel or edits its name, purpose and header. | app/screens/create_or_edit_channel, app/routes/(modals)/create_or_edit_channel.tsx | `[{"at": "app/routes/(modals)/create_or_edit_channel.tsx:20", "has": "New channel"}]` |  |  |  |  |  |  |  |
| Create Direct Message | schermata |  | Channels | Android phone, iPhone, iPad | Starts a direct or a group message. | app/screens/create_direct_message, app/routes/(modals)/create_direct_message.tsx | `[{"at": "app/routes/(modals)/create_direct_message.tsx:18", "has": "Create Direct Message"}]` |  |  |  |  |  |  |  |
| Channel info | schermata |  | Channels | Android phone, iPhone, iPad | What the user can see and change of a channel. | app/screens/channel_info, app/components/channel_actions, app/routes/(modals)/(channel_info)/index.tsx | `[{"at": "app/routes/(modals)/(channel_info)/index.tsx:9", "has": "@screens/channel_info"}]` |  |  |  |  |  |  |  |
| Add members | schermata |  | Channels | Android phone, iPhone, iPad | Adds people to the channel. | app/screens/channel_add_members, app/routes/(modals)/(channel_info)/channel_add_members.tsx | `[{"at": "app/routes/(modals)/(channel_info)/channel_add_members.tsx:30", "has": "Add members"}]` |  |  |  |  |  |  |  |
| Members | schermata |  | Channels | Android phone, iPhone, iPad | The members of the channel and their roles. | app/screens/manage_channel_members, app/routes/(modals)/(channel_info)/manage_channel_members.tsx | `[{"at": "app/routes/(modals)/(channel_info)/manage_channel_members.tsx:27", "has": "Members"}]` |  |  |  |  |  |  |  |
| Files | schermata |  | Channels | Android phone, iPhone, iPad | The files posted in the channel. | app/screens/channel_files, app/routes/(modals)/(channel_info)/channel_files.tsx | `[{"at": "app/routes/(modals)/(channel_info)/channel_files.tsx:27", "has": "Files"}]` |  |  |  |  |  |  |  |
| Pinned Messages | schermata |  | Channels | Android phone, iPhone, iPad | The pinned messages of the channel. | app/screens/pinned_messages, app/routes/(modals)/(channel_info)/pinned_messages.tsx | `[{"at": "app/routes/(modals)/(channel_info)/pinned_messages.tsx:27", "has": "Pinned Messages"}]` |  |  |  |  |  |  |  |
| Mobile Notifications | schermata |  | Channels | Android phone, iPhone, iPad | The notification preferences of one channel. | app/screens/channel_notification_preferences, app/routes/(modals)/(channel_info)/channel_notification_preferences.tsx | `[{"at": "app/routes/(modals)/(channel_info)/channel_notification_preferences.tsx:27", "has": "Mobile Notifications"}]` |  |  |  |  |  |  |  |
| Channel Settings | schermata |  | Channels | Android phone, iPhone, iPad | Conversion, archiving and configuration of the channel. | app/screens/channel_settings, app/routes/(modals)/(channel_info)/channel_settings.tsx | `[{"at": "app/routes/(modals)/(channel_info)/channel_settings.tsx:29", "has": "Channel Settings"}]` |  |  |  |  |  |  |  |
| Configuration | schermata |  | Channels | Android phone, iPhone, iPad | Translation and sharing of the channel. | app/screens/channel_configuration, app/routes/(modals)/(channel_info)/channel_configuration.tsx | `[{"at": "app/routes/(modals)/(channel_info)/channel_configuration.tsx:27", "has": "Configuration"}]` |  |  |  |  |  |  |  |
| Share with connected workspaces | schermata |  | Channels | Android phone, iPhone, iPad | Shares the channel with other Mattermost workspaces. | app/screens/channel_share, app/routes/(modals)/(channel_info)/channel_share.tsx | `[{"at": "app/routes/(modals)/(channel_info)/channel_share.tsx:29", "has": "Share with connected workspaces"}]` |  |  |  |  |  |  |  |
| Convert to Private Channel | schermata |  | Channels | Android phone, iPhone, iPad | Turns a group message into a private channel, with the choice of the team. | app/screens/convert_gm_to_channel, app/routes/(modals)/(channel_info)/convert_gm_to_channel.tsx | `[{"at": "app/routes/(modals)/(channel_info)/convert_gm_to_channel.tsx:23", "has": "Convert to Private Channel"}]` |  |  |  |  |  |  |  |
| Add a bookmark | schermata |  | Channels | Android phone, iPhone, iPad | Adds or edits a link or a file bookmark of the channel. | app/screens/channel_bookmark, app/routes/(modals)/channel_bookmark.tsx | `[{"at": "app/routes/(modals)/channel_bookmark.tsx:20", "has": "Add a bookmark"}]` |  |  |  |  |  |  |  |
| Messages | funzionalità |  | Mobile app |  | Writing, reading and acting on messages. | app/components/post_draft, app/components/post_list, app/screens/thread, app/screens/gallery | `[{"at": "app/components/post_draft/index.ts:39", "has": "queryDraft("}]` |  |  |  |  |  |  |  |
| Message composer | schermata |  | Messages | Android phone, iPhone, iPad | Writes a message with files, mentions, priority and schedule, inside a channel or a thread. | app/components/post_draft, app/components/autocomplete, app/hooks/handle_send_message.ts | `[{"at": "app/components/post_draft/send_button/send_button.tsx:97", "has": "onPress="}]` |  |  |  |  |  |  |  |
| Message list | schermata |  | Messages | Android phone, iPhone, iPad | Shows messages with their content, reactions and acknowledgements, inside every list. | app/components/post_list, app/components/markdown, app/components/block_renderer | `[{"at": "app/components/post_list/post/post.tsx:473", "has": "onPress={handlePress}"}]` |  |  |  |  |  |  |  |
| Thread | schermata |  | Messages | Android phone, iPhone, iPad | The replies to a message. | app/screens/thread, app/routes/(authenticated)/thread.tsx | `[{"at": "app/routes/(authenticated)/thread.tsx:20", "has": "Thread"}]` |  |  |  |  |  |  |  |
| Threads | schermata |  | Messages | Android phone, iPhone, iPad | The threads the user follows. | app/screens/global_threads, app/routes/(authenticated)/global_threads.tsx | `[{"at": "app/routes/(authenticated)/global_threads.tsx:4", "has": "@screens/global_threads"}]` |  |  |  |  |  |  |  |
| Thread options | schermata |  | Messages | Android phone, iPhone, iPad | The actions on a thread. | app/screens/thread_options, app/routes/(bottom_sheet)/thread_options.tsx | `[{"at": "app/routes/(bottom_sheet)/thread_options.tsx:5", "has": "@screens/thread_options"}]` |  |  |  |  |  |  |  |
| Drafts | schermata |  | Messages | Android phone, iPhone, iPad | The drafts and the scheduled messages. | app/screens/global_drafts, app/components/draft_scheduled_post, app/routes/(authenticated)/global_drafts.tsx | `[{"at": "app/routes/(authenticated)/global_drafts.tsx:5", "has": "@screens/global_drafts"}]` |  |  |  |  |  |  |  |
| Draft options | schermata |  | Messages | Android phone, iPhone, iPad | The actions on a draft or a scheduled message. | app/screens/draft_scheduled_post_options, app/routes/(bottom_sheet)/draft_scheduled_post_options.tsx | `[{"at": "app/routes/(bottom_sheet)/draft_scheduled_post_options.tsx:5", "has": "draft_scheduled_post_options"}]` |  |  |  |  |  |  |  |
| Schedule draft | schermata |  | Messages | Android phone, iPhone, iPad | Chooses when a message is sent. | app/screens/scheduled_post_options, app/routes/(bottom_sheet)/scheduled_post_options.tsx | `[{"at": "app/routes/(bottom_sheet)/scheduled_post_options.tsx:5", "has": "scheduled_post_options"}]` |  |  |  |  |  |  |  |
| Change Schedule | schermata |  | Messages | Android phone, iPhone, iPad | Changes the time of a scheduled message. | app/screens/reschedule_draft, app/routes/(modals)/reschedule_draft.tsx | `[{"at": "app/routes/(modals)/reschedule_draft.tsx:20", "has": "Change Schedule"}]` |  |  |  |  |  |  |  |
| Message priority | schermata |  | Messages | Android phone, iPhone, iPad | Sets the priority of a message and asks acknowledgement. | app/screens/post_priority_picker, app/routes/(bottom_sheet)/post_priority_picker.tsx | `[{"at": "app/routes/(bottom_sheet)/post_priority_picker.tsx:5", "has": "post_priority_picker"}]` |  |  |  |  |  |  |  |
| Message options | schermata |  | Messages | Android phone, iPhone, iPad | The actions on a message: react, reply, save, pin, edit, delete, translate. | app/screens/post_options, app/components/common_post_options, app/routes/(bottom_sheet)/post_options.tsx | `[{"at": "app/routes/(bottom_sheet)/post_options.tsx:5", "has": "@screens/post_options"}]` |  |  |  |  |  |  |  |
| Editing Message | schermata |  | Messages | Android phone, iPhone, iPad | Edits a message and its files. | app/screens/edit_post, app/routes/(modals)/edit_post.tsx | `[{"at": "app/routes/(modals)/edit_post.tsx:20", "has": "Editing Message"}]` |  |  |  |  |  |  |  |
| Reactions | schermata |  | Messages | Android phone, iPhone, iPad | Who reacted to a message and how. | app/screens/reactions, app/routes/(bottom_sheet)/reactions.tsx | `[{"at": "app/routes/(bottom_sheet)/reactions.tsx:5", "has": "@screens/reactions"}]` |  |  |  |  |  |  |  |
| Emoji picker | schermata |  | Messages | Android phone, iPhone, iPad | Chooses a system or a custom emoji. | app/screens/emoji_picker, app/routes/(bottom_sheet)/emoji_picker.tsx | `[{"at": "app/routes/(bottom_sheet)/emoji_picker.tsx:5", "has": "@screens/emoji_picker"}]` |  |  |  |  |  |  |  |
| Permalink | schermata |  | Messages | Android phone, iPhone, iPad | A message shown with those around it, from a link. | app/screens/permalink, app/routes/(authenticated)/permalink.tsx | `[{"at": "app/routes/(authenticated)/permalink.tsx:8", "has": "@screens/permalink"}]` |  |  |  |  |  |  |  |
| Gallery | schermata |  | Messages | Android phone, iPhone, iPad | Images, videos and documents of a message, to see, save or share. | app/screens/gallery, app/utils/gallery, app/routes/(bottom_sheet)/gallery.tsx | `[{"at": "app/routes/(bottom_sheet)/gallery.tsx:10", "has": "@screens/gallery"}]` |  |  |  |  |  |  |  |
| PDF viewer | schermata |  | Messages | Android phone, iPhone, iPad | A PDF shown without leaving the app. | app/screens/pdf_viewer, app/routes/(modals)/pdf_viewer.tsx | `[{"at": "app/routes/(modals)/pdf_viewer.tsx:8", "has": "@screens/pdf_viewer"}]` |  |  |  |  |  |  |  |
| Code, formula and table views | schermata |  | Messages | Android phone, iPhone, iPad | Full-screen views of a code block, a LaTeX formula, a table or a scrollable block of a message. | app/screens/code, app/screens/latex, app/screens/table, app/screens/mm_blocks_content | `[{"at": "app/routes/(authenticated)/code.tsx:6", "has": "@screens/code"}]` |  |  |  |  |  |  |  |
| Show Translation | schermata |  | Messages | Android phone, iPhone, iPad | The original and the translated text of a message. | app/screens/show_translation, app/routes/(authenticated)/show_translation.tsx | `[{"at": "app/routes/(authenticated)/show_translation.tsx:23", "has": "Show Translation"}]` |  |  |  |  |  |  |  |
| Interactive dialog | schermata |  | Messages | Android phone, iPhone, iPad | The form that an integration opens. | app/screens/dialog_router, app/routes/(modals)/dialog_router.tsx | `[{"at": "app/routes/(modals)/dialog_router.tsx:11", "has": "@screens/dialog_router"}]` |  |  |  |  |  |  |  |
| Apps form | schermata |  | Messages | Android phone, iPhone, iPad | The form of an app of the Apps plugin. | app/screens/apps_form, app/routes/(modals)/apps_form.tsx | `[{"at": "app/routes/(modals)/apps_form.tsx:7", "has": "@screens/apps_form"}]` |  |  |  |  |  |  |  |
| Integration selector | schermata |  | Messages | Android phone, iPhone, iPad | Chooses the value of a form field: a user, a channel or an option. | app/screens/integration_selector, app/routes/(modals)/integration_selector.tsx | `[{"at": "app/routes/(modals)/integration_selector.tsx:9", "has": "@screens/integration_selector"}]` |  |  |  |  |  |  |  |
| Attachment options | schermata |  | Messages | Android phone, iPhone, iPad | Chooses a photo, a file, the camera or the app logs to attach. | app/screens/attachment_options, app/utils/file/file_picker | `[{"at": "app/screens/attachment_options/attachment_options.tsx:139", "has": "getLogPaths"}]` |  |  |  |  |  |  |  |
| User profile | schermata |  | Messages | Android phone, iPhone, iPad | The profile of a person, with direct message and channel role. | app/screens/user_profile, app/routes/(bottom_sheet)/user_profile.tsx | `[{"at": "app/routes/(bottom_sheet)/user_profile.tsx:5", "has": "@screens/user_profile"}]` |  |  |  |  |  |  |  |
| Profile and settings | funzionalità |  | Mobile app |  | The user's profile, status and preferences. | app/screens/settings, app/screens/edit_profile, app/screens/custom_status | `[{"at": "app/routes/(modals)/(settings)/index.tsx:18", "has": "Settings"}]` |  |  |  |  |  |  |  |
| Your Profile | schermata |  | Profile and settings | Android phone, iPhone, iPad | Edits name, picture and custom attributes. | app/screens/edit_profile, app/routes/(modals)/edit_profile.tsx | `[{"at": "app/routes/(modals)/edit_profile.tsx:18", "has": "Your Profile"}]` |  |  |  |  |  |  |  |
| Set a custom status | schermata |  | Profile and settings | Android phone, iPhone, iPad | Sets the custom status and when it clears. | app/screens/custom_status, app/screens/custom_status_clear_after, app/routes/(modals)/(custom_status) | `[{"at": "app/routes/(modals)/(custom_status)/index.tsx:18", "has": "Set a custom status"}]` |  |  |  |  |  |  |  |
| Settings | schermata |  | Profile and settings | Android phone, iPhone, iPad | The entry to the settings. | app/screens/settings/settings.tsx, app/routes/(modals)/(settings)/index.tsx | `[{"at": "app/routes/(modals)/(settings)/index.tsx:9", "has": "@screens/settings"}]` |  |  |  |  |  |  |  |
| Notification settings | schermata |  | Profile and settings | Android phone, iPhone, iPad | Mentions, push, call, email and automatic replies. | app/screens/settings/notifications, app/screens/settings/notification_mention, app/screens/settings/notification_push, app/screens/settings/notification_call, app/screens/settings/notification_email, app/screens/settings/notification_auto_responder | `[{"at": "app/routes/(modals)/(settings)/settings_notification.tsx:17", "has": "Notifications"}]` |  |  |  |  |  |  |  |
| Display | schermata |  | Profile and settings | Android phone, iPhone, iPad | Theme, clock, timezone and collapsed reply threads. | app/screens/settings/display, app/screens/settings/display_theme, app/screens/settings/display_clock, app/screens/settings/display_timezone, app/screens/settings/display_timezone_select, app/screens/settings/display_crt | `[{"at": "app/routes/(modals)/(settings)/settings_display.tsx:17", "has": "Display"}]` |  |  |  |  |  |  |  |
| Advanced Settings | schermata |  | Profile and settings | Android phone, iPhone, iPad | Deletes the local files of a server and, on development builds, opens the component library. | app/screens/settings/advanced, app/screens/component_library, app/routes/(modals)/(settings)/settings_advanced.tsx | `[{"at": "app/routes/(modals)/(settings)/settings_advanced.tsx:17", "has": "Advanced Settings"}]` |  |  |  |  |  |  |  |
| About | schermata |  | Profile and settings | Android phone, iPhone, iPad | Versions and licences of the app and of the server. | app/screens/settings/about, app/routes/(modals)/(settings)/about.tsx | `[{"at": "app/routes/(modals)/(settings)/about.tsx:7", "has": "@screens/settings/about"}]` |  |  |  |  |  |  |  |
| Report a problem | schermata |  | Profile and settings | Android phone, iPhone, iPad | Sends the metadata and the logs of the app by mail, link or share sheet. | app/screens/report_a_problem, app/utils/share_logs.ts, app/routes/(modals)/(settings)/report_problem.tsx | `[{"at": "app/routes/(modals)/(settings)/report_problem.tsx:7", "has": "@screens/report_a_problem"}]` |  |  |  |  |  |  |  |
| Overlays | schermata |  | Mobile app | Android phone, iPhone, iPad | What appears over any screen: in-app notification, snack bar, watermark, review and feedback prompts, bottom sheets. | app/screens/in_app_notification, app/screens/snack_bar, app/screens/watermark, app/screens/review_app, app/screens/share_feedback, app/screens/bottom_sheet | `[{"at": "app/routes/_layout.tsx:222", "has": "InAppNotificationContainer"}]` |  |  |  |  |  |  |  |
| Calls | funzionalità |  | Mobile app |  | Voice calls in a channel, with screen sharing seen, reactions, recording and captions. | app/products/calls, app/init/calls_native.ts | `[{"at": "app/products/calls/actions/calls.ts:212", "has": "export const joinCall"}]` |  |  |  |  |  |  |  |
| Call | schermata |  | Calls | Android phone, iPhone, iPad | The call in progress. | app/products/calls/screens/call_screen, app/routes/(authenticated)/call.tsx | `[{"at": "app/routes/(authenticated)/call.tsx:27", "has": "Call"}]` |  |  |  |  |  |  |  |
| Call participants | schermata |  | Calls | Android phone, iPhone, iPad | Who is in the call. | app/products/calls/screens/participants_list, app/routes/(bottom_sheet)/call_participants.tsx | `[{"at": "app/routes/(bottom_sheet)/call_participants.tsx:4", "has": "participants_list"}]` |  |  |  |  |  |  |  |
| Host controls | schermata |  | Calls | Android phone, iPhone, iPad | What the host can do to a participant. | app/products/calls/screens/host_controls, app/routes/(bottom_sheet)/call_host_controls.tsx | `[{"at": "app/routes/(bottom_sheet)/call_host_controls.tsx:4", "has": "host_controls"}]` |  |  |  |  |  |  |  |
| Call banners | schermata |  | Calls | Android phone, iPhone, iPad | Join banner, incoming call and bar of the current call, and the start button in a channel. | app/products/calls/components | `[{"at": "app/products/calls/components/join_call_banner/join_call_banner.tsx:162", "has": "joinCallAndOpenCallScreen"}]` |  |  |  |  |  |  |  |
| Call connection | funzionalità |  | Calls |  | Opens the media connection, with LiveKit or with the Calls plugin's own WebRTC server. | app/products/calls/connection, app/init/calls_native.ts, app/products/calls/native_call.ts | `[{"at": "app/products/calls/connection/index.ts:25", "has": "newLiveKitConnection"}]` |  |  |  |  |  |  |  |
| Playbooks | funzionalità |  | Mobile app |  | The checklists of the Playbooks plugin. | app/products/playbooks | `[{"at": "app/products/playbooks/constants/plugin.ts:4", "has": "playbooks"}]` |  |  |  |  |  |  |  |
| Playbook checklists | schermata |  | Playbooks | Android phone, iPhone, iPad | The checklists of a channel and those in which the user takes part. | app/products/playbooks/screens/playbooks_runs, app/products/playbooks/screens/participant_playbooks, app/routes/(authenticated)/playbook_runs.tsx | `[{"at": "app/routes/(authenticated)/playbook_runs.tsx:28", "has": "Playbook checklists"}]` |  |  |  |  |  |  |  |
| Playbook checklist | schermata |  | Playbooks | Android phone, iPhone, iPad | One checklist: owner, participants, attributes and tasks to check, edit, assign and date. | app/products/playbooks/screens/playbook_run, app/products/playbooks/screens/edit_command, app/products/playbooks/screens/select_user, app/products/playbooks/screens/select_date, app/routes/(authenticated)/playbook_run.tsx | `[{"at": "app/routes/(authenticated)/playbook_run.tsx:24", "has": "Playbook checklist"}]` |  |  |  |  |  |  |  |
| New checklist | schermata |  | Playbooks | Android phone, iPhone, iPad | Chooses a playbook and starts a run, or makes a quick checklist. | app/products/playbooks/screens/select_playbook, app/products/playbooks/screens/start_a_run, app/products/playbooks/screens/create_quick_checklist | `[{"at": "app/routes/(authenticated)/playbooks_select_playbook.tsx:28", "has": "New"}]` |  |  |  |  |  |  |  |
| Post update | schermata |  | Playbooks | Android phone, iPhone, iPad | Posts a status update of a checklist. | app/products/playbooks/screens/post_update, app/routes/(authenticated)/playbook_post_update.tsx | `[{"at": "app/routes/(authenticated)/playbook_post_update.tsx:23", "has": "Post update"}]` |  |  |  |  |  |  |  |
| Agents | funzionalità |  | Mobile app |  | The AI agents of the Agents plugin. | app/products/agents | `[{"at": "app/products/agents/constants/plugin.ts:4", "has": "mattermost-ai"}]` |  |  |  |  |  |  |  |
| Agent chat | schermata |  | Agents | Android phone, iPhone, iPad | A conversation with an agent. | app/products/agents/screens/agent_chat, app/products/agents/screens/agent_selector, app/routes/(authenticated)/agent_chat.tsx | `[{"at": "app/routes/(authenticated)/agent_chat.tsx:4", "has": "agent_chat"}]` |  |  |  |  |  |  |  |
| Agent chat history | schermata |  | Agents | Android phone, iPhone, iPad | The past conversations with the agents. | app/products/agents/screens/agent_threads_list, app/routes/(authenticated)/agent_threads_list.tsx | `[{"at": "app/routes/(authenticated)/agent_threads_list.tsx:4", "has": "agent_threads_list"}]` |  |  |  |  |  |  |  |
| Rewrite options | schermata |  | Agents | Android phone, iPhone, iPad | Asks an agent to rewrite a message. | app/products/agents/screens/rewrite_options, app/products/agents/hooks/use_rewrite.ts, app/routes/(bottom_sheet)/agents_rewrite_options.tsx | `[{"at": "app/routes/(bottom_sheet)/agents_rewrite_options.tsx:4", "has": "rewrite_options"}]` |  |  |  |  |  |  |  |
| Agent post | schermata |  | Agents | Android phone, iPhone, iPad | The streamed answer of an agent, its tools to approve, and the channel summary. | app/products/agents/components, app/products/agents/store | `[{"at": "app/products/agents/components/agent_post/agent_post_new.tsx:296", "has": "stopGeneration("}]` |  |  |  |  |  |  |  |
| Boards | funzionalità |  | Mobile app |  | The local model of board views; no screen of the app uses it yet. | app/products/boards | `[{"at": "app/products/boards/constants/database.ts:5", "has": "BoardView"}]` |  |  |  |  |  |  |  |
| App database | database |  | Mattermost Mobile | Android phone, iPhone, iPad | The SQLite database of the servers added and of the settings of the device. | app/database/schema/app, app/database/models/app | `[{"at": "app/database/schema/app/index.ts:10", "has": "appSchema("}]` |  |  |  |  |  |  |  |
| Server | entità |  | App database | App database | A server the user added: address, name, database path and persistence flag. | store:App database/Servers, app/database/schema/app/table_schemas/servers.ts | `[{"at": "app/constants/database.ts:10", "has": "'Servers'"}]` |  |  |  |  |  |  |  |
| Global setting | entità |  | App database | App database | A setting of the device: push tokens, last viewed channel, audit queue, review prompts. | store:App database/Global, app/database/schema/app/table_schemas/global.ts | `[{"at": "app/constants/database.ts:9", "has": "'Global'"}]` |  |  |  |  |  |  |  |
| App info | entità |  | App database | App database | The version and build of the app that wrote the database. | store:App database/Info, app/database/schema/app/table_schemas/info.ts | `[{"at": "app/constants/database.ts:8", "has": "'Info'"}]` |  |  |  |  |  |  |  |
| Server database | database |  | Mattermost Mobile | Android phone, iPhone, iPad | One SQLite database per server with the local copy of its data; in memory for a zero-persistence server. | app/database/schema/server, app/database/models/server | `[{"at": "app/database/schema/server/index.ts:52", "has": "version: 24"}]` |  |  |  |  |  |  |  |
| Post | entità |  | Server database | Server database | A message and the ranges of messages loaded per channel and per thread. | store:Server database/Post, store:Server database/PostsInChannel, store:Server database/PostsInThread, app/database/schema/server/table_schemas/post.ts | `[{"at": "app/constants/database.ts:32", "has": "'Post'"}]` |  |  |  |  |  |  |  |
| Thread record | entità |  | Server database | Server database | A followed thread, its participants and the synchronised ranges. | store:Server database/Thread, store:Server database/ThreadsInTeam, store:Server database/ThreadParticipant, store:Server database/TeamThreadsSync, app/database/schema/server/table_schemas/thread.ts | `[{"at": "app/constants/database.ts:46", "has": "'Thread'"}]` |  |  |  |  |  |  |  |
| Channel record | entità |  | Server database | Server database | A channel with its details, the user's own state in it and its members. | store:Server database/Channel, store:Server database/ChannelInfo, store:Server database/MyChannel, store:Server database/MyChannelSettings, store:Server database/ChannelMembership, app/database/schema/server/table_schemas/channel.ts | `[{"at": "app/constants/database.ts:15", "has": "'Channel'"}]` |  |  |  |  |  |  |  |
| Channel category | entità |  | Server database | Server database | A category of the sidebar and its channels. | store:Server database/Category, store:Server database/CategoryChannel, app/database/schema/server/table_schemas/category.ts | `[{"at": "app/constants/database.ts:13", "has": "'Category'"}]` |  |  |  |  |  |  |  |
| Channel bookmark | entità |  | Server database | Server database | A link or a file kept at the top of a channel. | store:Server database/ChannelBookmark, app/database/schema/server/table_schemas/channel_bookmark.ts | `[{"at": "app/constants/database.ts:16", "has": "'ChannelBookmark'"}]` |  |  |  |  |  |  |  |
| Team | entità |  | Server database | Server database | A team, the user's membership, its history of channels and searches. | store:Server database/Team, store:Server database/MyTeam, store:Server database/TeamMembership, store:Server database/TeamChannelHistory, store:Server database/TeamSearchHistory, app/database/schema/server/table_schemas/team.ts | `[{"at": "app/constants/database.ts:42", "has": "'Team'"}]` |  |  |  |  |  |  |  |
| User record | entità |  | Server database | Server database | A person of the server. | store:Server database/User, app/database/schema/server/table_schemas/user.ts | `[{"at": "app/constants/database.ts:50", "has": "'User'"}]` |  |  |  |  |  |  |  |
| Custom profile attribute | entità |  | Server database | Server database | A custom field of the profiles and its values. | store:Server database/CustomProfileField, store:Server database/CustomProfileAttribute, app/database/schema/server/table_schemas/custom_profile_attribute.ts | `[{"at": "app/constants/database.ts:22", "has": "'CustomProfileAttribute'"}]` |  |  |  |  |  |  |  |
| Property | entità |  | Server database | Server database | An attribute field of channels or of the system and its values, such as a classification. | store:Server database/PropertyField, store:Server database/PropertyValue, app/database/schema/server/table_schemas/property_field.ts | `[{"at": "app/constants/database.ts:36", "has": "'PropertyField'"}]` |  |  |  |  |  |  |  |
| Group | entità |  | Server database | Server database | A group of users and its links to members, teams and channels. | store:Server database/Group, store:Server database/GroupMembership, store:Server database/GroupTeam, store:Server database/GroupChannel, app/database/schema/server/table_schemas/group.ts | `[{"at": "app/constants/database.ts:25", "has": "'Group'"}]` |  |  |  |  |  |  |  |
| Role | entità |  | Server database | Server database | A role and its permissions. | store:Server database/Role, app/database/schema/server/table_schemas/role.ts | `[{"at": "app/constants/database.ts:39", "has": "'Role'"}]` |  |  |  |  |  |  |  |
| Preference | entità |  | Server database | Server database | A preference of the user, saved messages and themes included. | store:Server database/Preference, app/database/schema/server/table_schemas/preference.ts | `[{"at": "app/constants/database.ts:35", "has": "'Preference'"}]` |  |  |  |  |  |  |  |
| Reaction | entità |  | Server database | Server database | An emoji a person put on a message. | store:Server database/Reaction, app/database/schema/server/table_schemas/reaction.ts | `[{"at": "app/constants/database.ts:38", "has": "'Reaction'"}]` |  |  |  |  |  |  |  |
| Custom emoji | entità |  | Server database | Server database | An emoji of the server. | store:Server database/CustomEmoji, app/database/schema/server/table_schemas/custom_emoji.ts | `[{"at": "app/constants/database.ts:20", "has": "'CustomEmoji'"}]` |  |  |  |  |  |  |  |
| File record | entità |  | Server database | Server database | A file attached to a message. | store:Server database/File, app/database/schema/server/table_schemas/file.ts | `[{"at": "app/constants/database.ts:24", "has": "'File'"}]` |  |  |  |  |  |  |  |
| Draft | entità |  | Server database | Server database | A message not sent yet, with its files and priority. | store:Server database/Draft, app/database/schema/server/table_schemas/draft.ts | `[{"at": "app/constants/database.ts:23", "has": "'Draft'"}]` |  |  |  |  |  |  |  |
| Scheduled post | entità |  | Server database | Server database | A message that the server sends later. | store:Server database/ScheduledPost, app/database/schema/server/table_schemas/scheduled_post.ts | `[{"at": "app/constants/database.ts:40", "has": "'ScheduledPost'"}]` |  |  |  |  |  |  |  |
| Server configuration | entità |  | Server database | Server database | The configuration and the licence of the server and the system values of the app. | store:Server database/Config, store:Server database/System, app/database/schema/server/table_schemas/config.ts | `[{"at": "app/constants/database.ts:19", "has": "'Config'"}]` |  |  |  |  |  |  |  |
| Playbook run | entità |  | Server database | Server database | A checklist of the Playbooks plugin and its attributes. | store:Server database/PlaybookRun, store:Server database/PlaybookRunAttribute, store:Server database/PlaybookRunAttributeValue, app/products/playbooks/database/schema/playbook_run.ts | `[{"at": "app/products/playbooks/constants/database.ts:5", "has": "'PlaybookRun'"}]` |  |  |  |  |  |  |  |
| Playbook task | entità |  | Server database | Server database | A section of a checklist and its tasks. | store:Server database/PlaybookChecklist, store:Server database/PlaybookChecklistItem, app/products/playbooks/database/schema/playbook_checklist_item.ts | `[{"at": "app/products/playbooks/constants/database.ts:7", "has": "'PlaybookChecklistItem'"}]` |  |  |  |  |  |  |  |
| AI bot | entità |  | Server database | Server database | An agent of the server. | store:Server database/AiBot, app/products/agents/database/schema/ai_bot.ts | `[{"at": "app/products/agents/constants/database.ts:5", "has": "'AiBot'"}]` |  |  |  |  |  |  |  |
| AI thread | entità |  | Server database | Server database | A past conversation with an agent. | store:Server database/AiThread, app/products/agents/database/schema/ai_thread.ts | `[{"at": "app/products/agents/constants/database.ts:6", "has": "'AiThread'"}]` |  |  |  |  |  |  |  |
| Board view | entità |  | Server database | Server database | A view of a board; stored but not shown yet. | store:Server database/BoardView, app/products/boards/database/schema/board_view.ts | `[{"at": "app/products/boards/constants/database.ts:5", "has": "'BoardView'"}]` |  |  |  |  |  |  |  |
| Android shell | altro |  | Mattermost Mobile | Android phone | The native Android project that hosts the app. | android | `[{"at": "android/app/src/main/AndroidManifest.xml:72", "has": ".MainActivity"}]` |  |  |  |  |  |  |  |
| Android notification handler | funzionalità |  | Android shell |  | Receives a push, acknowledges it, verifies its signature, loads its data and shows it. | android/app/src/main/java/com/mattermost/rnbeta/CustomPushNotification.kt, android/app/src/main/java/com/mattermost/rnbeta/ReceiptDelivery.java, android/app/src/main/java/com/mattermost/helpers | `[{"at": "android/app/src/main/java/com/mattermost/rnbeta/CustomPushNotification.kt:43", "has": "onReceived"}]` |  |  |  |  |  |  |  |
| Android notification reply | servizio o API |  | Android shell |  | The broadcast receiver that sends the reply written in a notification. | android/app/src/main/java/com/mattermost/rnbeta/NotificationReplyBroadcastReceiver.java, android/app/src/main/java/com/mattermost/rnbeta/NotificationDismissService.java | `[{"at": "android/app/src/main/java/com/mattermost/rnbeta/NotificationReplyBroadcastReceiver.java:32", "has": "onReceive"}]` |  |  |  |  |  |  |  |
| iOS shell | altro |  | Mattermost Mobile | iPhone, iPad | The native iOS target that hosts the app. | ios/Mattermost, ios/GekidouWrapper.swift, ios/Mattermost.xcodeproj, ios/Mattermost.xcworkspace, ios/ErrorReporting, ios/Fonts, ios/SplashScreenResource, ios/MattermostTests, ios/Podfile, ios/bundleReactNative.sh, ios/uploadDebugSymbols.sh | `[{"at": "ios/Mattermost/AppDelegate.swift:124", "has": "withModuleName"}]` |  |  |  |  |  |  |  |
| iOS notification reply | servizio o API |  | iOS shell |  | Sends the reply written in a notification. | ios/Mattermost/Extensions/RNNotificationEventHandler+HandleReplyAction.m | `[{"at": "ios/Mattermost/Extensions/RNNotificationEventHandler+HandleReplyAction.m:62", "has": "sendReplyUsingMattermost"}]` |  |  |  |  |  |  |  |
| Notification service extension | funzionalità |  | Mattermost Mobile | iPhone, iPad | The iOS extension that processes a push before it is shown. | ios/NotificationService | `[{"at": "ios/NotificationService/NotificationService.swift:102", "has": "didReceive"}]` |  |  |  |  |  |  |  |
| Gekidou | funzionalità |  | Mattermost Mobile | iPhone, iPad | The Swift library that gives the iOS extensions the network, the databases and the keychain of the app. | ios/Gekidou | `[{"at": "ios/Gekidou/Gekidou.podspec:2", "has": "'Gekidou'"}]` |  |  |  |  |  |  |  |
| Upload session store | filesystem |  | Gekidou | iPhone, iPad | The state of the background uploads of a share, kept until the post is sent. | ios/Gekidou/Sources/Gekidou/Networking/ShareExtension.swift | `[{"at": "ios/Gekidou/Sources/Gekidou/Networking/ShareExtension.swift:82", "has": "saveUploadSessionData"}]` |  |  |  |  |  |  |  |
| Android share extension | applicazione |  | Mattermost Mobile | Android phone | The React Native screens that Android opens to share content into Mattermost. | share_extension | `[{"at": "share_extension/index.tsx:113", "has": "name='Share'"}]` |  |  |  |  |  |  |  |
| Share to Mattermost | schermata |  | Android share extension | Android phone | Writes the message and chooses server and channel. | share_extension/screens/share.tsx, share_extension/components | `[{"at": "share_extension/index.tsx:113", "has": "name='Share'"}]` |  |  |  |  |  |  |  |
| Choose server | schermata |  | Android share extension | Android phone | The servers to share to. | share_extension/screens/servers.tsx | `[{"at": "share_extension/index.tsx:123", "has": "name='Servers'"}]` |  |  |  |  |  |  |  |
| Choose channel | schermata |  | Android share extension | Android phone | The channels to share to. | share_extension/screens/channels.tsx | `[{"at": "share_extension/index.tsx:128", "has": "name='Channels'"}]` |  |  |  |  |  |  |  |
| Share worker | coda |  | Android share extension | Android phone | The background work that uploads the files and creates the post. | libraries/@mattermost/rnshare/android/src/main/java/com/mattermost/rnshare/ShareWorker.kt | `[{"at": "libraries/@mattermost/rnshare/android/src/main/java/com/mattermost/rnshare/ShareWorker.kt:89", "has": "doWork"}]` |  |  |  |  |  |  |  |
| iOS share extension | applicazione |  | Mattermost Mobile | iPhone, iPad | The SwiftUI extension that iOS opens to share content into Mattermost. | ios/MattermostShare | `[{"at": "ios/MattermostShare/ShareViewController.swift:22", "has": "viewDidLoad"}]` |  |  |  |  |  |  |  |
| Share sheet | schermata |  | iOS share extension | iPhone, iPad | Writes the message and chooses server and channel. | ios/MattermostShare/Views, ios/MattermostShare/ViewModels, ios/MattermostShare/Services, ios/MattermostShare/ShareViewController.swift | `[{"at": "ios/MattermostShare/ShareViewController.swift:91", "has": "doPost"}]` |  |  |  |  |  |  |  |
| Native modules | altro |  | Mattermost Mobile |  | The libraries of the repository with Android and iOS code called from the app. | libraries/@mattermost/calls-native, libraries/@mattermost/hardware-keyboard, libraries/@mattermost/rnshare, libraries/@mattermost/rnutils, libraries/@mattermost/secure-pdf-viewer | `[{"at": "package.json:28", "has": "@mattermost/calls-native"}]` |  |  |  |  |  |  |  |
| Native calls | funzionalità |  | Native modules | Android phone, iPhone, iPad | CallKit, PushKit, audio session and the Android foreground service of a call. | libraries/@mattermost/calls-native | `[{"at": "libraries/@mattermost/calls-native/ios/Source/Managers/PushKitController.swift:12", "has": "PushKitController"}]` |  |  |  |  |  |  |  |
| Hardware keyboard module | funzionalità |  | Native modules | Android phone, iPhone, iPad | Sends the keys of a physical keyboard to the app. | libraries/@mattermost/hardware-keyboard | `[{"at": "libraries/@mattermost/hardware-keyboard/package.json:2", "has": "mattermost-hardware-keyboard"}]` |  |  |  |  |  |  |  |
| Share module | funzionalità |  | Native modules | Android phone | Gives the shared content to the Android share screens and queues the post. | libraries/@mattermost/rnshare | `[{"at": "libraries/@mattermost/rnshare/android/src/main/java/com/mattermost/rnshare/MattermostShareImpl.kt:78", "has": "getSharedData"}]` |  |  |  |  |  |  |  |
| Native utilities | funzionalità |  | Native modules | Android phone, iPhone, iPad | Orientation, split view, notifications on display and saving files. | libraries/@mattermost/rnutils | `[{"at": "libraries/@mattermost/rnutils/package.json:2", "has": "@mattermost/rnutils"}]` |  |  |  |  |  |  |  |
| Secure PDF viewer | funzionalità |  | Native modules | Android phone, iPhone, iPad | Draws a PDF inside the app, with its password attempts. | libraries/@mattermost/secure-pdf-viewer | `[{"at": "libraries/@mattermost/secure-pdf-viewer/package.json:2", "has": "@mattermost/secure-pdf-viewer"}]` |  |  |  |  |  |  |  |
| Intune module | funzionalità | unseen | Native modules |  | The native module of Microsoft Intune, linked only in internal builds. |  | `[{"at": ".gitmodules:9", "has": "libraries/@mattermost/intune"}]` |  |  |  |  |  | git submodule libraries/@mattermost/intune, private repository mattermost/mattermost-mobile-intune |  |
| End-to-end tests | altro |  | Mattermost Mobile |  | The suites that drive the app on emulators and simulators against a test server. | detox | `[{"at": "detox/package.json:2", "has": "mattermost-mobile-e2e"}]` |  |  |  |  |  |  |  |
| Detox suite | altro |  | End-to-end tests |  | The Jest and Detox tests of the app. | detox/e2e, detox/.detoxrc.json, detox/scripts, android/app/src/androidTest | `[{"at": "detox/e2e/config.js:16", "has": "e2e.ts"}]` |  |  |  |  |  |  |  |
| Maestro suite | altro |  | End-to-end tests |  | The YAML flows for what crosses the operating system: browser, permissions, two devices, timezone. | detox/maestro | `[{"at": "detox/maestro/package.json:7", "has": "maestro test"}]` |  |  |  |  |  |  |  |
| Webhook test server | servizio o API |  | End-to-end tests |  | The Express server that plays the integrations called by the test server. | detox/webhook_server.js | `[{"at": "detox/webhook_server.js:82", "has": "server.listen"}]` |  |  |  |  |  |  | GET /, POST /message_menus, POST /dialog_request, POST /simple_dialog_request, POST /user_and_channel_dialog_request, POST /dialog_submit, POST /boolean_dialog_request, POST /simple_dialog_error_request, POST /select_fields_dialog_request, POST /multiselect_dynamic_dialog_request, POST /dynamic_options, POST /dynamic_multiselect_options, POST /multiform_dialog_request, POST /multiform_dialog_submit, POST /field_refresh_dialog_request, POST /field_refresh_dialog_submit, POST /slack_compatible_message_response, POST /send_message_to_channel, POST /post_outgoing_webhook, POST /send_oauth_credentials, GET /start_oauth, GET /complete_oauth, POST /postOAuthMessage, POST /mm_blocks_integration, POST /mm_blocks_integration_update, POST /mm_blocks_integration_static_select, POST /mm_blocks_integration_echo_query, POST /mm_blocks_integration_echo_context |
| Server provisioner | altro |  | End-to-end tests |  | Licenses a test server, sets its configuration and installs its plugins. | detox/provision, detox/shared | `[{"at": "detox/provision/license.ts:24", "has": "/api/v4/trial-license"}]` |  |  |  |  |  |  |  |
| Test reporting | altro |  | End-to-end tests |  | Merges, uploads and registers the results of a run. | detox/utils, detox/save_report.js, detox/save_maestro_zephyr.js, detox/generate_unified_report.js | `[{"at": "detox/utils/artifacts.js:26", "has": "new S3("}]` |  |  |  |  |  |  |  |
| Unit tests | altro |  | Mattermost Mobile |  | The Jest setup of the app's unit tests and the Kotlin runner of a notification test. | test, test-runner, jest.config.js | `[{"at": "jest.config.js:8", "has": "jest-expo"}]` |  |  |  |  |  |  |  |
| Release tooling | altro |  | Mattermost Mobile |  | The fastlane lanes and the scripts that version, build, sign and publish the app. | fastlane, scripts | `[{"at": "fastlane/Fastfile:820", "has": "lane :build"}]` |  |  |  |  |  |  |  |
| Workflows | altro |  | Mattermost Mobile | Github Actions | The workflows that check, build, release and test the app. | .github | `[{"at": ".github/workflows/ci.yml:1", "has": "name: ci"}]` |  |  |  |  |  |  |  |

## 4. Flows

### App start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Android shell, iOS shell, Mobile app, Launch, Server, Keychain, Database manager, REST client, WebSocket client, Channel list, Connect to a server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Android shell | the app is opened on Android |
| avvio di un processo | iOS shell | the app is opened on iOS |

**Effects**

| node | what |
| --- | --- |
| Channel list | the Home tab of the active server |
| Connect to a server | the server form when nobody is signed in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Android shell | Mobile app | start of the component Mattermost | attiva | android/app/src/main/java/com/mattermost/rnbeta/MainActivity.kt:26 | "Mattermost" |
| 2 | iOS shell | Mobile app | start of the component Mattermost | attiva | ios/Mattermost/AppDelegate.swift:124 | withModuleName |
| 3 | Mobile app | Launch | start of the app | chiama | app/routes/_layout.tsx:81 | await initialize() |
| 4 | Launch | Database manager | opening of the app database | chiama | app/init/app.ts:46 | initAppDatabase |
| 5 | Server | Launch | active servers | legge | app/init/app.ts:49 | queryAllActiveServers |
| 6 | Keychain | Launch | session of each server | legge | app/init/credentials.ts:246 | getInternetCredentials |
| 7 | Launch | Database manager | opening of each server database | chiama | app/init/app.ts:60 | initServerDatabases |
| 8 | Launch | REST client | one client per server | chiama | app/init/app.ts:61 | NetworkManager.init |
| 9 | Launch | WebSocket client | one connection per server | chiama | app/init/app.ts:68 | WebsocketManager.init |
| 10 | Launch | Channel list | first screen with a session | attiva | app/init/launch.ts:292 | (home) |
| 11 | Launch | Connect to a server | first screen without a session | attiva | app/init/launch.ts:218 | (unauthenticated)/server |

### Connection to a server

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Connect to a server, Server actions, REST client, Mattermost Server, Security manager, Log In to Your Account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Connect to a server | Connect |

**Effects**

| node | what |
| --- | --- |
| Log In to Your Account | the sign-in form of that server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Connect to a server | address of the server | attiva | app/screens/server/form.tsx:278 | onPress={onConnect} |
| 2 | Connect to a server | Server actions | check of the address | chiama | app/screens/server/index.tsx:333 | doPing( |
| 3 | Server actions | REST client | ping with the device id | chiama | app/actions/remote/general.ts:66 | pingClient.ping( |
| 4 | REST client | Mattermost Server | ping and push-proxy check | chiama | app/client/rest/general.ts:33 | /system/ping |
| 5 | Connect to a server | Server actions | request of configuration and licence | chiama | app/screens/server/index.tsx:367 | fetchConfigAndLicense( |
| 6 | Server actions | REST client | request of the configuration | chiama | app/actions/remote/systems.ts:95 | getClientConfigOld |
| 7 | REST client | Mattermost Server | client configuration | chiama | app/client/rest/general.ts:62 | /config/client |
| 8 | Connect to a server | Security manager | jailbreak and biometric check | chiama | app/screens/server/index.tsx:395 | isDeviceJailbroken |
| 9 | Connect to a server | Log In to Your Account | server and its sign-in options | attiva | app/screens/server/index.tsx:218 | navigateToScreen(screen |

### Sign-in with user and password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Log In to Your Account, Multi-factor authentication, Server actions, REST client, Mattermost Server, Keychain, Database manager, User record, WebSocket client, Channel list |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log In to Your Account | Log In |

**Effects**

| node | what |
| --- | --- |
| Keychain | the session kept on the device |
| Channel list | the Home tab |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Log In to Your Account | user and password | attiva | app/screens/login/form.tsx:332 | onPress={onLogin} |
| 2 | Log In to Your Account | Server actions | credentials | chiama | app/screens/login/form.tsx:194 | await login( |
| 3 | Log In to Your Account | Multi-factor authentication | credentials that need a second factor | attiva | app/screens/login/form.tsx:139 | Screens.MFA |
| 4 | Multi-factor authentication | Server actions | credentials with the code | chiama | app/screens/mfa/index.tsx:118 | await login( |
| 5 | Server actions | REST client | credentials | chiama | app/actions/remote/session.ts:131 | client.login( |
| 6 | REST client | Mattermost Server | credentials | chiama | app/client/rest/users.ts:137 | /login |
| 7 | REST client | Keychain | session of the server | scrive | app/client/rest/tracking.ts:94 | setServerCredentials |
| 8 | Server actions | Database manager | new server database | chiama | app/actions/remote/session.ts:140 | createServerDatabase |
| 9 | Server actions | User record | signed-in user | scrive | app/actions/remote/session.ts:149 | handleUsers |
| 10 | Server actions | WebSocket client | first connection | chiama | app/actions/remote/entry/login.ts:43 | initializeClient |
| 11 | Log In to Your Account | Channel list | signed-in server | attiva | app/screens/login/form.tsx:135 | Screens.HOME |

### Single sign-on

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Log In to Your Account, Single sign-on, Identity provider, Server actions, REST client, Mattermost Server, Database manager, Channel list |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log In to Your Account | the button of a provider |

**Effects**

| node | what |
| --- | --- |
| Channel list | the Home tab |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Log In to Your Account | choice of the provider | attiva | app/screens/login/sso_options.tsx:84 | onPress={handlePress} |
| 2 | Log In to Your Account | Single sign-on | provider | attiva | app/screens/login/index.tsx:132 | Screens.SSO |
| 3 | Single sign-on | Identity provider | sign-in page opened through the server's address | chiama | app/screens/sso/sso_authentication.tsx:75 | openAuthSessionAsync( |
| 4 | Single sign-on | Server actions | session of the redirect | chiama | app/screens/sso/index.tsx:141 | ssoLogin( |
| 5 | Single sign-on | Server actions | login code to exchange | chiama | app/screens/sso/index.tsx:152 | ssoLoginWithCodeExchange( |
| 6 | Server actions | REST client | login code | chiama | app/actions/remote/session.ts:347 | exchangeSsoLoginCode |
| 7 | REST client | Mattermost Server | login code | chiama | app/client/rest/users.ts:473 | code-exchange |
| 8 | Server actions | Database manager | new server database | chiama | app/actions/remote/session.ts:297 | createServerDatabase |
| 9 | Single sign-on | Channel list | signed-in server | attiva | app/screens/sso/index.tsx:118 | Screens.HOME |

### Sign-in with Intune

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Single sign-on, Server actions, Security manager, Microsoft Intune, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Single sign-on | Entra button on a build with Intune |

**Effects**

| node | what |
| --- | --- |
| Security manager | the server enrolled in application management |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Single sign-on | Server actions | scope of the server | chiama | app/screens/sso/index.tsx:122 | nativeEntraLogin( |
| 2 | Server actions | Security manager | request of the Entra session | chiama | app/actions/remote/session.ts:359 | IntuneManager.login( |
| 3 | Security manager | Microsoft Intune | native sign-in | chiama | app/managers/intune_manager/index.ts:81 | Intune.login( |
| 4 | Server actions | REST client | Entra session | chiama | app/actions/remote/session.ts:370 | loginByIntune( |
| 5 | REST client | Mattermost Server | Entra session | chiama | app/client/rest/users.ts:179 | /oauth/intune |
| 6 | Server actions | Security manager | enrolment of the server | chiama | app/actions/remote/session.ts:405 | enrollServer |

### Sign-in with a magic link

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Log In to Your Account, Launch, Deep links, Server actions, REST client, Mattermost Server, Channel list |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log In to Your Account | Log In with the user only |
| evento del sistema operativo | Launch | the link of the mail opens the app |

**Effects**

| node | what |
| --- | --- |
| Channel list | the Home tab |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Log In to Your Account | Server actions | user whose sign-in type is asked | chiama | app/screens/login/form.tsx:149 | getUserLoginType( |
| 2 | Server actions | REST client | user whose sign-in type is asked | chiama | app/actions/remote/session.ts:423 | getUserLoginType |
| 3 | REST client | Mattermost Server | request that makes the server send the link | chiama | app/client/rest/users.ts:222 | /login/type |
| 4 | Launch | Deep links | link that opened the app | chiama | app/init/launch.ts:136 | handleDeepLink( |
| 5 | Deep links | Server actions | one-time code of the link | chiama | app/utils/deep_link/index.ts:60 | magicLinkLogin( |
| 6 | Server actions | REST client | one-time code | chiama | app/actions/remote/session.ts:456 | loginByMagicLinkLogin |
| 7 | REST client | Mattermost Server | one-time code | chiama | app/client/rest/users.ts:199 | /login |
| 8 | Launch | Channel list | signed-in server | attiva | app/init/launch.ts:292 | (home) |

### Password reset

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Reset Your Password, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reset Your Password | Reset my password |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | a mail with the reset link |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Reset Your Password | email | attiva | app/screens/forgot_password/index.tsx:217 | submitResetPassword |
| 2 | Reset Your Password | Server actions | email | chiama | app/screens/forgot_password/index.tsx:127 | sendPasswordResetEmail |
| 3 | Server actions | REST client | email | chiama | app/actions/remote/session.ts:281 | sendPasswordResetEmail |
| 4 | REST client | Mattermost Server | request of the reset mail | chiama | app/client/rest/users.ts:111 | reset/send |

### Log out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Account, Server actions, REST client, Mattermost Server, Session manager, Keychain, Database manager, File cache, Connect to a server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account | Log out |

**Effects**

| node | what |
| --- | --- |
| Keychain | the session removed |
| Database manager | the local data removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Account | request to leave | attiva | app/screens/home/account/components/options/logout/index.tsx:21 | alertServerLogout( |
| 2 | Account | Server actions | server to leave | chiama | app/screens/home/account/components/options/logout/index.tsx:21 | logout(serverUrl |
| 3 | Server actions | REST client | end of the session | chiama | app/actions/remote/session.ts:197 | client.logout() |
| 4 | REST client | Mattermost Server | end of the session | chiama | app/client/rest/users.ts:213 | /logout |
| 5 | Server actions | Session manager | server left | attiva | app/actions/remote/session.ts:236 | SERVER_LOGOUT |
| 6 | Session manager | Keychain | removal of the session | scrive | app/actions/local/session/index.ts:143 | removeServerCredentials |
| 7 | Session manager | Database manager | deletion of the server database | chiama | app/actions/local/session/index.ts:200 | destroyServerDatabase |
| 8 | Session manager | File cache | deletion of the files of the server | scrive | app/actions/local/session/index.ts:215 | deleteFileCache(serverUrl) |
| 9 | Session manager | Connect to a server | next screen when no server is left | attiva | app/managers/session_manager.ts:167 | router.replace |

### Session expiry

| field | value |
| --- | --- |
| area | accesso e identità |
| types | operativo |
| nodes | Push notifications, Session manager, Server actions, Server configuration, Connect to a server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Push notifications | a session notification |
| evento del sistema operativo | Session manager | the app goes to the background |

**Effects**

| node | what |
| --- | --- |
| Connect to a server | the session closed on the device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Push notifications | Session manager | session ended by the server | attiva | app/init/push_notifications.ts:215 | SESSION_EXPIRED |
| 2 | Session manager | Server actions | reminder before the expiry | chiama | app/managers/session_manager.ts:105 | scheduleSessionNotification( |
| 3 | Server actions | Server configuration | expiry and id of the reminder | scrive | app/actions/remote/session.ts:257 | handleSystem |
| 4 | Session manager | Connect to a server | next screen | attiva | app/managers/session_manager.ts:211 | router.replace |

### Initial synchronisation

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico |
| nodes | Launch, Server actions, WebSocket client, Live events, REST client, Mattermost Server, Team, Channel record, Preference, Role |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Launch | cold start with a session |

**Effects**

| node | what |
| --- | --- |
| Team | the local copy of teams, channels and preferences |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Launch | Server actions | server to open | chiama | app/init/launch.ts:260 | appEntry( |
| 2 | Server actions | WebSocket client | connections to open | chiama | app/actions/remote/entry/app.ts:44 | openAll( |
| 3 | WebSocket client | Live events | first connection | chiama | app/managers/websocket_manager.ts:182 | handleFirstConnect( |
| 4 | Live events | Server actions | request of the data since the last connection | chiama | app/actions/websocket/index.ts:86 | entry(serverUrl |
| 5 | Server actions | REST client | request of teams | chiama | app/actions/remote/team.ts:181 | getMyTeams |
| 6 | REST client | Mattermost Server | my teams | chiama | app/client/rest/teams.ts:87 | /teams |
| 7 | Server actions | REST client | request of channels | chiama | app/actions/remote/channel.ts:506 | getMyChannels( |
| 8 | REST client | Mattermost Server | my channels | chiama | app/client/rest/channels.ts:287 | /channels |
| 9 | Server actions | Team | teams of the user | scrive | app/actions/remote/entry/common.ts:190 | teamData: initialTeamData |
| 10 | Server actions | Channel record | channels of the user | scrive | app/actions/remote/entry/common.ts:190 | chData |
| 11 | Server actions | Preference | preferences of the user | scrive | app/actions/remote/entry/common.ts:190 | prefData |
| 12 | Server actions | REST client | request of the configuration | chiama | app/actions/remote/systems.ts:95 | getClientConfigOld |
| 13 | Server actions | Role | roles of the user | scrive | app/actions/remote/role.ts:59 | handleRole |

### Live update

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo, tecnico |
| nodes | Mattermost Server, WebSocket client, Live events, Post, Channel record, Channel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | WebSocket client | an event of the websocket |

**Effects**

| node | what |
| --- | --- |
| Channel | the new message on the screen |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | WebSocket client | Mattermost Server | connection with the session | chiama | app/client/websocket/index.ts:157 | getOrCreateWebSocketClient( |
| 2 | Mattermost Server | WebSocket client | events | trasferisce | app/client/websocket/index.ts:314 | onMessage( |
| 3 | WebSocket client | Live events | event | chiama | app/managers/websocket_manager.ts:112 | handleWebSocketEvent( |
| 4 | Live events | Post | new message | scrive | app/actions/websocket/posts.ts:223 | handlePosts |
| 5 | Live events | Channel record | changed channel | scrive | app/actions/websocket/channel.ts:124 | batchRecords |
| 6 | Post | Channel | messages of the channel | legge | app/screens/channel/channel_post_list/index.ts:23 | queryPostsInChannel( |

### Reconnection

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | WebSocket client, Live events, Server actions, REST client, Mattermost Server, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | WebSocket client | the network returns or the app comes to the foreground |

**Effects**

| node | what |
| --- | --- |
| Post | the messages missed while offline |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | WebSocket client | Live events | connection restored | chiama | app/managers/websocket_manager.ts:205 | handleReconnect( |
| 2 | Live events | Server actions | channel on the screen | chiama | app/actions/websocket/index.ts:202 | fetchPostsForChannel( |
| 3 | Server actions | REST client | request of the missed messages | chiama | app/actions/remote/post.ts:700 | getPostsSince( |
| 4 | REST client | Mattermost Server | messages since a time | chiama | app/client/rest/posts.ts:110 | /posts |
| 5 | Server actions | Post | missed messages | scrive | app/actions/remote/post.ts:725 | fetchPostsSince |

### User status refresh

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Status polling, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Status polling | every status interval while connected |

**Effects**

| node | what |
| --- | --- |
| Server actions | the presence of the users |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Status polling | Server actions | known users | chiama | app/managers/websocket_manager.ts:238 | fetchStatusByIds( |
| 2 | Server actions | REST client | ids of the users | chiama | app/actions/remote/user.ts:362 | getStatusesByIds |
| 3 | REST client | Mattermost Server | ids of the users | chiama | app/client/rest/users.ts:424 | /status/ids |

### Channel opening

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Channel list, Server actions, REST client, Mattermost Server, Post, Channel, Channel record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Channel list | tap on a channel |

**Effects**

| node | what |
| --- | --- |
| Channel | the messages of the channel |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Channel list | Server actions | channel to open | chiama | app/screens/home/channel_list/categories_list/categories/categories.tsx:112 | switchToChannelById( |
| 2 | Server actions | REST client | request of the messages | chiama | app/actions/remote/post.ts:552 | client.getPosts( |
| 3 | REST client | Mattermost Server | page of messages | chiama | app/client/rest/posts.ts:103 | /posts |
| 4 | Server actions | Post | messages | scrive | app/actions/remote/post.ts:579 | batchRecords |
| 5 | Post | Channel | messages of the channel | legge | app/screens/channel/channel_post_list/index.ts:23 | queryPostsInChannel( |
| 6 | Channel record | Channel | channel shown | legge | app/screens/channel/header/index.ts:42 | observeChannel( |
| 7 | Channel | Server actions | channel read | chiama | app/screens/channel/channel_post_list/channel_post_list.tsx:94 | markChannelAsRead( |
| 8 | Server actions | REST client | channel read | chiama | app/actions/remote/channel.ts:756 | viewMyChannel( |
| 9 | REST client | Mattermost Server | channel read | chiama | app/client/rest/channels.ts:377 | members/me/view |

### Message sending

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Message composer, Server actions, Post, REST client, Mattermost Server, Channel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Message composer | Send |
| evento hardware | Message composer | Enter of a hardware keyboard |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the message in the channel |
| Channel | the message on the screen |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Message composer | text | attiva | app/components/post_draft/send_button/send_button.tsx:97 | onPress= |
| 2 | Message composer | Server actions | message and its files | chiama | app/hooks/handle_send_message.ts:176 | createPost(serverUrl |
| 3 | Server actions | Post | pending message | scrive | app/actions/remote/post.ts:147 | batchRecords |
| 4 | Server actions | REST client | message | chiama | app/actions/remote/post.ts:156 | client.createPost( |
| 5 | REST client | Mattermost Server | message | chiama | app/client/rest/posts.ts:45 | getPostsRoute() |
| 6 | Server actions | Post | message with its final id | scrive | app/actions/remote/post.ts:222 | createPost - success |
| 7 | Post | Channel | messages of the channel | legge | app/screens/channel/channel_post_list/index.ts:23 | queryPostsInChannel( |

### Slash command

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Message composer, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Message composer | Send of a text that begins with a slash |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the command executed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Message composer | Server actions | command | chiama | app/hooks/handle_send_message.ts:233 | executeCommand( |
| 2 | Server actions | REST client | command | chiama | app/actions/remote/command.ts:72 | client.executeCommand( |
| 3 | REST client | Mattermost Server | command | chiama | app/client/rest/integrations.ts:45 | /execute |

### File attachment

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | User, Attachment options, Camera, Photo library, Message composer, Local actions, Draft, Upload manager, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Attachment options | camera, photo or file |

**Effects**

| node | what |
| --- | --- |
| Draft | the file attached to the draft |
| Mattermost Server | the file uploaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Attachment options | choice of the source | attiva | app/screens/attachment_options/attachment_options.tsx:192 | onPress={onTakePhoto} |
| 2 | Message composer | Upload manager | file to upload | chiama | app/components/post_draft/draft_handler/draft_handler.tsx:107 | prepareUpload( |
| 3 | Attachment options | Camera | photo or video | usa | app/utils/file/file_picker/index.ts:236 | launchCamera( |
| 4 | Photo library | Attachment options | photos | legge | app/utils/file/file_picker/index.ts:307 | launchImageLibrary( |
| 5 | Message composer | Local actions | files of the draft | chiama | app/components/post_draft/draft_handler/draft_handler.tsx:104 | addFilesToDraft( |
| 6 | Local actions | Draft | files of the draft | scrive | app/actions/local/draft.ts:197 | handleDraft |
| 7 | Upload manager | Server actions | file to upload | chiama | app/managers/draft_upload_manager/index.ts:74 | uploadFile( |
| 8 | Server actions | REST client | file | chiama | app/actions/remote/file.ts:36 | uploadAttachment( |
| 9 | REST client | Mattermost Server | file | trasferisce | app/client/rest/files.ts:98 | apiClient.upload( |
| 10 | Upload manager | Local actions | id of the uploaded file | chiama | app/managers/draft_upload_manager/index.ts:192 | updateDraftFile( |

### Draft autosave

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Message composer, Local actions, Draft, Drafts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Message composer | text written and the keyboard closed |

**Effects**

| node | what |
| --- | --- |
| Draft | the draft kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Message composer | Local actions | text written | chiama | app/components/post_draft/post_input/post_input.tsx:333 | updateDraftMessage( |
| 2 | Local actions | Draft | text written | scrive | app/actions/local/draft.ts:174 | updateDraftMessage |
| 3 | Draft | Drafts | drafts of the team | legge | app/screens/global_drafts/components/global_drafts_list/index.tsx:24 | observeDraftsForTeam( |
| 4 | Draft | Message composer | draft of the channel | legge | app/components/post_draft/index.ts:39 | queryDraft( |

### Message scheduling

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Message composer, Schedule draft, Change Schedule, Server actions, REST client, Mattermost Server, Scheduled post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Message composer | long press on Send |
| controllo dell'interfaccia | Change Schedule | Save |

**Effects**

| node | what |
| --- | --- |
| Scheduled post | the message waiting for its time |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Message composer | long press on Send | attiva | app/components/post_draft/send_button/send_button.tsx:101 | onLongPress= |
| 2 | Message composer | Schedule draft | message to schedule | attiva | app/components/post_draft/draft_input/draft_input.tsx:211 | SCHEDULED_POST_OPTIONS |
| 3 | Message composer | Server actions | message and its time | chiama | app/hooks/handle_send_message.ts:138 | createScheduledPost( |
| 4 | Server actions | REST client | message and its time | chiama | app/actions/remote/scheduled_post.ts:25 | createScheduledPost( |
| 5 | REST client | Mattermost Server | message and its time | chiama | app/client/rest/scheduled_post.ts:22 | getScheduledPostRoute() |
| 6 | Server actions | Scheduled post | scheduled message | scrive | app/actions/remote/scheduled_post.ts:28 | handleScheduledPosts |
| 7 | Change Schedule | Server actions | new time | chiama | app/screens/reschedule_draft/reschedule_draft.tsx:122 | updateScheduledPost( |

### Message editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Message options, Editing Message, Server actions, REST client, Mattermost Server, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Message options | Edit |

**Effects**

| node | what |
| --- | --- |
| Post | the message edited |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Message options | Editing Message | message to edit | attiva | app/screens/post_options/options/edit_option/edit_option.tsx:31 | EDIT_POST |
| 2 | Editing Message | Server actions | new text and files | chiama | app/screens/edit_post/edit_post.tsx:392 | editPost( |
| 3 | Server actions | REST client | new text | chiama | app/actions/remote/post.ts:1170 | patchPost( |
| 4 | REST client | Mattermost Server | new text | chiama | app/client/rest/posts.ts:66 | /patch |
| 5 | Server actions | Post | edited message | scrive | app/actions/remote/post.ts:1172 | post.update( |

### Message deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Editing Message, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Editing Message | Save of an emptied message, confirmed |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the message deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editing Message | Server actions | message emptied of text and files | chiama | app/screens/edit_post/edit_post.tsx:369 | deletePost( |
| 2 | Server actions | REST client | message to delete | chiama | app/actions/remote/post.ts:1084 | client.deletePost( |
| 3 | REST client | Mattermost Server | message to delete | chiama | app/client/rest/posts.ts:73 | getPostRoute(postId) |

### Reaction to a message

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Message list, Message options, Emoji picker, Server actions, REST client, Mattermost Server, Reaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Message options | an emoji of the bar |
| controllo dell'interfaccia | Message list | a reaction of the message |

**Effects**

| node | what |
| --- | --- |
| Reaction | the reaction on the message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Message options | Server actions | emoji | chiama | app/screens/post_options/reaction_bar/reaction_bar.tsx:56 | toggleReaction( |
| 2 | Message options | Emoji picker | choice of another emoji | attiva | app/screens/post_options/reaction_bar/reaction_bar.tsx:62 | EMOJI_PICKER |
| 3 | Message list | Server actions | emoji | chiama | app/components/post_list/post/body/reactions/reactions.tsx:113 | addReaction( |
| 4 | Server actions | REST client | emoji | chiama | app/actions/remote/reactions.ts:74 | client.addReaction( |
| 5 | REST client | Mattermost Server | emoji | chiama | app/client/rest/posts.ts:176 | getReactionsRoute() |
| 6 | Server actions | Reaction | reaction | scrive | app/actions/remote/reactions.ts:77 | handleReactions |

### Message pinning

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Message options, Server actions, REST client, Mattermost Server, Pinned Messages, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Message options | Pin to Channel |

**Effects**

| node | what |
| --- | --- |
| Pinned Messages | the message among the pinned ones |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Message options | Server actions | message to pin | chiama | app/screens/post_options/options/pin_channel_option.tsx:33 | togglePinPost( |
| 2 | Server actions | REST client | message to pin or unpin | chiama | app/actions/remote/post.ts:1059 | client.pinPost |
| 3 | REST client | Mattermost Server | message to pin | chiama | app/client/rest/posts.ts:162 | /pin |
| 4 | Pinned Messages | Server actions | channel | chiama | app/screens/pinned_messages/pinned_messages.tsx:73 | fetchPinnedPosts( |
| 5 | Server actions | REST client | request of the pinned messages | chiama | app/actions/remote/post.ts:1316 | getPinnedPosts( |
| 6 | Server actions | Post | pinned messages | scrive | app/actions/remote/post.ts:1373 | fetchPinnedPosts |

### Saved messages list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Saved Messages, Server actions, REST client, Mattermost Server, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Saved Messages | the Saved tab |

**Effects**

| node | what |
| --- | --- |
| Saved Messages | the saved messages |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Saved Messages | Server actions | request of the saved messages | chiama | app/screens/home/saved_messages/saved_messages.tsx:125 | fetchSavedPosts( |
| 2 | Server actions | REST client | request of the saved messages | chiama | app/actions/remote/post.ts:1239 | getSavedPosts( |
| 3 | REST client | Mattermost Server | saved messages | chiama | app/client/rest/posts.ts:138 | posts/flagged |
| 4 | Server actions | Post | saved messages | scrive | app/actions/remote/post.ts:1297 | fetchSavedPosts |

### Recent mentions list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Recent Mentions, Server actions, REST client, Mattermost Server, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recent Mentions | the Mentions tab |

**Effects**

| node | what |
| --- | --- |
| Recent Mentions | the messages that mention the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Recent Mentions | Server actions | request of the mentions | chiama | app/screens/home/recent_mentions/recent_mentions.tsx:89 | fetchRecentMentions( |
| 2 | Server actions | REST client | search of the user's keywords | chiama | app/actions/remote/search.ts:71 | searchPostsWithParams( |
| 3 | REST client | Mattermost Server | search of messages | chiama | app/client/rest/posts.ts:196 | /posts/search |
| 4 | Server actions | Post | messages found | scrive | app/actions/remote/search.ts:108 | handlePosts |

### Message and file search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Search, Server actions, REST client, Mattermost Server, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Search | submit of the search field |

**Effects**

| node | what |
| --- | --- |
| Search | the messages and files found |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Search | words | attiva | app/screens/home/search/search.tsx:472 | onSubmitEditing |
| 2 | Search | Server actions | words for messages | chiama | app/screens/home/search/search.tsx:234 | searchPosts( |
| 3 | Search | Server actions | words for files | chiama | app/screens/home/search/search.tsx:235 | searchFiles( |
| 4 | Server actions | REST client | words for messages | chiama | app/actions/remote/search.ts:71 | searchPostsWithParams( |
| 5 | REST client | Mattermost Server | search of messages | chiama | app/client/rest/posts.ts:196 | /posts/search |
| 6 | Server actions | REST client | words for files | chiama | app/actions/remote/search.ts:148 | client.searchFiles( |
| 7 | REST client | Mattermost Server | search of files | chiama | app/client/rest/files.ts:104 | /files/search |
| 8 | Server actions | Post | messages found | scrive | app/actions/remote/search.ts:108 | handlePosts |

### Thread reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Message list, Threads, Thread, Server actions, REST client, Mattermost Server, Thread record, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Message list | tap on a message |
| controllo dell'interfaccia | Threads | tap on a thread |

**Effects**

| node | what |
| --- | --- |
| Thread | the replies |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Message list | Server actions | message to open | chiama | app/components/post_list/post/post.tsx:231 | fetchAndSwitchToThread( |
| 2 | Threads | Server actions | thread to open | chiama | app/screens/global_threads/threads_list/thread/thread.tsx:145 | fetchAndSwitchToThread( |
| 3 | Server actions | REST client | request of the replies | chiama | app/actions/remote/post.ts:813 | getPostThread( |
| 4 | REST client | Mattermost Server | replies | chiama | app/client/rest/posts.ts:96 | /thread |
| 5 | Server actions | Post | replies | scrive | app/actions/remote/post.ts:845 | fetchPostThread |
| 6 | Thread record | Thread | thread shown | legge | app/screens/thread/thread_post_list/index.ts:41 | observeThreadById( |
| 7 | Thread | Server actions | thread read | chiama | app/screens/thread/thread_post_list/thread_post_list.tsx:76 | markThreadAsRead( |
| 8 | Server actions | REST client | thread read | chiama | app/actions/remote/thread.ts:137 | markThreadAsRead( |
| 9 | REST client | Mattermost Server | thread read | chiama | app/client/rest/threads.ts:59 | /read/ |

### Followed threads list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Threads, Server actions, REST client, Mattermost Server, Thread record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Threads | Threads in the channel list |

**Effects**

| node | what |
| --- | --- |
| Threads | the followed threads |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Threads | Server actions | team | chiama | app/screens/global_threads/threads_list/threads_list.tsx:74 | syncTeamThreads( |
| 2 | Server actions | REST client | request of the threads | chiama | app/actions/remote/thread.ts:262 | client.getThreads( |
| 3 | REST client | Mattermost Server | threads | chiama | app/client/rest/threads.ts:46 | getThreadsRoute( |
| 4 | Server actions | Thread record | threads | scrive | app/actions/remote/thread.ts:472 | syncTeamThreads |
| 5 | Thread record | Threads | followed threads | legge | app/screens/global_threads/threads_list/index.ts:34 | queryThreadsInTeam( |

### Thread follow

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Thread, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Thread | Follow |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the thread followed or not |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Thread | Server actions | follow or unfollow | chiama | app/screens/thread/thread_follow_button/thread_follow_button.tsx:70 | updateThreadFollowing( |
| 2 | Server actions | REST client | follow or unfollow | chiama | app/actions/remote/thread.ts:208 | updateThreadFollow( |
| 3 | REST client | Mattermost Server | follow or unfollow | chiama | app/client/rest/threads.ts:83 | /following |

### Channel join

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browse channels, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Browse channels | tap on a channel |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the user in the channel |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browse channels | Server actions | channel to join | chiama | app/screens/browse_channels/browse_channels.tsx:146 | joinChannel( |
| 2 | Server actions | REST client | membership | chiama | app/actions/remote/channel.ts:689 | addToChannel( |
| 3 | REST client | Mattermost Server | membership | chiama | app/client/rest/channels.ts:340 | getChannelMembersRoute(channelId) |
| 4 | Browse channels | Server actions | channel to open | chiama | app/screens/browse_channels/browse_channels.tsx:164 | switchToChannelById( |

### Channel creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | New channel, Server actions, REST client, Mattermost Server, Channel record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | New channel | Create |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the channel created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | New channel | Server actions | name, purpose, header and type | chiama | app/screens/create_or_edit_channel/create_or_edit_channel.tsx:213 | createChannel( |
| 2 | Server actions | REST client | channel | chiama | app/actions/remote/channel.ts:238 | client.createChannel( |
| 3 | REST client | Mattermost Server | channel | chiama | app/client/rest/channels.ts:117 | getChannelsRoute() |
| 4 | Server actions | Channel record | new channel | scrive | app/actions/remote/channel.ts:254 | 'createChannel' |
| 5 | New channel | Server actions | channel to open | chiama | app/screens/create_or_edit_channel/create_or_edit_channel.tsx:226 | switchToChannelById( |

### Direct message start

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Create Direct Message, User profile, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Create Direct Message | Start Conversation |
| controllo dell'interfaccia | User profile | Message |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the conversation open |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Create Direct Message | Server actions | one person | chiama | app/screens/create_direct_message/create_direct_message.tsx:130 | makeDirectChannel( |
| 2 | User profile | Server actions | one person | chiama | app/screens/user_profile/options.tsx:62 | createDirectChannel( |
| 3 | Server actions | REST client | direct channel | chiama | app/actions/remote/channel.ts:889 | createDirectChannel( |
| 4 | REST client | Mattermost Server | direct channel | chiama | app/client/rest/channels.ts:124 | /direct |
| 5 | Server actions | REST client | group channel | chiama | app/actions/remote/channel.ts:1020 | createGroupChannel( |
| 6 | REST client | Mattermost Server | group channel | chiama | app/client/rest/channels.ts:131 | /group |

### Channel members change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Add members, Server actions, REST client, Mattermost Server, Channel record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Add members | Add members |

**Effects**

| node | what |
| --- | --- |
| Channel record | the members of the channel |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Add members | Server actions | people to add | chiama | app/screens/channel_add_members/channel_add_members.tsx:165 | addMembersToChannel( |
| 2 | Server actions | REST client | one membership per person | chiama | app/actions/remote/channel.ts:172 | addToChannel( |
| 3 | REST client | Mattermost Server | membership | chiama | app/client/rest/channels.ts:340 | getChannelMembersRoute |
| 4 | Server actions | Channel record | members | scrive | app/actions/remote/channel.ts:184 | handleChannelMembership |

### Channel leaving

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Channel info, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Channel info | Leave channel |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the user out of the channel |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Channel info | Server actions | channel to leave | chiama | app/components/channel_actions/leave_channel_label/leave_channel_label.tsx:130 | leaveChannel( |
| 2 | Server actions | REST client | end of the membership | chiama | app/actions/remote/channel.ts:326 | removeFromChannel( |
| 3 | REST client | Mattermost Server | end of the membership | chiama | app/client/rest/channels.ts:347 | getChannelMemberRoute |

### Channel notification change

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Mobile Notifications, Channel info, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mobile Notifications | a choice and back |
| controllo dell'interfaccia | Channel info | Mute |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the preferences of the channel |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile Notifications | Server actions | notification preferences | chiama | app/screens/channel_notification_preferences/channel_notification_preferences.tsx:88 | updateChannelNotifyProps( |
| 2 | Channel info | Server actions | mute or unmute | chiama | app/components/channel_actions/mute_box/mute_box.tsx:28 | toggleMuteChannel( |
| 3 | Server actions | REST client | notification preferences | chiama | app/actions/remote/channel.ts:1289 | updateChannelNotifyProps( |
| 4 | REST client | Mattermost Server | notification preferences | chiama | app/client/rest/channels.ts:177 | /notify_props |

### Channel archiving

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Channel Settings, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Channel Settings | Archive channel |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the channel archived |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Channel Settings | Server actions | channel to archive | chiama | app/screens/channel_settings/archive/archive.tsx:113 | archiveChannel( |
| 2 | Server actions | REST client | channel to archive | chiama | app/actions/remote/channel.ts:1407 | deleteChannel( |
| 3 | REST client | Mattermost Server | channel to archive | chiama | app/client/rest/channels.ts:138 | getChannelRoute(channelId) |

### Group message conversion

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Convert to Private Channel, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Convert to Private Channel | Convert |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | a private channel from the group message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Convert to Private Channel | Server actions | team and name | chiama | app/screens/convert_gm_to_channel/convert_gm_to_channel_form/convert_gm_to_channel_form.tsx:80 | convertGroupMessageToPrivateCha |
| 2 | Server actions | REST client | team and name | chiama | app/actions/remote/channel.ts:1631 | convertGroupMessageToPrivateChannel( |
| 3 | REST client | Mattermost Server | team and name | chiama | app/client/rest/channels.ts:463 | /convert_to_channel |

### Channel sharing

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Share with connected workspaces, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Share with connected workspaces | Save |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the channel shared |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Share with connected workspaces | Server actions | workspace | chiama | app/screens/channel_share/channel_share.tsx:191 | shareChannelWithRemote( |
| 2 | Server actions | REST client | workspace | chiama | app/actions/remote/channel.ts:1131 | shareChannelWithRemote( |
| 3 | REST client | Mattermost Server | workspace | chiama | app/client/rest/channels.ts:273 | /invite |

### Channel bookmark change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Add a bookmark, Channel, Server actions, REST client, Mattermost Server, Channel bookmark |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Add a bookmark | Save |

**Effects**

| node | what |
| --- | --- |
| Channel bookmark | the bookmark of the channel |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Channel | Add a bookmark | type of bookmark | attiva | app/components/channel_bookmarks/bookmark_type.tsx:25 | CHANNEL_BOOKMARK |
| 2 | Add a bookmark | Server actions | bookmark | chiama | app/screens/channel_bookmark/index.tsx:119 | createChannelBookmark( |
| 3 | Server actions | REST client | bookmark | chiama | app/actions/remote/channel_bookmark.ts:47 | createChannelBookmark( |
| 4 | REST client | Mattermost Server | bookmark | chiama | app/client/rest/channel_bookmark.ts:33 | getChannelBookmarksRoute |
| 5 | Server actions | Channel bookmark | bookmark | scrive | app/actions/remote/channel_bookmark.ts:49 | handleChannelBookmark |

### Team join

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Join Another Team, Select a team, Server actions, REST client, Mattermost Server, Team |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Join Another Team | a team |
| controllo dell'interfaccia | Select a team | a team |

**Effects**

| node | what |
| --- | --- |
| Team | the user in the team |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Join Another Team | Server actions | team | chiama | app/screens/join_team/join_team.tsx:91 | addCurrentUserToTeam( |
| 2 | Select a team | Server actions | team | chiama | app/screens/select_team/select_team.tsx:90 | addCurrentUserToTeam( |
| 3 | Server actions | REST client | membership | chiama | app/actions/remote/team.ts:66 | addToTeam( |
| 4 | REST client | Mattermost Server | membership | chiama | app/client/rest/teams.ts:130 | getTeamMembersRoute(teamId) |
| 5 | Server actions | Team | team and membership | scrive | app/actions/remote/team.ts:80 | handleTeam( |

### Team invitation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Invite, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Invite | Send |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | invitations sent by mail |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Invite | Server actions | emails of people | chiama | app/screens/invite/actions.ts:82 | sendEmailInvitesToTeam( |
| 2 | Invite | Server actions | emails of guests and channels | chiama | app/screens/invite/actions.ts:194 | sendGuestEmailInvitesToTeam( |
| 3 | Server actions | REST client | emails of people | chiama | app/actions/remote/team.ts:152 | sendEmailInvitesToTeamGracefully( |
| 4 | REST client | Mattermost Server | invitations | chiama | app/client/rest/teams.ts:147 | /invite/email |
| 5 | Server actions | REST client | emails of guests | chiama | app/actions/remote/team.ts:165 | sendGuestEmailInvitesToTeamGracefully( |
| 6 | REST client | Mattermost Server | guest invitations | chiama | app/client/rest/teams.ts:160 | /invite-guests/email |

### File preview and download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Gallery, Server actions, REST client, Mattermost Server, File cache, Photo library, PDF viewer, Secure PDF viewer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Gallery | Download or Share |

**Effects**

| node | what |
| --- | --- |
| Photo library | the image saved |
| PDF viewer | the document shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Gallery | File cache | path of the file in the cache | usa | app/screens/gallery/footer/download_with_action/index.tsx:272 | getLocalFilePathFromFile( |
| 2 | Gallery | Server actions | file | chiama | app/screens/gallery/footer/download_with_action/index.tsx:301 | downloadFile( |
| 3 | Server actions | REST client | file | chiama | app/actions/remote/file.ts:16 | apiClient.download( |
| 4 | REST client | Mattermost Server | file | chiama | app/client/rest/files.ts:30 | getFileRoute(fileId) |
| 5 | Gallery | Photo library | image or video | scrive | app/screens/gallery/footer/download_with_action/index.tsx:215 | CameraRoll.saveAsset |
| 6 | PDF viewer | Secure PDF viewer | PDF of the cache | usa | app/screens/pdf_viewer/pdf_viewer.tsx:178 | <SecurePdfViewer |

### Custom emoji search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Emoji picker, Server actions, REST client, Mattermost Server, Custom emoji |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Emoji picker | text in the search field |

**Effects**

| node | what |
| --- | --- |
| Emoji picker | the emoji found |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Emoji picker | Server actions | word | chiama | app/screens/emoji_picker/picker/picker.tsx:49 | searchCustomEmojis( |
| 2 | Server actions | REST client | word | chiama | app/actions/remote/custom_emoji.ts:38 | searchCustomEmoji( |
| 3 | REST client | Mattermost Server | word | chiama | app/client/rest/emojis.ts:52 | /search |
| 4 | Server actions | Custom emoji | emoji found | scrive | app/actions/remote/custom_emoji.ts:45 | handleCustomEmojis |

### Message acknowledgement

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Message list, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Message list | Acknowledge |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the message acknowledged |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Message list | Server actions | message | chiama | app/components/post_list/post/body/acknowledgements/acknowledgements.tsx:100 | acknowledgePost( |
| 2 | Server actions | REST client | message | chiama | app/actions/remote/post.ts:1393 | acknowledgePost( |
| 3 | REST client | Mattermost Server | acknowledgement | chiama | app/client/rest/posts.ts:228 | /ack |

### Burn-on-read reveal

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Message list, Server actions, REST client, Mattermost Server, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Message list | Reveal |

**Effects**

| node | what |
| --- | --- |
| Post | the text until it burns |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Message list | Server actions | message to reveal | chiama | app/components/post_list/post/burn_on_read/unrevealed/index.tsx:42 | revealBoRPost( |
| 2 | Server actions | REST client | message to reveal | chiama | app/actions/remote/post.ts:1216 | revealBoRPost( |
| 3 | REST client | Mattermost Server | message to reveal | chiama | app/client/rest/posts.ts:249 | /reveal |
| 4 | Server actions | Post | revealed message | scrive | app/actions/remote/post.ts:1217 | handlePosts |

### Typing notice

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Message composer, Live events, WebSocket client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Message composer | text written |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the others see that the user types |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Message composer | Live events | channel | chiama | app/components/post_draft/post_input/post_input.tsx:277 | userTyping( |
| 2 | Live events | WebSocket client | channel | chiama | app/actions/websocket/users.ts:142 | sendUserTypingEvent( |
| 3 | WebSocket client | Mattermost Server | typing event | trasferisce | app/client/websocket/index.ts:466 | user_typing |

### Deep link opening

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Android phone, iPhone, Deep links, Server actions, Permalink, Playbook checklist |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Deep links | a mattermost:// address |

**Effects**

| node | what |
| --- | --- |
| Playbook checklist | the checklist |
| Permalink | the message |
| Server actions | the channel opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Android phone | Deep links | address | attiva | android/app/src/main/AndroidManifest.xml:89 | android:scheme="mattermost" |
| 2 | iPhone | Deep links | address | attiva | ios/Mattermost/Info.plist:34 | mattermost |
| 3 | Deep links | Server actions | channel of the address | chiama | app/utils/deep_link/index.ts:91 | joinIfNeededAndSwitchToChannel( |
| 4 | Deep links | Server actions | message of the address | chiama | app/utils/deep_link/index.ts:122 | showPermalink( |
| 5 | Server actions | Permalink | message of the address | attiva | app/actions/remote/permalink.ts:24 | displayPermalink( |
| 6 | Deep links | Playbook checklist | checklist of the address | attiva | app/utils/deep_link/index.ts:165 | goToPlaybookRun( |

### Interactive dialog submission

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Mattermost Server, Live events, Apps and dialogs, Interactive dialog, Server actions, REST client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Live events | open_dialog event |
| controllo dell'interfaccia | Interactive dialog | Submit |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the values given to the integration |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mattermost Server | Live events | dialog opened by an integration | trasferisce | app/actions/websocket/event.ts:180 | OPEN_DIALOG |
| 2 | Live events | Apps and dialogs | dialog opened by an integration | chiama | app/actions/websocket/integrations.ts:17 | setDialog(dialog) |
| 3 | Apps and dialogs | Interactive dialog | dialog | attiva | app/managers/integrations_manager.ts:137 | DIALOG_ROUTER |
| 4 | Interactive dialog | Server actions | values | chiama | app/screens/dialog_router/dialog_router.tsx:193 | submitInteractiveDialog( |
| 5 | Server actions | REST client | values | chiama | app/actions/remote/integrations.ts:21 | submitInteractiveDialog( |
| 6 | REST client | Mattermost Server | values | chiama | app/client/rest/integrations.ts:59 | dialogs/submit |

### Apps plugin call

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Apps and dialogs, REST client, Server actions, Mattermost Server, Apps form, Message list |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Message list | a button of an app |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the app called |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Apps and dialogs | REST client | request of the bindings | chiama | app/managers/apps_manager.ts:117 | getAppsBindings( |
| 2 | REST client | Mattermost Server | bindings of the channel | chiama | app/client/rest/apps.ts:39 | /api/v1/bindings |
| 3 | Message list | Server actions | button of the app | chiama | app/components/post_list/post/body/content/embedded_bindings/button_binding/index.tsx:81 | handleBindingClick( |
| 4 | Message list | Apps form | form of the app | attiva | app/components/post_list/post/body/content/embedded_bindings/button_binding/index.tsx:109 | APPS_FORM |
| 5 | Server actions | REST client | call of the app | chiama | app/actions/remote/apps.ts:72 | executeAppCall |
| 6 | REST client | Mattermost Server | call of the app | chiama | app/client/rest/apps.ts:25 | /api/v1/call |

### Profile edit

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Your Profile, Server actions, REST client, Mattermost Server, User record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Your Profile | Save |

**Effects**

| node | what |
| --- | --- |
| User record | the profile changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Your Profile | Server actions | name, nickname and position | chiama | app/screens/edit_profile/edit_profile.tsx:156 | updateMe( |
| 2 | Your Profile | Server actions | picture | chiama | app/screens/edit_profile/edit_profile.tsx:144 | uploadUserProfileImage( |
| 3 | Server actions | REST client | changed fields | chiama | app/actions/remote/user.ts:262 | patchMe( |
| 4 | REST client | Mattermost Server | changed fields | chiama | app/client/rest/users.ts:76 | /patch |
| 5 | Server actions | User record | changed user | scrive | app/actions/remote/user.ts:265 | handleUsers |

### Presence and custom status change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Account, Set a custom status, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account | Online, Away, Do Not Disturb or Offline |
| controllo dell'interfaccia | Set a custom status | Done |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the status the others see |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account | Server actions | presence | chiama | app/screens/home/account/components/options/user_presence/index.tsx:75 | setStatus( |
| 2 | Server actions | REST client | presence | chiama | app/actions/remote/user.ts:708 | updateStatus( |
| 3 | REST client | Mattermost Server | presence | chiama | app/client/rest/users.ts:438 | /status |
| 4 | Set a custom status | Server actions | custom status | chiama | app/screens/custom_status/custom_status.tsx:281 | updateCustomStatus( |
| 5 | Server actions | REST client | custom status | chiama | app/actions/remote/user.ts:726 | updateCustomStatus( |
| 6 | REST client | Mattermost Server | custom status | chiama | app/client/rest/users.ts:445 | /status/custom |

### Settings change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Settings, Display, Notification settings, Server actions, REST client, Mattermost Server, Preference |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Display | a choice and back |
| controllo dell'interfaccia | Notification settings | a choice and back |

**Effects**

| node | what |
| --- | --- |
| Preference | the preference kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Display | chosen section | attiva | app/screens/settings/settings.tsx:40 | SETTINGS_DISPLAY |
| 2 | Display | Server actions | theme | chiama | app/screens/settings/display_theme/display_theme.tsx:39 | savePreference( |
| 3 | Server actions | REST client | preference | chiama | app/actions/remote/preference.ts:105 | savePreferences( |
| 4 | REST client | Mattermost Server | preference | chiama | app/client/rest/preferences.ts:15 | getPreferencesRoute(userId) |
| 5 | Server actions | Preference | preference | scrive | app/actions/remote/preference.ts:106 | handlePreferences |
| 6 | Notification settings | Server actions | notification choices | chiama | app/screens/settings/notification_push/notification_push.tsx:55 | updateMe( |

### Test notification

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Notification settings, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Notification settings | Send a test notification |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | a push sent to the device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Notification settings | Server actions | request | chiama | app/screens/settings/notifications/send_test_notification_notice/send_test_notification_notice.tsx:68 | sendTestNotification( |
| 2 | Server actions | REST client | request | chiama | app/actions/remote/notifications.ts:277 | sendTestNotification( |
| 3 | REST client | Mattermost Server | request | chiama | app/client/rest/posts.ts:242 | /notifications/test |

### Problem report

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | User, Report a problem, App logs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Report a problem | Report a problem |

**Effects**

| node | what |
| --- | --- |
| Report a problem | a mail or a share sheet with the metadata and the logs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Report a problem | request | attiva | app/screens/report_a_problem/report_problem.tsx:208 | handleReport |
| 2 | App logs | Report a problem | log files | legge | app/utils/share_logs.ts:25 | TurboLogger.getLogPaths |

### App review prompt

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Overlays, Android phone, iPhone |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Overlays | the positive answer of the prompt |

**Effects**

| node | what |
| --- | --- |
| iPhone | the review sheet of the store |
| Android phone | the review sheet of the store |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Overlays | iPhone | review request of the store | chiama | app/screens/review_app/review_app.tsx:118 | requestReview() |
| 2 | Overlays | Android phone | review request of the store | chiama | app/screens/review_app/review_app.tsx:118 | requestReview() |

### Push registration

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Push notifications, Firebase Cloud Messaging, Apple Push Notification service, Local actions, Global setting, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Push notifications | start of the app with a session |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the session tied to the device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Push notifications | Firebase Cloud Messaging | registration of the Android device | chiama | app/init/push_notifications.ts:89 | registerRemoteNotifications() |
| 2 | Push notifications | Apple Push Notification service | registration of the iOS device | chiama | app/init/push_notifications.ts:89 | registerRemoteNotifications() |
| 3 | Push notifications | Local actions | device id for push | chiama | app/init/push_notifications.ts:340 | storeDeviceToken( |
| 4 | Local actions | Global setting | device id for push | scrive | app/actions/app/global.ts:18 | handleGlobal( |
| 5 | Server actions | REST client | device id for push of the session | chiama | app/actions/remote/entry/common.ts:318 | client.setExtraSessionProps( |
| 6 | REST client | Mattermost Server | device id for push of the session | chiama | app/client/rest/users.ts:406 | /sessions/device |

### Push notification on Android

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Firebase Cloud Messaging, Android notification handler, Server, Mattermost Server, Post, Android phone, Push notifications |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Android notification handler | a push of Firebase |

**Effects**

| node | what |
| --- | --- |
| Android phone | the notification |
| Post | the messages already loaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Firebase Cloud Messaging | Android notification handler | notification | attiva | android/app/src/main/java/com/mattermost/rnbeta/CustomPushNotification.kt:43 | onReceived |
| 2 | Server | Android notification handler | address of the server | legge | android/app/src/main/java/com/mattermost/helpers/database_extension/General.kt:39 | FROM Servers |
| 3 | Android notification handler | Mattermost Server | acknowledgement | chiama | android/app/src/main/java/com/mattermost/rnbeta/ReceiptDelivery.java:36 | notifications/ack |
| 4 | Android notification handler | Mattermost Server | request of the messages | chiama | android/app/src/main/java/com/mattermost/helpers/push_notification/Post.kt:39 | /posts |
| 5 | Android notification handler | Post | messages | scrive | android/app/src/main/java/com/mattermost/helpers/database_extension/Post.kt:103 | INSERT INTO Post |
| 6 | Android notification handler | Android phone | notification shown | trasferisce | android/app/src/main/java/com/mattermost/rnbeta/CustomPushNotification.kt:148 | postNotification(notification |
| 7 | Android notification handler | Push notifications | notification for the running app | attiva | android/app/src/main/java/com/mattermost/rnbeta/CustomPushNotification.kt:137 | notifyReceivedToJS |

### Push notification on iOS

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Apple Push Notification service, Notification service extension, Gekidou, Mattermost Server, Post, iPhone |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Notification service extension | a push of Apple |

**Effects**

| node | what |
| --- | --- |
| iPhone | the notification |
| Post | the messages already loaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Apple Push Notification service | Notification service extension | notification | attiva | ios/NotificationService/NotificationService.swift:102 | didReceive |
| 2 | Notification service extension | Gekidou | notification to acknowledge | chiama | ios/NotificationService/NotificationService.swift:109 | postNotificationReceipt |
| 3 | Gekidou | Mattermost Server | acknowledgement | chiama | ios/Gekidou/Sources/Gekidou/PushNotification/PushNotification.swift:95 | /notifications/ack |
| 4 | Notification service extension | Gekidou | signature to verify | chiama | ios/NotificationService/NotificationService.swift:114 | verifySignatureFromNotification |
| 5 | Notification service extension | Gekidou | data to load | chiama | ios/NotificationService/NotificationService.swift:121 | fetchAndStoreDataForPushNotification |
| 6 | Gekidou | Mattermost Server | request of the messages | chiama | ios/Gekidou/Sources/Gekidou/Networking/Network+Posts.swift:68 | /posts |
| 7 | Gekidou | Post | messages | scrive | ios/Gekidou/Sources/Gekidou/Storage/Database+Posts.swift:213 | postTable.insert |
| 8 | Notification service extension | iPhone | notification shown | trasferisce | ios/NotificationService/NotificationService.swift:182 | donateIntent |

### Notification opening

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Push notifications, Launch, Server actions, Local actions, Channel, Thread |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Push notifications | tap on a notification |
| evento del sistema operativo | Launch | tap on a notification with the app closed |

**Effects**

| node | what |
| --- | --- |
| Channel | the channel of the message |
| Thread | the thread of the message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Launch | Server actions | notification that opened the app | chiama | app/init/launch.ts:238 | pushNotificationEntry( |
| 2 | Push notifications | Server actions | channel of the tapped notification | chiama | app/actions/remote/notifications.ts:256 | switchToChannelById( |
| 3 | Server actions | Local actions | channel to show | chiama | app/actions/remote/channel.ts:1209 | switchToChannel( |
| 4 | Server actions | Local actions | thread to show | chiama | app/actions/remote/thread.ts:75 | switchToThread( |
| 5 | Local actions | Channel | channel of the notification | attiva | app/actions/local/channel.ts:100 | Screens.CHANNEL |
| 6 | Local actions | Thread | thread of the notification | attiva | app/actions/local/thread.ts:111 | Screens.THREAD |

### In-app notification

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Push notifications, Interface state, Overlays |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Push notifications | a push with the app in the foreground |

**Effects**

| node | what |
| --- | --- |
| Overlays | the banner of the message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Push notifications | Interface state | notification of another channel | scrive | app/init/push_notifications.ts:185 | InAppNotificationStore.show( |
| 2 | Interface state | Overlays | notification to show | legge | app/screens/in_app_notification/index.tsx:30 | InAppNotificationStore.observe() |

### Notification reply

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | User, Android notification reply, iOS notification reply, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Android notification reply | Reply in a notification |
| evento del sistema operativo | iOS notification reply | Reply in a notification |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the reply in the channel |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Android notification reply | text | attiva | android/app/src/main/java/com/mattermost/rnbeta/NotificationReplyBroadcastReceiver.java:32 | onReceive |
| 2 | Android notification reply | Mattermost Server | reply | chiama | android/app/src/main/java/com/mattermost/rnbeta/NotificationReplyBroadcastReceiver.java:82 | Network.post( |
| 3 | User | iOS notification reply | text | attiva | ios/Mattermost/Extensions/RNNotificationEventHandler+HandleReplyAction.m:179 | sendReplyUsingMattermost |
| 4 | iOS notification reply | Mattermost Server | reply | chiama | ios/Mattermost/Extensions/RNNotificationEventHandler+HandleReplyAction.m:125 | /api/v4/posts |

### Call join

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale, hardware |
| nodes | Call banners, Server actions, Call connection, REST client, Mattermost Server, LiveKit, Microphone and speaker, Native calls, Call |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Call banners | Join call |

**Effects**

| node | what |
| --- | --- |
| Call | the call in progress |
| LiveKit | the voice in the room |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Call banners | Server actions | channel of the call | chiama | app/products/calls/components/join_call_banner/join_call_banner.tsx:162 | joinCallAndOpenCallScreen( |
| 2 | Server actions | Call connection | channel of the call | chiama | app/products/calls/actions/calls.ts:258 | newCallConnection( |
| 3 | Call connection | REST client | request of a LiveKit session | chiama | app/products/calls/connection/livekit/connection.ts:135 | createLiveKitSession( |
| 4 | REST client | Mattermost Server | request of a LiveKit session | chiama | app/products/calls/client/rest.ts:67 | getCallsRoute() |
| 5 | Call connection | LiveKit | audio of the call | trasferisce | app/products/calls/connection/livekit/connection.ts:504 | room.connect( |
| 6 | Call connection | Mattermost Server | signalling of the plugin's own media server | trasferisce | app/products/calls/connection/rtcd/connection.ts:314 | ws.send('join' |
| 7 | Call connection | Microphone and speaker | voice | usa | app/products/calls/connection/livekit/connection.ts:166 | getUserMedia( |
| 8 | Call connection | Native calls | audio session | chiama | app/products/calls/connection/session/audio.ts:15 | CallsNative.startAudioSession |
| 9 | Server actions | Call | call in progress | attiva | app/products/calls/actions/calls.ts:323 | Screens.CALL |

### Incoming call

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo, hardware |
| nodes | Apple Push Notification service, Native calls, iPhone, Call connection, WebSocket client, Server actions, Mattermost Server, Call banners, REST client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Native calls | a VoIP push |
| controllo dell'interfaccia | Call banners | the incoming call banner |

**Effects**

| node | what |
| --- | --- |
| iPhone | the call rings |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Apple Push Notification service | Native calls | VoIP push | attiva | libraries/@mattermost/calls-native/ios/Source/Managers/PushKitController.swift:41 | didReceiveIncomingPushWith |
| 2 | Native calls | iPhone | ringing call | trasferisce | libraries/@mattermost/calls-native/ios/Source/Managers/CallKitProvider.swift:121 | reportNewIncomingCall |
| 3 | Native calls | Call connection | call answered or declined | attiva | app/init/calls_native.ts:55 | onCallAnswered |
| 4 | Call connection | WebSocket client | server of the call | chiama | app/init/calls_native.ts:118 | WebsocketManager.initializeClient |
| 5 | Call connection | Server actions | call to join | chiama | app/init/calls_native.ts:156 | joinCall( |
| 6 | Call connection | Server actions | call declined | chiama | app/init/calls_native.ts:187 | dismissIncomingCall( |
| 7 | Call banners | Server actions | call declined | chiama | app/products/calls/components/call_notification/call_notification.tsx:180 | dismissIncomingCall( |
| 8 | Server actions | REST client | call declined | chiama | app/products/calls/actions/calls.ts:522 | dismissCall( |
| 9 | REST client | Mattermost Server | call declined | chiama | app/products/calls/client/rest.ts:126 | dismiss-notification |

### Call hosting

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Call host, Host controls, Call, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Host controls | Mute, Remove, Make host |
| controllo dell'interfaccia | Call | Record, End call |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the call changed for everyone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Call host | Host controls | participant to mute | attiva | app/products/calls/screens/host_controls/host_controls.tsx:128 | onPress={mutePress} |
| 2 | Host controls | Server actions | participant to mute | chiama | app/products/calls/screens/host_controls/host_controls.tsx:68 | hostMuteSession( |
| 3 | Call | Server actions | start of the recording | chiama | app/products/calls/screens/call_screen/call_screen.tsx:460 | startCallRecording( |
| 4 | Server actions | REST client | participant to mute | chiama | app/products/calls/actions/calls.ts:727 | client.hostMute( |
| 5 | REST client | Mattermost Server | participant to mute | chiama | app/products/calls/client/rest.ts:143 | /host/mute |
| 6 | Server actions | REST client | start of the recording | chiama | app/products/calls/actions/calls.ts:491 | startCallRecording( |
| 7 | REST client | Mattermost Server | start of the recording | chiama | app/products/calls/client/rest.ts:112 | /recording/start |
| 8 | Server actions | REST client | end of the call | chiama | app/products/calls/actions/calls.ts:478 | client.endCall( |
| 9 | REST client | Mattermost Server | end of the call | chiama | app/products/calls/client/rest.ts:98 | /end |

### Playbook run start

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | New checklist, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | New checklist | Start |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the run started |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | New checklist | Server actions | request of the playbooks | chiama | app/products/playbooks/screens/select_playbook/select_playbook.tsx:120 | fetchPlaybooks( |
| 2 | Server actions | REST client | request of the playbooks | chiama | app/products/playbooks/actions/remote/playbooks.ts:12 | fetchPlaybooks( |
| 3 | REST client | Mattermost Server | playbooks | chiama | app/products/playbooks/client/rest.ts:70 | /playbooks |
| 4 | New checklist | Server actions | playbook and name | chiama | app/products/playbooks/screens/start_a_run/start_a_run.tsx:96 | createPlaybookRun( |
| 5 | Server actions | REST client | playbook and name | chiama | app/products/playbooks/actions/remote/runs.ts:184 | createPlaybookRun( |
| 6 | REST client | Mattermost Server | run | chiama | app/products/playbooks/client/rest.ts:139 | getPlaybookRunsRoute() |

### Playbook task change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Playbook checklist, Server actions, REST client, Mattermost Server, Playbook task, Live events, Local actions, Playbook run |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Playbook checklist | check, skip, assign, date or finish |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the checklist changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Playbook checklist | Server actions | state of a task | chiama | app/products/playbooks/screens/playbook_run/checklist/checklist_item/checklist_item.tsx:199 | updateChecklistItem( |
| 2 | Server actions | REST client | state of a task | chiama | app/products/playbooks/actions/remote/checklist.ts:34 | setChecklistItemState( |
| 3 | REST client | Mattermost Server | state of a task | chiama | app/products/playbooks/client/rest.ts:183 | /state |
| 4 | Playbook checklist | Server actions | owner | chiama | app/products/playbooks/screens/playbook_run/playbook_run.tsx:350 | setOwner( |
| 5 | Playbook checklist | Server actions | end of the run | chiama | app/products/playbooks/screens/playbook_run/playbook_run.tsx:399 | finishRun( |
| 6 | Server actions | REST client | end of the run | chiama | app/products/playbooks/actions/remote/runs.ts:208 | finishRun( |
| 7 | REST client | Mattermost Server | end of the run | chiama | app/products/playbooks/client/rest.ts:125 | /finish |
| 8 | Mattermost Server | Live events | changed run | trasferisce | app/products/playbooks/actions/websocket/events.ts:23 | WEBSOCKET_PLAYBOOK_RUN_UPDATED |
| 9 | Server actions | Local actions | run after a new task | chiama | app/products/playbooks/actions/remote/checklist.ts:217 | handlePlaybookRuns( |
| 10 | Local actions | Playbook run | run and its tasks | scrive | app/products/playbooks/actions/local/run.ts:11 | handlePlaybookRun( |
| 11 | Playbook task | Playbook checklist | tasks of the run | legge | app/products/playbooks/screens/playbook_run/checklist/index.ts:39 | checklist.items.observeWithColumns |

### Playbook status update

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Post update, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Post update | Post |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the update posted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Post update | Server actions | message and reminder | chiama | app/products/playbooks/screens/post_update/post_update.tsx:189 | postStatusUpdate( |
| 2 | Server actions | REST client | message and reminder | chiama | app/products/playbooks/actions/remote/runs.ts:196 | postStatusUpdate( |
| 3 | REST client | Mattermost Server | message and reminder | chiama | app/products/playbooks/client/rest.ts:169 | update-status-dialog |

### Agent conversation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Agent chat, Agent post, Server actions, REST client, Mattermost Server, AI bot, Live events |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Agent chat | a message to the agent |
| messaggio | Live events | a post update event of the plugin |

**Effects**

| node | what |
| --- | --- |
| Agent post | the answer of the agent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Agent chat | Server actions | request of the agents | chiama | app/products/agents/screens/agent_chat/agent_chat.tsx:110 | fetchAIBots( |
| 2 | Server actions | REST client | request of the agents | chiama | app/products/agents/actions/remote/bots.ts:22 | getAIBots( |
| 3 | REST client | Mattermost Server | agents | chiama | app/products/agents/client/rest.ts:47 | /ai_bots |
| 4 | Server actions | AI bot | agents | scrive | app/products/agents/actions/remote/bots.ts:26 | handleAIBots |
| 5 | Agent chat | Server actions | direct channel with the agent | chiama | app/products/agents/screens/agent_chat/agent_chat.tsx:151 | createDirectChannel( |
| 6 | Live events | Agent post | pieces of the answer | scrive | app/products/agents/actions/websocket/index.ts:26 | streamingStore.handleWebSocketMessage( |
| 7 | Agent post | Server actions | stop of the answer | chiama | app/products/agents/components/agent_post/agent_post_new.tsx:296 | stopGeneration( |
| 8 | Server actions | REST client | stop of the answer | chiama | app/products/agents/actions/remote/generation_controls.ts:20 | stopGeneration( |
| 9 | Agent post | Server actions | tools allowed | chiama | app/products/agents/components/tool_approval_set/index.tsx:239 | submitToolApproval( |
| 10 | Server actions | REST client | tools allowed | chiama | app/products/agents/actions/remote/tool_approval.ts:26 | submitToolApproval( |
| 11 | REST client | Mattermost Server | tools allowed | chiama | app/products/agents/client/rest.ts:118 | /tool_call |

### Agent chat history list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Agent chat history, Server actions, REST client, Mattermost Server, AI thread |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Agent chat history | the chat history |

**Effects**

| node | what |
| --- | --- |
| Agent chat history | the past conversations |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Agent chat history | Server actions | request of the conversations | chiama | app/products/agents/screens/agent_threads_list/agent_threads_list.tsx:152 | fetchAIThreads( |
| 2 | Server actions | REST client | request of the conversations | chiama | app/products/agents/actions/remote/threads.ts:37 | getAIThreads( |
| 3 | REST client | Mattermost Server | conversations | chiama | app/products/agents/client/rest.ts:54 | /ai_threads |
| 4 | Server actions | AI thread | conversations | scrive | app/products/agents/actions/remote/threads.ts:49 | handleAIThreads |
| 5 | AI thread | Agent chat history | conversations | legge | app/products/agents/screens/agent_threads_list/index.ts:15 | observeAIThreads( |

### Message rewrite

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Message composer, Rewrite options, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Rewrite options | an option of rewriting |

**Effects**

| node | what |
| --- | --- |
| Message composer | the rewritten text |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Rewrite options | Server actions | message and instruction | chiama | app/products/agents/hooks/use_rewrite.ts:85 | rewriteMessage( |
| 2 | Server actions | REST client | message and instruction | chiama | app/products/agents/actions/remote/agents.ts:47 | getRewrittenMessage( |
| 3 | REST client | Mattermost Server | message and instruction | chiama | app/products/agents/client/rest.ts:170 | /posts/rewrite |
| 4 | Rewrite options | Message composer | rewritten message text | trasferisce | app/products/agents/hooks/use_rewrite.ts:122 | onSuccess(formattedResponse) |

### Channel summary

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Agent post, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Agent post | a period of the summary sheet |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | a conversation with the summary |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Agent post | Server actions | channel and period | chiama | app/products/agents/components/channel_summary_sheet/channel_summary_sheet.tsx:181 | requestChannelSummary( |
| 2 | Server actions | REST client | channel and period | chiama | app/products/agents/actions/remote/channel_summary.ts:37 | doChannelAnalysis( |
| 3 | REST client | Mattermost Server | channel and period | chiama | app/products/agents/client/rest.ts:101 | /analyze |

### Share from another Android app

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Android phone, Share module, Share to Mattermost, Share worker, Mattermost Server, Channel record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Share module | content shared to Mattermost |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the message in the channel |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Android phone | Share module | shared content | attiva | android/app/src/main/AndroidManifest.xml:113 | intent.action.SEND |
| 2 | Share to Mattermost | Share module | shared content | chiama | share_extension/index.tsx:76 | getSharedData |
| 3 | Channel record | Share to Mattermost | channels of the user | legge | share_extension/components/channel_item/index.ts:28 | observeMyChannel( |
| 4 | Share to Mattermost | Share module | message, channel and session | chiama | share_extension/index.tsx:24 | MattermostShare.close(data) |
| 5 | Share module | Share worker | message and files | attiva | libraries/@mattermost/rnshare/android/src/main/java/com/mattermost/rnshare/MattermostShareImpl.kt:72 | enqueue( |
| 6 | Share worker | Mattermost Server | files | trasferisce | libraries/@mattermost/rnshare/android/src/main/java/com/mattermost/rnshare/ShareWorker.kt:180 | /api/v4/files |
| 7 | Share worker | Mattermost Server | message | chiama | libraries/@mattermost/rnshare/android/src/main/java/com/mattermost/rnshare/ShareWorker.kt:140 | /api/v4/posts |

### Share from another iOS app

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | iPhone, Share sheet, Gekidou, Channel record, Upload session store, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Share sheet | content shared to Mattermost |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the message in the channel |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | iPhone | Share sheet | shared content | attiva | ios/MattermostShare/Info.plist:74 | com.apple.share-services |
| 2 | Share sheet | Gekidou | request of the channels | chiama | ios/MattermostShare/Services/ChannelService.swift:38 | getChannelsWithTeam |
| 3 | Share sheet | Gekidou | message and files | chiama | ios/MattermostShare/ShareViewController.swift:125 | uploadFiles( |
| 4 | Channel record | Gekidou | channels of the user | legge | ios/Gekidou/Sources/Gekidou/Storage/Database+Channels.swift:92 | getChannelsWithTeam |
| 5 | Gekidou | Upload session store | state of the upload | scrive | ios/Gekidou/Sources/Gekidou/Networking/ShareExtension.swift:82 | saveUploadSessionData |
| 6 | Gekidou | Mattermost Server | files | trasferisce | ios/Gekidou/Sources/Gekidou/Networking/ShareExtension+Post.swift:39 | /api/v4/files |
| 7 | Gekidou | Mattermost Server | message | chiama | ios/Gekidou/Sources/Gekidou/Networking/Network+Posts.swift:23 | /posts |

### Offline data wipe

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo, tecnico |
| nodes | Ephemeral mode, Database manager, File cache, Data erased, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Ephemeral mode | the allowed time offline is over |

**Effects**

| node | what |
| --- | --- |
| Data erased | the notice and the way to reconnect |
| Database manager | the local data removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Ephemeral mode | Database manager | server to wipe | chiama | app/actions/local/ephemeral_mode/wipe.ts:23 | wipeServerData( |
| 2 | Ephemeral mode | File cache | files of the server | scrive | app/actions/local/ephemeral_mode/wipe.ts:43 | deleteFileCache(serverUrl) |
| 3 | Ephemeral mode | Data erased | server wiped | attiva | app/managers/ephemeral_mode_manager/index.ts:565 | DATA_ERASED |
| 4 | Server actions | REST client | audit of the wipe | chiama | app/actions/remote/ephemeral_mode.ts:27 | logOfflinePurge( |
| 5 | REST client | Mattermost Server | audit of the wipe | chiama | app/client/rest/ephemeral_mode.ts:15 | /ephemeral_mode/purge |
| 6 | Data erased | Server actions | server to restore | chiama | app/screens/data_erased/index.tsx:104 | restoreServerAfterDatabaseWipe( |

### Local data clean-up

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico |
| nodes | Live events, Local actions, Cache clean-up |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Live events | the end of a synchronisation, when enough time has passed |

**Effects**

| node | what |
| --- | --- |
| Local actions | old messages removed from the local database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Live events | Local actions | server to clean by its retention policy | chiama | app/actions/websocket/index.ts:154 | dataRetentionCleanup( |
| 2 | Live events | Cache clean-up | server to clean by its number of days | chiama | app/actions/websocket/index.ts:155 | autoCacheCleanup( |

### Database migration and recovery

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Database manager, Server database, Server actions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Database manager | start after an update of the app |
| cambio di un dato | Database manager | a corrupted database is found |

**Effects**

| node | what |
| --- | --- |
| Server database | the schema up to date or the data loaded again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database manager | Server database | schema and migrations | scrive | app/database/manager/index.ts:167 | new SQLiteAdapter( |
| 2 | Database manager | Server actions | server to load again | chiama | app/database/recovery/index.ts:97 | restoreServerAfterDatabaseWipe( |

### Device security check

| field | value |
| --- | --- |
| area | accesso e identità |
| types | operativo |
| nodes | Security manager, Android phone, iPhone, Microsoft Intune |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Security manager | the app returns to the foreground |

**Effects**

| node | what |
| --- | --- |
| Security manager | the server opened or blocked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Security manager | Android phone | biometric request | chiama | app/managers/security_manager/index.ts:779 | Emm.authenticate( |
| 2 | Security manager | iPhone | biometric request | chiama | app/managers/security_manager/index.ts:779 | Emm.authenticate( |
| 3 | Microsoft Intune | Security manager | wipe request | attiva | app/managers/security_manager/index.ts:327 | onWipeRequested |

### Performance report

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Performance metrics, Server actions, REST client, Mattermost Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Performance metrics | a full or old batch |

**Effects**

| node | what |
| --- | --- |
| Mattermost Server | the metrics of the client |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Performance metrics | Server actions | batch of measures | chiama | app/managers/performance_metrics_manager/performance_metrics_batcher.ts:63 | sendPerformanceReport( |
| 2 | Server actions | REST client | batch of measures | chiama | app/actions/remote/performance.ts:13 | sendPerformanceReport( |
| 3 | REST client | Mattermost Server | batch of measures | chiama | app/client/rest/general.ts:126 | getPerformanceRoute() |

### Error report

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Error reporting, Sentry, iOS shell, Android shell |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Error reporting | an unhandled error |

**Effects**

| node | what |
| --- | --- |
| Sentry | the error recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Error reporting | Sentry | error of the app | chiama | app/utils/sentry.ts:85 | Sentry.captureException( |
| 2 | Android shell | Sentry | native crash | chiama | android/app/src/main/java/com/mattermost/rnbeta/MainApplication.kt:56 | RNSentrySDK.init |
| 3 | iOS shell | Sentry | native crash | chiama | ios/Mattermost/AppDelegate.swift:59 | RNSentrySDK.start |

### Hardware keyboard shortcuts

| field | value |
| --- | --- |
| area | funzioni principali |
| types | hardware |
| nodes | Hardware keyboard, Android shell, iOS shell, Hardware keyboard module, Message composer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento hardware | Android shell | Enter, Shift and Enter or the find shortcut |
| evento hardware | iOS shell | Enter, Shift and Enter or the find shortcut |

**Effects**

| node | what |
| --- | --- |
| Message composer | the message sent or a new line |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hardware keyboard | Android shell | keys | trasferisce | android/app/src/main/java/com/mattermost/rnbeta/MainActivity.kt:80 | dispatchKeyEvent |
| 2 | Hardware keyboard | iOS shell | keys | trasferisce | ios/Mattermost/AppDelegate.swift:323 | sendEnter |
| 3 | Android shell | Hardware keyboard module | keys | chiama | android/app/src/main/java/com/mattermost/rnbeta/MainActivity.kt:82 | MattermostHardwareKeyboardImpl.dispatchKeyEvent |
| 4 | Message composer | Hardware keyboard module | keys | usa | app/components/post_draft/post_input/post_input.tsx:379 | useHardwareKeyboardEvents(events) |

### Session on the device

| field | value |
| --- | --- |
| area | accesso e identità |
| types | dati |
| nodes | Keychain, Launch, Gekidou, Share to Mattermost |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Launch | a new session |

**Effects**

| node | what |
| --- | --- |
| Gekidou | the extensions call the server as the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Keychain | Gekidou | session of a server | stessa informazione | ios/Gekidou/Sources/Gekidou/Keychain.swift:113 | getCredentials(for serverUrl |
| 2 | Keychain | Share to Mattermost | session of a server | stessa informazione | share_extension/components/header/post_button.tsx:46 | getServerCredentials( |
| 3 | Launch | Keychain | session of a server | stessa informazione | app/init/credentials.ts:130 | setInternetCredentials |

### Local copy of the server's data

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Mattermost Server, Gekidou, Android notification handler, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Post | a message written by the app or by the native code |

**Effects**

| node | what |
| --- | --- |
| Post | the same message wherever it is read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mattermost Server | Post | messages | stessa informazione | app/actions/remote/post.ts:579 | fetchPosts |
| 2 | Gekidou | Post | messages of a notification | stessa informazione | ios/Gekidou/Sources/Gekidou/Storage/Database.swift:63 | Table("Post") |
| 3 | Android notification handler | Post | messages of a notification | stessa informazione | android/app/src/main/java/com/mattermost/helpers/database_extension/Post.kt:103 | INSERT INTO Post |

### Continuous check

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Contributor, Workflows, Unit tests, Detox suite, Android shell |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Workflows | a pull request or a push to main or release |

**Effects**

| node | what |
| --- | --- |
| Workflows | the checks of the pull request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Workflows | pull request | attiva | .github/workflows/ci.yml:7 | pull_request |
| 2 | Workflows | Unit tests | run of the unit tests | chiama | .github/workflows/ci.yml:121 | npm run test:ci |
| 3 | Workflows | Detox suite | type check and unit tests of the suites | chiama | .github/workflows/ci.yml:75 | npm run test:unit |
| 4 | Workflows | Android shell | native unit tests | chiama | .github/workflows/ci.yml:106 | testDebugUnitTest |

### Android release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Release engineer, Workflows, Release tooling, Google Play, AWS S3, Release channel webhook |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Workflows | a push to build-release or build-beta |

**Effects**

| node | what |
| --- | --- |
| Google Play | the build on its track |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Release engineer | Workflows | build-release branch | attiva | .github/workflows/build-android-release.yml:7 | build-release- |
| 2 | Workflows | Release tooling | build lane | chiama | .github/workflows/build-android-release.yml:56 | fastlane android build |
| 3 | Workflows | Release tooling | deploy lane | chiama | .github/workflows/build-android-release.yml:59 | fastlane android deploy |
| 4 | Release tooling | Google Play | signed package | trasferisce | fastlane/Fastfile:1189 | supply( |
| 5 | Release tooling | AWS S3 | packages | trasferisce | fastlane/Fastfile:326 | upload_file( |
| 6 | Release tooling | Release channel webhook | announcement | chiama | fastlane/Fastfile:975 | send_message_to_mattermost |

### iOS release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Release engineer, Workflows, Release tooling, App Store Connect, AWS S3, Release channel webhook, iOS shell, Sentry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Workflows | a push to build-release or build-beta |

**Effects**

| node | what |
| --- | --- |
| App Store Connect | the build in TestFlight |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Release tooling | iOS shell | build of the Xcode project | chiama | fastlane/Fastfile:777 | gym( |
| 2 | iOS shell | Sentry | debug symbols | trasferisce | ios/uploadDebugSymbols.sh:7 | sentry-cli upload-dif |
| 3 | Release engineer | Workflows | build-release branch | attiva | .github/workflows/build-ios-release.yml:7 | build-release- |
| 4 | Workflows | Release tooling | build lane | chiama | .github/workflows/build-ios-release.yml:67 | fastlane ios build |
| 5 | Workflows | Release tooling | deploy lane | chiama | .github/workflows/build-ios-release.yml:70 | fastlane ios deploy |
| 6 | Release tooling | App Store Connect | signed package | trasferisce | fastlane/Fastfile:1141 | pilot( |
| 7 | Release tooling | AWS S3 | packages | trasferisce | fastlane/Fastfile:326 | upload_file( |
| 8 | Release tooling | Release channel webhook | announcement | chiama | fastlane/Fastfile:727 | send_message_to_mattermost |

### Pull request build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Contributor, Workflows, Release tooling, AWS S3 |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Workflows | a Build App label |

**Effects**

| node | what |
| --- | --- |
| AWS S3 | the packages to install |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Workflows | label of the pull request | attiva | .github/workflows/build-pr.yml:6 | labeled |
| 2 | Workflows | Release tooling | Android build | chiama | .github/workflows/build-pr.yml:106 | fastlane android build --env android.pr |
| 3 | Workflows | Release tooling | iOS build | chiama | .github/workflows/build-pr.yml:59 | fastlane ios build --env ios.pr |
| 4 | Release tooling | AWS S3 | packages | trasferisce | fastlane/Fastfile:326 | upload_file( |

### GitHub release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Release engineer, Workflows, Release tooling, GitHub, Snyk |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Workflows | a version tag |

**Effects**

| node | what |
| --- | --- |
| GitHub | the release with the unsigned packages |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Release engineer | Workflows | tag | attiva | .github/workflows/github-release.yml:6 | v[0-9]+ |
| 2 | Workflows | Release tooling | unsigned Android build | chiama | .github/workflows/github-release.yml:95 | fastlane android unsigned |
| 3 | Workflows | Release tooling | unsigned iOS build | chiama | .github/workflows/github-release.yml:52 | fastlane ios unsigned |
| 4 | Workflows | Snyk | dependencies | chiama | .github/workflows/github-release.yml:68 | snyk sbom |
| 5 | Release tooling | GitHub | release and unsigned packages | trasferisce | fastlane/Fastfile:394 | set_github_release( |
| 6 | Workflows | GitHub | bill of materials | trasferisce | .github/workflows/github-release.yml:234 | gh release upload |

### Detox run

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Matterwick, Workflows, Server provisioner, Detox suite, Android emulator, iOS simulator, Mattermost test server, Webhook test server, Cloudflare Tunnel, Test reporting, Mattermost Test IO, Zephyr Scale, AWS S3 |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Workflows | workflow_dispatch of Matterwick |

**Effects**

| node | what |
| --- | --- |
| Mattermost Test IO | the verdict of the run |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Matterwick | Workflows | addresses of the test servers | attiva | .github/workflows/e2e-detox-pr.yml:42 | provisioned by Matterwick |
| 2 | Workflows | Server provisioner | address of a server | chiama | .github/actions/provision-e2e-servers/action.yml:116 | npm run provision |
| 3 | Server provisioner | Mattermost test server | trial licence | chiama | detox/provision/license.ts:24 | /api/v4/trial-license |
| 4 | Server provisioner | Mattermost test server | plugins | chiama | detox/provision/plugins.ts:268 | install_from_url |
| 5 | Workflows | Detox suite | specs of a shard | chiama | .github/workflows/e2e-ios-template.yml:779 | e2e:ios-test |
| 6 | Detox suite | iOS simulator | gestures | usa | detox/.detoxrc.json:59 | ios.sim.debug |
| 7 | Detox suite | Android emulator | gestures | usa | detox/.detoxrc.json:75 | android.emu.debug |
| 8 | Cloudflare Tunnel | Webhook test server | calls of the test server | trasferisce | detox/scripts/start_webhook_sidecar.sh:227 | http://127.0.0.1:3000 |
| 9 | Workflows | Test reporting | verdict of the run | chiama | .github/workflows/e2e-ios-template.yml:1249 | tsio-report-status.js |
| 10 | Detox suite | Mattermost test server | users of the tests | chiama | detox/e2e/support/server_api/user.ts:33 | apiCreateUser |
| 11 | Detox suite | Mattermost test server | check that the server answers | chiama | detox/e2e/global_setup.js:225 | system/ping |
| 12 | Workflows | Webhook test server | start | attiva | detox/scripts/start_webhook_sidecar.sh:157 | node webhook_server.js |
| 13 | Workflows | Cloudflare Tunnel | start | attiva | .github/workflows/e2e-ios-template.yml:693 | start_webhook_sidecar.sh |
| 14 | Test reporting | Mattermost Test IO | results | trasferisce | detox/utils/tsio-report-status.js:7 | test-io.test.mattermost.com |
| 15 | Test reporting | AWS S3 | reports | trasferisce | detox/utils/artifacts.js:69 | DETOX_AWS_S3_BUCKET |
| 16 | Test reporting | Zephyr Scale | executions | chiama | detox/utils/test_cases.js:104 | testcycles |

### Maestro run

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Workflows, Maestro suite, iOS simulator, Android emulator, Mattermost test server, Test reporting, Mattermost Test IO |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Workflows | the Maestro job of the end-to-end workflow |

**Effects**

| node | what |
| --- | --- |
| Mattermost Test IO | the results of the flows |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Workflows | Maestro suite | seed of the server | chiama | .github/workflows/e2e-maestro-template.yml:269 | fixtures/seed.ts |
| 2 | Maestro suite | Mattermost test server | user, team and channel | chiama | detox/maestro/fixtures/seed.ts:176 | /api/v4/users |
| 3 | Workflows | Maestro suite | batches of flows | chiama | .github/workflows/e2e-maestro-template.yml:369 | run_ci_batches.sh |
| 4 | Maestro suite | iOS simulator | gestures | usa | detox/maestro/package.json:7 | --platform ios |
| 5 | Maestro suite | Android emulator | gestures | usa | detox/maestro/package.json:8 | --platform android |
| 6 | Workflows | Test reporting | verdict of the run | chiama | .github/workflows/e2e-maestro-template.yml:713 | tsio-report-status.js |
| 7 | Test reporting | Mattermost Test IO | results | trasferisce | detox/utils/tsio-report-status.js:7 | test-io.test.mattermost.com |

### Code security analysis

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Workflows, GitHub CodeQL |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Workflows | every Sunday at midnight |
| evento del repository | Workflows | a push or pull request to master |

**Effects**

| node | what |
| --- | --- |
| GitHub CodeQL | the alerts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Workflows | GitHub CodeQL | code | chiama | .github/workflows/codeql-analysis.yml:42 | codeql-action/analyze |

### Documentation impact review

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Workflows, Anthropic |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Workflows | a pull request to main |

**Effects**

| node | what |
| --- | --- |
| Workflows | a comment and a label on the pull request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Workflows | Anthropic | diff of the pull request | chiama | .github/workflows/docs-impact-review.yml:49 | claude-code-action |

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
| npm-package | . | package.json |
| npm-package | detox | detox/package.json |
| npm-package | detox/maestro | detox/maestro/package.json |
| npm-package | libraries/@mattermost/calls-native | libraries/@mattermost/calls-native/package.json |
| npm-package | libraries/@mattermost/hardware-keyboard | libraries/@mattermost/hardware-keyboard/package.json |
| npm-package | libraries/@mattermost/rnshare | libraries/@mattermost/rnshare/package.json |
| npm-package | libraries/@mattermost/rnutils | libraries/@mattermost/rnutils/package.json |
| npm-package | libraries/@mattermost/secure-pdf-viewer | libraries/@mattermost/secure-pdf-viewer/package.json |
| gradle-build | android | android/build.gradle |
| gradle-project | android/app | android/app/build.gradle |
| gradle-project | libraries/@mattermost/calls-native/android | libraries/@mattermost/calls-native/android/build.gradle |
| gradle-project | libraries/@mattermost/hardware-keyboard/android | libraries/@mattermost/hardware-keyboard/android/build.gradle |
| gradle-project | libraries/@mattermost/rnshare/android | libraries/@mattermost/rnshare/android/build.gradle |
| gradle-project | libraries/@mattermost/rnutils/android | libraries/@mattermost/rnutils/android/build.gradle |
| gradle-project | libraries/@mattermost/secure-pdf-viewer/android | libraries/@mattermost/secure-pdf-viewer/android/build.gradle |
| gradle-build | test-runner | test-runner/build.gradle.kts |
| xcode-project | ios | ios/Mattermost.xcodeproj/project.pbxproj |
| cocoapods-project | ios | ios/Podfile |
| cocoapods-pod | ios/Gekidou | ios/Gekidou/Gekidou.podspec |
| bundler-project | . | Gemfile |
| bundler-project | fastlane | fastlane/Gemfile |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | lint | runnable | description | native_manifests |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mattermost-mobile | android | . | npm | package.json | package-lock.json | typescript, tsx, javascript, bash, python, json | `[{"tool": "node", "version": "^22.11.0 \|\| ^24.15.0", "declared_in": "package.json"}, {"tool": "node", "version": "24.15.0", "declared_in": ".nvmrc"}, {"tool": "node", "version": "24.15.0", "declared_in": ".node-version"}, {"tool": "npm", "version": "^10 \|\| ^11", "declared_in": "package.json"}, {"tool": "ruby", "version": "3.2.11", "declared_in": ".ruby-version"}]` | react-native, react, expojs, expo-router, react-navigation, react-native-elements, watermelondb, livekit, sentry, microsoft, typescript, babel, eslint, jest, testinglibrary, nodejs, npm | `{"command": "react-native start --host 127.0.0.1", "declared_in": "package.json", "port": null}` | `{"command": "NODE_OPTIONS=--max_old_space_size=12000 jest --maxWorkers=4", "declared_in": "package.json"}` | `{"command": "eslint --ignore-pattern .gitignore --ignore-pattern node_modules --quiet .", "declared_in": "package.json"}` | yes | The Mattermost mobile app in React Native and Expo: the TypeScript code of its screens, stores and actions, bundled by Metro for the Android and iOS apps. |  |
| mattermost-mobile-e2e | service | detox | npm | detox/package.json | detox/package-lock.json | typescript, javascript, bash |  | detox, jest, express, aws.s3, cloudflare, mattermost, typescript, babel, nodejs, npm | `{"command": "node webhook_server.js", "declared_in": "detox/package.json", "port": 3000}` | `{"command": "npm run test:unit", "declared_in": "detox/package.json"}` |  | yes | End-to-end tests of Mattermost Mobile with Detox, with the webhook server the suites call and the scripts that provision test servers. |  |
| mattermost-mobile-maestro |  | detox/maestro | npm | detox/maestro/package.json | detox/maestro/package-lock.json | yaml, typescript, javascript, bash | `[{"tool": "maestro", "version": "2.11.0", "declared_in": "detox/maestro/maestro-version.json"}]` | maestro, typescript, mattermost, npm |  | `{"command": "maestro test --platform ios flows/", "declared_in": "detox/maestro/package.json"}` |  | no | Maestro system-level end-to-end flows for Mattermost Mobile, with their fixtures and scripts. |  |
| @mattermost/calls-native | library | libraries/@mattermost/calls-native | npm | libraries/@mattermost/calls-native/package.json |  | typescript, kotlin, swift, objective-c |  | react-native, kotlin, swift, gradle |  |  |  | no | Native PushKit and CallKit bridge for Mattermost Calls, a React Native module. | libraries/@mattermost/calls-native/android/build.gradle, libraries/@mattermost/calls-native/mattermost-calls-native.podspec |
| mattermost-hardware-keyboard | library | libraries/@mattermost/hardware-keyboard | npm | libraries/@mattermost/hardware-keyboard/package.json |  | typescript, kotlin, swift, objective-c |  | react-native, kotlin, swift, gradle |  |  |  | no | React Native module that captures hardware keyboard events. | libraries/@mattermost/hardware-keyboard/android/build.gradle, libraries/@mattermost/hardware-keyboard/mattermost-hardware-keyboard.podspec |
| @mattermost/rnshare | library | libraries/@mattermost/rnshare | npm | libraries/@mattermost/rnshare/package.json |  | typescript, kotlin |  | react-native, kotlin, gradle, junit, robolectric |  | `{"command": "./gradlew --continue :mattermost_rnshare:testDebugUnitTest :mattermost_rnutils:testDebugUnitTest", "declared_in": ".github/workflows/ci.yml"}` |  | no | React Native module of the Mattermost share extension for Android. | libraries/@mattermost/rnshare/android/build.gradle |
| @mattermost/rnutils | library | libraries/@mattermost/rnutils | npm | libraries/@mattermost/rnutils/package.json |  | typescript, kotlin, swift, objective-c |  | react-native, kotlin, swift, gradle, junit, robolectric |  | `{"command": "./gradlew --continue :mattermost_rnshare:testDebugUnitTest :mattermost_rnutils:testDebugUnitTest", "declared_in": ".github/workflows/ci.yml"}` |  | no | Native utility functions for the Mattermost app, a React Native module for Android and iOS. | libraries/@mattermost/rnutils/android/build.gradle, libraries/@mattermost/rnutils/mattermost-rnutils.podspec |
| @mattermost/secure-pdf-viewer | library | libraries/@mattermost/secure-pdf-viewer | npm | libraries/@mattermost/secure-pdf-viewer/package.json |  | typescript, kotlin, swift, objective-c |  | react-native, kotlin, swift, gradle |  |  |  | no | Secure in-app PDF viewer component for React Native, with password protection support. | libraries/@mattermost/secure-pdf-viewer/android/build.gradle, libraries/@mattermost/secure-pdf-viewer/secure-pdf-viewer.podspec |
|  |  | android | gradle | android/build.gradle | android/buildscript-gradle.lockfile | groovy | `[{"tool": "gradle", "version": "9.0.0", "declared_in": "android/gradle/wrapper/gradle-wrapper.properties"}, {"tool": "kotlin", "version": "2.2.21", "declared_in": "android/build.gradle:8"}, {"tool": "android-sdk", "version": "36", "declared_in": "android/build.gradle:5"}, {"tool": "android-ndk", "version": "27.1.12297006", "declared_in": "android/build.gradle:11"}, {"tool": "java", "version": "17", "declared_in": ".github/workflows/ci.yml:99"}]` | gradle, android, kotlin, react-native, expojs |  |  |  | no | Root of the Android Gradle build: plugins, repositories and settings that include :app and the autolinked libraries. |  |
| :app | android | android/app | gradle | android/app/build.gradle |  | kotlin, java, xml | `[{"tool": "android-min-sdk", "version": "30", "declared_in": "android/build.gradle:4"}]` | android, react-native, expojs, kotlin, java, firebase.messaging, sentry, watermelondb, detox, gradle | `{"command": "react-native run-android", "declared_in": "package.json", "port": null}` |  |  | yes | The Android application of Mattermost Mobile: the native shell, its manifest, push notification and share code around the React Native bundle. |  |
| mattermost-mobile-test-runner |  | test-runner | gradle | test-runner/build.gradle.kts |  | kotlin | `[{"tool": "kotlin", "version": "1.9.24", "declared_in": "test-runner/build.gradle.kts:2"}]` | kotlin, gradle, junit, mockito |  |  |  | no | Kotlin JVM project that holds one JUnit test of the push notification error formatting, apart from the Android build. |  |
| Mattermost | ios | ios/Mattermost | xcode | ios/Mattermost.xcodeproj/project.pbxproj | ios/Podfile.lock | swift, objective-c | `[{"tool": "ios", "version": "18.0", "declared_in": "ios/Podfile.properties.json"}, {"tool": "swift", "version": "5.0", "declared_in": "ios/Mattermost.xcodeproj/project.pbxproj:2075"}, {"tool": "cocoapods", "version": "1.16.1", "declared_in": "Gemfile"}]` | react-native, expojs, swift, sentry, microsoft, apple, bundler | `{"command": "react-native run-ios", "declared_in": "package.json", "port": null}` |  |  | yes | The iOS application target of Mattermost Mobile: the native shell around the React Native bundle, embedding the two extensions. | ios/Podfile, Gemfile |
| NotificationService | worker | ios/NotificationService | xcode | ios/Mattermost.xcodeproj/project.pbxproj |  | swift | `[{"tool": "ios", "version": "18.0", "declared_in": "ios/Mattermost.xcodeproj/project.pbxproj:2147"}]` | swift, sentry, apple |  |  |  | yes | iOS notification service extension that processes incoming push notifications before the system shows them. |  |
| MattermostShare | ios | ios/MattermostShare | xcode | ios/Mattermost.xcodeproj/project.pbxproj |  | swift | `[{"tool": "ios", "version": "18.0", "declared_in": "ios/Mattermost.xcodeproj/project.pbxproj:2249"}]` | swift, swiftui, sentry, apple |  |  |  | yes | iOS share extension that posts content from the system share sheet to Mattermost. |  |
| Gekidou | library | ios/Gekidou | cocoapods | ios/Gekidou/Gekidou.podspec |  | swift | `[{"tool": "swift", "version": "5.9, 5.10", "declared_in": "ios/Gekidou/Gekidou.podspec:9"}]` | swift, sqlite |  |  |  | no | Gekidou core Swift library: database, network, cache and push notification code shared by the iOS app and its extensions. |  |
|  |  | fastlane | bundler | fastlane/Gemfile | fastlane/Gemfile.lock | ruby |  | ruby, bundler, aws.s3, app-store, github |  |  |  | no | Fastlane lanes and their environment files that build, sign and publish the Android and iOS apps. |  |

## 7. Edges between modules

| kind | from | to | at |
| --- | --- | --- | --- |
| npm file dependency | mattermost-mobile | @mattermost/calls-native | package.json:28 |
| npm file dependency | mattermost-mobile | mattermost-hardware-keyboard | package.json:30 |
| npm file dependency | mattermost-mobile | @mattermost/rnshare | package.json:35 |
| npm file dependency | mattermost-mobile | @mattermost/rnutils | package.json:36 |
| npm file dependency | mattermost-mobile | @mattermost/secure-pdf-viewer | package.json:37 |
| gradle subproject | android | :app | android/settings.gradle:38 |
| bundle of the JavaScript entry | :app | mattermost-mobile | android/app/build.gradle:39 |
| autolinked Gradle library (and its classes) | :app | @mattermost/rnshare | android/app/build.gradle:52 |
| autolinked Gradle library (and its classes) | :app | @mattermost/rnutils | android/app/src/main/java/com/mattermost/rnbeta/CustomPushNotification.kt:12 |
| autolinked Gradle library (and its classes) | :app | mattermost-hardware-keyboard | android/app/src/main/java/com/mattermost/rnbeta/MainActivity.kt:12 |
| bundle of the JavaScript entry | Mattermost | mattermost-mobile | ios/bundleReactNative.sh:7 |
| pod by path | Mattermost | Gekidou | ios/Podfile:84 |
| pod by path | NotificationService | Gekidou | ios/Podfile:98 |
| pod by path | MattermostShare | Gekidou | ios/Podfile:105 |
| symbolic link to one source of the app | mattermost-mobile-test-runner | :app | test-runner/src/main/kotlin/com/mattermost/helpers/push_notification/ErrorFormatting.kt |
| package under test | mattermost-mobile-e2e | :app | detox/.detoxrc.json:20 |
| package under test | mattermost-mobile-e2e | Mattermost | detox/.detoxrc.json:11 |
| Gradle subproject taken from detox/node_modules, when installed | :app | mattermost-mobile-e2e | android/settings.gradle:70 |
| gradle build | fastlane | android | fastlane/Fastfile:993 |
| xcodebuild | fastlane | Mattermost | fastlane/Fastfile:777 |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
| Mattermost Server | servizio o API | app/client/rest/tracking.ts:69 | mattermost | app/client/rest, app/client/websocket/index.ts, app/products/agents/client/rest.ts, app/products/calls/client/rest.ts, app/products/playbooks/client/rest.ts, android/app/src/main/java/com/mattermost/helpers/push_notification, android/app/src/main/java/com/mattermost/rnbeta/ReceiptDelivery.java, android/app/src/main/java/com/mattermost/rnbeta/NotificationReplyBroadcastReceiver.java, libraries/@mattermost/rnshare/android/src/main/java/com/mattermost/rnshare/ShareWorker.kt, ios/Gekidou/Sources/Gekidou/Networking |
| LiveKit | servizio o API | package.json:25, package.json:79 | livekit | app/products/calls/connection/livekit/connection.ts::newLiveKitConnection |
| Firebase Cloud Messaging | servizio o API | android/app/build.gradle:216, android/app/build.gradle:282 | firebase.messaging | android/app/src/main/java/com/mattermost/rnbeta/CustomPushNotification.kt::CustomPushNotification |
| Apple Push Notification service | servizio o API | ios/Mattermost/Mattermost.entitlements:5, ios/Mattermost/Info.plist:101 |  | ios/Mattermost/AppDelegate.swift, ios/NotificationService/NotificationService.swift, libraries/@mattermost/calls-native/ios/Source/Managers/PushKitController.swift::PushKitController |
| Sentry | servizio o API | package.json:56, ios/Podfile:97 | sentry | app/utils/sentry.ts::initializeSentry, ios/ErrorReporting/Sentry.swift::initSentryAppExt, android/app/src/main/java/com/mattermost/rnbeta/MainApplication.kt, ios/uploadDebugSymbols.sh |
| Microsoft Intune | autenticazione | ios/Podfile:90, react-native.config.js:13 | microsoft | app/managers/intune_manager/index.ts::IntuneManagerSingleton |
| Identity provider (SAML, GitLab, Google, Entra ID, OpenID) | autenticazione | app/constants/sso.ts |  | app/screens/sso/sso_authentication.tsx, app/screens/sso/sso_authentication_with_external_browser.tsx |
| App Store Connect | servizio o API | fastlane/Fastfile:1134 | app-store | fastlane/Fastfile::submit_to_testflight |
| Google Play | servizio o API | fastlane/Fastfile:1184 |  | fastlane/Fastfile::submit_to_google_play |
| AWS S3 | database | fastlane/Fastfile:2, detox/package.json:7 | aws.s3 | fastlane/Fastfile::upload_file_to_s3, detox/utils/artifacts.js |
| GitHub | servizio o API | fastlane/Fastfile:394, scripts/bump.sh:92 | github | fastlane/Fastfile::github, scripts/bump.sh |
| Github Actions | servizio o API | .github/workflows | github.actions |  |
| GitHub CodeQL | servizio o API | .github/workflows/codeql-analysis.yml:32 | github.codeql |  |
| Dependabot | servizio o API | .github/dependabot.yaml | dependabot |  |
| Snyk | servizio o API | .github/workflows/github-release.yml:68 | snyk |  |
| Anthropic | servizio o API | .github/workflows/docs-impact-review.yml:49 | anthropic |  |
| Cloudflare Tunnel | servizio o API | detox/scripts/start_webhook_sidecar.sh:192 | cloudflare | detox/scripts/start_webhook_sidecar.sh |
| Zephyr Scale | servizio o API | detox/utils/test_cases.js:104 |  | detox/utils/test_cases.js, detox/save_maestro_zephyr.js |
| Mattermost Test IO | servizio o API | detox/utils/tsio-report-status.js:7 |  | detox/utils/tsio-report-status.js |
| Release channel webhook | servizio o API | fastlane/Fastfile:1080 |  | fastlane/Fastfile::send_message_to_mattermost |

## 9. Entry points

### route

| module | method | path | handler | at | literal |
| --- | --- | --- | --- | --- | --- |
| mattermost-mobile | DEEPLINK | *serverUrl/:teamName/:path/:identifier | app/utils/deep_link/index.ts::matchChannelDeeplink | app/utils/deep_link/index.ts:209 | *serverUrl/:teamName/:path/:identifier |
| mattermost-mobile | DEEPLINK | *serverUrl/playbooks/playbooks/:playbookId | app/utils/deep_link/index.ts::matchPlaybooksDeeplink | app/utils/deep_link/index.ts:217 | playbooks/playbooks/:playbookId |
| mattermost-mobile | DEEPLINK | *serverUrl/playbooks/runs/:playbookRunId | app/utils/deep_link/index.ts::matchPlaybookRunsDeeplink | app/utils/deep_link/index.ts:225 | playbooks/runs/:playbookRunId |
| mattermost-mobile | DEEPLINK | *serverUrl/playbooks/runs/:playbookRunId/retrospective | app/utils/deep_link/index.ts::matchPlaybookRunsRetrospectiveDeeplink | app/utils/deep_link/index.ts:228 | /retrospective |
| mattermost-mobile | DEEPLINK | *serverUrl/login/one_time_link | app/utils/deep_link/index.ts::matchMagicLinkDeeplink | app/utils/deep_link/index.ts:236 | login/one_time_link |
| mattermost-mobile | DEEPLINK | *serverUrl/:teamName/pl/:postId | app/utils/deep_link/index.ts::matchPermalinkDeeplink | app/utils/deep_link/index.ts:244 | :teamName/pl/:postId |
| mattermost-mobile | DEEPLINK | :serverUrl/{:path}{/*subpath} | app/utils/deep_link/index.ts::matchServerDeepLink | app/utils/deep_link/index.ts:253 | :serverUrl/{:path} |
| mattermost-mobile-e2e | GET | / | detox/webhook_server.js::ping | detox/webhook_server.js:43 |  |
| mattermost-mobile-e2e | POST | /message_menus | detox/webhook_server.js::postMessageMenus | detox/webhook_server.js:44 |  |
| mattermost-mobile-e2e | POST | /dialog_request | detox/webhook_server.js::onDialogRequest | detox/webhook_server.js:45 |  |
| mattermost-mobile-e2e | POST | /simple_dialog_request | detox/webhook_server.js::onSimpleDialogRequest | detox/webhook_server.js:46 |  |
| mattermost-mobile-e2e | POST | /user_and_channel_dialog_request | detox/webhook_server.js::onUserAndChannelDialogRequest | detox/webhook_server.js:47 |  |
| mattermost-mobile-e2e | POST | /dialog_submit | detox/webhook_server.js::onDialogSubmit | detox/webhook_server.js:48 |  |
| mattermost-mobile-e2e | POST | /boolean_dialog_request | detox/webhook_server.js::onBooleanDialogRequest | detox/webhook_server.js:49 |  |
| mattermost-mobile-e2e | POST | /simple_dialog_error_request | detox/webhook_server.js::onSimpleDialogErrorRequest | detox/webhook_server.js:50 |  |
| mattermost-mobile-e2e | POST | /select_fields_dialog_request | detox/webhook_server.js::onSelectFieldsDialogRequest | detox/webhook_server.js:51 |  |
| mattermost-mobile-e2e | POST | /multiselect_dynamic_dialog_request | detox/webhook_server.js::onMultiselectDynamicDialogRequest | detox/webhook_server.js:52 |  |
| mattermost-mobile-e2e | POST | /dynamic_options | detox/webhook_server.js::getDynamicOptions | detox/webhook_server.js:53 |  |
| mattermost-mobile-e2e | POST | /dynamic_multiselect_options | detox/webhook_server.js::getDynamicMultiselectOptions | detox/webhook_server.js:54 |  |
| mattermost-mobile-e2e | POST | /multiform_dialog_request | detox/webhook_server.js::onMultiformDialogRequest | detox/webhook_server.js:55 |  |
| mattermost-mobile-e2e | POST | /multiform_dialog_submit | detox/webhook_server.js::onMultiformDialogSubmit | detox/webhook_server.js:56 |  |
| mattermost-mobile-e2e | POST | /field_refresh_dialog_request | detox/webhook_server.js::onFieldRefreshDialogRequest | detox/webhook_server.js:57 |  |
| mattermost-mobile-e2e | POST | /field_refresh_dialog_submit | detox/webhook_server.js::onFieldRefreshDialogSubmit | detox/webhook_server.js:58 |  |
| mattermost-mobile-e2e | POST | /slack_compatible_message_response | detox/webhook_server.js::postSlackCompatibleMessageResponse | detox/webhook_server.js:59 |  |
| mattermost-mobile-e2e | POST | /send_message_to_channel | detox/webhook_server.js::postSendMessageToChannel | detox/webhook_server.js:60 |  |
| mattermost-mobile-e2e | POST | /post_outgoing_webhook | detox/webhook_server.js::postOutgoingWebhook | detox/webhook_server.js:61 |  |
| mattermost-mobile-e2e | POST | /send_oauth_credentials | detox/webhook_server.js::postSendOauthCredentials | detox/webhook_server.js:62 |  |
| mattermost-mobile-e2e | GET | /start_oauth | detox/webhook_server.js::getStartOAuth | detox/webhook_server.js:63 |  |
| mattermost-mobile-e2e | GET | /complete_oauth | detox/webhook_server.js::getCompleteOauth | detox/webhook_server.js:64 |  |
| mattermost-mobile-e2e | POST | /postOAuthMessage | detox/webhook_server.js::postOAuthMessage | detox/webhook_server.js:65 |  |
| mattermost-mobile-e2e | POST | /mm_blocks_integration | detox/webhook_server.js::postMmBlocksIntegration | detox/webhook_server.js:66 |  |
| mattermost-mobile-e2e | POST | /mm_blocks_integration_update | detox/webhook_server.js::postMmBlocksIntegrationUpdate | detox/webhook_server.js:67 |  |
| mattermost-mobile-e2e | POST | /mm_blocks_integration_static_select | detox/webhook_server.js::postMmBlocksIntegrationStaticSelect | detox/webhook_server.js:68 |  |
| mattermost-mobile-e2e | POST | /mm_blocks_integration_echo_query | detox/webhook_server.js::postMmBlocksIntegrationEchoQuery | detox/webhook_server.js:69 |  |
| mattermost-mobile-e2e | POST | /mm_blocks_integration_echo_context | detox/webhook_server.js::postMmBlocksIntegrationEchoContext | detox/webhook_server.js:70 |  |

### page

| module | template | rendered_by | route | title | note | at |
| --- | --- | --- | --- | --- | --- | --- |
| mattermost-mobile | app/routes/index.tsx | app/init/launch.ts::determineInitialExpoRoute | / |  | redirects to the first screen |  |
| mattermost-mobile | app/routes/(unauthenticated)/onboarding.tsx | app/screens/onboarding | /(unauthenticated)/onboarding |  |  |  |
| mattermost-mobile | app/routes/(unauthenticated)/server.tsx | app/screens/server | /(unauthenticated)/server |  |  |  |
| mattermost-mobile | app/routes/(unauthenticated)/login.tsx | app/screens/login | /(unauthenticated)/login |  |  |  |
| mattermost-mobile | app/routes/(unauthenticated)/sso.tsx | app/screens/sso | /(unauthenticated)/sso |  |  |  |
| mattermost-mobile | app/routes/(unauthenticated)/mfa.tsx | app/screens/mfa | /(unauthenticated)/mfa |  |  |  |
| mattermost-mobile | app/routes/(unauthenticated)/forgot_password.tsx | app/screens/forgot_password | /(unauthenticated)/forgot_password |  |  |  |
| mattermost-mobile | app/routes/(authenticated)/(home)/index.tsx | app/routes/(authenticated)/(home)/index.tsx | /(authenticated)/(home) |  | redirects to channel_list |  |
| mattermost-mobile | app/routes/(authenticated)/(home)/channel_list.tsx | app/screens/home/channel_list | /(authenticated)/(home)/channel_list | Home |  |  |
| mattermost-mobile | app/routes/(authenticated)/(home)/search.tsx | app/screens/home/search | /(authenticated)/(home)/search | Search |  |  |
| mattermost-mobile | app/routes/(authenticated)/(home)/mentions.tsx | app/screens/home/recent_mentions | /(authenticated)/(home)/mentions | Mentions |  |  |
| mattermost-mobile | app/routes/(authenticated)/(home)/saved_messages.tsx | app/screens/home/saved_messages | /(authenticated)/(home)/saved_messages | Saved |  |  |
| mattermost-mobile | app/routes/(authenticated)/(home)/account.tsx | app/screens/home/account | /(authenticated)/(home)/account | Account |  |  |
| mattermost-mobile | app/routes/(authenticated)/agent_chat.tsx | app/products/agents/screens/agent_chat | /(authenticated)/agent_chat |  |  |  |
| mattermost-mobile | app/routes/(authenticated)/agent_threads_list.tsx | app/products/agents/screens/agent_threads_list | /(authenticated)/agent_threads_list |  |  |  |
| mattermost-mobile | app/routes/(authenticated)/call.tsx | app/products/calls/screens/call_screen | /(authenticated)/call | Call |  |  |
| mattermost-mobile | app/routes/(authenticated)/channel.tsx | app/screens/channel | /(authenticated)/channel |  |  |  |
| mattermost-mobile | app/routes/(authenticated)/code.tsx | app/screens/code | /(authenticated)/code |  |  |  |
| mattermost-mobile | app/routes/(authenticated)/custom_status_clear_after.tsx | app/screens/custom_status_clear_after | /(authenticated)/custom_status_clear_after | Clear Custom Status After |  |  |
| mattermost-mobile | app/routes/(authenticated)/data_erased.tsx | app/screens/data_erased | /(authenticated)/data_erased |  |  |  |
| mattermost-mobile | app/routes/(authenticated)/global_drafts.tsx | app/screens/global_drafts | /(authenticated)/global_drafts |  |  |  |
| mattermost-mobile | app/routes/(authenticated)/global_threads.tsx | app/screens/global_threads | /(authenticated)/global_threads |  |  |  |
| mattermost-mobile | app/routes/(authenticated)/integration_selector.tsx | app/screens/integration_selector | /(authenticated)/integration_selector |  |  |  |
| mattermost-mobile | app/routes/(authenticated)/latex.tsx | app/screens/latex | /(authenticated)/latex |  |  |  |
| mattermost-mobile | app/routes/(authenticated)/mm_blocks_content.tsx | app/screens/mm_blocks_content | /(authenticated)/mm_blocks_content | Scrollable content |  |  |
| mattermost-mobile | app/routes/(authenticated)/participant_playbooks.tsx | app/products/playbooks/screens/participant_playbooks | /(authenticated)/participant_playbooks | Playbook checklists |  |  |
| mattermost-mobile | app/routes/(authenticated)/permalink.tsx | app/screens/permalink | /(authenticated)/permalink |  |  |  |
| mattermost-mobile | app/routes/(authenticated)/playbook_add_checklist_item.tsx | app/products/playbooks/screens/playbook_run/checklist/add_checklist_item_bottom_sheet.tsx | /(authenticated)/playbook_add_checklist_item | New Task |  |  |
| mattermost-mobile | app/routes/(authenticated)/playbook_edit_checklist_item.tsx | app/products/playbooks/screens/playbook_run/checklist/edit_checklist_item_bottom_sheet.tsx | /(authenticated)/playbook_edit_checklist_item | Edit Task |  |  |
| mattermost-mobile | app/routes/(authenticated)/playbook_edit_command.tsx | app/products/playbooks/screens/edit_command | /(authenticated)/playbook_edit_command | Slash command |  |  |
| mattermost-mobile | app/routes/(authenticated)/playbook_fill_requirements.tsx | app/products/playbooks/screens/playbook_run/checklist/checklist_item/fill_requirements.tsx | /(authenticated)/playbook_fill_requirements | Complete requirements |  |  |
| mattermost-mobile | app/routes/(authenticated)/playbook_post_update.tsx | app/products/playbooks/screens/post_update | /(authenticated)/playbook_post_update | Post update |  |  |
| mattermost-mobile | app/routes/(authenticated)/playbook_rename_checklist.tsx | app/products/playbooks/screens/playbook_run/checklist/rename_checklist_bottom_sheet.tsx | /(authenticated)/playbook_rename_checklist | Rename checklist |  |  |
| mattermost-mobile | app/routes/(authenticated)/playbook_rename_run.tsx | app/products/playbooks/screens/playbook_run/rename_playbook_run_bottom_sheet.tsx | /(authenticated)/playbook_rename_run | Rename playbook run |  |  |
| mattermost-mobile | app/routes/(authenticated)/playbook_run.tsx | app/products/playbooks/screens/playbook_run | /(authenticated)/playbook_run | Playbook checklist |  |  |
| mattermost-mobile | app/routes/(authenticated)/playbook_runs.tsx | app/products/playbooks/screens/playbooks_runs | /(authenticated)/playbook_runs | Playbook checklists |  |  |
| mattermost-mobile | app/routes/(authenticated)/playbook_select_user.tsx | app/products/playbooks/screens/select_user | /(authenticated)/playbook_select_user |  |  |  |
| mattermost-mobile | app/routes/(authenticated)/playbooks_create_quick_checklist.tsx | app/products/playbooks/screens/create_quick_checklist | /(authenticated)/playbooks_create_quick_checklist | Create Checklist |  |  |
| mattermost-mobile | app/routes/(authenticated)/playbooks_select_date.tsx | app/products/playbooks/screens/select_date | /(authenticated)/playbooks_select_date | Due date |  |  |
| mattermost-mobile | app/routes/(authenticated)/playbooks_select_playbook.tsx | app/products/playbooks/screens/select_playbook | /(authenticated)/playbooks_select_playbook | New |  |  |
| mattermost-mobile | app/routes/(authenticated)/playbooks_start_a_run.tsx | app/products/playbooks/screens/start_a_run | /(authenticated)/playbooks_start_a_run | New |  |  |
| mattermost-mobile | app/routes/(authenticated)/select_team.tsx | app/screens/select_team | /(authenticated)/select_team |  |  |  |
| mattermost-mobile | app/routes/(authenticated)/show_translation.tsx | app/screens/show_translation | /(authenticated)/show_translation | Show Translation |  |  |
| mattermost-mobile | app/routes/(authenticated)/table.tsx | app/screens/table | /(authenticated)/table | Table |  |  |
| mattermost-mobile | app/routes/(authenticated)/thread.tsx | app/screens/thread | /(authenticated)/thread | Thread |  |  |
| mattermost-mobile | app/routes/(bottom_sheet)/agents_rewrite_options.tsx | app/products/agents/screens/rewrite_options | /(bottom_sheet)/agents_rewrite_options |  |  |  |
| mattermost-mobile | app/routes/(bottom_sheet)/agents_selector.tsx | app/products/agents/screens/agent_selector | /(bottom_sheet)/agents_selector |  |  |  |
| mattermost-mobile | app/routes/(bottom_sheet)/call_host_controls.tsx | app/products/calls/screens/host_controls | /(bottom_sheet)/call_host_controls |  |  |  |
| mattermost-mobile | app/routes/(bottom_sheet)/call_participants.tsx | app/products/calls/screens/participants_list | /(bottom_sheet)/call_participants |  |  |  |
| mattermost-mobile | app/routes/(bottom_sheet)/draft_scheduled_post_options.tsx | app/screens/draft_scheduled_post_options | /(bottom_sheet)/draft_scheduled_post_options |  |  |  |
| mattermost-mobile | app/routes/(bottom_sheet)/emoji_picker.tsx | app/screens/emoji_picker | /(bottom_sheet)/emoji_picker |  |  |  |
| mattermost-mobile | app/routes/(bottom_sheet)/gallery.tsx | app/screens/gallery | /(bottom_sheet)/gallery |  |  |  |
| mattermost-mobile | app/routes/(bottom_sheet)/generic_bottom_sheet.tsx | app/screens/bottom_sheet | /(bottom_sheet)/generic_bottom_sheet |  |  |  |
| mattermost-mobile | app/routes/(bottom_sheet)/post_options.tsx | app/screens/post_options | /(bottom_sheet)/post_options |  |  |  |
| mattermost-mobile | app/routes/(bottom_sheet)/post_priority_picker.tsx | app/screens/post_priority_picker | /(bottom_sheet)/post_priority_picker |  |  |  |
| mattermost-mobile | app/routes/(bottom_sheet)/reactions.tsx | app/screens/reactions | /(bottom_sheet)/reactions |  |  |  |
| mattermost-mobile | app/routes/(bottom_sheet)/scheduled_post_options.tsx | app/screens/scheduled_post_options | /(bottom_sheet)/scheduled_post_options |  |  |  |
| mattermost-mobile | app/routes/(bottom_sheet)/terms_of_service.tsx | app/screens/terms_of_service | /(bottom_sheet)/terms_of_service |  |  |  |
| mattermost-mobile | app/routes/(bottom_sheet)/thread_options.tsx | app/screens/thread_options | /(bottom_sheet)/thread_options |  |  |  |
| mattermost-mobile | app/routes/(bottom_sheet)/user_profile.tsx | app/screens/user_profile | /(bottom_sheet)/user_profile |  |  |  |
| mattermost-mobile | app/routes/(modals)/(add-server)/server.ts | app/routes/(unauthenticated)/server.tsx | /(modals)/(add-server)/server |  |  |  |
| mattermost-mobile | app/routes/(modals)/(add-server)/login.ts | app/routes/(unauthenticated)/login.tsx | /(modals)/(add-server)/login |  |  |  |
| mattermost-mobile | app/routes/(modals)/(add-server)/sso.ts | app/routes/(unauthenticated)/sso.tsx | /(modals)/(add-server)/sso |  |  |  |
| mattermost-mobile | app/routes/(modals)/(add-server)/mfa.ts | app/routes/(unauthenticated)/mfa.tsx | /(modals)/(add-server)/mfa |  |  |  |
| mattermost-mobile | app/routes/(modals)/(add-server)/forgot_password.ts | app/routes/(unauthenticated)/forgot_password.tsx | /(modals)/(add-server)/forgot_password |  |  |  |
| mattermost-mobile | app/routes/(modals)/(browse_channels)/index.tsx | app/screens/browse_channels | /(modals)/(browse_channels) | Browse channels |  |  |
| mattermost-mobile | app/routes/(modals)/(browse_channels)/create_or_edit_channel.tsx | app/screens/create_or_edit_channel | /(modals)/(browse_channels)/create_or_edit_channel | New channel |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/index.tsx | app/screens/channel_info | /(modals)/(channel_info) |  |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/channel_add_members.tsx | app/screens/channel_add_members | /(modals)/(channel_info)/channel_add_members | Add members |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/channel_configuration.tsx | app/screens/channel_configuration | /(modals)/(channel_info)/channel_configuration | Configuration |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/channel_files.tsx | app/screens/channel_files | /(modals)/(channel_info)/channel_files | Files |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/channel_notification_preferences.tsx | app/screens/channel_notification_preferences | /(modals)/(channel_info)/channel_notification_preferences | Mobile Notifications |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/channel_settings.tsx | app/screens/channel_settings | /(modals)/(channel_info)/channel_settings | Channel Settings |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/channel_share.tsx | app/screens/channel_share | /(modals)/(channel_info)/channel_share | Share with connected workspaces |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/convert_gm_to_channel.tsx | app/screens/convert_gm_to_channel | /(modals)/(channel_info)/convert_gm_to_channel | Convert to Private Channel |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/create_or_edit_channel.tsx | app/screens/create_or_edit_channel | /(modals)/(channel_info)/create_or_edit_channel |  |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/manage_channel_members.tsx | app/screens/manage_channel_members | /(modals)/(channel_info)/manage_channel_members | Members |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/pinned_messages.tsx | app/screens/pinned_messages | /(modals)/(channel_info)/pinned_messages | Pinned Messages |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/team_selector_list.tsx | app/screens/convert_gm_to_channel/team_selector_list | /(modals)/(channel_info)/team_selector_list |  |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/playbook_add_checklist_item.tsx | app/routes/(authenticated)/playbook_add_checklist_item.tsx | /(modals)/(channel_info)/playbook_add_checklist_item |  |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/playbook_edit_checklist_item.tsx | app/routes/(authenticated)/playbook_edit_checklist_item.tsx | /(modals)/(channel_info)/playbook_edit_checklist_item |  |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/playbook_edit_command.tsx | app/routes/(authenticated)/playbook_edit_command.tsx | /(modals)/(channel_info)/playbook_edit_command |  |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/playbook_fill_requirements.tsx | app/routes/(authenticated)/playbook_fill_requirements.tsx | /(modals)/(channel_info)/playbook_fill_requirements |  |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/playbook_post_update.tsx | app/routes/(authenticated)/playbook_post_update.tsx | /(modals)/(channel_info)/playbook_post_update |  |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/playbook_rename_checklist.tsx | app/routes/(authenticated)/playbook_rename_checklist.tsx | /(modals)/(channel_info)/playbook_rename_checklist |  |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/playbook_rename_run.tsx | app/routes/(authenticated)/playbook_rename_run.tsx | /(modals)/(channel_info)/playbook_rename_run |  |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/playbook_run.tsx | app/routes/(authenticated)/playbook_run.tsx | /(modals)/(channel_info)/playbook_run |  |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/playbook_runs.tsx | app/routes/(authenticated)/playbook_runs.tsx | /(modals)/(channel_info)/playbook_runs |  |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/playbook_select_user.tsx | app/routes/(authenticated)/playbook_select_user.tsx | /(modals)/(channel_info)/playbook_select_user |  |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/playbooks_select_date.tsx | app/routes/(authenticated)/playbooks_select_date.tsx | /(modals)/(channel_info)/playbooks_select_date |  |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/playbooks_select_playbook.tsx | app/routes/(authenticated)/playbooks_select_playbook.tsx | /(modals)/(channel_info)/playbooks_select_playbook |  |  |  |
| mattermost-mobile | app/routes/(modals)/(channel_info)/playbooks_start_a_run.tsx | app/routes/(authenticated)/playbooks_start_a_run.tsx | /(modals)/(channel_info)/playbooks_start_a_run |  |  |  |
| mattermost-mobile | app/routes/(modals)/(custom_status)/index.tsx | app/screens/custom_status | /(modals)/(custom_status) | Set a custom status |  |  |
| mattermost-mobile | app/routes/(modals)/(custom_status)/custom_status_clear_after.tsx | app/routes/(authenticated)/custom_status_clear_after.tsx | /(modals)/(custom_status)/custom_status_clear_after |  |  |  |
| mattermost-mobile | app/routes/(modals)/(settings)/index.tsx | app/screens/settings | /(modals)/(settings) | Settings |  |  |
| mattermost-mobile | app/routes/(modals)/(settings)/about.tsx | app/screens/settings/about | /(modals)/(settings)/about |  |  |  |
| mattermost-mobile | app/routes/(modals)/(settings)/component_library.tsx | app/screens/component_library | /(modals)/(settings)/component_library | Component library |  |  |
| mattermost-mobile | app/routes/(modals)/(settings)/integration_selector.tsx | app/routes/(authenticated)/integration_selector.tsx | /(modals)/(settings)/integration_selector |  |  |  |
| mattermost-mobile | app/routes/(modals)/(settings)/report_problem.tsx | app/screens/report_a_problem | /(modals)/(settings)/report_problem |  |  |  |
| mattermost-mobile | app/routes/(modals)/(settings)/settings_advanced.tsx | app/screens/settings/advanced | /(modals)/(settings)/settings_advanced | Advanced Settings |  |  |
| mattermost-mobile | app/routes/(modals)/(settings)/settings_display.tsx | app/screens/settings/display | /(modals)/(settings)/settings_display | Display |  |  |
| mattermost-mobile | app/routes/(modals)/(settings)/settings_display_clock.tsx | app/screens/settings/display_clock | /(modals)/(settings)/settings_display_clock | Clock Display |  |  |
| mattermost-mobile | app/routes/(modals)/(settings)/settings_display_crt.tsx | app/screens/settings/display_crt | /(modals)/(settings)/settings_display_crt | Collapsed Reply Threads |  |  |
| mattermost-mobile | app/routes/(modals)/(settings)/settings_display_theme.tsx | app/screens/settings/display_theme | /(modals)/(settings)/settings_display_theme | Theme |  |  |
| mattermost-mobile | app/routes/(modals)/(settings)/settings_display_timezone.tsx | app/screens/settings/display_timezone | /(modals)/(settings)/settings_display_timezone | Timezone |  |  |
| mattermost-mobile | app/routes/(modals)/(settings)/settings_display_timezone_select.tsx | app/screens/settings/display_timezone_select | /(modals)/(settings)/settings_display_timezone_select | Select Timezone |  |  |
| mattermost-mobile | app/routes/(modals)/(settings)/settings_notification.tsx | app/screens/settings/notifications | /(modals)/(settings)/settings_notification | Notifications |  |  |
| mattermost-mobile | app/routes/(modals)/(settings)/settings_notification_auto_responder.tsx | app/screens/settings/notification_auto_responder | /(modals)/(settings)/settings_notification_auto_responder | Automatic Replies |  |  |
| mattermost-mobile | app/routes/(modals)/(settings)/settings_notification_call.tsx | app/screens/settings/notification_call | /(modals)/(settings)/settings_notification_call | Call Notifications |  |  |
| mattermost-mobile | app/routes/(modals)/(settings)/settings_notification_email.tsx | app/screens/settings/notification_email | /(modals)/(settings)/settings_notification_email | Email Notifications |  |  |
| mattermost-mobile | app/routes/(modals)/(settings)/settings_notification_mention.tsx | app/screens/settings/notification_mention | /(modals)/(settings)/settings_notification_mention |  |  |  |
| mattermost-mobile | app/routes/(modals)/(settings)/settings_notification_push.tsx | app/screens/settings/notification_push | /(modals)/(settings)/settings_notification_push | Push Notifications |  |  |
| mattermost-mobile | app/routes/(modals)/apps_form.tsx | app/screens/apps_form | /(modals)/apps_form |  |  |  |
| mattermost-mobile | app/routes/(modals)/channel_bookmark.tsx | app/screens/channel_bookmark | /(modals)/channel_bookmark | Add a bookmark |  |  |
| mattermost-mobile | app/routes/(modals)/create_direct_message.tsx | app/screens/create_direct_message | /(modals)/create_direct_message | Create Direct Message |  |  |
| mattermost-mobile | app/routes/(modals)/create_or_edit_channel.tsx | app/screens/create_or_edit_channel | /(modals)/create_or_edit_channel | New channel |  |  |
| mattermost-mobile | app/routes/(modals)/dialog_router.tsx | app/screens/dialog_router | /(modals)/dialog_router |  |  |  |
| mattermost-mobile | app/routes/(modals)/edit_post.tsx | app/screens/edit_post | /(modals)/edit_post | Editing Message |  |  |
| mattermost-mobile | app/routes/(modals)/edit_profile.tsx | app/screens/edit_profile | /(modals)/edit_profile | Your Profile |  |  |
| mattermost-mobile | app/routes/(modals)/edit_server.tsx | app/screens/edit_server | /(modals)/edit_server | Edit Server |  |  |
| mattermost-mobile | app/routes/(modals)/find_channels.tsx | app/screens/find_channels | /(modals)/find_channels | Find Channels |  |  |
| mattermost-mobile | app/routes/(modals)/integration_selector.tsx | app/screens/integration_selector | /(modals)/integration_selector |  |  |  |
| mattermost-mobile | app/routes/(modals)/invite.tsx | app/screens/invite | /(modals)/invite | Invite |  |  |
| mattermost-mobile | app/routes/(modals)/join_team.tsx | app/screens/join_team | /(modals)/join_team | Join Another Team |  |  |
| mattermost-mobile | app/routes/(modals)/pdf_viewer.tsx | app/screens/pdf_viewer | /(modals)/pdf_viewer |  |  |  |
| mattermost-mobile | app/routes/(modals)/reschedule_draft.tsx | app/screens/reschedule_draft | /(modals)/reschedule_draft | Change Schedule |  |  |
| mattermost-mobile | share_extension/screens/share.tsx | share_extension/index.tsx |  | Share | screen of the Android share extension | share_extension/index.tsx:113 |
| mattermost-mobile | share_extension/screens/servers.tsx | share_extension/index.tsx |  | Servers | screen of the Android share extension | share_extension/index.tsx:123 |
| mattermost-mobile | share_extension/screens/channels.tsx | share_extension/index.tsx |  | Channels | screen of the Android share extension | share_extension/index.tsx:128 |
| MattermostShare | ios/MattermostShare/Views/ShareUIView.swift | ios/MattermostShare/ShareViewController.swift::showUIView |  | Share | screen of the iOS share extension | ios/MattermostShare/ShareViewController.swift:144 |
| MattermostShare | ios/MattermostShare/Views/ContentViews/ServerListView/ServerListView.swift | ios/MattermostShare/Views/ContentViews/ContentView.swift |  | Server list | view of the iOS share extension |  |
| MattermostShare | ios/MattermostShare/Views/ContentViews/ChannelListView/ChannelListView.swift | ios/MattermostShare/Views/ContentViews/ContentView.swift |  | Channel list | view of the iOS share extension |  |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| Connect | app/screens/server/form.tsx | app/screens/server/form.tsx:278 | ping, configuration and licence of the server, then the sign-in screen | app/screens/server/index.tsx::handleConnect |
| Log In | app/screens/login/form.tsx | app/screens/login/form.tsx:332 | POST /api/v4/users/login | app/screens/login/form.tsx::onLogin |
| Forgot your password? | app/screens/login/form.tsx | app/screens/login/form.tsx:401 | opens forgot_password | app/screens/login/form.tsx::onPressForgotPassword |
| {single sign-on provider} | app/screens/login/sso_options.tsx | app/screens/login/sso_options.tsx:84 | opens sso | app/screens/login/sso_options.tsx::handlePress |
| Proceed (second factor) | app/screens/mfa/index.tsx | app/screens/mfa/index.tsx:184 | POST /api/v4/users/login | app/screens/mfa/index.tsx::submit |
| Reset my password | app/screens/forgot_password/index.tsx | app/screens/forgot_password/index.tsx:217 | POST /api/v4/users/password/reset/send | app/screens/forgot_password/index.tsx::submitResetPassword |
| Log out | app/screens/home/account/components/options/logout/index.tsx | app/screens/home/account/components/options/logout/index.tsx:21 | POST /api/v4/users/logout |  |
| {channel} (channel list) | app/screens/home/channel_list/categories_list/categories/categories.tsx | app/screens/home/channel_list/categories_list/categories/categories.tsx:112 | switches to the channel |  |
| {team} (team sidebar) | app/components/team_sidebar/team_list/team_item/team_item.tsx | app/components/team_sidebar/team_list/team_item/team_item.tsx:71 | switches to the team |  |
| {channel} (browse) | app/screens/browse_channels/browse_channels.tsx | app/screens/browse_channels/browse_channels.tsx:146 | POST /api/v4/channels/{channelId}/members |  |
| Create (channel) | app/screens/create_or_edit_channel/create_or_edit_channel.tsx | app/screens/create_or_edit_channel/create_or_edit_channel.tsx:213 | POST /api/v4/channels |  |
| Start Conversation (one person) | app/screens/create_direct_message/create_direct_message.tsx | app/screens/create_direct_message/create_direct_message.tsx:163 | POST /api/v4/channels/direct |  |
| Start Conversation (group) | app/screens/create_direct_message/create_direct_message.tsx | app/screens/create_direct_message/create_direct_message.tsx:161 | POST /api/v4/channels/group |  |
| {search result} (find channels) | app/screens/find_channels/filtered_list/filtered_list.tsx | app/screens/find_channels/filtered_list/filtered_list.tsx:159 | joins if needed and switches to the channel |  |
| Send | app/components/post_draft/send_button/send_button.tsx | app/components/post_draft/send_button/send_button.tsx:97 | POST /api/v4/posts | app/hooks/handle_send_message.ts |
| Send (long press) | app/components/post_draft/send_button/send_button.tsx | app/components/post_draft/send_button/send_button.tsx:101 | opens scheduled_post_options |  |
| Send (slash command) | app/hooks/handle_send_message.ts | app/hooks/handle_send_message.ts:233 | POST /api/v4/commands/execute |  |
| Photo Library | app/screens/attachment_options/attachment_options.tsx | app/screens/attachment_options/attachment_options.tsx:186 | picks photos of the device |  |
| Take a photo | app/screens/attachment_options/attachment_options.tsx | app/screens/attachment_options/attachment_options.tsx:192 | opens the camera |  |
| Take a video | app/screens/attachment_options/attachment_options.tsx | app/screens/attachment_options/attachment_options.tsx:198 | opens the camera |  |
| Attach a file | app/screens/attachment_options/attachment_options.tsx | app/screens/attachment_options/attachment_options.tsx:204 | picks a document |  |
| Attach app logs | app/screens/attachment_options/attachment_options.tsx | app/screens/attachment_options/attachment_options.tsx:211 | attaches a zip of the logs |  |
| {message} | app/components/post_list/post/post.tsx | app/components/post_list/post/post.tsx:473 | opens the thread |  |
| {message} (long press) | app/components/post_list/post/post.tsx | app/components/post_list/post/post.tsx:474 | opens post_options |  |
| {reaction of a message} | app/components/post_list/post/body/reactions/reactions.tsx | app/components/post_list/post/body/reactions/reactions.tsx:113 | POST /api/v4/reactions |  |
| {emoji of the reaction bar} | app/screens/post_options/reaction_bar/reaction_bar.tsx | app/screens/post_options/reaction_bar/reaction_bar.tsx:56 | adds or removes a reaction |  |
| Pin to Channel | app/screens/post_options/options/pin_channel_option.tsx | app/screens/post_options/options/pin_channel_option.tsx:33 | POST /api/v4/posts/{postId}/pin or /unpin |  |
| Edit | app/screens/post_options/options/edit_option/edit_option.tsx | app/screens/post_options/options/edit_option/edit_option.tsx:31 | opens edit_post |  |
| Save (edited message) | app/screens/edit_post/edit_post.tsx | app/screens/edit_post/edit_post.tsx:392 | PUT /api/v4/posts/{postId}/patch |  |
| Delete (emptied message) | app/screens/edit_post/edit_post.tsx | app/screens/edit_post/edit_post.tsx:369 | DELETE /api/v4/posts/{postId} |  |
| Acknowledge | app/components/post_list/post/body/acknowledgements/acknowledgements.tsx | app/components/post_list/post/body/acknowledgements/acknowledgements.tsx:100 | POST /api/v4/users/{userId}/posts/{postId}/ack |  |
| Reveal (burn on read) | app/components/post_list/post/burn_on_read/unrevealed/index.tsx | app/components/post_list/post/burn_on_read/unrevealed/index.tsx:42 | GET /api/v4/posts/{postId}/reveal |  |
| Follow (thread) | app/screens/thread/thread_follow_button/thread_follow_button.tsx | app/screens/thread/thread_follow_button/thread_follow_button.tsx:70 | PUT or DELETE the following of the thread |  |
| {thread} | app/screens/global_threads/threads_list/thread/thread.tsx | app/screens/global_threads/threads_list/thread/thread.tsx:237 | opens the thread | app/screens/global_threads/threads_list/thread/thread.tsx::showThread |
| {search field} | app/screens/home/search/search.tsx | app/screens/home/search/search.tsx:472 | POST posts/search and files/search | app/screens/home/search/search.tsx::onSubmit |
| Favorite | app/components/channel_actions/favorite_box/favorite_box.tsx | app/components/channel_actions/favorite_box/favorite_box.tsx:29 | PUT the categories of the channel |  |
| Mute | app/components/channel_actions/mute_box/mute_box.tsx | app/components/channel_actions/mute_box/mute_box.tsx:28 | PUT notify_props of the membership |  |
| Leave channel | app/components/channel_actions/leave_channel_label/leave_channel_label.tsx | app/components/channel_actions/leave_channel_label/leave_channel_label.tsx:130 | DELETE the membership of the channel |  |
| Add members | app/screens/channel_add_members/channel_add_members.tsx | app/screens/channel_add_members/channel_add_members.tsx:165 | POST /api/v4/channels/{channelId}/members |  |
| Archive channel | app/screens/channel_settings/archive/archive.tsx | app/screens/channel_settings/archive/archive.tsx:113 | DELETE /api/v4/channels/{channelId} |  |
| Unarchive channel | app/screens/channel_settings/archive/archive.tsx | app/screens/channel_settings/archive/archive.tsx:132 | POST /api/v4/channels/{channelId}/restore |  |
| Save (share with workspaces) | app/screens/channel_share/channel_share.tsx | app/screens/channel_share/channel_share.tsx:191 | POST /api/v4/remotecluster/{remoteId}/channels/{channelId}/invite |  |
| Convert to Private Channel | app/screens/convert_gm_to_channel/convert_gm_to_channel_form/convert_gm_to_channel_form.tsx | app/screens/convert_gm_to_channel/convert_gm_to_channel_form/convert_gm_to_channel_form.tsx:80 | POST /api/v4/channels/{channelId}/convert_to_channel |  |
| Save (bookmark) | app/screens/channel_bookmark/index.tsx | app/screens/channel_bookmark/index.tsx:119 | POST /api/v4/channels/{channelId}/bookmarks |  |
| Delete (bookmark) | app/components/channel_bookmarks/channel_bookmark/bookmark_options.tsx | app/components/channel_bookmarks/channel_bookmark/bookmark_options.tsx:91 | DELETE the bookmark |  |
| {team} (join) | app/screens/join_team/join_team.tsx | app/screens/join_team/join_team.tsx:91 | POST /api/v4/teams/{teamId}/members |  |
| {team} (select) | app/screens/select_team/select_team.tsx | app/screens/select_team/select_team.tsx:90 | POST /api/v4/teams/{teamId}/members |  |
| Send (invitations) | app/screens/invite/actions.ts | app/screens/invite/actions.ts:82 | POST /api/v4/teams/{teamId}/invite/email |  |
| Send (guest invitations) | app/screens/invite/actions.ts | app/screens/invite/actions.ts:194 | POST /api/v4/teams/{teamId}/invite-guests/email |  |
| Save (profile) | app/screens/edit_profile/edit_profile.tsx | app/screens/edit_profile/edit_profile.tsx:156 | PUT /api/v4/users/me/patch |  |
| {presence} | app/screens/home/account/components/options/user_presence/index.tsx | app/screens/home/account/components/options/user_presence/index.tsx:75 | PUT /api/v4/users/{userId}/status |  |
| Done (custom status) | app/screens/custom_status/custom_status.tsx | app/screens/custom_status/custom_status.tsx:281 | PUT /api/v4/users/me/status/custom |  |
| {theme} | app/screens/settings/display_theme/display_theme.tsx | app/screens/settings/display_theme/display_theme.tsx:39 | PUT the preferences |  |
| {clock format} | app/screens/settings/display_clock/display_clock.tsx | app/screens/settings/display_clock/display_clock.tsx:44 | PUT the preferences |  |
| {collapsed reply threads} | app/screens/settings/display_crt/display_crt.tsx | app/screens/settings/display_crt/display_crt.tsx:43 | PUT the preferences |  |
| {timezone} | app/screens/settings/display_timezone/display_timezone.tsx | app/screens/settings/display_timezone/display_timezone.tsx:71 | PUT /api/v4/users/me/patch |  |
| Send a test notification | app/screens/settings/notifications/send_test_notification_notice/send_test_notification_notice.tsx | app/screens/settings/notifications/send_test_notification_notice/send_test_notification_notice.tsx:68 | POST /api/v4/notifications/test |  |
| Report a problem | app/screens/report_a_problem/report_problem.tsx | app/screens/report_a_problem/report_problem.tsx:208 | mail, link or share sheet with the logs |  |
| Accept (terms) | app/screens/terms_of_service/terms_of_service.tsx | app/screens/terms_of_service/terms_of_service.tsx:165 | POST /api/v4/users/me/terms_of_service |  |
| Decline (terms) | app/screens/terms_of_service/terms_of_service.tsx | app/screens/terms_of_service/terms_of_service.tsx:173 | POST /api/v4/users/me/terms_of_service |  |
| Submit (interactive dialog) | app/screens/dialog_router/dialog_router.tsx | app/screens/dialog_router/dialog_router.tsx:193 | POST /api/v4/actions/dialogs/submit |  |
| {button of an app} | app/components/post_list/post/body/content/embedded_bindings/button_binding/index.tsx | app/components/post_list/post/body/content/embedded_bindings/button_binding/index.tsx:81 | POST /plugins/com.mattermost.apps/api/v1/call |  |
| Reconnect (data erased) | app/screens/data_erased/index.tsx | app/screens/data_erased/index.tsx:141 | loads the server again | app/screens/data_erased/index.tsx::onReconnect |
| Join call | app/products/calls/components/join_call_banner/join_call_banner.tsx | app/products/calls/components/join_call_banner/join_call_banner.tsx:162 | joins the call of the channel |  |
| Dismiss (call) | app/products/calls/components/call_notification/call_notification.tsx | app/products/calls/components/call_notification/call_notification.tsx:180 | POST dismiss-notification |  |
| Record | app/products/calls/screens/call_screen/call_screen.tsx | app/products/calls/screens/call_screen/call_screen.tsx:460 | POST recording/start |  |
| Mute (participant) | app/products/calls/screens/host_controls/host_controls.tsx | app/products/calls/screens/host_controls/host_controls.tsx:128 | POST host/mute |  |
| Make host | app/products/calls/screens/host_controls/host_controls.tsx | app/products/calls/screens/host_controls/host_controls.tsx:151 | POST host/make |  |
| Remove from call | app/products/calls/screens/host_controls/host_controls.tsx | app/products/calls/screens/host_controls/host_controls.tsx:164 | POST host/remove |  |
| Start (run) | app/products/playbooks/screens/start_a_run/start_a_run.tsx | app/products/playbooks/screens/start_a_run/start_a_run.tsx:96 | POST /plugins/playbooks/api/v0/runs |  |
| Create (quick checklist) | app/products/playbooks/screens/create_quick_checklist/create_quick_checklist.tsx | app/products/playbooks/screens/create_quick_checklist/create_quick_checklist.tsx:69 | POST /plugins/playbooks/api/v0/runs |  |
| {task checkbox} | app/products/playbooks/screens/playbook_run/checklist/checklist_item/checklist_item.tsx | app/products/playbooks/screens/playbook_run/checklist/checklist_item/checklist_item.tsx:199 | PUT the state of the task |  |
| Finish | app/products/playbooks/screens/playbook_run/playbook_run.tsx | app/products/playbooks/screens/playbook_run/playbook_run.tsx:399 | PUT finish of the run |  |
| Post (update) | app/products/playbooks/screens/post_update/post_update.tsx | app/products/playbooks/screens/post_update/post_update.tsx:189 | POST update-status-dialog |  |
| Stop generating | app/products/agents/components/agent_post/agent_post_new.tsx | app/products/agents/components/agent_post/agent_post_new.tsx:296 | POST post/{postId}/stop |  |
| Regenerate | app/products/agents/components/agent_post/agent_post_new.tsx | app/products/agents/components/agent_post/agent_post_new.tsx:306 | POST post/{postId}/regenerate |  |
| Accept (tools) | app/products/agents/components/tool_approval_set/index.tsx | app/products/agents/components/tool_approval_set/index.tsx:239 | POST post/{postId}/tool_call |  |
| {period of the channel summary} | app/products/agents/components/channel_summary_sheet/channel_summary_sheet.tsx | app/products/agents/components/channel_summary_sheet/channel_summary_sheet.tsx:181 | POST channel/{channelId}/analyze |  |
| {rewrite option} | app/products/agents/hooks/use_rewrite.ts | app/products/agents/hooks/use_rewrite.ts:85 | POST /api/v4/posts/rewrite |  |
| Send (Android share) | share_extension/components/header/post_button.tsx | share_extension/components/header/post_button.tsx:49 | queues ShareWorker |  |
| Send (iOS share) | ios/MattermostShare/Views/NavigationButtons/PostButton.swift | ios/MattermostShare/Views/NavigationButtons/PostButton.swift:20 | uploads the files and posts |  |

### main

| module | symbol | how |
| --- | --- | --- |
| mattermost-mobile | index.tsx::App | AppRegistry component Mattermost, started by both shells |
| mattermost-mobile | share_extension/index.tsx::ShareExtension | AppRegistry component MattermostShare, on Android only |
| :app | android/app/src/main/java/com/mattermost/rnbeta/MainApplication.kt::MainApplication | application of the Android manifest |
| :app | android/app/src/main/java/com/mattermost/rnbeta/MainActivity.kt::MainActivity | launcher activity |
| @mattermost/rnshare | libraries/@mattermost/rnshare/android/src/main/java/com/mattermost/rnshare/ShareActivity.kt::ShareActivity | activity for SEND and SEND_MULTIPLE intents |
| Mattermost | ios/Mattermost/AppDelegate.swift::AppDelegate | application delegate |
| NotificationService | ios/NotificationService/NotificationService.swift::NotificationService | principal class of the notification service extension |
| MattermostShare | ios/MattermostShare/ShareViewController.swift::ShareViewController | view controller of the share extension |
| mattermost-mobile-e2e | detox/webhook_server.js | node webhook_server.js |
| mattermost-mobile-e2e | detox/provision/index.ts | tsx provision/index.ts |
| mattermost-mobile-maestro | detox/maestro/fixtures/seed.ts | npx tsx fixtures/seed.ts |
| fastlane | fastlane/Fastfile | bundle exec fastlane LANE |

### scheduled

| module | what | symbol | at | every |
| --- | --- | --- | --- | --- |
| mattermost-mobile | status of the known users | app/managers/websocket_manager.ts::startPeriodicStatusUpdates | app/managers/websocket_manager.ts:241 | General.STATUS_INTERVAL while a server is connected |
| mattermost-mobile | ping of the websocket | app/client/websocket/index.ts::ping | app/client/websocket/index.ts:226 | a fixed interval while connected |
| mattermost-mobile | closing of the websockets in the background | app/managers/websocket_manager.ts::startBackgroundCloseTimer | app/managers/websocket_manager.ts:352 | once, 15 seconds after the app goes to the background |
| mattermost-mobile | wipe after too long offline | app/managers/ephemeral_mode_manager/index.ts::startDisconnectionTimer | app/managers/ephemeral_mode_manager/index.ts:358 | once, at the server's threshold |
| mattermost-mobile | local notification before the session expires | app/actions/remote/session.ts::scheduleSessionNotification | app/actions/remote/session.ts:242 | scheduled when the app goes to the background |
| mattermost-mobile | CodeQL analysis | .github/workflows/codeql-analysis.yml | .github/workflows/codeql-analysis.yml:1 | 0 0 * * 0 |

### event

| what | at | calls | runs_in |
| --- | --- | --- | --- |
| websocket: posted | app/actions/websocket/event.ts:46 | posts.handleNewPostEvent |  |
| websocket: ephemeral_message | app/actions/websocket/event.ts:47 | posts.handleNewPostEvent |  |
| websocket: post_edited | app/actions/websocket/event.ts:50 | posts.handlePostEdited |  |
| websocket: post_deleted | app/actions/websocket/event.ts:53 | posts.handlePostDeleted |  |
| websocket: post_unread | app/actions/websocket/event.ts:56 | posts.handlePostUnread |  |
| websocket: post_acknowledgement_added | app/actions/websocket/event.ts:59 | posts.handlePostAcknowledgementAdded |  |
| websocket: post_acknowledgement_removed | app/actions/websocket/event.ts:62 | posts.handlePostAcknowledgementRemoved |  |
| websocket: leave_team | app/actions/websocket/event.ts:66 | teams.handleLeaveTeamEvent |  |
| websocket: update_team | app/actions/websocket/event.ts:69 | teams.handleUpdateTeamEvent |  |
| websocket: added_to_team | app/actions/websocket/event.ts:72 | teams.handleUserAddedToTeamEvent |  |
| websocket: delete_team | app/actions/websocket/event.ts:75 | teams.handleTeamArchived |  |
| websocket: restore_team | app/actions/websocket/event.ts:78 | teams.handleTeamRestored |  |
| websocket: user_added | app/actions/websocket/event.ts:82 | channel.handleUserAddedToChannelEvent |  |
| websocket: user_removed | app/actions/websocket/event.ts:85 | channel.handleUserRemovedFromChannelEvent |  |
| websocket: user_updated | app/actions/websocket/event.ts:88 | handleUserUpdatedEvent |  |
| websocket: role_updated | app/actions/websocket/event.ts:91 | handleRoleUpdatedEvent |  |
| websocket: user_role_updated | app/actions/websocket/event.ts:94 | handleUserRoleUpdatedEvent |  |
| websocket: memberrole_updated | app/actions/websocket/event.ts:97 | handleTeamMemberRoleUpdatedEvent |  |
| websocket: sidebar category created | app/actions/websocket/event.ts:101 | category.handleCategoryCreatedEvent |  |
| websocket: sidebar category updated | app/actions/websocket/event.ts:104 | category.handleCategoryUpdatedEvent |  |
| websocket: sidebar category order updated | app/actions/websocket/event.ts:107 | category.handleCategoryOrderUpdatedEvent |  |
| websocket: sidebar category deleted | app/actions/websocket/event.ts:110 | category.handleCategoryDeletedEvent |  |
| websocket: channel_created | app/actions/websocket/event.ts:114 | channel.handleChannelCreatedEvent |  |
| websocket: channel_deleted | app/actions/websocket/event.ts:117 | channel.handleChannelDeletedEvent |  |
| websocket: channel unarchived | app/actions/websocket/event.ts:120 | channel.handleChannelUnarchiveEvent |  |
| websocket: channel_updated | app/actions/websocket/event.ts:123 | channel.handleChannelUpdatedEvent |  |
| websocket: channel_converted | app/actions/websocket/event.ts:126 | channel.handleChannelConvertedEvent |  |
| websocket: channel_viewed | app/actions/websocket/event.ts:129 | channel.handleChannelViewedEvent |  |
| websocket: multiple_channels_viewed | app/actions/websocket/event.ts:132 | channel.handleMultipleChannelsViewedEvent |  |
| websocket: channel_member_updated | app/actions/websocket/event.ts:135 | channel.handleChannelMemberUpdatedEvent |  |
| websocket: channel_scheme_updated | app/actions/websocket/event.ts:138 | nothing |  |
| websocket: direct_added | app/actions/websocket/event.ts:141 | channel.handleDirectAddedEvent |  |
| websocket: group_added | app/actions/websocket/event.ts:142 | channel.handleDirectAddedEvent |  |
| websocket: preference_changed | app/actions/websocket/event.ts:146 | preferences.handlePreferenceChangedEvent |  |
| websocket: preferences_changed | app/actions/websocket/event.ts:149 | preferences.handlePreferencesChangedEvent |  |
| websocket: preferences_deleted | app/actions/websocket/event.ts:152 | preferences.handlePreferencesDeletedEvent |  |
| websocket: status_change | app/actions/websocket/event.ts:156 | handleStatusChangedEvent |  |
| websocket: typing | app/actions/websocket/event.ts:159 | handleUserTypingEvent |  |
| websocket: reaction_added | app/actions/websocket/event.ts:163 | handleReactionAddedToPostEvent |  |
| websocket: reaction_removed | app/actions/websocket/event.ts:166 | handleReactionRemovedFromPostEvent |  |
| websocket: emoji_added | app/actions/websocket/event.ts:169 | handleAddCustomEmoji |  |
| websocket: license_changed | app/actions/websocket/event.ts:173 | handleLicenseChangedEvent |  |
| websocket: config_changed | app/actions/websocket/event.ts:176 | handleConfigChangedEvent |  |
| websocket: open_dialog | app/actions/websocket/event.ts:180 | handleOpenDialogEvent |  |
| websocket: apps framework refresh bindings | app/actions/websocket/event.ts:183 | nothing |  |
| websocket: thread_updated | app/actions/websocket/event.ts:186 | handleThreadUpdatedEvent |  |
| websocket: thread_read_changed | app/actions/websocket/event.ts:189 | handleThreadReadChangedEvent |  |
| websocket: thread_follow_changed | app/actions/websocket/event.ts:192 | handleThreadFollowChangedEvent |  |
| websocket: calls channel enabled | app/actions/websocket/event.ts:197 | calls.handleCallChannelEnabled |  |
| websocket: calls channel disabled | app/actions/websocket/event.ts:200 | calls.handleCallChannelDisabled |  |
| websocket: calls user joined | app/actions/websocket/event.ts:203 | calls.handleCallUserJoined |  |
| websocket: calls user left | app/actions/websocket/event.ts:206 | calls.handleCallUserLeft |  |
| websocket: calls user muted | app/actions/websocket/event.ts:209 | calls.handleCallUserMuted |  |
| websocket: calls user unmuted | app/actions/websocket/event.ts:212 | calls.handleCallUserUnmuted |  |
| websocket: calls user voice on | app/actions/websocket/event.ts:215 | calls (voice on) |  |
| websocket: calls user voice off | app/actions/websocket/event.ts:218 | calls (voice off) |  |
| websocket: calls call start | app/actions/websocket/event.ts:221 | calls.handleCallStarted |  |
| websocket: calls screen on | app/actions/websocket/event.ts:224 | calls.handleCallScreenOn |  |
| websocket: calls screen off | app/actions/websocket/event.ts:227 | calls.handleCallScreenOff |  |
| websocket: calls raise hand | app/actions/websocket/event.ts:230 | calls.handleCallUserRaiseHand |  |
| websocket: calls unraise hand | app/actions/websocket/event.ts:233 | calls.handleCallUserUnraiseHand |  |
| websocket: calls call end | app/actions/websocket/event.ts:236 | calls.handleCallEnded |  |
| websocket: calls user reacted | app/actions/websocket/event.ts:239 | calls.handleCallUserReacted |  |
| websocket: calls job state | app/actions/websocket/event.ts:242 | calls.handleCallJobState |  |
| websocket: calls host changed | app/actions/websocket/event.ts:245 | calls.handleCallHostChanged |  |
| websocket: calls user dismissed notification | app/actions/websocket/event.ts:248 | calls.handleUserDismissedNotification |  |
| websocket: calls caption | app/actions/websocket/event.ts:251 | calls.handleCallCaption |  |
| websocket: calls host mute | app/actions/websocket/event.ts:254 | calls.handleHostMute |  |
| websocket: calls host lower hand | app/actions/websocket/event.ts:257 | calls.handleHostLowerHand |  |
| websocket: calls host removed | app/actions/websocket/event.ts:260 | calls.handleHostRemoved |  |
| websocket: calls call state | app/actions/websocket/event.ts:263 | calls.handleCallState |  |
| websocket: group received | app/actions/websocket/event.ts:266 | group.handleGroupReceivedEvent |  |
| websocket: group member add | app/actions/websocket/event.ts:269 | group.handleGroupMemberAddEvent |  |
| websocket: group member delete | app/actions/websocket/event.ts:272 | group.handleGroupMemberDeleteEvent |  |
| websocket: group associated to team | app/actions/websocket/event.ts:275 | group.handleGroupTeamAssociatedEvent |  |
| websocket: group dissociated from team | app/actions/websocket/event.ts:278 | group.handleGroupTeamDissociateEvent |  |
| websocket: group associated to channel | app/actions/websocket/event.ts:281 | nothing |  |
| websocket: group dissociated from channel | app/actions/websocket/event.ts:283 | nothing |  |
| websocket: plugin statuses changed | app/actions/websocket/event.ts:287 | nothing in this switch |  |
| websocket: plugin enabled | app/actions/websocket/event.ts:288 | handlePlaybookEvents and handleAgentsEvents |  |
| websocket: plugin disabled | app/actions/websocket/event.ts:289 | handlePlaybookEvents and handleAgentsEvents |  |
| websocket: channel bookmark created | app/actions/websocket/event.ts:294 | bookmark.handleBookmarkAddedOrDeleted |  |
| websocket: channel bookmark deleted | app/actions/websocket/event.ts:295 | bookmark.handleBookmarkAddedOrDeleted |  |
| websocket: channel bookmark updated | app/actions/websocket/event.ts:298 | bookmark.handleBookmarkEdited |  |
| websocket: channel bookmark sorted | app/actions/websocket/event.ts:301 | bookmark.handleBookmarkSorted |  |
| websocket: scheduled post created | app/actions/websocket/event.ts:306 | scheduledPost.handleCreateOrUpdateScheduledPost |  |
| websocket: scheduled post updated | app/actions/websocket/event.ts:307 | scheduledPost.handleCreateOrUpdateScheduledPost |  |
| websocket: scheduled post deleted | app/actions/websocket/event.ts:310 | scheduledPost.handleDeleteScheduledPost |  |
| websocket: custom profile attribute values updated | app/actions/websocket/event.ts:313 | handleCustomProfileAttributesValuesUpdatedEvent |  |
| websocket: custom profile attribute field updated | app/actions/websocket/event.ts:317 | handleCustomProfileAttributesFieldUpdatedEvent |  |
| websocket: custom profile attribute field created | app/actions/websocket/event.ts:318 | handleCustomProfileAttributesFieldUpdatedEvent |  |
| websocket: custom profile attribute field deleted | app/actions/websocket/event.ts:322 | handleCustomProfileAttributesFieldDeletedEvent |  |
| websocket: property field created | app/actions/websocket/event.ts:326 | handlePropertyFieldCreatedOrUpdated |  |
| websocket: property field updated | app/actions/websocket/event.ts:327 | handlePropertyFieldCreatedOrUpdated |  |
| websocket: property field deleted | app/actions/websocket/event.ts:333 | handlePropertyFieldDeleted |  |
| websocket: property values updated | app/actions/websocket/event.ts:338 | handlePropertyValuesUpdated |  |
| websocket: permission policy updated | app/actions/websocket/event.ts:345 | handlePermissionPolicyUpdatedEvent |  |
| websocket: channel access control updated | app/actions/websocket/event.ts:349 | handleChannelAccessControlUpdatedEvent |  |
| websocket: agents post update | app/actions/websocket/event.ts:354 | handleAgentPostUpdate |  |
| websocket: agents tool call status | app/actions/websocket/event.ts:355 | handleAgentPostUpdate |  |
| websocket: agents conversation updated | app/actions/websocket/event.ts:359 | handleAgentConversationUpdated |  |
| websocket: burn-on-read post revealed | app/actions/websocket/event.ts:364 | handleBoRPostRevealedEvent |  |
| websocket: burn-on-read post burned | app/actions/websocket/event.ts:367 | handleBoRPostBurnedEvent |  |
| websocket: burn-on-read all revealed | app/actions/websocket/event.ts:370 | handleBoRPostAllRevealed |  |
| websocket: post translation updated | app/actions/websocket/event.ts:375 | handlePostTranslationUpdatedEvent |  |
| websocket: file download rejected | app/actions/websocket/event.ts:380 | files.handleFileDownloadRejected |  |
| websocket: show toast | app/actions/websocket/event.ts:385 | files.handleShowToast |  |
| websocket: playbook run updated | app/products/playbooks/actions/websocket/events.ts:23 | handlePlaybookRunUpdated |  |
| websocket: playbook run created | app/products/playbooks/actions/websocket/events.ts:26 | handlePlaybookRunCreated |  |
| websocket: playbook run updated, incremental | app/products/playbooks/actions/websocket/events.ts:29 | handlePlaybookRunUpdatedIncremental |  |
| websocket: playbooks settings changed | app/products/playbooks/actions/websocket/events.ts:32 | handlePlaybooksSettingsChanged |  |
| notification opened | app/init/push_notifications.ts:66 | onNotificationOpened |  |
| device registered for push | app/init/push_notifications.ts:67 | onRemoteNotificationsRegistered |  |
| notification received in the background | app/init/push_notifications.ts:68 | onNotificationReceivedBackground |  |
| notification received in the foreground | app/init/push_notifications.ts:69 | onNotificationReceivedForeground |  |
| push on Android | android/app/src/main/java/com/mattermost/rnbeta/CustomPushNotification.kt:43 | CustomPushNotification.onReceived |  |
| reply from an Android notification | android/app/src/main/java/com/mattermost/rnbeta/NotificationReplyBroadcastReceiver.java:32 | NotificationReplyBroadcastReceiver.onReceive |  |
| dismissal of an Android notification | android/app/src/main/java/com/mattermost/rnbeta/NotificationDismissService.java:18 | NotificationDismissService.onHandleIntent |  |
| share of content on Android | android/app/src/main/AndroidManifest.xml:113 | ShareActivity |  |
| post queued by the Android share | libraries/@mattermost/rnshare/android/src/main/java/com/mattermost/rnshare/ShareWorker.kt:89 | ShareWorker.doWork |  |
| push on iOS before it is shown | ios/NotificationService/NotificationService.swift:102 | NotificationService.didReceive |  |
| remote notification of the iOS app | ios/Mattermost/AppDelegate.swift:162 | AppDelegate |  |
| VoIP push | libraries/@mattermost/calls-native/ios/Source/Managers/PushKitController.swift:41 | PushKitController.pushRegistry |  |
| reply from an iOS notification | ios/Mattermost/Extensions/RNNotificationEventHandler+HandleReplyAction.m:179 | sendReplyUsingMattermost |  |
| address that opens the app | app/routes/+native-intent.ts:58 | handleUrl |  |
| network change | app/managers/websocket_manager.ts:70 | onNetStateChange |  |
| app state change | app/managers/websocket_manager.ts:69 | onAppStateChange |  |
| server logout | app/managers/session_manager.ts:62 | onLogout |  |
| session expired | app/managers/session_manager.ts:63 | onSessionExpired |  |
| managed configuration change | app/init/managed_app.ts:52 | processConfig |  |
| ci, on a push to main or release and on a pull request | .github/workflows/ci.yml:3 |  | Github Actions |
| build-pr, on a label of a pull request | .github/workflows/build-pr.yml:6 |  | Github Actions |
| build-android-beta, on a push to build-beta branches | .github/workflows/build-android-beta.yml:5 |  | Github Actions |
| build-android-release, on a push to build-release branches | .github/workflows/build-android-release.yml:5 |  | Github Actions |
| build-ios-beta, on a push to build-beta branches | .github/workflows/build-ios-beta.yml:5 |  | Github Actions |
| build-ios-release, on a push to build-release branches | .github/workflows/build-ios-release.yml:5 |  | Github Actions |
| github-release, on a version tag or by hand | .github/workflows/github-release.yml:4 |  | Github Actions |
| CodeQL, on a push or pull request to master and by schedule | .github/workflows/codeql-analysis.yml:1 |  | Github Actions |
| e2e-detox-pr, dispatched by Matterwick | .github/workflows/e2e-detox-pr.yml:1 |  | Github Actions |
| e2e-detox, called by another workflow | .github/workflows/e2e-detox.yml:1 |  | Github Actions |
| e2e-android-template, called by another workflow | .github/workflows/e2e-android-template.yml:4 |  | Github Actions |
| e2e-ios-template, called by another workflow | .github/workflows/e2e-ios-template.yml:1 |  | Github Actions |
| e2e-maestro-pr, called by another workflow | .github/workflows/e2e-maestro-pr.yml:1 |  | Github Actions |
| e2e-maestro-template, called by another workflow | .github/workflows/e2e-maestro-template.yml:1 |  | Github Actions |
| e2e-flake-verify, by hand | .github/workflows/e2e-flake-verify.yml:18 |  | Github Actions |
| e2e-fork-policy, on labels of a pull request and by hand | .github/workflows/e2e-fork-policy.yml:1 |  | Github Actions |
| e2e-label-manager, on a pull request | .github/workflows/e2e-label-manager.yml:1 |  | Github Actions |
| e2e-tests-autofix-on-merge, when the E2E workflow ends | .github/workflows/e2e-tests-autofix-on-merge.yml:10 |  | Github Actions |
| e2e-tests-rerun, when the E2E workflow ends | .github/workflows/e2e-tests-rerun.yml:6 |  | Github Actions |
| cmt-provisioner, on a push to build-release branches and by hand | .github/workflows/cmt-provisioner.yml:6 |  | Github Actions |
| compatibility-matrix-testing, by hand | .github/workflows/compatibility-matrix-testing.yml:1 |  | Github Actions |
| docs-impact-review, on a pull request to main | .github/workflows/docs-impact-review.yml:1 |  | Github Actions |
| pr-test-analysis, on a pull request and by hand | .github/workflows/pr-test-analysis.yml:2 |  | Github Actions |
| pr-test-analysis-override, on a comment | .github/workflows/pr-test-analysis-override.yml:1 |  | Github Actions |
| validate-intune-clean, on a pull request that touches the iOS project or the manifests | .github/workflows/validate-intune-clean.yml:2 |  | Github Actions |
| pre-commit hook | .husky/pre-commit:1 |  | husky |

### test

| module | at | runner | note |
| --- | --- | --- | --- |
| mattermost-mobile | app/routes/+native-intent.test.ts | jest |  |
| mattermost-mobile | app/routes/(authenticated)/code.test.tsx | jest |  |
| mattermost-mobile | app/utils/deep_link/index.test.ts | jest |  |
| mattermost-mobile | share_extension/components/content_view/attachments/single.test.tsx | jest |  |
| mattermost-mobile | share_extension/components/content_view/attachments/shared_upload_item.test.tsx | jest |  |
| mattermost-mobile | .github/actions/generate-specs/split-tests.test.js | jest |  |
| mattermost-mobile | .github/actions/compute-e2e-build-fingerprint/paths.test.js | jest |  |
| mattermost-mobile-e2e | detox/e2e/support/classification_test_helper.test.ts | node --test |  |
| mattermost-mobile-e2e | detox/e2e/support/server_api/client.test.ts | node --test |  |
| mattermost-mobile-e2e | detox/e2e/support/server_api/common.test.ts | node --test |  |
| mattermost-mobile-e2e | detox/e2e/support/server_api/pool_guard.test.ts | node --test |  |
| mattermost-mobile-e2e | detox/e2e/support/server_api/system.test.ts | node --test |  |
| mattermost-mobile-e2e | detox/e2e/support/server_baseline.test.ts | node --test |  |
| mattermost-mobile-e2e | detox/e2e/support/utils/synchronization.test.ts | node --test |  |
| mattermost-mobile-e2e | detox/e2e/support/utils/transport_retry.test.ts | node --test |  |
| mattermost-mobile-e2e | detox/provision/plugins.test.ts | node --test |  |
| mattermost-mobile-e2e | detox/shared/server-baseline.test.ts | node --test |  |
| mattermost-mobile-e2e | detox/utils | node --test | 18 files *.test.js |
| mattermost-mobile-e2e | detox/e2e/test/products | detox | 165 files under agents, calls and channels |
| mattermost-mobile-maestro | detox/maestro/flows | maestro | 24 flows in account, calls, channels, multi_device and timezone |
| @mattermost/rnshare | libraries/@mattermost/rnshare/android/src/test/java/com/mattermost/rnshare/helpers/RealPathUtilTest.kt | gradle test (JUnit, Robolectric) |  |
| @mattermost/rnutils | libraries/@mattermost/rnutils/android/src/test/java/com/mattermost/rnutils/helpers/RealPathUtilTest.kt | gradle test (JUnit, Robolectric) |  |
| mattermost-mobile-test-runner | test-runner/src/test/kotlin/com/mattermost/helpers/push_notification/GeneralErrorHandlingTest.kt | gradle test (JUnit) |  |
| Gekidou | ios/Gekidou/Tests/GekidouTests/DatabaseSafeIterationTests.swift | XCTest |  |
| Gekidou | ios/Gekidou/Tests/GekidouTests/GekidouTests.swift | XCTest |  |
| :app | android/app/src/androidTest/java/com/mattermost/rnbeta/DetoxTest.java | androidx.test (started by Detox) |  |

## 10. Routes and their callers

| module | method | path | caller | note | handler |
| --- | --- | --- | --- | --- | --- |
| mattermost-mobile | NAVIGATE | /(authenticated)/(home)/channel_list | app/actions/local/channel.ts:95 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/channel | app/actions/local/channel.ts:100 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/global_drafts | app/actions/local/draft.ts:54 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/global_drafts | app/actions/local/draft.ts:65 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/global_threads | app/actions/local/thread.ts:49 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/thread | app/actions/local/thread.ts:111 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/integration_selector | app/components/autocomplete_selector/index.tsx:217 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/mm_blocks_content | app/components/block_renderer/layout_blocks.tsx:250 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/channel_add_members | app/components/channel_actions/add_members_box/add_members_box.tsx:35 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/convert_gm_to_channel | app/components/channel_actions/convert_to_channel/convert_to_channel_label.tsx:21 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info) | app/components/channel_actions/info_box/index.tsx:27 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(browse_channels)/create_or_edit_channel | app/components/channel_actions/set_header_box/set_header.tsx:27 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/create_or_edit_channel | app/components/channel_actions/set_header_box/set_header.tsx:32 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/channel_bookmark | app/components/channel_bookmarks/add_bookmark.tsx:98 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/channel_bookmark | app/components/channel_bookmarks/bookmark_type.tsx:25 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/channel_bookmark | app/components/channel_bookmarks/channel_bookmark/bookmark_options.tsx:149 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/show_translation | app/components/common_post_options/show_translation_option.tsx:25 |  |  |
| mattermost-mobile | NAVIGATE | /(bottom_sheet)/draft_scheduled_post_options | app/components/draft_scheduled_post/draft_scheduled_post.tsx:102 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/reschedule_draft | app/components/draft_scheduled_post/draft_scheduled_post_actions/rescheduled_draft.tsx:39 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/integration_selector | app/components/floating_input/floating_autocomplete_selector/floating_autocomplete_selector.tsx:158 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/code | app/components/markdown/markdown_code_block/index.tsx:110 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/latex | app/components/markdown/markdown_latex_block/index.tsx:120 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/table | app/components/markdown/markdown_table/index.tsx:234 |  |  |
| mattermost-mobile | NAVIGATE | /(bottom_sheet)/scheduled_post_options | app/components/post_draft/draft_input/draft_input.tsx:211 |  |  |
| mattermost-mobile | NAVIGATE | /(bottom_sheet)/post_priority_picker | app/components/post_draft/quick_actions/post_priority_action/index.tsx:42 |  |  |
| mattermost-mobile | NAVIGATE | /(bottom_sheet)/post_options | app/components/post_list/combined_user_activity/combined_user_activity.tsx:109 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/apps_form | app/components/post_list/post/body/content/embedded_bindings/button_binding/index.tsx:109 |  |  |
| mattermost-mobile | NAVIGATE | /(bottom_sheet)/emoji_picker | app/components/post_list/post/body/reactions/reactions.tsx:105 |  |  |
| mattermost-mobile | NAVIGATE | /(bottom_sheet)/reactions | app/components/post_list/post/body/reactions/reactions.tsx:127 |  |  |
| mattermost-mobile | NAVIGATE | /(bottom_sheet)/post_options | app/components/post_list/post/post.tsx:269 |  |  |
| mattermost-mobile | NAVIGATE | /(bottom_sheet)/post_options | app/components/post_list/thread_overview/thread_overview.tsx:73 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/(home)/channel_list | app/hooks/android_home_tab_back_handler.ts:13 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/apps_form | app/hooks/apps.ts:78 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/data_erased | app/managers/ephemeral_mode_manager/index.ts:565 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/dialog_router | app/managers/integrations_manager.ts:137 |  |  |
| mattermost-mobile | NAVIGATE | /(bottom_sheet)/agents_rewrite_options | app/products/agents/components/ai_rewrite_action/index.tsx:46 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/agent_chat | app/products/agents/screens/navigation.ts:8 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/agent_threads_list | app/products/agents/screens/navigation.ts:12 |  |  |
| mattermost-mobile | NAVIGATE | /(bottom_sheet)/agents_selector | app/products/agents/screens/rewrite_options/rewrite_options.tsx:270 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/call | app/products/calls/actions/calls.ts:315 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/call | app/products/calls/actions/calls.ts:323 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/thread | app/products/calls/actions/calls.ts:804 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/call | app/products/calls/components/current_call_bar/current_call_bar.tsx:164 |  |  |
| mattermost-mobile | NAVIGATE | /(bottom_sheet)/call_host_controls | app/products/calls/hooks.ts:256 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/call | app/products/calls/hooks.ts:326 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/call | app/products/calls/hooks.ts:342 |  |  |
| mattermost-mobile | NAVIGATE | /(bottom_sheet)/call_participants | app/products/calls/screens/call_screen/call_screen.tsx:531 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/playbook_runs | app/products/playbooks/screens/navigation.ts:19 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/playbook_runs | app/products/playbooks/screens/navigation.ts:23 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/participant_playbooks | app/products/playbooks/screens/navigation.ts:31 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/playbook_run | app/products/playbooks/screens/navigation.ts:36 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/playbook_run | app/products/playbooks/screens/navigation.ts:39 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/playbook_post_update | app/products/playbooks/screens/navigation.ts:59 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/playbook_post_update | app/products/playbooks/screens/navigation.ts:63 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/playbook_edit_command | app/products/playbooks/screens/navigation.ts:76 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/playbook_edit_command | app/products/playbooks/screens/navigation.ts:80 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/playbook_rename_checklist | app/products/playbooks/screens/navigation.ts:92 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/playbook_rename_checklist | app/products/playbooks/screens/navigation.ts:96 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/playbook_add_checklist_item | app/products/playbooks/screens/navigation.ts:107 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/playbook_add_checklist_item | app/products/playbooks/screens/navigation.ts:111 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/playbook_edit_checklist_item | app/products/playbooks/screens/navigation.ts:124 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/playbook_edit_checklist_item | app/products/playbooks/screens/navigation.ts:127 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/playbook_fill_requirements | app/products/playbooks/screens/navigation.ts:141 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/playbook_fill_requirements | app/products/playbooks/screens/navigation.ts:145 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/playbook_rename_run | app/products/playbooks/screens/navigation.ts:161 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/playbook_rename_run | app/products/playbooks/screens/navigation.ts:165 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/playbook_select_user | app/products/playbooks/screens/navigation.ts:183 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/playbook_select_user | app/products/playbooks/screens/navigation.ts:187 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/playbooks_select_date | app/products/playbooks/screens/navigation.ts:199 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/playbooks_select_date | app/products/playbooks/screens/navigation.ts:203 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/playbooks_select_playbook | app/products/playbooks/screens/navigation.ts:212 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/playbooks_select_playbook | app/products/playbooks/screens/navigation.ts:215 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/playbooks_start_a_run | app/products/playbooks/screens/navigation.ts:224 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/playbooks_start_a_run | app/products/playbooks/screens/navigation.ts:228 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/playbooks_create_quick_checklist | app/products/playbooks/screens/navigation.ts:239 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/integration_selector | app/products/playbooks/screens/playbook_run/components/property_select_field.tsx:128 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(browse_channels)/create_or_edit_channel | app/screens/browse_channels/browse_channels.tsx:93 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info) | app/screens/channel/header/header.tsx:173 |  |  |
| mattermost-mobile | NAVIGATE | /(bottom_sheet)/emoji_picker | app/screens/channel_bookmark/components/bookmark_detail.tsx:87 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/channel_share | app/screens/channel_configuration/share_with_connected_workspaces/share_with_connected_workspaces.tsx:71 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/channel_add_members | app/screens/channel_info/options/add_members/add_members.tsx:23 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/channel_files | app/screens/channel_info/options/channel_files/channel_files.tsx:24 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/channel_settings | app/screens/channel_info/options/channel_settings/index.tsx:24 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/manage_channel_members | app/screens/channel_info/options/members/members.tsx:23 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/channel_notification_preferences | app/screens/channel_info/options/notification_preference/notification_preference.tsx:77 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/pinned_messages | app/screens/channel_info/options/pinned_messages/pinned_messages.tsx:24 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/channel_configuration | app/screens/channel_settings/channel_configuration_option.tsx:22 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/create_or_edit_channel | app/screens/channel_settings/channel_info.tsx:23 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(channel_info)/team_selector_list | app/screens/convert_gm_to_channel/team_selector.tsx:40 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/custom_status_clear_after | app/screens/custom_status/custom_status.tsx:240 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(custom_status)/custom_status_clear_after | app/screens/custom_status/custom_status.tsx:242 |  |  |
| mattermost-mobile | NAVIGATE | /(bottom_sheet)/emoji_picker | app/screens/custom_status/custom_status.tsx:304 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(browse_channels) | app/screens/find_channels/quick_options/quick_options.tsx:38 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/create_or_edit_channel | app/screens/find_channels/quick_options/quick_options.tsx:43 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/create_direct_message | app/screens/find_channels/quick_options/quick_options.tsx:48 |  |  |
| mattermost-mobile | NAVIGATE | /(bottom_sheet)/thread_options | app/screens/global_threads/threads_list/thread/thread.tsx:156 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(custom_status) | app/screens/home/account/components/options/custom_status/index.tsx:79 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(settings) | app/screens/home/account/components/options/settings/index.tsx:16 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/edit_profile | app/screens/home/account/components/options/your_profile/index.tsx:24 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(browse_channels) | app/screens/home/channel_list/categories_list/header/plus_menu/index.tsx:21 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/create_or_edit_channel | app/screens/home/channel_list/categories_list/header/plus_menu/index.tsx:26 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/create_direct_message | app/screens/home/channel_list/categories_list/header/plus_menu/index.tsx:32 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/invite | app/screens/home/channel_list/categories_list/header/plus_menu/index.tsx:38 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/find_channels | app/screens/home/channel_list/categories_list/subheader/search_field/index.tsx:45 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/select_team | app/screens/home/channel_list/channel_list.tsx:148 |  |  |
| mattermost-mobile | NAVIGATE | /(bottom_sheet)/terms_of_service | app/screens/home/channel_list/channel_list.tsx:163 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/find_channels | app/screens/home/hooks/use_home_effects.ts:50 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(settings)/integration_selector | app/screens/invite/selection.tsx:300 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/(home) | app/screens/login/form.tsx:135 |  |  |
| mattermost-mobile | NAVIGATE | /(unauthenticated)/mfa | app/screens/login/form.tsx:139 |  |  |
| mattermost-mobile | NAVIGATE | /(unauthenticated)/forgot_password | app/screens/login/form.tsx:292 |  |  |
| mattermost-mobile | NAVIGATE | /(unauthenticated)/sso | app/screens/login/index.tsx:132 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/(home) | app/screens/mfa/index.tsx:103 |  |  |
| mattermost-mobile | NAVIGATE | /(bottom_sheet)/generic_bottom_sheet | app/screens/navigation.ts:146 |  |  |
| mattermost-mobile | NAVIGATE | /(unauthenticated)/server | app/screens/onboarding/index.tsx:75 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/edit_post | app/screens/post_options/options/edit_option/edit_option.tsx:31 |  |  |
| mattermost-mobile | NAVIGATE | /(bottom_sheet)/emoji_picker | app/screens/post_options/reaction_bar/reaction_bar.tsx:62 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/(home) | app/screens/select_team/select_team.tsx:116 |  |  |
| mattermost-mobile | NAVIGATE | /(unauthenticated)/login | app/screens/server/index.tsx:218 | or sso, as the server's options say |  |
| mattermost-mobile | NAVIGATE | /(modals)/(settings)/component_library | app/screens/settings/advanced/advanced.tsx:71 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(settings)/settings_display_theme | app/screens/settings/display/display.tsx:66 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(settings)/settings_display_clock | app/screens/settings/display/display.tsx:70 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(settings)/settings_display_timezone | app/screens/settings/display/display.tsx:74 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(settings)/settings_display_crt | app/screens/settings/display/display.tsx:78 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(settings)/settings_display_timezone_select | app/screens/settings/display_timezone/display_timezone.tsx:55 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(settings)/settings_notification_mention | app/screens/settings/notifications/notifications.tsx:107 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(settings)/settings_notification_push | app/screens/settings/notifications/notifications.tsx:111 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(settings)/settings_notification_call | app/screens/settings/notifications/notifications.tsx:115 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(settings)/settings_notification_auto_responder | app/screens/settings/notifications/notifications.tsx:119 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(settings)/settings_notification_email | app/screens/settings/notifications/notifications.tsx:123 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(settings)/report_problem | app/screens/settings/report_problem/report_problem.tsx:34 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(settings)/settings_notification | app/screens/settings/settings.tsx:36 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(settings)/settings_display | app/screens/settings/settings.tsx:40 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(settings)/about | app/screens/settings/settings.tsx:46 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(settings)/settings_advanced | app/screens/settings/settings.tsx:50 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/(home) | app/screens/sso/index.tsx:118 |  |  |
| mattermost-mobile | NAVIGATE | /(bottom_sheet)/gallery | app/utils/gallery/index.ts:167 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/pdf_viewer | app/utils/navigation/index.tsx:118 |  |  |
| mattermost-mobile | NAVIGATE | /(bottom_sheet)/user_profile | app/utils/navigation/index.tsx:128 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/apps_form | app/utils/navigation/index.tsx:151 |  |  |
| mattermost-mobile | NAVIGATE | /(authenticated)/permalink | app/utils/permalink/index.ts:24 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(add-server)/server | app/utils/server/index.ts:50 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/(add-server)/login | app/utils/server/index.ts:108 | or sso, as the server's options say |  |
| mattermost-mobile | NAVIGATE | /(modals)/edit_server | app/utils/server/index.ts:129 |  |  |
| mattermost-mobile | NAVIGATE | /(modals)/join_team | app/utils/team_menu.ts:13 |  |  |
| mattermost-mobile-e2e | POST | /dialog_submit | detox/utils/webhook_utils.js:7 | address given to the test server, which calls it | detox/webhook_server.js::onDialogSubmit |
| mattermost-mobile-e2e | POST | /dialog_submit | detox/utils/webhook_utils.js:179 |  | detox/webhook_server.js::onDialogSubmit |
| mattermost-mobile-e2e | POST | /dialog_submit | detox/utils/webhook_utils.js:195 |  | detox/webhook_server.js::onDialogSubmit |
| mattermost-mobile-e2e | POST | /dialog_submit | detox/utils/webhook_utils.js:241 |  | detox/webhook_server.js::onDialogSubmit |
| mattermost-mobile-e2e | POST | /dialog_submit | detox/utils/webhook_utils.js:268 |  | detox/webhook_server.js::onDialogSubmit |
| mattermost-mobile-e2e | POST | /dialog_submit | detox/utils/webhook_utils.js:356 |  | detox/webhook_server.js::onDialogSubmit |
| mattermost-mobile-e2e | POST | /dynamic_options | detox/utils/webhook_utils.js:391 |  | detox/webhook_server.js::getDynamicOptions |
| mattermost-mobile-e2e | POST | /dynamic_multiselect_options | detox/utils/webhook_utils.js:401 |  | detox/webhook_server.js::getDynamicMultiselectOptions |
| mattermost-mobile-e2e | POST | /multiform_dialog_submit | detox/utils/webhook_utils.js:575 |  | detox/webhook_server.js::onMultiformDialogSubmit |
| mattermost-mobile-e2e | POST | /field_refresh_dialog_submit | detox/utils/webhook_utils.js:729 |  | detox/webhook_server.js::onFieldRefreshDialogSubmit |
| mattermost-mobile-e2e | GET | / | detox/scripts/start_webhook_sidecar.sh:236 |  | detox/webhook_server.js::ping |

## 11. Calls to external services

| method | path | to | what | caller |
| --- | --- | --- | --- | --- |
| POST | /api/v4/access_control/decisions/actions/search | Mattermost Server |  | app/client/rest/access_control.ts:20 |
| POST | /plugins/com.mattermost.apps/api/v1/call | Mattermost Server |  | app/client/rest/apps.ts:25 |
| GET | /plugins/com.mattermost.apps/api/v1/bindings | Mattermost Server |  | app/client/rest/apps.ts:39 |
| GET | /api/v4/users/{userId}/teams/{teamId}/channels/categories | Mattermost Server |  | app/client/rest/categories.ts:16 |
| GET | /api/v4/users/{userId}/teams/{teamId}/channels/categories/order | Mattermost Server |  | app/client/rest/categories.ts:22 |
| GET | /api/v4/users/{userId}/teams/{teamId}/channels/categories/{categoryId} | Mattermost Server |  | app/client/rest/categories.ts:28 |
| PUT | /api/v4/users/{userId}/teams/{teamId}/channels/categories | Mattermost Server |  | app/client/rest/categories.ts:35 |
| POST | /api/v4/channels/{channelId}/bookmarks | Mattermost Server |  | app/client/rest/channel_bookmark.ts:33 |
| PATCH | /api/v4/channels/{channelId}/bookmarks/{bookmarkId} | Mattermost Server |  | app/client/rest/channel_bookmark.ts:44 |
| POST | /api/v4/channels/{channelId}/bookmarks/{bookmarkId}/sort_order | Mattermost Server |  | app/client/rest/channel_bookmark.ts:55 |
| DELETE | /api/v4/channels/{channelId}/bookmarks/{bookmarkId} | Mattermost Server |  | app/client/rest/channel_bookmark.ts:66 |
| GET | /api/v4/channels/{channelId}/bookmarks | Mattermost Server |  | app/client/rest/channel_bookmark.ts:76 |
| GET | /api/v4/channels | Mattermost Server |  | app/client/rest/channels.ts:75 |
| GET | /api/v4/users/me/channels | Mattermost Server |  | app/client/rest/channels.ts:87 |
| GET | /api/v4/users/me/channel_members | Mattermost Server |  | app/client/rest/channels.ts:99 |
| GET | /api/v4/teams/{teamId}/channels/managed_categories | Mattermost Server |  | app/client/rest/channels.ts:106 |
| POST | /api/v4/channels | Mattermost Server |  | app/client/rest/channels.ts:117 |
| POST | /api/v4/channels/direct | Mattermost Server |  | app/client/rest/channels.ts:124 |
| POST | /api/v4/channels/group | Mattermost Server |  | app/client/rest/channels.ts:131 |
| DELETE | /api/v4/channels/{channelId} | Mattermost Server |  | app/client/rest/channels.ts:138 |
| POST | /api/v4/channels/{channelId}/restore | Mattermost Server |  | app/client/rest/channels.ts:145 |
| PUT | /api/v4/channels/{channelId} | Mattermost Server |  | app/client/rest/channels.ts:152 |
| PUT | /api/v4/channels/{channelId}/privacy | Mattermost Server |  | app/client/rest/channels.ts:163 |
| PUT | /api/v4/channels/{channelId}/patch | Mattermost Server |  | app/client/rest/channels.ts:170 |
| PUT | /api/v4/channels/{channelId}/members/{userId}/notify_props | Mattermost Server |  | app/client/rest/channels.ts:177 |
| PUT | /api/v4/channels/{channelId}/members/me/autotranslation | Mattermost Server |  | app/client/rest/channels.ts:188 |
| GET | /api/v4/channels/{channelId} | Mattermost Server |  | app/client/rest/channels.ts:195 |
| GET | /api/v4/teams/{teamId}/channels/name/{channelName} | Mattermost Server |  | app/client/rest/channels.ts:202 |
| GET | /api/v4/teams/name/{teamName}/channels/name/{channelName} | Mattermost Server |  | app/client/rest/channels.ts:211 |
| GET | /api/v4/teams/{teamId}/channels | Mattermost Server |  | app/client/rest/channels.ts:218 |
| GET | /api/v4/teams/{teamId}/channels/deleted | Mattermost Server |  | app/client/rest/channels.ts:228 |
| GET | /api/v4/sharedchannels/{teamId} | Mattermost Server |  | app/client/rest/channels.ts:238 |
| GET | /api/v4/remotecluster | Mattermost Server |  | app/client/rest/channels.ts:259 |
| GET | /api/v4/sharedchannels/{channelId}/remotes | Mattermost Server |  | app/client/rest/channels.ts:266 |
| POST | /api/v4/remotecluster/{remoteId}/channels/{channelId}/invite | Mattermost Server |  | app/client/rest/channels.ts:273 |
| POST | /api/v4/remotecluster/{remoteId}/channels/{channelId}/uninvite | Mattermost Server |  | app/client/rest/channels.ts:280 |
| GET | /api/v4/users/me/teams/{teamId}/channels | Mattermost Server |  | app/client/rest/channels.ts:287 |
| GET | /api/v4/channels/{channelId}/members/me | Mattermost Server |  | app/client/rest/channels.ts:297 |
| GET | /api/v4/users/me/teams/{teamId}/channels/members | Mattermost Server |  | app/client/rest/channels.ts:304 |
| GET | /api/v4/channels/{channelId}/members | Mattermost Server |  | app/client/rest/channels.ts:311 |
| GET | /api/v4/channels/{channelId}/timezones | Mattermost Server |  | app/client/rest/channels.ts:318 |
| GET | /api/v4/channels/{channelId}/members/{userId} | Mattermost Server |  | app/client/rest/channels.ts:325 |
| POST | /api/v4/channels/{channelId}/members/ids | Mattermost Server |  | app/client/rest/channels.ts:332 |
| POST | /api/v4/channels/{channelId}/members | Mattermost Server |  | app/client/rest/channels.ts:340 |
| DELETE | /api/v4/channels/{channelId}/members/{userId} | Mattermost Server |  | app/client/rest/channels.ts:347 |
| GET | /api/v4/channels/{channelId}/stats | Mattermost Server |  | app/client/rest/channels.ts:354 |
| GET | /api/v4/channels/{channelId}/member_counts_by_group | Mattermost Server |  | app/client/rest/channels.ts:361 |
| GET | /api/v4/channels/{channelId}/access_control/attributes | Mattermost Server |  | app/client/rest/channels.ts:368 |
| POST | /api/v4/channels/members/me/view | Mattermost Server |  | app/client/rest/channels.ts:377 |
| GET | /api/v4/teams/{teamId}/channels/autocomplete | Mattermost Server |  | app/client/rest/channels.ts:384 |
| GET | /api/v4/teams/{teamId}/channels/search_autocomplete | Mattermost Server |  | app/client/rest/channels.ts:391 |
| POST | /api/v4/teams/{teamId}/channels/search | Mattermost Server |  | app/client/rest/channels.ts:398 |
| POST | /api/v4/teams/{teamId}/channels/search_archived | Mattermost Server |  | app/client/rest/channels.ts:405 |
| POST | /api/v4/channels/search | Mattermost Server |  | app/client/rest/channels.ts:423 |
| PUT | /api/v4/channels/{channelId}/members/{userId}/schemeRoles | Mattermost Server |  | app/client/rest/channels.ts:435 |
| GET | /api/v4/channels/{channelId}/members/{userId} | Mattermost Server |  | app/client/rest/channels.ts:442 |
| GET | /api/v4/channels/{channelId}/common_teams | Mattermost Server |  | app/client/rest/channels.ts:449 |
| POST | /api/v4/channels/{channelId}/convert_to_channel | Mattermost Server |  | app/client/rest/channels.ts:463 |
| GET | /api/v4/custom_profile_attributes/fields | Mattermost Server |  | app/client/rest/custom_profile_attributes.ts:16 |
| GET | /api/v4/users/{userId}/custom_profile_attributes | Mattermost Server |  | app/client/rest/custom_profile_attributes.ts:23 |
| PATCH | /api/v4/custom_profile_attributes/values | Mattermost Server |  | app/client/rest/custom_profile_attributes.ts:29 |
| GET | /api/v4/emoji/{id} | Mattermost Server |  | app/client/rest/emojis.ts:23 |
| GET | /api/v4/emoji/name/{name} | Mattermost Server |  | app/client/rest/emojis.ts:30 |
| GET | /api/v4/emoji | Mattermost Server |  | app/client/rest/emojis.ts:37 |
| POST | /api/v4/emoji/search | Mattermost Server |  | app/client/rest/emojis.ts:52 |
| GET | /api/v4/emoji/autocomplete | Mattermost Server |  | app/client/rest/emojis.ts:59 |
| POST | /api/v4/ephemeral_mode/purge | Mattermost Server |  | app/client/rest/ephemeral_mode.ts:15 |
| POST | /api/v4/ephemeral_mode/cleanup | Mattermost Server |  | app/client/rest/ephemeral_mode.ts:22 |
| POST | /api/v4/ephemeral_mode/wipe | Mattermost Server |  | app/client/rest/ephemeral_mode.ts:29 |
| GET | /api/v4/files/{fileId}/link | Mattermost Server |  | app/client/rest/files.ts:58 |
| GET | /api/v4/files/{fileId}/info | Mattermost Server |  | app/client/rest/files.ts:65 |
| POST | /api/v4/files | Mattermost Server | multipart upload | app/client/rest/files.ts:98 |
| POST | /api/v4/teams/{teamId}/files/search or /api/v4/files/search | Mattermost Server |  | app/client/rest/files.ts:105 |
| GET | /api/v4/files/{fileId} | Mattermost Server | download | app/actions/remote/file.ts:16 |
| GET | /api/v4/users/{userId}/image | Mattermost Server | download of a profile picture | app/actions/remote/file.ts:21 |
| GET | /api/v4/system/ping | Mattermost Server |  | app/client/rest/general.ts:33 |
| POST | /api/v4/logs | Mattermost Server |  | app/client/rest/general.ts:45 |
| GET | /api/v4/config/client | Mattermost Server |  | app/client/rest/general.ts:62 |
| GET | /api/v4/license/client | Mattermost Server |  | app/client/rest/general.ts:69 |
| GET | /api/v4/license/load_metric | Mattermost Server |  | app/client/rest/general.ts:76 |
| GET | /api/v4/system/timezones | Mattermost Server |  | app/client/rest/general.ts:83 |
| GET | /api/v4/data_retention/policy | Mattermost Server |  | app/client/rest/general.ts:90 |
| GET | /api/v4/users/{userId}/data_retention/team_policies | Mattermost Server |  | app/client/rest/general.ts:97 |
| GET | /api/v4/users/{userId}/data_retention/channel_policies | Mattermost Server |  | app/client/rest/general.ts:104 |
| POST | /api/v4/roles/names | Mattermost Server |  | app/client/rest/general.ts:111 |
| GET | /api/v4/redirect_location | Mattermost Server |  | app/client/rest/general.ts:121 |
| POST | /api/v4/client_perf | Mattermost Server |  | app/client/rest/general.ts:126 |
| GET | /api/v4/groups | Mattermost Server |  | app/client/rest/groups.ts:20 |
| GET | /api/v4/channels/{channelId}/groups | Mattermost Server |  | app/client/rest/groups.ts:34 |
| GET | /api/v4/teams/{teamId}/groups | Mattermost Server |  | app/client/rest/groups.ts:45 |
| GET | /api/v4/users/{userId}/groups | Mattermost Server |  | app/client/rest/groups.ts:52 |
| GET | /api/v4/commands | Mattermost Server |  | app/client/rest/integrations.ts:24 |
| GET | /api/v4/teams/{teamId}/commands/autocomplete_suggestions | Mattermost Server |  | app/client/rest/integrations.ts:31 |
| GET | /api/v4/teams/{teamId}/commands/autocomplete | Mattermost Server |  | app/client/rest/integrations.ts:38 |
| POST | /api/v4/commands/execute | Mattermost Server |  | app/client/rest/integrations.ts:45 |
| POST | /api/v4/commands | Mattermost Server |  | app/client/rest/integrations.ts:52 |
| POST | /api/v4/actions/dialogs/submit | Mattermost Server |  | app/client/rest/integrations.ts:59 |
| POST | /api/v4/actions/dialogs/lookup | Mattermost Server |  | app/client/rest/integrations.ts:66 |
| POST | /api/v4/actions/dialogs/execute | Mattermost Server |  | app/client/rest/integrations.ts:73 |
| POST | /plugins/com.mattermost.nps/api/v1/give_feedback | Mattermost Server |  | app/client/rest/nps.ts:15 |
| GET | /api/v4/plugins/webapp | Mattermost Server |  | app/client/rest/plugins.ts:13 |
| POST | /api/v4/posts | Mattermost Server |  | app/client/rest/posts.ts:45 |
| PUT | /api/v4/posts/{postId} | Mattermost Server |  | app/client/rest/posts.ts:52 |
| GET | /api/v4/posts/{postId} | Mattermost Server |  | app/client/rest/posts.ts:59 |
| PUT | /api/v4/posts/{postId}/patch | Mattermost Server |  | app/client/rest/posts.ts:66 |
| DELETE | /api/v4/posts/{postId} | Mattermost Server |  | app/client/rest/posts.ts:73 |
| DELETE | /api/v4/posts/{postId}/burn | Mattermost Server |  | app/client/rest/posts.ts:80 |
| GET | /api/v4/posts/{postId}/thread | Mattermost Server |  | app/client/rest/posts.ts:96 |
| GET | /api/v4/channels/{channelId}/posts | Mattermost Server | a page | app/client/rest/posts.ts:103 |
| GET | /api/v4/channels/{channelId}/posts | Mattermost Server | since a time | app/client/rest/posts.ts:110 |
| GET | /api/v4/channels/{channelId}/posts | Mattermost Server | before a post | app/client/rest/posts.ts:117 |
| GET | /api/v4/channels/{channelId}/posts | Mattermost Server | after a post | app/client/rest/posts.ts:124 |
| GET | /api/v4/posts/{postId}/files/info | Mattermost Server |  | app/client/rest/posts.ts:131 |
| GET | /api/v4/users/{userId}/posts/flagged | Mattermost Server |  | app/client/rest/posts.ts:138 |
| GET | /api/v4/channels/{channelId}/pinned | Mattermost Server |  | app/client/rest/posts.ts:145 |
| POST | /api/v4/users/{userId}/posts/{postId}/set_unread | Mattermost Server |  | app/client/rest/posts.ts:155 |
| POST | /api/v4/posts/{postId}/pin | Mattermost Server |  | app/client/rest/posts.ts:162 |
| POST | /api/v4/posts/{postId}/unpin | Mattermost Server |  | app/client/rest/posts.ts:169 |
| POST | /api/v4/reactions | Mattermost Server |  | app/client/rest/posts.ts:176 |
| DELETE | /api/v4/users/{userId}/posts/{postId}/reactions/{emojiName} | Mattermost Server |  | app/client/rest/posts.ts:183 |
| GET | /api/v4/posts/{postId}/reactions | Mattermost Server |  | app/client/rest/posts.ts:190 |
| POST | /api/v4/teams/{teamId}/posts/search or /api/v4/posts/search | Mattermost Server |  | app/client/rest/posts.ts:197 |
| POST | /api/v4/posts/{postId}/actions/{actionId} | Mattermost Server |  | app/client/rest/posts.ts:221 |
| POST | /api/v4/users/{userId}/posts/{postId}/ack | Mattermost Server |  | app/client/rest/posts.ts:228 |
| DELETE | /api/v4/users/{userId}/posts/{postId}/ack | Mattermost Server |  | app/client/rest/posts.ts:235 |
| POST | /api/v4/notifications/test | Mattermost Server |  | app/client/rest/posts.ts:242 |
| GET | /api/v4/posts/{postId}/reveal | Mattermost Server |  | app/client/rest/posts.ts:249 |
| GET | /api/v4/posts/{postId}/info | Mattermost Server |  | app/client/rest/posts.ts:256 |
| PUT | /api/v4/users/{userId}/preferences | Mattermost Server |  | app/client/rest/preferences.ts:15 |
| GET | /api/v4/users/me/preferences | Mattermost Server |  | app/client/rest/preferences.ts:22 |
| POST | /api/v4/users/{userId}/preferences/delete | Mattermost Server |  | app/client/rest/preferences.ts:29 |
| GET | /api/v4/properties/groups/{groupName}/{objectType}/values/{targetId} | Mattermost Server |  | app/client/rest/properties.ts:19 |
| GET | /api/v4/properties/groups/{groupName}/{objectType}/fields | Mattermost Server |  | app/client/rest/properties.ts:27 |
| POST | /api/v4/properties/groups/{groupName}/fields/search | Mattermost Server |  | app/client/rest/properties.ts:32 |
| GET | /api/v4/properties/groups/{groupName}/system/values | Mattermost Server |  | app/client/rest/properties.ts:37 |
| PATCH | /api/v4/properties/groups/{groupName}/{objectType}/values/{targetId} | Mattermost Server |  | app/client/rest/properties.ts:49 |
| POST | /api/v4/posts/schedule | Mattermost Server |  | app/client/rest/scheduled_post.ts:22 |
| PUT | /api/v4/posts/schedule/{scheduledPostId} | Mattermost Server |  | app/client/rest/scheduled_post.ts:38 |
| GET | /api/v4/posts/scheduled/team/{teamId} | Mattermost Server |  | app/client/rest/scheduled_post.ts:49 |
| DELETE | /api/v4/posts/schedule/{scheduledPostId} | Mattermost Server |  | app/client/rest/scheduled_post.ts:60 |
| POST | /api/v4/teams | Mattermost Server |  | app/client/rest/teams.ts:38 |
| DELETE | /api/v4/teams/{teamId} | Mattermost Server |  | app/client/rest/teams.ts:45 |
| PUT | /api/v4/teams/{teamId} | Mattermost Server |  | app/client/rest/teams.ts:52 |
| PUT | /api/v4/teams/{teamId}/patch | Mattermost Server |  | app/client/rest/teams.ts:59 |
| GET | /api/v4/teams | Mattermost Server |  | app/client/rest/teams.ts:66 |
| GET | /api/v4/teams/{teamId} | Mattermost Server |  | app/client/rest/teams.ts:73 |
| GET | /api/v4/teams/name/{teamName} | Mattermost Server |  | app/client/rest/teams.ts:80 |
| GET | /api/v4/users/me/teams | Mattermost Server |  | app/client/rest/teams.ts:87 |
| GET | /api/v4/users/{userId}/teams | Mattermost Server |  | app/client/rest/teams.ts:94 |
| GET | /api/v4/users/me/teams/members | Mattermost Server |  | app/client/rest/teams.ts:101 |
| GET | /api/v4/teams/{teamId}/members | Mattermost Server |  | app/client/rest/teams.ts:108 |
| GET | /api/v4/teams/{teamId}/members/{userId} | Mattermost Server |  | app/client/rest/teams.ts:115 |
| POST | /api/v4/teams/{teamId}/members/ids | Mattermost Server |  | app/client/rest/teams.ts:122 |
| POST | /api/v4/teams/{teamId}/members | Mattermost Server |  | app/client/rest/teams.ts:130 |
| POST | /api/v4/teams/{teamId}/members/batch | Mattermost Server |  | app/client/rest/teams.ts:140 |
| POST | /api/v4/teams/{teamId}/invite/email | Mattermost Server |  | app/client/rest/teams.ts:147 |
| POST | /api/v4/teams/{teamId}/invite-guests/email | Mattermost Server |  | app/client/rest/teams.ts:160 |
| POST | /api/v4/teams/members/invite | Mattermost Server |  | app/client/rest/teams.ts:168 |
| DELETE | /api/v4/teams/{teamId}/members/{userId} | Mattermost Server |  | app/client/rest/teams.ts:175 |
| GET | /api/v4/teams/{teamId}/stats | Mattermost Server |  | app/client/rest/teams.ts:182 |
| GET | /api/v4/users/{userId}/teams/{teamId}/threads | Mattermost Server |  | app/client/rest/threads.ts:46 |
| GET | /api/v4/users/{userId}/teams/{teamId}/threads/{threadId} | Mattermost Server |  | app/client/rest/threads.ts:53 |
| PUT | /api/v4/users/{userId}/teams/{teamId}/threads/{threadId}/read/{timestamp} | Mattermost Server |  | app/client/rest/threads.ts:61 |
| POST | /api/v4/users/{userId}/teams/{teamId}/threads/{threadId}/set_unread/{postId} | Mattermost Server |  | app/client/rest/threads.ts:69 |
| PUT | /api/v4/users/{userId}/teams/{teamId}/threads/read | Mattermost Server |  | app/client/rest/threads.ts:77 |
| PUT or DELETE | /api/v4/users/{userId}/teams/{teamId}/threads/{threadId}/following | Mattermost Server |  | app/client/rest/threads.ts:85 |
| POST | /api/v4/users/me/terms_of_service | Mattermost Server |  | app/client/rest/tos.ts:14 |
| GET | /api/v4/terms_of_service | Mattermost Server |  | app/client/rest/tos.ts:21 |
| POST | /api/v4/users | Mattermost Server |  | app/client/rest/users.ts:69 |
| PUT | /api/v4/users/me/patch | Mattermost Server |  | app/client/rest/users.ts:76 |
| PUT | /api/v4/users/{userId}/patch | Mattermost Server |  | app/client/rest/users.ts:83 |
| PUT | /api/v4/users/{userId} | Mattermost Server |  | app/client/rest/users.ts:90 |
| POST | /api/v4/users/{userId}/demote | Mattermost Server |  | app/client/rest/users.ts:97 |
| GET | /api/v4/users/known | Mattermost Server |  | app/client/rest/users.ts:104 |
| POST | /api/v4/users/password/reset/send | Mattermost Server |  | app/client/rest/users.ts:111 |
| DELETE | /api/v4/users/{userId}/image | Mattermost Server |  | app/client/rest/users.ts:118 |
| POST | /api/v4/users/login | Mattermost Server | user and password | app/client/rest/users.ts:137 |
| POST | /api/v4/users/login | Mattermost Server | by id | app/client/rest/users.ts:159 |
| POST | /oauth/intune | Mattermost Server |  | app/client/rest/users.ts:179 |
| POST | /api/v4/users/login | Mattermost Server | magic link | app/client/rest/users.ts:199 |
| POST | /api/v4/users/logout | Mattermost Server |  | app/client/rest/users.ts:213 |
| POST | /api/v4/users/login/type | Mattermost Server |  | app/client/rest/users.ts:222 |
| GET | /api/v4/users | Mattermost Server | a page | app/client/rest/users.ts:229 |
| POST | /api/v4/users/ids | Mattermost Server |  | app/client/rest/users.ts:236 |
| POST | /api/v4/users/usernames | Mattermost Server |  | app/client/rest/users.ts:243 |
| GET | /api/v4/users | Mattermost Server | in a team | app/client/rest/users.ts:250 |
| GET | /api/v4/users | Mattermost Server | not in a team | app/client/rest/users.ts:262 |
| GET | /api/v4/users | Mattermost Server | without a team | app/client/rest/users.ts:269 |
| GET | /api/v4/users | Mattermost Server | in a channel | app/client/rest/users.ts:277 |
| POST | /api/v4/users/group_channels | Mattermost Server |  | app/client/rest/users.ts:284 |
| GET | /api/v4/users | Mattermost Server | not in a channel | app/client/rest/users.ts:296 |
| GET | /api/v4/users/me | Mattermost Server |  | app/client/rest/users.ts:303 |
| GET | /api/v4/users/{userId} | Mattermost Server |  | app/client/rest/users.ts:310 |
| GET | /api/v4/custom_profile_attributes/fields | Mattermost Server |  | app/client/rest/users.ts:317 |
| GET | /api/v4/users/username/{username} | Mattermost Server |  | app/client/rest/users.ts:324 |
| GET | /api/v4/users/email/{email} | Mattermost Server |  | app/client/rest/users.ts:331 |
| GET | /api/v4/users/autocomplete | Mattermost Server |  | app/client/rest/users.ts:363 |
| GET | /api/v4/users/{userId}/sessions | Mattermost Server |  | app/client/rest/users.ts:370 |
| GET | /api/v4/users/sessions/attributes/manifest | Mattermost Server |  | app/client/rest/users.ts:380 |
| POST | /api/v4/users/mfa | Mattermost Server |  | app/client/rest/users.ts:387 |
| PUT | /api/v4/users/sessions/device | Mattermost Server |  | app/client/rest/users.ts:406 |
| POST | /api/v4/users/search | Mattermost Server |  | app/client/rest/users.ts:417 |
| POST | /api/v4/users/status/ids | Mattermost Server |  | app/client/rest/users.ts:424 |
| GET | /api/v4/users/{userId}/status | Mattermost Server |  | app/client/rest/users.ts:431 |
| PUT | /api/v4/users/{userId}/status | Mattermost Server |  | app/client/rest/users.ts:438 |
| PUT | /api/v4/users/me/status/custom | Mattermost Server |  | app/client/rest/users.ts:445 |
| DELETE | /api/v4/users/me/status/custom | Mattermost Server |  | app/client/rest/users.ts:452 |
| POST | /api/v4/users/me/status/custom/recent/delete | Mattermost Server |  | app/client/rest/users.ts:459 |
| POST | /api/v4/users/login/sso/code-exchange | Mattermost Server |  | app/client/rest/users.ts:473 |
| POST | /api/v4/users/{userId}/image | Mattermost Server | upload of the profile picture | app/actions/remote/user.ts:776 |
| WEBSOCKET | /api/v4/websocket | Mattermost Server |  | app/client/websocket/index.ts:157 |
| WEBSOCKET | /api/v4/websocket | Mattermost Server | signalling of a call | app/products/calls/connection/websocket_client.ts:71 |
| GET | /plugins/mattermost-ai/ai_bots | Mattermost Server |  | app/products/agents/client/rest.ts:47 |
| GET | /plugins/mattermost-ai/ai_threads | Mattermost Server |  | app/products/agents/client/rest.ts:54 |
| GET | /api/v4/agents | Mattermost Server |  | app/products/agents/client/rest.ts:61 |
| POST | /plugins/mattermost-ai/post/{postId}/stop | Mattermost Server |  | app/products/agents/client/rest.ts:74 |
| POST | /plugins/mattermost-ai/post/{postId}/regenerate | Mattermost Server |  | app/products/agents/client/rest.ts:81 |
| POST | /plugins/mattermost-ai/post/{postId}/loop_in_agent | Mattermost Server |  | app/products/agents/client/rest.ts:88 |
| POST | /plugins/mattermost-ai/channel/{channelId}/analyze | Mattermost Server |  | app/products/agents/client/rest.ts:101 |
| POST | /plugins/mattermost-ai/post/{postId}/tool_call | Mattermost Server |  | app/products/agents/client/rest.ts:118 |
| GET | /plugins/mattermost-ai/post/{postId}/tool_call_private | Mattermost Server |  | app/products/agents/client/rest.ts:128 |
| GET | /plugins/mattermost-ai/post/{postId}/tool_result_private | Mattermost Server |  | app/products/agents/client/rest.ts:135 |
| POST | /plugins/mattermost-ai/post/{postId}/tool_result | Mattermost Server |  | app/products/agents/client/rest.ts:142 |
| GET | /plugins/mattermost-ai/conversations/{conversationId} | Mattermost Server |  | app/products/agents/client/rest.ts:152 |
| POST | /api/v4/posts/rewrite | Mattermost Server |  | app/products/agents/client/rest.ts:170 |
| GET | /api/v4/agents/status | Mattermost Server |  | app/products/agents/client/rest.ts:186 |
| GET | /plugins/com.mattermost.calls/version | Mattermost Server |  | app/products/calls/client/rest.ts:35 |
| GET | /plugins/com.mattermost.calls/channels | Mattermost Server |  | app/products/calls/client/rest.ts:46 |
| GET | /plugins/com.mattermost.calls/{channelId} | Mattermost Server |  | app/products/calls/client/rest.ts:53 |
| GET | /plugins/com.mattermost.calls/config | Mattermost Server |  | app/products/calls/client/rest.ts:60 |
| POST | /plugins/com.mattermost.calls/livekit-token | Mattermost Server |  | app/products/calls/client/rest.ts:67 |
| GET | /plugins/com.mattermost.calls/version | Mattermost Server |  | app/products/calls/client/rest.ts:81 |
| POST | /plugins/com.mattermost.calls/{channelId} | Mattermost Server |  | app/products/calls/client/rest.ts:91 |
| POST | /plugins/com.mattermost.calls/calls/{channelId}/end | Mattermost Server |  | app/products/calls/client/rest.ts:98 |
| GET | /plugins/com.mattermost.calls/turn-credentials | Mattermost Server |  | app/products/calls/client/rest.ts:105 |
| POST | /plugins/com.mattermost.calls/calls/{callId}/recording/start | Mattermost Server |  | app/products/calls/client/rest.ts:112 |
| POST | /plugins/com.mattermost.calls/calls/{callId}/recording/stop | Mattermost Server |  | app/products/calls/client/rest.ts:119 |
| POST | /plugins/com.mattermost.calls/calls/{channelId}/dismiss-notification | Mattermost Server |  | app/products/calls/client/rest.ts:126 |
| POST | /plugins/com.mattermost.calls/calls/{callId}/host/make | Mattermost Server |  | app/products/calls/client/rest.ts:133 |
| POST | /plugins/com.mattermost.calls/calls/{callId}/host/mute | Mattermost Server |  | app/products/calls/client/rest.ts:143 |
| POST | /plugins/com.mattermost.calls/calls/{callId}/host/mute-others | Mattermost Server |  | app/products/calls/client/rest.ts:153 |
| POST | /plugins/com.mattermost.calls/calls/{callId}/host/screen-off | Mattermost Server |  | app/products/calls/client/rest.ts:160 |
| POST | /plugins/com.mattermost.calls/calls/{callId}/host/lower-hand | Mattermost Server |  | app/products/calls/client/rest.ts:170 |
| POST | /plugins/com.mattermost.calls/calls/{callId}/host/remove | Mattermost Server |  | app/products/calls/client/rest.ts:180 |
| GET | /plugins/playbooks/api/v0/playbooks | Mattermost Server |  | app/products/playbooks/client/rest.ts:70 |
| GET | /plugins/playbooks/api/v0/runs | Mattermost Server |  | app/products/playbooks/client/rest.ts:80 |
| GET | /plugins/playbooks/api/v0/runs/{runId} | Mattermost Server |  | app/products/playbooks/client/rest.ts:88 |
| GET | /plugins/playbooks/api/v0/runs/{runId}/metadata | Mattermost Server |  | app/products/playbooks/client/rest.ts:95 |
| PATCH | /plugins/playbooks/api/v0/runs/{runId} | Mattermost Server |  | app/products/playbooks/client/rest.ts:102 |
| PUT | /plugins/playbooks/api/v0/runs/{runId}/checklists/{checklistNumber}/rename | Mattermost Server |  | app/products/playbooks/client/rest.ts:109 |
| POST | /plugins/playbooks/api/v0/runs/{runId}/owner | Mattermost Server |  | app/products/playbooks/client/rest.ts:116 |
| PUT | /plugins/playbooks/api/v0/runs/{runId}/finish | Mattermost Server |  | app/products/playbooks/client/rest.ts:125 |
| POST | /plugins/playbooks/api/v0/runs | Mattermost Server |  | app/products/playbooks/client/rest.ts:139 |
| POST | /plugins/playbooks/api/v0/runs/{runId}/update-status-dialog | Mattermost Server |  | app/products/playbooks/client/rest.ts:169 |
| PUT | /plugins/playbooks/api/v0/runs/{runId}/checklists/{checklistNumber}/item/{itemNumber}/state | Mattermost Server |  | app/products/playbooks/client/rest.ts:183 |
| PUT | /plugins/playbooks/api/v0/runs/{runId}/checklists/{checklistNumber}/item/{itemNumber}/skip | Mattermost Server |  | app/products/playbooks/client/rest.ts:196 |
| PUT | /plugins/playbooks/api/v0/runs/{runId}/checklists/{checklistNumber}/item/{itemNumber}/restore | Mattermost Server |  | app/products/playbooks/client/rest.ts:203 |
| PUT | /plugins/playbooks/api/v0/runs/{runId}/checklists/{checklistNumber}/item/{itemNumber}/assignee | Mattermost Server |  | app/products/playbooks/client/rest.ts:217 |
| PUT | /plugins/playbooks/api/v0/runs/{runId}/checklists/{checklistNumber}/item/{itemNumber}/duedate | Mattermost Server |  | app/products/playbooks/client/rest.ts:224 |
| POST | /plugins/playbooks/api/v0/runs/{runId}/checklists/{checklistNumber}/add | Mattermost Server |  | app/products/playbooks/client/rest.ts:231 |
| PUT | /plugins/playbooks/api/v0/runs/{runId}/checklists/{checklistNumber}/item/{itemNumber} | Mattermost Server |  | app/products/playbooks/client/rest.ts:238 |
| DELETE | /plugins/playbooks/api/v0/runs/{runId}/checklists/{checklistNumber}/item/{itemNumber} | Mattermost Server |  | app/products/playbooks/client/rest.ts:245 |
| POST | /plugins/playbooks/api/v0/runs/{runId}/checklists/{checklistNumber}/item/{itemNumber}/run | Mattermost Server |  | app/products/playbooks/client/rest.ts:253 |
| PUT | /plugins/playbooks/api/v0/runs/{runId}/checklists/{checklistNumber}/item/{itemNumber}/command | Mattermost Server |  | app/products/playbooks/client/rest.ts:262 |
| GET | /plugins/playbooks/api/v0/runs/{runId}/property_fields | Mattermost Server |  | app/products/playbooks/client/rest.ts:273 |
| GET | /plugins/playbooks/api/v0/runs/{runId}/property_values | Mattermost Server |  | app/products/playbooks/client/rest.ts:282 |
| PUT | /plugins/playbooks/api/v0/runs/{runId}/property_fields/{fieldId}/value | Mattermost Server |  | app/products/playbooks/client/rest.ts:302 |
| GET | /plugins/playbooks/api/v0/settings | Mattermost Server |  | app/products/playbooks/client/rest.ts:311 |
|  |  | LiveKit | connection to the room of the call | app/products/calls/connection/livekit/connection.ts:504 |
|  |  | Sentry | captureException | app/utils/sentry.ts:85 |
|  |  | Identity provider (SAML, GitLab, Google, Entra ID, OpenID) | browser session on the server's login address, which redirects to the provider | app/screens/sso/sso_authentication.tsx:75 |
|  |  | Microsoft Intune | native Entra sign-in | app/managers/intune_manager/index.ts:81 |
|  |  | Firebase Cloud Messaging | registration on Android; on iOS the same call registers with Apple | app/init/push_notifications.ts:89 |
| GET | /api/v4/users/{userId}/image | Mattermost Server |  | android/app/src/main/java/com/mattermost/helpers/CustomPushNotificationHelper.java:604 |
| GET | /api/v4/users/{userId}/teams/{teamId}/channels/categories | Mattermost Server |  | android/app/src/main/java/com/mattermost/helpers/push_notification/Category.kt:15 |
| GET | /api/v4/channels/{channelId} | Mattermost Server |  | android/app/src/main/java/com/mattermost/helpers/push_notification/Channel.kt:16 |
| GET | /api/v4/channels/{channelId}/members/me | Mattermost Server |  | android/app/src/main/java/com/mattermost/helpers/push_notification/Channel.kt:64 |
| GET | /api/v4/users | Mattermost Server |  | android/app/src/main/java/com/mattermost/helpers/push_notification/Channel.kt:127 |
| GET | /api/v4/posts/{rootId}/thread | Mattermost Server |  | android/app/src/main/java/com/mattermost/helpers/push_notification/Post.kt:35 |
| GET | /api/v4/channels/{channelId}/posts | Mattermost Server |  | android/app/src/main/java/com/mattermost/helpers/push_notification/Post.kt:39 |
| GET | /api/v4/teams/{teamId} | Mattermost Server |  | android/app/src/main/java/com/mattermost/helpers/push_notification/Team.kt:16 |
| GET | /api/v4/teams/{teamId}/members/me | Mattermost Server |  | android/app/src/main/java/com/mattermost/helpers/push_notification/Team.kt:20 |
| GET | /api/v4/users/{userId}/teams/{teamId}/threads/{threadId} | Mattermost Server |  | android/app/src/main/java/com/mattermost/helpers/push_notification/Thread.kt:13 |
| POST | /api/v4/users/ids | Mattermost Server |  | android/app/src/main/java/com/mattermost/helpers/push_notification/User.kt:11 |
| POST | /api/v4/users/usernames | Mattermost Server |  | android/app/src/main/java/com/mattermost/helpers/push_notification/User.kt:24 |
| POST | /api/v4/posts | Mattermost Server |  | android/app/src/main/java/com/mattermost/rnbeta/NotificationReplyBroadcastReceiver.java:82 |
| POST | /api/v4/notifications/ack | Mattermost Server |  | android/app/src/main/java/com/mattermost/rnbeta/ReceiptDelivery.java:36 |
| POST | /api/v4/posts | Mattermost Server |  | libraries/@mattermost/rnshare/android/src/main/java/com/mattermost/rnshare/ShareWorker.kt:140 |
| POST | /api/v4/files | Mattermost Server |  | libraries/@mattermost/rnshare/android/src/main/java/com/mattermost/rnshare/ShareWorker.kt:180 |
| GET | /api/v4/users/me/teams/{teamId}/channels/categories | Mattermost Server |  | ios/Gekidou/Sources/Gekidou/Networking/Network+Category.swift:8 |
| GET | /api/v4/channels/{channelId} | Mattermost Server |  | ios/Gekidou/Sources/Gekidou/Networking/Network+Channel.swift:12 |
| GET | /api/v4/channels/{channelId}/members/me | Mattermost Server |  | ios/Gekidou/Sources/Gekidou/Networking/Network+Channel.swift:24 |
| POST | /api/v4/posts | Mattermost Server |  | ios/Gekidou/Sources/Gekidou/Networking/Network+Posts.swift:23 |
| GET | /api/v4/posts/{rootId}/thread | Mattermost Server |  | ios/Gekidou/Sources/Gekidou/Networking/Network+Posts.swift:59 |
| GET | /api/v4/channels/{channelId}/posts | Mattermost Server |  | ios/Gekidou/Sources/Gekidou/Networking/Network+Posts.swift:68 |
| GET | /api/v4/teams/{teamId} | Mattermost Server |  | ios/Gekidou/Sources/Gekidou/Networking/Network+Team.swift:13 |
| GET | /api/v4/teams/{teamId}/members/me | Mattermost Server |  | ios/Gekidou/Sources/Gekidou/Networking/Network+Team.swift:29 |
| GET | /api/v4/users/{userId}/teams/{teamId}/threads/{threadId} | Mattermost Server |  | ios/Gekidou/Sources/Gekidou/Networking/Network+Thread.swift:14 |
| POST | /api/v4/users/ids | Mattermost Server |  | ios/Gekidou/Sources/Gekidou/Networking/Network+Users.swift:51 |
| POST | /api/v4/users/usernames | Mattermost Server |  | ios/Gekidou/Sources/Gekidou/Networking/Network+Users.swift:62 |
| GET | /api/v4/users | Mattermost Server |  | ios/Gekidou/Sources/Gekidou/Networking/Network+Users.swift:73 |
| GET | /api/v4/users/{userId}/image | Mattermost Server |  | ios/Gekidou/Sources/Gekidou/Networking/Network+Users.swift:82 |
| POST | /api/v4/files | Mattermost Server |  | ios/Gekidou/Sources/Gekidou/Networking/ShareExtension+Post.swift:39 |
| POST | /api/v4/notifications/ack | Mattermost Server |  | ios/Gekidou/Sources/Gekidou/PushNotification/PushNotification.swift:95 |
| POST | /api/v4/posts | Mattermost Server |  | ios/Mattermost/Extensions/RNNotificationEventHandler+HandleReplyAction.m:125 |
|  |  | Sentry | start of the SDK in the extensions | ios/ErrorReporting/Sentry.swift:16 |
|  |  | Sentry | upload of the debug symbols | ios/uploadDebugSymbols.sh:7 |
|  |  | AWS S3 | upload of the packages | fastlane/Fastfile:326 |
|  |  | AWS S3 | upload of the iOS install manifest | fastlane/Fastfile:342 |
|  |  | GitHub | release with the unsigned packages | fastlane/Fastfile:394 |
|  |  | Release channel webhook | announcement of a build | fastlane/Fastfile:1081 |
|  |  | App Store Connect | TestFlight upload | fastlane/Fastfile:1141 |
|  |  | Google Play | upload of the Android build | fastlane/Fastfile:1189 |
|  |  | GitHub | gh pr create | scripts/bump.sh:92 |
| POST | /v2/testcycles | Zephyr Scale |  | detox/utils/test_cases.js:104 |
| POST | /v2/testexecutions | Zephyr Scale |  | detox/utils/test_cases.js:174 |
|  |  | Mattermost Test IO | state of the reports | detox/utils/tsio-report-status.js:7 |
| POST | /repos/{owner}/{repo}/statuses/{sha} | GitHub |  | detox/utils/tsio-report-status.js:340 |
|  |  | AWS S3 | upload of the reports | detox/utils/artifacts.js:26 |
| POST | /api/v4/trial-license | Mattermost Server |  | detox/provision/license.ts:24 |
| POST | /api/v4/teams | Mattermost Server |  | detox/provision/plugins.ts:155 |
| POST | /api/v4/plugins/install_from_url | Mattermost Server |  | detox/provision/plugins.ts:268 |
| POST | /api/v4/users/login | Mattermost Server |  | detox/maestro/fixtures/seed.ts:122 |
| POST | /api/v4/users | Mattermost Server |  | detox/maestro/fixtures/seed.ts:176 |
| POST | /api/v4/teams | Mattermost Server |  | detox/maestro/fixtures/seed.ts:189 |
| POST | /api/v4/channels | Mattermost Server |  | detox/maestro/fixtures/seed.ts:200 |
| POST | /api/v4/actions/dialogs/open | Mattermost Server |  | detox/webhook_server.js:190 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| app database/Info | WatermelonDB SQLite table | app/database/schema/app/table_schemas/info.ts | entità | app/database/operator/app_data_operator/index.ts:30 | app/queries/app/info.ts |
| app database/Global | WatermelonDB SQLite table | app/database/schema/app/table_schemas/global.ts | entità | app/database/operator/app_data_operator/index.ts:47, app/actions/app/global.ts:18 | app/queries/app/global.ts, android/app/src/main/java/com/mattermost/helpers/database_extension/General.kt:72, ios/Gekidou/Sources/Gekidou/Storage/Database+System.swift::getDeviceToken |
| app database/Servers | WatermelonDB SQLite table | app/database/schema/app/table_schemas/servers.ts | entità | app/database/manager/index.ts::addServerToAppDatabase, app/database/manager/index.ts::updateServerIdentifier, app/database/manager/index.ts::setActiveServerDatabase | app/queries/app/servers.ts, android/app/src/main/java/com/mattermost/helpers/database_extension/General.kt:39, ios/Gekidou/Sources/Gekidou/Storage/Database.swift::getServerUrlForServer |
| server database/Category | WatermelonDB SQLite table | app/database/schema/server/table_schemas/category.ts:10 | entità | app/database/operator/server_data_operator/handlers/category.ts:80, android/app/src/main/java/com/mattermost/helpers/database_extension/Category.kt:20, ios/Gekidou/Sources/Gekidou/Storage/Database+Category.swift:36 | app/queries/servers/categories.ts, ios/Gekidou/Sources/Gekidou/Storage/Database+Category.swift:5 |
| server database/CategoryChannel | WatermelonDB SQLite table | app/database/schema/server/table_schemas/category_channel.ts:10 | entità | app/database/operator/server_data_operator/handlers/category.ts:133, android/app/src/main/java/com/mattermost/helpers/database_extension/Category.kt:41, ios/Gekidou/Sources/Gekidou/Storage/Database+Category.swift:37 | app/queries/servers/categories.ts |
| server database/Channel | WatermelonDB SQLite table | app/database/schema/server/table_schemas/channel.ts:10 | entità | app/database/operator/server_data_operator/handlers/channel.ts:101, android/app/src/main/java/com/mattermost/helpers/database_extension/Channel.kt:90, ios/Gekidou/Sources/Gekidou/Storage/Database+Channels.swift:217 | app/queries/servers/channel.ts, share_extension/queries/index.ts:18, ios/Gekidou/Sources/Gekidou/Storage/Database+Channels.swift:92 |
| server database/ChannelBookmark | WatermelonDB SQLite table | app/database/schema/server/table_schemas/channel_bookmark.ts:10 | entità | app/database/operator/server_data_operator/handlers/channel.ts:427 | app/queries/servers/channel_bookmark.ts |
| server database/ChannelInfo | WatermelonDB SQLite table | app/database/schema/server/table_schemas/channel_info.ts:10 | entità | app/database/operator/server_data_operator/handlers/channel.ts:218, android/app/src/main/java/com/mattermost/helpers/database_extension/Channel.kt:115, ios/Gekidou/Sources/Gekidou/Storage/Database+Channels.swift:219 | app/queries/servers/channel.ts |
| server database/ChannelMembership | WatermelonDB SQLite table | app/database/schema/server/table_schemas/channel_membership.ts:10 | entità | app/database/operator/server_data_operator/handlers/channel.ts:361, android/app/src/main/java/com/mattermost/helpers/database_extension/Channel.kt:218, ios/Gekidou/Sources/Gekidou/Storage/Database+Channels.swift:307 | app/queries/servers/channel.ts, app/queries/servers/user.ts |
| server database/Config | WatermelonDB SQLite table | app/database/schema/server/table_schemas/config.ts:19 | entità | app/database/operator/server_data_operator/handlers/index.ts:111, app/actions/local/systems.ts:191 | app/queries/servers/system.ts, ios/Gekidou/Sources/Gekidou/Storage/Database+System.swift:39 |
| server database/CustomEmoji | WatermelonDB SQLite table | app/database/schema/server/table_schemas/custom_emoji.ts:10 | entità | app/database/operator/server_data_operator/handlers/index.ts:77, android/app/src/main/java/com/mattermost/helpers/database_extension/CustomEmoji.kt:12, ios/Gekidou/Sources/Gekidou/Storage/Database+Posts.swift:217 | app/queries/servers/custom_emoji.ts |
| server database/CustomProfileField | WatermelonDB SQLite table | app/database/schema/server/table_schemas/custom_profile_field.ts:10 | entità | app/database/operator/server_data_operator/handlers/custom_profile.ts:54 | app/queries/servers/custom_profile.ts |
| server database/CustomProfileAttribute | WatermelonDB SQLite table | app/database/schema/server/table_schemas/custom_profile_attribute.ts:10 | entità | app/database/operator/server_data_operator/handlers/custom_profile.ts:80 | app/queries/servers/custom_profile.ts |
| server database/Draft | WatermelonDB SQLite table | app/database/schema/server/table_schemas/draft.ts:10 | entità | app/database/operator/server_data_operator/handlers/post.ts:474, app/actions/local/draft.ts::updateDraftMessage | app/queries/servers/drafts.ts |
| server database/File | WatermelonDB SQLite table | app/database/schema/server/table_schemas/file.ts:10 | entità | app/database/operator/server_data_operator/handlers/index.ts:200, android/app/src/main/java/com/mattermost/helpers/database_extension/File.kt:22, ios/Gekidou/Sources/Gekidou/Storage/Database+Posts.swift:222 | app/queries/servers/file.ts |
| server database/Group | WatermelonDB SQLite table | app/database/schema/server/table_schemas/group.ts:10 | entità | app/database/operator/server_data_operator/handlers/group.ts:48 | app/queries/servers/group.ts |
| server database/GroupChannel | WatermelonDB SQLite table | app/database/schema/server/table_schemas/group_channel.ts:10 | entità | app/database/operator/server_data_operator/handlers/group.ts:98 | app/queries/servers/group.ts |
| server database/GroupMembership | WatermelonDB SQLite table | app/database/schema/server/table_schemas/group_membership.ts:10 | entità | app/database/operator/server_data_operator/handlers/group.ts:156 | app/queries/servers/group.ts |
| server database/GroupTeam | WatermelonDB SQLite table | app/database/schema/server/table_schemas/group_team.ts:10 | entità | app/database/operator/server_data_operator/handlers/group.ts:214 | app/queries/servers/group.ts |
| server database/MyChannel | WatermelonDB SQLite table | app/database/schema/server/table_schemas/my_channel.ts:10 | entità | app/database/operator/server_data_operator/handlers/channel.ts:305, android/app/src/main/java/com/mattermost/helpers/database_extension/Channel.kt:161, ios/Gekidou/Sources/Gekidou/Storage/Database+Channels.swift:276 | app/queries/servers/channel.ts, app/queries/servers/team.ts |
| server database/MyChannelSettings | WatermelonDB SQLite table | app/database/schema/server/table_schemas/my_channel_settings.ts:10 | entità | app/database/operator/server_data_operator/handlers/channel.ts:158, android/app/src/main/java/com/mattermost/helpers/database_extension/Channel.kt:200, ios/Gekidou/Sources/Gekidou/Storage/Database+Channels.swift:291 | app/queries/servers/channel.ts |
| server database/MyTeam | WatermelonDB SQLite table | app/database/schema/server/table_schemas/my_team.ts:10 | entità | app/database/operator/server_data_operator/handlers/team.ts:251, android/app/src/main/java/com/mattermost/helpers/database_extension/Team.kt:91, ios/Gekidou/Sources/Gekidou/Storage/Database+Team.swift:83 | app/queries/servers/team.ts, android/app/src/main/java/com/mattermost/helpers/database_extension/Team.kt:26 |
| server database/Post | WatermelonDB SQLite table | app/database/schema/server/table_schemas/post.ts:10 | entità | app/database/operator/server_data_operator/handlers/post.ts:490, android/app/src/main/java/com/mattermost/helpers/database_extension/Post.kt:103, ios/Gekidou/Sources/Gekidou/Storage/Database+Posts.swift:213 | app/queries/servers/post.ts, android/app/src/main/java/com/mattermost/helpers/database_extension/Post.kt:63 |
| server database/PostsInChannel | WatermelonDB SQLite table | app/database/schema/server/table_schemas/posts_in_channel.ts:10 | entità | app/database/operator/server_data_operator/handlers/post.ts:786, android/app/src/main/java/com/mattermost/helpers/database_extension/PostsInChannel.kt:28, ios/Gekidou/Sources/Gekidou/Storage/Database+Posts.swift:197 | app/queries/servers/post.ts, android/app/src/main/java/com/mattermost/helpers/database_extension/Post.kt:15 |
| server database/PostsInThread | WatermelonDB SQLite table | app/database/schema/server/table_schemas/posts_in_thread.ts:10 | entità | app/database/operator/server_data_operator/handlers/post.ts:1046, android/app/src/main/java/com/mattermost/helpers/database_extension/Thread.kt:169, ios/Gekidou/Sources/Gekidou/Storage/Database+Posts.swift:133 | app/queries/servers/post.ts |
| server database/Preference | WatermelonDB SQLite table | app/database/schema/server/table_schemas/preference.ts:10 | entità | app/database/operator/server_data_operator/handlers/user.ts:93 | app/queries/servers/preference.ts, android/app/src/main/java/com/mattermost/helpers/database_extension/Preference.kt:15, ios/Gekidou/Sources/Gekidou/Storage/Database+Preferences.swift:5 |
| server database/PropertyField | WatermelonDB SQLite table | app/database/schema/server/table_schemas/property_field.ts:10 | entità | app/database/operator/server_data_operator/handlers/properties.ts:70 | app/queries/servers/properties.ts |
| server database/PropertyValue | WatermelonDB SQLite table | app/database/schema/server/table_schemas/property_value.ts:10 | entità | app/database/operator/server_data_operator/handlers/properties.ts:132 | app/queries/servers/properties.ts |
| server database/Reaction | WatermelonDB SQLite table | app/database/schema/server/table_schemas/reaction.ts:10 | entità | app/database/operator/server_data_operator/handlers/index.ts:151, android/app/src/main/java/com/mattermost/helpers/database_extension/Reaction.kt:14, ios/Gekidou/Sources/Gekidou/Storage/Database+Posts.swift:230 | app/queries/servers/reaction.ts |
| server database/Role | WatermelonDB SQLite table | app/database/schema/server/table_schemas/role.ts:10 | entità | app/database/operator/server_data_operator/handlers/index.ts:49 | app/queries/servers/role.ts |
| server database/ScheduledPost | WatermelonDB SQLite table | app/database/schema/server/table_schemas/scheduled_post.ts:10 | entità | app/database/operator/server_data_operator/handlers/post.ts:441 | app/queries/servers/scheduled_post.ts |
| server database/System | WatermelonDB SQLite table | app/database/schema/server/table_schemas/system.ts:10 | entità | app/database/operator/server_data_operator/handlers/index.ts:94 | app/queries/servers/system.ts, app/queries/servers/properties.ts, android/app/src/main/java/com/mattermost/helpers/database_extension/System.kt:6, ios/Gekidou/Sources/Gekidou/Storage/Database+Users.swift:25 |
| server database/Team | WatermelonDB SQLite table | app/database/schema/server/table_schemas/team.ts:10 | entità | app/database/operator/server_data_operator/handlers/team.ts:149, android/app/src/main/java/com/mattermost/helpers/database_extension/Team.kt:63, ios/Gekidou/Sources/Gekidou/Storage/Database+Team.swift:76 | app/queries/servers/team.ts |
| server database/TeamChannelHistory | WatermelonDB SQLite table | app/database/schema/server/table_schemas/team_channel_history.ts:10 | entità | app/database/operator/server_data_operator/handlers/team.ts:175 | app/queries/servers/team.ts |
| server database/TeamMembership | WatermelonDB SQLite table | app/database/schema/server/table_schemas/team_membership.ts:10 | entità | app/database/operator/server_data_operator/handlers/team.ts:99, android/app/src/main/java/com/mattermost/helpers/database_extension/Team.kt:96, ios/Gekidou/Sources/Gekidou/Storage/Database+Team.swift:84 | app/queries/servers/user.ts:113 |
| server database/TeamSearchHistory | WatermelonDB SQLite table | app/database/schema/server/table_schemas/team_search_history.ts:10 | entità | app/database/operator/server_data_operator/handlers/team.ts:202 | app/queries/servers/team.ts |
| server database/Thread | WatermelonDB SQLite table | app/database/schema/server/table_schemas/thread.ts:26 | entità | app/database/operator/server_data_operator/handlers/thread.ts:113, android/app/src/main/java/com/mattermost/helpers/database_extension/Thread.kt:41, ios/Gekidou/Sources/Gekidou/Storage/Database+Thread.swift:75 | app/queries/servers/thread.ts |
| server database/ThreadsInTeam | WatermelonDB SQLite table | app/database/schema/server/table_schemas/thread_in_team.ts:20 | entità | app/database/operator/server_data_operator/handlers/thread.ts:229, android/app/src/main/java/com/mattermost/helpers/database_extension/Thread.kt:240, ios/Gekidou/Sources/Gekidou/Storage/Database+Thread.swift:121 | app/queries/servers/thread.ts::queryThreadsInTeam |
| server database/ThreadParticipant | WatermelonDB SQLite table | app/database/schema/server/table_schemas/thread_participant.ts:20 | entità | app/database/operator/server_data_operator/handlers/thread.ts:171, android/app/src/main/java/com/mattermost/helpers/database_extension/Thread.kt:90, ios/Gekidou/Sources/Gekidou/Storage/Database+Thread.swift:106 | app/queries/servers/thread.ts:24 |
| server database/TeamThreadsSync | WatermelonDB SQLite table | app/database/schema/server/table_schemas/team_threads_sync.ts:20 | entità | app/database/operator/server_data_operator/handlers/team_threads_sync.ts:48, android/app/src/main/java/com/mattermost/helpers/database_extension/Thread.kt:106, ios/Gekidou/Sources/Gekidou/Storage/Database+Thread.swift:150 | app/queries/servers/thread.ts, ios/Gekidou/Sources/Gekidou/Storage/Database+Thread.swift:15 |
| server database/User | WatermelonDB SQLite table | app/database/schema/server/table_schemas/user.ts:10 | entità | app/database/operator/server_data_operator/handlers/user.ts:130, android/app/src/main/java/com/mattermost/helpers/database_extension/User.kt:64, ios/Gekidou/Sources/Gekidou/Storage/Database+Users.swift:123 | app/queries/servers/user.ts, android/app/src/main/java/com/mattermost/helpers/database_extension/User.kt:34, ios/Gekidou/Sources/Gekidou/Storage/Database+Users.swift:85 |
| server database/AiBot | WatermelonDB SQLite table | app/products/agents/database/schema/ai_bot.ts:10 | entità | app/products/agents/database/operators/handlers/index.ts:69 | app/products/agents/database/queries/bot.ts:18 |
| server database/AiThread | WatermelonDB SQLite table | app/products/agents/database/schema/ai_thread.ts:10 | entità | app/products/agents/database/operators/handlers/index.ts:123 | app/products/agents/database/queries/thread.ts:18 |
| server database/BoardView | WatermelonDB SQLite table, no reader yet | app/products/boards/database/schema/board_view.ts:9 | entità | app/products/boards/database/operators/handlers/index.ts:40 |  |
| server database/PlaybookRun | WatermelonDB SQLite table | app/products/playbooks/database/schema/playbook_run.ts:10 | entità | app/products/playbooks/database/operators/handlers/index.ts:98 | app/products/playbooks/database/queries/run.ts |
| server database/PlaybookChecklist | WatermelonDB SQLite table | app/products/playbooks/database/schema/playbook_checklist.ts:10 | entità | app/products/playbooks/database/operators/handlers/index.ts:237 | app/products/playbooks/database/queries/checklist.ts |
| server database/PlaybookChecklistItem | WatermelonDB SQLite table | app/products/playbooks/database/schema/playbook_checklist_item.ts:10 | entità | app/products/playbooks/database/operators/handlers/index.ts:308 | app/products/playbooks/database/queries/item.ts |
| server database/PlaybookRunAttribute | WatermelonDB SQLite table | app/products/playbooks/database/schema/playbook_run_attribute.ts:18 | entità | app/products/playbooks/database/operators/handlers/index.ts:342 | app/products/playbooks/database/queries/property_fields.ts |
| server database/PlaybookRunAttributeValue | WatermelonDB SQLite table | app/products/playbooks/database/schema/playbook_run_attribute_value.ts:18 | entità | app/products/playbooks/database/operators/handlers/index.ts:368 | app/products/playbooks/database/queries/property_fields.ts |
| keychain/server session | internet credentials of the operating system, one per server | app/init/credentials.ts:130 | filesystem | app/init/credentials.ts::setServerCredentials, app/init/credentials.ts::removeServerCredentials | app/init/credentials.ts::getServerCredentials, app/init/credentials.ts::getAllServerCredentials, ios/Gekidou/Sources/Gekidou/Keychain.swift:113 |
| keychain/pre-shared secret | generic password of the operating system, one per server | app/init/credentials.ts:158 | filesystem | app/init/credentials.ts::setPreauthSecret, app/init/credentials.ts::removePreauthSecret | app/init/credentials.ts::getPreauthSecret, ios/Gekidou/Sources/Gekidou/Keychain.swift:209 |
| file cache | files of each server in the cache folder of the app | app/utils/file/index.ts:443 | filesystem | app/actions/remote/file.ts:16, app/utils/file/index.ts::deleteFileCache | app/utils/file/index.ts::getLocalFilePathFromFile, app/hooks/files.ts |
| app logs | up to five log files | index.tsx:25 | filesystem | app/utils/log.ts | app/utils/share_logs.ts:25, app/screens/report_a_problem/app_logs.tsx:46, app/screens/attachment_options/attachment_options.tsx:139 |
| upload session | state of an iOS share upload, in the app group | ios/Gekidou/Sources/Gekidou/Networking/ShareExtension.swift:82 | filesystem | ios/Gekidou/Sources/Gekidou/Networking/ShareExtension.swift::saveUploadSessionData | ios/Gekidou/Sources/Gekidou/Networking/ShareExtension.swift::getUploadSessionData |

## 13. Configuration

| kind | declared_in | key | reads |
| --- | --- | --- | --- |
| constants compiled into dist/assets/config.json by scripts/generate-assets.js, changed by the fastlane lane configure | assets/base/config.json | assets/base/config.json | app/init/launch.ts:11, app/constants/sso.ts:4, app/utils/sentry.ts::initializeSentry |
| variable of .env read by react-native-dotenv | babel.config.js:47, .github/actions/build-android-maestro-apk/action.yaml:11 | RUNNING_E2E | index.tsx:4 |
| environment variable | .github/workflows/build-pr.yml:11 | INTUNE_ENABLED | react-native.config.js:7, ios/Podfile:48, fastlane/Fastfile:611, scripts/postinstall.sh:5 |
| environment variable | fastlane/.env.android.release | SENTRY_ENABLED | android/app/build.gradle:55, fastlane/Fastfile:165, ios/bundleReactNative.sh:14, ios/uploadDebugSymbols.sh:3 |
| file with the address of the Sentry project (value not read) | sentry.options.json, android/app/src/main/assets/sentry.options.json | sentry.options.json | fastlane/Fastfile:236 |
| environment variable | android/settings.gradle:26 | EXPO_USE_COMMUNITY_AUTOLINKING | android/settings.gradle:26, ios/Podfile:54 |
| properties of the iOS build | ios/Podfile.properties.json | Podfile.properties.json | ios/Podfile:15 |
| properties of the Android build (hermesEnabled, newArchEnabled, reactNativeArchitectures) | android/gradle.properties:38, android/gradle.properties:42, android/gradle.properties:32 | gradle.properties | android/app/build.gradle:97, android/app/build.gradle:206 |
| Gradle property added by the CI | .github/actions/prepare-android-build/action.yaml:43 | MATTERMOST_RELEASE_STORE_FILE | android/app/build.gradle:132 |
| environment variable of the suites | detox/e2e/support/test_config.ts:14 | SITE_1_URL | detox/e2e/support/test_config.ts:14, detox/e2e/global_setup.js:93, detox/create_android_emulator.sh:159 |
| environment variable of the suites | detox/e2e/support/test_config.ts:42 | WEBHOOK_BASE_URL | detox/e2e/support/test_config.ts:42, detox/webhook_server.js:16 |
| restrictions given by the device manager | android/app/src/main/res/xml/app_restrictions.xml | managed configuration (MDM) | app/init/managed_app.ts:66 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | needs | in_daodan | before | also_in | shell | targets | env | runner | scope | evidence | interactive | surface | port | port_in | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | mattermost-mobile |  |  | . | npm, ci, --ignore-scripts | ci | dichiarato | .github/actions/prepare-node-deps/action.yaml:20 | npm ci --ignore-scripts | Installs the dependencies without their scripts. | `{"tools": [{"name": "node 24.15.0", "at": ".github/actions/prepare-node-deps/action.yaml:8"}], "env": [{"name": "NODE_ENV", "at": ".github/actions/prepare-node-deps/action.yaml:17"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile |  |  | . | node, node_modules/\@sentry/cli/scripts/install.js | ci | dichiarato | .github/actions/prepare-node-deps/action.yaml:21 | sentry/cli/scripts/install.js | Installs the Sentry CLI that --ignore-scripts skipped. |  | not measured | `[{"root": ".", "argv": ["npm", "ci", "--ignore-scripts"], "declared_in": ".github/actions/prepare-node-deps/action.yaml:20"}]` |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile |  |  | . | npx, patch-package | ci | dichiarato | .github/actions/prepare-node-deps/action.yaml:28 | npx patch-package | Applies the 18 patches of the patches folder. |  | not measured | `[{"root": ".", "argv": ["npm", "ci", "--ignore-scripts"], "declared_in": ".github/actions/prepare-node-deps/action.yaml:20"}]` |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile |  |  | . | node, ./scripts/generate-assets.js | ci | dichiarato | .github/actions/prepare-node-deps/action.yaml:35 | generate-assets.js | Generates dist/assets (texts and images), which the app imports. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile |  |  | . | node, scripts/generate-compass-glyph-map.mjs | ci | dichiarato | .github/actions/prepare-node-deps/action.yaml:52 | generate-compass-glyph-map.mjs | Generates the map of the icon font. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile |  |  | . | cp, $COMPASS_ICONS, assets/fonts/ | ci | dichiarato | .github/actions/prepare-node-deps/action.yaml:44 | assets/fonts/ | Copies the icon font into the assets. |  | not measured |  |  | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile |  |  | . | cp, $COMPASS_ICONS, android/app/src/main/assets/fonts | ci | dichiarato | .github/actions/prepare-node-deps/action.yaml:45 | android/app/src/main/assets/fonts | Copies the icon font into the Android project. |  | not measured |  |  | yes | android/app |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile |  |  | . | npm, install | convention | dichiarato | package.json:2 | mattermost-mobile | Installs the dependencies and runs preinstall, postinstall and prepare; on macOS it also installs the Pods. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile |  |  | . | ./scripts/preinstall.sh | project | dichiarato | package.json:207 | preinstall.sh | On macOS, installs bundler and CocoaPods when they are missing. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile |  |  | . | patch-package, &&, ./scripts/postinstall.sh | project | dichiarato | package.json:205 | ./scripts/postinstall.sh | Patches the dependencies, generates the assets and copies fonts and sounds; on macOS installs the Pods. |  | not measured |  |  | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile |  | scripts/postinstall.sh | . | cp, $SOUNDS/*, android/app/src/main/res/raw/ | project | dichiarato | scripts/postinstall.sh:49 | android/app/src/main/res/raw/ | Copies the notification sounds into the Android project. |  | not measured |  |  | yes | android/app |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile |  |  | . | husky | project | dichiarato | package.json:206 | husky | Installs the git hooks. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile |  |  | . | cd, ios, &&, RCT_NEW_ARCH_ENABLED=1, pod, install | project | dichiarato | package.json:204 | pod install | Installs the Pods of the three iOS targets. | `{"tools": [{"name": "macOS with Xcode and CocoaPods 1.16.1", "at": ".solidarity:41"}]}` | not measured |  |  | yes | Mattermost, NotificationService, MattermostShare |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile |  |  | . | bundle, exec, npm, run, pod-install | ci | dichiarato | .github/actions/prepare-ios-build/action.yaml:175 | bundle exec npm run pod-install | Installs the Pods with the bundled CocoaPods. | `{"env": [{"name": "INTUNE_ENABLED", "at": ".github/actions/prepare-ios-build/action.yaml:162"}]}` | not measured | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": ".github/actions/prepare-ios-build/action.yaml:167"}]` |  |  | Mattermost, NotificationService, MattermostShare |  |  |  |  |  |  |  |  |  |
| prepares | Mattermost |  |  | . | bundle, install | project | dichiarato | package.json:196 | bundle install | Installs CocoaPods from the root Gemfile. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Mattermost |  |  | . | bundle, install | ci | dichiarato | .github/actions/prepare-ios-build/action.yaml:167 | bundle install | Installs CocoaPods from the root Gemfile. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile |  |  | . | ./node_modules/.bin/jetify | ci | dichiarato | .github/actions/prepare-android-build/action.yaml:25 | jetify | Rewrites old Android support imports in the dependencies. |  | not measured |  |  |  | android/app |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile |  |  | . | INTUNE_ENABLED=1, npm, run, intune:link, &&, INTUNE_ENABLED=1, npm, run, pod-install | project | dichiarato | package.json:198 | intune:link | Links the Intune module and installs its Pod (internal builds). | `{"files": [{"name": "the private submodule libraries/@mattermost/intune", "at": ".gitmodules:9"}]}` | not measured |  |  | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile |  |  | . | ./scripts/intune-init.sh | project | dichiarato | package.json:199 | intune-init.sh | Fetches the private Intune submodule and links it. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile |  |  | . | npm, install, --install-links, --no-save, ./libraries/@mattermost/intune | project | dichiarato | package.json:200 | --install-links | Links the Intune module into node_modules. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile |  |  | . | npm, install, --install-links, --no-save, ./libraries/@mattermost/intune | ci | dichiarato | .github/actions/setup-intune/action.yaml:51 | --install-links | Links the Intune module into node_modules. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile |  | .cursor/scripts/cloud-agent-install.sh | . | npm, ci, --ignore-scripts | project | dichiarato | .cursor/scripts/cloud-agent-install.sh:43 | npm ci --ignore-scripts | Installs the dependencies in the cloud agent's container. |  | not measured |  |  |  |  | `{"NODE_ENV": "development"}` |  |  |  |  |  |  |  |  |
| tests | mattermost-mobile |  |  | . | npm, run, test:ci | ci | dichiarato | .github/workflows/ci.yml:121 | npm run test:ci | Unit tests on a release branch. |  | not measured | `[{"root": ".", "argv": ["npm", "ci", "--ignore-scripts"], "declared_in": ".github/actions/prepare-node-deps/action.yaml:20"}, {"root": ".", "argv": ["npx", "patch-package"], "declared_in": ".github/actions/prepare-node-deps/action.yaml:28"}, {"root": ".", "argv": ["node", "./scripts/generate-assets.js"], "declared_in": ".github/actions/prepare-node-deps/action.yaml:35"}, {"root": ".", "argv": ["node", "scripts/generate-compass-glyph-map.mjs"], "declared_in": ".github/actions/prepare-node-deps/action.yaml:52"}]` | .github/actions/test/action.yaml:35 |  |  |  | jest | unit |  |  |  |  |  |  |
| tests | mattermost-mobile |  |  | . | npm, run, test:ci:coverage | ci | dichiarato | .github/actions/test-coverage/action.yml:77 | npm run test:ci:coverage | Unit tests with coverage on main and pull requests. |  | not measured |  |  |  |  |  | jest | unit |  |  |  |  |  |  |
| tests | mattermost-mobile |  |  | . | npx, jest, --rootDir, ., --config, {"testEnvironment":"node"}, .github/actions/generate-specs/split-tests.test.js | ci | dichiarato | .github/workflows/ci.yml:69 | split-tests.test.js | Unit tests of the action that splits the suites. |  | not measured |  |  |  |  |  | jest | unit |  |  |  |  |  |  |
| tests | mattermost-mobile |  |  | . | NODE_OPTIONS=--max_old_space_size=12000, jest, --maxWorkers=4 | project | dichiarato | package.json:209 | jest --maxWorkers=4 | Unit tests of the app. |  | not measured |  |  | yes |  |  | jest | unit | jest.config.js |  |  |  |  |  |
| tests | mattermost-mobile |  |  | . | NODE_OPTIONS=--max_old_space_size=12000, jest, --verbose=false, --forceExit, --workerIdleMemoryLimit=1GB | project | dichiarato | package.json:210 | --workerIdleMemoryLimit=1GB | Unit tests with the options of the CI. |  | not measured |  |  | yes |  |  | jest | unit |  |  |  |  |  |  |
| tests | mattermost-mobile |  |  | . | npm, run, test:ci, --, --coverage | project | dichiarato | package.json:211 | npm run test:ci -- --coverage | Unit tests with coverage, options of the CI. |  | not measured |  |  |  |  |  | jest | unit |  |  |  |  |  |  |
| tests | mattermost-mobile |  |  | . | npm, test, --, --coverage | project | dichiarato | package.json:212 | npm test -- --coverage | Unit tests with coverage. |  | not measured |  |  |  |  |  | jest | unit |  |  |  |  |  |  |
| tests | mattermost-mobile |  |  | . | npm, test, --, --watch | project | dichiarato | package.json:213 | npm test -- --watch | Unit tests again at every change. |  | not measured |  |  |  |  |  | jest | unit |  | yes |  |  |  |  |
| tests | mattermost-mobile |  |  | . | NODE_OPTIONS=--max_old_space_size=12000, jest, --updateSnapshot | project | dichiarato | package.json:215 | --updateSnapshot | Unit tests that rewrite the snapshots. |  | not measured |  |  | yes |  |  | jest | unit |  |  |  |  |  |  |
| tests | mattermost-mobile |  |  | . | npm, run, lint, &&, npm, run, tsc, &&, npm, run, test | project | dichiarato | package.json:188 | npm run test | Lint, type check and unit tests. |  | not measured |  |  | yes |  |  | jest | unit |  |  |  |  |  |  |
| tests | mattermost-mobile | Mobile app |  | . | cd, detox, &&, npm, run, e2e:android-build, &&, npm, run, e2e:android-test, &&, cd, .. | project | dichiarato | package.json:190 | e2e:android-build | Builds the Android app and runs the Detox tests. | `{"services": [{"name": "a Mattermost Server", "at": "detox/e2e/support/test_config.ts:18"}], "tools": [{"name": "Android emulator", "at": ".solidarity:10"}]}` | not measured |  |  | yes |  |  | detox | ui |  |  | android |  |  |  |
| tests | mattermost-mobile | Mobile app |  | . | cd, detox, &&, npm, run, e2e:ios-test, &&, cd, .. | project | dichiarato | package.json:191 | e2e:ios-test | Runs the Detox tests on iOS. |  | not measured |  |  | yes |  |  | detox | ui |  |  | ios |  |  |  |
| starts | mattermost-mobile |  |  | . | react-native, start, --host, 127.0.0.1 | project | dichiarato | package.json:208 | react-native start | Starts Metro, the JavaScript bundler of a debug app. |  | not measured |  |  |  |  |  |  |  |  |  |  | 8081 | .github/workflows/e2e-ios-template.yml:718 |  |
| starts | mattermost-mobile |  |  | . | npm, run, start | ci | dichiarato | .github/workflows/e2e-ios-template.yml:707 | npm run start | Starts Metro for the iOS suite. |  | not measured |  |  |  |  |  |  |  |  |  |  | 8081 | .github/workflows/e2e-ios-template.yml:718 |  |
| starts | :app | Mobile app |  | . | react-native, run-android | project | dichiarato | package.json:181 | react-native run-android | Builds, installs and opens the Android debug app. | `{"tools": [{"name": "Android SDK and an emulator or a device", "at": ".solidarity:13"}], "commands": [{"name": "npm run start", "at": "package.json:208"}]}` | not measured |  |  |  |  |  |  |  |  |  | android |  |  |  |
| starts | Mattermost | Mobile app |  | . | react-native, run-ios | project | dichiarato | package.json:195 | react-native run-ios | Builds, installs and opens the iOS debug app in the simulator. | `{"tools": [{"name": "Xcode", "at": ".solidarity:27"}], "commands": [{"name": "npm run pod-install", "at": "package.json:204"}]}` | not measured |  |  |  |  |  |  |  |  |  | ios |  |  |  |
| builds | :app |  |  | . | ./scripts/build.sh, apk | project | dichiarato | package.json:182 | build.sh apk | Cleans, installs and builds the Android packages with fastlane. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | :app |  |  | . | ./scripts/build.sh, apk, unsigned | project | dichiarato | package.json:183 | apk unsigned | Builds the unsigned Android package. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | Mattermost |  |  | . | ./scripts/build.sh, ipa | project | dichiarato | package.json:184 | build.sh ipa | Builds the iOS package with fastlane. |  | not measured |  |  |  | NotificationService, MattermostShare, Gekidou |  |  |  |  |  |  |  |  |  |
| builds | Mattermost |  |  | . | ./scripts/build.sh, ipa, simulator | project | dichiarato | package.json:185 | ipa simulator | Builds the iOS app for the simulator. |  | not measured |  |  |  | NotificationService, MattermostShare, Gekidou |  |  |  |  |  |  |  |  |  |
| builds | Mattermost |  |  | . | ./scripts/build.sh, ipa, unsigned | project | dichiarato | package.json:186 | ipa unsigned | Builds the unsigned iOS package. |  | not measured |  |  |  | NotificationService, MattermostShare, Gekidou |  |  |  |  |  |  |  |  |  |
| builds | fastlane |  | scripts/build.sh | fastlane | bundle, exec, fastlane, $1, $2 | project | dichiarato | scripts/build.sh:4 | bundle exec fastlane | Runs the lane of the platform. |  | not measured |  |  | yes |  | `{"NODE_ENV": "production"}` |  |  |  |  |  |  |  |  |
| builds | fastlane |  |  | fastlane | bundle, exec, fastlane, android, build, --env, android.pr | ci | dichiarato | .github/workflows/build-pr.yml:106 | fastlane android build --env android.pr | Android build of a pull request. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | fastlane |  |  | fastlane | bundle, exec, fastlane, android, build, --env, android.beta | ci | dichiarato | .github/workflows/build-android-beta.yml:57 | --env android.beta | Android beta build. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | fastlane |  |  | fastlane | bundle, exec, fastlane, android, build, --env, android.release | ci | dichiarato | .github/workflows/build-android-release.yml:56 | --env android.release | Android release build. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | fastlane |  |  | fastlane | bundle, exec, fastlane, android, unsigned | ci | dichiarato | .github/workflows/github-release.yml:95 | fastlane android unsigned | Unsigned Android build of a GitHub release. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | fastlane |  |  | fastlane | bundle, exec, fastlane, ios, build, --env, ios.pr | ci | dichiarato | .github/workflows/build-pr.yml:59 | fastlane ios build --env ios.pr | iOS build of a pull request. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | fastlane |  |  | fastlane | bundle, exec, fastlane, ios, build, --env, ios.beta | ci | dichiarato | .github/workflows/build-ios-beta.yml:115 | --env ios.beta | iOS beta build. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | fastlane |  |  | fastlane | bundle, exec, fastlane, ios, build, --env, ios.release | ci | dichiarato | .github/workflows/build-ios-release.yml:67 | --env ios.release | iOS release build. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | fastlane |  |  | fastlane | bundle, exec, fastlane, ios, simulator, --env, ios.simulator | ci | dichiarato | .github/workflows/build-ios-beta.yml:54 | fastlane ios simulator | iOS build for the simulator. |  | not measured |  | .github/workflows/build-ios-release.yml:119, .github/workflows/e2e-detox-pr.yml:540 |  |  |  |  |  |  |  |  |  |  |  |
| builds | fastlane |  |  | fastlane | bundle, exec, fastlane, ios, unsigned | ci | dichiarato | .github/workflows/github-release.yml:52 | fastlane ios unsigned | Unsigned iOS build of a GitHub release. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | fastlane |  |  | fastlane | bundle, install | ci | dichiarato | .github/actions/prepare-mobile-build/action.yaml:27 | bundle install | Installs fastlane and its plugins. |  | not measured |  | .github/workflows/github-release.yml:215 |  |  |  |  |  |  |  |  |  |  |  |
| builds | :app |  |  | android | ./gradlew, assembleRelease, -PreactNativeArchitectures=x86_64 | ci | dichiarato | .github/actions/build-android-maestro-apk/action.yaml:25 | ./gradlew assembleRelease | Release package with the JavaScript inside, for Maestro. |  | not measured | `[{"root": ".", "argv": ["echo", "RUNNING_E2E=true", ">", ".env"], "declared_in": ".github/actions/build-android-maestro-apk/action.yaml:11"}]` |  |  | android, @mattermost/calls-native, mattermost-hardware-keyboard, @mattermost/rnshare, @mattermost/rnutils, @mattermost/secure-pdf-viewer |  |  |  |  |  |  |  |  |  |
| builds | :app |  | detox/scripts/run_android_gradle_build.sh | android | ./gradlew, ${gradle_args[@]}, ${assemble_task}, app:assembleAndroidTest, -DtestBuildType=${build_type} | project | dichiarato | detox/scripts/run_android_gradle_build.sh:33 | app:assembleAndroidTest | Builds the app and its Detox test package. |  | not measured |  |  | yes |  |  |  |  |  |  |  |  |  |  |
| tests | @mattermost/rnshare |  |  | android | ./gradlew, --continue, :mattermost_rnshare:testDebugUnitTest, :mattermost_rnutils:testDebugUnitTest | ci | dichiarato | .github/workflows/ci.yml:106 | :mattermost_rnshare:testDebugUnitTest | Native unit tests of the share module and of the utilities. | `{"tools": [{"name": "java 17", "at": ".github/workflows/ci.yml:99"}]}` | not measured | `[{"root": ".", "argv": ["npm", "ci", "--ignore-scripts"], "declared_in": ".github/actions/prepare-node-deps/action.yaml:20"}]` |  |  |  |  | gradle test | unit |  |  |  |  |  |  |
| tests | @mattermost/rnutils |  |  | android | ./gradlew, --continue, :mattermost_rnshare:testDebugUnitTest, :mattermost_rnutils:testDebugUnitTest | ci | dichiarato | .github/workflows/ci.yml:106 | :mattermost_rnutils:testDebugUnitTest | Native unit tests of the share module and of the utilities. | `{"tools": [{"name": "java 17", "at": ".github/workflows/ci.yml:99"}]}` | not measured |  |  |  |  |  | gradle test | unit |  |  |  |  |  |  |
| tests | mattermost-mobile-test-runner |  |  | test-runner | ./gradlew, test | convention | dichiarato | test-runner/build.gradle.kts:15 | tasks.test | Runs the Kotlin test of the notification error handling on the JVM. |  | not measured |  |  |  |  |  | gradle test | unit | test-runner/src/test/kotlin/com/mattermost/helpers/push_notification/GeneralErrorHandlingTest.kt |  |  |  |  |  |
| prepares | mattermost-mobile-e2e |  |  | detox | npm, ci | ci | dichiarato | .github/workflows/ci.yml:53 | npm ci | Installs the dependencies of the suite. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile-e2e |  |  | detox | npm, ci, --prefer-offline, --no-audit, --no-fund | ci | dichiarato | .github/workflows/e2e-detox-pr.yml:637 | npm ci --prefer-offline | Installs the dependencies of the suite. |  | not measured |  | .github/actions/provision-e2e-servers/action.yml:105, .github/workflows/e2e-maestro-template.yml:165 |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile-e2e |  |  | detox | npm, install | ci | dichiarato | .github/workflows/e2e-android-template.yml:377 | npm install | Installs the dependencies of the suite on Android runners. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile-e2e |  |  | detox | npm, i | ci | dichiarato | .github/workflows/e2e-ios-template.yml:401 | npm i | Installs the dependencies of the suite on iOS runners. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile-e2e |  |  | detox | npx, detox, build-framework-cache | ci | dichiarato | .github/workflows/e2e-ios-template.yml:416 | build-framework-cache | Builds the Detox framework for the simulator. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile-e2e |  |  | detox | node, scripts/postinstall.js | project | dichiarato | detox/package.json:70 | scripts/postinstall.js | Patches Detox after the installation. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile-e2e |  |  | detox | tsx, provision/index.ts | project | dichiarato | detox/package.json:68 | tsx provision/index.ts | Licenses the test server and installs its plugins. | `{"services": [{"name": "a Mattermost Server", "at": "detox/provision/license.ts:24"}], "env": [{"name": "ADMIN_USERNAME", "at": "detox/provision/env.ts:15"}, {"name": "ADMIN_PASSWORD", "at": "detox/provision/env.ts:16"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile-e2e |  |  | detox | npm, run, provision, --, $url, $demo_flag | ci | dichiarato | .github/actions/provision-e2e-servers/action.yml:116 | npm run provision | Provisions each test server of a run. |  | not measured |  |  | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile-e2e |  |  | detox | ./create_android_emulator.sh | project | dichiarato | detox/package.json:48 | create_android_emulator.sh | Creates and boots the Android emulator. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile-e2e |  |  | detox | ./create_android_emulator.sh, $API_LEVEL, $AVD_NAME | ci | dichiarato | .github/workflows/e2e-maestro-template.yml:1010 | create_android_emulator.sh | Creates and boots the Android emulator for Maestro. |  | not measured |  |  | yes |  | `{"CI": "true"}` |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile-e2e |  |  | detox | cd, utils, &&, node, disable_ios_autofill.js | project | dichiarato | detox/package.json:58 | disable_ios_autofill.js | Turns off the password autofill of the simulator. |  | not measured |  |  | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile-e2e |  |  | detox | cd, utils, &&, node, generate_detox_config_ci.js | project | dichiarato | detox/package.json:59 | generate_detox_config_ci.js | Writes the Detox configuration of the device. |  | not measured |  |  | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile-e2e |  |  | . | bash, detox/scripts/preboot_ios_simulator.sh | ci | dichiarato | .github/workflows/e2e-maestro-template.yml:227 | preboot_ios_simulator.sh | Boots the iOS simulator. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | mattermost-mobile-e2e |  |  | detox | npm, run, test:unit | ci | dichiarato | .github/workflows/ci.yml:75 | npm run test:unit | Unit tests of the helpers of the suites. |  | not measured | `[{"root": "detox", "argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:53"}]` |  |  |  |  | node --test | unit |  |  |  |  |  |  |
| tests | mattermost-mobile-e2e |  |  | detox | node, --test, utils/*.test.js, &&, npx, tsx, --test, e2e/support/utils/transport_retry.test.ts, &&, npx, tsx, --test, e2e/support/utils/synchronization.test.ts, &&, npx, tsx, --test, e2e/support/classification_test_helper.test.ts, &&, npx, tsx, --test, e2e/support/server_api/client.test.ts, &&, npx, tsx, --test, e2e/support/server_api/common.test.ts, &&, npx, tsx, --test, e2e/support/server_api/system.test.ts, &&, npx, tsx, --test, shared/server-baseline.test.ts, &&, npx, tsx, --test, e2e/support/server_baseline.test.ts, &&, npx, tsx, --test, e2e/support/server_api/pool_guard.test.ts, &&, npx, tsx, --test, provision/plugins.test.ts | project | dichiarato | detox/package.json:62 | node --test utils/*.test.js | Unit tests of the helpers of the suites. |  | not measured |  |  | yes |  |  | node --test | unit |  |  |  |  |  |  |
| builds | mattermost-mobile-e2e |  |  | detox | ./scripts/run_detox.sh, build, -c, android.emu.debug | project | dichiarato | detox/package.json:49 | build -c android.emu.debug | Builds the Android debug app and its test package. |  | not measured |  |  |  | android/app |  |  |  |  |  |  |  |  |  |
| builds | mattermost-mobile-e2e |  |  | detox | npm, run, e2e:android-build | ci | dichiarato | .github/workflows/e2e-detox-pr.yml:638 | npm run e2e:android-build | Builds the Android debug app and its test package. |  | not measured |  |  |  | android/app |  |  |  |  |  |  |  |  |  |
| builds | mattermost-mobile-e2e |  |  | detox | ./scripts/run_detox.sh, build, -c, android.emu.release | project | dichiarato | detox/package.json:51 | build -c android.emu.release | Builds the Android release app and its test package. |  | not measured |  |  |  | android/app |  |  |  |  |  |  |  |  |  |
| builds | mattermost-mobile-e2e |  |  | detox | IOS=true, ./scripts/run_detox.sh, build, -c, ios.sim.debug | project | dichiarato | detox/package.json:53 | build -c ios.sim.debug | Builds the iOS debug app. |  | not measured |  |  | yes | Mattermost |  |  |  |  |  |  |  |  | The app ios.debug of .detoxrc.json declares no build command. |
| builds | mattermost-mobile-e2e |  |  | detox | IOS=true, ./scripts/run_detox.sh, build, -c, ios.sim.release | project | dichiarato | detox/package.json:56 | build -c ios.sim.release | Builds the iOS release app for the simulator. |  | not measured |  |  | yes | Mattermost |  |  |  |  |  |  |  |  |  |
| tests | mattermost-mobile-e2e | Mobile app |  | detox | npm, run, detox:config-gen, &&, ./scripts/run_detox.sh, test, -c, android.emu.debug, --record-logs, failing, --take-screenshots, failing | project | dichiarato | detox/package.json:50 | test -c android.emu.debug | Detox tests on the Android emulator. | `{"services": [{"name": "a Mattermost Server", "at": "detox/e2e/support/test_config.ts:18"}], "commands": [{"name": "npm run start", "at": "package.json:208"}]}` | not measured |  |  | yes |  |  | detox | ui |  |  | android |  |  |  |
| tests | mattermost-mobile-e2e | Mobile app |  | detox | npm, run, detox:config-gen, &&, ./scripts/run_detox.sh, test, -c, android.emu.release, --record-logs, failing, --take-screenshots, failing | project | dichiarato | detox/package.json:52 | test -c android.emu.release | Detox tests on the Android release app. |  | not measured |  |  | yes |  |  | detox | ui |  |  | android |  |  |  |
| tests | mattermost-mobile-e2e | Mobile app |  | . | detox/scripts/run_android_ci_shard.sh, $SDK_VERSION, $AVD_NAME, ${specs[@]} | ci | dichiarato | .github/workflows/e2e-android-template.yml:555 | run_android_ci_shard.sh | One shard of the Detox tests on Android. | `{"env": [{"name": "SITE_1_URL", "at": ".github/workflows/e2e-android-template.yml:535"}]}` | not measured |  |  | yes |  |  | detox | ui |  |  | android |  |  |  |
| tests | mattermost-mobile-e2e | Mobile app |  | detox | IOS=true, ./scripts/run_detox.sh, test, -c, ios.sim.debug, --record-logs, failing, --take-screenshots, failing | project | dichiarato | detox/package.json:54 | test -c ios.sim.debug | Detox tests on the iPhone simulator. |  | not measured |  |  | yes |  |  | detox | ui |  |  | ios |  |  |  |
| tests | mattermost-mobile-e2e | Mobile app |  | detox | IOS=true, ./scripts/run_detox.sh, test, -c, ios.ipad.debug, --record-logs, failing, --take-screenshots, failing | project | dichiarato | detox/package.json:55 | test -c ios.ipad.debug | Detox tests on the iPad simulator. |  | not measured |  |  | yes |  |  | detox | ui |  |  | ios |  |  |  |
| tests | mattermost-mobile-e2e | Mobile app |  | detox | IOS=true, ./scripts/run_detox.sh, test, -c, ios.sim.release, --record-logs, failing, --take-screenshots, failing | project | dichiarato | detox/package.json:57 | test -c ios.sim.release | Detox tests on the iOS release app. |  | not measured |  |  | yes |  |  | detox | ui |  |  | ios |  |  |  |
| tests | mattermost-mobile-e2e | Mobile app |  | detox | npm, run, e2e:ios-test, --, $@, --, --json, --outputFile=artifacts/jest-results.json | ci | dichiarato | .github/workflows/e2e-ios-template.yml:779 | npm run e2e:ios-test | One shard of the Detox tests on iPhone. |  | not measured | `[{"root": ".", "argv": ["npm", "run", "start"], "declared_in": ".github/workflows/e2e-ios-template.yml:707"}, {"root": "detox", "argv": ["npm", "run", "detox:config-gen"], "declared_in": ".github/workflows/e2e-ios-template.yml:763"}]` |  | yes |  |  | detox | ui |  |  | ios |  |  |  |
| tests | mattermost-mobile-e2e | Mobile app |  | detox | npm, run, e2e:ios-ipad-test, --, $@, --, --json, --outputFile=artifacts/jest-results.json | ci | dichiarato | .github/workflows/e2e-ios-template.yml:777 | npm run e2e:ios-ipad-test | One shard of the Detox tests on iPad. |  | not measured |  |  | yes |  |  | detox | ui |  |  | ios |  |  |  |
| tests | mattermost-mobile-e2e | Mobile app | detox/scripts/run_detox.sh | detox | ${detox_dir}/node_modules/.bin/detox, $@ | project | dichiarato | detox/scripts/run_detox.sh:17 | node_modules/.bin/detox | Detox with the words of the script that calls it. |  | not measured |  |  | yes |  |  | detox | ui |  |  |  |  |  |  |
| starts | mattermost-mobile-e2e |  |  | detox | node, webhook_server.js | project | dichiarato | detox/package.json:67 | node webhook_server.js | Starts the server that plays the integrations. |  | not measured |  |  |  |  |  |  |  |  |  |  | 3000 | detox/webhook_server.js:12 |  |
| starts | mattermost-mobile-e2e |  |  | . | bash, detox/scripts/start_webhook_sidecar.sh | ci | dichiarato | .github/workflows/e2e-ios-template.yml:693 | start_webhook_sidecar.sh | Starts the webhook server and its public tunnel. |  | not measured |  | .github/workflows/e2e-android-template.yml:530 |  |  |  |  |  |  |  |  | 3000 | detox/webhook_server.js:12 |  |
| starts | mattermost-mobile-e2e |  | detox/scripts/start_webhook_sidecar.sh | detox | node, webhook_server.js | project | dichiarato | detox/scripts/start_webhook_sidecar.sh:157 | node webhook_server.js | Starts the server that plays the integrations. |  | not measured |  |  |  |  |  |  |  |  |  |  | 3000 | detox/webhook_server.js:12 |  |
| prepares | mattermost-mobile-maestro |  |  | detox/maestro | npm, ci, --prefer-offline, --no-audit, --no-fund | ci | dichiarato | .github/workflows/e2e-maestro-template.yml:268 | npm ci --prefer-offline | Installs the helpers of the Maestro suite. |  | not measured |  | .github/workflows/e2e-maestro-template.yml:886 |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile-maestro |  |  | detox/maestro | npx, tsx, fixtures/seed.ts | ci | dichiarato | .github/workflows/e2e-maestro-template.yml:269 | fixtures/seed.ts | Creates the user, the team and the channel of the flows. | `{"services": [{"name": "a Mattermost Server", "at": "detox/maestro/fixtures/seed.ts:11"}], "env": [{"name": "SITE_1_URL", "at": "detox/maestro/fixtures/seed.ts:11"}]}` | not measured |  | .github/workflows/e2e-maestro-template.yml:887 |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile-maestro |  | detox/maestro/scripts/setup_local.sh | detox/maestro | npm, install, --silent, --no-audit, --no-fund | project | dichiarato | detox/maestro/scripts/setup_local.sh:58 | npm install --silent | Installs the helpers for a local run. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mattermost-mobile-maestro |  | detox/maestro/scripts/setup_local.sh | detox/maestro | npx, tsx, fixtures/seed.ts | project | dichiarato | detox/maestro/scripts/setup_local.sh:64 | fixtures/seed.ts | Seeds a local server. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | mattermost-mobile-maestro | Mobile app |  | detox/maestro | maestro, test, --platform, android, flows/ | project | dichiarato | detox/maestro/package.json:8 | --platform android | Maestro flows on the Android emulator. | `{"tools": [{"name": "Maestro CLI 2.11.0", "at": "detox/maestro/maestro-version.json:2"}]}` | not measured |  |  |  |  |  | maestro | ui |  |  | android |  |  |  |
| tests | mattermost-mobile-maestro | Mobile app |  | detox/maestro | maestro, test, --platform, ios, flows/ | project | dichiarato | detox/maestro/package.json:7 | --platform ios | Maestro flows on the iOS simulator. |  | not measured |  |  |  |  |  | maestro | ui |  |  | ios |  |  |  |
| tests | mattermost-mobile-maestro | Mobile app |  | detox/maestro | maestro, test, --dry-run, flows/ | project | dichiarato | detox/maestro/package.json:9 | --dry-run | Checks the Maestro flows without running them. |  | not measured |  |  |  |  |  | maestro | ui |  |  | android |  |  | No device: it only checks the flows. |
| tests | mattermost-mobile-maestro | Mobile app |  | . | detox/maestro/scripts/run_ci_batches.sh, --platform, ios, --device, $SIMULATOR_ID | ci | dichiarato | .github/workflows/e2e-maestro-template.yml:369 | run_ci_batches.sh --platform ios | Batches of Maestro flows on iOS. |  | not measured | `[{"root": "detox/maestro", "argv": ["npx", "tsx", "fixtures/seed.ts"], "declared_in": ".github/workflows/e2e-maestro-template.yml:269"}]` |  | yes |  |  | maestro | ui |  |  | ios |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | surface | port | before | rests_on | needs | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Mobile app | . | npm, run, android | proposal | proposto | Starts the bundler and the Android app. | No file starts everything: the bundler and the Android app are the parts of the repository, and the Mattermost Server they need is started elsewhere. | yes | android |  | `[{"root": ".", "argv": ["npm", "install"], "declared_in": "package.json:2"}, {"root": ".", "argv": ["npm", "run", "start"], "declared_in": "package.json:208"}]` | package.json:181, package.json:208, detox/e2e/support/test_config.ts:18 | `{"services": [{"name": "a Mattermost Server on port 8065", "at": "detox/e2e/support/test_config.ts:18"}]}` | not measured |
| debug | mattermost-mobile-e2e |  | detox | node, --inspect, webhook_server.js | proposal | proposto | Starts the webhook server with the inspector. | The webhook server is a Node program, and --inspect is the documented way to attach to it. |  |  |  |  | detox/package.json:67, detox/webhook_server.js:82 |  | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RUNNING_E2E | Says that the bundle is for the end-to-end suites. | no | mattermost-mobile | starts, builds | index.tsx:4 | no | silence of the log box during the suites |  | `[{"where": "ci", "at": ".github/actions/build-android-maestro-apk/action.yaml:11", "how": "literal"}]` |
| NODE_ENV | Mode of the JavaScript build. | no | mattermost-mobile, fastlane | prepares, builds | babel.config.js:66 | no | extraction of the messages at build time |  | `[{"where": "ci", "at": ".github/actions/prepare-node-deps/action.yaml:17", "how": "literal"}, {"where": "script", "at": "scripts/build.sh:4", "how": "literal"}, {"where": "env file", "at": "fastlane/.env.default", "how": "literal"}]` |
| BABEL_ENV | Mode of Babel in the release builds. | no | fastlane | builds | fastlane/.env.default | no | mode of Babel |  | `[{"where": "env file", "at": "fastlane/.env.default", "how": "literal"}]` |
| NODE_OPTIONS | Options of Node, here the memory limit. | no | mattermost-mobile, fastlane, mattermost-mobile-e2e | tests, builds | detox/scripts/run_detox.sh:12 | no | more memory for Node |  | `[{"where": "script", "at": "package.json:209", "how": "literal"}, {"where": "env file", "at": "fastlane/.env.default", "how": "literal"}, {"where": "script", "at": "ios/bundleReactNative.sh:5", "how": "literal"}, {"where": "template", "at": "fastlane/env_vars_example:22", "how": "literal"}]` |
| TZ | Timezone of the unit tests. | no | mattermost-mobile | tests | jest.config.js:5 | no | stable times in the tests | jest.config.js:5 | `[{"where": "script", "at": "jest.config.js:5", "how": "literal"}]` |
| EXPO_OS | Platform name that the entry file sets itself. | no | mattermost-mobile | starts | index.tsx:21 | no | platform name for Expo |  | `[{"where": "script", "at": "index.tsx:21", "how": "reference"}]` |
| INTUNE_ENABLED | Builds the app with the private Intune module. | no | mattermost-mobile, Mattermost, fastlane | prepares, builds, release | react-native.config.js:7 | no | Microsoft Intune management |  | `[{"where": "ci", "at": ".github/workflows/build-pr.yml:11", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build-ios-release.yml:14", "how": "literal"}, {"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}]` |
| INTUNE_CLIENT_ID | Application id of the Intune registration. | no | fastlane | release | fastlane/Fastfile:613 | no | Microsoft Intune management |  | `[{"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}, {"where": "env file", "at": "fastlane/.env.ios.beta", "how": "literal"}, {"where": "env file", "at": "fastlane/.env.ios.pr", "how": "literal"}]` |
| OSTYPE | Operating system, given by the shell. | no | mattermost-mobile | prepares, builds | scripts/postinstall.sh:4 | no | Pods on macOS |  |  |
| SKIP_SETUP | Skips the installation in the build script. | no | mattermost-mobile | builds | scripts/build.sh:48 | no | clean installation before a build |  |  |
| SENTRY_ENABLED | Turns Sentry on in a build. | no | :app, Mattermost, fastlane | builds, release | fastlane/Fastfile:165 | no | error reports |  | `[{"where": "env file", "at": "fastlane/.env.android.release", "how": "literal"}, {"where": "env file", "at": "fastlane/.env.android.beta", "how": "literal"}, {"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}, {"where": "env file", "at": "fastlane/.env.ios.beta", "how": "literal"}]` |
| SENTRY_ORG | Sentry organisation. | no | fastlane | release | fastlane/Fastfile:167 | no | error reports |  | `[{"where": "env file", "at": "fastlane/.env.android.release", "how": "literal"}, {"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}]` |
| SENTRY_PROJECT_ANDROID | Sentry project of Android. | no | fastlane | release | fastlane/Fastfile:169 | no | error reports |  | `[{"where": "env file", "at": "fastlane/.env.android.release", "how": "literal"}, {"where": "env file", "at": "fastlane/.env.android.beta", "how": "literal"}]` |
| SENTRY_PROJECT_IOS | Sentry project of iOS. | no | fastlane | release | fastlane/Fastfile:168 | no | error reports |  | `[{"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}, {"where": "env file", "at": "fastlane/.env.ios.beta", "how": "literal"}]` |
| SENTRY_DSN_ANDROID | Address of the Android Sentry project. | yes | fastlane | release | fastlane/Fastfile:171 | no | error reports |  | `[{"where": "ci", "at": ".github/workflows/build-android-release.yml:52", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-android-beta.yml:53", "how": "secret"}]` |
| SENTRY_DSN_IOS | Address of the iOS Sentry project. | yes | fastlane | release | fastlane/Fastfile:170 | no | error reports |  | `[{"where": "ci", "at": ".github/workflows/build-ios-release.yml:64", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-ios-beta.yml:112", "how": "secret"}]` |
| SENTRY_AUTH_TOKEN | Key of the Sentry CLI. | yes | fastlane | release | fastlane/Fastfile:221 | no | upload of the symbols to Sentry |  | `[{"where": "ci", "at": ".github/workflows/build-android-release.yml:51", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-ios-release.yml:63", "how": "secret"}]` |
| SENTRY_URL | Address of the Sentry server. | no | fastlane | release | fastlane/Fastfile:214 | no | another Sentry server | fastlane/Fastfile:214 |  |
| RUDDER_API_KEY | Key that the configure lane writes in the app's configuration. | yes | fastlane | release | fastlane/Fastfile:160 | no | key written in the configuration of the app |  |  |
| SHOW_REVIEW | Turns on the review prompt. | no | fastlane | release | fastlane/Fastfile:175 | no | review prompt |  | `[{"where": "env file", "at": "fastlane/.env.android.release", "how": "literal"}, {"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}]` |
| SHOW_ONBOARDING | Turns on the onboarding. | no | fastlane | release | fastlane/Fastfile:180 | no | onboarding screens |  | `[{"where": "env file", "at": "fastlane/.env.android.release", "how": "literal"}, {"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}]` |
| COLLECT_NETWORK_METRICS | Turns on the collection of network metrics. | no | fastlane | release | fastlane/Fastfile:185 | no | network metrics |  | `[{"where": "env file", "at": "fastlane/.env.android.release", "how": "literal"}, {"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}]` |
| APP_AUTH_SCHEME | Address scheme of the sign-in redirect. | no | fastlane | release | fastlane/Fastfile:190 | no | another scheme for single sign-on |  |  |
| APP_AUTH_SCHEME_BETA | Address scheme of the sign-in redirect of the beta app. | no | fastlane | release | fastlane/Fastfile:191 | no | another scheme for single sign-on |  |  |
| APP_NAME | Name shown by the app. | no | fastlane | release | fastlane/Fastfile:504 | no | name of the app | fastlane/Fastfile:504 | `[{"where": "env file", "at": "fastlane/.env.android.release", "how": "literal"}, {"where": "template", "at": "fastlane/env_vars_example:7", "how": "literal"}]` |
| APP_SCHEME | Address scheme that opens the app. | no | fastlane | release | fastlane/Fastfile:508 | no | address scheme of the app | fastlane/Fastfile:508 | `[{"where": "env file", "at": "fastlane/.env.android.release", "how": "literal"}, {"where": "template", "at": "fastlane/env_vars_example:8", "how": "literal"}]` |
| MAIN_APP_IDENTIFIER | Identifier of the app. | no | fastlane | release | fastlane/Fastfile:505 | no | identifier of the app | fastlane/Fastfile:505 | `[{"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}, {"where": "env file", "at": "fastlane/.env.android.release", "how": "literal"}]` |
| EXTENSION_APP_IDENTIFIER | Identifier of the iOS share extension. | no | fastlane | release | fastlane/Fastfile:549 | no | identifier of the share extension | fastlane/Fastfile:549 | `[{"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}]` |
| NOTIFICATION_SERVICE_IDENTIFIER | Identifier of the iOS notification service. | no | fastlane | release | fastlane/Fastfile:573 | no | identifier of the notification service | fastlane/Fastfile:573 | `[{"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}]` |
| IOS_APP_GROUP | App group shared by the iOS targets. | no | fastlane | release | fastlane/Fastfile:506 | no | app group | fastlane/Fastfile:506 | `[{"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}]` |
| IOS_ICLOUD_CONTAINER | iCloud container of the app. | no | fastlane | release | fastlane/Fastfile:507 | no | iCloud container | fastlane/Fastfile:507 | `[{"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}]` |
| IOS_KEYCHAIN_GROUP | Keychain group of the app. | no | fastlane | release | fastlane/Fastfile:510 | no | keychain group |  |  |
| IOS_BUILD_EXPORT_METHOD | How the iOS package is exported. | no | fastlane | release | fastlane/Fastfile:770 | no | export method | fastlane/Fastfile:770 | `[{"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}]` |
| IOS_IN_HOUSE | Says that the Apple account is an enterprise one. | no | fastlane | release | fastlane/Fastfile:1125 | no | enterprise account |  |  |
| IOS_API_ISSUER_ID | Issuer of the App Store Connect key. | yes | fastlane | release | fastlane/Fastfile:1109 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/build-ios-release.yml:58", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-ios-beta.yml:106", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-pr.yml:53", "how": "secret"}]` |
| IOS_API_KEY | App Store Connect key. | yes | fastlane | release | fastlane/Fastfile:1110 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/build-ios-release.yml:59", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-ios-beta.yml:107", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-pr.yml:54", "how": "secret"}]` |
| IOS_API_KEY_ID | Id of the App Store Connect key. | yes | fastlane | release | fastlane/Fastfile:415 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/build-ios-release.yml:60", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-ios-beta.yml:108", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-pr.yml:55", "how": "secret"}]` |
| FASTLANE_TEAM_ID | Apple team that signs. | no | fastlane | release | fastlane/Fastfile:601 | no | Apple team of the project |  | `[{"where": "ci", "at": ".github/workflows/build-ios-release.yml:57", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-pr.yml:52", "how": "secret"}, {"where": "template", "at": "fastlane/env_vars_example:34", "how": "empty"}]` |
| MATCH_TYPE | Kind of provisioning profile. | no | fastlane | release | fastlane/Fastfile:419 | no | kind of provisioning profile | fastlane/Fastfile:419 | `[{"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}]` |
| MATCH_APP_IDENTIFIER | Identifiers whose profiles are fetched. | no | fastlane | release | fastlane/Fastfile:745 | yes |  |  | `[{"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}, {"where": "env file", "at": "fastlane/.env.ios.beta", "how": "literal"}]` |
| MATCH_PASSWORD | Opens the repository of the certificates. | yes | fastlane | release | fastlane/Fastfile:664 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/build-ios-release.yml:62", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-ios-beta.yml:110", "how": "secret"}, {"where": "template", "at": "fastlane/env_vars_example:27", "how": "empty"}]` |
| MATCH_GIT_URL | Repository of the certificates, read by fastlane match itself. | yes | fastlane | release | fastlane/Fastfile:417 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/build-ios-release.yml:61", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-pr.yml:56", "how": "secret"}, {"where": "template", "at": "fastlane/env_vars_example:29", "how": "empty"}]` |
| MATCH_READONLY | Read by fastlane match itself. | no | fastlane | release | fastlane/Fastfile:417 | no | read-only certificates |  | `[{"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}]` |
| MATCH_SHALLOW_CLONE | Read by fastlane match itself. | no | fastlane | release | fastlane/Fastfile:417 | no | shallow clone of the certificates |  | `[{"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}]` |
| MATCH_SKIP_DOCS | Read by fastlane match itself. | no | fastlane | release | fastlane/Fastfile:417 | no | documentation of the certificates |  | `[{"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}]` |
| MATCH_USERNAME | Apple account, read by fastlane match itself. | no | fastlane | release | fastlane/env_vars_example:25 | no | Apple account of match |  | `[{"where": "template", "at": "fastlane/env_vars_example:25", "how": "empty"}]` |
| MATCH_KEYCHAIN_PASSWORD | Opens the keychain, read by fastlane match itself. | yes | fastlane | release | fastlane/env_vars_example:28 | no | keychain of the machine |  | `[{"where": "template", "at": "fastlane/env_vars_example:28", "how": "empty"}]` |
| FASTLANE_PASSWORD | Apple account, read by fastlane itself. | yes | fastlane | release | fastlane/env_vars_example:26 | no | Apple account without an API key |  | `[{"where": "template", "at": "fastlane/env_vars_example:26", "how": "empty"}]` |
| PILOT_USERNAME | Apple account, read by fastlane pilot itself. | no | fastlane | release | fastlane/env_vars_example:38 | no | Apple account of pilot |  | `[{"where": "template", "at": "fastlane/env_vars_example:38", "how": "empty"}]` |
| PILOT_SKIP_WAITING_FOR_BUILD_PROCESSING | Read by fastlane pilot itself. | no | fastlane | release | fastlane/Fastfile:1141 | no | wait for Apple's processing |  | `[{"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}]` |
| FASTLANE_XCODEBUILD_SETTINGS_TIMEOUT | Read by fastlane gym itself. | no | fastlane | builds | fastlane/Fastfile:777 | no | timeout of xcodebuild |  | `[{"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}]` |
| FASTLANE_XCODEBUILD_SETTINGS_RETRIES | Read by fastlane gym itself. | no | fastlane | builds | fastlane/Fastfile:777 | no | retries of xcodebuild |  | `[{"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}]` |
| SYNC_PROVISIONING_PROFILES | Fetches the provisioning profiles. | no | fastlane | release | fastlane/Fastfile:663 | no | fetch of the provisioning profiles |  | `[{"where": "env file", "at": "fastlane/.env.ios.release", "how": "literal"}]` |
| SPACESHIP_SKIP_2FA_UPGRADE | Set by the Fastfile for fastlane. | no | fastlane | release | fastlane/Fastfile:14 | no | no prompt of Apple | fastlane/Fastfile:14 | `[{"where": "script", "at": "fastlane/Fastfile:14", "how": "literal"}]` |
| SUPPLY_JSON_KEY | Service account of Google Play. | yes | fastlane | release | fastlane/Fastfile:1188 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/build-android-release.yml:53", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-android-beta.yml:54", "how": "secret"}, {"where": "template", "at": "fastlane/env_vars_example:44", "how": "empty"}]` |
| SUPPLY_PACKAGE_NAME | Package on Google Play. | no | fastlane | release | fastlane/Fastfile:1190 | yes |  |  | `[{"where": "env file", "at": "fastlane/.env.android.release", "how": "literal"}, {"where": "env file", "at": "fastlane/.env.android.beta", "how": "literal"}]` |
| SUPPLY_TRACK | Track on Google Play. | no | fastlane | release | fastlane/Fastfile:1191 | yes |  |  | `[{"where": "env file", "at": "fastlane/.env.android.release", "how": "literal"}, {"where": "env file", "at": "fastlane/.env.android.beta", "how": "literal"}]` |
| SUPPLY_VALIDATE_ONLY | Read by fastlane supply itself. | no | fastlane | release | fastlane/Fastfile:1189 | no | validation without publishing |  | `[{"where": "env file", "at": "fastlane/.env.android.release", "how": "literal"}]` |
| ANDROID_BUILD_TASK | Gradle task of the Android build. | no | fastlane | builds | fastlane/Fastfile:989 | no | another Gradle task | fastlane/Fastfile:989 |  |
| SEPARATE_APKS | Makes one package per architecture. | no | fastlane | builds | fastlane/Fastfile:998 | no | one package per architecture | fastlane/Fastfile:998 | `[{"where": "env file", "at": "fastlane/.env.android.release", "how": "literal"}]` |
| UNIVERSAL_APK | Also makes a universal package. | no | fastlane | builds | fastlane/Fastfile:999 | no | universal package | fastlane/Fastfile:999 |  |
| BUILD_FOR_RELEASE | Builds the release configuration. | no | fastlane | builds | fastlane/Fastfile:754 | no | release configuration |  | `[{"where": "env file", "at": "fastlane/.env.android.release", "how": "literal"}, {"where": "script", "at": "fastlane/Fastfile:441", "how": "literal"}]` |
| BETA_BUILD | Says that the build is a beta. | no | fastlane | release | fastlane/Fastfile:1060 | no | beta names and links |  | `[{"where": "env file", "at": "fastlane/.env.android.beta", "how": "literal"}, {"where": "env file", "at": "fastlane/.env.ios.beta", "how": "literal"}]` |
| BUILD_PR | Says that the build is of a pull request. | no | fastlane | builds | fastlane/Fastfile:16 | no | build of a pull request |  | `[{"where": "env file", "at": "fastlane/.env.android.pr", "how": "literal"}, {"where": "env file", "at": "fastlane/.env.ios.pr", "how": "literal"}]` |
| REPLACE_ASSETS | Replaces the icons with the release ones. | no | fastlane | builds | fastlane/Fastfile:678 | no | release icons |  | `[{"where": "env file", "at": "fastlane/.env.android.release", "how": "literal"}]` |
| BRANCH_TO_BUILD | Branch that is built or bumped. | no | fastlane, mattermost-mobile | builds, release | fastlane/Fastfile:28 | no | branch to build | scripts/bump.sh:8 | `[{"where": "ci", "at": ".github/workflows/build-pr.yml:49", "how": "reference"}, {"where": "template", "at": "fastlane/env_vars_example:4", "how": "literal"}]` |
| GIT_BRANCH | Branch when BRANCH_TO_BUILD is not set. | no | fastlane | builds | fastlane/Fastfile:28 | no | branch to build |  |  |
| GIT_LOCAL_BRANCH | Local branch of a build. | no | fastlane, mattermost-mobile | builds, release | fastlane/Fastfile:41 | no | name of the local branch | fastlane/Fastfile:41 | `[{"where": "template", "at": "fastlane/env_vars_example:5", "how": "literal"}]` |
| COMMIT_CHANGES_TO_GIT | Commits the changed versions. | no | fastlane | release | fastlane/Fastfile:23 | no | commit of the version |  | `[{"where": "script", "at": "scripts/bump.sh:59", "how": "literal"}]` |
| RESET_GIT_BRANCH | Resets the branch after a build. | no | fastlane | builds | fastlane/Fastfile:50 | no | reset of the branch after a build |  | `[{"where": "template", "at": "fastlane/env_vars_example:18", "how": "literal"}]` |
| INCREMENT_BUILD_NUMBER | Raises the build number. | no | fastlane | release | fastlane/Fastfile:122 | no | new build number |  | `[{"where": "script", "at": "scripts/bump.sh:61", "how": "literal"}]` |
| INCREMENT_BUILD_NUMBER_MESSAGE | Message of the build-number commit. | no | fastlane | release | fastlane/Fastfile:135 | no | commit message | fastlane/Fastfile:135 |  |
| INCREMENT_VERSION_NUMBER_MESSAGE | Message of the version commit. | no | fastlane | release | fastlane/Fastfile:104 | no | commit message | fastlane/Fastfile:104 |  |
| BUILD_NUMBER | Build number to set. | no | fastlane, mattermost-mobile | release | fastlane/Fastfile:123 | no | chosen build number |  | `[{"where": "script", "at": "scripts/bump.sh:62", "how": "reference"}]` |
| VERSION_NUMBER | Version to set. | no | fastlane, mattermost-mobile | release | fastlane/Fastfile:83 | no | version change |  | `[{"where": "script", "at": "scripts/bump.sh:66", "how": "reference"}]` |
| BUMP_BUILD_NUMBER | Asks the bump of the build number. | no | mattermost-mobile | release | scripts/bump.sh:10 | no | new build number | scripts/bump.sh:10 |  |
| BUMP_VERSION_NUMBER | Asks the bump of the version. | no | mattermost-mobile | release | scripts/bump.sh:12 | no | new version | scripts/bump.sh:12 |  |
| CREATE_PR | Opens the pull request of the bump. | no | mattermost-mobile | release | scripts/bump.sh:13 | no | pull request of the bump | scripts/bump.sh:13 |  |
| PR_REVIEWERS | Reviewers of the bump's pull request. | no | mattermost-mobile | release | scripts/bump.sh:9 | no | reviewers of the bump | scripts/bump.sh:9 |  |
| PR_EXTRA_MESSAGE | Extra text of the bump's pull request. | no | mattermost-mobile | release | scripts/bump.sh:14 | no | text of the bump | scripts/bump.sh:14 |  |
| AWS_REGION | Region of the bucket. | no | fastlane | release | fastlane/Fastfile:284 | no | upload of the packages |  | `[{"where": "env file", "at": "fastlane/.env.android.release", "how": "literal"}, {"where": "ci", "at": ".github/workflows/e2e-android-template.yml:172", "how": "literal"}]` |
| AWS_BUCKET_NAME | Bucket of the packages. | no | fastlane | release | fastlane/Fastfile:285 | no | upload of the packages |  | `[{"where": "ci", "at": ".github/workflows/build-android-release.yml:65", "how": "secret"}, {"where": "env file", "at": "fastlane/.env.android.pr", "how": "literal"}]` |
| AWS_BUCKET_DNS_NAME | Public name of the bucket. | no | fastlane | release | fastlane/Fastfile:286 | no | public links of the packages |  | `[{"where": "env file", "at": "fastlane/.env.android.release", "how": "literal"}]` |
| AWS_FOLDER_NAME | Folder in the bucket. | no | fastlane | release | fastlane/Fastfile:291 | no | folder of the packages |  | `[{"where": "env file", "at": "fastlane/.env.android.release", "how": "literal"}]` |
| AWS_ACCESS_KEY_ID | Key of AWS when OIDC is not used. | yes | fastlane | release | fastlane/Fastfile:302 | no | upload of the packages of a pull request |  | `[{"where": "ci", "at": ".github/workflows/build-pr.yml:50", "how": "secret"}]` |
| AWS_SECRET_ACCESS_KEY | Secret key of AWS when OIDC is not used. | yes | fastlane | release | fastlane/Fastfile:303 | no | upload of the packages of a pull request |  | `[{"where": "ci", "at": ".github/workflows/build-pr.yml:51", "how": "secret"}]` |
| MATTERMOST_WEBHOOK_URL | Incoming webhook of the announcement. | yes | fastlane | release | fastlane/Fastfile:1080 | no | announcement of a build |  | `[{"where": "ci", "at": ".github/workflows/build-android-release.yml:50", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-ios-release.yml:56", "how": "secret"}]` |
| TAG | Tag when GITHUB_REF_NAME is not set. | no | fastlane | release | fastlane/Fastfile:379 | no | tag of the release |  | `[{"where": "ci", "at": ".github/workflows/github-release.yml:50", "how": "reference"}]` |
| GITHUB_REF_NAME | Given by GitHub Actions. | no | fastlane | release | fastlane/Fastfile:18 | no | branch or tag of the run |  |  |
| GITHUB_TOKEN | Access to the GitHub API. | yes | fastlane, mattermost-mobile-e2e | release, prepares | fastlane/Fastfile:396 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/github-release.yml:226", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-ios-beta.yml:53", "how": "secret"}]` |
| SNYK_TOKEN | Account of Snyk for the bill of materials. | yes |  | release | .github/workflows/github-release.yml:66 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/github-release.yml:66", "how": "secret"}]` |
| STORE_FILE | Name of the Android keystore file of the private repository. | no |  | release | .github/actions/prepare-android-build/action.yaml:41 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/build-android-release.yml:37", "how": "secret"}]` |
| STORE_ALIAS | Line of gradle.properties with the alias of the key. | yes |  | release | .github/actions/prepare-android-build/action.yaml:44 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/build-android-release.yml:38", "how": "secret"}]` |
| STORE_PASSWORD | Line of gradle.properties that opens the keystore. | yes |  | release | .github/actions/prepare-android-build/action.yaml:45 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/build-android-release.yml:39", "how": "secret"}]` |
| MATTERMOST_BUILD_GH_TOKEN | Access to the private repository of the keystore. | yes |  | release | .github/actions/prepare-android-build/action.yaml:33 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/build-android-release.yml:40", "how": "secret"}]` |
| USE_CCACHE | Uses ccache for the Pods. | no | Mattermost | prepares | ios/Podfile:19 | no | compiler cache | ios/Podfile.properties.json:5 |  |
| EX_DEV_CLIENT_NETWORK_INSPECTOR | Network inspector of Expo. | no | Mattermost | prepares | ios/Podfile:25 | no | network inspector | ios/Podfile:25 |  |
| RCT_USE_RN_DEP | Uses the prebuilt dependencies of React Native. | no | Mattermost | prepares | ios/Podfile:26 | no | prebuilt dependencies | ios/Podfile:26 |  |
| RCT_USE_PREBUILT_RNCORE | Uses the prebuilt core of React Native. | no | Mattermost | prepares | ios/Podfile:27 | no | prebuilt core | ios/Podfile:27 |  |
| EXPO_USE_PRECOMPILED_MODULES | Uses the precompiled Expo modules. | no | Mattermost | prepares | ios/Podfile:28 | no | precompiled Expo modules | ios/Podfile:28 |  |
| RCT_HERMES_V1_ENABLED | Uses Hermes V1. | no | Mattermost | prepares | ios/Podfile:29 | no | Hermes V1 | ios/Podfile:29 |  |
| RCT_NEW_ARCH_ENABLED | Read by the React Native Pods: new architecture. | no | Mattermost | prepares | package.json:204 | no | new architecture |  | `[{"where": "script", "at": "package.json:204", "how": "literal"}]` |
| EXPO_USE_COMMUNITY_AUTOLINKING | Uses the autolinking of the community CLI. | no | android, Mattermost | prepares, builds | android/settings.gradle:26 | no | autolinking of the community CLI |  |  |
| ANDROID_HOME | Folder of the Android SDK. | no | :app | starts, builds | .solidarity:14 | yes |  |  |  |
| DWARF_DSYM_FOLDER_PATH | Folder of the symbols, given by Xcode. | no | Mattermost | builds | ios/uploadDebugSymbols.sh:7 | no | upload of the symbols |  |  |
| HOME | Home folder, to find nvm. | no | Mattermost | builds | ios/bundleReactNative.sh:3 | no | Node of nvm |  |  |
| CI | Says that the run is in the CI. | no | fastlane, mattermost-mobile-e2e | builds, tests | fastlane/Fastfile:17 | no | behaviour of the CI |  | `[{"where": "script", "at": "scripts/bump.sh:75", "how": "literal"}]` |
| IOS | Chooses iOS. | no | mattermost-mobile-e2e | tests | detox/e2e/config.js:4 | no | iOS instead of Android |  | `[{"where": "script", "at": "detox/package.json:54", "how": "literal"}]` |
| CI_NODE_INDEX | Number of the shard. | no | mattermost-mobile-e2e | tests | detox/e2e/config.js:5 | no | number of the shard | detox/e2e/config.js:5 |  |
| DETOX_MAX_WORKERS | Workers of Detox. | no | mattermost-mobile-e2e | tests | detox/e2e/config.js:6 | no | parallel workers | detox/e2e/config.js:7 |  |
| LOW_BANDWIDTH_MODE | Longer timeouts on a slow network. | no | mattermost-mobile-e2e | tests | detox/e2e/config.js:13 | no | longer timeouts |  | `[{"where": "ci", "at": ".github/workflows/e2e-ios-template.yml:907", "how": "variable"}]` |
| DETOX_SETUP_DONE | Set by the suite after its setup. | no | mattermost-mobile-e2e | tests | detox/e2e/test/setup.ts:279 | no | setup once |  |  |
| DETOX_TEST_RETRIES | Retries of a test. | no | mattermost-mobile-e2e | tests | detox/e2e/test/setup.ts:252 | no | retries | detox/e2e/test/setup.ts:252 |  |
| SITE_1_URL | First test server; the Maestro seed requires it. | no | mattermost-mobile-e2e, mattermost-mobile-maestro | tests, prepares | detox/e2e/support/test_config.ts:14 | no | another server than localhost | detox/e2e/support/test_config.ts:19 | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:184", "how": "variable"}, {"where": "docs", "at": "detox/README.md:24", "how": "literal"}]` |
| SITE_2_URL | Second test server. | no | mattermost-mobile-e2e | tests | detox/e2e/support/test_config.ts:15 | no | tests with two servers | detox/e2e/support/test_config.ts:21 | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:185", "how": "variable"}]` |
| SITE_3_URL | Third test server. | no | mattermost-mobile-e2e | tests | detox/e2e/support/test_config.ts:16 | no | tests with three servers | detox/e2e/support/test_config.ts:23 | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:186", "how": "variable"}]` |
| IOS_SITE_1_URL | First server of the iOS run. | no | mattermost-mobile-e2e | tests | detox/e2e/support/test_config.ts:9 | no | server of iOS |  |  |
| IOS_SITE_2_URL | Second server of the iOS run. | no | mattermost-mobile-e2e | tests | detox/e2e/support/test_config.ts:10 | no | second server of iOS |  |  |
| ANDROID_SITE_1_URL | First server of the Android run. | no | mattermost-mobile-e2e | tests | detox/e2e/support/test_config.ts:9 | no | server of Android |  |  |
| ANDROID_SITE_2_URL | Second server of the Android run. | no | mattermost-mobile-e2e | tests | detox/e2e/support/test_config.ts:10 | no | second server of Android |  |  |
| SITE_URL | Server of the webhook server and of the local setup. | no | mattermost-mobile-e2e, mattermost-mobile-maestro | starts, prepares | detox/webhook_server.js:15 | no | another server than localhost | detox/webhook_server.js:91 |  |
| ADMIN_USERNAME | Administrator of the test server. | no | mattermost-mobile-e2e, mattermost-mobile-maestro | tests, prepares, starts | detox/e2e/support/test_config.ts:31 | no | another administrator | detox/e2e/support/test_config.ts:31 | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:174", "how": "secret"}, {"where": "docs", "at": "detox/README.md:25", "how": "literal"}]` |
| ADMIN_PASSWORD | Opens the administrator account; provisioning requires it. | yes | mattermost-mobile-e2e, mattermost-mobile-maestro | tests, prepares, starts | detox/e2e/support/test_config.ts:32 | no | another administrator | detox/e2e/support/test_config.ts:32 | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:175", "how": "secret"}]` |
| ADMIN_EMAIL | Email of the administrator. | no | mattermost-mobile-e2e, mattermost-mobile-maestro | tests, prepares | detox/e2e/support/test_config.ts:30 | no | another administrator | detox/e2e/support/test_config.ts:30 | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:173", "how": "secret"}]` |
| ADMIN_TOKEN | Session of the administrator, written by the seed. | yes | mattermost-mobile-maestro | tests | detox/maestro/fixtures/poll_for_channel.ts:12 | yes |  |  |  |
| SMTP_URL | Mail server of the tests. | no | mattermost-mobile-e2e | tests | detox/e2e/support/test_config.ts:29 | no | tests of mails | detox/e2e/support/test_config.ts:29 |  |
| LDAP_SERVER | LDAP server of the tests. | no | mattermost-mobile-e2e | tests | detox/e2e/support/test_config.ts:33 | no | tests of LDAP | detox/e2e/support/test_config.ts:33 |  |
| LDAP_PORT | Port of the LDAP server. | no | mattermost-mobile-e2e | tests | detox/e2e/support/test_config.ts:34 | no | tests of LDAP | detox/e2e/support/test_config.ts:34 |  |
| WEBHOOK_BASE_URL | Address of the webhook server. | no | mattermost-mobile-e2e | tests, starts | detox/e2e/support/test_config.ts:42 | no | another webhook server than localhost | detox/e2e/support/test_config.ts:44 |  |
| WEBHOOK_PUBLIC_BASE_URL | Public address of the named tunnel. | no | mattermost-mobile-e2e | starts | detox/scripts/start_webhook_sidecar.sh:140 | no | named tunnel |  | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:528", "how": "secret"}, {"where": "ci", "at": ".github/workflows/e2e-ios-template.yml:689", "how": "secret"}]` |
| WEBHOOK_SIDECAR_READY | Says whether the webhook server is up; the sidecar script exports it. | no | mattermost-mobile-e2e | tests | detox/e2e/support/test_config.ts:38 | no | tests of integrations |  |  |
| WEBHOOK_CALLBACKS_REACHABLE | Says whether the server can call the webhook server. | no | mattermost-mobile-e2e | tests | detox/e2e/support/test_config.ts:62 | no | tests of callbacks |  |  |
| CLOUDFLARED_TUNNEL_TOKEN | Key of the named Cloudflare tunnel. | yes | mattermost-mobile-e2e | starts | detox/scripts/start_webhook_sidecar.sh:184 | no | named tunnel |  | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:529", "how": "secret"}, {"where": "ci", "at": ".github/workflows/e2e-ios-template.yml:690", "how": "secret"}]` |
| WEBHOOK_CURL_CONNECT_TIMEOUT | Timeout of the checks. | no | mattermost-mobile-e2e | starts | detox/scripts/start_webhook_sidecar.sh:30 | no | timeouts of the sidecar | detox/scripts/start_webhook_sidecar.sh:30 |  |
| WEBHOOK_CURL_MAX_TIME | Timeout of the checks. | no | mattermost-mobile-e2e | starts | detox/scripts/start_webhook_sidecar.sh:31 | no | timeouts of the sidecar | detox/scripts/start_webhook_sidecar.sh:31 |  |
| WEBHOOK_TUNNEL_ATTEMPTS | Attempts to open the tunnel. | no | mattermost-mobile-e2e | starts | detox/scripts/start_webhook_sidecar.sh:32 | no | attempts of the tunnel | detox/scripts/start_webhook_sidecar.sh:32 |  |
| WEBHOOK_TUNNEL_WAIT_SECS | Wait for the tunnel. | no | mattermost-mobile-e2e | starts | detox/scripts/start_webhook_sidecar.sh:33 | no | wait for the tunnel | detox/scripts/start_webhook_sidecar.sh:33 |  |
| WEBHOOK_TUNNEL_TOTAL_BUDGET_SECS | Total time for the tunnel. | no | mattermost-mobile-e2e | starts | detox/scripts/start_webhook_sidecar.sh:36 | no | wait for the tunnel | detox/scripts/start_webhook_sidecar.sh:36 |  |
| RUNNER_TEMP | Temporary folder, given by GitHub Actions. | no | mattermost-mobile-e2e | starts | detox/scripts/start_webhook_sidecar.sh:24 | no | folder of the runner | detox/scripts/start_webhook_sidecar.sh:24 |  |
| GITHUB_ENV | File of variables, given by GitHub Actions. | no | mattermost-mobile-e2e | tests | detox/scripts/preboot_ios_simulator.sh:248 | no | variables for the next steps |  |  |
| MM_FEATUREFLAGS_CUSTOMPROFILEATTRIBUTES | Says that the server has the attributes. | no | mattermost-mobile-e2e | tests | detox/e2e/support/test_config.ts:67 | no | tests of custom profile attributes |  |  |
| MM_FEATUREFLAGS_InteractiveDialogAppsForm | Given to the device by the Detox configuration. | no | mattermost-mobile-e2e | tests | detox/.detoxrc.json:36 | no | dialogs as apps forms | detox/.detoxrc.json:36 | `[{"where": "script", "at": "detox/.detoxrc.json:36", "how": "literal"}]` |
| MM_SERVER_HAS_CHANNEL_ATTRIBUTES | Written by the global setup. | no | mattermost-mobile-e2e | tests | detox/e2e/support/test_config.ts:73 | no | tests of channel attributes |  | `[{"where": "script", "at": "detox/e2e/global_setup.js:267", "how": "reference"}]` |
| MM_SERVER_HAS_SHARED_CHANNELS | Written by the global setup. | no | mattermost-mobile-e2e | tests | detox/e2e/support/test_config.ts:76 | no | tests of shared channels |  | `[{"where": "script", "at": "detox/e2e/global_setup.js:311", "how": "reference"}]` |
| MM_SERVER_MAX_FILE_SIZE_PINNED | Written by the global setup. | no | mattermost-mobile-e2e | tests | detox/e2e/support/test_config.ts:77 | no | tests of file size |  | `[{"where": "script", "at": "detox/e2e/global_setup.js:327", "how": "reference"}]` |
| MM_SERVER_POLICY_ACTIONS | Written by the global setup. | no | mattermost-mobile-e2e | tests | detox/e2e/support/test_config.ts:85 | no | tests of policies |  | `[{"where": "script", "at": "detox/e2e/global_setup.js:290", "how": "reference"}]` |
| MM_E2E_IOS_BUNDLE_ID | Identifier of the iOS app under test. | no | mattermost-mobile-e2e | tests | detox/e2e/support/utils/managed_config.ts:37 | no | another app identifier | detox/e2e/support/utils/managed_config.ts:37 |  |
| E2E_SERVER_ROLE | Says whether the tests may change the server. | no | mattermost-mobile-e2e | tests | detox/e2e/support/server_role.ts:5 | no | role of the server | detox/e2e/support/server_role.ts:5 |  |
| E2E_POOL_GUARD | Blocks changes of the shared servers. | no | mattermost-mobile-e2e | tests | detox/e2e/support/server_api/pool_guard.ts:15 | no | guard of the shared servers | detox/e2e/support/server_api/pool_guard.ts:15 |  |
| AGENTS_PLUGIN_DOWNLOAD_URL | Address of the Agents plugin to install. | no | mattermost-mobile-e2e | prepares | detox/provision/env.ts:11 | no | another Agents plugin |  |  |
| DEVICE_NAME | Name of the device. | no | mattermost-mobile-e2e, mattermost-mobile | tests | detox/utils/generate_detox_config_ci.js:7 | no | another simulator | detox/utils/generate_detox_config_ci.js:7 | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:178", "how": "variable"}]` |
| DEVICE_OS_VERSION | System version of the device. | no | mattermost-mobile-e2e, mattermost-mobile | tests | detox/utils/generate_detox_config_ci.js:8 | no | another system version | detox/utils/generate_detox_config_ci.js:8 | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:179", "how": "variable"}]` |
| AVD_NAME | Name of the Android emulator. | no | mattermost-mobile-e2e | tests | detox/utils/generate_detox_config_ci.js:9 | no | another emulator | detox/utils/generate_detox_config_ci.js:9 | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:198", "how": "variable"}]` |
| SDK_VERSION | Android version of the emulator. | no | mattermost-mobile-e2e | tests | .github/workflows/e2e-android-template.yml:555 | no | another Android version | detox/create_android_emulator.sh:10 | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:199", "how": "variable"}]` |
| SIMULATOR_ID | Id of the iOS simulator. | no | mattermost-mobile-e2e, mattermost-mobile-maestro | tests | detox/utils/generate_detox_config_ci.js:10 | no | a chosen simulator | detox/utils/generate_detox_config_ci.js:10 |  |
| IOS_SIMULATOR_DEVICE | Simulator whose autofill is turned off. | no | mattermost-mobile-e2e | prepares | detox/utils/disable_ios_autofill.js:304 | no | another simulator | detox/utils/disable_ios_autofill.js:304 |  |
| IOS_SIMULATOR_OS_PREFIX | iOS version of that simulator. | no | mattermost-mobile-e2e | prepares | detox/utils/disable_ios_autofill.js:305 | no | another iOS version | detox/utils/disable_ios_autofill.js:305 |  |
| PREBOOT_PREWARM_SECS | Warm-up of the simulator. | no | mattermost-mobile-e2e | prepares | detox/scripts/preboot_ios_simulator.sh:25 | no | warm-up time | detox/scripts/preboot_ios_simulator.sh:25 |  |
| PREBOOT_SKIP_PREWARM | Skips the warm-up. | no | mattermost-mobile-e2e, mattermost-mobile-maestro | prepares | detox/maestro/scripts/run_ci_batches.sh:201 | no | warm-up of the simulator |  | `[{"where": "ci", "at": ".github/workflows/e2e-maestro-template.yml:226", "how": "literal"}]` |
| ANDROID_AVD_HOME | Folder of the emulators. | no | mattermost-mobile-e2e | prepares | detox/create_android_emulator.sh:20 | no | folder of the emulators |  | `[{"where": "script", "at": "detox/create_android_emulator.sh:19", "how": "literal"}]` |
| MM_ANDROID_EMULATOR_RAM_MB | Memory of the emulator. | no | mattermost-mobile-e2e | prepares | detox/create_android_emulator.sh:14 | no | memory of the emulator | detox/create_android_emulator.sh:14 |  |
| BOOTSTRAP_ONLY | Boots the emulator without running tests. | no | mattermost-mobile-e2e | prepares | detox/create_android_emulator.sh:236 | no | boot without tests |  | `[{"where": "ci", "at": ".github/workflows/e2e-maestro-template.yml:994", "how": "literal"}]` |
| MAESTRO_ANDROID | Prepares the emulator for Maestro. | no | mattermost-mobile-e2e | prepares | detox/create_android_emulator.sh:218 | no | setup for Maestro |  | `[{"where": "ci", "at": ".github/workflows/e2e-maestro-template.yml:995", "how": "literal"}]` |
| TESTS_ONLY | Runs the tests on an emulator already up. | no | mattermost-mobile-e2e | tests | detox/create_android_emulator.sh:481 | no | tests on a booted emulator |  |  |
| MAX_ATTEMPTS | Attempts of a shard. | no | mattermost-mobile-e2e | tests | detox/scripts/run_android_ci_shard.sh:20 | no | retries of a shard | detox/scripts/run_android_ci_shard.sh:20 | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:538", "how": "variable"}]` |
| ATTEMPT_TIMEOUT_MIN | Timeout of an attempt. | no | mattermost-mobile-e2e | tests | detox/scripts/run_android_ci_shard.sh:21 | no | timeout of an attempt | detox/scripts/run_android_ci_shard.sh:21 | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:539", "how": "literal"}]` |
| MM_E2E_NODE_MAX_OLD_SPACE_SIZE | Memory of Node for Detox. | no | mattermost-mobile-e2e | tests | detox/scripts/run_detox.sh:13 | no | memory of Node | detox/scripts/run_detox.sh:13 |  |
| MM_GRADLE_WORKERS_MAX | Workers of the Gradle build. | no | mattermost-mobile-e2e | builds | detox/scripts/run_android_gradle_build.sh:27 | no | more workers of Gradle | detox/scripts/run_android_gradle_build.sh:27 |  |
| MM_GRADLE_XMX_MB | Memory of the Gradle build. | no | mattermost-mobile-e2e | builds | detox/scripts/run_android_gradle_build.sh:28 | no | memory of Gradle | detox/scripts/run_android_gradle_build.sh:28 |  |
| TEST_USER_EMAIL | User of the flows, written by the seed. | no | mattermost-mobile-maestro | tests | detox/maestro/subflows/auth/login.yml:241 | yes |  |  | `[{"where": "script", "at": "detox/maestro/scripts/run_channel_sync_two_device.sh:58", "how": "reference"}]` |
| TEST_USER_PASSWORD | Opens the account of the flows. | yes | mattermost-mobile-maestro | tests, prepares | detox/maestro/lib/env.ts:60 | no | a chosen password for the seeded user | detox/maestro/lib/env.ts:60 | `[{"where": "script", "at": "detox/maestro/scripts/run_channel_sync_two_device.sh:59", "how": "reference"}]` |
| TEST_CHANNEL_NAME | Channel of the flows, written by the seed. | no | mattermost-mobile-maestro | tests | detox/maestro/scripts/run_calls_two_device.sh:53 | yes |  |  |  |
| TEST_CHANNEL_ID | Id of the channel of the flows. | no | mattermost-mobile-maestro | tests | detox/maestro/fixtures/poll_for_message.ts:11 | yes |  |  |  |
| TEST_TEAM_ID | Id of the team of the flows. | no | mattermost-mobile-maestro | tests | detox/maestro/fixtures/poll_for_channel.ts:11 | yes |  |  |  |
| TEST_TEAM_NAME | Name of the team of the flows. | no | mattermost-mobile-maestro | tests | detox/maestro/scripts/run_ci_batches.sh:93 | no | team of the flows |  |  |
| SYNC_TOKEN | Word that ties the two devices of a run; not a credential. | no | mattermost-mobile-maestro | tests | detox/maestro/fixtures/poll_for_message.ts:10 | yes |  |  |  |
| USER_A_EMAIL | First user of the two-device flows. | no | mattermost-mobile-maestro | tests | detox/maestro/scripts/run_calls_two_device.sh:49 | yes |  |  |  |
| USER_A_PASSWORD | Opens the account of the first user. | yes | mattermost-mobile-maestro | tests | detox/maestro/scripts/run_calls_two_device.sh:50 | yes |  |  |  |
| USER_B_EMAIL | Second user of the two-device flows. | no | mattermost-mobile-maestro | tests | detox/maestro/scripts/run_calls_two_device.sh:92 | yes |  |  |  |
| USER_B_PASSWORD | Opens the account of the second user. | yes | mattermost-mobile-maestro | tests | detox/maestro/scripts/run_calls_two_device.sh:93 | yes |  |  |  |
| DEVICE_A_UDID | First device. | no | mattermost-mobile-maestro | tests | detox/maestro/scripts/run_calls_two_device.sh:17 | yes |  |  |  |
| DEVICE_B_UDID | Second device. | no | mattermost-mobile-maestro | tests | detox/maestro/scripts/run_calls_two_device.sh:18 | yes |  |  |  |
| MAESTRO_APP_ID | Identifier of the app under test. | no | mattermost-mobile-maestro | tests | detox/maestro/scripts/run_calls_two_device.sh:22 | no | another app identifier | detox/maestro/scripts/run_calls_two_device.sh:22 |  |
| MAESTRO_BIN | Path of the Maestro CLI. | no | mattermost-mobile-maestro | tests | detox/maestro/scripts/run_ci_batches.sh:43 | no | another Maestro | detox/maestro/scripts/run_ci_batches.sh:43 |  |
| MAESTRO_DRIVER_STARTUP_TIMEOUT | Timeout of the Maestro driver. | no | mattermost-mobile-maestro | tests | detox/maestro/scripts/run_ci_batches.sh:45 | no | timeout of Maestro | detox/maestro/scripts/run_ci_batches.sh:45 | `[{"where": "ci", "at": ".github/workflows/e2e-maestro-template.yml:312", "how": "literal"}]` |
| MAESTRO_APP_RESET_BY_RUNNER | Tells a flow that the app was already reset. | no | mattermost-mobile-maestro | tests | .github/workflows/e2e-maestro-template.yml:441 | no | reset of the app by the runner |  | `[{"where": "ci", "at": ".github/workflows/e2e-maestro-template.yml:441", "how": "literal"}]` |
| OUTPUT_DIR | Folder of the reports. | no | mattermost-mobile-e2e | release | detox/generate_unified_report.js:120 | no | folder of the reports | detox/generate_unified_report.js:120 |  |
| PLATFORM | ios or android. | no | mattermost-mobile-maestro, mattermost-mobile | tests | .github/actions/generate-specs/split-tests.js:382 | no | platform of the run |  | `[{"where": "ci", "at": ".github/actions/generate-specs/action.yml:63", "how": "variable"}, {"where": "script", "at": "detox/maestro/scripts/run_ci_batches.sh:78", "how": "reference"}]` |
| FLOW_PATH | Flows to run. | no | mattermost-mobile-maestro | tests | detox/maestro/scripts/run_ci_batches.sh:155 | no | some flows only |  | `[{"where": "ci", "at": ".github/workflows/e2e-maestro-template.yml:337", "how": "variable"}]` |
| SIMULATOR_TIMEZONE | Timezone to set on the simulator. | no | mattermost-mobile-maestro | tests | detox/maestro/scripts/set_timezone.js:8 | no | timezone flow | detox/maestro/scripts/run_ci_batches.sh:71 |  |
| EXPECTED_TIMEZONE_REGION | Region that the app must show. | no | mattermost-mobile-maestro | tests | detox/maestro/scripts/run_ci_batches.sh:72 | no | timezone flow | detox/maestro/scripts/run_ci_batches.sh:72 |  |
| E2E_IOS_DEVICE_NAME | Simulator of the run. | no | mattermost-mobile-maestro | tests | detox/maestro/scripts/run_ci_batches.sh:202 | no | simulator of the run |  | `[{"where": "ci", "at": ".github/workflows/e2e-maestro-template.yml:126", "how": "literal"}]` |
| E2E_IOS_DEVICE_OS_VERSION | iOS version of the run. | no | mattermost-mobile-maestro | tests | detox/maestro/scripts/run_ci_batches.sh:203 | no | iOS version of the run |  | `[{"where": "ci", "at": ".github/workflows/e2e-maestro-template.yml:127", "how": "literal"}]` |
| LAUNCH_READY_TIMEOUT_SECS | Wait for the app after its reset. | no | mattermost-mobile-maestro | tests | detox/maestro/scripts/reset_ios_app.sh:21 | no | wait for the app | detox/maestro/scripts/reset_ios_app.sh:21 |  |
| CONFIG_CONNECT_TIMEOUT_SECS | Timeout of the configuration calls. | no | mattermost-mobile-maestro | tests | detox/maestro/scripts/apply_client_config_value.sh:49 | no | timeouts of the configuration calls | detox/maestro/scripts/apply_client_config_value.sh:49 |  |
| CONFIG_MAX_TIME_SECS | Timeout of the configuration calls. | no | mattermost-mobile-maestro | tests | detox/maestro/scripts/apply_client_config_value.sh:50 | no | timeouts of the configuration calls | detox/maestro/scripts/apply_client_config_value.sh:50 |  |
| CONFIG_DIAGNOSIS_FILE | File of the diagnosis. | no | mattermost-mobile-maestro | tests | detox/maestro/scripts/apply_client_config_value.sh:51 | no | diagnosis of a failure | detox/maestro/scripts/apply_client_config_value.sh:51 | `[{"where": "ci", "at": ".github/workflows/e2e-maestro-template.yml:412", "how": "reference"}]` |
| CONFIG_TIMED_OUT_WRITE_SETTLE_SECS | Wait after a timed-out write. | no | mattermost-mobile-maestro | tests | detox/maestro/scripts/apply_client_config_value.sh:57 | no | wait after a timed-out write | detox/maestro/scripts/apply_client_config_value.sh:57 |  |
| PARALLELISM | Number of shards. | no | mattermost-mobile | tests | .github/actions/generate-specs/split-tests.js:374 | yes |  |  | `[{"where": "ci", "at": ".github/actions/generate-specs/action.yml:57", "how": "variable"}]` |
| SEARCH_PATH | Folder of the specs. | no | mattermost-mobile | tests | .github/actions/generate-specs/split-tests.js:373 | yes |  |  | `[{"where": "ci", "at": ".github/actions/generate-specs/action.yml:58", "how": "variable"}]` |
| SPEC_FILES | Specs to run again. | no | mattermost-mobile | tests | .github/actions/generate-specs/split-tests.js:386 | no | some specs only |  | `[{"where": "ci", "at": ".github/actions/generate-specs/action.yml:59", "how": "variable"}]` |
| DURATIONS_FILE | Recorded durations of the specs. | no | mattermost-mobile | tests | .github/actions/generate-specs/split-tests.js:378 | no | shards by duration |  | `[{"where": "ci", "at": ".github/actions/generate-specs/action.yml:62", "how": "variable"}]` |
| MUTATION_TARGETS | Servers on which the changing specs run. | no | mattermost-mobile | tests | .github/actions/generate-specs/split-tests.js:381 | no | specs that change the server |  | `[{"where": "ci", "at": ".github/actions/generate-specs/action.yml:64", "how": "variable"}]` |
| MUTATION_MANIFEST | Manifest of the changing specs. | no | mattermost-mobile | tests | .github/actions/generate-specs/split-tests.js:380 | no | another manifest | .github/actions/generate-specs/split-tests.js:380 |  |
| PLATFORM_DATA | Results to merge in a report. | no | mattermost-mobile-e2e | release | detox/generate_unified_report.js:119 | yes |  |  |  |
| HEADLESS | Written in the report. | no | mattermost-mobile-e2e | release | detox/save_report.js:86 | no | text of the report |  | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:181", "how": "literal"}]` |
| TYPE | Kind of run. | no | mattermost-mobile-e2e | release | detox/save_report.js:88 | no | kind of run in the report |  | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:182", "how": "variable"}]` |
| WEBHOOK_URL | Incoming webhook of the results. | yes | mattermost-mobile-e2e | release | detox/save_report.js:89 | no | announcement of the results |  | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:194", "how": "secret"}]` |
| ZEPHYR_ENABLE | Sends the results to Zephyr. | no | mattermost-mobile-e2e | release | detox/save_report.js:90 | no | register of the test executions |  | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:187", "how": "variable"}]` |
| ZEPHYR_CYCLE_KEY | Test cycle of Zephyr. | no | mattermost-mobile-e2e | release | detox/save_report.js:91 | no | an existing test cycle |  |  |
| ZEPHYR_API_KEY | Key of Zephyr. | yes | mattermost-mobile-e2e | release | detox/utils/test_cases.js:74 | no | register of the test executions |  | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:189", "how": "secret"}, {"where": "ci", "at": ".github/workflows/e2e-ios-template.yml:176", "how": "secret"}, {"where": "ci", "at": ".github/workflows/e2e-maestro-template.yml:133", "how": "secret"}]` |
| ZEPHYR_CYCLE_NAME | Name of the test cycle. | no | mattermost-mobile-e2e | release | detox/utils/test_cases.js:89 | no | name of the test cycle |  |  |
| ZEPHYR_FOLDER_ID | Folder of the test cycle. | no | mattermost-mobile-e2e | release | detox/utils/test_cases.js:90 | no | folder of the test cycle |  | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:190", "how": "literal"}]` |
| ZEPHYR_ENVIRONMENT_NAME | Environment of the test cycle. | no | mattermost-mobile-e2e | release | detox/utils/test_cases.js:112 | no | environment of the test cycle |  |  |
| JIRA_PROJECT_KEY | Project of the test cycle; not a credential. | no | mattermost-mobile-e2e | release | detox/utils/test_cases.js:88 | no | project of the test cycle |  | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:188", "how": "literal"}]` |
| BRANCH | Branch under test. | no | mattermost-mobile-e2e | release | detox/utils/test_cases.js:85 | no | branch in the reports |  | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:176", "how": "reference"}]` |
| BUILD_ID | Id of the run. | no | mattermost-mobile-e2e | release | detox/utils/test_cases.js:86 | no | id of the run in the reports |  | `[{"where": "ci", "at": ".github/workflows/e2e-maestro-template.yml:738", "how": "reference"}]` |
| COMMIT_HASH | Commit under test. | no | mattermost-mobile-e2e | release | detox/utils/test_cases.js:87 | no | commit in the reports |  | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:177", "how": "reference"}]` |
| DETOX_AWS_S3_BUCKET | Bucket of the reports. | no | mattermost-mobile-e2e | release | detox/utils/artifacts.js:20 | no | upload of the reports |  | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:180", "how": "literal"}]` |
| DETOX_AWS_ACCESS_KEY_ID | Key of AWS for the reports. | yes | mattermost-mobile-e2e | release | detox/utils/artifacts.js:21 | no | upload of the reports |  | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:240", "how": "secret"}]` |
| DETOX_AWS_SECRET_ACCESS_KEY | Secret key of AWS for the reports. | yes | mattermost-mobile-e2e | release | detox/utils/artifacts.js:22 | no | upload of the reports |  | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:241", "how": "secret"}]` |
| REPORT_PATH | Folder in the bucket. | no | mattermost-mobile-e2e | release | detox/utils/artifacts.js:23 | no | folder of the reports |  | `[{"where": "ci", "at": ".github/workflows/e2e-maestro-template.yml:757", "how": "reference"}]` |
| FULL_REPORT | Sends the full report. | no | mattermost-mobile-e2e | release | detox/utils/report.js:272 | no | full text of the report |  |  |
| TEST_CYCLE_LINK_PREFIX | Start of the link to the test cycle. | no | mattermost-mobile-e2e | release | detox/utils/report.js:274 | no | link of the test cycle |  | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:191", "how": "secret"}]` |
| PULL_REQUEST | Pull request under test. | no | mattermost-mobile-e2e | release | detox/utils/report.js:376 | no | pull request in the report |  | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:183", "how": "reference"}]` |
| RELEASE_BUILD_NUMBER | Build under test. | no | mattermost-mobile-e2e | release | detox/utils/report.js:377 | no | release in the report |  |  |
| RELEASE_DATE | Date of the release. | no | mattermost-mobile-e2e | release | detox/utils/report.js:378 | no | release in the report |  |  |
| RELEASE_VERSION | Version of the release. | no | mattermost-mobile-e2e | release | detox/utils/report.js:379 | no | release in the report |  |  |
| MATTERMOST_CMT_WEBHOOK_URL | Incoming webhook of the compatibility matrix. | yes | mattermost-mobile-e2e | release | detox/utils/cmt-channel-notify.js:96 | no | announcement of the compatibility matrix |  | `[{"where": "ci", "at": ".github/workflows/compatibility-matrix-testing.yml:1023", "how": "secret"}]` |
| MATTERMOST_MASTER_HEALTH_WEBHOOK_URL | Incoming webhook of the state of main. | yes | mattermost-mobile-e2e | release | detox/utils/cmt-channel-notify.js:99 | no | announcement of the state of main |  | `[{"where": "ci", "at": ".github/workflows/e2e-android-template.yml:819", "how": "secret"}]` |
| TSIO_CONFIG | Configuration of the results service. | no | mattermost-mobile-e2e | release | detox/utils/resolve-tsio-job-config.sh:19 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/e2e-maestro-template.yml:659", "how": "variable"}]` |
| TSIO_SHARD_NAME | Name of the shard. | no | mattermost-mobile-e2e | release | detox/utils/resolve-tsio-job-config.sh:20 | no | name of the shard | detox/utils/resolve-tsio-job-config.sh:20 | `[{"where": "ci", "at": ".github/workflows/e2e-maestro-template.yml:660", "how": "variable"}]` |
| ACTIONS_ID_TOKEN_REQUEST_URL | Identity of the workflow, given by GitHub Actions. | no | mattermost-mobile-e2e | release | detox/utils/tsio-report-status.js:137 | yes |  |  |  |
| ACTIONS_ID_TOKEN_REQUEST_TOKEN | Identity of the workflow, given by GitHub Actions. | yes | mattermost-mobile-e2e | release | detox/utils/tsio-report-status.js:138 | yes |  |  |  |
| GITHUB_SERVER_URL | Given by GitHub Actions. | no | mattermost-mobile-e2e | release | detox/utils/tsio-report-status.js:53 | no | links | detox/utils/tsio-report-status.js:53 |  |
| GITHUB_REPOSITORY | Given by GitHub Actions. | no | mattermost-mobile-e2e | release | detox/utils/tsio-report-status.js:54 | no | links |  |  |
| GITHUB_RUN_ID | Given by GitHub Actions. | no | mattermost-mobile-e2e | release | detox/utils/tsio-report-status.js:47 | no | links |  |  |
| GITHUB_RUN_ATTEMPT | Given by GitHub Actions. | no | mattermost-mobile-e2e | release | detox/utils/tsio-report-status.js:48 | no | links |  |  |
| GITHUB_OUTPUT | Given by GitHub Actions. | no | mattermost-mobile-e2e, mattermost-mobile | tests | detox/utils/flake-verify.js:342 | no | outputs of a step |  |  |
| GITHUB_STEP_SUMMARY | Given by GitHub Actions. | no | mattermost-mobile-e2e | release | detox/utils/tsio-report-status.js:489 | no | summary of a step |  |  |
| GITHUB_WORKSPACE | Given by GitHub Actions. | no | mattermost-mobile-e2e | release | detox/utils/merge-jest-results-for-tsio.js:30 | no | paths of the results |  |  |
| CHANNEL_NOTIFY | Announces the verdict. | no | mattermost-mobile-e2e | release | detox/utils/tsio-report-status.js:514 | no | announcement of the verdict |  |  |
| JOB_CONFIGS | Jobs whose verdicts are summed. | no | mattermost-mobile-e2e | release | detox/utils/tsio-channel-notify-rollup.js:265 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/compatibility-matrix-testing.yml:1019", "how": "reference"}]` |
| USE_STAGING | Uses the staging results service. | no | mattermost-mobile-e2e | release | detox/utils/tsio-channel-notify-rollup.js:280 | no | staging results service |  |  |
| UPSTREAM_SUCCEEDED | Says whether the earlier jobs passed. | no | mattermost-mobile-e2e | release | detox/utils/tsio-channel-notify-rollup.js:283 | no | state of the earlier jobs |  | `[{"where": "ci", "at": ".github/workflows/compatibility-matrix-testing.yml:1024", "how": "reference"}]` |
| TRIAGE_FINDINGS_DIR | Folder of the findings. | no | mattermost-mobile-e2e | release | detox/utils/tsio-channel-notify-rollup.js:321 | no | findings of the triage |  | `[{"where": "ci", "at": ".github/workflows/compatibility-matrix-testing.yml:1020", "how": "literal"}]` |
| RERUN_STALE | Says that a re-run is out of date. | no | mattermost-mobile-e2e | release | detox/utils/tsio-channel-notify-rollup.js:330 | no | results of a re-run |  |  |
| RERUN_RESULTS_DIR | Folder of the re-run. | no | mattermost-mobile-e2e | release | detox/utils/tsio-channel-notify-rollup.js:331 | no | results of a re-run |  | `[{"where": "ci", "at": ".github/workflows/compatibility-matrix-testing.yml:1021", "how": "literal"}]` |
| COMPASS_ICONS | Path of the icon font. | no | mattermost-mobile | prepares | .github/actions/prepare-node-deps/action.yaml:44 | yes |  | .github/actions/prepare-node-deps/action.yaml:41 | `[{"where": "ci", "at": ".github/actions/prepare-node-deps/action.yaml:41", "how": "literal"}, {"where": "script", "at": "scripts/postinstall.sh:14", "how": "literal"}]` |
| CLOUD_AGENT_SKIP_NPM_DEPS | Skips the dependencies. | no | mattermost-mobile | prepares | .cursor/scripts/cloud-agent-install.sh:39 | no | installation in the cloud agent |  |  |
| CLOUD_AGENT_SKIP_HUSKY | Skips the git hooks. | no | mattermost-mobile | prepares | .cursor/scripts/cloud-agent-install.sh:62 | no | git hooks in the cloud agent |  |  |
| CLOUD_AGENT_SKIP_DETOX_DEPS | Skips the dependencies of the suite. | no | mattermost-mobile | prepares | .cursor/scripts/cloud-agent-install.sh:70 | no | dependencies of the suite in the cloud agent |  |  |
| NVM_DIR | Folder of nvm. | no | mattermost-mobile | prepares | .cursor/scripts/cloud-agent-install.sh:19 | no | Node of the cloud agent | .cursor/scripts/cloud-agent-install.sh:19 | `[{"where": "dockerfile", "at": ".cursor/Dockerfile:12", "how": "literal"}]` |
| LC_ALL | Language of the tools, read by fastlane itself. | no | fastlane | release | fastlane/env_vars_example:21 | no | language of the tools |  | `[{"where": "template", "at": "fastlane/env_vars_example:21", "how": "literal"}, {"where": "dockerfile", "at": ".cursor/Dockerfile:23", "how": "literal"}]` |
| SUBMIT_IOS_TO_TESTFLIGHT | Named by the template and read by no file. | no |  | release | fastlane/env_vars_example:61 | no | none: no code reads it |  | `[{"where": "template", "at": "fastlane/env_vars_example:61", "how": "literal"}]` |
| SUBMIT_ANDROID_TO_GOOGLE_PLAY | Named by the template and read by no file. | no |  | release | fastlane/env_vars_example:62 | no | none: no code reads it |  | `[{"where": "template", "at": "fastlane/env_vars_example:62", "how": "literal"}]` |

## 17. Logins

| unit | interface | method | has | what | external | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Log In to Your Account | form | onPress={onLogin} | User and password, with a user that the Detox tests create through the administrator. | Mattermost Server | app/screens/login/form.tsx:332 | app/client/rest/users.ts:137 | `{"from": "fixture", "env": ["ADMIN_USERNAME", "ADMIN_PASSWORD"], "at": "detox/e2e/support/server_api/user.ts:33"}` | tests of mattermost-mobile-e2e, Sign-in with user and password |
|  | Log In to Your Account | form | onPress={onLogin} | User and password, with the user that the Maestro seed creates. | Mattermost Server | app/screens/login/form.tsx:332 | app/client/rest/users.ts:137 | `{"from": "seed", "env": ["TEST_USER_EMAIL", "TEST_USER_PASSWORD"], "at": "detox/maestro/fixtures/seed.ts:176", "documented_in": "detox/maestro/README.md:160"}` | tests of mattermost-mobile-maestro, Sign-in with user and password |
|  | Log In to Your Account | form | onPress={onLogin} | The administrator of the Mattermost Server, which the suites use to create the rest. | Mattermost Server | app/screens/login/form.tsx:332 | app/client/rest/users.ts:137 | `{"from": "external", "env": ["ADMIN_USERNAME", "ADMIN_PASSWORD"], "at": "detox/e2e/support/test_config.ts:31", "user": "sysadmin"}` | tests of mattermost-mobile-e2e, prepares of mattermost-mobile-e2e |
|  | Multi-factor authentication | form | onPress={submit} | The code of the second factor, for an account of the server that has one. | Mattermost Server | app/screens/mfa/index.tsx:184 | app/client/rest/users.ts:137 | `{"from": "external", "env": [], "at": "app/screens/mfa/index.tsx:118"}` | Sign-in with user and password |
|  | Single sign-on | external provider | onPress={handlePress} | SAML, GitLab, Google, Entra ID or OpenID, as the server is configured. | Identity provider | app/screens/login/sso_options.tsx:84 | app/client/rest/users.ts:473 | `{"from": "external", "env": [], "at": "app/screens/sso/sso_authentication.tsx:75"}` | Single sign-on |
|  | Single sign-on | external provider | nativeEntraLogin( | Native Entra sign-in of an internal build with Intune. | Microsoft Intune | app/screens/sso/index.tsx:122 | app/client/rest/users.ts:179 | `{"from": "external", "env": [], "at": "app/managers/intune_manager/index.ts:81"}` | Sign-in with Intune |
|  | Log In to Your Account | token | login/one_time_link | The one-time link that the server mails to a guest. | Mattermost Server | app/utils/deep_link/index.ts:236 | app/client/rest/users.ts:199 | `{"from": "external", "env": [], "at": "app/utils/deep_link/index.ts:60"}` | Sign-in with a magic link |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| the Mattermost Server and its plugins (Calls, Playbooks, Agents, Apps, NPS) | they are the user's own server, reached by an address typed in the app; their code is in other repositories, so the server side of every call is not seen |
| the push proxy between the Mattermost Server and Firebase or Apple | the app only reads the verification status that the server's ping returns; nothing in the repository calls the proxy |
| the Microsoft Intune native module | libraries/@mattermost/intune is a submodule of a private repository and is empty in the checkout |
| the order in which a Maestro flow meets the interface of the app | the flows name testID and texts on the screen; no arrow from a flow to a screen is drawn |
| top-level folder assets (173 files of texts, images and icons, with 15 fonts and 5 sounds) | data compiled into dist/assets by scripts/generate-assets.js; the translations are not enumerated |
| top-level folders docs, eslint, build, patches, .cursor, .husky | documentation, lint rules, notice configuration, dependency patches and developer tooling; no part of the running system |
| unit tests: files *.test.ts and *.test.tsx beside the sources in app, share_extension and libraries | tests, owned by the node whose folder holds them and not enumerated |
| android/app/debug.keystore, android/app/google-services.json and the fastlane .env files | files of keys or of values, never opened |
| iOS extension preferences (shared UserDefaults ApplicationIsRunning and ApplicationIsForeground) | flags between the app and its extension, left out as a store of their own |

### Of the graph

| what | class |
| --- | --- |
| the 126 Expo Router files define their addresses by their place: no line writes the path, so they are under page (with their route) and not under route; the route list comes from Expo Router's own require.context of app/routes | file_based_routing |
| the 145 joined navigations name a screen constant (Screens.X) and getExpoRouterPath chooses the group by four sets of constants; the path written here is the one those sets give, and a sign-in screen goes to (modals)/(add-server) when its props say isModal | indirect_call |
| method NAVIGATE (an in-app navigation) and method DEEPLINK (a pattern of path-to-regexp) are words of this reference: a screen is not an HTTP route | words |
| the navigations that go back are not joined: about 20 other calls of navigateToRoot and dismissAllRoutesAndPopToScreen, and the router.replace of a route computed at run time (session manager, server restore) | indirect_call |
| the base address of every REST call is the server the user typed: the calls join no route of the repository | address_from_user |
| the native network module sends every request: doFetch calls apiClient.get, put, post, patch or delete of @mattermost/react-native-network-client, so the HTTP call is in a dependency | indirect_call |
| the plugin prefixes /plugins/playbooks/api/v0 and /plugins/mattermost-ai are composed from constants | composed_path |
| actions: 81 controls that call the server or open a main screen are listed; the app has several hundred onPress handlers more, not enumerated | not_enumerated |
| tests: 746 unit test files under app (157 products, 136 components, 120 screens, 82 utils, 80 actions, 45 hooks, 27 database, 24 client and others), 165 Detox files and 24 Maestro flows are given by folder; only the small groups are listed file by file | not_enumerated |
| translations (64 files of assets/base/i18n) and images are data and are not enumerated | not_enumerated |
| readers of a table are given as the query module that reads it; the hundreds of screens that observe those queries are not enumerated | not_enumerated |
| the calls of the end-to-end helpers to the test server (27 files of detox/e2e/support/server_api) are not enumerated | not_enumerated |
| libraries/@mattermost/intune is a submodule of a private repository: its module, its Pod and its calls to Microsoft are not seen | outside_repository |
| the Gradle projects of the libraries and their names come from autolinking, which runs node at configuration time; only :mattermost_rnshare and :mattermost_rnutils are named in the repository (the CI) | name_from_tool |
| each library is one npm module with its Gradle and CocoaPods manifests in native_manifests; a tool that makes one unit per manifest gives three | modelling |
| registration for push: the same call of react-native-notifications registers with Firebase or with Apple, as the platform | platform |
| detox/webhook_server.js: the dialog and mm_blocks routes are called by the test Mattermost Server at addresses the suite gives it; mm_blocks callers pass the path to MmBlocksTestHelper.integrationUrl and are not joined one by one (20 places in two specs) | indirect_call |
| Boards has tables, models and handlers and no screen | unused_store |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| :app | the port of the app on the device | a native app listens on no port; a debug app takes its bundle from Metro on 8081 | port_not_declared |
| Mattermost | the port of the app on the simulator | a native app listens on no port; a debug app takes its bundle from Metro on 8081 | port_not_declared |
| mattermost-mobile-maestro | only interface tests | the package holds YAML flows and helpers without tests | no_unit_tests |
| :app | only the Detox instrumentation | the one test of the project is android/app/src/androidTest, started by Detox; the Kotlin test of its code is in test-runner | no_unit_tests |
| @mattermost/calls-native | no test file | the library has none | no_tests |
| mattermost-hardware-keyboard | no test file | the library has none | no_tests |
| @mattermost/secure-pdf-viewer | no test file | the library has none | no_tests |
| android | no test file | the Gradle root has no sources | no_tests |
| Mattermost | no test target | the Xcode project has three targets and none of tests; ios/MattermostTests holds only an Info.plist | no_tests |
| NotificationService | no test target | the Xcode project has none | no_tests |
| MattermostShare | no test target | the Xcode project has none | no_tests |
| fastlane | no test file | the lanes have none | no_tests |
| Gekidou | how the two XCTest files of ios/Gekidou/Tests run | there is no Package.swift and the podspec has no test_spec, so no command reaches them | not_established |
| mattermost-mobile | the Android share extension | no Detox or Maestro file opens it | no_ui_tests |
| MattermostShare | the iOS share extension | no Detox or Maestro file opens it | no_ui_tests |
| mattermost-mobile | the screens inside the app and the two share extensions have no start of their own | they open with the app or from the share sheet of the system; the starts of the interface Mobile app are theirs | not_established |
| @mattermost/calls-native | library | linked into the app | not_started |
| mattermost-hardware-keyboard | library | linked into the app | not_started |
| @mattermost/rnshare | library | linked into the app | not_started |
| @mattermost/rnutils | library | linked into the app | not_started |
| @mattermost/secure-pdf-viewer | library | linked into the app | not_started |
| Gekidou | library | a Pod of the iOS targets | not_started |
| android | virtual root | the Gradle root of :app | not_started |
| mattermost-mobile-test-runner | test runner | it only holds a test | not_started |
| mattermost-mobile-maestro | test suite | it only holds flows | not_started |
| NotificationService | extension | the system starts it at a push | not_started |
| MattermostShare | extension | the system starts it from the share sheet | not_started |
| fastlane | release lanes | they are run, not started | not_started |
| mattermost-mobile | no debug configuration | nothing declares one, and the debugger of React Native opens from the running app | no_debug |
| :app | no debug configuration | nothing declares one; Android Studio attaches from its own window | no_debug |
| Mattermost | no debug configuration | nothing declares one besides the Xcode schemes, which have no command words | no_debug |
| mattermost-mobile | lint, check, tsc, fix, clean, mmjstool, i18n-extract, i18n-clean-empty, intune:disable, intune:status; the CI's npm run check and scripts/precommit/i18n.sh | lint, type check, texts and cleaning | other_kind |
| mattermost-mobile-e2e | check, lint, tsc, validate:flow-headers, clean-detox, e2e:save-report, e2e:save-maestro-zephyr; the CI's check-server-mutation-manifest.js | lint, type check, cleaning and reports | other_kind |
| mattermost-mobile-maestro | check, validate-headers | type check and header check | other_kind |
| fastlane | deploy, upload_artifacts_to_s3, github, certs, set_app_version, set_app_build_number | release lanes | other_kind |
| fastlane | fastlane/.env.default, .env.android.beta, .env.android.pr, .env.android.release, .env.ios.beta, .env.ios.pr, .env.ios.release, .env.ios.simulator | tracked files of values: their names were read, their values were not | environment_file |
| mattermost-mobile | sentry.options.json:2 and android/app/src/main/assets/sentry.options.json hold the address of a Sentry project | written in the files instead of coming from a variable; the value is not copied | secret_in_source |
| :app | android/app/build.gradle:141 and 143 (signing of the debug build) | the lines of the debug keystore; the values are not copied | secret_in_source |
| mattermost-mobile-e2e | detox/e2e/support/test_config.ts:32 and detox/e2e/global_setup.js:95 (default of the administrator), detox/e2e/support/fixtures/ldap_users.json (test users), detox/e2e/test/products/channels/channel_settings/share_with_connected_workspaces.e2e.ts:284 and 329 | test credentials written in the sources; the values are not copied | secret_in_source |
| mattermost-mobile-e2e | a Mattermost Server with an administrator | the suites, the seed and any use of the app past its first screen need one, and the repository does not start it | external_account_required |
| mattermost-mobile | Single sign-on, Intune, magic link and second factor | they need an account of a third party or of a configured server | no_test_account |
| fastlane | Apple, Google Play, AWS, Sentry and Snyk accounts | signing and publishing need them | external_account_required |
| mattermost-mobile | mattermost/mattermost-test-automation-toolkit (reusable workflow and actions), mattermost/mattermost-mobile-private (keystore), mattermost/mattermost-mobile-intune (submodule) | other repositories, the last two private | outside_repository |
| mattermost-mobile-e2e | Matterwick, which creates the test servers and dispatches e2e-detox-pr.yml | its code is elsewhere; locally the suites use the server of SITE_1_URL | outside_repository |
| mattermost-mobile-e2e | which CI steps set the variables without a set_in | the end-to-end workflows are long (up to 1560 lines) and were read by their command lines, with the secret lines masked | not_established |
| mattermost-mobile-e2e | the variables that a script only gives to itself (loop counters, paths, results of other commands) are not listed | nobody sets them from outside | not_established |
