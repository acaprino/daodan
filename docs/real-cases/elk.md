# Elk (`stack-elk`)

Written by `python benchmarks/system-map/case_pages.py` from the references in `benchmarks/project-model/fixtures/real-stack-elk/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/elk-zone/elk |
| commit | 6b956a6d4a89a676059d83a0b0e59d7165d5f266 |
| licence | MIT |
| why | Nuxt client for Mastodon with a Nuxt docs site in a pnpm workspace; its storage service is chosen by an environment variable |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 81 |
| flows | 44 |
| flow steps | 152 |
| modules | 2 |
| entry points | 173 |
| routes joined to callers | 37 |
| external calls | 136 |
| stores | 26 |
| declared commands | 35 |
| proposed commands | 1 |
| environment variables | 27 |
| of which secret | 6 |
| logins | 4 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Elk | altro |  |  |  | A web client for Mastodon: a Nuxt app with its small server, a service worker and the documentation site. | . | `[{"at": "package.json:2", "has": "@elk-zone/elk"}, {"at": "nuxt.config.ts:286", "has": "A nimble Mastodon web client"}]` |  |  |  |  |  |  |
| Web app | applicazione |  | Elk | Browser | The app the user opens in the browser: timelines, notifications, composing posts, profiles, search and settings; it talks directly to the Mastodon server of the account. | app, locales, public, public-dev, public-staging, shared, config/i18n.ts, config/i18n.config.ts, config/emojis.ts, unocss.config.ts, nuxt.config.ts | `[{"at": "app/app.vue:24", "has": "<NuxtPage />"}, {"at": "package.json:11", "has": "nuxt dev --port 5314"}]` |  |  |  |  |  |  |
| Server | servizio o API |  | Elk | Netlify | The Nitro server of the app: it renders the pages and offers the /api routes that register Elk as an OAuth app on each Mastodon server and exchange the code for the token. It runs on Netlify or in the container of the Docker image. | server, mocks, app/plugins/social.server.ts, app/plugins/setup-head-script.server.ts | `[{"at": "server/utils/shared.ts:22", "has": "useStorage<AppInfo>()"}, {"at": "Dockerfile:60", "has": ".output/server/index.mjs"}]` |  |  |  |  |  |  |
| Service worker | servizio o API |  | Elk | Browser | The service worker of the PWA with the Nuxt module that builds it: it receives push notifications and content shared by the operating system, and serves pages from the cache. | service-worker, modules/pwa, config/pwa.ts | `[{"at": "service-worker/elk-sw.ts:106", "has": "addEventListener('push', onPush)"}, {"at": "config/pwa.ts:10", "has": "filename: 'elk-sw.ts'"}]` |  |  |  |  |  |  |
| Documentation site | applicazione |  | Elk | Browser, Netlify | The site docs.elk.zone, a Nuxt app on Docus: guide, deployment, PWA, privacy and translation status. | docs | `[{"at": "docs/nuxt.config.ts:3", "has": "extends: ['docus']"}, {"at": "docs/nuxt.config.ts:9", "has": "https://docs.elk.zone"}]` |  |  |  |  |  |  |
| Browser storage | database |  | Elk | Browser | What Elk keeps in the user's browser: IndexedDB (keyval-store) for the accounts with their tokens, localStorage for settings, drafts and instance data. | app/utils/elk-idb.ts, app/composables/idb, app/constants/index.ts | `[{"at": "app/utils/elk-idb.ts:15", "has": "indexedDB.open('keyval-store')"}, {"at": "app/composables/users.ts:310", "has": "useLocalStorage<Record<string, T>>(key"}]` |  |  |  |  |  |  |
| Build and release | altro |  | Elk |  | What tests, builds, packages and releases Elk at development time: workflows, tests, scripts, the Docker image and the Netlify configuration. | .github, scripts, tests, Dockerfile, docker-compose.yaml, .dockerignore, netlify.toml, docs/netlify.toml, modules/build-env.ts, modules/emoji-mart-translation.ts, modules/purge-comments.ts, config/env.ts, vitest.config.ts, eslint.config.js | `[{"at": ".github/workflows/ci.yml:36", "has": "pnpm test:ci"}, {"at": "package.json:33", "has": "bumpp && node scripts/release.ts"}]` |  |  |  |  |  |  |
| Sign in | schermata |  | Web app | Browser | The dialog where the user types the address of their Mastodon server and starts the OAuth sign-in. | app/components/user/UserSignIn.vue, app/components/user/UserSignInEntry.vue, app/composables/sign-in.ts | `[{"at": "app/components/user/UserSignIn.vue:92", "has": "@submit.prevent=\"oauth\""}, {"at": "app/components/modal/ModalContainer.vue:59", "has": "<UserSignIn />"}]` |  |  |  |  |  |  |
| Session and accounts | autenticazione |  | Web app |  | The accounts signed in on this browser: sign-in with the received token, the current account, switching, signing out and the guard of the pages that need an account. | app/composables/users.ts, app/plugins/0.setup-users.ts, app/middleware/auth.ts, app/components/user/UserSwitcher.vue, app/components/user/UserPicker.vue, app/components/user/UserDropdown.vue | `[{"at": "app/composables/users.ts:75", "has": "export async function loginTo("}, {"at": "app/middleware/auth.ts:31", "has": "if (!currentUser.value)"}]` |  |  |  |  |  |  |
| Mastodon client | gateway |  | Web app |  | The REST and streaming client to the Mastodon server of the account (masto.js), with the in-memory cache of posts, accounts and hashtags. | app/composables/masto/masto.ts, app/composables/cache.ts, app/composables/paginator.ts | `[{"at": "app/composables/masto/masto.ts:37", "has": "createRestAPIClient({ url, accessToken })"}, {"at": "app/composables/masto/masto.ts:32", "has": "createStreamingAPIClient"}]` |  |  |  |  |  |  |
| Navigation and commands | funzionalità |  | Web app |  | The side menu and the bottom bar, the command palette and the keyboard shortcuts. | app/components/nav, app/components/command, app/composables/command.ts, app/plugins/magic-keys.client.ts, app/layouts | `[{"at": "app/components/nav/NavSide.vue:43", "has": "to=\"/home\""}, {"at": "app/layouts/default.vue:26", "has": "<NavSide command />"}]` |  |  |  |  |  |  |
| Home | schermata |  | Web app | Browser | The home timeline of the account, with the editor of a new post on top. | app/pages/home.vue, app/components/timeline/TimelineHome.vue | `[{"at": "app/pages/home.vue:26", "has": "<TimelineHome v-if=\"isHydrated\" />"}, {"at": "app/components/timeline/TimelineHome.vue:8", "has": "timelines.home.list"}]` |  |  |  |  |  |  |
| Notifications | schermata |  | Web app | Browser | The list of the account's notifications, with the filters by type and the count of the unread ones. | app/pages/notifications.vue, app/pages/notifications, app/components/timeline/TimelineNotifications.vue, app/components/notification/NotificationCard.vue, app/components/notification/NotificationGroupedFollow.vue, app/components/notification/NotificationGroupedLikes.vue, app/components/notification/NotificationPaginator.vue, app/composables/masto/notification.ts | `[{"at": "app/components/timeline/TimelineNotifications.vue:15", "has": "v1.notifications.list(options)"}, {"at": "app/pages/notifications.vue:78", "has": "t('nav.notifications')"}]` |  |  |  |  |  |  |
| Local and federated timelines | schermata |  | Web app | Browser | The public timelines of a server, local and federated: they are read without an account too. | app/pages/[[server]]/public, app/components/timeline/TimelinePublic.vue, app/components/timeline/TimelinePublicLocal.vue | `[{"at": "app/pages/[[server]]/public/local.vue:17", "has": "<TimelinePublicLocal v-if=\"isHydrated\" />"}, {"at": "app/components/timeline/TimelinePublic.vue:4", "has": "timelines.public.list"}]` |  |  |  |  |  |  |
| Explore | schermata |  | Web app | Browser | The trends of the server: posts, news, hashtags and suggested accounts. | app/pages/[[server]]/explore.vue, app/pages/[[server]]/explore | `[{"at": "app/pages/[[server]]/explore/index.vue:9", "has": "v1.trends.statuses.list()"}]` |  |  |  |  |  |  |
| Account profile | schermata |  | Web app | Browser | The profile of an account with its posts, media, followers and followed accounts, and the buttons to follow, mute or block. | app/pages/[[server]]/@[account]/index.vue, app/pages/[[server]]/@[account]/index, app/components/account, app/composables/masto/relationship.ts, app/composables/masto/account.ts | `[{"at": "app/pages/[[server]]/@[account]/index.vue:11", "has": "fetchAccountByHandle(accountName.value)"}, {"at": "app/components/account/AccountFollowButton.vue:83", "has": "toggleFollowAccount(relationship!, account)"}]` |  |  |  |  |  |  |
| Post and thread | schermata |  | Web app | Browser | One post with the replies before and after it, and the actions on it: favorite, boost, bookmark, reply, quote. | app/pages/[[server]]/@[account]/[status].vue, app/pages/[[server]]/status/[status].vue, app/components/status, app/composables/masto/status.ts | `[{"at": "app/pages/[[server]]/@[account]/[status].vue:25", "has": "context.fetch()"}, {"at": "app/components/status/StatusActions.vue:111", "has": "toggleFavourite()"}]` |  |  |  |  |  |  |
| Compose | schermata |  | Web app | Browser | The editor of a post or a thread: text, attachments, poll, visibility, language, scheduling and drafts. | app/pages/compose.vue, app/pages/intent/post.vue, app/components/publish, app/components/tiptap, app/composables/masto/publish.ts, app/composables/masto/statusDrafts.ts, app/composables/thread.ts, app/composables/tiptap.ts, app/composables/tiptap | `[{"at": "app/components/publish/PublishWidget.vue:776", "has": "@click=\"publish\""}, {"at": "app/composables/masto/publish.ts:124", "has": "v1.statuses.create(payload)"}]` |  |  |  |  |  |  |
| Search | schermata |  | Web app | Browser | The search of accounts, hashtags and posts on the server of the account. | app/pages/[[server]]/search.vue, app/components/search, app/composables/masto/search.ts | `[{"at": "app/composables/masto/search.ts:75", "has": "client.value.v2.search.list"}, {"at": "app/components/search/SearchWidget.vue:3", "has": "useSearch(query)"}]` |  |  |  |  |  |  |
| Lists | schermata |  | Web app | Browser | The user's lists: creating, renaming, the accounts in a list and the timeline of a list. | app/pages/[[server]]/lists.vue, app/pages/[[server]]/lists, app/pages/[[server]]/list, app/components/list | `[{"at": "app/pages/[[server]]/lists/index.vue:33", "has": "client.v1.lists.create"}]` |  |  |  |  |  |  |
| Hashtags | schermata |  | Web app | Browser | The followed hashtags and the timeline of one hashtag. | app/pages/hashtags.vue, app/pages/hashtags, app/pages/[[server]]/tags, app/components/tag | `[{"at": "app/pages/[[server]]/tags/[tag].vue:14", "has": "timelines.tag.$select(tagName.value).list()"}, {"at": "app/pages/hashtags/index.vue:9", "has": "followedTags.list"}]` |  |  |  |  |  |  |
| Collections | schermata |  | Web app | Browser | The user's collections of accounts and the ones the user is in. | app/pages/[[server]]/collections.vue, app/pages/[[server]]/collections | `[{"at": "app/pages/[[server]]/collections/index.vue:23", "has": "collections.list()"}]` |  |  |  |  |  |  |
| Conversations | schermata |  | Web app | Browser | The private conversations of the account. | app/pages/conversations.vue, app/components/conversation, app/components/timeline/TimelineConversations.vue | `[{"at": "app/components/timeline/TimelineConversations.vue:2", "has": "v1.conversations.list()"}, {"at": "app/pages/conversations.vue:9", "has": "t('nav.conversations')"}]` |  |  |  |  |  |  |
| Favorites, bookmarks and pinned posts | schermata |  | Web app | Browser | The lists of the posts the user favorited, bookmarked or pinned on the profile. | app/pages/favourites.vue, app/pages/bookmarks.vue, app/pages/pinned.vue, app/components/timeline/TimelineFavourites.vue, app/components/timeline/TimelineBookmarks.vue, app/components/timeline/TimelinePinned.vue | `[{"at": "app/components/timeline/TimelineFavourites.vue:2", "has": "v1.favourites.list()"}, {"at": "app/components/timeline/TimelineBookmarks.vue:2", "has": "v1.bookmarks.list()"}]` |  |  |  |  |  |  |
| Scheduled posts | schermata |  | Web app | Browser | The posts waiting to be published at a chosen time, which can be cancelled. | app/pages/scheduled-posts.vue, app/components/timeline/TimelineScheduledPosts.vue, app/components/timeline/TimelineScheduledPostsPaginator.vue, app/components/status/StatusScheduledCard.vue | `[{"at": "app/components/timeline/TimelineScheduledPosts.vue:2", "has": "v1.scheduledStatuses.list()"}]` |  |  |  |  |  |  |
| Blocked and muted users and domains | schermata |  | Web app | Browser | The lists of the blocked accounts, the muted accounts and the blocked domains. | app/pages/blocks.vue, app/pages/mutes.vue, app/pages/domain_blocks.vue, app/components/timeline/TimelineBlocks.vue, app/components/timeline/TimelineMutes.vue, app/components/timeline/TimelineDomainBlocks.vue | `[{"at": "app/components/timeline/TimelineBlocks.vue:2", "has": "v1.blocks.list()"}, {"at": "app/components/timeline/TimelineDomainBlocks.vue:3", "has": "v1.domainBlocks.list()"}]` |  |  |  |  |  |  |
| Settings | schermata |  | Web app | Browser | The settings of the app and of the account, in sections. | app/pages/settings.vue, app/pages/settings, app/components/settings, app/composables/settings | `[{"at": "app/pages/settings.vue:9", "has": "t('nav.settings')"}, {"at": "app/composables/settings/storage.ts:10", "has": "useUserLocalStorage<UserSettings>(STORAGE_KEY_SETTINGS"}]` |  |  |  |  |  |  |
| Profile settings | schermata |  | Settings | Browser | Display name, bio, images, fields and featured hashtags of the profile. | app/pages/settings/profile, app/components/settings/SettingsProfileMetadata.vue | `[{"at": "app/pages/settings/profile/appearance.vue:63", "has": "updateCredentials"}]` |  |  |  |  |  |  |
| Interface settings | schermata |  | Settings | Browser | Font size, light or dark mode, theme colour and the buttons of the bottom bar. | app/pages/settings/interface, app/components/settings/SettingsThemeColors.vue, app/components/settings/SettingsColorMode.vue, app/components/settings/SettingsFontSize.vue, app/components/settings/SettingsBottomNav.vue | `[{"at": "app/components/settings/SettingsThemeColors.vue:65", "has": "@click=\"updateTheme(theme)\""}]` |  |  |  |  |  |  |
| Notification settings | schermata |  | Settings | Browser | Turning push notifications on and choosing which alerts to receive. | app/pages/settings/notifications, app/components/notification/NotificationPreferences.client.vue, app/components/notification/NotificationEnablePushNotification.client.vue, app/components/notification/NotificationSubscribePushNotificationError.vue | `[{"at": "app/components/notification/NotificationPreferences.client.vue:15", "has": "usePushManager()"}, {"at": "app/pages/settings/notifications/index.vue:30", "has": "settings.notifications.push_notifications.label"}]` |  |  |  |  |  |  |
| Language settings | schermata |  | Settings | Browser | The display language and the languages for which the translation of posts is not offered. | app/pages/settings/language, app/components/settings/SettingsLanguage.vue, app/components/settings/SettingsTranslations.vue | `[{"at": "app/pages/settings/language/index.vue:27", "has": "settings.language.display_language"}]` |  |  |  |  |  |  |
| Preferences | schermata |  | Settings | Browser | The switches of the app's behaviour: hidden counters, autoplay, zen mode, experimental features. | app/pages/settings/preferences | `[{"at": "app/pages/settings/preferences/index.vue:15", "has": "settings.preferences.label"}]` |  |  |  |  |  |  |
| Logged in users | schermata |  | Settings | Browser | The list of the signed-in accounts, with the export and the import of their tokens. | app/pages/settings/users | `[{"at": "app/pages/settings/users/index.vue:83", "has": "@click=\"exportTokens\""}]` |  |  |  |  |  |  |
| About | schermata |  | Settings | Browser | Version and commit of the build, links to the documentation and the code, sponsors and the team. | app/pages/settings/about, app/composables/about.ts, app/components/settings/SettingsSponsorsList.vue | `[{"at": "app/pages/settings/about/index.vue:36", "has": "settings.about.version"}]` |  |  |  |  |  |  |
| Push notifications | funzionalità |  | Web app |  | The subscription of the browser to Web Push and its registration on the Mastodon server of the account. | app/composables/push-notifications | `[{"at": "app/composables/push-notifications/createPushSubscription.ts:129", "has": "v1.push.subscription.create"}, {"at": "app/composables/push-notifications/createPushSubscription.ts:100", "has": "registration.pushManager.subscribe"}]` |  |  |  |  |  |  |
| Post translation | funzionalità |  | Web app |  | The translation of the text of a post: with the browser's own translation API where it exists, otherwise with the service configured in translateApi. | app/composables/masto/translate.ts, app/components/status/StatusTranslation.vue | `[{"at": "app/composables/masto/translate.ts:81", "has": "config.public.translateApi"}, {"at": "app/components/status/StatusTranslation.vue:37", "has": "@click=\"toggleTranslation\""}]` |  |  |  |  |  |  |
| Share with Elk | schermata |  | Web app | Browser | The page shown to who shares content to Elk without a signed-in account, and the link between the page and the service worker. | app/pages/share-target.vue, app/composables/web-share-target.ts | `[{"at": "app/pages/share-target.vue:9", "has": "useWebShareTarget()"}, {"at": "app/composables/web-share-target.ts:15", "has": "ready-to-receive"}]` |  |  |  |  |  |  |
| Report | schermata |  | Web app | Browser | The dialog to report an account or a post to the moderators of the server. | app/components/report | `[{"at": "app/components/report/ReportModal.vue:60", "has": "v1.reports.create"}]` |  |  |  |  |  |  |
| Install and update prompts | schermata |  | Web app | Browser | The boxes that offer to install the app or to move to the new version. | app/components/pwa | `[{"at": "app/components/pwa/PwaPrompt.client.vue:12", "has": "updateServiceWorker()"}, {"at": "app/components/pwa/PwaInstallPrompt.client.vue:13", "has": "$pwa?.install()"}]` |  |  |  |  |  |  |
| Permalinks | funzionalità |  | Web app |  | The middleware that, from an address with the server in its path, finds the post or the account on the instance of the signed-in user. | app/middleware/1.permalink.global.ts, app/middleware/2.single-instance.global.ts, app/pages/[...permalink].vue, app/composables/masto/routes.ts | `[{"at": "app/middleware/1.permalink.global.ts:46", "has": "v2.search.list({ q: `https:/${to.fullPath}`"}]` |  |  |  |  |  |  |
| Interface translations | funzionalità |  | Web app |  | The texts of the interface in the available languages and their configuration. | locales, config/i18n.ts, config/i18n.config.ts, app/plugins/setup-i18n.ts, app/utils/i18n.ts, app/composables/i18n.ts | `[{"at": "nuxt.config.ts:332", "has": "langDir: '../locales'"}]` |  |  |  |  |  |  |
| Post content rendering | funzionalità |  | Web app |  | The parsing of the HTML of a post and its rendering as components: mentions, hashtags, emojis, code blocks. | app/composables/content-parse.ts, app/composables/content-render.ts, app/components/content | `[{"at": "app/composables/content-parse.ts:112", "has": "export function parseMastodonHTML("}, {"at": "app/composables/content-render.ts:32", "has": "export function contentToVNode("}]` |  |  |  |  |  |  |
| Emojis | funzionalità |  | Web app |  | The custom emojis of the server, kept one day in the browser, and the icons of the standard emojis. | app/composables/emojis.ts, config/emojis.ts, app/components/emoji | `[{"at": "app/composables/emojis.ts:23", "has": "v1.customEmojis.list()"}]` |  |  |  |  |  |  |
| OAuth sign-in routes | servizio o API |  | Server |  | The two routes of the sign-in: the first answers the authorize URL of the Mastodon server, the second receives the code and exchanges it for the token. | server/api/[server]/login.ts, server/api/[server]/oauth/[origin].ts | `[{"at": "server/api/[server]/login.ts:33", "has": "/oauth/authorize?"}, {"at": "server/api/[server]/oauth/[origin].ts:33", "has": "/oauth/token"}]` | POST /api/[server]/login, GET /api/[server]/oauth/[origin] |  |  |  |  |  |
| Known servers list | servizio o API |  | Server |  | The route that lists the Mastodon servers Elk is already registered on, for the autocomplete of the sign-in dialog. | server/api/list-servers.ts | `[{"at": "server/api/list-servers.ts:5", "has": "listServers()"}]` | GET /api/list-servers |  |  |  |  |  |
| Registered apps cleanup | servizio o API |  | Server |  | The route, guarded by the admin key, that deletes the registered apps of one server. | server/api/[server]/clear.ts | `[{"at": "server/api/[server]/clear.ts:11", "has": "deleteApp(server)"}]` | GET /api/[server]/clear |  |  |  |  |  |
| OAuth app registry | funzionalità |  | Server |  | It registers Elk as an app on the Mastodon server at the first request and keeps its credentials in the storage chosen at build (fs, Cloudflare KV, Vercel KV or memory). | server/utils/shared.ts, server/cache-driver.ts | `[{"at": "server/utils/shared.ts:92", "has": "export async function getApp("}, {"at": "server/utils/shared.ts:26", "has": "storage.mount('servers', fs("}]` |  |  |  |  |  |  |
| Registered app | entità |  | Server | Server data folder, Cloudflare Workers KV, Vercel KV | The credentials of the OAuth app Elk has on a Mastodon server, one per server and origin. | shared/types/index.ts::AppInfo, store:servers/servers:v4 | `[{"at": "shared/types/index.ts:5", "has": "export interface AppInfo"}, {"at": "server/utils/shared.ts:94", "has": "servers:v4:${server}:${host}.json"}]` |  |  |  |  |  |  |
| Server-side rendering | funzionalità |  | Server |  | What runs only when the server renders a page: the head script that applies the settings and the redirect of crawlers; the modules of mocks stand in, in the server bundle, for browser-only libraries. | app/plugins/social.server.ts, app/plugins/setup-head-script.server.ts, mocks | `[{"at": "app/plugins/social.server.ts:17", "has": "sendRedirect("}, {"at": "nuxt.config.ts:253", "has": "./mocks/tiptap.ts"}]` |  |  |  |  |  |  |
| Incoming push notifications | funzionalità |  | Service worker |  | The part of the service worker that receives a push message, reads its detail from the Mastodon server and shows the system notification; on a click it opens the page. | service-worker/web-push-notifications.ts, service-worker/notification.ts | `[{"at": "service-worker/web-push-notifications.ts:18", "has": "export function onPush("}, {"at": "service-worker/web-push-notifications.ts:38", "has": "export function onNotificationClick("}]` |  |  |  |  |  |  |
| Shared content receiver | funzionalità |  | Service worker |  | The part of the service worker that intercepts POST /web-share-target and passes text and files to the editor. | service-worker/share-target.ts | `[{"at": "service-worker/share-target.ts:17", "has": "/web-share-target"}]` |  |  |  |  |  |  |
| Offline cache | funzionalità |  | Service worker |  | The precaching of the app's files and the rules that serve pages, manifests and emojis from the cache. | service-worker/elk-sw.ts, service-worker/precache.ts | `[{"at": "service-worker/elk-sw.ts:23", "has": "precacheAndRoute(entries)"}, {"at": "service-worker/elk-sw.ts:101", "has": "NavigationRoute("}]` |  |  |  |  |  |  |
| Web app manifest | funzionalità |  | Service worker |  | The manifests of the PWA, one per language and theme, with the shortcuts and the share target. | modules/pwa/i18n.ts, modules/pwa/index.ts, modules/pwa/config.ts | `[{"at": "modules/pwa/index.ts:99", "has": "manifest-${wm}.webmanifest"}, {"at": "modules/pwa/i18n.ts:119", "has": "action: '/web-share-target'"}]` |  |  |  |  |  |  |
| Service worker registration | funzionalità |  | Service worker |  | The plugin that registers the service worker in the page and exposes install and update ($pwa). | modules/pwa/runtime/pwa-plugin.client.ts, config/pwa.ts | `[{"at": "modules/pwa/runtime/pwa-plugin.client.ts:43", "has": "useRegisterSW({"}]` |  |  |  |  |  |  |
| Hourly update check | lavoro a orario |  | Service worker |  | Every hour, when online, it asks for the service worker file and updates its registration. | modules/pwa/runtime/pwa-plugin.client.ts::registerPeriodicSync | `[{"at": "modules/pwa/runtime/pwa-plugin.client.ts:37", "has": "60 * 60 * 1000"}]` |  |  |  |  |  |  |
| Guide pages | schermata |  | Documentation site | Browser | The pages of the site: introduction, features, contributing, sponsoring, deployment on Netlify, PWA and privacy. | docs/content, docs/app.config.ts | `[{"at": "docs/content/index.md:3", "has": "Elk - A Nimble Mastodon Web Client"}]` |  |  |  |  |  |  |
| Translation status | schermata |  | Documentation site | Browser | The table, in the contributing page, of the translated, missing and outdated keys of each language. | docs/app/components/content/TranslationState.vue, docs/types.ts | `[{"at": "docs/app/components/content/TranslationState.vue:4", "has": "translation-status.json"}]` |  |  |  |  |  |  |
| Logged-in account | entità |  | Browser storage | Browser storage | An account the user signed in with: server, token, account data, VAPID key and push subscription. | shared/types/index.ts::UserLogin, store:keyval-store/elk-users | `[{"at": "shared/types/index.ts:15", "has": "export interface UserLogin"}, {"at": "app/constants/index.ts:13", "has": "STORAGE_KEY_USERS = 'elk-users'"}]` |  |  |  |  |  |  |
| User settings | entità |  | Browser storage | Browser storage | The settings of the app for each account: preferences, theme, font size, language. | app/composables/settings/definition.ts::UserSettings, store:localStorage/elk-settings | `[{"at": "app/composables/settings/definition.ts:42", "has": "export interface UserSettings"}, {"at": "app/constants/index.ts:18", "has": "STORAGE_KEY_SETTINGS = 'elk-settings'"}]` |  |  |  |  |  |  |
| Draft | entità |  | Browser storage | Browser storage | A post not yet published: text, uploaded attachments and options, per account and per editor. | shared/types/index.ts::DraftItem, store:localStorage/elk-drafts | `[{"at": "shared/types/index.ts:46", "has": "export interface DraftItem"}, {"at": "app/constants/index.ts:12", "has": "STORAGE_KEY_DRAFTS = 'elk-drafts'"}]` |  |  |  |  |  |  |
| Instance | entità |  | Browser storage | Browser storage | The local copy of the data of a Mastodon server: version, limits of posts and attachments, streaming address. | app/composables/users.ts::instanceStorage, store:localStorage/elk-servers | `[{"at": "app/composables/users.ts:23", "has": "STORAGE_KEY_SERVERS"}, {"at": "app/constants/index.ts:14", "has": "STORAGE_KEY_SERVERS = 'elk-servers'"}]` |  |  |  |  |  |  |
| CI checks | funzionalità |  | Build and release |  | The workflow that on every push and pull request to main runs the Vitest tests, the lint and the type check. | .github/workflows/ci.yml, .github/workflows/semantic-pull-request.yml, tests, vitest.config.ts, eslint.config.js | `[{"at": ".github/workflows/ci.yml:36", "has": "pnpm test:ci"}, {"at": ".github/workflows/ci.yml:43", "has": "pnpm test:typecheck"}]` |  |  |  |  |  |  |
| Docker image | funzionalità |  | Build and release |  | The Dockerfile that builds and starts Elk's server, the compose file to host it and the workflow that publishes the image. | Dockerfile, docker-compose.yaml, .dockerignore, .github/workflows/docker.yml | `[{"at": "Dockerfile:32", "has": "pnpm build"}, {"at": ".github/workflows/docker.yml:48", "has": "docker/build-push-action"}]` |  |  |  |  |  |  |
| Release | funzionalità |  | Build and release |  | The script that resets the release branch to main and the workflow that writes the release notes on every v* tag. | .github/workflows/release.yml, scripts/release.ts | `[{"at": "scripts/release.ts:14", "has": "git.push(['--force'])"}, {"at": ".github/workflows/release.yml:24", "has": "npx changelogithub"}]` |  |  |  |  |  |  |
| Netlify deploy | funzionalità |  | Build and release |  | The configuration with which Netlify builds and publishes the app and the documentation site. | netlify.toml, docs/netlify.toml, public/_redirects | `[{"at": "netlify.toml:3", "has": "pnpm run build"}, {"at": "docs/netlify.toml:3", "has": "pnpm generate"}]` |  |  |  |  |  |  |
| Preparation scripts | funzionalità |  | Build and release |  | The scripts that generate files of the project: emoji icons, themes, translation status, team avatars, PWA icons. | scripts/prepare.ts, scripts/prepare-translation-status.ts, scripts/generate-themes.ts, scripts/cleanup-translations.ts, scripts/avatars.ts, scripts/generate-pwa-icons.ts | `[{"at": "package.json:21", "has": "node scripts/prepare-translation-status.ts && node scripts/prepare.ts"}]` |  |  |  |  |  |  |
| Build modules | funzionalità |  | Build and release |  | The Nuxt modules that at build work out environment, version and commit, pick the icons of the environment and clean the produced code. | modules/build-env.ts, modules/emoji-mart-translation.ts, modules/purge-comments.ts, config/env.ts | `[{"at": "modules/build-env.ts:25", "has": "appConfig.buildInfo = buildInfo"}, {"at": "config/env.ts:28", "has": "process.env.CONTEXT === 'deploy-preview'"}]` |  |  |  |  |  |  |
| User | attore | external |  |  | Who uses Elk with one or more Mastodon accounts, or reads the public timelines without an account. |  | `[{"at": "app/components/user/UserSignIn.vue:92", "has": "@submit.prevent=\"oauth\""}]` |  | app/components/user/UserSignIn.vue:92, app/components/nav/NavSide.vue:43 |  |  |  |  |
| Instance operator | attore | external |  |  | Who hosts an instance of Elk and knows its admin key. |  | `[{"at": "server/api/[server]/clear.ts:8", "has": "useRuntimeConfig().adminKey"}]` |  | server/api/[server]/clear.ts:8 |  |  |  |  |
| Developer | attore | external |  |  | Who works on the repository: installs, prepares the generated files and releases. |  | `[{"at": "package.json:33", "has": "\"release\": \"bumpp && node scripts/release.ts\""}]` |  | package.json:33, package.json:21 |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser, or the installed PWA, in which the app, the service worker and the documentation site run. |  | `[{"at": "nuxt.config.ts:272", "has": "viewport: 'width=device-width"}]` |  | nuxt.config.ts:272, modules/pwa/i18n.ts:119, docs/nuxt.config.ts:3 |  |  |  |  |
| Mastodon | servizio o API | external |  |  | The Mastodon (or compatible) server of the account: Elk is a client of it and has no post data of its own. |  | `[{"at": "nuxt.config.ts:178", "has": "defaultServer: 'm.webtoo.ls'"}, {"at": "server/utils/shared.ts:58", "has": "/api/v1/apps"}]` |  | nuxt.config.ts:178, app/composables/masto/masto.ts:37, server/utils/shared.ts:58, service-worker/notification.ts:15 | piattaforma di integrazione | the social server the user names: it gives the identity and holds posts, notifications and relationships | OAuth from Elk's server, then REST API, WebSocket streaming and Web Push from the browser |  |
| LibreTranslate | servizio o API | external |  |  | The translation service the app calls when the browser has no translation API of its own; the address is a setting, empty in the repository. |  | `[{"at": "nuxt.config.ts:174", "has": "LibreTranslate"}, {"at": "app/composables/masto/translate.ts:81", "has": "config.public.translateApi"}]` |  | nuxt.config.ts:176, app/composables/masto/translate.ts:81 | provider | translation of posts | POST from the browser to the address configured in translateApi |  |
| Cloudflare Workers KV | database | external |  |  | The key-value namespace where the server keeps the registered apps when the driver is cloudflare (the default in CI). |  | `[{"at": "server/utils/shared.ts:30", "has": "cached(kv({"}, {"at": "nuxt.config.ts:156", "has": "isCI ? 'cloudflare' : 'fs'"}]` |  | server/utils/shared.ts:30, nuxt.config.ts:156, .env.example:8 | provider | store of the registered OAuth apps, in production | KV HTTP API through the unstorage driver | cloudflare |
| Vercel KV | database | external |  |  | The key-value store used when the driver is vercel. |  | `[{"at": "server/utils/shared.ts:38", "has": "vercelKVDriver({"}, {"at": "package.json:71", "has": "@vercel/kv"}]` |  | server/utils/shared.ts:38, package.json:71 | provider | store of the registered OAuth apps, as an alternative | vercel-kv driver of unstorage | vercel.kv |
| Netlify | servizio o API | external |  |  | The platform that builds and hosts elk.zone and docs.elk.zone. |  | `[{"at": "netlify.toml:3", "has": "command = \"pnpm run build\""}, {"at": "config/env.ts:7", "has": "provided by Netlify"}]` |  | netlify.toml:1, docs/netlify.toml:1, config/env.ts:28 | provider | hosting of the app and of the documentation site | build and publish from the repository, with the variables of the deploy context | netlify |
| Github Actions | servizio o API | external |  |  | The service that runs the workflows of the repository. |  | `[{"at": ".github/workflows/ci.yml:17", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/ci.yml:1, .github/workflows/docker.yml:1, .github/workflows/release.yml:1 | provider | runs tests, lint, the image build and the release | workflows started by pushes, pull requests and tags | github.actions |
| GitHub Container Registry | servizio o API | external |  |  | The registry ghcr.io where the workflow publishes the image for amd64 and arm64. |  | `[{"at": ".github/workflows/docker.yml:32", "has": "ghcr.io/${{ github.repository }}"}]` |  | .github/workflows/docker.yml:32, .github/workflows/docker.yml:43 | provider | registry of Elk's Docker images | image push from the workflow |  |
| GitHub | servizio o API | external |  |  | The repository on GitHub: it receives the release branch and the release notes, and gives the avatars of the team members. |  | `[{"at": ".github/workflows/release.yml:24", "has": "npx changelogithub"}, {"at": "scripts/avatars.ts:25", "has": "https://github.com/${github}.png"}]` |  | .github/workflows/release.yml:24, scripts/release.ts:14, scripts/avatars.ts:25 | provider | repository, release notes and avatars of the team | git push, changelogithub in the workflow and HTTP requests for the avatars | github |
| Server data folder | filesystem | external |  |  | The folder on disk where the server keeps the registered apps when the driver is fs: node_modules/.cache/app locally, /elk/data in the container. |  | `[{"at": "nuxt.config.ts:182", "has": "fsBase: 'node_modules/.cache/app'"}, {"at": "Dockerfile:55", "has": "NUXT_STORAGE_FS_BASE='/elk/data'"}]` |  | nuxt.config.ts:182, Dockerfile:55, docker-compose.yaml:10 |  |  |  |  |
| Exported tokens file | filesystem | external |  |  | The JSON file with the accounts and their tokens that the user downloads from the browser and can import again. |  | `[{"at": "app/pages/settings/users/index.vue:30", "has": "elk-users-tokens-"}]` |  | app/pages/settings/users/index.vue:30, app/pages/settings/users/index.vue:36 |  |  |  |  |

## 4. Flows

### Sign-in with a Mastodon account

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Sign in, OAuth sign-in routes, OAuth app registry, Registered app, Mastodon, Session and accounts, Mastodon client, Logged-in account, Home |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | submit of the form with the server address |
| rotta | OAuth sign-in routes | GET /api/[server]/oauth/[origin], where Mastodon redirects after the authorization |

**Effects**

| node | what |
| --- | --- |
| Logged-in account | account and token saved in the browser |
| Home | home timeline of the account |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Sign in | address of the Mastodon server | attiva | app/components/user/UserSignIn.vue:92 | @submit.prevent="oauth" |
| 2 | Sign in | OAuth sign-in routes | origin, language and chosen server | chiama | app/composables/sign-in.ts:41 | publicServer.value}/login` |
| 3 | OAuth sign-in routes | OAuth app registry | origin and server | chiama | server/api/[server]/login.ts:15 | getApp(origin, server) |
| 4 | Registered app | OAuth app registry | app already registered for that server | legge | server/utils/shared.ts:98 | storage.getItem(key |
| 5 | OAuth app registry | Mastodon | registration of the Elk app | chiama | server/utils/shared.ts:58 | /api/v1/apps |
| 6 | OAuth app registry | Registered app | credentials of the app | scrive | server/utils/shared.ts:102 | storage.setItem(key, appInfo |
| 7 | Sign in | Mastodon | authorization request | trasferisce | app/composables/sign-in.ts:50 | location.href = href |
| 8 | Mastodon | OAuth sign-in routes | authorization code | chiama | server/api/[server]/oauth/[origin].ts:24 | const { code } = getQuery(event) |
| 9 | OAuth sign-in routes | Mastodon | code in exchange for the token | chiama | server/api/[server]/oauth/[origin].ts:33 | /oauth/token |
| 10 | OAuth sign-in routes | Session and accounts | server, token and VAPID key | trasferisce | server/api/[server]/oauth/[origin].ts:48 | /signin/callback? |
| 11 | Session and accounts | Mastodon client | server and token | chiama | app/composables/users.ts:80 | mastoLogin(masto, user) |
| 12 | Mastodon client | Mastodon | request of the instance data | chiama | app/composables/masto/masto.ts:41 | v2.instance.fetch() |
| 13 | Session and accounts | Mastodon | credentials check | chiama | app/composables/users.ts:166 | verifyCredentials() |
| 14 | Session and accounts | Logged-in account | account with its token | scrive | app/plugins/0.setup-users.ts:41 | useAsyncIDBKeyval<UserLogin[]>(STORAGE_KEY_USERS |
| 15 | Session and accounts | Home | move to the home page | attiva | app/pages/home.vue:10 | router.push('/home') |

### Sign-out from an account

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Session and accounts, Mastodon, Logged-in account, Mastodon client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Session and accounts | Sign out entry of the accounts menu |

**Effects**

| node | what |
| --- | --- |
| Mastodon | push subscription removed for the account |
| Logged-in account | account and token removed from the browser |
| Mastodon client | client created again for the remaining account or the public server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Session and accounts | click on Sign out | attiva | app/components/user/UserSwitcher.vue:61 | @click="signOut" |
| 2 | Session and accounts | Mastodon | removal of the push subscription | chiama | app/composables/users.ts:228 | v1.push.subscription.remove() |
| 3 | Session and accounts | Logged-in account | account removed from the list | scrive | app/composables/users.ts:270 | users.value.splice(index, 1) |
| 4 | Session and accounts | Mastodon client | next account or the public server | chiama | app/composables/users.ts:279 | loginTo(masto, currentUser.value |

### Account switch

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Session and accounts, Mastodon client, Mastodon |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Session and accounts | click on another signed-in account |

**Effects**

| node | what |
| --- | --- |
| Mastodon client | client to the server of the chosen account, pages rendered again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Session and accounts | chosen account | attiva | app/components/user/UserSwitcher.vue:40 | @click="clickUser(user)" |
| 2 | Session and accounts | Mastodon client | server and token of the chosen account | chiama | app/composables/users.ts:234 | loginTo(masto, user) |
| 3 | Session and accounts | Mastodon | credentials check | chiama | app/composables/users.ts:166 | verifyCredentials() |

### Server suggestions in the sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Sign in, Known servers list, OAuth app registry, Registered app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | opening of the sign-in dialog |

**Effects**

| node | what |
| --- | --- |
| Sign in | autocomplete of the address with the known servers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sign in | Known servers list | request of the list | chiama | app/components/user/UserSignIn.vue:82 | '/api/list-servers' |
| 2 | Known servers list | OAuth app registry | request of the servers | chiama | server/api/list-servers.ts:5 | listServers() |
| 3 | Registered app | OAuth app registry | keys of the registered apps | legge | server/utils/shared.ts:123 | storage.getKeys('servers:v4:') |

### Home timeline reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Navigation and commands, Home, Mastodon |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation and commands | Home entry of the menu |

**Effects**

| node | what |
| --- | --- |
| Home | home posts shown and kept up to date |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Navigation and commands | click on Home | attiva | app/components/nav/NavSide.vue:43 | to="/home" |
| 2 | Navigation and commands | Home | path /home | attiva | app/components/nav/NavSide.vue:43 | $t('nav.home') |
| 3 | Home | Mastodon | request of the home posts | chiama | app/components/timeline/TimelineHome.vue:8 | v1.timelines.home.list |
| 4 | Mastodon | Home | new posts by streaming | trasferisce | app/components/timeline/TimelineHome.vue:9 | client.user.subscribe() |

### Public timelines reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Navigation and commands, Local and federated timelines, Mastodon |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation and commands | Local and Federated entries of the menu |

**Effects**

| node | what |
| --- | --- |
| Local and federated timelines | public posts of the server shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Navigation and commands | click on Local or Federated | attiva | app/components/nav/NavSide.vue:64 | $t('nav.local') |
| 2 | Navigation and commands | Local and federated timelines | path of the timeline on the current server | attiva | app/components/nav/NavSide.vue:64 | /public/local |
| 3 | Local and federated timelines | Mastodon | request of the public posts | chiama | app/components/timeline/TimelinePublicLocal.vue:4 | v1.timelines.public.list({ limit: 30, local: true }) |
| 4 | Mastodon | Local and federated timelines | new posts by streaming | trasferisce | app/components/timeline/TimelinePublicLocal.vue:5 | client.public.local.subscribe() |

### Trends exploration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Navigation and commands, Explore, Mastodon |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation and commands | Explore entry of the menu |

**Effects**

| node | what |
| --- | --- |
| Explore | trending posts, news, hashtags and accounts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Navigation and commands | click on Explore | attiva | app/components/nav/NavSide.vue:63 | $t('nav.explore') |
| 2 | Navigation and commands | Explore | path of Explore, with the last tab seen | attiva | app/components/nav/NavSide.vue:63 | :to="exploreLink" |
| 3 | Explore | Mastodon | request of the trending posts | chiama | app/pages/[[server]]/explore/index.vue:9 | v1.trends.statuses.list() |

### Post reading with its thread

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Post and thread, Mastodon client, Mastodon |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Post and thread | opening of a post from a timeline |

**Effects**

| node | what |
| --- | --- |
| Post and thread | post with its thread |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Post and thread | Mastodon client | id of the post | chiama | app/pages/[[server]]/@[account]/[status].vue:19 | fetchStatus(id.value, true) |
| 2 | Mastodon client | Mastodon | request of the post | chiama | app/composables/cache.ts:28 | v1.statuses.$select(id).fetch() |
| 3 | Post and thread | Mastodon | request of the replies before and after | chiama | app/pages/[[server]]/@[account]/[status].vue:25 | context.fetch() |

### Account profile reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account profile, Mastodon client, Mastodon |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account profile | opening of a profile from a post, a search or a link |

**Effects**

| node | what |
| --- | --- |
| Account profile | profile with the posts of the account |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account profile | Mastodon client | handle of the account | chiama | app/pages/[[server]]/@[account]/index.vue:11 | fetchAccountByHandle(accountName.value) |
| 2 | Mastodon client | Mastodon | lookup of the account by handle | chiama | app/composables/cache.ts:73 | v1.accounts.lookup({ acct: userAcct }) |
| 3 | Account profile | Mastodon | request of the account's posts | chiama | app/pages/[[server]]/@[account]/index/index.vue:27 | statuses.list({ limit: 30, excludeReplies: true }) |

### Post publication

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Compose, Draft, Mastodon |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Compose | Publish button of the editor |

**Effects**

| node | what |
| --- | --- |
| Mastodon | post published, edited or scheduled |
| Draft | draft emptied |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Compose | click on Publish | attiva | app/components/publish/PublishWidget.vue:776 | @click="publish" |
| 2 | Draft | Compose | text, attachments and options being written | legge | app/composables/masto/statusDrafts.ts:12 | useUserLocalStorage<DraftMap>(STORAGE_KEY_DRAFTS |
| 3 | Compose | Mastodon | attached files | chiama | app/composables/masto/publish.ts:272 | v1.media.create |
| 4 | Compose | Mastodon | text, media, poll, visibility and time | chiama | app/composables/masto/publish.ts:124 | v1.statuses.create(payload) |
| 5 | Compose | Draft | draft emptied after sending | scrive | app/composables/masto/publish.ts:138 | draftItem.value = options.initialDraft() |

### Draft saving

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Compose, Draft |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Compose | text typed in the editor |

**Effects**

| node | what |
| --- | --- |
| Draft | draft kept in the browser for the account |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Compose | text typed in the editor | attiva | app/components/publish/PublishWidget.vue:493 | <EditorContent |
| 2 | Compose | Draft | text of the post | scrive | app/components/publish/PublishWidget.vue:77 | draft.value.params.status = newVal |

### Reaction to a post

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Post and thread, Mastodon |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Post and thread | buttons under a post |

**Effects**

| node | what |
| --- | --- |
| Mastodon | state of the post changed for the account |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Post and thread | click on favorite, boost or bookmark | attiva | app/components/status/StatusActions.vue:111 | @click="toggleFavourite()" |
| 2 | Post and thread | Mastodon | favorite added or removed | chiama | app/composables/masto/status.ts:59 | 'unfavourite' : 'favourite' |
| 3 | Post and thread | Mastodon | boost added or removed | chiama | app/composables/masto/status.ts:70 | 'unreblog' : 'reblog' |
| 4 | Post and thread | Mastodon | bookmark added or removed | chiama | app/composables/masto/status.ts:90 | 'unbookmark' : 'bookmark' |

### Account follow

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Account profile, Mastodon |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account profile | Follow button |

**Effects**

| node | what |
| --- | --- |
| Mastodon | relationship with the account changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Account profile | click on Follow | attiva | app/components/account/AccountFollowButton.vue:83 | toggleFollowAccount(relationship!, account) |
| 2 | Account profile | Mastodon | relationships with the accounts shown | chiama | app/composables/masto/relationship.ts:34 | v1.accounts.relationships.fetch |
| 3 | Account profile | Mastodon | follow or unfollow | chiama | app/composables/masto/relationship.ts:71 | unfollow ? 'unfollow' : 'follow' |

### Search of accounts, hashtags and posts

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Search, Mastodon |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Search | text typed in the search field |

**Effects**

| node | what |
| --- | --- |
| Search | accounts, hashtags and posts found |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Search | searched text | attiva | app/components/search/SearchWidget.vue:71 | v-model="query" |
| 2 | Search | Mastodon | query | chiama | app/composables/masto/search.ts:75 | client.value.v2.search.list |

### List creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Lists, Mastodon |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Lists | submit of the form with the title |

**Effects**

| node | what |
| --- | --- |
| Mastodon | list created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Lists | title of the list | attiva | app/pages/[[server]]/lists/index.vue:86 | @submit.prevent="createList" |
| 2 | Lists | Mastodon | new list | chiama | app/pages/[[server]]/lists/index.vue:33 | client.v1.lists.create |

### Report of an account or a post

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Report, Mastodon |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Report | submit of the report |

**Effects**

| node | what |
| --- | --- |
| Mastodon | report delivered to the moderators of the server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Report | reason, rules and chosen posts | attiva | app/components/report/ReportModal.vue:208 | @click="submitReport()" |
| 2 | Report | Mastodon | rules of the server | chiama | app/components/report/ReportModal.vue:17 | v2.instance.fetch() |
| 3 | Report | Mastodon | report | chiama | app/components/report/ReportModal.vue:60 | v1.reports.create |

### Permalink opening from another instance

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Permalinks, Mastodon, Post and thread, Account profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Permalinks | link to a post or an account opened with the server in its path |

**Effects**

| node | what |
| --- | --- |
| Post and thread | post opened with the id it has on the user's instance |
| Account profile | profile opened with the id it has on the user's instance |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Permalinks | Mastodon | original address to resolve | chiama | app/middleware/1.permalink.global.ts:46 | v2.search.list |
| 2 | Permalinks | Post and thread | path of the post on the user's instance | attiva | app/middleware/1.permalink.global.ts:50 | getStatusRoute(statuses[0]) |
| 3 | Permalinks | Account profile | path of the account on the user's instance | attiva | app/middleware/1.permalink.global.ts:53 | getAccountRoute(accounts[0]) |

### Translation of a post

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Post translation, LibreTranslate, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Post translation | Translate button under a post |

**Effects**

| node | what |
| --- | --- |
| Post translation | translated text shown in place of the original |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Post translation | click on Translate | attiva | app/components/status/StatusTranslation.vue:37 | @click="toggleTranslation" |
| 2 | Post translation | Browser | text to translate on the device, where the browser offers it | usa | app/composables/masto/translate.ts:161 | Translator.create( |
| 3 | Post translation | LibreTranslate | text of the post, source and target language | chiama | app/composables/masto/translate.ts:81 | config.public.translateApi |

### Notifications reading

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | User, Navigation and commands, Notifications, Mastodon |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation and commands | Notifications entry of the menu |

**Effects**

| node | what |
| --- | --- |
| Notifications | notifications shown |
| Mastodon | read marker of the notifications updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Navigation and commands | click on Notifications | attiva | app/components/nav/NavSide.vue:44 | $t('nav.notifications') |
| 2 | Navigation and commands | Notifications | path of the notifications, with the last filter used | attiva | app/components/nav/NavSide.vue:44 | :to="notificationsLink" |
| 3 | Notifications | Mastodon | request of the notifications | chiama | app/components/timeline/TimelineNotifications.vue:15 | v1.notifications.list(options) |
| 4 | Mastodon | Notifications | new notifications by streaming | trasferisce | app/components/timeline/TimelineNotifications.vue:17 | client.user.notification.subscribe() |
| 5 | Notifications | Mastodon | last read notification | chiama | app/composables/masto/notification.ts:18 | v1.markers.create |

### Unread notifications count

| field | value |
| --- | --- |
| area | comunicazioni |
| types | tecnico |
| nodes | Notifications, Mastodon, Navigation and commands |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Notifications | page hydrated with a signed-in account |

**Effects**

| node | what |
| --- | --- |
| Navigation and commands | counter on the Notifications entry |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Notifications | Mastodon | opening of the user stream | chiama | app/composables/masto/notification.ts:41 | user.subscribe() |
| 2 | Notifications | Mastodon | request of the read position and of the latest notifications | chiama | app/composables/masto/notification.ts:46 | v1.markers.fetch |
| 3 | Mastodon | Notifications | event of a new notification | trasferisce | app/composables/masto/notification.ts:26 | entry.event === 'notification' |
| 4 | Notifications | Navigation and commands | number of unread notifications | trasferisce | app/components/nav/NavSide.vue:7 | useNotifications() |

### Push notifications subscription

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | User, Notification settings, Push notifications, Browser, Mastodon, Logged-in account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Notification settings | button that enables push notifications |

**Effects**

| node | what |
| --- | --- |
| Mastodon | Web Push subscription registered for the account |
| Logged-in account | subscription kept with the account |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Notification settings | click on Enable notifications | attiva | app/components/notification/NotificationPreferences.client.vue:186 | @subscribe="doSubscribe" |
| 2 | Notification settings | Push notifications | subscription request | chiama | app/components/notification/NotificationPreferences.client.vue:72 | await subscribe() |
| 3 | Push notifications | Browser | permission and subscription to the browser's push service | usa | app/composables/push-notifications/createPushSubscription.ts:100 | registration.pushManager.subscribe |
| 4 | Push notifications | Mastodon | endpoint, keys and chosen alerts | chiama | app/composables/push-notifications/createPushSubscription.ts:129 | v1.push.subscription.create |
| 5 | Push notifications | Logged-in account | push subscription of the account | scrive | app/composables/push-notifications/usePushManager.ts:88 | currentUser.value.pushSubscription = await createPushSubscription( |

### Push notification arrival

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Mastodon, Incoming push notifications, Logged-in account, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Incoming push notifications | push event of the service worker, with the app not in the foreground |

**Effects**

| node | what |
| --- | --- |
| Browser | notification shown by the system |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mastodon | Incoming push notifications | push message | attiva | service-worker/elk-sw.ts:106 | addEventListener('push', onPush) |
| 2 | Logged-in account | Incoming push notifications | account of the received token | legge | service-worker/notification.ts:5 | get<UserLogin[]>('elk-users') |
| 3 | Incoming push notifications | Mastodon | request of the notification's detail | chiama | service-worker/notification.ts:15 | /api/v1/notifications/${notification_id} |
| 4 | Incoming push notifications | Browser | system notification | attiva | service-worker/web-push-notifications.ts:31 | self.registration.showNotification( |

### Push notification opening

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Browser, Incoming push notifications, Notifications |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Incoming push notifications | notification clicked |

**Effects**

| node | what |
| --- | --- |
| Notifications | notifications page, or the page of the post or profile, opened in the app |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Incoming push notifications | click on the notification | attiva | service-worker/elk-sw.ts:107 | addEventListener('notificationclick', onNotificationClick) |
| 2 | Incoming push notifications | Notifications | address of the page to open | attiva | service-worker/web-push-notifications.ts:59 | client.navigate(url) |

### Content sharing to Elk

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Web app manifest, Browser, Shared content receiver, Session and accounts, Share with Elk, Compose |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Shared content receiver | content shared by the system to the installed PWA (POST /web-share-target) |

**Effects**

| node | what |
| --- | --- |
| Compose | editor filled with the shared text and files |
| Share with Elk | invitation to sign in, for who has no signed-in account |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web app manifest | Browser | declared share target | trasferisce | modules/pwa/i18n.ts:119 | action: '/web-share-target' |
| 2 | Browser | Shared content receiver | shared title, text, link and files | attiva | service-worker/elk-sw.ts:108 | addEventListener('fetch', onShareTarget) |
| 3 | Shared content receiver | Session and accounts | redirect to /home?share-target=true | attiva | service-worker/share-target.ts:24 | /home?share-target=true |
| 4 | Session and accounts | Share with Elk | user without a signed-in account | attiva | app/middleware/auth.ts:33 | navigateTo('/share-target') |
| 5 | Compose | Shared content receiver | ready-to-receive signal | trasferisce | app/components/publish/PublishWidget.vue:310 | useWebShareTarget( |
| 6 | Shared content receiver | Compose | shared text and files | trasferisce | service-worker/share-target.ts:62 | compose-with-shared-data |

### Profile editing

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Profile settings, Mastodon, Logged-in account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile settings | submit of the profile form |

**Effects**

| node | what |
| --- | --- |
| Mastodon | profile updated on the server |
| Logged-in account | account data updated in the browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Profile settings | display name, bio, images and fields | attiva | app/pages/settings/profile/appearance.vue:113 | @submit.prevent="submit" |
| 2 | Profile settings | Mastodon | changed fields of the profile | chiama | app/pages/settings/profile/appearance.vue:63 | v1.accounts.updateCredentials( |
| 3 | Profile settings | Logged-in account | updated account | scrive | app/pages/settings/profile/appearance.vue:79 | currentUser.value!.account = res.account |

### Interface theme choice

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Interface settings, User settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Interface settings | click on a theme colour |

**Effects**

| node | what |
| --- | --- |
| User settings | theme saved for the account |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Interface settings | chosen colour | attiva | app/components/settings/SettingsThemeColors.vue:65 | @click="updateTheme(theme)" |
| 2 | Interface settings | User settings | theme colours | scrive | app/components/settings/SettingsThemeColors.vue:42 | settings.value.themeColors = theme |

### Settings application at page load

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico |
| nodes | Server-side rendering, Browser, User settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Server-side rendering | request of a page of the app |

**Effects**

| node | what |
| --- | --- |
| Browser | font size, language, theme and zen mode applied before the app starts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server-side rendering | Browser | script put in the head of the page | trasferisce | app/plugins/setup-head-script.server.ts:10 | useHead({ |
| 2 | User settings | Browser | settings of the current account, read by the inline script in the browser | legge | app/plugins/setup-head-script.server.ts:16 | localStorage.getItem('${STORAGE_KEY_SETTINGS}') |

### Account tokens export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Logged in users, Logged-in account, Exported tokens file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Logged in users | button that exports the tokens |

**Effects**

| node | what |
| --- | --- |
| Exported tokens file | file downloaded by the browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Logged in users | click on Export | attiva | app/pages/settings/users/index.vue:83 | @click="exportTokens" |
| 2 | Logged-in account | Logged in users | signed-in accounts | legge | app/pages/settings/users/index.vue:27 | loggedInUsers.value |
| 3 | Logged in users | Exported tokens file | accounts with their tokens, as JSON | scrive | app/pages/settings/users/index.vue:30 | saveAs(blob |

### Account tokens import

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Logged in users, Exported tokens file, Logged-in account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Logged in users | button that imports the tokens |

**Effects**

| node | what |
| --- | --- |
| Logged-in account | imported accounts added to the signed-in ones |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Logged in users | click on Import | attiva | app/pages/settings/users/index.vue:88 | @click="importTokens" |
| 2 | Exported tokens file | Logged in users | file chosen by the user | legge | app/pages/settings/users/index.vue:36 | await fileOpen({ |
| 3 | Logged in users | Logged-in account | new accounts with their tokens | scrive | app/pages/settings/users/index.vue:59 | loggedInUsers.value = [...loggedInUsers.value, ...newUsers] |

### Account token copies

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Mastodon, Logged-in account, Exported tokens file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Logged-in account | sign-in, export or import |

**Effects**

| node | what |
| --- | --- |
| Exported tokens file | copy of the tokens outside the browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mastodon | Logged-in account | access token issued by the server | stessa informazione | server/api/[server]/oauth/[origin].ts:48 | token: result.access_token |
| 2 | Logged-in account | Exported tokens file | accounts and tokens | stessa informazione | app/pages/settings/users/index.vue:27 | 'users': loggedInUsers.value |

### Local copy of the instance data

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Mastodon, Mastodon client, Instance |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Mastodon client | sign-in to a server or account switch |

**Effects**

| node | what |
| --- | --- |
| Instance | data of the server kept in the browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mastodon client | Mastodon | request of the instance data | chiama | app/composables/masto/masto.ts:41 | v2.instance.fetch() |
| 2 | Mastodon | Instance | configuration of the instance | stessa informazione | app/composables/masto/masto.ts:78 | instanceStorage.value[server] = newInstance |

### Cleanup of a server's registered apps

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Instance operator, Registered apps cleanup, OAuth app registry, Registered app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Registered apps cleanup | GET /api/[server]/clear with the key in the query |

**Effects**

| node | what |
| --- | --- |
| Registered app | apps of the server deleted: at the next sign-in Elk registers again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Instance operator | Registered apps cleanup | server and admin key | chiama | server/api/[server]/clear.ts:8 | useRuntimeConfig().adminKey |
| 2 | Registered apps cleanup | OAuth app registry | server to clean | chiama | server/api/[server]/clear.ts:11 | deleteApp(server) |
| 3 | OAuth app registry | Registered app | apps of the server deleted | scrive | server/utils/shared.ts:113 | storage.removeItem(key) |

### Crawler redirect to the original instance

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Server-side rendering, Mastodon |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Server-side rendering | request of a crawler to a page with the server in its path |

**Effects**

| node | what |
| --- | --- |
| Mastodon | the crawler reads the page on the original server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server-side rendering | Mastodon | 301 redirect to the original address | trasferisce | app/plugins/social.server.ts:17 | sendRedirect(nuxtApp.ssrContext!.event |

### App update check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Hourly update check, Server, Offline cache, Service worker registration, Install and update prompts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Hourly update check | every hour, when online |

**Effects**

| node | what |
| --- | --- |
| Install and update prompts | prompt that offers the new version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hourly update check | Server | request of the service worker file | chiama | modules/pwa/runtime/pwa-plugin.client.ts:27 | await fetch(swUrl |
| 2 | Hourly update check | Offline cache | update of the registration | attiva | modules/pwa/runtime/pwa-plugin.client.ts:36 | await r.update() |
| 3 | Offline cache | Service worker registration | new service worker waiting | attiva | modules/pwa/runtime/pwa-plugin.client.ts:41 | needRefresh |
| 4 | Service worker registration | Install and update prompts | new version ready | trasferisce | app/components/pwa/PwaPrompt.client.vue:3 | $pwa?.needRefresh |

### App update to a new version

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | User, Install and update prompts, Service worker registration, Offline cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Install and update prompts | Update button of the prompt |

**Effects**

| node | what |
| --- | --- |
| Offline cache | new service worker active with the files of the new version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Install and update prompts | click on Update | attiva | app/components/pwa/PwaPrompt.client.vue:12 | @click="useNuxtApp().$pwa?.updateServiceWorker()" |
| 2 | Install and update prompts | Service worker registration | update request | chiama | app/components/pwa/PwaPrompt.client.vue:12 | updateServiceWorker() |
| 3 | Service worker registration | Offline cache | SKIP_WAITING message | attiva | service-worker/elk-sw.ts:15 | SKIP_WAITING |

### App installation on the device

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | User, Install and update prompts, Service worker registration, Web app manifest, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Install and update prompts | Install button of the prompt |

**Effects**

| node | what |
| --- | --- |
| Browser | app installed as a PWA |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Install and update prompts | click on Install | attiva | app/components/pwa/PwaInstallPrompt.client.vue:13 | @click="useNuxtApp().$pwa?.install()" |
| 2 | Install and update prompts | Service worker registration | install request | chiama | app/components/pwa/PwaInstallPrompt.client.vue:13 | $pwa?.install() |
| 3 | Service worker registration | Browser | install prompt of the browser | attiva | modules/pwa/runtime/pwa-plugin.client.ts:106 | deferredPrompt.prompt() |
| 4 | Web app manifest | Browser | manifest in the user's language and theme | trasferisce | modules/pwa/index.ts:99 | manifest-${wm}.webmanifest |

### Offline navigation

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, Offline cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Offline cache | navigation request intercepted by the service worker |

**Effects**

| node | what |
| --- | --- |
| Browser | page served from the cache when the network is missing |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Offline cache | navigation request | attiva | service-worker/elk-sw.ts:101 | registerRoute(new NavigationRoute( |
| 2 | Offline cache | Browser | page from the precache | trasferisce | service-worker/precache.ts:59 | controller.strategy.handle(options) |

### Change verification in CI

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, CI checks, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI checks | push or pull request to main |

**Effects**

| node | what |
| --- | --- |
| CI checks | outcome of the tests, the lint and the type check |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CI checks | push or pull request to main | attiva | .github/workflows/ci.yml:6 | push: |
| 2 | CI checks | Web app | tests, lint and type check | usa | .github/workflows/ci.yml:36 | pnpm test:ci |

### Docker image publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Docker image, Server, GitHub Container Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Docker image | push to main, tag or pull request |

**Effects**

| node | what |
| --- | --- |
| GitHub Container Registry | image published with its manifest list for the two architectures |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Docker image | push to main or of a tag | attiva | .github/workflows/docker.yml:3 | push: |
| 2 | Docker image | Server | Nuxt build inside the image | usa | Dockerfile:32 | pnpm build |
| 3 | Docker image | GitHub Container Registry | image for amd64 and arm64 | trasferisce | .github/workflows/docker.yml:48 | docker/build-push-action |

### Version release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Release, GitHub, Github Actions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Release | pnpm release |
| evento del repository | Release | push of a v* tag |

**Effects**

| node | what |
| --- | --- |
| GitHub | release branch updated and release notes published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Release | release command | attiva | package.json:33 | bumpp && node scripts/release.ts |
| 2 | Release | GitHub | release branch reset to main | trasferisce | scripts/release.ts:14 | git.push(['--force']) |
| 3 | Github Actions | Release | push of a v* tag | attiva | .github/workflows/release.yml:9 | 'v*' |
| 4 | Release | GitHub | release notes | chiama | .github/workflows/release.yml:24 | npx changelogithub |

### Deployment to Netlify

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Netlify, Netlify deploy, Build modules, Server, Documentation site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Netlify deploy | commit on the linked branch, or the preview of a pull request |

**Effects**

| node | what |
| --- | --- |
| Server | app published |
| Documentation site | site published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Netlify | Netlify deploy | build of the repository | attiva | netlify.toml:3 | command = "pnpm run build" |
| 2 | Netlify | Build modules | deploy context: pull request, branch and kind | trasferisce | config/env.ts:28 | process.env.CONTEXT === 'deploy-preview' |
| 3 | Netlify deploy | Server | app built and published | usa | netlify.toml:2 | publish = "dist" |
| 4 | Netlify deploy | Documentation site | site generated and published | usa | docs/netlify.toml:3 | command = "pnpm generate" |

### Generated files preparation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Preparation scripts, Interface translations, Translation status, Language settings, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Preparation scripts | the prepare script, run by the installation of the dependencies |

**Effects**

| node | what |
| --- | --- |
| Translation status | docs/translation-status.json generated again |
| Language settings | elk-translation-status.json generated again, read by the language page |
| Web app | public/emojis, themes.json and default-theme.css generated again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Preparation scripts | installation of the dependencies | attiva | package.json:21 | node scripts/prepare-translation-status.ts && node scripts/prepare.ts |
| 2 | Interface translations | Preparation scripts | locale files | legge | scripts/prepare-translation-status.ts:31 | ../locales/${f} |
| 3 | Preparation scripts | Translation status | translated, missing and outdated keys per language | scrive | scripts/prepare-translation-status.ts:111 | ../docs/translation-status.json |
| 4 | Preparation scripts | Language settings | translated percentage of each language | scrive | scripts/prepare-translation-status.ts:140 | ../elk-translation-status.json |
| 5 | Preparation scripts | Web app | emoji icons and themes | scrive | scripts/prepare.ts:18 | app/constants/themes.json |

### Team avatars update

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Preparation scripts, GitHub, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Preparation scripts | pnpm update:team:avatars |

**Effects**

| node | what |
| --- | --- |
| Web app | avatars updated in the public folder |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Preparation scripts | update command | attiva | package.json:28 | node scripts/avatars.ts |
| 2 | Preparation scripts | GitHub | request of the members' avatars | chiama | scripts/avatars.ts:25 | https://github.com/${github}.png |
| 3 | Preparation scripts | Web app | images in public/avatars | scrive | scripts/avatars.ts:14 | writeFile(fileName |

### Build information in the app

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, tecnico |
| nodes | Build modules, About, OAuth app registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Build modules | Nuxt build or development start |

**Effects**

| node | what |
| --- | --- |
| About | version and commit shown |
| OAuth app registry | name of the registered app with the environment (canary, preview, dev) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Build modules | About | version, commit, branch and environment | trasferisce | modules/build-env.ts:25 | appConfig.buildInfo = buildInfo |
| 2 | Build modules | OAuth app registry | environment of the build | trasferisce | modules/build-env.ts:28 | #build-info |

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
| npm-package | docs | docs/package.json |

## 6. Modules

| name | kind | root | tool | manifest | lockfile | workspace | languages | toolchains | technologies | entry | start | start_built | start_in_image | test | lint | build | generate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| @elk-zone/elk | npm-package | . | pnpm | package.json | pnpm-lock.yaml | `{"role": "root", "declared_in": "pnpm-workspace.yaml:81"}` | typescript, vue, css, javascript, json | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc:1"}, {"tool": "pnpm", "version": "11.6.0", "declared_in": "package.json:5"}, {"tool": "node", "version": "lts-alpine", "declared_in": "Dockerfile:1"}]` | nuxt, vue, nitro, h3, unocss, postcss, iconify, vite, vitest, happy-dom, vue-test-utils, pinia, vueuse, nuxt-i18n, vue-i18n, nuxt-color-mode, nuxt-security, nuxt-devtools, vue-macros, unlazy, nuxt-test-utils, tiptap, prosemirror, masto, ofetch, vite-plugin-pwa, workbox, unstorage, cloudflare-kv, vercel-kv, upstash-redis, idb-keyval, lru-cache, shiki, floating-vue, tippy.js, emoji-mart, fuse.js, ultrahtml, cheerio, virtua, blurhash, slimeform, vue-advanced-cropper, sharp, typescript, eslint, prettier, vue-tsc, pnpm, docker, docker-compose, netlify | nuxt.config.ts | `{"command": "nuxt dev --port 5314", "declared_in": "package.json:11", "port": 5314}` | `{"command": "PORT=5314 node .output/server/index.mjs", "declared_in": "package.json:16", "port": 5314}` | `{"command": "node .output/server/index.mjs", "declared_in": "Dockerfile:60", "port": 5314}` | `{"command": "vitest run", "declared_in": "package.json:27", "in_ci": {"command": "pnpm test:ci", "declared_in": ".github/workflows/ci.yml:36"}}` | `{"command": "eslint --cache .", "declared_in": "package.json:18"}` | `{"command": "nuxt build", "declared_in": "package.json:10"}` |  |
| elk-docs | npm-package | docs | pnpm | docs/package.json | pnpm-lock.yaml | `{"role": "member", "declared_in": "pnpm-workspace.yaml:82"}` | markdown, vue, typescript, css | `[{"tool": "node", "version": "lts/*", "declared_in": "docs/.nvmrc:1"}]` | nuxt, vue, vite, docus, better-sqlite3, typescript, pnpm, netlify | docs/nuxt.config.ts | `{"command": "nuxt dev", "declared_in": "docs/package.json:6", "port": null}` |  |  |  |  | `{"command": "nuxt build", "declared_in": "docs/package.json:7"}` | `{"command": "nuxt generate", "declared_in": "docs/package.json:8", "in_deploy": {"command": "pnpm generate", "declared_in": "docs/netlify.toml:3"}}` |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| generates | @elk-zone/elk | elk-docs | package.json:21, docs/app/components/content/TranslationState.vue:4 | scripts/prepare-translation-status.ts:111 | the prepare script of the root package writes docs/translation-status.json (not tracked), which the docs component TranslationState.vue imports |
| type import | @elk-zone/elk | elk-docs | docs/types.ts:1 | scripts/prepare-translation-status.ts:1 | import type { LocaleEntry } from '../docs/types' |
| workspace member | elk-docs | @elk-zone/elk | pnpm-lock.yaml:389 | pnpm-workspace.yaml:82 | docs is the only package of the pnpm workspace; one lockfile at the root holds both |

## 8. External services and projects

| name | type | declared_in | url | used_by | registry | when |
| --- | --- | --- | --- | --- | --- | --- |
| Mastodon | servizio o API | nuxt.config.ts:178, package.json:96, app/composables/masto/masto.ts:25, server/utils/shared.ts:58 | https://{server}: the server the user names; m.webtoo.ls is the default public server | app/composables/masto/masto.ts::mastoLogin, app/composables/users.ts::loginTo, app/composables/users.ts::fetchAccountInfo, app/composables/cache.ts::fetchStatus, app/composables/cache.ts::fetchAccountByHandle, app/composables/masto/publish.ts::usePublish, app/composables/masto/status.ts::useStatusActions, app/composables/masto/relationship.ts::toggleFollowAccount, app/composables/masto/search.ts::useSearch, app/composables/masto/notification.ts::useNotifications, app/composables/push-notifications/createPushSubscription.ts::sendSubscriptionToBackend, app/composables/sign-in.ts::useSignIn, app/middleware/1.permalink.global.ts:46, app/plugins/social.server.ts:17, server/utils/shared.ts::fetchAppInfo, server/api/[server]/login.ts:33, server/api/[server]/oauth/[origin].ts:33, service-worker/notification.ts::findNotification |  |  |
| LibreTranslate | servizio o API | nuxt.config.ts:176, app/composables/masto/translate.ts:11, .env.example:1 | the value of runtimeConfig.public.translateApi, empty in the repository | app/composables/masto/translate.ts::translateText |  |  |
| Cloudflare Workers KV | database | server/utils/shared.ts:8, nuxt.config.ts:156, nuxt.config.ts:161, .env.example:8 |  | server/utils/shared.ts:30 | cloudflare | storage driver cloudflare, the default when the build runs in CI |
|  | database | server/utils/shared.ts:11, package.json:71, nuxt.config.ts:166 |  | server/utils/shared.ts:38 | vercel.kv | storage driver vercel |
|  | servizio o API | netlify.toml:1, docs/netlify.toml:1, config/env.ts:12, public/_redirects |  | config/env.ts::isPreview, nuxt.config.ts:102 | netlify |  |
|  | servizio o API | .github/workflows |  |  | github.actions |  |
| GitHub Container Registry | servizio o API | .github/workflows/docker.yml:32, .github/workflows/docker.yml:43 | ghcr.io | .github/workflows/docker.yml:48, .github/workflows/docker.yml:95 |  |  |
|  | servizio o API | .github/workflows/release.yml:24, scripts/release.ts:14, scripts/avatars.ts:25, app/components/status/StatusPreviewGitHub.vue:67 |  | scripts/avatars.ts::fetchAvatars, scripts/release.ts:14, .github/workflows/release.yml:24, app/components/status/StatusPreviewGitHub.vue:67, app/components/status/StatusPreviewGitHub.vue:80 | github |  |
| Docker Hub | servizio o API | Dockerfile:1 | docker.io/library/node |  | docker-hub | image build only: the base image |
| StackBlitz | servizio o API | .stackblitzrc, .stackblitz/codeflow.json |  |  |  | development environment only: it starts npm run dev:mocked |

## 9. Entry points

### route

| kind | module | method | path | declared_in | handler | at | literal | called_with | answers | note | guard | rule |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nitro route | @elk-zone/elk | * | /api/[server]/login |  | server/api/[server]/login.ts:5 | server/api/[server]/login.ts:5 | defineEventHandler | POST | the authorize URL of the Mastodon server, as text |  |  |  |
| nitro route | @elk-zone/elk | * | /api/[server]/oauth/[origin] |  | server/api/[server]/oauth/[origin].ts:5 | server/api/[server]/oauth/[origin].ts:5 | defineEventHandler | GET | 302 to /signin/callback with server, token and vapid_key in the query |  |  |  |
| nitro route | @elk-zone/elk | * | /api/[server]/clear |  | server/api/[server]/clear.ts:1 | server/api/[server]/clear.ts:1 | defineEventHandler |  |  | no caller in the repository; the handler reads only the query (getQuery), so a GET by a person is the likely use | the query key must equal runtimeConfig.adminKey (server/api/[server]/clear.ts:8) |  |
| nitro route | @elk-zone/elk | * | /api/list-servers |  | server/api/list-servers.ts:3 | server/api/list-servers.ts:3 | defineEventHandler | GET |  |  |  | swr (nuxt.config.ts:190) |
| service worker fetch handler | @elk-zone/elk | POST | /web-share-target | modules/pwa/i18n.ts:119 | service-worker/share-target.ts::onShareTarget | service-worker/share-target.ts:17 |  |  | 303 to /home?share-target=true, then a message to the page |  |  |  |
| page alias | @elk-zone/elk | GET | /signin/callback |  | app/pages/home.vue | app/pages/home.vue:4 |  |  |  |  |  |  |
| page alias | @elk-zone/elk | GET | /:server?/@:account/statuses/:status |  | app/pages/[[server]]/@[account]/[status].vue | app/pages/[[server]]/@[account]/[status].vue:10 |  |  |  |  |  |  |

### page

| name | module | template | route | middleware | note | alias | title_key | parent_of | title | derived | confirmed_by |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | @elk-zone/elk | app/pages/index.vue | / | app/middleware/auth.ts | empty: the middleware sends to /home or to the local timeline of the current server |  |  |  |  |  |  |
|  | @elk-zone/elk | app/pages/home.vue | /home | app/middleware/auth.ts |  | /signin/callback | nav.home |  |  |  |  |
|  | @elk-zone/elk | app/pages/notifications.vue | /notifications | app/middleware/auth.ts |  |  | nav.notifications | app/pages/notifications |  |  |  |
|  | @elk-zone/elk | app/pages/notifications/index.vue | /notifications |  |  |  | tab.notifications_all \| nav.notifications |  |  |  |  |
|  | @elk-zone/elk | app/pages/notifications/[filter].vue | /notifications/[filter] |  |  |  |  |  |  |  |  |
|  | @elk-zone/elk | app/pages/conversations.vue | /conversations | app/middleware/auth.ts |  |  | nav.conversations |  |  |  |  |
|  | @elk-zone/elk | app/pages/favourites.vue | /favourites | app/middleware/auth.ts |  |  | nav.favourites |  |  |  |  |
|  | @elk-zone/elk | app/pages/bookmarks.vue | /bookmarks | app/middleware/auth.ts |  |  | nav.bookmarks |  |  |  |  |
|  | @elk-zone/elk | app/pages/pinned.vue | /pinned | app/middleware/auth.ts |  |  | account.pinned |  |  |  |  |
|  | @elk-zone/elk | app/pages/compose.vue | /compose | app/middleware/auth.ts |  |  | nav.compose |  |  |  |  |
|  | @elk-zone/elk | app/pages/intent/post.vue | /intent/post |  | opens the publish dialog with the query (text, visibility, language, quote), then replaces the route with /home |  |  |  |  |  |  |
|  | @elk-zone/elk | app/pages/scheduled-posts.vue | /scheduled-posts | app/middleware/auth.ts |  |  | nav.scheduled_posts |  |  |  |  |
|  | @elk-zone/elk | app/pages/blocks.vue | /blocks | app/middleware/auth.ts |  |  | nav.blocked_users |  |  |  |  |
|  | @elk-zone/elk | app/pages/mutes.vue | /mutes | app/middleware/auth.ts |  |  | nav.muted_users |  |  |  |  |
|  | @elk-zone/elk | app/pages/domain_blocks.vue | /domain_blocks | app/middleware/auth.ts |  |  | nav.blocked_domains |  |  |  |  |
|  | @elk-zone/elk | app/pages/hashtags.vue | /hashtags |  |  |  | nav.hashtags | app/pages/hashtags |  |  |  |
|  | @elk-zone/elk | app/pages/hashtags/index.vue | /hashtags | app/middleware/auth.ts |  |  | nav.hashtags |  |  |  |  |
|  | @elk-zone/elk | app/pages/share-target.vue | /share-target |  | its own middleware sends to / when the PWA is off (app/pages/share-target.vue:3) |  |  |  |  |  |  |
|  | @elk-zone/elk | app/pages/settings.vue | /settings |  |  |  | nav.settings | app/pages/settings |  |  |  |
|  | @elk-zone/elk | app/pages/settings/index.vue | /settings |  |  |  |  |  |  |  |  |
|  | @elk-zone/elk | app/pages/settings/profile/index.vue | /settings/profile | app/middleware/auth.ts |  |  | settings.profile.label \| nav.settings |  |  |  |  |
|  | @elk-zone/elk | app/pages/settings/profile/appearance.vue | /settings/profile/appearance | app/middleware/auth.ts |  |  | settings.profile.appearance.title \| nav.settings |  |  |  |  |
|  | @elk-zone/elk | app/pages/settings/profile/featured-tags.vue | /settings/profile/featured-tags | app/middleware/auth.ts |  |  | settings.profile.featured_tags.label \| nav.settings |  |  |  |  |
|  | @elk-zone/elk | app/pages/settings/interface/index.vue | /settings/interface |  |  |  | settings.interface.label \| nav.settings |  |  |  |  |
|  | @elk-zone/elk | app/pages/settings/notifications/index.vue | /settings/notifications | app/middleware/auth.ts |  |  | settings.notifications.label \| nav.settings |  |  |  |  |
|  | @elk-zone/elk | app/pages/settings/notifications/notifications.vue | /settings/notifications/notifications | app/middleware/auth.ts |  |  |  |  |  |  |  |
|  | @elk-zone/elk | app/pages/settings/notifications/push-notifications.vue | /settings/notifications/push-notifications | app/middleware/auth.ts | a second, inline middleware sends to /settings/notifications (app/pages/settings/notifications/push-notifications.vue:3) |  |  |  |  |  |  |
|  | @elk-zone/elk | app/pages/settings/language/index.vue | /settings/language |  |  |  | settings.language.label \| nav.settings |  |  |  |  |
|  | @elk-zone/elk | app/pages/settings/preferences/index.vue | /settings/preferences |  |  |  | settings.preferences.label \| nav.settings |  |  |  |  |
|  | @elk-zone/elk | app/pages/settings/users/index.vue | /settings/users |  |  |  | settings.users.label \| nav.settings |  |  |  |  |
|  | @elk-zone/elk | app/pages/settings/about/index.vue | /settings/about |  |  |  | settings.about.label \| nav.settings |  |  |  |  |
|  | @elk-zone/elk | app/pages/[[server]]/index.vue | /[[server]] |  | clears the error and redirects to /home, or to the local timeline without an account (app/pages/[[server]]/index.vue:4) |  |  |  |  |  |  |
|  | @elk-zone/elk | app/pages/[[server]]/public/index.vue | /[[server]]/public |  |  |  |  |  |  |  |  |
|  | @elk-zone/elk | app/pages/[[server]]/public/local.vue | /[[server]]/public/local |  |  |  | title.local_timeline |  |  |  |  |
|  | @elk-zone/elk | app/pages/[[server]]/explore.vue | /[[server]]/explore |  |  |  |  | app/pages/[[server]]/explore |  |  |  |
|  | @elk-zone/elk | app/pages/[[server]]/explore/index.vue | /[[server]]/explore |  |  |  | tab.posts \| nav.explore |  |  |  |  |
|  | @elk-zone/elk | app/pages/[[server]]/explore/links.vue | /[[server]]/explore/links |  |  |  |  |  |  |  |  |
|  | @elk-zone/elk | app/pages/[[server]]/explore/tags.vue | /[[server]]/explore/tags |  |  |  |  |  |  |  |  |
|  | @elk-zone/elk | app/pages/[[server]]/explore/users.vue | /[[server]]/explore/users |  |  |  |  |  |  |  |  |
|  | @elk-zone/elk | app/pages/[[server]]/search.vue | /[[server]]/search |  |  |  |  |  |  |  |  |
|  | @elk-zone/elk | app/pages/[[server]]/lists.vue | /[[server]]/lists |  |  |  |  | app/pages/[[server]]/lists |  |  |  |
|  | @elk-zone/elk | app/pages/[[server]]/lists/index.vue | /[[server]]/lists | app/middleware/auth.ts |  |  | nav.lists |  |  |  |  |
|  | @elk-zone/elk | app/pages/[[server]]/list/[list]/index.vue | /[[server]]/list/[list] | app/middleware/auth.ts |  |  |  | app/pages/[[server]]/list/[list]/index |  |  |  |
| list | @elk-zone/elk | app/pages/[[server]]/list/[list]/index/index.vue | /[[server]]/list/[list] |  |  |  |  |  |  |  |  |
| list-accounts | @elk-zone/elk | app/pages/[[server]]/list/[list]/index/accounts.vue | /[[server]]/list/[list]/accounts |  |  |  |  |  |  |  |  |
|  | @elk-zone/elk | app/pages/[[server]]/collections.vue | /[[server]]/collections |  |  |  |  | app/pages/[[server]]/collections |  |  |  |
|  | @elk-zone/elk | app/pages/[[server]]/collections/index.vue | /[[server]]/collections | app/middleware/auth.ts |  |  |  |  |  |  |  |
| collection | @elk-zone/elk | app/pages/[[server]]/collections/[id].vue | /[[server]]/collections/[id] |  |  |  | nav.collections |  |  |  |  |
| tag | @elk-zone/elk | app/pages/[[server]]/tags/[tag].vue | /[[server]]/tags/[tag] |  |  |  |  |  |  |  |  |
| status-by-id | @elk-zone/elk | app/pages/[[server]]/status/[status].vue | /[[server]]/status/[status] |  | empty: its middleware fetches the status and returns its account route (app/pages/[[server]]/status/[status].vue:4) |  |  |  |  |  |  |
| status | @elk-zone/elk | app/pages/[[server]]/@[account]/[status].vue | /[[server]]/@[account]/[status] |  |  | /:server?/@:account/statuses/:status |  |  |  |  |  |
|  | @elk-zone/elk | app/pages/[[server]]/@[account]/index.vue | /[[server]]/@[account] |  |  |  |  | app/pages/[[server]]/@[account]/index |  |  |  |
| account-index | @elk-zone/elk | app/pages/[[server]]/@[account]/index/index.vue | /[[server]]/@[account] |  |  |  | nav.profile \| {display name} (@{acct}) |  |  |  |  |
| account-replies | @elk-zone/elk | app/pages/[[server]]/@[account]/index/with_replies.vue | /[[server]]/@[account]/with_replies |  |  |  | tab.posts_with_replies \| {display name} (@{acct}) |  |  |  |  |
| account-media | @elk-zone/elk | app/pages/[[server]]/@[account]/index/media.vue | /[[server]]/@[account]/media |  |  |  | tab.media \| {display name} (@{acct}) |  |  |  |  |
| account-followers | @elk-zone/elk | app/pages/[[server]]/@[account]/index/followers.vue | /[[server]]/@[account]/followers |  |  |  | account.followers \| {display name} (@{acct}) |  |  |  |  |
| account-following | @elk-zone/elk | app/pages/[[server]]/@[account]/index/following.vue | /[[server]]/@[account]/following |  |  |  | account.following \| {display name} (@{acct}) |  |  |  |  |
| account-collections | @elk-zone/elk | app/pages/[[server]]/@[account]/index/collections.vue | /[[server]]/@[account]/collections |  |  |  | nav.collections \| {display name} (@{acct}) |  |  |  |  |
|  | @elk-zone/elk | app/pages/[...permalink].vue | /[...permalink] |  | empty catch-all: its middleware turns a full URL into /{host}{path} or aborts (app/pages/[...permalink].vue:5) |  |  |  |  |  |  |
|  | @elk-zone/elk | app/layouts/default.vue | every page (layout) |  |  |  |  |  |  |  |  |
|  | @elk-zone/elk | app/layouts/none.vue | layout none |  |  |  |  |  |  |  |  |
|  | @elk-zone/elk | app/error.vue | every route (error page) |  |  |  |  |  |  |  |  |
|  | elk-docs | docs/content/index.md | / |  |  |  |  |  | Elk - A Nimble Mastodon Web Client |  |  |
|  | elk-docs | docs/content/1.guide/1.index.md | /guide |  |  |  |  |  |  | content path without the numeric prefix, Nuxt Content's convention |  |
|  | elk-docs | docs/content/1.guide/2.features.md | /guide/features |  |  |  |  |  |  | content path without the numeric prefix |  |
|  | elk-docs | docs/content/1.guide/3.contributing.md | /guide/contributing |  |  |  |  |  |  |  | CONTRIBUTING.md:123 |
|  | elk-docs | docs/content/1.guide/4.sponsoring.md | /guide/sponsoring |  |  |  |  |  |  | content path without the numeric prefix |  |
|  | elk-docs | docs/content/2.deployment/1.netlify.md | /deployment/netlify |  |  |  |  |  |  | content path without the numeric prefix |  |
|  | elk-docs | docs/content/80.pwa.md | /pwa |  |  |  |  |  |  |  | app/components/notification/NotificationSubscribePushNotificationError.vue:39 |
|  | elk-docs | docs/content/99.privacy.md | /privacy |  |  |  |  |  |  | content path without the numeric prefix |  |

### action

| label | in | at | does |
| --- | --- | --- | --- |
| Search (side menu, below xl) | app/components/nav/NavSide.vue | app/components/nav/NavSide.vue:40 | GET /search |
| Home | app/components/nav/NavSide.vue | app/components/nav/NavSide.vue:43 | GET /home; signed-in users only |
| Notifications | app/components/nav/NavSide.vue | app/components/nav/NavSide.vue:44 | GET /notifications or /notifications/{last filter}; signed-in users only |
| Conversations | app/components/nav/NavSide.vue | app/components/nav/NavSide.vue:54 | GET /conversations; signed-in users only |
| Favourites | app/components/nav/NavSide.vue | app/components/nav/NavSide.vue:55 | GET /favourites; signed-in users only |
| Bookmarks | app/components/nav/NavSide.vue | app/components/nav/NavSide.vue:56 | GET /bookmarks; signed-in users only |
| Compose | app/components/nav/NavSide.vue | app/components/nav/NavSide.vue:59 | GET /compose; signed-in users only |
| Scheduled posts | app/components/nav/NavSide.vue | app/components/nav/NavSide.vue:60 | GET /scheduled-posts; signed-in users only |
| Explore | app/components/nav/NavSide.vue | app/components/nav/NavSide.vue:63 | GET /{server}/explore{/last tab} |
| Local | app/components/nav/NavSide.vue | app/components/nav/NavSide.vue:64 | GET /{server}/public/local |
| Federated | app/components/nav/NavSide.vue | app/components/nav/NavSide.vue:65 | GET /{server}/public |
| Lists | app/components/nav/NavSide.vue | app/components/nav/NavSide.vue:66 | GET /{server}/lists; signed-in users only |
| Hashtags | app/components/nav/NavSide.vue | app/components/nav/NavSide.vue:67 | GET /hashtags; signed-in users only |
| Collections | app/components/nav/NavSide.vue | app/components/nav/NavSide.vue:68 | GET /{server}/collections; signed-in users only |
| Settings | app/components/nav/NavSide.vue | app/components/nav/NavSide.vue:71 | GET /settings |
| Sign in (form with the server address) | app/components/user/UserSignIn.vue | app/components/user/UserSignIn.vue:92 | POST /api/{server}/login, then the browser goes to the authorize URL it answers |
| Sign in (opens the dialog) | app/components/user/UserSignInEntry.vue | app/components/user/UserSignInEntry.vue:27 | opens the sign-in dialog; on a single-instance deployment the other button starts OAuth at once |
| Switch account | app/components/user/UserSwitcher.vue | app/components/user/UserSwitcher.vue:40 | switchUser: a new client for the chosen account, or its profile when it is the current one |
| Add an existing account | app/components/user/UserSwitcher.vue | app/components/user/UserSwitcher.vue:53 | opens the sign-in dialog, or starts OAuth on a single-instance deployment |
| Sign out {handle} | app/components/user/UserSwitcher.vue | app/components/user/UserSwitcher.vue:61 | signOut: removes the push subscription on the server and the account in the browser |
| Publish | app/components/publish/PublishWidget.vue | app/components/publish/PublishWidget.vue:776 | creates or updates the status on the Mastodon server (publish.ts:124, :127), a whole thread when it has more items |
| Boost | app/components/status/StatusActions.vue | app/components/status/StatusActions.vue:67 | reblog or unreblog on the Mastodon server; opens the sign-in dialog without an account |
| Favourite | app/components/status/StatusActions.vue | app/components/status/StatusActions.vue:111 | favourite or unfavourite on the Mastodon server |
| Bookmark | app/components/status/StatusActions.vue | app/components/status/StatusActions.vue:133 | bookmark or unbookmark on the Mastodon server |
| Translate post / Show untranslated | app/components/status/StatusTranslation.vue | app/components/status/StatusTranslation.vue:37 | translates with the browser's Translator API, or POSTs to translateApi |
| Follow / Unfollow / Unblock / Unmute | app/components/account/AccountFollowButton.vue | app/components/account/AccountFollowButton.vue:83 | follow, unfollow, unblock or unmute the account on the Mastodon server |
| Search field | app/components/search/SearchWidget.vue | app/components/search/SearchWidget.vue:71 | v2 search on the Mastodon server, 300 ms after typing |
| Create list (form) | app/pages/[[server]]/lists/index.vue | app/pages/[[server]]/lists/index.vue:86 | creates a list on the Mastodon server |
| Submit report | app/components/report/ReportModal.vue | app/components/report/ReportModal.vue:208 | creates a report on the Mastodon server |
| Save profile (form) | app/pages/settings/profile/appearance.vue | app/pages/settings/profile/appearance.vue:113 | updateCredentials on the Mastodon server with the changed fields |
| Theme colour | app/components/settings/SettingsThemeColors.vue | app/components/settings/SettingsThemeColors.vue:65 | writes themeColors in the user settings (localStorage), in the browser only |
| Enable push notifications | app/components/notification/NotificationPreferences.client.vue | app/components/notification/NotificationPreferences.client.vue:186 | asks the notification permission, subscribes the push manager and creates the push subscription on the Mastodon server |
| Save push settings (form) | app/components/notification/NotificationPreferences.client.vue | app/components/notification/NotificationPreferences.client.vue:123 | updates the push subscription on the Mastodon server, or subscribes again when the policy changed |
| Unsubscribe from push notifications (form) | app/components/notification/NotificationPreferences.client.vue | app/components/notification/NotificationPreferences.client.vue:166 | removes the push subscription on the Mastodon server and its data in the browser |
| Export tokens | app/pages/settings/users/index.vue | app/pages/settings/users/index.vue:83 | saves a JSON file with every signed-in account and its token |
| Import tokens | app/pages/settings/users/index.vue | app/pages/settings/users/index.vue:88 | reads such a file and adds its accounts to the signed-in ones |
| Update (new version) | app/components/pwa/PwaPrompt.client.vue | app/components/pwa/PwaPrompt.client.vue:12 | updateServiceWorker: the waiting service worker takes over |
| Install | app/components/pwa/PwaInstallPrompt.client.vue | app/components/pwa/PwaInstallPrompt.client.vue:13 | shows the browser's install prompt |
| Command palette (Ctrl/Cmd+K, Ctrl/Cmd+/) | app/components/modal/ModalContainer.vue | app/components/modal/ModalContainer.vue:26 | opens the command panel, in the browser only |

### hook

| kind | module | symbol | at | runs |
| --- | --- | --- | --- | --- |
| global route middleware | @elk-zone/elk | app/middleware/1.permalink.global.ts | app/middleware/1.permalink.global.ts:1 | on every navigation in the browser: for a route with a server it signs in to that public server, or resolves the status or account on the signed-in user's server |
| global route middleware | @elk-zone/elk | app/middleware/2.single-instance.global.ts | app/middleware/2.single-instance.global.ts:1 | on every navigation in the browser: on a single-instance deployment it drops the server from the route |
| named route middleware | @elk-zone/elk | app/middleware/auth.ts | app/middleware/auth.ts:3 | on the 22 pages that name it: without an account it sends to the local timeline, or to /share-target |
| nuxt plugin | @elk-zone/elk | app/plugins/0.setup-users.ts | app/plugins/0.setup-users.ts:7 | first, on server and client: loads the users from IndexedDB, signs in with the token in the query or the current user, provides $masto |
| nuxt plugin | @elk-zone/elk | app/plugins/1.scroll-to-top.ts | app/plugins/1.scroll-to-top.ts:1 |  |
| nuxt plugin | @elk-zone/elk | app/plugins/color-mode.ts | app/plugins/color-mode.ts:3 |  |
| nuxt plugin | @elk-zone/elk | app/plugins/floating-vue.ts | app/plugins/floating-vue.ts:4 |  |
| nuxt plugin, client only | @elk-zone/elk | app/plugins/hydration.client.ts | app/plugins/hydration.client.ts:1 |  |
| nuxt plugin, client only | @elk-zone/elk | app/plugins/magic-keys.client.ts | app/plugins/magic-keys.client.ts:5 | keyboard shortcuts |
| nuxt plugin, client only | @elk-zone/elk | app/plugins/page-lifecycle.client.ts | app/plugins/page-lifecycle.client.ts:5 | on a frozen page it closes IndexedDB and tells the service worker; back from frozen it reloads |
| nuxt plugin | @elk-zone/elk | app/plugins/path.ts | app/plugins/path.ts:1 |  |
| nuxt plugin, client only | @elk-zone/elk | app/plugins/setup-global-effects.client.ts | app/plugins/setup-global-effects.client.ts:5 | applies font size, zen mode and theme colours from the user settings |
| nuxt plugin, server only | @elk-zone/elk | app/plugins/setup-head-script.server.ts | app/plugins/setup-head-script.server.ts:9 | puts in the head an inline script that reads the settings from localStorage before the app starts |
| nuxt plugin | @elk-zone/elk | app/plugins/setup-i18n.ts | app/plugins/setup-i18n.ts:3 |  |
| nuxt plugin, server only | @elk-zone/elk | app/plugins/social.server.ts | app/plugins/social.server.ts:5 | redirects crawlers (301) from a route with a server to the original instance |
| nuxt plugin added by the pwa module, client only | @elk-zone/elk | modules/pwa/runtime/pwa-plugin.client.ts | modules/pwa/runtime/pwa-plugin.client.ts:8 | registers the service worker, provides $pwa |
| nuxt module | @elk-zone/elk | modules/build-env.ts | modules/build-env.ts:8 | at build: env, version and commit into appConfig and #build-info; the public assets of the environment |
| nuxt module | @elk-zone/elk | modules/pwa/index.ts | modules/pwa/index.ts:26 | at build: vite-plugin-pwa, the localized web manifests, the service worker |
| nuxt module | @elk-zone/elk | modules/emoji-mart-translation.ts | modules/emoji-mart-translation.ts:8 |  |
| nuxt module | @elk-zone/elk | modules/purge-comments.ts | modules/purge-comments.ts:6 |  |
| nuxt hook nitro:config | @elk-zone/elk | nuxt.config.ts | nuxt.config.ts:234 | at build: writes the storage driver into the virtual module #storage-config |
| nuxt hook vite:extendConfig | @elk-zone/elk | nuxt.config.ts | nuxt.config.ts:240 | at build: in the server bundle replaces tiptap, prosemirror and other browser libraries with the files of mocks |

### main

| kind | module | declared_in | symbol | at | started_by |
| --- | --- | --- | --- | --- | --- |
| nuxt application | @elk-zone/elk |  | nuxt.config.ts | nuxt.config.ts:18 | nuxt dev, nuxt build (package.json:10, :11) |
| service worker | @elk-zone/elk | config/pwa.ts:10 | service-worker/elk-sw.ts | service-worker/elk-sw.ts:23 |  |
| node script | @elk-zone/elk |  | https-dev-config/local-https-server.mjs | https-dev-config/local-https-server.mjs:8 | start:https (package.json:17): the built server with a local certificate |
| node script | @elk-zone/elk |  | scripts/prepare-translation-status.ts | scripts/prepare-translation-status.ts:61 | prepare, prepare-translation-status (package.json:21, :30) |
| node script | @elk-zone/elk |  | scripts/prepare.ts | scripts/prepare.ts:11 | prepare (package.json:21) |
| node script | @elk-zone/elk |  | scripts/release.ts | scripts/release.ts:5 | release (package.json:33) |
| node script | @elk-zone/elk |  | scripts/avatars.ts | scripts/avatars.ts:30 | update:team:avatars (package.json:28) |
| node script | @elk-zone/elk |  | scripts/cleanup-translations.ts | scripts/cleanup-translations.ts:65 | cleanup-translations (package.json:29) |
| node script | @elk-zone/elk |  | scripts/generate-pwa-icons.ts | scripts/generate-pwa-icons.ts:1 | generate-pwa-icons (package.json:31) |
| nuxt application | elk-docs |  | docs/nuxt.config.ts | docs/nuxt.config.ts:2 | nuxt dev, nuxt build, nuxt generate (docs/package.json:6, :7, :8) |

### scheduled

| module | symbol | at | every | does |
| --- | --- | --- | --- | --- |
| @elk-zone/elk | modules/pwa/runtime/pwa-plugin.client.ts::registerPeriodicSync | modules/pwa/runtime/pwa-plugin.client.ts:23 | 1 hour (setInterval in the page, once the service worker is active) | fetches the service worker URL without cache and, on 200, updates the registration |

### event

| module | event | where | symbol | at | sent_at | handled_at |
| --- | --- | --- | --- | --- | --- | --- |
| @elk-zone/elk | push | service worker | service-worker/web-push-notifications.ts::onPush | service-worker/elk-sw.ts:106 |  |  |
| @elk-zone/elk | notificationclick | service worker | service-worker/web-push-notifications.ts::onNotificationClick | service-worker/elk-sw.ts:107 |  |  |
| @elk-zone/elk | fetch | service worker | service-worker/share-target.ts::onShareTarget | service-worker/elk-sw.ts:108 |  |  |
| @elk-zone/elk | message SKIP_WAITING | service worker | service-worker/elk-sw.ts | service-worker/elk-sw.ts:14 |  |  |
| @elk-zone/elk | message ready-to-receive | service worker | service-worker/share-target.ts | service-worker/share-target.ts:6 | app/composables/web-share-target.ts:15 |  |
| @elk-zone/elk | message elk-frozen | service worker | service-worker/web-push-notifications.ts | service-worker/web-push-notifications.ts:13 | app/plugins/page-lifecycle.client.ts:32 |  |
| @elk-zone/elk | message compose-with-shared-data | page | app/composables/web-share-target.ts::useWebShareTarget | app/composables/web-share-target.ts:9 | service-worker/share-target.ts:62 | app/components/publish/PublishWidget.vue:310 |
| @elk-zone/elk | page lifecycle statechange | page | app/plugins/page-lifecycle.client.ts | app/plugins/page-lifecycle.client.ts:10 |  |  |
| @elk-zone/elk | beforeinstallprompt | page | modules/pwa/runtime/pwa-plugin.client.ts | modules/pwa/runtime/pwa-plugin.client.ts:85 |  |  |
| @elk-zone/elk | appinstalled | page | modules/pwa/runtime/pwa-plugin.client.ts | modules/pwa/runtime/pwa-plugin.client.ts:86 |  |  |
| @elk-zone/elk | streaming user | page | app/components/timeline/TimelineHome.vue | app/components/timeline/TimelineHome.vue:9 |  |  |
| @elk-zone/elk | streaming user (unread notifications count) | page | app/composables/masto/notification.ts::useNotifications | app/composables/masto/notification.ts:41 |  |  |
| @elk-zone/elk | streaming user.notification | page | app/components/timeline/TimelineNotifications.vue | app/components/timeline/TimelineNotifications.vue:17 |  |  |
| @elk-zone/elk | streaming public | page | app/components/timeline/TimelinePublic.vue | app/components/timeline/TimelinePublic.vue:5 |  |  |
| @elk-zone/elk | streaming public.local | page | app/components/timeline/TimelinePublicLocal.vue | app/components/timeline/TimelinePublicLocal.vue:5 |  |  |
| @elk-zone/elk | streaming list | page | app/pages/[[server]]/list/[list]/index/index.vue | app/pages/[[server]]/list/[list]/index/index.vue:12 |  |  |
| @elk-zone/elk | streaming hashtag | page | app/pages/[[server]]/tags/[tag].vue | app/pages/[[server]]/tags/[tag].vue:15 |  |  |

### test

| module | runner | project | at | suite |
| --- | --- | --- | --- | --- |
| @elk-zone/elk | vitest | nuxt (the one project of vitest.config.ts:14) | tests/nuxt/content-rich.test.ts:21 | content-rich, editor |
| @elk-zone/elk | vitest |  | tests/nuxt/html-parse.test.ts:6 | html-parse |
| @elk-zone/elk | vitest |  | tests/nuxt/html-to-text.test.ts:3 | html-to-text |
| @elk-zone/elk | vitest |  | tests/unit/hashtag-suggestion.test.ts:9 | hashtag suggestion |
| @elk-zone/elk | vitest |  | tests/unit/language.test.ts:4 | language |
| @elk-zone/elk | vitest |  | tests/unit/permalinks.test.ts:16 | permalinks |
| @elk-zone/elk | vitest |  | tests/unit/reorder-timeline.test.ts:68 | timeline reordering |

## 10. Routes and their callers

| module | method | path | caller | handler | note | by | status | query |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| @elk-zone/elk | POST | /api/[server]/login | app/composables/sign-in.ts:30 | server/api/[server]/login.ts:5 | single-instance deployment: the server is the public one |  |  |  |
| @elk-zone/elk | POST | /api/[server]/login | app/composables/sign-in.ts:41 | server/api/[server]/login.ts:5 |  |  |  |  |
| @elk-zone/elk | GET | /api/[server]/oauth/[origin] | server/utils/shared.ts:51 | server/api/[server]/oauth/[origin].ts:5 |  | redirect of the Mastodon server to the redirect_uri built here and sent at registration (server/utils/shared.ts:66) and at authorization (server/api/[server]/login.ts:30) |  |  |
| @elk-zone/elk | GET | /api/list-servers | app/components/user/UserSignIn.vue:82 | server/api/list-servers.ts:3 |  |  |  |  |
| @elk-zone/elk | GET | /signin/callback | server/api/[server]/oauth/[origin].ts:49 | app/pages/home.vue |  | redirect | 302 |  |
| @elk-zone/elk | GET | /signin/callback | server/api/[server]/oauth/[origin].ts:83 | app/pages/home.vue | after the app was registered again | redirect | 302 |  |
| @elk-zone/elk | GET | /home | app/pages/home.vue:10 | app/pages/home.vue |  | router.push, from the alias /signin/callback |  |  |
| @elk-zone/elk | POST | /web-share-target | modules/pwa/i18n.ts:119 | service-worker/share-target.ts::onShareTarget |  | share_target of the web manifest: the operating system posts the shared content |  |  |
| @elk-zone/elk | GET | /home | service-worker/share-target.ts:24 | app/pages/home.vue |  | redirect | 303 | share-target=true |
| @elk-zone/elk | GET | /notifications | app/middleware/auth.ts:21 | app/pages/notifications.vue |  | navigateTo, from the PWA shortcut |  |  |
| @elk-zone/elk | GET | /[[server]]/public/local | app/middleware/auth.ts:23 | app/pages/[[server]]/public/local.vue |  | navigateTo |  |  |
| @elk-zone/elk | GET | /[[server]]/public/local | app/middleware/auth.ts:28 | app/pages/[[server]]/public/local.vue |  | navigateTo |  |  |
| @elk-zone/elk | GET | /share-target | app/middleware/auth.ts:33 | app/pages/share-target.vue |  | navigateTo, without an account on /home?share-target |  |  |
| @elk-zone/elk | GET | /[[server]]/public/local | app/middleware/auth.ts:35 | app/pages/[[server]]/public/local.vue |  | navigateTo, without an account |  |  |
| @elk-zone/elk | GET | /home | app/middleware/auth.ts:39 | app/pages/home.vue |  | navigateTo, from / with an account |  |  |
| @elk-zone/elk | GET | /home | app/middleware/1.permalink.global.ts:59 | app/pages/home.vue |  | middleware return, when the permalink is not found |  |  |
| @elk-zone/elk | GET | / | app/composables/users.ts:277 | app/pages/index.vue |  | router.push, after the last account signed out |  |  |
| @elk-zone/elk | GET | /compose | app/composables/masto/status.ts:86 | app/pages/compose.vue |  | navigateTo |  | quote={status id} |
| @elk-zone/elk | GET | /home | app/pages/intent/post.vue:18 | app/pages/home.vue |  | router.replace |  |  |
| @elk-zone/elk | GET | /settings/notifications | app/pages/settings/notifications/push-notifications.vue:5 | app/pages/settings/notifications/index.vue |  | navigateTo |  |  |
| @elk-zone/elk | GET | / | app/pages/share-target.vue:5 | app/pages/index.vue |  | navigateTo, when the PWA is off |  |  |
| @elk-zone/elk | GET | /[[server]]/search | app/components/nav/NavSide.vue:40 | app/pages/[[server]]/search.vue |  |  |  |  |
| @elk-zone/elk | GET | /home | app/components/nav/NavSide.vue:43 | app/pages/home.vue |  |  |  |  |
| @elk-zone/elk | GET | /notifications | app/components/nav/NavSide.vue:44 | app/pages/notifications.vue |  |  |  |  |
| @elk-zone/elk | GET | /notifications/[filter] | app/components/nav/NavSide.vue:44 | app/pages/notifications/[filter].vue | when a last filter is remembered (app/components/nav/NavSide.vue:20) |  |  |  |
| @elk-zone/elk | GET | /conversations | app/components/nav/NavSide.vue:54 | app/pages/conversations.vue |  |  |  |  |
| @elk-zone/elk | GET | /favourites | app/components/nav/NavSide.vue:55 | app/pages/favourites.vue |  |  |  |  |
| @elk-zone/elk | GET | /bookmarks | app/components/nav/NavSide.vue:56 | app/pages/bookmarks.vue |  |  |  |  |
| @elk-zone/elk | GET | /compose | app/components/nav/NavSide.vue:59 | app/pages/compose.vue |  |  |  |  |
| @elk-zone/elk | GET | /scheduled-posts | app/components/nav/NavSide.vue:60 | app/pages/scheduled-posts.vue |  |  |  |  |
| @elk-zone/elk | GET | /[[server]]/explore | app/components/nav/NavSide.vue:63 | app/pages/[[server]]/explore.vue |  |  |  |  |
| @elk-zone/elk | GET | /[[server]]/public/local | app/components/nav/NavSide.vue:64 | app/pages/[[server]]/public/local.vue |  |  |  |  |
| @elk-zone/elk | GET | /[[server]]/public | app/components/nav/NavSide.vue:65 | app/pages/[[server]]/public/index.vue |  |  |  |  |
| @elk-zone/elk | GET | /[[server]]/lists | app/components/nav/NavSide.vue:66 | app/pages/[[server]]/lists.vue |  |  |  |  |
| @elk-zone/elk | GET | /hashtags | app/components/nav/NavSide.vue:67 | app/pages/hashtags.vue |  |  |  |  |
| @elk-zone/elk | GET | /[[server]]/collections | app/components/nav/NavSide.vue:68 | app/pages/[[server]]/collections.vue |  |  |  |  |
| @elk-zone/elk | GET | /settings | app/components/nav/NavSide.vue:71 | app/pages/settings.vue |  |  |  |  |

## 11. Calls to external services

| method | path | to | what | caller | client | through | chain |
| --- | --- | --- | --- | --- | --- | --- | --- |
| POST | /api/v1/apps | Mastodon | registers Elk as an OAuth app: client_name, website, redirect_uris, scopes | server/utils/shared.ts:58 | $fetch (ofetch), on Elk's server |  |  |
| GET | /api/v2/instance | Mastodon | the VAPID public key of the instance; a failure is ignored | server/utils/shared.ts:70 | $fetch (ofetch), on Elk's server |  |  |
| POST | /oauth/token | Mastodon | authorization code for the access token, with the app's client id and secret; 3 retries | server/api/[server]/oauth/[origin].ts:33 | $fetch, on Elk's server |  |  |
| POST | /oauth/token | Mastodon | the same exchange again, after the app was registered anew (invalid_client) | server/api/[server]/oauth/[origin].ts:67 | $fetch, on Elk's server |  |  |
| GET | /oauth/authorize | Mastodon | the authorize page of the server, with client_id, scope, redirect_uri, lang and force_login | app/composables/sign-in.ts:50 | browser navigation | server/api/[server]/login.ts:33 |  |
| GET | {the rest of the route path after the server} | Mastodon | crawlers are sent to the original page on the instance | app/plugins/social.server.ts:17 | redirect 301, on Elk's server |  |  |
| GET | /nodeinfo/2.0 | Mastodon | the software of the server (GoToSocial detection); a failure is ignored | app/composables/users.ts:84 | fetch, in the browser |  |  |
| GET | /api/v1/notifications/{notification_id} | Mastodon | the notification a push message names, with the Bearer token of the matching account | service-worker/notification.ts:15 | fetch, in the service worker |  |  |
| POST | {translateApi} | LibreTranslate | q, source, target, format html and an empty api_key; only when the browser has no Translator API | app/composables/masto/translate.ts:81 | $fetch, in the browser |  |  |
| GET | /{github}.png?size={60\|100} | github | the avatar of each team member, saved in public/avatars | scripts/avatars.ts:25 | ofetch, in a development script |  |  |
| GET | /{user}.png?size=256 | github | the avatar of the owner on a GitHub link card (experimental preference) | app/components/status/StatusPreviewGitHub.vue:67 | image URL, loaded by the browser |  |  |
| GET | /{author}.png?size=64 | github | the avatar of the author on a GitHub link card | app/components/status/StatusPreviewGitHub.vue:80 | image URL, loaded by the browser |  |  |
|  |  | github | writes the release notes of the tag; the request is inside the tool | .github/workflows/release.yml:24 | npx changelogithub, in CI |  |  |
|  |  | github | the release branch reset to main | scripts/release.ts:14 | git push --force (simple-git) |  |  |
|  |  | GitHub Container Registry | pushes the image of one architecture, not on pull requests | .github/workflows/docker.yml:48 | docker/build-push-action, in CI |  |  |
|  |  | GitHub Container Registry | creates and pushes the manifest list of the two architectures | .github/workflows/docker.yml:95 | docker buildx imagetools, in CI |  |  |
|  |  | Cloudflare Workers KV | get, set, has, remove and list of the registered apps; the requests are inside the driver | server/utils/shared.ts:30 | unstorage driver cloudflare-kv-http, on Elk's server |  |  |
|  |  | vercel.kv | the same store on Vercel KV; the requests are inside the driver | server/utils/shared.ts:38 | unstorage driver vercel-kv, on Elk's server |  |  |
| GET | /api/v2/instance | Mastodon | the instance, at every login and switch | app/composables/masto/masto.ts:41 | masto.js REST |  | v2.instance.fetch |
| GET | /api/v1/instance | Mastodon | the fallback when v2 answers 404 | app/composables/masto/masto.ts:43 | masto.js REST |  | v1.instance.fetch |
| GET | /api/v1/push/subscription | Mastodon | the push subscription of the account, when the PWA is on | app/composables/users.ts:107 | masto.js REST |  | v1.push.subscription.fetch |
| GET | /api/v1/preferences | Mastodon | the preferences of the account | app/composables/users.ts:157 | masto.js REST |  | v1.preferences.fetch |
|  |  | Mastodon | the account of the token | app/composables/users.ts:166 | masto.js REST |  | v1.accounts.verifyCredentials |
| DELETE | /api/v1/push/subscription | Mastodon | removes the push subscription, at sign out and at unsubscribe | app/composables/users.ts:228 | masto.js REST |  | v1.push.subscription.remove |
| GET | /api/v1/statuses/{id} | Mastodon | one status | app/composables/cache.ts:28 | masto.js REST |  | v1.statuses.$select(id).fetch |
| GET | /api/v1/accounts/{id} | Mastodon | one account by id | app/composables/cache.ts:48 | masto.js REST |  | v1.accounts.$select(id).fetch |
|  |  | Mastodon | one account by handle | app/composables/cache.ts:73 | masto.js REST |  | v1.accounts.lookup |
| GET | /api/v1/search | Mastodon | one account by handle on GoToSocial | app/composables/cache.ts:77 | masto.js REST |  | v1.search.list |
| GET | /api/v1/tags/{name} | Mastodon | one hashtag | app/composables/cache.ts:102 | masto.js REST |  | v1.tags.$select(tagName).fetch |
| GET | /api/v1/custom_emojis | Mastodon | the custom emojis of the server, at most once a day | app/composables/emojis.ts:23 | masto.js REST |  | v1.customEmojis.list |
| POST | /api/v1/markers | Mastodon | the last read notification | app/composables/masto/notification.ts:18 | masto.js REST |  | v1.markers.create |
| GET | /api/v1/markers | Mastodon | the read position of the notifications | app/composables/masto/notification.ts:46 | masto.js REST |  | v1.markers.fetch |
| GET | /api/v1/notifications | Mastodon | the notifications after the read position, for the unread count | app/composables/masto/notification.ts:47 | masto.js REST |  | v1.notifications.list |
| POST | /api/v1/statuses | Mastodon | a new status, also a scheduled one | app/composables/masto/publish.ts:124 | masto.js REST |  | v1.statuses.create |
|  |  | Mastodon | an edited status | app/composables/masto/publish.ts:127 | masto.js REST |  | v1.statuses.$select(id).update |
| POST | /api/v1/media | Mastodon | one attachment | app/composables/masto/publish.ts:272 | masto.js REST |  | v1.media.create |
|  |  | Mastodon | the description of an attachment | app/composables/masto/publish.ts:306 | masto.js REST |  | v1.media.$select(id).update |
| GET | /api/v1/accounts/relationships | Mastodon | the relationships with the accounts shown, in one batch | app/composables/masto/relationship.ts:34 | masto.js REST |  | v1.accounts.relationships.fetch |
|  |  | Mastodon | follow or unfollow | app/composables/masto/relationship.ts:71 | masto.js REST |  | v1.accounts.$select(id)[unfollow\|follow] |
|  |  | Mastodon | mute, with duration and notifications | app/composables/masto/relationship.ts:97 | masto.js REST |  | v1.accounts.$select(id).mute |
|  |  | Mastodon | unmute | app/composables/masto/relationship.ts:101 | masto.js REST |  | v1.accounts.$select(id).unmute |
|  |  | Mastodon | block or unblock | app/composables/masto/relationship.ts:120 | masto.js REST |  | v1.accounts.$select(id)[block\|unblock] |
| POST or DELETE | /api/v1/domain_blocks | Mastodon | block or unblock the domain of an account | app/composables/masto/relationship.ts:142 | masto.js REST |  | v1.domainBlocks[create\|remove] |
| GET | /api/v2/search | Mastodon | accounts, hashtags and statuses for a query | app/composables/masto/search.ts:75 | masto.js REST |  | v2.search.list |
|  |  | Mastodon | favourite or unfavourite | app/composables/masto/status.ts:59 | masto.js REST |  | v1.statuses.$select(id)[unfavourite\|favourite] |
|  |  | Mastodon | boost or undo it | app/composables/masto/status.ts:70 | masto.js REST |  | v1.statuses.$select(id)[unreblog\|reblog] |
|  |  | Mastodon | bookmark or remove it | app/composables/masto/status.ts:90 | masto.js REST |  | v1.statuses.$select(id)[unbookmark\|bookmark] |
|  |  | Mastodon | pin on the profile or unpin | app/composables/masto/status.ts:95 | masto.js REST |  | v1.statuses.$select(id)[unpin\|pin] |
|  |  | Mastodon | mute or unmute the conversation | app/composables/masto/status.ts:100 | masto.js REST |  | v1.statuses.$select(id)[unmute\|mute] |
| POST | /api/v1/push/subscription | Mastodon | the push subscription: endpoint, keys, alerts and policy | app/composables/push-notifications/createPushSubscription.ts:129 | masto.js REST |  | v1.push.subscription.create |
|  |  | Mastodon | the alerts of the push subscription | app/composables/push-notifications/usePushManager.ts:179 | masto.js REST |  | v1.push.subscription.update |
| GET | /api/v2/search | Mastodon | accounts for a mention typed in the editor | app/composables/tiptap/suggestion.ts:30 | masto.js REST |  | v2.search.list |
| GET | /api/v2/search | Mastodon | hashtags for a tag typed in the editor | app/composables/tiptap/suggestion.ts:61 | masto.js REST |  | v2.search.list |
| GET | /api/v2/search | Mastodon | resolves the original URL of a status or account on the user's server | app/middleware/1.permalink.global.ts:46 | masto.js REST |  | v2.search.list |
|  |  | Mastodon | unblock | app/components/account/AccountFollowButton.vue:23 | masto.js REST |  | v1.accounts.$select(id).unblock |
|  |  | Mastodon | unmute | app/components/account/AccountFollowButton.vue:36 | masto.js REST |  | v1.accounts.$select(id).unmute |
|  |  | Mastodon | accepts a follow request | app/components/account/AccountFollowRequestButton.vue:15 | masto.js REST |  | v1.followRequests.$select(id).authorize |
|  |  | Mastodon | rejects a follow request | app/components/account/AccountFollowRequestButton.vue:28 | masto.js REST |  | v1.followRequests.$select(id).reject |
|  |  | Mastodon | turns the notifications of an account's posts on or off | app/components/account/AccountHeader.vue:56 | masto.js REST |  | v1.accounts.$select(id).follow |
| POST | /api/v1/accounts/{id}/note | Mastodon | the personal note on an account | app/components/account/AccountHeader.vue:100 | masto.js REST |  | v1.accounts.$select(id).note.create |
|  |  | Mastodon | shows or hides the boosts of an account | app/components/account/AccountMoreButton.vue:40 | masto.js REST |  | v1.accounts.$select(id).follow |
| POST | /api/v1/accounts/{id}/note | Mastodon | empties the personal note | app/components/account/AccountMoreButton.vue:51 | masto.js REST |  | v1.accounts.$select(id).note.create |
| POST | /api/v1/lists/{id}/accounts | Mastodon | adds an account to a list | app/components/list/Account.vue:19 | masto.js REST |  | v1.lists.$select(id).accounts.create |
| DELETE | /api/v1/lists/{id}/accounts | Mastodon | removes an account from a list | app/components/list/Account.vue:21 | masto.js REST |  | v1.lists.$select(id).accounts.remove |
|  |  | Mastodon | renames a list | app/components/list/ListEntry.vue:43 | masto.js REST |  | v1.lists.$select(id).update |
| DELETE | /api/v1/lists/{id} | Mastodon | deletes a list | app/components/list/ListEntry.vue:74 | masto.js REST |  | v1.lists.$select(id).remove |
| GET | /api/v1/lists | Mastodon | the user's lists | app/components/list/Lists.vue:7 | masto.js REST |  | v1.lists.list |
| GET | /api/v1/accounts/{id}/lists | Mastodon | the lists an account is in | app/components/list/Lists.vue:8 | masto.js REST |  | v1.accounts.$select(id).lists.list |
| POST | /api/v1/lists/{id}/accounts | Mastodon | adds the account to a list | app/components/list/Lists.vue:18 | masto.js REST |  | v1.lists.$select(id).accounts.create |
| DELETE | /api/v1/lists/{id}/accounts | Mastodon | removes the account from a list | app/components/list/Lists.vue:22 | masto.js REST |  | v1.lists.$select(id).accounts.remove |
| GET | /api/v2/instance | Mastodon | the rules of the server | app/components/report/ReportModal.vue:17 | masto.js REST |  | v2.instance.fetch |
| GET | /api/v1/accounts/{id}/statuses | Mastodon | the 5 statuses before the reported one | app/components/report/ReportModal.vue:37 | masto.js REST |  | v1.accounts.$select(id).statuses.list |
| GET | /api/v1/accounts/{id}/statuses | Mastodon | the 5 statuses after the reported one | app/components/report/ReportModal.vue:41 | masto.js REST |  | v1.accounts.$select(id).statuses.list |
| GET | /api/v1/accounts/{id}/statuses | Mastodon | the 10 latest statuses of the reported account | app/components/report/ReportModal.vue:51 | masto.js REST |  | v1.accounts.$select(id).statuses.list |
| POST | /api/v1/reports | Mastodon | the report | app/components/report/ReportModal.vue:60 | masto.js REST |  | v1.reports.create |
| GET | /api/v1/statuses/{id}/history | Mastodon | the edit history of a status | app/components/status/edit/StatusEditHistory.vue:9 | masto.js REST |  | v1.statuses.$select(id).history.list |
| DELETE | /api/v1/statuses/{id} | Mastodon | deletes a status | app/components/status/StatusActionsMore.vue:75 | masto.js REST |  | v1.statuses.$select(id).remove |
| DELETE | /api/v1/statuses/{id} | Mastodon | deletes a status to redraft it | app/components/status/StatusActionsMore.vue:101 | masto.js REST |  | v1.statuses.$select(id).remove |
| POST | /api/v1/polls/{id}/votes | Mastodon | a vote in a poll | app/components/status/StatusPoll.vue:42 | masto.js REST |  | v1.polls.$select(id).votes.create |
| GET | /api/v1/polls/{id} | Mastodon | the poll again | app/components/status/StatusPoll.vue:52 | masto.js REST |  | v1.polls.$select(id).fetch |
| GET | /api/v1/statuses/{id}/favourited_by or /api/v1/statuses/{id}/reblogged_by | Mastodon | who favourited or boosted a status | app/components/status/StatusReactedBy.vue:11 | masto.js REST |  | v1.statuses.$select(id)[favouritedBy\|rebloggedBy].list |
| GET | /api/v1/statuses/{id}/quotes | Mastodon | the statuses that quote a status | app/components/status/StatusReactedBy.vue:15 | masto.js REST |  | v1.statuses.$select(id).quotes.list |
| DELETE | /api/v1/scheduled_statuses/{id} | Mastodon | cancels a scheduled status | app/components/status/StatusScheduledCard.vue:28 | masto.js REST |  | v1.scheduledStatuses.$select(id).remove |
|  |  | Mastodon | unfollows a hashtag | app/components/tag/TagActionButton.vue:23 | masto.js REST |  | v1.tags.$select(name).unfollow |
|  |  | Mastodon | follows a hashtag | app/components/tag/TagActionButton.vue:25 | masto.js REST |  | v1.tags.$select(name).follow |
| GET | /api/v1/blocks | Mastodon | the blocked accounts | app/components/timeline/TimelineBlocks.vue:2 | masto.js REST |  | v1.blocks.list |
| GET | /api/v1/bookmarks | Mastodon | the bookmarked statuses | app/components/timeline/TimelineBookmarks.vue:2 | masto.js REST |  | v1.bookmarks.list |
| GET | /api/v1/conversations | Mastodon | the private conversations | app/components/timeline/TimelineConversations.vue:2 | masto.js REST |  | v1.conversations.list |
| GET | /api/v1/domain_blocks | Mastodon | the blocked domains | app/components/timeline/TimelineDomainBlocks.vue:3 | masto.js REST |  | v1.domainBlocks.list |
| DELETE | /api/v1/domain_blocks | Mastodon | unblocks a domain | app/components/timeline/TimelineDomainBlocks.vue:6 | masto.js REST |  | v1.domainBlocks.remove |
| GET | /api/v1/favourites | Mastodon | the favourited statuses | app/components/timeline/TimelineFavourites.vue:2 | masto.js REST |  | v1.favourites.list |
| GET | /api/v1/timelines/home | Mastodon | the home timeline, 30 at a time (10 on a slow network) | app/components/timeline/TimelineHome.vue:8 | masto.js REST |  | v1.timelines.home.list |
| GET | /api/v1/followed_tags | Mastodon | the followed hashtags | app/components/timeline/TimelineHome.vue:18 | masto.js REST |  | v1.followedTags.list |
| GET | /api/v1/mutes | Mastodon | the muted accounts | app/components/timeline/TimelineMutes.vue:2 | masto.js REST |  | v1.mutes.list |
| GET | /api/v1/notifications | Mastodon | the notifications, with the type filter | app/components/timeline/TimelineNotifications.vue:15 | masto.js REST |  | v1.notifications.list |
| GET | /api/v1/accounts/{id}/statuses | Mastodon | the pinned statuses of the current account | app/components/timeline/TimelinePinned.vue:2 | masto.js REST |  | v1.accounts.$select(id).statuses.list |
| GET | /api/v1/timelines/public | Mastodon | the federated timeline | app/components/timeline/TimelinePublic.vue:4 | masto.js REST |  | v1.timelines.public.list |
| GET | /api/v1/followed_tags | Mastodon | the followed hashtags | app/components/timeline/TimelinePublic.vue:13 | masto.js REST |  | v1.followedTags.list |
| GET | /api/v1/timelines/public | Mastodon | the local timeline (local: true) | app/components/timeline/TimelinePublicLocal.vue:4 | masto.js REST |  | v1.timelines.public.list |
| GET | /api/v1/followed_tags | Mastodon | the followed hashtags | app/components/timeline/TimelinePublicLocal.vue:13 | masto.js REST |  | v1.followedTags.list |
| GET | /api/v1/scheduled_statuses | Mastodon | the scheduled statuses | app/components/timeline/TimelineScheduledPosts.vue:2 | masto.js REST |  | v1.scheduledStatuses.list |
| GET | /api/v1/followed_tags | Mastodon | the followed hashtags, 20 at a time | app/pages/hashtags/index.vue:9 | masto.js REST |  | v1.followedTags.list |
|  |  | Mastodon | the changed fields of the profile | app/pages/settings/profile/appearance.vue:63 | masto.js REST |  | v1.accounts.updateCredentials |
| GET | /api/v1/statuses/{id}/context | Mastodon | the ancestors and descendants of a status | app/pages/[[server]]/@[account]/[status].vue:25 | masto.js REST |  | v1.statuses.$select(id).context.fetch |
| GET | /api/v1/accounts/{id}/statuses | Mastodon | the pinned statuses of an account | app/pages/[[server]]/@[account]/index/index.vue:26 | masto.js REST |  | v1.accounts.$select(id).statuses.list |
| GET | /api/v1/accounts/{id}/statuses | Mastodon | the statuses of an account, without replies | app/pages/[[server]]/@[account]/index/index.vue:27 | masto.js REST |  | v1.accounts.$select(id).statuses.list |
| GET | /api/v1/accounts/{id}/statuses | Mastodon | the statuses of an account, with replies | app/pages/[[server]]/@[account]/index/with_replies.vue:10 | masto.js REST |  | v1.accounts.$select(id).statuses.list |
| GET | /api/v1/accounts/{id}/statuses | Mastodon | the statuses of an account that have media | app/pages/[[server]]/@[account]/index/media.vue:10 | masto.js REST |  | v1.accounts.$select(id).statuses.list |
| GET | /api/v1/accounts/{id}/followers | Mastodon | the followers of an account | app/pages/[[server]]/@[account]/index/followers.vue:9 | masto.js REST |  | v1.accounts.$select(id).followers.list |
| GET | /api/v1/accounts/{id}/following | Mastodon | the accounts an account follows | app/pages/[[server]]/@[account]/index/following.vue:9 | masto.js REST |  | v1.accounts.$select(id).following.list |
| GET | /api/v1/accounts/{id}/collections | Mastodon | the collections of an account | app/pages/[[server]]/@[account]/index/collections.vue:21 | masto.js REST |  | v1.accounts.$select(id).collections.list |
| GET | /api/v1/accounts/{id}/collections | Mastodon | the collections of the current account | app/pages/[[server]]/collections/index.vue:23 | masto.js REST |  | v1.accounts.$select(id).collections.list |
| GET | /api/v1/accounts/{id}/in_collections | Mastodon | the collections the current account is in | app/pages/[[server]]/collections/index.vue:24 | masto.js REST |  | v1.accounts.$select(id).inCollections.list |
| GET | /api/v1/collections/{id} | Mastodon | one collection | app/pages/[[server]]/collections/[id].vue:18 | masto.js REST |  | v1.collections.$select(id).fetch |
| GET | /api/v1/trends/statuses | Mastodon | the trending statuses | app/pages/[[server]]/explore/index.vue:9 | masto.js REST |  | v1.trends.statuses.list |
| GET | /api/v1/trends/links | Mastodon | the trending links | app/pages/[[server]]/explore/links.vue:9 | masto.js REST |  | v1.trends.links.list |
| GET | /api/v1/trends/tags | Mastodon | the trending hashtags | app/pages/[[server]]/explore/tags.vue:10 | masto.js REST |  | v1.trends.tags.list |
| GET | /api/v2/suggestions | Mastodon | the suggested accounts | app/pages/[[server]]/explore/users.vue:10 | masto.js REST |  | v2.suggestions.list |
| GET | /api/v1/lists/{id} | Mastodon | one list | app/pages/[[server]]/list/[list]/index.vue:35 | masto.js REST |  | v1.lists.$select(id).fetch |
| GET | /api/v1/timelines/list/{id} | Mastodon | the timeline of a list | app/pages/[[server]]/list/[list]/index/index.vue:11 | masto.js REST |  | v1.timelines.list.$select(id).list |
| GET | /api/v1/lists/{id}/accounts | Mastodon | the accounts of a list, paginated | app/pages/[[server]]/list/[list]/index/accounts.vue:18 | masto.js REST |  | v1.lists.$select(id).accounts.list |
| GET | /api/v1/lists/{id}/accounts | Mastodon | the accounts of a list, up to 1000 at once | app/pages/[[server]]/list/[list]/index/accounts.vue:21 | masto.js REST |  | v1.lists.$select(id).accounts.list |
| POST | /api/v1/lists/{id}/accounts | Mastodon | adds an account to the list from the list-accounts page | app/pages/[[server]]/list/[list]/index/accounts.vue:49 | masto.js REST |  | v1.lists.$select(id).accounts.create |
| DELETE | /api/v1/lists/{id}/accounts | Mastodon | removes an account from the list from the list-accounts page | app/pages/[[server]]/list/[list]/index/accounts.vue:60 | masto.js REST |  | v1.lists.$select(id).accounts.remove |
| GET | /api/v1/lists | Mastodon | the user's lists | app/pages/[[server]]/lists/index.vue:12 | masto.js REST |  | v1.lists.list |
| POST | /api/v1/lists | Mastodon | a new list | app/pages/[[server]]/lists/index.vue:33 | masto.js REST |  | v1.lists.create |
| GET | /api/v1/tags/{name} | Mastodon | one hashtag | app/pages/[[server]]/tags/[tag].vue:12 | masto.js REST |  | v1.tags.$select(name).fetch |
| GET | /api/v1/timelines/tag/{name} | Mastodon | the timeline of a hashtag | app/pages/[[server]]/tags/[tag].vue:14 | masto.js REST |  | v1.timelines.tag.$select(name).list |
| GET | /api/v1/followed_tags | Mastodon | the followed hashtags | app/pages/[[server]]/tags/[tag].vue:31 | masto.js REST |  | v1.followedTags.list |
|  |  | Mastodon | the user stream: new statuses of the home timeline | app/components/timeline/TimelineHome.vue:9 | masto.js streaming (WebSocket) |  | user.subscribe |
|  |  | Mastodon | the user stream, for the unread notifications count | app/composables/masto/notification.ts:41 | masto.js streaming (WebSocket) |  | user.subscribe |
|  |  | Mastodon | the notification stream | app/components/timeline/TimelineNotifications.vue:17 | masto.js streaming (WebSocket) |  | user.notification.subscribe |
|  |  | Mastodon | the federated stream | app/components/timeline/TimelinePublic.vue:5 | masto.js streaming (WebSocket) |  | public.subscribe |
|  |  | Mastodon | the local stream | app/components/timeline/TimelinePublicLocal.vue:5 | masto.js streaming (WebSocket) |  | public.local.subscribe |
|  |  | Mastodon | the stream of a list | app/pages/[[server]]/list/[list]/index/index.vue:12 | masto.js streaming (WebSocket) |  | list.subscribe |
|  |  | Mastodon | the stream of a hashtag | app/pages/[[server]]/tags/[tag].vue:15 | masto.js streaming (WebSocket) |  | hashtag.subscribe |

## 12. Stores

| store | kind | node_type | key_pattern | holds | writes | reads |
| --- | --- | --- | --- | --- | --- | --- |
| servers/servers:v4 | unstorage mount 'servers' on Elk's server: fs, cloudflare-kv-http, vercel-kv or memory, fixed at build by the storage driver; the two remote drivers sit behind an in-memory copy (server/cache-driver.ts) | entità | servers:v4:{server}:{host}.json | AppInfo: the OAuth app Elk registered on a Mastodon server for one origin (client id, client secret, vapid key), with a ttl of one week where the driver supports it | server/utils/shared.ts:102, server/utils/shared.ts:113, server/utils/shared.ts:119 | server/utils/shared.ts:97, server/utils/shared.ts:98, server/utils/shared.ts:111, server/utils/shared.ts:123 |
| keyval-store/elk-users | IndexedDB, database keyval-store, object store keyval (idb-keyval), in the browser | entità |  | UserLogin[]: every signed-in account with its server, access token, account, vapid key and push subscription | app/composables/idb/index.ts::useAsyncIDBKeyval, app/plugins/0.setup-users.ts:41, app/composables/users.ts:117, app/composables/users.ts:113, app/composables/users.ts:190, app/composables/users.ts:196, app/composables/users.ts:270, app/pages/settings/users/index.vue:59, app/pages/settings/profile/appearance.vue:79, app/composables/push-notifications/usePushManager.ts:88, app/composables/push-notifications/usePushManager.ts:179 | app/plugins/0.setup-users.ts:41, app/plugins/0.setup-users.ts:59, service-worker/notification.ts:5, app/pages/settings/users/index.vue:27 |
| localStorage/elk-users | localStorage, the older place of the users | entità |  | the users of a version before IndexedDB: read once, then removed | app/plugins/0.setup-users.ts:30 | app/plugins/0.setup-users.ts:18 |
| localStorage/elk-current-user-handle | localStorage | entità |  | the acct of the current account | app/composables/users.ts:100, app/composables/users.ts:124, app/composables/users.ts:268, app/composables/users.ts:274 | app/composables/users.ts:34, app/plugins/setup-head-script.server.ts:15, app/plugins/0.setup-users.ts:50 |
| localStorage/elk-servers | localStorage | entità |  | the v2 instance object of every server the user signed in to or visited | app/composables/masto/masto.ts:78, app/composables/users.ts:262 | app/composables/users.ts:30, app/composables/users.ts:48, app/layouts/default.vue:15, app/pages/[[server]]/index.vue:2 |
| localStorage/elk-nodes | localStorage | entità |  | the nodeinfo of each server (software name and version) | app/composables/users.ts:85 | app/composables/users.ts:60 |
| localStorage/elk-settings | localStorage, one entry per account (or [anonymous]) | entità |  | UserSettings: preferences, colour mode, font size, language, languages not to translate, theme colours | app/composables/settings/storage.ts:28, app/composables/settings/storage.ts:14, app/components/settings/SettingsThemeColors.vue:42, app/composables/users.ts:332 | app/composables/settings/storage.ts:10, app/plugins/setup-head-script.server.ts:16, app/plugins/setup-global-effects.client.ts:9, app/composables/sign-in.ts:35 |
| localStorage/elk-drafts | localStorage, one entry per account | entità |  | DraftMap: the drafts of each editor (home, dialog, intent, quote, reply-{id}, edit-{id}) | app/composables/dialog.ts:65, app/components/publish/PublishWidget.vue:77, app/composables/masto/publish.ts:138, app/composables/masto/statusDrafts.ts:170, app/composables/masto/statusDrafts.ts:177, app/composables/masto/statusDrafts.ts:187, app/composables/masto/statusDrafts.ts:220 | app/composables/masto/statusDrafts.ts:12, app/composables/dialog.ts:53 |
| localStorage/elk-custom-emojis | localStorage, one entry per account | entità |  | the custom emojis of the server with the time of the last update | app/composables/emojis.ts:24 | app/composables/emojis.ts:19, app/composables/tiptap/suggestion.ts:89 |
| localStorage/elk-notification | localStorage | entità |  | per account, whether the push warning was dismissed or the subscription asked | app/composables/push-notifications/usePushManager.ts:109, app/components/notification/NotificationPreferences.client.vue:30, app/composables/users.ts:199 | app/components/notification/NotificationPreferences.client.vue:39 |
| localStorage/elk-notification-policy | localStorage | entità |  | per account, the policy of the push subscription | app/composables/push-notifications/usePushManager.ts:137, app/composables/push-notifications/usePushManager.ts:139, app/composables/push-notifications/usePushManager.ts:154, app/composables/users.ts:201 | app/composables/push-notifications/usePushManager.ts:33 |
| localStorage/elk-last-accessed-notification-route | localStorage | entità |  | the last notifications filter opened | app/components/timeline/TimelineNotifications.vue:21, app/components/timeline/TimelineNotifications.vue:26 | app/components/nav/NavSide.vue:15, app/components/nav/button/Notification.vue:9 |
| localStorage/elk-last-accessed-explore-route | localStorage | entità |  | the last Explore tab opened | app/pages/[[server]]/explore/index.vue:18, app/pages/[[server]]/explore/links.vue:18, app/pages/[[server]]/explore/tags.vue:21, app/pages/[[server]]/explore/users.vue:17 | app/components/nav/NavSide.vue:25, app/components/nav/button/Explore.vue:8 |
| localStorage/elk-bottom-nav-buttons | localStorage | entità |  | the buttons chosen for the bottom bar | app/components/settings/SettingsBottomNav.vue:72 | app/components/nav/NavBottom.vue:51, app/components/settings/SettingsBottomNav.vue:35 |
| localStorage/elk-pwa-hide-install | localStorage | entità |  | whether the install prompt was dismissed | modules/pwa/runtime/pwa-plugin.client.ts:95 | modules/pwa/runtime/pwa-plugin.client.ts:72 |
| localStorage/elk-frozen | localStorage | entità |  | whether the page is frozen (page lifecycle) | app/plugins/page-lifecycle.client.ts:12, app/plugins/page-lifecycle.client.ts:18 | app/plugins/page-lifecycle.client.ts:8 |
| localStorage/elk-hide-explore-*-tips | localStorage, three keys (posts, news, tags) | entità |  | whether each Explore tip was closed | app/pages/[[server]]/explore/index.vue:26, app/pages/[[server]]/explore/links.vue:26, app/pages/[[server]]/explore/tags.vue:29 | app/pages/[[server]]/explore/index.vue:11, app/pages/[[server]]/explore/links.vue:11, app/pages/[[server]]/explore/tags.vue:14 |
| memory/LRUCache | in-memory cache of the page (lru-cache, 1000 entries), keyed by server, user and id | entità |  | statuses, accounts and hashtags already fetched, or the promise of the fetch | app/composables/cache.ts:14, app/composables/cache.ts:17, app/composables/cache.ts:32, app/composables/cache.ts:55, app/composables/cache.ts:90, app/composables/cache.ts:106 | app/composables/cache.ts:24, app/composables/cache.ts:43, app/composables/cache.ts:65, app/composables/cache.ts:98 |
| memory/pinia:command | in-memory Pinia store (defineStore('command')) | entità |  | registered command palette providers queried with Fuse.js | app/composables/command.ts:111, app/composables/command.ts:114 | app/composables/command.ts:92, app/composables/command.ts:118 |
| cache storage/workbox precache, elk-webmanifest, elk-emojis | Cache Storage of the service worker (workbox) | filesystem |  | the built files of the app, the web manifests and the emoji images | service-worker/elk-sw.ts:23, service-worker/elk-sw.ts:58, service-worker/elk-sw.ts:73 | service-worker/elk-sw.ts:101, service-worker/precache.ts:59 |
| file/docs/translation-status.json | generated file, not tracked (eslint.config.js:21 ignores it) | filesystem |  | per locale: translated, missing and outdated keys | scripts/prepare-translation-status.ts:110 | docs/app/components/content/TranslationState.vue:4 |
| file/elk-translation-status.json | generated file, not tracked (.gitignore:14) | filesystem |  | per locale: total keys and percentage translated | scripts/prepare-translation-status.ts:139 | app/pages/settings/language/index.vue:6 |
| file/app/constants/themes.json and app/styles/default-theme.css | generated files, tracked | filesystem |  | the nine theme colours and the CSS variables of the default one | scripts/prepare.ts:17, scripts/prepare.ts:22 | app/components/settings/SettingsThemeColors.vue:5, nuxt.config.ts:71 |
| file/public/emojis | generated folder, not tracked (.gitignore:16) | filesystem |  | the icons of the standard emojis, copied from the iconify package | scripts/prepare.ts:11 | nuxt.config.ts:218 |
| file/public/avatars | tracked images, refreshed by a script | filesystem |  | the avatars of the team members, two sizes each | scripts/avatars.ts:14 | nuxt.config.ts:213 |
| file/elk-users-tokens-{date}.json | a file the user saves from and opens in the browser | filesystem |  | every signed-in account with its token | app/pages/settings/users/index.vue:30 | app/pages/settings/users/index.vue:36 |

## 13. Configuration

| kind | declared_in | key | env | value | reads |
| --- | --- | --- | --- | --- | --- |
| build-time choice, read when nuxt.config.ts runs and frozen into the virtual module #storage-config | nuxt.config.ts:156, nuxt.config.ts:238, .env.example:12, netlify.toml:12 | appConfig.storage.driver | NUXT_STORAGE_DRIVER | fs, cloudflare, vercel or memory; without the variable cloudflare in CI and fs elsewhere | server/utils/shared.ts:5, server/utils/shared.ts:24, server/utils/shared.ts:28, server/utils/shared.ts:36, server/utils/shared.ts:45 |
| Nuxt runtime configuration | nuxt.config.ts:182, Dockerfile:55, .env.example:13 | runtimeConfig.storage.fsBase | NUXT_STORAGE_FS_BASE | node_modules/.cache/app; /elk/data in the image | server/utils/shared.ts:26 |
| Nuxt runtime configuration, the token a secret | nuxt.config.ts:161, .env.example:7 | runtimeConfig.cloudflare.accountId, namespaceId, apiToken | NUXT_CLOUDFLARE_ACCOUNT_ID, NUXT_CLOUDFLARE_NAMESPACE_ID, NUXT_CLOUDFLARE_API_TOKEN | empty in the repository | server/utils/shared.ts:31, server/utils/shared.ts:32, server/utils/shared.ts:33 |
| Nuxt runtime configuration, the token a secret | nuxt.config.ts:166 | runtimeConfig.vercel.url, token, env, base | by Nuxt's convention NUXT_VERCEL_URL, NUXT_VERCEL_TOKEN, NUXT_VERCEL_ENV, NUXT_VERCEL_BASE: no file writes these names | empty in the repository | server/utils/shared.ts:39, server/utils/shared.ts:40, server/utils/shared.ts:41, server/utils/shared.ts:42 |
| Nuxt runtime configuration, a secret | nuxt.config.ts:160, .env.example:15 | runtimeConfig.adminKey | NUXT_ADMIN_KEY | empty in the repository | server/api/[server]/clear.ts:8 |
| Nuxt public runtime configuration | nuxt.config.ts:178, .env.example:2 | runtimeConfig.public.defaultServer | NUXT_PUBLIC_DEFAULT_SERVER | m.webtoo.ls | app/plugins/0.setup-users.ts:90, tests/nuxt/content-rich.test.ts:18 |
| Nuxt public runtime configuration | nuxt.config.ts:179, .env.example:3 | runtimeConfig.public.singleInstance | NUXT_PUBLIC_SINGLE_INSTANCE | no | app/composables/sign-in.ts:4, app/middleware/1.permalink.global.ts:27, app/middleware/2.single-instance.global.ts:2 |
| Nuxt public runtime configuration | nuxt.config.ts:176, .env.example:1 | runtimeConfig.public.translateApi | NUXT_PUBLIC_TRANSLATE_API | empty in the repository | app/composables/masto/translate.ts:81 |
| Nuxt public runtime configuration | nuxt.config.ts:173, .env.example:4 | runtimeConfig.public.privacyPolicyUrl | NUXT_PUBLIC_PRIVACY_POLICY_URL | empty in the repository | app/components/nav/NavFooter.vue:79, app/components/nav/NavFooter.vue:81 |
| build-time define of Vite: the value of the variable is compiled into the client | nuxt.config.ts:102, package.json:13 | process.mock | MOCK_USER | false unless MOCK_USER is set and the build is not in CI (or is a preview) | app/composables/users.ts:18, app/plugins/0.setup-users.ts:5, app/plugins/0.setup-users.ts:13 |
| build-time choice | config/pwa.ts:7, config/pwa.ts:24, package.json:12 | pwa.disable, pwa.devOptions.enabled | VITE_DEV_PWA | the PWA is off in development unless the variable is true | modules/pwa/index.ts:45 |
| build-time, given by Netlify | config/env.ts:12, config/env.ts:20, config/env.ts:28 | isPR, gitBranch, isPreview | PULL_REQUEST, BRANCH, CONTEXT | decide the build environment: dev, preview, canary or release | config/env.ts:34, config/env.ts:63, nuxt.config.ts:102 |
| environment of the built server (Nitro reads it; no file of the project does) | Dockerfile:52, package.json:16, package.json:17 | PORT |  | 5314 |  |
| environment set by the local HTTPS launcher from two files of https-dev-config | https-dev-config/local-https-server.mjs:4, https-dev-config/local-https-server.mjs:5 | NITRO_SSL_CERT, NITRO_SSL_KEY |  | not read: one of the two files is a private key |  |
| literal constant | app/constants/index.ts:5 | DEFAULT_OAUTH_SCOPES |  | read write follow push | server/api/[server]/login.ts:27, server/utils/shared.ts:67 |
| framework configuration | nuxt.config.ts:187, nuxt.config.ts:188, nuxt.config.ts:190, nuxt.config.ts:192 | routeRules |  | / prerendered; /settings/** not prerendered; /api/list-servers swr; /manifest.webmanifest with its headers |  |
| framework configuration | nuxt.config.ts:327 | i18n |  | strategy no_prefix, defaultLocale en-US, langDir ../locales |  |
| framework configuration of the docs | docs/nuxt.config.ts:3, docs/nuxt.config.ts:9 | docs site |  | extends docus; site url https://docs.elk.zone |  |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | shell | needs | note | in_daodan | targets | before | from_docs | also_in | runner | scope | configured_in | interactive | port | port_in | surface | env | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | @elk-zone/elk |  | . | npm, i, -g, corepack@latest, &&, corepack, enable | ci | dichiarato | .github/workflows/ci.yml:24 | run: npm i -g corepack@latest && corepack enable | Updates Corepack and enables it, so that pnpm is the one declared in packageManager. | yes | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:25"}]}` | In the workflow it runs before setup-node: it uses the Node already on the runner. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @elk-zone/elk |  | . | pnpm, install, --frozen-lockfile | ci | dichiarato | .github/workflows/ci.yml:30 | run: pnpm install --frozen-lockfile | Installs from the lockfile the dependencies of the workspace (root and docs) and runs the install scripts: postinstall (simple-git-hooks and nuxt prepare) and prepare (translation status, emojis and themes). |  | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:27"}, {"name": "pnpm", "at": "package.json:5"}, {"name": "git", "at": "package.json:32"}]}` | The install scripts run code of the project: scripts/prepare-translation-status.ts and scripts/prepare.ts. | not measured | @elk-zone/elk, elk-docs | `[{"root": ".", "argv": ["npm", "i", "-g", "corepack@latest", "&&", "corepack", "enable"], "declared_in": ".github/workflows/ci.yml:24"}]` |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @elk-zone/elk |  | . | pnpm, nuxi, prepare | ci | dichiarato | .github/workflows/ci.yml:33 | run: pnpm nuxi prepare | Generates the .nuxt folder with the types and configurations the tests and the type check use. |  |  |  | not measured |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:30"}]` |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @elk-zone/elk |  | . | simple-git-hooks, &&, nuxt, prepare | project | dichiarato | package.json:32 | "postinstall": "simple-git-hooks && nuxt prepare" | The postinstall script: installs the pre-commit hook and generates .nuxt. | yes | `{"tools": [{"name": "git", "at": "package.json:162"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @elk-zone/elk |  | . | node, scripts/prepare-translation-status.ts, &&, node, scripts/prepare.ts | project | dichiarato | package.json:21 | "prepare": "node scripts/prepare-translation-status.ts && node scripts/prepare.ts" | The prepare script: writes the translation status for the app (elk-translation-status.json) and for the documentation site (docs/translation-status.json), copies the emoji icons into public/emojis and generates the themes again. | yes | `{"tools": [{"name": "node", "at": ".nvmrc:1"}]}` | Node runs the TypeScript files directly: it needs the version of .nvmrc. Without these generated files the language page and the table of the site do not build. | not measured | @elk-zone/elk, elk-docs |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @elk-zone/elk |  | . | node, scripts/prepare-translation-status.ts | project | dichiarato | package.json:30 | "prepare-translation-status": "node scripts/prepare-translation-status.ts" | The prepare-translation-status script: generates the two translation status files alone. |  |  |  | not measured | @elk-zone/elk, elk-docs |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @elk-zone/elk |  | . | pnpm, i | project | dichiarato | CONTRIBUTING.md:25 | Run `pnpm i` in Elk's root folder | The installation of the dependencies as the contributing guide writes it. |  |  | Only the documentation writes it; CI declares pnpm install --frozen-lockfile. | not measured |  |  | yes | README.md:110 |  |  |  |  |  |  |  |  |  |
| prepares | @elk-zone/elk |  | . | npm, i, -g, corepack@latest, &&, corepack, enable | project | dichiarato | Dockerfile:12 | RUN npm i -g corepack@latest && corepack enable | In the build image: updates and enables Corepack. | yes |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @elk-zone/elk |  | . | apk, add, git, --no-cache | project | dichiarato | Dockerfile:16 | RUN apk add git --no-cache | In the build image: installs git, which the build uses to read branch and commit. |  |  |  | not measured |  | `[{"root": ".", "argv": ["apk", "update"], "declared_in": "Dockerfile:15"}]` |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @elk-zone/elk |  | . | pnpm, i, --frozen-lockfile, --ignore-scripts | project | dichiarato | Dockerfile:22 | RUN pnpm i --frozen-lockfile --ignore-scripts | In the build image: installs the dependencies from the lockfile without running scripts, before the source is copied. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @elk-zone/elk |  | . | pnpm, nuxt, prepare | project | dichiarato | Dockerfile:26 | RUN pnpm nuxt prepare | In the build image: generates .nuxt after the source is copied. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @elk-zone/elk |  | . | pnpm, i, --frozen-lockfile | project | dichiarato | Dockerfile:29 | RUN pnpm i --frozen-lockfile | In the build image: the second installation, with the install scripts, which need the project's files. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | @elk-zone/elk |  | . | pnpm, test:ci | ci | dichiarato | .github/workflows/ci.yml:36 | run: pnpm test:ci | Runs the Vitest tests once in CI, with a limit of ten minutes. |  | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:27"}, {"name": "pnpm", "at": ".github/workflows/ci.yml:24"}]}` |  | not measured |  | `[{"root": ".", "argv": ["npm", "i", "-g", "corepack@latest", "&&", "corepack", "enable"], "declared_in": ".github/workflows/ci.yml:24"}, {"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:30"}, {"root": ".", "argv": ["pnpm", "nuxi", "prepare"], "declared_in": ".github/workflows/ci.yml:33"}]` |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @elk-zone/elk |  | . | vitest, run | project | dichiarato | package.json:27 | "test:ci": "vitest run" | The test:ci and test:unit:ci scripts: one run of the Vitest tests, in the nuxt project of @nuxt/test-utils (tests/nuxt and tests/unit). |  | `{"commands": [{"name": "prepares of @elk-zone/elk", "at": ".github/workflows/ci.yml:33"}]}` | The tests check pure functions (parsing of the HTML of posts, language, permalinks, suggestions, timeline order) inside the Nuxt environment: none starts the server or a browser. | not measured |  |  |  | package.json:24 | vitest | unit | vitest.config.ts:11 |  |  |  |  |  |  |
| tests | @elk-zone/elk |  | . | vitest | project | dichiarato | package.json:26 | "test": "vitest" | The test and test:unit scripts: Vitest watching for changes, until a person stops it. |  |  |  | not measured |  |  |  | package.json:23 | vitest | unit | vitest.config.ts:11 | yes |  |  |  |  |  |
| starts | @elk-zone/elk | Web app | . | nuxt, dev, --port, 5314 | project | dichiarato | package.json:11 | "dev": "nuxt dev --port 5314" | The dev script: Nuxt's development server on port 5314, with the app, the /api routes and the storage on files. |  | `{"commands": [{"name": "prepares of @elk-zone/elk", "at": "package.json:21"}], "services": [{"name": "Mastodon", "at": "nuxt.config.ts:178"}]}` | Without an account the app shows the public timelines of the default server (m.webtoo.ls), which must be reachable. In development the PWA is off and nuxt-security is not loaded. | not measured |  |  |  |  |  |  |  |  | 5314 | package.json:11 | web |  |  |
| starts | @elk-zone/elk | Web app | . | nuxt, dev, --port, 5314, --dotenv, .env.mock | project | dichiarato | package.json:13 | "dev:mocked": "nuxt dev --port 5314 --dotenv .env.mock" | The dev:mocked script: the development server with the user of .env.mock already signed in. |  | `{"env": [{"name": "MOCK_USER", "at": "nuxt.config.ts:102"}], "files": [{"name": ".env.mock", "at": "package.json:13"}], "commands": [{"name": "prepares of @elk-zone/elk", "at": "package.json:21"}], "services": [{"name": "Mastodon", "at": "app/composables/users.ts:83"}]}` | The guide says the user is @elkdev@universeodon.com (CONTRIBUTING.md:29): a real account on a server of others, so the calls go to that server. | not measured |  |  |  |  |  |  |  |  | 5314 | package.json:13 | web |  |  |
| starts | @elk-zone/elk | Web app | . | nuxt, dev, --port, 5314 | project | dichiarato | package.json:12 | "dev:pwa": "VITE_DEV_PWA=true nuxt dev --port 5314" | The dev:pwa script: the development server with the PWA and the service worker on. |  | `{"env": [{"name": "VITE_DEV_PWA", "at": "config/pwa.ts:7"}], "commands": [{"name": "prepares of @elk-zone/elk", "at": "package.json:21"}], "services": [{"name": "Mastodon", "at": "nuxt.config.ts:178"}]}` |  | not measured |  |  |  |  |  |  |  |  | 5314 | package.json:12 | web | `{"VITE_DEV_PWA": "true"}` |  |
| starts | @elk-zone/elk | Web app | . | nuxt, dev, --port, 5314, --dotenv, .env.mock | project | dichiarato | package.json:14 | "dev:mocked:pwa": "VITE_DEV_PWA=true nuxt dev --port 5314 --dotenv .env.mock" | The dev:mocked:pwa script: the mocked user and the PWA together. |  | `{"env": [{"name": "VITE_DEV_PWA", "at": "config/pwa.ts:7"}, {"name": "MOCK_USER", "at": "nuxt.config.ts:102"}], "files": [{"name": ".env.mock", "at": "package.json:14"}], "commands": [{"name": "prepares of @elk-zone/elk", "at": "package.json:21"}], "services": [{"name": "Mastodon", "at": "app/composables/users.ts:83"}]}` |  | not measured |  |  |  |  |  |  |  |  | 5314 | package.json:14 | web | `{"VITE_DEV_PWA": "true"}` |  |
| starts | @elk-zone/elk | Web app | . | nuxt, dev, --port, 5314, --https, --ssl-cert, ./https-dev-config/localhost.crt, --ssl-key, ./https-dev-config/localhost.key, --dotenv, .env.mock | project | dichiarato | package.json:15 | --ssl-key ./https-dev-config/localhost.key --dotenv .env.mock | The dev:mocked:pwa:ssl script: like the one before, but over HTTPS with the local certificate and key of the repository. |  | `{"env": [{"name": "VITE_DEV_PWA", "at": "config/pwa.ts:7"}, {"name": "MOCK_USER", "at": "nuxt.config.ts:102"}], "files": [{"name": ".env.mock", "at": "package.json:15"}, {"name": "https-dev-config/localhost.crt", "at": "package.json:15"}, {"name": "https-dev-config/localhost.key", "at": "package.json:15"}], "commands": [{"name": "prepares of @elk-zone/elk", "at": "package.json:21"}], "services": [{"name": "Mastodon", "at": "app/composables/users.ts:83"}]}` |  | not measured |  |  |  |  |  |  |  |  | 5314 | package.json:15 | web | `{"VITE_DEV_PWA": "true"}` |  |
| starts | @elk-zone/elk | Web app | . | npm, run, dev:mocked | project | dichiarato | .stackblitzrc:3 | "startCommand": "npm run dev:mocked" | The start command of the StackBlitz environment: the dev:mocked script after the installation. |  | `{"env": [{"name": "MOCK_USER", "at": "nuxt.config.ts:102"}], "files": [{"name": ".env.mock", "at": "package.json:13"}], "commands": [{"name": "prepares of @elk-zone/elk", "at": "package.json:21"}], "services": [{"name": "Mastodon", "at": "app/composables/users.ts:83"}]}` |  | not measured |  |  |  |  |  |  |  |  | 5314 | package.json:13 | web |  |  |
| starts | @elk-zone/elk | Web app | . | node, .output/server/index.mjs | project | dichiarato | package.json:16 | "start": "PORT=5314 node .output/server/index.mjs" | The start script: the server built by nuxt build, on port 5314. |  | `{"env": [{"name": "PORT", "at": "package.json:16"}], "commands": [{"name": "builds of @elk-zone/elk", "at": "package.json:10"}], "files": [{"name": ".output/server/index.mjs", "at": "package.json:16"}]}` | The storage driver is the one of the build: a build made in CI without NUXT_STORAGE_DRIVER uses cloudflare and needs its credentials. | not measured |  |  |  |  |  |  |  |  | 5314 | package.json:16 | web | `{"PORT": "5314"}` |  |
| starts | @elk-zone/elk | Web app | . | node, ./https-dev-config/local-https-server.mjs | project | dichiarato | package.json:17 | "start:https": "PORT=5314 node ./https-dev-config/local-https-server.mjs" | The start:https script: the built server over HTTPS, with the local certificate and key. |  | `{"env": [{"name": "PORT", "at": "package.json:17"}], "commands": [{"name": "builds of @elk-zone/elk", "at": "package.json:10"}], "files": [{"name": "https-dev-config/localhost.crt", "at": "https-dev-config/local-https-server.mjs:4"}, {"name": "https-dev-config/localhost.key", "at": "https-dev-config/local-https-server.mjs:5"}]}` |  | not measured |  |  |  |  |  |  |  |  | 5314 | package.json:17 | web | `{"PORT": "5314"}` |  |
| starts | @elk-zone/elk | Web app | . | node, .output/server/index.mjs | project | dichiarato | Dockerfile:60 | CMD ["node", ".output/server/index.mjs"] | The command of the image: the built server, user elk, port 5314, data in /elk/data. |  | `{"env": [{"name": "PORT", "at": "Dockerfile:52"}, {"name": "NUXT_STORAGE_FS_BASE", "at": "Dockerfile:55"}], "commands": [{"name": "builds of @elk-zone/elk", "at": "Dockerfile:32"}], "tools": [{"name": "docker", "at": "Dockerfile:1"}]}` | It runs inside the image, with working directory /elk: root is not a folder of the project. | not measured |  |  |  |  |  |  |  |  | 5314 | Dockerfile:52 | web |  |  |
| builds | @elk-zone/elk |  | . | nuxt, build | project | dichiarato | package.json:10 | "build": "nuxt build" | The build script: the production build into .output (Nitro server, app and service worker). |  | `{"commands": [{"name": "prepares of @elk-zone/elk", "at": "package.json:21"}], "tools": [{"name": "git", "at": "config/env.ts:30"}]}` | In CI without NUXT_STORAGE_DRIVER the driver is cloudflare and the build stops without its credentials, while it prepares the prerendering (netlify.toml:8). | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @elk-zone/elk |  | . | nuxt, generate | project | dichiarato | package.json:22 | "generate": "nuxt generate" | The generate script: the static generation of the app. |  | `{"commands": [{"name": "prepares of @elk-zone/elk", "at": "package.json:21"}], "tools": [{"name": "git", "at": "config/env.ts:30"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @elk-zone/elk |  | . | pnpm, build | project | dichiarato | Dockerfile:32 | RUN NODE_OPTIONS="--max-old-space-size=6144" pnpm build | In the build image: the production build, with more memory for Node. |  | `{"env": [{"name": "NODE_OPTIONS", "at": "Dockerfile:32"}], "commands": [{"name": "prepares of @elk-zone/elk", "at": "Dockerfile:29"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  | `{"NODE_OPTIONS": "--max-old-space-size=6144"}` |  |
| builds | @elk-zone/elk |  | . | pnpm, run, build | project | dichiarato | netlify.toml:3 | command = "pnpm run build" | Netlify's build command for the app; it publishes the dist folder. |  | `{"env": [{"name": "NODE_OPTIONS", "at": "netlify.toml:6"}, {"name": "NUXT_STORAGE_DRIVER", "at": "netlify.toml:12"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | elk-docs |  | docs | npm, install | project | dichiarato | docs/README.md:24 | Run `npm install` | The installation of the site's dependencies as the README of docs writes it. |  |  | docs is a member of the pnpm workspace (pnpm-workspace.yaml:82) and has no lockfile of its own: the declared installation is the root's, pnpm install --frozen-lockfile. | not measured |  |  | yes |  |  |  |  |  |  |  |  |  |  |
| starts | elk-docs | Documentation site | docs | nuxt, dev | project | dichiarato | docs/package.json:6 | "dev": "nuxt dev" | The dev script of the documentation site. |  | `{"commands": [{"name": "prepares of @elk-zone/elk", "at": "package.json:30"}], "files": [{"name": "docs/translation-status.json", "at": "docs/app/components/content/TranslationState.vue:4"}]}` | The port is neither in the command nor in the configuration: only the documentation writes 3000 (docs/README.md:27, CONTRIBUTING.md:123). The translation status file is generated by the root's script. | not measured |  |  |  |  |  |  |  |  | 3000 | docs/README.md:27 | web |  |  |
| starts | elk-docs | Documentation site | docs | nuxt, preview | project | dichiarato | docs/package.json:9 | "preview": "nuxt preview" | The preview script: serves the site already built. |  | `{"commands": [{"name": "builds of elk-docs", "at": "docs/package.json:7"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  | web |  |  |
| builds | elk-docs |  | docs | nuxt, build | project | dichiarato | docs/package.json:7 | "build": "nuxt build" | The build script of the site. |  | `{"commands": [{"name": "prepares of @elk-zone/elk", "at": "package.json:30"}], "files": [{"name": "docs/translation-status.json", "at": "docs/app/components/content/TranslationState.vue:4"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | elk-docs |  | docs | nuxt, generate | project | dichiarato | docs/package.json:8 | "generate": "nuxt generate" | The generate script: the static site. |  | `{"commands": [{"name": "prepares of @elk-zone/elk", "at": "package.json:30"}], "files": [{"name": "docs/translation-status.json", "at": "docs/app/components/content/TranslationState.vue:4"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | elk-docs |  | docs | pnpm, generate | project | dichiarato | docs/netlify.toml:3 | command = "pnpm generate" | Netlify's build command for the documentation site; it publishes the dist folder. |  | `{"commands": [{"name": "prepares of @elk-zone/elk", "at": "package.json:30"}], "files": [{"name": "docs/translation-status.json", "at": "docs/app/components/content/TranslationState.vue:4"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  | Web app | . | docker, compose, up, --build, -d | project | dichiarato | README.md:46 | docker compose up --build -d | Builds the image from this source and starts the whole of Elk (app, /api routes, service worker) in one container, with ./elk-storage as the data folder. |  | `{"tools": [{"name": "docker", "at": "docker-compose.yaml:5"}], "files": [{"name": "elk-storage", "at": "docker-compose.yaml:10"}]}` | The README writes the command; the compose file has no command of its own. The documentation site is not started: it is a separate site. Elk loads properly only behind HTTPS, which the container does not give (README.md:39). | not measured |  | `[{"root": ".", "argv": ["mkdir", "elk-storage"], "declared_in": "README.md:44"}, {"root": ".", "argv": ["sudo", "chown", "911:911", "./elk-storage"], "declared_in": "README.md:45"}]` | yes |  |  |  | docker-compose.yaml:2 |  | 5314 | docker-compose.yaml:12 | web |  | yes |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | env | port | port_in | surface | before | rests_on | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | @elk-zone/elk | Web app | . | node, --inspect, .output/server/index.mjs | proposal | proposto | Starts the built server with Node's inspector open. | The project declares no debug command (no launch.json, no script with --inspect): the built server is a Node process, and --inspect is Node's documented way to attach a debugger; file and port are those of the start script. | `{"PORT": "5314"}` | 5314 | package.json:16 | web | `[{"root": ".", "argv": ["nuxt", "build"], "declared_in": "package.json:10"}]` | package.json:16, package.json:10, .nvmrc:1 | It is for the built server only: .vscode holds settings and extensions, no launch configuration, and the project does not say how a debugger attaches to nuxt dev. | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NUXT_STORAGE_DRIVER | The driver of the store of the registered apps: fs, cloudflare, vercel or memory. It is read when nuxt dev or nuxt build starts and stays fixed in the built server; without it, cloudflare in CI and fs elsewhere. | no | @elk-zone/elk | builds, starts | nuxt.config.ts:156 | no | nuxt.config.ts:156 | `[{"where": "template", "at": ".env.example:12", "how": "empty"}, {"where": "deployment", "at": "netlify.toml:12", "how": "literal"}]` |  |
| NUXT_STORAGE_FS_BASE | The folder where the fs driver keeps the registered apps. | no | @elk-zone/elk | starts | server/utils/shared.ts:26 | no | nuxt.config.ts:182 | `[{"where": "dockerfile", "at": "Dockerfile:55", "how": "literal"}, {"where": "template", "at": ".env.example:13", "how": "empty"}]` |  |
| NUXT_CLOUDFLARE_ACCOUNT_ID | The Cloudflare account of the KV namespace; needed only with the cloudflare driver. | no | @elk-zone/elk | builds, starts | server/utils/shared.ts:31 | no | nuxt.config.ts:162 | `[{"where": "template", "at": ".env.example:7", "how": "empty"}]` | storage on Cloudflare Workers KV |
| NUXT_CLOUDFLARE_NAMESPACE_ID | The KV namespace that holds the registered apps; needed only with the cloudflare driver. | no | @elk-zone/elk | builds, starts | server/utils/shared.ts:32 | no | nuxt.config.ts:163 | `[{"where": "template", "at": ".env.example:8", "how": "empty"}]` | storage on Cloudflare Workers KV |
| NUXT_CLOUDFLARE_API_TOKEN | The Cloudflare API token to read and write the KV namespace; needed only with the cloudflare driver. | yes | @elk-zone/elk | builds, starts | server/utils/shared.ts:33 | no | nuxt.config.ts:164 | `[{"where": "template", "at": ".env.example:9", "how": "empty"}]` | storage on Cloudflare Workers KV |
| NUXT_VERCEL_URL | The Vercel KV endpoint URL; needed only with the vercel storage driver (name derived from Nuxt runtimeConfig convention). | no | @elk-zone/elk | builds, starts | server/utils/shared.ts:39 | no | nuxt.config.ts:167 |  | storage on Vercel KV |
| NUXT_VERCEL_TOKEN | The Vercel KV access token; needed only with the vercel storage driver (name derived from Nuxt runtimeConfig convention). | yes | @elk-zone/elk | builds, starts | server/utils/shared.ts:40 | no | nuxt.config.ts:168 |  | storage on Vercel KV |
| NUXT_VERCEL_ENV | The Vercel KV environment prefix option; needed only with the vercel storage driver (name derived from Nuxt runtimeConfig convention). | no | @elk-zone/elk | builds, starts | server/utils/shared.ts:41 | no | nuxt.config.ts:169 |  | storage on Vercel KV |
| NUXT_VERCEL_BASE | The Vercel KV base key prefix; needed only with the vercel storage driver (name derived from Nuxt runtimeConfig convention). | no | @elk-zone/elk | builds, starts | server/utils/shared.ts:42 | no | nuxt.config.ts:170 |  | storage on Vercel KV |
| NUXT_ADMIN_KEY | The key the route /api/[server]/clear compares with its key parameter. | yes | @elk-zone/elk | starts | server/api/[server]/clear.ts:8 | no | nuxt.config.ts:160 | `[{"where": "template", "at": ".env.example:15", "how": "empty"}]` | cleanup of a server's registered apps |
| NUXT_PUBLIC_DEFAULT_SERVER | The Mastodon server shown to who has no signed-in account; m.webtoo.ls when missing. | no | @elk-zone/elk | starts, tests | app/plugins/0.setup-users.ts:90, tests/nuxt/content-rich.test.ts:18 | no | nuxt.config.ts:178 | `[{"where": "template", "at": ".env.example:2", "how": "empty"}]` |  |
| NUXT_PUBLIC_SINGLE_INSTANCE | Binds the Elk instance to the default server only: the sign-in starts without asking the address and the server leaves the paths. | no | @elk-zone/elk | starts | app/composables/sign-in.ts:4, app/middleware/1.permalink.global.ts:27, app/middleware/2.single-instance.global.ts:2 | no | nuxt.config.ts:179 | `[{"where": "template", "at": ".env.example:3", "how": "empty"}]` |  |
| NUXT_PUBLIC_TRANSLATE_API | The address of the translation service (LibreTranslate) the browser sends the text of a post to. | no | @elk-zone/elk | starts | app/composables/masto/translate.ts:81 | no | nuxt.config.ts:176 | `[{"where": "template", "at": ".env.example:1", "how": "empty"}]` | translation of posts by a service |
| NUXT_PUBLIC_PRIVACY_POLICY_URL | The address of the privacy policy shown in the footer of the app. | no | @elk-zone/elk | starts | app/components/nav/NavFooter.vue:79, app/components/nav/NavFooter.vue:81 | no | nuxt.config.ts:173 | `[{"where": "template", "at": ".env.example:4", "how": "empty"}]` | link to the privacy policy |
| MOCK_USER | The user and the server the app takes as already signed in (process.mock); outside CI, or in previews. The code reads user and server from it: it can carry the token of an account. | yes | @elk-zone/elk | starts, builds | nuxt.config.ts:102 | no | nuxt.config.ts:102 | `[{"where": "env file", "at": ".env.mock", "how": "literal"}]` | a user already signed in, without the sign-in |
| VITE_DEV_PWA | When true it turns the PWA on in the development server. | no | @elk-zone/elk | starts | config/pwa.ts:7, config/pwa.ts:24 | no |  | `[{"where": "script", "at": "package.json:12", "how": "literal"}, {"where": "script", "at": "package.json:14", "how": "literal"}, {"where": "script", "at": "package.json:15", "how": "literal"}]` | PWA and service worker in development |
| PORT | The port of the built server. The Nitro server produced by the build reads it, not a file of the project: read_in is the line that passes it. | no | @elk-zone/elk | starts | package.json:16 | no |  | `[{"where": "script", "at": "package.json:16", "how": "literal"}, {"where": "script", "at": "package.json:17", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:52", "how": "literal"}]` |  |
| NODE_OPTIONS | Gives Node more memory during the build; Node reads it. | no | @elk-zone/elk | builds | Dockerfile:32 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:32", "how": "literal"}, {"where": "deployment", "at": "netlify.toml:6", "how": "literal"}]` |  |
| NODE_ENV | production in the image. The project does not read it by name: it uses it through std-env (isDevelopment in nuxt.config.ts:44 and config/pwa.ts:7). | no | @elk-zone/elk | starts | Dockerfile:46 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:46", "how": "literal"}]` |  |
| PULL_REQUEST | Netlify gives it: true when the build comes from a pull request; it makes the environment a preview. | no | @elk-zone/elk | builds, starts | config/env.ts:12 | no |  |  |  |
| BRANCH | Netlify gives it: the branch of the build; without it git is asked. The main branch gives the canary environment, the others release. | no | @elk-zone/elk | builds, starts | config/env.ts:20 | no | config/env.ts:34 |  |  |
| CONTEXT | Netlify gives it: deploy-preview or dev make the environment a preview. | no | @elk-zone/elk | builds, starts | config/env.ts:28 | no |  |  |  |
| NITRO_SSL_CERT | The certificate the local HTTPS start gives the Nitro server, read from https-dev-config/localhost.crt. | no | @elk-zone/elk | starts | https-dev-config/local-https-server.mjs:4 | no |  | `[{"where": "script", "at": "https-dev-config/local-https-server.mjs:4", "how": "reference"}]` |  |
| NITRO_SSL_KEY | The private key the local HTTPS start gives the Nitro server, read from a file of the repository that was not opened here. | yes | @elk-zone/elk | starts | https-dev-config/local-https-server.mjs:5 | no |  | `[{"where": "script", "at": "https-dev-config/local-https-server.mjs:5", "how": "reference"}]` |  |
| UID | Build argument of the image: the id of the elk user that starts the server. | no | @elk-zone/elk | builds | Dockerfile:42 | no | Dockerfile:36 |  |  |
| GID | Build argument of the image: the id of the elk group. | no | @elk-zone/elk | builds | Dockerfile:41 | no | Dockerfile:37 |  |  |
| GITHUB_TOKEN | The GitHub token with which the workflows write the release notes and check the title of pull requests. The template of docs names it to fetch the releases from the documentation site, but no file of docs reads it. | yes |  | release | .github/workflows/release.yml:26, .github/workflows/semantic-pull-request.yml:24 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:26", "how": "secret"}, {"where": "ci", "at": ".github/workflows/semantic-pull-request.yml:24", "how": "secret"}, {"where": "template", "at": "docs/.env.example:3", "how": "empty"}]` |  |

## 17. Logins

| unit | interface | method | has | what | external | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Web app | external provider | @submit.prevent="oauth" | OAuth sign-in with the Mastodon server the user types: Elk registers as an app on that server, the user authorizes there, and Elk's server exchanges the code for the token. The account belongs to the Mastodon server. | Mastodon | app/components/user/UserSignIn.vue:92 | server/api/[server]/oauth/[origin].ts:33 | `{"from": "external", "env": []}` | Home timeline reading, Post publication, Reaction to a post, Account follow, Notifications reading, Push notifications subscription, Profile editing, List creation, Report of an account or a post, Account tokens export |
|  | Web app | token | process.env.MOCK_USER | With the dev:mocked scripts the app starts with a user already signed in using the pre-issued access token from MOCK_USER in .env.mock (no OAuth flow). The guide says it is @elkdev@universeodon.com on a server of others (CONTRIBUTING.md:29); that server checks its token. | Mastodon | nuxt.config.ts:102 | app/composables/users.ts:166 | `{"from": "external", "env": ["MOCK_USER"], "at": "package.json:13", "user": "@elkdev@universeodon.com", "documented_in": "CONTRIBUTING.md:29"}` | starts of @elk-zone/elk (dev:mocked), Home timeline reading, Notifications reading |
|  | Web app | token | @click="importTokens" | Importing a previously exported JSON file of Mastodon accounts and access tokens on /settings/users adds them to IndexedDB without OAuth; on reload the Mastodon server checks the token. | Mastodon | app/pages/settings/users/index.vue:88 | app/composables/users.ts:166 | `{"from": "external", "env": []}` | Account tokens import |
| @elk-zone/elk |  | api key | const { key } = getQuery(event) | Query parameter key checked against runtimeConfig.adminKey (NUXT_ADMIN_KEY) before deleting the registered OAuth apps of a Mastodon server. |  | server/api/[server]/clear.ts:3 | server/api/[server]/clear.ts:8 | `{"from": "none", "env": ["NUXT_ADMIN_KEY"]}` | Cleanup of a server's registered apps |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| the method of the server's routes | the files of server/api have no method suffix and the handlers do not check it: POST for /login, GET for /oauth/[origin] and for /list-servers are the methods of who calls them (sign-in.ts, the OAuth redirect, UserSignIn.vue); /clear has no caller in the repository, and GET is inferred from its reading only the query (getQuery) |
| method and path of each call from the app to the Mastodon server | the calls go through the masto.js client (client.v1.statuses.create, …), which is not in the checkout: the arrows cite the line of the call, not the HTTP request |
| which translation service answers at translateApi | the setting is empty in the repository (nuxt.config.ts:176) and LibreTranslate is named only in the comment beside it and in the list of languages: the node says the service the call is written for, not a configured one |
| where the server runs in production besides Netlify | netlify.toml and config/env.ts prove Netlify; Dockerfile and docker-compose.yaml prove the container for who hosts Elk; the Nitro preset is written in no file and Vercel appears only as a storage driver |
| the browser's push service between Mastodon and the service worker | the push message arrives from the browser's push service, which no file names: the arrow goes from Mastodon to the service worker |
| docs/translation-status.json, elk-translation-status.json and public/emojis | scripts/prepare-translation-status.ts and scripts/prepare.ts write them and they are not in the repository (generated files): they cannot be members of a node, so the arrows end at the screen that reads them |
| the GITHUB_TOKEN of the documentation site | docs/.env.example says it is used to fetch the repository's releases, but no file of docs reads it: Docus would, and it is not in the checkout; no arrow from the site to GitHub |
| https-dev-config | development tooling: a small HTTPS start of the built server, with a local certificate and key; the key is a file of secrets and was not opened |
| .vscode, .stackblitz and .stackblitzrc | tooling of who develops: settings of the editor and of the StackBlitz environment, outside the product |
| images | images used only by the README |
| the pages and components of the app without a node of their own (aria, common, main, modal, help, the generic timeline) | they are shared parts of the interface: they are among the members of Web app, not in one screen |
| the variant of the sign-in that registers the app again | when Mastodon answers invalid_client the route deletes the registered app and tries once more (server/api/[server]/oauth/[origin].ts:56): it is a branch of the sign-in flow, not drawn apart |
| the variables NUXT_GITHUB_CLIENT_ID, NUXT_GITHUB_CLIENT_SECRET, NUXT_GITHUB_INVITE_TOKEN and NUXT_PUBLIC_DISABLE_VERSION_CHECK | they are in .env.example but no file reads them: no node for a sign-in with GitHub nor for a version check |
| @upstash/redis | it is among the dependencies of package.json but no file imports it: no Upstash node |

### Of the graph

| what | class |
| --- | --- |
| the pages are files (app/pages): no line writes a route path, except the two aliases; the list of routes comes from Nuxt's own router build (nuxt prepare), which runs the project's configuration and so only in the container. The routes here are the file paths in Nuxt's notation, [[server]] an optional parameter | file_based_routing |
| the four Nitro routes are files without a method suffix: the handler answers any method, and the method is only what each caller uses (POST for login, GET for the OAuth callback and for list-servers); /api/[server]/clear has no caller in the repository, so it has no method here | method_not_declared |
| every handler of server/api is an anonymous arrow function passed to defineEventHandler: the route binds to the file, cited as path:line | anonymous_handler |
| every call to the Mastodon server from the app goes through masto.js (createRestAPIClient, a proxy): the code writes a property chain, not a method and a path. masto.js is not in the checkout, so: for fetch, list, create and remove the method is the verb's (GET, GET, POST, DELETE) and the path is the chain in snake_case, both derived and not verified against the library; for update and for every other verb (follow, favourite, lookup, verifyCredentials, updateCredentials, authorize, …) method and path are null | wrapper_call |
| the host of every Mastodon call is the server the user typed, or the server in the route, or defaultServer: known only at run time; the streaming URL comes from the instance's own answer (app/composables/masto/masto.ts:36) | dynamic_target |
| several chains pick the verb at run time (status.ts:59 unfavourite or favourite, relationship.ts:71, :120, :142, StatusReactedBy.vue:11): one line is two calls | dynamic_path |
| the paths of Elk's own pages (/[[server]]/@[account], /[[server]]/tags/[tag], /notifications) resemble the Mastodon server's (/@account, /api/v1/notifications) and the redirect of social.server.ts goes to the same path on the instance: a Mastodon call joined to a page of Elk, or the reverse, is false | forbidden_link |
| the page reaches /api/[server]/oauth/[origin] only through the Mastodon server: Elk builds the redirect_uri (server/utils/shared.ts:51), sends it at registration and authorization, and Mastodon redirects the browser to it; no line of the project calls the route | external_caller |
| POST /web-share-target has no server handler: the web manifest declares it (modules/pwa/i18n.ts:119), the operating system posts to it and only the service worker's fetch listener answers; without the service worker the request falls on the app as a page that does not exist | service_worker_route |
| the service worker opens `data.url` of the notification (service-worker/web-push-notifications.ts:59): /notifications, /notifications/mention, or {server}/@{user}/{id} built without a leading slash (service-worker/notification.ts:96): the target page is known only at run time | dynamic_target |
| the precache list of the service worker names /scheduled-post, /shared-target and /notifications/mentions (service-worker/precache.ts:27, :31, :34): the pages are scheduled-posts.vue and share-target.vue, and the notifications filter the app links to is mention | note |
| the users, the settings and the drafts pass between components as module-level refs (useUsers, currentUser, useUserSettings, currentUserDrafts) and are written to IndexedDB or localStorage by a watcher (app/composables/idb/index.ts:64, VueUse useLocalStorage): the lines under writes change the ref, the watcher does the write | framework_data |
| the storage driver is not a run-time switch: NUXT_STORAGE_DRIVER is read when nuxt.config.ts runs (line 156), written into #storage-config (line 238) and imported by server/utils/shared.ts:5. A built server keeps the driver of its build | note |
| the fs driver's folder (node_modules/.cache/app, /elk/data) and the Cloudflare and Vercel stores are outside the repository: what they hold is known only from the AppInfo type and the key pattern | outside_repository |
| LibreTranslate is named only in a comment beside translateApi and beside the list of languages; translateApi is empty, so the call of translate.ts:81 has no target in the repository | note |
| the push message reaches the service worker from the browser's push service, which no file names; the Mastodon server sends it there after the subscription of createPushSubscription.ts:129 | undeclared_dependency |
| @upstash/redis (package.json:70) and cheerio (package.json:82) are dependencies that no file imports; NUXT_GITHUB_CLIENT_ID, NUXT_GITHUB_CLIENT_SECRET, NUXT_GITHUB_INVITE_TOKEN and NUXT_PUBLIC_DISABLE_VERSION_CHECK are in .env.example and no file reads them; STORAGE_KEY_NOTIFY_TAB (app/constants/index.ts:17) is defined and unused: none is an external or a store here | note |
| better-sqlite3 in docs/package.json is the local store of Docus's content at build time, not a database of the system; the GITHUB_TOKEN of docs/.env.example would be read by Docus, not by a file of the project | note |
| the hosting preset is not written anywhere: netlify.toml gives the build command and the published folder, Nitro picks its preset from the environment; where the server runs in production is proved only by netlify.toml, config/env.ts and the documentation | note |
| the actions are not enumerated whole: 39 are listed (the side menu, sign in and out, publish, the three status buttons, follow, search, translate, lists, report, profile, theme, push, tokens, PWA), out of 226 @click bindings in 103 components, 9 @submit forms, 17 key handlers in templates, 20 keyboard shortcuts of app/plugins/magic-keys.client.ts and 12 commands registered with useCommand; the bottom bar, the command palette's commands, the status and account menus and the settings toggles are not listed | partial |
| the joined callers of the page routes are not enumerated whole: 37 are listed (the server routes, the redirects of middleware and service worker, the 15 entries of the side menu), out of 124 `to` bindings of links in 69 components, 27 href bindings and 39 programmatic navigations (navigateTo, router.push, router.replace); most targets are built at run time by getAccountRoute, getStatusRoute and getTagRoute (app/composables/masto/routes.ts) from an account or a status | partial |
| the tests cover pure functions (content parsing, language, permalinks, hashtag suggestion, timeline reordering) in the Nuxt environment of @nuxt/test-utils: none starts the server or a browser; the one way to see the app is nuxt dev on port 5314, with MOCK_USER from .env.mock for a signed-in user | nothing_to_run |
| run_and_observe needs a Mastodon server reachable from the container and an account on it: sign in, publish, favourite and follow write real data on a public service of others; the mocked user of .env.mock is a value of that file, which is not read here | needs_credentials |

### Of the commands

| unit | interface | what | why | class |
| --- | --- | --- | --- | --- |
| @elk-zone/elk | Web app | no test drives the app in a browser | the seven test files are Vitest in the Nuxt environment of @nuxt/test-utils (vitest.config.ts:12) and check functions: neither Playwright nor Cypress is among the dependencies | no_ui_tests |
| elk-docs |  | the documentation site has no tests | docs/package.json has no test script and no runner among its dependencies, and docs holds no test file | no_tests |
| elk-docs | Documentation site | no test drives the site in a browser | the module has no tests of any kind | no_ui_tests |
| elk-docs | Documentation site | no debug command for the site, declared or proposed | there is no debug configuration and the published site is static (pnpm generate): no process of the project to attach to | no_debug |
| @elk-zone/elk |  | declared commands that are none of the five kinds | lint and types: the scripts lint, lint:fix, typecheck and test:typecheck (package.json:18, 19, 20, 25), pnpm lint and pnpm test:typecheck in CI (ci.yml:40, 43), the pre-commit hook npx nano-staged (package.json:163); release: the release script (package.json:33), npx changelogithub (release.yml:24), docker buildx imagetools for the manifest list of the image (docker.yml:95); maintenance: update:team:avatars, cleanup-translations and generate-pwa-icons (package.json:28, 29, 31) | other_kind |
| elk-docs |  | the port of the documentation site | neither docs/package.json nor docs/nuxt.config.ts names it: for nuxt dev only the documentation writes it (3000), for nuxt preview no file does | port_not_declared |
| @elk-zone/elk |  | .env.mock | it is a file of values in the repository, passed to nuxt dev with --dotenv (package.json:13): only the name of its variable was read, MOCK_USER; its value was not, and it can hold the token of an account | environment_file |
| @elk-zone/elk |  | a TLS private key in the repository | package.json:15 and https-dev-config/local-https-server.mjs:5 use https-dev-config/localhost.key, a tracked file: it is the key of the local development certificate; the file was not opened | secret_in_source |
| @elk-zone/elk | Web app | going past the public timelines needs an account on a Mastodon server | the Mastodon server gives the identity (OAuth) and the project starts none: the only ready account is the one of .env.mock, which belongs to a server of others | external_account_required |
| @elk-zone/elk | Web app | no account created by the project for a local run | there is no fake Mastodon server and no registration: accounts are always of a server of others, the one of MOCK_USER included | no_test_account |
| @elk-zone/elk |  | the production values of the variables | the Cloudflare KV credentials and the other NUXT_ variables of the deploy live in Netlify's settings (netlify.toml:8 says the previews of forks do not receive them): the repository holds only the empty template | outside_repository |
| @elk-zone/elk |  | the names of the NUXT_ variables are derived, not read in the code | the code reads the keys of runtimeConfig (useRuntimeConfig().adminKey, config.cloudflare.apiToken, config.vercel.token): the variable names come from Nuxt's convention (NUXT_ plus the key's path); .env.example writes the Cloudflare, admin and public names, whereas NUXT_VERCEL_URL, NUXT_VERCEL_TOKEN, NUXT_VERCEL_ENV and NUXT_VERCEL_BASE appear in no file of the repository | not_established |
| @elk-zone/elk |  | variables of .env.example that no file reads | NUXT_GITHUB_CLIENT_ID, NUXT_GITHUB_CLIENT_SECRET, NUXT_GITHUB_INVITE_TOKEN and NUXT_PUBLIC_DISABLE_VERSION_CHECK have no key in runtimeConfig and no reader: they are not in environment | not_established |
| @elk-zone/elk |  | the variable that tells the build it runs in CI | nuxt.config.ts:156 and config/pwa.ts:5 use isCI of std-env, which works it out from the environment by its own rules: no file of the project writes a variable's name. In CI the default driver becomes cloudflare and the PWA switches to production mode | not_established |
| @elk-zone/elk |  | the build of the Docker image in CI is not a command | docker.yml:48 uses the action docker/build-push-action with context .: no line writes docker build; locally docker compose up --build builds it | not_established |
|  |  | a start that also covers the documentation site | no file starts the app and the site together: they are two separate sites, and the compose file starts only Elk | not_established |
| @elk-zone/elk |  | test commands written only in the guide for agents | AGENTS.md:36 and :37 write pnpm vitest on one file or by test name: they are variants of the declared runner, not entries of their own | not_established |
