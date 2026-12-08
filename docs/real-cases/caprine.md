# Caprine (`caprine`)

Written by `python tests/references/case_pages.py` from the references in `examples/caprine/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/sindresorhus/caprine |
| commit | c3cbcf94e0c2f964fc9a709a8192625e57ce5206 |
| licence | MIT |
| why | Real-world Electron and TypeScript desktop client for Facebook Messenger and Workplace Work Chat, featuring bidirectional main/renderer IPC, remote webview CSS and preload injection, webRequest privacy and emoji filtering, native OS menus/tray/Touch Bar/notifications, electron-store persistence, and multi-platform electron-builder CI packaging. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 41 |
| flows | 23 |
| flow steps | 152 |
| modules | 1 |
| entry points | 123 |
| routes joined to callers | 74 |
| external calls | 24 |
| stores | 8 |
| declared commands | 19 |
| proposed commands | 1 |
| environment variables | 6 |
| of which secret | 5 |
| logins | 3 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Caprine | altro |  |  |  | Unofficial Electron and TypeScript desktop client for Facebook Messenger and Workplace Work Chat with privacy filtering, custom styling, native OS integration, and multi-platform packaging. | . | `[{"at": "package.json:3", "has": "\"productName\": \"Caprine\""}, {"at": "readme.md:7", "has": "<h1>Caprine</h1>"}]` |  |  |  |  |  |
| Desktop shell | applicazione |  | Caprine | macOS computer, Linux computer, Windows PC | Electron main process managing the native window, OS menus, tray, Touch Bar, notifications, webRequest privacy and emoji filtering, settings persistence, and auto-updates. | source/index.ts, source/menu.ts, source/tray.ts, source/menu-bar-mode.ts, source/touch-bar.ts, source/config.ts, source/emoji.ts, source/ensure-online.ts, source/spell-checker.ts, source/util.ts, source/constants.ts, source/types.ts, source/do-not-disturb.d.ts, static | `[{"at": "package.json:13", "has": "\"main\": \"dist-js\""}, {"at": "source/index.ts:269", "has": "new BrowserWindow"}]` |  |  |  |  |  |
| Messenger webview | applicazione |  | Caprine | Desktop shell, macOS computer, Linux computer, Windows PC | Remote Facebook Messenger or Workplace Work Chat web application hosted inside Electron BrowserWindows and augmented with preload scripts, an injected notification shim, and custom CSS. | source/browser.ts, source/browser, source/autoplay.ts, source/browser-call.ts, source/notifications-isolated.ts, source/conversation.d.ts, source/notification-event.d.ts, source/notifications.d.ts, css | `[{"at": "source/index.ts:287", "has": "preload: path.join(__dirname, 'browser.js')"}, {"at": "source/index.ts:313", "has": "win.loadURL(mainURL)"}]` | source/index.ts:287, source/index.ts:313 |  |  |  |  |
| Packaging and distribution | altro |  | Caprine |  | TypeScript compilation config, dependency patches, electron-builder installer definitions for macOS/Windows/Linux, and Debian/RPM packaging files. | build, packages, patches, package.json, package-lock.json, tsconfig.json | `[{"at": "package.json:109", "has": "\"build\": {"}, {"at": "packages/rpm/caprine.spec:4", "has": "Name:           caprine"}]` |  |  |  |  |  |
| Repository automation | altro |  | Caprine |  | GitHub Actions CI and release workflows plus Dependabot update settings. | .github | `[{"at": ".github/workflows/tests.yml:1", "has": "name: Tests"}, {"at": ".github/workflows/build.yml:1", "has": "name: Build and publish"}]` |  |  |  |  |  |
| Main window manager | servizio o API |  | Desktop shell |  | Electron main-process coordinator handling single-instance locking, connectivity checks, window lifecycle, CSS and script injection, navigation and call-popup filtering, context menu, and IPC handlers. | source/index.ts, source/util.ts, source/constants.ts, source/types.ts, source/ensure-online.ts | `[{"at": "source/index.ts:261", "has": "function createMainWindow()"}, {"at": "source/index.ts:433", "has": "webContents.on('dom-ready'"}]` |  |  |  |  |  |
| Network request filter | funzionalità |  | Desktop shell |  | Session webRequest interceptor and cookie helper that sets Messenger locale and high-DPI headers, blocks typing/seen/delivery indicators and call ringtones, and rewrites or renders emojis. | source/index.ts::initRequestsFiltering, source/index.ts::enableHiresResources, source/index.ts::setUserLocale, source/emoji.ts | `[{"at": "source/index.ts:197", "has": "function initRequestsFiltering()"}, {"at": "source/emoji.ts:305", "has": "export async function process"}]` |  |  |  |  |  |
| Application menu | schermata |  | Desktop shell | macOS computer, Linux computer, Windows PC | Native OS menu bar exposing Caprine preferences, mode switching, view/theme/sidebar/zoom controls, conversation commands, spell checker languages, Help links, and developer debug actions. | source/menu.ts, source/spell-checker.ts | `[{"at": "source/menu.ts:31", "has": "export default async function updateMenu()"}, {"at": "source/spell-checker.ts:60", "has": "function getSpellCheckerLanguages()"}]` |  |  |  |  |  |
| System tray and menu bar | schermata |  | Desktop shell | macOS computer, Linux computer, Windows PC | System tray icon on Linux/Windows and Menu Bar Mode on macOS with unread indicator, tooltip count, window toggle, Dock visibility toggle, and global shortcut Command+Shift+y. | source/tray.ts, source/menu-bar-mode.ts | `[{"at": "source/tray.ts:96", "has": "tray = new Tray"}, {"at": "source/menu-bar-mode.ts:13", "has": "export function toggleMenuBarMode"}]` |  |  |  |  |  |
| Touch Bar | schermata |  | Desktop shell | macOS computer | macOS Touch Bar strip rendering conversation buttons with avatars and active highlight, or a Private Mode notice when names and avatars are hidden. | source/touch-bar.ts | `[{"at": "source/touch-bar.ts:16", "has": "new TouchBar({items})"}, {"at": "source/touch-bar.ts:42", "has": "ipc.answerRenderer('conversations'"}]` |  |  |  |  |  |
| Native notifications | funzionalità |  | Desktop shell | macOS computer, Linux computer, Windows PC | OS notification presenter and unread badge/bounce/flash/overlay coordinator honoring focus state, message preview privacy, and macOS Do Not Disturb. | source/index.ts::notifications, source/index.ts::updateBadge, source/index.ts::setNotificationsMute, source/do-not-disturb.d.ts | `[{"at": "source/index.ts:633", "has": "new Notification({"}, {"at": "source/index.ts:107", "has": "async function updateBadge"}]` |  |  |  |  |  |
| Auto-update checker | lavoro a orario |  | Desktop shell |  | Periodic background job in packaged builds that checks GitHub Releases via electron-updater on startup and every four hours when autoUpdate is enabled. | source/index.ts::autoUpdater | `[{"at": "source/index.ts:71", "has": "setInterval(async () => {"}, {"at": "source/index.ts:72", "has": "autoUpdater.checkForUpdatesAndNotify()"}]` |  |  |  |  |  |
| Settings store | filesystem |  | Desktop shell | macOS computer, Linux computer, Windows PC | JSON configuration file managed by electron-store in the Electron userData directory with schema validation and startup migrations. | source/config.ts, store:electron-store/config.json | `[{"at": "source/config.ts:276", "has": "new Store<StoreType>({schema})"}, {"at": "source/config.ts:277", "has": "migrate(store)"}]` |  |  |  |  |  |
| User settings | entità |  | Desktop shell | Settings store | Typed user preferences persisted across launches: theme, Messenger/Work Chat mode, window geometry, privacy blockers, sidebar, vibrancy, zoom, emoji style, notifications, spell checker, and update settings. | source/config.ts::StoreType, store:electron-store/theme, store:electron-store/useWorkChat, store:electron-store/lastWindowState, store:electron-store/privateMode, store:electron-store/vibrancy, store:electron-store/sidebar, store:electron-store/zoomFactor, store:electron-store/block, store:electron-store/emojiStyle, store:electron-store/autoUpdate, store:electron-store/callRingtoneMuted, store:electron-store/isSpellCheckerEnabled, store:electron-store/spellCheckerLanguages | `[{"at": "source/config.ts:5", "has": "export type StoreType = {"}, {"at": "source/config.ts:49", "has": "const schema: Store.Schema<StoreType>"}]` | source/config.ts:276 |  |  |  |  |
| Custom styles file | filesystem |  | Desktop shell | macOS computer, Linux computer, Windows PC | Optional user-editable custom.css file in Electron userData created from the menu and injected into the Messenger page on dom-ready. | store:userData/custom.css | `[{"at": "source/menu.ts:219", "has": "path.join(app.getPath('userData'), 'custom.css')"}, {"at": "source/index.ts:455", "has": "custom.css"}]` |  |  |  |  |  |
| Static icon and emoji assets | filesystem |  | Desktop shell |  | Bundled PNG icons for app window, system tray, macOS menu bar templates, and legacy Facebook/Messenger emoji previews loaded from disk at runtime. | static | `[{"at": "source/constants.ts:4", "has": "'Icon.png'"}, {"at": "source/tray.ts:161", "has": "static/${icon}"}, {"at": "source/emoji.ts:291", "has": "emoji-${style}.png"}]` |  |  |  |  |  |
| Browser session cookies | entità |  | Desktop shell | macOS computer, Linux computer, Windows PC | Electron session cookies augmented by Caprine: the Facebook locale cookie set on messenger.com and the high-DPI dpr cookie injected on GET request headers. | store:electron-session/locale, store:electron-session/dpr | `[{"at": "source/index.ts:245", "has": "session.defaultSession.cookies.set(cookie)"}, {"at": "source/index.ts:184", "has": "dpr=${scaleFactor}"}]` |  |  |  |  |  |
| Messenger chat view | schermata |  | Messenger webview | Desktop shell, macOS computer, Linux computer, Windows PC | Main remote Messenger or Work Chat screen augmented by the browser.ts preload script and injected CSS stylesheets for theming, vibrancy, private mode, sidebar layout, zoom, keyboard shortcuts, and DOM automation. | source/browser.ts, source/browser/selectors.ts, css | `[{"at": "source/browser.ts:761", "has": "document.addEventListener('DOMContentLoaded'"}, {"at": "source/index.ts:439", "has": "'browser.css'"}]` | source/index.ts:265, source/index.ts:287 |  |  |  |  |
| Conversation list observer | funzionalità |  | Messenger webview |  | MutationObserver module scraping the Messenger sidebar DOM for conversation items, avatars, new unread messages, and aggregate unread counts. | source/browser/conversation-list.ts, source/conversation.d.ts | `[{"at": "source/browser/conversation-list.ts:167", "has": "export async function sendConversationList()"}, {"at": "source/browser/conversation-list.ts:262", "has": "async function updateTrayIcon()"}]` |  |  |  |  |  |
| Video autoplay blocker | funzionalità |  | Messenger webview |  | MutationObserver feature replacing inline chat videos with static snapshot placeholders and cloned play buttons when autoplayVideos is disabled. | source/autoplay.ts, css/autoplay.css | `[{"at": "source/autoplay.ts:7", "has": "export async function toggleVideoAutoplay()"}, {"at": "source/autoplay.ts:29", "has": "function disableVideoAutoplay"}]` |  |  |  |  |  |
| Notification shim | funzionalità |  | Messenger webview |  | Script executed in the remote page world on dom-ready to relay page Notification creation and click/reply/close callbacks through window.postMessage. | source/notifications-isolated.ts, source/notifications.d.ts, source/notification-event.d.ts | `[{"at": "source/index.ts:492", "has": "notifications-isolated.js"}, {"at": "source/notifications-isolated.ts:42", "has": "const augmentedNotification"}]` |  |  |  |  |  |
| Voice and video call window | schermata |  | Messenger webview | Desktop shell, macOS computer, Linux computer, Windows PC | Secondary BrowserWindow allowed for Messenger voice and video calls with a preload script that automatically clicks the call start button. | source/browser-call.ts | `[{"at": "source/index.ts:518", "has": "browser-call.js"}, {"at": "source/browser-call.ts:4", "has": "const startCallButton"}]` | source/index.ts:510, source/index.ts:518 |  |  |  |  |
| Electron installer packages | altro |  | Packaging and distribution |  | Build manifest, macOS entitlements and icons, TypeScript config, patch-package dependency patches, and electron-builder configuration for macOS DMG, Windows NSIS, and Linux AppImage/deb/Snap. | build, package.json, package-lock.json, tsconfig.json, patches | `[{"at": "package.json:117", "has": "\"appId\": \"com.sindresorhus.caprine\""}, {"at": "build/entitlements.mac.plist:5", "has": "com.apple.security.cs.allow-jit"}]` |  |  |  |  |  |
| Linux distribution packages | altro |  | Packaging and distribution |  | Debian/Ubuntu Gemfury APT setup script and RPM spec plus Freedesktop desktop entry for Linux distribution packaging. | packages | `[{"at": "packages/deb/addRepo.sh:15", "has": "APT_SOURCE_PATH="}, {"at": "packages/rpm/caprine.spec:27", "has": "electron-builder --linux dir"}]` |  |  |  |  |  |
| Tests workflow | altro |  | Repository automation | Github Actions | CI workflow running npm cache warm-up, TypeScript compilation (test:tsc), xo source linting, stylelint CSS linting, and RPM spec linting. | .github/workflows/tests.yml | `[{"at": ".github/workflows/tests.yml:1", "has": "name: Tests"}, {"at": ".github/workflows/tests.yml:35", "has": "npm run test:tsc"}]` | .github/workflows/tests.yml:12 |  |  |  |  |
| Build and publish workflow | altro |  | Repository automation | Github Actions | Tag-triggered release workflow that invokes the Tests workflow, compiles and packages Caprine on macOS, Windows, and Ubuntu, publishes to GitHub Releases and Snap Store, and uploads the .deb package to Gemfury. | .github/workflows/build.yml | `[{"at": ".github/workflows/build.yml:1", "has": "name: Build and publish"}, {"at": ".github/workflows/build.yml:41", "has": "npm run dist:mac"}]` | .github/workflows/build.yml:11 |  |  |  |  |
| Dependency update settings | altro |  | Repository automation |  | Dependabot configuration checking devcontainers updates weekly. | .github/dependabot.yml | `[{"at": ".github/dependabot.yml:9", "has": "package-ecosystem: \"devcontainers\""}]` |  |  |  |  |  |
| User | attore | external |  |  | Person using Caprine on desktop to sign in, exchange messages, place calls, and configure preferences. |  | `[{"at": "source/menu.ts:33", "has": "label: 'New Conversation'"}, {"at": "readme.md:14", "has": "Facebook Messenger app"}]` | source/menu.ts:33, source/browser.ts:841, readme.md:14 |  |  |  |  |
| Developer | attore | external |  |  | Contributor or maintainer building, linting, running locally, or pushing commits and release tags. |  | `[{"at": "readme.md:386", "has": "npm install && npm start"}, {"at": ".github/workflows/build.yml:4", "has": "tags:"}]` | package.json:24, readme.md:386, .github/workflows/build.yml:3 |  |  |  |  |
| macOS computer | dispositivo | external |  |  | Apple macOS desktop running Caprine with Dock menu, Menu Bar Mode, window vibrancy, Do Not Disturb, Touch Bar, and native notifications. |  | `[{"at": "package.json:118", "has": "\"mac\": {"}, {"at": "source/touch-bar.ts:1", "has": "TouchBar"}]` | package.json:118, source/index.ts:114, source/touch-bar.ts:1 |  |  |  |  |
| Linux computer | dispositivo | external |  |  | Linux desktop running Caprine with system tray, custom spell checker language menu, native notifications, and AppImage/deb/Snap/RPM packages. |  | `[{"at": "package.json:151", "has": "\"linux\": {"}, {"at": "source/index.ts:276", "has": "is.linux ? caprineIconPath"}]` | package.json:151, source/index.ts:276, packages/rpm/caprine.spec:1 |  |  |  |  |
| Windows PC | dispositivo | external |  |  | Windows desktop running Caprine with system tray, taskbar unread overlay icon, window flash, spell checker language menu, and NSIS installer. |  | `[{"at": "package.json:179", "has": "\"win\": {"}, {"at": "source/index.ts:136", "has": "if (is.windows)"}]` | package.json:179, source/index.ts:136 |  |  |  |  |
| Facebook Messenger | servizio o API | external |  |  | Facebook Messenger web service (messenger.com), including Facebook 2FA checkpoint and favicon/emoji endpoints. |  | `[{"at": "source/index.ts:267", "has": "https://www.messenger.com/login/"}, {"at": "source/index.ts:541", "has": "https://www.facebook.com/checkpoint"}]` | source/index.ts:267, source/index.ts:239, source/index.ts:537, source/index.ts:541, source/browser/conversation-list.ts:92 | facebook | piattaforma di integrazione | consumer messaging web service wrapped by the desktop client | remote web pages loaded in Electron BrowserWindow (messenger.com and facebook.com/checkpoint) with cookie injection and webRequest interception |
| Facebook Workplace Work Chat | servizio o API | external |  |  | Facebook Workplace Work Chat web application loaded as an alternative to consumer Messenger. |  | `[{"at": "source/index.ts:266", "has": "https://work.facebook.com/chat"}, {"at": "source/index.ts:548", "has": "work.workplace.com"}]` | source/index.ts:266, source/index.ts:548, source/index.ts:555 | facebook | piattaforma di integrazione | enterprise Workplace messaging web service wrapped when useWorkChat is enabled | remote web pages loaded in Electron BrowserWindow (work.facebook.com, work.workplace.com, company subdomains) with CSS and webRequest interception |
| Facebook CDN | servizio o API | external |  |  | Facebook content delivery network (*.fbcdn.net) intercepted for emoji style replacement and call ringtone muting. |  | `[{"at": "source/index.ts:204", "has": "*://*.fbcdn.net/images/emoji.php/v9/*"}, {"at": "source/index.ts:222", "has": "*://static.xx.fbcdn.net/rsrc.php/*"}]` | source/index.ts:204, source/index.ts:222 | facebook | piattaforma di integrazione | static asset CDN serving Messenger emoji sprites and call ringtone audio | HTTP webRequest interception on *.fbcdn.net for emoji URL rewriting and ringtone response cancellation |
| Microsoft Entra ID OAuth | autenticazione | external |  |  | Microsoft Entra ID sign-in endpoint (login.microsoftonline.com) permitted inside the webview for enterprise Workplace Work Chat SSO. |  | `[{"at": "source/index.ts:561", "has": "login.microsoftonline.com"}]` | source/index.ts:561 | microsoft-entra-oauth | piattaforma di integrazione | enterprise SSO identity provider allowed during Work Chat authentication | in-webview browser navigation permitted to login.microsoftonline.com |
| GitHub | servizio o API | external |  |  | GitHub repository and Releases service for sindresorhus/caprine. |  | `[{"at": "package.json:169", "has": "\"provider\": \"github\""}, {"at": "source/menu.ts:677", "has": "https://github.com/sindresorhus/caprine"}]` | package.json:7, package.json:169, source/index.ts:72, source/menu.ts:677, source/menu.ts:698, packages/rpm/caprine.spec:11 | github | provider | source host, issue tracker, release distribution feed, and auto-update server | electron-updater release checks, electron-builder release uploads, RPM source tarball downloads, and browser Help links |
| Github Actions | servizio o API | external |  |  | GitHub Actions runners executing type-checking, linting, and macOS/Windows/Linux release builds. |  | `[{"at": ".github/workflows/tests.yml:12", "has": "runs-on: ubuntu-latest"}, {"at": ".github/workflows/build.yml:11", "has": "runs-on: ${{ matrix.os }}"}]` | .github/workflows/tests.yml:1, .github/workflows/build.yml:1 | github.actions | provider | CI and multi-platform release automation runner | YAML workflow definitions triggered on pushes, pull requests, and git tags |
| Dependabot | servizio o API | external |  |  | GitHub Dependabot checking devcontainers updates on a weekly schedule. |  | `[{"at": ".github/dependabot.yml:12", "has": "interval: weekly"}]` | .github/dependabot.yml:9 | dependabot | provider | automated dependency update bot | weekly schedule configured in .github/dependabot.yml for devcontainers |
| Snap Store | servizio o API | external |  |  | Canonical Snap Store receiving stable Snap releases of Caprine from the Linux release job. |  | `[{"at": "package.json:172", "has": "\"provider\": \"snapStore\""}, {"at": ".github/workflows/build.yml:55", "has": "SNAPCRAFT_STORE_CREDENTIALS"}]` | package.json:172, .github/workflows/build.yml:55 |  | provider | Linux Snap package distribution channel | automated publish by electron-builder using SNAPCRAFT_STORE_CREDENTIALS in release CI |
| Gemfury | servizio o API | external |  |  | Gemfury package host (push.fury.io/lefterisgar and apt.fury.io/lefterisgar) distributing Debian .deb packages. |  | `[{"at": ".github/workflows/build.yml:59", "has": "push.fury.io/lefterisgar/"}, {"at": "packages/deb/addRepo.sh:16", "has": "https://apt.fury.io/lefterisgar/"}]` | .github/workflows/build.yml:59, packages/deb/addRepo.sh:16 |  | provider | Debian and Ubuntu APT package repository | HTTP multipart upload via curl in release CI and APT source installation via packages/deb/addRepo.sh |

## 4. Flows

### Messenger and Work Chat sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Main window manager, User settings, Messenger chat view, Facebook Messenger, Facebook Workplace Work Chat, Microsoft Entra ID OAuth |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Main window manager | Electron app startup loading Messenger or Work Chat |
| controllo dell'interfaccia | Messenger chat view | Remote sign-in form and Keep Me Signed In checkbox |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Messenger chat view | Authenticated Messenger or Work Chat interface |
| state change | User settings | keepMeSignedIn preference persisted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main window manager | application launch | attiva | source/index.ts:369 | app.whenReady() |
| 2 | User settings | Main window manager | useWorkChat preference | legge | source/index.ts:265 | config.get('useWorkChat') |
| 3 | Main window manager | Facebook Messenger | navigation to messenger.com/login/ and 2FA checkpoint | chiama | source/index.ts:313 | win.loadURL(mainURL) |
| 4 | Main window manager | Facebook Workplace Work Chat | navigation to work.facebook.com/chat and tenant login | chiama | source/index.ts:266 | https://work.facebook.com/chat |
| 5 | Main window manager | Microsoft Entra ID OAuth | allowed SSO redirect to login.microsoftonline.com | chiama | source/index.ts:561 | login.microsoftonline.com |
| 6 | Facebook Messenger | Messenger chat view | login screen and authenticated chat page | trasferisce | source/browser.ts:820 | location.pathname.startsWith('/login') |
| 7 | Facebook Workplace Work Chat | Messenger chat view | Work Chat sign-in and conversation page | trasferisce | source/index.ts:548 | work.facebook.com |
| 8 | Microsoft Entra ID OAuth | Messenger chat view | SSO sign-in prompt and callback | trasferisce | source/index.ts:568 | isWorkChat(url) |
| 9 | User | Messenger chat view | credentials and Keep Me Signed In toggle | attiva | source/browser.ts:824 | keepMeSignedInCheckbox.addEventListener |
| 10 | User settings | Main window manager | keepMeSignedIn flag | legge | source/index.ts:677 | get-config-keepMeSignedIn |
| 11 | Messenger chat view | Main window manager | keepMeSignedIn IPC read and write | chiama | source/browser.ts:826 | set-config-keepMeSignedIn |
| 12 | Main window manager | User settings | keepMeSignedIn setting | scrive | source/index.ts:679 | config.set('keepMeSignedIn' |

### Account sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Application menu, Messenger chat view, Main window manager, User settings, Facebook Messenger, Facebook Workplace Work Chat |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Application menu | Log Out menu item |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Facebook Messenger | Messenger web session ended |
| state change | Facebook Workplace Work Chat | Work Chat web session ended |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Application menu | click on Log Out | attiva | source/menu.ts:70 | label: 'Log Out' |
| 2 | Application menu | Messenger chat view | log-out IPC action | chiama | source/menu.ts:72 | sendAction('log-out') |
| 3 | Messenger chat view | Main window manager | get-config-useWorkChat IPC request | chiama | source/browser.ts:129 | get-config-useWorkChat |
| 4 | User settings | Main window manager | useWorkChat flag | legge | source/index.ts:667 | config.get('useWorkChat') |
| 5 | Main window manager | Messenger chat view | useWorkChat boolean value | trasferisce | source/index.ts:667 | get-config-useWorkChat |
| 6 | Messenger chat view | Facebook Messenger | settings menu sign-out click | chiama | source/browser.ts:142 | withSettingsMenu |
| 7 | Messenger chat view | Facebook Workplace Work Chat | Work Chat menu sign-out click | chiama | source/browser.ts:131 | ._5lxs._3qct._p |

### Messenger and Work Chat mode switch

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Application menu, User settings, Main window manager, Facebook Messenger, Facebook Workplace Work Chat |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Application menu | Switch to Work Chat / Switch to Messenger menu items and Cmd/Ctrl+Shift+1/2 shortcuts |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User settings | useWorkChat boolean updated |
| shown value | Facebook Workplace Work Chat | Work Chat loaded after relaunch |
| shown value | Facebook Messenger | Messenger loaded after relaunch |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Application menu | click on Switch to Work Chat or Switch to Messenger | attiva | source/menu.ts:50 | Switch to Work Chat |
| 2 | Application menu | User settings | updated useWorkChat flag | scrive | source/menu.ts:54 | config.set('useWorkChat', true) |
| 3 | Application menu | Main window manager | app relaunch and quit | chiama | source/menu.ts:55 | app.relaunch() |
| 4 | User settings | Main window manager | new useWorkChat mode | legge | source/index.ts:265 | config.get('useWorkChat') |
| 5 | Main window manager | Facebook Workplace Work Chat | initial URL when useWorkChat is true | chiama | source/index.ts:266 | https://work.facebook.com/chat |
| 6 | Main window manager | Facebook Messenger | initial URL when useWorkChat is false | chiama | source/index.ts:267 | https://www.messenger.com/login/ |

### Conversation navigation and actions

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Application menu, Messenger chat view, Facebook Messenger |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Application menu | File, View, and Conversation menu commands |
| controllo dell'interfaccia | Messenger chat view | Keyboard shortcuts Cmd/Ctrl+[, ], and 1-9 |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Messenger chat view | Selected conversation, search bar, composer picker, or chat list view activated |
| state change | Facebook Messenger | Conversation muted, archived, deleted, or created on Messenger |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Application menu | conversation menu selection or accelerator | attiva | source/menu.ts:581 | label: 'Mute Conversation' |
| 2 | Application menu | Messenger chat view | IPC action (new, find, search, mute, archive, delete, next/previous, media pickers, view switch) | chiama | source/menu.ts:584 | sendAction('mute-conversation') |
| 3 | User | Messenger chat view | keyboard shortcut Cmd/Ctrl+[ or ] or 1-9 | attiva | source/browser.ts:841 | document.addEventListener('keydown' |
| 4 | Messenger chat view | Facebook Messenger | DOM clicks and focus events on Messenger controls | chiama | source/browser.ts:557 | querySelector<HTMLLegendElement>('[role=link]')!.click() |

### Touch Bar and Dock conversation switching

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | User, Conversation list observer, Main window manager, Touch Bar, User settings, Static icon and emoji assets, Messenger chat view, macOS computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Conversation list observer | Sidebar DOM MutationObserver updates conversation list |
| controllo dell'interfaccia | Touch Bar | macOS Touch Bar conversation button tap |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | macOS computer | Conversation shortcuts displayed on Dock menu and Touch Bar |
| shown value | Messenger chat view | Chosen conversation opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Messenger chat view | Conversation list observer | sidebar DOM mutations | attiva | source/browser/conversation-list.ts:285 | new MutationObserver(async () => sendConversationList()) |
| 2 | Conversation list observer | Main window manager | conversations IPC list with labels and avatar data URLs | chiama | source/browser/conversation-list.ts:169 | ipc.callMain('conversations' |
| 3 | Conversation list observer | Touch Bar | conversations IPC list | chiama | source/touch-bar.ts:42 | ipc.answerRenderer('conversations' |
| 4 | User settings | Touch Bar | privateMode flag | legge | source/touch-bar.ts:43 | config.get('privateMode') |
| 5 | Static icon and emoji assets | Touch Bar | Caprine icon for Private Mode Touch Bar button | legge | source/touch-bar.ts:11 | createFromPath(caprineIconPath) |
| 6 | Main window manager | macOS computer | updated Dock menu items | scrive | source/index.ts:420 | app.dock.setMenu |
| 7 | Touch Bar | macOS computer | updated Touch Bar conversation buttons | scrive | source/touch-bar.ts:18 | win.setTouchBar(touchBar) |
| 8 | User | Touch Bar | tap on a conversation button | attiva | source/touch-bar.ts:36 | click() { |
| 9 | Touch Bar | Messenger chat view | jump-to-conversation IPC action | chiama | source/touch-bar.ts:37 | sendAction('jump-to-conversation' |
| 10 | Main window manager | Messenger chat view | jump-to-conversation IPC action from Dock menu | chiama | source/index.ts:416 | sendAction('jump-to-conversation' |

### Voice and video call launch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Messenger chat view, Main window manager, Voice and video call window, Facebook Messenger |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Messenger chat view | Call initiation opening a new-window popup |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Voice and video call window | Dedicated call window opened |
| state change | Facebook Messenger | Voice or video call started |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Messenger chat view | voice or video call button click | attiva | source/index.ts:500 | setWindowOpenHandler |
| 2 | Messenger chat view | Main window manager | new-window request for about:blank call popup | chiama | source/index.ts:508 | details.url === 'about:blank' |
| 3 | Main window manager | Voice and video call window | allowed popup window with browser-call.js preload | attiva | source/index.ts:518 | preload: path.join(__dirname, 'browser-call.js') |
| 4 | Voice and video call window | Facebook Messenger | automatic click on start call button | chiama | source/browser-call.ts:8 | startCallButton.click() |

### External link opening without tracking

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | User, Messenger chat view, Main window manager, macOS computer, Linux computer, Windows PC |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Messenger chat view | Link click or context-menu Copy Link |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | macOS computer | Clean external URL opened in default browser |
| shown value | Linux computer | Clean external URL opened in default browser |
| shown value | Windows PC | Clean external URL opened in default browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Messenger chat view | click or context-menu Copy Link on an external URL | attiva | source/index.ts:54 | defaultActions.copyLink |
| 2 | Messenger chat view | Main window manager | window-open event with Facebook redirect URL (or non-Messenger will-navigate URL) | chiama | source/index.ts:502 | stripTrackingFromUrl(details.url) |
| 3 | Main window manager | macOS computer | tracking-stripped URL passed to OS default browser | chiama | source/index.ts:503 | shell.openExternal(url) |
| 4 | Main window manager | Linux computer | tracking-stripped URL passed to OS default browser | chiama | source/index.ts:525 | shell.openExternal(url) |
| 5 | Main window manager | Windows PC | tracking-stripped URL passed to OS default browser | chiama | source/index.ts:503 | shell.openExternal(url) |

### Appearance, layout, and zoom customization

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Application menu, User settings, Main window manager, Messenger chat view, macOS computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Application menu | View menu appearance, sidebar, private mode, and zoom controls |
| evento del sistema operativo | Main window manager | System dark mode change or CommandOrControl+= local shortcut |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User settings | Appearance, layout, and zoom settings persisted |
| shown value | Messenger chat view | Root CSS classes and #zoomFactor style updated |
| shown value | macOS computer | macOS window vibrancy applied |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Application menu | selection of theme, vibrancy, sidebar, private mode, message buttons, or text size | attiva | source/menu.ts:112 | Follow System Appearance |
| 2 | Application menu | User settings | updated theme, vibrancy, sidebar, privateMode, or showMessageButtons | scrive | source/menu.ts:116 | config.set('theme' |
| 3 | Application menu | Messenger chat view | IPC style or zoom update action | chiama | source/menu.ts:117 | sendAction('set-theme') |
| 4 | Main window manager | Messenger chat view | CommandOrControl+= local shortcut zoom-in or OS dark-mode change | chiama | source/index.ts:375 | sendAction('zoom-in') |
| 5 | Messenger chat view | Main window manager | config getter/setter and set-vibrancy IPC calls | chiama | source/browser.ts:298 | get-config-theme |
| 6 | User settings | Main window manager | stored appearance and zoom preferences | legge | source/index.ts:669 | get-config-theme |
| 7 | Main window manager | User settings | updated zoomFactor | scrive | source/index.ts:675 | config.set('zoomFactor' |
| 8 | Main window manager | macOS computer | native sidebar vibrancy applied to window | scrive | source/index.ts:580 | mainWindow.setVibrancy('sidebar') |

### Custom stylesheet editing and injection

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Application menu, Custom styles file, Main window manager, Messenger chat view |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Application menu | Preferences -> Advanced -> Custom Styles |
| evento del sistema operativo | Main window manager | webContents dom-ready event |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Custom styles file | custom.css created and opened for editing |
| shown value | Messenger chat view | Custom CSS applied over default stylesheets |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Application menu | click on Custom Styles | attiva | source/menu.ts:217 | label: 'Custom Styles' |
| 2 | Application menu | Custom styles file | default custom.css created if absent and opened in default editor | scrive | source/menu.ts:230 | writeFileSync(filePath, defaultCustomStyle |
| 3 | Custom styles file | Main window manager | user CSS contents read on dom-ready | legge | source/index.ts:456 | readFileSync(path.join(app.getPath('userData'), 'custom.css') |
| 4 | Main window manager | Messenger chat view | injected custom stylesheet | scrive | source/index.ts:456 | webContents.insertCSS |

### Privacy indicator, ringtone, and video autoplay filtering

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, tecnico |
| nodes | User, Application menu, User settings, Network request filter, Video autoplay blocker, Main window manager, Facebook Messenger, Facebook CDN |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Application menu | Privacy, Mute Call Ringtone, and Autoplay Videos menu items |
| messaggio | Network request filter | Outgoing Messenger HTTP requests and incoming CDN headers |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User settings | Privacy and media preferences stored |
| state change | Facebook Messenger | Read, typing, and delivery telemetry requests blocked |
| state change | Facebook CDN | Call ringtone asset blocked when muted |
| shown value | Video autoplay blocker | Inline videos replaced with static click-to-play snapshots |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Application menu | toggle of privacy blockers, call ringtone mute, or video autoplay | attiva | source/menu.ts:190 | Block Seen Indicator |
| 2 | Application menu | User settings | block.*, callRingtoneMuted, or autoplayVideos flags | scrive | source/menu.ts:194 | config.set('block.chatSeen' |
| 3 | User settings | Network request filter | privacy blocker and ringtone mute flags | legge | source/index.ts:213 | config.get('block.typingIndicator' |
| 4 | Network request filter | Facebook Messenger | cancelled typ.php, change_read_status.php, delivery_receipts, and unread_threads requests | chiama | source/index.ts:209 | webRequest.onBeforeRequest |
| 5 | Network request filter | Facebook CDN | cancelled call ringtone rsrc.php response matching content-md5 hash | chiama | source/index.ts:221 | webRequest.onHeadersReceived |
| 6 | Application menu | Video autoplay blocker | toggle-video-autoplay IPC action | chiama | source/menu.ts:269 | sendAction('toggle-video-autoplay') |
| 7 | Video autoplay blocker | Main window manager | get-config-autoplayVideos IPC query | chiama | source/autoplay.ts:8 | get-config-autoplayVideos |
| 8 | User settings | Main window manager | autoplayVideos preference | legge | source/index.ts:681 | get-config-autoplayVideos |
| 9 | Main window manager | Video autoplay blocker | autoplayVideos boolean value | trasferisce | source/index.ts:681 | config.get('autoplayVideos') |

### Emoji style replacement

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, tecnico |
| nodes | User, Application menu, User settings, Static icon and emoji assets, Network request filter, Messenger chat view, Facebook CDN |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Application menu | Preferences -> Emoji Style submenu |
| messaggio | Network request filter | Emoji image request to fbcdn.net or facebook.com |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User settings | emojiStyle saved and restart prompted |
| returned value | Facebook CDN | Emoji request redirected to legacy CDN set or OS-rendered PNG data URL |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Static icon and emoji assets | Application menu | emoji preview PNG icons for submenu | legge | source/emoji.ts:291 | emoji-${style}.png |
| 2 | User | Application menu | selection of emoji style (System, Facebook 3.0, Messenger 1.0, Facebook 2.2) | attiva | source/emoji.ts:367 | emojiMenuOption('System' |
| 3 | Application menu | User settings | selected emojiStyle | scrive | source/emoji.ts:359 | config.set('emojiStyle', style) |
| 4 | User settings | Network request filter | configured emojiStyle | legge | source/emoji.ts:306 | config.get('emojiStyle') |
| 5 | Network request filter | Messenger chat view | render-native-emoji IPC call to draw OS emoji on canvas | chiama | source/emoji.ts:239 | sendBackgroundAction<string, string>('render-native-emoji' |
| 6 | Messenger chat view | Network request filter | native emoji PNG data URL rendered on canvas | trasferisce | source/browser.ts:490 | const dataUrl = canvas.toDataURL() |
| 7 | Network request filter | Facebook CDN | redirected emoji.php/v9 URL with style code or native data URL | chiama | source/emoji.ts:338 | return {redirectURL: newURL} |

### Spell checker language configuration

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Application menu, User settings, Linux computer, Windows PC |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Application menu | Spell Checker and Conversation -> Spell Checker Language menu items |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User settings | Spell checker preferences saved |
| state change | Linux computer | Electron session spell checker dictionaries updated |
| state change | Windows PC | Electron session spell checker dictionaries updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User settings | Application menu | enabled state and selected spellCheckerLanguages | legge | source/spell-checker.ts:63 | config.get('spellCheckerLanguages') |
| 2 | User | Application menu | toggle of Spell Checker or language checkboxes | attiva | source/menu.ts:313 | label: 'Spell Checker' |
| 3 | Application menu | User settings | updated isSpellCheckerEnabled and spellCheckerLanguages | scrive | source/spell-checker.ts:88 | config.set('spellCheckerLanguages' |
| 4 | Application menu | Linux computer | active spell checker languages set on Electron session | scrive | source/spell-checker.ts:91 | setSpellCheckerLanguages(languagesChecked) |
| 5 | Application menu | Windows PC | active spell checker languages set on Electron session | scrive | source/spell-checker.ts:91 | setSpellCheckerLanguages(languagesChecked) |

### Window state persistence and settings reset

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico, funzionale |
| nodes | User, Main window manager, Application menu, User settings, Settings store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Main window manager | Window resize, maximize, unmaximize, and before-quit events |
| controllo dell'interfaccia | Application menu | Development-mode Debug submenu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User settings | Window bounds saved or settings cleared |
| state change | Settings store | config.json updated, opened, or reset |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main window manager | window resize, maximize, unmaximize, or app quit | attiva | source/index.ts:352 | win.on('resize' |
| 2 | Main window manager | User settings | lastWindowState bounds and maximize flag | scrive | source/index.ts:354 | config.set('lastWindowState' |
| 3 | User | Application menu | click on Debug Show/Delete Settings or App Data | attiva | source/menu.ts:738 | label: 'Delete Settings' |
| 4 | Application menu | Settings store | open config.json in editor or clear store and trash userData | scrive | source/menu.ts:740 | config.clear() |
| 5 | Settings store | User settings | startup schema migration normalizing legacy keys | scrive | source/config.ts:277 | migrate(store) |
| 6 | User settings | Main window manager | saved lastWindowState bounds restored on launch | legge | source/index.ts:262 | config.get('lastWindowState') |

### Remote Messenger and Work Chat page loading

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Main window manager, Network request filter, Browser session cookies, User settings, Custom styles file, Messenger chat view, Notification shim, Facebook Messenger, Facebook Workplace Work Chat |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Main window manager | Main window creation and dom-ready injection pipeline |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser session cookies | Locale and DPR cookies applied |
| shown value | Messenger chat view | Styled Messenger or Work Chat page ready with preload hooks |
| state change | Notification shim | Isolated notification bridge active in page context |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Main window manager | Network request filter | setup of locale cookie, dpr header, and webRequest filters | chiama | source/index.ts:298 | setUserLocale() |
| 2 | Network request filter | Browser session cookies | locale cookie and high-DPI dpr header | scrive | source/index.ts:245 | session.defaultSession.cookies.set(cookie) |
| 3 | Browser session cookies | Facebook Messenger | locale and dpr cookies on Messenger requests | trasferisce | source/index.ts:186 | requestHeaders as any).Cookie = cookie |
| 4 | User settings | Main window manager | useWorkChat and launchMinimized settings | legge | source/index.ts:449 | config.get('useWorkChat') |
| 5 | Main window manager | Facebook Messenger | initial load of messenger.com/login/ | chiama | source/index.ts:313 | win.loadURL(mainURL) |
| 6 | Facebook Messenger | Messenger chat view | remote Messenger document loaded in BrowserWindow | trasferisce | source/index.ts:433 | webContents.on('dom-ready' |
| 7 | Main window manager | Facebook Workplace Work Chat | initial load of work.facebook.com/chat | chiama | source/index.ts:266 | https://work.facebook.com/chat |
| 8 | Facebook Workplace Work Chat | Messenger chat view | remote Work Chat document loaded in BrowserWindow | trasferisce | source/index.ts:449 | workchat.css |
| 9 | Custom styles file | Main window manager | optional custom.css | legge | source/index.ts:456 | custom.css |
| 10 | Main window manager | Messenger chat view | injected bundled css/*.css and custom.css stylesheets | scrive | source/index.ts:445 | webContents.insertCSS |
| 11 | Main window manager | Notification shim | injected notifications-isolated.js script via executeJavaScript | attiva | source/index.ts:491 | webContents.executeJavaScript |

### Help and issue reporting links

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Application menu, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Application menu | Help menu external links |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | GitHub | Repository, sponsor page, or pre-filled new issue form opened in browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Application menu | click on Website, Source Code, Donate, or Report an Issue | attiva | source/menu.ts:688 | label: 'Report an Issue |
| 2 | Application menu | GitHub | repository URL or pre-filled GitHub issue template with debugInfo() | chiama | source/menu.ts:698 | openNewGitHubIssue |

### Desktop notification delivery and inline reply

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale, operativo |
| nodes | User, Conversation list observer, Notification shim, Messenger chat view, Native notifications, User settings, macOS computer, Linux computer, Windows PC |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Conversation list observer | New unread message detected in sidebar DOM |
| messaggio | Notification shim | Page notification constructor call |
| controllo dell'interfaccia | Native notifications | User click or inline reply on OS notification |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | macOS computer | Native OS notification displayed |
| shown value | Linux computer | Native OS notification displayed |
| shown value | Windows PC | Native OS notification displayed |
| state change | Messenger chat view | Conversation focused or inline reply typed and sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conversation list observer | Native notifications | notification IPC payload from unread sidebar DOM mutation | chiama | source/browser/conversation-list.ts:252 | ipc.callMain('notification' |
| 2 | Notification shim | Messenger chat view | notification window.postMessage payload | chiama | source/notifications-isolated.ts:60 | window.postMessage( |
| 3 | Messenger chat view | Native notifications | notification IPC payload with canvas avatar data URL | chiama | source/browser.ts:893 | ipc.callMain('notification' |
| 4 | User settings | Native notifications | notificationMessagePreview flag | legge | source/index.ts:635 | config.get('notificationMessagePreview') |
| 5 | Native notifications | macOS computer | OS Notification with inline reply support | trasferisce | source/index.ts:661 | notification.show() |
| 6 | Native notifications | Linux computer | OS desktop Notification | trasferisce | source/index.ts:661 | notification.show() |
| 7 | Native notifications | Windows PC | OS desktop Notification | trasferisce | source/index.ts:661 | notification.show() |
| 8 | User | Native notifications | notification click, close, or inline reply text | attiva | source/index.ts:649 | notification.on('reply' |
| 9 | Native notifications | Messenger chat view | notification-callback or notification-reply-callback IPC | chiama | source/index.ts:651 | notification-reply-callback |
| 10 | Messenger chat view | Notification shim | postMessage notification-callback / notification-reply-callback | chiama | source/browser.ts:952 | type: 'notification-reply-callback' |
| 11 | Notification shim | Messenger chat view | postMessage notification-reply instructing DOM reply send | chiama | source/notifications-isolated.ts:36 | type: 'notification-reply' |

### Unread badge, Dock bounce, and tray updates

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo, tecnico |
| nodes | Conversation list observer, Native notifications, User settings, System tray and menu bar, Static icon and emoji assets, Messenger chat view, macOS computer, Linux computer, Windows PC |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Conversation list observer | aria-label change on left sidebar chats icons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | macOS computer | Dock badge count and bounce updated |
| shown value | Linux computer | Tray unread icon and tooltip updated |
| shown value | Windows PC | Taskbar overlay icon, tray icon, and window flash updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conversation list observer | Native notifications | update-tray-icon IPC with aggregate unread message count | chiama | source/browser/conversation-list.ts:277 | ipc.callMain('update-tray-icon' |
| 2 | User settings | Native notifications | showUnreadBadge, bounceDockOnMessage, and flashWindowOnMessage flags | legge | source/index.ts:109 | config.get('showUnreadBadge') |
| 3 | Native notifications | macOS computer | app.badgeCount and Dock informational bounce | scrive | source/index.ts:119 | app.dock.bounce('informational') |
| 4 | Native notifications | System tray and menu bar | unread flag and tooltip message count | chiama | source/index.ts:134 | tray.update(messageCount) |
| 5 | Static icon and emoji assets | System tray and menu bar | normal or unread tray/menu-bar PNG icon | legge | source/tray.ts:129 | tray.setImage(getIconPath |
| 6 | System tray and menu bar | macOS computer | menu bar tray icon image and unread tooltip | scrive | source/tray.ts:129 | tray.setImage(getIconPath |
| 7 | System tray and menu bar | Linux computer | tray icon image and unread tooltip | scrive | source/tray.ts:153 | tray.setToolTip(tooltip) |
| 8 | System tray and menu bar | Windows PC | tray icon image and unread tooltip | scrive | source/tray.ts:153 | tray.setToolTip(tooltip) |
| 9 | Native notifications | Messenger chat view | render-overlay-icon IPC request to draw red badge canvas on Windows | chiama | source/index.ts:141 | render-overlay-icon |
| 10 | Messenger chat view | Native notifications | rendered overlay badge PNG data URL | trasferisce | source/browser.ts:469 | renderOverlayIcon(messageCount).toDataURL() |
| 11 | Native notifications | Windows PC | taskbar overlay icon and window flashFrame | scrive | source/index.ts:148 | mainWindow.setOverlayIcon |

### Application startup and background tray lifecycle

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | User, Main window manager, User settings, Application menu, System tray and menu bar, Static icon and emoji assets, macOS computer, Linux computer, Windows PC |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Main window manager | Caprine Electron process startup |
| controllo dell'interfaccia | System tray and menu bar | Tray icon click or macOS global shortcut Command+Shift+y |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | macOS computer | Window shown/hidden and Menu Bar Mode shortcut registered |
| state change | Linux computer | Window shown or minimized to system tray |
| state change | Windows PC | Window shown or minimized to system tray |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main window manager | app launch, window close, or second-instance launch | attiva | source/index.ts:85 | app.requestSingleInstanceLock() |
| 2 | User settings | Main window manager | hardwareAcceleration, launchMinimized, quitOnWindowClose, and menuBarMode | legge | source/index.ts:64 | config.get('hardwareAcceleration') |
| 3 | Main window manager | Application menu | initial menu creation | chiama | source/index.ts:370 | await updateAppMenu() |
| 4 | Application menu | macOS computer | native application menu bar registered | scrive | source/menu.ts:882 | Menu.setApplicationMenu(menu) |
| 5 | Application menu | Linux computer | native application menu bar registered | scrive | source/menu.ts:882 | Menu.setApplicationMenu(menu) |
| 6 | Application menu | Windows PC | native application menu bar registered | scrive | source/menu.ts:882 | Menu.setApplicationMenu(menu) |
| 7 | Main window manager | System tray and menu bar | menu bar mode or tray setup | chiama | source/index.ts:379 | setUpMenuBarMode(mainWindow) |
| 8 | Static icon and emoji assets | System tray and menu bar | initial tray or menu bar icon PNG | legge | source/tray.ts:96 | new Tray(getIconPath(false)) |
| 9 | System tray and menu bar | macOS computer | global shortcut Command+Shift+y and menu bar tray | scrive | source/menu-bar-mode.ts:22 | globalShortcut.register(menuBarShortcut |
| 10 | System tray and menu bar | Linux computer | system tray icon and toggle context menu | scrive | source/tray.ts:98 | tray.setContextMenu(contextMenu) |
| 11 | System tray and menu bar | Windows PC | system tray icon and toggle context menu | scrive | source/tray.ts:98 | tray.setContextMenu(contextMenu) |

### Periodic automatic update check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | User settings, Auto-update checker, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Auto-update checker | Startup check and 4-hour setInterval timer in packaged builds |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | GitHub | Latest Caprine release metadata fetched and user notified if newer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User settings | Auto-update checker | autoUpdate enabled flag | legge | source/index.ts:68 | config.get('autoUpdate') |
| 2 | Auto-update checker | GitHub | release check on startup and every four hours via electron-updater | chiama | source/index.ts:72 | autoUpdater.checkForUpdatesAndNotify() |

### Continuous integration type-check and linting

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Tests workflow, Electron installer packages, Linux distribution packages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Tests workflow | Push (excluding gh-pages), pull_request, or reusable workflow_call |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Electron installer packages | TypeScript build, xo, and stylelint pass/fail status |
| returned value | Linux distribution packages | RPM spec rpmlint pass/fail status |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push or pull request event | attiva | .github/workflows/tests.yml:4 | push: |
| 2 | Github Actions | Tests workflow | ubuntu-latest job execution | attiva | .github/workflows/tests.yml:12 | runs-on: ubuntu-latest |
| 3 | Tests workflow | Electron installer packages | npm ci, npm run test:tsc, npm run lint:xo, and npm run lint:stylelint | chiama | .github/workflows/tests.yml:35 | npm run test:tsc |
| 4 | Tests workflow | Linux distribution packages | rpmlint check on packages/rpm/caprine.spec | chiama | .github/workflows/tests.yml:71 | rpmfiles: packages/rpm/caprine.spec |

### Multi-platform release packaging and publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Build and publish workflow, Tests workflow, Electron installer packages, GitHub, Snap Store, Gemfury |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Build and publish workflow | Push of any git tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Tests workflow | Prerequisite type-check and linting verified |
| state change | Electron installer packages | macOS, Windows, and Linux installer bundles built |
| state change | GitHub | macOS, Windows, and Linux artifacts uploaded to GitHub Releases |
| state change | Snap Store | Snap package published to stable channel |
| state change | Gemfury | Debian .deb package published to APT repo |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | git tag push | attiva | .github/workflows/build.yml:4 | tags: |
| 2 | Github Actions | Build and publish workflow | macOS, Ubuntu, and Windows matrix jobs | attiva | .github/workflows/build.yml:11 | runs-on: ${{ matrix.os }} |
| 3 | Build and publish workflow | Tests workflow | prerequisite CI verification | chiama | .github/workflows/build.yml:8 | uses: ./.github/workflows/tests.yml |
| 4 | Build and publish workflow | Electron installer packages | npm ci, npm run build, and dist:mac/dist:win/dist:linux | chiama | .github/workflows/build.yml:28 | run: npm run build |
| 5 | Build and publish workflow | GitHub | release installers published via electron-builder and GH_TOKEN | scrive | .github/workflows/build.yml:45 | GH_TOKEN |
| 6 | Build and publish workflow | Snap Store | Linux Snap package published via SNAPCRAFT_STORE_CREDENTIALS | scrive | .github/workflows/build.yml:55 | SNAPCRAFT_STORE_CREDENTIALS |
| 7 | Build and publish workflow | Gemfury | amd64 .deb package uploaded via curl | scrive | .github/workflows/build.yml:59 | push.fury.io/lefterisgar/ |

### Debian APT repository setup

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | User, Linux distribution packages, Gemfury, Linux computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Linux distribution packages | Running packages/deb/addRepo.sh on Debian/Ubuntu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Linux computer | Gemfury APT repository configured and Caprine installed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Linux distribution packages | execution of packages/deb/addRepo.sh | attiva | packages/deb/addRepo.sh:1 | #!/bin/bash |
| 2 | Linux distribution packages | Linux computer | APT source entry written to /etc/apt/sources.list.d/caprine.list | scrive | packages/deb/addRepo.sh:66 | sudo tee $APT_SOURCE_PATH |
| 3 | Linux computer | Gemfury | apt update and apt install caprine from apt.fury.io/lefterisgar | chiama | packages/deb/addRepo.sh:94 | sudo apt install -y caprine |
| 4 | Gemfury | Linux computer | caprine .deb package archive downloaded by apt | trasferisce | packages/deb/addRepo.sh:94 | sudo apt install -y caprine |

### Weekly devcontainer dependency check

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Dependabot, Dependency update settings, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependabot | Weekly Dependabot schedule |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | Automated dependency update pull requests opened when updates exist |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependency update settings | Dependabot | weekly devcontainers update schedule | legge | .github/dependabot.yml:9 | package-ecosystem: "devcontainers" |
| 2 | Dependabot | GitHub | dependency update pull requests | scrive | .github/dependabot.yml:12 | interval: weekly |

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

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| caprine | webview | . | npm | package.json | package-lock.json | typescript, css, shell, rpm-spec, xml, yaml, json | `[{"tool": "node", "version": ">=16", "declared_in": "package.json:15"}, {"tool": "node", "version": "lts/hydrogen", "declared_in": ".nvmrc:1"}, {"tool": "node", "version": "20", "declared_in": ".github/workflows/tests.yml:18"}, {"tool": "node", "version": "20", "declared_in": ".github/workflows/build.yml:23"}, {"tool": "node", "version": ">= 20.0.0", "declared_in": "packages/rpm/caprine.spec:16"}]` | typescript, electron, nodejs, npm, electron-builder, electron-updater, electron-store, electron-better-ipc, @electron/remote, electron-context-menu, electron-debug, electron-dl, electron-localshortcut, @sindresorhus/do-not-disturb, electron-util, element-ready, facebook-locales, is-online, json-schema-typed, lodash, npm-check-updates, p-wait-for, patch-package, xo, stylelint, husky, np, del-cli, css, bash, rpm, snapcraft, github-actions, dependabot | `{"command": "tsc && electron .", "declared_in": "package.json:24", "port": null}` | `{"command": null, "declared_in": "package.json:23", "runner": null, "note": "npm test runs tsc, xo, and stylelint only; there are no automated unit or UI tests"}` | yes | Electron desktop client for Facebook Messenger and Workplace Chat with privacy, theming and native menu and tray features. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | url | used_by |
| --- | --- | --- | --- | --- | --- |
| Facebook Messenger | servizio o API | source/index.ts:267, source/index.ts:239, source/index.ts:537, source/index.ts:541, source/browser/conversation-list.ts:92 | facebook | https://www.messenger.com | source/index.ts::createMainWindow, source/index.ts::setUserLocale, source/index.ts::enableHiresResources, source/index.ts::initRequestsFiltering, source/browser/conversation-list.ts::discoverIcons |
| Facebook Workplace Work Chat | servizio o API | source/index.ts:266, source/index.ts:548, source/index.ts:555 | facebook | https://work.facebook.com | source/index.ts::createMainWindow, source/index.ts::enableHiresResources, source/index.ts::initRequestsFiltering |
| Facebook CDN | servizio o API | source/index.ts:204, source/index.ts:222 | facebook | https://static.xx.fbcdn.net | source/index.ts::initRequestsFiltering, source/emoji.ts::process |
| Microsoft Entra ID OAuth | autenticazione | source/index.ts:561 | microsoft-entra-oauth | https://login.microsoftonline.com | source/index.ts:561 |
| GitHub | servizio o API | package.json:7, package.json:169, source/index.ts:72, source/menu.ts:677, source/menu.ts:698, packages/rpm/caprine.spec:11 | github | https://github.com/sindresorhus/caprine | source/index.ts:72, source/menu.ts::updateMenu, .github/workflows/build.yml:41, .github/workflows/build.yml:48, .github/workflows/build.yml:53, packages/rpm/caprine.spec:11 |
| Github Actions | servizio o API | .github/workflows/tests.yml:1, .github/workflows/build.yml:1 | github.actions |  | .github/workflows/tests.yml, .github/workflows/build.yml |
| Dependabot | servizio o API | .github/dependabot.yml:9 | dependabot |  | .github/dependabot.yml |
| Snap Store | servizio o API | package.json:172, .github/workflows/build.yml:55 |  |  | .github/workflows/build.yml:53 |
| Gemfury | servizio o API | .github/workflows/build.yml:59, packages/deb/addRepo.sh:16 |  | https://push.fury.io/lefterisgar/ | .github/workflows/build.yml:59, packages/deb/addRepo.sh:66 |

## 9. Entry points

### route

| kind | module | method | path | direction | handler | at |
| --- | --- | --- | --- | --- | --- | --- |
|  | caprine | INVOKE | show-preferences | main->renderer | source/browser.ts:112 | source/browser.ts:112 |
|  | caprine | INVOKE | new-conversation | main->renderer | source/browser.ts:120 | source/browser.ts:120 |
|  | caprine | INVOKE | new-room | main->renderer | source/browser.ts:124 | source/browser.ts:124 |
|  | caprine | INVOKE | log-out | main->renderer | source/browser.ts:128 | source/browser.ts:128 |
|  | caprine | INVOKE | find | main->renderer | source/browser.ts:148 | source/browser.ts:148 |
|  | caprine | INVOKE | search | main->renderer | source/browser.ts::openSearchInConversation | source/browser.ts:167 |
|  | caprine | INVOKE | insert-gif | main->renderer | source/browser.ts:171 | source/browser.ts:171 |
|  | caprine | INVOKE | insert-emoji | main->renderer | source/browser.ts:175 | source/browser.ts:175 |
|  | caprine | INVOKE | insert-sticker | main->renderer | source/browser.ts:179 | source/browser.ts:179 |
|  | caprine | INVOKE | attach-files | main->renderer | source/browser.ts:183 | source/browser.ts:183 |
|  | caprine | INVOKE | focus-text-input | main->renderer | source/browser.ts:187 | source/browser.ts:187 |
|  | caprine | INVOKE | next-conversation | main->renderer | source/browser.ts::nextConversation | source/browser.ts:191 |
|  | caprine | INVOKE | previous-conversation | main->renderer | source/browser.ts::previousConversation | source/browser.ts:193 |
|  | caprine | INVOKE | mute-conversation | main->renderer | source/browser.ts::openMuteModal | source/browser.ts:195 |
|  | caprine | INVOKE | delete-conversation | main->renderer | source/browser.ts::deleteSelectedConversation | source/browser.ts:199 |
|  | caprine | INVOKE | archive-conversation | main->renderer | source/browser.ts::archiveSelectedConversation | source/browser.ts:210 |
|  | caprine | INVOKE | toggle-sounds | main->renderer | source/browser.ts::toggleSounds | source/browser.ts:246 |
|  | caprine | INVOKE | toggle-mute-notifications | main->renderer | source/browser.ts:248 | source/browser.ts:248 |
|  | caprine | INVOKE | toggle-message-buttons | main->renderer | source/browser.ts:267 | source/browser.ts:267 |
|  | caprine | INVOKE | show-chats-view | main->renderer | source/browser.ts::selectOtherListViews | source/browser.ts:272 |
|  | caprine | INVOKE | show-marketplace-view | main->renderer | source/browser.ts::selectOtherListViews | source/browser.ts:276 |
|  | caprine | INVOKE | show-requests-view | main->renderer | source/browser.ts::selectOtherListViews | source/browser.ts:280 |
|  | caprine | INVOKE | show-archive-view | main->renderer | source/browser.ts::selectOtherListViews | source/browser.ts:284 |
|  | caprine | INVOKE | toggle-video-autoplay | main->renderer | source/autoplay.ts::toggleVideoAutoplay | source/browser.ts:288 |
|  | caprine | INVOKE | reload | main->renderer | source/browser.ts:292 | source/browser.ts:292 |
|  | caprine | INVOKE | update-sidebar | main->renderer | source/browser.ts::updateSidebar | source/browser.ts:456 |
|  | caprine | INVOKE | set-theme | main->renderer | source/browser.ts::setTheme | source/browser.ts:460 |
|  | caprine | INVOKE | set-private-mode | main->renderer | source/browser.ts::setPrivateMode | source/browser.ts:462 |
|  | caprine | INVOKE | update-vibrancy | main->renderer | source/browser.ts::updateVibrancy | source/browser.ts:464 |
|  | caprine | INVOKE | render-overlay-icon | main->renderer | source/browser.ts::renderOverlayIcon | source/browser.ts:468 |
|  | caprine | INVOKE | render-native-emoji | main->renderer | source/browser.ts:473 | source/browser.ts:473 |
|  | caprine | INVOKE | zoom-reset | main->renderer | source/browser.ts::setZoom | source/browser.ts:494 |
|  | caprine | INVOKE | zoom-in | main->renderer | source/browser.ts::setZoom | source/browser.ts:498 |
|  | caprine | INVOKE | zoom-out | main->renderer | source/browser.ts::setZoom | source/browser.ts:507 |
|  | caprine | INVOKE | jump-to-conversation | main->renderer | source/browser.ts::jumpToConversation | source/browser.ts:516 |
|  | caprine | INVOKE | notification-callback | main->renderer | source/browser.ts:945 | source/browser.ts:945 |
|  | caprine | INVOKE | notification-reply-callback | main->renderer | source/browser.ts:949 | source/browser.ts:949 |
| ipc.once (macOS initial jump to first conversation) | caprine | INVOKE | conversations | renderer->main | source/index.ts:400 | source/index.ts:400 |
| ipc.answerRenderer (macOS Dock menu update) | caprine | INVOKE | conversations | renderer->main | source/index.ts:406 | source/index.ts:406 |
| ipc.answerRenderer (macOS Touch Bar update) | caprine | INVOKE | conversations | renderer->main | source/touch-bar.ts:42 | source/touch-bar.ts:42 |
|  | caprine | INVOKE | update-tray-icon | renderer->main | source/index.ts::updateBadge | source/index.ts:425 |
|  | caprine | INVOKE | update-dnd-mode | renderer->main | source/index.ts:472 | source/index.ts:472 |
|  | caprine | INVOKE | set-vibrancy | renderer->main | source/index.ts:578 | source/index.ts:578 |
|  | caprine | INVOKE | titlebar-doubleclick | renderer->main | source/index.ts:592 | source/index.ts:592 |
|  | caprine | INVOKE | notification | renderer->main | source/index.ts:625 | source/index.ts:626 |
|  | caprine | INVOKE | get-config-useWorkChat | renderer->main | source/index.ts:667 | source/index.ts:667 |
|  | caprine | INVOKE | get-config-showMessageButtons | renderer->main | source/index.ts:668 | source/index.ts:668 |
|  | caprine | INVOKE | get-config-theme | renderer->main | source/index.ts:669 | source/index.ts:669 |
|  | caprine | INVOKE | get-config-privateMode | renderer->main | source/index.ts:670 | source/index.ts:670 |
|  | caprine | INVOKE | get-config-vibrancy | renderer->main | source/index.ts:671 | source/index.ts:671 |
|  | caprine | INVOKE | get-config-sidebar | renderer->main | source/index.ts:672 | source/index.ts:672 |
|  | caprine | INVOKE | get-config-zoomFactor | renderer->main | source/index.ts:673 | source/index.ts:673 |
|  | caprine | INVOKE | set-config-zoomFactor | renderer->main | source/index.ts:674 | source/index.ts:674 |
|  | caprine | INVOKE | get-config-keepMeSignedIn | renderer->main | source/index.ts:677 | source/index.ts:677 |
|  | caprine | INVOKE | set-config-keepMeSignedIn | renderer->main | source/index.ts:678 | source/index.ts:678 |
|  | caprine | INVOKE | get-config-autoplayVideos | renderer->main | source/index.ts:681 | source/index.ts:681 |
|  | caprine | INVOKE | get-config-emojiStyle | renderer->main | source/index.ts:682 | source/index.ts:682 |
|  | caprine | INVOKE | set-config-emojiStyle | renderer->main | source/index.ts:683 | source/index.ts:683 |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| caprine | source/index.ts | source/index.ts:368 | compiled to dist-js/index.js and loaded via package.json main dist-js (package.json:13) |
| caprine | source/browser.ts | source/browser.ts:761 | compiled to dist-js/browser.js and attached as preload of main BrowserWindow (source/index.ts:287) |
| caprine | source/browser-call.ts | source/browser-call.ts:3 | compiled to dist-js/browser-call.js and attached as preload of voice/video call popup (source/index.ts:518) |
| caprine | source/notifications-isolated.ts | source/notifications-isolated.ts:1 | compiled to dist-js/notifications-isolated.js and executed in main page world via webContents.executeJavaScript (source/index.ts:492) |
| caprine | packages/deb/addRepo.sh | packages/deb/addRepo.sh:1 | standalone bash installer configuring the Gemfury APT repository on Debian/Ubuntu |

### window

| module | title | rendered_by | at | loads | preload | stylesheets |
| --- | --- | --- | --- | --- | --- | --- |
| caprine | Caprine (main Messenger / Work Chat BrowserWindow) | source/index.ts::createMainWindow | source/index.ts:269 | https://www.messenger.com/login/ or https://work.facebook.com/chat | source/browser.ts | css/browser.css, css/dark-mode.css, css/vibrancy.css, css/code-blocks.css, css/autoplay.css, css/scrollbar.css, css/workchat.css |
| caprine | Voice and video call popup BrowserWindow | source/index.ts:511 | source/index.ts:511 | about:blank (Messenger call popup) | source/browser-call.ts |  |

### action

| label | in | at | does |
| --- | --- | --- | --- |
| New Conversation (Cmd/Ctrl+N) | source/menu.ts | source/menu.ts:33 | INVOKE new-conversation |
| New Room (Cmd/Ctrl+O) | source/menu.ts | source/menu.ts:41 | INVOKE new-room |
| Switch to Work Chat… / Switch to Messenger… | source/menu.ts | source/menu.ts:50 | toggles useWorkChat in electron-store and relaunches app |
| Log Out | source/menu.ts | source/menu.ts:70 | INVOKE log-out |
| Vibrancy submenu (No / Sidebar-only / Full-window) | source/menu.ts | source/menu.ts:79 | updates vibrancy setting and INVOKE update-vibrancy |
| Theme submenu (Follow System / Light / Dark) | source/menu.ts | source/menu.ts:112 | updates theme setting and INVOKE set-theme |
| Sidebar submenu (Adaptive / Hide / Narrow / Wide) | source/menu.ts | source/menu.ts:145 | updates sidebar setting and INVOKE update-sidebar |
| Privacy submenu (Block Seen / Typing / Delivery Receipts) | source/menu.ts | source/menu.ts:190 | updates block.* settings (dev-only visible) |
| Custom Styles | source/menu.ts | source/menu.ts:217 | creates userData/custom.css if missing and opens in OS editor |
| Emoji Style submenu | source/emoji.ts | source/emoji.ts:367 | updates emojiStyle setting and shows restart dialog |
| Preferences toggles (Bounce Dock, Autoplay Videos, Notification Preview, Mute Notifications, Mute Call Ringtone, Unread Badge, Spell Checker, Hardware Acceleration, Menu Bar Icon, Always on Top, Launch at Login, Auto Hide Menu Bar, Automatic Updates, Flash Window, Tray Icon, Launch Minimized, Quit on Window Close) | source/menu.ts | source/menu.ts:251 | updates electron-store preferences, window flags, login item settings, tray/menu bar, or sends IPC |
| Zoom controls (Reset / Increase / Decrease Text Size) | source/menu.ts | source/menu.ts:463 | INVOKE zoom-reset / zoom-in / zoom-out |
| Hide Names and Avatars (Cmd/Ctrl+Shift+N) | source/menu.ts | source/menu.ts:499 | updates privateMode setting (with optional confirmation dialog) and INVOKE set-private-mode |
| Show Message Buttons | source/menu.ts | source/menu.ts:540 | updates showMessageButtons and INVOKE toggle-message-buttons |
| List view switchers (Main Chats / Marketplace / Message Requests / Archived) | source/menu.ts | source/menu.ts:552 | INVOKE show-chats-view / show-marketplace-view / show-requests-view / show-archive-view |
| Conversation actions (Mute, Archive, Delete, Next, Previous, Find, Search, Insert GIF/Sticker/Emoji, Attach Files, Focus Text Input) | source/menu.ts | source/menu.ts:581 | dispatches corresponding IPC action to browser.ts |
| Spell Checker Language submenu | source/spell-checker.ts | source/spell-checker.ts:75 | updates spellCheckerLanguages in electron-store and session.defaultSession.setSpellCheckerLanguages |
| Help menu (Website, Source Code, Donate, Report an Issue, About) | source/menu.ts | source/menu.ts:676 | opens GitHub links or pre-filled GitHub issue URL |
| Debug submenu (Show/Delete Settings, Show/Delete App Data) | source/menu.ts | source/menu.ts:723 | opens or clears electron-store config and userData directory (dev-only) |
| Messenger Preferences… (Cmd/Ctrl+,) | source/menu.ts | source/menu.ts:762 | INVOKE show-preferences |
| Relaunch Caprine | source/menu.ts | source/menu.ts:776 | app.relaunch() and app.quit() |
| Local shortcut CommandOrControl+= | source/index.ts | source/index.ts:374 | INVOKE zoom-in |
| macOS Dock menu (Mute Notifications and conversation items) | source/index.ts | source/index.ts:383 | INVOKE toggle-mute-notifications or INVOKE jump-to-conversation |
| Tray icon click / context menu (Toggle, Disable Menu Bar Mode, Show Dock Icon, Quit) | source/tray.ts | source/tray.ts:81 | toggles mainWindow visibility, Menu Bar Mode, macOS Dock icon, or quits |
| Global shortcut Command+Shift+y (macOS Menu Bar Mode) | source/menu-bar-mode.ts | source/menu-bar-mode.ts:22 | shows or hides mainWindow |
| Touch Bar conversation button | source/touch-bar.ts | source/touch-bar.ts:36 | INVOKE jump-to-conversation |
| Renderer keyboard shortcuts Cmd/Ctrl+[, ], 1..9 | source/browser.ts | source/browser.ts:841 | navigates to next/previous/nth conversation directly in DOM |
| Titlebar double-click | source/browser.ts | source/browser.ts:806 | INVOKE titlebar-doubleclick |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| caprine | source/index.ts::enableHiresResources | source/index.ts:178 | webRequest.onBeforeSendHeaders on *://*.messengerDomain/ injecting dpr cookie |
| caprine | source/index.ts::initRequestsFiltering | source/index.ts:209 | webRequest.onBeforeRequest cancelling typ.php, change_read_status.php, delivery_receipts, unread_threads, or redirecting emoji.php/v9/* |
| caprine | source/index.ts::initRequestsFiltering | source/index.ts:221 | webRequest.onHeadersReceived cancelling call ringtone asset on static.xx.fbcdn.net/rsrc.php/* by content-md5 |
| caprine | source/index.ts:500 | source/index.ts:500 | webContents.setWindowOpenHandler allowing voice/video call popup with browser-call.js preload and opening external links via shell.openExternal |
| caprine | source/index.ts:49 | source/index.ts:49 | electronContextMenu prepend hook stripping Facebook link tracking on Copy Link |
| caprine | source/config.ts::migrate | source/config.ts:277 | on module load, migrating legacy vibrancy, sidebarHidden, darkMode, and followSystemAppearance keys |

### event

| module | what | symbol | at |
| --- | --- | --- | --- |
| caprine | app second-instance: restores and focuses mainWindow | source/index.ts:89 | source/index.ts:89 |
| caprine | app ready / screen display-removed: preserves window position | source/index.ts:100 | source/index.ts:100 |
| caprine | darkMode.onChange: sends set-theme to renderer on OS dark mode change | source/index.ts:302 | source/index.ts:302 |
| caprine | mainWindow close: hides window to tray/dock unless quitOnWindowClose or quitting | source/index.ts:315 | source/index.ts:315 |
| caprine | mainWindow focus: stops taskbar frame flashing | source/index.ts:345 | source/index.ts:345 |
| caprine | mainWindow resize / maximize / unmaximize: persists lastWindowState | source/index.ts:352 | source/index.ts:352 |
| caprine | webContents dom-ready: injects bundled CSS, custom.css, notifications-isolated.js, shows/hides window, loads touch-bar.ts on macOS | source/index.ts:433 | source/index.ts:433 |
| caprine | doNotDisturb change (macOS): toggles renderer sounds inside update-dnd-mode handler | source/index.ts:473 | source/index.ts:473 |
| caprine | webContents will-navigate: allows Messenger, Facebook checkpoint, Work Chat, and Microsoft Entra ID URLs; opens others externally | source/index.ts:534 | source/index.ts:534 |
| caprine | app activate: shows mainWindow | source/index.ts:606 | source/index.ts:606 |
| caprine | app before-quit: sets isQuitting and saves lastWindowState | source/index.ts:612 | source/index.ts:612 |
| caprine | Notification click / reply / close: dispatches notification-callback or notification-reply-callback | source/index.ts:643 | source/index.ts:643 |
| caprine | tray click / double-click / right-click: toggles window or opens context menu | source/tray.ts:108 | source/tray.ts:108 |
| caprine | document animationstart: dispatches mouseover on nodeInserted animation | source/browser.ts::insertionListener | source/browser.ts:758 |
| caprine | document DOMContentLoaded: initializes zoomFactor style, OS class, sidebar, theme, privateMode, autoplay, autoscroll, theme observers | source/browser.ts:761 | source/browser.ts:761 |
| caprine | window load (/login): syncs Keep Me Signed In checkbox with config | source/browser.ts:819 | source/browser.ts:819 |
| caprine | window blur / focus: toggles is-window-inactive CSS class | source/browser.ts:832 | source/browser.ts:832 |
| caprine | window message (preload): handles notification and notification-reply from notifications-isolated.ts | source/browser.ts:865 | source/browser.ts:865 |
| caprine | window message (isolated main world): handles notification-callback and notification-reply-callback from browser.ts | source/notifications-isolated.ts:5 | source/notifications-isolated.ts:5 |
| caprine | window load (conversation-list): attaches conversationListObserver, conversationCountObserver, and chatsIconObserver MutationObservers | source/browser/conversation-list.ts:280 | source/browser/conversation-list.ts:280 |
| caprine | MutationObservers for video autoplay disabling (conversationDivObserver, videoObserver) | source/autoplay.ts:138 | source/autoplay.ts:138 |

### scheduled

| module | what | symbol | at | every |
| --- | --- | --- | --- | --- |
| caprine | electron-updater GitHub release check | source/index.ts:71 | source/index.ts:71 | 4 hours (14400000 ms), plus once at startup when !is.development && config.get('autoUpdate') |
| caprine | ensureOnline connectivity polling and offline wait dialog | source/ensure-online.ts:26 | source/ensure-online.ts:26 | 1000 ms until online, with 15000 ms timeout before wait dialog (source/ensure-online.ts:24) |
| caprine | Dependabot devcontainers update check | .github/dependabot.yml | .github/dependabot.yml:12 | weekly |

### test

None.

## 10. Routes and their callers

| module | method | path | caller | handler | via | note |
| --- | --- | --- | --- | --- | --- | --- |
| caprine | INVOKE | get-config-autoplayVideos | source/autoplay.ts:8 | source/index.ts:681 |  |  |
| caprine | INVOKE | conversations | source/browser/conversation-list.ts:169 | source/index.ts:406 |  |  |
| caprine | INVOKE | conversations | source/browser/conversation-list.ts:169 | source/touch-bar.ts:42 |  |  |
| caprine | INVOKE | notification | source/browser/conversation-list.ts:252 | source/index.ts:625 |  |  |
| caprine | INVOKE | update-tray-icon | source/browser/conversation-list.ts:277 | source/index.ts::updateBadge |  |  |
| caprine | INVOKE | get-config-useWorkChat | source/browser.ts:129 | source/index.ts:667 |  |  |
| caprine | INVOKE | get-config-showMessageButtons | source/browser.ts:268 | source/index.ts:668 |  |  |
| caprine | INVOKE | get-config-theme | source/browser.ts:298 | source/index.ts:669 |  |  |
| caprine | INVOKE | get-config-privateMode | source/browser.ts:368 | source/index.ts:670 |  |  |
| caprine | INVOKE | get-config-vibrancy | source/browser.ts:381 | source/index.ts:671 |  |  |
| caprine | INVOKE | set-vibrancy | source/browser.ts:397 | source/index.ts:578 |  |  |
| caprine | INVOKE | get-config-sidebar | source/browser.ts:405 | source/index.ts:672 |  |  |
| caprine | INVOKE | get-config-zoomFactor | source/browser.ts:499 | source/index.ts:673 |  |  |
| caprine | INVOKE | get-config-zoomFactor | source/browser.ts:508 | source/index.ts:673 |  |  |
| caprine | INVOKE | set-config-zoomFactor | source/browser.ts:578 | source/index.ts:674 |  |  |
| caprine | INVOKE | get-config-zoomFactor | source/browser.ts:767 | source/index.ts:673 |  |  |
| caprine | INVOKE | titlebar-doubleclick | source/browser.ts:814 | source/index.ts:592 |  |  |
| caprine | INVOKE | get-config-keepMeSignedIn | source/browser.ts:822 | source/index.ts:677 |  |  |
| caprine | INVOKE | get-config-keepMeSignedIn | source/browser.ts:825 | source/index.ts:677 |  |  |
| caprine | INVOKE | set-config-keepMeSignedIn | source/browser.ts:826 | source/index.ts:678 |  |  |
| caprine | INVOKE | notification | source/browser.ts:893 | source/index.ts:625 |  |  |
| caprine | INVOKE | render-native-emoji | source/emoji.ts:239 | source/browser.ts:473 | source/util.ts::sendBackgroundAction |  |
| caprine | INVOKE | render-overlay-icon | source/index.ts:141 | source/browser.ts::renderOverlayIcon |  |  |
| caprine | INVOKE | set-theme | source/index.ts:305 | source/browser.ts::setTheme |  | uses raw webContents.send('set-theme') rather than electron-better-ipc callRenderer |
| caprine | INVOKE | zoom-in | source/index.ts:375 | source/browser.ts::setZoom | source/util.ts::sendAction |  |
| caprine | INVOKE | toggle-mute-notifications | source/index.ts:388 | source/browser.ts:248 |  |  |
| caprine | INVOKE | jump-to-conversation | source/index.ts:403 | source/browser.ts::jumpToConversation | source/util.ts::sendAction |  |
| caprine | INVOKE | jump-to-conversation | source/index.ts:416 | source/browser.ts::jumpToConversation | source/util.ts::sendAction |  |
| caprine | INVOKE | toggle-sounds | source/index.ts:475 | source/browser.ts::toggleSounds |  |  |
| caprine | INVOKE | toggle-message-buttons | source/index.ts:489 | source/browser.ts:267 |  |  |
| caprine | INVOKE | notification-callback | source/index.ts:644 | source/browser.ts:945 | source/util.ts::sendAction |  |
| caprine | INVOKE | notification-reply-callback | source/index.ts:651 | source/browser.ts:949 | source/util.ts::sendBackgroundAction |  |
| caprine | INVOKE | notification-callback | source/index.ts:657 | source/browser.ts:945 | source/util.ts::sendBackgroundAction |  |
| caprine | INVOKE | new-conversation | source/menu.ts:36 | source/browser.ts:120 | source/util.ts::sendAction |  |
| caprine | INVOKE | new-room | source/menu.ts:44 | source/browser.ts:124 | source/util.ts::sendAction |  |
| caprine | INVOKE | log-out | source/menu.ts:72 | source/browser.ts:128 | source/util.ts::sendAction |  |
| caprine | INVOKE | update-vibrancy | source/menu.ts:84 | source/browser.ts::updateVibrancy | source/util.ts::sendAction |  |
| caprine | INVOKE | update-vibrancy | source/menu.ts:94 | source/browser.ts::updateVibrancy | source/util.ts::sendAction |  |
| caprine | INVOKE | update-vibrancy | source/menu.ts:104 | source/browser.ts::updateVibrancy | source/util.ts::sendAction |  |
| caprine | INVOKE | set-theme | source/menu.ts:117 | source/browser.ts::setTheme | source/util.ts::sendAction |  |
| caprine | INVOKE | set-theme | source/menu.ts:127 | source/browser.ts::setTheme | source/util.ts::sendAction |  |
| caprine | INVOKE | set-theme | source/menu.ts:137 | source/browser.ts::setTheme | source/util.ts::sendAction |  |
| caprine | INVOKE | update-sidebar | source/menu.ts:150 | source/browser.ts::updateSidebar | source/util.ts::sendAction |  |
| caprine | INVOKE | update-sidebar | source/menu.ts:162 | source/browser.ts::updateSidebar | source/util.ts::sendAction |  |
| caprine | INVOKE | update-sidebar | source/menu.ts:172 | source/browser.ts::updateSidebar | source/util.ts::sendAction |  |
| caprine | INVOKE | update-sidebar | source/menu.ts:182 | source/browser.ts::updateSidebar | source/util.ts::sendAction |  |
| caprine | INVOKE | toggle-video-autoplay | source/menu.ts:269 | source/autoplay.ts::toggleVideoAutoplay | source/util.ts::sendAction |  |
| caprine | INVOKE | toggle-mute-notifications | source/menu.ts:290 | source/browser.ts:248 | source/util.ts::sendAction |  |
| caprine | INVOKE | reload | source/menu.ts:309 | source/browser.ts:292 | source/util.ts::sendAction |  |
| caprine | INVOKE | zoom-reset | source/menu.ts:466 | source/browser.ts::setZoom | source/util.ts::sendAction |  |
| caprine | INVOKE | zoom-in | source/menu.ts:473 | source/browser.ts::setZoom | source/util.ts::sendAction |  |
| caprine | INVOKE | zoom-out | source/menu.ts:480 | source/browser.ts::setZoom | source/util.ts::sendAction |  |
| caprine | INVOKE | set-private-mode | source/menu.ts:522 | source/browser.ts::setPrivateMode | source/util.ts::sendAction |  |
| caprine | INVOKE | set-private-mode | source/menu.ts:528 | source/browser.ts::setPrivateMode | source/util.ts::sendAction |  |
| caprine | INVOKE | toggle-message-buttons | source/menu.ts:545 | source/browser.ts:267 | source/util.ts::sendAction |  |
| caprine | INVOKE | show-chats-view | source/menu.ts:554 | source/browser.ts::selectOtherListViews | source/util.ts::sendAction |  |
| caprine | INVOKE | show-marketplace-view | source/menu.ts:560 | source/browser.ts::selectOtherListViews | source/util.ts::sendAction |  |
| caprine | INVOKE | show-requests-view | source/menu.ts:566 | source/browser.ts::selectOtherListViews | source/util.ts::sendAction |  |
| caprine | INVOKE | show-archive-view | source/menu.ts:572 | source/browser.ts::selectOtherListViews | source/util.ts::sendAction |  |
| caprine | INVOKE | mute-conversation | source/menu.ts:584 | source/browser.ts::openMuteModal | source/util.ts::sendAction |  |
| caprine | INVOKE | archive-conversation | source/menu.ts:591 | source/browser.ts::archiveSelectedConversation | source/util.ts::sendAction |  |
| caprine | INVOKE | delete-conversation | source/menu.ts:598 | source/browser.ts::deleteSelectedConversation | source/util.ts::sendAction |  |
| caprine | INVOKE | next-conversation | source/menu.ts:605 | source/browser.ts::nextConversation | source/util.ts::sendAction |  |
| caprine | INVOKE | previous-conversation | source/menu.ts:612 | source/browser.ts::previousConversation | source/util.ts::sendAction |  |
| caprine | INVOKE | find | source/menu.ts:619 | source/browser.ts:148 | source/util.ts::sendAction |  |
| caprine | INVOKE | search | source/menu.ts:626 | source/browser.ts::openSearchInConversation | source/util.ts::sendAction |  |
| caprine | INVOKE | insert-gif | source/menu.ts:633 | source/browser.ts:171 | source/util.ts::sendAction |  |
| caprine | INVOKE | insert-sticker | source/menu.ts:640 | source/browser.ts:179 | source/util.ts::sendAction |  |
| caprine | INVOKE | insert-emoji | source/menu.ts:647 | source/browser.ts:175 | source/util.ts::sendAction |  |
| caprine | INVOKE | attach-files | source/menu.ts:654 | source/browser.ts:183 | source/util.ts::sendAction |  |
| caprine | INVOKE | focus-text-input | source/menu.ts:661 | source/browser.ts:187 | source/util.ts::sendAction |  |
| caprine | INVOKE | show-preferences | source/menu.ts:765 | source/browser.ts:112 | source/util.ts::sendAction |  |
| caprine | INVOKE | show-preferences | source/menu.ts:833 | source/browser.ts:112 | source/util.ts::sendAction |  |
| caprine | INVOKE | jump-to-conversation | source/touch-bar.ts:37 | source/browser.ts::jumpToConversation | source/util.ts::sendAction |  |

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
| GET | /login/ | Facebook Messenger | loads https://www.messenger.com/login/ when useWorkChat is false | source/index.ts:313 |  |
| GET | /chat | Facebook Workplace Work Chat | loads https://work.facebook.com/chat when useWorkChat is true | source/index.ts:313 |  |
|  |  | Facebook Messenger | sets secure locale cookie on https://www.messenger.com/ | source/index.ts:245 |  |
|  |  | Facebook Messenger | injects dpr=<scaleFactor> cookie into GET requests to *://*.messenger.com/ | source/index.ts:178 |  |
|  |  | Facebook Workplace Work Chat | injects dpr=<scaleFactor> cookie into GET requests to *://*.facebook.com/ when useWorkChat is true | source/index.ts:178 |  |
|  |  | Facebook Messenger | intercepts and optionally cancels typ.php, change_read_status.php, delivery_receipts, unread_threads, and facebook.com/images/emoji.php/v9/* | source/index.ts:209 |  |
|  |  | Facebook Workplace Work Chat | intercepts and optionally cancels typ.php, change_read_status.php, delivery_receipts, and unread_threads on *.facebook.com when useWorkChat is true | source/index.ts:209 |  |
|  |  | Facebook CDN | intercepts *://*.fbcdn.net/images/emoji.php/v9/* and redirects to legacy emoji set or native PNG data URL | source/index.ts:211 | source/emoji.ts::process |
|  |  | Facebook CDN | intercepts *://static.xx.fbcdn.net/rsrc.php/* response headers and cancels call ringtone matching content-md5 when muted | source/index.ts:221 |  |
|  |  | Facebook Messenger | permits in-webview navigation to https://www.facebook.com/checkpoint for 2FA | source/index.ts:541 |  |
|  |  | Facebook Workplace Work Chat | permits in-webview navigation to work.facebook.com, work.workplace.com, and company *.facebook.com / *.workplace.com /login and /chat paths | source/index.ts:548 |  |
|  |  | Microsoft Entra ID OAuth | permits in-webview navigation to https://login.microsoftonline.com for Workplace SSO | source/index.ts:561 |  |
| GET | /favicon.ico | Facebook Messenger | fallback avatar image https://facebook.com/favicon.ico when profile picture and page icon are missing | source/browser/conversation-list.ts:92 |  |
|  |  | GitHub | autoUpdater.checkForUpdatesAndNotify() polls GitHub Releases on startup and every 4 hours | source/index.ts:72 |  |
|  |  | GitHub | opens https://github.com/sindresorhus/caprine (Website, Source Code, Donate) | source/menu.ts:677 |  |
|  |  | GitHub | opens pre-filled new GitHub issue page for sindresorhus/caprine with debugInfo() | source/menu.ts:698 |  |
|  |  | internet connectivity check (is-online) | checks internet reachability at startup via is-online library | source/ensure-online.ts:23 |  |
|  |  | GitHub | electron-builder publishes macOS release artifacts to GitHub Releases using GH_TOKEN | .github/workflows/build.yml:41 |  |
|  |  | GitHub | electron-builder publishes Windows release artifacts to GitHub Releases using GH_TOKEN | .github/workflows/build.yml:48 |  |
|  |  | GitHub | electron-builder publishes Linux release artifacts to GitHub Releases using GH_TOKEN | .github/workflows/build.yml:53 |  |
|  |  | Snap Store | electron-builder publishes Linux Snap package to stable channel using SNAPCRAFT_STORE_CREDENTIALS | .github/workflows/build.yml:53 |  |
| POST | /lefterisgar/ | Gemfury | curl uploads dist/caprine_<version>_amd64.deb to push.fury.io/lefterisgar/ | .github/workflows/build.yml:59 |  |
|  |  | Gemfury | registers https://apt.fury.io/lefterisgar/ as Debian APT repository | packages/deb/addRepo.sh:16 |  |
| GET | /sindresorhus/caprine/archive/refs/tags/v%{version}.tar.gz | GitHub | Source0 tarball URL for RPM builds | packages/rpm/caprine.spec:11 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| electron-store/config.json | JSON preferences file in Electron userData managed by electron-store with JSON Schema and startup migrations | source/config.ts:49, source/config.ts:276 | filesystem | source/config.ts::updateVibrancySetting, source/config.ts::updateSidebarSetting, source/config.ts::updateThemeSetting, source/index.ts::setNotificationsMute, source/index.ts:354, source/index.ts:358, source/index.ts:362, source/index.ts:619, source/index.ts:675, source/index.ts:679, source/index.ts:684, source/menu.ts::updateMenu, source/emoji.ts::generateSubmenu, source/spell-checker.ts::getSpellCheckerLanguages, source/tray.ts:47, source/tray.ts:56, source/util.ts::toggleTrayIcon, source/util.ts::toggleLaunchMinimized | source/config.ts::updateVibrancySetting, source/config.ts::updateSidebarSetting, source/config.ts::updateThemeSetting, source/index.ts:64, source/index.ts:68, source/index.ts::updateBadge, source/index.ts::initRequestsFiltering, source/index.ts::createMainWindow, source/index.ts:386, source/index.ts:396, source/index.ts:449, source/index.ts:459, source/index.ts:489, source/index.ts:618, source/index.ts:635, source/index.ts:667, source/index.ts:668, source/index.ts:669, source/index.ts:670, source/index.ts:671, source/index.ts:672, source/index.ts:673, source/index.ts:677, source/index.ts:681, source/index.ts:682, source/menu.ts::updateMenu, source/menu-bar-mode.ts::toggleMenuBarMode, source/menu-bar-mode.ts::setUpMenuBarMode, source/emoji.ts::process, source/emoji.ts::generateSubmenu, source/spell-checker.ts::getSpellCheckerLanguages, source/touch-bar.ts:43, source/tray.ts:28, source/tray.ts:54, source/tray.ts:74, source/util.ts::messengerDomain, source/util.ts::toggleTrayIcon, source/util.ts::toggleLaunchMinimized |
| userData/custom.css | optional user stylesheet in app.getPath('userData') | source/menu.ts:219, source/index.ts:455 | filesystem | source/menu.ts:230 | source/index.ts:456 |
| electron-session/cookies | Electron defaultSession cookies (locale set explicitly; dpr injected on GET headers; Messenger session cookies managed by remote pages) | source/index.ts:245, source/index.ts:184 | entità | source/index.ts::setUserLocale, source/index.ts::enableHiresResources | source/index.ts::enableHiresResources |
| electron-session/spell-checker | Electron defaultSession active spell checker language list | source/spell-checker.ts:61, source/spell-checker.ts:91 | entità | source/spell-checker.ts::getSpellCheckerLanguages | source/spell-checker.ts::getSpellCheckerLanguages |
| memory/notifications | in-memory Map tracking active Notification instances by numeric id across main and isolated page contexts | source/index.ts:623, source/notifications-isolated.ts:2 | entità | source/index.ts:641, source/index.ts:646, source/index.ts:653, source/index.ts:658, source/notifications-isolated.ts:58, source/notifications-isolated.ts:19, source/notifications-isolated.ts:35 | source/notifications-isolated.ts:8, source/notifications-isolated.ts:25 |
| memory/emoji-cache | in-memory cache of emoji menu NativeImages and memoized native-rendered emoji data URLs | source/emoji.ts:239, source/emoji.ts:264 | entità | source/emoji.ts::getEmojiIcon, source/emoji.ts::renderEmoji | source/emoji.ts::getEmojiIcon, source/emoji.ts::renderEmoji |
| static/icons-and-emojis | bundled PNG icon and emoji image files read from static/ at runtime | source/constants.ts:4, source/tray.ts:161, source/emoji.ts:291 | filesystem |  | source/constants.ts::caprineIconPath, source/tray.ts::getIconPath, source/emoji.ts::getEmojiIcon |
| system/apt-sources-list | Debian APT source file /etc/apt/sources.list.d/caprine.list written by packages/deb/addRepo.sh | packages/deb/addRepo.sh:15 | filesystem | packages/deb/addRepo.sh:66 | packages/deb/addRepo.sh:71 |

## 13. Configuration

| kind | declared_in | key | value | reads |
| --- | --- | --- | --- | --- |
| electron-store key | source/config.ts:50 | theme | system | source/config.ts:255, source/index.ts:669, source/menu.ts:114, source/menu.ts:124, source/menu.ts:134 |
| electron-store key | source/config.ts:55 | privateMode | no | source/index.ts:670, source/menu.ts:502, source/menu.ts:505, source/menu.ts:521, source/menu.ts:527, source/touch-bar.ts:43 |
| electron-store key | source/config.ts:59 | showPrivateModePrompt | yes | source/menu.ts:505 |
| electron-store key | source/config.ts:63 | vibrancy | none | source/config.ts:224, source/index.ts:671, source/menu.ts:81, source/menu.ts:91, source/menu.ts:101 |
| electron-store key | source/config.ts:70 | zoomFactor | 1 | source/index.ts:673 |
| electron-store key | source/config.ts:74 | lastWindowState |  | source/index.ts:262, source/index.ts:353, source/index.ts:463, source/index.ts:618, source/tray.ts:28 |
| electron-store key | source/config.ts:101 | menuBarMode | no | source/menu-bar-mode.ts:14, source/menu.ts:335, source/menu.ts:337 |
| electron-store key | source/config.ts:105 | showDockIcon | yes | source/index.ts:396, source/tray.ts:54, source/tray.ts:74 |
| electron-store key | source/config.ts:109 | showTrayIcon | yes | source/menu-bar-mode.ts:43, source/menu.ts:430, source/util.ts:64, source/util.ts:79 |
| electron-store key | source/config.ts:113 | alwaysOnTop | no | source/index.ts:279, source/menu.ts:346, source/menu.ts:348, source/menu.ts:364, source/menu.ts:370 |
| electron-store key | source/config.ts:117 | showAlwaysOnTopPrompt | yes | source/menu.ts:348 |
| electron-store key | source/config.ts:121 | bounceDockOnMessage | no | source/index.ts:116, source/menu.ts:254, source/menu.ts:256 |
| electron-store key | source/config.ts:125 | showUnreadBadge | yes | source/index.ts:109, source/index.ts:125, source/index.ts:137, source/menu.ts:306, source/menu.ts:308 |
| electron-store key | source/config.ts:129 | showMessageButtons | yes | source/index.ts:489, source/index.ts:668, source/menu.ts:542, source/menu.ts:544 |
| electron-store key | source/config.ts:133 | launchMinimized | no | source/index.ts:459, source/menu.ts:429, source/menu.ts:439, source/util.ts:75, source/util.ts:78 |
| electron-store key | source/config.ts:137 | flashWindowOnMessage | yes | source/index.ts:129, source/index.ts:346, source/menu.ts:420 |
| electron-store key | source/config.ts:141 | notificationMessagePreview | yes | source/index.ts:635, source/menu.ts:277 |
| electron-store key (chatSeen, typingIndicator, deliveryReceipt) | source/config.ts:145 | block |  | source/index.ts:213, source/index.ts:215, source/index.ts:217, source/menu.ts:192, source/menu.ts:200, source/menu.ts:208 |
| electron-store key | source/config.ts:164 | emojiStyle | facebook-3-0 | source/emoji.ts:306, source/emoji.ts:353, source/emoji.ts:355, source/index.ts:682 |
| electron-store key | source/config.ts:169 | useWorkChat | no | source/index.ts:265, source/index.ts:449, source/index.ts:667, source/menu.ts:52, source/menu.ts:62, source/util.ts:52 |
| electron-store key | source/config.ts:173 | sidebar | default | source/config.ts:242, source/index.ts:672, source/menu.ts:147, source/menu.ts:157, source/menu.ts:161, source/menu.ts:169, source/menu.ts:179 |
| electron-store key | source/config.ts:178 | autoHideMenuBar | no | source/index.ts:285, source/menu.ts:392 |
| electron-store key | source/config.ts:182 | autoUpdate | yes | source/index.ts:68, source/menu.ts:410, source/menu.ts:412 |
| electron-store key | source/config.ts:186 | notificationsMuted | no | source/index.ts:386, source/menu.ts:288 |
| electron-store key | source/config.ts:190 | callRingtoneMuted | no | source/index.ts:224, source/menu.ts:296, source/menu.ts:298 |
| electron-store key | source/config.ts:194 | hardwareAcceleration | yes | source/index.ts:64, source/menu.ts:324, source/menu.ts:326 |
| electron-store key | source/config.ts:198 | quitOnWindowClose | no | source/index.ts:316, source/menu-bar-mode.ts:43, source/menu.ts:447, source/menu.ts:449 |
| electron-store key | source/config.ts:202 | keepMeSignedIn | yes | source/index.ts:677 |
| electron-store key | source/config.ts:206 | autoplayVideos | yes | source/index.ts:681, source/menu.ts:266, source/menu.ts:268 |
| electron-store key | source/config.ts:210 | isSpellCheckerEnabled | yes | source/index.ts:290, source/menu.ts:315, source/menu.ts:317, source/menu.ts:669 |
| electron-store key | source/config.ts:214 | spellCheckerLanguages |  | source/spell-checker.ts:63 |
| environment key read inside patched electron-is-dev dependency | patches/electron-debug++electron-is-dev+1.2.0.patch:12, patches/electron-util++electron-is-dev+1.2.0.patch:12 | ELECTRON_IS_DEV |  | patches/electron-debug++electron-is-dev+1.2.0.patch:13, patches/electron-util++electron-is-dev+1.2.0.patch:13 |
| CI release secret for macOS code signing | .github/workflows/build.yml:43 | CSC_LINK |  | .github/workflows/build.yml:41 |
| CI release secret for macOS code signing | .github/workflows/build.yml:44 | CSC_KEY_PASSWORD |  | .github/workflows/build.yml:41 |
| CI release secret for GitHub Releases publishing | .github/workflows/build.yml:45, .github/workflows/build.yml:50, .github/workflows/build.yml:56 | GH_TOKEN |  | .github/workflows/build.yml:41, .github/workflows/build.yml:48, .github/workflows/build.yml:53 |
| CI release secret for Snap Store publishing | .github/workflows/build.yml:55 | SNAPCRAFT_STORE_CREDENTIALS |  | .github/workflows/build.yml:53 |
| GitHub Actions secret interpolated into Gemfury curl upload URL | .github/workflows/build.yml:59 | gemfury_token |  | .github/workflows/build.yml:59 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | also_in | needs | in_daodan | from_docs | shell | configured_in | before | port | surface | note | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | caprine |  |  | . | npm, ci | ci | dichiarato | .github/workflows/tests.yml:21 | run: npm ci | Installs locked npm dependencies in CI and runs the postinstall hook. | .github/workflows/tests.yml:34, .github/workflows/tests.yml:48, .github/workflows/tests.yml:62, .github/workflows/build.yml:26 | `{"files": [{"name": "package-lock.json", "at": ".github/workflows/tests.yml:19"}], "tools": [{"name": "node 20", "at": ".github/workflows/tests.yml:18"}]}` | not measured |  |  |  |  |  |  |  |  |
| prepares | caprine |  | packages/rpm/caprine.spec | . | npm, install, --silent, --no-progress | project | dichiarato | packages/rpm/caprine.spec:25 | npm install --silent --no-progress | Installs npm dependencies during the RPM package build. |  | `{"tools": [{"name": "nodejs >= 20.0.0", "at": "packages/rpm/caprine.spec:16"}, {"name": "npm", "at": "packages/rpm/caprine.spec:15"}]}` | not measured |  |  |  |  |  |  |  |  |
| prepares | caprine |  |  | . | npm, install | project | dichiarato | readme.md:386 | npm install && npm start | Installs npm dependencies locally and runs the postinstall hook. |  | `{"tools": [{"name": "node >=16", "at": "package.json:15"}]}` | not measured | yes |  |  |  |  |  |  |  |
| prepares | caprine |  |  | . | patch-package, &&, electron-builder, install-app-deps | project | dichiarato | package.json:18 | "postinstall": "patch-package && electron-builder install-app-deps" | Applies patches under patches/ to electron-is-dev and installs native Electron app dependencies after npm install or npm ci. |  | `{"files": [{"name": "patches/electron-debug++electron-is-dev+1.2.0.patch", "at": "patches/electron-debug++electron-is-dev+1.2.0.patch:1"}, {"name": "patches/electron-util++electron-is-dev+1.2.0.patch", "at": "patches/electron-util++electron-is-dev+1.2.0.patch:1"}]}` | not measured |  | yes |  |  |  |  |  |  |
| builds | caprine |  |  | . | npm, run, test:tsc | ci | dichiarato | .github/workflows/tests.yml:35 | npm run test:tsc | Compiles TypeScript sources in CI to verify type-checking and compilation into dist-js. |  | `{"tools": [{"name": "node 20", "at": ".github/workflows/tests.yml:30"}]}` | not measured |  |  | tsconfig.json:1 | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/tests.yml:34"}]` |  |  |  |  |
| builds | caprine |  |  | . | npm, run, build | ci | dichiarato | .github/workflows/build.yml:28 | run: npm run build | Compiles TypeScript sources into dist-js in the release workflow prior to packaging. |  | `{"tools": [{"name": "node 20", "at": ".github/workflows/build.yml:23"}]}` | not measured |  |  | tsconfig.json:1 | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/build.yml:26"}]` |  |  |  |  |
| builds | caprine |  |  | . | tsc | project | dichiarato | package.json:25 | "build": "tsc" | Compiles TypeScript files from source/ into dist-js/. |  |  | not measured |  |  | tsconfig.json:1 |  |  |  |  |  |
| builds | caprine |  |  | . | npm, run, build | project | dichiarato | package.json:22 | "test:tsc": "npm run build" | Alias script test:tsc invoking the TypeScript build. |  |  | not measured |  |  | tsconfig.json:1 |  |  |  |  |  |
| builds | caprine |  | packages/rpm/caprine.spec | . | node_modules/.bin/tsc | project | dichiarato | packages/rpm/caprine.spec:26 | node_modules/.bin/tsc | Compiles TypeScript during the RPM %build stage. |  |  | not measured |  |  | tsconfig.json:1 | `[{"root": ".", "argv": ["npm", "install", "--silent", "--no-progress"], "declared_in": "packages/rpm/caprine.spec:25"}]` |  |  |  |  |
| builds | caprine |  |  | . | electron-builder, --mac | project | dichiarato | package.json:27 | "dist:mac": "electron-builder --mac" | Packages Caprine as macOS x64 and arm64 DMG/ZIP bundles. |  |  | not measured |  |  | package.json:118 | `[{"root": ".", "argv": ["tsc"], "declared_in": "package.json:25"}]` |  |  |  |  |
| builds | caprine |  |  | . | npm, run, dist:mac | ci | dichiarato | .github/workflows/build.yml:41 | run: npm run dist:mac | Packages, signs, and publishes macOS release artifacts to GitHub Releases in CI. |  | `{"env": [{"name": "CSC_LINK", "at": ".github/workflows/build.yml:43"}, {"name": "CSC_KEY_PASSWORD", "at": ".github/workflows/build.yml:44"}, {"name": "GH_TOKEN", "at": ".github/workflows/build.yml:45"}], "tools": [{"name": "node 20", "at": ".github/workflows/build.yml:23"}]}` | not measured |  |  | package.json:118 | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/build.yml:26"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/build.yml:28"}]` |  |  |  |  |
| builds | caprine |  |  | . | electron-builder, --win | project | dichiarato | package.json:28 | "dist:win": "electron-builder --win" | Packages Caprine as a Windows NSIS installer. |  |  | not measured |  |  | package.json:179 | `[{"root": ".", "argv": ["tsc"], "declared_in": "package.json:25"}]` |  |  |  |  |
| builds | caprine |  |  | . | npm, run, dist:win | ci | dichiarato | .github/workflows/build.yml:48 | run: npm run dist:win | Packages and publishes Windows release artifacts to GitHub Releases in CI. |  | `{"env": [{"name": "GH_TOKEN", "at": ".github/workflows/build.yml:50"}], "tools": [{"name": "node 20", "at": ".github/workflows/build.yml:23"}]}` | not measured |  |  | package.json:179 | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/build.yml:26"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/build.yml:28"}]` |  |  |  |  |
| builds | caprine |  |  | . | electron-builder, --linux | project | dichiarato | package.json:26 | "dist:linux": "electron-builder --linux" | Packages Caprine for Linux as AppImage, Debian .deb, and Snap. |  |  | not measured |  |  | package.json:151 | `[{"root": ".", "argv": ["tsc"], "declared_in": "package.json:25"}]` |  |  |  |  |
| builds | caprine |  |  | . | npm, run, dist:linux | ci | dichiarato | .github/workflows/build.yml:53 | run: npm run dist:linux | Packages Linux AppImage, .deb, and Snap artifacts and publishes them to GitHub Releases and Snap Store in CI. |  | `{"env": [{"name": "SNAPCRAFT_STORE_CREDENTIALS", "at": ".github/workflows/build.yml:55"}, {"name": "GH_TOKEN", "at": ".github/workflows/build.yml:56"}], "tools": [{"name": "node 20", "at": ".github/workflows/build.yml:23"}, {"name": "snapcraft", "at": ".github/workflows/build.yml:37"}]}` | not measured |  |  | package.json:151 | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/build.yml:26"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/build.yml:28"}]` |  |  |  |  |
| builds | caprine |  | packages/rpm/caprine.spec | . | node_modules/.bin/electron-builder, --linux, dir | project | dichiarato | packages/rpm/caprine.spec:27 | node_modules/.bin/electron-builder --linux dir | Builds the unpacked Linux application directory packaged into the RPM. |  |  | not measured |  |  |  | `[{"root": ".", "argv": ["npm", "install", "--silent", "--no-progress"], "declared_in": "packages/rpm/caprine.spec:25"}, {"root": ".", "argv": ["node_modules/.bin/tsc"], "declared_in": "packages/rpm/caprine.spec:26"}]` |  |  |  |  |
| starts | caprine | Desktop shell |  | . | tsc, &&, electron, . | project | dichiarato | package.json:24 | "start": "tsc && electron ." | Compiles TypeScript and launches the Caprine Electron desktop application. |  |  | not measured |  | yes |  | `[{"root": ".", "argv": ["npm", "install"], "declared_in": "readme.md:386"}]` |  | webview | Desktop Electron app listening on no network port; requires an active internet connection (checked by source/ensure-online.ts) and a display server. |  |
| starts | caprine | Messenger webview | package.json | . | electron, . | project | dichiarato | package.json:24 | "start": "tsc && electron ." | Launches Electron directly on the compiled dist-js entry and opens the remote Messenger or Work Chat webview. |  |  | not measured |  |  |  | `[{"root": ".", "argv": ["npm", "install"], "declared_in": "readme.md:386"}, {"root": ".", "argv": ["tsc"], "declared_in": "package.json:25"}]` |  | webview | Listens on no local HTTP port; loads https://www.messenger.com/login/ or https://work.facebook.com/chat. |  |
| starts |  | Messenger webview |  | . | npm, start | project | dichiarato | readme.md:386 | npm install && npm start | Starts the whole Caprine Electron desktop client (main shell and Messenger webview together). |  |  | not measured | yes |  |  | `[{"root": ".", "argv": ["npm", "install"], "declared_in": "readme.md:386"}]` |  | webview | Single-module desktop client listening on no local port; requires internet access to reach messenger.com or work.facebook.com. | yes |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | before | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | caprine | Desktop shell | . | electron, --inspect=5858, . | proposal | proposto | Starts Caprine with the Node.js V8 inspector attached to the Electron main process on port 5858. | No debug script or launch configuration is declared; Electron runs Node.js in its main process and supports the standard --inspect flag ahead of the declared electron . start, while electron-debug already enables renderer DevTools. | webview | `[{"root": ".", "argv": ["npm", "install"], "declared_in": "readme.md:386"}, {"root": ".", "argv": ["tsc"], "declared_in": "package.json:25"}]` | package.json:24, package.json:56, source/index.ts:41 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ELECTRON_IS_DEV | Overrides electron-is-dev detection (1 for dev, 0 for prod); defaults to !app.isPackaged when unset. | no | caprine | starts, debug | patches/electron-debug++electron-is-dev+1.2.0.patch:12, patches/electron-util++electron-is-dev+1.2.0.patch:12 | no | forcing development mode (Debug menu, dev-gated preferences, and disabling auto-updater) |  |  |
| CSC_LINK | Apple code-signing certificate (base64 or URL) consumed by electron-builder during macOS release builds. | yes |  | release | .github/workflows/build.yml:43 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/build.yml:43", "how": "secret"}]` |
| CSC_KEY_PASSWORD | Password unlocking the macOS code-signing certificate in CSC_LINK during release builds. | yes |  | release | .github/workflows/build.yml:44 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/build.yml:44", "how": "secret"}]` |
| GH_TOKEN | GitHub token (from secrets.GITHUB_TOKEN) used by electron-builder to publish release artifacts to GitHub Releases. | yes |  | release | .github/workflows/build.yml:45, .github/workflows/build.yml:50, .github/workflows/build.yml:56 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/build.yml:45", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build.yml:50", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build.yml:56", "how": "secret"}]` |
| SNAPCRAFT_STORE_CREDENTIALS | Snapcraft Store credentials (from secrets.snapcraft_token) used by electron-builder to publish Linux Snaps. | yes |  | release | .github/workflows/build.yml:55 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/build.yml:55", "how": "secret"}]` |
| gemfury_token | GitHub Actions secret token interpolated into the curl upload URL for Gemfury Debian package publishing. | yes |  | release | .github/workflows/build.yml:59 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/build.yml:59", "how": "secret"}]` |

