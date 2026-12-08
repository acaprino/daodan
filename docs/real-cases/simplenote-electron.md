# Simplenote (`simplenote-electron`)

Written by `python tests/references/case_pages.py` from the references in `examples/simplenote-electron/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/Automattic/simplenote-electron |
| commit | a9cb2cc812488928adf09e442e49f5f6f0181961 |
| licence | GPL-2.0 |
| why | Cross-platform Electron desktop and web note-taking client (React, Redux, TypeScript, Monaco editor) sharing one renderer bundle across Electron and a WordPress VIP Express server, synchronized in real time via Simperium. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 51 |
| flows | 24 |
| flow steps | 146 |
| modules | 3 |
| entry points | 81 |
| routes joined to callers | 25 |
| external calls | 19 |
| stores | 13 |
| declared commands | 40 |
| proposed commands | 1 |
| environment variables | 29 |
| of which secret | 7 |
| logins | 4 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Simplenote | altro |  |  |  | Cross-platform Electron desktop and web note-taking client sharing one React/Redux/TypeScript renderer, a WordPress VIP static web host, and multi-platform release automation. | . | `[{"at": "package.json:2", "has": "\"name\": \"simplenote\""}, {"at": "README.md:5", "has": "Simplenote"}]` |  |  |  |  |  |  |
| Electron desktop shell | applicazione |  | Simplenote | Desktop computer | Electron main process and preload bridge hosting the renderer window, native OS menus, custom simplenote:// protocol links, auto-updater, Evernote importer, and file logging. | desktop | `[{"at": "package.json:10", "has": "\"main\": \"desktop/index.js\""}, {"at": "desktop/app.js:75", "has": "new BrowserWindow"}]` |  |  |  |  |  |  |
| Simplenote renderer | applicazione |  | Simplenote | Desktop computer, Browser | Shared React, Redux, and TypeScript single-page application bundled by webpack and loaded both inside the Electron BrowserWindow and in web browsers. | lib, scss | `[{"at": "webpack.config.js:50", "has": "entry: ['./boot']"}, {"at": "lib/boot.ts:206", "has": "run(storedToken, storedUsername)"}]` |  |  |  |  |  |  |
| VIP web server | servizio o API |  | Simplenote | WordPress VIP | Minimal Express server wrapped with @automattic/vip-go that serves the compiled webpack dist/ bundle on WordPress VIP. | vip | `[{"at": "vip/webapp/index.js:7", "has": "app.use(express.static('dist'))"}, {"at": "vip/webapp/index.js:9", "has": "server(app, { PORT: port }).listen()"}]` | GET /* |  |  |  |  |  |
| Local browser storage | database |  | Simplenote | Desktop computer, Browser | Client-side persistence across IndexedDB (simplenote_v2 state and revisions stores), localStorage, sessionStorage, and browser cookies. | lib/state/persistence.ts, lib/state/index.ts, lib/boot.ts, lib/utils/note-scroll-position.ts | `[{"at": "lib/state/persistence.ts:14", "has": "indexedDB.open('simplenote_v2'"}, {"at": "lib/state/index.ts:70", "has": "persistState('settings'"}]` |  |  |  |  |  |  |
| Build, CI and release automation | altro |  | Simplenote |  | Build, test, lint, Buildkite CI, Fastlane and Azure code signing, Apple notarization, electron-builder packaging, and WordPress VIP web deployment automation. | .buildkite, .github, .githooks, bin, fastlane, scripts, resources, Makefile, webpack.config.js, babel.config.js, tsconfig.json, jest.config.js, setup-tests.js, eslint.config.mjs, electron-builder.json, electron-builder-appx.json, after_sign_hook.js, docker-compose.yml, Gemfile, .vscode | `[{"at": ".buildkite/pipeline.yml:7", "has": "steps:"}, {"at": "Makefile:85", "has": "build:"}]` |  |  |  |  |  |  |
| Main window and IPC bridge | servizio o API |  | Electron desktop shell |  | Single-instance Electron BrowserWindow lifecycle, simplenote:// deep-link dispatcher, cookie cleaner, and context-isolated window.electron IPC bridge. | desktop/index.js, desktop/app.js, desktop/preload.js, desktop/env.js, desktop/config, desktop/detect, desktop/app-quit | `[{"at": "desktop/preload.js:66", "has": "contextBridge.exposeInMainWorld('electron'"}, {"at": "desktop/app.js:249", "has": "setAsDefaultProtocolClient('simplenote')"}]` |  |  |  |  |  |  |
| Native menus | schermata |  | Electron desktop shell | Desktop computer | Desktop application menu bar and editor right-click context menu that dispatch appCommand and editorCommand IPC messages and invoke Help actions. | desktop/menus, desktop/context-menu | `[{"at": "desktop/menus/index.js:10", "has": "function createMenuTemplate"}, {"at": "desktop/context-menu/index.js:11", "has": "webContents.on('context-menu'"}]` |  |  |  |  |  |  |
| Desktop updater | funzionalità |  | Electron desktop shell |  | Background and manual update checker using electron-updater on macOS, Windows, and AppImage, and GitHub Releases polling on other Linux builds. | desktop/updater, desktop/config-updater.json | `[{"at": "desktop/updater/index.js:13", "has": "platform.isOSX() \|\| platform.isWindows() \|\| process.env.APPIMAGE"}, {"at": "desktop/updater/manual-updater/index.js:41", "has": "fetch(this.apiUrl, options)"}]` |  |  |  |  |  |  |
| Evernote ENEX importer | funzionalità |  | Electron desktop shell |  | Main-process streaming SAX and JSDOM converter that reads .enex files from disk and streams Markdown notes to the renderer on noteImportChannel. | desktop/evernote-import | `[{"at": "desktop/evernote-import/index.js:18", "has": "const importNotes = (filePath, mainWindow)"}, {"at": "desktop/evernote-import/index.js:87", "has": "fs.createReadStream(filePath).pipe(saxStream)"}]` |  |  |  |  |  |  |
| Desktop logger | funzionalità |  | Electron desktop shell |  | Winston rotating file logger for the main process and ZIP archive exporter invoked by Get Application Logs. | desktop/logger | `[{"at": "desktop/logger/index.js:65", "has": "'simplenote-main.log'"}, {"at": "desktop/logger/zip-logs.js:46", "has": "module.exports = function (window)"}]` |  |  |  |  |  |  |
| Desktop log files | filesystem |  | Electron desktop shell |  | Rotating simplenote-main.log under Electron appData/logs and zipped log archives saved to the user's Desktop. | desktop/logger/index.js, desktop/logger/zip-logs.js, desktop/logger/archiver.js | `[{"at": "desktop/logger/index.js:62", "has": "const logPath = path.join"}, {"at": "desktop/logger/archiver.js:38", "has": "fs.createWriteStream(dst)"}]` |  |  |  |  |  |  |
| Window state file | filesystem |  | Electron desktop shell |  | Desktop window size and coordinates persisted on disk across launches by electron-window-state. | desktop/app.js | `[{"at": "desktop/app.js:70", "has": "const mainWindowState = windowStateKeeper"}, {"at": "desktop/app.js:164", "has": "mainWindowState.manage(mainWindow)"}]` |  |  |  |  |  |  |
| Log in | schermata |  | Simplenote renderer | Desktop computer, Browser | Unauthenticated entry screen offering email login codes, email and password login, account sign-up, WordPress.com OAuth on Electron, deep-link token login, and App Engine cookie handoff. | lib/boot.ts, lib/boot-without-auth.tsx, lib/auth, lib/logging-out.tsx, lib/alternate-login-prompt, lib/utils/validate-password, lib/utils/crypto-random-string.ts, lib/index.ejs | `[{"at": "lib/auth/index.tsx:35", "has": "export class Auth extends Component"}, {"at": "lib/boot-without-auth.tsx:278", "has": "export const boot ="}]` |  |  |  |  |  |  |
| Notes workspace | schermata |  | Simplenote renderer | Desktop computer, Browser | Main authenticated workspace combining the navigation drawer, tag list, search bar, virtualized note list, Monaco/Markdown editor, note info panel, and note actions popover. | lib/boot-with-auth.tsx, lib/app.tsx, lib/app-layout, lib/app-root.ts, lib/menu-bar, lib/navigation-bar, lib/search-field, lib/search-results-bar, lib/note-list, lib/note-toolbar, lib/note-editor, lib/note-detail, lib/note-content-editor.tsx, lib/markdown-decorations.ts, lib/slash-commands.ts, lib/note-info, lib/note-actions, lib/tag-field, lib/tag-input, lib/tag-list, lib/tag-suggestions, lib/tag-email-tooltip, lib/connection-status, lib/components, lib/controls, lib/icons, lib/icon-button, lib/error-boundary | `[{"at": "lib/app.tsx:65", "has": "class AppComponent extends Component"}, {"at": "lib/app-layout/index.tsx:51", "has": "export class AppLayout extends Component"}]` |  |  |  |  |  |  |
| History | schermata |  | Simplenote renderer | Desktop computer, Browser | Note revision history viewer with timeline slider, Markdown preview or source view, deleted-tag restoration option, and restore action. | lib/note-revisions, lib/revision-selector | `[{"at": "lib/note-revisions/index.tsx:172", "has": "export class NoteRevisions extends Component"}, {"at": "lib/revision-selector/index.tsx:34", "has": "export class RevisionSelector extends Component"}]` |  |  |  |  |  |  |
| Settings | schermata |  | Simplenote renderer | Desktop computer, Browser | Modal dialog host for Account, Display, and Tools settings, email verification review, unsynchronized-change confirmations, keyboard shortcuts, and About. | lib/dialog-renderer, lib/dialog, lib/dialogs/settings, lib/dialogs/about, lib/dialogs/beta-warning, lib/dialogs/keybindings, lib/dialogs/button-group, lib/dialogs/radio-settings-group.tsx, lib/dialogs/settings-group.tsx, lib/dialogs/toggle-settings-group.tsx, lib/dialogs/logout-confirmation, lib/dialogs/close-window-confirmation, lib/dialogs/trash-tag-confirmation, lib/dialogs/unsynchronized, lib/email-verification | `[{"at": "lib/dialogs/settings/index.tsx:21", "has": "export const SettingsDialog"}, {"at": "lib/dialog-renderer/index.tsx:35", "has": "export class DialogRenderer extends Component"}]` |  |  |  |  |  |  |
| Collaborate | schermata |  | Simplenote renderer | Desktop computer, Browser | Note collaboration dialog for adding or removing collaborator email tags and rendering their Gravatar avatars. | lib/dialogs/share | `[{"at": "lib/dialogs/share/index.tsx:29", "has": "export class ShareDialog extends Component"}, {"at": "lib/dialogs/share/index.tsx:66", "has": "secure.gravatar.com/avatar"}]` |  |  |  |  |  |  |
| Import Notes | schermata |  | Simplenote renderer | Desktop computer, Browser | Note import dialog and format-specific importers for Simplenote JSON/ZIP archives, plain text/Markdown files, and Evernote .enex exports on Electron. | lib/dialogs/import, lib/utils/import | `[{"at": "lib/dialogs/import/index.tsx:17", "has": "class ImportDialog extends Component"}, {"at": "lib/dialogs/import/importers.ts:23", "has": "export const importers"}]` |  |  |  |  |  |  |
| Note export | funzionalità |  | Simplenote renderer |  | Client-side exporter that converts active and trashed notes to plain text and source/notes.json inside notes.zip and downloads it via file-saver. | lib/utils/export | `[{"at": "lib/utils/export/index.ts:11", "has": "const exportZipArchive"}, {"at": "lib/utils/export/index.ts:21", "has": "saveAs(blob, filename)"}]` |  |  |  |  |  |  |
| Redux store and search | funzionalità |  | Simplenote renderer |  | Central Redux store, reducers, in-memory full-text and tag search index, browser theme and resize listeners, and renderer-side Electron IPC middleware. | lib/state/index.ts, lib/state/actions.ts, lib/state/action-types.ts, lib/state/selectors.ts, lib/state/data, lib/state/settings, lib/state/ui, lib/state/browser, lib/state/electron, lib/search, lib/types.ts, lib/types, lib/global.d.ts, lib/utils | `[{"at": "lib/state/index.ts:53", "has": "export const makeStore ="}, {"at": "lib/search/index.ts:63", "has": "export const middleware: S.Middleware"}]` |  |  |  |  |  |  |
| Simperium sync engine | funzionalità |  | Simplenote renderer |  | Simperium Redux middleware managing real-time WebSocket buckets (note, tag, preferences, account), sync queues, ghost diffs, connection monitoring, and remote change notifications. | lib/state/simperium | `[{"at": "lib/state/simperium/middleware.ts:34", "has": "export const initSimperium ="}, {"at": "lib/state/simperium/functions/bucket-queue.ts:4", "has": "export class BucketQueue"}]` |  |  |  |  |  |  |
| Analytics and error reporter | funzionalità |  | Simplenote renderer |  | Consent-gated middleware recording user actions to Automattic Tracks pixels and lazy-loading Sentry error monitoring when analytics sharing is enabled. | lib/analytics, lib/state/analytics | `[{"at": "lib/state/analytics/middleware.ts:21", "has": "export const middleware: S.Middleware"}, {"at": "lib/analytics/tracks.ts:34", "has": "https://pixel.wp.com/t.gif"}]` |  |  |  |  |  |  |
| User import and export files | filesystem |  | Simplenote renderer |  | Local user files read during note import (.json, .zip, .txt, .md, .enex) and the notes.zip archive saved to disk during export. | lib/utils/export/index.ts, lib/utils/import/simplenote/index.ts, lib/utils/import/text-files/index.ts, lib/utils/import/evernote/index.ts | `[{"at": "lib/utils/export/index.ts:9", "has": "const filename = 'notes.zip'"}, {"at": "lib/utils/import/simplenote/index.ts:61", "has": "fileReader.readAsText(file)"}]` |  |  |  |  |  |  |
| Note | entità |  | Local browser storage | Local browser storage | User note record (content, tags, systemTags, publishURL, deleted flag, timestamps) and its cached version history stored in IndexedDB simplenote_v2. | lib/types.ts::Note, store:indexeddb/simplenote_v2.state, store:indexeddb/simplenote_v2.revisions | `[{"at": "lib/types.ts:18", "has": "export type Note ="}, {"at": "lib/state/persistence.ts:25", "has": "db.createObjectStore('revisions')"}]` |  |  |  |  |  |  |
| Tag | entità |  | Local browser storage | Local browser storage | Ordered tag entity and tag-to-note membership index persisted in IndexedDB simplenote_v2. | lib/types.ts::Tag, store:indexeddb/simplenote_v2.state | `[{"at": "lib/types.ts:31", "has": "export type Tag ="}, {"at": "lib/state/persistence.ts:79", "has": "tags: new Map(state.tags)"}]` |  |  |  |  |  |  |
| Account session | entità |  | Local browser storage | Local browser storage | Persisted username and Simperium access token in localStorage, App Engine auth cookies on web, and cross-tab logout signal. | lib/boot.ts::saveAccount, store:localStorage/stored_user, store:localStorage/access_token, store:cookie/app_engine_auth, store:localStorage/simplenote_logout | `[{"at": "lib/boot.ts:78", "has": "'stored_user'"}, {"at": "lib/boot.ts:88", "has": "cookie?.token && cookie?.email"}]` |  |  |  |  |  |  |
| User preferences | entità |  | Local browser storage | Local browser storage | Display, sort, theme, and editor preferences in localStorage simpleNote, synced analytics consent in IndexedDB, and per-note scroll positions in sessionStorage. | lib/types.ts::Preferences, lib/state/settings/reducer.ts, store:localStorage/simpleNote, store:indexeddb/simplenote_v2.state, store:sessionStorage/note_positions | `[{"at": "lib/state/index.ts:71", "has": "key: 'simpleNote'"}, {"at": "lib/utils/note-scroll-position.ts:9", "has": "sessionStorage.setItem('note_positions'"}]` |  |  |  |  |  |  |
| Sync ghosts | entità |  | Local browser storage | Local browser storage | Simperium bucket change versions, last-confirmed entity ghosts, and sync timestamps persisted in IndexedDB for differential synchronization. | lib/state/simperium/reducer.ts, lib/state/simperium/functions/redux-ghost.ts, store:indexeddb/simplenote_v2.state | `[{"at": "lib/state/simperium/functions/redux-ghost.ts:4", "has": "export class ReduxGhost"}, {"at": "lib/state/persistence.ts:85", "has": "ghosts: [new Map(state.cvs), new Map(state.ghosts)]"}]` |  |  |  |  |  |  |
| Buildkite CI pipeline | altro |  | Build, CI and release automation | Buildkite | Buildkite pipeline running ESLint/Stylelint, Jest unit tests, config decryption, webpack builds, and desktop installer packaging on macOS, Windows, and Linux. | .buildkite, Makefile, webpack.config.js, babel.config.js, tsconfig.json, jest.config.js, setup-tests.js, eslint.config.mjs, docker-compose.yml, .githooks, .vscode | `[{"at": ".buildkite/pipeline.yml:8", "has": "label: Lint"}, {"at": ".buildkite/pipeline.yml:19", "has": "label: Test"}]` |  |  |  |  |  |  |
| Desktop packaging and signing | altro |  | Build, CI and release automation |  | Electron Builder configs, Fastlane macOS Developer ID signing, Apple notarization hook, Azure Artifact Signing callback for Windows NSIS, and Store AppX packaging. | electron-builder.json, electron-builder-appx.json, after_sign_hook.js, scripts, fastlane, Gemfile, resources | `[{"at": "electron-builder.json:114", "has": "\"afterSign\": \"./after_sign_hook.js\""}, {"at": "scripts/azure-sign.cjs:72", "has": "module.exports = async function sign"}]` |  |  |  |  |  |  |
| VIP web deployment script | altro |  | Build, CI and release automation |  | Shell script that builds the production webpack bundle, overlays vip/* onto the repository root, and force-pushes to webapp, webapp-staging, or webapp-develop. | bin | `[{"at": "bin/deploy.sh:53", "has": "NODE_ENV=production make build"}, {"at": "bin/deploy.sh:78", "has": "git push -f origin $COMMIT_BRANCH"}]` |  |  |  |  |  |  |
| Dependabot configuration | altro |  | Build, CI and release automation |  | GitHub repository templates, CODEOWNERS, and daily Dependabot configuration for Bundler dependencies. | .github | `[{"at": ".github/dependabot.yml:3", "has": "package-ecosystem: bundler"}]` |  |  |  |  |  |  |
| User | attore | external |  |  | Person who signs in, writes and organizes notes, searches, collaborates, and imports or exports data in Simplenote. |  | `[{"at": "lib/auth/index.tsx:217", "has": "className=\"login__form\""}, {"at": "lib/menu-bar/index.tsx:79", "has": "New Note"}]` |  | lib/auth/index.tsx:217, lib/menu-bar/index.tsx:76 |  |  |  |  |
| Developer | attore | external |  |  | Maintainer who develops, tests, packages desktop installers, and deploys the Simplenote web application. |  | `[{"at": "Makefile:69", "has": "dev:"}, {"at": "bin/deploy.sh:9", "has": "deploy environment"}]` |  | Makefile:69, bin/deploy.sh:7 |  |  |  |  |
| Desktop computer | dispositivo | external |  |  | macOS, Windows, or Linux computer running the packaged Electron desktop application. |  | `[{"at": "electron-builder.json:11", "has": "\"mac\": {"}, {"at": "electron-builder.json:68", "has": "\"linux\": {"}]` |  | electron-builder.json:11, electron-builder.json:50, electron-builder.json:68, electron-builder-appx.json:10 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser loading the Simplenote single-page application from WordPress VIP or the local webpack dev server. |  | `[{"at": "lib/index.ejs:9", "has": "width=device-width"}, {"at": "package.json:31", "has": "\"browserslist\""}]` |  | package.json:31, lib/index.ejs:9, vip/webapp/index.js:7 |  |  |  |  |
| Simperium | servizio o API | external |  |  | Automattic's Simperium synchronization backend hosting the note, tag, preferences, and account buckets and password authorization. |  | `[{"at": "lib/boot-without-auth.tsx:40", "has": "new SimperiumAuth"}, {"at": "lib/state/simperium/middleware.ts:39", "has": "createClient<Buckets>"}]` |  | lib/boot-without-auth.tsx:4, lib/state/simperium/middleware.ts:1 | provider | real-time note sync and password authentication | WebSocket bucket sync and HTTPS auth API via node-simperium |  |
| Simplenote backend | servizio o API | external |  |  | Hosted Simplenote App Engine web service at app.simplenote.com and published note host at simp.ly. |  | `[{"at": "lib/boot-without-auth.tsx:132", "has": "https://app.simplenote.com/account/request-login"}, {"at": "lib/note-actions/index.tsx:65", "has": "http://simp.ly/p/"}]` |  | lib/boot-without-auth.tsx:132, lib/boot-without-auth.tsx:169, lib/boot-without-auth.tsx:201, lib/note-actions/index.tsx:65, lib/email-verification/index.tsx:36 | provider | email-code authentication, account signup, email verification, and published note hosting | HTTPS JSON API calls, App Engine cookies, and external web pages |  |
| Wordpress.com | autenticazione | external |  |  | WordPress.com Connect (WPCC) OAuth2 endpoint used by the desktop app to sign in with a WordPress.com account. |  | `[{"at": "lib/auth/index.tsx:566", "has": "https://public-api.wordpress.com/oauth2/authorize"}]` |  | lib/auth/index.tsx:566, desktop/app.js:49 | provider | third-party OAuth identity provider | browser OAuth2 authorization redirect returning to simplenote://auth | wordpress |
| Gravatar | servizio o API | external |  |  | Gravatar avatar service displaying profile images for note collaborators in the Collaborate dialog. |  | `[{"at": "lib/dialogs/share/index.tsx:66", "has": "https://secure.gravatar.com/avatar/"}]` |  | lib/dialogs/share/index.tsx:66 | provider | collaborator avatar images | HTTPS avatar image requests keyed by MD5 email hash | gravatar |
| Automattic Tracks | servizio o API | external |  |  | Automattic's Tracks analytics collector receiving opt-in usage events via 1x1 GIF requests to pixel.wp.com/t.gif. |  | `[{"at": "lib/analytics/tracks.ts:34", "has": "https://pixel.wp.com/t.gif"}, {"at": "lib/analytics/tracks.ts:180", "has": "img.src = pixel"}]` |  | lib/analytics/tracks.ts:34, lib/analytics/index.ts:60 | provider | opt-in usage analytics | tracking pixel image requests to pixel.wp.com |  |
| Sentry | servizio o API | external |  |  | Sentry error-tracking service initialized in production builds when the user enables analytics sharing. |  | `[{"at": "lib/state/analytics/middleware.ts:63", "has": "Sentry.init"}]` |  | lib/state/analytics/middleware.ts:60, lib/state/analytics/middleware.ts:63 | provider | opt-in frontend error monitoring | lazy-loaded browser SDK sending runtime exceptions | sentry |
| GitHub Releases | servizio o API | external |  |  | GitHub Releases for Automattic/simplenote-electron serving latest.yml metadata, desktop installers, and release notes. |  | `[{"at": "desktop/config-updater.json:5", "has": "https://api.github.com/repos/automattic/simplenote-electron/releases/latest"}]` |  | desktop/config-updater.json:5, desktop/updater/manual-updater/index.js:41, desktop/updater/auto-updater/index.js:30 | provider | desktop release feed and installer hosting | HTTPS API polling, electron-updater downloads, and CI release publishing | github |
| WordPress VIP | servizio o API | external |  |  | Automattic's WordPress VIP Go Node.js platform hosting production, staging, and develop web deployments. |  | `[{"at": "vip/webapp/index.js:3", "has": "@automattic/vip-go"}, {"at": "bin/deploy.sh:29", "has": "simplenote.go-vip.co"}]` |  | vip/webapp/index.js:3, bin/deploy.sh:29 | provider | managed hosting for the Simplenote web application | git force-push branch deployments and @automattic/vip-go Node server |  |
| Buildkite | servizio o API | external |  |  | Buildkite CI service executing lint, Jest tests, and macOS, Windows, and Linux packaging jobs. |  | `[{"at": ".buildkite/pipeline.yml:1", "has": "env:"}, {"at": ".buildkite/pipeline.yml:45", "has": "queue: mac"}]` |  | .buildkite/pipeline.yml:7, .buildkite/shared-pipeline-vars:12 | provider | continuous integration and multi-platform desktop packaging runner | pipeline definition read on repository builds | buildkite |
| AWS S3 | database | external |  |  | Amazon S3 bucket a8c-fastlane-match in us-east-2 storing macOS Developer ID signing certificates for Fastlane. |  | `[{"at": "fastlane/Fastfile:20", "has": "s3_bucket: 'a8c-fastlane-match'"}]` |  | fastlane/Fastfile:19, fastlane/Fastfile:20 | provider | encrypted macOS code-signing certificate storage | Fastlane match sync_code_signing download from S3 bucket | aws.s3 |
| Apple Notarization and App Store Connect | servizio o API | external |  |  | Apple notarization service invoked after macOS signing and App Store Connect API used by Fastlane match. |  | `[{"at": "after_sign_hook.js:85", "has": "electron_notarize.notarize"}]` |  | after_sign_hook.js:85, fastlane/Fastfile:60 | provider | macOS application notarization and signing profile management | @electron/notarize and Fastlane App Store Connect API calls | apple |
| Azure Artifact Signing | servizio o API | external |  |  | Microsoft Azure Artifact Signing service and ACS timestamp server used to sign Windows .exe installers. |  | `[{"at": "scripts/azure-sign.cjs:17", "has": "http://timestamp.acs.microsoft.com"}, {"at": "scripts/azure-sign.cjs:88", "has": "'Azure Artifact Signing'"}]` |  | scripts/azure-sign.cjs:17, scripts/azure-sign.cjs:84 | provider | Windows NSIS installer code signing and timestamping | signtool invocation with Azure Code Signing dlib and timestamp server | azure |
| Dependabot | servizio o API | external |  |  | GitHub Dependabot checking Bundler dependencies in the root Gemfile daily. |  | `[{"at": ".github/dependabot.yml:2", "has": "updates:"}]` |  | .github/dependabot.yml:1 | provider | automated Ruby dependency update pull requests | settings file read daily by GitHub bot | dependabot |
| Docker Hub | altro | external |  |  | Default container registry for the legacy node:8.16.1 image referenced by docker-compose.yml. |  | `[{"at": "docker-compose.yml:5", "has": "image: node:8.16.1"}]` |  | docker-compose.yml:5 | provider | source of the legacy Node base image in docker-compose.yml | container image pull | docker-hub |

## 4. Flows

### Email login code sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Log in, Simplenote backend, Main window and IPC bridge, Account session, Analytics and error reporter, Notes workspace |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log in | Log in with email form and 6-character code submission |
| evento del sistema operativo | Main window and IPC bridge | simplenote://login deep link opened by OS |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Account session | stored_user written to localStorage |
| shown value | Notes workspace | authenticated workspace rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Log in | email address submission | attiva | lib/auth/index.tsx:540 | this.props.requestLogin(username) |
| 2 | Log in | Simplenote backend | login code request with email and electron source | chiama | lib/boot-without-auth.tsx:132 | https://app.simplenote.com/account/request-login |
| 3 | Log in | Analytics and error reporter | user_requested_login_link event | chiama | lib/boot-without-auth.tsx:143 | recordEvent('user_requested_login_link') |
| 4 | User | Log in | 6-character alphanumeric verification code | attiva | lib/auth/index.tsx:560 | this.props.completeLogin(email, code) |
| 5 | Log in | Simplenote backend | email and auth_code exchanged for sync_token | chiama | lib/boot-without-auth.tsx:169 | https://app.simplenote.com/account/complete-login |
| 6 | Main window and IPC bridge | Log in | simplenote://login deep-link tokenLogin payload | chiama | desktop/app.js:52 | webContents.send('tokenLogin', url) |
| 7 | Log in | Account session | Simperium accessToken and username in stored_user | scrive | lib/boot.ts:77 | localStorage.setItem( |
| 8 | Log in | Notes workspace | authenticated session boot with token and username | chiama | lib/boot.ts:178 | bootWithToken( |

### Password sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Log in, Simperium, Account session, Notes workspace |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log in | manual email and password login form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Account session | Simperium access token persisted in localStorage |
| shown value | Notes workspace | authenticated notes workspace rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Log in | email and password credentials | attiva | lib/auth/index.tsx:535 | this.props.login(username, password) |
| 2 | Log in | Simperium | username and password authorization request | chiama | lib/boot-without-auth.tsx:90 | .authorize(username, password) |
| 3 | Log in | Account session | returned Simperium access_token and username | scrive | lib/boot.ts:200 | saveAccount(token, username) |
| 4 | Log in | Notes workspace | authenticated session boot | chiama | lib/boot.ts:201 | run(token, username) |

### WordPress.com OAuth sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Log in, Main window and IPC bridge, Wordpress.com, Account session, Notes workspace |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log in | WordPress.com OAuth button (Electron only) |
| evento del sistema operativo | Main window and IPC bridge | simplenote://auth deep link returned from browser |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Account session | Simperium token and email saved in localStorage |
| shown value | Notes workspace | authenticated notes workspace rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Log in | click on Log in with WordPress.com | attiva | lib/auth/index.tsx:403 | onClick={this.onWPLogin} |
| 2 | Log in | Main window and IPC bridge | WPCC OAuth URL with random state over wpLogin IPC | chiama | lib/auth/index.tsx:568 | window.electron.send('wpLogin', authUrl) |
| 3 | Main window and IPC bridge | Wordpress.com | OAuth2 authorize URL opened in system browser | chiama | desktop/app.js:153 | shell.openExternal(wpLoginUrl) |
| 4 | Wordpress.com | Main window and IPC bridge | simplenote://auth callback with state, email, and token | chiama | desktop/app.js:49 | url.startsWith('simplenote://auth') |
| 5 | Main window and IPC bridge | Log in | callback URL forwarded on wpLogin IPC channel | chiama | desktop/app.js:50 | webContents.send('wpLogin', url) |
| 6 | Log in | Account session | verified email and Simperium token | scrive | lib/auth/index.tsx:600 | this.props.tokenLogin(userEmail, simperiumToken) |
| 7 | Log in | Notes workspace | authenticated workspace boot | chiama | lib/boot.ts:178 | bootWithToken( |

### Account registration request

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Log in, Simplenote backend, Analytics and error reporter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log in | Sign up form submission |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Simplenote backend | registration email triggered by Simplenote backend |
| shown value | Log in | account creation requested message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Log in | new account email submission | attiva | lib/auth/index.tsx:520 | this.props.requestSignup(username) |
| 2 | Log in | Simplenote backend | account signup request with email | chiama | lib/boot-without-auth.tsx:201 | https://app.simplenote.com/account/request-signup |
| 3 | Log in | Analytics and error reporter | user_account_creation_requested event | chiama | lib/boot-without-auth.tsx:209 | recordEvent('user_account_creation_requested') |
| 4 | Log in | User | confirmation screen prompting user to check email | trasferisce | lib/auth/index.tsx:122 | sent an email to |

### Sign-out and local data wipe

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, dati |
| nodes | User, Settings, Native menus, Simperium sync engine, Sync ghosts, Simperium, Account session, Note, Main window and IPC bridge, Log in |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Log Out button in Account settings or Unsynchronized Notes dialog |
| controllo dell'interfaccia | Native menus | Sign Out item in macOS application menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Account session | credentials and cookies cleared |
| state change | Note | IndexedDB databases deleted |
| state change | Main window and IPC bridge | Electron session cookies cleared and window reloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Settings | click on Log Out in Account settings | attiva | lib/dialogs/settings/panels/account.tsx:71 | onClick={logout} |
| 2 | User | Native menus | Sign Out desktop menu item | attiva | desktop/menus/menu-items.js:46 | action: 'logout' |
| 3 | Native menus | Simperium sync engine | appCommand logout forwarded to Redux | chiama | lib/state/electron/middleware.ts:33 | dispatch({ type: 'LOGOUT' }) |
| 4 | Settings | Simperium sync engine | LOGOUT or REALLY_LOG_OUT action | chiama | lib/dialogs/logout-confirmation/index.tsx:25 | reallyLogOut: actions.ui.reallyLogOut |
| 5 | Sync ghosts | Simperium sync engine | unconfirmed local note changes check | legge | lib/state/simperium/middleware.ts:449 | getUnconfirmedChanges(nextState) |
| 6 | Simperium sync engine | Account session | cross-tab simplenote_logout broadcast | scrive | lib/state/simperium/middleware.ts:461 | localStorage.setItem('simplenote_logout' |
| 7 | Simperium sync engine | Simperium | WebSocket client shutdown | chiama | lib/state/simperium/middleware.ts:462 | client.end() |
| 8 | Simperium sync engine | Log in | logout cleanup callback | chiama | lib/state/simperium/middleware.ts:463 | logout() |
| 9 | Log in | Account session | removal of stored_user, access_token, and localStorage keys | scrive | lib/boot.ts:20 | localStorage.removeItem('stored_user') |
| 10 | Log in | Note | deletion of IndexedDB simplenote_v2, simplenote, and ghost databases | scrive | lib/boot.ts:40 | indexedDB.deleteDatabase('simplenote_v2') |
| 11 | Log in | Main window and IPC bridge | clearCookies and reload IPC requests | chiama | lib/boot.ts:48 | window.electron?.send('clearCookies') |

### Web session bootstrap from App Engine cookies

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico, dati |
| nodes | Browser, VIP web server, Log in, Account session, Notes workspace |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | VIP web server | GET /* serving compiled dist/ bundle |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Account session | localStorage stored_user updated from App Engine cookie |
| shown value | Notes workspace | authenticated web workspace loaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | VIP web server | HTTP request for web application bundle | chiama | vip/webapp/index.js:7 | app.use(express.static('dist')) |
| 2 | VIP web server | Log in | index.html and bundled boot.ts script | trasferisce | webpack.config.js:50 | entry: ['./boot'] |
| 3 | Account session | Log in | App Engine token and email cookies or stored_user | legge | lib/boot.ts:87 | const cookie = parse(document.cookie) |
| 4 | Log in | Account session | synchronized stored_user entry when cookie email changes | scrive | lib/boot.ts:91 | saveAccount(cookie.token, cookie.email) |
| 5 | Log in | Notes workspace | bootWithToken handoff for authenticated web user | chiama | lib/boot.ts:178 | bootWithToken( |

### Email verification review

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Simperium, Simperium sync engine, Settings, User, Simplenote backend |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Simperium sync engine | Simperium account bucket email-verification update |
| controllo dell'interfaccia | Settings | Confirm / Resend Email / Change Email buttons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Simplenote backend | verification email triggered or account settings opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Simperium | Simperium sync engine | account bucket email-verification entity update | chiama | lib/state/simperium/middleware.ts:195 | accountBucket.on('update' |
| 2 | Simperium sync engine | Settings | unverified or pending verification state | chiama | lib/state/simperium/middleware.ts:189 | type: 'UPDATE_ACCOUNT_VERIFICATION' |
| 3 | Settings | User | Review Your Account or Verify Your Email modal | trasferisce | lib/email-verification/index.tsx:62 | Review Your Account |
| 4 | User | Settings | click on Confirm, Resend Email, or Change Email | attiva | lib/email-verification/index.tsx:87 | Confirm |
| 5 | Settings | Simplenote backend | external browser navigation to verify-email or settings URL | chiama | lib/email-verification/index.tsx:36 | https://app.simplenote.com/account/verify-email/ |

### Note creation and editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | User, Notes workspace, Native menus, Redux store and search, Simperium sync engine, Simperium, Note |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Notes workspace | New Note button and Monaco editor content changes |
| controllo dell'interfaccia | Native menus | File > New Note and Edit/Format menu shortcuts |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Note | note saved in Redux and IndexedDB |
| state change | Simperium | note synced to remote Simperium note bucket |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Notes workspace | click on New Note or text edits in Monaco editor | attiva | lib/menu-bar/index.tsx:78 | onNewNote(withoutTags(searchQuery)) |
| 2 | User | Native menus | File > New Note or Edit/Format menu action | attiva | desktop/menus/file-menu.js:15 | action: 'newNote' |
| 3 | Native menus | Notes workspace | editorCommand or appCommand dispatched via IPC | chiama | lib/note-content-editor.tsx:1150 | window.electron?.receive('editorCommand' |
| 4 | Notes workspace | Redux store and search | CREATE_NOTE or EDIT_NOTE action with updated content | chiama | lib/note-content-editor.tsx:1323 | editNote(noteId, { |
| 5 | Redux store and search | Note | updated note map persisted to IndexedDB simplenote_v2 | scrive | lib/state/persistence.ts:194 | tx.objectStore('state').put(data, 'state') |
| 6 | Redux store and search | Simperium sync engine | CREATE_NOTE_WITH_ID or EDIT_NOTE queued for sync | chiama | lib/state/simperium/middleware.ts:296 | queueNoteUpdate(action.noteId) |
| 7 | Simperium sync engine | Simperium | debounced note bucket touch synchronization | chiama | lib/state/simperium/functions/bucket-queue.ts:87 | this.bucket.touch(entityId) |

### Full-text and tag search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Notes workspace, Redux store and search, Note |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Notes workspace | Search all notes and tags input field |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Notes workspace | filtered note list and in-note match counter |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Notes workspace | search query and tag: filters typed in search field | attiva | lib/search-field/index.tsx:68 | this.props.onSearch(query) |
| 2 | Notes workspace | Redux store and search | SEARCH action with query string | chiama | lib/search-field/index.tsx:117 | dispatch(search(query)) |
| 3 | Note | Redux store and search | indexed note contents and tags | legge | lib/search/index.ts:177 | const runSearch = |
| 4 | Redux store and search | Notes workspace | filtered note IDs and tag suggestions | trasferisce | lib/search/index.ts:288 | return { noteIds, tagHashes: tagSuggestions }; |

### Tag creation, renaming, reordering, and deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | User, Notes workspace, Redux store and search, Tag, Simperium sync engine, Simperium |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Notes workspace | TagField input and TagList sidebar controls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Tag | tags and note-tag associations updated locally |
| state change | Simperium | tag changes synchronized to Simperium |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Notes workspace | tag addition, inline rename, drag reorder, or delete click | attiva | lib/tag-field/index.tsx:96 | this.props.addTag(noteId, tag) |
| 2 | Notes workspace | Redux store and search | ADD_NOTE_TAG, RENAME_TAG, REORDER_TAG, or TRASH_TAG action | chiama | lib/tag-list/input.tsx:57 | renameTag(tagName, newTagName) |
| 3 | Redux store and search | Tag | updated tags and noteTags maps saved in IndexedDB | scrive | lib/state/persistence.ts:173 | const tags = Array.from(state.data.tags) |
| 4 | Redux store and search | Simperium sync engine | queued tag bucket update or removal | chiama | lib/state/simperium/middleware.ts:405 | queueTagUpdate(newHash) |
| 5 | Simperium sync engine | Simperium | tag bucket sync or remove call | chiama | lib/state/simperium/middleware.ts:421 | tagBucket.remove(t(action.tagName)) |

### Note trashing, restoration, and permanent deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | User, Notes workspace, Redux store and search, Note, Simperium sync engine, Simperium |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Notes workspace | Move to Trash, Restore Note, Delete Forever, and Empty Trash buttons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Note | note marked trashed, restored, or permanently deleted |
| state change | Simperium | trash/restore or remove synced to Simperium |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Notes workspace | Move to Trash, Restore Note, Delete Forever, or Empty Trash click | attiva | lib/note-actions/index.tsx:201 | onClick={this.props.trashNote} |
| 2 | Notes workspace | Redux store and search | TRASH_OPEN_NOTE, RESTORE_OPEN_NOTE, DELETE_OPEN_NOTE_FOREVER, or EMPTY_TRASH | chiama | lib/note-toolbar/index.tsx:144 | onClick={this.props.deleteNoteForever} |
| 3 | Redux store and search | Note | updated deleted flag or removed note persisted to IndexedDB | scrive | lib/state/data/reducer.ts:79 | case 'DELETE_NOTE_FOREVER': |
| 4 | Redux store and search | Simperium sync engine | immediate note sync or permanent removal | chiama | lib/state/simperium/middleware.ts:370 | case 'TRASH_NOTE': |
| 5 | Simperium sync engine | Simperium | noteBucket update or remove call | chiama | lib/state/simperium/middleware.ts:386 | noteBucket.remove(action.noteId) |

### Note revision history and restoration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | User, Notes workspace, History, Simperium sync engine, Simperium, Note |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Notes workspace | History button in Note Actions |
| controllo dell'interfaccia | History | Revision slider and Restore button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Note | revisions cached in IndexedDB and note reverted to selected version |
| state change | Simperium | restored revision synchronized |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Notes workspace | opening a note or clicking History in Note Actions | attiva | lib/note-actions/index.tsx:133 | onClick={this.props.toggleRevisions} |
| 2 | Notes workspace | Simperium sync engine | OPEN_NOTE or REVISIONS_TOGGLE request | chiama | lib/state/simperium/middleware.ts:334 | case 'REVISIONS_TOGGLE': |
| 3 | Simperium sync engine | Simperium | getRevisions request for noteId | chiama | lib/state/simperium/middleware.ts:339 | noteBucket.getRevisions(noteId) |
| 4 | Simperium sync engine | Note | fetched revisions merged into IndexedDB revisions store | scrive | lib/state/persistence.ts:158 | tx.objectStore('revisions').put(merged, noteId) |
| 5 | Note | History | cached revisions list for slider preview | legge | lib/revision-selector/index.tsx:190 | state.data.noteRevisions.get(noteId) |
| 6 | User | History | selecting a version and clicking Restore | attiva | lib/revision-selector/index.tsx:161 | onClick={this.onAcceptRevision} |
| 7 | History | Simperium sync engine | RESTORE_NOTE_REVISION action with chosen note snapshot | chiama | lib/revision-selector/index.tsx:205 | type: 'RESTORE_NOTE_REVISION' |
| 8 | Simperium sync engine | Simperium | immediate sync of restored note and optional deleted tags | chiama | lib/state/simperium/middleware.ts:360 | queueNoteUpdate(action.noteId, 10) |

### Note publishing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | User, Notes workspace, Redux store and search, Simperium sync engine, Simperium, Simplenote backend |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Notes workspace | Publish toggle and Copy Link button in Note Actions |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Simperium | note published tag synchronized so backend assigns publishURL |
| shown value | Notes workspace | shareable simp.ly public link enabled for copying |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Notes workspace | toggling Publish checkbox in Note Actions | attiva | lib/note-actions/index.tsx:161 | this.publishNote(!isPublished) |
| 2 | Notes workspace | Redux store and search | PUBLISH_NOTE action updating systemTags | chiama | lib/note-actions/index.tsx:241 | publishNote: actions.data.publishNote |
| 3 | Redux store and search | Simperium sync engine | immediate note update queued for sync | chiama | lib/state/simperium/middleware.ts:368 | case 'PUBLISH_NOTE': |
| 4 | Simperium sync engine | Simperium | published systemTag change synced to note bucket | chiama | lib/state/simperium/middleware.ts:371 | queueNoteUpdate(action.noteId, 10) |
| 5 | Simperium | Notes workspace | remote note update carrying assigned publishURL slug | chiama | lib/state/simperium/middleware.ts:84 | type: 'REMOTE_NOTE_UPDATE' |
| 6 | Notes workspace | Simplenote backend | formatted public URL http://simp.ly/p/<publishURL> | stessa informazione | lib/note-actions/index.tsx:65 | http://simp.ly/p/${url} |

### Note collaboration and avatar display

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Collaborate, Gravatar, Redux store and search, Simperium sync engine, Simperium |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Collaborate | Add Email form and Remove button in Collaborate dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Collaborate | collaborator list with Gravatar avatars |
| state change | Simperium | collaborator email tag synced on the note |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Collaborate | collaborator email added or removed in Collaborate dialog | attiva | lib/dialogs/share/index.tsx:40 | this.props.addCollaborator(noteId, collaborator) |
| 2 | Collaborate | Gravatar | MD5-hashed collaborator email avatar image request | chiama | lib/dialogs/share/index.tsx:66 | https://secure.gravatar.com/avatar/ |
| 3 | Collaborate | Redux store and search | ADD_COLLABORATOR or REMOVE_COLLABORATOR action | chiama | lib/dialogs/share/index.tsx:151 | addCollaborator: actions.data.addCollaborator |
| 4 | Redux store and search | Simperium sync engine | note and email tag queued for sync | chiama | lib/state/simperium/middleware.ts:272 | case 'ADD_COLLABORATOR': |
| 5 | Simperium sync engine | Simperium | shared note tag synchronized to Simperium | chiama | lib/state/simperium/middleware.ts:284 | queueNoteUpdate(action.noteId) |

### Real-time Simperium synchronization and local persistence

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo, tecnico, dati |
| nodes | Note, Tag, User preferences, Sync ghosts, Redux store and search, Simperium sync engine, Simperium |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Simperium sync engine | initSimperium connecting to Simperium on authenticated boot |
| messaggio | Simperium sync engine | remote WebSocket bucket update from Simperium |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Note | notes state persisted offline in IndexedDB |
| state change | Tag | tags state persisted offline in IndexedDB |
| state change | Sync ghosts | Simperium ghosts and change versions updated in IndexedDB |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Note | Redux store and search | hydrated notes and revisions from IndexedDB at boot | legge | lib/state/persistence.ts:48 | tx.objectStore('state').get('state') |
| 2 | Sync ghosts | Simperium sync engine | stored change versions and entity ghosts for diffing | legge | lib/state/simperium/functions/redux-ghost.ts:32 | simperium.ghosts[1].get(this.bucketName) |
| 3 | User preferences | Redux store and search | persisted settings from localStorage simpleNote | legge | lib/state/index.ts:70 | persistState('settings' |
| 4 | Simperium | Simperium sync engine | remote note, tag, and preferences bucket updates | chiama | lib/state/simperium/middleware.ts:79 | noteBucket.channel.on( |
| 5 | Simperium sync engine | Redux store and search | REMOTE_NOTE_UPDATE, REMOTE_TAG_UPDATE, and REMOTE_ANALYTICS_UPDATE | chiama | lib/state/simperium/middleware.ts:139 | type: 'REMOTE_TAG_UPDATE' |
| 6 | Redux store and search | Note | debounced IndexedDB state snapshot every 1000 ms | scrive | lib/state/persistence.ts:210 | saveState(getState()) |
| 7 | Redux store and search | Tag | updated tags and noteTags persisted in IndexedDB | scrive | lib/state/persistence.ts:185 | tags, |
| 8 | Redux store and search | Sync ghosts | updated change versions and ghosts persisted in IndexedDB | scrive | lib/state/persistence.ts:187 | ghosts, |
| 9 | Redux store and search | User preferences | updated preferences persisted in IndexedDB and localStorage | scrive | lib/state/persistence.ts:184 | preferences, |

### Note import from Simplenote, text, and Evernote files

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Import Notes, User import and export files, Main window and IPC bridge, Evernote ENEX importer, Redux store and search, Simperium sync engine, Simperium |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Import Notes | Import Notes file dropzone and Start Import button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Simperium | imported notes and tags created and synced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Import Notes | dropped or selected .json, .zip, .txt, .md, or .enex files | attiva | lib/dialogs/import/source-importer/executor/index.tsx:86 | importer.importNotes(this.props.files) |
| 2 | User import and export files | Import Notes | Simplenote JSON/ZIP or plain text/Markdown file contents | legge | lib/utils/import/simplenote/index.ts:61 | fileReader.readAsText(file) |
| 3 | Import Notes | Main window and IPC bridge | Evernote .enex file path over importNotes IPC | chiama | lib/utils/import/evernote/index.ts:69 | window.electron?.send('importNotes', file.path) |
| 4 | Main window and IPC bridge | Evernote ENEX importer | importNotes invocation with filePath and mainWindow | chiama | desktop/app.js:157 | importNotes(filePath, mainWindow) |
| 5 | User import and export files | Evernote ENEX importer | streamed .enex XML file read from disk | legge | desktop/evernote-import/index.js:87 | fs.createReadStream(filePath).pipe(saxStream) |
| 6 | Evernote ENEX importer | Import Notes | converted Markdown notes streamed over noteImportChannel | chiama | desktop/evernote-import/index.js:78 | webContents.send('noteImportChannel', { note: currentNote }) |
| 7 | Import Notes | Redux store and search | IMPORT_NOTE actions assigning UUIDs to imported notes | chiama | lib/dialogs/import/source-importer/executor/index.tsx:153 | importNote: actions.data.importNote |
| 8 | Redux store and search | Simperium sync engine | IMPORT_NOTE_WITH_ID queued for immediate sync | chiama | lib/state/simperium/middleware.ts:381 | queueNoteUpdate(action.noteId, 10) |
| 9 | Simperium sync engine | Simperium | imported notes and tags pushed to Simperium | chiama | lib/state/simperium/functions/bucket-queue.ts:87 | this.bucket.touch(entityId) |

### Note export to ZIP archive

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Settings, Native menus, Redux store and search, Note, Note export, User import and export files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Export Notes button in Tools settings |
| controllo dell'interfaccia | Native menus | File > Export Notes menu item |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User import and export files | notes.zip archive saved to disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Settings | click on Export Notes in Tools settings or unsynchronized dialog | attiva | lib/dialogs/settings/panels/tools.tsx:39 | exportNotes() |
| 2 | User | Native menus | File > Export Notes desktop menu item | attiva | desktop/menus/file-menu.js:29 | action: 'exportNotes' |
| 3 | Native menus | Redux store and search | appCommand exportNotes forwarded to Redux | chiama | lib/state/electron/middleware.ts:29 | dispatch(actions.data.exportNotes()) |
| 4 | Settings | Redux store and search | EXPORT_NOTES action | chiama | lib/dialogs/settings/panels/tools.tsx:90 | exportNotes: () => actions.data.exportNotes() |
| 5 | Note | Redux store and search | all active and trashed notes from store | legge | lib/state/data/middleware.ts:72 | exportZipArchive(state.data.notes) |
| 6 | Redux store and search | Note export | notes map packaged into text files and source/notes.json | chiama | lib/utils/export/index.ts:12 | return exportNotes(notes) |
| 7 | Note export | User import and export files | compressed notes.zip download via file-saver | scrive | lib/utils/export/index.ts:21 | saveAs(blob, filename) |

### Usage analytics and Sentry error reporting

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico, operativo |
| nodes | User, Settings, Simperium sync engine, User preferences, Analytics and error reporter, Automattic Tracks, Sentry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Share analytics toggle in Account settings |
| cambio di un dato | Simperium sync engine | preferences bucket analytics_enabled loaded at startup |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Automattic Tracks | usage event recorded when analytics enabled |
| state change | Sentry | error monitoring enabled or closed according to consent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Settings | Share analytics privacy toggle in Account settings | attiva | lib/dialogs/settings/panels/account.tsx:60 | onChange={toggleAnalytics} |
| 2 | Settings | Simperium sync engine | SET_ANALYTICS preference update synced to Simperium | chiama | lib/state/simperium/middleware.ts:417 | queuePreferencesUpdate('preferences-key' |
| 3 | Simperium sync engine | Analytics and error reporter | REMOTE_ANALYTICS_UPDATE or SET_ANALYTICS consent flag | chiama | lib/state/analytics/middleware.ts:53 | case 'SET_ANALYTICS': |
| 4 | User preferences | Analytics and error reporter | analyticsAllowed consent state | legge | lib/state/analytics/middleware.ts:23 | store.getState().data.analyticsAllowed |
| 5 | Analytics and error reporter | Automattic Tracks | prefixed event tracking pixel sent to pixel.wp.com/t.gif | chiama | lib/analytics/tracks.ts:180 | img.src = pixel + '?' |
| 6 | Analytics and error reporter | Sentry | lazy-loaded Sentry SDK initialization and exception reports | chiama | lib/state/analytics/middleware.ts:63 | Sentry.init |

### Remote note update notification

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Simperium, Simperium sync engine, User preferences, Desktop computer, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Simperium sync engine | remote note update event from Simperium |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Desktop computer | desktop notification showing updated note snippet |
| shown value | Browser | browser notification showing updated note snippet |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Simperium | Simperium sync engine | remote note bucket update with diff patch | chiama | lib/state/simperium/middleware.ts:113 | noteBucket.channel.on('update', announceNoteUpdates(store)) |
| 2 | User preferences | Simperium sync engine | sendNotifications preference setting | legge | lib/state/simperium/functions/change-announcer.ts:35 | getState().settings.sendNotifications |
| 3 | Simperium sync engine | Desktop computer | OS notification with updated note excerpt | trasferisce | lib/state/simperium/functions/change-announcer.ts:114 | noteIfy( |
| 4 | Simperium sync engine | Browser | Web Notification API toast when running in browser | trasferisce | lib/state/simperium/functions/change-announcer.ts:116 | 'Note Updated' |

### Desktop update check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Main window and IPC bridge, User, Native menus, Desktop updater, GitHub Releases, Desktop computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Main window and IPC bridge | app will-finish-launching delayed updater ping |
| controllo dell'interfaccia | Native menus | Check for Updates menu item |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Desktop computer | update prompt or automatic installer restart |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Main window and IPC bridge | Desktop updater | delayed startup update ping on will-finish-launching | chiama | desktop/app.js:46 | setTimeout(updater.ping.bind(updater) |
| 2 | User | Native menus | click on Check for Updates menu item | attiva | desktop/menus/menu-items.js:18 | updater.pingAndShowProgress.bind(updater) |
| 3 | Native menus | Desktop updater | interactive update check with progress dialog | chiama | desktop/updater/auto-updater/index.js:35 | pingAndShowProgress() |
| 4 | Desktop updater | GitHub Releases | latest release and latest.yml lookup via electron-updater or fetch | chiama | desktop/updater/manual-updater/index.js:41 | fetch(this.apiUrl, options) |
| 5 | Desktop updater | Desktop computer | Update Available dialog, quit-and-install, or download page launch | trasferisce | desktop/updater/lib/Updater.js:68 | dialog.showMessageBox( |

### Desktop application log export

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale, tecnico |
| nodes | User, Native menus, Desktop logger, Desktop log files, Desktop computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Native menus | Help > Get Application Logs menu item |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Desktop log files | timestamped log ZIP created on the user's Desktop |
| shown value | Desktop computer | confirmation message box |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop logger | Desktop log files | rotating main-process log entries in simplenote-main.log | scrive | desktop/logger/index.js:71 | new transports.File( |
| 2 | User | Native menus | click on Help > Get Application Logs | attiva | desktop/menus/help-menu.js:41 | label: 'Get Application Logs' |
| 3 | Native menus | Desktop logger | zipLogs invocation for mainWindow | chiama | desktop/menus/help-menu.js:44 | zipLogs(mainWindow) |
| 4 | Desktop log files | Desktop logger | simplenote-main.log contents read for archiving | legge | desktop/logger/archiver.js:27 | fs.readFile(logPath |
| 5 | Desktop logger | Desktop log files | compressed timestamped log ZIP written to Desktop | scrive | desktop/logger/archiver.js:38 | fs.createWriteStream(dst) |
| 6 | Desktop logger | Desktop computer | confirmation dialog displaying saved log archive path | trasferisce | desktop/logger/zip-logs.js:49 | dialog.showMessageBox(window |

### Desktop window close confirmation

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale, tecnico |
| nodes | User, Main window and IPC bridge, Window state file, Simperium sync engine, Sync ghosts, Settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Main window and IPC bridge | BrowserWindow close event when signed in |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Main window and IPC bridge | window closed cleanly after sync check or user confirmation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Main window and IPC bridge | Window state file | persisted window geometry managed on launch and resize | scrive | desktop/app.js:164 | mainWindowState.manage(mainWindow) |
| 2 | User | Main window and IPC bridge | closing the authenticated Electron window | attiva | desktop/app.js:187 | mainWindow.on('close' |
| 3 | Main window and IPC bridge | Simperium sync engine | appCommand closeWindow IPC message | chiama | desktop/app.js:190 | webContents.send('appCommand', { action: 'closeWindow' }) |
| 4 | Sync ghosts | Simperium sync engine | check for unconfirmed local note changes | legge | lib/state/simperium/middleware.ts:431 | getUnconfirmedChanges(nextState) |
| 5 | Simperium sync engine | Settings | CLOSE-WINDOW-CONFIRMATION dialog when unsynced notes exist | chiama | lib/state/simperium/middleware.ts:437 | name: 'CLOSE-WINDOW-CONFIRMATION' |
| 6 | Settings | Main window and IPC bridge | reallyCloseWindow IPC destroying window and exiting app | chiama | lib/state/electron/middleware.ts:105 | window.electron.send('reallyCloseWindow') |

### Buildkite CI lint, test, and multi-platform packaging

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Buildkite, Buildkite CI pipeline, Desktop packaging and signing, AWS S3, Apple Notarization and App Store Connect, Azure Artifact Signing, GitHub Releases |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Buildkite CI pipeline | Buildkite pipeline triggered on branch pushes and tags |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub Releases | signed desktop installers and update feeds uploaded on tagged builds |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Buildkite | pushed commits or release tag triggering pipeline | attiva | .buildkite/pipeline.yml:7 | steps: |
| 2 | Buildkite | Buildkite CI pipeline | execution of lint, Jest test, decrypt_conf, and webpack build steps | chiama | .buildkite/pipeline.yml:28 | npm test |
| 3 | Buildkite CI pipeline | Desktop packaging and signing | platform packaging via make package-osx, package-win32, and package-linux | chiama | .buildkite/pipeline.yml:61 | make package-osx SKIP_BUILD=true |
| 4 | AWS S3 | Desktop packaging and signing | macOS Developer ID signing certificate downloaded by Fastlane match | legge | fastlane/Fastfile:56 | sync_code_signing( |
| 5 | Desktop packaging and signing | Apple Notarization and App Store Connect | macOS app bundle submitted for notarization in after_sign_hook.js | chiama | after_sign_hook.js:85 | electron_notarize.notarize( |
| 6 | Desktop packaging and signing | Azure Artifact Signing | Windows NSIS executable signed via signtool and Azure dlib | chiama | scripts/azure-sign.cjs:84 | runSigntool( |
| 7 | Desktop packaging and signing | GitHub Releases | packaged installers and latest*.yml published when BUILDKITE_TAG is set | scrive | Makefile:60 | PUBLISH ?= always |

### VIP web application deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, VIP web deployment script, VIP web server, WordPress VIP |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | VIP web deployment script | ./bin/deploy.sh <production\|staging\|develop> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | WordPress VIP | built web bundle and Express VIP server deployed to WordPress VIP branch |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | VIP web deployment script | npm run deploy with production, staging, or develop argument | attiva | package.json:20 | "deploy": "./bin/deploy.sh" |
| 2 | VIP web deployment script | VIP web server | production webpack build overlaid with vip/* files | scrive | bin/deploy.sh:70 | cp -r vip/* ./ |
| 3 | VIP web deployment script | WordPress VIP | force-pushed webapp, webapp-staging, or webapp-develop branch | scrive | bin/deploy.sh:78 | git push -f origin $COMMIT_BRANCH |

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
| npm-package | vip | vip/package.json |
| bundler-project | . | Gemfile |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| simplenote | module | app | webview | yes | . | npm | package.json | package-lock.json | typescript, tsx, javascript, scss, ejs, shell, powershell, makefile | `[{"tool": "node", "version": "24.22.3", "declared_in": ".nvmrc"}, {"tool": "node", "version": ">= 12.14.1", "declared_in": "package.json"}, {"tool": "npm", "version": ">= 6.13.7", "declared_in": "package.json"}, {"tool": "node", "version": "8.16.1", "declared_in": "docker-compose.yml"}, {"tool": "xcode", "version": "27.2-v4", "declared_in": ".xcode-version"}]` | electron, react, react-dom, redux, react-redux, typescript, webpack, webpack-dev-server, babel, jest, testing-library, sass, postcss, autoprefixer, eslint, prettier, stylelint, electron-builder, electron-updater, monaco-editor, simperium, sentry, winston, mui, emotion, showdown, turndown, highlightjs, jszip, jsdom, date-fns, lodash, make, docker-compose, buildkite | `{"command": "npm run dev", "declared_in": "package.json:14", "port": 4000}` | `{"command": "npm test", "declared_in": "package.json:16", "runner": "jest", "source": "project"}` | Simplenote, the Electron and web note-taking client in React, Redux and TypeScript, synchronized in real time through Simperium. |
| simplenote | module | app | web | yes | vip | npm | vip/package.json |  | javascript |  | express, nodejs, @automattic/vip-go | `{"command": "node ./webapp/index.js", "declared_in": "vip/package.json:7", "port": 4000}` |  | Express server on WordPress VIP that serves the built Simplenote web app. |
|  | support | tooling |  | no | . | bundler | Gemfile | Gemfile.lock | ruby | `[{"tool": "ruby", "version": "3.4.13", "declared_in": ".ruby-version"}, {"tool": "bundler", "version": "4.0.22", "declared_in": "Gemfile.lock"}]` | fastlane, rubocop, aws-sdk-s3, dotenv, dependabot |  |  | Bundler setup of the Fastlane release lane that configures macOS code signing, with RuboCop. |

## 7. Edges between modules

| kind | from | to | at | note | via |
| --- | --- | --- | --- | --- | --- |
| assets | simplenote@vip | simplenote@. | vip/webapp/index.js:7 | VIP Express server serves dist/ built by root webpack config; bin/deploy.sh overlays vip/* onto root on webapp* deploy branches. | static-bundle |

## 8. External services and projects

| name | type | declared_in | used_by | url | registry |
| --- | --- | --- | --- | --- | --- |
| Simperium | servizio o API | package.json:170, lib/boot-without-auth.tsx:4, lib/state/simperium/middleware.ts:1 | lib/boot-without-auth.tsx::AppWithoutAuth, lib/state/simperium/middleware.ts::initSimperium, lib/state/simperium/functions/bucket-queue.ts::BucketQueue, lib/state/simperium/functions/connection-monitor.ts::start, lib/state/simperium/functions/username-monitor.ts::getAccountName |  |  |
| Simplenote backend | servizio o API | lib/boot-without-auth.tsx:132, lib/boot-without-auth.tsx:169, lib/boot-without-auth.tsx:201, lib/note-actions/index.tsx:65 | lib/boot-without-auth.tsx::AppWithoutAuth, lib/auth/index.tsx::Auth, lib/email-verification/index.tsx::EmailVerification, lib/dialogs/settings/panels/account.tsx::AccountPanel, lib/note-actions/index.tsx::NoteActions | https://app.simplenote.com |  |
|  | autenticazione | lib/auth/index.tsx:566 | lib/auth/index.tsx::Auth, desktop/app.js::main | https://public-api.wordpress.com/oauth2/authorize | wordpress |
|  | servizio o API | lib/dialogs/share/index.tsx:66 | lib/dialogs/share/index.tsx::ShareDialog | https://secure.gravatar.com/avatar/ | gravatar |
| Automattic Tracks | servizio o API | lib/analytics/tracks.ts:34 | lib/analytics/tracks.ts::buildTracks, lib/analytics/index.ts::analytics, lib/state/analytics/middleware.ts::middleware | https://pixel.wp.com/t.gif |  |
|  | servizio o API | package.json:123, lib/state/analytics/middleware.ts:63 | lib/state/analytics/middleware.ts::middleware, lib/error-boundary/index.tsx::ErrorBoundaryWithSentry |  | sentry |
|  | servizio o API | desktop/config-updater.json:5, package.json:25, Makefile:60 | desktop/updater/manual-updater/index.js::ManualUpdater, desktop/updater/auto-updater/index.js::AutoUpdater, desktop/updater/lib/Updater.js::Updater | https://api.github.com/repos/automattic/simplenote-electron/releases/latest | github |
| WordPress VIP | servizio o API | vip/package.json:15, vip/webapp/index.js:3, bin/deploy.sh:29 | vip/webapp/index.js, bin/deploy.sh | https://simplenote.go-vip.co |  |
|  | servizio o API | .buildkite/pipeline.yml:1, .buildkite/shared-pipeline-vars:12 | .buildkite/pipeline.yml, .buildkite/commands/package_windows.ps1 |  | buildkite |
|  | database | fastlane/Fastfile:20 | fastlane/Fastfile |  | aws.s3 |
|  | servizio o API | package.json:49, after_sign_hook.js:85, fastlane/Fastfile:60 | after_sign_hook.js, fastlane/Fastfile |  | apple |
|  | servizio o API | scripts/azure-sign.cjs:17, Makefile:144 | scripts/azure-sign.cjs::sign, .buildkite/commands/package_windows.ps1 | http://timestamp.acs.microsoft.com | azure |
|  | servizio o API | .github/dependabot.yml:1 | .github/dependabot.yml |  | dependabot |
|  | altro | docker-compose.yml:5 | docker-compose.yml |  | docker-hub |

## 9. Entry points

### route

| kind | module | method | path | literal | handler | at |
| --- | --- | --- | --- | --- | --- | --- |
| static web SPA bundle served by Express on WordPress VIP | simplenote@. | GET | /* | express.static('dist') | vip/webapp/index.js:7 | vip/webapp/index.js:7 |
| Electron ipcMain listener updating menus, auth flag, and nativeTheme | simplenote@. | INVOKE | ipc://appStateUpdate | 'appStateUpdate' | desktop/app.js:114 | desktop/app.js:114 |
| Electron ipcMain listener clearing session cookies and reloading window | simplenote@. | INVOKE | ipc://clearCookies | 'clearCookies' | desktop/app.js:125 | desktop/app.js:125 |
| Electron ipcMain listener toggling auto-hide menu bar | simplenote@. | INVOKE | ipc://setAutoHideMenuBar | 'setAutoHideMenuBar' | desktop/app.js:147 | desktop/app.js:147 |
| Electron ipcMain listener opening WordPress.com OAuth URL in system browser | simplenote@. | INVOKE | ipc://wpLogin | 'wpLogin' | desktop/app.js:152 | desktop/app.js:152 |
| Electron ipcMain listener starting Evernote .enex file import | simplenote@. | INVOKE | ipc://importNotes | 'importNotes' | desktop/app.js:156 | desktop/app.js:156 |
| Electron ipcMain listener reloading mainWindow | simplenote@. | INVOKE | ipc://reload | 'reload' | desktop/app.js:160 | desktop/app.js:160 |
| Electron ipcMain listener destroying mainWindow after unsynced check | simplenote@. | INVOKE | ipc://reallyCloseWindow | 'reallyCloseWindow' | desktop/app.js:196 | desktop/app.js:196 |
| Renderer IPC listener dispatching desktop menu and window-close actions | simplenote@. | INVOKE | ipc://appCommand | 'appCommand' | lib/state/electron/middleware.ts:18 | lib/state/electron/middleware.ts:18 |
| Renderer IPC listener triggering Monaco editor commands from desktop menus | simplenote@. | INVOKE | ipc://editorCommand | 'editorCommand' | lib/note-content-editor.tsx:1150 | lib/note-content-editor.tsx:1150 |
| Renderer IPC listener handling simplenote://login deep-link tokens | simplenote@. | INVOKE | ipc://tokenLogin | 'tokenLogin' | lib/boot-without-auth.tsx:57 | lib/boot-without-auth.tsx:57 |
| Renderer IPC listener completing WordPress.com OAuth simplenote://auth callback | simplenote@. | INVOKE | ipc://wpLogin-callback | 'wpLogin' | lib/auth/index.tsx:570 | lib/auth/index.tsx:570 |
| Renderer IPC listener receiving parsed Evernote notes from main process | simplenote@. | INVOKE | ipc://noteImportChannel | 'noteImportChannel' | lib/utils/import/evernote/index.ts:68 | lib/utils/import/evernote/index.ts:68 |

### main

| module | what | at | symbol |
| --- | --- | --- | --- |
| simplenote@. | Electron main process entry | desktop/index.js:1 | desktop/app.js::main |
| simplenote@. | Electron contextBridge preload script exposing window.electron | desktop/preload.js:66 | desktop/preload.js::electronAPI |
| simplenote@. | Shared webpack SPA entry for Electron renderer and web browser | lib/boot.ts:206 | lib/boot.ts::run |
| simplenote@. | WordPress VIP Express web server entry | vip/webapp/index.js:9 |  |

### page

| module | at | symbol | title |
| --- | --- | --- | --- |
| simplenote@. | lib/auth/index.tsx:35 | lib/auth/index.tsx::Auth | Log in / Sign up |
| simplenote@. | lib/app.tsx:65 | lib/app.tsx::AppComponent | Notes workspace |
| simplenote@. | lib/note-revisions/index.tsx:172 | lib/note-revisions/index.tsx::NoteRevisions | History |
| simplenote@. | lib/dialogs/settings/index.tsx:21 | lib/dialogs/settings/index.tsx::SettingsDialog | Settings |
| simplenote@. | lib/dialogs/share/index.tsx:29 | lib/dialogs/share/index.tsx::ShareDialog | Collaborate |
| simplenote@. | lib/dialogs/import/index.tsx:17 | lib/dialogs/import/index.tsx::ImportDialog | Import Notes |
| simplenote@. | lib/email-verification/index.tsx:29 | lib/email-verification/index.tsx::EmailVerification | Review Your Account / Verify Your Email |
| simplenote@. | lib/alternate-login-prompt/index.tsx:27 | lib/alternate-login-prompt/index.tsx::AlternateLoginPrompt | Logout? |
| simplenote@. | lib/dialogs/about/index.tsx:16 | lib/dialogs/about/index.tsx::AboutDialog | About |
| simplenote@. | lib/dialogs/keybindings/index.tsx:40 | lib/dialogs/keybindings/index.tsx::AboutDialog | Keyboard Shortcuts |
| simplenote@. | lib/dialogs/logout-confirmation/index.tsx:15 | lib/dialogs/logout-confirmation/index.tsx::LogoutConfirmation | Unsynchronized Notes (Logout) |
| simplenote@. | lib/dialogs/close-window-confirmation/index.tsx:15 | lib/dialogs/close-window-confirmation/index.tsx::CloseWindowConfirmation | Unsynchronized Notes (Close Window) |
| simplenote@. | lib/dialogs/trash-tag-confirmation/index.tsx:21 | lib/dialogs/trash-tag-confirmation/index.tsx::TrashTagConfirmation | Delete Tag |
| simplenote@. | lib/dialogs/beta-warning/index.tsx:16 | lib/dialogs/beta-warning/index.tsx::BetaWarning | Beta Warning |
| simplenote@. | lib/logging-out.tsx:6 | lib/logging-out.tsx::LoggingOut | Logging out |

### event

| module | what | at |
| --- | --- | --- |
| simplenote@. | Electron app will-finish-launching (delayed update ping and macOS open-url registration) | desktop/app.js:45 |
| simplenote@. | macOS open-url simplenote://auth and simplenote://login deep link handler | desktop/app.js:47 |
| simplenote@. | BrowserWindow close interceptor checking unsynchronized notes | desktop/app.js:187 |
| simplenote@. | Electron second-instance handler focusing window and forwarding Windows/Linux simplenote:// deep links | desktop/app.js:219 |
| simplenote@. | webContents context-menu right-click popup | desktop/context-menu/index.js:11 |
| simplenote@. | Simperium unauthorized event triggering logout | lib/state/simperium/middleware.ts:66 |
| simplenote@. | Simperium note bucket remote update listener | lib/state/simperium/middleware.ts:79 |
| simplenote@. | Simperium note bucket remote remove listener | lib/state/simperium/middleware.ts:102 |
| simplenote@. | Simperium tag bucket remote update listener | lib/state/simperium/middleware.ts:134 |
| simplenote@. | Simperium tag bucket remote remove listener | lib/state/simperium/middleware.ts:157 |
| simplenote@. | Simperium account bucket email-verification listener | lib/state/simperium/middleware.ts:195 |
| simplenote@. | Simperium preferences bucket analytics_enabled listener | lib/state/simperium/middleware.ts:210 |
| simplenote@. | window storage event listener for cross-tab simplenote_logout | lib/state/simperium/middleware.ts:258 |
| simplenote@. | window storage event listener for cross-tab stored_user login | lib/boot.ts:194 |
| simplenote@. | window beforeunload listener warning about unsynced notes on web | lib/state/simperium/functions/tab-close-confirmation.ts:6 |
| simplenote@. | window resize and prefers-color-scheme media query listeners | lib/state/browser/index.ts:37 |

### test

| module | at | runner |
| --- | --- | --- |
| simplenote@. | desktop/evernote-import/test/enml-to-markdown.test.ts:1 | jest |
| simplenote@. | desktop/menus/test/help-menu.js:1 | jest |
| simplenote@. | desktop/menus/test/utils.js:1 | jest |
| simplenote@. | lib/analytics/test.ts:1 | jest |
| simplenote@. | lib/components/tag-chip/test.tsx:1 | jest |
| simplenote@. | lib/markdown-decorations.test.ts:1 | jest |
| simplenote@. | lib/note-content-editor.test.tsx:1 | jest |
| simplenote@. | lib/note-detail/render-to-node.test.ts:1 | jest |
| simplenote@. | lib/note-list/get-note-title-and-preview.test.ts:1 | jest |
| simplenote@. | lib/note-revisions/test.tsx:1 | jest |
| simplenote@. | lib/slash-commands.test.ts:1 | jest |
| simplenote@. | lib/state/simperium/functions/bucket-queue.test.ts:1 | jest |
| simplenote@. | lib/tag-suggestions/test.tsx:1 | jest |
| simplenote@. | lib/utils/clipboard/copy.test.ts:1 | jest |
| simplenote@. | lib/utils/clipboard/html-to-markdown.test.ts:1 | jest |
| simplenote@. | lib/utils/export/test/normalize-line-breaks.ts:1 | jest |
| simplenote@. | lib/utils/import/evernote/test.ts:1 | jest |
| simplenote@. | lib/utils/import/simplenote/test.ts:1 | jest |
| simplenote@. | lib/utils/import/test.ts:1 | jest |
| simplenote@. | lib/utils/is-dev-config/test.ts:1 | jest |
| simplenote@. | lib/utils/note-utils.test.ts:1 | jest |
| simplenote@. | lib/utils/test/is-email-tag.ts:1 | jest |
| simplenote@. | lib/utils/url-safety.test.ts:1 | jest |
| simplenote@. | lib/utils/validate-password/test.ts:1 | jest |
| simplenote@. | scripts/azure-sign.test.js:1 | jest |
| simplenote@. | scripts/web-index-html.test.js:1 | jest |

### ci

| module | what | at |
| --- | --- | --- |
| simplenote@. | Buildkite Lint step | .buildkite/pipeline.yml:8 |
| simplenote@. | Buildkite Test step | .buildkite/pipeline.yml:19 |
| simplenote@. | Buildkite Package on macOS step | .buildkite/pipeline.yml:42 |
| simplenote@. | Buildkite Package on Windows step | .buildkite/pipeline.yml:68 |
| simplenote@. | Buildkite Package on Linux step | .buildkite/pipeline.yml:86 |
| .@bundler | Fastlane mac configure_code_signing lane | fastlane/Fastfile:52 |
| simplenote@. | WordPress VIP web deployment script | bin/deploy.sh:1 |

## 10. Routes and their callers

| method | path | handler | caller |
| --- | --- | --- | --- |
| GET | /* | vip/webapp/index.js:7 |  |
| INVOKE | ipc://appStateUpdate | desktop/app.js:114 | lib/boot.ts:22 |
| INVOKE | ipc://appStateUpdate | desktop/app.js:114 | lib/boot-with-auth.tsx:39 |
| INVOKE | ipc://appStateUpdate | desktop/app.js:114 | lib/state/electron/middleware.ts:93 |
| INVOKE | ipc://appStateUpdate | desktop/app.js:114 | lib/state/electron/middleware.ts:113 |
| INVOKE | ipc://clearCookies | desktop/app.js:125 | lib/boot.ts:48 |
| INVOKE | ipc://setAutoHideMenuBar | desktop/app.js:147 | lib/app.tsx:69 |
| INVOKE | ipc://wpLogin | desktop/app.js:152 | lib/auth/index.tsx:568 |
| INVOKE | ipc://importNotes | desktop/app.js:156 | lib/utils/import/evernote/index.ts:69 |
| INVOKE | ipc://reload | desktop/app.js:160 | lib/boot.ts:56 |
| INVOKE | ipc://reload | desktop/app.js:160 | lib/error-boundary/index.tsx:39 |
| INVOKE | ipc://reallyCloseWindow | desktop/app.js:196 | lib/state/electron/middleware.ts:105 |
| INVOKE | ipc://appCommand | lib/state/electron/middleware.ts:18 | desktop/app.js:190 |
| INVOKE | ipc://appCommand | lib/state/electron/middleware.ts:18 | desktop/menus/utils.js:28 |
| INVOKE | ipc://appCommand | lib/boot-without-auth.tsx:54 | desktop/menus/utils.js:28 |
| INVOKE | ipc://editorCommand | lib/note-content-editor.tsx:1150 | desktop/menus/utils.js:28 |
| INVOKE | ipc://tokenLogin | lib/boot-without-auth.tsx:57 | desktop/app.js:52 |
| INVOKE | ipc://tokenLogin | lib/boot-without-auth.tsx:57 | desktop/app.js:239 |
| INVOKE | ipc://tokenLogin | lib/state/electron/middleware.ts:10 | desktop/app.js:52 |
| INVOKE | ipc://tokenLogin | lib/state/electron/middleware.ts:10 | desktop/app.js:239 |
| INVOKE | ipc://wpLogin-callback | lib/auth/index.tsx:570 | desktop/app.js:50 |
| INVOKE | ipc://wpLogin-callback | lib/auth/index.tsx:570 | desktop/app.js:237 |
| INVOKE | ipc://noteImportChannel | lib/utils/import/evernote/index.ts:68 | desktop/evernote-import/index.js:27 |
| INVOKE | ipc://noteImportChannel | lib/utils/import/evernote/index.ts:68 | desktop/evernote-import/index.js:78 |
| INVOKE | ipc://noteImportChannel | lib/utils/import/evernote/index.ts:68 | desktop/evernote-import/index.js:83 |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| Simperium | POST username/password authorization via SimperiumAuth.authorize | lib/boot-without-auth.tsx:90 |
| Simperium | WebSocket sync client for note, tag, preferences, and account buckets | lib/state/simperium/middleware.ts:39 |
| Simperium | Fetch note revision history via noteBucket.getRevisions | lib/state/simperium/middleware.ts:316 |
| Simperium | Delete note permanently via noteBucket.remove | lib/state/simperium/middleware.ts:386 |
| Simperium | Delete tag via tagBucket.remove | lib/state/simperium/middleware.ts:421 |
| Simperium | Push local note, tag, or preferences update via bucket.touch | lib/state/simperium/functions/bucket-queue.ts:87 |
| Simplenote backend | POST https://app.simplenote.com/account/request-login | lib/boot-without-auth.tsx:131 |
| Simplenote backend | POST https://app.simplenote.com/account/complete-login | lib/boot-without-auth.tsx:168 |
| Simplenote backend | POST https://app.simplenote.com/account/request-signup | lib/boot-without-auth.tsx:200 |
| wordpress | Open WordPress.com OAuth2 authorize URL in external browser | lib/auth/index.tsx:566 |
| gravatar | GET collaborator avatar image from secure.gravatar.com | lib/dialogs/share/index.tsx:66 |
| Automattic Tracks | GET tracking pixel image from https://pixel.wp.com/t.gif | lib/analytics/tracks.ts:180 |
| sentry | Initialize @sentry/react error reporting when analytics consent is enabled | lib/state/analytics/middleware.ts:63 |
| github | Check and download desktop updates via electron-updater | desktop/updater/auto-updater/index.js:30 |
| github | GET latest release JSON and latest.yml from GitHub Releases API | desktop/updater/manual-updater/index.js:41 |
| aws.s3 | Download macOS Developer ID signing certificate from S3 bucket a8c-fastlane-match | fastlane/Fastfile:56 |
| apple | Submit signed macOS app bundle to Apple notarization via @electron/notarize | after_sign_hook.js:85 |
| azure | Sign Windows NSIS executable with signtool, Azure dlib, and timestamp.acs.microsoft.com | scripts/azure-sign.cjs:84 |
| WordPress VIP | Force-push compiled web bundle and vip/ server to webapp* deploy branch | bin/deploy.sh:78 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| indexeddb/simplenote_v2.state | indexeddb-object-store | lib/state/persistence.ts:22 | entità | lib/state/persistence.ts::saveState, lib/boot.ts::clearStorage | lib/state/persistence.ts::loadState |
| indexeddb/simplenote_v2.revisions | indexeddb-object-store | lib/state/persistence.ts:26 | entità | lib/state/persistence.ts::persistRevisions, lib/boot.ts::clearStorage | lib/state/persistence.ts::loadState, lib/state/persistence.ts::persistRevisions |
| localStorage/stored_user | localStorage-key | lib/boot.ts:78 | entità | lib/boot.ts::saveAccount, lib/boot.ts::clearStorage | lib/boot.ts::loadAccount |
| localStorage/access_token | localStorage-key | lib/boot.ts:100 | entità | lib/boot.ts::clearStorage | lib/boot.ts::getStoredAccount |
| localStorage/simpleNote | localStorage-key | lib/state/index.ts:71 | entità | lib/state/index.ts::makeStore, lib/boot.ts::clearStorage | lib/state/index.ts::makeStore |
| localStorage/simplenote_logout | localStorage-key | lib/state/simperium/middleware.ts:461 | entità | lib/state/simperium/middleware.ts::initSimperium | lib/state/simperium/middleware.ts::initSimperium |
| sessionStorage/note_positions | sessionStorage-key | lib/utils/note-scroll-position.ts:9 | entità | lib/utils/note-scroll-position.ts::setNotePosition, lib/utils/note-scroll-position.ts::clearNotePositions, lib/boot.ts::clearStorage | lib/utils/note-scroll-position.ts::getAllPositions |
| cookie/app_engine_auth | browser-cookie | lib/boot.ts:87 | entità |  | lib/boot.ts::getStoredAccount |
| cookie/tracks | browser-cookie | lib/analytics/tracks.ts:36 | entità | lib/analytics/tracks.ts::setCookie | lib/analytics/tracks.ts::getCookie |
| filesystem/simplenote-main.log | log-file | desktop/logger/index.js:65 | filesystem | desktop/logger/index.js | desktop/logger/archiver.js::zipContents |
| filesystem/simplenote-logs.zip | zip-archive | desktop/logger/zip-logs.js:80, desktop/logger/archiver.js:38 | filesystem | desktop/logger/archiver.js::zipContents |  |
| filesystem/window-state.json | json-file | desktop/app.js:70 | filesystem | desktop/app.js::main | desktop/app.js::main |
| filesystem/notes-export-import | user-files | lib/utils/export/index.ts:9, desktop/evernote-import/index.js:87 | filesystem | lib/utils/export/index.ts::exportZipArchive | desktop/evernote-import/index.js::importNotes, lib/utils/import/simplenote/index.ts::SimplenoteImporter, lib/utils/import/text-files/index.ts::TextFileImporter |

## 13. Configuration

| what | key | at |
| --- | --- | --- |
| Loads config-local.json if present, falling back to config.json, injected via DefinePlugin as global config | webpack_runtime_config | webpack.config.js:11 |
| Encrypted production credentials at resources/secrets/config.json.enc decrypted to config-local.json | encrypted_release_config | Makefile:13 |
| GitHub Releases downloadUrl, changelogUrl, apiUrl, delay, and polling interval | desktop_updater_config | desktop/config-updater.json:2 |
| macOS DMG/ZIP, Windows NSIS, Linux AppImage/deb/rpm/tar.gz packaging and simplenote:// protocol scheme | electron_builder_config | electron-builder.json:1 |
| Unsigned Windows Store AppX packaging configuration | electron_builder_appx_config | electron-builder-appx.json:1 |
| Strict noEmit TypeScript config over lib/**/* (not run by build or CI) | typescript_config | tsconfig.json:1 |
| Babel transpilation presets for ES modules, React JSX, and TypeScript stripping | babel_config | babel.config.js:1 |
| Jest jsdom test runner config over desktop/, lib/, and scripts/ | jest_config | jest.config.js:1 |
| ESLint 9 flat config for JS/TS/React/Jest/Prettier | eslint_config | eslint.config.mjs:22 |
| Sets legacy-peer-deps=true globally for npm installs | npm_config | .npmrc:4 |
| Installs Ruby gems into vendor/bundle with 3 parallel jobs | bundler_config | .bundle/config:2 |
| Template listing the 6 App Store Connect and Fastlane match S3 signing variables | fastlane_env_template | fastlane/example.env:1 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | env | runner | scope | before | needs | in_daodan | configured_in | also_in | note | whole_system | port | port_in | surface | shell | launcher |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | simplenote@. |  |  | . | npm, test | ci | dichiarato | .buildkite/pipeline.yml:28 | npm test | Runs the Jest unit test suite in Buildkite CI. | `{"NODE_ENV": "test"}` | jest | unit | `[{"root": ".", "argv": [".buildkite/commands/install_node_dependencies.sh"], "declared_in": ".buildkite/pipeline.yml:26"}]` | `{"env": [{"name": "NODE_ENV", "at": ".buildkite/pipeline.yml:22"}], "tools": [{"name": "node", "at": ".nvmrc:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| tests | simplenote@. |  |  | . | npm, test | project | dichiarato | package.json:16 | "test": "make test" | Runs the Jest unit tests through the npm script wrapper. |  | jest | unit |  |  | not measured |  |  |  |  |  |  |  |  |  |
| tests | simplenote@. |  |  | . | make, test | project | dichiarato | Makefile:79 | test: | Runs the Makefile test target. |  | jest | unit |  |  | not measured |  |  |  |  |  |  |  |  |  |
| tests | simplenote@. |  | Makefile | . | npx, jest, --config=./jest.config.js | project | dichiarato | Makefile:80 | npx jest --config=./jest.config.js | Runs Jest with jsdom across desktop/, lib/, and scripts/. |  | jest | unit |  |  | not measured | jest.config.js:1 |  |  |  |  |  |  |  |  |
| prepares | simplenote@. |  |  | . | .buildkite/commands/install_node_dependencies.sh | ci | dichiarato | .buildkite/pipeline.yml:15 | .buildkite/commands/install_node_dependencies.sh | Installs pinned Node dependencies in CI with legacy peer dependency resolution. |  |  |  |  | `{"files": [{"name": "package-lock.json", "at": ".buildkite/commands/install_node_dependencies.sh:6"}], "tools": [{"name": "node", "at": ".nvmrc:1"}]}` | not measured |  | .buildkite/pipeline.yml:26, .buildkite/pipeline.yml:52, .buildkite/pipeline.yml:92, .buildkite/commands/package_windows.ps1:16 |  |  |  |  |  |  |  |
| prepares | simplenote@. |  | .buildkite/commands/install_node_dependencies.sh | . | npm, ci, --legacy-peer-deps | project | dichiarato | .buildkite/commands/install_node_dependencies.sh:6 | npm ci --legacy-peer-deps | Clean-installs Node dependencies from package-lock.json with --legacy-peer-deps. |  |  |  |  | `{"files": [{"name": "package-lock.json", "at": ".buildkite/commands/install_node_dependencies.sh:6"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| prepares | simplenote@. |  |  | . | make, install | project | dichiarato | Makefile:167 | install: node_modules | Prunes and installs root Node dependencies via Make. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | simplenote@. |  | Makefile | . | npm, install, --legacy-peer-deps | project | dichiarato | Makefile:174 | npm install --legacy-peer-deps | Installs root Node dependencies with --legacy-peer-deps. |  |  |  |  |  | not measured | .npmrc:4 | bin/deploy.sh:40 |  |  |  |  |  |  |  |
| prepares | simplenote@. |  |  | . | npm, install | project | dichiarato | docker-compose.yml:6 | command: npm install | Installs Node dependencies inside the legacy node:8.16.1 compose service. |  |  |  |  | `{"tools": [{"name": "docker", "at": "docker-compose.yml:5"}]}` | not measured |  |  | docker-compose.yml still pins node:8.16.1 whereas .nvmrc pins 24.22.3. |  |  |  |  |  |  |
| prepares | simplenote@. |  |  | . | git, config, --local, core.hooksPath, .githooks | project | dichiarato | package.json:21 | "prepare": "git config --local core.hooksPath .githooks" | Configures the local Git hooks directory to run the Prettier pre-commit hook. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | simplenote@. |  |  | . | make, decrypt_conf | ci | dichiarato | .buildkite/pipeline.yml:57 | make decrypt_conf | Decrypts resources/secrets/config.json.enc into config-local.json during CI packaging. |  |  |  |  | `{"env": [{"name": "CI", "at": "Makefile:210"}, {"name": "SECRETS_ENCRYPTION_KEY", "at": "Makefile:223"}], "files": [{"name": "resources/secrets/config.json.enc", "at": "Makefile:13"}], "tools": [{"name": "openssl", "at": "Makefile:216"}]}` | not measured |  | .buildkite/pipeline.yml:94, .buildkite/commands/package_windows.ps1:20 |  |  |  |  |  |  |  |
| prepares | simplenote@. |  |  | . | make, decrypt_conf | project | dichiarato | Makefile:219 | decrypt_conf: _pwd_prompt | Decrypts encrypted production Simperium and WPCC credentials into config-local.json (prompts interactively locally; uses SECRETS_ENCRYPTION_KEY in CI). |  |  |  |  | `{"files": [{"name": "resources/secrets/config.json.enc", "at": "Makefile:13"}], "tools": [{"name": "openssl", "at": "Makefile:216"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| prepares | simplenote@. |  |  | . | bundle, install | convention | dichiarato | Gemfile:1 | frozen_string_literal | Installs Ruby gems for Fastlane and RuboCop into vendor/bundle. |  |  |  |  | `{"tools": [{"name": "ruby", "at": ".ruby-version:1"}]}` | not measured | .bundle/config:2 |  |  |  |  |  |  |  |  |
| prepares | simplenote@. |  |  | . | bundle, exec, fastlane, configure_code_signing | ci | dichiarato | .buildkite/pipeline.yml:55 | bundle exec fastlane configure_code_signing | Downloads and configures macOS Developer ID signing certificates from AWS S3 via Fastlane match. |  |  |  | `[{"root": ".", "argv": ["install_gems"], "declared_in": ".buildkite/pipeline.yml:54"}]` | `{"env": [{"name": "MATCH_S3_ACCESS_KEY", "at": "fastlane/Fastfile:26"}, {"name": "MATCH_S3_SECRET_ACCESS_KEY", "at": "fastlane/Fastfile:27"}, {"name": "MATCH_PASSWORD", "at": "fastlane/Fastfile:28"}], "tools": [{"name": "ruby", "at": ".ruby-version:1"}]}` | not measured | fastlane/Fastfile:52 |  |  |  |  |  |  |  |  |
| prepares | simplenote@vip |  |  | vip | npm, install | convention | dichiarato | vip/package.json:14 | "dependencies": { | Installs Express and @automattic/vip-go dependencies for the VIP web server. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | simplenote@. |  |  | . | make, build | ci | dichiarato | .buildkite/pipeline.yml:59 | make build | Builds the production webpack renderer bundle dist/ in Buildkite CI. |  |  |  | `[{"root": ".", "argv": [".buildkite/commands/install_node_dependencies.sh"], "declared_in": ".buildkite/pipeline.yml:52"}, {"root": ".", "argv": ["make", "decrypt_conf"], "declared_in": ".buildkite/pipeline.yml:57"}]` |  | not measured |  | .buildkite/pipeline.yml:96, .buildkite/commands/package_windows.ps1:23 |  |  |  |  |  |  |  |
| builds | simplenote@. |  |  | . | npm, run, build | project | dichiarato | package.json:19 | "build": "make build" | Builds the webpack renderer bundle via the npm script wrapper. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | simplenote@. |  |  | . | make, build | project | dichiarato | Makefile:85 | build: | Compiles the shared web and Electron renderer bundle into dist/. |  |  |  |  | `{"env": [{"name": "NODE_ENV", "at": "Makefile:34"}, {"name": "SKIP_BUILD", "at": "Makefile:37"}]}` | not measured |  | bin/deploy.sh:53 |  |  |  |  |  |  |  |
| builds | simplenote@. |  | Makefile | . | npx, webpack, --mode, production, --config, ./webpack.config.js | project | dichiarato | Makefile:101 | npx webpack | Runs webpack to bundle lib/boot.ts, SCSS, Monaco editor assets, and lib/index.ejs into dist/. |  |  |  |  | `{"env": [{"name": "NODE_ENV", "at": "webpack.config.js:37"}, {"name": "SOURCEMAP", "at": "webpack.config.js:49"}]}` | not measured | webpack.config.js:36 |  |  |  |  |  |  |  |  |
| builds | simplenote@. |  |  | . | make, package-osx, SKIP_BUILD=true | ci | dichiarato | .buildkite/pipeline.yml:61 | make package-osx SKIP_BUILD=true | Packages, signs, and notarizes universal macOS DMG and ZIP releases in Buildkite CI. |  |  |  | `[{"root": ".", "argv": [".buildkite/commands/install_node_dependencies.sh"], "declared_in": ".buildkite/pipeline.yml:52"}, {"root": ".", "argv": ["bundle", "exec", "fastlane", "configure_code_signing"], "declared_in": ".buildkite/pipeline.yml:55"}, {"root": ".", "argv": ["make", "decrypt_conf"], "declared_in": ".buildkite/pipeline.yml:57"}, {"root": ".", "argv": ["make", "build"], "declared_in": ".buildkite/pipeline.yml:59"}]` | `{"env": [{"name": "APP_STORE_CONNECT_API_KEY_KEY_ID", "at": "after_sign_hook.js:41"}, {"name": "APP_STORE_CONNECT_API_KEY_ISSUER_ID", "at": "after_sign_hook.js:46"}, {"name": "APP_STORE_CONNECT_API_KEY_KEY", "at": "after_sign_hook.js:51"}, {"name": "PUBLISH", "at": "Makefile:58"}]}` | not measured | electron-builder.json:11 |  |  |  |  |  |  |  |  |
| builds | simplenote@. |  |  | . | make, package-osx | project | dichiarato | Makefile:157 | package-osx: build-if-changed | Builds and packages macOS DMG and ZIP installers using electron-builder. |  |  |  |  |  | not measured | electron-builder.json:11 |  |  |  |  |  |  |  |  |
| builds | simplenote@. |  |  | . | make, package-win32, SKIP_BUILD=true | ci | dichiarato | .buildkite/commands/package_windows.ps1:26 | make package-win32 SKIP_BUILD=true | Packages Azure-signed Windows NSIS .exe installers and unsigned Windows Store AppX packages in CI. |  |  |  | `[{"root": ".", "argv": ["bash", "./.buildkite/commands/install_node_dependencies.sh"], "declared_in": ".buildkite/commands/package_windows.ps1:16"}, {"root": ".", "argv": ["make", "decrypt_conf"], "declared_in": ".buildkite/commands/package_windows.ps1:20"}, {"root": ".", "argv": ["make", "build"], "declared_in": ".buildkite/commands/package_windows.ps1:23"}]` | `{"env": [{"name": "SIGNTOOL_PATH", "at": "scripts/azure-sign.cjs:13"}, {"name": "AZURE_CODE_SIGNING_DLIB", "at": "scripts/azure-sign.cjs:14"}, {"name": "AZURE_METADATA_JSON", "at": "scripts/azure-sign.cjs:15"}, {"name": "PUBLISH", "at": "Makefile:58"}]}` | not measured | electron-builder.json:50 |  |  |  |  |  |  |  |  |
| builds | simplenote@. |  |  | . | make, package-win32 | project | dichiarato | Makefile:148 | package-win32: | Packages Windows NSIS (.exe) and Store (.appx) installers via electron-builder. |  |  |  |  |  | not measured | electron-builder-appx.json:1 |  |  |  |  |  |  |  |  |
| builds | simplenote@. |  |  | . | make, package-linux, SKIP_BUILD=true | ci | dichiarato | .buildkite/pipeline.yml:98 | make package-linux SKIP_BUILD=true | Packages Linux AppImage, deb, rpm, and tar.gz releases in Buildkite CI. |  |  |  | `[{"root": ".", "argv": [".buildkite/commands/install_node_dependencies.sh"], "declared_in": ".buildkite/pipeline.yml:92"}, {"root": ".", "argv": ["make", "decrypt_conf"], "declared_in": ".buildkite/pipeline.yml:94"}, {"root": ".", "argv": ["make", "build"], "declared_in": ".buildkite/pipeline.yml:96"}]` | `{"env": [{"name": "PUBLISH", "at": "Makefile:58"}]}` | not measured | electron-builder.json:68 |  |  |  |  |  |  |  |  |
| builds | simplenote@. |  |  | . | make, package-linux | project | dichiarato | Makefile:161 | package-linux: build-if-changed | Builds and packages Linux AppImage, deb, rpm, and tar.gz installers. |  |  |  |  |  | not measured | electron-builder.json:68 |  |  |  |  |  |  |  |  |
| builds | simplenote@. |  |  | . | make, osx | project | dichiarato | Makefile:126 | osx: config-release build-if-changed | Builds an unpacked macOS application directory with electron-builder -m --dir. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | simplenote@. |  |  | . | make, linux | project | dichiarato | Makefile:130 | linux: config-release build-if-changed | Builds an unpacked Linux application directory with electron-builder -l --dir. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | simplenote@. |  |  | . | make, win32 | project | dichiarato | Makefile:134 | win32: config-release build-if-changed | Builds an unpacked Windows application directory with electron-builder -w --dir. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | simplenote@vip |  |  | vip | npm, run, build | project | dichiarato | vip/package.json:8 | "build": "exit 0" | No-op build hook required by WordPress VIP because dist/ is prebuilt before branch push. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| starts |  | Electron desktop shell |  | . | npm, run, dev | project | dichiarato | package.json:14 | "dev": "make dev" | Starts the webpack dev server on port 4000 and launches the Electron desktop app against it. |  |  |  |  |  | not measured |  |  | Also serves the web app directly at http://localhost:4000 in any browser. | yes | 4000 | Makefile:70 | webview |  |  |
| starts |  | Electron desktop shell |  | . | make, dev | project | dichiarato | Makefile:69 | dev: | Runs make dev-server with NODE_ENV=development DEV_SERVER=true and waits for http://localhost:4000 before launching Electron. |  |  |  |  |  | not measured |  |  |  | yes | 4000 | Makefile:70 | webview |  |  |
| starts | simplenote@. | Simplenote renderer |  | . | make, dev-server | project | dichiarato | Makefile:73 | dev-server: | Builds dist/ and starts webpack-dev-server with hot reload for the web renderer. |  |  |  |  | `{"env": [{"name": "HOST", "at": "Makefile:40"}, {"name": "PORT", "at": "Makefile:43"}]}` | not measured |  |  |  |  | 4000 | Makefile:43 | web |  |  |
| starts | simplenote@. | Simplenote renderer | Makefile | . | npx, webpack, serve, --config, ./webpack.config.js, --static, dist, --host, $HOST, --port, $PORT, --hot | project | dichiarato | Makefile:76 | npx webpack serve --config ./webpack.config.js | Starts webpack-dev-server serving the compiled renderer on HOST:PORT (default 0.0.0.0:4000). |  |  |  |  |  | not measured |  |  |  |  | 4000 | Makefile:43 | web | yes |  |
| starts | simplenote@. | Electron desktop shell |  | . | npm, start | project | dichiarato | package.json:15 | "start": "make start NODE_ENV=development" | Launches Electron via make start NODE_ENV=development loading dist/index.html over file:// (requires a prior make build). |  |  |  |  |  | not measured |  |  |  |  |  |  | webview |  |  |
| starts | simplenote@. | Electron desktop shell |  | . | make, start | project | dichiarato | Makefile:65 | start: | Runs the Makefile start target to launch Electron against dist/index.html or http://localhost:4000 when DEV_SERVER=true. |  |  |  |  | `{"env": [{"name": "NODE_ENV", "at": "Makefile:66"}, {"name": "DEV_SERVER", "at": "Makefile:66"}]}` | not measured |  |  |  |  |  |  | webview |  |  |
| starts | simplenote@. | Electron desktop shell | Makefile | . | npx, electron, ., --inspect, --watchDir=./desktop | project | dichiarato | Makefile:66 | npx electron . --inspect --watchDir=./desktop | Starts the Electron desktop application with inspector enabled. |  |  |  |  | `{"env": [{"name": "NODE_ENV", "at": "Makefile:66"}, {"name": "DEV_SERVER", "at": "Makefile:66"}]}` | not measured |  |  | Loads http://localhost:4000 when NODE_ENV=development and DEV_SERVER=true, otherwise file://dist/index.html. |  |  |  | webview |  |  |
| starts | simplenote@. | Simplenote renderer |  | . | npm, start | project | dichiarato | docker-compose.yml:13 | command: npm start | Legacy Docker Compose dev service that runs npm start (Electron) in node:8.16.1. |  |  |  |  | `{"tools": [{"name": "docker", "at": "docker-compose.yml:12"}]}` | not measured |  |  | Stale configuration; npm start now launches Electron rather than webpack-dev-server. |  |  |  | webview |  |  |
| starts | simplenote@vip | VIP web server |  | vip | node, ./webapp/index.js | project | dichiarato | vip/package.json:7 | "start": "node ./webapp/index.js" | Starts the WordPress VIP Express server serving static assets from dist/ on PORT (default 4000). |  |  |  |  | `{"env": [{"name": "PORT", "at": "vip/webapp/index.js:5"}]}` | not measured |  |  | Expects a built dist/ directory beside vip/webapp/index.js (assembled at deploy time by bin/deploy.sh). |  | 4000 | vip/webapp/index.js:5 | web |  |  |
| debug | simplenote@. | Electron desktop shell |  | . |  | project | dichiarato | .vscode/launch.json:5 | "name": "Debug Main Process" | Launches the Electron main process under the VS Code Node debugger. |  |  |  |  |  | not measured |  |  |  |  |  |  | webview |  | `{"tool": "vscode", "name": "Debug Main Process", "type": "node", "request": "launch", "runtimeExecutable": "${workspaceRoot}/node_modules/.bin/electron", "args": ["."]}` |
| debug | simplenote@. | Electron desktop shell |  | . | npx, electron, ., --inspect, --watchDir=./desktop | project | dichiarato | Makefile:66 | --inspect | Starts Electron with the V8 --inspect debugging protocol active on the main process. |  |  |  |  |  | not measured |  |  |  |  |  |  | webview |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | port_in | surface | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | simplenote@vip | VIP web server | vip | node, --inspect, ./webapp/index.js | proposal | proposto | Starts the VIP Express server under the Node inspector. | No debug script is declared for vip/; adding Node's standard --inspect flag to its start script attaches a debugger. | 4000 | vip/webapp/index.js:5 | web | vip/package.json:7, vip/webapp/index.js:5 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NODE_ENV | Selects development, test, or production mode for webpack, Electron devtools, logging, and Tracks analytics. | no | simplenote@. | tests, starts, builds, debug | webpack.config.js:37, desktop/env.js:3, desktop/app.js:101, desktop/logger/index.js:83, desktop/logger/namespaces/index.js:17, lib/analytics/index.ts:58, lib/utils/is-dev-config/index.ts:4 | no | Makefile:34 | `[{"where": "ci", "at": ".buildkite/pipeline.yml:11", "how": "literal"}, {"where": "ci", "at": ".buildkite/pipeline.yml:22", "how": "literal"}, {"where": "script", "at": "package.json:15", "how": "literal"}, {"where": "script", "at": "Makefile:70", "how": "literal"}, {"where": "script", "at": "bin/deploy.sh:53", "how": "literal"}]` |  |
| DEV_SERVER | Switches Electron from file://dist/index.html to the webpack dev server when set to 'true' in development. | no | simplenote@. | starts, debug | desktop/app.js:59 | no | Makefile:48 | `[{"where": "script", "at": "Makefile:70", "how": "literal"}]` | loading renderer from http://localhost:4000 instead of file://dist/index.html |
| HOST | Bind host address for webpack-dev-server (defaults to 0.0.0.0). | no | simplenote@. | starts | Makefile:76 | no | Makefile:40 |  |  |
| PORT | Listening HTTP port for webpack-dev-server and the VIP Express server (defaults to 4000). | no | simplenote@. | starts, debug | Makefile:76, vip/webapp/index.js:5 | no | vip/webapp/index.js:5 |  |  |
| SOURCEMAP | Overrides webpack devtool source map generation. | no | simplenote@. | builds | webpack.config.js:49 | no |  |  | custom webpack source-map mode |
| LOG_LEVEL | Winston log level for the Electron main process (defaults to 'warn'). | no | simplenote@. | starts, debug | desktop/logger/index.js:69 | no | desktop/logger/index.js:69 |  |  |
| APPIMAGE | Set by the Linux AppImage runtime; selects AutoUpdater instead of ManualUpdater. | no | simplenote@. | starts | desktop/updater/index.js:13 | no |  |  | automatic electron-updater on Linux AppImage builds |
| ELECTRON_ENABLE_LOGGING | Enables Electron stdout/stderr logging to the terminal during local development. | no | simplenote@. | starts, debug | README.md:17 | no |  | `[{"where": "docs", "at": "README.md:17", "how": "literal"}]` | printing Electron logs to terminal |
| SKIP_BUILD | Skips running webpack inside Makefile packaging targets when dist/ was already built. | no | simplenote@. | builds, release | Makefile:86 | no | Makefile:37 | `[{"where": "ci", "at": ".buildkite/pipeline.yml:61", "how": "literal"}, {"where": "ci", "at": ".buildkite/pipeline.yml:98", "how": "literal"}, {"where": "ci", "at": ".buildkite/commands/package_windows.ps1:26", "how": "literal"}]` |  |
| BUILDKITE_TAG | Git tag supplied by Buildkite; switches Makefile PUBLISH default from never to always. | no | simplenote@. | release | Makefile:57 | no |  |  | automatic publishing of electron-builder artifacts on Git tags |
| PUBLISH | Controls electron-builder -p publish behavior (never by default, always when BUILDKITE_TAG is set). | no | simplenote@. | builds, release | Makefile:150, Makefile:154, Makefile:158, Makefile:162 | no | Makefile:58 |  |  |
| SECRETS_ENCRYPTION_KEY | OpenSSL AES-256-CBC passphrase decrypting resources/secrets/config.json.enc into config-local.json in CI. | yes | simplenote@. | prepares, release | Makefile:223 | yes |  |  |  |
| APP_STORE_CONNECT_API_KEY_KEY_ID | App Store Connect API Key ID used for macOS notarization and non-readonly Fastlane match. | yes | simplenote@. | release | after_sign_hook.js:41, fastlane/Fastfile:35 | yes |  | `[{"where": "template", "at": "fastlane/example.env:4", "how": "empty"}]` |  |
| APP_STORE_CONNECT_API_KEY_ISSUER_ID | App Store Connect API Issuer ID used for macOS notarization and Fastlane. | yes | simplenote@. | release | after_sign_hook.js:46, fastlane/Fastfile:36 | yes |  | `[{"where": "template", "at": "fastlane/example.env:5", "how": "empty"}]` |  |
| APP_STORE_CONNECT_API_KEY_KEY | App Store Connect private .p8 key material written transiently during macOS notarization. | yes | simplenote@. | release | after_sign_hook.js:7, fastlane/Fastfile:37 | yes |  | `[{"where": "template", "at": "fastlane/example.env:6", "how": "empty"}]` |  |
| MATCH_PASSWORD | Passphrase decrypting macOS Developer ID certificates stored by Fastlane match. | yes | .@bundler | prepares, release | fastlane/Fastfile:28 | yes |  | `[{"where": "template", "at": "fastlane/example.env:7", "how": "empty"}]` |  |
| MATCH_S3_ACCESS_KEY | AWS S3 access key for the a8c-fastlane-match certificate bucket. | yes | .@bundler | prepares, release | fastlane/Fastfile:26 | yes |  | `[{"where": "template", "at": "fastlane/example.env:8", "how": "empty"}]` |  |
| MATCH_S3_SECRET_ACCESS_KEY | AWS S3 secret key for the a8c-fastlane-match certificate bucket. | yes | .@bundler | prepares, release | fastlane/Fastfile:27 | yes |  | `[{"where": "template", "at": "fastlane/example.env:9", "how": "empty"}]` |  |
| SIGNTOOL_PATH | Path to Windows signtool.exe configured by setup_azure_trusted_signing.ps1 for Azure Artifact Signing. | no | simplenote@. | release | scripts/azure-sign.cjs:13, .buildkite/commands/package_windows.ps1:8 | yes |  |  |  |
| AZURE_CODE_SIGNING_DLIB | Path to Azure.CodeSigning.Dlib.dll passed to signtool during Windows NSIS signing. | no | simplenote@. | release | scripts/azure-sign.cjs:14 | yes |  |  |  |
| AZURE_METADATA_JSON | Path to the Azure Artifact Signing metadata JSON file passed to signtool /dmdf. | no | simplenote@. | release | scripts/azure-sign.cjs:15 | yes |  |  |  |
| AZURE_TIMESTAMP_SERVER | Optional RFC 3161 timestamp server URL overriding http://timestamp.acs.microsoft.com. | no | simplenote@. | release | scripts/azure-sign.cjs:38 | no | scripts/azure-sign.cjs:17 |  |  |
| FASTLANE_USER | Apple Developer account email assigned to ENV['FASTLANE_USER'] by the unused Fastlane helper prompt_user_for_app_store_connect_credentials. | no | .@bundler | release | fastlane/lib/helpers.rb:47 | no |  | `[{"where": "script", "at": "fastlane/lib/helpers.rb:47", "how": "reference"}]` |  |
| CI | Indicates CI execution, switching decrypt_conf to non-interactive SECRETS_ENCRYPTION_KEY and enforcing Windows signing. | no | simplenote@. | prepares, release | Makefile:210, scripts/azure-sign.cjs:93 | no |  |  |  |
| HOME | User home directory used to locate ~/.a8c-apps/simplenote-electron.env for macOS notarization. | no | simplenote@. | release | after_sign_hook.js:28 | no |  |  |  |
| IMAGE_ID | Buildkite macOS Xcode VM image identifier derived from .xcode-version. | no |  | release | .buildkite/pipeline.yml:47 | no |  | `[{"where": "script", "at": ".buildkite/shared-pipeline-vars:11", "how": "reference"}]` |  |
| CI_TOOLKIT_PLUGIN | Pinned automattic/a8c-ci-toolkit Buildkite plugin reference interpolated into packaging steps. | no |  | release | .buildkite/pipeline.yml:49, .buildkite/pipeline.yml:73, .buildkite/pipeline.yml:89 | no |  | `[{"where": "script", "at": ".buildkite/shared-pipeline-vars:12", "how": "reference"}]` |  |
| NVM_PLUGIN | Pinned automattic/nvm Buildkite plugin reference installing Node from .nvmrc across all CI steps. | no |  | tests, builds, release | .buildkite/pipeline.yml:13, .buildkite/pipeline.yml:24, .buildkite/pipeline.yml:50, .buildkite/pipeline.yml:74, .buildkite/pipeline.yml:90 | no |  | `[{"where": "script", "at": ".buildkite/shared-pipeline-vars:13", "how": "reference"}]` |  |
| BUILDKITE_PLUGINS_ALWAYS_CLONE_FRESH | Buildkite agent setting forcing fresh clones of CI plugins. | no |  | tests, builds, release | .buildkite/pipeline.yml:2 | no |  | `[{"where": "ci", "at": ".buildkite/pipeline.yml:2", "how": "literal"}]` |  |

## 17. Logins

| unit | interface | method | has | what | external | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Simplenote renderer | form | className="login__form" | Default email-first sign-in: requests a 6-character code from app.simplenote.com and exchanges it for a Simperium sync_token. | Simplenote backend | lib/auth/index.tsx:217 | lib/boot-without-auth.tsx:169 | `{"from": "external", "env": [], "documented_in": "README.md:9"}` | Email login code sign-in, Note creation and editing, Full-text and tag search, Real-time Simperium synchronization and local persistence |
|  | Simplenote renderer | form | id="login__field-password" | Manual email and password sign-in verified directly via SimperiumAuth.authorize. | Simperium | lib/auth/index.tsx:331 | lib/boot-without-auth.tsx:90 | `{"from": "external", "env": [], "documented_in": "README.md:9"}` | Password sign-in, Note creation and editing, Real-time Simperium synchronization and local persistence |
|  | Electron desktop shell | external provider | wpcc-button | WordPress.com OAuth2 (WPCC) login available in Electron, opening the system browser and returning to simplenote://auth. | Wordpress.com | lib/auth/index.tsx:403 | lib/auth/index.tsx:566 | `{"from": "external", "env": [], "documented_in": "README.md:9"}` | WordPress.com OAuth sign-in, Note creation and editing |
|  | Simplenote renderer | token | cookie?.token && cookie?.email | Hosted web mode reads token and email cookies set by Simplenote App Engine at app.simplenote.com. | Simplenote backend | lib/boot.ts:88 | lib/boot.ts:88 | `{"from": "external", "env": [], "documented_in": "README.md:9"}` | Web session bootstrap from App Engine cookies, Note creation and editing |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Documentation files (docs/, README.md, AGENTS.md, CLAUDE.md, CONTRIBUTING.md, LICENSE.md, RELEASE-NOTES.md, TESTING-CHECKLIST.md) | Documentation only; not part of the runtime system architecture. |
| config.json and encrypted production credentials in resources/secrets/config.json.enc | config.json holds development Simperium credentials whose values were not inspected; production credentials are encrypted and decrypted at build time into gitignored config-local.json. |
| Hosted App Engine shell providing window.webConfig.signout and login pages on app.simplenote.com | Lives in a separate Automattic repository outside this checkout; referenced only by URLs and window.webConfig hooks in lib/boot.ts. |
| External Buildkite toolkit scripts (install_gems and setup_azure_trusted_signing.ps1) | Provided by the external automattic/a8c-ci-toolkit Buildkite plugin outside this repository. |
| Legacy IndexedDB databases (ghost, simplenote) and localStorage queues (localQueue:*) deleted on logout | Only cleared by lib/boot.ts:clearStorage for backward cleanup; no code in this commit writes to them. |
| TypeScript static type-checking | tsconfig.json sets noEmit true over lib/**/*, but neither build, lint, nor CI executes tsc; Babel strips types during webpack bundling. |

### Of the graph

| what | why | class |
| --- | --- | --- |
| Individual interactive React UI controls across lib/ (approx. 125 TSX component files) | Entry points enumerate all top-level screens, dialogs, main entries, Electron IPC routes, lifecycle/Simperium events, CI steps, and all 26 Jest test files; individual buttons and keyboard shortcuts are not listed one by one. | not_enumerated |
| Legacy IndexedDB databases (ghost, simplenote) and localStorage keys (lastSyncedTime, localQueue:note, localQueue:preferences, localQueue:tag) | Deleted by lib/boot.ts:clearStorage on logout for backward cleanup, with no active writers in this commit. | legacy_stores |
| Writer of cookie/app_engine_auth (token and email cookies) | Set by the external Simplenote App Engine server on app.simplenote.com outside this repository. | external_writer |
| Values inside config.json and resources/secrets/config.json.enc | Credential values are never read or copied; only key names and loader paths are recorded. | encrypted_config |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| simplenote@. | No automated browser or Electron E2E UI tests exist for the desktop or web interfaces | All 26 Jest tests run under jsdom; manual verification uses TESTING-CHECKLIST.md. | no_ui_tests |
| simplenote@. | The vip/ web server module has no tests | vip/ contains only package.json and the 9-line Express static host vip/webapp/index.js. | no_tests |
| simplenote@. | Linting (npm run lint, make lint, make lint-js, make lint-scss, Buildkite Lint step), formatting (npm run format, make format, .githooks/pre-commit pretty-quick), web deployment (npm run deploy, ./bin/deploy.sh), and config encryption (make encrypt_conf) | Lint, format, deploy, and secret-encryption commands are outside the five command kinds. | other_kind |
| .@bundler | RuboCop Ruby linting (configured by Gemfile and .rubocop.yml) | Linting is outside the five command kinds. | other_kind |
| simplenote@. | No seeded or self-registerable test account is available for local exploration | README.md:9 and AGENTS.md:37 note that local development requires a pre-existing account on Automattic's test server or decrypted production credentials because email-first signup cannot create accounts in the test database. | no_test_account |
| simplenote@. | Real Simperium, Simplenote backend, WordPress.com, Apple Developer, AWS S3, and Azure Artifact Signing accounts | Authentication, real-time note sync, macOS signing/notarization, and Windows code signing all rely on external Automattic and cloud accounts. | external_account_required |
| simplenote@. | Development Simperium credentials in config.json (app_id, app_key), inline config JSON in bin/deploy.sh:46, and hardcoded Sentry DSN in lib/state/analytics/middleware.ts:64 | Values in config.json were never inspected or copied; only key names and file locations are cited. | secret_in_source |
| simplenote@. | Buildkite plugin automattic/a8c-ci-toolkit scripts (install_gems, setup_azure_trusted_signing.ps1), ~/.a8c-apps/simplenote-electron.env, and external App Engine host app.simplenote.com | Referenced by CI, after_sign_hook.js, fastlane/Fastfile, and lib/boot.ts but defined outside this checkout. | outside_repository |
| simplenote@. | System-level packaging prerequisites across OSes (rpm, icnsutils on Linux; mono, wine, makensis on macOS for Windows; Chocolatey make on Windows) | Documented in README.md:42, docs/packaging.md, and .buildkite/commands/package_windows.ps1:14 as host prerequisites outside the npm/Bundler manifests. | not_established |
| simplenote@vip | No dedicated tests command declared for simplenote@vip. | Root orchestration or workspace commands run at whole_system level; no module-scoped command is declared. | no_tests |
