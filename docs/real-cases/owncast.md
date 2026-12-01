# Owncast (`stack-owncast`)

Written by `python benchmarks/system-map/case_pages.py` from the references in `benchmarks/project-model/fixtures/real-stack-owncast/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/owncast/owncast |
| commit | b2c4e69553f87884c856a1a71147fe8138d21cc3 |
| licence | MIT |
| why | Go streaming server with a Next.js admin and viewer front end and eight separate npm test packages; every service is reached from Go code, none from infrastructure |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 187 |
| flows | 123 |
| flow steps | 478 |
| modules | 13 |
| entry points | 603 |
| routes joined to callers | 161 |
| external calls | 27 |
| stores | 33 |
| declared commands | 113 |
| proposed commands | 2 |
| environment variables | 80 |
| of which secret | 14 |
| logins | 11 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | where | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Owncast | altro |  |  |  | The whole product: a self-hosted live video streaming server with chat, its viewer website and its admin, in one binary. | main.go, web, webserver, services | `[{"at": "main.go:1", "has": "package main"}]` |  |  |  |  |  |  |  |
| Streamer | attore | external |  |  | The person who owns the server: broadcasts, and signs in to the admin with the one administrator account. |  | `[{"at": "webserver/router/middleware/auth.go:53", "has": "[]byte(\"admin\")"}]` | webserver/router/middleware/auth.go:53 |  |  |  |  |  |  |
| Viewer | attore | external |  |  | A person who watches the stream and may chat. |  | `[{"at": "web/pages/index.tsx:4", "has": "function Home"}]` | web/pages/index.tsx:4 |  |  |  |  |  |  |
| Chat moderator | attore | external |  |  | A chat user with the moderator scope, who can hide messages and ban users from the stream page. |  | `[{"at": "webserver/router/middleware/auth.go:254", "has": "IsModerator()"}]` | webserver/router/middleware/auth.go:245 |  |  |  |  |  |  |
| Contributor | attore | external |  |  | A person who develops Owncast: pushes code, runs the generators and the tests. |  | `[{"at": "Makefile:78", "has": "test:"}]` | CONTRIBUTING.md:1 |  |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that shows the viewer website, the admin and Storybook. |  | `[{"at": "web/package.json:68", "has": "\"next\""}]` | web/package.json:68, webserver/router/router.go:90 |  |  |  |  |  |  |
| Broadcasting software | dispositivo | external |  |  | The program or encoder of the streamer (OBS and similar) that sends live video over RTMP. |  | `[{"at": "README.md:87", "has": "OBS, Streamlabs"}]` | README.md:87, services/rtmp/rtmp.go:24 |  |  |  |  |  |  |
| External video player | dispositivo | external |  |  | A player such as VLC or mpv that opens the server's address and is sent to the HLS playlist. |  | `[{"at": "webserver/handlers/index.go:31", "has": "IsUserAgentAPlayer"}]` | webserver/handlers/index.go:31 |  |  |  |  |  |  |
| Server machine | dispositivo | external |  |  | The Linux, macOS or Windows machine or container on which the Owncast binary runs. |  | `[{"at": "Dockerfile:36", "has": "ENTRYPOINT"}, {"at": "contrib/owncast-sample.service:8", "has": "ExecStart"}]` | Dockerfile:36, contrib/owncast-sample.service:8 |  |  |  |  |  |  |
| FFmpeg | servizio o API | external |  |  | The ffmpeg program installed beside the server, which turns the inbound stream into HLS. |  | `[{"at": "services/transcoder/transcoder.go:160", "has": "exec.Command(flags.binPath"}]` | services/transcoder/transcoder.go:160, services/transcoder/thumbnailGenerator.go:109, Dockerfile:26 | ffmpeg | provider | video transcoder and thumbnail maker | child process of the server; sends HLS files back over local HTTP |  |  |
| AWS S3 or a compatible object store | database | external |  |  | The bucket that receives playlists and segments when external storage is enabled. |  | `[{"at": "services/storage/s3Storage.go:194", "has": "PutObject"}]` | services/storage/s3Storage.go:194, go.mod:13 | aws.s3 | provider | optional storage that serves the video segments | S3 API calls through the AWS SDK |  |  |
| Fediverse servers | servizio o API | external |  |  | Mastodon and every other ActivityPub server. |  | `[{"at": "services/activitypub/workerpool/outbound.go:352", "has": "s.httpClient.Do(req)"}]` | services/activitypub/workerpool/outbound.go:351, services/activitypub/resolvers/resolve.go:67, services/activitypub/webfinger/webfinger.go:56 |  | piattaforma di integrazione | social network whose accounts follow and engage with the stream | ActivityPub and WebFinger over signed HTTPS requests, both ways |  |  |
| Other Owncast servers | servizio o API | external |  |  | Owncast instances that feature this stream or that this server features. |  | `[{"at": "services/activitypub/outbox/follow.go:44", "has": "FetchNodeInfo"}]` | services/activitypub/outbox/follow.go:39, services/activitypub/inbox/offer.go:17 |  | piattaforma di integrazione | peer servers featured in each other's stream directory | NodeInfo lookups and ActivityPub activities carrying Owncast metadata, both ways |  |  |
| Owncast Directory | servizio o API | external |  |  | owncast.directory: lists public streams and distributes plugins. |  | `[{"at": "config/defaults.go:82", "has": "owncast.directory"}, {"at": "pluginhost/registry.go:42", "has": "DefaultPluginRegistry"}]` | yp/yp.go:152, pluginhost/registry.go:42, config/defaults.go:82 |  | piattaforma di integrazione | public directory of live streams and catalog of plugins | HTTP calls out; it reads /api/yp back |  |  |
| Discord | servizio o API | external |  |  | The Discord channel webhook the streamer configures. |  | `[{"at": "notifications/discord/discord.go:46", "has": "t.webhookURL"}]` | notifications/discord/discord.go:46 | discord | piattaforma di integrazione | channel that receives the go-live notice | one POST to the channel's webhook |  |  |
| Web push service | servizio o API | external |  |  | The push service of the subscriber's browser vendor. |  | `[{"at": "notifications/browser/browser.go:81", "has": "webpush.SendNotification"}]` | notifications/browser/browser.go:81 |  | provider | delivery of push notifications to browsers | Web Push protocol with VAPID keys |  |  |
| IndieAuth provider | autenticazione | external |  |  | The authorization endpoint of the site a viewer signs in with. |  | `[{"at": "auth/indieauth/client.go:77", "has": "request.Endpoint.String()"}]` | auth/indieauth/client.go:77 |  | provider | identity of a chat user's own website | browser redirect and authorization code exchange |  |  |
| IndieAuth client site | servizio o API | external |  |  | A site that accepts this server's address as an IndieAuth identity. |  | `[{"at": "webserver/handlers/auth/indieauth/server.go:28", "has": "client_id"}]` | webserver/handlers/auth/indieauth/server.go:27 |  | piattaforma di integrazione | other site where the streamer signs in with the Owncast server as identity | browser redirect and authorization code exchange, started by the site |  |  |
| Webhook receiver | servizio o API | external |  |  | Any HTTP address the streamer registers for events. |  | `[{"at": "services/webhooks/workerpool.go:125", "has": "job.webhook.URL"}]` | services/webhooks/workerpool.go:125 |  | piattaforma di integrazione | receiver of the server's events | signed POST of each event |  |  |
| Third-party integration | servizio o API | external |  |  | A program of others that holds an access token created in the admin. |  | `[{"at": "webserver/router/middleware/auth.go:172", "has": "RequireExternalAPIAccessToken"}]` | webserver/router/middleware/auth.go:172 |  | piattaforma di integrazione | bot or tool that posts in chat and reads the server's state | calls /api/integrations with a bearer access token |  |  |
| Prometheus | servizio o API | external |  |  | A Prometheus server that reads the exported gauges. |  | `[{"at": "webserver/handlers/integrations.go:96", "has": "promhttp.Handler()"}]` | webserver/handlers/integrations.go:93, go.mod:33 | prometheus | provider | collector of the server's metrics | scrapes /api/admin/prometheus with the admin credentials |  |  |
| Search and social crawlers | servizio o API | external |  |  | Search engine bots and social scrapers. |  | `[{"at": "webserver/handlers/index.go:38", "has": "IsUserAgentABot"}]` | webserver/handlers/index.go:38 |  | piattaforma di integrazione | readers of the page's metadata for search results and link previews | HTTP requests recognized by user agent |  |  |
| GitHub | servizio o API | external |  |  | The GitHub releases of Owncast. |  | `[{"at": "web/utils/apis.ts:146", "has": "api.github.com"}]` | web/utils/apis.ts:146 | github | provider | published releases, read to offer an upgrade | API call from the admin in the browser |  |  |
| Owncast website | servizio o API | external |  |  | owncast.online. |  | `[{"at": "web/components/admin/NewsFeed.tsx:14", "has": "owncast.online/news"}]` | web/components/admin/NewsFeed.tsx:14, .github/workflows/build-storybook.yml:87 |  | provider | news feed shown in the admin, and host of the published Storybook | JSON feed read by the browser; repository dispatch from CI |  |  |
| Github Actions | servizio o API | external |  |  | The service that runs the 28 workflows. |  | `[{"at": ".github/workflows/go-tests.yaml:9", "has": "Go Tests"}]` | .github/workflows/go-tests.yaml:9, .github/workflows/container.yaml:14 | github.actions | provider | continuous integration | workflows started by pushes, pull requests, schedules and labels |  |  |
| GitHub Container Registry | servizio o API | external |  |  | ghcr.io/owncast/owncast. |  | `[{"at": "build/develop/container.sh:24", "has": "ghcr.io/owncast"}]` | build/develop/container.sh:24 |  | provider | registry of the container images | image push from CI |  |  |
| Chromatic | servizio o API | external |  |  | Chromatic. |  | `[{"at": ".github/workflows/chromatic.yml:93", "has": "chromaui/action"}]` | .github/workflows/chromatic.yml:93 | chromatic | provider | visual review of the components | Storybook upload from CI |  |  |
| Crowdin | servizio o API | external |  |  | Crowdin. |  | `[{"at": ".github/workflows/translations.yml:60", "has": "crowdin/github-action"}]` | .github/workflows/translations.yml:60, crowdin.yml:1 | crowdin | piattaforma di integrazione | translation of the interface texts | upload of sources and download of translations from CI |  |  |
| Browserstack | servizio o API | external |  |  | BrowserStack. |  | `[{"at": "test/automated/screenshots/index.js:129", "has": "createScreenshotClient"}]` | test/automated/screenshots/index.js:129 | browserstack | provider | screenshots on real browsers and devices | API calls and a local tunnel |  |  |
| Cypress Cloud | servizio o API | external |  |  | The Cypress project that records CI runs. |  | `[{"at": "test/automated/browser/cypress.config.js:56", "has": "projectId"}]` | test/automated/browser/cypress.config.js:56, test/automated/browser/run.sh:101 | cypressci | provider | record of the browser test runs | recording by the Cypress runner in CI |  |  |
| GitHub CodeQL | servizio o API | external |  |  | CodeQL. |  | `[{"at": ".github/workflows/codeql-analysis.yml:67", "has": "codeql-action/init"}]` | .github/workflows/codeql-analysis.yml:67 | github.codeql | provider | security analysis of the code | analysis in a workflow |  |  |
| Renovate | servizio o API | external |  |  | Renovate. |  | `[{"at": "renovate.json:3", "has": "config:recommended"}]` | renovate.json:3, web/renovate.json:2 | renovate | provider | dependency updates | pull requests of the Renovate bot |  |  |
| Plugin SDK | altro | unseen |  |  | The SDK and example plugins that the plugin and viewer-gate tests clone and build. |  | `[{"at": "test/automated/plugins/run.sh:35", "has": "owncast/plugin-sdk"}]` | test/automated/plugins/run.sh:35 |  |  |  |  | https://github.com/owncast/plugin-sdk |  |
| Viewer website | applicazione |  | Owncast | Browser | The public Next.js site: the stream page and the embeds, exported as static files and embedded in the server. | web/pages/index.tsx, web/pages/embed, web/components/ui, web/components/chat, web/components/video, web/components/modals, web/components/stores, web/components/layouts/Main | `[{"at": "web/pages/index.tsx:4", "has": "function Home"}, {"at": "static/static.go:17", "has": "go:embed all:web"}]` |  |  |  |  |  |  |  |
| Stream page | schermata |  | Viewer website | Browser | The main page: video, chat, page content and tabs. | web/pages/index.tsx, web/components/layouts/Main, web/components/ui/Content, web/components/ui/Header | `[{"at": "web/components/layouts/Main/Main.tsx:111", "has": "<Content"}]` |  |  |  |  |  |  |  |
| Video player | schermata |  | Stream page | Browser | The video.js player with quality settings, latency compensation and playback reports. | web/components/video | `[{"at": "web/components/ui/Content/Content.tsx:273", "has": "<OwncastPlayer"}]` |  |  |  |  |  |  |  |
| Chat panel | schermata |  | Stream page | Browser | The list of chat messages and the field to write one. | web/components/chat/ChatContainer, web/components/chat/ChatTextField, web/components/chat/ChatUserMessage | `[{"at": "web/components/ui/Content/Content.tsx:378", "has": "<ChatContainer"}]` |  |  |  |  |  |  |  |
| Moderation menu | schermata |  | Stream page | Browser | The controls a moderator has on a message: hide it, ban its author, see the user's details. | web/components/chat/ChatModerationActionMenu, web/components/chat/ChatModerationDetailsModal, web/services/moderation-service.ts | `[{"at": "web/components/chat/ChatModerationActionMenu/ChatModerationActionMenu.tsx:57", "has": "removeMessage"}]` |  |  |  |  |  |  |  |
| Name change dialog | schermata |  | Stream page | Browser | Where a viewer changes display name and color. | web/components/modals/NameChangeModal | `[{"at": "web/components/modals/NameChangeModal/NameChangeModal.tsx:67", "has": "websocketService.send(nameChange)"}]` |  |  |  |  |  |  |  |
| Authenticate dialog | schermata |  | Stream page | Browser | Where a chat user proves an identity with IndieAuth or a Fediverse account. | web/components/modals/AuthModal, web/components/modals/IndieAuthModal, web/components/modals/FediAuthModal | `[{"at": "web/components/modals/AuthModal/AuthModal.tsx:45", "has": "<IndieAuthModal"}]` |  |  |  |  |  |  |  |
| Follow dialog | schermata |  | Stream page | Browser | Where a viewer gives a Fediverse account to follow the stream from it. | web/components/modals/FollowModal | `[{"at": "web/components/modals/FollowModal/FollowForm.tsx:46", "has": "fetch(ENDPOINT"}]` |  |  |  |  |  |  |  |
| Browser notifications dialog | schermata |  | Stream page | Browser | Where a viewer subscribes to go-live push notifications. | web/components/modals/BrowserNotifyModal, web/services/notifications-service.ts | `[{"at": "web/components/modals/BrowserNotifyModal/BrowserNotifyModal.tsx:247", "has": "saveNotificationRegistration"}]` |  |  |  |  |  |  |  |
| Followers tab | schermata |  | Stream page | Browser | The list of Fediverse followers. | web/components/ui/followers | `[{"at": "web/components/ui/Content/DesktopContent.tsx:64", "has": "<FollowerCollection"}]` |  |  |  |  |  |  |  |
| Streams tab | schermata |  | Stream page | Browser | The featured streams of other Owncast servers. | web/components/ui/StreamsTab, web/components/ui/StreamCard, web/hooks/useFederatedServers.tsx | `[{"at": "web/components/ui/Content/DesktopContent.tsx:70", "has": "<StreamsTab"}]` |  |  |  |  |  |  |  |
| Plugin tab | schermata |  | Stream page | Browser | A tab whose content a plugin contributes. | web/components/ui/PluginTabFrame | `[{"at": "web/components/ui/Content/Content.tsx:136", "has": "pluginTabs"}]` |  |  |  |  |  |  |  |
| Video embed | schermata |  | Viewer website | Browser | The player alone, for other sites. | web/pages/embed/video | `[{"at": "web/pages/embed/video/index.tsx:21", "has": "VideoEmbed"}]` |  |  |  |  |  |  | GET /embed/video |
| Read-only chat embed | schermata |  | Viewer website | Browser | The chat without a text field, for other sites. | web/pages/embed/chat/readonly | `[{"at": "web/pages/embed/chat/readonly/index.tsx:17", "has": "ReadOnlyChatEmbed"}]` |  |  |  |  |  |  | GET /embed/chat/readonly |
| Read/write chat embed | schermata |  | Viewer website | Browser | The whole chat, for other sites. | web/pages/embed/chat/readwrite | `[{"at": "web/pages/embed/chat/readwrite/index.tsx:23", "has": "ReadWriteChatEmbed"}]` |  |  |  |  |  |  | GET /embed/chat/readwrite |
| Viewer state | funzionalità |  | Viewer website |  | The client state of the site: server status and configuration, the chat socket, and the access token kept in local storage. | web/components/stores, web/services, web/utils/localStorage.ts | `[{"at": "web/components/stores/ClientConfigStore.tsx:384", "has": "new WebsocketService"}]` |  |  |  |  |  |  |  |
| Push service worker | funzionalità |  | Viewer website | Browser | The service worker that shows a push notification and opens the page. | web/public/serviceWorker.js, web/components/workers | `[{"at": "web/public/serviceWorker.js:10", "has": "'push'"}]` |  |  |  |  |  |  |  |
| Admin | applicazione |  | Owncast | Browser | The administration site, behind the administrator's basic authentication. | web/pages/admin, web/components/admin, web/components/layouts/AdminLayout.tsx | `[{"at": "web/components/layouts/AdminLayout.tsx:6", "has": "MainLayout"}, {"at": "webserver/router/router.go:74", "has": "/admin/*"}]` |  |  |  |  |  |  | GET /admin/* |
| Home | schermata |  | Admin | Browser | The state of the broadcast, recent warnings and news. | web/pages/admin/index.tsx, web/components/admin/Offline.tsx, web/components/admin/NewsFeed.tsx | `[{"at": "web/components/admin/MainLayout.tsx:258", "has": ">Home<"}]` |  |  |  |  |  |  | GET /admin |
| Stream title bar | schermata |  | Admin | Browser | The admin's header: live status, the stream title field and the menu. | web/components/admin/MainLayout.tsx, web/utils/server-status-context.tsx | `[{"at": "web/components/admin/MainLayout.tsx:465", "has": "TEXTFIELD_PROPS_STREAM_TITLE"}]` |  |  |  |  |  |  |  |
| Compose Post | schermata |  | Admin | Browser | The dialog to publish a post to the Fediverse followers. | web/components/admin/ComposeFederatedPost.tsx | `[{"at": "web/components/admin/ComposeFederatedPost.tsx:36", "has": "FEDERATION_MESSAGE_SEND"}]` |  |  |  |  |  |  |  |
| Viewer Info | schermata |  | Admin | Browser | Viewers over time and the clients that are playing now. | web/pages/admin/viewer-info.tsx, web/components/admin/PlaybackClientTable.tsx | `[{"at": "web/pages/admin/viewer-info.tsx:121", "has": "ViewerInfo.title"}]` |  |  |  |  |  |  | GET /admin/viewer-info |
| Users | schermata |  | Admin | Browser | Connected, all, moderator and banned chat users, and banned addresses. | web/pages/admin/users.tsx, web/components/admin/UserActionsDropdown.tsx, web/components/admin/BannedIPsTable.tsx, web/components/admin/ClientTable.tsx | `[{"at": "web/pages/admin/users.tsx:354", "has": "Admin.Users.pageTitle"}]` |  |  |  |  |  |  | GET /admin/users |
| Chat Messages | schermata |  | Admin | Browser | The recent chat messages, to hide or show. | web/pages/admin/chat/messages.tsx, web/components/admin/MessageVisiblityToggle.tsx | `[{"at": "web/pages/admin/chat/messages.tsx:224", "has": "Chat Messages"}]` |  |  |  |  |  |  | GET /admin/chat/messages |
| Emojis | schermata |  | Admin | Browser | The custom emoji of the chat. | web/pages/admin/chat/emojis.tsx | `[{"at": "web/components/admin/MainLayout.tsx:202", "has": ">Emojis<"}]` |  |  |  |  |  |  | GET /admin/chat/emojis |
| Followers | schermata |  | Admin | Browser | Followers, follow requests and blocked accounts. | web/pages/admin/federation/followers.tsx | `[{"at": "web/components/admin/MainLayout.tsx:283", "has": ">Followers<"}]` |  |  |  |  |  |  | GET /admin/federation/followers |
| Featured Streams | schermata |  | Admin | Browser | The Owncast servers this stream features, and the servers that ask to feature it. | web/pages/admin/config-featured.tsx, web/components/admin/FederatedServers, web/hooks/useFeatureRequests.tsx, web/hooks/useDirectoryFollowers.tsx | `[{"at": "web/pages/admin/config-featured.tsx:69", "has": "FeaturedStreams.pageTitle"}]` |  |  |  |  |  |  | GET /admin/config-featured |
| Configuration | schermata |  | Admin | Browser | The group of the settings screens. | web/pages/admin/config, web/pages/admin/config-video.tsx, web/pages/admin/config-chat.tsx, web/pages/admin/config-federation.tsx, web/pages/admin/config-notify.tsx, web/pages/admin/config-social-items.tsx | `[{"at": "web/components/admin/MainLayout.tsx:320", "has": "'Configuration'"}]` |  |  |  |  |  |  |  |
| General | schermata |  | Configuration | Browser | Name, description, logo, page content, appearance and custom scripting. | web/pages/admin/config/general, web/components/admin/config/general, web/components/admin/EditLogo.tsx, web/components/admin/EditFavicon.tsx, web/components/admin/EditCustomStyles.tsx, web/components/admin/EditCustomJavascript.tsx | `[{"at": "web/components/admin/MainLayout.tsx:232", "has": ">General<"}]` |  |  |  |  |  |  | GET /admin/config/general |
| Server Setup | schermata |  | Configuration | Browser | Server configuration, stream keys and S3 object storage. | web/pages/admin/config/server, web/components/admin/config/server, web/components/admin/EditInstanceDetails2.tsx, web/components/admin/ResetYP.tsx | `[{"at": "web/components/admin/MainLayout.tsx:236", "has": ">Server Setup<"}]` |  |  |  |  |  |  | GET /admin/config/server |
| Video configuration | schermata |  | Configuration | Browser | Output qualities, latency, codec and autoplay. | web/pages/admin/config-video.tsx, web/components/admin/CurrentVariantsTable.tsx, web/components/admin/VideoLatency.tsx, web/components/admin/CodecSelector.tsx, web/components/admin/AutoplaySelector.tsx | `[{"at": "web/pages/admin/config-video.tsx:16", "has": "Video configuration"}]` |  |  |  |  |  |  | GET /admin/config-video |
| Chat Settings | schermata |  | Configuration | Browser | The rules of the chat. | web/pages/admin/config-chat.tsx | `[{"at": "web/pages/admin/config-chat.tsx:188", "has": "Chat Settings"}]` |  |  |  |  |  |  | GET /admin/config-chat |
| Configure Social Features | schermata |  | Configuration | Browser | The federation settings. | web/pages/admin/config-federation.tsx | `[{"at": "web/pages/admin/config-federation.tsx:318", "has": "Configure Social Features"}]` |  |  |  |  |  |  | GET /admin/config-federation |
| Notifications | schermata |  | Configuration | Browser | Browser push and Discord go-live notices. | web/pages/admin/config-notify.tsx, web/components/admin/notification | `[{"at": "web/pages/admin/config-notify.tsx:79", "has": "<Title>Notifications"}]` |  |  |  |  |  |  | GET /admin/config-notify |
| Social Items | schermata |  | Configuration | Browser | The links to the streamer's social profiles; a page that the menu does not link. | web/pages/admin/config-social-items.tsx, web/components/admin/config/general/EditSocialLinks.tsx | `[{"at": "web/pages/admin/config-social-items.tsx:12", "has": "Social Items"}]` |  |  |  |  |  |  | GET /admin/config-social-items |
| Utilities | schermata |  | Admin | Browser | The group of the monitoring screens. | web/pages/admin/hardware-info.tsx, web/pages/admin/stream-health.tsx, web/pages/admin/logs.tsx, web/pages/admin/federation/actions.tsx, web/pages/admin/upgrade.tsx | `[{"at": "web/components/admin/MainLayout.tsx:326", "has": "'Utilities'"}]` |  |  |  |  |  |  |  |
| Hardware Info | schermata |  | Utilities | Browser | CPU, memory and disk use. | web/pages/admin/hardware-info.tsx | `[{"at": "web/pages/admin/hardware-info.tsx:59", "has": "HardwareInfo.title"}]` |  |  |  |  |  |  | GET /admin/hardware-info |
| Stream Performance | schermata |  | Utilities | Browser | Latency, errors, bandwidth and quality changes of the players. | web/pages/admin/stream-health.tsx, web/components/admin/StreamHealthOverview.tsx | `[{"at": "web/pages/admin/stream-health.tsx:268", "has": "Stream Performance"}]` |  |  |  |  |  |  | GET /admin/stream-health |
| Logs | schermata |  | Utilities | Browser | The recent log entries of the server. | web/pages/admin/logs.tsx, web/components/admin/LogTable.tsx | `[{"at": "web/components/admin/MainLayout.tsx:217", "has": ">Logs<"}]` |  |  |  |  |  |  | GET /admin/logs |
| Fediverse Actions | schermata |  | Utilities | Browser | The follows, likes and shares received. | web/pages/admin/federation/actions.tsx | `[{"at": "web/pages/admin/federation/actions.tsx:130", "has": "Fediverse Actions"}]` |  |  |  |  |  |  | GET /admin/federation/actions |
| Upgrade | schermata |  | Utilities | Browser | The newest release of Owncast. | web/pages/admin/upgrade.tsx | `[{"at": "web/pages/admin/upgrade.tsx:50", "has": "getGithubRelease"}]` |  |  |  |  |  |  | GET /admin/upgrade |
| Integrations | schermata |  | Admin | Browser | The group of the integration screens. | web/pages/admin/webhooks.tsx, web/pages/admin/access-tokens.tsx, web/pages/admin/actions.tsx | `[{"at": "web/components/admin/MainLayout.tsx:332", "has": "'Integrations'"}]` |  |  |  |  |  |  |  |
| Webhooks | schermata |  | Integrations | Browser | The addresses that receive events. | web/pages/admin/webhooks.tsx | `[{"at": "web/pages/admin/webhooks.tsx:317", "has": "Webhooks"}]` |  |  |  |  |  |  | GET /admin/webhooks |
| Access Tokens | schermata |  | Integrations | Browser | The tokens given to third-party integrations. | web/pages/admin/access-tokens.tsx | `[{"at": "web/pages/admin/access-tokens.tsx:248", "has": "Access Tokens"}]` |  |  |  |  |  |  | GET /admin/access-tokens |
| External Actions | schermata |  | Integrations | Browser | The buttons that open external pages or HTML on the stream page. | web/pages/admin/actions.tsx | `[{"at": "web/components/admin/MainLayout.tsx:191", "has": ">External Actions<"}]` |  |  |  |  |  |  | GET /admin/actions |
| Plugins | schermata |  | Admin | Browser | The installed plugins and the catalog to install others from. | web/pages/admin/plugins.tsx, web/components/admin/plugins, web/utils/plugins-context.tsx | `[{"at": "web/pages/admin/plugins.tsx:344", "has": "Plugins.pageTitle"}]` |  |  |  |  |  |  | GET /admin/plugins |
| Plugin configuration | schermata |  | Plugins | Browser | The settings of one plugin and, for a gate plugin, what the gate protects. | web/pages/admin/plugins/configure.tsx, web/components/admin/plugins/PluginConfigForm.tsx, web/components/admin/plugins/AuthGateSettingsForm.tsx | `[{"at": "web/components/admin/plugins/PluginConfigForm.tsx:52", "has": "pluginConfigUrl"}]` |  |  |  |  |  |  | GET /admin/plugins/configure |
| Help | schermata |  | Admin | Browser | Links to documentation and support, with the server's warnings. | web/pages/admin/help.tsx | `[{"at": "web/pages/admin/help.tsx:269", "has": "Help.title"}]` |  |  |  |  |  |  | GET /admin/help |
| Storybook | applicazione |  | Owncast | Browser | The catalog of the interface components, with one story beside each component; published at ui.owncast.online. | web/.storybook, web/stories | `[{"at": "web/package.json:25", "has": "storybook dev -p 6006"}]` |  |  |  |  |  |  |  |
| Streaming server | servizio o API |  | Owncast | Server machine | The Go program: RTMP ingest, HLS, HTTP API, chat, federation and plugins in one process. | main.go, config, webserver, services, auth, metrics, models, notifications, pluginhost, yp, utils, logging, static | `[{"at": "main.go:68", "has": "func main()"}]` |  |  |  |  |  |  |  |
| Web server | gateway |  | Streaming server |  | The HTTP listener on port 8080 and its router, with the viewer gate in front of every route. | webserver/router/router.go, webserver/router/middleware | `[{"at": "webserver/router/router.go:158", "has": "ListenAndServe"}]` |  |  |  |  |  |  |  |
| Pages and static files | servizio o API |  | Streaming server |  | The embedded website, the server-rendered metadata page for bots, images and scripts. | webserver/handlers/index.go, webserver/handlers/web.go, webserver/handlers/logo.go, webserver/handlers/favicon.go, webserver/handlers/images.go, webserver/handlers/customJavascript.go, webserver/handlers/robots.go, static/static.go, static/web, static/img | `[{"at": "webserver/router/router.go:90", "has": "h.IndexHandler"}, {"at": "static/static.go:17", "has": "go:embed"}]` |  |  |  |  |  |  | GET /*, GET /admin/*, GET /public/*, GET /img/emoji/*, GET /thumbnail.jpg, GET /preview.gif, GET /logo, GET /logo/external, GET /favicon.ico, GET /customjavascript, GET /robots.txt |
| HLS endpoint | servizio o API |  | Streaming server |  | The playlists and segments of the stream; each playlist request marks a viewer as active. | webserver/handlers/hls.go, webserver/handlers/hlsMetrics.go | `[{"at": "webserver/router/router.go:71", "has": "/hls/*"}]` |  |  |  |  |  |  | GET /hls/* |
| Viewer API | servizio o API |  | Streaming server |  | The public API of the stream page. | webserver/handlers/status.go, webserver/handlers/config.go, webserver/handlers/ping.go, webserver/handlers/video.go, webserver/handlers/followers.go, webserver/handlers/remoteFollow.go, webserver/handlers/notifications.go, webserver/handlers/cmcdCollector.go, webserver/handlers/playbackMetrics.go, webserver/handlers/emoji.go | `[{"at": "webserver/handlers/generated/generated.gen.go:5891", "has": "/status"}]` |  |  |  |  |  |  | GET /api/status, GET /api/config, GET /api/emoji, GET /api/socialplatforms, GET /api/video/variants, GET /api/ping, GET /api/followers, GET /api/federation/servers, POST /api/remotefollow, POST /api/notifications/register, GET /api/metrics/cmcd, POST /api/metrics/cmcd, POST /api/metrics/playback |
| Chat API | servizio o API |  | Streaming server |  | Registration of chat users, history and moderation by chat moderators. | webserver/handlers/chat.go, webserver/handlers/moderation.go, webserver/handlers/moderation | `[{"at": "webserver/handlers/generated/generated.gen.go:5903", "has": "/chat/register"}]` |  |  |  |  |  |  | GET /api/chat, POST /api/chat/register, POST /api/chat/messagevisibility, POST /api/chat/users/setenabled, GET /api/moderation/chat/user/{userId} |
| Sign-in API | servizio o API |  | Streaming server |  | The routes by which a chat user proves an identity, and those by which this server is an IndieAuth identity. | webserver/handlers/auth.go, webserver/handlers/auth | `[{"at": "webserver/handlers/generated/generated.gen.go:6596", "has": "/auth/indieauth"}]` |  |  |  |  |  |  | POST /api/auth/indieauth, GET /api/auth/indieauth/callback, GET /api/auth/provider/indieauth, POST /api/auth/provider/indieauth, POST /api/auth/fediverse, POST /api/auth/fediverse/verify |
| Integrations API | servizio o API |  | Streaming server |  | The API of third-party integrations, each route behind a scope of the access token. | webserver/handlers/integrations.go | `[{"at": "webserver/handlers/integrations.go:37", "has": "SendIntegrationChatMessage"}]` |  |  |  |  |  |  | POST /api/integrations/chat/system, POST /api/integrations/chat/system/client/{clientId}, POST /api/integrations/chat/user, POST /api/integrations/chat/send, POST /api/integrations/chat/action, POST /api/integrations/chat/messagevisibility, GET /api/integrations/status, POST /api/integrations/streamtitle, GET /api/integrations/chat, GET /api/integrations/clients, GET /api/integrations/moderation/chat/user/{userId} |
| Admin API | servizio o API |  | Streaming server |  | The API of the admin, behind the administrator's basic authentication. | webserver/handlers/admin.go, webserver/handlers/admin, webserver/handlers/configInterface.go | `[{"at": "webserver/handlers/admin.go:12", "has": "RequireAdminAuth"}]` |  |  |  |  |  |  |  |
| Monitoring API | servizio o API |  | Admin API |  | Status, viewers, hardware, logs and metrics, and the forced disconnection of the broadcast. | webserver/handlers/admin/status.go, webserver/handlers/admin/serverConfig.go, webserver/handlers/admin/viewers.go, webserver/handlers/admin/hardware.go, webserver/handlers/admin/logs.go, webserver/handlers/admin/video.go, webserver/handlers/admin/disconnect.go | `[{"at": "webserver/handlers/generated/generated.gen.go:5948", "has": "/admin/status"}]` |  |  |  |  |  |  | GET /api/admin/status, GET /api/admin/serverconfig, POST /api/admin/disconnect, GET /api/admin/viewersOverTime, GET /api/admin/viewers, GET /api/admin/viewers/playback, GET /api/admin/hardwarestats, GET /api/admin/logs, GET /api/admin/logs/warnings, GET /api/admin/metrics/video, GET /api/admin/prometheus |
| Chat and users API | servizio o API |  | Admin API |  | Messages, users, bans and emoji. | webserver/handlers/admin/chat.go, webserver/handlers/admin/users.go, webserver/handlers/admin/connectedClients.go, webserver/handlers/admin/emoji.go | `[{"at": "webserver/handlers/generated/generated.gen.go:6011", "has": "/admin/chat/users/setenabled"}]` |  |  |  |  |  |  | GET /api/admin/chat/clients, GET /api/admin/chat/messages, POST /api/admin/chat/messagevisibility, POST /api/admin/chat/users/setenabled, GET /api/admin/chat/users/disabled, POST /api/admin/chat/users/ipbans/create, POST /api/admin/chat/users/ipbans/remove, GET /api/admin/chat/users/ipbans, POST /api/admin/chat/users/setmoderator, GET /api/admin/chat/users/moderators, GET /api/admin/users, POST /api/admin/users/delete, POST /api/admin/emoji/upload, POST /api/admin/emoji/delete |
| Settings API | servizio o API |  | Admin API |  | One route for each setting of the server, 52 in all, and the reset of the directory registration. | webserver/handlers/configInterface.go, webserver/handlers/admin/config.go, webserver/handlers/admin/appearance.go, webserver/handlers/admin/notifications.go, webserver/handlers/admin/yp.go | `[{"at": "webserver/handlers/generated/generated.gen.go:6143", "has": "/admin/config/streamtitle"}]` |  |  |  |  |  |  | POST /api/admin/config/adminpass, POST /api/admin/config/streamkeys, POST /api/admin/config/pagecontent, POST /api/admin/config/streamtitle, POST /api/admin/config/name, POST /api/admin/config/serversummary, POST /api/admin/config/offlinemessage, POST /api/admin/config/welcomemessage, POST /api/admin/config/chat/disable, POST /api/admin/config/chat/joinmessagesenabled, POST /api/admin/config/chat/establishedusermode, POST /api/admin/config/chat/forbiddenusernames, POST /api/admin/config/chat/suggestedusernames, POST /api/admin/config/chat/spamprotectionenabled, POST /api/admin/config/chat/slurfilterenabled, POST /api/admin/config/chat/requireauthentication, POST /api/admin/config/video/codec, POST /api/admin/config/video/streamlatencylevel, POST /api/admin/config/video/streamoutputvariants, POST /api/admin/config/appearance, POST /api/admin/config/logo, POST /api/admin/config/favicon, DELETE /api/admin/config/favicon, POST /api/admin/config/tags, POST /api/admin/config/ffmpegpath, POST /api/admin/config/webserverport, POST /api/admin/config/webserverip, POST /api/admin/config/rtmpserverport, POST /api/admin/config/rtmpserverbindaddress, POST /api/admin/config/sockethostoverride, POST /api/admin/config/videoservingendpoint, POST /api/admin/config/nsfw, POST /api/admin/config/autoplay, POST /api/admin/config/directoryenabled, POST /api/admin/config/socialhandles, POST /api/admin/config/s3, POST /api/admin/config/serverurl, POST /api/admin/config/externalactions, POST /api/admin/config/customstyles, POST /api/admin/config/customjavascript, POST /api/admin/config/hideviewercount, POST /api/admin/config/disablesearchindexing, POST /api/admin/config/federation/enable, POST /api/admin/config/federation/private, POST /api/admin/config/federation/showengagement, POST /api/admin/config/federation/enablequotes, POST /api/admin/config/federation/hidefollowers, POST /api/admin/config/federation/username, POST /api/admin/config/federation/livemessage, POST /api/admin/config/federation/blockdomains, POST /api/admin/config/notifications/discord, POST /api/admin/config/notifications/browser, POST /api/admin/yp/reset |
| Federation API | servizio o API |  | Admin API |  | Followers, posts and featured servers. | webserver/handlers/admin/federation.go, webserver/handlers/admin/followers.go, webserver/handlers/admin/federatedservers.go | `[{"at": "webserver/handlers/generated/generated.gen.go:6101", "has": "/admin/followers/approve"}]` |  |  |  |  |  |  | GET /api/admin/followers, GET /api/admin/followers/pending, GET /api/admin/followers/blocked, GET /api/admin/followers/directory, POST /api/admin/followers/approve, POST /api/admin/followers/remove, POST /api/admin/federation/send, GET /api/admin/federation/actions, GET /api/admin/federation/servers, POST /api/admin/federation/servers, DELETE /api/admin/federation/servers/{id}, PUT /api/admin/federation/servers/{id}/reorder, GET /api/admin/federation/feature-requests |
| Webhooks and tokens API | servizio o API |  | Admin API |  | Registration of webhooks and of access tokens. | webserver/handlers/admin/webhooks.go, webserver/handlers/admin/externalAPIUsers.go | `[{"at": "webserver/handlers/generated/generated.gen.go:6473", "has": "/admin/webhooks/create"}]` |  |  |  |  |  |  | GET /api/admin/webhooks, POST /api/admin/webhooks/delete, POST /api/admin/webhooks/create, GET /api/admin/accesstokens, POST /api/admin/accesstokens/delete, POST /api/admin/accesstokens/create |
| Plugins API | servizio o API |  | Admin API |  | Plugin installation, activation and configuration, mounted beside the generated API. | pluginhost/pluginhost.go::AdminHandler, pluginhost/registry.go | `[{"at": "pluginhost/pluginhost.go:904", "has": "/api/admin/plugins"}]` |  |  |  |  |  |  | GET /api/admin/plugins, POST /api/admin/plugins, POST /api/admin/plugins/{slug}/{action}, GET /api/admin/plugins/{slug}/config, POST /api/admin/plugins/{slug}/config, GET /api/admin/plugins/{slug}/auth-settings, POST /api/admin/plugins/{slug}/auth-settings, GET /api/admin/plugins/{slug}/instructions, GET /api/admin/plugin-registry/list, POST /api/admin/plugin-registry/install, GET /api/plugins/actions, GET /api/plugins/{slug}/icon |
| Plugin pages | servizio o API |  | Streaming server |  | The files, dynamic pages and event streams that plugins serve. | services/plugins/server.go, services/plugins/sse.go | `[{"at": "webserver/router/router.go:86", "has": "/plugins/*"}]` |  |  |  |  |  |  | GET /plugins/* |
| Fediverse endpoints | servizio o API |  | Streaming server |  | The ActivityPub actor, inbox, outbox and objects, WebFinger and NodeInfo. | services/activitypub/controllers, webserver/router/middleware/activityPub.go | `[{"at": "webserver/router/router.go:77", "has": "/federation/user/*"}]` |  |  |  |  |  |  | GET /federation/user/*, POST /federation/user/{account}/inbox, GET /federation/*, GET /.well-known/webfinger, GET /.well-known/host-meta, GET /.well-known/nodeinfo, GET /.well-known/x-nodeinfo2, GET /nodeinfo/2.0, GET /api/v1/instance |
| Directory endpoint | servizio o API |  | Streaming server |  | The stream's details for the public directory. | yp/api.go | `[{"at": "webserver/handlers/generated/generated.gen.go:5915", "has": "/yp"}]` |  |  |  |  |  |  | GET /api/yp |
| Video pipeline | funzionalità |  | Streaming server |  | From the inbound broadcast to the playable HLS files. | services/rtmp, services/stream, services/transcoder, services/storage | `[{"at": "services/stream/engine.go:64", "has": "e.rtmp.Start"}]` |  |  |  |  |  |  |  |
| RTMP ingest | servizio o API |  | Video pipeline |  | The RTMP listener on port 1935: checks the stream key and accepts one broadcast at a time. | services/rtmp | `[{"at": "services/rtmp/rtmp.go:49", "has": "HandleNetConn"}]` |  |  |  |  |  |  |  |
| Stream service | funzionalità |  | Video pipeline |  | The life of a broadcast: online and offline transitions, viewers, peaks and announcements. | services/stream | `[{"at": "services/stream/stream.go:174", "has": "applyStreamOnline"}]` |  |  |  |  |  |  |  |
| Transcoder | funzionalità |  | Video pipeline |  | Builds the ffmpeg command for the configured qualities and codec and runs it. | services/transcoder/transcoder.go, services/transcoder/codecs.go, services/transcoder/utils.go | `[{"at": "services/transcoder/transcoder.go:148", "has": "Start(shouldLog"}]` |  |  |  |  |  |  |  |
| Segment receiver | servizio o API |  | Video pipeline |  | The local HTTP listener to which ffmpeg uploads playlists and segments. | services/transcoder/fileWriterReceiverService.go, services/transcoder/hlsHandler.go | `[{"at": "services/transcoder/fileWriterReceiverService.go:50", "has": "uploadHandler"}]` |  |  |  |  |  |  | PUT /{variant}/{file} |
| Video storage | funzionalità |  | Video pipeline |  | The storage provider, local disk or S3, and the rewriting of the master playlist. | services/storage | `[{"at": "services/stream/storage.go:13", "has": "NewS3Storage"}]` |  |  |  |  |  |  |  |
| Thumbnail generator | lavoro a orario |  | Video pipeline |  | Every 20 seconds while live, makes a thumbnail and an animated preview from the newest segment. | services/transcoder/thumbnailGenerator.go | `[{"at": "services/transcoder/thumbnailGenerator.go:42", "has": "20 * time.Second"}]` |  |  |  |  |  |  |  |
| Old segment cleanup | lavoro a orario |  | Video pipeline |  | Every minute while live, removes the segments that are no longer referenced. | services/stream/stream.go::startOnlineCleanupTimer, services/storage/localCleanup.go | `[{"at": "services/stream/stream.go:305", "has": "1 * time.Minute"}]` |  |  |  |  |  |  |  |
| Offline reset | lavoro a orario |  | Video pipeline |  | Five minutes after the broadcast ends, wipes the HLS files and shows the offline clip. | services/stream/stream.go::StartOfflineCleanupTimer | `[{"at": "services/stream/stream.go:287", "has": "5 * time.Minute"}]` |  |  |  |  |  |  |  |
| Inactive viewer cleanup | lavoro a orario |  | Video pipeline |  | Every 5 seconds, drops the viewers who stopped requesting video. | services/stream/stats.go::pruneViewerCount | `[{"at": "services/stream/stats.go:27", "has": "5 * time.Second"}]` |  |  |  |  |  |  |  |
| Statistics save | lavoro a orario |  | Video pipeline |  | Every minute, saves the viewer peaks and the last disconnect time. | services/stream/stats.go::saveStats | `[{"at": "services/stream/stats.go:20", "has": "1 * time.Minute"}]` |  |  |  |  |  |  |  |
| HLS folder | filesystem |  | Video pipeline |  | data/hls: playlists and segments of the current broadcast. | config/constants.go::HLSStoragePath, services/transcoder/fileWriterReceiverService.go | `[{"at": "config/constants.go:43", "has": "HLSStoragePath"}]` |  |  |  |  |  |  |  |
| Temporary folder | filesystem |  | Video pipeline |  | data/tmp: thumbnail, preview and the offline clip; recreated at every start. | config/config.go::TempDir, services/transcoder/thumbnailGenerator.go | `[{"at": "config/config.go:70", "has": "./data/tmp"}]` |  |  |  |  |  |  |  |
| Chat server | servizio o API |  | Streaming server |  | The websocket server of the chat: connections, filters, rate limits, broadcast. | services/chat | `[{"at": "webserver/router/router.go:64", "has": "/ws"}, {"at": "services/chat/server.go:346", "has": "upgrader.Upgrade"}]` |  |  |  |  |  |  | GET /ws |
| Old message cleanup | lavoro a orario |  | Chat server |  | At start and every 5 minutes, deletes the chat messages older than two hours. | services/chat/pruner.go, services/chat/persistence.go | `[{"at": "services/chat/persistence.go:12", "has": "5 * time.Minute"}]` |  |  |  |  |  |  |  |
| Federation | funzionalità |  | Streaming server |  | The ActivityPub side: one actor that can be followed, posts, engagement and featured streams. | services/activitypub, services/stalefeaturedcheckservice | `[{"at": "services/activitypub/activitypub.go:66", "has": "func New(deps Deps)"}]` |  |  |  |  |  |  |  |
| Inbox queue | coda |  | Federation |  | In-memory queue and workers that verify and handle inbound activities. | services/activitypub/inbox | `[{"at": "services/activitypub/inbox/service.go:89", "has": "s.queue <- Job{req}"}]` |  |  |  |  |  |  |  |
| Outbox | funzionalità |  | Federation |  | Builds the posts, pings, follows and replies that leave the server. | services/activitypub/outbox, services/activitypub/requests, services/activitypub/apmodels | `[{"at": "services/activitypub/outbox/outbox.go:79", "has": "SendLive"}]` |  |  |  |  |  |  |  |
| Delivery queue | coda |  | Federation | Federation delivery | Durable queue and workers that sign and deliver outbound activities, with retries and per-domain backoff. | services/activitypub/workerpool | `[{"at": "services/activitypub/workerpool/outbound.go:220", "has": "dispatch()"}]` |  |  |  |  |  |  |  |
| Remote account resolver | funzionalità |  | Federation |  | Finds remote accounts, actors and keys, and signs the requests. | services/activitypub/resolvers, services/activitypub/webfinger, services/activitypub/utils, services/activitypub/crypto | `[{"at": "services/activitypub/resolvers/resolve.go:51", "has": "ResolveIRI"}]` |  |  |  |  |  |  |  |
| Live ping to directories | lavoro a orario |  | Federation |  | At go-live and every 5 minutes, tells the servers that feature this stream that it is live. | services/activitypub/outbox/ticker.go, services/activitypub/outbox/ping.go | `[{"at": "services/activitypub/outbox/ticker.go:26", "has": "StreamPingInterval"}]` |  |  |  |  |  |  |  |
| Follower validation | lavoro a orario |  | Federation |  | Every hour, checks five followers and removes those unreachable for seven days. | services/activitypub/jobs | `[{"at": "services/activitypub/jobs/followervalidation.go:70", "has": "NewTicker(interval)"}]` |  |  |  |  |  |  |  |
| Stale stream check | lavoro a orario |  | Federation |  | Every minute, marks offline the featured servers that stopped pinging. | services/stalefeaturedcheckservice | `[{"at": "services/stalefeaturedcheckservice/service.go:57", "has": "checkInterval"}]` |  |  |  |  |  |  |  |
| Webhook delivery | coda |  | Streaming server |  | In-memory queue and workers that sign and post events to the registered webhooks. | services/webhooks | `[{"at": "services/webhooks/workerpool.go:100", "has": "s.queue <- Job"}]` |  |  |  |  |  |  |  |
| Go-live notifications | funzionalità |  | Streaming server |  | The notices sent two minutes after the stream goes live: browser push and Discord. | services/notifications, notifications | `[{"at": "services/notifications/service.go:119", "has": "Notify()"}]` |  |  |  |  |  |  |  |
| Directory ping | lavoro a orario |  | Streaming server |  | Every 4 minutes while live, announces the server to the Owncast Directory. | yp/yp.go | `[{"at": "yp/yp.go:85", "has": "pingInterval"}]` |  |  |  |  |  |  |  |
| Event dispatcher | funzionalità |  | Streaming server |  | In-process events: webhooks and federation publish, plugins listen and filter. | services/dispatcher | `[{"at": "services/dispatcher/dispatcher.go:71", "has": "Publish"}]` |  |  |  |  |  |  |  |
| Plugin host | funzionalità |  | Streaming server |  | Runs WebAssembly plugins in a sandbox and gives them host functions by permission. | pluginhost, services/plugins | `[{"at": "pluginhost/pluginhost.go:745", "has": "func New(ctx"}, {"at": "services/plugins/manager.go:1804", "has": "extism.NewPlugin"}]` |  |  |  |  |  |  |  |
| Viewer gate | autenticazione |  | Plugin host |  | When a gate plugin is enabled, lets in only visitors with a signed session cookie. | pluginhost/authgate.go, services/plugins/authsession.go | `[{"at": "pluginhost/authgate.go:249", "has": "AuthGateMiddleware"}]` |  |  |  |  |  |  |  |
| Plugin folder scan | lavoro a orario |  | Plugin host |  | Every 2 seconds, looks for plugins added, changed or removed. | services/plugins/manager.go::scanLoop | `[{"at": "services/plugins/manager.go:1392", "has": "m.scanInterval"}]` |  |  |  |  |  |  |  |
| Plugin tick | lavoro a orario |  | Plugin host |  | Every second, sends a tick to the plugins that subscribe. | pluginhost/pluginhost.go::New | `[{"at": "pluginhost/pluginhost.go:827", "has": "time.NewTicker(time.Second)"}]` |  |  |  |  |  |  |  |
| Plugin timers | lavoro a orario |  | Plugin host |  | The timers that plugins ask the host to run. | services/plugins/timer.go | `[{"at": "services/plugins/timer.go:103", "has": "time.AfterFunc"}]` |  |  |  |  |  |  |  |
| Plugin folder | filesystem |  | Plugin host |  | data/plugins: the installed plugin packages. | pluginhost/pluginhost.go::pluginsDir, services/plugins/manager.go::atomicWritePackage | `[{"at": "pluginhost/pluginhost.go:746", "has": "\"plugins\""}]` |  |  |  |  |  |  |  |
| Plugin storage folder | filesystem |  | Plugin host |  | The files and the private SQLite database of each plugin. | pluginhost/sqlite.go, pluginhost/pluginhost.go::FSWrite | `[{"at": "pluginhost/pluginhost.go:755", "has": "pluginStorageRootDirName"}]` |  |  |  |  |  |  |  |
| Public files folder | filesystem |  | Streaming server |  | data/public: files served under /public, and uploads of plugins. | config/constants.go::PublicFilesPath, pluginhost/pluginhost.go::uploadPluginAsset | `[{"at": "config/constants.go:49", "has": "PublicFilesPath"}]` |  |  |  |  |  |  |  |
| Access control | autenticazione |  | Streaming server |  | The checks of the administrator's basic authentication, of the chat user token and of the integration token. | webserver/router/middleware/auth.go, webserver/router/middleware/adminsession.go | `[{"at": "webserver/router/middleware/auth.go:115", "has": "RequireAdminAuth"}]` |  |  |  |  |  |  |  |
| IndieAuth sign-in | autenticazione |  | Streaming server |  | IndieAuth as a client, for chat users, and as a provider, for the streamer. | auth/indieauth | `[{"at": "auth/indieauth/client.go:20", "has": "StartAuthFlow"}]` |  |  |  |  |  |  |  |
| Fediverse sign-in | autenticazione |  | Streaming server |  | One-time codes sent as direct messages to a Fediverse account. | auth/fediverse | `[{"at": "auth/fediverse/fediverse.go:73", "has": "RegisterFediverseOTP"}]` |  |  |  |  |  |  |  |
| Expired sign-in cleanup | lavoro a orario |  | Streaming server |  | Every 10 minutes, forgets the pending IndieAuth and Fediverse requests that expired. | auth/fediverse/fediverse.go::runExpiredRequestPruner, auth/indieauth/service.go::runExpiredRequestPruner | `[{"at": "auth/fediverse/fediverse.go:57", "has": "registrationTimeout"}, {"at": "auth/indieauth/service.go:47", "has": "registrationTimeout"}]` |  |  |  |  |  |  |  |
| Metrics | funzionalità |  | Streaming server |  | Hardware, playback and viewer metrics, alerts and Prometheus gauges. | metrics | `[{"at": "metrics/metrics.go:150", "has": "Start()"}]` |  |  |  |  |  |  |  |
| Hardware polling | lavoro a orario |  | Metrics |  | Every 2 minutes, reads CPU, memory and disk and warns when they are high. | metrics/hardware.go, metrics/alerting.go | `[{"at": "metrics/metrics.go:166", "has": "hardwareMetricsPollingInterval"}]` |  |  |  |  |  |  |  |
| Playback polling | lavoro a orario |  | Metrics |  | Every 2 minutes, summarizes the players' reports into the stream's health. | metrics/playback.go, metrics/healthOverview.go, metrics/playbackClients.go | `[{"at": "metrics/metrics.go:172", "has": "playbackMetricsPollingInterval"}]` |  |  |  |  |  |  |  |
| Viewer count polling | lavoro a orario |  | Metrics |  | Every 2 minutes, records the number of viewers and of chat clients. | metrics/viewers.go | `[{"at": "metrics/viewers.go:19", "has": "viewerMetricsPollingInterval"}]` |  |  |  |  |  |  |  |
| Viewer metrics store | filesystem |  | Metrics |  | data/metrics: the time series of viewers. | metrics/viewers.go::startViewerCollectionMetrics | `[{"at": "metrics/viewers.go:13", "has": "./data/metrics"}]` |  |  |  |  |  |  |  |
| Settings | funzionalità |  | Streaming server |  | Every setting of the server, kept in the database with defaults. | persistence/configrepository | `[{"at": "persistence/configrepository/defaults.go:11", "has": "PopulateDefaults"}]` |  |  |  |  |  |  |  |
| GeoIP lookup | funzionalità |  | Streaming server |  | The country and region of a viewer's address. | services/geoip | `[{"at": "services/geoip/geoip.go:40", "has": "GetGeoFromIP"}]` |  |  |  |  |  |  |  |
| GeoIP database | filesystem |  | Streaming server |  | data/GeoLite2-City.mmdb: an optional MaxMind file that the streamer adds. | services/geoip/geoip.go::geoIPDatabasePath | `[{"at": "services/geoip/geoip.go:16", "has": "GeoLite2-City.mmdb"}]` |  |  |  |  |  |  |  |
| Emoji folder | filesystem |  | Streaming server |  | data/emoji: the emoji of the chat. | config/constants.go::CustomEmojiPath, services/datastore/emoji.go | `[{"at": "config/constants.go:46", "has": "CustomEmojiPath"}]` |  |  |  |  |  |  |  |
| Logo and favicon files | filesystem |  | Streaming server |  | The images of the server in the data folder. | webserver/handlers/admin/config.go::SetLogo, webserver/handlers/logo.go | `[{"at": "webserver/handlers/admin/config.go:255", "has": "\"logo\"+extension"}]` |  |  |  |  |  |  |  |
| Log files | filesystem |  | Streaming server |  | data/logs: the server's log and ffmpeg's log. | logging | `[{"at": "config/config.go:69", "has": "./data/logs"}]` |  |  |  |  |  |  |  |
| Backup folder | filesystem |  | Streaming server |  | data/backup: compressed dumps of the database. | config/config.go::BackupDirectory, utils/backup.go | `[{"at": "config/config.go:71", "has": "\"backup\""}]` |  |  |  |  |  |  |  |
| Database backup | lavoro a orario |  | Streaming server |  | Every hour, dumps the database and keeps a day of copies. | services/datastore/data.go::backupDatabaseAt, utils/backup.go::Backup | `[{"at": "services/datastore/data.go:79", "has": "time.Hour"}]` |  |  |  |  |  |  |  |
| Database | database |  | Owncast | Database file | The SQLite database of the server, with its schema migrations and its repositories. | db, persistence, services/datastore | `[{"at": "services/datastore/data.go:55", "has": "sqlite3"}]` |  |  |  |  |  |  |  |
| Database file | filesystem |  | Database |  | data/owncast.db, or the file given on the command line. | config/config.go::DatabaseFilePath, services/datastore/data.go | `[{"at": "config/config.go:68", "has": "data/owncast.db"}]` |  |  |  |  |  |  |  |
| Schema migrations | altro |  | Database |  | The migrations applied at every start, with a bridge from the schema before goose. | persistence/migrations, persistence/legacymigrations | `[{"at": "persistence/migrations/migrations.go:67", "has": "goose.Up"}]` |  |  |  |  |  |  |  |
| Setting | entità |  | Database | Database file | One value of the server's configuration (table datastore); plugins keep their values here too. | persistence/migrations/00001_init.sql, services/datastore/datastore.go, models/configEntry.go | `[{"at": "persistence/migrations/00001_init.sql:28", "has": "datastore"}]` |  |  |  |  |  |  |  |
| Chat user | entità |  | Database | Database file | A person in chat, or an integration or plugin bot (table users). | persistence/userrepository/userrepository.go, models/user.go | `[{"at": "persistence/migrations/00001_init.sql:42", "has": "users"}]` |  |  |  |  |  |  |  |
| Access token | entità |  | Database | Database file | The token of a chat user or of an integration (table user_access_tokens). | persistence/userrepository/userrepository.go::AddAccessTokenForUser, models/externalAPIUser.go | `[{"at": "persistence/migrations/00001_init.sql:60", "has": "user_access_tokens"}]` |  |  |  |  |  |  |  |
| Chat message | entità |  | Database | Database file | A message or event of the chat (table messages). | persistence/chatmessagerepository | `[{"at": "persistence/migrations/00001_init.sql:117", "has": "messages"}]` |  |  |  |  |  |  |  |
| Linked identity | entità |  | Database | Database file | An IndieAuth, Fediverse or plugin identity of a chat user (table auth). | persistence/userrepository/userrepository.go::AddAuth, models/auth.go, persistence/migrations/00004_linked_identities.sql | `[{"at": "persistence/migrations/00001_init.sql:138", "has": "auth"}]` |  |  |  |  |  |  |  |
| Banned address | entità |  | Database | Database file | An IP address that may not chat (table ip_bans). | persistence/authrepository/bans.go | `[{"at": "persistence/migrations/00001_init.sql:148", "has": "ip_bans"}]` |  |  |  |  |  |  |  |
| Webhook | entità |  | Database | Database file | An address and the events it receives (table webhooks). | persistence/webhookrepository, models/webhook.go | `[{"at": "persistence/migrations/00001_init.sql:34", "has": "webhooks"}]` |  |  |  |  |  |  |  |
| Follower | entità |  | Database | Database file | A Fediverse account or a directory server that follows the stream (table ap_followers). | services/activitypub/persistence/followersrepository, models/follower.go | `[{"at": "persistence/migrations/00001_init.sql:67", "has": "ap_followers"}]` |  |  |  |  |  |  |  |
| Federated post | entità |  | Database | Database file | An object this server published (table ap_outbox). | services/activitypub/persistence/persistence.go::AddToOutbox | `[{"at": "persistence/migrations/00001_init.sql:87", "has": "ap_outbox"}]` |  |  |  |  |  |  |  |
| Fediverse activity | entità |  | Database | Database file | An activity received and accepted (table ap_accepted_activities). | services/activitypub/persistence/persistence.go::SaveInboundFediverseActivity, models/federatedActivity.go | `[{"at": "persistence/migrations/00001_init.sql:100", "has": "ap_accepted_activities"}]` |  |  |  |  |  |  |  |
| Federation delivery | entità |  | Database | Database file | An outbound activity waiting for delivery (table ap_delivery_queue). | persistence/migrations/00006_activitypub_delivery_queue.sql, services/activitypub/workerpool/outbound.go | `[{"at": "persistence/migrations/00006_activitypub_delivery_queue.sql:3", "has": "ap_delivery_queue"}]` |  |  |  |  |  |  |  |
| Featured server | entità |  | Database | Database file | An Owncast server this stream follows, with its live state (table federated_servers). | persistence/federatedserversrepository, models/federatedserver.go, persistence/migrations/00002_featured_streams.sql | `[{"at": "persistence/migrations/00002_featured_streams.sql:10", "has": "federated_servers"}]` |  |  |  |  |  |  |  |
| Push subscription | entità |  | Database | Database file | A browser that asked for go-live notices (table notifications). | persistence/notificationsrepository, models/notification.go | `[{"at": "persistence/migrations/00001_init.sql:109", "has": "notifications"}]` |  |  |  |  |  |  |  |
| Automated tests | altro |  | Owncast |  | The test packages that start a real server, beside the unit tests that live with the code. | test, web/tests | `[{"at": "test/automated/tools.sh:70", "has": "start_owncast"}]` |  |  |  |  |  |  |  |
| API tests | altro |  | Automated tests |  | Jest tests of the HTTP API, checked against the OpenAPI description. | test/automated/api | `[{"at": "test/automated/api/package.json:7", "has": "jest *.test.js"}]` |  |  |  |  |  |  |  |
| Viewer gate tests | altro |  | Automated tests |  | Jest tests of gate plugins, with a fake OAuth server. | test/automated/auth | `[{"at": "test/automated/auth/package.json:5", "has": "jest *.test.js"}]` |  |  |  |  |  |  |  |
| Browser tests | altro |  | Automated tests |  | Cypress tests of the viewer website and of the admin, on desktop and mobile sizes. | test/automated/browser | `[{"at": "test/automated/browser/run.sh:104", "has": "npx cypress run"}]` |  |  |  |  |  |  |  |
| HLS tests | altro |  | Automated tests |  | Jest tests of the served playlists, on local disk and on S3. | test/automated/hls | `[{"at": "test/automated/hls/package.json:7", "has": "jest --bail"}]` |  |  |  |  |  |  |  |
| Plugin tests | altro |  | Automated tests |  | Jest tests of plugins built from the SDK, and of a native Rust plugin. | test/automated/plugins | `[{"at": "test/automated/plugins/package.json:7", "has": "jest *.test.js"}]` |  |  |  |  |  |  |  |
| Federation tests | altro |  | Automated tests |  | Shell tests of federation between real servers behind a local HTTPS proxy. | test/automated/activitypub | `[{"at": "test/automated/activitypub/run.sh:49", "has": "docker run"}]` |  |  |  |  |  |  |  |
| Upgrade tests | altro |  | Automated tests |  | Runs the last release and then the current code on the same data. | test/automated/upgrades | `[{"at": "test/automated/upgrades/run.sh:153", "has": "Owncast upgrade test"}]` |  |  |  |  |  |  |  |
| Screenshot job | altro |  | Automated tests |  | Takes screenshots of a running server on real browsers. | test/automated/screenshots | `[{"at": "test/automated/screenshots/run.sh:32", "has": "node index.js"}]` |  |  |  |  |  |  |  |
| Load tests | altro |  | Automated tests |  | Load scenarios for HTTP, HLS and chat, and scripts that fill a local server with a test stream, messages and content. | test/load, test/fakeChat.js, test/ocTestStream.sh, test/populateContent.sh | `[{"at": "test/load/hls.yaml:2", "has": "localhost:8080"}]` |  |  |  |  |  |  |  |
| Web unit tests | altro |  | Automated tests |  | Jest tests of the web code. | web/tests, web/jest.config.js | `[{"at": "web/package.json:28", "has": "\"jest\""}]` |  |  |  |  |  |  |  |
| Build and release | altro |  | Owncast |  | The workflows, builds, code generators and packages of the project. | .github, build, Earthfile, Dockerfile, Makefile, tools, lefthook.yml, openapi.yaml, docs/api, contrib | `[{"at": "Earthfile:123", "has": "package:"}]` |  |  |  |  |  |  |  |
| Web bundle build | altro |  | Build and release |  | Builds the website and copies it into static/web, which the server embeds. | build/web/bundleWeb.sh, web/next.config.js, web/build-scripts | `[{"at": "build/web/bundleWeb.sh:54", "has": "../static/web"}]` |  |  |  |  |  |  |  |
| Nightly build | altro |  | Build and release |  | Builds images and binaries for six platforms. | .github/workflows/container.yaml, Earthfile, build/develop/container.sh | `[{"at": ".github/workflows/container.yaml:18", "has": "0 2 * * *"}]` |  |  |  |  |  |  |  |
| API code generator | altro |  | Build and release |  | Generates the Go routes and types from the OpenAPI description. | openapi.yaml, build/gen-api.sh, webserver/handlers/generated | `[{"at": "build/gen-api.sh:33", "has": "oapi-codegen"}]` |  |  |  |  |  |  |  |
| Query code generator | altro |  | Build and release |  | Generates the typed queries from SQL. | sqlc.yaml, db/query.sql, db/query.sql.go | `[{"at": "sqlc.yaml:5", "has": "db/query.sql"}]` |  |  |  |  |  |  |  |
| API documentation page | schermata |  | Build and release | Browser | The generated reference of the HTTP API. | docs/api/index.html, docs/api/redocly.yaml | `[{"at": ".github/workflows/generate-api-documentation.yaml:25", "has": "docs/api/index.html"}]` |  |  |  |  |  |  |  |
| Interface texts | altro |  | Build and release |  | The English texts extracted from the code and their translations. | web/i18n, web/scripts/i18n-extract.js, crowdin.yml | `[{"at": "web/package.json:32", "has": "i18n-extract.js"}]` |  |  |  |  |  |  |  |
| License list | altro |  | Build and release |  | The licenses of the Go and web dependencies. | build/generate-licenses.mjs, THIRD-PARTY-LICENSES.txt | `[{"at": "build/generate-licenses.mjs:9", "has": "THIRD-PARTY-LICENSES.txt"}]` |  |  |  |  |  |  |  |

## 4. Flows

### Live broadcast

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Streamer, Broadcasting software, RTMP ingest, Setting, Stream service, Transcoder, FFmpeg, Segment receiver, HLS folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento hardware | RTMP ingest | an encoder connects over RTMP |

**Effects**

| node | what |
| --- | --- |
| HLS folder | the playable stream |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Broadcasting software | live video | usa | README.md:87 | OBS, Streamlabs |
| 2 | Broadcasting software | RTMP ingest | live video with the stream key | trasferisce | services/rtmp/rtmp.go:49 | HandleNetConn |
| 3 | Setting | RTMP ingest | valid stream keys | legge | services/rtmp/rtmp.go:69 | GetStreamKeys |
| 4 | RTMP ingest | Stream service | accepted broadcast | attiva | services/rtmp/rtmp.go:92 | setStreamAsConnected(rtmpOut) |
| 5 | Stream service | Transcoder | inbound stream and output settings | chiama | services/stream/stream.go:153 | s.transcoder.Start(true) |
| 6 | Transcoder | FFmpeg | video on standard input and the command | attiva | services/transcoder/transcoder.go:160 | exec.Command |
| 7 | FFmpeg | Segment receiver | HLS playlists and segments | trasferisce | services/transcoder/transcoder.go:286 | "PUT" |
| 8 | Segment receiver | HLS folder | playlists and segments | scrive | services/transcoder/fileWriterReceiverService.go:96 | root.Create |

### Video upload to object storage

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Segment receiver, Video storage, Setting, HLS folder, AWS S3 or a compatible object store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Segment receiver | ffmpeg uploads a segment while S3 storage is enabled |

**Effects**

| node | what |
| --- | --- |
| AWS S3 or a compatible object store | the stream served from the bucket |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Segment receiver | Video storage | written segment | chiama | services/transcoder/hlsHandler.go:14 | Storage.SegmentWritten |
| 2 | Setting | Video storage | S3 configuration | legge | services/storage/s3Storage.go:74 | GetS3Config |
| 3 | HLS folder | Video storage | segment or playlist | legge | services/storage/s3Storage.go:158 | os.Open |
| 4 | Video storage | AWS S3 or a compatible object store | segment or playlist | trasferisce | services/storage/s3Storage.go:194 | PutObject |

### Go-live reactions

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Stream service, Chat server, Webhook delivery, Directory ping, Live ping to directories, Old segment cleanup |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento hardware | Stream service | a broadcast is accepted |

**Effects**

| node | what |
| --- | --- |
| Chat server | chat users see that the stream starts |
| Webhook delivery | webhooks receive the start event |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stream service | Directory ping | start of the pings | attiva | services/stream/stream.go:187 | s.yp.Start() |
| 2 | Stream service | Webhook delivery | stream started event | chiama | services/stream/stream.go:194 | models.StreamStarted |
| 3 | Stream service | Chat server | starting notice and welcome message | chiama | services/stream/stream.go:196 | SendSystemAction |
| 4 | Stream service | Live ping to directories | start of the pings | attiva | services/stream/stream.go:210 | StartStreamPingTicker |
| 5 | Stream service | Old segment cleanup | start of the cleanup | attiva | services/stream/stream.go:184 | startOnlineCleanupTimer |

### Stream ending

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | FFmpeg, Stream service, Chat server, Live ping to directories, Temporary folder, HLS folder, Offline reset, Webhook delivery, Setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento hardware | Stream service | the broadcast stops and ffmpeg exits |

**Effects**

| node | what |
| --- | --- |
| HLS folder | viewers see the offline clip |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | FFmpeg | Stream service | end of the transcoding | attiva | services/transcoder/transcoder.go:192 | TranscoderCompleted(err) |
| 2 | Stream service | Chat server | ending notice | chiama | services/stream/stream.go:224 | The stream is ending |
| 3 | Stream service | Live ping to directories | offline activity | chiama | services/stream/stream.go:241 | SendStreamGoingOffline |
| 4 | Stream service | Temporary folder | offline clip | scrive | services/stream/offline.go:98 | os.CreateTemp |
| 5 | Stream service | HLS folder | offline clip at the end of each quality | scrive | services/stream/offline.go:56 | utils.Copy |
| 6 | Stream service | Offline reset | timer of five minutes | attiva | services/stream/stream.go:277 | StartOfflineCleanupTimer |
| 7 | Stream service | Setting | viewer peaks and end time | scrive | services/stream/stats.go:155 | SetPeakOverallViewerCount |
| 8 | Stream service | Webhook delivery | stream stopped event | chiama | services/stream/stream.go:281 | models.StreamStopped |

### Offline state restore

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Offline reset, HLS folder, Transcoder, FFmpeg, Temporary folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Offline reset | five minutes after the stream ended |

**Effects**

| node | what |
| --- | --- |
| HLS folder | only the offline stream is left |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Offline reset | HLS folder | removal of the old files | scrive | services/stream/stream.go:291 | resetDirectories |
| 2 | Offline reset | Transcoder | offline clip | chiama | services/stream/stream.go:105 | offlineTranscoder.Start(false) |
| 3 | Offline reset | Temporary folder | logo as thumbnail | scrive | services/stream/stream.go:110 | utils.Copy |
| 4 | Transcoder | FFmpeg | offline clip | attiva | services/transcoder/transcoder.go:160 | exec.Command |

### Broadcast disconnection by the streamer

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Monitoring API, RTMP ingest |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Monitoring API | POST /api/admin/disconnect |

**Effects**

| node | what |
| --- | --- |
| RTMP ingest | the inbound connection is closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Monitoring API | RTMP ingest | disconnection request | chiama | webserver/handlers/admin/disconnect.go:16 | a.rtmp.Disconnect() |

### Stream playback

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, Stream page, Video player, HLS endpoint, HLS folder, Stream service, Viewer API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Stream page | a viewer opens the page and plays the video |

**Effects**

| node | what |
| --- | --- |
| Video player | the stream plays |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Stream page | visit | usa | web/pages/index.tsx:4 | function Home |
| 2 | Stream page | Video player | address of the playlist | usa | web/components/ui/Content/Content.tsx:274 | /hls/stream.m3u8 |
| 3 | Video player | HLS endpoint | playlists and segments | chiama | web/components/video/VideoJS/VideoJS.tsx:56 | player.src |
| 4 | HLS folder | HLS endpoint | playlist or segment | legge | webserver/handlers/hls.go:77 | OpenInRoot |
| 5 | HLS endpoint | Stream service | active viewer | chiama | webserver/handlers/hls.go:60 | SetViewerActive |
| 6 | Video player | Viewer API | video qualities | chiama | web/services/video-settings-service.ts:25 | VIDEO_CONFIG_URL |
| 7 | Video player | Viewer API | sign that the viewer is still there | chiama | web/components/video/viewer-ping.ts:6 | fetch(URL) |

### Playback in an external player

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | External video player, Pages and static files, HLS endpoint, HLS folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Pages and static files | GET / from a media player |

**Effects**

| node | what |
| --- | --- |
| External video player | the stream plays |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | External video player | Pages and static files | request of the server's address | chiama | webserver/handlers/index.go:31 | IsUserAgentAPlayer |
| 2 | Pages and static files | HLS endpoint | redirect to the playlist | trasferisce | webserver/handlers/index.go:32 | /hls/stream.m3u8 |
| 3 | HLS folder | HLS endpoint | playlist or segment | legge | webserver/handlers/hls.go:77 | OpenInRoot |

### Page load

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, Browser, Web server, Viewer gate, Pages and static files, Stream service, Settings, Viewer state, Viewer API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Pages and static files | GET / |

**Effects**

| node | what |
| --- | --- |
| Viewer state | the page shows the live status |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Browser | address of the stream | usa | web/pages/index.tsx:4 | function Home |
| 2 | Browser | Web server | page request | chiama | webserver/router/router.go:90 | IndexHandler |
| 3 | Web server | Viewer gate | every request | chiama | webserver/router/router.go:58 | r.Use(viewerAuthGate) |
| 4 | Web server | Pages and static files | page request | chiama | webserver/router/router.go:90 | h.IndexHandler |
| 5 | Stream service | Pages and static files | current status | legge | webserver/handlers/index.go:100 | getStatusResponse |
| 6 | Settings | Pages and static files | public configuration | legge | webserver/handlers/index.go:107 | getConfigResponse |
| 7 | Viewer state | Viewer API | status every five seconds | chiama | web/services/status-service.ts:12 | fetch(ENDPOINT) |

### Link preview

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Search and social crawlers, Pages and static files, Settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Pages and static files | GET / from a bot |

**Effects**

| node | what |
| --- | --- |
| Search and social crawlers | a page with the stream's metadata |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Search and social crawlers | Pages and static files | page request of a bot | chiama | webserver/handlers/index.go:38 | IsUserAgentABot |
| 2 | Settings | Pages and static files | name, summary, tags | legge | webserver/handlers/index.go:214 | MetadataPage |

### Thumbnail of the stream

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Thumbnail generator, HLS folder, FFmpeg, Temporary folder, Pages and static files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Thumbnail generator | every 20 seconds while live |

**Effects**

| node | what |
| --- | --- |
| Temporary folder | thumbnail.jpg and preview.gif |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | HLS folder | Thumbnail generator | newest segment | legge | services/transcoder/thumbnailGenerator.go:64 | os.ReadDir |
| 2 | Thumbnail generator | FFmpeg | segment to turn into an image | attiva | services/transcoder/thumbnailGenerator.go:109 | exec.Command |
| 3 | Thumbnail generator | Temporary folder | thumbnail and animated preview | scrive | services/transcoder/thumbnailGenerator.go:114 | utils.Move |
| 4 | Temporary folder | Pages and static files | thumbnail | legge | webserver/handlers/images.go:21 | h.cfg.TempDir |

### Old segment removal

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Old segment cleanup, Video storage, HLS folder, AWS S3 or a compatible object store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Old segment cleanup | every minute while live |

**Effects**

| node | what |
| --- | --- |
| HLS folder | only recent segments are left |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Old segment cleanup | Video storage | cleanup request | chiama | services/stream/stream.go:308 | s.storage.Cleanup() |
| 2 | Video storage | HLS folder | removal of old segments | scrive | services/storage/localCleanup.go:33 | os.Remove |
| 3 | Video storage | AWS S3 or a compatible object store | removal of old segments | chiama | services/storage/s3Storage.go:296 | DeleteObjects |

### Viewer count upkeep

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Inactive viewer cleanup, Stream service, Statistics save, Setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Inactive viewer cleanup | every 5 seconds |
| orario | Statistics save | every minute |

**Effects**

| node | what |
| --- | --- |
| Setting | saved peaks of viewers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Inactive viewer cleanup | Stream service | silent viewers to drop | chiama | services/stream/stats.go:30 | pruneViewerCount |
| 2 | Stream service | Statistics save | current peaks | legge | services/stream/stats.go:23 | saveStats |
| 3 | Statistics save | Setting | viewer peaks | scrive | services/stream/stats.go:158 | SetPeakSessionViewerCount |

### Viewer location lookup

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico |
| nodes | Stream service, Chat server, GeoIP lookup, GeoIP database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Stream service | a viewer requests a playlist |
| messaggio | Chat server | a chat client connects |

**Effects**

| node | what |
| --- | --- |
| Stream service | the viewer has a country |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stream service | GeoIP lookup | viewer's address | chiama | services/stream/stats.go:91 | GetGeoFromIP |
| 2 | Chat server | GeoIP lookup | chat client's address | chiama | services/chat/server.go:194 | GetGeoFromIP |
| 3 | GeoIP database | GeoIP lookup | country and region of the address | legge | services/geoip/geoip.go:63 | geoip2.Open |

### Chat registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Viewer state, Chat API, Chat user, Access token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Viewer state | the page opens without a saved token |

**Effects**

| node | what |
| --- | --- |
| Viewer state | the token is kept in the browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer state | Chat API | proposed display name | chiama | web/services/chat-service.ts:40 | URL_CHAT_REGISTRATION |
| 2 | Chat API | Chat user | anonymous user | scrive | webserver/handlers/chat.go:126 | CreateAnonymousUser |
| 3 | Chat API | Access token | token of the user | scrive | persistence/userrepository/userrepository.go:152 | addAccessTokenForUser |
| 4 | Chat API | Viewer state | access token and display name | trasferisce | webserver/handlers/chat.go:145 | WriteResponse(w, response) |

### Chat connection

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Viewer state, Chat server, Banned address, Chat user, Webhook delivery, Chat API, Chat message |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Chat server | GET /ws |

**Effects**

| node | what |
| --- | --- |
| Viewer state | the chat is connected and shows its history |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer state | Chat server | websocket with the access token | chiama | web/services/websocket-service.ts:57 | new WebSocket |
| 2 | Banned address | Chat server | ban of the address | legge | services/chat/server.go:305 | IsIPAddressBanned |
| 3 | Chat user | Chat server | user of the token | legge | services/chat/server.go:360 | GetUserByToken |
| 4 | Chat server | Webhook delivery | user joined event | chiama | services/chat/server.go:215 | SendChatEventUserJoined |
| 5 | Viewer state | Chat API | history request | chiama | web/services/chat-service.ts:23 | ENDPOINT |
| 6 | Chat message | Chat API | recent messages | legge | webserver/handlers/chat.go:36 | GetChatHistory |

### Chat message sending

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Viewer, Chat panel, Chat server, Chat user, Event dispatcher, Plugin host, Webhook delivery, Chat message |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Chat panel | a viewer sends a message |

**Effects**

| node | what |
| --- | --- |
| Chat panel | every client shows the message |
| Chat message | the message is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Chat panel | text of the message | usa | web/components/chat/ChatTextField/ChatTextField.tsx:143 | sendMessage |
| 2 | Chat panel | Chat server | chat message | trasferisce | web/components/chat/ChatTextField/ChatTextField.tsx:153 | websocketService.send |
| 3 | Chat user | Chat server | author of the message | legge | services/chat/events.go:160 | GetUserByToken |
| 4 | Chat server | Event dispatcher | message to filter | chiama | services/chat/events.go:169 | ApplyFilters |
| 5 | Event dispatcher | Plugin host | message to filter | chiama | pluginhost/pluginhost.go:790 | AddFilter |
| 6 | Chat server | Chat panel | message to every client | trasferisce | services/chat/events.go:174 | s.Broadcast(payload) |
| 7 | Chat server | Webhook delivery | chat message event | chiama | services/chat/events.go:180 | SendChatEvent |
| 8 | Chat server | Chat message | message | scrive | services/chat/events.go:182 | SaveUserMessage |

### Display name change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Viewer, Name change dialog, Chat server, Chat user, Webhook delivery, Chat panel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Name change dialog | a viewer confirms a new name |

**Effects**

| node | what |
| --- | --- |
| Chat user | the new name is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Name change dialog | new name | usa | web/components/modals/NameChangeModal/NameChangeModal.tsx:56 | handleNameChange |
| 2 | Name change dialog | Chat server | new name | trasferisce | web/components/modals/NameChangeModal/NameChangeModal.tsx:67 | websocketService.send |
| 3 | Chat server | Chat user | new name | scrive | services/chat/events.go:82 | ChangeUsername |
| 4 | Chat server | Webhook delivery | name change event | chiama | services/chat/events.go:108 | SendChatEventUsernameChanged |
| 5 | Chat server | Chat panel | name change notice | trasferisce | services/chat/server.go:401 | Broadcast |

### Display color change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Viewer, Name change dialog, Chat server, Chat user |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Name change dialog | a viewer picks a color |

**Effects**

| node | what |
| --- | --- |
| Chat user | the new color is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Name change dialog | new color | usa | web/components/modals/NameChangeModal/NameChangeModal.tsx:71 | handleColorChange |
| 2 | Name change dialog | Chat server | new color | trasferisce | web/components/modals/NameChangeModal/NameChangeModal.tsx:76 | websocketService.send |
| 3 | Chat server | Chat user | new color | scrive | services/chat/events.go:128 | ChangeUserColor |

### Message removal by a moderator

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Chat moderator, Moderation menu, Chat API, Access control, Chat server, Chat message, Chat panel, Webhook delivery |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Moderation menu | a moderator hides a message |

**Effects**

| node | what |
| --- | --- |
| Chat panel | the message disappears for everyone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chat moderator | Moderation menu | message to hide | usa | web/components/chat/ChatModerationActionMenu/ChatModerationActionMenu.tsx:57 | removeMessage |
| 2 | Moderation menu | Chat API | message to hide | chiama | web/services/moderation-service.ts:18 | fetch(hideMessageUrl |
| 3 | Chat API | Access control | moderator's token | chiama | webserver/handlers/handler.go:54 | RequireUserModerationScopeAccesstoken |
| 4 | Chat API | Chat server | messages and visibility | chiama | webserver/handlers/admin/chat.go:51 | SetMessagesVisibility |
| 5 | Chat server | Chat message | visibility | scrive | services/chat/messages.go:15 | SetMessageVisibilityForMessageIDs |
| 6 | Chat server | Chat panel | visibility change | trasferisce | services/chat/messages.go:30 | s.Broadcast(payload) |
| 7 | Chat server | Webhook delivery | visibility event | chiama | services/chat/messages.go:34 | SendChatEventSetMessageVisibility |

### User ban by a moderator

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Chat moderator, Moderation menu, Chat API, Chat user, Chat server, Banned address |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Moderation menu | a moderator bans a user |

**Effects**

| node | what |
| --- | --- |
| Chat user | the user is disabled and disconnected |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chat moderator | Moderation menu | user to ban | usa | web/components/chat/ChatModerationActionMenu/ChatModerationActionMenu.tsx:48 | banUser |
| 2 | Moderation menu | Chat API | user to ban | chiama | web/services/moderation-service.ts:34 | fetch(hideMessageUrl |
| 3 | Chat API | Chat user | disabled state | scrive | webserver/handlers/admin/chat.go:153 | SetEnabled |
| 4 | Chat API | Chat server | clients to disconnect | chiama | webserver/handlers/admin/chat.go:183 | DisconnectClients |
| 5 | Chat API | Banned address | addresses of the user | scrive | webserver/handlers/admin/chat.go:195 | BanIPAddress |

### User details for a moderator

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Moderation menu, Chat API, Chat user, Chat message |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Moderation menu | a moderator opens the user's details |

**Effects**

| node | what |
| --- | --- |
| Moderation menu | the user's connections and messages are shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Moderation menu | Chat API | user's id | chiama | web/components/chat/ChatModerationDetailsModal/ChatModerationDetailsModal.tsx:104 | /api/moderation/chat/user/ |
| 2 | Chat user | Chat API | user | legge | webserver/handlers/moderation/moderation.go:61 | GetUserByID |
| 3 | Chat message | Chat API | messages of the user | legge | webserver/handlers/moderation/moderation.go:84 | GetMessagesFromUser |

### Old chat message removal

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo |
| nodes | Old message cleanup, Chat message |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Old message cleanup | at start and every 5 minutes |

**Effects**

| node | what |
| --- | --- |
| Chat message | old messages are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Old message cleanup | Chat message | messages older than two hours | scrive | services/chat/pruner.go:17 | DELETE FROM messages |

### Administrator sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Streamer, Admin, Web server, Access control, Setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Admin | GET /admin/* |

**Effects**

| node | what |
| --- | --- |
| Admin | the admin opens |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Admin | credentials in the browser's prompt | usa | webserver/router/middleware/auth.go:135 | WWW-Authenticate |
| 2 | Admin | Web server | request with the credentials | chiama | webserver/router/router.go:74 | /admin/* |
| 3 | Web server | Access control | credentials or session cookie | chiama | webserver/router/router.go:74 | RequireAdminAuth |
| 4 | Setting | Access control | hash of the administrator's password | legge | webserver/router/middleware/auth.go:54 | GetAdminPassword |
| 5 | Access control | Admin | admin session cookie | trasferisce | webserver/router/middleware/adminsession.go:128 | http.SetCookie |

### Sign-in with IndieAuth

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Viewer, Authenticate dialog, Sign-in API, IndieAuth sign-in, IndieAuth provider, Linked identity, Chat user |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Authenticate dialog | a viewer submits a website |

**Effects**

| node | what |
| --- | --- |
| Chat user | the chat user is authenticated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Authenticate dialog | own website | usa | web/components/modals/AuthModal/AuthModal.tsx:45 | <IndieAuthModal |
| 2 | Authenticate dialog | Sign-in API | website and access token | chiama | web/components/modals/IndieAuthModal/IndieAuthModal.tsx:86 | fetch(url |
| 3 | Sign-in API | IndieAuth sign-in | new request | chiama | webserver/handlers/auth/indieauth/client.go:71 | StartAuthFlow |
| 4 | Authenticate dialog | IndieAuth provider | redirect to the authorization page | trasferisce | web/components/modals/IndieAuthModal/IndieAuthModal.tsx:109 | window.location = redirect |
| 5 | IndieAuth provider | Sign-in API | authorization code | trasferisce | webserver/handlers/auth/indieauth/client.go:87 | "code" |
| 6 | IndieAuth sign-in | IndieAuth provider | code to verify | chiama | auth/indieauth/client.go:84 | client.Do(r) |
| 7 | Sign-in API | Linked identity | website of the user | scrive | webserver/handlers/auth/indieauth/client.go:126 | AddAuth |
| 8 | Sign-in API | Chat user | authenticated state | scrive | webserver/handlers/auth/indieauth/client.go:133 | SetUserAsAuthenticated |

### Sign-in with a Fediverse account

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Viewer, Authenticate dialog, Sign-in API, Fediverse sign-in, Outbox, Linked identity, Chat user |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Authenticate dialog | a viewer submits a Fediverse account |

**Effects**

| node | what |
| --- | --- |
| Chat user | the chat user is authenticated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Authenticate dialog | Fediverse account, then the code | usa | web/components/modals/AuthModal/AuthModal.tsx:60 | <FediAuthModal |
| 2 | Authenticate dialog | Sign-in API | account | chiama | web/components/modals/FediAuthModal/FediAuthModal.tsx:128 | /api/auth/fediverse |
| 3 | Sign-in API | Fediverse sign-in | request for a one-time code | chiama | webserver/handlers/auth/fediverse/fediverse.go:68 | RegisterFediverseOTP |
| 4 | Sign-in API | Outbox | direct message with the code | chiama | webserver/handlers/auth/fediverse/fediverse.go:83 | SendDirectFederatedMessage |
| 5 | Authenticate dialog | Sign-in API | code | chiama | web/components/modals/FediAuthModal/FediAuthModal.tsx:105 | /api/auth/fediverse/verify |
| 6 | Sign-in API | Fediverse sign-in | code to validate | chiama | webserver/handlers/auth/fediverse/fediverse.go:107 | ValidateFediverseOTP |
| 7 | Sign-in API | Linked identity | account of the user | scrive | webserver/handlers/auth/fediverse/fediverse.go:143 | AddAuth |
| 8 | Sign-in API | Chat user | authenticated state | scrive | webserver/handlers/auth/fediverse/fediverse.go:150 | SetUserAsAuthenticated |

### Streamer's identity on another site

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Streamer, IndieAuth client site, Sign-in API, Access control, IndieAuth sign-in |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Sign-in API | GET /api/auth/provider/indieauth |

**Effects**

| node | what |
| --- | --- |
| IndieAuth client site | the streamer is signed in there |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | IndieAuth client site | address of the own server | usa | web/components/layouts/Main/Main.tsx:67 | authorization_endpoint |
| 2 | IndieAuth client site | Sign-in API | authorization request | chiama | webserver/handlers/auth/indieauth/server.go:28 | client_id |
| 3 | Sign-in API | Access control | administrator's credentials | chiama | webserver/handlers/auth.go:18 | RequireAdminAuth |
| 4 | Sign-in API | IndieAuth sign-in | new server request | chiama | webserver/handlers/auth/indieauth/server.go:34 | StartServerAuth |
| 5 | Sign-in API | IndieAuth client site | redirect with the code | trasferisce | webserver/handlers/auth/indieauth/server.go:62 | http.Redirect |
| 6 | IndieAuth client site | Sign-in API | code to exchange | chiama | webserver/handlers/auth/indieauth/server.go:72 | code |
| 7 | Sign-in API | IndieAuth client site | profile of the streamer | trasferisce | webserver/handlers/auth/indieauth/server.go:88 | WriteResponse(w, response) |

### Visitor check by a gate plugin

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Viewer, Browser, Viewer gate, Plugin host, Plugin pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Viewer gate | any request while a gate plugin is enabled |

**Effects**

| node | what |
| --- | --- |
| Plugin pages | a visitor without a session sees the sign-in page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Browser | address of the stream | usa | web/pages/index.tsx:4 | function Home |
| 2 | Browser | Viewer gate | request with the session cookie | chiama | pluginhost/authgate.go:253 | serveGated |
| 3 | Viewer gate | Plugin host | identity to re-check on the main page | chiama | pluginhost/authgate.go:364 | CallAuthCheck |
| 4 | Viewer gate | Plugin pages | redirect to the plugin's sign-in page | trasferisce | pluginhost/authgate.go:305 | http.Redirect |

### Expired sign-in removal

| field | value |
| --- | --- |
| area | accesso e identità |
| types | operativo |
| nodes | Expired sign-in cleanup, IndieAuth sign-in, Fediverse sign-in |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Expired sign-in cleanup | every 10 minutes |

**Effects**

| node | what |
| --- | --- |
| Fediverse sign-in | expired requests are forgotten |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Expired sign-in cleanup | Fediverse sign-in | expired codes | scrive | auth/fediverse/fediverse.go:64 | delete(s.pendingAuthRequests |
| 2 | Expired sign-in cleanup | IndieAuth sign-in | expired requests | scrive | auth/indieauth/service.go:55 | pruneExpiredRequests |

### Chat identity of a viewer

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Access token, Viewer state, Chat server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Access token | a chat user is registered |

**Effects**

| node | what |
| --- | --- |
| Viewer state | the same token in the database, in the browser's storage and in a cookie |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Access token | Viewer state | access token kept in local storage | stessa informazione | web/components/stores/ClientConfigStore.tsx:266 | setLocalStorage(ACCESS_TOKEN_KEY |
| 2 | Access token | Chat server | access token kept in the identity cookie | stessa informazione | services/chat/server.go:337 | AddChatAccessTokenCookieHeader |

### Follow from the stream page

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Viewer, Follow dialog, Viewer API, Remote account resolver, Fediverse servers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Follow dialog | a viewer submits a Fediverse account |

**Effects**

| node | what |
| --- | --- |
| Follow dialog | the page of the viewer's own server opens |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Follow dialog | own Fediverse account | usa | web/components/modals/FollowModal/FollowForm.tsx:46 | fetch(ENDPOINT |
| 2 | Follow dialog | Viewer API | account | chiama | web/components/modals/FollowModal/FollowForm.tsx:46 | fetch(ENDPOINT |
| 3 | Viewer API | Remote account resolver | account | chiama | webserver/handlers/remoteFollow.go:37 | GetWebfingerLinks |
| 4 | Remote account resolver | Fediverse servers | WebFinger lookup | chiama | services/activitypub/webfinger/webfinger.go:62 | client.Do(req) |
| 5 | Viewer API | Follow dialog | address where to confirm the follow | trasferisce | webserver/handlers/remoteFollow.go:56 | WriteResponse |

### Follow received from the Fediverse

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Fediverse servers, Fediverse endpoints, Inbox queue, Remote account resolver, Follower, Delivery queue, Webhook delivery, Fediverse activity, Chat server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Fediverse endpoints | POST /federation/user/{account}/inbox with a Follow |

**Effects**

| node | what |
| --- | --- |
| Follower | a follower, or a request to approve when the server is private |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fediverse servers | Fediverse endpoints | signed Follow activity | chiama | services/activitypub/controllers/actors.go:31 | InboxHandler |
| 2 | Fediverse endpoints | Inbox queue | activity | trasferisce | services/activitypub/controllers/inbox.go:60 | AddToQueue |
| 3 | Inbox queue | Remote account resolver | actor to resolve | chiama | services/activitypub/inbox/follow.go:19 | MakeFollowRequest |
| 4 | Remote account resolver | Fediverse servers | actor lookup | chiama | services/activitypub/resolvers/resolve.go:79 | client.Do(req) |
| 5 | Inbox queue | Follower | new follower | scrive | services/activitypub/inbox/follow.go:160 | AddTx |
| 6 | Inbox queue | Delivery queue | Accept reply | trasferisce | services/activitypub/inbox/follow.go:163 | EnqueueTx |
| 7 | Inbox queue | Webhook delivery | new follower event | chiama | services/activitypub/inbox/follow.go:82 | SendFediverseEngagementFollowEvent |
| 8 | Inbox queue | Fediverse activity | follow | scrive | services/activitypub/inbox/follow.go:104 | SaveInboundFediverseActivity |
| 9 | Inbox queue | Chat server | follow notice | chiama | services/activitypub/inbox/chat.go:70 | SendFediverseAction |

### Unfollow received from the Fediverse

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Fediverse servers, Fediverse endpoints, Inbox queue, Follower |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Fediverse endpoints | POST /federation/user/{account}/inbox with an Undo |

**Effects**

| node | what |
| --- | --- |
| Follower | the follower is removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fediverse servers | Fediverse endpoints | signed Undo activity | chiama | services/activitypub/controllers/actors.go:31 | InboxHandler |
| 2 | Fediverse endpoints | Inbox queue | activity | trasferisce | services/activitypub/controllers/inbox.go:60 | AddToQueue |
| 3 | Inbox queue | Follower | follower to remove | scrive | services/activitypub/inbox/follow.go:182 | s.followers.Remove |

### Like or share received from the Fediverse

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Fediverse servers, Fediverse endpoints, Inbox queue, Federated post, Fediverse activity, Event dispatcher, Chat server, Chat message |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Fediverse endpoints | POST /federation/user/{account}/inbox with a Like or an Announce |

**Effects**

| node | what |
| --- | --- |
| Chat server | the chat shows the engagement |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fediverse servers | Fediverse endpoints | signed Like or Announce activity | chiama | services/activitypub/controllers/actors.go:31 | InboxHandler |
| 2 | Fediverse endpoints | Inbox queue | activity | trasferisce | services/activitypub/controllers/inbox.go:60 | AddToQueue |
| 3 | Federated post | Inbox queue | post that was liked or shared | legge | services/activitypub/inbox/engagement.go:38 | GetObjectByIRI |
| 4 | Inbox queue | Fediverse activity | like or share | scrive | services/activitypub/inbox/engagement.go:52 | ClaimInboundFediverseActivity |
| 5 | Inbox queue | Event dispatcher | engagement event | chiama | services/activitypub/inbox/engagement.go:60 | publishFediverseEvent |
| 6 | Inbox queue | Chat server | engagement notice | chiama | services/activitypub/inbox/chat.go:70 | SendFediverseAction |
| 7 | Chat server | Chat message | engagement notice | scrive | services/chat/chat.go:224 | SaveFederatedAction |

### Mention or reply received from the Fediverse

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Fediverse servers, Fediverse endpoints, Inbox queue, Fediverse activity, Event dispatcher, Plugin host |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Fediverse endpoints | POST /federation/user/{account}/inbox with a Create |

**Effects**

| node | what |
| --- | --- |
| Plugin host | plugins that subscribe receive the post |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fediverse servers | Fediverse endpoints | signed Create activity | chiama | services/activitypub/controllers/actors.go:31 | InboxHandler |
| 2 | Fediverse endpoints | Inbox queue | activity | trasferisce | services/activitypub/controllers/inbox.go:60 | AddToQueue |
| 3 | Inbox queue | Fediverse activity | post | scrive | services/activitypub/inbox/create.go:39 | ClaimInboundFediverseActivity |
| 4 | Inbox queue | Event dispatcher | post event | chiama | services/activitypub/inbox/create.go:46 | publishFediverseEvent |
| 5 | Event dispatcher | Plugin host | post event | chiama | pluginhost/pluginhost.go:789 | AddListener |

### Quote permission

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Fediverse servers, Fediverse endpoints, Inbox queue, Federated post, Delivery queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Fediverse endpoints | POST /federation/user/{account}/inbox with a QuoteRequest |

**Effects**

| node | what |
| --- | --- |
| Delivery queue | the answer is queued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fediverse servers | Fediverse endpoints | signed quote request | chiama | services/activitypub/controllers/actors.go:31 | InboxHandler |
| 2 | Fediverse endpoints | Inbox queue | request | trasferisce | services/activitypub/controllers/inbox.go:60 | AddToQueue |
| 3 | Inbox queue | Federated post | quote authorization | scrive | services/activitypub/inbox/quote.go:68 | AddToOutbox |
| 4 | Inbox queue | Delivery queue | Accept or Reject reply | trasferisce | services/activitypub/inbox/quote.go:72 | SendQuoteRequestAccept |

### Follower profile update

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Fediverse servers, Fediverse endpoints, Inbox queue, Follower |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Fediverse endpoints | POST /federation/user/{account}/inbox with an Update |

**Effects**

| node | what |
| --- | --- |
| Follower | the follower's profile is current |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fediverse servers | Fediverse endpoints | signed Update activity | chiama | services/activitypub/controllers/actors.go:31 | InboxHandler |
| 2 | Fediverse endpoints | Inbox queue | activity | trasferisce | services/activitypub/controllers/inbox.go:60 | AddToQueue |
| 3 | Inbox queue | Follower | new name, image and inbox | scrive | services/activitypub/inbox/update.go:24 | s.followers.Update |

### Follow request decision

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Followers, Federation API, Follower, Delivery queue, Webhook delivery |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Followers | the streamer approves or rejects a request |

**Effects**

| node | what |
| --- | --- |
| Follower | the request is decided |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Followers | approval or rejection | usa | web/pages/admin/federation/followers.tsx:147 | SET_FOLLOWER_APPROVAL |
| 2 | Followers | Federation API | account and decision | chiama | web/pages/admin/federation/followers.tsx:147 | SET_FOLLOWER_APPROVAL |
| 3 | Federation API | Follower | decision | scrive | services/activitypub/activitypub.go:212 | ApprovePreviousRequestTx |
| 4 | Federation API | Delivery queue | Accept or Reject reply | trasferisce | services/activitypub/activitypub.go:219 | EnqueueTx |
| 5 | Federation API | Webhook delivery | new follower event | chiama | webserver/handlers/admin/followers.go:40 | SendFediverseEngagementFollowEvent |

### Follower removal

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Followers, Federation API, Follower |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Followers | the streamer removes a follower |

**Effects**

| node | what |
| --- | --- |
| Follower | the follower is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Followers | follower to remove | usa | web/pages/admin/federation/followers.tsx:184 | REMOVE_FOLLOWER |
| 2 | Followers | Federation API | follower to remove | chiama | web/pages/admin/federation/followers.tsx:184 | REMOVE_FOLLOWER |
| 3 | Federation API | Follower | follower to remove | scrive | services/activitypub/activitypub.go:261 | RemoveByIRITx |

### Post to the followers

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Streamer, Compose Post, Federation API, Outbox, Follower, Delivery queue, Federated post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Compose Post | the streamer sends a post |

**Effects**

| node | what |
| --- | --- |
| Federated post | the post is published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Compose Post | text of the post | usa | web/components/admin/ComposeFederatedPost.tsx:29 | sendButtonClicked |
| 2 | Compose Post | Federation API | text of the post | chiama | web/components/admin/ComposeFederatedPost.tsx:36 | FEDERATION_MESSAGE_SEND |
| 3 | Federation API | Outbox | text of the post | chiama | webserver/handlers/admin/federation.go:31 | SendPublicFederatedMessage |
| 4 | Follower | Outbox | inboxes of the followers | legge | services/activitypub/outbox/outbox.go:292 | GetUniqueDeliveryInboxes |
| 5 | Outbox | Delivery queue | post for each inbox | trasferisce | services/activitypub/outbox/outbox.go:341 | EnqueueBatch |
| 6 | Outbox | Federated post | post | scrive | services/activitypub/outbox/outbox.go:249 | s.Add(note |

### Federation delivery

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Delivery queue, Federation delivery, Remote account resolver, Fediverse servers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Delivery queue | a delivery is queued, or one second has passed |

**Effects**

| node | what |
| --- | --- |
| Fediverse servers | the activity reaches the inbox |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Federation delivery | Delivery queue | next delivery | legge | services/activitypub/workerpool/outbound.go:238 | ClaimActivityPubDelivery |
| 2 | Delivery queue | Remote account resolver | request to sign | chiama | services/activitypub/workerpool/outbound.go:291 | CreateSignedRequest |
| 3 | Delivery queue | Fediverse servers | signed activity | trasferisce | services/activitypub/workerpool/outbound.go:352 | s.httpClient.Do(req) |
| 4 | Delivery queue | Federation delivery | completion, retry or failure | scrive | services/activitypub/workerpool/outbound.go:324 | RetryActivityPubDelivery |

### Account update to the followers

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Settings API, Outbox, Delivery queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Settings API | the logo or another part of the profile changes |

**Effects**

| node | what |
| --- | --- |
| Delivery queue | the followers' servers are told |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings API | Outbox | change of the profile | chiama | webserver/handlers/admin/config.go:273 | UpdateFollowersWithAccountUpdates |
| 2 | Outbox | Delivery queue | Update activity | trasferisce | services/activitypub/outbox/outbox.go:341 | EnqueueBatch |

### Follower validation run

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Follower validation, Follower, Remote account resolver, Fediverse servers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Follower validation | every hour, or the interval given on the command line |

**Effects**

| node | what |
| --- | --- |
| Follower | unreachable followers are removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Follower | Follower validation | five followers to check | legge | services/activitypub/jobs/followervalidation.go:84 | GetFollowersToValidate |
| 2 | Follower validation | Remote account resolver | actor to resolve | chiama | services/activitypub/jobs/followervalidation.go:97 | GetResolvedActorFromIRI |
| 3 | Remote account resolver | Fediverse servers | actor lookup | chiama | services/activitypub/resolvers/resolve.go:79 | client.Do(req) |
| 4 | Follower validation | Follower | result, or removal after seven days of failures | scrive | services/activitypub/jobs/followervalidation.go:141 | RemoveByIRI |

### Featured server request

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Featured Streams, Federation API, Outbox, Remote account resolver, Other Owncast servers, Featured server, Delivery queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Featured Streams | the streamer adds a server |

**Effects**

| node | what |
| --- | --- |
| Featured server | the server waits for acceptance |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Featured Streams | address of a server to feature | usa | web/pages/admin/config-featured.tsx:32 | useFederatedServers(true) |
| 2 | Featured Streams | Federation API | address of the server | chiama | web/hooks/useFederatedServers.tsx:118 | API_ADD_FEDERATED_SERVER |
| 3 | Federation API | Outbox | address of the server | chiama | webserver/handlers/admin/federatedservers.go:198 | SendFollowRequestToOwncastServerURL |
| 4 | Outbox | Remote account resolver | server to look up | chiama | services/activitypub/outbox/follow.go:44 | FetchNodeInfo |
| 5 | Remote account resolver | Other Owncast servers | NodeInfo lookup | chiama | services/activitypub/utils/nodeinfo.go:81 | client.Get |
| 6 | Outbox | Featured server | pending server | scrive | services/activitypub/outbox/follow.go:306 | AddFederatedServer |
| 7 | Outbox | Delivery queue | Follow activity | trasferisce | services/activitypub/outbox/follow.go:326 | EnqueueTx |

### Featured server acceptance

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Other Owncast servers, Fediverse endpoints, Inbox queue, Featured server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Fediverse endpoints | POST /federation/user/{account}/inbox with an Accept or a Reject |

**Effects**

| node | what |
| --- | --- |
| Featured server | the server enters the public list, or is marked rejected |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Other Owncast servers | Fediverse endpoints | signed Accept or Reject activity | chiama | services/activitypub/controllers/actors.go:31 | InboxHandler |
| 2 | Fediverse endpoints | Inbox queue | activity | trasferisce | services/activitypub/controllers/inbox.go:60 | AddToQueue |
| 3 | Inbox queue | Featured server | accepted state and metadata | scrive | services/activitypub/inbox/accept.go:77 | UpdateFollowStatus |

### Featured stream status received

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Other Owncast servers, Fediverse endpoints, Inbox queue, Featured server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Fediverse endpoints | POST /federation/user/{account}/inbox with an Offer or a Leave |

**Effects**

| node | what |
| --- | --- |
| Featured server | the server is shown live or offline |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Other Owncast servers | Fediverse endpoints | signed Offer or Leave activity | chiama | services/activitypub/controllers/actors.go:31 | InboxHandler |
| 2 | Fediverse endpoints | Inbox queue | activity | trasferisce | services/activitypub/controllers/inbox.go:60 | AddToQueue |
| 3 | Inbox queue | Featured server | live state, title and thumbnail | scrive | services/activitypub/inbox/offer.go:49 | UpdateServerStatus |

### Stale featured stream

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Stale stream check, Featured server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Stale stream check | every minute |

**Effects**

| node | what |
| --- | --- |
| Featured server | a server silent for eleven minutes is offline |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Featured server | Stale stream check | servers shown as live | legge | services/stalefeaturedcheckservice/service.go:126 | GetFederatedServers |
| 2 | Stale stream check | Featured server | offline state | scrive | services/stalefeaturedcheckservice/service.go:152 | UpdateServerStatus |

### Featured streams on the page

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, Streams tab, Viewer API, Featured server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Streams tab | a viewer opens the tab |

**Effects**

| node | what |
| --- | --- |
| Streams tab | cards of the featured streams |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Streams tab | tab opened | usa | web/components/ui/Content/DesktopContent.tsx:70 | <StreamsTab |
| 2 | Streams tab | Viewer API | list request | chiama | web/hooks/useFederatedServers.tsx:81 | fetch(API_FEDERATED_SERVERS) |
| 3 | Featured server | Viewer API | accepted servers | legge | webserver/handlers/admin/federatedservers.go:104 | GetFederatedServers |

### Featured server removal

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Featured Streams, Federation API, Featured server, Outbox |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Featured Streams | the streamer removes a server |

**Effects**

| node | what |
| --- | --- |
| Featured server | the server is no longer featured |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Featured Streams | server to remove | usa | web/pages/admin/config-featured.tsx:32 | useFederatedServers(true) |
| 2 | Featured Streams | Federation API | server to remove | chiama | web/hooks/useFederatedServers.tsx:138 | API_REMOVE_FEDERATED_SERVER |
| 3 | Federation API | Featured server | server to remove | scrive | webserver/handlers/admin/federatedservers.go:232 | RemoveFederatedServer |
| 4 | Federation API | Outbox | end of the follow | chiama | webserver/handlers/admin/federatedservers.go:241 | SendUnfollowRequestToOwncastServerURL |

### Request to be featured

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Featured Streams, Federation API, Follower, Delivery queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Featured Streams | the streamer answers a server that wants to feature the stream |

**Effects**

| node | what |
| --- | --- |
| Follower | the directory may list the stream |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Featured Streams | decision on a directory | usa | web/pages/admin/config-featured.tsx:39 | useFeatureRequests |
| 2 | Featured Streams | Federation API | pending requests | chiama | web/hooks/useFeatureRequests.tsx:43 | API_FEATURE_REQUESTS |
| 3 | Follower | Federation API | requests of directories | legge | webserver/handlers/admin/federatedservers.go:136 | GetPendingFeaturedFollowRequests |
| 4 | Featured Streams | Federation API | decision | chiama | web/hooks/useFeatureRequests.tsx:57 | API_APPROVE_FOLLOWER |
| 5 | Federation API | Delivery queue | Accept or Reject reply | trasferisce | services/activitypub/activitypub.go:219 | EnqueueTx |

### Live ping run

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Live ping to directories, Follower, Delivery queue, Federated post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Live ping to directories | at go-live, every 5 minutes, and at the end |

**Effects**

| node | what |
| --- | --- |
| Delivery queue | directories know the live state |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Follower | Live ping to directories | inboxes of the directories | legge | services/activitypub/outbox/outbox.go:306 | GetUniqueDirectoryDeliveryInboxes |
| 2 | Live ping to directories | Delivery queue | Offer or Leave with the stream's metadata | trasferisce | services/activitypub/outbox/ping.go:73 | SendToDirectoryFollowers |
| 3 | Live ping to directories | Federated post | activity | scrive | services/activitypub/outbox/ping.go:77 | s.Add(activity |

### Live state in several places

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | dati |
| nodes | Stream service, Other Owncast servers, Owncast Directory, Featured server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Stream service | the stream goes live or offline |

**Effects**

| node | what |
| --- | --- |
| Other Owncast servers | each side keeps a copy of the other's live state |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stream service | Other Owncast servers | live state and title | stessa informazione | services/activitypub/outbox/ping.go:61 | SetOwncastMetadata |
| 2 | Stream service | Owncast Directory | live state and title | stessa informazione | yp/api.go:51 | status.Online |
| 3 | Other Owncast servers | Featured server | live state and title of the peer | stessa informazione | services/activitypub/inbox/offer.go:49 | UpdateServerStatus |

### Go-live notice

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Stream service, Outbox, Go-live notifications, Push subscription, Web push service, Push service worker, Discord, Setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Stream service | two minutes after the stream goes live, at most once in ten minutes |

**Effects**

| node | what |
| --- | --- |
| Discord | a message in the channel |
| Push service worker | a notification on the viewer's device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stream service | Outbox | go-live post | chiama | services/stream/stream.go:335 | SendLive |
| 2 | Stream service | Go-live notifications | go-live notice | chiama | services/stream/stream.go:344 | Notify() |
| 3 | Push subscription | Go-live notifications | subscribed browsers | legge | services/notifications/service.go:88 | GetNotificationDestinationsForChannel |
| 4 | Go-live notifications | Web push service | notification | trasferisce | notifications/browser/browser.go:81 | SendNotification |
| 5 | Web push service | Push service worker | notification | trasferisce | web/public/serviceWorker.js:10 | 'push' |
| 6 | Setting | Go-live notifications | Discord webhook and message | legge | services/notifications/service.go:68 | GetDiscordConfig |
| 7 | Go-live notifications | Discord | message | trasferisce | notifications/discord/discord.go:55 | client.Do(req) |

### Subscription to push notifications

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Viewer, Browser notifications dialog, Web push service, Viewer API, Push subscription |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Browser notifications dialog | a viewer allows notifications |

**Effects**

| node | what |
| --- | --- |
| Push subscription | the browser will be notified |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Browser notifications dialog | consent | usa | web/components/modals/BrowserNotifyModal/BrowserNotifyModal.tsx:246 | registerWebPushNotifications |
| 2 | Browser notifications dialog | Web push service | subscription request | chiama | web/services/notifications-service.ts:35 | pushManager.subscribe |
| 3 | Browser notifications dialog | Viewer API | subscription | chiama | web/services/notifications-service.ts:13 | URL_REGISTER_NOTIFICATION |
| 4 | Viewer API | Push subscription | subscription | scrive | webserver/handlers/notifications.go:53 | AddNotification |

### Announcement to the Owncast Directory

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Directory ping, Setting, Owncast Directory, Directory endpoint, Stream service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Directory ping | every 4 minutes while live, when listing is enabled |

**Effects**

| node | what |
| --- | --- |
| Owncast Directory | the stream is listed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Setting | Directory ping | listing choice and registration key | legge | yp/yp.go:137 | GetDirectoryRegistrationKey |
| 2 | Directory ping | Owncast Directory | address of the server | chiama | yp/yp.go:153 | yp.post(pingURL |
| 3 | Directory ping | Setting | registration key | scrive | yp/yp.go:181 | SetDirectoryRegistrationKey |
| 4 | Owncast Directory | Directory endpoint | details request | chiama | yp/api.go:30 | GetYPResponse |
| 5 | Stream service | Directory endpoint | live status | legge | yp/api.go:40 | yp.getStatus() |

### Directory registration reset

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Server Setup, Settings API, Setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Server Setup | the streamer resets the registration |

**Effects**

| node | what |
| --- | --- |
| Setting | the next ping registers again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Server Setup | reset request | usa | web/components/admin/EditInstanceDetails2.tsx:154 | <ResetYP |
| 2 | Server Setup | Settings API | reset request | chiama | web/components/admin/ResetYP.tsx:33 | API_YP_RESET |
| 3 | Settings API | Setting | empty registration key | scrive | webserver/handlers/admin/yp.go:12 | ResetYPRegistration |

### Webhook event delivery

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Stream service, Chat server, Webhook delivery, Event dispatcher, Webhook, Webhook receiver |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Webhook delivery | a stream, chat or follow event |

**Effects**

| node | what |
| --- | --- |
| Webhook receiver | the event is received |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stream service | Webhook delivery | stream event | chiama | services/stream/stream.go:194 | SendStreamStatusEvent |
| 2 | Chat server | Webhook delivery | chat event | chiama | services/chat/events.go:180 | SendChatEvent |
| 3 | Webhook delivery | Event dispatcher | event for in-process listeners | chiama | services/webhooks/webhooks.go:105 | s.events.Publish |
| 4 | Webhook | Webhook delivery | webhooks of the event | legge | services/webhooks/webhooks.go:108 | GetWebhooksForEvent |
| 5 | Webhook delivery | Webhook receiver | signed event | trasferisce | services/webhooks/workerpool.go:139 | client.Do(req) |
| 6 | Webhook delivery | Webhook | time of last use | scrive | services/webhooks/workerpool.go:146 | SetWebhookAsUsed |

### Webhook registration

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Streamer, Webhooks, Webhooks and tokens API, Webhook |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Webhooks | the streamer adds a webhook |

**Effects**

| node | what |
| --- | --- |
| Webhook | the address will receive the events |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Webhooks | address and events | usa | web/pages/admin/webhooks.tsx:226 | CREATE_WEBHOOK |
| 2 | Webhooks | Webhooks and tokens API | address and events | chiama | web/pages/admin/webhooks.tsx:226 | CREATE_WEBHOOK |
| 3 | Webhooks and tokens API | Webhook | webhook | scrive | webserver/handlers/admin/webhooks.go:35 | InsertWebhook |

### Access token creation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Streamer, Access Tokens, Webhooks and tokens API, Access token, Chat user |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Access Tokens | the streamer creates a token |

**Effects**

| node | what |
| --- | --- |
| Access token | an integration can call the API |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Access Tokens | name and scopes | usa | web/pages/admin/access-tokens.tsx:181 | CREATE_ACCESS_TOKEN |
| 2 | Access Tokens | Webhooks and tokens API | name and scopes | chiama | web/pages/admin/access-tokens.tsx:181 | CREATE_ACCESS_TOKEN |
| 3 | Webhooks and tokens API | Access token | new token | scrive | webserver/handlers/admin/externalAPIUsers.go:49 | InsertExternalAPIUser |
| 4 | Webhooks and tokens API | Chat user | integration as a user | scrive | persistence/userrepository/userrepository.go:760 | INSERT INTO users |

### Chat message of an integration

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Third-party integration, Integrations API, Access control, Access token, Chat server, Chat message |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Integrations API | POST /api/integrations/chat/send |

**Effects**

| node | what |
| --- | --- |
| Chat server | the chat shows the message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Third-party integration | Integrations API | message with a bearer token | chiama | webserver/handlers/integrations.go:38 | ScopeCanSendChatMessages |
| 2 | Integrations API | Access control | token and required scope | chiama | webserver/handlers/integrations.go:38 | RequireExternalAPIAccessToken |
| 3 | Access token | Access control | integration of the token | legge | webserver/router/middleware/auth.go:194 | GetExternalAPIUserForAccessTokenAndScope |
| 4 | Integrations API | Chat server | message | chiama | webserver/handlers/admin/chat.go:343 | BroadcastEvent |
| 5 | Integrations API | Chat message | message | scrive | webserver/handlers/admin/chat.go:348 | SaveUserMessage |

### System message of an integration

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Third-party integration, Integrations API, Chat server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Integrations API | POST /api/integrations/chat/system or /action |

**Effects**

| node | what |
| --- | --- |
| Chat server | the chat shows the message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Third-party integration | Integrations API | system message or action | chiama | webserver/handlers/integrations.go:12 | ScopeCanSendSystemMessages |
| 2 | Integrations API | Chat server | system message | chiama | webserver/handlers/admin/chat.go:266 | SendSystemMessage |
| 3 | Integrations API | Chat server | system action | chiama | webserver/handlers/admin/chat.go:363 | SendSystemAction |

### Stream title change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Stream title bar, Settings API, Setting, Chat server, Webhook delivery, Third-party integration, Integrations API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Stream title bar | the streamer submits a title |
| rotta | Integrations API | POST /api/integrations/streamtitle |

**Effects**

| node | what |
| --- | --- |
| Setting | the new title is saved |
| Chat server | chat users see the new title |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Stream title bar | new title | usa | web/components/admin/MainLayout.tsx:465 | TEXTFIELD_PROPS_STREAM_TITLE |
| 2 | Stream title bar | Settings API | new title | chiama | web/components/admin/TextFieldWithSubmit.tsx:96 | postConfigUpdateToAPI |
| 3 | Third-party integration | Integrations API | new title | chiama | webserver/handlers/integrations.go:62 | ExternalSetStreamTitle |
| 4 | Integrations API | Settings API | new title | chiama | webserver/handlers/admin/config.go:86 | a.SetStreamTitle |
| 5 | Settings API | Setting | new title | scrive | webserver/handlers/admin/config.go:73 | SetStreamTitle |
| 6 | Settings API | Chat server | title notice | chiama | webserver/handlers/admin/config.go:78 | sendSystemChatAction |
| 7 | Settings API | Webhook delivery | title updated event | chiama | webserver/handlers/admin/config.go:79 | StreamTitleUpdated |

### Server settings change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, General, Server Setup, Chat Settings, Settings API, Setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | General | the streamer saves a setting |

**Effects**

| node | what |
| --- | --- |
| Setting | the setting is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | General | new value of a setting | usa | web/components/admin/config/general/EditInstanceDetails.tsx:203 | TEXTFIELD_PROPS_SERVER_NAME |
| 2 | General | Settings API | new value | chiama | web/utils/config-constants.tsx:66 | SERVER_CONFIG_UPDATE_URL |
| 3 | Server Setup | Settings API | new value | chiama | web/components/admin/EditInstanceDetails2.tsx:106 | TEXTFIELD_PROPS_WEB_PORT |
| 4 | Chat Settings | Settings API | new value | chiama | web/pages/admin/config-chat.tsx:91 | postConfigUpdateToAPI |
| 5 | Settings API | Setting | new value | scrive | webserver/handlers/admin/config.go:113 | SetServerName |

### Stream keys change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Server Setup, Settings API, Setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Server Setup | the streamer adds or removes a key |

**Effects**

| node | what |
| --- | --- |
| Setting | the keys that the RTMP ingest accepts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Server Setup | stream keys | usa | web/components/admin/config/server/StreamKeys.tsx:27 | UPDATE_STREAM_KEYS |
| 2 | Server Setup | Settings API | stream keys | chiama | web/components/admin/config/server/StreamKeys.tsx:27 | UPDATE_STREAM_KEYS |
| 3 | Settings API | Setting | stream keys | scrive | webserver/handlers/admin/config.go:1102 | SetStreamKeys |

### Video output settings

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Video configuration, Settings API, Setting, Transcoder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Video configuration | the streamer changes a quality |

**Effects**

| node | what |
| --- | --- |
| Setting | the next broadcast uses the new output |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Video configuration | qualities, latency, codec | usa | web/pages/admin/config-video.tsx:34 | <CurrentVariantsTable |
| 2 | Video configuration | Settings API | output qualities | chiama | web/components/admin/CurrentVariantsTable.tsx:80 | API_VIDEO_VARIANTS |
| 3 | Settings API | Setting | output qualities | scrive | webserver/handlers/admin/config.go:715 | SetStreamOutputVariants |
| 4 | Setting | Transcoder | output qualities at the next broadcast | legge | services/stream/stream.go:140 | GetStreamOutputVariants |

### Object storage settings

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Server Setup, Settings API, Setting, Video storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Server Setup | the streamer saves the storage form |

**Effects**

| node | what |
| --- | --- |
| Setting | the next broadcast is stored in the bucket |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Server Setup | bucket and credentials | usa | web/components/admin/config/server/EditStorage.tsx:126 | postConfigUpdateToAPI |
| 2 | Server Setup | Settings API | bucket and credentials | chiama | web/components/admin/config/server/EditStorage.tsx:127 | API_S3_INFO |
| 3 | Settings API | Setting | S3 configuration | scrive | webserver/handlers/admin/config.go:690 | SetS3Config |
| 4 | Setting | Video storage | S3 configuration at the next broadcast | legge | services/stream/storage.go:10 | GetS3Config |

### Logo change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, General, Settings API, Logo and favicon files, Setting, Outbox |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | General | the streamer uploads a logo |

**Effects**

| node | what |
| --- | --- |
| Logo and favicon files | the new logo is served |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | General | image | usa | web/components/admin/EditLogo.tsx:109 | postConfigUpdateToAPI |
| 2 | General | Settings API | image | chiama | web/components/admin/EditLogo.tsx:109 | postConfigUpdateToAPI |
| 3 | Settings API | Logo and favicon files | image | scrive | webserver/handlers/admin/config.go:256 | os.WriteFile |
| 4 | Settings API | Setting | name of the image | scrive | webserver/handlers/admin/config.go:263 | SetLogoPath |
| 5 | Settings API | Outbox | change of the profile | chiama | webserver/handlers/admin/config.go:273 | UpdateFollowersWithAccountUpdates |

### Emoji upload

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Emojis, Chat and users API, Emoji folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Emojis | the streamer uploads an emoji |

**Effects**

| node | what |
| --- | --- |
| Emoji folder | the emoji can be used in chat |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Emojis | image | usa | web/pages/admin/chat/emojis.tsx:124 | UPLOAD_EMOJI |
| 2 | Emojis | Chat and users API | image | chiama | web/pages/admin/chat/emojis.tsx:124 | UPLOAD_EMOJI |
| 3 | Chat and users API | Emoji folder | image | scrive | webserver/handlers/admin/emoji.go:62 | os.WriteFile |

### Emoji in the chat

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Chat panel, Viewer API, Emoji folder, Pages and static files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Chat panel | the text field loads |

**Effects**

| node | what |
| --- | --- |
| Chat panel | the emoji picker is filled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chat panel | Viewer API | list request | chiama | web/components/chat/ChatTextField/ChatTextField.tsx:253 | /api/emoji |
| 2 | Emoji folder | Viewer API | list of emoji | legge | webserver/handlers/emoji.go:17 | GetEmojiList |
| 3 | Emoji folder | Pages and static files | image | legge | webserver/handlers/emoji.go:30 | CustomEmojiPath |

### User moderation in the admin

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Users, Chat and users API, Chat user, Chat server, Banned address |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Users | the streamer acts on a user or a banned address |

**Effects**

| node | what |
| --- | --- |
| Chat user | the user's state changes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Users | action on a user | usa | web/pages/admin/users.tsx:204 | <UserActionsDropdown |
| 2 | Users | Chat and users API | ban, moderator choice or deletion | chiama | web/components/admin/UserActionsDropdown.tsx:32 | fetchData(url |
| 3 | Chat and users API | Chat user | moderator scope | scrive | webserver/handlers/admin/chat.go:227 | SetModerator |
| 4 | Chat and users API | Chat user | deletion | scrive | webserver/handlers/admin/users.go:82 | DeleteUser |
| 5 | Chat and users API | Chat server | clients to disconnect | chiama | webserver/handlers/admin/users.go:79 | DisconnectClients |
| 6 | Chat and users API | Banned address | ban to remove | scrive | webserver/handlers/admin/chat.go:97 | RemoveIPAddressBan |

### Message visibility in the admin

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Chat Messages, Chat and users API, Chat server, Chat message |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Chat Messages | the streamer hides or shows messages |

**Effects**

| node | what |
| --- | --- |
| Chat message | the visibility is saved and sent to the clients |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Chat Messages | messages to hide or show | usa | web/pages/admin/chat/messages.tsx:118 | UPDATE_CHAT_MESSGAE_VIZ |
| 2 | Chat Messages | Chat and users API | messages and visibility | chiama | web/pages/admin/chat/messages.tsx:118 | UPDATE_CHAT_MESSGAE_VIZ |
| 3 | Chat and users API | Chat server | messages and visibility | chiama | webserver/handlers/admin/chat.go:51 | SetMessagesVisibility |
| 4 | Chat server | Chat message | visibility | scrive | services/chat/messages.go:15 | SetMessageVisibilityForMessageIDs |

### Plugin installation from the catalog

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Streamer, Plugins, Plugins API, Owncast Directory, Plugin host, Plugin folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Plugins | the streamer installs a plugin of the catalog |

**Effects**

| node | what |
| --- | --- |
| Plugin folder | the plugin is installed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Plugins | plugin to install | usa | web/pages/admin/plugins.tsx:276 | PLUGIN_REGISTRY_INSTALL |
| 2 | Plugins | Plugins API | catalog request | chiama | web/pages/admin/plugins.tsx:80 | PLUGIN_REGISTRY_LIST |
| 3 | Plugins API | Owncast Directory | catalog request | chiama | pluginhost/registry.go:81 | registryHTTPClient.Get |
| 4 | Plugins | Plugins API | plugin and version | chiama | web/pages/admin/plugins.tsx:276 | PLUGIN_REGISTRY_INSTALL |
| 5 | Plugins API | Owncast Directory | package download | chiama | pluginhost/registry.go:237 | registryHTTPClient.Get(downloadURL) |
| 6 | Plugins API | Plugin host | package with a verified hash | chiama | pluginhost/registry.go:159 | manager.Install |
| 7 | Plugin host | Plugin folder | package | scrive | services/plugins/manager.go:948 | atomicWritePackage |

### Plugin upload

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Plugins, Plugins API, Plugin host, Plugin folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Plugins | the streamer uploads a package |

**Effects**

| node | what |
| --- | --- |
| Plugin folder | the plugin is installed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Plugins | package file | usa | web/pages/admin/plugins.tsx:166 | PLUGIN_UPLOAD |
| 2 | Plugins | Plugins API | package file | chiama | web/pages/admin/plugins.tsx:166 | fetch(PLUGIN_UPLOAD |
| 3 | Plugins API | Plugin host | package | chiama | pluginhost/pluginhost.go:1224 | InstallUploaded |
| 4 | Plugin host | Plugin folder | package | scrive | services/plugins/manager.go:948 | atomicWritePackage |

### Plugin activation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Plugins, Plugins API, Plugin host, Setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Plugins | the streamer enables or disables a plugin |

**Effects**

| node | what |
| --- | --- |
| Plugin host | the plugin runs or stops |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Plugins | choice to enable or disable | usa | web/pages/admin/plugins.tsx:136 | pluginActionUrl |
| 2 | Plugins | Plugins API | choice | chiama | web/pages/admin/plugins.tsx:136 | pluginActionUrl |
| 3 | Plugins API | Plugin host | choice | chiama | pluginhost/pluginhost.go:1182 | p.manager.Enable |
| 4 | Plugin host | Setting | enabled plugins and approved permissions | scrive | services/plugins/manager.go:757 | saveEnabledSet |

### Plugin settings change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Plugin configuration, Plugins API, Setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Plugin configuration | the streamer saves the form |

**Effects**

| node | what |
| --- | --- |
| Setting | the plugin reads the new values |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Plugin configuration | values of the plugin | usa | web/components/admin/plugins/PluginConfigForm.tsx:52 | pluginConfigUrl |
| 2 | Plugin configuration | Plugins API | values of the plugin | chiama | web/components/admin/plugins/PluginConfigForm.tsx:52 | pluginConfigUrl |
| 3 | Plugins API | Setting | values of the plugin | scrive | pluginhost/pluginhost.go:1138 | Set(runtimeConfigKey |

### Plugin discovery

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Plugin folder scan, Plugin folder, Plugin host |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Plugin folder scan | every 2 seconds |

**Effects**

| node | what |
| --- | --- |
| Plugin host | the list of plugins is current |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Plugin folder | Plugin folder scan | installed packages | legge | services/plugins/manager.go:1294 | os.ReadDir |
| 2 | Plugin folder scan | Plugin host | added, changed and removed plugins | chiama | services/plugins/manager.go:1401 | m.scan(ctx) |

### Plugin ticks and timers

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Plugin tick, Plugin timers, Plugin host |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Plugin tick | every second |
| orario | Plugin timers | when a timer that a plugin set expires |

**Effects**

| node | what |
| --- | --- |
| Plugin host | plugin handlers run |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Plugin tick | Plugin host | tick | chiama | pluginhost/pluginhost.go:834 | plugins.EventTick |
| 2 | Plugin timers | Plugin host | expired timer | chiama | services/plugins/timer.go:103 | h.fire(e) |

### Plugin content on the page

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer API, Plugin host, Plugin tab, Plugin folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Viewer API | GET /api/config |

**Effects**

| node | what |
| --- | --- |
| Plugin tab | tabs, styles and content of the plugins |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer API | Plugin host | content for the viewer | chiama | webserver/handlers/config.go:98 | prependPluginPageContent |
| 2 | Plugin folder | Plugin host | files of the plugin | legge | pluginhost/pluginhost.go:599 | fs.ReadFile |
| 3 | Plugin tab | Viewer API | tabs in the configuration | chiama | web/services/client-config-service.ts:12 | fetch(ENDPOINT) |

### Player reports

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Video player, Viewer API, Metrics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Video player | a timer and the player's events |

**Effects**

| node | what |
| --- | --- |
| Metrics | the player's latency, errors and speed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Video player | Viewer API | CMCD report of the playback | trasferisce | web/components/video/metrics/playback.js:313 | URL_CMCD_COLLECTOR |
| 2 | Viewer API | Metrics | playback measurements | chiama | webserver/handlers/hlsMetrics.go:201 | RegisterPlaybackReport |

### Metrics collection

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Hardware polling, Playback polling, Viewer count polling, Server machine, Metrics, Stream service, Chat server, Viewer metrics store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Hardware polling | every 2 minutes |
| orario | Playback polling | every 2 minutes |
| orario | Viewer count polling | every 2 minutes |

**Effects**

| node | what |
| --- | --- |
| Metrics | current metrics |
| Viewer metrics store | viewers over time |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server machine | Hardware polling | CPU, memory and disk | legge | metrics/hardware.go:21 | cpu.Percent |
| 2 | Hardware polling | Metrics | measurements and alerts | scrive | metrics/metrics.go:188 | handleAlerting |
| 3 | Playback polling | Metrics | health of the stream | scrive | metrics/playback.go:22 | generateStreamHealthOverview |
| 4 | Stream service | Viewer count polling | number of viewers | legge | metrics/viewers.go:27 | s.stream.GetStatus() |
| 5 | Chat server | Viewer count polling | number of chat clients | legge | metrics/viewers.go:50 | s.chat.GetClients() |
| 6 | Viewer count polling | Viewer metrics store | counts with their time | scrive | metrics/viewers.go:39 | InsertRows |

### Monitoring in the admin

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Hardware Info, Stream Performance, Viewer Info, Monitoring API, Metrics, Viewer metrics store, Stream service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Viewer Info | the streamer opens a monitoring screen |

**Effects**

| node | what |
| --- | --- |
| Viewer Info | charts and tables of the stream |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Viewer Info | visit | usa | web/components/admin/MainLayout.tsx:260 | /admin/viewer-info |
| 2 | Viewer Info | Monitoring API | viewers over time | chiama | web/pages/admin/viewer-info.tsx:59 | fetchData(url) |
| 3 | Viewer Info | Monitoring API | clients that are playing | chiama | web/pages/admin/viewer-info.tsx:69 | PLAYBACK_CLIENT_DETAILS |
| 4 | Hardware Info | Monitoring API | hardware use | chiama | web/pages/admin/hardware-info.tsx:37 | HARDWARE_STATS |
| 5 | Stream Performance | Monitoring API | playback metrics | chiama | web/pages/admin/stream-health.tsx:68 | API_STREAM_HEALTH_METRICS |
| 6 | Metrics | Monitoring API | hardware use | legge | webserver/handlers/admin/hardware.go:12 | GetMetrics |
| 7 | Viewer metrics store | Monitoring API | viewers over time | legge | webserver/handlers/admin/viewers.go:28 | GetViewersOverTime |
| 8 | Stream service | Monitoring API | active viewers | legge | webserver/handlers/admin/viewers.go:58 | GetActiveViewers |

### Broadcast status in the admin

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Home, Stream title bar, Monitoring API, Stream service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Home | the streamer opens the admin |

**Effects**

| node | what |
| --- | --- |
| Home | the state of the broadcast |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Home | visit | usa | web/components/admin/MainLayout.tsx:258 | >Home< |
| 2 | Stream title bar | Monitoring API | status request | chiama | web/utils/server-status-context.tsx:128 | fetchData(STATUS) |
| 3 | Home | Monitoring API | recent warnings | chiama | web/pages/admin/index.tsx:54 | LOGS_WARN |
| 4 | Stream service | Monitoring API | broadcaster, viewers, live state | legge | webserver/handlers/admin/status.go:16 | GetStatus |

### Prometheus scrape

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Prometheus, Monitoring API, Metrics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Monitoring API | GET /api/admin/prometheus |

**Effects**

| node | what |
| --- | --- |
| Prometheus | the server's metrics |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Prometheus | Monitoring API | scrape request | chiama | webserver/handlers/integrations.go:93 | GetPrometheusAPI |
| 2 | Metrics | Monitoring API | gauges | legge | webserver/handlers/integrations.go:96 | promhttp.Handler() |

### Server log

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Streaming server, Transcoder, Log files, Logs, Monitoring API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Streaming server | the server runs |
| controllo dell'interfaccia | Logs | the streamer opens the logs |

**Effects**

| node | what |
| --- | --- |
| Log files | rotated log files |
| Logs | recent entries on the screen |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streaming server | Log files | log entries | scrive | logging/logging.go:47 | rotatelogs.New |
| 2 | Transcoder | Log files | output of ffmpeg | scrive | services/transcoder/transcoder.go:183 | transcoderLog |
| 3 | Logs | Monitoring API | recent entries | chiama | web/pages/admin/logs.tsx:15 | LOGS_ALL |
| 4 | Streaming server | Monitoring API | entries kept in memory | legge | webserver/handlers/admin/logs.go:15 | AllEntries |

### Hourly database backup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Database backup, Database, Backup folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Database backup | every hour |

**Effects**

| node | what |
| --- | --- |
| Backup folder | the last dump and up to 24 older ones |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database | Database backup | whole database as SQL | legge | utils/backup.go:83 | DumpDB |
| 2 | Database backup | Backup folder | compressed dump | scrive | utils/backup.go:90 | os.OpenFile |

### Database restore

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Streamer, Streaming server, Backup folder, Database file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Streaming server | owncast -restoreDatabase FILE |

**Effects**

| node | what |
| --- | --- |
| Database file | the database of the backup |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Streaming server | backup file to restore | usa | main.go:58 | restoreDatabase |
| 2 | Backup folder | Streaming server | compressed dump | legge | utils/backup.go:22 | os.ReadFile |
| 3 | Streaming server | Database file | restored database | scrive | utils/backup.go:59 | db.Exec(rawSQL) |

### Schema upgrade at start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Streaming server, Schema migrations, Database file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Streaming server | the server starts |

**Effects**

| node | what |
| --- | --- |
| Database file | the schema is current |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streaming server | Schema migrations | open database | chiama | services/datastore/data.go:72 | migrations.Run |
| 2 | Schema migrations | Database file | schema changes | scrive | persistence/migrations/migrations.go:67 | goose.Up |

### New release check

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Stream title bar, Upgrade, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Stream title bar | the admin opens |

**Effects**

| node | what |
| --- | --- |
| Upgrade | the notes of the newest release |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stream title bar | GitHub | latest release | chiama | web/components/admin/MainLayout.tsx:120 | upgradeVersionAvailable |
| 2 | Upgrade | GitHub | latest release | chiama | web/pages/admin/upgrade.tsx:50 | getGithubRelease |

### Owncast news

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Home, Owncast website |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Home | the admin home opens |

**Effects**

| node | what |
| --- | --- |
| Home | the latest news |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Home | Owncast website | news feed | chiama | web/components/admin/NewsFeed.tsx:62 | OWNCAST_FEED_URL |

### Followers on the page

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, Followers tab, Viewer API, Follower |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Followers tab | a viewer opens the tab |

**Effects**

| node | what |
| --- | --- |
| Followers tab | the followers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Followers tab | tab opened | usa | web/components/ui/Content/DesktopContent.tsx:64 | <FollowerCollection |
| 2 | Followers tab | Viewer API | page of the list | chiama | web/components/ui/followers/FollowerCollection/FollowerCollection.tsx:28 | await fetch( |
| 3 | Follower | Viewer API | approved followers | legge | webserver/handlers/followers.go:11 | GetFollowers(limit, offset) |

### Fediverse activity review

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Fediverse Actions, Federation API, Fediverse activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Fediverse Actions | the streamer opens the screen |

**Effects**

| node | what |
| --- | --- |
| Fediverse Actions | follows, likes and shares |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Fediverse Actions | visit | usa | web/components/admin/MainLayout.tsx:223 | /admin/federation/actions |
| 2 | Fediverse Actions | Federation API | page of the list | chiama | web/pages/admin/federation/actions.tsx:30 | fetchData(u |
| 3 | Fediverse activity | Federation API | received activities | legge | webserver/handlers/admin/federation.go:210 | GetInboundActivities |

### Social features setup

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Configure Social Features, Settings API, Setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Configure Social Features | the streamer enables the federation |

**Effects**

| node | what |
| --- | --- |
| Setting | the server answers the Fediverse |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Configure Social Features | federation choices | usa | web/pages/admin/config-federation.tsx:339 | FIELD_PROPS_ENABLE_FEDERATION |
| 2 | Configure Social Features | Settings API | federation choices | chiama | web/pages/admin/config-federation.tsx:177 | postConfigUpdateToAPI |
| 3 | Settings API | Setting | federation enabled | scrive | webserver/handlers/admin/federation.go:50 | SetFederationEnabled |

### Go-live notices setup

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Notifications, Settings API, Setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Notifications | the streamer saves a channel |

**Effects**

| node | what |
| --- | --- |
| Setting | the next go-live notice uses the channel |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Notifications | Discord webhook or push choice | usa | web/pages/admin/config-notify.tsx:107 | <Discord |
| 2 | Notifications | Settings API | Discord webhook and message | chiama | web/components/admin/notification/discord.tsx:75 | /notifications/discord |
| 3 | Notifications | Settings API | browser push choice and message | chiama | web/components/admin/notification/browser.tsx:75 | /notifications/browser |
| 4 | Settings API | Setting | Discord configuration | scrive | webserver/handlers/admin/notifications.go:28 | SetDiscordConfig |
| 5 | Settings API | Setting | browser push configuration | scrive | webserver/handlers/admin/notifications.go:53 | SetBrowserPushConfig |

### External actions setup

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, External Actions, Settings API, Setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | External Actions | the streamer saves an action |

**Effects**

| node | what |
| --- | --- |
| Setting | the stream page shows the button |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | External Actions | button to show | usa | web/pages/admin/actions.tsx:254 | postConfigUpdateToAPI |
| 2 | External Actions | Settings API | list of actions | chiama | web/pages/admin/actions.tsx:255 | API_EXTERNAL_ACTIONS |
| 3 | Settings API | Setting | list of actions | scrive | webserver/handlers/admin/config.go:811 | SetExternalActions |

### Social links setup

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Streamer, Social Items, Viewer API, Settings API, Setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Social Items | the streamer saves the links |

**Effects**

| node | what |
| --- | --- |
| Setting | the stream page shows the links |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streamer | Social Items | links to profiles | usa | web/pages/admin/config-social-items.tsx:14 | <EditSocialLinks |
| 2 | Social Items | Viewer API | known platforms | chiama | web/components/admin/config/general/EditSocialLinks.tsx:76 | SOCIAL_PLATFORMS_LIST |
| 3 | Social Items | Settings API | links to profiles | chiama | web/components/admin/config/general/EditSocialLinks.tsx:154 | API_SOCIAL_HANDLES |
| 4 | Settings API | Setting | links to profiles | scrive | webserver/handlers/admin/config.go:741 | SetSocialHandles |

### Stream embedded in another site

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, Video embed, Read-only chat embed, Read/write chat embed, Chat panel, Video player, HLS endpoint |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Video embed | GET /embed/video |
| rotta | Read-only chat embed | GET /embed/chat/readonly |
| rotta | Read/write chat embed | GET /embed/chat/readwrite |

**Effects**

| node | what |
| --- | --- |
| Video player | the stream plays in the other site |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Video embed | visit of a page that embeds the player | usa | web/pages/embed/video/index.tsx:21 | VideoEmbed |
| 2 | Video embed | Video player | address of the playlist | usa | web/pages/embed/video/index.tsx:82 | /hls/stream.m3u8 |
| 3 | Video player | HLS endpoint | playlists and segments | chiama | web/components/video/VideoJS/VideoJS.tsx:56 | player.src |
| 4 | Read-only chat embed | Chat panel | messages | usa | web/pages/embed/chat/readonly/index.tsx:42 | <ChatContainer |
| 5 | Read/write chat embed | Chat panel | messages | usa | web/pages/embed/chat/readwrite/index.tsx:108 | <ChatContainer |

### Plugin notices

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Plugin host, Setting, Discord, Web push service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Plugin host | a plugin calls a notification host function |

**Effects**

| node | what |
| --- | --- |
| Discord | a message in the channel |
| Web push service | a push notification |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Setting | Plugin host | name of the server and channel configuration | legge | pluginhost/pluginhost.go:2089 | cfg.GetServerName() |
| 2 | Plugin host | Discord | text of the plugin | trasferisce | pluginhost/pluginhost.go:2094 | notifier.Send(text) |
| 3 | Plugin host | Web push service | notification of the plugin | trasferisce | pluginhost/pluginhost.go:2118 | notifier.Send(destination |

### Plugin data on disk

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Plugin host, Plugin storage folder, Public files folder, Pages and static files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Plugin host | a plugin calls a storage host function |

**Effects**

| node | what |
| --- | --- |
| Plugin storage folder | the plugin's data |
| Public files folder | a file served under /public |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Plugin host | Plugin storage folder | files of the plugin | scrive | pluginhost/pluginhost.go:1527 | os.WriteFile(full |
| 2 | Plugin host | Plugin storage folder | rows of the plugin's private database | scrive | pluginhost/sqlite.go:257 | sql.Open |
| 3 | Plugin host | Public files folder | uploaded asset | scrive | pluginhost/pluginhost.go:2225 | os.WriteFile |
| 4 | Public files folder | Pages and static files | public file | legge | webserver/router/router.go:67 | config.PublicFilesPath |

### Plugin page request

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Browser, Plugin pages, Plugin host, Access control |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Plugin pages | GET /plugins/{slug}/* |

**Effects**

| node | what |
| --- | --- |
| Browser | a file, a page or an event stream of the plugin |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Plugin pages | request of a plugin's path | chiama | webserver/router/router.go:86 | /plugins/* |
| 2 | Plugin pages | Access control | request of an admin path of the plugin | chiama | pluginhost/pluginhost.go:842 | RequireAdmin |
| 3 | Plugin pages | Plugin host | request for the plugin's handler | chiama | services/plugins/server.go:494 | serveDynamic |

### Local server content for a trial

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Contributor, Load tests, Settings API, Chat server, RTMP ingest |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Load tests | a script of test/ |

**Effects**

| node | what |
| --- | --- |
| Settings API | a local server with content, messages and a stream |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Load tests | script to run | usa | test/README.md:17 | node fakeChat.js |
| 2 | Load tests | Settings API | sample settings | chiama | test/populateContent.sh:10 | /api/admin/config/name |
| 3 | Load tests | Chat server | sample messages | trasferisce | test/fakeChat.js:52 | ws.send |
| 4 | Load tests | RTMP ingest | test video | trasferisce | test/ocTestStream.sh:79 | -f flv |

### Web bundle publication

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Contributor, Github Actions, Web bundle build, Pages and static files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to develop that touches web/ |

**Effects**

| node | what |
| --- | --- |
| Pages and static files | the website that the server embeds |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Github Actions | change of the web code | attiva | .github/workflows/javascript-format-test-build.yml:19 | develop |
| 2 | Github Actions | Web bundle build | bundle request | attiva | .github/workflows/javascript-format-test-build.yml:296 | build/web/bundleWeb.sh |
| 3 | Web bundle build | Pages and static files | exported website | scrive | build/web/bundleWeb.sh:54 | ../static/web |
| 4 | Github Actions | Pages and static files | commit of the bundle | scrive | .github/workflows/javascript-format-test-build.yml:310 | static/web |

### Nightly images and binaries

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, Nightly build, GitHub Container Registry, AWS S3 or a compatible object store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | every day at 02:00 UTC |

**Effects**

| node | what |
| --- | --- |
| GitHub Container Registry | the nightly image |
| AWS S3 or a compatible object store | the nightly binaries |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Nightly build | nightly run | attiva | .github/workflows/container.yaml:92 | container.sh |
| 2 | Nightly build | GitHub Container Registry | images for four platforms | trasferisce | build/develop/container.sh:24 | ghcr.io/owncast |
| 3 | Nightly build | AWS S3 or a compatible object store | zipped binaries and their index page | trasferisce | .github/workflows/container.yaml:174 | aws s3 cp |

### Go test run

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Contributor, Github Actions, Streaming server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to develop or pull request |

**Effects**

| node | what |
| --- | --- |
| Github Actions | test report |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Github Actions | change of the Go code | attiva | .github/workflows/go-tests.yaml:17 | pull_request |
| 2 | Github Actions | Streaming server | unit tests | usa | .github/workflows/go-tests.yaml:77 | go test -race |

### Web check run

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Contributor, Github Actions, Web unit tests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to develop or pull request that touches web/ |

**Effects**

| node | what |
| --- | --- |
| Github Actions | lint, unused code, tests and types checked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Github Actions | change of the web code | attiva | .github/workflows/javascript-format-test-build.yml:30 | pull_request |
| 2 | Github Actions | Web unit tests | unit tests | usa | .github/workflows/javascript-format-test-build.yml:197 | npm test |

### API test run

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, API tests, Streaming server, Broadcasting software |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to develop or pull request |

**Effects**

| node | what |
| --- | --- |
| Github Actions | test results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | API tests | test run in a container | attiva | .github/workflows/automated-end-to-end-api.yaml:106 | earthly +api-tests |
| 2 | API tests | Streaming server | start of a server built from the code | attiva | test/automated/tools.sh:91 | ./owncast -database |
| 3 | API tests | Broadcasting software | test stream from ffmpeg | attiva | test/automated/tools.sh:117 | ocTestStream.sh |

### Viewer gate test run

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, Viewer gate tests, Plugin SDK, Streaming server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to develop or pull request |

**Effects**

| node | what |
| --- | --- |
| Github Actions | test results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Viewer gate tests | test run | attiva | .github/workflows/auth-tests.yml:122 | test/automated/auth |
| 2 | Plugin SDK | Viewer gate tests | SDK to build the gate plugins | legge | test/automated/auth/run.sh:47 | git clone |
| 3 | Viewer gate tests | Streaming server | start of a server | attiva | test/automated/auth/run.sh:83 | start_owncast |

### Browser test run

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, Browser tests, Web bundle build, Streaming server, Viewer website, Cypress Cloud |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to develop or pull request |

**Effects**

| node | what |
| --- | --- |
| Github Actions | test results and videos |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Browser tests | test run | attiva | .github/workflows/browser-testing.yml:132 | test/automated/browser |
| 2 | Browser tests | Web bundle build | bundle request | attiva | test/automated/browser/run.sh:56 | bundleWeb.sh |
| 3 | Browser tests | Streaming server | start of a server | attiva | test/automated/browser/run.sh:119 | start_owncast |
| 4 | Browser tests | Viewer website | visits driven by Cypress | usa | test/automated/browser/run.sh:125 | desktop-offline |
| 5 | Browser tests | Cypress Cloud | record of the run | trasferisce | test/automated/browser/run.sh:101 | --record |

### HLS test run

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, HLS tests, Streaming server, AWS S3 or a compatible object store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to develop or pull request |

**Effects**

| node | what |
| --- | --- |
| Github Actions | test results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | HLS tests | test run | attiva | .github/workflows/hls-tests.yml:120 | ./run.sh |
| 2 | HLS tests | Streaming server | start of a server and of a stream | attiva | test/automated/hls/run.sh:13 | start_owncast |
| 3 | HLS tests | AWS S3 or a compatible object store | playlists read back from the bucket | usa | test/automated/hls/run-s3.sh:24 | update_storage_config |

### Plugin test run

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, Plugin tests, Plugin SDK, Plugin folder, Streaming server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to develop or pull request |

**Effects**

| node | what |
| --- | --- |
| Github Actions | test results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Plugin tests | test run in a container | attiva | .github/workflows/plugin-tests.yaml:101 | earthly +plugin-tests |
| 2 | Plugin SDK | Plugin tests | SDK and example plugins | legge | test/automated/plugins/run.sh:61 | git clone |
| 3 | Plugin tests | Plugin folder | built plugins | scrive | test/automated/plugins/run.sh:109 | PLUGIN_DIR |
| 4 | Plugin tests | Streaming server | start of a server | attiva | test/automated/plugins/run.sh:129 | start_owncast |

### Federation test run

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, Federation tests, Streaming server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to develop or pull request |

**Effects**

| node | what |
| --- | --- |
| Github Actions | test results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Federation tests | six test scripts | attiva | .github/workflows/activitypub-tests.yaml:75 | ./test-federation.sh |
| 2 | Federation tests | Streaming server | servers behind a local HTTPS proxy | usa | test/automated/activitypub/Caddyfile:25 | reverse_proxy |

### Upgrade test run

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, Upgrade tests, GitHub, Streaming server, Database file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | every Monday at 06:20 UTC |

**Effects**

| node | what |
| --- | --- |
| Github Actions | the upgrade is proved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Upgrade tests | weekly run | attiva | .github/workflows/upgrade-tests.yml:41 | upgrades/run.sh |
| 2 | Upgrade tests | GitHub | latest release | chiama | test/automated/upgrades/run.sh:177 | releases/latest |
| 3 | Upgrade tests | Streaming server | start of the release and of the current code | attiva | test/automated/upgrades/run.sh:207 | start_server |
| 4 | Database file | Upgrade tests | schema version | legge | test/automated/upgrades/run.sh:231 | goose_db_version |

### Screenshots on real browsers

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Contributor, Screenshot job, Streaming server, Browserstack |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Screenshot job | test/automated/screenshots/run.sh |

**Effects**

| node | what |
| --- | --- |
| Browserstack | screenshots of the page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Screenshot job | run request | attiva | test/automated/screenshots/run.sh:32 | node index.js |
| 2 | Screenshot job | Streaming server | start of a server | attiva | test/automated/screenshots/run.sh:29 | start_owncast |
| 3 | Screenshot job | Browserstack | list of browsers and address | chiama | test/automated/screenshots/index.js:129 | createScreenshotClient |

### Storybook publication

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, Storybook, Owncast website |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to develop that touches the components |

**Effects**

| node | what |
| --- | --- |
| Owncast website | the published Storybook |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Storybook | build of the stories | attiva | .github/workflows/build-storybook.yml:68 | build-storybook |
| 2 | Github Actions | Owncast website | request to publish the components | attiva | .github/workflows/build-storybook.yml:88 | bundle-components-library |

### Visual review of the components

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, Storybook, Chromatic |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to develop or pull request that touches the components |

**Effects**

| node | what |
| --- | --- |
| Chromatic | visual changes to review |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Chromatic | stories | trasferisce | .github/workflows/chromatic.yml:93 | chromaui/action |
| 2 | Storybook | Chromatic | stories to compare | legge | .github/workflows/chromatic.yml:95 | workingDir: web |

### Before and after screenshots of a pull request

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, Storybook, AWS S3 or a compatible object store, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | pull request that touches the components |

**Effects**

| node | what |
| --- | --- |
| GitHub | a comment with the images |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Storybook | build of the stories and screenshots | attiva | .github/workflows/storybook-screenshots.yml:92 | build-storybook |
| 2 | Github Actions | AWS S3 or a compatible object store | screenshots | trasferisce | .github/workflows/storybook-screenshots.yml:135 | aws s3 cp |
| 3 | Github Actions | GitHub | comment on the pull request | scrive | .github/workflows/storybook-screenshots.yml:183 | gh api |

### Translation exchange

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, Interface texts, Crowdin, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | every hour, and on a push that changes the texts |

**Effects**

| node | what |
| --- | --- |
| Interface texts | updated translations |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Interface texts | extraction of the texts | attiva | .github/workflows/translations.yml:57 | npm run translate |
| 2 | Github Actions | Crowdin | English texts | trasferisce | .github/workflows/translations.yml:62 | upload_sources |
| 3 | Crowdin | Github Actions | translations | legge | .github/workflows/translations.yml:76 | download_translations |
| 4 | Github Actions | GitHub | pull request with the translations | scrive | .github/workflows/translations.yml:105 | create-pull-request |

### API documentation generation

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, API code generator, API documentation page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push that changes openapi.yaml |

**Effects**

| node | what |
| --- | --- |
| API documentation page | the current reference |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API code generator | Github Actions | OpenAPI description | legge | .github/workflows/generate-api-documentation.yaml:25 | openapi.yaml |
| 2 | Github Actions | API documentation page | generated page | scrive | .github/workflows/generate-api-documentation.yaml:33 | docs/api/index.html |

### API code generation

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Contributor, API code generator, Admin API, Viewer API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | API code generator | make api-generate |

**Effects**

| node | what |
| --- | --- |
| Admin API | the routes of the description |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | API code generator | generation request | attiva | Makefile:71 | ./build/gen-api.sh |
| 2 | API code generator | Admin API | routes and types | trasferisce | webserver/handlers/generated/generated.gen.go:5948 | /admin/status |
| 3 | API code generator | Viewer API | routes and types | trasferisce | webserver/handlers/generated/generated.gen.go:5891 | /status |

### Query code generation

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Contributor, Query code generator, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Query code generator | make sqlc |

**Effects**

| node | what |
| --- | --- |
| Database | the typed queries |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Query code generator | generation request | attiva | Makefile:67 | generate |
| 2 | Query code generator | Database | typed queries | scrive | sqlc.yaml:9 | out: "db" |

### License list generation

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, License list |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push that changes the dependencies |

**Effects**

| node | what |
| --- | --- |
| License list | the current list |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | License list | licenses of the dependencies | scrive | .github/workflows/third-party-licenses.yml:46 | npm run licenses |

### Code security analysis

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, GitHub CodeQL |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to develop or pull request |

**Effects**

| node | what |
| --- | --- |
| GitHub CodeQL | alerts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | GitHub CodeQL | Go and JavaScript code | trasferisce | .github/workflows/codeql-analysis.yml:93 | codeql-action/analyze |

### Dependency updates

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Renovate, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Renovate | the schedule of the bot |

**Effects**

| node | what |
| --- | --- |
| GitHub | pull requests with new versions |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Renovate | GitHub | pull requests | scrive | renovate.json:9 | prConcurrentLimit |

### Stale issue closing

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | every two hours |

**Effects**

| node | what |
| --- | --- |
| GitHub | old issues and pull requests are closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | GitHub | comments and closures | scrive | .github/workflows/stale.yml:10 | actions/stale |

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
| development and release | yes |

| kind | path | manifest |
| --- | --- | --- |
| go-module | . | go.mod |
| go-module | tools | tools/go.mod |
| npm-package | web | web/package.json |
| npm-package | test | test/package.json |
| npm-package | test/load | test/load/package.json |
| npm-package | test/automated/api | test/automated/api/package.json |
| npm-package | test/automated/auth | test/automated/auth/package.json |
| npm-package | test/automated/auth/oauth-gate-test | test/automated/auth/oauth-gate-test/package.json |
| npm-package | test/automated/browser | test/automated/browser/package.json |
| npm-package | test/automated/hls | test/automated/hls/package.json |
| npm-package | test/automated/plugins | test/automated/plugins/package.json |
| cargo-crate | test/automated/plugins/native-wasm-plugin | test/automated/plugins/native-wasm-plugin/Cargo.toml |
| npm-package | test/automated/screenshots | test/automated/screenshots/package.json |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | declared_name |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/owncast/owncast | . | go | go.mod | go.sum | go, sql, yaml, shell, markup | `[{"tool": "go", "version": "1.26.2", "declared_in": "go.mod"}, {"tool": "go", "version": "1.26.5", "declared_in": ".github/workflows/go-tests.yaml"}, {"tool": "go", "version": "alpine", "declared_in": "Dockerfile"}]` | chi, oapi-codegen, openapi, sqlite, goose, sqlc, extism, wazero, testify, aws.s3, prometheus, ffmpeg, docker, earthly, gorilla websocket, go-fed activity (superseriousbusiness), httpsig, webpush-go, joy5 (rtmp), geoip2, tstorage, logrus, goldmark, bluemonday, gopsutil, lefthook, golangcilint | `{"command": "go run main.go", "declared_in": "README.md", "port": 8080}` | `{"command": "go test ./...", "declared_in": "Makefile"}` |  |
| github.com/owncast/owncast/tools | tools | go | tools/go.mod | tools/go.sum | go | `[{"tool": "go", "version": "1.26.6", "declared_in": "tools/go.mod"}]` | oapi-codegen, sqlc, golangcilint, lefthook, gofumpt, shellcheck |  |  |  |
| owncast-web | web | npm | web/package.json | web/package-lock.json | typescript, javascript, css, scss, markup | `[{"tool": "npm", "version": "11.6.2", "declared_in": "web/package.json"}, {"tool": "node", "version": "24.12.0", "declared_in": ".github/workflows/javascript-format-test-build.yml"}, {"tool": "typescript", "version": "^6.0.0", "declared_in": "web/package.json"}]` | nextjs, react, antd, storybook, jest, testinglibrary, cypress, typescript, jotai, xstate, video.js, codemirror, chart.js, emoji-mart, next-export-i18n, sass, style-dictionary, workbox, msw, eslint, stylelint, prettier, knip, chromatic, puppeteer, babel, mermaid, postcss | `{"command": "next dev", "declared_in": "web/package.json", "port": 3000}` | `{"command": "jest", "declared_in": "web/package.json"}` |  |
|  | test | npm | test/package.json | test/package-lock.json | javascript, shell |  | node-fetch, ws |  |  |  |
| owncast-load-tests | test/load | npm | test/load/package.json | test/load/package-lock.json | javascript, yaml |  | artillery, ws |  |  |  |
|  | test/automated/api | npm | test/automated/api/package.json | test/automated/api/package-lock.json | javascript, shell |  | jest, supertest, ajv, websocket |  | `{"command": "jest *.test.js", "declared_in": "test/automated/api/package.json"}` | owncast-test-automation |
| owncast-auth-gate-integration-tests | test/automated/auth | npm | test/automated/auth/package.json | test/automated/auth/package-lock.json | javascript, shell | `[{"tool": "node", "version": "24", "declared_in": ".github/workflows/auth-tests.yml"}]` | jest, supertest, oidc-provider |  | `{"command": "jest *.test.js", "declared_in": "test/automated/auth/package.json"}` |  |
| oauth-gate-test | test/automated/auth/oauth-gate-test | npm | test/automated/auth/oauth-gate-test/package.json |  | javascript |  | owncast plugin SDK |  | `{"command": "owncast-plugin build && owncast-plugin test", "declared_in": "test/automated/auth/oauth-gate-test/package.json"}` |  |
| owncast-browser-tests | test/automated/browser | npm | test/automated/browser/package.json | test/automated/browser/package-lock.json | javascript, shell | `[{"tool": "node", "version": "24.12.0", "declared_in": ".github/workflows/browser-testing.yml"}]` | cypress |  | `{"command": "npx cypress run", "declared_in": "test/automated/browser/run.sh"}` |  |
|  | test/automated/hls | npm | test/automated/hls/package.json | test/automated/hls/package-lock.json | javascript, shell |  | jest, m3u8-parser, node-fetch |  | `{"command": "jest --bail", "declared_in": "test/automated/hls/package.json"}` | owncast-test-automation |
| owncast-plugin-integration-tests | test/automated/plugins | npm | test/automated/plugins/package.json |  | javascript, shell |  | jest, supertest, ws |  | `{"command": "jest *.test.js", "declared_in": "test/automated/plugins/package.json"}` |  |
| native-wasm-test | test/automated/plugins/native-wasm-plugin | cargo | test/automated/plugins/native-wasm-plugin/Cargo.toml | test/automated/plugins/native-wasm-plugin/Cargo.lock | rust | `[{"tool": "rust", "version": "1.97.1", "declared_in": "Earthfile"}]` | rust, cargo, extism |  |  |  |
| screenshots | test/automated/screenshots | npm | test/automated/screenshots/package.json | test/automated/screenshots/package-lock.json | javascript, shell |  | browserstack |  |  |  |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| http | owncast-web | github.com/owncast/owncast | web/next.config.js:28 | web/utils/apis.ts:8 | NEXT_PUBLIC_API_HOST + api/admin/, same origin in production |
| websocket | owncast-web | github.com/owncast/owncast |  | web/services/websocket-service.ts:57 | /ws |
| embeds the build output | github.com/owncast/owncast | owncast-web | build/web/bundleWeb.sh:54 | static/static.go:17 | static/web |
| generates code | github.com/owncast/owncast/tools | github.com/owncast/owncast | Makefile:71 | build/gen-api.sh:32 | oapi-codegen into webserver/handlers/generated |
| generates code | github.com/owncast/owncast/tools | github.com/owncast/owncast | sqlc.yaml:9 | Makefile:67 | sqlc into db |
| builds and runs | test/automated/api | github.com/owncast/owncast |  | test/automated/tools.sh:86 | go build -cover, then HTTP on port 8080 |
| builds and runs | owncast-auth-gate-integration-tests | github.com/owncast/owncast |  | test/automated/auth/run.sh:83 | tools.sh start_owncast |
| builds with the plugin SDK | owncast-auth-gate-integration-tests | oauth-gate-test |  | test/automated/auth/run.sh:76 | copied into the SDK checkout |
| builds and runs | owncast-browser-tests | github.com/owncast/owncast |  | test/automated/browser/run.sh:119 | tools.sh start_owncast |
| builds | owncast-browser-tests | owncast-web |  | test/automated/browser/run.sh:56 | build/web/bundleWeb.sh |
| builds and runs | test/automated/hls | github.com/owncast/owncast |  | test/automated/hls/run.sh:13 | tools.sh start_owncast |
| builds and runs | owncast-plugin-integration-tests | github.com/owncast/owncast |  | test/automated/plugins/run.sh:129 | tools.sh start_owncast |
| builds and installs | owncast-plugin-integration-tests | native-wasm-test |  | test/automated/plugins/run.sh:117 | cargo build, copied into data/plugins |
| builds and runs | screenshots | github.com/owncast/owncast |  | test/automated/screenshots/run.sh:29 | tools.sh start_owncast |
| http | owncast-load-tests | github.com/owncast/owncast |  | test/load/hls.yaml:2 | http://localhost:8080 |
| http and websocket | test | github.com/owncast/owncast |  | test/fakeChat.js:26 | http://localhost:8080 |

## 8. External services and projects

| name | type | declared_in | what | registry | used_by | also | url |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  | database | go.mod:24, sqlc.yaml:3 |  | sqlite | services/datastore/data.go:55, pluginhost/sqlite.go:257, utils/backup.go:54 |  |  |
|  | database | go.mod:13 |  | aws.s3 | services/storage/s3Storage.go:194, services/storage/s3Storage.go:296, services/storage/s3Storage.go:312 | the nightly build and the test videos are published with the aws command in CI |  |
| Fediverse servers (ActivityPub) | servizio o API | go.mod:6, go.mod:17 |  |  | services/activitypub/workerpool/outbound.go:352, services/activitypub/resolvers/resolve.go:79, services/activitypub/webfinger/webfinger.go:62 |  |  |
| Other Owncast servers | servizio o API | services/activitypub/utils/nodeinfo.go |  |  | services/activitypub/utils/nodeinfo.go:81, services/activitypub/utils/nodeinfo.go:126 |  |  |
| Owncast Directory | servizio o API | config/defaults.go:82, pluginhost/registry.go:42 |  |  | yp/yp.go:153, pluginhost/registry.go:81, pluginhost/registry.go:203, pluginhost/registry.go:237 |  | https://owncast.directory |
|  | servizio o API | notifications/discord/discord.go |  | discord | notifications/discord/discord.go:55 |  |  |
| Web push service | servizio o API | go.mod:8 |  |  | notifications/browser/browser.go:81, web/services/notifications-service.ts:35 |  |  |
| IndieAuth provider | autenticazione | auth/indieauth/client.go |  |  | auth/indieauth/client.go:84 |  |  |
| Webhook receiver | servizio o API | services/webhooks/workerpool.go |  |  | services/webhooks/workerpool.go:139 |  |  |
|  | altro | Dockerfile:26, Earthfile:152 |  | ffmpeg | services/transcoder/transcoder.go:160, services/transcoder/thumbnailGenerator.go:109, services/transcoder/thumbnailGenerator.go:137 |  |  |
|  | servizio o API | go.mod:33 |  | prometheus | webserver/handlers/integrations.go:96, metrics/prometheus.go:10, services/chat/chat.go:78 |  |  |
|  | servizio o API | web/utils/apis.ts:146 |  | github | web/utils/apis.ts:275, test/automated/upgrades/run.sh:177 |  |  |
| Owncast website | servizio o API | web/components/admin/NewsFeed.tsx:14 |  |  | web/components/admin/NewsFeed.tsx:62, .github/workflows/build-storybook.yml:87 |  | https://owncast.online |
|  | servizio o API | .github/workflows |  | github.actions |  |  |  |
|  | servizio o API | .github/workflows/codeql-analysis.yml:67 |  | github.codeql |  |  |  |
| GitHub Container Registry | servizio o API | build/develop/container.sh:24, Earthfile:170 |  |  |  |  |  |
|  | servizio o API | web/package.json:108, .github/workflows/chromatic.yml:93 |  | chromatic |  |  |  |
|  | servizio o API | crowdin.yml:1, .github/workflows/translations.yml:60 |  | crowdin |  |  |  |
|  | servizio o API | test/automated/screenshots/package.json:12 |  | browserstack | test/automated/screenshots/index.js:129 |  |  |
|  | servizio o API | test/automated/browser/cypress.config.js:56 |  | cypressci | test/automated/browser/run.sh:101 |  |  |
|  | servizio o API | renovate.json, web/renovate.json |  | renovate |  |  |  |
| localhost.run | servizio o API | test/test-local.sh:35, contrib/local-test.bat:35 | SSH tunnel to a local server, for development |  |  |  |  |
| pinggy | servizio o API | test/test-local.sh:39 | SSH tunnel to a local server, for development |  |  |  |  |

## 9. Entry points

### route

| kind | module | method | path | what | handler | at | auth | dispatches | literal |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| websocket | github.com/owncast/owncast | ANY | /ws |  | webserver/handlers/handlers.go::HandleWebsocketConnection | webserver/router/router.go:64 | chat user token in the query |  |  |
| file server | github.com/owncast/owncast | ANY | /public/* |  | webserver/router/router.go:67 | webserver/router/router.go:68 | none |  |  |
|  | github.com/owncast/owncast | ANY | /hls/* |  | webserver/handlers/hls.go::HandleHLSRequest | webserver/router/router.go:71 | none |  |  |
| pages | github.com/owncast/owncast | ANY | /admin/* |  | webserver/handlers/index.go::IndexHandler | webserver/router/router.go:74 | admin |  |  |
|  | github.com/owncast/owncast | ANY | /federation/user/* |  | services/activitypub/controllers/actors.go::ActorHandler | webserver/router/router.go:77 | none; inbox activities are verified by HTTP signature | GET /federation/user/{account}, POST /federation/user/{account}/inbox, GET /federation/user/{account}/outbox, GET /federation/user/{account}/followers |  |
|  | github.com/owncast/owncast | ANY | /federation/* |  | services/activitypub/controllers/object.go::ObjectHandler | webserver/router/router.go:80 | none |  |  |
|  | github.com/owncast/owncast | ANY | /plugins/* |  | services/plugins/server.go::ServeHTTP | webserver/router/router.go:86 | admin on the paths a manifest declares as admin |  |  |
| pages | github.com/owncast/owncast | ANY | /* |  | webserver/handlers/index.go::IndexHandler | webserver/router/router.go:90 | none |  |  |
|  | github.com/owncast/owncast | ANY | /debug/vars | always answers 404 | webserver/router/router.go:122 | webserver/router/router.go:121 | none |  |  |
|  | github.com/owncast/owncast | ANY | /embed/chat | redirects to /embed/chat/readonly | webserver/router/router.go:126 | webserver/router/router.go:124 | none |  |  |
|  | github.com/owncast/owncast | ANY | /thumbnail.jpg |  | webserver/handlers/images.go::GetThumbnail | webserver/router/router.go:169 | none |  |  |
|  | github.com/owncast/owncast | ANY | /preview.gif |  | webserver/handlers/images.go::GetPreview | webserver/router/router.go:170 | none |  |  |
|  | github.com/owncast/owncast | ANY | /logo |  | webserver/handlers/logo.go::GetLogo | webserver/router/router.go:171 | none |  |  |
|  | github.com/owncast/owncast | ANY | /favicon.ico |  | webserver/handlers/favicon.go::GetFavicon | webserver/router/router.go:172 | none |  |  |
|  | github.com/owncast/owncast | ANY | /logo/external |  | webserver/handlers/logo.go::GetCompatibleLogo | webserver/router/router.go:174 | none |  |  |
|  | github.com/owncast/owncast | ANY | /customjavascript |  | webserver/handlers/customJavascript.go::ServeCustomJavascript | webserver/router/router.go:177 | none |  |  |
|  | github.com/owncast/owncast | ANY | /robots.txt |  | webserver/handlers/robots.go::GetRobotsDotTxt | webserver/router/router.go:180 | none |  |  |
|  | github.com/owncast/owncast | ANY | /img/emoji/* |  | webserver/handlers/emoji.go::GetCustomEmojiImage | webserver/router/router.go:187 | none |  | emojiDir |
|  | github.com/owncast/owncast | ANY | /.well-known/webfinger |  | services/activitypub/controllers/webfinger.go::WebfingerHandler | webserver/router/router.go:190 | none |  |  |
|  | github.com/owncast/owncast | ANY | /.well-known/host-meta |  | services/activitypub/controllers/nodeinfo.go::HostMetaController | webserver/router/router.go:193 | none |  |  |
|  | github.com/owncast/owncast | ANY | /.well-known/nodeinfo |  | services/activitypub/controllers/nodeinfo.go::NodeInfoController | webserver/router/router.go:196 | none |  |  |
|  | github.com/owncast/owncast | ANY | /.well-known/x-nodeinfo2 |  | services/activitypub/controllers/nodeinfo.go::XNodeInfo2Controller | webserver/router/router.go:199 | none |  |  |
|  | github.com/owncast/owncast | ANY | /nodeinfo/2.0 |  | services/activitypub/controllers/nodeinfo.go::NodeInfoV2Controller | webserver/router/router.go:202 | none |  |  |
|  | github.com/owncast/owncast | ANY | /api/v1/instance |  | services/activitypub/controllers/nodeinfo.go::InstanceV1Controller | webserver/router/router.go:205 | none |  |  |
|  | github.com/owncast/owncast | PUT | /{variant}/{file} | local listener on a free port, called by ffmpeg | services/transcoder/fileWriterReceiverService.go::uploadHandler | services/transcoder/fileWriterReceiverService.go:50 | none, bound to the loopback address |  | "/" |
|  | github.com/owncast/owncast | GET | /api/admin/plugins |  | pluginhost/pluginhost.go::AdminHandler | pluginhost/pluginhost.go:904 | admin |  |  |
|  | github.com/owncast/owncast | POST | /api/admin/plugins |  | pluginhost/pluginhost.go::handlePluginUpload | pluginhost/pluginhost.go:904 | admin |  |  |
|  | github.com/owncast/owncast | POST | /api/admin/plugins/{slug}/enable |  | pluginhost/pluginhost.go::dispatchPluginAction | pluginhost/pluginhost.go:923 | admin |  | /api/admin/plugins/ |
|  | github.com/owncast/owncast | POST | /api/admin/plugins/{slug}/disable |  | pluginhost/pluginhost.go::dispatchPluginAction | pluginhost/pluginhost.go:923 | admin |  | /api/admin/plugins/ |
|  | github.com/owncast/owncast | POST | /api/admin/plugins/{slug}/reload |  | pluginhost/pluginhost.go::dispatchPluginAction | pluginhost/pluginhost.go:923 | admin |  | /api/admin/plugins/ |
|  | github.com/owncast/owncast | POST | /api/admin/plugins/{slug}/uninstall |  | pluginhost/pluginhost.go::dispatchPluginAction | pluginhost/pluginhost.go:923 | admin |  | /api/admin/plugins/ |
|  | github.com/owncast/owncast | GET | /api/admin/plugins/{slug}/instructions |  | pluginhost/pluginhost.go::handlePluginAction | pluginhost/pluginhost.go:923 | admin |  | /api/admin/plugins/ |
|  | github.com/owncast/owncast | GET | /api/admin/plugins/{slug}/config |  | pluginhost/pluginhost.go::handlePluginConfig | pluginhost/pluginhost.go:923 | admin |  | /api/admin/plugins/ |
|  | github.com/owncast/owncast | POST | /api/admin/plugins/{slug}/config |  | pluginhost/pluginhost.go::handlePluginConfig | pluginhost/pluginhost.go:923 | admin |  | /api/admin/plugins/ |
|  | github.com/owncast/owncast | GET | /api/admin/plugins/{slug}/auth-settings |  | pluginhost/pluginhost.go::handleAuthGateSettings | pluginhost/pluginhost.go:923 | admin |  | /api/admin/plugins/ |
|  | github.com/owncast/owncast | POST | /api/admin/plugins/{slug}/auth-settings |  | pluginhost/pluginhost.go::handleAuthGateSettings | pluginhost/pluginhost.go:923 | admin |  | /api/admin/plugins/ |
|  | github.com/owncast/owncast | GET | /api/admin/plugin-registry/list |  | pluginhost/registry.go::handleRegistryList | pluginhost/pluginhost.go:921 | admin |  | /api/admin/plugin-registry/ |
|  | github.com/owncast/owncast | POST | /api/admin/plugin-registry/install |  | pluginhost/registry.go::handleRegistryInstall | pluginhost/pluginhost.go:921 | admin |  | /api/admin/plugin-registry/ |
|  | github.com/owncast/owncast | GET | /api/plugins/actions |  | pluginhost/pluginhost.go::AdminHandler | pluginhost/pluginhost.go:925 | none |  |  |
|  | github.com/owncast/owncast | GET | /api/plugins/{slug}/icon |  | pluginhost/pluginhost.go::AdminHandler | pluginhost/pluginhost.go:943 | none |  | /api/plugins/ |
|  | github.com/owncast/owncast | GET | /api/status |  | webserver/handlers/status.go::GetStatus | webserver/handlers/generated/generated.gen.go:5891 | none |  | /status |
|  | github.com/owncast/owncast | GET | /api/emoji |  | webserver/handlers/emoji.go::GetCustomEmojiList | webserver/handlers/generated/generated.gen.go:5894 | none |  | /emoji |
|  | github.com/owncast/owncast | GET | /api/chat |  | webserver/handlers/chat.go::GetChatMessages | webserver/handlers/generated/generated.gen.go:5897 | chat user |  | /chat |
|  | github.com/owncast/owncast | OPTIONS | /api/chat/register |  | webserver/handlers/chat.go::RegisterAnonymousChatUser | webserver/handlers/generated/generated.gen.go:5900 | none |  | /chat/register |
|  | github.com/owncast/owncast | POST | /api/chat/register |  | webserver/handlers/chat.go::RegisterAnonymousChatUser | webserver/handlers/generated/generated.gen.go:5903 | none |  | /chat/register |
|  | github.com/owncast/owncast | POST | /api/chat/messagevisibility |  | webserver/handlers/admin/chat.go::UpdateMessageVisibility | webserver/handlers/generated/generated.gen.go:5906 | chat moderator |  | /chat/messagevisibility |
|  | github.com/owncast/owncast | POST | /api/chat/users/setenabled |  | webserver/handlers/admin/chat.go::UpdateUserEnabled | webserver/handlers/generated/generated.gen.go:5909 | chat moderator |  | /chat/users/setenabled |
|  | github.com/owncast/owncast | GET | /api/config |  | webserver/handlers/config.go::GetWebConfig | webserver/handlers/generated/generated.gen.go:5912 | none |  | /config |
|  | github.com/owncast/owncast | GET | /api/yp |  | yp/api.go::GetYPResponse | webserver/handlers/generated/generated.gen.go:5915 | none |  | /yp |
|  | github.com/owncast/owncast | GET | /api/socialplatforms |  | webserver/handlers/config.go::GetAllSocialPlatforms | webserver/handlers/generated/generated.gen.go:5918 | none |  | /socialplatforms |
|  | github.com/owncast/owncast | GET | /api/video/variants |  | webserver/handlers/video.go::GetVideoStreamOutputVariants | webserver/handlers/generated/generated.gen.go:5921 | none |  | /video/variants |
|  | github.com/owncast/owncast | GET | /api/ping |  | webserver/handlers/ping.go::Ping | webserver/handlers/generated/generated.gen.go:5924 | none |  | /ping |
|  | github.com/owncast/owncast | POST | /api/remotefollow |  | webserver/handlers/remoteFollow.go::RemoteFollow | webserver/handlers/generated/generated.gen.go:5927 | none |  | /remotefollow |
|  | github.com/owncast/owncast | GET | /api/followers |  | webserver/handlers/followers.go::GetFollowers | webserver/handlers/generated/generated.gen.go:5930 | none |  | /followers |
|  | github.com/owncast/owncast | GET | /api/metrics/cmcd |  | webserver/handlers/cmcdCollector.go::ReportCmcd | webserver/handlers/generated/generated.gen.go:5933 | none |  | /metrics/cmcd |
|  | github.com/owncast/owncast | OPTIONS | /api/metrics/cmcd |  | webserver/handlers/cmcdCollector.go::ReportCmcd | webserver/handlers/generated/generated.gen.go:5936 | none |  | /metrics/cmcd |
|  | github.com/owncast/owncast | POST | /api/metrics/cmcd |  | webserver/handlers/cmcdCollector.go::ReportCmcd | webserver/handlers/generated/generated.gen.go:5939 | none |  | /metrics/cmcd |
|  | github.com/owncast/owncast | POST | /api/metrics/playback |  | webserver/handlers/playbackMetrics.go::ReportPlaybackMetrics | webserver/handlers/generated/generated.gen.go:5942 | none |  | /metrics/playback |
|  | github.com/owncast/owncast | POST | /api/notifications/register |  | webserver/handlers/notifications.go::RegisterForLiveNotifications | webserver/handlers/generated/generated.gen.go:5945 | chat user |  | /notifications/register |
|  | github.com/owncast/owncast | GET | /api/admin/status |  | webserver/handlers/admin/status.go::Status | webserver/handlers/generated/generated.gen.go:5948 | admin |  | /admin/status |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/status |  | webserver/handlers/admin/status.go::Status | webserver/handlers/generated/generated.gen.go:5951 | admin |  | /admin/status |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/disconnect |  | webserver/handlers/admin/disconnect.go::DisconnectInboundConnection | webserver/handlers/generated/generated.gen.go:5954 | admin |  | /admin/disconnect |
|  | github.com/owncast/owncast | POST | /api/admin/disconnect |  | webserver/handlers/admin/disconnect.go::DisconnectInboundConnection | webserver/handlers/generated/generated.gen.go:5957 | admin |  | /admin/disconnect |
|  | github.com/owncast/owncast | GET | /api/admin/serverconfig |  | webserver/handlers/admin/serverConfig.go::GetServerConfig | webserver/handlers/generated/generated.gen.go:5960 | admin |  | /admin/serverconfig |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/serverconfig |  | webserver/handlers/admin/serverConfig.go::GetServerConfig | webserver/handlers/generated/generated.gen.go:5963 | admin |  | /admin/serverconfig |
|  | github.com/owncast/owncast | GET | /api/admin/viewersOverTime |  | webserver/handlers/admin/viewers.go::GetViewersOverTime | webserver/handlers/generated/generated.gen.go:5966 | admin |  | /admin/viewersOverTime |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/viewersOverTime |  | webserver/handlers/admin/viewers.go::GetViewersOverTime | webserver/handlers/generated/generated.gen.go:5969 | admin |  | /admin/viewersOverTime |
|  | github.com/owncast/owncast | GET | /api/admin/viewers |  | webserver/handlers/admin/viewers.go::GetActiveViewers | webserver/handlers/generated/generated.gen.go:5972 | admin |  | /admin/viewers |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/viewers |  | webserver/handlers/admin/viewers.go::GetActiveViewers | webserver/handlers/generated/generated.gen.go:5975 | admin |  | /admin/viewers |
|  | github.com/owncast/owncast | GET | /api/admin/viewers/playback |  | webserver/handlers/admin/viewers.go::GetPlaybackClients | webserver/handlers/generated/generated.gen.go:5978 | admin |  | /admin/viewers/playback |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/viewers/playback |  | webserver/handlers/admin/viewers.go::GetPlaybackClients | webserver/handlers/generated/generated.gen.go:5981 | admin |  | /admin/viewers/playback |
|  | github.com/owncast/owncast | GET | /api/admin/hardwarestats |  | webserver/handlers/admin/hardware.go::GetHardwareStats | webserver/handlers/generated/generated.gen.go:5984 | admin |  | /admin/hardwarestats |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/hardwarestats |  | webserver/handlers/admin/hardware.go::GetHardwareStats | webserver/handlers/generated/generated.gen.go:5987 | admin |  | /admin/hardwarestats |
|  | github.com/owncast/owncast | GET | /api/admin/chat/clients |  | webserver/handlers/admin/connectedClients.go::GetConnectedChatClients | webserver/handlers/generated/generated.gen.go:5990 | admin |  | /admin/chat/clients |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/chat/clients |  | webserver/handlers/admin/connectedClients.go::GetConnectedChatClients | webserver/handlers/generated/generated.gen.go:5993 | admin |  | /admin/chat/clients |
|  | github.com/owncast/owncast | GET | /api/admin/chat/messages |  | webserver/handlers/admin/chat.go::GetChatMessages | webserver/handlers/generated/generated.gen.go:5996 | admin |  | /admin/chat/messages |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/chat/messages |  | webserver/handlers/admin/chat.go::GetChatMessages | webserver/handlers/generated/generated.gen.go:5999 | admin |  | /admin/chat/messages |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/chat/messagevisibility |  | webserver/handlers/admin/chat.go::UpdateMessageVisibility | webserver/handlers/generated/generated.gen.go:6002 | admin |  | /admin/chat/messagevisibility |
|  | github.com/owncast/owncast | POST | /api/admin/chat/messagevisibility |  | webserver/handlers/admin/chat.go::UpdateMessageVisibility | webserver/handlers/generated/generated.gen.go:6005 | admin |  | /admin/chat/messagevisibility |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/chat/users/setenabled |  | webserver/handlers/admin/chat.go::UpdateUserEnabled | webserver/handlers/generated/generated.gen.go:6008 | admin |  | /admin/chat/users/setenabled |
|  | github.com/owncast/owncast | POST | /api/admin/chat/users/setenabled |  | webserver/handlers/admin/chat.go::UpdateUserEnabled | webserver/handlers/generated/generated.gen.go:6011 | admin |  | /admin/chat/users/setenabled |
|  | github.com/owncast/owncast | GET | /api/admin/chat/users/disabled |  | webserver/handlers/admin/chat.go::GetDisabledUsers | webserver/handlers/generated/generated.gen.go:6014 | admin |  | /admin/chat/users/disabled |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/chat/users/disabled |  | webserver/handlers/admin/chat.go::GetDisabledUsers | webserver/handlers/generated/generated.gen.go:6017 | admin |  | /admin/chat/users/disabled |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/chat/users/ipbans/create |  | webserver/handlers/admin/chat.go::BanIPAddress | webserver/handlers/generated/generated.gen.go:6020 | admin |  | /admin/chat/users/ipbans/create |
|  | github.com/owncast/owncast | POST | /api/admin/chat/users/ipbans/create |  | webserver/handlers/admin/chat.go::BanIPAddress | webserver/handlers/generated/generated.gen.go:6023 | admin |  | /admin/chat/users/ipbans/create |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/chat/users/ipbans/remove |  | webserver/handlers/admin/chat.go::UnBanIPAddress | webserver/handlers/generated/generated.gen.go:6026 | admin |  | /admin/chat/users/ipbans/remove |
|  | github.com/owncast/owncast | POST | /api/admin/chat/users/ipbans/remove |  | webserver/handlers/admin/chat.go::UnBanIPAddress | webserver/handlers/generated/generated.gen.go:6029 | admin |  | /admin/chat/users/ipbans/remove |
|  | github.com/owncast/owncast | GET | /api/admin/chat/users/ipbans |  | webserver/handlers/admin/chat.go::GetIPAddressBans | webserver/handlers/generated/generated.gen.go:6032 | admin |  | /admin/chat/users/ipbans |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/chat/users/ipbans |  | webserver/handlers/admin/chat.go::GetIPAddressBans | webserver/handlers/generated/generated.gen.go:6035 | admin |  | /admin/chat/users/ipbans |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/chat/users/setmoderator |  | webserver/handlers/admin/chat.go::UpdateUserModerator | webserver/handlers/generated/generated.gen.go:6038 | admin |  | /admin/chat/users/setmoderator |
|  | github.com/owncast/owncast | POST | /api/admin/chat/users/setmoderator |  | webserver/handlers/admin/chat.go::UpdateUserModerator | webserver/handlers/generated/generated.gen.go:6041 | admin |  | /admin/chat/users/setmoderator |
|  | github.com/owncast/owncast | GET | /api/admin/chat/users/moderators |  | webserver/handlers/admin/chat.go::GetModerators | webserver/handlers/generated/generated.gen.go:6044 | admin |  | /admin/chat/users/moderators |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/chat/users/moderators |  | webserver/handlers/admin/chat.go::GetModerators | webserver/handlers/generated/generated.gen.go:6047 | admin |  | /admin/chat/users/moderators |
|  | github.com/owncast/owncast | GET | /api/admin/users |  | webserver/handlers/admin/users.go::GetUsers | webserver/handlers/generated/generated.gen.go:6050 | admin |  | /admin/users |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/users |  | webserver/handlers/admin/users.go::GetUsers | webserver/handlers/generated/generated.gen.go:6053 | admin |  | /admin/users |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/users/delete |  | webserver/handlers/admin/users.go::DeleteUser | webserver/handlers/generated/generated.gen.go:6056 | admin |  | /admin/users/delete |
|  | github.com/owncast/owncast | POST | /api/admin/users/delete |  | webserver/handlers/admin/users.go::DeleteUser | webserver/handlers/generated/generated.gen.go:6059 | admin |  | /admin/users/delete |
|  | github.com/owncast/owncast | GET | /api/admin/logs |  | webserver/handlers/admin/logs.go::GetLogs | webserver/handlers/generated/generated.gen.go:6062 | admin |  | /admin/logs |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/logs |  | webserver/handlers/admin/logs.go::GetLogs | webserver/handlers/generated/generated.gen.go:6065 | admin |  | /admin/logs |
|  | github.com/owncast/owncast | GET | /api/admin/logs/warnings |  | webserver/handlers/admin/logs.go::GetWarnings | webserver/handlers/generated/generated.gen.go:6068 | admin |  | /admin/logs/warnings |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/logs/warnings |  | webserver/handlers/admin/logs.go::GetWarnings | webserver/handlers/generated/generated.gen.go:6071 | admin |  | /admin/logs/warnings |
|  | github.com/owncast/owncast | GET | /api/admin/followers |  | webserver/handlers/followers.go::GetFollowers | webserver/handlers/generated/generated.gen.go:6074 | admin |  | /admin/followers |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/followers |  | webserver/handlers/followers.go::GetFollowers | webserver/handlers/generated/generated.gen.go:6077 | admin |  | /admin/followers |
|  | github.com/owncast/owncast | GET | /api/admin/followers/pending |  | webserver/handlers/admin/followers.go::GetPendingFollowRequests | webserver/handlers/generated/generated.gen.go:6080 | admin |  | /admin/followers/pending |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/followers/pending |  | webserver/handlers/admin/followers.go::GetPendingFollowRequests | webserver/handlers/generated/generated.gen.go:6083 | admin |  | /admin/followers/pending |
|  | github.com/owncast/owncast | GET | /api/admin/followers/blocked |  | webserver/handlers/admin/followers.go::GetBlockedAndRejectedFollowers | webserver/handlers/generated/generated.gen.go:6086 | admin |  | /admin/followers/blocked |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/followers/blocked |  | webserver/handlers/admin/followers.go::GetBlockedAndRejectedFollowers | webserver/handlers/generated/generated.gen.go:6089 | admin |  | /admin/followers/blocked |
|  | github.com/owncast/owncast | GET | /api/admin/followers/directory |  | webserver/handlers/admin/followers.go::GetDirectoryFollowers | webserver/handlers/generated/generated.gen.go:6092 | admin |  | /admin/followers/directory |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/followers/directory |  | webserver/handlers/admin/followers.go::GetDirectoryFollowers | webserver/handlers/generated/generated.gen.go:6095 | admin |  | /admin/followers/directory |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/followers/approve |  | webserver/handlers/admin/followers.go::ApproveFollower | webserver/handlers/generated/generated.gen.go:6098 | admin |  | /admin/followers/approve |
|  | github.com/owncast/owncast | POST | /api/admin/followers/approve |  | webserver/handlers/admin/followers.go::ApproveFollower | webserver/handlers/generated/generated.gen.go:6101 | admin |  | /admin/followers/approve |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/followers/remove |  | webserver/handlers/admin/followers.go::RemoveFollower | webserver/handlers/generated/generated.gen.go:6104 | admin |  | /admin/followers/remove |
|  | github.com/owncast/owncast | POST | /api/admin/followers/remove |  | webserver/handlers/admin/followers.go::RemoveFollower | webserver/handlers/generated/generated.gen.go:6107 | admin |  | /admin/followers/remove |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/emoji/upload |  | webserver/handlers/admin/emoji.go::UploadCustomEmoji | webserver/handlers/generated/generated.gen.go:6110 | admin |  | /admin/emoji/upload |
|  | github.com/owncast/owncast | POST | /api/admin/emoji/upload |  | webserver/handlers/admin/emoji.go::UploadCustomEmoji | webserver/handlers/generated/generated.gen.go:6113 | admin |  | /admin/emoji/upload |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/emoji/delete |  | webserver/handlers/admin/emoji.go::DeleteCustomEmoji | webserver/handlers/generated/generated.gen.go:6116 | admin |  | /admin/emoji/delete |
|  | github.com/owncast/owncast | POST | /api/admin/emoji/delete |  | webserver/handlers/admin/emoji.go::DeleteCustomEmoji | webserver/handlers/generated/generated.gen.go:6119 | admin |  | /admin/emoji/delete |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/adminpass |  | webserver/handlers/admin/config.go::SetAdminPassword | webserver/handlers/generated/generated.gen.go:6122 | admin |  | /admin/config/adminpass |
|  | github.com/owncast/owncast | POST | /api/admin/config/adminpass |  | webserver/handlers/admin/config.go::SetAdminPassword | webserver/handlers/generated/generated.gen.go:6125 | admin |  | /admin/config/adminpass |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/streamkeys |  | webserver/handlers/admin/config.go::SetStreamKeys | webserver/handlers/generated/generated.gen.go:6128 | admin |  | /admin/config/streamkeys |
|  | github.com/owncast/owncast | POST | /api/admin/config/streamkeys |  | webserver/handlers/admin/config.go::SetStreamKeys | webserver/handlers/generated/generated.gen.go:6131 | admin |  | /admin/config/streamkeys |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/pagecontent |  | webserver/handlers/admin/config.go::SetExtraPageContent | webserver/handlers/generated/generated.gen.go:6134 | admin |  | /admin/config/pagecontent |
|  | github.com/owncast/owncast | POST | /api/admin/config/pagecontent |  | webserver/handlers/admin/config.go::SetExtraPageContent | webserver/handlers/generated/generated.gen.go:6137 | admin |  | /admin/config/pagecontent |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/streamtitle |  | webserver/handlers/admin/config.go::SetStreamTitle | webserver/handlers/generated/generated.gen.go:6140 | admin |  | /admin/config/streamtitle |
|  | github.com/owncast/owncast | POST | /api/admin/config/streamtitle |  | webserver/handlers/admin/config.go::SetStreamTitle | webserver/handlers/generated/generated.gen.go:6143 | admin |  | /admin/config/streamtitle |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/name |  | webserver/handlers/admin/config.go::SetServerName | webserver/handlers/generated/generated.gen.go:6146 | admin |  | /admin/config/name |
|  | github.com/owncast/owncast | POST | /api/admin/config/name |  | webserver/handlers/admin/config.go::SetServerName | webserver/handlers/generated/generated.gen.go:6149 | admin |  | /admin/config/name |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/serversummary |  | webserver/handlers/admin/config.go::SetServerSummary | webserver/handlers/generated/generated.gen.go:6152 | admin |  | /admin/config/serversummary |
|  | github.com/owncast/owncast | POST | /api/admin/config/serversummary |  | webserver/handlers/admin/config.go::SetServerSummary | webserver/handlers/generated/generated.gen.go:6155 | admin |  | /admin/config/serversummary |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/offlinemessage |  | webserver/handlers/admin/config.go::SetCustomOfflineMessage | webserver/handlers/generated/generated.gen.go:6158 | admin |  | /admin/config/offlinemessage |
|  | github.com/owncast/owncast | POST | /api/admin/config/offlinemessage |  | webserver/handlers/admin/config.go::SetCustomOfflineMessage | webserver/handlers/generated/generated.gen.go:6161 | admin |  | /admin/config/offlinemessage |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/welcomemessage |  | webserver/handlers/admin/config.go::SetServerWelcomeMessage | webserver/handlers/generated/generated.gen.go:6164 | admin |  | /admin/config/welcomemessage |
|  | github.com/owncast/owncast | POST | /api/admin/config/welcomemessage |  | webserver/handlers/admin/config.go::SetServerWelcomeMessage | webserver/handlers/generated/generated.gen.go:6167 | admin |  | /admin/config/welcomemessage |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/chat/disable |  | webserver/handlers/admin/config.go::SetChatDisabled | webserver/handlers/generated/generated.gen.go:6170 | admin |  | /admin/config/chat/disable |
|  | github.com/owncast/owncast | POST | /api/admin/config/chat/disable |  | webserver/handlers/admin/config.go::SetChatDisabled | webserver/handlers/generated/generated.gen.go:6173 | admin |  | /admin/config/chat/disable |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/chat/joinmessagesenabled |  | webserver/handlers/admin/config.go::SetChatJoinMessagesEnabled | webserver/handlers/generated/generated.gen.go:6176 | admin |  | /admin/config/chat/joinmessagesenabled |
|  | github.com/owncast/owncast | POST | /api/admin/config/chat/joinmessagesenabled |  | webserver/handlers/admin/config.go::SetChatJoinMessagesEnabled | webserver/handlers/generated/generated.gen.go:6179 | admin |  | /admin/config/chat/joinmessagesenabled |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/chat/establishedusermode |  | webserver/handlers/admin/chat.go::SetEnableEstablishedChatUserMode | webserver/handlers/generated/generated.gen.go:6182 | admin |  | /admin/config/chat/establishedusermode |
|  | github.com/owncast/owncast | POST | /api/admin/config/chat/establishedusermode |  | webserver/handlers/admin/chat.go::SetEnableEstablishedChatUserMode | webserver/handlers/generated/generated.gen.go:6185 | admin |  | /admin/config/chat/establishedusermode |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/chat/forbiddenusernames |  | webserver/handlers/admin/config.go::SetForbiddenUsernameList | webserver/handlers/generated/generated.gen.go:6188 | admin |  | /admin/config/chat/forbiddenusernames |
|  | github.com/owncast/owncast | POST | /api/admin/config/chat/forbiddenusernames |  | webserver/handlers/admin/config.go::SetForbiddenUsernameList | webserver/handlers/generated/generated.gen.go:6191 | admin |  | /admin/config/chat/forbiddenusernames |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/chat/suggestedusernames |  | webserver/handlers/admin/config.go::SetSuggestedUsernameList | webserver/handlers/generated/generated.gen.go:6194 | admin |  | /admin/config/chat/suggestedusernames |
|  | github.com/owncast/owncast | POST | /api/admin/config/chat/suggestedusernames |  | webserver/handlers/admin/config.go::SetSuggestedUsernameList | webserver/handlers/generated/generated.gen.go:6197 | admin |  | /admin/config/chat/suggestedusernames |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/chat/spamprotectionenabled |  | webserver/handlers/admin/config.go::SetChatSpamProtectionEnabled | webserver/handlers/generated/generated.gen.go:6200 | admin |  | /admin/config/chat/spamprotectionenabled |
|  | github.com/owncast/owncast | POST | /api/admin/config/chat/spamprotectionenabled |  | webserver/handlers/admin/config.go::SetChatSpamProtectionEnabled | webserver/handlers/generated/generated.gen.go:6203 | admin |  | /admin/config/chat/spamprotectionenabled |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/chat/slurfilterenabled |  | webserver/handlers/admin/config.go::SetChatSlurFilterEnabled | webserver/handlers/generated/generated.gen.go:6206 | admin |  | /admin/config/chat/slurfilterenabled |
|  | github.com/owncast/owncast | POST | /api/admin/config/chat/slurfilterenabled |  | webserver/handlers/admin/config.go::SetChatSlurFilterEnabled | webserver/handlers/generated/generated.gen.go:6209 | admin |  | /admin/config/chat/slurfilterenabled |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/chat/requireauthentication |  | webserver/handlers/admin/config.go::SetChatRequireAuthentication | webserver/handlers/generated/generated.gen.go:6212 | admin |  | /admin/config/chat/requireauthentication |
|  | github.com/owncast/owncast | POST | /api/admin/config/chat/requireauthentication |  | webserver/handlers/admin/config.go::SetChatRequireAuthentication | webserver/handlers/generated/generated.gen.go:6215 | admin |  | /admin/config/chat/requireauthentication |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/video/codec |  | webserver/handlers/admin/config.go::SetVideoCodec | webserver/handlers/generated/generated.gen.go:6218 | admin |  | /admin/config/video/codec |
|  | github.com/owncast/owncast | POST | /api/admin/config/video/codec |  | webserver/handlers/admin/config.go::SetVideoCodec | webserver/handlers/generated/generated.gen.go:6221 | admin |  | /admin/config/video/codec |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/video/streamlatencylevel |  | webserver/handlers/admin/config.go::SetStreamLatencyLevel | webserver/handlers/generated/generated.gen.go:6224 | admin |  | /admin/config/video/streamlatencylevel |
|  | github.com/owncast/owncast | POST | /api/admin/config/video/streamlatencylevel |  | webserver/handlers/admin/config.go::SetStreamLatencyLevel | webserver/handlers/generated/generated.gen.go:6227 | admin |  | /admin/config/video/streamlatencylevel |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/video/streamoutputvariants |  | webserver/handlers/admin/config.go::SetStreamOutputVariants | webserver/handlers/generated/generated.gen.go:6230 | admin |  | /admin/config/video/streamoutputvariants |
|  | github.com/owncast/owncast | POST | /api/admin/config/video/streamoutputvariants |  | webserver/handlers/admin/config.go::SetStreamOutputVariants | webserver/handlers/generated/generated.gen.go:6233 | admin |  | /admin/config/video/streamoutputvariants |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/appearance |  | webserver/handlers/admin/appearance.go::SetCustomColorVariableValues | webserver/handlers/generated/generated.gen.go:6236 | admin |  | /admin/config/appearance |
|  | github.com/owncast/owncast | POST | /api/admin/config/appearance |  | webserver/handlers/admin/appearance.go::SetCustomColorVariableValues | webserver/handlers/generated/generated.gen.go:6239 | admin |  | /admin/config/appearance |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/logo |  | webserver/handlers/admin/config.go::SetLogo | webserver/handlers/generated/generated.gen.go:6242 | admin |  | /admin/config/logo |
|  | github.com/owncast/owncast | POST | /api/admin/config/logo |  | webserver/handlers/admin/config.go::SetLogo | webserver/handlers/generated/generated.gen.go:6245 | admin |  | /admin/config/logo |
|  | github.com/owncast/owncast | DELETE | /api/admin/config/favicon |  | webserver/handlers/admin/config.go::ResetFavicon | webserver/handlers/generated/generated.gen.go:6248 | admin |  | /admin/config/favicon |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/favicon |  | webserver/handlers/admin/config.go::SetFavicon | webserver/handlers/generated/generated.gen.go:6251 | admin |  | /admin/config/favicon |
|  | github.com/owncast/owncast | POST | /api/admin/config/favicon |  | webserver/handlers/admin/config.go::SetFavicon | webserver/handlers/generated/generated.gen.go:6254 | admin |  | /admin/config/favicon |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/tags |  | webserver/handlers/admin/config.go::SetTags | webserver/handlers/generated/generated.gen.go:6257 | admin |  | /admin/config/tags |
|  | github.com/owncast/owncast | POST | /api/admin/config/tags |  | webserver/handlers/admin/config.go::SetTags | webserver/handlers/generated/generated.gen.go:6260 | admin |  | /admin/config/tags |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/ffmpegpath |  | webserver/handlers/admin/config.go::SetFfmpegPath | webserver/handlers/generated/generated.gen.go:6263 | admin |  | /admin/config/ffmpegpath |
|  | github.com/owncast/owncast | POST | /api/admin/config/ffmpegpath |  | webserver/handlers/admin/config.go::SetFfmpegPath | webserver/handlers/generated/generated.gen.go:6266 | admin |  | /admin/config/ffmpegpath |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/webserverport |  | webserver/handlers/admin/config.go::SetWebServerPort | webserver/handlers/generated/generated.gen.go:6269 | admin |  | /admin/config/webserverport |
|  | github.com/owncast/owncast | POST | /api/admin/config/webserverport |  | webserver/handlers/admin/config.go::SetWebServerPort | webserver/handlers/generated/generated.gen.go:6272 | admin |  | /admin/config/webserverport |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/webserverip |  | webserver/handlers/admin/config.go::SetWebServerIP | webserver/handlers/generated/generated.gen.go:6275 | admin |  | /admin/config/webserverip |
|  | github.com/owncast/owncast | POST | /api/admin/config/webserverip |  | webserver/handlers/admin/config.go::SetWebServerIP | webserver/handlers/generated/generated.gen.go:6278 | admin |  | /admin/config/webserverip |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/rtmpserverport |  | webserver/handlers/admin/config.go::SetRTMPServerPort | webserver/handlers/generated/generated.gen.go:6281 | admin |  | /admin/config/rtmpserverport |
|  | github.com/owncast/owncast | POST | /api/admin/config/rtmpserverport |  | webserver/handlers/admin/config.go::SetRTMPServerPort | webserver/handlers/generated/generated.gen.go:6284 | admin |  | /admin/config/rtmpserverport |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/rtmpserverbindaddress |  | webserver/handlers/admin/config.go::SetRTMPServerBindAddress | webserver/handlers/generated/generated.gen.go:6287 | admin |  | /admin/config/rtmpserverbindaddress |
|  | github.com/owncast/owncast | POST | /api/admin/config/rtmpserverbindaddress |  | webserver/handlers/admin/config.go::SetRTMPServerBindAddress | webserver/handlers/generated/generated.gen.go:6290 | admin |  | /admin/config/rtmpserverbindaddress |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/sockethostoverride |  | webserver/handlers/admin/config.go::SetSocketHostOverride | webserver/handlers/generated/generated.gen.go:6293 | admin |  | /admin/config/sockethostoverride |
|  | github.com/owncast/owncast | POST | /api/admin/config/sockethostoverride |  | webserver/handlers/admin/config.go::SetSocketHostOverride | webserver/handlers/generated/generated.gen.go:6296 | admin |  | /admin/config/sockethostoverride |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/videoservingendpoint |  | webserver/handlers/admin/config.go::SetVideoServingEndpoint | webserver/handlers/generated/generated.gen.go:6299 | admin |  | /admin/config/videoservingendpoint |
|  | github.com/owncast/owncast | POST | /api/admin/config/videoservingendpoint |  | webserver/handlers/admin/config.go::SetVideoServingEndpoint | webserver/handlers/generated/generated.gen.go:6302 | admin |  | /admin/config/videoservingendpoint |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/nsfw |  | webserver/handlers/admin/config.go::SetNSFW | webserver/handlers/generated/generated.gen.go:6305 | admin |  | /admin/config/nsfw |
|  | github.com/owncast/owncast | POST | /api/admin/config/nsfw |  | webserver/handlers/admin/config.go::SetNSFW | webserver/handlers/generated/generated.gen.go:6308 | admin |  | /admin/config/nsfw |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/autoplay |  | webserver/handlers/admin/config.go::SetAutoplay | webserver/handlers/generated/generated.gen.go:6311 | admin |  | /admin/config/autoplay |
|  | github.com/owncast/owncast | POST | /api/admin/config/autoplay |  | webserver/handlers/admin/config.go::SetAutoplay | webserver/handlers/generated/generated.gen.go:6314 | admin |  | /admin/config/autoplay |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/directoryenabled |  | webserver/handlers/admin/config.go::SetDirectoryEnabled | webserver/handlers/generated/generated.gen.go:6317 | admin |  | /admin/config/directoryenabled |
|  | github.com/owncast/owncast | POST | /api/admin/config/directoryenabled |  | webserver/handlers/admin/config.go::SetDirectoryEnabled | webserver/handlers/generated/generated.gen.go:6320 | admin |  | /admin/config/directoryenabled |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/socialhandles |  | webserver/handlers/admin/config.go::SetSocialHandles | webserver/handlers/generated/generated.gen.go:6323 | admin |  | /admin/config/socialhandles |
|  | github.com/owncast/owncast | POST | /api/admin/config/socialhandles |  | webserver/handlers/admin/config.go::SetSocialHandles | webserver/handlers/generated/generated.gen.go:6326 | admin |  | /admin/config/socialhandles |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/s3 |  | webserver/handlers/admin/config.go::SetS3Configuration | webserver/handlers/generated/generated.gen.go:6329 | admin |  | /admin/config/s3 |
|  | github.com/owncast/owncast | POST | /api/admin/config/s3 |  | webserver/handlers/admin/config.go::SetS3Configuration | webserver/handlers/generated/generated.gen.go:6332 | admin |  | /admin/config/s3 |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/serverurl |  | webserver/handlers/admin/config.go::SetServerURL | webserver/handlers/generated/generated.gen.go:6335 | admin |  | /admin/config/serverurl |
|  | github.com/owncast/owncast | POST | /api/admin/config/serverurl |  | webserver/handlers/admin/config.go::SetServerURL | webserver/handlers/generated/generated.gen.go:6338 | admin |  | /admin/config/serverurl |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/externalactions |  | webserver/handlers/admin/config.go::SetExternalActions | webserver/handlers/generated/generated.gen.go:6341 | admin |  | /admin/config/externalactions |
|  | github.com/owncast/owncast | POST | /api/admin/config/externalactions |  | webserver/handlers/admin/config.go::SetExternalActions | webserver/handlers/generated/generated.gen.go:6344 | admin |  | /admin/config/externalactions |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/customstyles |  | webserver/handlers/admin/config.go::SetCustomStyles | webserver/handlers/generated/generated.gen.go:6347 | admin |  | /admin/config/customstyles |
|  | github.com/owncast/owncast | POST | /api/admin/config/customstyles |  | webserver/handlers/admin/config.go::SetCustomStyles | webserver/handlers/generated/generated.gen.go:6350 | admin |  | /admin/config/customstyles |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/customjavascript |  | webserver/handlers/admin/config.go::SetCustomJavascript | webserver/handlers/generated/generated.gen.go:6353 | admin |  | /admin/config/customjavascript |
|  | github.com/owncast/owncast | POST | /api/admin/config/customjavascript |  | webserver/handlers/admin/config.go::SetCustomJavascript | webserver/handlers/generated/generated.gen.go:6356 | admin |  | /admin/config/customjavascript |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/hideviewercount |  | webserver/handlers/admin/config.go::SetHideViewerCount | webserver/handlers/generated/generated.gen.go:6359 | admin |  | /admin/config/hideviewercount |
|  | github.com/owncast/owncast | POST | /api/admin/config/hideviewercount |  | webserver/handlers/admin/config.go::SetHideViewerCount | webserver/handlers/generated/generated.gen.go:6362 | admin |  | /admin/config/hideviewercount |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/disablesearchindexing |  | webserver/handlers/admin/config.go::SetDisableSearchIndexing | webserver/handlers/generated/generated.gen.go:6365 | admin |  | /admin/config/disablesearchindexing |
|  | github.com/owncast/owncast | POST | /api/admin/config/disablesearchindexing |  | webserver/handlers/admin/config.go::SetDisableSearchIndexing | webserver/handlers/generated/generated.gen.go:6368 | admin |  | /admin/config/disablesearchindexing |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/federation/enable |  | webserver/handlers/admin/federation.go::SetFederationEnabled | webserver/handlers/generated/generated.gen.go:6371 | admin |  | /admin/config/federation/enable |
|  | github.com/owncast/owncast | POST | /api/admin/config/federation/enable |  | webserver/handlers/admin/federation.go::SetFederationEnabled | webserver/handlers/generated/generated.gen.go:6374 | admin |  | /admin/config/federation/enable |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/federation/private |  | webserver/handlers/admin/federation.go::SetFederationActivityPrivate | webserver/handlers/generated/generated.gen.go:6377 | admin |  | /admin/config/federation/private |
|  | github.com/owncast/owncast | POST | /api/admin/config/federation/private |  | webserver/handlers/admin/federation.go::SetFederationActivityPrivate | webserver/handlers/generated/generated.gen.go:6380 | admin |  | /admin/config/federation/private |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/federation/showengagement |  | webserver/handlers/admin/federation.go::SetFederationShowEngagement | webserver/handlers/generated/generated.gen.go:6383 | admin |  | /admin/config/federation/showengagement |
|  | github.com/owncast/owncast | POST | /api/admin/config/federation/showengagement |  | webserver/handlers/admin/federation.go::SetFederationShowEngagement | webserver/handlers/generated/generated.gen.go:6386 | admin |  | /admin/config/federation/showengagement |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/federation/enablequotes |  | webserver/handlers/admin/federation.go::SetFederationEnableQuotes | webserver/handlers/generated/generated.gen.go:6389 | admin |  | /admin/config/federation/enablequotes |
|  | github.com/owncast/owncast | POST | /api/admin/config/federation/enablequotes |  | webserver/handlers/admin/federation.go::SetFederationEnableQuotes | webserver/handlers/generated/generated.gen.go:6392 | admin |  | /admin/config/federation/enablequotes |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/federation/hidefollowers |  | webserver/handlers/admin/federation.go::SetFederationHideFollowersTab | webserver/handlers/generated/generated.gen.go:6395 | admin |  | /admin/config/federation/hidefollowers |
|  | github.com/owncast/owncast | POST | /api/admin/config/federation/hidefollowers |  | webserver/handlers/admin/federation.go::SetFederationHideFollowersTab | webserver/handlers/generated/generated.gen.go:6398 | admin |  | /admin/config/federation/hidefollowers |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/federation/username |  | webserver/handlers/admin/federation.go::SetFederationUsername | webserver/handlers/generated/generated.gen.go:6401 | admin |  | /admin/config/federation/username |
|  | github.com/owncast/owncast | POST | /api/admin/config/federation/username |  | webserver/handlers/admin/federation.go::SetFederationUsername | webserver/handlers/generated/generated.gen.go:6404 | admin |  | /admin/config/federation/username |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/federation/livemessage |  | webserver/handlers/admin/federation.go::SetFederationGoLiveMessage | webserver/handlers/generated/generated.gen.go:6407 | admin |  | /admin/config/federation/livemessage |
|  | github.com/owncast/owncast | POST | /api/admin/config/federation/livemessage |  | webserver/handlers/admin/federation.go::SetFederationGoLiveMessage | webserver/handlers/generated/generated.gen.go:6410 | admin |  | /admin/config/federation/livemessage |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/federation/blockdomains |  | webserver/handlers/admin/federation.go::SetFederationBlockDomains | webserver/handlers/generated/generated.gen.go:6413 | admin |  | /admin/config/federation/blockdomains |
|  | github.com/owncast/owncast | POST | /api/admin/config/federation/blockdomains |  | webserver/handlers/admin/federation.go::SetFederationBlockDomains | webserver/handlers/generated/generated.gen.go:6416 | admin |  | /admin/config/federation/blockdomains |
|  | github.com/owncast/owncast | GET | /api/federation/servers |  | webserver/handlers/admin/federatedservers.go::GetFederatedServers | webserver/handlers/generated/generated.gen.go:6419 | none |  | /federation/servers |
|  | github.com/owncast/owncast | GET | /api/admin/federation/servers |  | webserver/handlers/admin/federatedservers.go::GetAdminFederatedServers | webserver/handlers/generated/generated.gen.go:6422 | admin |  | /admin/federation/servers |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/federation/servers |  | webserver/handlers/admin/federatedservers.go::AddFederatedServerOptions | webserver/handlers/generated/generated.gen.go:6425 | none |  | /admin/federation/servers |
|  | github.com/owncast/owncast | POST | /api/admin/federation/servers |  | webserver/handlers/admin/federatedservers.go::AddFederatedServer | webserver/handlers/generated/generated.gen.go:6428 | admin |  | /admin/federation/servers |
|  | github.com/owncast/owncast | DELETE | /api/admin/federation/servers/{id} |  | webserver/handlers/admin/federatedservers.go::RemoveFederatedServer | webserver/handlers/generated/generated.gen.go:6431 | admin |  | /admin/federation/servers/{id} |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/federation/servers/{id} |  | webserver/handlers/admin/federatedservers.go::RemoveFederatedServerOptions | webserver/handlers/generated/generated.gen.go:6434 | none |  | /admin/federation/servers/{id} |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/federation/servers/{id}/reorder |  | webserver/handlers/admin/federatedservers.go::ReorderFederatedServerOptions | webserver/handlers/generated/generated.gen.go:6437 | none |  | /admin/federation/servers/{id}/reorder |
|  | github.com/owncast/owncast | PUT | /api/admin/federation/servers/{id}/reorder |  | webserver/handlers/admin/federatedservers.go::ReorderFederatedServer | webserver/handlers/generated/generated.gen.go:6440 | admin |  | /admin/federation/servers/{id}/reorder |
|  | github.com/owncast/owncast | GET | /api/admin/federation/feature-requests |  | webserver/handlers/admin/federatedservers.go::GetFeatureRequests | webserver/handlers/generated/generated.gen.go:6443 | admin |  | /admin/federation/feature-requests |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/notifications/discord |  | webserver/handlers/admin/notifications.go::SetDiscordNotificationConfiguration | webserver/handlers/generated/generated.gen.go:6446 | admin |  | /admin/config/notifications/discord |
|  | github.com/owncast/owncast | POST | /api/admin/config/notifications/discord |  | webserver/handlers/admin/notifications.go::SetDiscordNotificationConfiguration | webserver/handlers/generated/generated.gen.go:6449 | admin |  | /admin/config/notifications/discord |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/config/notifications/browser |  | webserver/handlers/admin/notifications.go::SetBrowserNotificationConfiguration | webserver/handlers/generated/generated.gen.go:6452 | admin |  | /admin/config/notifications/browser |
|  | github.com/owncast/owncast | POST | /api/admin/config/notifications/browser |  | webserver/handlers/admin/notifications.go::SetBrowserNotificationConfiguration | webserver/handlers/generated/generated.gen.go:6455 | admin |  | /admin/config/notifications/browser |
|  | github.com/owncast/owncast | GET | /api/admin/webhooks |  | webserver/handlers/admin/webhooks.go::GetWebhooks | webserver/handlers/generated/generated.gen.go:6458 | admin |  | /admin/webhooks |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/webhooks |  | webserver/handlers/admin/webhooks.go::GetWebhooks | webserver/handlers/generated/generated.gen.go:6461 | admin |  | /admin/webhooks |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/webhooks/delete |  | webserver/handlers/admin/webhooks.go::DeleteWebhook | webserver/handlers/generated/generated.gen.go:6464 | admin |  | /admin/webhooks/delete |
|  | github.com/owncast/owncast | POST | /api/admin/webhooks/delete |  | webserver/handlers/admin/webhooks.go::DeleteWebhook | webserver/handlers/generated/generated.gen.go:6467 | admin |  | /admin/webhooks/delete |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/webhooks/create |  | webserver/handlers/admin/webhooks.go::CreateWebhook | webserver/handlers/generated/generated.gen.go:6470 | admin |  | /admin/webhooks/create |
|  | github.com/owncast/owncast | POST | /api/admin/webhooks/create |  | webserver/handlers/admin/webhooks.go::CreateWebhook | webserver/handlers/generated/generated.gen.go:6473 | admin |  | /admin/webhooks/create |
|  | github.com/owncast/owncast | GET | /api/admin/accesstokens |  | webserver/handlers/admin/externalAPIUsers.go::GetExternalAPIUsers | webserver/handlers/generated/generated.gen.go:6476 | admin |  | /admin/accesstokens |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/accesstokens |  | webserver/handlers/admin/externalAPIUsers.go::GetExternalAPIUsers | webserver/handlers/generated/generated.gen.go:6479 | admin |  | /admin/accesstokens |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/accesstokens/delete |  | webserver/handlers/admin/externalAPIUsers.go::DeleteExternalAPIUser | webserver/handlers/generated/generated.gen.go:6482 | admin |  | /admin/accesstokens/delete |
|  | github.com/owncast/owncast | POST | /api/admin/accesstokens/delete |  | webserver/handlers/admin/externalAPIUsers.go::DeleteExternalAPIUser | webserver/handlers/generated/generated.gen.go:6485 | admin |  | /admin/accesstokens/delete |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/accesstokens/create |  | webserver/handlers/admin/externalAPIUsers.go::CreateExternalAPIUser | webserver/handlers/generated/generated.gen.go:6488 | admin |  | /admin/accesstokens/create |
|  | github.com/owncast/owncast | POST | /api/admin/accesstokens/create |  | webserver/handlers/admin/externalAPIUsers.go::CreateExternalAPIUser | webserver/handlers/generated/generated.gen.go:6491 | admin |  | /admin/accesstokens/create |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/yp/reset |  | webserver/handlers/admin/yp.go::ResetYPRegistration | webserver/handlers/generated/generated.gen.go:6494 | admin |  | /admin/yp/reset |
|  | github.com/owncast/owncast | POST | /api/admin/yp/reset |  | webserver/handlers/admin/yp.go::ResetYPRegistration | webserver/handlers/generated/generated.gen.go:6497 | admin |  | /admin/yp/reset |
|  | github.com/owncast/owncast | GET | /api/admin/metrics/video |  | webserver/handlers/admin/video.go::GetVideoPlaybackMetrics | webserver/handlers/generated/generated.gen.go:6500 | admin |  | /admin/metrics/video |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/metrics/video |  | webserver/handlers/admin/video.go::GetVideoPlaybackMetrics | webserver/handlers/generated/generated.gen.go:6503 | admin |  | /admin/metrics/video |
|  | github.com/owncast/owncast | DELETE | /api/admin/prometheus |  | webserver/handlers/integrations.go::DeletePrometheusAPI | webserver/handlers/generated/generated.gen.go:6506 | admin |  | /admin/prometheus |
|  | github.com/owncast/owncast | GET | /api/admin/prometheus |  | webserver/handlers/integrations.go::GetPrometheusAPI | webserver/handlers/generated/generated.gen.go:6509 | admin |  | /admin/prometheus |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/prometheus |  | webserver/handlers/integrations.go::OptionsPrometheusAPI | webserver/handlers/generated/generated.gen.go:6512 | admin |  | /admin/prometheus |
|  | github.com/owncast/owncast | POST | /api/admin/prometheus |  | webserver/handlers/integrations.go::PostPrometheusAPI | webserver/handlers/generated/generated.gen.go:6515 | admin |  | /admin/prometheus |
|  | github.com/owncast/owncast | PUT | /api/admin/prometheus |  | webserver/handlers/integrations.go::PutPrometheusAPI | webserver/handlers/generated/generated.gen.go:6518 | admin |  | /admin/prometheus |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/federation/send |  | webserver/handlers/admin/federation.go::SendFederatedMessage | webserver/handlers/generated/generated.gen.go:6521 | admin |  | /admin/federation/send |
|  | github.com/owncast/owncast | POST | /api/admin/federation/send |  | webserver/handlers/admin/federation.go::SendFederatedMessage | webserver/handlers/generated/generated.gen.go:6524 | admin |  | /admin/federation/send |
|  | github.com/owncast/owncast | GET | /api/admin/federation/actions |  | webserver/handlers/admin/federation.go::GetFederatedActions | webserver/handlers/generated/generated.gen.go:6527 | admin |  | /admin/federation/actions |
|  | github.com/owncast/owncast | OPTIONS | /api/admin/federation/actions |  | webserver/handlers/admin/federation.go::GetFederatedActions | webserver/handlers/generated/generated.gen.go:6530 | admin |  | /admin/federation/actions |
|  | github.com/owncast/owncast | OPTIONS | /api/integrations/chat/system |  | webserver/handlers/admin/chat.go::SendSystemMessage | webserver/handlers/generated/generated.gen.go:6533 | integration token, system messages |  | /integrations/chat/system |
|  | github.com/owncast/owncast | POST | /api/integrations/chat/system |  | webserver/handlers/admin/chat.go::SendSystemMessage | webserver/handlers/generated/generated.gen.go:6536 | integration token, system messages |  | /integrations/chat/system |
|  | github.com/owncast/owncast | OPTIONS | /api/integrations/chat/system/client/{clientId} |  | webserver/handlers/admin/chat.go::SendSystemMessageToConnectedClient | webserver/handlers/generated/generated.gen.go:6539 | integration token, system messages |  | /integrations/chat/system/client/{clientId} |
|  | github.com/owncast/owncast | POST | /api/integrations/chat/system/client/{clientId} |  | webserver/handlers/admin/chat.go::SendSystemMessageToConnectedClient | webserver/handlers/generated/generated.gen.go:6542 | integration token, system messages |  | /integrations/chat/system/client/{clientId} |
|  | github.com/owncast/owncast | OPTIONS | /api/integrations/chat/user |  | webserver/handlers/admin/chat.go::SendUserMessage | webserver/handlers/generated/generated.gen.go:6545 | integration token, chat messages |  | /integrations/chat/user |
|  | github.com/owncast/owncast | POST | /api/integrations/chat/user | always answers an error: no longer supported | webserver/handlers/admin/chat.go::SendUserMessage | webserver/handlers/generated/generated.gen.go:6548 | integration token, chat messages |  | /integrations/chat/user |
|  | github.com/owncast/owncast | OPTIONS | /api/integrations/chat/send |  | webserver/handlers/admin/chat.go::SendIntegrationChatMessage | webserver/handlers/generated/generated.gen.go:6551 | integration token, chat messages |  | /integrations/chat/send |
|  | github.com/owncast/owncast | POST | /api/integrations/chat/send |  | webserver/handlers/admin/chat.go::SendIntegrationChatMessage | webserver/handlers/generated/generated.gen.go:6554 | integration token, chat messages |  | /integrations/chat/send |
|  | github.com/owncast/owncast | OPTIONS | /api/integrations/chat/action |  | webserver/handlers/admin/chat.go::SendChatAction | webserver/handlers/generated/generated.gen.go:6557 | integration token, system messages |  | /integrations/chat/action |
|  | github.com/owncast/owncast | POST | /api/integrations/chat/action |  | webserver/handlers/admin/chat.go::SendChatAction | webserver/handlers/generated/generated.gen.go:6560 | integration token, system messages |  | /integrations/chat/action |
|  | github.com/owncast/owncast | OPTIONS | /api/integrations/chat/messagevisibility |  | webserver/handlers/admin/chat.go::ExternalUpdateMessageVisibility | webserver/handlers/generated/generated.gen.go:6563 | integration token, admin access |  | /integrations/chat/messagevisibility |
|  | github.com/owncast/owncast | POST | /api/integrations/chat/messagevisibility |  | webserver/handlers/admin/chat.go::ExternalUpdateMessageVisibility | webserver/handlers/generated/generated.gen.go:6566 | integration token, admin access |  | /integrations/chat/messagevisibility |
|  | github.com/owncast/owncast | GET | /api/integrations/status |  | webserver/handlers/admin/config.go::ExternalGetStatus | webserver/handlers/generated/generated.gen.go:6569 | integration token, admin access |  | /integrations/status |
|  | github.com/owncast/owncast | OPTIONS | /api/integrations/streamtitle |  | webserver/handlers/admin/config.go::ExternalSetStreamTitle | webserver/handlers/generated/generated.gen.go:6572 | integration token, admin access |  | /integrations/streamtitle |
|  | github.com/owncast/owncast | POST | /api/integrations/streamtitle |  | webserver/handlers/admin/config.go::ExternalSetStreamTitle | webserver/handlers/generated/generated.gen.go:6575 | integration token, admin access |  | /integrations/streamtitle |
|  | github.com/owncast/owncast | GET | /api/integrations/chat |  | webserver/handlers/chat.go::ExternalGetChatMessages | webserver/handlers/generated/generated.gen.go:6578 | integration token, admin access |  | /integrations/chat |
|  | github.com/owncast/owncast | OPTIONS | /api/integrations/chat |  | webserver/handlers/chat.go::ExternalGetChatMessages | webserver/handlers/generated/generated.gen.go:6581 | integration token, admin access |  | /integrations/chat |
|  | github.com/owncast/owncast | GET | /api/integrations/clients |  | webserver/handlers/admin/connectedClients.go::ExternalGetConnectedChatClients | webserver/handlers/generated/generated.gen.go:6584 | integration token, admin access |  | /integrations/clients |
|  | github.com/owncast/owncast | OPTIONS | /api/integrations/clients |  | webserver/handlers/admin/connectedClients.go::ExternalGetConnectedChatClients | webserver/handlers/generated/generated.gen.go:6587 | integration token, admin access |  | /integrations/clients |
|  | github.com/owncast/owncast | GET | /api/integrations/moderation/chat/user/{userId} |  | webserver/handlers/moderation/moderation.go::ExternalGetUserDetails | webserver/handlers/generated/generated.gen.go:6590 | integration token, admin access |  | /integrations/moderation/chat/user/{userId} |
|  | github.com/owncast/owncast | GET | /api/moderation/chat/user/{userId} |  | webserver/handlers/moderation/moderation.go::GetUserDetails | webserver/handlers/generated/generated.gen.go:6593 | chat moderator |  | /moderation/chat/user/{userId} |
|  | github.com/owncast/owncast | POST | /api/auth/indieauth |  | webserver/handlers/auth/indieauth/client.go::StartAuthFlow | webserver/handlers/generated/generated.gen.go:6596 | chat user |  | /auth/indieauth |
|  | github.com/owncast/owncast | GET | /api/auth/indieauth/callback |  | webserver/handlers/auth/indieauth/client.go::HandleRedirect | webserver/handlers/generated/generated.gen.go:6599 | state of a pending request |  | /auth/indieauth/callback |
|  | github.com/owncast/owncast | GET | /api/auth/provider/indieauth |  | webserver/handlers/auth/indieauth/server.go::HandleAuthEndpointGet | webserver/handlers/generated/generated.gen.go:6602 | admin |  | /auth/provider/indieauth |
|  | github.com/owncast/owncast | POST | /api/auth/provider/indieauth |  | webserver/handlers/auth/indieauth/server.go::HandleAuthEndpointPost | webserver/handlers/generated/generated.gen.go:6605 | authorization code |  | /auth/provider/indieauth |
|  | github.com/owncast/owncast | POST | /api/auth/fediverse |  | webserver/handlers/auth/fediverse/fediverse.go::RegisterFediverseOTPRequest | webserver/handlers/generated/generated.gen.go:6608 | chat user |  | /auth/fediverse |
|  | github.com/owncast/owncast | POST | /api/auth/fediverse/verify |  | webserver/handlers/auth/fediverse/fediverse.go::VerifyFediverseOTPRequest | webserver/handlers/generated/generated.gen.go:6611 | one-time code |  | /auth/fediverse/verify |

### page

| module | template | title | route | rendered_by | at | also |
| --- | --- | --- | --- | --- | --- | --- |
| owncast-web | web/pages/index.tsx | {server name} | / | webserver/handlers/index.go::renderIndexHtml | web/pages/index.tsx:4 |  |
| owncast-web | web/pages/embed/video/index.tsx | Video embed | /embed/video | webserver/handlers/index.go::IndexHandler | web/pages/embed/video/index.tsx:21 |  |
| owncast-web | web/pages/embed/chat/readonly/index.tsx | Chat embed, read only | /embed/chat/readonly | webserver/handlers/index.go::IndexHandler | web/pages/embed/chat/readonly/index.tsx:17 |  |
| owncast-web | web/pages/embed/chat/readwrite/index.tsx | Chat embed, read and write | /embed/chat/readwrite | webserver/handlers/index.go::IndexHandler | web/pages/embed/chat/readwrite/index.tsx:23 |  |
| owncast-web | web/pages/admin/index.tsx | Home | /admin | webserver/handlers/index.go::IndexHandler | web/pages/admin/index.tsx:42 |  |
| owncast-web | web/pages/admin/viewer-info.tsx | Viewer Info | /admin/viewer-info | webserver/handlers/index.go::IndexHandler | web/pages/admin/viewer-info.tsx:30 |  |
| owncast-web | web/pages/admin/users.tsx | Users | /admin/users | webserver/handlers/index.go::IndexHandler | web/pages/admin/users.tsx:33 |  |
| owncast-web | web/pages/admin/chat/messages.tsx | Chat Messages | /admin/chat/messages | webserver/handlers/index.go::IndexHandler | web/pages/admin/chat/messages.tsx:59 |  |
| owncast-web | web/pages/admin/chat/emojis.tsx | Emojis | /admin/chat/emojis | webserver/handlers/index.go::IndexHandler | web/pages/admin/chat/emojis.tsx:229 |  |
| owncast-web | web/pages/admin/federation/followers.tsx | Followers | /admin/federation/followers | webserver/handlers/index.go::IndexHandler | web/pages/admin/federation/followers.tsx:62 |  |
| owncast-web | web/pages/admin/federation/actions.tsx | Fediverse Actions | /admin/federation/actions | webserver/handlers/index.go::IndexHandler | web/pages/admin/federation/actions.tsx:20 |  |
| owncast-web | web/pages/admin/config-featured.tsx | Featured Streams | /admin/config-featured | webserver/handlers/index.go::IndexHandler | web/pages/admin/config-featured.tsx:213 |  |
| owncast-web | web/pages/admin/config/general/index.tsx | General | /admin/config/general | webserver/handlers/index.go::IndexHandler | web/pages/admin/config/general/index.tsx:10 |  |
| owncast-web | web/pages/admin/config/server/index.tsx | Server Setup | /admin/config/server | webserver/handlers/index.go::IndexHandler | web/pages/admin/config/server/index.tsx:11 |  |
| owncast-web | web/pages/admin/config-video.tsx | Video configuration | /admin/config-video | webserver/handlers/index.go::IndexHandler | web/pages/admin/config-video.tsx:13 |  |
| owncast-web | web/pages/admin/config-chat.tsx | Chat Settings | /admin/config-chat | webserver/handlers/index.go::IndexHandler | web/pages/admin/config-chat.tsx:34 |  |
| owncast-web | web/pages/admin/config-federation.tsx | Configure Social Features | /admin/config-federation | webserver/handlers/index.go::IndexHandler | web/pages/admin/config-federation.tsx:420 |  |
| owncast-web | web/pages/admin/config-notify.tsx | Notifications | /admin/config-notify | webserver/handlers/index.go::IndexHandler | web/pages/admin/config-notify.tsx:21 |  |
| owncast-web | web/pages/admin/config-social-items.tsx | Social Items | /admin/config-social-items | webserver/handlers/index.go::IndexHandler | web/pages/admin/config-social-items.tsx:9 |  |
| owncast-web | web/pages/admin/hardware-info.tsx | Hardware Info | /admin/hardware-info | webserver/handlers/index.go::IndexHandler | web/pages/admin/hardware-info.tsx:26 |  |
| owncast-web | web/pages/admin/stream-health.tsx | Stream Performance | /admin/stream-health | webserver/handlers/index.go::IndexHandler | web/pages/admin/stream-health.tsx:432 |  |
| owncast-web | web/pages/admin/logs.tsx | Logs | /admin/logs | webserver/handlers/index.go::IndexHandler | web/pages/admin/logs.tsx:10 |  |
| owncast-web | web/pages/admin/upgrade.tsx | {release name} | /admin/upgrade | webserver/handlers/index.go::IndexHandler | web/pages/admin/upgrade.tsx:82 |  |
| owncast-web | web/pages/admin/webhooks.tsx | Webhooks | /admin/webhooks | webserver/handlers/index.go::IndexHandler | web/pages/admin/webhooks.tsx:358 |  |
| owncast-web | web/pages/admin/access-tokens.tsx | Access Tokens | /admin/access-tokens | webserver/handlers/index.go::IndexHandler | web/pages/admin/access-tokens.tsx:284 |  |
| owncast-web | web/pages/admin/actions.tsx | External Actions | /admin/actions | webserver/handlers/index.go::IndexHandler | web/pages/admin/actions.tsx:421 |  |
| owncast-web | web/pages/admin/plugins.tsx | Plugins | /admin/plugins | webserver/handlers/index.go::IndexHandler | web/pages/admin/plugins.tsx:386 |  |
| owncast-web | web/pages/admin/plugins/configure.tsx | {plugin name} | /admin/plugins/configure | webserver/handlers/index.go::IndexHandler | web/pages/admin/plugins/configure.tsx:102 |  |
| owncast-web | web/pages/admin/help.tsx | How can we help you? | /admin/help | webserver/handlers/index.go::IndexHandler | web/pages/admin/help.tsx:70 |  |
| github.com/owncast/owncast | static/metadata.html.tmpl | {server name} | / | webserver/handlers/index.go::handleScraperMetadataPage | webserver/handlers/index.go:227 | only for search engine bots and social scrapers |
| github.com/owncast/owncast | docs/api/index.html | API documentation |  | .github/workflows/generate-api-documentation.yaml:25 | docs/api/index.html | generated by Redocly, not served by the server |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| Send the chat message | web/components/chat/ChatTextField/ChatTextField.tsx | web/components/chat/ChatTextField/ChatTextField.tsx:323 | websocket CHAT | web/components/chat/ChatTextField/ChatTextField.tsx:143 |
| Change name | web/components/modals/NameChangeModal/NameChangeModal.tsx | web/components/modals/NameChangeModal/NameChangeModal.tsx:101 | websocket NAME_CHANGE | web/components/modals/NameChangeModal/NameChangeModal.tsx:56 |
| Your color | web/components/modals/NameChangeModal/NameChangeModal.tsx | web/components/modals/NameChangeModal/NameChangeModal.tsx:146 | websocket COLOR_CHANGE | web/components/modals/NameChangeModal/NameChangeModal.tsx:71 |
| Hide Message | web/components/chat/ChatModerationActionMenu/ChatModerationActionMenu.tsx | web/components/chat/ChatModerationActionMenu/ChatModerationActionMenu.tsx:87 | POST /api/chat/messagevisibility | web/services/moderation-service.ts::removeMessage |
| Ban User | web/components/chat/ChatModerationActionMenu/ChatModerationActionMenu.tsx | web/components/chat/ChatModerationActionMenu/ChatModerationActionMenu.tsx:93 | POST /api/chat/users/setenabled | web/services/moderation-service.ts::banUser |
| More Info... | web/components/chat/ChatModerationActionMenu/ChatModerationActionMenu.tsx | web/components/chat/ChatModerationActionMenu/ChatModerationActionMenu.tsx:98 | GET /api/moderation/chat/user/{userId} |  |
| Follow (remote follow) | web/components/modals/FollowModal/FollowForm.tsx | web/components/modals/FollowModal/FollowForm.tsx:120 | POST /api/remotefollow |  |
| Join the Fediverse | web/components/modals/FollowModal/FollowForm.tsx | web/components/modals/FollowModal/FollowForm.tsx:114 | opens owncast.online/join-fediverse |  |
| Enable browser notifications | web/components/modals/BrowserNotifyModal/BrowserNotifyModal.tsx | web/components/modals/BrowserNotifyModal/BrowserNotifyModal.tsx:154 | push subscription, then POST /api/notifications/register | web/services/notifications-service.ts::saveNotificationRegistration |
| Verify the Fediverse code | web/components/modals/FediAuthModal/FediAuthModal.tsx | web/components/modals/FediAuthModal/FediAuthModal.tsx:157 | POST /api/auth/fediverse/verify |  |
| Request a Fediverse code | web/components/modals/FediAuthModal/FediAuthModal.tsx | web/components/modals/FediAuthModal/FediAuthModal.tsx:128 | POST /api/auth/fediverse |  |
| Authenticate with your domain | web/components/modals/IndieAuthModal/IndieAuthModal.tsx | web/components/modals/IndieAuthModal/IndieAuthModal.tsx:83 | POST /api/auth/indieauth, then the provider's page |  |
| External action button | web/components/action-buttons/ActionButton/ActionButton.tsx | web/components/action-buttons/ActionButton/ActionButton.tsx:24 | opens the action's address or HTML, in the browser |  |
| Follow button | web/components/action-buttons/FollowButton.tsx | web/components/action-buttons/FollowButton.tsx:24 | opens the follow dialog, in the browser |  |
| Notify button | web/components/action-buttons/NotifyButton.tsx | web/components/action-buttons/NotifyButton.tsx:26 | opens the notifications dialog, in the browser |  |
| Chat button on mobile | web/components/ui/Content/Content.tsx | web/components/ui/Content/Content.tsx:417 | opens the chat dialog, in the browser |  |
| Stream title | web/components/admin/MainLayout.tsx | web/components/admin/MainLayout.tsx:465 | POST /api/admin/config/streamtitle | web/components/admin/TextFieldWithSubmit.tsx:96 |
| Compose Post | web/components/admin/MainLayout.tsx | web/components/admin/MainLayout.tsx:455 | opens the post dialog, in the browser |  |
| Post | web/components/admin/ComposeFederatedPost.tsx | web/components/admin/ComposeFederatedPost.tsx:62 | POST /api/admin/federation/send | web/components/admin/ComposeFederatedPost.tsx:29 |
| Bulk show messages | web/pages/admin/chat/messages.tsx | web/pages/admin/chat/messages.tsx:239 | POST /api/admin/chat/messagevisibility |  |
| Bulk hide messages | web/pages/admin/chat/messages.tsx | web/pages/admin/chat/messages.tsx:251 | POST /api/admin/chat/messagevisibility |  |
| Toggle the visibility of one message | web/components/admin/MessageVisiblityToggle.tsx | web/components/admin/MessageVisiblityToggle.tsx:105 | POST /api/admin/chat/messagevisibility | web/components/admin/MessageVisiblityToggle.tsx:66 |
| Upload an emoji | web/pages/admin/chat/emojis.tsx | web/pages/admin/chat/emojis.tsx:170 | POST /api/admin/emoji/upload |  |
| Delete an emoji | web/pages/admin/chat/emojis.tsx | web/pages/admin/chat/emojis.tsx:210 | POST /api/admin/emoji/delete |  |
| User actions: moderator, ban, delete | web/components/admin/UserActionsDropdown.tsx | web/components/admin/UserActionsDropdown.tsx:114 | POST /api/admin/chat/users/setmoderator, /setenabled or /api/admin/users/delete | web/components/admin/UserActionsDropdown.tsx:30 |
| Ban or unban a user | web/components/admin/BanUserButton.tsx | web/components/admin/BanUserButton.tsx:95 | POST /api/admin/chat/users/setenabled | web/components/admin/BanUserButton.tsx:34 |
| Add or remove a moderator | web/components/admin/ModeratorUserButton.tsx | web/components/admin/ModeratorUserButton.tsx:96 | POST /api/admin/chat/users/setmoderator | web/components/admin/ModeratorUserButton.tsx:35 |
| Remove an IP ban | web/components/admin/BannedIPsTable.tsx | web/components/admin/BannedIPsTable.tsx:63 | POST /api/admin/chat/users/ipbans/remove |  |
| Approve a follow request | web/pages/admin/federation/followers.tsx | web/pages/admin/federation/followers.tsx:209 | POST /api/admin/followers/approve |  |
| Reject a follow request | web/pages/admin/federation/followers.tsx | web/pages/admin/federation/followers.tsx:226 | POST /api/admin/followers/approve |  |
| Approve a blocked follower | web/pages/admin/federation/followers.tsx | web/pages/admin/federation/followers.tsx:259 | POST /api/admin/followers/approve |  |
| Remove or block a follower | web/pages/admin/federation/followers.tsx | web/pages/admin/federation/followers.tsx:320 | POST /api/admin/followers/remove or /approve |  |
| Feature a stream | web/pages/admin/config-featured.tsx | web/pages/admin/config-featured.tsx:172 | POST /api/admin/federation/servers | web/hooks/useFederatedServers.tsx::addServer |
| Move a featured stream | web/components/admin/FederatedServers/FederatedServersTable.tsx | web/components/admin/FederatedServers/FederatedServersTable.tsx:224 | PUT /api/admin/federation/servers/{id}/reorder |  |
| Answer a feature request | web/components/admin/FederatedServers/FeatureRequests.tsx | web/components/admin/FederatedServers/FeatureRequests.tsx:134 | POST /api/admin/followers/approve | web/hooks/useFeatureRequests.tsx::respond |
| Resend the approval to a directory | web/components/admin/FederatedServers/DirectoryListings.tsx | web/components/admin/FederatedServers/DirectoryListings.tsx:107 | POST /api/admin/followers/approve | web/hooks/useDirectoryFollowers.tsx::resendApproval |
| Save the page content | web/components/admin/config/general/EditPageContent.tsx | web/components/admin/config/general/EditPageContent.tsx:115 | POST /api/admin/config/pagecontent |  |
| Save the offline message | web/components/admin/config/general/EditInstanceDetails.tsx | web/components/admin/config/general/EditInstanceDetails.tsx:262 | POST /api/admin/config/offlinemessage |  |
| Save the appearance | web/components/admin/config/general/AppearanceConfig.tsx | web/components/admin/config/general/AppearanceConfig.tsx:356 | POST /api/admin/config/appearance |  |
| Reset the appearance | web/components/admin/config/general/AppearanceConfig.tsx | web/components/admin/config/general/AppearanceConfig.tsx:359 | POST /api/admin/config/appearance |  |
| Save the custom styles | web/components/admin/EditCustomStyles.tsx | web/components/admin/EditCustomStyles.tsx:111 | POST /api/admin/config/customstyles |  |
| Save the custom JavaScript | web/components/admin/EditCustomJavascript.tsx | web/components/admin/EditCustomJavascript.tsx:108 | POST /api/admin/config/customjavascript |  |
| Upload the logo | web/components/admin/EditLogo.tsx | web/components/admin/EditLogo.tsx:150 | POST /api/admin/config/logo |  |
| Upload the favicon | web/components/admin/EditFavicon.tsx | web/components/admin/EditFavicon.tsx:194 | POST /api/admin/config/favicon |  |
| Save a social link | web/components/admin/config/general/EditSocialLinks.tsx | web/components/admin/config/general/EditSocialLinks.tsx:353 | POST /api/admin/config/socialhandles |  |
| Delete a stream key | web/components/admin/config/server/StreamKeys.tsx | web/components/admin/config/server/StreamKeys.tsx:189 | POST /api/admin/config/streamkeys |  |
| Save the storage | web/components/admin/config/server/EditStorage.tsx | web/components/admin/config/server/EditStorage.tsx:252 | POST /api/admin/config/s3 |  |
| Save a video quality | web/components/admin/CurrentVariantsTable.tsx | web/components/admin/CurrentVariantsTable.tsx:237 | POST /api/admin/config/video/streamoutputvariants |  |
| Save the browser notifications | web/components/admin/notification/browser.tsx | web/components/admin/notification/browser.tsx:127 | POST /api/admin/config/notifications/browser |  |
| Save the Discord notifications | web/components/admin/notification/discord.tsx | web/components/admin/notification/discord.tsx:144 | POST /api/admin/config/notifications/discord |  |
| Create a webhook | web/pages/admin/webhooks.tsx | web/pages/admin/webhooks.tsx:347 | POST /api/admin/webhooks/create |  |
| Delete a webhook | web/pages/admin/webhooks.tsx | web/pages/admin/webhooks.tsx:262 | POST /api/admin/webhooks/delete |  |
| Create an access token | web/pages/admin/access-tokens.tsx | web/pages/admin/access-tokens.tsx:273 | POST /api/admin/accesstokens/create |  |
| Delete an access token | web/pages/admin/access-tokens.tsx | web/pages/admin/access-tokens.tsx:197 | POST /api/admin/accesstokens/delete |  |
| Save an external action | web/pages/admin/actions.tsx | web/pages/admin/actions.tsx:455 | POST /api/admin/config/externalactions |  |
| Delete an external action | web/pages/admin/actions.tsx | web/pages/admin/actions.tsx:375 | POST /api/admin/config/externalactions |  |
| Upload a plugin | web/pages/admin/plugins.tsx | web/pages/admin/plugins.tsx:334 | POST /api/admin/plugins | web/pages/admin/plugins.tsx:161 |
| Install a plugin from the catalog | web/components/admin/plugins/BrowseRegistry.tsx | web/components/admin/plugins/BrowseRegistry.tsx:335 | POST /api/admin/plugin-registry/install | web/pages/admin/plugins.tsx:276 |
| Enable a plugin | web/components/admin/plugins/PluginsList.tsx | web/components/admin/plugins/PluginsList.tsx:194 | POST /api/admin/plugins/{slug}/enable | web/pages/admin/plugins.tsx:136 |
| Reload a plugin | web/components/admin/plugins/PluginsList.tsx | web/components/admin/plugins/PluginsList.tsx:220 | POST /api/admin/plugins/{slug}/reload | web/pages/admin/plugins.tsx:222 |
| Save a plugin's configuration | web/components/admin/plugins/PluginConfigForm.tsx | web/components/admin/plugins/PluginConfigForm.tsx:52 | POST /api/admin/plugins/{slug}/config |  |
| Save the viewer gate's settings | web/components/admin/plugins/AuthGateSettingsForm.tsx | web/components/admin/plugins/AuthGateSettingsForm.tsx:46 | POST /api/admin/plugins/{slug}/auth-settings |  |
| Copy support info | web/pages/admin/help.tsx | web/pages/admin/help.tsx:377 | copies text, in the browser |  |
| Download the chart | web/components/admin/Chart.tsx | web/components/admin/Chart.tsx:175 | saves an image, in the browser |  |

### main

| module | symbol | how |
| --- | --- | --- |
| github.com/owncast/owncast | main.go::main | go run main.go, or the owncast binary; flags: database, logdir, backupdir, enableDebugFeatures, enableVerboseLogging, restoreDatabase, adminpassword, streamkey, webserverport, webserverip, rtmpport, followervalidationinterval |
| owncast-web | web/pages/_app.tsx::App | Next.js application wrapper; next dev, or the static export |
| owncast-web | web/.storybook/main.js | storybook dev |
| owncast-web | web/public/serviceWorker.js | registered by the page for push notifications |
| owncast-web | web/build-scripts/generate-sw.js | node, after next build: the offline service worker |
| owncast-web | web/build-scripts/extract-antd-styles.js | npm run antd:extract |
| owncast-web | web/scripts/i18n-extract.js | npm run translate |
| owncast-web | web/.storybook/tools/screenshot-changed-stories.mjs | node, in CI |
|  | build/generate-licenses.mjs | npm run licenses, from web/ |
|  | contrib/ocTestStream.js | node contrib/ocTestStream.js: sends a test stream with ffmpeg |
| test | test/fakeChat.js | node fakeChat.js: sends sample chat messages |
| test | test/userColorsTest.js | node userColorsTest.js |
| owncast-load-tests | test/load/chatLoadTest.js | node chatLoadTest.js |
| owncast-load-tests | test/load/badchatdata.js | node badchatdata.js |
| owncast-auth-gate-integration-tests | test/automated/auth/fake-oauth-server.mjs | node, started by run.sh: a fake OAuth provider on port 9876 |
| screenshots | test/automated/screenshots/index.js | node index.js, started by run.sh |
| oauth-gate-test | test/automated/auth/oauth-gate-test/src/plugin.js | loaded by the server as a plugin |
| native-wasm-test | test/automated/plugins/native-wasm-plugin/src/lib.rs | loaded by the server as a WebAssembly plugin |

### scheduled

| module | what | symbol | at | every | started_at | runs_in |
| --- | --- | --- | --- | --- | --- | --- |
| github.com/owncast/owncast | save of viewer statistics | services/stream/stats.go::saveStats | services/stream/stats.go:20 | 1 minute | services/stream/stream.go:31 |  |
| github.com/owncast/owncast | removal of inactive viewers | services/stream/stats.go::pruneViewerCount | services/stream/stats.go:27 | 5 seconds | services/stream/stream.go:31 |  |
| github.com/owncast/owncast | cleanup of old segments while live | services/stream/stream.go::startOnlineCleanupTimer | services/stream/stream.go:305 | 1 minute | services/stream/stream.go:184 |  |
| github.com/owncast/owncast | return to the offline state | services/stream/stream.go::StartOfflineCleanupTimer | services/stream/stream.go:287 | once, 5 minutes after the stream ends | services/stream/stream.go:277 |  |
| github.com/owncast/owncast | go-live notices | services/stream/stream.go::startLiveStreamNotificationsTimer | services/stream/stream.go:327 | once, 2 minutes after the stream starts | services/stream/stream.go:200 |  |
| github.com/owncast/owncast | thumbnail and animated preview | services/transcoder/thumbnailGenerator.go::fireThumbnailGenerator | services/transcoder/thumbnailGenerator.go:42 | 20 seconds while live | services/stream/stream.go:158 |  |
| github.com/owncast/owncast | removal of old chat messages | services/chat/pruner.go::runPruner | services/chat/persistence.go:12 | at start and every 5 minutes | services/chat/chat.go:72 |  |
| github.com/owncast/owncast | ping of each chat client | services/chat/chatclient.go::writePump | services/chat/chatclient.go:155 | pingPeriod, nine tenths of the pong wait | services/chat/server.go:180 |  |
| github.com/owncast/owncast | stream ping to directories | services/activitypub/outbox/ticker.go::StartStreamPingTicker | services/activitypub/outbox/ticker.go:26 | 5 minutes while live | services/stream/stream.go:210 |  |
| github.com/owncast/owncast | validation of followers | services/activitypub/jobs/followervalidation.go::runFollowerValidation | services/activitypub/jobs/followervalidation.go:70 | 1 hour, or the followervalidationinterval flag | services/activitypub/activitypub.go:143 |  |
| github.com/owncast/owncast | dispatch of federation deliveries | services/activitypub/workerpool/outbound.go::dispatch | services/activitypub/workerpool/outbound.go:222 | 1 second, or when a delivery is queued | services/activitypub/activitypub.go:140 |  |
| github.com/owncast/owncast | stale featured servers marked offline | services/stalefeaturedcheckservice/service.go::check | services/stalefeaturedcheckservice/service.go:57 | at start and every minute, only when federation is enabled at start | main.go:294 |  |
| github.com/owncast/owncast | ping to the Owncast Directory | yp/yp.go::ping | yp/yp.go:85 | 4 minutes while live | services/stream/stream.go:187 |  |
| github.com/owncast/owncast | expired Fediverse codes | auth/fediverse/fediverse.go::runExpiredRequestPruner | auth/fediverse/fediverse.go:57 | 10 minutes | auth/fediverse/fediverse.go:51 |  |
| github.com/owncast/owncast | expired IndieAuth requests | auth/indieauth/service.go::runExpiredRequestPruner | auth/indieauth/service.go:47 | 10 minutes |  |  |
| github.com/owncast/owncast | hardware metrics and alerts | metrics/metrics.go::handlePolling | metrics/metrics.go:166 | 2 minutes | main.go:306 |  |
| github.com/owncast/owncast | playback metrics | metrics/playback.go::handlePlaybackPolling | metrics/metrics.go:172 | 2 minutes | main.go:306 |  |
| github.com/owncast/owncast | viewer and chat client counts | metrics/viewers.go::collectViewerCount | metrics/viewers.go:19 | at start and every 2 minutes | metrics/metrics.go:163 |  |
| github.com/owncast/owncast | database backup | services/datastore/data.go::backupDatabaseAt | services/datastore/data.go:79 | 1 hour | main.go:134 |  |
| github.com/owncast/owncast | scan of the plugin folder | services/plugins/manager.go::scanLoop | services/plugins/manager.go:1392 | 2 seconds | services/plugins/manager.go:624 |  |
| github.com/owncast/owncast | tick to the plugins | pluginhost/pluginhost.go::New | pluginhost/pluginhost.go:827 | 1 second | main.go:315 |  |
| github.com/owncast/owncast | timers that plugins set | services/plugins/timer.go::fire | services/plugins/timer.go:103 | the delay the plugin asks for |  |  |
| owncast-web | server status of the stream page | web/components/stores/ClientConfigStore.tsx::updateServerStatus | web/components/stores/ClientConfigStore.tsx:428 | 5 seconds |  | the browser |
| owncast-web | viewer ping | web/components/video/viewer-ping.ts::ViewerPing | web/components/video/viewer-ping.ts:18 | INTERVAL of the file |  | the browser |
| owncast-web | playback report | web/components/video/metrics/playback.js::sendEventReport | web/components/video/metrics/playback.js:157 | a timer of the file |  | the browser |
| owncast-web | featured streams refresh | web/hooks/useFederatedServers.tsx::fetchServers | web/hooks/useFederatedServers.tsx:176 | FEDERATED_SERVERS_POLL_INTERVAL |  | the browser |
| owncast-web | admin status refresh | web/utils/server-status-context.tsx::getStatus | web/utils/server-status-context.tsx:180 | 15 seconds |  | the browser |
|  | nightly images and binaries |  | .github/workflows/container.yaml:18 | every day at 02:00 UTC |  | Github Actions |
|  | upgrade test |  | .github/workflows/upgrade-tests.yml:13 | every Monday at 06:20 UTC |  | Github Actions |
|  | translation exchange |  | .github/workflows/translations.yml:18 | every hour |  | Github Actions |
|  | closing of stale issues |  | .github/workflows/stale.yml:4 | every two hours, at minute 30 |  | Github Actions |
|  | Hacktoberfest reminder |  | .github/workflows/hacktoberfest-reminder.yml:6 | 15 September at 09:00 UTC |  | Github Actions |
|  | dependency updates of the web package |  | web/renovate.json:4 | before 8am on Monday |  | Renovate |

### event

| module | what | at | handler | runs_in |
| --- | --- | --- | --- | --- |
| github.com/owncast/owncast | RTMP connection of an encoder | services/rtmp/rtmp.go:43 | services/rtmp/rtmp.go::handleConn |  |
| github.com/owncast/owncast | end of the ffmpeg process | services/stream/stream.go:148 | services/stream/stream.go::StreamDisconnected |  |
| github.com/owncast/owncast | websocket message CHAT | services/chat/server.go:525 | services/chat/events.go::userMessageSent |  |
| github.com/owncast/owncast | websocket message NAME_CHANGE | services/chat/server.go:528 | services/chat/events.go::userNameChanged |  |
| github.com/owncast/owncast | websocket message COLOR_CHANGE | services/chat/server.go:531 | services/chat/events.go::userColorChanged |  |
| github.com/owncast/owncast | inbound activity Follow | services/activitypub/inbox/worker.go:41 | services/activitypub/inbox/follow.go::handleFollowInboxRequest |  |
| github.com/owncast/owncast | inbound activity Like | services/activitypub/inbox/worker.go:41 | services/activitypub/inbox/like.go::handleLikeRequest |  |
| github.com/owncast/owncast | inbound activity Announce | services/activitypub/inbox/worker.go:41 | services/activitypub/inbox/announce.go::handleAnnounceRequest |  |
| github.com/owncast/owncast | inbound activity Undo | services/activitypub/inbox/worker.go:41 | services/activitypub/inbox/undo.go::handleUndoInboxRequest |  |
| github.com/owncast/owncast | inbound activity Update | services/activitypub/inbox/worker.go:41 | services/activitypub/inbox/update.go::handleUpdateRequest |  |
| github.com/owncast/owncast | inbound activity Create | services/activitypub/inbox/worker.go:41 | services/activitypub/inbox/create.go::handleCreateRequest |  |
| github.com/owncast/owncast | inbound activity Offer | services/activitypub/inbox/worker.go:41 | services/activitypub/inbox/offer.go::handleOfferInboxRequest |  |
| github.com/owncast/owncast | inbound activity Accept | services/activitypub/inbox/worker.go:41 | services/activitypub/inbox/accept.go::handleAcceptInboxRequest |  |
| github.com/owncast/owncast | inbound activity Reject | services/activitypub/inbox/worker.go:41 | services/activitypub/inbox/reject.go::handleRejectInboxRequest |  |
| github.com/owncast/owncast | inbound activity Leave | services/activitypub/inbox/worker.go:41 | services/activitypub/inbox/leave.go::handleLeaveInboxRequest |  |
| github.com/owncast/owncast | inbound activity QuoteRequest | services/activitypub/inbox/worker.go:41 | services/activitypub/inbox/quote.go::handleQuoteRequestInboxRequest |  |
| github.com/owncast/owncast | inbox queue workers | services/activitypub/inbox/service.go:82 | services/activitypub/inbox/worker.go::handle |  |
| github.com/owncast/owncast | webhook queue workers | services/webhooks/workerpool.go:94 | services/webhooks/workerpool.go::sendWebhook |  |
| github.com/owncast/owncast | federation delivery workers | services/activitypub/workerpool/outbound.go:112 | services/activitypub/workerpool/outbound.go::deliver |  |
| github.com/owncast/owncast | in-process events delivered to plugins | pluginhost/pluginhost.go:789 | pluginhost/pluginevents.go::newPluginEventListener |  |
| github.com/owncast/owncast | chat messages filtered by plugins | pluginhost/pluginhost.go:790 | pluginhost/pluginevents.go::newPluginChatFilter |  |
| github.com/owncast/owncast | the !help chat command | pluginhost/pluginhost.go:795 | pluginhost/pluginevents.go::newHelpResponder |  |
| owncast-web | websocket events shown by the page: CHAT, NAME_CHANGE, USER_JOINED, USER_PARTED, SYSTEM, CHAT_ACTION, CONNECTED_USER_INFO, VISIBILITY-UPDATE, FEDIVERSE_ENGAGEMENT_* and the errors | web/components/stores/ClientConfigStore.tsx:301 | web/components/stores/ClientConfigStore.tsx::handleMessage |  |
| owncast-web | push event of the service worker | web/public/serviceWorker.js:10 |  |  |
| owncast-web | click on a push notification | web/public/serviceWorker.js:24 |  |  |
|  | Go Tests, on a push to develop or a pull request | .github/workflows/go-tests.yaml:9 |  | Github Actions |
|  | Automated API tests, on a push to develop or a pull request | .github/workflows/automated-end-to-end-api.yaml:11 |  | Github Actions |
|  | Browser Tests, on a push to develop or a pull request | .github/workflows/browser-testing.yml:6 |  | Github Actions |
|  | HLS tests, on a push to develop or a pull request | .github/workflows/hls-tests.yml:9 |  | Github Actions |
|  | Automated plugin tests, on a push to develop or a pull request | .github/workflows/plugin-tests.yaml:5 |  | Github Actions |
|  | Auth gate tests, on a push to develop or a pull request | .github/workflows/auth-tests.yml:8 |  | Github Actions |
|  | ActivityPub Tests, on a push or a pull request | .github/workflows/activitypub-tests.yaml:1 |  | Github Actions |
|  | Upgrade Tests, on a pull request that touches migrations | .github/workflows/upgrade-tests.yml:9 |  | Github Actions |
|  | Javascript: format, unused code, tests, types, bundle | .github/workflows/javascript-format-test-build.yml:14 |  | Github Actions |
|  | Build development container, on a push or a pull request | .github/workflows/container.yaml:14 |  | Github Actions |
|  | Build and Deploy Components+Style Guide, on a push to develop | .github/workflows/build-storybook.yml:13 |  | Github Actions |
|  | Chromatic, on a push to develop or a pull request | .github/workflows/chromatic.yml:13 |  | Github Actions |
|  | Storybook Screenshots, on a pull request | .github/workflows/storybook-screenshots.yml:15 |  | Github Actions |
|  | Generate API Documentation, on a push that changes openapi.yaml | .github/workflows/generate-api-documentation.yaml:9 |  | Github Actions |
|  | Generate Third-Party Licenses, on a push that changes dependencies | .github/workflows/third-party-licenses.yml:1 |  | Github Actions |
|  | Extract Default Translations, on a push | .github/workflows/add-default-web-localizations.yml:1 |  | Github Actions |
|  | Translation job, on a push that changes the texts | .github/workflows/translations.yml:12 |  | Github Actions |
|  | CodeQL, on a push to develop or a pull request | .github/workflows/codeql-analysis.yml:12 |  | Github Actions |
|  | Lint of Go code | .github/workflows/go-lint.yml:9 |  | Github Actions |
|  | CSS Lint and Formatting | .github/workflows/css-lint.yaml:9 |  | Github Actions |
|  | Lint of shell scripts | .github/workflows/shellcheck.yml:9 |  | Github Actions |
|  | Lint of the workflows | .github/workflows/actions-lint.yml:1 |  | Github Actions |
|  | Lint of the Dockerfile | .github/workflows/container-lint.yml:1 |  | Github Actions |
|  | PR Checklist, on a pull request | .github/workflows/pr-checklist.yml:10 |  | Github Actions |
|  | Add comment on good first issues, on a label | .github/workflows/auto-comment-on-label.yaml:1 |  | Github Actions |
|  | Copilot Setup Steps | .github/workflows/copilot-setup-steps.yml:1 |  | Github Actions |
|  | git hooks: pre-push, pre-commit and commit-msg | lefthook.yml:15 |  | the contributor's machine |

### test

| module | what | at | runner | files |
| --- | --- | --- | --- | --- |
| github.com/owncast/owncast |  | auth/fediverse/fediverse_test.go:17 | go test | 1 |
| github.com/owncast/owncast |  | auth/indieauth/indieauth_test.go:10 | go test | 2 |
| github.com/owncast/owncast |  | logging/logging_test.go:12 | go test | 1 |
| github.com/owncast/owncast |  | metrics/playbackClients_test.go:10 | go test | 2 |
| github.com/owncast/owncast |  | models/federatedserver_test.go:16 | go test | 3 |
| github.com/owncast/owncast |  | notifications/browser/browser_test.go:5 | go test | 1 |
| github.com/owncast/owncast |  | persistence/authrepository/bans_test.go:9 | go test | 1 |
| github.com/owncast/owncast |  | persistence/configrepository/config_autoplay_test.go:20 | go test | 1 |
| github.com/owncast/owncast |  | persistence/federatedserversrepository/federatedserversrepository_test.go:17 | go test | 1 |
| github.com/owncast/owncast |  | persistence/migrations/migrations_test.go:53 | go test | 1 |
| github.com/owncast/owncast |  | persistence/notificationsrepository/integration_test.go:25 | go test | 2 |
| github.com/owncast/owncast |  | persistence/userrepository/userrepository_test.go:25 | go test | 1 |
| github.com/owncast/owncast |  | pluginhost/authgate_middleware_test.go:56 | go test | 16 |
| github.com/owncast/owncast |  | services/activitypub/apmodels/activity_test.go:10 | go test | 5 |
| github.com/owncast/owncast |  | services/activitypub/controllers/inbox_test.go:27 | go test | 2 |
| github.com/owncast/owncast |  | services/activitypub/inbox/binding_test.go:8 | go test | 10 |
| github.com/owncast/owncast |  | services/activitypub/jobs/followervalidation_test.go:17 | go test | 1 |
| github.com/owncast/owncast |  | services/activitypub/outbox/nil_safety_test.go:16 | go test | 3 |
| github.com/owncast/owncast |  | services/activitypub/persistence/followers_test.go:18 | go test | 2 |
| github.com/owncast/owncast |  | services/activitypub/resolvers/nil_safety_test.go:25 | go test | 2 |
| github.com/owncast/owncast |  | services/activitypub/utils/nodeinfo_test.go:10 | go test | 1 |
| github.com/owncast/owncast |  | services/activitypub/webfinger/webfinger_test.go:14 | go test | 1 |
| github.com/owncast/owncast |  | services/activitypub/workerpool/outbound_test.go:23 | go test | 1 |
| github.com/owncast/owncast |  | services/cache/cache_test.go:11 | go test | 1 |
| github.com/owncast/owncast |  | services/chat/chatclient_test.go:24 | go test | 6 |
| github.com/owncast/owncast |  | services/datastore/backup_test.go:15 | go test | 2 |
| github.com/owncast/owncast |  | services/dispatcher/dispatcher_test.go:9 | go test | 1 |
| github.com/owncast/owncast |  | services/plugins/authsession_test.go:11 | go test | 23 |
| github.com/owncast/owncast |  | services/plugins/kv/kv_test.go:12 | go test | 1 |
| github.com/owncast/owncast |  | services/rtmp/utils_test.go:5 | go test | 1 |
| github.com/owncast/owncast |  | services/stalefeaturedcheckservice/service_test.go:67 | go test | 1 |
| github.com/owncast/owncast |  | services/storage/engineConfig_test.go:35 | go test | 2 |
| github.com/owncast/owncast |  | services/stream/engine_test.go:33 | go test | 2 |
| github.com/owncast/owncast |  | services/transcoder/codecs_test.go:5 | go test | 10 |
| github.com/owncast/owncast |  | services/webhooks/chat_test.go:16 | go test | 4 |
| github.com/owncast/owncast |  | utils/accessTokens_test.go:7 | go test | 10 |
| github.com/owncast/owncast |  | webserver/handlers/chat_test.go:18 | go test | 7 |
| github.com/owncast/owncast |  | webserver/handlers/admin/chat_test.go:10 | go test | 5 |
| github.com/owncast/owncast |  | webserver/handlers/auth/fediverse/fediverse_test.go:18 | go test | 1 |
| github.com/owncast/owncast |  | webserver/router/compression_test.go:13 | go test | 2 |
| github.com/owncast/owncast |  | webserver/router/middleware/adminsession_test.go:10 | go test | 3 |
| github.com/owncast/owncast |  | yp/api_test.go:53 | go test | 2 |
| owncast-web |  | web/tests/BrowseRegistryFilters.test.tsx:83 | jest |  |
| owncast-web |  | web/tests/EmojiPicker.test.tsx:21 | jest |  |
| owncast-web |  | web/tests/FeatureRequests.test.tsx:15 | jest |  |
| owncast-web |  | web/tests/FederatedServersTable.test.tsx:29 | jest |  |
| owncast-web |  | web/tests/NameChangeModal.test.tsx:29 | jest |  |
| owncast-web |  | web/tests/StreamCard.test.tsx:5 | jest |  |
| owncast-web |  | web/tests/StreamsTab.test.tsx:10 | jest |  |
| owncast-web |  | web/tests/apis.test.ts:3 | jest |  |
| owncast-web |  | web/tests/applicationState.test.ts:64 | jest |  |
| owncast-web |  | web/tests/autoplay.test.ts:3 | jest |  |
| owncast-web |  | web/tests/clientConfigStore.test.tsx:96 | jest |  |
| owncast-web |  | web/tests/displayNameValidation.test.ts:7 | jest |  |
| owncast-web |  | web/tests/emojiMatcher.test.ts:12 | jest |  |
| owncast-web |  | web/tests/ensureLocalStorage.test.ts:10 | jest |  |
| owncast-web |  | web/tests/fediverseAuthSession.test.ts:6 | jest |  |
| owncast-web |  | web/tests/localeFlip.test.tsx:73 | jest |  |
| owncast-web |  | web/tests/localeLoader.test.ts:55 | jest |  |
| owncast-web |  | web/tests/localization-keys.test.ts:10 | jest |  |
| owncast-web |  | web/tests/modalTheming.test.ts:65 | jest |  |
| owncast-web |  | web/tests/playbackMetrics.test.ts:26 | jest |  |
| owncast-web |  | web/tests/pluginUpdateAvailable.test.ts:3 | jest |  |
| owncast-web |  | web/tests/plugins-page.test.tsx:103 | jest |  |
| owncast-web |  | web/tests/staticsTheming.test.tsx:50 | jest |  |
| owncast-web |  | web/tests/streamkeys.test.ts:4 | jest |  |
| owncast-web |  | web/tests/themeCascade.test.tsx:23 | jest |  |
| owncast-web |  | web/tests/themeVariables.test.ts:12 | jest |  |
| owncast-web |  | web/tests/translation.test.tsx:54 | jest |  |
| owncast-web |  | web/tests/useFederatedServers.test.tsx:85 | jest |  |
| owncast-web |  | web/tests/userAgent.test.ts:27 | jest |  |
| owncast-web |  | web/tests/validation.test.ts:3 | jest |  |
| owncast-web |  | web/tests/websocketService.test.ts:47 | jest |  |
| test/automated/api |  | test/automated/api/001_index.test.js:4 | jest |  |
| test/automated/api |  | test/automated/api/002_publicstatic.test.js:11 | jest |  |
| test/automated/api |  | test/automated/api/003_chat.test.js:18 | jest |  |
| test/automated/api |  | test/automated/api/004_chatusers.test.js:24 | jest |  |
| test/automated/api |  | test/automated/api/005_chatmoderation.test.js:30 | jest |  |
| test/automated/api |  | test/automated/api/006_integrations.test.js:14 | jest |  |
| test/automated/api |  | test/automated/api/007_admin.test.js:6 | jest |  |
| test/automated/api |  | test/automated/api/008_federation.test.js:16 | jest |  |
| test/automated/api |  | test/automated/api/009_configmanagement.test.js:145 | jest |  |
| test/automated/api |  | test/automated/api/010_auth.test.js:4 | jest |  |
| test/automated/api |  | test/automated/api/011_favicon.test.js:32 | jest |  |
| test/automated/api |  | test/automated/api/012_usermanagement.test.js:12 | jest |  |
| test/automated/api |  | test/automated/api/013_metrics.test.js:4 | jest |  |
| owncast-auth-gate-integration-tests |  | test/automated/auth/auth-gate.test.js:20 | jest |  |
| owncast-auth-gate-integration-tests |  | test/automated/auth/oauth-gate.test.js:23 | jest |  |
| test/automated/hls |  | test/automated/hls/hls.test.js:49 | jest |  |
| owncast-plugin-integration-tests |  | test/automated/plugins/echo-bot.test.js:21 | jest |  |
| owncast-plugin-integration-tests |  | test/automated/plugins/native-wasm.test.js:19 | jest |  |
| owncast-plugin-integration-tests |  | test/automated/plugins/overlay.test.js:17 | jest |  |
| owncast-plugin-integration-tests |  | test/automated/plugins/page-content-demo.test.js:19 | jest |  |
| owncast-plugin-integration-tests |  | test/automated/plugins/profanity-filter.test.js:16 | jest |  |
| owncast-plugin-integration-tests |  | test/automated/plugins/scripts-demo.test.js:19 | jest |  |
| owncast-plugin-integration-tests |  | test/automated/plugins/styles-demo.test.js:20 | jest |  |
| owncast-plugin-integration-tests |  | test/automated/plugins/tabs-demo.test.js:18 | jest |  |
| owncast-browser-tests |  | test/automated/browser/cypress/e2e/admin/01-admin_smoke.cy.js:17 | cypress |  |
| owncast-browser-tests |  | test/automated/browser/cypress/e2e/admin/02-admin_pages.cy.js:9 | cypress |  |
| owncast-browser-tests |  | test/automated/browser/cypress/e2e/federation/01-fediverse_follow.cy.js:29 | cypress |  |
| owncast-browser-tests |  | test/automated/browser/cypress/e2e/federation/02-fediverse_chat_auth.cy.js:23 | cypress |  |
| owncast-browser-tests |  | test/automated/browser/cypress/e2e/offline/01-offline_basic.cy.js:4 | cypress |  |
| owncast-browser-tests |  | test/automated/browser/cypress/e2e/offline/02-offline_video_embed.cy.js:4 | cypress |  |
| owncast-browser-tests |  | test/automated/browser/cypress/e2e/offline/03-offline_readwrite_chat_embed.cy.js:4 | cypress |  |
| owncast-browser-tests |  | test/automated/browser/cypress/e2e/offline/04-offline_readonly_chat_embed.cy.js:4 | cypress |  |
| owncast-browser-tests |  | test/automated/browser/cypress/e2e/offline/05-offline_identifier_check.cy.js:21 | cypress |  |
| owncast-browser-tests |  | test/automated/browser/cypress/e2e/offline/06-offline_mobile.cy.js:7 | cypress |  |
| owncast-browser-tests |  | test/automated/browser/cypress/e2e/offline/07-offline_enabled_fediverse.cy.js:5 | cypress |  |
| owncast-browser-tests |  | test/automated/browser/cypress/e2e/online/01_online_live.cy.js:6 | cypress |  |
| owncast-browser-tests |  | test/automated/browser/cypress/e2e/online/02_online_video_embed.cy.js:4 | cypress |  |
| owncast-browser-tests |  | test/automated/browser/cypress/e2e/online/03_online_readwrite_chat_embed.cy.js:4 | cypress |  |
| owncast-browser-tests |  | test/automated/browser/cypress/e2e/online/04_online_readonly_chat_embed.cy.js:4 | cypress |  |
| owncast-browser-tests |  | test/automated/browser/cypress/e2e/online/05_online_identifier_check.cy.js:16 | cypress |  |
| owncast-browser-tests |  | test/automated/browser/cypress/e2e/online/06_online_mobile_live.cy.js:7 | cypress |  |
| owncast-browser-tests |  | test/automated/browser/cypress/e2e/online/07_online_unmute_button.cy.js:12 | cypress |  |
| owncast-browser-tests | a jest test that no command of the package runs | test/automated/browser/bot-share-search-scrapers.test.js:3 |  |  |
|  |  | test/automated/activitypub/test-federation.sh | shell |  |
|  |  | test/automated/activitypub/test-chat-sanitization.sh | shell |  |
|  |  | test/automated/activitypub/test-follower-validation.sh | shell |  |
|  |  | test/automated/activitypub/test-featured-streams.sh | shell |  |
|  |  | test/automated/activitypub/test-fediverse-otp.sh | shell |  |
|  |  | test/automated/activitypub/test-indieauth.sh | shell |  |
|  |  | test/automated/activitypub/test-following.sh | shell |  |
|  |  | test/automated/upgrades/run.sh | shell |  |

## 10. Routes and their callers

| module | method | path | from | what | caller | handler | sent_at |
| --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/owncast/owncast | GET | /api/status | owncast-web |  | web/services/status-service.ts:12 | webserver/handlers/status.go::GetStatus |  |
| github.com/owncast/owncast | GET | /api/config | owncast-web |  | web/services/client-config-service.ts:12 | webserver/handlers/config.go::GetWebConfig |  |
| github.com/owncast/owncast | GET | /api/config | owncast-web |  | web/pages/admin/help.tsx:95 | webserver/handlers/config.go::GetWebConfig |  |
| github.com/owncast/owncast | GET | /api/chat | owncast-web |  | web/services/chat-service.ts:23 | webserver/handlers/chat.go::GetChatMessages |  |
| github.com/owncast/owncast | POST | /api/chat/register | owncast-web |  | web/services/chat-service.ts:40 | webserver/handlers/chat.go::RegisterAnonymousChatUser |  |
| github.com/owncast/owncast | POST | /api/chat/messagevisibility | owncast-web |  | web/services/moderation-service.ts:18 | webserver/handlers/admin/chat.go::UpdateMessageVisibility |  |
| github.com/owncast/owncast | POST | /api/chat/users/setenabled | owncast-web |  | web/services/moderation-service.ts:34 | webserver/handlers/admin/chat.go::UpdateUserEnabled |  |
| github.com/owncast/owncast | GET | /api/moderation/chat/user/{userId} | owncast-web |  | web/components/chat/ChatModerationDetailsModal/ChatModerationDetailsModal.tsx:104 | webserver/handlers/moderation/moderation.go::GetUserDetails |  |
| github.com/owncast/owncast | GET | /api/emoji | owncast-web |  | web/components/chat/ChatTextField/ChatTextField.tsx:253 | webserver/handlers/emoji.go::GetCustomEmojiList |  |
| github.com/owncast/owncast | GET | /api/emoji | owncast-web |  | web/pages/admin/chat/emojis.tsx:53 | webserver/handlers/emoji.go::GetCustomEmojiList |  |
| github.com/owncast/owncast | GET | /api/video/variants | owncast-web |  | web/services/video-settings-service.ts:25 | webserver/handlers/video.go::GetVideoStreamOutputVariants |  |
| github.com/owncast/owncast | GET | /api/ping | owncast-web |  | web/components/video/viewer-ping.ts:6 | webserver/handlers/ping.go::Ping |  |
| github.com/owncast/owncast | POST | /api/metrics/cmcd | owncast-web |  | web/components/video/metrics/playback.js:313 | webserver/handlers/cmcdCollector.go::ReportCmcd |  |
| github.com/owncast/owncast | POST | /api/notifications/register | owncast-web |  | web/services/notifications-service.ts:13 | webserver/handlers/notifications.go::RegisterForLiveNotifications |  |
| github.com/owncast/owncast | POST | /api/remotefollow | owncast-web |  | web/components/modals/FollowModal/FollowForm.tsx:46 | webserver/handlers/remoteFollow.go::RemoteFollow |  |
| github.com/owncast/owncast | GET | /api/followers | owncast-web |  | web/components/ui/followers/FollowerCollection/FollowerCollection.tsx:28 | webserver/handlers/followers.go::GetFollowers |  |
| github.com/owncast/owncast | GET | /api/federation/servers | owncast-web |  | web/hooks/useFederatedServers.tsx:81 | webserver/handlers/admin/federatedservers.go::GetFederatedServers |  |
| github.com/owncast/owncast | POST | /api/auth/indieauth | owncast-web |  | web/components/modals/IndieAuthModal/IndieAuthModal.tsx:86 | webserver/handlers/auth/indieauth/client.go::StartAuthFlow |  |
| github.com/owncast/owncast | POST | /api/auth/fediverse | owncast-web |  | web/components/modals/FediAuthModal/FediAuthModal.tsx:128 | webserver/handlers/auth/fediverse/fediverse.go::RegisterFediverseOTPRequest | web/components/modals/FediAuthModal/FediAuthModal.tsx:76 |
| github.com/owncast/owncast | POST | /api/auth/fediverse/verify | owncast-web |  | web/components/modals/FediAuthModal/FediAuthModal.tsx:105 | webserver/handlers/auth/fediverse/fediverse.go::VerifyFediverseOTPRequest | web/components/modals/FediAuthModal/FediAuthModal.tsx:76 |
| github.com/owncast/owncast | GET | /api/auth/provider/indieauth | owncast-web | link relation that other sites follow | web/components/layouts/Main/Main.tsx:67 | webserver/handlers/auth/indieauth/server.go::HandleAuthEndpointGet |  |
| github.com/owncast/owncast | GET | /ws | owncast-web |  | web/services/websocket-service.ts:57 | webserver/handlers/handlers.go::HandleWebsocketConnection |  |
| github.com/owncast/owncast | GET | /hls/* | owncast-web |  | web/components/ui/Content/Content.tsx:274 | webserver/handlers/hls.go::HandleHLSRequest |  |
| github.com/owncast/owncast | GET | /hls/* | owncast-web |  | web/pages/embed/video/index.tsx:82 | webserver/handlers/hls.go::HandleHLSRequest |  |
| github.com/owncast/owncast | GET | /customjavascript | owncast-web |  | web/components/layouts/Main/Main.tsx:103 | webserver/handlers/customJavascript.go::ServeCustomJavascript |  |
| github.com/owncast/owncast | GET | /thumbnail.jpg | owncast-web |  | web/components/video/OwncastPlayer/OwncastPlayer.tsx:418 | webserver/handlers/images.go::GetThumbnail |  |
| github.com/owncast/owncast | GET | /logo | owncast-web |  | web/components/ui/Header/Header.tsx:53 | webserver/handlers/logo.go::GetLogo |  |
| github.com/owncast/owncast | GET | /logo | owncast-web |  | web/components/ui/Content/DesktopContent.tsx:125 | webserver/handlers/logo.go::GetLogo |  |
| github.com/owncast/owncast | GET | /logo/external | owncast-web |  | web/public/serviceWorker.js:15 | webserver/handlers/logo.go::GetCompatibleLogo |  |
| github.com/owncast/owncast | GET | /favicon.ico | owncast-web |  | web/components/admin/MainLayout.tsx:422 | webserver/handlers/favicon.go::GetFavicon |  |
| github.com/owncast/owncast | GET | /api/admin/status | owncast-web |  | web/utils/server-status-context.tsx:128 | webserver/handlers/admin/status.go::Status | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/serverconfig | owncast-web |  | web/utils/server-status-context.tsx:148 | webserver/handlers/admin/serverConfig.go::GetServerConfig | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/viewersOverTime | owncast-web |  | web/pages/admin/viewer-info.tsx:59 | webserver/handlers/admin/viewers.go::GetViewersOverTime | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/viewers/playback | owncast-web |  | web/pages/admin/viewer-info.tsx:69 | webserver/handlers/admin/viewers.go::GetPlaybackClients | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/hardwarestats | owncast-web |  | web/pages/admin/hardware-info.tsx:37 | webserver/handlers/admin/hardware.go::GetHardwareStats | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/chat/clients | owncast-web |  | web/pages/admin/users.tsx:111 | webserver/handlers/admin/connectedClients.go::GetConnectedChatClients | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/chat/messages | owncast-web |  | web/pages/admin/chat/messages.tsx:71 | webserver/handlers/admin/chat.go::GetChatMessages | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/chat/messagevisibility | owncast-web |  | web/pages/admin/chat/messages.tsx:118 | webserver/handlers/admin/chat.go::UpdateMessageVisibility | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/chat/messagevisibility | owncast-web |  | web/components/admin/MessageVisiblityToggle.tsx:66 | webserver/handlers/admin/chat.go::UpdateMessageVisibility | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/chat/users/setenabled | owncast-web |  | web/components/admin/BanUserButton.tsx:40 | webserver/handlers/admin/chat.go::UpdateUserEnabled | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/chat/users/setenabled | owncast-web | the same call sends one of three addresses | web/components/admin/UserActionsDropdown.tsx:32 | webserver/handlers/admin/chat.go::UpdateUserEnabled | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/chat/users/setmoderator | owncast-web |  | web/components/admin/UserActionsDropdown.tsx:32 | webserver/handlers/admin/chat.go::UpdateUserModerator | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/users/delete | owncast-web |  | web/components/admin/UserActionsDropdown.tsx:107 | webserver/handlers/admin/users.go::DeleteUser | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/chat/users/setmoderator | owncast-web |  | web/components/admin/ModeratorUserButton.tsx:41 | webserver/handlers/admin/chat.go::UpdateUserModerator | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/chat/users/disabled | owncast-web |  | web/pages/admin/users.tsx:102 | webserver/handlers/admin/chat.go::GetDisabledUsers | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/chat/users/moderators | owncast-web |  | web/pages/admin/users.tsx:96 | webserver/handlers/admin/chat.go::GetModerators | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/users | owncast-web |  | web/pages/admin/users.tsx:79 | webserver/handlers/admin/users.go::GetUsers | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/chat/users/ipbans | owncast-web |  | web/pages/admin/users.tsx:117 | webserver/handlers/admin/chat.go::GetIPAddressBans | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/chat/users/ipbans/remove | owncast-web |  | web/components/admin/BannedIPsTable.tsx:21 | webserver/handlers/admin/chat.go::UnBanIPAddress | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/logs | owncast-web |  | web/pages/admin/logs.tsx:15 | webserver/handlers/admin/logs.go::GetLogs | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/logs/warnings | owncast-web |  | web/pages/admin/index.tsx:54 | webserver/handlers/admin/logs.go::GetWarnings | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/logs/warnings | owncast-web |  | web/pages/admin/help.tsx:100 | webserver/handlers/admin/logs.go::GetWarnings | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/followers | owncast-web |  | web/pages/admin/federation/followers.tsx:81 | webserver/handlers/followers.go::GetFollowers | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/followers/pending | owncast-web |  | web/pages/admin/federation/followers.tsx:92 | webserver/handlers/admin/followers.go::GetPendingFollowRequests | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/followers/blocked | owncast-web |  | web/pages/admin/federation/followers.tsx:100 | webserver/handlers/admin/followers.go::GetBlockedAndRejectedFollowers | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/followers/approve | owncast-web |  | web/pages/admin/federation/followers.tsx:147 | webserver/handlers/admin/followers.go::ApproveFollower | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/followers/approve | owncast-web |  | web/pages/admin/federation/followers.tsx:165 | webserver/handlers/admin/followers.go::ApproveFollower | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/followers/remove | owncast-web |  | web/pages/admin/federation/followers.tsx:184 | webserver/handlers/admin/followers.go::RemoveFollower | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/followers/directory | owncast-web |  | web/hooks/useDirectoryFollowers.tsx:42 | webserver/handlers/admin/followers.go::GetDirectoryFollowers |  |
| github.com/owncast/owncast | POST | /api/admin/followers/remove | owncast-web |  | web/hooks/useDirectoryFollowers.tsx:56 | webserver/handlers/admin/followers.go::RemoveFollower |  |
| github.com/owncast/owncast | POST | /api/admin/followers/approve | owncast-web |  | web/hooks/useDirectoryFollowers.tsx:72 | webserver/handlers/admin/followers.go::ApproveFollower |  |
| github.com/owncast/owncast | GET | /api/admin/federation/feature-requests | owncast-web |  | web/hooks/useFeatureRequests.tsx:43 | webserver/handlers/admin/federatedservers.go::GetFeatureRequests |  |
| github.com/owncast/owncast | GET | /api/admin/federation/feature-requests | owncast-web |  | web/hooks/useFeatureRequests.tsx:114 | webserver/handlers/admin/federatedservers.go::GetFeatureRequests |  |
| github.com/owncast/owncast | POST | /api/admin/followers/approve | owncast-web |  | web/hooks/useFeatureRequests.tsx:57 | webserver/handlers/admin/followers.go::ApproveFollower |  |
| github.com/owncast/owncast | GET | /api/admin/federation/servers | owncast-web |  | web/hooks/useFederatedServers.tsx:80 | webserver/handlers/admin/federatedservers.go::GetAdminFederatedServers |  |
| github.com/owncast/owncast | POST | /api/admin/federation/servers | owncast-web |  | web/hooks/useFederatedServers.tsx:118 | webserver/handlers/admin/federatedservers.go::AddFederatedServer |  |
| github.com/owncast/owncast | DELETE | /api/admin/federation/servers/{id} | owncast-web |  | web/hooks/useFederatedServers.tsx:138 | webserver/handlers/admin/federatedservers.go::RemoveFederatedServer |  |
| github.com/owncast/owncast | PUT | /api/admin/federation/servers/{id}/reorder | owncast-web |  | web/hooks/useFederatedServers.tsx:153 | webserver/handlers/admin/federatedservers.go::ReorderFederatedServer |  |
| github.com/owncast/owncast | GET | /api/admin/federation/actions | owncast-web |  | web/pages/admin/federation/actions.tsx:30 | webserver/handlers/admin/federation.go::GetFederatedActions | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/federation/send | owncast-web |  | web/components/admin/ComposeFederatedPost.tsx:36 | webserver/handlers/admin/federation.go::SendFederatedMessage | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/emoji/upload | owncast-web |  | web/pages/admin/chat/emojis.tsx:124 | webserver/handlers/admin/emoji.go::UploadCustomEmoji | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/emoji/delete | owncast-web |  | web/pages/admin/chat/emojis.tsx:75 | webserver/handlers/admin/emoji.go::DeleteCustomEmoji | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/socialplatforms | owncast-web |  | web/components/admin/config/general/EditSocialLinks.tsx:76 | webserver/handlers/config.go::GetAllSocialPlatforms | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/webhooks | owncast-web |  | web/pages/admin/webhooks.tsx:204 | webserver/handlers/admin/webhooks.go::GetWebhooks | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/webhooks/delete | owncast-web |  | web/pages/admin/webhooks.tsx:217 | webserver/handlers/admin/webhooks.go::DeleteWebhook | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/webhooks/create | owncast-web |  | web/pages/admin/webhooks.tsx:226 | webserver/handlers/admin/webhooks.go::CreateWebhook | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/accesstokens | owncast-web |  | web/pages/admin/access-tokens.tsx:157 | webserver/handlers/admin/externalAPIUsers.go::GetExternalAPIUsers | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/accesstokens/delete | owncast-web |  | web/pages/admin/access-tokens.tsx:169 | webserver/handlers/admin/externalAPIUsers.go::DeleteExternalAPIUser | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/accesstokens/create | owncast-web |  | web/pages/admin/access-tokens.tsx:181 | webserver/handlers/admin/externalAPIUsers.go::CreateExternalAPIUser | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/yp/reset | owncast-web |  | web/components/admin/ResetYP.tsx:33 | webserver/handlers/admin/yp.go::ResetYPRegistration | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/metrics/video | owncast-web |  | web/pages/admin/stream-health.tsx:68 | webserver/handlers/admin/video.go::GetVideoPlaybackMetrics | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/plugins | owncast-web |  | web/utils/plugins-context.tsx:39 | pluginhost/pluginhost.go::AdminHandler | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/plugins | owncast-web |  | web/pages/admin/plugins/configure.tsx:48 | pluginhost/pluginhost.go::AdminHandler | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/plugins | owncast-web |  | web/pages/admin/plugins.tsx:166 | pluginhost/pluginhost.go::handlePluginUpload |  |
| github.com/owncast/owncast | POST | /api/admin/plugins/{slug}/enable | owncast-web | enable or disable | web/pages/admin/plugins.tsx:136 | pluginhost/pluginhost.go::dispatchPluginAction | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/plugins/{slug}/enable | owncast-web |  | web/pages/admin/plugins.tsx:243 | pluginhost/pluginhost.go::dispatchPluginAction | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/plugins/{slug}/disable | owncast-web |  | web/pages/admin/plugins.tsx:262 | pluginhost/pluginhost.go::dispatchPluginAction | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/plugins/{slug}/reload | owncast-web |  | web/pages/admin/plugins.tsx:222 | pluginhost/pluginhost.go::dispatchPluginAction | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/plugins/{slug}/uninstall | owncast-web |  | web/pages/admin/plugins.tsx:201 | pluginhost/pluginhost.go::dispatchPluginAction | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/plugins/{slug}/instructions | owncast-web |  | web/components/admin/plugins/PluginDetail.tsx:120 | pluginhost/pluginhost.go::handlePluginAction | web/utils/apis.ts:240 |
| github.com/owncast/owncast | GET | /api/admin/plugins/{slug}/config | owncast-web |  | web/components/admin/plugins/PluginConfigForm.tsx:33 | pluginhost/pluginhost.go::handlePluginConfig | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/plugins/{slug}/config | owncast-web |  | web/components/admin/plugins/PluginConfigForm.tsx:52 | pluginhost/pluginhost.go::handlePluginConfig | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/plugins/{slug}/auth-settings | owncast-web |  | web/components/admin/plugins/AuthGateSettingsForm.tsx:27 | pluginhost/pluginhost.go::handleAuthGateSettings | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/plugins/{slug}/auth-settings | owncast-web |  | web/components/admin/plugins/AuthGateSettingsForm.tsx:46 | pluginhost/pluginhost.go::handleAuthGateSettings | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/admin/plugin-registry/list | owncast-web |  | web/pages/admin/plugins.tsx:80 | pluginhost/registry.go::handleRegistryList | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/plugin-registry/install | owncast-web |  | web/pages/admin/plugins.tsx:276 | pluginhost/registry.go::handleRegistryInstall | web/utils/apis.ts:197 |
| github.com/owncast/owncast | GET | /api/plugins/{slug}/icon | owncast-web |  | web/components/admin/plugins/PluginIcon.tsx:43 | pluginhost/pluginhost.go::AdminHandler |  |
| github.com/owncast/owncast | POST | /api/admin/config/streamkeys | owncast-web |  | web/components/admin/config/server/StreamKeys.tsx:27 | webserver/handlers/admin/config.go::SetStreamKeys | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/config/favicon | owncast-web |  | web/components/admin/EditFavicon.tsx:107 | webserver/handlers/admin/config.go::SetFavicon | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | DELETE | /api/admin/config/favicon | owncast-web |  | web/components/admin/EditFavicon.tsx:134 | webserver/handlers/admin/config.go::ResetFavicon | web/utils/apis.ts:197 |
| github.com/owncast/owncast | POST | /api/admin/config/logo | owncast-web |  | web/components/admin/EditLogo.tsx:109 | webserver/handlers/admin/config.go::SetLogo | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/pagecontent | owncast-web |  | web/components/admin/config/general/EditPageContent.tsx:60 | webserver/handlers/admin/config.go::SetExtraPageContent | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/streamtitle | owncast-web |  | web/components/admin/MainLayout.tsx:465 | webserver/handlers/admin/config.go::SetStreamTitle | web/components/admin/TextFieldWithSubmit.tsx:96 |
| github.com/owncast/owncast | POST | /api/admin/config/name | owncast-web |  | web/components/admin/config/general/EditInstanceDetails.tsx:203 | webserver/handlers/admin/config.go::SetServerName | web/components/admin/TextFieldWithSubmit.tsx:96 |
| github.com/owncast/owncast | POST | /api/admin/config/serversummary | owncast-web |  | web/components/admin/config/general/EditInstanceDetails.tsx:221 | webserver/handlers/admin/config.go::SetServerSummary | web/components/admin/TextFieldWithSubmit.tsx:96 |
| github.com/owncast/owncast | POST | /api/admin/config/offlinemessage | owncast-web |  | web/components/admin/config/general/EditInstanceDetails.tsx:150 | webserver/handlers/admin/config.go::SetCustomOfflineMessage | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/welcomemessage | owncast-web |  | web/pages/admin/config-chat.tsx:207 | webserver/handlers/admin/config.go::SetServerWelcomeMessage | web/components/admin/TextFieldWithSubmit.tsx:96 |
| github.com/owncast/owncast | POST | /api/admin/config/chat/disable | owncast-web |  | web/pages/admin/config-chat.tsx:194 | webserver/handlers/admin/config.go::SetChatDisabled | web/components/admin/ToggleSwitch.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/chat/joinmessagesenabled | owncast-web |  | web/pages/admin/config-chat.tsx:201 | webserver/handlers/admin/config.go::SetChatJoinMessagesEnabled | web/components/admin/ToggleSwitch.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/chat/forbiddenusernames | owncast-web |  | web/pages/admin/config-chat.tsx:91 | webserver/handlers/admin/config.go::SetForbiddenUsernameList | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/chat/suggestedusernames | owncast-web |  | web/pages/admin/config-chat.tsx:128 | webserver/handlers/admin/config.go::SetSuggestedUsernameList | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/chat/spamprotectionenabled | owncast-web |  | web/pages/admin/config-chat.tsx:244 | webserver/handlers/admin/config.go::SetChatSpamProtectionEnabled | web/components/admin/ToggleSwitch.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/chat/establishedusermode | owncast-web |  | web/pages/admin/config-chat.tsx:250 | webserver/handlers/admin/chat.go::SetEnableEstablishedChatUserMode | web/components/admin/ToggleSwitch.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/chat/slurfilterenabled | owncast-web |  | web/pages/admin/config-chat.tsx:256 | webserver/handlers/admin/config.go::SetChatSlurFilterEnabled | web/components/admin/ToggleSwitch.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/chat/requireauthentication | owncast-web |  | web/pages/admin/config-chat.tsx:262 | webserver/handlers/admin/config.go::SetChatRequireAuthentication | web/components/admin/ToggleSwitch.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/video/codec | owncast-web |  | web/components/admin/CodecSelector.tsx:57 | webserver/handlers/admin/config.go::SetVideoCodec | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/video/streamlatencylevel | owncast-web |  | web/components/admin/VideoLatency.tsx:79 | webserver/handlers/admin/config.go::SetStreamLatencyLevel | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/video/streamoutputvariants | owncast-web |  | web/components/admin/CurrentVariantsTable.tsx:79 | webserver/handlers/admin/config.go::SetStreamOutputVariants | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/autoplay | owncast-web |  | web/components/admin/AutoplaySelector.tsx:89 | webserver/handlers/admin/config.go::SetAutoplay | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/appearance | owncast-web |  | web/components/admin/config/general/AppearanceConfig.tsx:217 | webserver/handlers/admin/appearance.go::SetCustomColorVariableValues | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/appearance | owncast-web |  | web/components/admin/config/general/AppearanceConfig.tsx:240 | webserver/handlers/admin/appearance.go::SetCustomColorVariableValues | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/tags | owncast-web |  | web/components/admin/config/general/EditInstanceTags.tsx:59 | webserver/handlers/admin/config.go::SetTags | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/adminpass | owncast-web |  | web/components/admin/EditInstanceDetails2.tsx:88 | webserver/handlers/admin/config.go::SetAdminPassword | web/components/admin/TextFieldWithSubmit.tsx:96 |
| github.com/owncast/owncast | POST | /api/admin/config/ffmpegpath | owncast-web |  | web/components/admin/EditInstanceDetails2.tsx:98 | webserver/handlers/admin/config.go::SetFfmpegPath | web/components/admin/TextFieldWithSubmit.tsx:96 |
| github.com/owncast/owncast | POST | /api/admin/config/webserverport | owncast-web |  | web/components/admin/EditInstanceDetails2.tsx:106 | webserver/handlers/admin/config.go::SetWebServerPort | web/components/admin/TextFieldWithSubmit.tsx:96 |
| github.com/owncast/owncast | POST | /api/admin/config/rtmpserverport | owncast-web |  | web/components/admin/EditInstanceDetails2.tsx:115 | webserver/handlers/admin/config.go::SetRTMPServerPort | web/components/admin/TextFieldWithSubmit.tsx:96 |
| github.com/owncast/owncast | POST | /api/admin/config/rtmpserverbindaddress | owncast-web |  | web/components/admin/EditInstanceDetails2.tsx:124 | webserver/handlers/admin/config.go::SetRTMPServerBindAddress | web/components/admin/TextFieldWithSubmit.tsx:96 |
| github.com/owncast/owncast | POST | /api/admin/config/sockethostoverride | owncast-web |  | web/components/admin/EditInstanceDetails2.tsx:139 | webserver/handlers/admin/config.go::SetSocketHostOverride | web/components/admin/TextFieldWithSubmit.tsx:96 |
| github.com/owncast/owncast | POST | /api/admin/config/videoservingendpoint | owncast-web |  | web/components/admin/EditInstanceDetails2.tsx:148 | webserver/handlers/admin/config.go::SetVideoServingEndpoint | web/components/admin/TextFieldWithSubmit.tsx:96 |
| github.com/owncast/owncast | POST | /api/admin/config/nsfw | owncast-web |  | web/components/admin/config/general/EditInstanceDetails.tsx:319 | webserver/handlers/admin/config.go::SetNSFW | web/components/admin/ToggleSwitch.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/nsfw | owncast-web |  | web/pages/admin/config-federation.tsx:352 | webserver/handlers/admin/config.go::SetNSFW | web/components/admin/ToggleSwitch.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/directoryenabled | owncast-web |  | web/components/admin/config/general/EditInstanceDetails.tsx:311 | webserver/handlers/admin/config.go::SetDirectoryEnabled | web/components/admin/ToggleSwitch.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/directoryenabled | owncast-web |  | web/components/admin/config/general/EditInstanceDetails.tsx:141 | webserver/handlers/admin/config.go::SetDirectoryEnabled | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/socialhandles | owncast-web |  | web/components/admin/config/general/EditSocialLinks.tsx:153 | webserver/handlers/admin/config.go::SetSocialHandles | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/s3 | owncast-web |  | web/components/admin/config/server/EditStorage.tsx:126 | webserver/handlers/admin/config.go::SetS3Configuration | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/serverurl | owncast-web |  | web/components/admin/config/general/EditInstanceDetails.tsx:211 | webserver/handlers/admin/config.go::SetServerURL | web/components/admin/TextFieldWithSubmit.tsx:96 |
| github.com/owncast/owncast | POST | /api/admin/config/serverurl | owncast-web |  | web/pages/admin/config-federation.tsx:294 | webserver/handlers/admin/config.go::SetServerURL | web/components/admin/TextFieldWithSubmit.tsx:96 |
| github.com/owncast/owncast | POST | /api/admin/config/serverurl | owncast-web |  | web/pages/admin/config-notify.tsx:66 | webserver/handlers/admin/config.go::SetServerURL | web/components/admin/TextFieldWithSubmit.tsx:96 |
| github.com/owncast/owncast | POST | /api/admin/config/externalactions | owncast-web |  | web/pages/admin/actions.tsx:254 | webserver/handlers/admin/config.go::SetExternalActions | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/customstyles | owncast-web |  | web/components/admin/EditCustomStyles.tsx:50 | webserver/handlers/admin/config.go::SetCustomStyles | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/customjavascript | owncast-web |  | web/components/admin/EditCustomJavascript.tsx:49 | webserver/handlers/admin/config.go::SetCustomJavascript | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/hideviewercount | owncast-web |  | web/components/admin/config/general/EditInstanceDetails.tsx:278 | webserver/handlers/admin/config.go::SetHideViewerCount | web/components/admin/ToggleSwitch.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/disablesearchindexing | owncast-web |  | web/components/admin/config/general/EditInstanceDetails.tsx:286 | webserver/handlers/admin/config.go::SetDisableSearchIndexing | web/components/admin/ToggleSwitch.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/federation/enable | owncast-web |  | web/pages/admin/config-federation.tsx:138 | webserver/handlers/admin/federation.go::SetFederationEnabled | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/federation/enable | owncast-web |  | web/pages/admin/config-federation.tsx:339 | webserver/handlers/admin/federation.go::SetFederationEnabled | web/components/admin/ToggleSwitch.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/federation/private | owncast-web |  | web/pages/admin/config-federation.tsx:345 | webserver/handlers/admin/federation.go::SetFederationActivityPrivate | web/components/admin/ToggleSwitch.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/federation/showengagement | owncast-web |  | web/pages/admin/config-federation.tsx:377 | webserver/handlers/admin/federation.go::SetFederationShowEngagement | web/components/admin/ToggleSwitch.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/federation/enablequotes | owncast-web |  | web/pages/admin/config-federation.tsx:383 | webserver/handlers/admin/federation.go::SetFederationEnableQuotes | web/components/admin/ToggleSwitch.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/federation/hidefollowers | owncast-web |  | web/pages/admin/config-federation.tsx:389 | webserver/handlers/admin/federation.go::SetFederationHideFollowersTab | web/components/admin/ToggleSwitch.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/federation/username | owncast-web |  | web/pages/admin/config-federation.tsx:360 | webserver/handlers/admin/federation.go::SetFederationUsername | web/components/admin/TextFieldWithSubmit.tsx:96 |
| github.com/owncast/owncast | POST | /api/admin/config/federation/livemessage | owncast-web |  | web/pages/admin/config-federation.tsx:368 | webserver/handlers/admin/federation.go::SetFederationGoLiveMessage | web/components/admin/TextFieldWithSubmit.tsx:96 |
| github.com/owncast/owncast | POST | /api/admin/config/federation/blockdomains | owncast-web |  | web/pages/admin/config-federation.tsx:219 | webserver/handlers/admin/federation.go::SetFederationBlockDomains | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/notifications/discord | owncast-web |  | web/components/admin/notification/discord.tsx:74 | webserver/handlers/admin/notifications.go::SetDiscordNotificationConfiguration | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | POST | /api/admin/config/notifications/browser | owncast-web |  | web/components/admin/notification/browser.tsx:74 | webserver/handlers/admin/notifications.go::SetBrowserNotificationConfiguration | web/utils/config-constants.tsx:66 |
| github.com/owncast/owncast | PUT | /{variant}/{file} | github.com/owncast/owncast | sent by the ffmpeg child process | services/transcoder/transcoder.go:288 | services/transcoder/fileWriterReceiverService.go::uploadHandler |  |
| github.com/owncast/owncast | GET | /hls/* | github.com/owncast/owncast | redirect of a media player | webserver/handlers/index.go:32 | webserver/handlers/hls.go::HandleHLSRequest |  |
| github.com/owncast/owncast | GET | /plugins/* | github.com/owncast/owncast | redirect to the sign-in page of a gate plugin | pluginhost/authgate.go:305 | services/plugins/server.go::ServeHTTP |  |
| github.com/owncast/owncast | POST | /api/chat/register | test |  | test/fakeChat.js:26 | webserver/handlers/chat.go::RegisterAnonymousChatUser |  |
| github.com/owncast/owncast | POST | /api/chat/register | test/automated/api |  | test/automated/api/lib/chat.js:7 | webserver/handlers/chat.go::RegisterAnonymousChatUser |  |
| github.com/owncast/owncast | GET | /api/status |  |  | test/automated/tools.sh:76 | webserver/handlers/status.go::GetStatus |  |
| github.com/owncast/owncast | GET | /hls/* | owncast-load-tests |  | test/load/hls.yaml:13 | webserver/handlers/hls.go::HandleHLSRequest |  |

## 11. Calls to external services

| method | path | to | what | caller |
| --- | --- | --- | --- | --- |
|  |  | ffmpeg | child process that turns the inbound stream into HLS | services/transcoder/transcoder.go:160 |
|  |  | ffmpeg | child process that makes the thumbnail | services/transcoder/thumbnailGenerator.go:109 |
|  |  | ffmpeg | child process that makes the animated preview | services/transcoder/thumbnailGenerator.go:137 |
|  |  | aws.s3 | PutObject of a segment or playlist, up to five attempts | services/storage/s3Storage.go:194 |
|  |  | aws.s3 | DeleteObjects of old segments | services/storage/s3Storage.go:296 |
|  |  | aws.s3 | ListObjectsV2 of the stored segments | services/storage/s3Storage.go:312 |
| POST |  | Fediverse servers (ActivityPub) | signed activity to an inbox, retried from the queue | services/activitypub/workerpool/outbound.go:352 |
| GET |  | Fediverse servers (ActivityPub) | signed lookup of an actor, a key or an object | services/activitypub/resolvers/resolve.go:79 |
| GET | /.well-known/webfinger | Fediverse servers (ActivityPub) | links of an account | services/activitypub/webfinger/webfinger.go:62 |
| GET | /.well-known/nodeinfo | Other Owncast servers | address of the server's NodeInfo | services/activitypub/utils/nodeinfo.go:81 |
| GET |  | Other Owncast servers | NodeInfo of the server | services/activitypub/utils/nodeinfo.go:126 |
| POST | /api/ping | Owncast Directory | announcement of the live server | yp/yp.go:153 |
| GET | /api/plugins | Owncast Directory | plugin catalog | pluginhost/registry.go:81 |
| GET | /api/plugins/{slug} | Owncast Directory | versions of one plugin | pluginhost/registry.go:203 |
| GET |  | Owncast Directory | download of a plugin package, at the address the catalog gives | pluginhost/registry.go:237 |
| POST |  | discord | message to the configured channel webhook | notifications/discord/discord.go:55 |
| POST |  | Web push service | push notification signed with the server's VAPID keys | notifications/browser/browser.go:81 |
|  |  | Web push service | subscription of the browser | web/services/notifications-service.ts:35 |
| POST |  | IndieAuth provider | exchange of the authorization code | auth/indieauth/client.go:84 |
| POST |  | Webhook receiver | signed event | services/webhooks/workerpool.go:139 |
| GET | /repos/owncast/owncast/releases/latest | github | latest release, from the browser | web/utils/apis.ts:275 |
| GET | /news/index.json | Owncast website | news feed, from the browser | web/components/admin/NewsFeed.tsx:62 |
|  |  |  | a plugin with the network permission reaches the hosts its manifest allows, through the sandbox | services/plugins/manager.go:1804 |
|  |  | browserstack | screenshot jobs | test/automated/screenshots/index.js:129 |
| GET | /repos/owncast/owncast/releases/latest | github | release to upgrade from | test/automated/upgrades/run.sh:177 |
|  |  | github | clone of the plugin SDK | test/automated/plugins/run.sh:61 |
|  |  | github | clone of the plugin SDK | test/automated/auth/run.sh:47 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| sqlite/datastore | sqlite table: one row per setting, the value encoded as gob; cached in memory | persistence/migrations/00001_init.sql:28 | entità | services/datastore/datastore.go::Save, services/datastore/datastore.go::Delete, services/datastore/datastore.go::Reset | services/datastore/datastore.go::Get, services/datastore/datastore.go::WarmCache | `{"writes": ["persistence/configrepository/sqlconfigrepository.go::SqlConfigRepository", "pluginhost/pluginkv.go::Set", "pluginhost/pluginhost.go::configEnabledStore"], "reads": ["persistence/configrepository/sqlconfigrepository.go::SqlConfigRepository", "pluginhost/pluginkv.go::Get"]}` |
| sqlite/users | sqlite table | persistence/migrations/00001_init.sql:42, persistence/migrations/00007_user_disabled_reason.sql | entità | persistence/userrepository/userrepository.go::create, persistence/userrepository/userrepository.go::ChangeUsername, persistence/userrepository/userrepository.go::ChangeUserColor, persistence/userrepository/userrepository.go::SetEnabled, persistence/userrepository/userrepository.go::SetUserAsAuthenticated, persistence/userrepository/userrepository.go::setScopesOnUser, persistence/userrepository/userrepository.go::InsertExternalAPIUser, persistence/userrepository/userrepository.go::DeleteExternalAPIUser, persistence/userrepository/userrepository.go::SetExternalAPIUserAccessTokenAsUsed, persistence/userrepository/userrepository.go::DeleteUser | persistence/userrepository/userrepository.go::GetUserByToken, persistence/userrepository/userrepository.go::GetUserByID, persistence/userrepository/userrepository.go::GetUsers, persistence/userrepository/userrepository.go::GetUsersPaginated, persistence/userrepository/userrepository.go::GetDisabledUsers, persistence/userrepository/userrepository.go::GetModeratorUsers, persistence/userrepository/userrepository.go::IsDisplayNameAvailable, persistence/userrepository/userrepository.go::GetUsersCount, persistence/userrepository/userrepository.go::GetExternalAPIUserForAccessTokenAndScope |  |
| sqlite/user_access_tokens | sqlite table | persistence/migrations/00001_init.sql:60 | entità | persistence/userrepository/userrepository.go::addAccessTokenForUser, persistence/userrepository/userrepository.go::SetAccessTokenToOwner, persistence/userrepository/userrepository.go::DeleteUser | persistence/userrepository/userrepository.go::GetUserByToken, persistence/userrepository/userrepository.go::GetExternalAPIUser, persistence/userrepository/userrepository.go::GetIntegrationNameForAccessToken |  |
| sqlite/messages | sqlite table, emptied of rows older than two hours | persistence/migrations/00001_init.sql:117 | entità | persistence/chatmessagerepository/chatmessagerepository.go::SaveEvent, persistence/chatmessagerepository/chatmessagerepository.go::SetMessageVisibilityForMessageIDs, services/chat/pruner.go::runPruner, persistence/userrepository/userrepository.go::DeleteUser | persistence/chatmessagerepository/chatmessagerepository.go::GetChatHistory, persistence/chatmessagerepository/chatmessagerepository.go::GetChatModerationHistory, persistence/chatmessagerepository/chatmessagerepository.go::GetMessagesFromUser, persistence/chatmessagerepository/chatmessagerepository.go::GetMessageIdsForUserID, persistence/chatmessagerepository/chatmessagerepository.go::GetMessagesCount |  |
| sqlite/auth | sqlite table | persistence/migrations/00001_init.sql:138, persistence/migrations/00004_linked_identities.sql | entità | persistence/userrepository/userrepository.go::AddAuth, persistence/userrepository/userrepository.go::DeleteUser | persistence/userrepository/userrepository.go::GetUserByAuth, persistence/userrepository/userrepository.go::GetUserByPluginAuth, persistence/userrepository/userrepository.go::UserRegisteredByPlugin, persistence/userrepository/userrepository.go::attachAuthProviders |  |
| sqlite/ip_bans | sqlite table | persistence/migrations/00001_init.sql:148 | entità | persistence/authrepository/bans.go::BanIPAddress, persistence/authrepository/bans.go::RemoveIPAddressBan | persistence/authrepository/bans.go::IsIPAddressBanned, persistence/authrepository/bans.go::GetIPAddressBans |  |
| sqlite/webhooks | sqlite table | persistence/migrations/00001_init.sql:34, persistence/migrations/00005_add_secret_to_webhooks.sql | entità | persistence/webhookrepository/webhookrepository.go::InsertWebhook, persistence/webhookrepository/webhookrepository.go::DeleteWebhook, persistence/webhookrepository/webhookrepository.go::SetWebhookAsUsed | persistence/webhookrepository/webhookrepository.go::GetWebhooksForEvent, persistence/webhookrepository/webhookrepository.go::GetWebhooks, persistence/webhookrepository/webhookrepository.go::GetWebhookSecretByID |  |
| sqlite/notifications | sqlite table | persistence/migrations/00001_init.sql:109 | entità | persistence/notificationsrepository/notificationsrepository.go::AddNotification, persistence/notificationsrepository/notificationsrepository.go::RemoveNotificationForChannel | persistence/notificationsrepository/notificationsrepository.go::GetNotificationDestinationsForChannel |  |
| sqlite/ap_followers | sqlite table | persistence/migrations/00001_init.sql:67, persistence/migrations/00003_directory_follower.sql | entità | services/activitypub/persistence/followersrepository/followersrepository.go::AddTx, services/activitypub/persistence/followersrepository/followersrepository.go::ApprovePreviousRequestTx, services/activitypub/persistence/followersrepository/followersrepository.go::BlockOrRejectTx, services/activitypub/persistence/followersrepository/followersrepository.go::Update, services/activitypub/persistence/followersrepository/followersrepository.go::Remove, services/activitypub/persistence/followersrepository/followersrepository.go::RemoveByIRITx, services/activitypub/persistence/followersrepository/followersrepository.go::UpdateFollowerValidationSuccess, services/activitypub/persistence/followersrepository/followersrepository.go::UpdateFollowerValidationFailure | services/activitypub/persistence/followersrepository/followersrepository.go::GetFollowers, services/activitypub/persistence/followersrepository/followersrepository.go::GetByIRI, services/activitypub/persistence/followersrepository/followersrepository.go::GetUniqueDeliveryInboxes, services/activitypub/persistence/followersrepository/followersrepository.go::GetUniqueDirectoryDeliveryInboxes, services/activitypub/persistence/followersrepository/followersrepository.go::GetPendingFollowRequests, services/activitypub/persistence/followersrepository/followersrepository.go::GetPendingFeaturedFollowRequests, services/activitypub/persistence/followersrepository/followersrepository.go::GetFollowersToValidate |  |
| sqlite/ap_outbox | sqlite table | persistence/migrations/00001_init.sql:87 | entità | services/activitypub/persistence/persistence.go::AddToOutbox | services/activitypub/persistence/persistence.go::GetOutbox, services/activitypub/persistence/persistence.go::GetObjectByIRI, services/activitypub/persistence/persistence.go::GetNoteByIRI, services/activitypub/persistence/persistence.go::GetLocalPostCount |  |
| sqlite/ap_accepted_activities | sqlite table | persistence/migrations/00001_init.sql:100 | entità | services/activitypub/persistence/persistence.go::SaveInboundFediverseActivity | services/activitypub/persistence/persistence.go::GetInboundActivities, services/activitypub/persistence/persistence.go::HasPreviouslyHandledInboundActivity |  |
| sqlite/ap_delivery_queue | sqlite table used as a durable queue | persistence/migrations/00006_activitypub_delivery_queue.sql:3 | coda | services/activitypub/workerpool/outbound.go::queue, services/activitypub/workerpool/outbound.go::deliver, services/activitypub/workerpool/outbound.go::complete, services/activitypub/workerpool/outbound.go::deferDelivery, services/activitypub/workerpool/outbound.go::fail, services/activitypub/workerpool/outbound.go::releaseSuperseded | services/activitypub/workerpool/outbound.go::fillWorkers |  |
| sqlite/federated_servers | sqlite table | persistence/migrations/00002_featured_streams.sql:10, persistence/migrations/00008_federated_server_priority.sql | entità | persistence/federatedserversrepository/sqlfederatedserversrepository.go::AddFederatedServer, persistence/federatedserversrepository/sqlfederatedserversrepository.go::UpdateServerStatus, persistence/federatedserversrepository/sqlfederatedserversrepository.go::UpdateFollowStatus, persistence/federatedserversrepository/sqlfederatedserversrepository.go::UpdateServerMetadata, persistence/federatedserversrepository/sqlfederatedserversrepository.go::RemoveFederatedServer, persistence/federatedserversrepository/sqlfederatedserversrepository.go::AssignNextPriority, persistence/federatedserversrepository/sqlfederatedserversrepository.go::ReorderFederatedServer, services/activitypub/outbox/follow.go::SendFollowToAccountURI | persistence/federatedserversrepository/sqlfederatedserversrepository.go::GetFederatedServers, persistence/federatedserversrepository/sqlfederatedserversrepository.go::GetFederatedServer |  |
| files/data/hls | folder of playlists and segments | config/constants.go:43 | filesystem | services/transcoder/fileWriterReceiverService.go::uploadHandler, services/stream/offline.go::makeVariantIndexOffline, services/storage/rewriteLocalPlaylist.go::rewritePlaylistLocations, services/storage/localCleanup.go::localCleanup, services/stream/stream.go::resetDirectories | webserver/handlers/hls.go::HandleHLSRequest, services/storage/s3Storage.go::Save, services/transcoder/thumbnailGenerator.go::fireThumbnailGenerator |  |
| files/data/tmp | folder of thumbnail, preview and offline clip, recreated at start | config/config.go:70 | filesystem | main.go::main, services/transcoder/thumbnailGenerator.go::fireThumbnailGenerator, services/stream/offline.go::saveOfflineClipToDisk, services/stream/stream.go::transitionToOfflineVideoStreamContent | webserver/handlers/images.go::GetThumbnail, webserver/handlers/images.go::GetPreview |  |
| files/data/emoji | folder of emoji images | config/constants.go:46 | filesystem | services/datastore/emoji.go::SetupEmojiDirectory, webserver/handlers/admin/emoji.go::UploadCustomEmoji, webserver/handlers/admin/emoji.go::DeleteCustomEmoji | services/datastore/emoji.go::UpdateEmojiList, webserver/handlers/emoji.go::GetCustomEmojiImage |  |
| files/data (logo and favicon) | images | webserver/handlers/admin/config.go:255 | filesystem | webserver/handlers/admin/config.go::SetLogo, webserver/handlers/admin/config.go::SetFavicon, webserver/handlers/admin/config.go::ResetFavicon | webserver/handlers/logo.go::GetLogo, webserver/handlers/favicon.go::GetFavicon |  |
| files/data/public | folder served under /public | config/constants.go:49 | filesystem | pluginhost/pluginhost.go::uploadPluginAsset | webserver/router/router.go:67 |  |
| files/data/plugins | folder of plugin packages | pluginhost/pluginhost.go:746 | filesystem | services/plugins/manager.go::atomicWritePackage, services/plugins/manager.go::removePluginFiles, services/plugins/manager.go::SetPluginHomepage | services/plugins/manager.go::scanLocked, services/plugins/manager.go::loadByPath, services/plugins/manager.go::IconBytes, services/plugins/manager.go::InstructionsBytes |  |
| files/plugin storage | files and one sqlite database per plugin | pluginhost/pluginhost.go:755 | filesystem | pluginhost/pluginhost.go:1527, pluginhost/sqlite.go::exec | pluginhost/pluginhost.go:1506, pluginhost/sqlite.go::query |  |
| files/data/metrics | tstorage time series | metrics/viewers.go:13 | filesystem | metrics/viewers.go::collectViewerCount, metrics/viewers.go::collectChatClientCount | metrics/viewers.go::GetViewersOverTime, metrics/viewers.go::GetChatClientCountOverTime |  |
| files/data/logs | rotated log files | config/config.go:69 | filesystem | logging/logging.go::Setup, logging/transcoder.go::GetTranscoderLogWriter |  |  |
| files/data/backup | compressed SQL dumps | config/config.go:71 | filesystem | utils/backup.go::Backup, services/datastore/data.go::backupDatabaseAt | utils/backup.go::Restore |  |
| files/data/owncast.db | sqlite file | config/config.go:68 | filesystem | services/datastore/data.go::SetupPersistence, utils/backup.go::Restore | services/datastore/data.go::SetupPersistence |  |
| files/data/GeoLite2-City.mmdb | optional MaxMind database, added by hand | services/geoip/geoip.go:16 | filesystem |  | services/geoip/geoip.go::fetchGeoForIP |  |
| memory/stream statistics | in-memory state: viewers, peaks, live state | services/stream/service.go:37 | entità | services/stream/stats.go::SetViewerActive, services/stream/stats.go::pruneViewerCount, services/stream/stream.go::applyStreamOnline, services/stream/stream.go::applyStreamOffline | services/stream/status.go::GetStatus, services/stream/stats.go::GetActiveViewers |  |
| memory/chat clients | in-memory map of websocket connections | services/chat/server.go:173 | entità | services/chat/server.go::Addclient, services/chat/server.go::handleClientDisconnected | services/chat/chat.go::GetClients, services/chat/chat.go::GetClientsForUser |  |
| memory/pending sign-ins | in-memory maps, IndieAuth and Fediverse | auth/fediverse/fediverse.go:44, auth/indieauth/service.go:36 | entità | auth/fediverse/fediverse.go::RegisterFediverseOTP, auth/indieauth/client.go::storePendingAuthRequest | auth/fediverse/fediverse.go::ValidateFediverseOTP, auth/indieauth/client.go::takePendingAuthRequest |  |
| cookies/owncast_admin_session | cookie with an opaque admin session, sessions kept in memory | webserver/router/middleware/adminsession.go:16 | entità | webserver/router/middleware/adminsession.go::ensureAdminSessionCookie | webserver/router/middleware/adminsession.go::hasValidAdminSessionCookie |  |
| cookies/owncast_session | signed cookie of the viewer gate | services/plugins/authsession.go:29 | entità | pluginhost/authgate.go::runAuthCheckOnIndex, services/plugins/server.go::writePluginHTTPResponse, pluginhost/authgate.go::denySession | pluginhost/authgate.go::serveGated |  |
| cookies/chat access token | cookie with the chat user's token | utils/chataccesstoken.go:48 | entità | webserver/handlers/chat.go::RegisterAnonymousChatUser, services/chat/server.go::HandleClientConnection | utils/chataccesstoken.go |  |
| localStorage/accessToken | browser storage | web/components/stores/ClientConfigStore.tsx:68 | entità | web/components/stores/ClientConfigStore.tsx::handleUserRegistration, web/components/stores/ClientConfigStore.tsx::resetAndReAuth | web/components/stores/ClientConfigStore.tsx::handleUserRegistration |  |
| jotai/client state | atoms of the stream page: configuration, status, messages, user | web/components/stores/ClientConfigStore.tsx:85, web/components/stores/ClientConfigStore.tsx:99 | entità | web/components/stores/ClientConfigStore.tsx::updateServerStatus, web/components/stores/ClientConfigStore.tsx::updateClientConfig, web/components/stores/ClientConfigStore.tsx::handleMessage | web/components/ui/Content/Content.tsx |  |

## 13. Configuration

| kind | declared_in | what | key | reads | default |
| --- | --- | --- | --- | --- | --- |
|  | pluginhost/registry.go:49 |  | OWNCAST_PLUGIN_REGISTRY | pluginhost/registry.go:49 | https://owncast.directory/api |
|  | utils/netutils.go:48 | for tests only | OWNCAST_ALLOW_INTERNAL_FEDERATION | utils/netutils.go:48 |  |
|  | utils/tlsconfig.go:33 | for tests only | OWNCAST_INSECURE_SKIP_VERIFY | utils/tlsconfig.go:33 |  |
|  | web/utils/apis.ts:6 |  | NEXT_PUBLIC_API_HOST | web/utils/apis.ts:6 |  |
|  | web/utils/apis.ts:4 |  | NEXT_PUBLIC_ADMIN_USERNAME | web/utils/apis.ts:4 |  |
| a secret | web/utils/apis.ts:5 |  | NEXT_PUBLIC_ADMIN_STREAMKEY | web/utils/apis.ts:5 |  |
|  | web/next.config.js:9 |  | OWNCAST_DEV_BACKEND | web/next.config.js:9 | http://localhost:8080 |
|  | web/next.config.js:118 |  | OWNCAST_DEV_DISTDIR | web/next.config.js:118 |  |
|  | web/next.config.js:78 |  | SOURCE_MAPS | web/next.config.js:78 |  |
|  | web/next.config.js:106 |  | ANALYZE | web/next.config.js:106 |  |
| command line flag | main.go:53 |  | -database | main.go:130 | data/owncast.db |
| command line flag | main.go:54 |  | -logdir | main.go:76 | ./data/logs |
| command line flag | main.go:55 |  | -backupdir | main.go:80 | data/backup |
| command line flag | main.go:56 |  | -enableDebugFeatures | main.go:128 |  |
| command line flag | main.go:57 |  | -enableVerboseLogging | main.go:110 |  |
| command line flag | main.go:58 |  | -restoreDatabase | main.go:114 |  |
| command line flag, a secret | main.go:59 |  | -adminpassword | main.go:438 |  |
| command line flag, a secret, for this run only | main.go:60 |  | -streamkey | main.go:447 |  |
| command line flag | main.go:61 |  | -webserverport | main.go:453 |  |
| command line flag | main.go:62 |  | -webserverip | main.go:468 |  |
| command line flag | main.go:63 |  | -rtmpport | main.go:477 |  |
| command line flag, seconds | main.go:64 |  | -followervalidationinterval | main.go:485 | 1 hour |
| 63 keys of the datastore table, written by the admin | persistence/configrepository/configkeys.go:3, persistence/configrepository/defaults.go:11 |  | settings in the database | persistence/configrepository/sqlconfigrepository.go | config/defaults.go |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | also_in | needs | in_daodan | shell | note | env | before | from_docs | configured_in | port | port_in | ports | surface | whole_system | targets | interactive | launcher |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | github.com/owncast/owncast |  |  | . | go, test, ./... | ci | dichiarato | .github/workflows/go-tests.yaml:73 | go test ./... | Runs the Go tests on macOS, Windows, FreeBSD and OpenBSD. | go test | unit | .github/workflows/go-tests.yaml:118, .github/workflows/go-tests.yaml:137 | `{"tools": [{"name": "go", "at": ".github/workflows/go-tests.yaml:63"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/owncast/owncast |  |  | . | go, test, -race, -json, ./..., >, go-test-report.json | ci | dichiarato | .github/workflows/go-tests.yaml:77 | go test -race -json | Runs the Go tests on Linux with the race detector and a JSON report. | go test | unit |  | `{"tools": [{"name": "go", "at": ".github/workflows/go-tests.yaml:63"}]}` | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/owncast/owncast |  |  | . | go, test, ./... | project | dichiarato | Makefile:79 | go test ./... | Runs the Go tests. | go test | unit | Earthfile:209, AGENTS.md:14 | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` | not measured |  | The sqlite driver is built with cgo, so a C compiler is needed. |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/owncast/owncast |  |  | . | make, test | project | dichiarato | Makefile:78 | test: | Runs the Go tests through make. | go test | unit |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/owncast/owncast |  |  | . | go, test, ./..., >, /dev/null | project | dichiarato | lefthook.yml:26 | go test ./... > /dev/null | Runs the Go tests from the git hooks. | go test | unit | lefthook.yml:98, lefthook.yml:114 |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/owncast/owncast |  |  | test/automated/activitypub | ./test-federation.sh | ci | dichiarato | .github/workflows/activitypub-tests.yaml:75 | ./test-federation.sh | Tests that many Fediverse accounts can follow a server. | shell | integration |  | `{"tools": [{"name": "go", "at": ".github/workflows/activitypub-tests.yaml:46"}, {"name": "caddy", "at": ".github/workflows/activitypub-tests.yaml:55"}, {"name": "snac2 and ffmpeg", "at": ".github/workflows/activitypub-tests.yaml:59"}]}` | not measured |  |  | `{"CI": "true", "USER_COUNT": "20"}` | `[{"root": "test/automated/activitypub", "argv": ["sudo", "--preserve-env=GITHUB_TOKEN", "./setup.sh"], "declared_in": ".github/workflows/activitypub-tests.yaml:70"}]` |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/owncast/owncast |  |  | test/automated/activitypub | ./test-chat-sanitization.sh | ci | dichiarato | .github/workflows/activitypub-tests.yaml:118 | ./test-chat-sanitization.sh | Tests that names of remote accounts are cleaned before they reach the chat. | shell | integration |  | `{"tools": [{"name": "caddy", "at": ".github/workflows/activitypub-tests.yaml:98"}, {"name": "snac2 and ffmpeg", "at": ".github/workflows/activitypub-tests.yaml:102"}]}` | not measured |  |  | `{"CI": "true"}` | `[{"root": "test/automated/activitypub", "argv": ["sudo", "--preserve-env=GITHUB_TOKEN", "./setup.sh"], "declared_in": ".github/workflows/activitypub-tests.yaml:113"}]` |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/owncast/owncast |  |  | test/automated/activitypub | ./test-follower-validation.sh | ci | dichiarato | .github/workflows/activitypub-tests.yaml:146 | ./test-follower-validation.sh | Tests the job that validates followers. | shell | integration |  | `{"tools": [{"name": "sqlite3, ffmpeg and jq", "at": ".github/workflows/activitypub-tests.yaml:140"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/owncast/owncast |  |  | test/automated/activitypub | ./test-featured-streams.sh | ci | dichiarato | .github/workflows/activitypub-tests.yaml:198 | ./test-featured-streams.sh | Tests featured streams between two servers. | shell | integration |  | `{"tools": [{"name": "caddy", "at": ".github/workflows/activitypub-tests.yaml:176"}, {"name": "snac2, ffmpeg and jq", "at": ".github/workflows/activitypub-tests.yaml:180"}]}` | not measured |  |  | `{"CI": "true"}` | `[{"root": ".", "argv": ["npm", "ci", "--prefix", "web", "--ignore-scripts"], "declared_in": ".github/workflows/activitypub-tests.yaml:181"}, {"root": "test/automated/activitypub", "argv": ["sudo", "--preserve-env=GITHUB_TOKEN", "./setup.sh"], "declared_in": ".github/workflows/activitypub-tests.yaml:192"}]` |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/owncast/owncast |  |  | test/automated/activitypub | ./test-fediverse-otp.sh | ci | dichiarato | .github/workflows/activitypub-tests.yaml:242 | ./test-fediverse-otp.sh | Tests the sign-in with a Fediverse account. | shell | integration |  | `{"tools": [{"name": "snac2, ffmpeg and jq", "at": ".github/workflows/activitypub-tests.yaml:225"}]}` | not measured |  |  | `{"CI": "true"}` | `[{"root": "test/automated/activitypub", "argv": ["sudo", "--preserve-env=GITHUB_TOKEN", "./setup.sh"], "declared_in": ".github/workflows/activitypub-tests.yaml:236"}]` |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/owncast/owncast |  |  | test/automated/activitypub | ./test-indieauth.sh | ci | dichiarato | .github/workflows/activitypub-tests.yaml:288 | ./test-indieauth.sh | Tests the sign-in with IndieAuth. | shell | integration |  | `{"tools": [{"name": "snac2, ffmpeg and jq", "at": ".github/workflows/activitypub-tests.yaml:271"}]}` | not measured |  |  | `{"CI": "true"}` | `[{"root": "test/automated/activitypub", "argv": ["sudo", "--preserve-env=GITHUB_TOKEN", "./setup.sh"], "declared_in": ".github/workflows/activitypub-tests.yaml:282"}]` |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/owncast/owncast |  |  | test/automated/activitypub | ./run.sh | project | dichiarato | test/automated/activitypub/README.md:15 | ./run.sh | Runs the federation test in a container; a script name as argument runs another one. | shell | integration |  | `{"tools": [{"name": "docker", "at": "test/automated/activitypub/run.sh:21"}]}` | not measured |  |  |  |  | yes | test/automated/activitypub/run.sh:49 |  |  |  |  |  |  |  |  |
| tests | github.com/owncast/owncast |  |  | . | ./test/automated/upgrades/run.sh | ci | dichiarato | .github/workflows/upgrade-tests.yml:41 | ./test/automated/upgrades/run.sh | Starts the last release and then the current code on the same data. | shell | integration |  | `{"tools": [{"name": "go", "at": ".github/workflows/upgrade-tests.yml:32"}, {"name": "ffmpeg, sqlite3, jq and unzip", "at": ".github/workflows/upgrade-tests.yml:38"}], "env": [{"name": "GITHUB_TOKEN", "at": ".github/workflows/upgrade-tests.yml:27"}]}` | not measured |  | It downloads the latest release from GitHub. |  | `[{"root": ".", "argv": ["sudo", "apt-get", "update", "&&", "sudo", "apt-get", "install", "-y", "ffmpeg", "sqlite3", "jq", "unzip"], "declared_in": ".github/workflows/upgrade-tests.yml:38"}]` |  |  |  |  |  |  |  |  |  |  |
| starts | github.com/owncast/owncast |  |  | . | go, run, main.go | project | dichiarato | README.md:113 | go run main.go | Runs the server from the source, with the committed website. |  |  |  | `{"tools": [{"name": "go", "at": "go.mod:3"}, {"name": "ffmpeg", "at": "README.md:110"}, {"name": "C compiler", "at": "README.md:109"}]}` | not measured |  |  |  |  | yes | main.go:68 | 8080 | config/defaults.go:84 | `[{"service": "web server", "port": 8080, "port_in": "config/defaults.go:84"}, {"service": "RTMP ingest", "port": 1935, "port_in": "config/defaults.go:86"}]` |  |  |  |  |  |
| starts | github.com/owncast/owncast | Viewer website |  | . | go, run, main.go | project | dichiarato | README.md:113 | go run main.go | Serves the viewer website at /. |  |  |  |  | not measured |  | It serves the bundle committed in static/web, not the working tree of web/. |  |  | yes | static/static.go:17 | 8080 | config/defaults.go:84 |  | web |  |  |  |  |
| starts | github.com/owncast/owncast | Admin |  | . | go, run, main.go | project | dichiarato | README.md:113 | go run main.go | Serves the admin at /admin. |  |  |  |  | not measured |  | It serves the bundle committed in static/web, not the working tree of web/. |  |  | yes | webserver/router/router.go:74 | 8080 | config/defaults.go:84 |  | web |  |  |  |  |
| starts | github.com/owncast/owncast |  |  | . | go, run, . | project | dichiarato | .gitpod.yml:5 | go run . | Runs the server in a Gitpod workspace. |  |  |  |  | not measured |  |  |  | `[{"root": ".", "argv": ["sudo", "apt-get", "install", "ffmpeg", "-y", "&&", "go", "get", "&&", "go", "build", "./...", "&&", "go", "test", "./..."], "declared_in": ".gitpod.yml:4"}]` |  |  | 8080 | config/defaults.go:84 |  |  |  |  |  |  |
| starts |  |  |  | . | /app/owncast | project | dichiarato | Dockerfile:36 | ENTRYPOINT | Starts the product in its container. |  |  | Earthfile:162 |  | not measured |  | One binary is the whole product: server, database, website and admin. |  |  |  |  | 8080 | Dockerfile:37 | `[{"service": "web server", "port": 8080, "port_in": "Dockerfile:37"}, {"service": "RTMP ingest", "port": 1935, "port_in": "Dockerfile:37"}]` |  | yes |  |  |  |
| starts | github.com/owncast/owncast |  |  | . | [path to owncast directory]/owncast | project | dichiarato | contrib/owncast-sample.service:8 | /owncast | Runs an installed binary as a systemd service. |  |  |  |  | not measured |  | A sample unit: the path is a placeholder to fill in. |  |  |  |  | 8080 | config/defaults.go:84 |  |  |  |  |  |  |
| starts |  |  |  | test/automated/activitypub | ./dev-up.sh | project | dichiarato | test/automated/activitypub/dev-up.sh:26 | ./dev-up.sh | Starts two federated servers and two development websites behind an HTTPS proxy. |  |  |  | `{"tools": [{"name": "caddy, mkcert, jq and go", "at": "test/automated/activitypub/dev-up.sh:114"}, {"name": "npm", "at": "test/automated/activitypub/dev-up.sh:123"}], "files": [{"name": "web/node_modules", "at": "test/automated/activitypub/dev-up.sh:132"}]}` | not measured |  |  |  |  | yes | test/automated/activitypub/dev-up.sh:224 |  |  | `[{"service": "first server", "port": 8080, "port_in": "test/automated/activitypub/dev-up.sh:36"}, {"service": "second server", "port": 8081, "port_in": "test/automated/activitypub/dev-up.sh:37"}, {"service": "first website", "port": 3000, "port_in": "test/automated/activitypub/dev-up.sh:72"}, {"service": "second website", "port": 3001, "port_in": "test/automated/activitypub/dev-up.sh:73"}, {"service": "HTTPS proxy", "port": 443, "port_in": "test/automated/activitypub/dev-up.sh:35"}]` |  | yes |  |  |  |
| starts | owncast-web |  |  | web | next, dev | project | dichiarato | web/package.json:12 | "dev": "next dev" | Runs the website's development server, which proxies the API to a running server. |  |  |  | `{"services": [{"name": "Owncast server on port 8080", "at": "web/next.config.js:9"}]}` | not measured |  |  |  | `[{"root": "web", "argv": ["npm", "install"], "declared_in": "README.md:122"}]` |  |  | 3000 | webserver/router/middleware/auth.go:41 |  |  |  |  |  |  |
| starts | owncast-web | Viewer website |  | web | npm, run, dev | project | dichiarato | README.md:123 | npm run dev | Serves the viewer website from the working tree at /. |  |  | web/README.md:39 | `{"services": [{"name": "Owncast server on port 8080", "at": "web/next.config.js:9"}]}` | not measured |  |  |  |  | yes | web/package.json:12 | 3000 | webserver/router/middleware/auth.go:41 |  | web |  |  |  |  |
| starts | owncast-web | Admin |  | web | npm, run, dev | project | dichiarato | README.md:123 | npm run dev | Serves the admin from the working tree at /admin. |  |  |  | `{"services": [{"name": "Owncast server on port 8080", "at": "web/next.config.js:9"}], "env": [{"name": "NEXT_PUBLIC_ADMIN_USERNAME", "at": "web/utils/apis.ts:4"}, {"name": "NEXT_PUBLIC_ADMIN_STREAMKEY", "at": "web/utils/apis.ts:5"}]}` | not measured |  |  |  |  | yes | web/package.json:12 | 3000 | webserver/router/middleware/auth.go:41 |  | web |  |  |  |  |
| starts | owncast-web |  |  | web | next, start | project | dichiarato | web/package.json:15 | "start": "next start" | Declared start of a built website. |  |  |  |  | not measured |  | The production build is a static export (next.config.js line 127), which next start does not serve. |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | owncast-web | Storybook |  | web | storybook, dev, -p, 6006 | project | dichiarato | web/package.json:25 | storybook dev -p 6006 | Runs the catalog of components. |  |  |  |  | not measured |  |  |  | `[{"root": "web", "argv": ["npm", "install", "--include=dev"], "declared_in": "web/README.md:9"}]` |  |  | 6006 | web/package.json:25 |  | web |  |  |  |  |
| starts | owncast-web | Storybook |  | web | python3, -m, http.server, 6006, --directory, storybook-static | ci | dichiarato | .github/workflows/storybook-screenshots.yml:102 | http.server 6006 | Serves the built Storybook for the screenshots. |  |  |  |  | not measured |  |  |  | `[{"root": "web", "argv": ["npm", "install"], "declared_in": ".github/workflows/storybook-screenshots.yml:89"}, {"root": "web", "argv": ["npm", "run", "build-storybook"], "declared_in": ".github/workflows/storybook-screenshots.yml:92"}]` |  |  | 6006 | .github/workflows/storybook-screenshots.yml:102 |  | web |  |  |  |  |
| starts | owncast-auth-gate-integration-tests |  | test/automated/auth/run.sh | test/automated/auth | node, ${SCRIPT_DIR}/fake-oauth-server.mjs | project | dichiarato | test/automated/auth/run.sh:88 | fake-oauth-server.mjs | Starts the fake OAuth provider of the gate tests. |  |  |  |  | not measured | yes |  |  |  |  |  | 9876 | test/automated/auth/fake-oauth-server.mjs:19 |  |  |  |  |  |  |
| builds | github.com/owncast/owncast |  |  | . | go, build, -o, owncast, . | project | dichiarato | Makefile:75 | go build -o owncast . | Builds the server's binary. |  |  | AGENTS.md:11 | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/owncast/owncast |  |  | . | make, build | project | dichiarato | Makefile:74 | build: | Builds the server's binary through make. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/owncast/owncast |  |  | . | CGO_ENABLED=1, GOOS=linux, go, build, -a, -installsuffix, cgo, -ldflags, -extldflags \"-static\" -s -w -X github.com/owncast/owncast/config.GitCommit=$GIT_COMMIT -X github.com/owncast/owncast/config.VersionNumber=$VERSION -X github.com/owncast/owncast/config.BuildPlatform=$NAME, -o, owncast, . | project | dichiarato | Dockerfile:22 | go build -a -installsuffix cgo | Builds a static binary for the container image. |  |  |  | `{"tools": [{"name": "git, gcc, build-base and linux-headers", "at": "Dockerfile:10"}]}` | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/owncast/owncast |  |  | . | go, build, -a, -installsuffix, cgo, -ldflags, $([ "$GOOS"z != darwinz ] && echo "-linkmode external -extldflags -static ") -s -w -X github.com/owncast/owncast/config.GitCommit=$EARTHLY_GIT_HASH -X github.com/owncast/owncast/config.VersionNumber=$version -X github.com/owncast/owncast/config.BuildPlatform=$NAME, -tags, sqlite_omit_load_extension, -o, owncast, main.go | project | dichiarato | Earthfile:82 | sqlite_omit_load_extension | Builds the official binary of one platform. |  |  |  | `{"tools": [{"name": "earthly", "at": ".github/workflows/container.yaml:48"}]}` | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/owncast/owncast |  |  | . | go, build, ./... | project | dichiarato | .gitpod.yml:4 | go build ./... | Compiles every package when a Gitpod workspace is prepared. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/owncast/owncast |  | test/automated/tools.sh | . | CGO_ENABLED=1, go, build, -cover, -o, owncast, main.go | project | dichiarato | test/automated/tools.sh:86 | go build -cover | Builds the server with coverage for the integration tests. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | ./build/develop/container.sh | ci | dichiarato | .github/workflows/container.yaml:92 | ./build/develop/container.sh | Builds the nightly container images, and pushes them. |  |  |  | `{"tools": [{"name": "earthly", "at": ".github/workflows/container.yaml:48"}, {"name": "QEMU", "at": ".github/workflows/container.yaml:62"}], "env": [{"name": "EARTHLY_BUILD_TAG", "at": ".github/workflows/container.yaml:86"}, {"name": "EARTHLY_PUSH", "at": ".github/workflows/container.yaml:87"}, {"name": "GH_CR_PAT", "at": ".github/workflows/container.yaml:85"}]}` | not measured |  |  |  |  |  |  |  |  |  |  | yes |  |  |  |
| builds |  |  | build/develop/container.sh | . | earthly, -P, --ci, +docker-all, --images=ghcr.io/owncast/${EARTHLY_IMAGE_NAME}:${BUILD_TAG}, --version=${VERSION} | project | dichiarato | build/develop/container.sh:24 | +docker-all | Builds the images of four platforms. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  | yes |  |  |  |
| builds |  |  |  | . | earthly, -P, +package-all, --version=$VERSION | ci | dichiarato | .github/workflows/container.yaml:110 | +package-all | Builds the zipped binaries of six platforms. |  |  |  | `{"tools": [{"name": "earthly", "at": ".github/workflows/container.yaml:48"}]}` | not measured | yes |  |  |  |  |  |  |  |  |  | yes |  |  |  |
| builds | owncast-web |  |  | web | next, build, &&, node, build-scripts/generate-sw.js | project | dichiarato | web/package.json:13 | generate-sw.js | Exports the website as static files and adds the service worker. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | owncast-web |  |  | web | npm, run, build | project | dichiarato | lefthook.yml:29 | npm run build | Builds the website before a push. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | owncast-web |  |  | . | build/web/bundleWeb.sh | ci | dichiarato | .github/workflows/javascript-format-test-build.yml:296 | build/web/bundleWeb.sh | Builds the website and replaces static/web with it. |  |  |  | `{"tools": [{"name": "node", "at": ".github/workflows/javascript-format-test-build.yml:268"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | owncast-web |  | build/web/bundleWeb.sh | web | npm, run, --silent, build | project | dichiarato | build/web/bundleWeb.sh:36 | npm run --silent build | Builds the website inside the bundle script. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | owncast-web | Storybook |  | web | storybook, build | project | dichiarato | web/package.json:26 | storybook build | Builds the static Storybook. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | owncast-web | Storybook |  | web | npm, run, build-storybook | ci | dichiarato | .github/workflows/storybook-screenshots.yml:92 | npm run build-storybook | Builds the static Storybook for the screenshots. |  |  |  |  | not measured |  |  |  | `[{"root": "web", "argv": ["npm", "install"], "declared_in": ".github/workflows/storybook-screenshots.yml:89"}]` |  |  |  |  |  |  |  |  |  |  |
| builds | owncast-web | Storybook |  | web | npm, run, build-storybook, --, -o, ../docs/components | ci | dichiarato | .github/workflows/build-storybook.yml:68 | ../docs/components | Builds the published Storybook. |  |  |  |  | not measured |  |  |  | `[{"root": "web", "argv": ["npm", "install", "--include-dev", "--force"], "declared_in": ".github/workflows/build-storybook.yml:64"}, {"root": "web/.storybook/tools", "argv": ["./generate-stories.sh"], "declared_in": ".github/workflows/build-storybook.yml:66"}]` |  |  |  |  |  |  |  |  |  |  |
| builds | oauth-gate-test |  |  | test/automated/auth/oauth-gate-test | owncast-plugin, build | project | dichiarato | test/automated/auth/oauth-gate-test/package.json:6 | owncast-plugin build | Builds the test plugin. |  |  |  |  | not measured |  | It needs the plugin SDK at ../../../sdks/js, which is in another repository; run.sh copies the folder there. |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | oauth-gate-test |  | test/automated/auth/run.sh | . | ./tools/build-plugin.sh, examples/js/${OAUTH_PLUGIN_NAME} | project | dichiarato | test/automated/auth/run.sh:76 | build-plugin.sh | Builds the test plugin inside the SDK. |  |  |  |  | not measured | yes | It runs in the checkout of the plugin SDK. |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | native-wasm-test |  | test/automated/plugins/run.sh | test/automated/plugins/native-wasm-plugin | cargo, build, --locked, --release, --target, wasm32-unknown-unknown | project | dichiarato | test/automated/plugins/run.sh:117 | cargo build --locked | Builds the native WebAssembly test plugin. |  |  | Earthfile:234 | `{"tools": [{"name": "rust with the wasm32-unknown-unknown target", "at": "Earthfile:231"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/owncast/owncast/tools |  |  | . | make, install-tools | project | dichiarato | Makefile:15 | install-tools: | Installs the pinned development tools into bin/. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  | github.com/owncast/owncast/tools, github.com/owncast/owncast |  |  |
| prepares | github.com/owncast/owncast |  |  | . | make, sqlc | project | dichiarato | Makefile:66 | sqlc: | Generates the typed queries of db/. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/owncast/owncast |  |  | . | make, api-generate | project | dichiarato | Makefile:70 | api-generate: | Generates the API routes and types from openapi.yaml. |  |  |  | `{"tools": [{"name": "redocly", "at": "build/gen-api.sh:11"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/owncast/owncast |  | Makefile | . | ./build/gen-api.sh | project | dichiarato | Makefile:71 | ./build/gen-api.sh | The script behind make api-generate. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/owncast/owncast |  | build/gen-api.sh | . | ./bin/oapi-codegen, -generate, chi-server, -o, $folderPath/$package.gen.go, -package, $package, $specPath | project | dichiarato | build/gen-api.sh:32 | chi-server | Generates the chi router of the API. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/owncast/owncast |  | build/gen-api.sh | . | ./bin/oapi-codegen, -generate, types, -o, $folderPath/$package-types.gen.go, -package, $package, $specPath | project | dichiarato | build/gen-api.sh:31 | -generate types | Generates the types of the API. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/owncast/owncast |  |  | . | sudo, apt-get, install, ffmpeg, -y, &&, go, get, &&, go, build, ./..., &&, go, test, ./... | project | dichiarato | .gitpod.yml:4 | apt-get install ffmpeg | Prepares a Gitpod workspace. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/owncast/owncast |  |  | . | sudo, apt-get, install, -y, ffmpeg | ci | dichiarato | .github/workflows/copilot-setup-steps.yml:40 | apt-get install -y ffmpeg | Installs the transcoder for the coding agent's environment. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/owncast/owncast |  |  | . | apk, update, &&, apk, add, --no-cache, ffmpeg, ffmpeg-libs, ca-certificates, &&, update-ca-certificates | project | dichiarato | Dockerfile:26 | ffmpeg-libs | Installs the transcoder in the container image. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/owncast/owncast |  |  | test/automated/activitypub | sudo, --preserve-env=GITHUB_TOKEN, ./setup.sh | ci | dichiarato | .github/workflows/activitypub-tests.yaml:70 | ./setup.sh | Makes certificates and host names for the federation tests. |  |  | .github/workflows/activitypub-tests.yaml:113, .github/workflows/activitypub-tests.yaml:192, .github/workflows/activitypub-tests.yaml:236, .github/workflows/activitypub-tests.yaml:282 | `{"env": [{"name": "GITHUB_TOKEN", "at": ".github/workflows/activitypub-tests.yaml:65"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/owncast/owncast |  |  | . | ./test/ocTestStream.sh | project | dichiarato | AGENTS.md:27 | ./test/ocTestStream.sh | Sends a test stream to a running server. |  |  |  | `{"tools": [{"name": "ffmpeg", "at": "test/ocTestStream.sh:12"}], "commands": [{"name": "go run main.go", "at": "AGENTS.md:48"}]}` | not measured |  |  |  |  | yes | test/ocTestStream.sh:53 |  |  |  |  |  |  |  |  |
| prepares | owncast-web |  |  | web | npm, install | ci | dichiarato | .github/workflows/javascript-format-test-build.yml:106 | npm install | Installs the web dependencies. |  |  | .github/workflows/javascript-format-test-build.yml:190, .github/workflows/javascript-format-test-build.yml:244, .github/workflows/chromatic.yml:89, .github/workflows/css-lint.yaml:70, .github/workflows/storybook-screenshots.yml:89, .github/workflows/translations.yml:54, .github/workflows/copilot-setup-steps.yml:49 | `{"tools": [{"name": "node", "at": ".github/workflows/javascript-format-test-build.yml:73"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | owncast-web |  |  | web | npm, install | project | dichiarato | README.md:122 | npm install | Installs the web dependencies. |  |  |  |  | not measured |  |  |  |  | yes | web/package.json:34 |  |  |  |  |  |  |  |  |
| prepares | owncast-web |  | build/web/bundleWeb.sh | web | npm, --silent, install | project | dichiarato | build/web/bundleWeb.sh:28 | npm --silent install | Installs the web dependencies before a bundle. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | owncast-web |  |  | web | npm, install, --include-dev, --force | ci | dichiarato | .github/workflows/build-storybook.yml:64 | npm install --include-dev --force | Installs the web dependencies before Storybook. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | owncast-web |  |  | web | npm, install, --include=dev | project | dichiarato | web/README.md:9 | npm install --include=dev | Installs the web dependencies with the development ones. |  |  |  |  | not measured |  |  |  |  | yes | web/package.json:86 |  |  |  |  |  |  |  |  |
| prepares | owncast-web |  |  | web | npx, --yes, npm@$(node -p 'require("./package.json").engines.npm'), ci | ci | dichiarato | .github/workflows/add-default-web-localizations.yml:36 | engines.npm | Installs the web dependencies with the declared npm. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | owncast-web |  |  | web | npm, ci, --omit=dev, --ignore-scripts, --os=linux, --cpu=x64 | ci | dichiarato | .github/workflows/third-party-licenses.yml:42 | npm ci --omit=dev | Installs the production web dependencies for the license list. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | owncast-web |  |  | . | npm, ci, --prefix, web, --ignore-scripts | ci | dichiarato | .github/workflows/activitypub-tests.yaml:181 | npm ci --prefix web | Installs the web dependencies before the featured streams test. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | owncast-web |  |  | web | node, scripts/i18n-extract.js | project | dichiarato | web/package.json:32 | i18n-extract.js | Extracts the interface texts into the English file. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | owncast-web |  |  | web | npm, run, translate | ci | dichiarato | .github/workflows/translations.yml:57 | npm run translate | Extracts the interface texts in CI. |  |  | .github/workflows/add-default-web-localizations.yml:39 |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | owncast-web |  |  | web | cd, ./style-definitions, &&, style-dictionary, build, &&, ./build.sh, &&, cd, -, &&, npm, run, antd:extract | project | dichiarato | web/package.json:27 | style-dictionary build | Generates the style variables and the component CSS. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | owncast-web |  |  | web | node, build-scripts/extract-antd-styles.js | project | dichiarato | web/package.json:14 | extract-antd-styles.js | Extracts the CSS of the Ant Design components. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | owncast-web |  |  | web/.storybook/tools | ./generate-stories.sh | ci | dichiarato | .github/workflows/build-storybook.yml:66 | ./generate-stories.sh | Generates the stories of emoji, images and documents. |  |  |  |  | not measured |  | It downloads one document from GitHub. |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | test |  |  | test | npm, install | project | dichiarato | test/README.md:16 | npm install | Installs the dependencies of the chat script. |  |  |  |  | not measured |  |  |  |  | yes | test/package.json:2 |  |  |  |  |  |  |  |  |
| prepares | test |  |  | test | node, fakeChat.js | project | dichiarato | test/README.md:17 | node fakeChat.js | Sends sample chat messages to a running server. |  |  |  |  | not measured |  |  |  |  | yes | test/fakeChat.js:71 |  |  |  |  |  | github.com/owncast/owncast |  |  |
| prepares | test/automated/api |  |  | test/automated/api | npm, install | project | dichiarato | Earthfile:217 | npm install | Installs the dependencies of the API tests. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | test/automated/api |  | test/automated/api/run.sh | test/automated/api | npm, install, --quiet, --no-progress | project | dichiarato | test/automated/api/run.sh:9 | npm install --quiet | Installs the dependencies of the API tests. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | owncast-auth-gate-integration-tests |  | test/automated/auth/run.sh | test/automated/auth | npm, install, --quiet, --no-progress | project | dichiarato | test/automated/auth/run.sh:80 | npm install --quiet | Installs the dependencies of the gate tests. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | owncast-browser-tests |  | test/automated/browser/run.sh | test/automated/browser | npm, install, --quiet, --no-progress | project | dichiarato | test/automated/browser/run.sh:70 | npm install --quiet | Installs the dependencies of the browser tests. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | test/automated/hls |  |  | test/automated/hls | npm, install | project | dichiarato | Earthfile:226 | npm install | Installs the dependencies of the HLS tests. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | test/automated/hls |  | test/automated/hls/run.sh | test/automated/hls | npm, install, --quiet, --no-progress | project | dichiarato | test/automated/hls/run.sh:9 | npm install --quiet | Installs the dependencies of the HLS tests. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | owncast-plugin-integration-tests |  | test/automated/plugins/run.sh | test/automated/plugins | npm, install, --quiet, --no-progress | project | dichiarato | test/automated/plugins/run.sh:126 | npm install --quiet | Installs the dependencies of the plugin tests. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | native-wasm-test |  |  | test/automated/plugins/native-wasm-plugin | rustup, target, add, wasm32-unknown-unknown | project | dichiarato | Earthfile:231 | rustup target add | Adds the WebAssembly target to Rust. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | screenshots |  | test/automated/screenshots/run.sh | test/automated/screenshots | npm, install, --silent, >/dev/null | project | dichiarato | test/automated/screenshots/run.sh:25 | npm install --silent | Installs the dependencies of the screenshot job. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | owncast-web |  |  | web | npm, test | ci | dichiarato | .github/workflows/javascript-format-test-build.yml:197 | npm test | Runs the web unit tests. | jest | unit |  | `{"tools": [{"name": "node", "at": ".github/workflows/javascript-format-test-build.yml:173"}]}` | not measured |  |  |  | `[{"root": "web", "argv": ["npm", "install"], "declared_in": ".github/workflows/javascript-format-test-build.yml:190"}]` |  |  |  |  |  |  |  |  |  |  |
| tests | owncast-web |  |  | web | jest | project | dichiarato | web/package.json:28 | "test": "jest" | Runs the web unit tests. | jest | unit |  |  | not measured |  |  |  |  |  | web/jest.config.js:32 |  |  |  |  |  |  |  |  |
| tests | owncast-web |  |  | web | npm, test | project | dichiarato | lefthook.yml:105 | npm test | Runs the web unit tests from the git hooks. | jest | unit | lefthook.yml:112 |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | owncast-load-tests |  |  | test/load | artillery, run, httpGetTest.yaml | project | dichiarato | test/load/README.md:8 | artillery run httpGetTest.yaml | Load test of HTTP requests. | artillery | integration |  | `{"services": [{"name": "Owncast server on port 8080", "at": "test/load/httpGetTest.yaml:2"}]}` | not measured |  |  |  |  | yes | test/load/httpGetTest.yaml:2 |  |  |  |  |  |  |  |  |
| tests | test/automated/api |  |  | . | earthly, +api-tests | ci | dichiarato | .github/workflows/automated-end-to-end-api.yaml:106 | earthly +api-tests | Runs the API tests in a container. | jest | integration |  | `{"tools": [{"name": "earthly", "at": ".github/workflows/automated-end-to-end-api.yaml:81"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | test/automated/api |  |  | test/automated/api | ./run.sh | project | dichiarato | Earthfile:218 | ./run.sh | Builds and starts a server with a test stream, then runs the API tests. | jest | integration |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | test/automated/api |  | test/automated/api/run.sh | test/automated/api | npm, test, --, --json, --outputFile=results/jest-results.json | project | dichiarato | test/automated/api/run.sh:22 | npm test -- --json | The API tests against the running server. | jest | integration |  | `{"services": [{"name": "Owncast server on port 8080", "at": "test/automated/api/run.sh:13"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | test/automated/api |  |  | test/automated/api | jest, *.test.js | project | dichiarato | test/automated/api/package.json:7 | jest *.test.js | The declared test script of the API tests. | jest | integration |  | `{"services": [{"name": "Owncast server on port 8080", "at": "test/automated/api/lib/chat.js:15"}]}` | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | owncast-auth-gate-integration-tests |  |  | . | cd, test/automated/auth, &&, ./run.sh | ci | dichiarato | .github/workflows/auth-tests.yml:122 | cd test/automated/auth && ./run.sh | Builds the gate plugins, starts a server and runs the gate tests. | jest | integration |  | `{"tools": [{"name": "go", "at": ".github/workflows/auth-tests.yml:92"}, {"name": "node", "at": ".github/workflows/auth-tests.yml:100"}]}` | not measured | yes | It clones the plugin SDK from GitHub. |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | owncast-auth-gate-integration-tests |  | test/automated/auth/run.sh | test/automated/auth | npm, test, --, --json, --outputFile=results/jest-results.json | project | dichiarato | test/automated/auth/run.sh:102 | npm test -- --json | The gate tests against the running server. | jest | integration |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | owncast-auth-gate-integration-tests |  |  | test/automated/auth | jest, *.test.js | project | dichiarato | test/automated/auth/package.json:5 | jest *.test.js | The declared test script of the gate tests. | jest | integration |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | oauth-gate-test |  |  | test/automated/auth/oauth-gate-test | owncast-plugin, build, &&, owncast-plugin, test | project | dichiarato | test/automated/auth/oauth-gate-test/package.json:7 | owncast-plugin test | The declared test script of the test plugin. | owncast-plugin | unit |  |  | not measured | yes | The module has no test file of its own in the repository. |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | owncast-browser-tests |  |  | . | cd, test/automated/browser, &&, ./run.sh | ci | dichiarato | .github/workflows/browser-testing.yml:132 | cd test/automated/browser && ./run.sh | Bundles the website, starts a server and runs every group of browser tests. | cypress | ui |  | `{"tools": [{"name": "node", "at": ".github/workflows/browser-testing.yml:95"}, {"name": "go", "at": ".github/workflows/browser-testing.yml:111"}, {"name": "google-chrome", "at": ".github/workflows/browser-testing.yml:117"}], "env": [{"name": "GITHUB_TOKEN", "at": ".github/workflows/browser-testing.yml:125"}, {"name": "CYPRESS_VIDEO", "at": ".github/workflows/browser-testing.yml:128"}]}` | not measured | yes |  |  | `[{"root": ".", "argv": ["sudo", "apt-get", "update", "&&", "sudo", "apt-get", "install", "-y", "google-chrome-stable"], "declared_in": ".github/workflows/browser-testing.yml:117"}]` |  |  | 8080 | test/automated/tools.sh:76 |  | web |  |  |  |  |
| tests | owncast-browser-tests |  | test/automated/browser/run.sh | test/automated/browser | npx, cypress, run, ${args[@]} | project | dichiarato | test/automated/browser/run.sh:104 | npx cypress run | Runs one group of browser tests. | cypress | ui |  |  | not measured | yes |  |  |  |  | test/automated/browser/cypress.config.js:55 | 8080 | test/automated/tools.sh:76 |  | web |  |  |  |  |
| tests | owncast-browser-tests | Viewer website | test/automated/browser/run.sh | test/automated/browser | run_cypress, desktop-offline, desktop, cypress/e2e/offline/*.cy.js | project | dichiarato | test/automated/browser/run.sh:125 | desktop-offline | Tests the viewer website while offline. | cypress | ui |  |  | not measured | yes |  |  |  |  |  | 8080 | test/automated/tools.sh:76 |  | web |  |  |  |  |
| tests | owncast-browser-tests | Viewer website | test/automated/browser/run.sh | test/automated/browser | run_cypress, desktop-online, desktop, cypress/e2e/online/*.cy.js | project | dichiarato | test/automated/browser/run.sh:134 | desktop-online | Tests the viewer website while a stream is live. | cypress | ui |  | `{"services": [{"name": "test stream", "at": "test/automated/browser/run.sh:132"}]}` | not measured | yes |  |  |  |  |  | 8080 | test/automated/tools.sh:76 |  | web |  |  |  |  |
| tests | owncast-browser-tests | Admin | test/automated/browser/run.sh | test/automated/browser | run_cypress, desktop-admin, desktop, cypress/e2e/admin/*.cy.js | project | dichiarato | test/automated/browser/run.sh:130 | desktop-admin | Tests the admin pages. | cypress | ui |  |  | not measured | yes |  |  |  |  |  | 8080 | test/automated/tools.sh:76 |  | web |  |  |  |  |
| tests | owncast-browser-tests | Admin | test/automated/browser/run.sh | test/automated/browser | run_cypress, desktop-federation, desktop, cypress/e2e/federation/*.cy.js | project | dichiarato | test/automated/browser/run.sh:140 | desktop-federation | Tests following and the Fediverse sign-in with a fake remote server. | cypress | ui |  |  | not measured | yes | The specs drive the viewer website and the admin's followers page. |  |  |  |  | 8080 | test/automated/tools.sh:76 |  | web |  |  |  |  |
| tests | owncast-browser-tests |  |  | test/automated/browser | npx, cypress, open, --env, tags=desktop | project | dichiarato | test/automated/browser/README.md:25 | npx cypress open --env tags=desktop | Opens the interactive runner against a running server. | cypress | ui |  |  | not measured |  |  |  |  | yes | test/automated/browser/cypress.config.js:55 | 8080 | test/automated/tools.sh:76 |  | web |  |  | yes |  |
| tests | test/automated/hls |  |  | . | cd, test/automated/hls, &&, ./run.sh | ci | dichiarato | .github/workflows/hls-tests.yml:120 | cd test/automated/hls && ./run.sh | Starts a server with a test stream and checks its playlists. | jest | integration |  | `{"tools": [{"name": "go", "at": ".github/workflows/hls-tests.yml:97"}]}` | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | test/automated/hls |  |  | . | cd, test/automated/hls, &&, ./run-s3.sh | ci | dichiarato | .github/workflows/hls-tests.yml:128 | ./run-s3.sh | Checks the playlists of a stream stored in S3. | jest | integration |  | `{"env": [{"name": "S3_BUCKET", "at": ".github/workflows/hls-tests.yml:30"}, {"name": "S3_ACCESS_KEY", "at": ".github/workflows/hls-tests.yml:31"}, {"name": "S3_ENDPOINT", "at": ".github/workflows/hls-tests.yml:32"}, {"name": "S3_REGION", "at": ".github/workflows/hls-tests.yml:33"}, {"name": "S3_SECRET", "at": ".github/workflows/hls-tests.yml:34"}]}` | not measured | yes | Without S3_BUCKET the script stops with success and tests nothing. |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | test/automated/hls |  |  | test/automated/hls | ./run.sh | project | dichiarato | Earthfile:227 | ./run.sh | The HLS tests in a container. | jest | integration |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | test/automated/hls |  | test/automated/hls/run.sh | test/automated/hls | npm, test, --, --json, --outputFile=results/jest-results.json | project | dichiarato | test/automated/hls/run.sh:23 | npm test -- --json | The HLS tests against the running server. | jest | integration |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | test/automated/hls |  | test/automated/hls/run-s3.sh | test/automated/hls | npm, test, --, --json, --outputFile=results/jest-results-s3.json | project | dichiarato | test/automated/hls/run-s3.sh:34 | jest-results-s3.json | The HLS tests against a server that stores in S3. | jest | integration |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | test/automated/hls |  |  | test/automated/hls | jest, --bail | project | dichiarato | test/automated/hls/package.json:7 | jest --bail | The declared test script of the HLS tests. | jest | integration |  | `{"services": [{"name": "Owncast server on port 8080", "at": "test/automated/hls/hls.test.js:8"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | owncast-plugin-integration-tests |  |  | . | earthly, +plugin-tests | ci | dichiarato | .github/workflows/plugin-tests.yaml:101 | earthly +plugin-tests | Runs the plugin tests in a container. | jest | integration |  | `{"tools": [{"name": "earthly", "at": ".github/workflows/plugin-tests.yaml:76"}]}` | not measured |  | It clones the plugin SDK from GitHub. |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | owncast-plugin-integration-tests |  |  | test/automated/plugins | ./run.sh | project | dichiarato | Earthfile:246 | ./run.sh | Builds the example plugins, starts a server and runs the plugin tests. | jest | integration |  | `{"tools": [{"name": "npm, git, gcompat", "at": "Earthfile:242"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | owncast-plugin-integration-tests |  |  | . | true, {push_files}, &&, cd, test/automated/plugins, &&, ./run.sh | project | dichiarato | lefthook.yml:52 | cd test/automated/plugins && ./run.sh | Runs the plugin tests before a push that touches them. | jest | integration |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | owncast-plugin-integration-tests |  | test/automated/plugins/run.sh | test/automated/plugins | npm, test, --, --json, --outputFile=results/jest-results.json | project | dichiarato | test/automated/plugins/run.sh:134 | npm test -- --json | The plugin tests against the running server. | jest | integration |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | owncast-plugin-integration-tests |  |  | test/automated/plugins | jest, *.test.js | project | dichiarato | test/automated/plugins/package.json:7 | jest *.test.js | The declared test script of the plugin tests. | jest | integration |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| debug | github.com/owncast/owncast |  |  | . |  | project | dichiarato | .vscode/launch.json:5 | Launch | Debugs the server. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  | `{"tool": "vscode", "type": "go", "request": "launch", "mode": "debug", "program": "${workspaceRoot}"}` |
| debug | github.com/owncast/owncast |  |  | . |  | project | dichiarato | .vscode/launch.json:12 | Run w/ verbose logging | Debugs the server with verbose logging. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  | `{"tool": "vscode", "type": "go", "request": "launch", "mode": "debug", "program": "${workspaceRoot}", "args": ["-enableDebugFeatures", "-enableVerboseLogging"]}` |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | rests_on | before | in_daodan | env |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | github.com/owncast/owncast | test | ./populateContent.sh | proposal | proposto | Fills a running server with sample content. | The script fills the settings of a server on port 8080 with sample content; nothing in the project calls it. | test/populateContent.sh:10 | `[{"root": ".", "argv": ["go", "run", "main.go"], "declared_in": "README.md:113"}]` | not measured |  |
| debug | owncast-web | web | npm, run, dev | proposal | proposto | Runs the development server with the Node inspector. | next dev runs on Node, whose inspector is the documented way to attach a debugger. | web/package.json:12, web/package.json:68 |  | not measured | `{"NODE_OPTIONS": "--inspect"}` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OWNCAST_PLUGIN_REGISTRY | Address of another plugin catalog. | no | github.com/owncast/owncast | starts | pluginhost/registry.go:49 | no |  | pluginhost/registry.go:42 |  |
| OWNCAST_ALLOW_INTERNAL_FEDERATION | Allows requests to internal addresses, for tests. | no | github.com/owncast/owncast | tests | utils/netutils.go:48 | no | federation with hosts of the local network |  | `[{"where": "script", "at": "test/automated/browser/run.sh:114", "how": "literal"}, {"where": "script", "at": "test/automated/activitypub/dev-up.sh:188", "how": "literal"}]` |
| OWNCAST_INSECURE_SKIP_VERIFY | Skips the check of TLS certificates, for tests. | no | github.com/owncast/owncast | tests | utils/tlsconfig.go:33 | no | HTTPS with test certificates |  | `[{"where": "script", "at": "test/automated/browser/run.sh:115", "how": "literal"}, {"where": "script", "at": "test/automated/activitypub/dev-up.sh:189", "how": "literal"}]` |
| UPDATE_CONTRACT | Makes a test update the plugin contract file. | no | github.com/owncast/owncast | tests | services/plugins/contract_test.go:207 | no | rewrite of the recorded plugin contract |  |  |
| VERSION | Version written into the binary. | no | github.com/owncast/owncast | builds | Dockerfile:22 | no |  | Dockerfile:15 | `[{"where": "dockerfile", "at": "Dockerfile:15", "how": "literal"}]` |
| GIT_COMMIT | Commit written into the binary. | no | github.com/owncast/owncast | builds | Dockerfile:22 | no |  |  | `[{"where": "dockerfile", "at": "Dockerfile:17", "how": "empty"}]` |
| NAME | Name of the platform written into the binary. | no | github.com/owncast/owncast | builds | Dockerfile:22 | no |  | Dockerfile:19 | `[{"where": "dockerfile", "at": "Dockerfile:19", "how": "literal"}, {"where": "dockerfile", "at": "Earthfile:43", "how": "literal"}]` |
| EARTHLY_GIT_HASH | Commit that Earthly provides to the build. | no | github.com/owncast/owncast | builds | Earthfile:82 | no |  |  |  |
| EARTHLY_BUILD_TAG | Tag of the built images. | no |  | builds, release | build/develop/container.sh:12 | no |  | build/develop/container.sh:12 | `[{"where": "ci", "at": ".github/workflows/container.yaml:86", "how": "literal"}]` |
| EARTHLY_BUILD_BRANCH | Branch to check out before the build. | no |  | builds | build/develop/container.sh:20 | no | build of another branch |  |  |
| EARTHLY_PUSH | Makes Earthly push the images. | no |  | release | .github/workflows/container.yaml:87 | no | push of the images |  | `[{"where": "ci", "at": ".github/workflows/container.yaml:87", "how": "literal"}]` |
| GH_CR_PAT | Token for the container registry. | yes |  | release | .github/workflows/container.yaml:58 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/container.yaml:58", "how": "secret"}]` |
| GITHUB_TOKEN | Token for downloads from GitHub and for commits of the workflows. | yes | test/automated/hls, owncast-auth-gate-integration-tests, owncast-browser-tests, github.com/owncast/owncast | tests, prepares, release | test/automated/tools.sh:13 | no | downloads from GitHub above the anonymous limit |  | `[{"where": "ci", "at": ".github/workflows/hls-tests.yml:37", "how": "secret"}, {"where": "ci", "at": ".github/workflows/auth-tests.yml:31", "how": "secret"}, {"where": "ci", "at": ".github/workflows/browser-testing.yml:125", "how": "secret"}, {"where": "ci", "at": ".github/workflows/upgrade-tests.yml:27", "how": "secret"}, {"where": "ci", "at": ".github/workflows/activitypub-tests.yaml:65", "how": "secret"}, {"where": "ci", "at": ".github/workflows/translations.yml:67", "how": "secret"}]` |
| GH_TOKEN | Token for comments on pull requests. | yes |  | release | .github/workflows/storybook-screenshots.yml:146 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/storybook-screenshots.yml:146", "how": "secret"}, {"where": "ci", "at": ".github/workflows/browser-testing.yml:284", "how": "secret"}]` |
| S3_BUCKET | Bucket for the storage tests and the published files. | no | test/automated/hls | tests, release | test/automated/hls/run-s3.sh:6 | no | tests of the S3 storage, and publication of builds and screenshots |  | `[{"where": "ci", "at": ".github/workflows/hls-tests.yml:30", "how": "secret"}, {"where": "ci", "at": ".github/workflows/container.yaml:97", "how": "secret"}, {"where": "ci", "at": ".github/workflows/storybook-screenshots.yml:120", "how": "secret"}, {"where": "ci", "at": ".github/workflows/browser-testing.yml:201", "how": "secret"}]` |
| S3_ACCESS_KEY | Access key of the bucket. | yes | test/automated/hls | tests, release | test/automated/tools.sh:140 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/hls-tests.yml:31", "how": "secret"}, {"where": "ci", "at": ".github/workflows/container.yaml:98", "how": "secret"}, {"where": "ci", "at": ".github/workflows/storybook-screenshots.yml:121", "how": "secret"}, {"where": "ci", "at": ".github/workflows/browser-testing.yml:202", "how": "secret"}]` |
| S3_SECRET | Secret key of the bucket. | yes | test/automated/hls | tests, release | test/automated/tools.sh:140 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/hls-tests.yml:34", "how": "secret"}, {"where": "ci", "at": ".github/workflows/container.yaml:99", "how": "secret"}, {"where": "ci", "at": ".github/workflows/storybook-screenshots.yml:122", "how": "secret"}, {"where": "ci", "at": ".github/workflows/browser-testing.yml:203", "how": "secret"}]` |
| S3_ENDPOINT | Address of the object store. | no | test/automated/hls | tests, release | test/automated/tools.sh:140 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/hls-tests.yml:32", "how": "secret"}, {"where": "ci", "at": ".github/workflows/container.yaml:100", "how": "secret"}, {"where": "ci", "at": ".github/workflows/storybook-screenshots.yml:123", "how": "secret"}, {"where": "ci", "at": ".github/workflows/browser-testing.yml:204", "how": "secret"}]` |
| S3_REGION | Region of the bucket. | no | test/automated/hls | tests, release | test/automated/tools.sh:140 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/hls-tests.yml:33", "how": "secret"}, {"where": "ci", "at": ".github/workflows/container.yaml:101", "how": "secret"}, {"where": "ci", "at": ".github/workflows/storybook-screenshots.yml:124", "how": "secret"}, {"where": "ci", "at": ".github/workflows/browser-testing.yml:205", "how": "secret"}]` |
| AWS_ACCESS_KEY_ID | Access key for the aws command. | yes |  | release | .github/workflows/container.yaml:118 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/container.yaml:118", "how": "reference"}, {"where": "ci", "at": ".github/workflows/storybook-screenshots.yml:131", "how": "reference"}, {"where": "ci", "at": ".github/workflows/browser-testing.yml:217", "how": "reference"}]` |
| AWS_SECRET_ACCESS_KEY | Secret key for the aws command. | yes |  | release | .github/workflows/container.yaml:118 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/container.yaml:118", "how": "reference"}, {"where": "ci", "at": ".github/workflows/storybook-screenshots.yml:131", "how": "reference"}, {"where": "ci", "at": ".github/workflows/browser-testing.yml:217", "how": "reference"}]` |
| AWS_DEFAULT_REGION | Region for the aws command. | no |  | release | .github/workflows/container.yaml:119 | no |  | .github/workflows/container.yaml:119 | `[{"where": "ci", "at": ".github/workflows/container.yaml:119", "how": "reference"}, {"where": "ci", "at": ".github/workflows/storybook-screenshots.yml:132", "how": "reference"}]` |
| CROWDIN_PROJECT_ID | Project on Crowdin. | no |  | release | crowdin.yml:1 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/translations.yml:68", "how": "secret"}]` |
| CROWDIN_PERSONAL_TOKEN | Token for Crowdin. | yes |  | release | crowdin.yml:2 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/translations.yml:69", "how": "secret"}]` |
| BUNDLE_STORYBOOK_OWNCAST_ONLINE | Token that lets CI ask the website repository to publish the components. | yes |  | release | .github/workflows/build-storybook.yml:86 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/build-storybook.yml:86", "how": "secret"}]` |
| NEXT_PUBLIC_API_HOST | Address of the server for the admin's requests. | no | owncast-web | starts, builds | web/utils/apis.ts:6 | yes |  |  | `[{"where": "env file", "at": "web/.env.development", "how": "literal"}, {"where": "env file", "at": "web/.env.production", "how": "literal"}, {"where": "script", "at": "test/automated/activitypub/dev-up.sh:250", "how": "literal"}]` |
| NEXT_PUBLIC_ADMIN_USERNAME | Name of the administrator in development. | no | owncast-web | starts | web/utils/apis.ts:4 | no | automatic sign-in to the admin in development |  | `[{"where": "env file", "at": "web/.env.development", "how": "literal"}]` |
| NEXT_PUBLIC_ADMIN_STREAMKEY | Password of the administrator in development. | yes | owncast-web | starts | web/utils/apis.ts:5 | no | automatic sign-in to the admin in development |  | `[{"where": "env file", "at": "web/.env.development", "how": "literal"}]` |
| OWNCAST_DEV_BACKEND | Server to which the development website proxies. | no | owncast-web | starts | web/next.config.js:9 | no |  | web/next.config.js:9 | `[{"where": "script", "at": "test/automated/activitypub/dev-up.sh:248", "how": "reference"}]` |
| OWNCAST_DEV_DISTDIR | Build folder of a development website. | no | owncast-web | starts | web/next.config.js:118 | no |  | web/next.config.js:118 | `[{"where": "script", "at": "test/automated/activitypub/dev-up.sh:249", "how": "reference"}]` |
| SOURCE_MAPS | Adds source maps to the build. | no | owncast-web | builds | web/next.config.js:78 | no | source maps in production |  |  |
| ANALYZE | Turns on the bundle analyzer. | no | owncast-web | builds | web/next.config.js:106 | no | bundle analysis |  |  |
| NODE_ENV | Mode that Next.js sets. | no | owncast-web | starts, builds | web/pages/_app.tsx:79 | no | service worker of the production site |  |  |
| STATIC_URL | Address of the built Storybook. | no | owncast-web | release | web/.storybook/tools/screenshot-changed-stories.mjs:39 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/storybook-screenshots.yml:109", "how": "literal"}]` |
| BASELINE_URL | Address of the Storybook to compare with. | no | owncast-web | release | web/.storybook/tools/screenshot-changed-stories.mjs:40 | no |  | web/.storybook/tools/screenshot-changed-stories.mjs:40 |  |
| PUBLIC_BASE_URL | Address where the screenshots are published. | no | owncast-web | release | web/.storybook/tools/screenshot-changed-stories.mjs:41 | no |  | web/.storybook/tools/screenshot-changed-stories.mjs:41 | `[{"where": "ci", "at": ".github/workflows/storybook-screenshots.yml:110", "how": "reference"}]` |
| OUT_DIR | Folder of the screenshots. | no | owncast-web | release | web/.storybook/tools/screenshot-changed-stories.mjs:42 | no |  | web/.storybook/tools/screenshot-changed-stories.mjs:42 |  |
| CHROME | Browser that takes the screenshots. | no | owncast-web | release | web/.storybook/tools/screenshot-changed-stories.mjs:45 | no |  | web/.storybook/tools/screenshot-changed-stories.mjs:45 |  |
| CHANGED_FILES | Changed files of the pull request. | no | owncast-web | release | web/.storybook/tools/screenshot-changed-stories.mjs:58 | no | screenshots of the changed stories |  | `[{"where": "ci", "at": ".github/workflows/storybook-screenshots.yml:97", "how": "reference"}]` |
| GITHUB_OUTPUT | File that GitHub Actions gives for step outputs. | no | owncast-web | release | web/.storybook/tools/screenshot-changed-stories.mjs:184 | no | output of the workflow step |  |  |
| CYPRESS_VIDEO | Records the browser tests. | no | owncast-browser-tests | tests | .github/workflows/browser-testing.yml:128 | no | videos of the tests | test/automated/browser/cypress.config.js:74 | `[{"where": "ci", "at": ".github/workflows/browser-testing.yml:128", "how": "literal"}]` |
| CYPRESS_RECORD_KEY | Key that records the runs on Cypress Cloud. | yes | owncast-browser-tests | tests | test/automated/browser/run.sh:101 | no | recording on Cypress Cloud |  | `[{"where": "script", "at": "test/automated/browser/run.sh:34", "how": "literal"}]` |
| GOTOOLCHAIN | Lets Go download the declared toolchain in the build containers. | no | github.com/owncast/owncast, test/automated/api, test/automated/hls, owncast-plugin-integration-tests | builds, tests | Earthfile:20 | no |  |  | `[{"where": "dockerfile", "at": "Earthfile:20", "how": "literal"}, {"where": "dockerfile", "at": "Earthfile:206", "how": "literal"}]` |
| SKIP_BUILD | Skips the web build before the browser tests. | no | owncast-browser-tests | tests | test/automated/browser/run.sh:48 | no | reuse of the existing bundle and dependencies |  | `[{"where": "docs", "at": "test/automated/browser/README.md:22", "how": "literal"}]` |
| CI | Tells the scripts that they run in CI. | no | owncast-browser-tests, github.com/owncast/owncast | tests | test/automated/browser/run.sh:100 | no | recording on Cypress Cloud and no interactive prompts |  | `[{"where": "ci", "at": ".github/workflows/activitypub-tests.yaml:75", "how": "literal"}, {"where": "script", "at": "test/automated/activitypub/run.sh:32", "how": "literal"}]` |
| PLUGIN_SDK_DIR | Folder of a local plugin SDK. | no | owncast-plugin-integration-tests, owncast-auth-gate-integration-tests | tests | test/automated/plugins/run.sh:34 | no | a local checkout of the SDK | test/automated/plugins/run.sh:34 |  |
| PLUGIN_SDK_REPO | Repository of the plugin SDK. | no | owncast-plugin-integration-tests, owncast-auth-gate-integration-tests | tests | test/automated/plugins/run.sh:35 | no |  | test/automated/plugins/run.sh:35 |  |
| PLUGIN_SDK_REF | Branch or commit of the plugin SDK. | no | owncast-plugin-integration-tests, owncast-auth-gate-integration-tests | tests | test/automated/plugins/run.sh:42 | no |  | test/automated/plugins/run.sh:42 |  |
| FAKE_OAUTH_PORT | Port of the fake OAuth provider. | no | owncast-auth-gate-integration-tests | tests | test/automated/auth/fake-oauth-server.mjs:19 | no |  | test/automated/auth/fake-oauth-server.mjs:19 |  |
| BROWSERSTACK_USERNAME | Account on BrowserStack. | no | screenshots | release | test/automated/screenshots/index.js:103 | yes |  |  |  |
| BROWSERSTACK_PASSWORD | Password of the BrowserStack account. | yes | screenshots | release | test/automated/screenshots/index.js:104 | yes |  |  |  |
| BROWSERSTACK_KEY | Key of the BrowserStack tunnel. | yes | screenshots | release | test/automated/screenshots/run.sh:20 | yes |  |  |  |
| TEST_URL | Address to take screenshots of. | no | screenshots | release | test/automated/screenshots/index.js:105 | yes |  |  |  |
| FILE_SUFFIX | Suffix of the screenshot files. | no | screenshots | release | test/automated/screenshots/index.js:106 | yes |  |  | `[{"where": "script", "at": "test/automated/screenshots/run.sh:32", "how": "literal"}]` |
| UPGRADE_TEST_WEB_PORT | Web port of the upgrade test. | no | github.com/owncast/owncast | tests | test/automated/upgrades/run.sh:28 | no |  | test/automated/upgrades/run.sh:28 |  |
| UPGRADE_TEST_RTMP_PORT | RTMP port of the upgrade test. | no | github.com/owncast/owncast | tests | test/automated/upgrades/run.sh:29 | no |  | test/automated/upgrades/run.sh:29 |  |
| PROXY_PORT | Port of the HTTPS proxy of the federation tests. | no | github.com/owncast/owncast | tests, starts | test/automated/activitypub/test-federation.sh:32 | no |  | test/automated/activitypub/test-federation.sh:32 |  |
| SNAC_PORT | Port of the test Fediverse server. | no | github.com/owncast/owncast | tests, starts | test/automated/activitypub/test-federation.sh:33 | no |  | test/automated/activitypub/test-federation.sh:33 |  |
| OWNCAST_PORT | Port of the first server. | no | github.com/owncast/owncast | tests, starts | test/automated/activitypub/test-federation.sh:35 | no |  | test/automated/activitypub/test-federation.sh:35 |  |
| OWNCAST2_PORT | Port of the second server. | no | github.com/owncast/owncast | tests, starts | test/automated/activitypub/test-featured-streams.sh:58 | no |  | test/automated/activitypub/test-featured-streams.sh:58 |  |
| OWNCAST_RTMP_PORT | RTMP port of the first server. | no | github.com/owncast/owncast | tests, starts | test/automated/activitypub/test-featured-streams.sh:63 | no |  | test/automated/activitypub/test-featured-streams.sh:63 |  |
| OWNCAST2_RTMP_PORT | RTMP port of the second server. | no | github.com/owncast/owncast | tests, starts | test/automated/activitypub/test-featured-streams.sh:64 | no |  | test/automated/activitypub/test-featured-streams.sh:64 |  |
| WEB_PORT_A | Port of the first development website. | no | owncast-web | starts | test/automated/activitypub/dev-up.sh:72 | no |  | test/automated/activitypub/dev-up.sh:72 |  |
| WEB_PORT_B | Port of the second development website. | no | owncast-web | starts | test/automated/activitypub/dev-up.sh:73 | no |  | test/automated/activitypub/dev-up.sh:73 |  |
| SKIP_WEB | Starts only the servers. | no | owncast-web | starts | test/automated/activitypub/dev-up.sh:122 | no | start without the development websites |  |  |
| FRESH | Wipes the data of the two servers. | no | github.com/owncast/owncast | starts | test/automated/activitypub/dev-up.sh:152 | no | start with empty data |  |  |
| USER_COUNT | Number of test accounts. | no | github.com/owncast/owncast | tests | test/automated/activitypub/test-federation.sh:29 | no |  | test/automated/activitypub/test-federation.sh:29 | `[{"where": "ci", "at": ".github/workflows/activitypub-tests.yaml:75", "how": "literal"}]` |
| FOLLOW_DELAY | Delay between follows. | no | github.com/owncast/owncast | tests | test/automated/activitypub/test-federation.sh:30 | no |  | test/automated/activitypub/test-federation.sh:30 |  |
| KEEP_RUNNING | Keeps the test servers running. | no | github.com/owncast/owncast | tests | test/automated/activitypub/run.sh:41 | no | servers left running after the test |  | `[{"where": "docs", "at": "test/automated/activitypub/README.md:31", "how": "literal"}]` |
| CLEAR_SHARED_INBOX_PERCENT | Share of the followers without a shared inbox. | no | github.com/owncast/owncast | tests | test/automated/activitypub/test-federation.sh:40 | no |  | test/automated/activitypub/test-federation.sh:40 |  |
| STREAM_INSTANCE | Which server streams in the featured streams test. | no | github.com/owncast/owncast | tests | test/automated/activitypub/test-featured-streams.sh:88 | no |  | test/automated/activitypub/test-featured-streams.sh:88 |  |
| STREAM_KEY | Stream key of the test stream. | yes | github.com/owncast/owncast | tests | test/automated/activitypub/test-featured-streams.sh:73 | no |  | test/automated/activitypub/test-featured-streams.sh:73 |  |
| CERT_DIR | Folder of the test certificates. | no | github.com/owncast/owncast | tests | test/automated/activitypub/test-federation.sh:189 | no |  | test/automated/activitypub/test-federation.sh:189 | `[{"where": "script", "at": "test/automated/activitypub/entrypoint.sh:8", "how": "literal"}]` |
| HOST_UID | User of the host. | no | github.com/owncast/owncast | tests | test/automated/activitypub/entrypoint.sh:22 | no | files given back to the host's user |  | `[{"where": "script", "at": "test/automated/activitypub/run.sh:37", "how": "reference"}]` |
| HOST_GID | Group of the host. | no | github.com/owncast/owncast | tests | test/automated/activitypub/entrypoint.sh:22 | no | files given back to the host's user |  | `[{"where": "script", "at": "test/automated/activitypub/run.sh:37", "how": "reference"}]` |
| SUDO_USER | User that called sudo. | no | github.com/owncast/owncast | prepares | test/automated/activitypub/setup.sh:34 | no |  | test/automated/activitypub/setup.sh:34 |  |
| PORT | Port of the local server to publish through a tunnel. | no | test | starts | test/test-local.sh:22 | no |  | test/test-local.sh:22 |  |
| DOMAIN | Domain of the tunnel. | no | test | starts | test/test-local.sh:33 | no | tunnel with an own domain |  |  |
| WINDIR | Windows folder, to find a font for the test stream. | no | github.com/owncast/owncast | prepares | contrib/ocTestStream.js:156 | no |  | contrib/ocTestStream.js:156 |  |
| PR_NUMBER | Number of the pull request. | no |  | release | .github/workflows/storybook-screenshots.yml:153 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/storybook-screenshots.yml:147", "how": "reference"}, {"where": "ci", "at": ".github/workflows/browser-testing.yml:206", "how": "reference"}]` |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/owncast/owncast | Admin | basic | RequireAdminAuth | The one administrator, whose name is fixed and whose password has a built-in default until it is changed. | webserver/router/router.go:74 | webserver/router/middleware/auth.go:54 | `{"from": "seed", "env": [], "at": "config/defaults.go:54", "user": "admin", "documented_in": "AGENTS.md:52"}` | tests of owncast-browser-tests, tests of test/automated/api, Administrator sign-in, Server settings change |  |
| github.com/owncast/owncast | Admin | basic | adminpassword | The administrator's password set with a command line flag at start. | main.go:59 | webserver/router/middleware/auth.go:54 | `{"from": "seed", "env": [], "at": "main.go:438", "user": "admin"}` | Administrator sign-in |  |
| github.com/owncast/owncast | Admin | basic | ADMIN_STREAMKEY | The development website signs its admin requests with the credentials of its environment file. | web/utils/apis.ts:190 | webserver/router/middleware/auth.go:54 | `{"from": "seed", "env": ["NEXT_PUBLIC_ADMIN_USERNAME", "NEXT_PUBLIC_ADMIN_STREAMKEY"], "at": "config/defaults.go:54", "user": "admin"}` | starts of owncast-web |  |
| github.com/owncast/owncast | Viewer website | token | URL_CHAT_REGISTRATION | An anonymous chat user, created when the page opens; its token identifies the viewer. | web/services/chat-service.ts:40 | services/chat/server.go:360 | `{"from": "registration", "env": [], "at": "webserver/handlers/chat.go:126"}` | Chat registration, Chat message sending, tests of test/automated/api |  |
| github.com/owncast/owncast | Viewer website | external provider | /api/auth/indieauth | A chat user proves the ownership of a website. | web/components/modals/IndieAuthModal/IndieAuthModal.tsx:83 | auth/indieauth/client.go:117 | `{"from": "external", "env": [], "at": "auth/indieauth/client.go:20"}` | Sign-in with IndieAuth | IndieAuth provider |
| github.com/owncast/owncast | Viewer website | external provider | /api/auth/fediverse | A chat user proves a Fediverse account with a one-time code sent to it. | web/components/modals/FediAuthModal/FediAuthModal.tsx:128 | auth/fediverse/fediverse.go:118 | `{"from": "external", "env": [], "at": "auth/fediverse/fediverse.go:73"}` | Sign-in with a Fediverse account | Fediverse servers |
| owncast-browser-tests | Viewer website | external provider | remoteFediverse.tasks | A fake Fediverse account that the browser tests serve. | test/automated/browser/cypress.config.js:65 | auth/fediverse/fediverse.go:118 | `{"from": "fixture", "env": [], "at": "test/automated/browser/cypress/support/remote-fediverse-server.js"}` | tests of owncast-browser-tests | Fediverse servers |
| github.com/owncast/owncast | Viewer website | external provider | loginURL | When a gate plugin is enabled, a visitor signs in as the plugin asks; the tests use a shared password and a fake OAuth provider. | pluginhost/authgate.go:243 | pluginhost/authgate.go:272 | `{"from": "fixture", "env": [], "at": "test/automated/auth/oauth-gate.test.js:118"}` | Visitor check by a gate plugin, tests of owncast-auth-gate-integration-tests | Plugin SDK |
| github.com/owncast/owncast |  | token | RequireExternalAPIAccessToken | A third-party integration with a bearer token created in the admin. | webserver/handlers/integrations.go:12 | webserver/router/middleware/auth.go:194 | `{"from": "registration", "env": [], "at": "webserver/handlers/admin/externalAPIUsers.go:49"}` | Chat message of an integration, System message of an integration |  |
| github.com/owncast/owncast |  | api key | GetStreamKeys | The stream key of the broadcasting software, with a built-in default. | services/rtmp/rtmp.go:69 | services/rtmp/rtmp.go:77 | `{"from": "seed", "env": [], "at": "config/defaults.go:55", "documented_in": "test/ocTestStream.sh:36"}` | Live broadcast, tests of test/automated/hls |  |
| github.com/owncast/owncast |  | certificate | s.Verify | A remote server signs its activities with the HTTP signature of its actor's key. | services/activitypub/inbox/worker.go:27 | services/activitypub/inbox/worker.go:212 | `{"from": "external", "env": [], "at": "services/activitypub/inbox/worker.go:212"}` | Follow received from the Fediverse | Fediverse servers |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| static/web holds 754 tracked files and static/img 102: the first is the committed output of the web build, owned by Pages and static files, and was not read | generated by build/web/bundleWeb.sh and embedded in the binary; its source is web/ |
| web/i18n holds 33 tracked files; the translations were not read | texts that Crowdin fills from web/i18n/en/translation.json |
| webserver/handlers/generated and db/query.sql.go are generated and committed; only the route registrations of generated.gen.go were read | their sources are openapi.yaml and db/query.sql |
| services/plugins/engines holds two compiled WebAssembly engines (javascript, python) whose source is not in the repository | binary files |
| what a plugin does at runtime (hosts it fetches, pages it serves, schedules it asks for) is not on the map | plugins are installed into data/plugins by the streamer; none is in the repository except test fixtures |
| the program that reads /api/yp is taken to be the Owncast Directory | no caller in the repository; the route is written for the directory and is switched off with it |
| test/automated/tools.sh calls /api/admin/update/forcequit, which no route of the server declares | the generated API and the routers have no such path; the script ignores the failure and kills the process |
| no file says where a production server runs or how a tagged release is published | docs/Release.md describes it as manual work; the workflows publish only nightly builds |
| POST /api/admin/disconnect, GET /api/admin/viewers, POST /api/admin/chat/users/ipbans/create, POST /api/admin/config/webserverip and POST /api/metrics/playback have no caller in the web code | no reference in web/; they are API only |
| top-level .design, .well-known, docs (except docs/api), THIRD-PARTY-LICENSES.txt, README.md, AGENTS.md, CLAUDE.md, FEDERATION.md, the lint configurations and .vscode are owned by no node | documentation, editor and lint configuration |
| the root package-lock.json has no package.json and declares no package | left over; not a unit of the toolchain |
| where the Storybook that CI builds is served is known only by address (ui.owncast.online) | another repository (owncast.github.io) publishes it after a repository dispatch |

### Of the graph

| what | class |
| --- | --- |
| the API routes are registered by generated code under a BaseURL that the generated handler leaves empty and the router mounts at /api/: the literal of a route in generated.gen.go has no /api prefix | path_prefix |
| 241 routes come from openapi.yaml, 105 of them OPTIONS; an OPTIONS route calls the same handler as its route, and the middleware answers it before the handler | note |
| chi HandleFunc routes accept every method (method ANY) | method_not_declared |
| every handler name is the function that does the work; the generated router reaches it through a method of ServerInterfaceImpl in webserver/handlers, which adds the authentication | indirect_call |
| the admin's setting routes are posted by shared components: the caller cited is the place that gives the component its path constant, sent_at is where the request leaves | indirect_call |
| web/utils/apis.ts and web/utils/config-constants.tsx build the admin addresses from NEXT_PUBLIC_API_HOST, whose value is in committed environment files that were not opened; in production the website and the API share one origin | address_from_environment |
| routes with no caller in the repository's product code: POST /api/admin/disconnect, GET /api/admin/viewers, POST /api/admin/chat/users/ipbans/create, POST /api/admin/config/webserverip, POST /api/metrics/playback, GET /api/metrics/cmcd, GET /api/plugins/actions, /api/admin/prometheus, every /api/integrations route, GET /api/yp and the federation routes: they are called by others or by the tests | external_caller |
| the calls of the API tests (13 files, about 160 tests), of the plugin, gate and browser tests, of test/populateContent.sh and of the federation scripts to the API are not joined one by one, only a few are listed | not_enumerated |
| actions: 64 controls are listed; the 25 text fields and switches that post one setting each are in the routes with their caller, and navigation links of the admin menu (about 25) are in the pages | not_enumerated |
| Go tests are listed one line per package with the number of files: 145 files in 42 packages | not_enumerated |
| static/web (754 files) is the committed output of the web build, web/i18n (33) holds translations, static/img 101 emoji files, web/.storybook/story-assets 38 images, web/public 94 assets: none of them has entry points of its own | generated_or_data |
| the websocket messages are joined by their type string, CHAT, NAME_CHANGE and COLOR_CHANGE, in services/chat/events/eventtype.go and web/interfaces/socket-events.ts | string_contract |
| plugin host functions (more than 45 owncast_* names in services/plugins/hostfns.go) are a contract with plugins outside the repository, recorded in services/plugins/plugin-contract.json; they are not listed | not_enumerated |
| two modules, test/automated/api and test/automated/hls, declare the same name owncast-test-automation: they are named by their root, with name null and declared_name | duplicate_name |
| test/automated/tools.sh calls /api/admin/update/forcequit, which the server does not declare | route_not_declared |
| web/package.json declares ts-jest and jest-environment-jsdom but not jest itself, and web/jest.config.js transforms with babel-jest: the runner comes with another dependency | undeclared_dependency |
| the code reaches the native sqlite library through cgo: a C compiler is needed to build | note |
| the two WebAssembly engines in services/plugins/engines are binary files without source here | binary |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| github.com/owncast/owncast/tools | the module only pins development tools | tools/tools.go is behind a build tag and imports commands | not_started |
| github.com/owncast/owncast/tools | no test file | the module holds one file of imports | no_tests |
| test | scripts that run against a server, nothing is started | test/package.json declares only dependencies | not_started |
| test | no test file of the package itself | fakeChat.js and userColorsTest.js are scripts | no_tests |
| owncast-load-tests | load scenarios, nothing is started | no start script | not_started |
| owncast-load-tests | the README names artillery run websocketTest.yaml and the plugin artillery-plugin-hls; the first file and the dependency are not in the folder | the documentation is older than the folder, and the declared test script only prints an error | not_established |
| owncast-load-tests | hls.yaml and chatLoadTest.js are started by no declared command | the README names only the two artillery scenarios | not_established |
| test/automated/api | tests that start a server themselves | run.sh starts the server | not_started |
| owncast-browser-tests | tests that start a server themselves | run.sh starts the server; the declared test script only prints an error | not_started |
| owncast-browser-tests | only interface tests | every spec drives a browser | no_unit_tests |
| owncast-browser-tests | test/automated/browser/bot-share-search-scrapers.test.js is run by no command | run.sh runs only the specs of cypress/e2e, and the package has no jest | not_established |
| test/automated/hls | tests that start a server themselves | run.sh starts the server | not_started |
| owncast-plugin-integration-tests | tests that start a server themselves | run.sh starts the server | not_started |
| oauth-gate-test | a plugin, loaded by the server | it is a test fixture | not_started |
| oauth-gate-test | the declared test script has no test file | its behaviour is tested from the gate tests | no_tests |
| oauth-gate-test | the owncast-plugin command and the SDK at ../../../sdks/js | they are in github.com/owncast/plugin-sdk, which the scripts clone | outside_repository |
| native-wasm-test | a plugin, loaded by the server | it is a test fixture | not_started |
| native-wasm-test | no Rust test | its behaviour is tested from native-wasm.test.js | no_tests |
| screenshots | a job that takes screenshots | run.sh is none of the five kinds | not_started |
| screenshots | no test; the declared script only prints an error | the package is a job | no_tests |
| screenshots | a BrowserStack account and its key | run.sh opens a tunnel and index.js asks for screenshots | external_account_required |
| test/automated/hls | a bucket and its keys for run-s3.sh | without S3_BUCKET the script stops without testing | external_account_required |
| owncast-auth-gate-integration-tests | no debug command | nothing declares one for the fake OAuth provider | no_debug |
| github.com/owncast/owncast/tools | no debug command | the module is not started | no_debug |
| test | no debug command | the module is not started | no_debug |
| owncast-load-tests | no debug command | the module is not started | no_debug |
| test/automated/api | no debug command | the module is not started | no_debug |
| owncast-browser-tests | no debug command | the module is not started | no_debug |
| test/automated/hls | no debug command | the module is not started | no_debug |
| owncast-plugin-integration-tests | no debug command | the module is not started | no_debug |
| oauth-gate-test | no debug command | the module is not started | no_debug |
| native-wasm-test | no debug command | the module is not started | no_debug |
| screenshots | no debug command | the module is not started | no_debug |
| owncast-web | Storybook has no tests of its own in the repository; Chromatic compares pictures of the stories | the comparison runs on Chromatic, not from a command | no_ui_tests |
|  | the interface API documentation page is a static file that nothing serves | docs/api/index.html is generated and committed for readers | not_started |
|  | the interface API documentation page has no test | generated file | no_ui_tests |
| owncast-web | the port of next start | the script gives none and the static export is not served that way | port_not_declared |
| owncast-web | web/.env.development (NEXT_PUBLIC_ADMIN_USERNAME, NEXT_PUBLIC_ADMIN_STREAMKEY, NEXT_PUBLIC_API_HOST) and web/.env.production (NEXT_PUBLIC_API_HOST): only the names were read | committed files of values | environment_file |
| github.com/owncast/owncast | default administrator password and default stream key, config/defaults.go:47 and config/defaults.go:54 | built-in defaults until the streamer changes them | secret_in_source |
| github.com/owncast/owncast | default secret of webhooks that existed before the column, persistence/migrations/00005_add_secret_to_webhooks.sql | default value of a migration | secret_in_source |
| github.com/owncast/owncast | the same default credentials in AGENTS.md:52, test/ocTestStream.sh:36, test/populateContent.sh:13, test/automated/tools.sh:164, test/automated/activitypub/dev-up.sh:48, test/automated/browser/cypress/e2e/admin/01-admin_smoke.cy.js:14 and other test helpers | documentation and tests of a fresh server | secret_in_source |
| owncast-browser-tests | the record key of the Cypress project, test/automated/browser/run.sh:34 | written in the script | secret_in_source |
| owncast-web | the Chromatic project token, .github/workflows/chromatic.yml:96 | written in the workflow | secret_in_source |
| owncast-auth-gate-integration-tests | the client secret of the fake OAuth provider, test/automated/auth/fake-oauth-server.mjs:22 | fixture of the tests | secret_in_source |
| github.com/owncast/owncast | the sign-ins with IndieAuth and with a Fediverse account need a site or an account of a third party, outside the tests | the tests serve fake ones | no_test_account |
| github.com/owncast/owncast | make lint, make fmt, make install-hooks, make clean, golangci-lint in CI, shellcheck, actionlint, trivy config, the release steps of container.yaml, redocly build-docs, and the git hooks of lefthook.yml | lint, format, clean, release and documentation | other_kind |
| owncast-web | check, check:lint, check:format, check:unused, typecheck, lint, lint:changed, stylelint, stylelint:changed, format, format:changed, licenses, and in CI eslint, prettier, knip, stylelint, chromatic and screenshot-changed-stories.mjs | lint, format, types, licenses and visual review | other_kind |
| screenshots | run.sh and node index.js | a job that takes screenshots | other_kind |
| test | test-local.sh and contrib/local-test.bat, which publish a local server through a tunnel | neither starts nor tests a module | other_kind |
|  | the publication of the Storybook and the plugin SDK | they are in other repositories (owncast.github.io, plugin-sdk) | outside_repository |
|  | how a tagged release is built and published | docs/Release.md describes manual steps and the workflows publish only nightly builds | not_established |
| github.com/owncast/owncast | test/automated/activitypub/test-following.sh is run by no workflow | the README and the workflow name the other scripts | not_established |