## 17. Logins

| unit | interface | method | has | what | external | at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Messenger webview | form | https://www.messenger.com/login/ | External Facebook Messenger sign-in form on messenger.com/login/ (with optional 2FA checkpoint at facebook.com/checkpoint). | Facebook Messenger | source/index.ts:267 | `{"from": "external", "env": []}` | Conversation navigation and actions, Touch Bar and Dock conversation switching, Voice and video call launch, Desktop notification delivery and inline reply, Unread badge, Dock bounce, and tray updates, Account sign-out |
|  | Messenger webview | form | https://work.facebook.com/chat | External Workplace Work Chat sign-in on work.facebook.com or a company subdomain of facebook.com/workplace.com when useWorkChat is enabled. | Facebook Workplace Work Chat | source/index.ts:266 | `{"from": "external", "env": []}` | Messenger and Work Chat mode switch, Conversation navigation and actions, Desktop notification delivery and inline reply, Account sign-out |
|  | Messenger webview | external provider | login.microsoftonline.com | Enterprise Microsoft Entra ID SSO redirect permitted inside the webview for Workplace Work Chat organizations. | Microsoft Entra ID OAuth | source/index.ts:561 | `{"from": "external", "env": []}` | Messenger and Work Chat sign-in |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| media/ folder, readme.md, license, and static/readme.md are excluded from runtime nodes | documentation and binary media assets (media/ is explicitly excluded from electron-builder in package.json:112) |
| Remote Facebook Messenger and Workplace Work Chat page code is outside this repository | Caprine loads live remote web applications at runtime and interacts with them via CSS and fragile DOM selectors in source/browser/selectors.ts |
| macOS Do Not Disturb sound toggling via update-dnd-mode IPC is never triggered | source/index.ts:471 notes TODO: 'update-dnd-mode' is not called, and source/browser.ts:427 updateDoNotDisturb() is commented out |
| OS theme change signal in source/index.ts:305 uses raw webContents.send('set-theme') while renderer listens with electron-better-ipc | electron-better-ipc namespaces channel names internally, so static inspection shows a transport mismatch versus menu-triggered sendAction('set-theme') |
| source/notifications-isolated.ts:80 assigns lowercase window.notification instead of window.Notification | the isolated page shim may not intercept Messenger's standard window.Notification constructor; sidebar MutationObserver in source/browser/conversation-list.ts:252 sends notifications directly |
| Connectivity check endpoints in source/ensure-online.ts:23 are defined inside the is-online npm library | no remote probe URL is written in Caprine's own source files |
| Homebrew, Arch Linux, Flathub Flatpak, Fedora Copr RPM build execution, and Chocolatey packaging live outside the repository | readme.md documents those community/external channels, while only packages/rpm/caprine.spec and packages/deb/addRepo.sh are tracked here |

