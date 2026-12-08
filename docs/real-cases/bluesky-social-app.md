# Bluesky Social (`bluesky-social-app`)

Written by `python tests/references/case_pages.py` from the references in `examples/bluesky-social-app/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/bluesky-social/social-app |
| commit | b742690c4f83873a75f46b8f44c007ffae50ae61 |
| licence | MIT |
| why | The Bluesky client: one Expo/React Native app for iOS, Android and the web, with its Go web and embed servers, a Node link-shortener with Postgres, a Node social-card renderer and an end-to-end mock server, so the case proves a large multi-ecosystem repository with independent pnpm projects, a Go module, generated code and many external services. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 80 |
| flows | 25 |
| flow steps | 77 |
| modules | 14 |
| entry points | 209 |
| routes joined to callers | 11 |
| external calls | 46 |
| stores | 8 |
| declared commands | 73 |
| proposed commands | 4 |
| environment variables | 109 |
| of which secret | 25 |
| logins | 4 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Bluesky Social | altro |  |  |  | The Bluesky client: one Expo app for iOS, Android and the web, the Go servers that serve the web app and post embeds, a link shortener with safety checks, a social-card renderer and the end-to-end test bench. | . | `[{"at": "package.json:2", "has": "bsky.app"}]` |  |  |  |  |  |  |
| Bluesky user | attore | external |  |  | A person who reads, posts, chats and manages an account in the app. |  | `[{"at": "src/screens/Login/LoginForm.tsx:535", "has": "onPressNext"}]` | src/screens/Login/LoginForm.tsx:535 |  |  |  |  |  |
| Release engineer | attore | external |  |  | A member of the team who starts the manual release workflows. |  | `[{"at": ".github/workflows/publish-web-statics.yml:8", "has": "workflow_dispatch"}]` | .github/workflows/publish-web-statics.yml:8, .github/workflows/build-submit-ios.yml:5 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | A web browser that opens bsky.app, a shared page, a card image or a page with an embedded post. |  | `[{"at": "package.json:58", "has": "expo start --web"}]` | package.json:58, public/index.html |  |  |  |  |  |
| iPhone | dispositivo | external |  |  | An iOS device running the native app. |  | `[{"at": "app.config.js:78", "has": "bundleIdentifier: 'xyz.blueskyweb.app'"}]` | app.config.js:78 |  |  |  |  |  |
| Android phone | dispositivo | external |  |  | An Android device running the native app. |  | `[{"at": "app.config.js:216", "has": "package: 'xyz.blueskyweb.app'"}]` | app.config.js:216 |  |  |  |  |  |
| Bluesky PDS | servizio o API | external |  |  | The user's personal data server (bsky.social by default, or another host): login, account, record writes, blobs, and proxy to the AppView. |  | `[{"at": "src/lib/constants.ts:11", "has": "BSKY_SERVICE = 'https://bsky.social'"}]` | src/lib/constants.ts:11, src/state/session/session-core.ts:369 | bluesky | provider | personal data server that holds the account, its session and its repository | XRPC calls over HTTPS with a password session |  |
| Bluesky AppView | servizio o API | external |  |  | The Bluesky application view that indexes the network and answers reads. |  | `[{"at": "src/env/common.ts:72", "has": "did:web:api.bsky.app"}]` | src/env/common.ts:72, src/lib/constants.ts:13, bskyweb/cmd/bskyweb/main.go:59 | bluesky | provider | read views of posts, profiles, feeds and starter packs | XRPC calls, proxied through the PDS from the app and direct from the servers |  |
| Bluesky Chat | servizio o API | external |  |  | The chat service of Bluesky. |  | `[{"at": "src/lib/constants.ts:17", "has": "CHAT_SERVICE"}]` | src/lib/constants.ts:17, src/env/common.ts:78 | bluesky | provider | direct messages and group chats | chat.bsky XRPC calls proxied through the PDS |  |
| Bluesky video service | servizio o API | external |  |  | The service that receives and transcodes the videos attached to posts. |  | `[{"at": "src/lib/constants.ts:212", "has": "VIDEO_SERVICE"}]` | src/lib/constants.ts:212, src/lib/media/video/util.ts:38 | bluesky | provider | video upload and processing | multipart upload over XRPC |  |
| Bluesky metrics API | servizio o API | external |  |  | events.bsky.app, which receives usage events. |  | `[{"at": "src/env/common.ts:90", "has": "events.bsky.app"}]` | src/env/common.ts:90, src/analytics/metrics/client.ts:14 | bluesky | provider | product analytics events | batched HTTPS POST of events |  |
| Bluesky update server | servizio o API | external |  |  | updates.bsky.app (the denis OTA service), outside this repository. |  | `[{"at": "app.config.js:245", "has": "updates.bsky.app"}]` | app.config.js:245, scripts/denisPublish.sh:34 | bluesky | provider | over-the-air JavaScript updates of the native app | Expo updates manifest fetched by the app, bundles published by the denis CLI |  |
| GrowthBook | servizio o API | external |  |  | The feature-flag service, reached through events.bsky.app/gb. |  | `[{"at": "src/analytics/features/index.ts:42", "has": "GROWTHBOOK_API_HOST"}]` | src/analytics/features/index.ts:42, bskyweb/cmd/bskyweb/feature_gates.go:48 |  | provider | feature gates and experiments | SDK that fetches the feature payload over HTTPS |  |
| Sentry | servizio o API | external |  |  | Error tracking for the app. |  | `[{"at": "src/logger/sentry/setup/index.ts:7", "has": "init({"}]` | src/logger/sentry/setup/index.ts:7, src/logger/sentry/setup/index.web.ts:16 | sentry | provider | error and crash reporting | SDK that sends events |  |
| Ozone | servizio o API | external |  |  | The moderation service whose safelink events block or warn about links. |  | `[{"at": "bskylink/src/cache/safelinkClient.ts:299", "has": "tools.ozone.safelink.queryEvents"}]` | bskylink/src/cache/safelinkClient.ts:299 | ozone | piattaforma di integrazione | source of the safelink rules set by moderators | periodic tools.ozone.safelink.queryEvents calls |  |
| AWS S3 | servizio o API | external |  |  | The bucket that holds each web build under its commit SHA. |  | `[{"at": "bskyweb/cmd/bskyweb/remotefs.go:143", "has": "GetObject"}]` | bskyweb/cmd/bskyweb/remotefs.go:143, .github/workflows/publish-web-statics.yml:111 | aws.s3 | provider | store of the published web app builds | AWS CLI uploads from CI and SDK reads from the web server |  |
| AWS RDS | database | external |  |  | The managed Postgres that hosts the link database in production. |  | `[{"at": "bskylink/src/db/awsIamAuth.ts:7", "has": "@aws-sdk/rds-signer"}]` | bskylink/src/db/awsIamAuth.ts:7, bskylink/src/db/awsIamAuth.ts:18 | aws.rds | provider | hosting of the link database | Postgres connection with IAM authentication tokens |  |
| Apple Push Notification service | servizio o API | external |  |  | Apple's push service that delivers notifications to the iPhone. |  | `[{"at": "src/lib/notifications/notifications.ts:124", "has": "getDevicePushTokenAsync"}]` | src/lib/notifications/notifications.ts:124, modules/BlueskyNSE/NotificationService.swift | apple | provider | push notifications on iOS | device token from expo-notifications |  |
| Firebase Cloud Messaging | servizio o API | external |  |  | Google's push service for the Android app. |  | `[{"at": "app.config.js:215", "has": "googleServicesFile"}]` | app.config.js:215, google-services.json.example | firebase.messaging | provider | push notifications on Android | device token from expo-notifications, configured by google-services.json |  |
| Cloudflare | servizio o API | external |  |  | cdnjs.cloudflare.com, which serves the emoji images. |  | `[{"at": "bskyogcard/src/util.ts:33", "has": "cdnjs.cloudflare.com"}]` | bskyogcard/src/util.ts:33 | cloudflare | provider | CDN of the Twemoji images drawn on cards | HTTPS fetch of SVG files from cdnjs |  |
| GitHub Actions | servizio o API | external |  |  | The CI service that runs the workflows of .github. |  | `[{"at": ".github/workflows/lint.yml:1", "has": "name: Lint"}]` | .github/workflows/lint.yml:1 | github.actions | provider | continuous integration and release runner | workflows triggered by pushes, schedules and manual dispatch |  |
| AWS Container Registry | servizio o API | external |  |  | The ECR registry that receives the bskyweb, embed, bskylink and bskyogcard images. |  | `[{"at": ".github/workflows/build-and-push-bskyweb-aws.yaml:15", "has": "AWS_ECR_REGISTRY_USEAST2_PACKAGES_REGISTRY"}]` | .github/workflows/build-and-push-bskyweb-aws.yaml:15 | aws.ecr | provider | registry of the production server images | docker push from CI |  |
| GitHub Container Registry | servizio o API | external |  |  | ghcr.io, which receives the self-hostable bskyweb image. |  | `[{"at": ".github/workflows/build-and-push-bskyweb-ghcr.yaml:15", "has": "ghcr.io"}]` | .github/workflows/build-and-push-bskyweb-ghcr.yaml:15 | github | provider | public registry of the bskyweb image | docker push from CI |  |
| App Store | servizio o API | external |  |  | Apple's store. |  | `[{"at": ".github/workflows/build-submit-ios.yml:286", "has": "eas submit -p ios"}]` | .github/workflows/build-submit-ios.yml:286 | app-store | provider | distribution of the iOS app and TestFlight | eas submit uploads to App Store Connect |  |
| Google Play | servizio o API | external |  |  | Google's store. |  | `[{"at": ".github/workflows/build-submit-android.yml:230", "has": "eas submit -p android"}]` | .github/workflows/build-submit-android.yml:230 |  | provider | distribution of the Android app | eas submit uploads the app bundle |  |
| Expo.dev EAS | servizio o API | external |  |  | Expo Application Services, used by the native builds and submissions of CI. |  | `[{"at": ".github/actions/eas-local-build/action.yml:69", "has": "pnpm eas build"}]` | eas.json, .github/actions/setup-expo-project/action.yml:22, .github/actions/eas-local-build/action.yml:69 | expodev | provider | build profiles, credentials and store submission of the native apps | eas CLI authenticated with EXPO_TOKEN |  |
| Crowdin | servizio o API | external |  |  | The translation platform. |  | `[{"at": "crowdin.yml:7", "has": "bluesky.api.crowdin.com"}]` | crowdin.yml:7, .github/workflows/nightly-update-source-languages.yaml:45 | crowdin | piattaforma di integrazione | translation of the interface strings | upload of the English catalogue and download of translations with the Crowdin CLI |  |
| Slack | servizio o API | external |  |  | The team's chat, where failures are posted. |  | `[{"at": ".github/workflows/nightly-e2e.yml:502", "has": "chat.postMessage"}]` | .github/workflows/nightly-e2e.yml:502 | slack | piattaforma di integrazione | team notifications of failed nightly tests | chat.postMessage from CI |  |
| App | applicazione |  | Bluesky Social | Browser, iPhone, Android phone | The Expo / React Native app, built for iOS, Android and the web from the same source. | src, index.ts, index.web.ts, app.config.js, metro.config.ts, babel.config.js, lexicons, lexicons.json, assets, public | `[{"at": "index.ts:18", "has": "registerRootComponent(App)"}]` |  |  |  |  |  |  |
| Home | schermata |  | App | Browser, iPhone, Android phone | The home timeline and the pinned feeds. | src/features/followingV2/home, src/view/screens/Home.tsx, src/screens/Home | `[{"at": "src/routes.ts:10", "has": "Home: ['/', '/download']"}]` |  |  |  |  |  | GET / |
| Search | schermata |  | App | Browser, iPhone, Android phone | Search and explore. | src/screens/Search | `[{"at": "src/routes.ts:11", "has": "'/search'"}]` |  |  |  |  |  | GET /search |
| Notifications | schermata |  | App | Browser, iPhone, Android phone | The notification list and activity. | src/screens/Notifications | `[{"at": "src/routes.ts:15", "has": "'/notifications'"}]` |  |  |  |  |  | GET /notifications |
| Messages | schermata |  | App | Browser, iPhone, Android phone | Chat list, conversations, requests and chat settings. | src/screens/Messages | `[{"at": "src/routes.ts:83", "has": "'/messages'"}]` |  |  |  |  |  | GET /messages, GET /messages/:conversation |
| Profile | schermata |  | App | Browser, iPhone, Android phone | A profile with its posts, followers and follows. | src/screens/Profile, src/view/screens/Profile.tsx | `[{"at": "src/routes.ts:33", "has": "'/profile/:name'"}]` |  |  |  |  |  | GET /profile/:name |
| Post thread | schermata |  | App | Browser, iPhone, Android phone | A post with its replies, likes, reposts and quotes. | src/screens/PostThread, src/screens/Post, src/view/screens/PostThread.tsx | `[{"at": "src/routes.ts:39", "has": "'/profile/:name/post/:rkey'"}]` |  |  |  |  |  | GET /profile/:name/post/:rkey |
| Composer | schermata |  | App | Browser, iPhone, Android phone | The dialog that writes a post or a thread, with images, video, GIFs and drafts. | src/view/com/composer, src/state/shell/composer | `[{"at": "src/view/com/composer/Composer.tsx:254", "has": "ComposePost"}]` |  |  |  |  |  |  |
| Feeds | schermata |  | App | Browser, iPhone, Android phone | Discovery and saved custom feeds. | src/screens/Feeds, src/screens/CustomFeed, src/screens/SavedFeeds.tsx, src/view/screens/Feeds.tsx | `[{"at": "src/routes.ts:13", "has": "'/feeds'"}]` |  |  |  |  |  | GET /feeds, GET /profile/:name/feed/:rkey |
| Lists | schermata |  | App | Browser, iPhone, Android phone | Curation and moderation lists. | src/screens/ProfileList, src/screens/List, src/view/screens/Lists.tsx | `[{"at": "src/routes.ts:19", "has": "'/lists'"}]` |  |  |  |  |  | GET /lists, GET /profile/:name/lists/:rkey |
| Moderation | schermata |  | App | Browser, iPhone, Android phone | Moderation settings, the moderation inbox, muted and blocked accounts, and the report dialog. | src/screens/Moderation, src/screens/ModerationInbox, src/screens/ModerationInteractionSettings, src/components/moderation, src/view/screens/ModerationModlists.tsx, src/view/screens/ModerationMutedAccounts.tsx, src/view/screens/ModerationBlockedAccounts.tsx | `[{"at": "src/routes.ts:21", "has": "'/moderation'"}]` |  |  |  |  |  | GET /moderation, GET /moderation/inbox |
| Settings | schermata |  | App | Browser, iPhone, Android phone | Account, privacy, notifications, appearance, language and the other settings pages. | src/screens/Settings | `[{"at": "src/routes.ts:18", "has": "'/settings'"}]` |  |  |  |  |  | GET /settings, GET /settings/account |
| Sign in | schermata |  | App | Browser, iPhone, Android phone | Sign-in, account chooser and password reset. | src/screens/Login | `[{"at": "src/screens/Login/index.tsx:39", "has": "export const Login"}]` |  |  |  |  |  |  |
| Create account | schermata |  | App | Browser, iPhone, Android phone | The sign-up steps. | src/screens/Signup | `[{"at": "src/screens/Signup/index.tsx:37", "has": "export function Signup"}]` |  |  |  |  |  |  |
| Onboarding | schermata |  | App | Browser, iPhone, Android phone | The first-run steps after sign-up: profile, interests, suggested accounts. | src/screens/Onboarding | `[{"at": "src/screens/Onboarding/index.tsx:31", "has": "export function Onboarding"}]` |  |  |  |  |  |  |
| Starter packs | schermata |  | App | Browser, iPhone, Android phone | Viewing, creating and sharing starter packs. | src/screens/StarterPack | `[{"at": "src/routes.ts:92", "has": "'/starter-pack/:name/:rkey'"}]` |  |  |  |  |  | GET /starter-pack/:name/:rkey, GET /starter-pack/create |
| Atmosphere | schermata |  | App | Browser, iPhone, Android phone | The beta screen of activity from other AT Protocol apps. | src/screens/Atmosphere | `[{"at": "src/routes.ts:12", "has": "'/atmosphere'"}]` |  |  |  |  |  | GET /atmosphere |
| Saved Posts | schermata |  | App | Browser, iPhone, Android phone | The bookmarked posts. | src/screens/Bookmarks.tsx | `[{"at": "src/routes.ts:96", "has": "'/saved'"}]` |  |  |  |  |  | GET /saved |
| Video feed | schermata |  | App | Browser, iPhone, Android phone | The full-screen video feed. | src/screens/VideoFeed | `[{"at": "src/routes.ts:95", "has": "'/video-feed'"}]` |  |  |  |  |  | GET /video-feed |
| Session | autenticazione |  | App |  | Accounts and password sessions: login, account creation, resume, refresh and the three API clients. | src/state/session | `[{"at": "src/state/session/session-core.ts:369", "has": "PasswordSession.login"}]` |  |  |  |  |  |  |
| Device storage | filesystem |  | App |  | What the app keeps on the device: the persisted state (AsyncStorage on native, localStorage on the web) and the MMKV / IndexedDB stores. | src/state/persisted, src/storage | `[{"at": "src/state/persisted/index.ts:80", "has": "AsyncStorage.setItem"}]` |  |  |  |  |  |  |
| Post publishing | funzionalità |  | App |  | Builds the post records, uploads their blobs and writes them with one applyWrites. | src/lib/api/index.ts, src/lib/api/upload-blob.ts, src/lib/api/upload-blob.web.ts | `[{"at": "src/lib/api/index.ts:64", "has": "export async function post"}]` |  |  |  |  |  |  |
| Video upload | funzionalità |  | App |  | Compression and multipart upload of videos to the video service. | src/lib/media/video | `[{"at": "src/lib/media/video/util.ts:38", "has": "VIDEO_SERVICE"}]` |  |  |  |  |  |  |
| Chat client | funzionalità |  | App |  | The conversation state machine and the chat API calls. | src/state/messages | `[{"at": "src/state/messages/convo/agent.ts:95", "has": "export class Convo"}]` |  |  |  |  |  |  |
| Push notifications | funzionalità |  | App |  | Asks the device push token and registers it with the account. | src/lib/notifications | `[{"at": "src/lib/notifications/notifications.ts:90", "has": "useRegisterPushToken"}]` |  |  |  |  |  |  |
| Link handling | funzionalità |  | App |  | Opens links, sending external ones through the go.bsky.app redirect. | src/components/Link.tsx, src/lib/strings/url-helpers.ts, src/lib/hooks/useOpenLink.ts | `[{"at": "src/lib/strings/url-helpers.ts:403", "has": "createProxiedUrl"}]` |  |  |  |  |  |  |
| Analytics | funzionalità |  | App |  | Usage metrics and GrowthBook feature gates. | src/analytics | `[{"at": "src/analytics/metrics/client.ts:26", "has": "MetricsClient"}]` |  |  |  |  |  |  |
| Logger | funzionalità |  | App |  | Logging with the console and Sentry transports. | src/logger | `[{"at": "src/logger/sentry/setup/index.ts:7", "has": "init({"}]` |  |  |  |  |  |  |
| Native modules | funzionalità |  | App |  | The app's own Expo and React Native modules in Swift, Kotlin and Objective-C, and the sources of the iOS extensions and widgets. | modules | `[{"at": "package.json:124", "has": "link:./modules/bottom-sheet"}]` |  |  |  |  |  |  |
| Native extensions | funzionalità |  | App |  | Expo config plugins that add the share extension, the notification service extension, the App Clip, the widget and manifest changes at prebuild. | plugins | `[{"at": "app.config.js:450", "has": "withShareExtensions"}]` |  |  |  |  |  |  |
| Web server | servizio o API |  | Bluesky Social |  | bskyweb, the Go server of bsky.app: it serves the web app on every app path, with Open Graph metadata for shared pages, sitemaps and RSS. | bskyweb/cmd/bskyweb, bskyweb/templates, bskyweb/static, bskyweb/static.go, bskyweb/templates.go | `[{"at": "bskyweb/cmd/bskyweb/main.go:27", "has": "web server for bsky.app web app (SPA)"}]` |  |  |  |  |  |  |
| App shell pages | servizio o API |  | Web server |  | The routes that answer the web app's paths with the HTML page that loads the bundle. | bskyweb/cmd/bskyweb/server.go::WebHome, bskyweb/cmd/bskyweb/server.go::WebGeneric, bskyweb/cmd/bskyweb/server.go::WebGenericNoindex, bskyweb/cmd/bskyweb/server.go::Download, bskyweb/templates/base.html | `[{"at": "bskyweb/cmd/bskyweb/server.go:325", "has": "server.WebHome"}]` |  |  |  |  |  | GET /, GET /download, GET /search, GET /settings, GET /messages |
| Social preview pages | servizio o API |  | Web server |  | Pages of posts, profiles, feeds, starter packs and chat invites filled with metadata read from the AppView. | bskyweb/cmd/bskyweb/server.go::WebPost, bskyweb/cmd/bskyweb/server.go::WebProfile, bskyweb/cmd/bskyweb/server.go::WebFeed, bskyweb/cmd/bskyweb/server.go::WebStarterPack, bskyweb/cmd/bskyweb/server.go::WebChatInvite, bskyweb/cmd/bskyweb/rss.go, bskyweb/cmd/bskyweb/jsonld.go | `[{"at": "bskyweb/cmd/bskyweb/server.go:396", "has": "server.WebPost"}]` |  |  |  |  |  | GET /profile/:handleOrDID, GET /profile/:handleOrDID/post/:rkey, GET /profile/:handleOrDID/feed/:rkey, GET /starter-pack/:handleOrDID/:rkey, GET /chat/:code, GET /profile/:ident/rss |
| Feature gate cache | funzionalità |  | Web server |  | Keeps a copy of the GrowthBook payload and embeds it in each page. | bskyweb/cmd/bskyweb/feature_gates.go | `[{"at": "bskyweb/cmd/bskyweb/feature_gates.go:47", "has": "refresh"}]` |  |  |  |  |  |  |
| Remote statics | funzionalità |  | Web server |  | Serves a published web build from S3 when BSKY_APP_VERSION names one. | bskyweb/cmd/bskyweb/remotefs.go | `[{"at": "bskyweb/cmd/bskyweb/remotefs.go:143", "has": "GetObject"}]` |  |  |  |  |  |  |
| Embed server | servizio o API |  | Bluesky Social |  | embedr, the Go server of embed.bsky.app: the embed snippet, oEmbed and the post embed page. | bskyweb/cmd/embedr, bskyweb/embedr-templates, bskyweb/embedr-static | `[{"at": "bskyweb/cmd/embedr/server.go:216", "has": "server.WebPostEmbed"}]` |  |  |  |  |  | GET /, GET /embed.js, GET /oembed, GET /embed/:did/app.bsky.feed.post/:rkey |
| Embed pages | applicazione |  | Bluesky Social | Browser | The Preact pages and the script that show a Bluesky post inside another website. | bskyembed | `[{"at": "bskyembed/vite.config.ts:54", "has": "post.html"}]` |  |  |  |  |  |  |
| Post embed | schermata |  | Embed pages | Browser | The iframe page that draws one post. | bskyembed/src/screens/post.tsx, bskyembed/post.html | `[{"at": "bskyembed/src/screens/post.tsx:45", "has": "app.bsky.feed.getPosts"}]` |  |  |  |  |  |  |
| Embed a Bluesky Post | schermata |  | Embed pages | Browser | The page of embed.bsky.app that turns a post URL into embed code. | bskyembed/src/screens/landing.tsx, bskyembed/index.html | `[{"at": "bskyembed/src/screens/landing.tsx:28", "has": "EMBED_SERVICE"}]` |  |  |  |  |  |  |
| Embed snippet | funzionalità |  | Embed pages |  | embed.js: replaces each blockquote with data-bluesky-uri by an iframe and resizes it. | bskyembed/snippet | `[{"at": "bskyembed/snippet/embed.ts:87", "has": "iframe.src"}]` |  |  |  |  |  |  |
| Link service | servizio o API |  | Bluesky Social |  | bskylink (go.bsky.app): short links, the external-link redirect with safelink warnings and the safelink lookup. | bskylink/src | `[{"at": "bskylink/src/index.ts:21", "has": "export class LinkService"}]` |  |  |  |  |  |  |
| Short link routes | servizio o API |  | Link service |  | Creates and resolves short links. | bskylink/src/routes/createShortLink.ts, bskylink/src/routes/shortLink.ts | `[{"at": "bskylink/src/routes/createShortLink.ts:13", "has": "'/link'"}]` |  |  |  |  |  | POST /link, GET /:linkId |
| Redirect routes | servizio o API |  | Link service |  | Redirects to an external URL or shows a warning page, by the safelink rules. | bskylink/src/routes/redirect.ts, bskylink/src/routes/safelinkCheck.ts, bskylink/src/html | `[{"at": "bskylink/src/routes/redirect.ts:67", "has": "tryFindRule"}]` |  |  |  |  |  | GET /redirect, GET /safelink/check |
| Safelink rule sync | lavoro a orario |  | Link service |  | A timer loop that reads new safelink events from Ozone and stores the rules. | bskylink/src/cache/safelinkClient.ts | `[{"at": "bskylink/src/cache/safelinkClient.ts:270", "has": "setTimeout"}]` |  |  |  |  |  |  |
| Link database | database |  | Bluesky Social | AWS RDS | The Postgres schema of bskylink, with its Kysely migrations. | bskylink/src/db | `[{"at": "bskylink/src/db/schema.ts:4", "has": "DbSchema"}]` |  |  |  |  |  |  |
| Short link | entità |  | Link database | Link database | A short code and the app path it stands for. | bskylink/src/db/schema.ts::Link, store:link-db/link | `[{"at": "bskylink/src/db/schema.ts:10", "has": "interface Link"}]` |  |  |  |  |  |  |
| Safelink rule | entità |  | Link database | Link database | A URL or domain pattern with its action (block, warn, whitelist). | bskylink/src/db/schema.ts::SafelinkRule, store:link-db/safelink_rule | `[{"at": "bskylink/src/db/schema.ts:20", "has": "SafelinkRule"}]` |  |  |  |  |  |  |
| Safelink cursor | entità |  | Link database | Link database | How far the sync has read Ozone's event stream. | bskylink/src/db/schema.ts::SafelinkCursor, store:link-db/safelink_cursor | `[{"at": "bskylink/src/db/schema.ts:29", "has": "SafelinkCursor"}]` |  |  |  |  |  |  |
| Card service | servizio o API |  | Bluesky Social |  | bskyogcard: renders PNG social cards of starter packs, chat invites and avatar bubbles with Satori and resvg. | bskyogcard/src, bskyogcard/scripts | `[{"at": "bskyogcard/src/index.ts:16", "has": "export class CardService"}]` |  |  |  |  |  | GET /_health, GET /start/:actor/:rkey, GET /chat-invite/:code, GET /avatar-bubbles |
| E2E mock server | servizio o API |  | Bluesky Social |  | A manager on port 1986 that starts a throwaway AT Protocol network (PDS, AppView, PLC) on port 3000 with test users. | dev-env | `[{"at": "dev-env/mock-server.ts:539", "has": "listen(1986)"}]` |  |  |  |  |  |  |
| E2E test flows | funzionalità |  | Bluesky Social |  | The Maestro flows that drive the native app against the mock server. | __e2e__ | `[{"at": "__e2e__/flows/login.yml:1", "has": "appId: xyz.blueskyweb.app"}]` |  |  |  |  |  |  |
| CI workflows | funzionalità |  | Bluesky Social | GitHub Actions | The GitHub workflows, actions and release scripts that test, build, publish and release. | .github, scripts, Dockerfile, Dockerfile.bskylink, Dockerfile.bskyogcard, Dockerfile.embedr, eas.json | `[{"at": ".github/workflows/lint.yml:1", "has": "name: Lint"}]` |  |  |  |  |  |  |

## 4. Flows

### Sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Bluesky user, Sign in, Session, Bluesky PDS, Device storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bluesky user | the Next button of the sign-in form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Bluesky PDS | a new session |
| cambio di stato | Device storage | the account saved on the device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bluesky user | Sign in | handle and password | attiva | src/screens/Login/LoginForm.tsx:535 | onPressNext |
| 2 | Sign in | Session | service, identifier and password | chiama | src/screens/Login/LoginForm.tsx:122 | await login( |
| 3 | Session | Bluesky PDS | login request | chiama | src/state/session/session-core.ts:369 | PasswordSession.login |
| 4 | Session | Device storage | the account and its session tokens | scrive | src/state/session/index.tsx:121 | persisted.write('session' |

### Account creation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Bluesky user, Create account, Session, Bluesky PDS, Device storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bluesky user | the last step of the sign-up form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Bluesky PDS | a new account |
| cambio di stato | Device storage | the account saved on the device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bluesky user | Create account | e-mail, password, handle and birth date | attiva | src/screens/Signup/index.tsx:103 | void submit(state, dispatch) |
| 2 | Create account | Session | the sign-up form | chiama | src/screens/Signup/state.ts:333 | await createAccount( |
| 3 | Session | Bluesky PDS | createAccount request | chiama | src/state/session/create-account.ts:68 | PasswordSession.createAccount |
| 4 | Session | Device storage | the new account and its session | scrive | src/state/session/index.tsx:121 | persisted.write('session' |

### Post publication

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Bluesky user, Composer, Post publishing, Video upload, Bluesky PDS, Bluesky video service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bluesky user | the Post button of the composer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Bluesky PDS | the post records in the user's repository |
| cambio di stato | Bluesky video service | the uploaded video, transcoded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bluesky user | Composer | the Post button | attiva | src/view/com/composer/Composer.tsx:1371 | void onPressPublish() |
| 2 | Composer | Video upload | the attached video | chiama | src/view/com/composer/state/video.ts:339 | uploadVideo({ |
| 3 | Video upload | Bluesky video service | video parts | chiama | src/lib/media/video/util.ts:38 | createLexClient({service: VIDEO_SERVICE}) |
| 4 | Composer | Post publishing | text, facets, images, video blob, labels and thread gate | chiama | src/view/com/composer/Composer.tsx:1115 | apilib.post(queryClient |
| 5 | Post publishing | Bluesky PDS | image blobs | chiama | src/lib/api/index.ts:346 | uploadBlob(pdsClient |
| 6 | Post publishing | Bluesky PDS | the post records in one applyWrites | scrive | src/lib/api/index.ts:183 | com.atproto.repo.applyWrites |

### Home timeline

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Bluesky user, Home, Bluesky AppView |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bluesky user | the Home tab |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Home | the following timeline |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bluesky user | Home | opening or scrolling the timeline | attiva | src/features/followingV2/home/PostFeed.tsx:361 | usePostFeedQuery |
| 2 | Home | Bluesky AppView | getTimeline request, proxied by the PDS | chiama | src/features/followingV2/home/api/following.ts:35 | app.bsky.feed.getTimeline |

### Direct message

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Bluesky user, Messages, Chat client, Bluesky Chat |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bluesky user | the send button of a conversation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Bluesky Chat | the message delivered to the conversation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bluesky user | Messages | the message text | attiva | src/screens/Messages/components/MessagesList.tsx:651 | convoState.sendMessage( |
| 2 | Messages | Chat client | the message to send | chiama | src/screens/Messages/components/MessagesList.tsx:651 | sendMessage( |
| 3 | Chat client | Bluesky Chat | sendMessage request | chiama | src/state/messages/convo/agent.ts:1311 | chat.bsky.convo.sendMessage |

### Push notification registration

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale, tecnico |
| nodes | Push notifications, Apple Push Notification service, Firebase Cloud Messaging, Bluesky PDS |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Push notifications | a signed-in session on a native device |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Bluesky PDS | the device token registered for the account |
| valore restituito | Apple Push Notification service | the iOS device token |
| valore restituito | Firebase Cloud Messaging | the Android device token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Push notifications | Apple Push Notification service | request of the iOS device token | chiama | src/lib/notifications/notifications.ts:124 | getDevicePushTokenAsync |
| 2 | Push notifications | Firebase Cloud Messaging | request of the Android device token | chiama | src/lib/notifications/notifications.ts:124 | getDevicePushTokenAsync |
| 3 | Push notifications | Bluesky PDS | registerPush with token, platform and app id, proxied to the notification service | chiama | src/lib/notifications/notifications.ts:65 | app.bsky.notification.registerPush |

### Starter pack short link

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Bluesky user, Starter packs, Short link routes, Short link |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bluesky user | the share button of a starter pack |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Short link | the short link stored |
| valore mostrato | Starter packs | the go.bsky.app URL to share |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bluesky user | Starter packs | sharing a starter pack | attiva | src/screens/StarterPack/StarterPackScreen.tsx:213 | shortenLink( |
| 2 | Starter packs | Short link routes | the starter pack path | chiama | src/state/queries/shorten-link.ts:6 | https://go.bsky.app/link |
| 3 | Short link routes | Short link | a new code and its path | scrive | bskylink/src/routes/createShortLink.ts:57 | insertInto('link') |

### Short link opening

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browser, Short link routes, Short link |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browser | GET https://go.bsky.app/:linkId |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Short link routes | a redirect to the starter pack on bsky.app |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Short link routes | GET of a short code | chiama | bskylink/src/routes/shortLink.ts:11 | '/:linkId' |
| 2 | Short link | Short link routes | the path the code stands for | legge | bskylink/src/routes/shortLink.ts:21 | selectFrom('link') |

### External link redirect

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Bluesky user, Link handling, Redirect routes, Safelink rule |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bluesky user | a link in a post |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Redirect routes | a redirect page, or a warning or block page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bluesky user | Link handling | a tap on an external link | attiva | src/components/Link.tsx:600 | createProxiedUrl(href) |
| 2 | Link handling | Redirect routes | the target URL | chiama | src/lib/strings/url-helpers.ts:415 | go.bsky.app/redirect |
| 3 | Safelink rule | Redirect routes | the rule that matches the URL | legge | bskylink/src/routes/redirect.ts:67 | tryFindRule |

### Safelink rule synchronisation

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Safelink rule sync, Ozone, Safelink rule, Safelink cursor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Safelink rule sync | the next fetch timer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Safelink rule | the current rules |
| cambio di stato | Safelink cursor | the position in the event stream |
| valore restituito | Ozone | the new safelink events |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Safelink rule sync | Ozone | queryEvents from the stored cursor | chiama | bskylink/src/cache/safelinkClient.ts:299 | tools.ozone.safelink.queryEvents |
| 2 | Safelink rule sync | Safelink rule | added and removed rules | scrive | bskylink/src/cache/safelinkClient.ts:164 | insertInto('safelink_rule') |
| 3 | Safelink rule sync | Safelink cursor | the new cursor | scrive | bskylink/src/cache/safelinkClient.ts:387 | insertInto('safelink_cursor') |

### Content report

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Bluesky user, Moderation, Bluesky PDS |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bluesky user | Report in a post, account, list or feed menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Bluesky PDS | the report sent to the moderation service |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bluesky user | Moderation | reason and details of a report | attiva | src/components/moderation/ReportDialog/index.tsx:80 | GlobalReportDialog |
| 2 | Moderation | Bluesky PDS | createReport, proxied to the chosen labeler | chiama | src/components/moderation/ReportDialog/action.ts:160 | com.atproto.moderation.createReport |

### Repository export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Bluesky user, Settings, Bluesky PDS |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bluesky user | Export my data in account settings |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Settings | the CAR file saved to the device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bluesky user | Settings | Export my data | attiva | src/screens/Settings/AccountSettings.tsx:169 | exportCarControl.open() |
| 2 | Settings | Bluesky PDS | getRepo of the account | chiama | src/screens/Settings/components/ExportCarDialog.tsx:37 | com.atproto.sync.getRepo |

### Account deletion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Bluesky user, Settings, Bluesky PDS |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bluesky user | Delete my account in account settings |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Bluesky PDS | the account deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bluesky user | Settings | Delete my account, with the e-mailed code and the password | attiva | src/screens/Settings/AccountSettings.tsx:188 | deleteAccountControl.open() |
| 2 | Settings | Bluesky PDS | deleteAccount request | chiama | src/screens/Settings/components/DeleteAccountDialog.tsx:129 | com.atproto.server.deleteAccount |

### Post page preview

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Browser, Social preview pages, Bluesky AppView |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browser | GET /profile/:handleOrDID/post/:rkey |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Social preview pages | the app page with Open Graph and JSON-LD metadata of the post |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Social preview pages | GET of a post URL | chiama | bskyweb/cmd/bskyweb/server.go:396 | /profile/:handleOrDID/post/:rkey |
| 2 | Social preview pages | Bluesky AppView | getPostThread of the post | chiama | bskyweb/cmd/bskyweb/server.go:674 | FeedGetPostThread |

### Starter pack card

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Browser, Social preview pages, Card service, Bluesky AppView, Cloudflare |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browser | GET /starter-pack/:handleOrDID/:rkey |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Card service | the PNG card of the starter pack |
| valore restituito | Cloudflare | the emoji SVGs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Social preview pages | GET of a starter pack URL | chiama | bskyweb/cmd/bskyweb/server.go:402 | server.WebStarterPack |
| 2 | Social preview pages | Bluesky AppView | getStarterPack | chiama | bskyweb/cmd/bskyweb/server.go:794 | GraphGetStarterPack |
| 3 | Social preview pages | Card service | the card image URL written in the page metadata | usa | bskyweb/cmd/bskyweb/server.go:810 | imgThumbUrl |
| 4 | Browser | Card service | GET of the card image | chiama | bskyogcard/src/routes/starter-pack.tsx:30 | '/start/:actor/:rkey' |
| 5 | Card service | Bluesky AppView | getStarterPack and the member profiles | chiama | bskyogcard/src/routes/starter-pack.tsx:37 | getStarterPack |
| 6 | Card service | Cloudflare | emoji images | chiama | bskyogcard/src/util.ts:14 | fetch(getEmojiUrl |

### Post embedding

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Browser, Embed snippet, Embed server, Post embed, Bluesky AppView |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Browser | a third-party page that includes embed.js loads |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Post embed | the post drawn inside the host page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Embed snippet | a page with a data-bluesky-uri blockquote and embed.js | attiva | bskyembed/snippet/embed.ts:62 | data-bluesky-uri |
| 2 | Embed snippet | Embed server | the iframe URL of the post | chiama | bskyembed/snippet/embed.ts:87 | /embed/ |
| 3 | Embed server | Post embed | the post embed page | trasferisce | bskyweb/cmd/embedr/handlers.go:219 | postEmbed.html |
| 4 | Post embed | Bluesky AppView | getPosts of the post | chiama | bskyembed/src/screens/post.tsx:45 | app.bsky.feed.getPosts |

### Usage metrics

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Analytics, Bluesky metrics API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Analytics | events tracked while the app runs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Bluesky metrics API | events recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Analytics | Bluesky metrics API | batched usage events | chiama | src/analytics/metrics/client.ts:103 | fetch(TRACKING_ENDPOINT |

### Error reporting

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Logger, Sentry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Logger | an error logged outside development |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Sentry | the error event |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Logger | Sentry | errors, crashes and breadcrumbs | chiama | src/logger/sentry/setup/index.ts:7 | init({ |

### Feature gate values

| field | value |
| --- | --- |
| area | esercizio |
| types | dati, tecnico |
| nodes | GrowthBook, Feature gate cache, App shell pages, Analytics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | GrowthBook | a feature gate changed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Analytics | the gate values the app evaluates |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GrowthBook | Feature gate cache | the feature payload | legge | bskyweb/cmd/bskyweb/feature_gates.go:48 | /api/features/ |
| 2 | Feature gate cache | App shell pages | the bootstrap snapshot in the page | scrive | bskyweb/templates/base.html:121 | bsky-app-config |
| 3 | App shell pages | Analytics | the same feature payload, read before GrowthBook answers | stessa informazione | src/analytics/features/bootstrap/index.web.ts:34 | bsky-app-config |
| 4 | GrowthBook | Analytics | the feature payload fetched by the SDK | legge | src/analytics/features/index.ts:42 | GROWTHBOOK_API_HOST |

### Web statics publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Release engineer, CI workflows, AWS S3, Remote statics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Release engineer | Run workflow publish-web-statics |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Remote statics | the published web build served by bskyweb |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Release engineer | CI workflows | a release commit SHA | attiva | .github/workflows/publish-web-statics.yml:8 | workflow_dispatch |
| 2 | CI workflows | AWS S3 | the web build under its SHA | scrive | .github/workflows/publish-web-statics.yml:111 | aws s3 cp |
| 3 | AWS S3 | Remote statics | templates and static files of BSKY_APP_VERSION | legge | bskyweb/cmd/bskyweb/remotefs.go:143 | GetObject |

### Server image release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | CI workflows, AWS Container Registry, GitHub Container Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflows | a push to a release branch or to main |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | AWS Container Registry | images tagged with the commit |
| cambio di stato | GitHub Container Registry | the public bskyweb image |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CI workflows | AWS Container Registry | the bskyweb image built from Dockerfile | scrive | .github/workflows/build-and-push-bskyweb-aws.yaml:83 | file: ./Dockerfile |
| 2 | CI workflows | AWS Container Registry | the bskylink image | scrive | .github/workflows/build-and-push-link-aws.yaml:59 | Dockerfile.bskylink |
| 3 | CI workflows | AWS Container Registry | the embedr image | scrive | .github/workflows/build-and-push-embedr-aws.yaml:59 | Dockerfile.embedr |
| 4 | CI workflows | AWS Container Registry | the bskyogcard image | scrive | .github/workflows/build-and-push-ogcard-aws.yaml:59 | Dockerfile.bskyogcard |
| 5 | CI workflows | GitHub Container Registry | the bskyweb image | scrive | .github/workflows/build-and-push-bskyweb-ghcr.yaml:106 | file: ./Dockerfile |

### Native app release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Release engineer, CI workflows, Expo.dev EAS, App Store, Google Play |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Release engineer | Run workflow Build and Submit iOS or Android |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | App Store | a TestFlight or App Store build |
| cambio di stato | Google Play | a Play build |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Release engineer | CI workflows | profile and submit choice | attiva | .github/workflows/build-submit-ios.yml:5 | workflow_dispatch |
| 2 | CI workflows | Expo.dev EAS | a local build of the chosen eas.json profile, authenticated with EXPO_TOKEN | chiama | .github/actions/eas-local-build/action.yml:69 | pnpm eas build |
| 3 | CI workflows | App Store | the IPA built on the runner with eas build --local | trasferisce | .github/workflows/build-submit-ios.yml:286 | eas submit -p ios |
| 4 | CI workflows | Google Play | the Android app bundle | trasferisce | .github/workflows/build-submit-android.yml:230 | eas submit -p android |

### Over-the-air update

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | CI workflows, Bluesky update server, App |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflows | a push to main without native changes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | App | the new JavaScript bundle on testflight or production devices |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CI workflows | Bluesky update server | the exported JavaScript bundle | scrive | .github/workflows/bundle-deploy-eas-update.yml:303 | denisPublish.sh |
| 2 | Bluesky update server | App | the update manifest and bundle | legge | app.config.js:245 | updates.bsky.app/manifest |

### Translation source upload

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | CI workflows, Crowdin |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | CI workflows | cron 0 2 * * * |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Crowdin | new strings to translate |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CI workflows | Crowdin | the extracted English catalogue messages.po | trasferisce | .github/workflows/nightly-update-source-languages.yaml:45 | crowdin/github-action |

### Nightly end-to-end tests

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | CI workflows, E2E mock server, E2E test flows, App, Slack |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | CI workflows | cron 0 4 * * * |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Slack | a failure message |
| valore mostrato | App | the screens the flows assert |
| cambio di stato | E2E mock server | a fresh test network |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CI workflows | E2E mock server | start of the mock-server manager | attiva | .github/scripts/run-nightly-e2e.sh:132 | pnpm --dir dev-env start |
| 2 | CI workflows | E2E test flows | maestro test of __e2e__ on a simulator or emulator | attiva | .github/scripts/run-nightly-e2e.sh:160 | maestro test |
| 3 | E2E test flows | E2E mock server | request of a fresh network with users | chiama | __e2e__/setupServer.js:2 | localhost:1986 |
| 4 | E2E test flows | App | taps and text on the development build | attiva | __e2e__/flows/login.yml:1 | appId: xyz.blueskyweb.app |
| 5 | CI workflows | Slack | summary of failed flows | chiama | .github/workflows/nightly-e2e.yml:502 | chat.postMessage |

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
| bundler-project | . | Gemfile |
| npm-package | modules/bottom-sheet | modules/bottom-sheet/package.json |
| npm-package | modules/expo-background-notification-handler | modules/expo-background-notification-handler/package.json |
| npm-package | modules/expo-bluesky-gif-view | modules/expo-bluesky-gif-view/package.json |
| npm-package | modules/expo-bluesky-image-compressor | modules/expo-bluesky-image-compressor/package.json |
| npm-package | modules/expo-bluesky-swiss-army | modules/expo-bluesky-swiss-army/package.json |
| npm-package | modules/expo-emoji-picker | modules/expo-emoji-picker/package.json |
| npm-package | modules/react-native-scroll-forwarder | modules/react-native-scroll-forwarder/package.json |
| npm-package | bskylink | bskylink/package.json |
| npm-package | bskyogcard | bskyogcard/package.json |
| npm-package | bskyembed | bskyembed/package.json |
| npm-package | dev-env | dev-env/package.json |
| go-module | bskyweb | bskyweb/go.mod |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bsky.app | module | app | android, ios, web | yes | . | pnpm | package.json | pnpm-lock.yaml | typescript, javascript, swift, kotlin, objective-c, css, html | `[{"tool": "node", "version": ">=24.22.1", "declared_in": "package.json"}, {"tool": "pnpm", "version": "12.16.1", "declared_in": "package.json"}, {"tool": "node", "version": "24.22.1", "declared_in": ".nvmrc"}, {"tool": "node", "version": "24.22.1", "declared_in": "eas.json"}]` | expo, react-native, react-native-web, react, react-navigation, tanstack-query, lingui, atproto-lex, growthbook, sentry, expo-notifications, expo-updates, react-native-mmkv, async-storage, idb-keyval, tiptap, hls.js, mediabunny, zod, jest, testing-library-react-native, maestro, flashlight, oxlint, prettier, typescript, babel, metro, eas, crowdin, pnpm | The Bluesky social client, one Expo React Native app for Android, iOS and the web. |
| @bsky.app/bottom-sheet | module | library |  | no | modules/bottom-sheet | pnpm | modules/bottom-sheet/package.json |  | typescript, swift, kotlin, objective-c |  | expo-modules, react-native | Native bottom sheet Expo module used by the app. |
| @bsky.app/expo-background-notification-handler | module | library |  | no | modules/expo-background-notification-handler | pnpm | modules/expo-background-notification-handler/package.json |  | typescript, swift, kotlin |  | expo-modules | Expo native module that handles push notifications received in the background. |
| @bsky.app/expo-bluesky-gif-view | module | library |  | no | modules/expo-bluesky-gif-view | pnpm | modules/expo-bluesky-gif-view/package.json |  | typescript, swift, kotlin |  | expo-modules | Expo native view that plays GIFs in the app. |
| @bsky.app/expo-bluesky-image-compressor | module | library |  | no | modules/expo-bluesky-image-compressor | pnpm | modules/expo-bluesky-image-compressor/package.json |  | typescript, swift, kotlin |  | expo-modules | Expo native module that compresses images before upload. |
| @bsky.app/expo-bluesky-swiss-army | module | library |  | no | modules/expo-bluesky-swiss-army | pnpm | modules/expo-bluesky-swiss-army/package.json |  | typescript, swift, kotlin |  | expo-modules | Expo native module with assorted platform helpers (shared prefs, referrer, app info, visibility view). |
| @bsky.app/expo-emoji-picker | module | library |  | no | modules/expo-emoji-picker | pnpm | modules/expo-emoji-picker/package.json |  | typescript, swift, kotlin |  | expo-modules | Expo native emoji picker view used by the composer. |
| @bsky.app/react-native-scroll-forwarder | module | library |  | no | modules/react-native-scroll-forwarder | pnpm | modules/react-native-scroll-forwarder/package.json |  | typescript, kotlin, objective-c++ |  | react-native, react-native-codegen, fabric, cocoapods | React Native native component that forwards scrolls for Bluesky profile headers. |
| bskylink | module | service |  | yes | bskylink | pnpm | bskylink/package.json | bskylink/pnpm-lock.yaml | typescript | `[{"tool": "pnpm", "version": "12.16.1", "declared_in": "bskylink/package.json"}, {"tool": "node", "version": "24.22", "declared_in": "Dockerfile.bskylink"}]` | express, kysely, postgresql, pg, aws-rds-iam, atproto-api, ozone, i18n, pino, prometheus, lru-cache, ts-node, node-test, docker, typescript, cors, hyposcript, tldts, http-terminator | Node Express link-shortener and redirect service backed by Postgres. |
| bskyogcard | module | service |  | yes | bskyogcard | pnpm | bskyogcard/package.json | bskyogcard/pnpm-lock.yaml | typescript | `[{"tool": "pnpm", "version": "12.16.1", "declared_in": "bskyogcard/package.json"}, {"tool": "node", "version": "24.22", "declared_in": "Dockerfile.bskyogcard"}]` | express, react, satori, resvg, twemoji, atproto-api, pino, prometheus, node-cluster, tsx, node-test, docker, typescript, http-terminator | Node service that renders Open Graph social card images for posts and profiles. |
| bskyembed | module | app | web | yes | bskyembed | pnpm | bskyembed/package.json | bskyembed/pnpm-lock.yaml | typescript, css, html | `[{"tool": "node", "version": ">=24.22.1", "declared_in": "bskyembed/package.json"}, {"tool": "pnpm", "version": "12.16.1", "declared_in": "bskyembed/package.json"}]` | preact, vite, tailwind, postcss, autoprefixer, atproto-lex, bsky-sdk, eslint, prettier, serve, typescript | Preact pages and snippet for embedding Bluesky posts in other websites. |
| dev-env | support | test |  | no | dev-env | pnpm | dev-env/package.json | dev-env/pnpm-lock.yaml | typescript, shell | `[{"tool": "pnpm", "version": "12.16.1", "declared_in": "dev-env/package.json"}]` | atproto-dev-env, atproto-api, postgresql, redis, docker-compose, typescript | Mock atproto server with test Postgres and Redis used by the end-to-end tests. |
| github.com/bluesky-social/social-app/bskyweb | module | app | web | yes | bskyweb | go | bskyweb/go.mod | bskyweb/go.sum | go, html, javascript | `[{"tool": "go", "version": "1.26.10", "declared_in": "bskyweb/go.mod"}, {"tool": "go", "version": "1.26.10", "declared_in": "Dockerfile"}, {"tool": "go", "version": "1.26.10", "declared_in": "Dockerfile.embedr"}]` | echo, pongo2, indigo, urfave-cli, godotenv, aws-sdk-go-v2, s3, prometheus, gzhttp, go-embed, make, docker | Go web servers that serve the Bluesky web app (bskyweb) and the post embeds (embedr). |
|  | support | config |  | no | . | bundler | Gemfile |  | ruby | `[{"tool": "ruby", "version": "2.7.6", "declared_in": ".ruby-version"}]` | cocoapods | Gemfile that pins CocoaPods for the generated iOS project. |

## 7. Edges between modules

| kind | from | to | declared_in | via | at |
| --- | --- | --- | --- | --- | --- |
| dependency | bsky.app | @bsky.app/bottom-sheet | package.json:124 |  |  |
| dependency | bsky.app | @bsky.app/expo-background-notification-handler | package.json:125 |  |  |
| dependency | bsky.app | @bsky.app/expo-bluesky-gif-view | package.json:126 |  |  |
| dependency | bsky.app | @bsky.app/expo-bluesky-image-compressor | package.json:127 |  |  |
| dependency | bsky.app | @bsky.app/expo-bluesky-swiss-army | package.json:128 |  |  |
| dependency | bsky.app | @bsky.app/expo-emoji-picker | package.json:130 |  |  |
| dependency | bsky.app | @bsky.app/react-native-scroll-forwarder | package.json:136 |  |  |
| http | bsky.app | bskylink |  | POST /link, GET /redirect, GET /safelink/check, GET /:linkId on go.bsky.app | src/state/queries/shorten-link.ts:6 |
| http | bsky.app | bskyogcard |  | ogcard.cdn.bsky.app/start image URLs | src/lib/strings/starter-pack.ts:88 |
| build-dependency | bsky.app | github.com/bluesky-social/social-app/bskyweb |  | post-web-build.js copies the web export into bskyweb/static and writes bskyweb/templates/scripts.html, embedded with go:embed | scripts/post-web-build.js:8 |
| build-dependency | bskyembed | github.com/bluesky-social/social-app/bskyweb |  | post-embed-build.js copies the bskyembed build into bskyweb/embedr-static and bskyweb/embedr-templates | scripts/post-embed-build.js:10 |
| http | bskyembed | github.com/bluesky-social/social-app/bskyweb |  | the snippet opens an iframe on embed.bsky.app/embed/... | bskyembed/snippet/embed.ts:87 |
| http | github.com/bluesky-social/social-app/bskyweb | bskylink |  | link proxy middleware on /:linkId when LINK_HOST is set | bskyweb/cmd/bskyweb/server.go:424 |
| http | github.com/bluesky-social/social-app/bskyweb | bskyogcard |  | og:image URLs of starter packs and chat invites on OGCARD_HOST | bskyweb/cmd/bskyweb/server.go:810 |
| http | bsky.app | dev-env |  | Maestro flows ask the mock-server manager on localhost:1986 for a fresh network | __e2e__/setupServer.js:2 |

## 8. External services and projects

| name | type | declared_in | registry | used_by | note |
| --- | --- | --- | --- | --- | --- |
| Bluesky PDS | servizio o API | src/lib/constants.ts:11 | bluesky | src/state/session/session-core.ts::createSessionBundleAndLogin, src/state/session/create-account.ts::createSessionBundleAndCreateAccount, src/lib/api/index.ts::post, src/lib/notifications/notifications.ts::_registerPushToken, src/components/moderation/ReportDialog/action.ts, src/screens/Settings/components/ExportCarDialog.tsx::ExportCarDialog, src/screens/Settings/components/DeleteAccountDialog.tsx, dev-env/test-pds.ts::createServer |  |
| Bluesky AppView | servizio o API | src/env/common.ts:72, src/lib/constants.ts:13, bskyweb/cmd/bskyweb/main.go:59, bskyweb/cmd/embedr/main.go:40, bskyogcard/src/config.ts:41 | bluesky | src/features/followingV2/home/api/following.ts, src/state/queries/search-posts-v2.ts, bskyweb/cmd/bskyweb/server.go::WebPost, bskyweb/cmd/bskyweb/server.go::WebProfile, bskyweb/cmd/bskyweb/server.go::WebFeed, bskyweb/cmd/bskyweb/server.go::WebStarterPack, bskyweb/cmd/embedr/handlers.go::getBlueskyPost, bskyogcard/src/routes/starter-pack.tsx, bskyogcard/src/routes/avatar-bubbles.tsx, bskyembed/src/screens/post.tsx, bskyembed/src/screens/landing.tsx |  |
| Bluesky Chat | servizio o API | src/lib/constants.ts:17, src/env/common.ts:78, bskyweb/cmd/bskyweb/main.go:71, bskyogcard/src/config.ts:42 | bluesky | src/state/messages/convo/agent.ts::Convo, bskyweb/cmd/bskyweb/server.go::WebChatInvite, bskyogcard/src/routes/chat-invite.tsx |  |
| Bluesky video service | servizio o API | src/lib/constants.ts:212 | bluesky | src/lib/media/video/util.ts, src/lib/media/video/upload.ts::uploadVideo |  |
| Bluesky metrics API | servizio o API | src/env/common.ts:90, bskylink/src/config.ts:79 | bluesky | src/analytics/metrics/client.ts::MetricsClient, bskylink/src/metrics.ts::MetricsClient |  |
| Bluesky link metadata proxy | servizio o API | src/lib/constants.ts:124 | bluesky | src/lib/link-meta/link-meta.ts |  |
| Bluesky GIF proxy | servizio o API | src/lib/constants.ts:203 | bluesky | src/features/gifPicker/queries.ts |  |
| Bluesky workers | servizio o API | src/env/common.ts:139, src/env/common.ts:149, src/env/common.ts:159 | bluesky | src/geolocation/service.ts, src/features/liveEvents/context.tsx, src/state/appConfig.tsx | ip.bsky.app (geolocation), live-events and app-config Cloudflare-style workers |
| Bluesky update server | servizio o API | app.config.js:245, scripts/denisPublish.sh:34 | bluesky | app.config.js |  |
| GrowthBook | servizio o API | src/env/common.ts:96, bskyweb/cmd/bskyweb/main.go:45 |  | src/analytics/features/index.ts, bskyweb/cmd/bskyweb/feature_gates.go::refresh |  |
| Sentry | servizio o API | package.json:163, app.config.js:391 | sentry | src/logger/sentry/setup/index.ts, src/logger/sentry/setup/index.web.ts |  |
| Bitdrift | servizio o API | package.json:121, app.config.js:379 |  |  | declared and configured, never initialized under src at this commit |
| Ozone | servizio o API | bskylink/src/config.ts:76 | ozone | bskylink/src/cache/safelinkClient.ts::SafelinkClient |  |
| AWS S3 | servizio o API | bskyweb/cmd/bskyweb/main.go:139, .github/workflows/publish-web-statics.yml:109 | aws.s3 | bskyweb/cmd/bskyweb/remotefs.go, .github/workflows/publish-web-statics.yml |  |
| AWS RDS | database | bskylink/package.json:19 | aws.rds | bskylink/src/db/awsIamAuth.ts |  |
| Apple Push Notification service | servizio o API | package.json:221 | apple | src/lib/notifications/notifications.ts |  |
| Firebase Cloud Messaging | servizio o API | app.config.js:215, google-services.json.example | firebase.messaging | src/lib/notifications/notifications.ts |  |
| Cloudflare | servizio o API | bskyogcard/src/util.ts:33 | cloudflare | bskyogcard/src/util.ts |  |
| jsDelivr | servizio o API | bskyogcard/scripts/install-fonts.ts:8 |  | bskyogcard/scripts/install-fonts.ts | fonts downloaded at image build time |
| Crowdin | servizio o API | crowdin.yml:7, package.json:299 | crowdin | package.json, .github/workflows/nightly-update-source-languages.yaml |  |
| Expo.dev | servizio o API | eas.json, app.config.js:641 | expodev | .github/actions/eas-local-build/action.yml, .github/workflows/build-submit-ios.yml |  |
| App Store | servizio o API | .github/workflows/build-submit-ios.yml:286 | app-store | .github/workflows/build-submit-ios.yml |  |
| Google Play | servizio o API | .github/workflows/build-submit-android.yml:230 |  | .github/workflows/build-submit-android.yml |  |
| AWS Container Registry | servizio o API | .github/workflows/build-and-push-bskyweb-aws.yaml:15 | aws.ecr | .github/workflows/build-and-push-bskyweb-aws.yaml, .github/workflows/build-and-push-embedr-aws.yaml, .github/workflows/build-and-push-link-aws.yaml, .github/workflows/build-and-push-ogcard-aws.yaml |  |
| GitHub Container Registry | servizio o API | .github/workflows/build-and-push-bskyweb-ghcr.yaml:15 | github | .github/workflows/build-and-push-bskyweb-ghcr.yaml |  |
| Slack | servizio o API | .github/workflows/nightly-e2e.yml:502 | slack | .github/workflows/nightly-e2e.yml |  |
| PostgreSQL | database | bskylink/tests/infra/docker-compose.yaml, dev-env/dev-infra/docker-compose.yaml | postgresql | bskylink/src/db/index.ts, dev-env/test-pds.ts |  |
| Redis | database | dev-env/dev-infra/docker-compose.yaml | redis | dev-env/test-pds.ts |  |
|  | servizio o API | .github/workflows/lint.yml:1 | github.actions |  |  |

## 9. Entry points

### route

| module | method | path | handler | at | note | literal |
| --- | --- | --- | --- | --- | --- | --- |
| github.com/bluesky-social/social-app/bskyweb | GET | /ips-v4 | bskyweb/cmd/bskyweb/server.go::staticHandler | bskyweb/cmd/bskyweb/server.go:287 | only with BSKY_CANONICAL_INSTANCE |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /ips-v6 | bskyweb/cmd/bskyweb/server.go::staticHandler | bskyweb/cmd/bskyweb/server.go:288 | only with BSKY_CANONICAL_INSTANCE |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /security.txt | bskyweb/cmd/bskyweb/server.go | bskyweb/cmd/bskyweb/server.go:289 | redirect to /.well-known/security.txt |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /.well-known/* | bskyweb/cmd/bskyweb/server.go::staticHandler | bskyweb/cmd/bskyweb/server.go:292 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /robots.txt | bskyweb/cmd/bskyweb/server.go::robotsHandler | bskyweb/cmd/bskyweb/server.go:300 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /iframe/* | bskyweb/cmd/bskyweb/server.go::staticHandler | bskyweb/cmd/bskyweb/server.go:302 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /static/* | bskyweb/cmd/bskyweb/server.go::staticHandler | bskyweb/cmd/bskyweb/server.go:303 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | / | bskyweb/cmd/bskyweb/server.go::WebHome | bskyweb/cmd/bskyweb/server.go:325 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /download | bskyweb/cmd/bskyweb/server.go::Download | bskyweb/cmd/bskyweb/server.go:328 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /hashtag/:tag | bskyweb/cmd/bskyweb/server.go::WebGeneric | bskyweb/cmd/bskyweb/server.go:331 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /topic/:topic | bskyweb/cmd/bskyweb/server.go::WebGeneric | bskyweb/cmd/bskyweb/server.go:332 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /search | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:333 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /feeds | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:334 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /atmosphere | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:335 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /atmosphere/activity | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:336 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /notifications | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:337 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /notifications/settings | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:338 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /notifications/activity | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:339 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /lists | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:340 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /moderation | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:341 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /moderation/modlists | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:342 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /moderation/muted-accounts | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:343 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /moderation/blocked-accounts | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:344 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /moderation/verification-settings | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:345 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /settings | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:346 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /settings/language | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:347 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /settings/following-feed | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:349 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /settings/saved-feeds | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:350 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /settings/threads | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:351 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /settings/external-embeds | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:352 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /settings/accessibility | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:353 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /settings/appearance | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:354 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /settings/account | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:355 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /settings/automation-label | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:356 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /settings/privacy-and-security | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:357 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /settings/privacy-and-security/activity | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:358 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /settings/content-and-media | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:359 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /settings/interests | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:360 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /settings/about | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:361 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /settings/notifications | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:362 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /settings/notifications/activity | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:363 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /sys/debug | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:364 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /sys/debug-mod | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:365 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /sys/log | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:366 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /support | bskyweb/cmd/bskyweb/server.go::WebGeneric | bskyweb/cmd/bskyweb/server.go:367 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /support/privacy | bskyweb/cmd/bskyweb/server.go::WebGeneric | bskyweb/cmd/bskyweb/server.go:368 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /support/tos | bskyweb/cmd/bskyweb/server.go::WebGeneric | bskyweb/cmd/bskyweb/server.go:369 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /support/community-guidelines | bskyweb/cmd/bskyweb/server.go::WebGeneric | bskyweb/cmd/bskyweb/server.go:370 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /support/copyright | bskyweb/cmd/bskyweb/server.go::WebGeneric | bskyweb/cmd/bskyweb/server.go:371 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /intent/compose | bskyweb/cmd/bskyweb/server.go::WebGenericNoindexNofollow | bskyweb/cmd/bskyweb/server.go:372 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /intent/verify-email | bskyweb/cmd/bskyweb/server.go::WebGenericNoindexNofollow | bskyweb/cmd/bskyweb/server.go:373 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /intent/age-assurance | bskyweb/cmd/bskyweb/server.go::WebGenericNoindexNofollow | bskyweb/cmd/bskyweb/server.go:374 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /messages | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:375 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /messages/inbox | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:376 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /messages/:conversation | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:377 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /messages/:conversation/settings | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:378 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /messages/:conversation/requests | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:379 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /profile/:handleOrDID | bskyweb/cmd/bskyweb/server.go::WebProfile | bskyweb/cmd/bskyweb/server.go:382 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /profile/:handleOrDID/follows | bskyweb/cmd/bskyweb/server.go::WebGeneric | bskyweb/cmd/bskyweb/server.go:383 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /profile/:handleOrDID/followers | bskyweb/cmd/bskyweb/server.go::WebGeneric | bskyweb/cmd/bskyweb/server.go:384 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /profile/:handleOrDID/known-followers | bskyweb/cmd/bskyweb/server.go::WebGeneric | bskyweb/cmd/bskyweb/server.go:385 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /profile/:handleOrDID/search | bskyweb/cmd/bskyweb/server.go::WebGeneric | bskyweb/cmd/bskyweb/server.go:386 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /profile/:handleOrDID/lists/:rkey | bskyweb/cmd/bskyweb/server.go::WebGeneric | bskyweb/cmd/bskyweb/server.go:387 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /profile/:handleOrDID/feed/:rkey | bskyweb/cmd/bskyweb/server.go::WebFeed | bskyweb/cmd/bskyweb/server.go:388 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /profile/:handleOrDID/feed/:rkey/liked-by | bskyweb/cmd/bskyweb/server.go::WebGeneric | bskyweb/cmd/bskyweb/server.go:389 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /profile/:handleOrDID/labeler/liked-by | bskyweb/cmd/bskyweb/server.go::WebGeneric | bskyweb/cmd/bskyweb/server.go:390 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /profile/:ident/rss | bskyweb/cmd/bskyweb/server.go::WebProfileRSS | bskyweb/cmd/bskyweb/server.go:393 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /profile/:handleOrDID/post/:rkey | bskyweb/cmd/bskyweb/server.go::WebPost | bskyweb/cmd/bskyweb/server.go:396 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /profile/:handleOrDID/post/:rkey/liked-by | bskyweb/cmd/bskyweb/server.go::WebGeneric | bskyweb/cmd/bskyweb/server.go:397 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /profile/:handleOrDID/post/:rkey/reposted-by | bskyweb/cmd/bskyweb/server.go::WebGeneric | bskyweb/cmd/bskyweb/server.go:398 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /profile/:handleOrDID/post/:rkey/quotes | bskyweb/cmd/bskyweb/server.go::WebGeneric | bskyweb/cmd/bskyweb/server.go:399 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /starter-pack/:handleOrDID/:rkey | bskyweb/cmd/bskyweb/server.go::WebStarterPack | bskyweb/cmd/bskyweb/server.go:402 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /starter-pack-short/:code | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:403 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /start/:handleOrDID/:rkey | bskyweb/cmd/bskyweb/server.go::WebStarterPack | bskyweb/cmd/bskyweb/server.go:404 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /chat/:code | bskyweb/cmd/bskyweb/server.go::WebChatInvite | bskyweb/cmd/bskyweb/server.go:407 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /saved | bskyweb/cmd/bskyweb/server.go::WebGenericNoindex | bskyweb/cmd/bskyweb/server.go:410 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /ipcc | bskyweb/cmd/bskyweb/server.go::WebIpCC | bskyweb/cmd/bskyweb/server.go:413 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /sitemap/users.xml.gz | bskyweb/cmd/bskyweb/server.go::handleSitemapUsersIndex | bskyweb/cmd/bskyweb/server.go:416 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /sitemap/users/* | bskyweb/cmd/bskyweb/server.go::handleSitemapUsersSubpage | bskyweb/cmd/bskyweb/server.go:417 |  |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /:linkId | bskyweb/cmd/bskyweb/server.go::LinkProxyMiddleware | bskyweb/cmd/bskyweb/server.go:424 | an Echo group with a proxy middleware, only when LINK_HOST is set; the methods are those the middleware forwards |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /robots.txt | bskyweb/cmd/embedr/server.go::staticHandler | bskyweb/cmd/embedr/server.go:188 | embedr |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /ips-v4 | bskyweb/cmd/embedr/server.go::staticHandler | bskyweb/cmd/embedr/server.go:189 | embedr |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /ips-v6 | bskyweb/cmd/embedr/server.go::staticHandler | bskyweb/cmd/embedr/server.go:190 | embedr |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /.well-known/* | bskyweb/cmd/embedr/server.go::staticHandler | bskyweb/cmd/embedr/server.go:191 | embedr |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /security.txt | bskyweb/cmd/embedr/server.go | bskyweb/cmd/embedr/server.go:192 | embedr |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /static/* | bskyweb/cmd/embedr/server.go::staticHandler | bskyweb/cmd/embedr/server.go:195 | embedr |  |
| github.com/bluesky-social/social-app/bskyweb | GET | / | bskyweb/cmd/embedr/handlers.go::WebHome | bskyweb/cmd/embedr/server.go:212 | embedr |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /iframe-resize.js | bskyweb/cmd/embedr/server.go::staticHandler | bskyweb/cmd/embedr/server.go:213 | embedr |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /embed.js | bskyweb/cmd/embedr/server.go::staticHandler | bskyweb/cmd/embedr/server.go:214 | embedr |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /oembed | bskyweb/cmd/embedr/handlers.go::WebOEmbed | bskyweb/cmd/embedr/server.go:215 | embedr |  |
| github.com/bluesky-social/social-app/bskyweb | GET | /embed/:did/app.bsky.feed.post/:rkey | bskyweb/cmd/embedr/handlers.go::WebPostEmbed | bskyweb/cmd/embedr/server.go:216 | embedr |  |
| bskylink | GET | /_health | bskylink/src/routes/health.ts | bskylink/src/routes/health.ts:9 |  |  |
| bskylink | GET | /.well-known/apple-app-site-association | bskylink/src/routes/siteAssociation.ts | bskylink/src/routes/siteAssociation.ts:6 |  |  |
| bskylink | GET | /redirect | bskylink/src/routes/redirect.ts | bskylink/src/routes/redirect.ts:27 |  |  |
| bskylink | POST | /link | bskylink/src/routes/createShortLink.ts | bskylink/src/routes/createShortLink.ts:13 |  |  |
| bskylink | GET | /safelink/check | bskylink/src/routes/safelinkCheck.ts | bskylink/src/routes/safelinkCheck.ts:13 |  |  |
| bskylink | GET | / | bskylink/src/routes/root.ts | bskylink/src/routes/root.ts:8 |  |  |
| bskylink | GET | /:linkId | bskylink/src/routes/shortLink.ts | bskylink/src/routes/shortLink.ts:11 |  |  |
| bskylink | GET | /_dev/link-warning | bskylink/src/routes/preview.ts | bskylink/src/routes/preview.ts:9 | only in the dev:preview server of src/preview.ts |  |
| bskyogcard | GET | /_health | bskyogcard/src/routes/health.ts | bskyogcard/src/routes/health.ts:8 |  |  |
| bskyogcard | GET | /start/:actor/:rkey | bskyogcard/src/routes/starter-pack.tsx | bskyogcard/src/routes/starter-pack.tsx:30 |  |  |
| bskyogcard | GET | /chat-invite/:code | bskyogcard/src/routes/chat-invite.tsx | bskyogcard/src/routes/chat-invite.tsx:25 |  |  |
| bskyogcard | GET | /avatar-bubbles | bskyogcard/src/routes/avatar-bubbles.tsx | bskyogcard/src/routes/avatar-bubbles.tsx:20 |  |  |
| dev-env | POST | / | dev-env/mock-server.ts | dev-env/mock-server.ts:9 | the manager on port 1986 answers every POST; the query (users, invite, newposts) chooses the action | req.url |

### page

| module | path | screen | at |
| --- | --- | --- | --- |
| bsky.app | / | Home | src/routes.ts:10 |
| bsky.app | /download | Home | src/routes.ts:10 |
| bsky.app | /search | Search | src/routes.ts:11 |
| bsky.app | /atmosphere | Atmosphere | src/routes.ts:12 |
| bsky.app | /atmosphere/activity | AtmosphereActivityList | src/routes.ts:13 |
| bsky.app | /feeds | Feeds | src/routes.ts:14 |
| bsky.app | /notifications | Notifications | src/routes.ts:15 |
| bsky.app | /notifications/activity | NotificationsActivityList | src/routes.ts:16 |
| bsky.app | /notifications/settings | LegacyNotificationSettings | src/routes.ts:17 |
| bsky.app | /settings | Settings | src/routes.ts:18 |
| bsky.app | /lists | Lists | src/routes.ts:19 |
| bsky.app | /moderation | Moderation | src/routes.ts:21 |
| bsky.app | /moderation/inbox | ModerationInbox | src/routes.ts:22 |
| bsky.app | /moderation/inbox/settings | ModerationInboxSettings | src/routes.ts:23 |
| bsky.app | /moderation/inbox/report/:moderationService/:id | ModerationInboxReportDetails | src/routes.ts:25 |
| bsky.app | /moderation/inbox/notice/details | ModerationInboxNoticeDetails | src/routes.ts:26 |
| bsky.app | /moderation/modlists | ModerationModlists | src/routes.ts:27 |
| bsky.app | /moderation/muted-accounts | ModerationMutedAccounts | src/routes.ts:28 |
| bsky.app | /moderation/blocked-accounts | ModerationBlockedAccounts | src/routes.ts:29 |
| bsky.app | /moderation/interaction-settings | ModerationInteractionSettings | src/routes.ts:30 |
| bsky.app | /moderation/verification-settings | ModerationVerificationSettings | src/routes.ts:31 |
| bsky.app | /profile/:name | Profile | src/routes.ts:33 |
| bsky.app | /profile/:name/rss | Profile | src/routes.ts:33 |
| bsky.app | /profile/:name/followers | ProfileFollowers | src/routes.ts:34 |
| bsky.app | /profile/:name/follows | ProfileFollows | src/routes.ts:35 |
| bsky.app | /profile/:name/known-followers | ProfileKnownFollowers | src/routes.ts:36 |
| bsky.app | /profile/:name/search | ProfileSearch | src/routes.ts:37 |
| bsky.app | /profile/:name/lists/:rkey | ProfileList | src/routes.ts:38 |
| bsky.app | /profile/:name/post/:rkey | PostThread | src/routes.ts:39 |
| bsky.app | /profile/:name/post/:rkey/liked-by | PostLikedBy | src/routes.ts:40 |
| bsky.app | /profile/:name/post/:rkey/reposted-by | PostRepostedBy | src/routes.ts:41 |
| bsky.app | /profile/:name/post/:rkey/quotes | PostQuotes | src/routes.ts:42 |
| bsky.app | /profile/:name/feed/:rkey | CustomFeed | src/routes.ts:43 |
| bsky.app | /profile/:name/feed/:rkey/liked-by | CustomFeedLikedBy | src/routes.ts:44 |
| bsky.app | /profile/:name/labeler/liked-by | ProfileLabelerLikedBy | src/routes.ts:45 |
| bsky.app | /sys/debug | Debug | src/routes.ts:47 |
| bsky.app | /sys/debug-mod | DebugMod | src/routes.ts:48 |
| bsky.app | /sys/log | Log | src/routes.ts:49 |
| bsky.app | /invite/scan | InviteScanner | src/routes.ts:51 |
| bsky.app | /settings/language | LanguageSettings | src/routes.ts:53 |
| bsky.app | /settings/app-passwords | AppPasswords | src/routes.ts:54 |
| bsky.app | /settings/following-feed | PreferencesFollowingFeed | src/routes.ts:55 |
| bsky.app | /settings/threads | PreferencesThreads | src/routes.ts:56 |
| bsky.app | /settings/external-embeds | PreferencesExternalEmbeds | src/routes.ts:57 |
| bsky.app | /settings/accessibility | AccessibilitySettings | src/routes.ts:58 |
| bsky.app | /settings/appearance | AppearanceSettings | src/routes.ts:59 |
| bsky.app | /settings/beta-features | BetaFeaturesSettings | src/routes.ts:60 |
| bsky.app | /settings/saved-feeds | SavedFeeds | src/routes.ts:61 |
| bsky.app | /settings/account | AccountSettings | src/routes.ts:62 |
| bsky.app | /settings/automation-label | AutomationLabelSettings | src/routes.ts:63 |
| bsky.app | /settings/privacy-and-security | PrivacyAndSecuritySettings | src/routes.ts:64 |
| bsky.app | /settings/privacy-and-security/activity | ActivityPrivacySettings | src/routes.ts:65 |
| bsky.app | /settings/content-and-media | ContentAndMediaSettings | src/routes.ts:66 |
| bsky.app | /settings/interests | InterestsSettings | src/routes.ts:67 |
| bsky.app | /settings/about | AboutSettings | src/routes.ts:68 |
| bsky.app | /settings/app-icon | AppIconSettings | src/routes.ts:69 |
| bsky.app | /settings/notifications | NotificationSettings | src/routes.ts:70 |
| bsky.app | /settings/notifications/activity | ActivityNotificationSettings | src/routes.ts:71 |
| bsky.app | /settings/find-contacts | FindContactsSettings | src/routes.ts:72 |
| bsky.app | /support | Support | src/routes.ts:74 |
| bsky.app | /support/privacy | PrivacyPolicy | src/routes.ts:75 |
| bsky.app | /support/tos | TermsOfService | src/routes.ts:76 |
| bsky.app | /support/community-guidelines | CommunityGuidelines | src/routes.ts:77 |
| bsky.app | /support/copyright | CopyrightPolicy | src/routes.ts:78 |
| bsky.app | /hashtag/:tag | Hashtag | src/routes.ts:80 |
| bsky.app | /topic/:topic | Topic | src/routes.ts:81 |
| bsky.app | /messages | Messages | src/routes.ts:83 |
| bsky.app | /messages/settings | MessagesSettings | src/routes.ts:84 |
| bsky.app | /messages/inbox | MessagesInbox | src/routes.ts:85 |
| bsky.app | /messages/:conversation | MessagesConversation | src/routes.ts:86 |
| bsky.app | /messages/:conversation/settings | MessagesConversationSettings | src/routes.ts:87 |
| bsky.app | /messages/:conversation/requests | MessagesJoinRequests | src/routes.ts:88 |
| bsky.app | /start/:name/:rkey | Start | src/routes.ts:90 |
| bsky.app | /starter-pack/edit/:rkey | StarterPackEdit | src/routes.ts:91 |
| bsky.app | /starter-pack/:name/:rkey | StarterPack | src/routes.ts:92 |
| bsky.app | /starter-pack-short/:code | StarterPackShort | src/routes.ts:93 |
| bsky.app | /starter-pack/create | StarterPackWizard | src/routes.ts:94 |
| bsky.app | /video-feed | VideoFeed | src/routes.ts:95 |
| bsky.app | /saved | Bookmarks | src/routes.ts:96 |
| bsky.app | /find-contacts | FindContactsFlow | src/routes.ts:97 |
| bskyembed | / | landing | bskyembed/vite.config.ts:53 |
| bskyembed | /embed/* | post | bskyembed/vite.config.ts:54 |

### main

| module | what | at |
| --- | --- | --- |
| bsky.app | native entry: registerRootComponent(App) | index.ts:18 |
| bsky.app | web entry | index.web.ts |
| github.com/bluesky-social/social-app/bskyweb | bskyweb serve | bskyweb/cmd/bskyweb/main.go:19 |
| github.com/bluesky-social/social-app/bskyweb | embedr serve | bskyweb/cmd/embedr/main.go:19 |
| bskylink | link service: migrations, safelink client, HTTP server | bskylink/src/bin.ts:10 |
| bskylink | dev-only preview server of the warning page | bskylink/src/preview.ts |
| bskyogcard | card service, optionally as a cluster of workers | bskyogcard/src/bin.ts:10 |
| bskyembed | embed.js snippet loaded by third-party pages | bskyembed/snippet/embed.ts |
| dev-env | mock-server manager on port 1986 | dev-env/mock-server.ts:539 |

### scheduled

| module | what | at |
| --- | --- | --- |
| bskylink | safelink event fetch, rescheduled with setTimeout | bskylink/src/cache/safelinkClient.ts:270 |
| bskylink | metrics batch flush every 10 s | bskylink/src/metrics.ts:55 |
| github.com/bluesky-social/social-app/bskyweb | feature gate cache refresh loop | bskyweb/cmd/bskyweb/server.go:185 |
| bsky.app | metrics batch flush | src/analytics/metrics/client.ts:103 |
|  | nightly Maestro e2e at 04:00 UTC | .github/workflows/nightly-e2e.yml:6 |
|  | nightly upload of the English catalogue at 02:00 UTC | .github/workflows/nightly-update-source-languages.yaml:4 |

### event

| module | what | at |
| --- | --- | --- |
| bsky.app | push token change listener | src/lib/notifications/notifications.ts:221 |
| bsky.app | feature gate bootstrap read from the page | src/analytics/features/bootstrap/index.web.ts:34 |

### test

| module | what | runner | at |
| --- | --- | --- | --- |
| bsky.app | unit and component tests in __tests__, src and plugins | jest | package.json:70 |
| bsky.app | icon generator tests | node --test | package.json:113 |
| bsky.app | end-to-end flows in __e2e__ | maestro | package.json:89 |
| github.com/bluesky-social/social-app/bskyweb | Go tests of bskyweb and embedr | go test | bskyweb/Makefile:21 |
| bskylink | unit tests and Postgres e2e tests | node --test | bskylink/package.json:9 |
| bskyogcard | cluster and worker metrics tests | node --test | bskyogcard/package.json:15 |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| bskylink | POST | /link | src/state/queries/shorten-link.ts:6 | bskylink/src/routes/createShortLink.ts |
| bskylink | GET | /redirect | src/lib/strings/url-helpers.ts:415 | bskylink/src/routes/redirect.ts |
| bskylink | GET | /safelink/check | src/features/profileLinks/safelink.ts:15 | bskylink/src/routes/safelinkCheck.ts |
| bskylink | GET | /:linkId | src/lib/link-meta/resolve-short-link.ts:8 | bskylink/src/routes/shortLink.ts |
| bskylink | GET | /:linkId | bskyweb/cmd/bskyweb/server.go:424 | bskylink/src/routes/shortLink.ts |
| bskyogcard | GET | /start/:actor/:rkey | bskyweb/cmd/bskyweb/server.go:810 | bskyogcard/src/routes/starter-pack.tsx |
| bskyogcard | GET | /start/:actor/:rkey | src/lib/strings/starter-pack.ts:88 | bskyogcard/src/routes/starter-pack.tsx |
| bskyogcard | GET | /chat-invite/:code | bskyweb/cmd/bskyweb/server.go:848 | bskyogcard/src/routes/chat-invite.tsx |
| github.com/bluesky-social/social-app/bskyweb | GET | /embed/:did/app.bsky.feed.post/:rkey | bskyembed/snippet/embed.ts:87 | bskyweb/cmd/embedr/handlers.go::WebPostEmbed |
| github.com/bluesky-social/social-app/bskyweb | GET | /oembed | bskyweb/templates/post.html:70 | bskyweb/cmd/embedr/handlers.go::WebOEmbed |
| dev-env | POST | / | __e2e__/setupServer.js:2 | dev-env/mock-server.ts |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| bluesky | PDS login (com.atproto.server.createSession) | src/state/session/session-core.ts:369 |
| bluesky | PDS session resume | src/state/session/session-core.ts:307 |
| bluesky | PDS createAccount | src/state/session/create-account.ts:68 |
| bluesky | PDS com.atproto.repo.applyWrites of the post records | src/lib/api/index.ts:183 |
| bluesky | PDS uploadBlob of images | src/lib/api/index.ts:346 |
| bluesky | AppView app.bsky.feed.getTimeline through the PDS proxy | src/features/followingV2/home/api/following.ts:14 |
| bluesky | AppView searchPostsV2 | src/state/queries/search-posts-v2.ts:90 |
| bluesky | Chat chat.bsky.convo.sendMessage | src/state/messages/convo/agent.ts:1311 |
| bluesky | video service client (video.bsky.app) | src/lib/media/video/util.ts:38 |
| bluesky | app.bsky.notification.registerPush | src/lib/notifications/notifications.ts:65 |
| apple | device push token (APNs on iOS, FCM on Android) | src/lib/notifications/notifications.ts:124 |
| bluesky | com.atproto.moderation.createReport to a labeler | src/components/moderation/ReportDialog/action.ts:160 |
| bluesky | com.atproto.sync.getRepo (CAR export) | src/screens/Settings/components/ExportCarDialog.tsx:37 |
| bluesky | com.atproto.server.deleteAccount | src/screens/Settings/components/DeleteAccountDialog.tsx:129 |
| bluesky | events.bsky.app/t metrics batch | src/analytics/metrics/client.ts:103 |
| GrowthBook | feature payload through events.bsky.app/gb | src/analytics/features/index.ts:42 |
| sentry | Sentry SDK init (native) | src/logger/sentry/setup/index.ts:7 |
| sentry | Sentry SDK init (web) | src/logger/sentry/setup/index.web.ts:16 |
| bluesky | cardyb.bsky.app link metadata | src/lib/link-meta/link-meta.ts:99 |
| bluesky | gifs.bsky.app Klipy proxy search and featured | src/features/gifPicker/queries.ts:77 |
| bluesky | ip.bsky.app geolocation | src/geolocation/service.ts:32 |
| bluesky | live-events worker config | src/features/liveEvents/context.tsx:27 |
| bluesky | app-config worker | src/state/appConfig.tsx:35 |
| bluesky | public.api.bsky.app health check | src/lib/react-query.tsx:38 |
| bsky.link | go.bsky.app safelink check (own service) | src/features/profileLinks/safelink.ts:15 |
| bluesky | AppView getPostThread | bskyweb/cmd/bskyweb/server.go:674 |
| bluesky | AppView getPosts of the thread root | bskyweb/cmd/bskyweb/server.go:753 |
| bluesky | AppView getStarterPack | bskyweb/cmd/bskyweb/server.go:794 |
| bluesky | Chat group.getJoinLinkPreviews | bskyweb/cmd/bskyweb/server.go:835 |
| bluesky | AppView getProfile | bskyweb/cmd/bskyweb/server.go:896 |
| bluesky | AppView getAuthorFeed | bskyweb/cmd/bskyweb/server.go:924 |
| bluesky | AppView getFeedGenerator | bskyweb/cmd/bskyweb/server.go:992 |
| bluesky | AppView sitemap pages | bskyweb/cmd/bskyweb/server.go:1070 |
| aws.s3 | GetObject of the published web build | bskyweb/cmd/bskyweb/remotefs.go:143 |
| GrowthBook | GET /api/features/<client key> | bskyweb/cmd/bskyweb/feature_gates.go:48 |
| bluesky | AppView getPostThread for the embed | bskyweb/cmd/embedr/handlers.go:25 |
| ozone | tools.ozone.safelink.queryEvents | bskylink/src/cache/safelinkClient.ts:299 |
| bluesky | metrics batch to LINK_METRICS_API_HOST | bskylink/src/metrics.ts:118 |
| aws.rds | RDS IAM auth token signer | bskylink/src/db/awsIamAuth.ts:7 |
| bluesky | AppView getStarterPack | bskyogcard/src/routes/starter-pack.tsx:37 |
| bluesky | AppView getProfiles | bskyogcard/src/routes/avatar-bubbles.tsx:33 |
| bluesky | Chat group.getJoinLinkPreviews | bskyogcard/src/routes/chat-invite.tsx:31 |
| cloudflare | Twemoji SVG from cdnjs | bskyogcard/src/util.ts:14 |
| jsDelivr | Noto fonts download at build time | bskyogcard/scripts/install-fonts.ts:22 |
| bluesky | public AppView getPosts | bskyembed/src/screens/post.tsx:45 |
| bluesky | public AppView getPosts | bskyembed/src/screens/landing.tsx:94 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| link-db/link | postgres table | bskylink/src/db/schema.ts:10, bskylink/src/db/migrations/001-init.ts | entità | bskylink/src/routes/createShortLink.ts:57 | bskylink/src/routes/createShortLink.ts:70, bskylink/src/routes/shortLink.ts:21 |
| link-db/safelink_rule | postgres table | bskylink/src/db/schema.ts:20, bskylink/src/db/migrations/002-safelink.ts | entità | bskylink/src/cache/safelinkClient.ts:164, bskylink/src/cache/safelinkClient.ts:206 | bskylink/src/cache/safelinkClient.ts:139 |
| link-db/safelink_cursor | postgres table | bskylink/src/db/schema.ts:29, bskylink/src/db/migrations/002-safelink.ts | entità | bskylink/src/cache/safelinkClient.ts:387 | bskylink/src/cache/safelinkClient.ts:374 |
| device/BSKY_STORAGE | AsyncStorage key on native, localStorage key on the web | src/state/persisted/index.ts:17, src/state/persisted/schema.ts | filesystem | src/state/persisted/index.ts:80, src/state/persisted/index.web.ts:163, src/state/session/index.tsx:121 | src/state/persisted/index.ts:92, src/state/session/index.tsx:89 |
| device/bsky_device | MMKV store | src/storage/index.ts:150, src/storage/schema.ts | filesystem | src/storage/index.ts:31 | src/storage/index.ts:41 |
| device/bsky_account | MMKV store scoped by account | src/storage/index.ts:155, src/storage/schema.ts | filesystem | src/storage/index.ts:31 | src/storage/index.ts:41 |
| s3/bsky-app-web-statics-prod | S3 bucket of web builds by commit SHA | bskyweb/cmd/bskyweb/main.go:139 | filesystem | .github/workflows/publish-web-statics.yml:111 | bskyweb/cmd/bskyweb/remotefs.go:143 |
| page/bsky-app-config | JSON script element in the HTML page | bskyweb/templates/base.html:121 | funzionalità | bskyweb/cmd/bskyweb/feature_gates.go:135 | src/analytics/features/bootstrap/index.web.ts:34 |

## 13. Configuration

| declared_in | key | reads | default | secret | required |
| --- | --- | --- | --- | --- | --- |
| .env.example:2, eas.json:21, Dockerfile:32 | EXPO_PUBLIC_ENV | src/env/common.ts:16, app.config.js:22 |  |  |  |
| .env.example:5, Dockerfile:34 | EXPO_PUBLIC_RELEASE_VERSION | src/env/common.ts:11 |  |  |  |
| .env.example:8, Dockerfile:37 | EXPO_PUBLIC_BUNDLE_IDENTIFIER | src/env/common.ts:45 |  |  |  |
| .env.example:11 | EXPO_PUBLIC_BUNDLE_DATE | src/env/common.ts:53 |  |  |  |
| .env.example:14 | EXPO_PUBLIC_LOG_LEVEL | src/env/common.ts:60 | info |  |  |
| .env.example:17 | EXPO_PUBLIC_LOG_DEBUG | src/env/common.ts:66 |  |  |  |
| .env.example:20 | EXPO_PUBLIC_BLUESKY_PROXY_DID | src/env/common.ts:72 | did:web:api.bsky.app |  |  |
| .env.example:23 | EXPO_PUBLIC_CHAT_PROXY_DID | src/env/common.ts:78 | did:web:api.bsky.chat |  |  |
| .env.example:26 | EXPO_PUBLIC_MOD_PROXY_DID | src/env/common.ts:84 |  |  |  |
| .env.example:29 | EXPO_PUBLIC_DEV_ENV_APPVIEW_URL | src/lib/constants.ts:255 | http://localhost:2584 |  |  |
| .env.example:38 | EXPO_PUBLIC_METRICS_API_HOST | src/env/common.ts:90 | https://events.bsky.app |  |  |
| .env.example:41 | EXPO_PUBLIC_GROWTHBOOK_API_HOST | src/env/common.ts:96, bskyweb/cmd/bskyweb/main.go:46 |  |  |  |
| .env.example:42 | EXPO_PUBLIC_GROWTHBOOK_CLIENT_KEY | src/env/common.ts:102, bskyweb/cmd/bskyweb/main.go:52 |  | yes |  |
| .env.example:45, Dockerfile:44 | EXPO_PUBLIC_SENTRY_DSN | src/env/common.ts:107 |  | yes |  |
| .env.example:48 | EXPO_PUBLIC_BITDRIFT_API_KEY | src/env/common.ts:123 |  | yes |  |
|  | EXPO_PUBLIC_GCP_PROJECT_ID | src/env/common.ts:130 |  |  |  |
| .env.example:51 | GEOLOCATION_DEV_URL | src/env/common.ts:138 |  |  |  |
| .env.example:54 | LIVE_EVENTS_DEV_URL | src/env/common.ts:148 |  |  |  |
| .env.example:57 | APP_CONFIG_DEV_URL | src/env/common.ts:158 |  |  |  |
|  | EAS_BUILD_PLATFORM | app.config.js:20 |  |  |  |
|  | DISABLE_UPDATES | app.config.js:46 |  |  |  |
| Dockerfile:42 | SENTRY_AUTH_TOKEN | app.config.js:48 |  | yes |  |
|  | EXPO_APPLE_TEAM_ID | app.config.js:79 |  |  |  |
| package.json:56 | BSKY_PROFILE | metro.config.ts:29 |  |  |  |
| package.json:86 | RN_SRC_EXT | metro.config.ts:18 |  |  |  |
| Dockerfile:62 | SENTRY_RELEASE | scripts/post-web-build.js:177 |  |  |  |
| Dockerfile:63 | SENTRY_DIST | scripts/post-web-build.js:196 |  |  |  |
|  | HTTP_ADDRESS | bskyweb/cmd/bskyweb/main.go:78, bskyweb/cmd/embedr/main.go:47 | :8100 |  |  |
|  | METRICS_HTTP_ADDRESS | bskyweb/cmd/bskyweb/main.go:85, bskyweb/cmd/embedr/main.go:54 | :9090 |  |  |
| bskyweb/example.dev.env:2, bskyweb/example.env:2 | ATP_APPVIEW_HOST | bskyweb/cmd/bskyweb/main.go:59, bskyweb/cmd/embedr/main.go:40 | http://localhost:2584 (bskyweb), https://public.api.bsky.app (embedr) |  |  |
| bskyweb/example.dev.env:1, bskyweb/Makefile:46 | GOLOG_LOG_LEVEL | bskyweb/Makefile:46 |  |  |  |
|  | OGCARD_HOST | bskyweb/cmd/bskyweb/main.go:65 |  |  |  |
|  | CHAT_HOST | bskyweb/cmd/bskyweb/main.go:71 |  |  |  |
|  | LINK_HOST | bskyweb/cmd/bskyweb/main.go:92 |  |  |  |
|  | IPCC_HOST | bskyweb/cmd/bskyweb/main.go:98 | https://localhost:8730 |  |  |
|  | DEBUG | bskyweb/cmd/bskyweb/main.go:105, bskyweb/cmd/embedr/main.go:61 |  |  |  |
|  | BASIC_AUTH_PASSWORD | bskyweb/cmd/bskyweb/main.go:112 |  | yes |  |
|  | CORS_ALLOWED_ORIGINS | bskyweb/cmd/bskyweb/main.go:119 |  |  |  |
|  | STATIC_CDN_HOST | bskyweb/cmd/bskyweb/main.go:126 |  |  |  |
|  | BSKY_APP_VERSION | bskyweb/cmd/bskyweb/main.go:133 |  |  |  |
|  | BSKY_APP_STATICS_BUCKET | bskyweb/cmd/bskyweb/main.go:140 | bsky-app-web-statics-prod |  |  |
|  | BSKY_APP_STATICS_REGION | bskyweb/cmd/bskyweb/main.go:147 | us-east-2 |  |  |
|  | BSKY_CANONICAL_INSTANCE | bskyweb/cmd/bskyweb/main.go:154 |  |  |  |
|  | ROBOTS_DISALLOW_ALL | bskyweb/cmd/bskyweb/main.go:161 |  |  |  |
|  | FEATURE_GATE_BOOTSTRAP | bskyweb/cmd/bskyweb/main.go:40 | true |  |  |
|  | GROWTHBOOK_API_HOST | bskyweb/cmd/bskyweb/main.go:46 | https://events.bsky.app/gb |  |  |
|  | GROWTHBOOK_CLIENT_KEY | bskyweb/cmd/bskyweb/main.go:52 |  | yes |  |
| Dockerfile.bskylink:35 | LINK_PORT | bskylink/src/config.ts:61 | 3000 |  |  |
| Dockerfile.bskylink:36 | LINK_METRICS_PORT | bskylink/src/config.ts:62 | 9090 |  |  |
|  | LINK_VERSION | bskylink/src/config.ts:63 |  |  |  |
|  | LINK_HOSTNAMES | bskylink/src/config.ts:64 |  |  |  |
|  | LINK_APP_HOSTNAME | bskylink/src/config.ts:65 | bsky.app |  |  |
|  | LINK_DB_POSTGRES_URL | bskylink/src/config.ts:66 |  |  | yes |
|  | LINK_DB_POSTGRES_MIGRATION_URL | bskylink/src/config.ts:67 |  |  |  |
|  | LINK_DB_POSTGRES_SCHEMA | bskylink/src/config.ts:68 |  |  |  |
|  | LINK_DB_POSTGRES_POOL_SIZE | bskylink/src/config.ts:69 | 10 |  |  |
|  | LINK_DB_POSTGRES_POOL_MAX_USES | bskylink/src/config.ts:70 |  |  |  |
|  | LINK_DB_POSTGRES_POOL_IDLE_TIMEOUT_MS | bskylink/src/config.ts:72 | 10000 |  |  |
|  | LINK_DB_POSTGRES_AWS_IAM_AUTH | bskylink/src/config.ts:74 |  |  |  |
|  | LINK_SAFELINK_ENABLED | bskylink/src/config.ts:75 | false |  |  |
|  | LINK_SAFELINK_PDS_URL | bskylink/src/config.ts:76 |  |  |  |
|  | LINK_SAFELINK_AGENT_IDENTIFIER | bskylink/src/config.ts:77 |  |  |  |
|  | LINK_SAFELINK_AGENT_PASS | bskylink/src/config.ts:78 |  | yes |  |
|  | LINK_METRICS_API_HOST | bskylink/src/config.ts:79 |  |  |  |
| Dockerfile.bskyogcard:35 | CARD_PORT | bskyogcard/src/config.ts:27 | 3000 |  |  |
| Dockerfile.bskyogcard:36 | CARD_METRICS_PORT | bskyogcard/src/config.ts:28 | 3001 |  |  |
|  | CARD_VERSION | bskyogcard/src/config.ts:29 |  |  |  |
|  | CARD_APPVIEW_URL | bskyogcard/src/config.ts:30 | https://api.bsky.app |  |  |
|  | CARD_CHAT_URL | bskyogcard/src/config.ts:31 | https://api.bsky.chat |  |  |
|  | CARD_ORIGIN_VERIFY | bskyogcard/src/config.ts:32 |  | yes |  |
|  | CARD_CLUSTER_WORKER_COUNT | bskyogcard/src/bin.ts:12 |  |  |  |
|  | CARD_WORKER_SLOT | bskyogcard/src/bin.ts:26 |  |  |  |
| bskyogcard/package.json:16 | LOG_ENABLED | bskyogcard/package.json:16 |  |  |  |
| bskyogcard/package.json:16 | LOG_LEVEL | bskyogcard/package.json:16 |  |  |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | also_in | needs | in_daodan | shell | env | runner | scope | evidence | targets | before | interactive | surface | note | port | port_in | ports |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | bsky.app |  |  | . | pnpm, install, --frozen-lockfile | ci | dichiarato | .github/workflows/lint.yml:96 | pnpm install --frozen-lockfile | Installs the root dependencies; postinstall then generates the lexicons and compiles the translations. | .github/workflows/lint.yml:144, .github/workflows/icons.yml:55, .github/workflows/publish-web-statics.yml:66, .github/actions/setup-expo-project/action.yml:40 | `{"tools": [{"name": "pnpm", "at": ".github/workflows/lint.yml:89"}, {"name": "node", "at": ".github/workflows/lint.yml:93"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bsky.app |  |  | . | pnpm, lexicons:generate, &&, pnpm, intl:compile-if-needed | project | dichiarato | package.json:51 | "postinstall": "pnpm lexicons:generate && pnpm intl:compile-if-needed" | postinstall: generates src/lexicons and compiles the catalogues if they are missing. |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bsky.app |  |  | . | lex, build, --clear, --index-file, --import-ext, '' | project | dichiarato | package.json:77 | "lexicons:generate": "lex build --clear --index-file --import-ext ''" | Generates the TypeScript lexicon schemas of src/lexicons from lexicons/. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bsky.app |  |  | . | pnpm, intl:build | ci | dichiarato | .github/workflows/lint.yml:98 | run: pnpm intl:build | Extracts and compiles the translation catalogues. | .github/workflows/lint.yml:146 |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bsky.app |  |  | . | pnpm, intl:extract:all, &&, pnpm, intl:compile | project | dichiarato | package.json:95 | "intl:build": "pnpm intl:extract:all && pnpm intl:compile" | Extracts the strings of every locale and compiles them. |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bsky.app |  |  | . | lingui, compile | project | dichiarato | package.json:98 | "intl:compile": "lingui compile" | Compiles the .po catalogues into src/locale/locales/*/messages.ts. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bsky.app |  |  | . | expo, prebuild, --clean | project | dichiarato | package.json:52 | EXPO_NO_GIT_STATUS=1 expo prebuild --clean | Generates the ios/ and android/ native projects from app.config.js and the config plugins. |  |  | not measured |  | `{"EXPO_NO_GIT_STATUS": "1"}` |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bsky.app |  |  | . | node, ./scripts/icons/generate.mts | project | dichiarato | package.json:111 | "icons:generate": "node ./scripts/icons/generate.mts" | Regenerates the icon components and the icon fonts from assets/icons. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | bsky.app |  |  | . | jest, --forceExit, --testTimeout=20000, --bail | project | dichiarato | package.json:70 | NODE_ENV=test jest --forceExit --testTimeout=20000 --bail | Runs the Jest unit and component tests of src, __tests__, modules and plugins. |  | `{"commands": [{"name": "pnpm lexicons:generate", "at": "package.json:77"}, {"name": "pnpm intl:compile", "at": "package.json:98"}]}` | not measured |  | `{"NODE_ENV": "test"}` | jest | unit | jest/jestSetup.js | @bsky.app/bottom-sheet |  |  |  |  |  |  |  |
| tests | bsky.app |  |  | . | pnpm, test, --forceExit, --shard=${{ matrix.shard }}/${{ strategy.job-total }} | ci | dichiarato | .github/workflows/lint.yml:149 | pnpm test --forceExit --shard= | The Jest suite in four CI shards. |  |  | not measured | yes | `{"NODE_ENV": "test"}` | jest | unit |  |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/lint.yml:144"}, {"root": ".", "argv": ["pnpm", "intl:build"], "declared_in": ".github/workflows/lint.yml:146"}]` |  |  |  |  |  |  |
| tests | bsky.app |  |  | . | jest, --ci, --forceExit, --reporters=default, --reporters=jest-junit | project | dichiarato | package.json:72 | jest --ci --forceExit | The Jest suite with a JUnit report. |  |  | not measured |  | `{"NODE_ENV": "test"}` | jest | unit |  |  |  |  |  |  |  |  |  |
| tests | bsky.app |  |  | . | jest, --watchAll | project | dichiarato | package.json:71 | NODE_ENV=test jest --watchAll | The Jest suite in watch mode. |  |  | not measured |  | `{"NODE_ENV": "test"}` | jest | unit |  |  |  | yes |  |  |  |  |  |
| tests | bsky.app |  |  | . | jest, --coverage | project | dichiarato | package.json:73 | NODE_ENV=test jest --coverage | The Jest suite with a coverage report. |  |  | not measured |  | `{"NODE_ENV": "test"}` | jest | unit |  |  |  |  |  |  |  |  |  |
| tests | bsky.app |  |  | . | node, --test, ./scripts/icons/lib.test.mts | project | dichiarato | package.json:113 | node --test ./scripts/icons/lib.test.mts | Tests of the icon generator. |  |  | not measured |  |  | node --test | unit |  |  |  |  |  |  |  |  |  |
| tests | bsky.app | App |  | . | maestro, test | project | dichiarato | package.json:89 | "e2e:run": "maestro test" | Runs the Maestro flows of __e2e__ against a development build on a simulator or emulator. |  | `{"services": [{"name": "E2E mock server (pnpm e2e:mock-server)", "at": "package.json:85"}, {"name": "Metro in e2e mode (pnpm e2e:start)", "at": "package.json:88"}], "commands": [{"name": "pnpm e2e:build", "at": "package.json:86"}], "tools": [{"name": "maestro", "at": "docs/testing.md:14"}, {"name": "an iOS simulator or Android emulator", "at": "docs/testing.md:20"}]}` | not measured |  |  | maestro | ui |  |  |  |  | ios | docs/testing.md:30 runs it as `pnpm e2e:run __e2e__`; on Android `adb reverse tcp:3000 tcp:3000` first (docs/testing.md:23) |  |  |  |
| tests | bsky.app | App |  | . | .github/scripts/run-nightly-e2e.sh, ios, "$IOS_UDID" | ci | dichiarato | .github/workflows/nightly-e2e.yml:145 | .github/scripts/run-nightly-e2e.sh ios | Nightly: starts the mock server and Metro, then runs every Maestro flow on an iPhone simulator. |  | `{"env": [{"name": "IOS_UDID", "at": ".github/workflows/nightly-e2e.yml:112"}], "commands": [{"name": "pnpm --dir dev-env install --frozen-lockfile", "at": ".github/workflows/nightly-e2e.yml:63"}], "tools": [{"name": "maestro 2.10.0", "at": ".github/workflows/nightly-e2e.yml:18"}, {"name": "Xcode 27.1", "at": ".github/workflows/nightly-e2e.yml:39"}]}` | not measured |  |  | maestro | ui |  |  |  |  | ios |  |  |  |  |
| tests | bsky.app | App |  | . | .github/scripts/run-nightly-e2e.sh, android, emulator-5554 | ci | dichiarato | .github/workflows/nightly-e2e.yml:335 | .github/scripts/run-nightly-e2e.sh android emulator-5554 | Nightly: starts the mock server and Metro, then runs every Maestro flow on the Android emulator emulator-5554. |  | `{"commands": [{"name": "pnpm --dir dev-env install --frozen-lockfile", "at": ".github/workflows/nightly-e2e.yml:201"}], "tools": [{"name": "maestro 2.10.0", "at": ".github/workflows/nightly-e2e.yml:18"}, {"name": "docker compose (Postgres and Redis of dev-env)", "at": ".github/scripts/run-nightly-e2e.sh:132"}]}` | not measured |  |  | maestro | ui |  |  |  |  | android |  |  |  |  |
| tests | bsky.app | App | .github/scripts/run-nightly-e2e.sh | . | maestro, test | ci | dichiarato | .github/scripts/run-nightly-e2e.sh:160 | maestro test | The Maestro run inside the nightly script. |  |  | not measured |  |  | maestro | ui |  |  |  |  | android | lines 161-168 add --udid, --format JUNIT, --config __e2e__/config.yml, the output folders and the flows folder __e2e__; the same line runs on the iOS simulator when the script gets ios |  |  |  |
| starts | bsky.app | App |  | . | expo, start, --dev-client | project | dichiarato | package.json:68 | "start": "expo start --dev-client" | Starts Metro for the development client on a device or simulator. |  | `{"commands": [{"name": "a development client installed with pnpm ios or pnpm android", "at": "package.json:54"}]}` | not measured |  |  |  |  |  |  |  |  | android | Metro serves the iOS development client the same way; one surface is written |  |  |  |
| starts | bsky.app | App |  | . | expo, start, --web | project | dichiarato | package.json:58 | "web": "expo start --web" | Starts the web app in the browser with Metro. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |  |  |  |
| starts | bsky.app | App |  | . | expo, run:android, --variant, debugOptimized | project | dichiarato | package.json:54 | expo run:android --variant debugOptimized | Builds and launches the Android development app. |  | `{"tools": [{"name": "Android SDK", "at": "app.config.js:216"}]}` | not measured |  |  |  |  |  |  |  |  | android |  |  |  |  |
| starts | bsky.app | App |  | . | expo, run:ios | project | dichiarato | package.json:57 | "ios": "expo run:ios" | Builds and launches the iOS development app in the simulator. |  | `{"tools": [{"name": "Xcode and CocoaPods", "at": "Gemfile:6"}]}` | not measured |  |  |  |  |  |  |  |  | ios |  |  |  |  |
| starts | bsky.app | App |  | . | expo, run:android, --variant, release | project | dichiarato | package.json:55 | expo run:android --variant release | Builds and launches a release Android build. |  |  | not measured |  |  |  |  |  |  |  |  | android |  |  |  |  |
| starts | bsky.app | App |  | . | expo, start, --dev-client, --no-dev, --minify | project | dichiarato | package.json:69 | expo start --dev-client --no-dev --minify | Starts Metro with a production-like bundle. |  |  | not measured |  |  |  |  |  |  |  |  | android | Metro serves the iOS development client the same way; one surface is written |  |  |  |
| starts | bsky.app | App |  | . | expo, start, -c | project | dichiarato | package.json:88 | RN_SRC_EXT=e2e.ts,e2e.tsx expo start -c | Starts Metro in e2e mode, picking the *.e2e.ts files. |  |  | not measured |  | `{"EXPO_PUBLIC_ENV": "e2e", "NODE_ENV": "development", "RN_SRC_EXT": "e2e.ts,e2e.tsx"}` |  |  |  |  |  |  | android | Metro serves the iOS development client the same way; one surface is written |  |  |  |
| starts | bsky.app | App | .github/scripts/run-nightly-e2e.sh | . | pnpm, exec, expo, start, --dev-client, --clear, --port, 8081 | ci | dichiarato | .github/scripts/run-nightly-e2e.sh:141 | pnpm exec expo start --dev-client --clear --port 8081 | Metro for the nightly e2e run. |  |  | not measured |  | `{"EXPO_PUBLIC_ENV": "e2e", "NODE_ENV": "development", "RN_SRC_EXT": "e2e.ts,e2e.tsx"}` |  |  |  |  |  |  | android | the same line serves the iOS simulator when the script gets ios | 8081 | .github/scripts/run-nightly-e2e.sh:141 |  |
| starts | github.com/bluesky-social/social-app/bskyweb | App |  | bskyweb | go, run, ./cmd/bskyweb, serve | project | dichiarato | bskyweb/Makefile:46 | GOLOG_LOG_LEVEL=info go run ./cmd/bskyweb serve | Serves the built web app and the social preview pages on :8100. |  | `{"env": [{"name": "ATP_APPVIEW_HOST", "at": "bskyweb/example.dev.env:2"}], "commands": [{"name": "pnpm build-web (fills bskyweb/static and bskyweb/templates/scripts.html)", "at": "package.json:61"}], "services": [{"name": "an AppView on http://localhost:2584", "at": "bskyweb/cmd/bskyweb/main.go:57"}]}` | not measured |  | `{"GOLOG_LOG_LEVEL": "info"}` |  |  |  |  | `[{"root": "bskyweb", "argv": ["if", "[", "!", "-f", "\".env\"", "];", "then", "cp", "example.dev.env", ".env;", "fi"], "declared_in": "bskyweb/Makefile:42"}]` |  | web | make run-dev-bskyweb (bskyweb/Makefile:45) runs the .env target first; godotenv/autoload reads .env | 8100 | bskyweb/cmd/bskyweb/main.go:77 |  |
| starts | github.com/bluesky-social/social-app/bskyweb | Embed pages |  | bskyweb | go, run, ./cmd/embedr, serve | project | dichiarato | bskyweb/Makefile:50 | GOLOG_LOG_LEVEL=info go run ./cmd/embedr serve | Serves embed.bsky.app (snippet, oEmbed, post embed page) on :8100. |  | `{"commands": [{"name": "pnpm build-embed (fills bskyweb/embedr-static and embedr-templates)", "at": "package.json:67"}]}` | not measured |  | `{"GOLOG_LOG_LEVEL": "info"}` |  |  |  |  |  |  | web |  | 8100 | bskyweb/cmd/embedr/main.go:46 |  |
| starts | bskylink |  |  | bskylink | node, --heapsnapshot-signal=SIGUSR2, --enable-source-maps, dist/bin.js | project | dichiarato | Dockerfile.bskylink:42 | dist/bin.js | Starts the link service (migrations if a migration URL is set, safelink sync if enabled, HTTP server). |  | `{"env": [{"name": "LINK_DB_POSTGRES_URL", "at": "bskylink/src/config.ts:98"}], "services": [{"name": "PostgreSQL", "at": "bskylink/src/config.ts:98"}]}` | not measured |  |  |  |  |  |  | `[{"root": "bskylink", "argv": ["pnpm", "build"], "declared_in": "Dockerfile.bskylink:18"}]` |  |  |  | 3000 | Dockerfile.bskylink:35 | `[{"service": "HTTP", "port": 3000, "port_in": "Dockerfile.bskylink:35"}, {"service": "metrics", "port": 9090, "port_in": "Dockerfile.bskylink:36"}]` |
| starts | bskylink |  |  | bskylink | node, --loader, ts-node/esm, --watch, src/preview.ts | project | dichiarato | bskylink/package.json:8 | node --loader ts-node/esm --watch src/preview.ts | A dev-only server that previews the link warning page at /_dev/link-warning. |  |  | not measured |  | `{"NODE_ENV": "development"}` |  |  |  |  |  |  | web |  | 3000 | bskylink/src/preview.ts:10 |  |
| starts | bskyogcard |  |  | bskyogcard | tsx, ./src/bin.ts | project | dichiarato | bskyogcard/package.json:14 | "start": "tsx ./src/bin.ts" | Starts the card service. |  | `{"commands": [{"name": "pnpm install-fonts", "at": "bskyogcard/package.json:18"}]}` | not measured |  |  |  |  |  |  |  |  |  |  | 3000 | bskyogcard/src/config.ts:38 | `[{"service": "HTTP", "port": 3000, "port_in": "bskyogcard/src/config.ts:38"}, {"service": "metrics", "port": 3001, "port_in": "bskyogcard/src/config.ts:39"}]` |
| starts | bskyogcard |  |  | bskyogcard | node, --watch-path, ./src, --import, tsx, ./src/bin.ts | project | dichiarato | bskyogcard/package.json:16 | node --watch-path ./src --import tsx ./src/bin.ts | Starts the card service in watch mode with debug logs. |  |  | not measured |  | `{"LOG_ENABLED": "true", "LOG_LEVEL": "debug"}` |  |  |  |  |  |  |  |  | 3000 | bskyogcard/src/config.ts:38 |  |
| starts | bskyogcard |  |  | bskyogcard | node, --heapsnapshot-signal=SIGUSR2, --enable-source-maps, dist/bin.js | project | dichiarato | Dockerfile.bskyogcard:42 | dist/bin.js | The card service of the container image. |  |  | not measured |  |  |  |  |  |  | `[{"root": "bskyogcard", "argv": ["pnpm", "install-fonts", "&&", "pnpm", "build"], "declared_in": "Dockerfile.bskyogcard:18"}]` |  |  |  | 3000 | Dockerfile.bskyogcard:35 |  |
| starts | bskyembed | Embed pages |  | bskyembed | vite | project | dichiarato | bskyembed/package.json:21 | "dev": "vite" | Vite dev server of the embed pages; a dev-only middleware serves post.html on /embed/*. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |  |  |  |
| starts | bskyembed | Embed pages |  | bskyembed | tsc, --project, tsconfig.snippet.json, &&, serve, -s, dist, -p, 3000, -n | project | dichiarato | bskyembed/package.json:22 | serve -s dist -p 3000 -n | Compiles the snippet and serves dist on port 3000. |  |  | not measured | yes |  |  |  |  |  |  |  | web |  | 3000 | bskyembed/package.json:22 |  |
| starts | dev-env |  |  | dev-env | ./dev-infra/with-test-redis-and-db.sh, node, ./mock-server.ts | project | dichiarato | dev-env/package.json:13 | ./dev-infra/with-test-redis-and-db.sh node ./mock-server.ts | Starts Postgres and Redis containers and the mock-server manager. |  | `{"tools": [{"name": "docker compose", "at": "dev-env/dev-infra/_common.sh:11"}]}` | not measured |  | `{"NODE_ENV": "development"}` |  |  |  |  |  |  |  |  | 1986 | dev-env/mock-server.ts:539 | `[{"service": "mock-server manager", "port": 1986, "port_in": "dev-env/mock-server.ts:539"}, {"service": "test PDS", "port": 3000, "port_in": "dev-env/test-pds.ts:68"}]` |
| starts | dev-env |  |  | dev-env | node, ./mock-server.ts | project | dichiarato | dev-env/package.json:14 | "start:external" | Starts the mock-server manager against Postgres and Redis already running. |  | `{"env": [{"name": "PGPASSWORD", "at": "dev-env/package.json:14"}, {"name": "DB_POSTGRES_URL", "at": "dev-env/package.json:14"}], "services": [{"name": "PostgreSQL on 5433", "at": "dev-env/package.json:14"}, {"name": "Redis on 6380", "at": "dev-env/package.json:14"}]}` | not measured |  | `{"NODE_ENV": "development", "PGPORT": "5433", "PGHOST": "localhost", "PGUSER": "pg", "PGDATABASE": "postgres", "REDIS_HOST": "127.0.0.1:6380"}` |  |  |  |  |  |  |  | the line also writes PGPASSWORD and DB_POSTGRES_URL with a literal password; they are left out of env and named in needs.env | 1986 | dev-env/mock-server.ts:539 |  |
| starts | bsky.app |  |  | . | cd, dev-env, &&, pnpm, start | project | dichiarato | package.json:85 | "e2e:mock-server": "cd dev-env && pnpm start" | Starts the e2e mock server from the root. |  |  | not measured | yes |  |  |  |  | dev-env |  |  |  | a root wrapper of the dev-env start | 1986 | dev-env/mock-server.ts:539 |  |
| starts | dev-env |  | .github/scripts/run-nightly-e2e.sh | . | pnpm, --dir, dev-env, start | ci | dichiarato | .github/scripts/run-nightly-e2e.sh:132 | pnpm --dir dev-env start | The mock server of the nightly e2e run. |  |  | not measured |  |  |  |  |  |  |  |  |  |  | 1986 | .github/scripts/run-nightly-e2e.sh:135 |  |
| starts | dev-env |  | .github/scripts/run-nightly-e2e.sh | . | pnpm, --dir, dev-env, start:external | ci | dichiarato | .github/scripts/run-nightly-e2e.sh:130 | pnpm --dir dev-env start:external | The mock server of the nightly iOS run, against the Postgres and Redis the script starts natively. |  | `{"services": [{"name": "native PostgreSQL 14 on 5433", "at": ".github/scripts/run-nightly-e2e.sh:116"}, {"name": "Redis on 6380", "at": ".github/scripts/run-nightly-e2e.sh:121"}]}` | not measured |  |  |  |  |  |  |  |  |  |  | 1986 | .github/scripts/run-nightly-e2e.sh:135 |  |
| builds | bsky.app | App |  | . | expo, export, --platform, web, --source-maps, &&, node, ./scripts/post-web-build.js | project | dichiarato | package.json:61 | expo export --platform web --source-maps && node ./scripts/post-web-build.js | Exports the web app and copies it into bskyweb/static and bskyweb/templates. |  |  | not measured | yes | `{"EXPO_UNSTABLE_METRO_OPTIMIZE_GRAPH": "1", "EXPO_UNSTABLE_TREE_SHAKING": "1"}` |  |  |  |  |  |  |  |  |  |  |  |
| builds | bsky.app | App |  | . | pnpm, build-web | ci | dichiarato | .github/workflows/publish-web-statics.yml:95 | run: pnpm build-web | Builds the web statics that the workflow publishes to S3. |  |  | not measured |  |  |  |  |  |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/publish-web-statics.yml:66"}]` |  |  |  |  |  |  |
| builds | bsky.app | App |  | . | pnpm, build-web | project | dichiarato | Dockerfile:64 | pnpm build-web | First stage of the bskyweb image: the web bundle. |  | `{"env": [{"name": "SENTRY_RELEASE", "at": "Dockerfile:62"}, {"name": "SENTRY_DIST", "at": "Dockerfile:63"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | bsky.app | App |  | . | pnpm, use-build-number-with-bump, eas, build | project | dichiarato | package.json:66 | "build": "pnpm use-build-number-with-bump eas build" | EAS build of the native apps with a bumped build number. |  |  | not measured |  |  |  |  |  |  |  |  |  | build-ios and build-android (package.json:64-65) add -p ios and -p android; build-all (package.json:63) runs intl:build first |  |  |  |
| builds | bsky.app | App |  | . | pnpm, eas, build, --platform, "$PLATFORM", --profile, "$PROFILE", --local, --output, "$OUTPUT", --non-interactive | ci | dichiarato | .github/actions/eas-local-build/action.yml:69 | pnpm eas build | Local EAS build of the iOS or Android app on the CI runner. |  | `{"env": [{"name": "PLATFORM", "at": ".github/actions/eas-local-build/action.yml:58"}, {"name": "PROFILE", "at": ".github/actions/eas-local-build/action.yml:59"}, {"name": "OUTPUT", "at": ".github/actions/eas-local-build/action.yml:60"}, {"name": "EXPO_TOKEN", "at": ".github/actions/setup-expo-project/action.yml:22"}]}` | not measured | yes |  |  |  |  |  |  |  |  | the words are an array on lines 69-74; the action runs it through pnpm use-build-number-with-bump when bump-build-number is true (line 80). Called by build-submit-ios.yml:167, build-submit-android.yml:141 and, with the e2e profile, nightly-e2e.yml:125 and :322 |  |  |  |
| builds | bsky.app | App |  | . | expo, export, --platform, ios, --platform, android, --dump-sourcemap, &&, pnpm, upload-native-sourcemaps | project | dichiarato | package.json:107 | expo export --platform ios --platform android --dump-sourcemap | Exports the native JavaScript bundles for an OTA update and uploads their source maps. |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | bsky.app | App |  | . | expo, run:ios | project | dichiarato | package.json:86 | "e2e:build" | Builds the iOS development app for the e2e flows. |  |  | not measured |  | `{"EXPO_PUBLIC_ENV": "e2e", "NODE_ENV": "development", "RN_SRC_EXT": "e2e.ts,e2e.tsx"}` |  |  |  |  |  |  |  | the script first runs `expo prebuild --platform ios` with the same variables |  |  |  |
| builds | bsky.app | App |  | . | expo, run:android | project | dichiarato | package.json:87 | "e2e:build-android" | Builds the Android development app for the e2e flows. |  |  | not measured |  | `{"EXPO_PUBLIC_ENV": "e2e", "NODE_ENV": "development", "RN_SRC_EXT": "e2e.ts,e2e.tsx"}` |  |  |  |  |  |  |  | the script first runs `expo prebuild --platform android` with the same variables |  |  |  |
| builds | bsky.app |  |  | . | cd, bskyembed, &&, pnpm, build, &&, pnpm, build-snippet, &&, cd, .., &&, node, ./scripts/post-embed-build.js | project | dichiarato | package.json:67 | "build-embed" | Builds bskyembed and copies it into bskyweb/embedr-static and embedr-templates. |  |  | not measured | yes |  |  |  |  | bskyembed, github.com/bluesky-social/social-app/bskyweb |  |  |  |  |  |  |  |
| builds | github.com/bluesky-social/social-app/bskyweb |  |  | bskyweb | go, build, ./cmd/bskyweb | project | dichiarato | bskyweb/Makefile:16 | go build ./cmd/bskyweb | Builds the bskyweb binary. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/bluesky-social/social-app/bskyweb |  |  | bskyweb | go, build, ./cmd/embedr | project | dichiarato | bskyweb/Makefile:17 | go build ./cmd/embedr | Builds the embedr binary. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/bluesky-social/social-app/bskyweb |  |  | . | cd, bskyweb/, &&, make, build | ci | dichiarato | .github/workflows/golang-test-lint.yml:42 | cd bskyweb/ && make build | CI build of both Go binaries with dummy static files. |  |  | not measured | yes |  |  |  |  |  | `[{"root": ".", "argv": ["mkdir", "-p", "bskyweb/static/_expo", "bskyweb/static/assets"], "declared_in": ".github/workflows/golang-test-lint.yml:36"}, {"root": ".", "argv": ["touch", "bskyweb/templates/scripts.html", "bskyweb/templates/fonts.html"], "declared_in": ".github/workflows/golang-test-lint.yml:38"}]` |  |  |  |  |  |  |
| builds | github.com/bluesky-social/social-app/bskyweb |  |  | . | cd, bskyweb/, &&, make, check | ci | dichiarato | .github/workflows/golang-test-lint.yml:40 | cd bskyweb/ && make check | Compiles every Go package without writing binaries. |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/bluesky-social/social-app/bskyweb |  |  | bskyweb | go, mod, download | project | dichiarato | Dockerfile:90 | go mod download | Downloads the Go modules in the image build. | Dockerfile.embedr:56 |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/bluesky-social/social-app/bskyweb |  |  | bskyweb | go, build, -v, -trimpath, -tags, timetzdata, -o, /bskyweb, ./cmd/bskyweb | project | dichiarato | Dockerfile:94 | go build | Builds the bskyweb binary of the image, with the web build embedded. |  |  | not measured |  |  |  |  |  |  | `[{"root": ".", "argv": ["pnpm", "build-web"], "declared_in": "Dockerfile:64"}]` |  |  | the words span Dockerfile:94-99; Dockerfile:79-82 set GOOS, GOARCH, CGO_ENABLED and GOEXPERIMENT |  |  |  |
| builds | github.com/bluesky-social/social-app/bskyweb |  |  | bskyweb | go, build, -v, -trimpath, -tags, timetzdata, -o, /embedr, ./cmd/embedr | project | dichiarato | Dockerfile.embedr:60 | go build | Builds the embedr binary of the image, with the bskyembed build embedded. |  |  | not measured |  |  |  |  |  |  |  |  |  | the words span Dockerfile.embedr:60-65; GOARCH comes from TARGETARCH (Dockerfile.embedr:43) |  |  |  |
| tests | github.com/bluesky-social/social-app/bskyweb |  |  | bskyweb | go, test, ./... | project | dichiarato | bskyweb/Makefile:21 | go test ./... | Go tests of bskyweb and embedr. |  |  | not measured |  |  | go test | unit | bskyweb/cmd/bskyweb/render_test.go |  |  |  |  |  |  |  |  |
| tests | github.com/bluesky-social/social-app/bskyweb |  |  | . | cd, bskyweb/, &&, make, test | ci | dichiarato | .github/workflows/golang-test-lint.yml:44 | cd bskyweb/ && make test | CI run of the Go tests. |  |  | not measured | yes |  | go test | unit |  |  | `[{"root": ".", "argv": ["mkdir", "-p", "bskyweb/static/_expo", "bskyweb/static/assets"], "declared_in": ".github/workflows/golang-test-lint.yml:36"}, {"root": ".", "argv": ["touch", "bskyweb/templates/scripts.html", "bskyweb/templates/fonts.html"], "declared_in": ".github/workflows/golang-test-lint.yml:38"}]` |  |  |  |  |  |  |
| prepares | bskylink |  |  | bskylink | pnpm, install, --frozen-lockfile | project | dichiarato | Dockerfile.bskylink:10 | pnpm install --frozen-lockfile | Installs the link service dependencies. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | bskylink |  |  | bskylink | tsc | project | dichiarato | bskylink/package.json:12 | "build": "tsc" | Compiles bskylink into dist/. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | bskylink |  |  | bskylink | pnpm, run, test:unit, &&, pnpm, run, test:e2e | project | dichiarato | bskylink/package.json:9 | pnpm run test:unit && pnpm run test:e2e | Unit tests, then the e2e tests against a Postgres container. |  |  | not measured | yes |  | node --test | integration |  |  |  |  |  |  |  |  |  |
| tests | bskylink |  |  | bskylink | node, --loader, ts-node/esm, --test, ./src/*.test.ts | project | dichiarato | bskylink/package.json:11 | node --loader ts-node/esm --test ./src/*.test.ts | Unit tests of bskylink. |  |  | not measured |  |  | node --test | unit |  |  |  |  |  |  |  |  |  |
| tests | bskylink |  |  | bskylink | ./tests/infra/with-test-db.sh, node, --loader, ts-node/esm, --test, ./tests/index.ts | project | dichiarato | bskylink/package.json:10 | ./tests/infra/with-test-db.sh node --loader ts-node/esm --test ./tests/index.ts | HTTP tests of the link service against a throwaway Postgres. |  | `{"tools": [{"name": "docker compose", "at": "bskylink/tests/infra/_common.sh:15"}]}` | not measured |  |  | node --test | integration |  |  |  |  |  |  |  |  |  |
| prepares | bskyogcard |  |  | . | pnpm, --dir, bskyogcard, install, --frozen-lockfile | ci | dichiarato | .github/workflows/lint.yml:152 | pnpm --dir bskyogcard install --frozen-lockfile | Installs the card service dependencies. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bskyogcard |  |  | bskyogcard | tsx, scripts/install-fonts.ts | project | dichiarato | bskyogcard/package.json:18 | "install-fonts": "tsx scripts/install-fonts.ts" | Downloads the Noto fonts the cards need from jsDelivr. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | bskyogcard |  |  | bskyogcard | tsc, &&, cp, -r, src/assets, dist/ | project | dichiarato | bskyogcard/package.json:17 | tsc && cp -r src/assets dist/ | Compiles the card service and copies its assets. |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | bskyogcard |  |  | bskyogcard | node, --import, tsx, --test, ./tests/*.test.ts | project | dichiarato | bskyogcard/package.json:15 | node --import tsx --test ./tests/*.test.ts | Cluster and worker-metrics tests. |  |  | not measured |  |  | node --test | unit |  |  |  |  |  |  |  |  |  |
| tests | bskyogcard |  |  | . | pnpm, --dir, bskyogcard, test | ci | dichiarato | .github/workflows/lint.yml:157 | pnpm --dir bskyogcard test | CI run of the card service tests (shard 1 only). |  |  | not measured |  |  | node --test | unit |  |  | `[{"root": ".", "argv": ["pnpm", "--dir", "bskyogcard", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/lint.yml:152"}]` |  |  |  |  |  |  |
| prepares | bskyembed |  |  | bskyembed | pnpm, install, --frozen-lockfile, --ignore-scripts | project | dichiarato | Dockerfile.embedr:28 | pnpm install --frozen-lockfile --ignore-scripts | Installs the embed dependencies. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | bskyembed | Embed pages |  | bskyembed | tsc, &&, vite, build | project | dichiarato | bskyembed/package.json:23 | "build": "tsc && vite build" | Builds the embed pages. |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | bskyembed |  |  | bskyembed | tsc, --project, tsconfig.snippet.json | project | dichiarato | bskyembed/package.json:24 | "build-snippet": "tsc --project tsconfig.snippet.json" | Compiles embed.js. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | dev-env |  |  | . | pnpm, --dir, dev-env, install, --frozen-lockfile | ci | dichiarato | .github/workflows/nightly-e2e.yml:63 | pnpm --dir dev-env install --frozen-lockfile | Installs the mock server dependencies. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bsky.app |  |  | . | bundle, install | convention | dichiarato | Gemfile:6 | gem 'cocoapods' | Installs CocoaPods for the generated iOS project. |  |  | not measured |  |  |  |  |  |  |  |  |  | no Gemfile.lock; .bundle/config installs into vendor/bundle |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | surface | needs | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | App | . | pnpm, e2e:build | proposal | proposto | Runs the app against a local AT Protocol network. | No file starts the parts together; the only local whole-system run is the documented e2e sequence: the mock AT Protocol network first, then the e2e development build, which expo run:ios builds, installs and serves with Metro. | yes | ios | `{"services": [{"name": "E2E mock server (pnpm e2e:mock-server)", "at": "package.json:85"}]}` | docs/testing.md:28, docs/testing.md:29, package.json:85, package.json:86 | not measured |
| debug | github.com/bluesky-social/social-app/bskyweb |  | bskyweb | dlv, debug, ./cmd/bskyweb, --, serve | proposal | proposto | Starts bskyweb under Delve. | Delve is the convention to debug a Go program; it runs the same package and subcommand as run-dev-bskyweb. |  |  |  | bskyweb/Makefile:46, bskyweb/go.mod:3 | not measured |
| debug | bskylink |  | bskylink | node, --inspect, --enable-source-maps, dist/bin.js | proposal | proposto | Starts the link service with the inspector. | node --inspect is the Node convention; it attaches to the same entry the image starts after `tsc`. |  |  | `{"env": [{"name": "LINK_DB_POSTGRES_URL", "at": "bskylink/src/config.ts:98"}]}` | Dockerfile.bskylink:42, bskylink/package.json:12 | not measured |
| debug | bskyogcard |  | bskyogcard | node, --inspect, --import, tsx, ./src/bin.ts | proposal | proposto | Starts the card service with the inspector. | node --inspect is the Node convention; the dev script already runs the entry with node --import tsx. |  |  |  | bskyogcard/package.json:16 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NODE_ENV | test, development or production mode. | no | bsky.app, bskylink, dev-env | tests, starts | index.ts:9 | no |  | `[{"where": "script", "at": "package.json:70", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile.bskylink:37", "how": "literal"}]` |  |
| EXPO_PUBLIC_ENV | The environment of the app: development, testflight, production or e2e. | no | bsky.app | starts, builds, tests | src/env/common.ts:16, app.config.js:22 | no | Dockerfile:32 | `[{"where": "template", "at": ".env.example:2", "how": "literal"}, {"where": "deployment", "at": "eas.json:21", "how": "literal"}, {"where": "script", "at": "package.json:88", "how": "literal"}, {"where": "env file", "at": ".env.e2e", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:32", "how": "reference"}]` |  |
| RN_SRC_EXT | Extra source extensions Metro resolves first (e2e.ts, e2e.tsx). | no | bsky.app | starts, builds | metro.config.ts:18 | no |  | `[{"where": "script", "at": "package.json:88", "how": "literal"}]` |  |
| BSKY_PROFILE | Builds a release Android app with profiling. | no | bsky.app | starts | metro.config.ts:29 | no |  | `[{"where": "script", "at": "package.json:56", "how": "literal"}]` | profiling build |
| EXPO_NO_GIT_STATUS | Skips the git-status check of expo prebuild. | no | bsky.app | prepares | package.json:52 | no |  | `[{"where": "script", "at": "package.json:52", "how": "literal"}]` |  |
| EXPO_UNSTABLE_METRO_OPTIMIZE_GRAPH | Enables Metro graph optimisation for the web export. | no | bsky.app | builds | package.json:61 | no |  | `[{"where": "script", "at": "package.json:61", "how": "literal"}]` |  |
| EXPO_UNSTABLE_TREE_SHAKING | Enables tree shaking for the web export. | no | bsky.app | builds | package.json:61 | no |  | `[{"where": "script", "at": "package.json:61", "how": "literal"}]` |  |
| EXPO_PUBLIC_RELEASE_VERSION | The release version; falls back to package.json. | no | bsky.app | builds, release | src/env/common.ts:11 | no | src/env/common.ts:11 | `[{"where": "template", "at": ".env.example:5", "how": "empty"}, {"where": "dockerfile", "at": "Dockerfile:34", "how": "reference"}]` |  |
| EXPO_PUBLIC_BUNDLE_IDENTIFIER | The commit the bundle was built from. | no | bsky.app | builds, release | src/env/common.ts:45 | no | src/env/common.ts:45 | `[{"where": "template", "at": ".env.example:8", "how": "empty"}, {"where": "dockerfile", "at": "Dockerfile:37", "how": "reference"}]` |  |
| EXPO_PUBLIC_BUNDLE_DATE | Build date as YYMMDDHH. | no | bsky.app | builds | src/env/common.ts:53 | no | src/env/common.ts:54 | `[{"where": "template", "at": ".env.example:11", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:53", "how": "literal"}]` |  |
| EXPO_PUBLIC_LOG_LEVEL | Log level of the app's logger. | no | bsky.app | starts | src/env/common.ts:60 | no | src/env/common.ts:60 | `[{"where": "template", "at": ".env.example:14", "how": "literal"}]` |  |
| EXPO_PUBLIC_LOG_DEBUG | Logger instances with debug output. | no | bsky.app | starts | src/env/common.ts:66 | no | src/env/common.ts:66 | `[{"where": "template", "at": ".env.example:17", "how": "literal"}]` |  |
| EXPO_PUBLIC_BLUESKY_PROXY_DID | DID of the AppView the PDS proxies to. | no | bsky.app | starts | src/env/common.ts:72 | no | src/env/common.ts:72 | `[{"where": "template", "at": ".env.example:20", "how": "empty"}]` |  |
| EXPO_PUBLIC_CHAT_PROXY_DID | DID of the chat service. | no | bsky.app | starts | src/env/common.ts:78 | no | src/env/common.ts:78 | `[{"where": "template", "at": ".env.example:23", "how": "empty"}]` |  |
| EXPO_PUBLIC_MOD_PROXY_DID | DID of a moderation service to proxy to. | no | bsky.app | starts | src/env/common.ts:84 | no |  | `[{"where": "template", "at": ".env.example:26", "how": "empty"}]` | local Ozone moderation service |
| EXPO_PUBLIC_DEV_ENV_APPVIEW_URL | AppView of the local dev network. | no | bsky.app | starts, tests | src/lib/constants.ts:255 | no | src/lib/constants.ts:255 | `[{"where": "template", "at": ".env.example:29", "how": "empty"}]` |  |
| EXPO_PUBLIC_METRICS_API_HOST | Host of the metrics API. | no | bsky.app | starts | src/env/common.ts:90 | no | src/env/common.ts:90 | `[{"where": "template", "at": ".env.example:38", "how": "empty"}]` |  |
| EXPO_PUBLIC_GROWTHBOOK_API_HOST | Host of the GrowthBook API. | no | bsky.app, github.com/bluesky-social/social-app/bskyweb | starts | src/env/common.ts:96, bskyweb/cmd/bskyweb/main.go:46 | no | src/env/common.ts:96 | `[{"where": "template", "at": ".env.example:41", "how": "empty"}]` |  |
| EXPO_PUBLIC_GROWTHBOOK_CLIENT_KEY | GrowthBook client key. | yes | bsky.app, github.com/bluesky-social/social-app/bskyweb | starts, builds | src/env/common.ts:102, bskyweb/cmd/bskyweb/main.go:52 | no | bskyweb/cmd/bskyweb/main.go:51 | `[{"where": "template", "at": ".env.example:42", "how": "literal"}, {"where": "ci", "at": ".github/actions/write-env/action.yml:42", "how": "secret"}]` | feature gates |
| EXPO_PUBLIC_SENTRY_DSN | Sentry DSN. | yes | bsky.app | builds, release | src/env/common.ts:107 | no |  | `[{"where": "template", "at": ".env.example:45", "how": "empty"}, {"where": "dockerfile", "at": "Dockerfile:44", "how": "reference"}]` | error reporting |
| EXPO_PUBLIC_BITDRIFT_API_KEY | Bitdrift API key. | yes | bsky.app | builds, release | src/env/common.ts:123 | no |  | `[{"where": "template", "at": ".env.example:48", "how": "empty"}, {"where": "ci", "at": ".github/actions/write-env/action.yml:45", "how": "secret"}]` | Bitdrift logging |
| EXPO_PUBLIC_GCP_PROJECT_ID | GCP project id for device attestation. | no | bsky.app | builds | src/env/common.ts:130 | no | src/env/common.ts:131 | `[{"where": "ci", "at": ".github/workflows/bundle-deploy-eas-update.yml:333", "how": "secret"}]` | native device attestation |
| GEOLOCATION_DEV_URL | Local geolocation worker in development. | no | bsky.app | starts | src/env/common.ts:138 | no | src/env/common.ts:139 | `[{"where": "template", "at": ".env.example:51", "how": "empty"}]` |  |
| LIVE_EVENTS_DEV_URL | Local live-events worker in development. | no | bsky.app | starts | src/env/common.ts:148 | no | src/env/common.ts:149 | `[{"where": "template", "at": ".env.example:54", "how": "empty"}]` |  |
| APP_CONFIG_DEV_URL | Local app-config worker in development. | no | bsky.app | starts | src/env/common.ts:158 | no | src/env/common.ts:159 | `[{"where": "template", "at": ".env.example:57", "how": "empty"}]` |  |
| EAS_BUILD_PLATFORM | Platform of the EAS build, web by default. | no | bsky.app | builds, prepares | app.config.js:20 | no | app.config.js:20 |  |  |
| DISABLE_UPDATES | Turns OTA updates off in a testflight or production profile. | no | bsky.app | builds | app.config.js:46 | no |  |  |  |
| SENTRY_AUTH_TOKEN | Sentry token for source maps. | yes | bsky.app | builds, release | app.config.js:48 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:42", "how": "reference"}, {"where": "ci", "at": ".github/workflows/publish-web-statics.yml:92", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-submit-ios.yml:314", "how": "secret"}]` | Sentry plugin and source map upload |
| EXPO_APPLE_TEAM_ID | Apple team of the iOS signing. | no | bsky.app | builds, prepares | app.config.js:79 | no |  |  |  |
| SENTRY_RELEASE | Sentry release name of uploaded source maps. | no | bsky.app | builds, release | scripts/post-web-build.js:177 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:62", "how": "literal"}, {"where": "ci", "at": ".github/workflows/publish-web-statics.yml:93", "how": "reference"}]` |  |
| SENTRY_DIST | Sentry distribution of uploaded source maps. | no | bsky.app | builds, release | scripts/post-web-build.js:196 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:63", "how": "reference"}, {"where": "ci", "at": ".github/workflows/publish-web-statics.yml:94", "how": "reference"}]` |  |
| IOS_UDID | The simulator the nightly flows run on. | no | bsky.app | tests | .github/workflows/nightly-e2e.yml:145 | yes |  | `[{"where": "ci", "at": ".github/workflows/nightly-e2e.yml:112", "how": "reference"}]` |  |
| HTTP_ADDRESS | Listen address of bskyweb and embedr. | no | github.com/bluesky-social/social-app/bskyweb | starts | bskyweb/cmd/bskyweb/main.go:78, bskyweb/cmd/embedr/main.go:47 | no | bskyweb/cmd/bskyweb/main.go:77 |  |  |
| METRICS_HTTP_ADDRESS | Listen address of the Prometheus metrics. | no | github.com/bluesky-social/social-app/bskyweb | starts | bskyweb/cmd/bskyweb/main.go:85, bskyweb/cmd/embedr/main.go:54 | no | bskyweb/cmd/bskyweb/main.go:84 |  |  |
| ATP_APPVIEW_HOST | AppView the servers read posts and profiles from. | no | github.com/bluesky-social/social-app/bskyweb | starts | bskyweb/cmd/bskyweb/main.go:59, bskyweb/cmd/embedr/main.go:40 | no | bskyweb/cmd/bskyweb/main.go:57 | `[{"where": "template", "at": "bskyweb/example.dev.env:2", "how": "literal"}, {"where": "template", "at": "bskyweb/example.env:2", "how": "literal"}]` |  |
| GOLOG_LOG_LEVEL | Log level of go-log. | no | github.com/bluesky-social/social-app/bskyweb | starts | bskyweb/Makefile:46 | no |  | `[{"where": "script", "at": "bskyweb/Makefile:46", "how": "literal"}, {"where": "template", "at": "bskyweb/example.dev.env:1", "how": "literal"}]` |  |
| OGCARD_HOST | Base URL of the card service. | no | github.com/bluesky-social/social-app/bskyweb | starts | bskyweb/cmd/bskyweb/main.go:65 | no |  |  | card images in page metadata |
| CHAT_HOST | Chat AppView for /chat/:code. | no | github.com/bluesky-social/social-app/bskyweb | starts | bskyweb/cmd/bskyweb/main.go:71 | no |  |  | chat invite previews |
| LINK_HOST | Link service that /:linkId is proxied to. | no | github.com/bluesky-social/social-app/bskyweb | starts | bskyweb/cmd/bskyweb/main.go:92 | no | bskyweb/cmd/bskyweb/main.go:91 |  | short-link proxy |
| IPCC_HOST | IP-to-country service behind /ipcc. | no | github.com/bluesky-social/social-app/bskyweb | starts | bskyweb/cmd/bskyweb/main.go:98 | no | bskyweb/cmd/bskyweb/main.go:97 |  |  |
| DEBUG | Serves templates and statics from disk. | no | github.com/bluesky-social/social-app/bskyweb | starts, debug | bskyweb/cmd/bskyweb/main.go:105, bskyweb/cmd/embedr/main.go:61 | no | bskyweb/cmd/bskyweb/main.go:103 |  |  |
| BASIC_AUTH_PASSWORD | Password that protects a non-public deployment. | yes | github.com/bluesky-social/social-app/bskyweb | starts | bskyweb/cmd/bskyweb/main.go:112 | no |  |  | basic auth in front of the site |
| CORS_ALLOWED_ORIGINS | Allowed CORS origins. | no | github.com/bluesky-social/social-app/bskyweb | starts | bskyweb/cmd/bskyweb/main.go:119 | no | bskyweb/cmd/bskyweb/main.go:118 |  |  |
| STATIC_CDN_HOST | CDN host of the statics. | no | github.com/bluesky-social/social-app/bskyweb | starts | bskyweb/cmd/bskyweb/main.go:126 | no | bskyweb/cmd/bskyweb/main.go:125 |  |  |
| BSKY_APP_VERSION | Commit of the web build to serve from the statics bucket. | no | github.com/bluesky-social/social-app/bskyweb | starts, release | bskyweb/cmd/bskyweb/main.go:133 | no | bskyweb/cmd/bskyweb/main.go:132 |  | serving a published build from S3 |
| BSKY_APP_STATICS_BUCKET | S3 bucket of the web builds. | no | github.com/bluesky-social/social-app/bskyweb | starts | bskyweb/cmd/bskyweb/main.go:140 | no | bskyweb/cmd/bskyweb/main.go:139 |  |  |
| BSKY_APP_STATICS_REGION | AWS region of the statics bucket. | no | github.com/bluesky-social/social-app/bskyweb | starts | bskyweb/cmd/bskyweb/main.go:147 | no | bskyweb/cmd/bskyweb/main.go:146 |  |  |
| BSKY_CANONICAL_INSTANCE | Enables the extra routes of bsky.app. | no | github.com/bluesky-social/social-app/bskyweb | starts | bskyweb/cmd/bskyweb/main.go:154 | no | bskyweb/cmd/bskyweb/main.go:152 |  |  |
| ROBOTS_DISALLOW_ALL | Disallows all crawling in robots.txt. | no | github.com/bluesky-social/social-app/bskyweb | starts | bskyweb/cmd/bskyweb/main.go:161 | no | bskyweb/cmd/bskyweb/main.go:159 |  |  |
| FEATURE_GATE_BOOTSTRAP | Embeds the cached feature gates in the HTML. | no | github.com/bluesky-social/social-app/bskyweb | starts | bskyweb/cmd/bskyweb/main.go:40 | no | bskyweb/cmd/bskyweb/main.go:39 |  |  |
| GROWTHBOOK_API_HOST | GrowthBook API host of the feature gate cache. | no | github.com/bluesky-social/social-app/bskyweb | starts | bskyweb/cmd/bskyweb/main.go:46 | no | bskyweb/cmd/bskyweb/main.go:45 |  |  |
| GROWTHBOOK_CLIENT_KEY | GrowthBook client key of the feature gate cache. | yes | github.com/bluesky-social/social-app/bskyweb | starts | bskyweb/cmd/bskyweb/main.go:52 | no | bskyweb/cmd/bskyweb/main.go:51 |  | feature gate bootstrap |
| LINK_PORT | HTTP port of the link service. | no | bskylink | starts | bskylink/src/config.ts:61, bskylink/src/preview.ts:10 | no | bskylink/src/config.ts:85 | `[{"where": "dockerfile", "at": "Dockerfile.bskylink:35", "how": "literal"}]` |  |
| LINK_METRICS_PORT | Metrics port. | no | bskylink | starts | bskylink/src/config.ts:62 | no | bskylink/src/config.ts:86 | `[{"where": "dockerfile", "at": "Dockerfile.bskylink:36", "how": "literal"}]` |  |
| LINK_VERSION | Version reported by the service. | no | bskylink | starts | bskylink/src/config.ts:63 | no |  |  |  |
| LINK_HOSTNAMES | Host names the service answers on, used to stop redirect loops. | no | bskylink | starts | bskylink/src/config.ts:64 | no |  |  |  |
| LINK_APP_HOSTNAME | Host of the app links redirect to. | no | bskylink | starts | bskylink/src/config.ts:65 | no | bskylink/src/config.ts:90 |  |  |
| LINK_DB_POSTGRES_URL | Postgres URL of the link database; the service throws without it. | yes | bskylink | starts, debug | bskylink/src/config.ts:66 | yes |  |  |  |
| LINK_DB_POSTGRES_MIGRATION_URL | Postgres URL used to run the migrations. | yes | bskylink | starts | bskylink/src/config.ts:67 | no |  |  | migrations at start |
| LINK_DB_POSTGRES_SCHEMA | Postgres schema. | no | bskylink | starts | bskylink/src/config.ts:68 | no |  |  |  |
| LINK_DB_POSTGRES_POOL_SIZE | Pool size. | no | bskylink | starts | bskylink/src/config.ts:69 | no | bskylink/src/config.ts:107 |  |  |
| LINK_DB_POSTGRES_POOL_MAX_USES | Uses of a pooled connection. | no | bskylink | starts | bskylink/src/config.ts:70 | no | bskylink/src/config.ts:106 |  |  |
| LINK_DB_POSTGRES_POOL_IDLE_TIMEOUT_MS | Idle timeout of the pool. | no | bskylink | starts | bskylink/src/config.ts:72 | no | bskylink/src/config.ts:105 |  |  |
| LINK_DB_POSTGRES_AWS_IAM_AUTH | Signs Postgres logins with AWS IAM. | no | bskylink | starts | bskylink/src/config.ts:74 | no |  |  | RDS IAM authentication |
| LINK_SAFELINK_ENABLED | Turns the safelink sync and checks on. | no | bskylink | starts | bskylink/src/config.ts:75 | no | bskylink/src/config.ts:91 |  | safelink rules |
| LINK_SAFELINK_PDS_URL | PDS of the account that reads Ozone. | no | bskylink | starts | bskylink/src/config.ts:76 | no |  |  | safelink rules |
| LINK_SAFELINK_AGENT_IDENTIFIER | Account that reads the safelink events. | no | bskylink | starts | bskylink/src/config.ts:77 | no |  |  | safelink rules |
| LINK_SAFELINK_AGENT_PASS | Password of that account. | yes | bskylink | starts | bskylink/src/config.ts:78 | no |  |  | safelink rules |
| LINK_METRICS_API_HOST | Metrics API the service sends events to. | no | bskylink | starts | bskylink/src/config.ts:79 | no |  |  | event metrics |
| CARD_PORT | HTTP port of the card service. | no | bskyogcard | starts | bskyogcard/src/config.ts:27 | no | bskyogcard/src/config.ts:38 | `[{"where": "dockerfile", "at": "Dockerfile.bskyogcard:35", "how": "literal"}]` |  |
| CARD_METRICS_PORT | Metrics port. | no | bskyogcard | starts | bskyogcard/src/config.ts:28 | no | bskyogcard/src/config.ts:39 | `[{"where": "dockerfile", "at": "Dockerfile.bskyogcard:36", "how": "literal"}]` |  |
| CARD_VERSION | Version reported by the service. | no | bskyogcard | starts | bskyogcard/src/config.ts:29 | no |  |  |  |
| CARD_APPVIEW_URL | AppView the cards read from. | no | bskyogcard | starts | bskyogcard/src/config.ts:30 | no | bskyogcard/src/config.ts:41 |  |  |
| CARD_CHAT_URL | Chat service of chat invite cards. | no | bskyogcard | starts | bskyogcard/src/config.ts:31 | no | bskyogcard/src/config.ts:42 |  |  |
| CARD_ORIGIN_VERIFY | Value the x-origin-verify header must carry. | yes | bskyogcard | starts | bskyogcard/src/config.ts:32 | no |  |  | origin check of the CDN |
| CARD_CLUSTER_WORKER_COUNT | Number of cluster workers. | no | bskyogcard | starts | bskyogcard/src/bin.ts:12 | no |  |  | worker cluster |
| CARD_WORKER_SLOT | Slot of a cluster worker, set by the primary. | no | bskyogcard | starts | bskyogcard/src/bin.ts:26 | no |  |  |  |
| LOG_ENABLED | Turns the logger on. | no | bskyogcard | starts | bskyogcard/package.json:16 | no |  | `[{"where": "script", "at": "bskyogcard/package.json:16", "how": "literal"}]` |  |
| LOG_LEVEL | Log level. | no | bskyogcard | starts | bskyogcard/package.json:16 | no |  | `[{"where": "script", "at": "bskyogcard/package.json:16", "how": "literal"}]` |  |
| PGPORT | Postgres port of the test network. | no | dev-env | starts, tests | dev-env/package.json:14 | no |  | `[{"where": "script", "at": "dev-env/package.json:14", "how": "literal"}]` |  |
| PGHOST | Postgres host. | no | dev-env | starts, tests | dev-env/package.json:14 | no |  | `[{"where": "script", "at": "dev-env/package.json:14", "how": "literal"}]` |  |
| PGUSER | Postgres user. | no | dev-env | starts, tests | dev-env/package.json:14 | no |  | `[{"where": "script", "at": "dev-env/package.json:14", "how": "literal"}, {"where": "script", "at": "dev-env/dev-infra/_common.sh:26", "how": "literal"}]` |  |
| PGPASSWORD | Postgres password of the test database. | yes | dev-env | starts, tests | dev-env/package.json:14 | yes |  | `[{"where": "script", "at": "dev-env/package.json:14", "how": "literal"}, {"where": "script", "at": "dev-env/dev-infra/_common.sh:27", "how": "literal"}]` |  |
| PGDATABASE | Postgres database. | no | dev-env | starts, tests | dev-env/package.json:14 | no |  | `[{"where": "script", "at": "dev-env/package.json:14", "how": "literal"}]` |  |
| DB_POSTGRES_URL | Postgres URL of the AT Protocol test network and of the bskylink e2e tests. | yes | dev-env, bskylink | starts, tests | dev-env/package.json:14, bskylink/tests/index.ts:17 | yes |  | `[{"where": "script", "at": "dev-env/package.json:14", "how": "literal"}, {"where": "script", "at": "dev-env/dev-infra/_common.sh:29", "how": "literal"}, {"where": "script", "at": "bskylink/tests/infra/_common.sh:33", "how": "literal"}]` |  |
| REDIS_HOST | Redis of the test network. | no | dev-env | starts, tests | dev-env/package.json:14 | no |  | `[{"where": "script", "at": "dev-env/package.json:14", "how": "literal"}]` |  |
| POSTGRES_USER | User of the throwaway Postgres containers. | no |  | starts, tests | dev-env/dev-infra/docker-compose.yaml:7, bskylink/tests/infra/docker-compose.yaml:7 | no |  | `[{"where": "compose", "at": "dev-env/dev-infra/docker-compose.yaml:7", "how": "literal"}, {"where": "compose", "at": "bskylink/tests/infra/docker-compose.yaml:7", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | Password of the throwaway Postgres containers. | yes |  | starts, tests | dev-env/dev-infra/docker-compose.yaml:8, bskylink/tests/infra/docker-compose.yaml:8 | yes |  | `[{"where": "compose", "at": "dev-env/dev-infra/docker-compose.yaml:8", "how": "literal"}, {"where": "compose", "at": "bskylink/tests/infra/docker-compose.yaml:8", "how": "literal"}]` |  |
| PLATFORM | ios or android, the platform of the local EAS build. | no | bsky.app | builds, release | .github/actions/eas-local-build/action.yml:70 | yes |  | `[{"where": "ci", "at": ".github/actions/eas-local-build/action.yml:58", "how": "variable"}]` |  |
| PROFILE | The eas.json build profile (testflight, production, e2e). | no | bsky.app | builds, release | .github/actions/eas-local-build/action.yml:71 | yes |  | `[{"where": "ci", "at": ".github/actions/eas-local-build/action.yml:59", "how": "variable"}]` |  |
| OUTPUT | Path of the build artifact. | no | bsky.app | builds, release | .github/actions/eas-local-build/action.yml:73 | yes |  | `[{"where": "ci", "at": ".github/actions/eas-local-build/action.yml:60", "how": "variable"}]` |  |
| EXPO_TOKEN | Expo account token for EAS builds and updates in CI. | yes | bsky.app | builds, release | .github/actions/setup-expo-project/action.yml:22 | yes |  | `[{"where": "ci", "at": ".github/workflows/bundle-deploy-eas-update.yml:329", "how": "secret"}]` |  |
| SENTRY_DSN | Sentry DSN written into .env as EXPO_PUBLIC_SENTRY_DSN. | yes |  | builds, release | .github/actions/write-env/action.yml:60 | no |  | `[{"where": "ci", "at": ".github/workflows/publish-web-statics.yml:77", "how": "secret"}, {"where": "ci", "at": ".github/workflows/bundle-deploy-eas-update.yml:331", "how": "secret"}]` | error reporting |
| ENV_TOKEN | Base .env contents of the release builds. | yes |  | builds, release | .github/actions/write-env/action.yml:50 | yes |  | `[{"where": "ci", "at": ".github/workflows/bundle-deploy-eas-update.yml:330", "how": "secret"}]` |  |
| BITDRIFT_API_KEY | Written into .env as EXPO_PUBLIC_BITDRIFT_API_KEY. | yes |  | builds, release | .github/actions/write-env/action.yml:61 | no |  | `[{"where": "ci", "at": ".github/workflows/bundle-deploy-eas-update.yml:332", "how": "secret"}]` | Bitdrift logging |
| GOOGLE_SERVICES_TOKEN | Contents of google-services.json for Android builds. | yes |  | builds, release | .github/actions/write-env/action.yml:63 | yes |  | `[{"where": "ci", "at": ".github/workflows/bundle-deploy-eas-update.yml:334", "how": "secret"}]` |  |
| ASC_KEY_ID | App Store Connect API key id. | no |  | release | .github/workflows/build-submit-ios.yml:357 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-submit-ios.yml:344", "how": "secret"}]` |  |
| ASC_ISSUER_ID | App Store Connect API issuer. | no |  | release | .github/workflows/build-submit-ios.yml:345 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-submit-ios.yml:345", "how": "secret"}]` |  |
| ASC_KEY_P8_BASE64 | App Store Connect API private key. | yes |  | release | .github/workflows/build-submit-ios.yml:346 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-submit-ios.yml:346", "how": "secret"}]` |  |
| ANDROID_KEYSTORE_BASE64 | Android upload keystore. | yes |  | release | .github/workflows/build-submit-android.yml:298 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-submit-android.yml:298", "how": "secret"}]` |  |
| ANDROID_KEYSTORE_PASSWORD | Password of the Android keystore. | yes |  | release | .github/workflows/build-submit-android.yml:312 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-submit-android.yml:303", "how": "secret"}]` |  |
| ANDROID_KEY_ALIAS | Alias of the Android signing key. | no |  | release | .github/workflows/build-submit-android.yml:304 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-submit-android.yml:304", "how": "secret"}]` |  |
| ANDROID_KEY_PASSWORD | Password of the Android signing key. | yes |  | release | .github/workflows/build-submit-android.yml:305 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-submit-android.yml:305", "how": "secret"}]` |  |
| CROWDIN_PERSONAL_TOKEN | Crowdin token to upload the source catalogue. | yes |  | release | .github/workflows/nightly-update-source-languages.yaml:54 | yes |  | `[{"where": "ci", "at": ".github/workflows/nightly-update-source-languages.yaml:54", "how": "secret"}]` |  |
| SLACK_CLIENT_ALERT_WEBHOOK | Slack webhook of release notices. | yes |  | release | .github/workflows/bundle-deploy-eas-update.yml:339 | no |  | `[{"where": "ci", "at": ".github/workflows/bundle-deploy-eas-update.yml:339", "how": "secret"}]` | Slack notices |
| SLACK_CHANNEL_ID | Slack channel of nightly e2e failures. | no |  | tests | .github/workflows/nightly-e2e.yml:481 | no |  | `[{"where": "ci", "at": ".github/workflows/nightly-e2e.yml:481", "how": "secret"}]` | Slack report of failed flows |
| REGISTRY | Address of the AWS container registry. | no |  | release | .github/workflows/build-and-push-link-aws.yaml:9 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-and-push-link-aws.yaml:9", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-and-push-bskyweb-aws.yaml:15", "how": "secret"}]` |  |
| USERNAME | User of the AWS container registry. | no |  | release | .github/workflows/build-and-push-link-aws.yaml:10 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-and-push-link-aws.yaml:10", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-and-push-bskyweb-aws.yaml:16", "how": "secret"}]` |  |
| PASSWORD | Password of the AWS container registry. | yes |  | release | .github/workflows/build-and-push-link-aws.yaml:11 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-and-push-link-aws.yaml:11", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-and-push-bskyweb-aws.yaml:17", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | external | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Sign in | form | onPressNext | Handle and password of an account on a PDS; bsky.social by default, any host can be chosen. | Bluesky PDS | src/screens/Login/LoginForm.tsx:535 | src/state/session/session-core.ts:369 | `{"from": "registration", "env": []}` | starts of bsky.app past the sign-in screen, Sign-in, Post publication, Home timeline, Direct message |
| dev-env | Sign in | form | onPressNext | The mock server creates alice, bob and carla on its test PDS when a flow asks for users; the e2e flows sign in with them. |  | src/screens/Login/LoginForm.tsx:535 | dev-env/test-pds.ts:74 | `{"from": "fixture", "env": [], "at": "dev-env/mock-server.ts:53", "user": "alice"}` | tests of bsky.app (Maestro flows) |
| github.com/bluesky-social/social-app/bskyweb | App | basic | BASIC_AUTH_PASSWORD | Optional HTTP basic auth in front of every bskyweb page. |  | bskyweb/cmd/bskyweb/main.go:112 |  | `{"from": "none", "env": ["BASIC_AUTH_PASSWORD"]}` | starts of bskyweb when BASIC_AUTH_PASSWORD is set |
| bskyogcard |  | api key | x-origin-verify | The CDN in front of the card service must send the x-origin-verify header. |  | bskyogcard/src/routes/util.ts:41 |  | `{"from": "none", "env": ["CARD_ORIGIN_VERIFY"]}` | the card routes when CARD_ORIGIN_VERIFY is set |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Bluesky PDS, AppView, Chat, video, metrics and update servers | they are Bluesky's own services in other repositories (bluesky-social/atproto and internal ones); drawn as external providers, since the PDS can be any host the user picks |
| push notification delivery | the notification service that sends pushes to APNs and FCM is outside the repository; only registration is drawn. The iOS notification service extension (modules/BlueskyNSE) and the background handler module change notifications on the device |
| Bitdrift | app.config.js adds the @bitdrift/react-native plugin and src/env/common.ts reads EXPO_PUBLIC_BITDRIFT_API_KEY, but no code under src initializes the SDK at this commit |
| smaller screens without a node: Hashtag, Topic, Find contacts, Support and policy pages, Debug, Log, Storybook, invite scanner, starter pack wizard, intents | kept as members of App to stay at screen-group depth; src/routes.ts lists all 88 paths and graph.json lists them as pages |
| other features of the app without a flow: likes, reposts, follows, bookmarks, lists, mutes, blocks, preferences sync, translations, GIF search (t.gifs.bsky.app), link cards (cardyb.bsky.app), geolocation (ip.bsky.app), age assurance, contacts matching, live events and app config workers | each is a write or read through the PDS or a Bluesky worker like the flows drawn; enumerating them all would run to dozens of flows |
| embed server: oEmbed | /oembed fetches the post from the AppView (bskyweb/cmd/embedr/handlers.go:160) for sites that ask for an oEmbed answer; no flow is drawn. The iframe page /embed/... does not fetch: its AppView call is commented out (bskyweb/cmd/embedr/handlers.go:208-217) and the page itself calls getPosts |
| web server: sitemaps, ipcc, RSS, robots.txt, the link proxy group /:linkId and basic auth | routes listed in graph.json; their flows (sitemap proxy to the AppView, ipcc lookup, link proxy to bskylink when LINK_HOST is set) are not drawn |
| bskylink metrics and bskyogcard chat-invite and avatar-bubbles cards | same shape as the drawn flows; listed as routes and external calls in graph.json |
| __tests__, jest, __mocks__ and the *.test.* files | unit-test tooling of the App, run by Jest; not a part of the running product |
| lint-rules, patches, .jscodeshift, .husky, .eloqnt, .claude, svgo.config.mjs, prettier.config.ts, .oxlintrc.json, fingerprint.config.js | tooling: lint rules, patches of dependencies applied by pnpm, codemods, hooks and formatter configuration |
| docs, licenses, README.md, NOTICE.md, ASSETS.md, AGENTS.md, CLAUDE.md | documentation |
| code-signing and google-services.json.example | the public certificate of signed updates and a template of the Firebase configuration; the real google-services.json is not tracked |
| bskylink/tests and dev-env/dev-infra | test infrastructure: a compose file with Postgres (and Redis for dev-env) used by the e2e tests of bskylink and by the mock server |

### Of the graph

| what | class |
| --- | --- |
| the app links to its own pages from hundreds of places (Link components, navigation.navigate, makeProfileLink); none is joined to a page entry: only calls that cross modules are in routes | navigation_links |
| bskyweb/cmd/bskyweb/server.go lines 236-241, 293-294 and 348 were left unread by the secret mask: basic auth middleware, one canonical-instance redirect to /settings/account and the route that the app calls /settings/app-passwords; they are not listed | masked_lines |
| the bskyweb `/:linkId` entry is an Echo group with a proxy middleware, registered only when LINK_HOST is set; its exact methods are those Echo gives a group, not written in the project | group_route |
| the app calls the AppView, Chat and notification service through the user's PDS with atproto-proxy headers (src/state/session/clients.ts); external_calls name the service that answers, the request goes to the PDS host | proxied_xrpc |
| the app makes about 300 XRPC calls (client.call(app.bsky..., chat.bsky..., com.atproto...)) across src/state/queries, src/lib and src/screens; external_calls lists the ones of the drawn flows and of the servers, not every one | external_calls_not_enumerated |
| src/lexicons (the XRPC types every call uses) and the compiled catalogues are generated at install by `lex build` and `lingui compile` and are not in the repository | generated_code |
| the ios/ and android/ projects, the extension targets and the native entry points are generated by `expo prebuild` from app.config.js and plugins/; their files are not in the repository | native_projects |
| the S3 bucket of OTA bundles (bsky-denis-ota-prod) and the ECR registry come from CI secrets and scripts/denisPublish.sh; they are external calls of CI, not of a module | ci_store_names |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| bsky.app | lint, lint-native, lint-native:fix, prettier, typecheck, typecheck:ios, typecheck:android, typecheck:web, intl:lint, intl:extract, intl:pull, intl:push-sources, intl:dangerously-push-translations, intl:release, lexicons:install, lexicons:update, lexicons:verify, check-web-browser-support, icons:check, nuke, update-extensions, patch:react-native, upload-native-sourcemaps, generate-web-stats, open-analyzer, perf:test, perf:test:run, perf:test:measure, perf:test:results, perf:measure, use-build-number, use-build-number-with-bump | declared in package.json:53-114 and run by .github/workflows/lint.yml:100; they lint, format, typecheck, sync translations, release or measure performance | other_kind |
| github.com/bluesky-social/social-app/bskyweb | make lint, make fmt, make coverage-html, make help | bskyweb/Makefile:8-36; lint is run by .github/workflows/golang-test-lint.yml:68 | other_kind |
| bskyogcard | typecheck | bskyogcard/package.json:19, run by .github/workflows/lint.yml:156 | other_kind |
| bskyembed | lint, typecheck, format, analyze | bskyembed/package.json:25-28 | other_kind |
| bsky.app | no debug command for the app | nothing declares one; React Native and Expo debug through the dev tools opened from Metro, not through an attach convention of the brief's list | no_debug |
| bskyembed | no debug command for the embed pages | a browser front end; nothing declares one | no_debug |
| bsky.app | expo start, expo start --web and the e2e start listen on Metro's default port | only the nightly script names 8081 (.github/scripts/run-nightly-e2e.sh:141); package.json passes no port | port_not_declared |
| bskyembed | the vite dev server listens on Vite's default port | bskyembed/vite.config.ts sets no server.port | port_not_declared |
| bskyembed | the embed pages have no tests | bskyembed/test.html is a manual test page, not a test suite | no_tests |
| bskyembed | no UI tests of Embed pages, Post embed or Embed a Bluesky Post | no browser test runner in bskyembed | no_ui_tests |
| @bsky.app/expo-background-notification-handler | no tests | no test file in the module | no_tests |
| @bsky.app/expo-bluesky-gif-view | no tests | no test file in the module | no_tests |
| @bsky.app/expo-bluesky-image-compressor | no tests | no test file in the module | no_tests |
| @bsky.app/expo-bluesky-swiss-army | no tests | no test file in the module | no_tests |
| @bsky.app/expo-emoji-picker | no tests | no test file in the module | no_tests |
| @bsky.app/react-native-scroll-forwarder | no tests | no test file in the module | no_tests |
| bsky.app | Notifications, Messages, Settings, Starter packs, Atmosphere, Saved Posts and Video feed have no Maestro flow | __e2e__/flows covers sign-in, sign-up, onboarding, home, composer, profile, post thread, search, lists, feeds and reporting only | no_ui_tests |
| github.com/bluesky-social/social-app/bskyweb | how the bskyweb and embedr images are started | Dockerfile:119 and Dockerfile.embedr:85 run the binaries without the `serve` subcommand; both apps define only `serve` and no default action (bskyweb/cmd/bskyweb/main.go:30-34, bskyweb/cmd/embedr/main.go:30-34), so the image command as written prints the help and exits; no file of the repository passes `serve` | not_established |
| bsky.app | OTA publication and native submission | scripts/denisPublish.sh runs the `denis` CLI downloaded by .github/actions/setup-denis; EAS Submit, App Store Connect and Google Play need accounts and secrets of the CI | outside_repository |
| dev-env | dev-env/package.json:14 and dev-env/dev-infra/_common.sh:27 and :29 write the test Postgres password in PGPASSWORD and in DB_POSTGRES_URL; dev-env/dev-infra/docker-compose.yaml:8 writes it in POSTGRES_PASSWORD | a local throwaway database credential written in a script instead of coming from a variable | secret_in_source |
| bskylink | bskylink/tests/infra/_common.sh:31 and :33 write the test Postgres password in PGPASSWORD and DB_POSTGRES_URL; bskylink/tests/infra/docker-compose.yaml:8 writes it in POSTGRES_PASSWORD | a throwaway database credential of the e2e tests written in a script and a compose file instead of coming from a variable | secret_in_source |
|  | container image builds and pushes: build-and-push-bskyweb-aws, -bskyweb-ghcr (also a build check of the four Dockerfiles on pull requests), -embedr-aws, -link-aws and -ogcard-aws | docker/build-push-action steps (.github/workflows/build-and-push-bskyweb-ghcr.yaml:53, .github/workflows/build-and-push-link-aws.yaml:55) that write no command words; the RUN lines of the Dockerfiles are entries | other_kind |
| bsky.app | .env.e2e is a tracked file of values: its one name, EXPO_PUBLIC_ENV, was read and its value was not | a committed .env file | environment_file |
| bskylink | the safelink sync signs in to a PDS with LINK_SAFELINK_AGENT_IDENTIFIER and LINK_SAFELINK_AGENT_PASS to read Ozone | needs a moderation-service account of Bluesky; with LINK_SAFELINK_ENABLED unset the service runs without it | external_account_required |
| bsky.app | native release builds and submission | eas build and eas submit need Expo, Apple and Google Play accounts (.github/workflows/build-submit-ios.yml:286) | external_account_required |
| bsky.app | the 20 screens of system.json are parts of the App interface | they are started by the App commands; the Maestro command is their UI test where a flow covers them | not_established |