### Of the graph

| what | class |
| --- | --- |
| Caprine exposes no HTTP server routes or local HTML pages: all routes in this graph are Electron bidirectional IPC channels (method INVOKE) between main and renderer processes | ipc_instead_of_http |
| Main-to-renderer IPC actions are dispatched through helper wrappers sendAction (source/util.ts:17) and sendBackgroundAction (source/util.ts:27) instead of direct ipcMain.callRenderer calls | indirect_call |
| Three IPC handlers have no caller in the repository: update-dnd-mode (source/index.ts:472, marked TODO), get-config-emojiStyle (source/index.ts:682), and set-config-emojiStyle (source/index.ts:683); toggle-sounds (source/browser.ts:246) is only called from inside uncalled update-dnd-mode | no_caller_in_repository |
| source/index.ts:305 calls raw Electron win.webContents.send('set-theme') while source/browser.ts:460 registers electron-better-ipc ipc.answerMain('set-theme', setTheme); similarly source/index.ts:400 uses raw ipc.once('conversations') alongside electron-better-ipc ipc.answerRenderer('conversations') in source/index.ts:406 and source/touch-bar.ts:42 | ipc_transport_mismatch |
| Two macOS modules simultaneously register ipc.answerRenderer('conversations', ...) (source/index.ts:406 for Dock menu and source/touch-bar.ts:42 for Touch Bar), where electron-better-ipc answerRenderer replaces or races depending on load order | note |
| source/notifications-isolated.ts:80 assigns lowercase window.notification rather than window.Notification, and communicates with source/browser.ts:865 via untyped window.postMessage('*') | indirect_call |
| source/browser.ts:825-826 reads keepMeSignedIn from config and writes the same value back instead of keepMeSignedInCheckbox.checked | note |
| Several menu preferences (Privacy blockers, Autoplay Videos, notification message preview, Mute Notifications, Show Unread Badge, Flash Window on Message) are gated behind is.development in source/menu.ts and source/index.ts:385 | feature_gate |
| Remote Messenger and Work Chat DOM elements targeted by source/browser.ts, source/browser/selectors.ts, source/browser/conversation-list.ts, source/autoplay.ts, source/browser-call.ts, and css/*.css live on external Meta servers outside this repository | remote_dom_dependency |
| No automated unit, integration, or UI test files exist; package.json:23 test script runs tsc, xo, and stylelint only | no_tests |
| npm-check-updates is declared in runtime dependencies (package.json:47) but never imported in source/ | unused_dependency |
| Connectivity check URLs (is-online in source/ensure-online.ts:23), autoUpdater GitHub API endpoints (source/index.ts:72), and openNewGitHubIssue URL construction (source/menu.ts:698) live inside third-party npm packages | address_in_library |
| Observing authenticated Messenger or Work Chat UI flows requires live Facebook Messenger, Workplace, or Microsoft Entra ID credentials | needs_live_service |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| caprine | caprine has no unit or integration test suite | package.json:23 npm test runs only npm run test:tsc && npm run lint (tsc, xo, and stylelint), and .github/workflows/tests.yml adds only rpmlint | no_tests |
| caprine | Desktop shell and Messenger webview have no automated UI or E2E tests | no Playwright, Spectron, WebdriverIO, or Electron UI test harness exists in the repository | no_ui_tests |
| caprine | no seeded, fixture, or registrable local test account exists for Messenger or Work Chat | authentication is hosted entirely by external Facebook Messenger, Workplace, and Microsoft Entra ID services | no_test_account |
| caprine | exploring past the sign-in screen and publishing releases require external accounts and credentials | interactive chat flows require a real Facebook Messenger or Workplace account, and release jobs require GitHub, Apple code-signing, Snap Store, and Gemfury secrets | external_account_required |
| caprine | npm test (package.json:23), npm run lint (package.json:21), npm run lint:xo / xo (package.json:19, .github/workflows/tests.yml:49), npm run lint:stylelint / stylelint "css/**/*.css" (package.json:20, .github/workflows/tests.yml:63), EyeCantCU/rpmlint-action (.github/workflows/tests.yml:69), npm run release / np --no-publish (package.json:29, readme.md:396), Gemfury curl upload (.github/workflows/build.yml:59), husky pre-push hook (package.json:191), and packages/deb/addRepo.sh end-user APT installer | linting, release publishing, git hooks, and end-user package installation scripts are none of the five command kinds | other_kind |
| caprine | how packages/rpm/caprine.spec is invoked with rpmbuild or mock | CI only runs rpmlint on packages/rpm/caprine.spec (.github/workflows/tests.yml:69); no workflow or script in the repository invokes rpmbuild | not_established |
| caprine | Homebrew, Arch Linux Community, Flathub Flatpak, Fedora Copr RPM build jobs, and Chocolatey packaging definitions | readme.md documents those third-party distribution channels, whose build recipes are maintained outside this repository | outside_repository |
