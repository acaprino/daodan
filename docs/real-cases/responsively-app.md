# Responsively App (`responsively-app`)

Written by `python tests/references/case_pages.py` from the references in `examples/responsively-app/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/responsively-org/responsively-app |
| commit | 048d018de294791dab42e628269844dfb6471a0a |
| licence | AGPL-3.0-only |
| why | Electron app for previewing web layouts across devices. The browser extension opens the current page with an operating-system protocol, and the independent MCP bootstrap resolves a bridge bundled inside the installed desktop app. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 7 |
| flows | 3 |
| flow steps | 6 |
| modules | 4 |
| entry points | 5 |
| routes joined to callers | 0 |
| external calls | 0 |
| stores | 0 |
| declared commands | 15 |
| proposed commands | 1 |
| environment variables | 2 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | members | proof |
| --- | --- | --- | --- | --- | --- | --- |
| Responsively App | altro |  |  | Responsive web development desktop browser, extension, and MCP helper. | . | `[{"at": "desktop-app/src/main/main.ts:263", "has": "new BrowserWindow("}]` |
| Frontend developer | attore | external |  | Starts the app and previews a page at several device sizes. |  | `[{"at": "CONTRIBUTING.md:51", "has": "yarn dev"}]` |
| Responsively desktop app | applicazione |  | Responsively App | Hosts the Electron window and routes deep links into the main window. | desktop-app/src/main | `[{"at": "desktop-app/src/main/main.ts:263", "has": "new BrowserWindow("}]` |
| Desktop preview webviews | schermata |  | Responsively desktop app | Renders and configures a webview for each preview device. | desktop-app/src/renderer | `[{"at": "desktop-app/src/renderer/components/Previewer/Device/useWebviewLifecycle.ts:17", "has": "webview.addEventListener('dom-ready'"}]` |
| Browser extension | applicazione |  | Responsively App | Sends the active browser tab to the desktop via a protocol link. | browser-extension/src | `[{"at": "browser-extension/src/popup.js:37", "has": "responsively://"}]` |
| MCP bootstrap | funzionalità |  | Responsively App | Loads the built-in stdio bridge from the installed app. | responsively-mcp | `[{"at": "responsively-mcp/index.js:61", "has": "require(entry)"}]` |
| MCP client | attore | external |  | Starts the documented stdio bootstrap from an MCP client. |  | `[{"at": "responsively-mcp/README.md:32", "has": "@responsively/mcp"}]` |

## 4. Flows

### Start the Electron preview app

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Frontend developer, Responsively desktop app, Desktop preview webviews |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Frontend developer | Runs the contributor's dev command from desktop-app. |

**Effects**

| node | what |
| --- | --- |
| Desktop preview webviews | Shows the React preview UI in the Electron window. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Frontend developer | Responsively desktop app | Start the live desktop development workflow | attiva | CONTRIBUTING.md:51 | yarn dev |
| 2 | Responsively desktop app | Desktop preview webviews | Load the renderer in the desktop window | attiva | desktop-app/src/main/main.ts:291 | mainWindow.loadURL( |

### Open an active browser tab in the preview app

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browser extension, Responsively desktop app, Desktop preview webviews |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Browser extension | Clicks the browser helper for an active tab. |

**Effects**

| node | what |
| --- | --- |
| Desktop preview webviews | Opens the validated page URL in the desktop preview. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser extension | Responsively desktop app | Send the browser tab as a native protocol link | chiama | browser-extension/src/popup.js:37 | responsively:// |
| 2 | Responsively desktop app | Desktop preview webviews | Route the accepted link into the main window | attiva | desktop-app/src/main/main.ts:373 | openUrl(actualURL, mainWindow) |

### Resolve the installed stdio bridge

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | MCP client, MCP bootstrap, Responsively desktop app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | MCP client | Runs the published bootstrap through npx. |

**Effects**

| node | what |
| --- | --- |
| Responsively desktop app | Uses the bridge distributed with the local desktop app. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | MCP client | MCP bootstrap | Launch the documented MCP bootstrap | attiva | responsively-mcp/README.md:32 | @responsively/mcp |
| 2 | MCP bootstrap | Responsively desktop app | Load the bridge entry from the installed application | chiama | responsively-mcp/index.js:61 | require(entry) |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | desktop-app | desktop-app/package.json |
| npm-package | browser-extension | browser-extension/package.json |
| npm-package | responsively-mcp | responsively-mcp/package.json |
| npm-package | desktop-app/release/app | desktop-app/release/app/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Responsively-App | module | app | webview | yes | desktop-app | yarn | desktop-app/package.json | desktop-app/yarn.lock | typescript, javascript | Electron, React, Webpack, Vitest, Playwright, Electron Builder | Electron desktop browser that shows a web page in many device viewports at once for responsive development. |
| Responsively-Helper | module | plugin |  | no | browser-extension | npm | browser-extension/package.json | browser-extension/package-lock.json | javascript | Manifest V3, React, Webpack | Browser extension that opens the current page in Responsively App. |
| @responsively/mcp | module | service |  | yes | responsively-mcp | npm | responsively-mcp/package.json |  | javascript | Node.js, MCP stdio | Stdio MCP server bootstrap that finds the installed Responsively App and runs its bundled MCP bridge. |
| ResponsivelyApp | support | config |  | no | desktop-app/release/app | yarn | desktop-app/release/app/package.json | desktop-app/release/app/yarn.lock | javascript | Electron Builder | Release manifest of the packaged Electron app, holding its native dependencies for electron-builder. |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| dependency | Responsively-App | ResponsivelyApp | desktop-app/package.json:33 | packaging |
| codegen | Responsively-Helper | Responsively-App | browser-extension/src/popup.js:37 | native protocol |
| assets | @responsively/mcp | Responsively-App | responsively-mcp/index.js:61 | loads bundled bridge |

## 8. External services and projects

None.

## 9. Entry points

### main

| name | module | at |
| --- | --- | --- |
| Desktop main entry | Responsively-App | desktop-app/package.json:25 |
| Extension popup | Responsively-Helper | browser-extension/src/popup.js:28 |
| Stdio bootstrap | @responsively/mcp | responsively-mcp/index.js:45 |

### server

| name | module | at | port |
| --- | --- | --- | --- |
| Local renderer development server | Responsively-App | desktop-app/.erb/configs/webpack.config.renderer.dev.ts:20 | 1212 |

### test

| name | module | at |
| --- | --- | --- |
| Bridge resolution tests | @responsively/mcp | responsively-mcp/test/resolve.test.mjs |

## 10. Routes and their callers

None.

## 11. Calls to external services

None.

## 12. Stores

None.

## 13. Configuration

| name | at |
| --- | --- |
| Renderer dev port override | desktop-app/.erb/configs/webpack.config.renderer.dev.ts:20 |
| Electron native startup orchestrated by webpack | desktop-app/.erb/configs/webpack.config.renderer.dev.ts:219 |
| Custom install path | responsively-mcp/lib/resolve.js:48 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | before | surface | interactive | port | port_in | runner | scope | also_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | Responsively-App |  | desktop-app | yarn | project | dichiarato | CONTRIBUTING.md:45 | yarn | Installs the desktop dependencies and prepares the Electron native runtime. | not measured | yes |  |  |  |  |  |  |  |  |
| prepares | Responsively-App |  | desktop-app | yarn, install, --network-timeout, 120000 | ci | dichiarato | .github/workflows/test.yml:37 | yarn install --network-timeout 120000 | Installs desktop dependencies with the timeout used in CI. | not measured |  |  |  |  |  |  |  |  |  |
| starts | Responsively-App | Responsively desktop app | desktop-app | yarn, dev | project | dichiarato | CONTRIBUTING.md:51 | yarn dev | Runs the renderer development server, launches Electron and enables live reload. | not measured | yes | `[{"root": "desktop-app", "argv": ["yarn"], "declared_in": "CONTRIBUTING.md:45"}]` | webview | yes | 1212 | desktop-app/.erb/configs/webpack.config.renderer.dev.ts:20 |  |  |  |
| starts | Responsively-App |  | desktop-app | yarn, run, start:renderer | project | dichiarato | desktop-app/package.json:41 | webpack serve | Starts the internal webpack dev server, which launches preload and Electron children in its middleware. | not measured |  | `[{"root": "desktop-app", "argv": ["yarn"], "declared_in": "CONTRIBUTING.md:45"}]` | webview |  | 1212 | desktop-app/.erb/configs/webpack.config.renderer.dev.ts:20 |  |  |  |
| builds | Responsively-App |  | desktop-app | yarn, build | project | dichiarato | CONTRIBUTING.md:60 | yarn build | Builds main, renderer and packaged MCP components. | not measured | yes | `[{"root": "desktop-app", "argv": ["yarn"], "declared_in": "CONTRIBUTING.md:45"}]` |  |  |  |  |  |  |  |
| builds | Responsively-App |  | desktop-app | yarn, run, package | ci | dichiarato | .github/workflows/test.yml:96 | yarn run package | Builds desktop distribution artifacts with Electron Builder. | not measured |  | `[{"root": "desktop-app", "argv": ["yarn", "install", "--network-timeout", "120000"], "declared_in": ".github/workflows/test.yml:37"}]` |  |  |  |  |  |  |  |
| tests | Responsively-App |  | desktop-app | yarn, test | ci | dichiarato | .github/workflows/test.yml:46 | yarn test | Runs the desktop Vitest suite. | not measured |  | `[{"root": "desktop-app", "argv": ["yarn", "install", "--network-timeout", "120000"], "declared_in": ".github/workflows/test.yml:37"}]` |  |  |  |  | Vitest | unit |  |
| tests | Responsively-App |  | desktop-app | yarn, test:e2e | ci | dichiarato | .github/workflows/test.yml:54 | yarn test:e2e | Runs Playwright end-to-end checks for the packaged app workflow. | not measured |  | `[{"root": "desktop-app", "argv": ["yarn", "install", "--network-timeout", "120000"], "declared_in": ".github/workflows/test.yml:37"}]` | webview |  |  |  | Playwright | ui |  |
| debug | Responsively-App |  | desktop-app | yarn, run, test:e2e:debug | project | dichiarato | desktop-app/package.json:48 | playwright test --config=e2e/playwright.config.ts --debug | Opens Playwright's interactive debugger for the desktop end-to-end suite. | not measured |  | `[{"root": "desktop-app", "argv": ["yarn"], "declared_in": "CONTRIBUTING.md:45"}]` | webview |  |  |  |  |  |  |
| prepares | Responsively-Helper |  | browser-extension | npm, ci | project | dichiarato | browser-extension/README.md:8 | npm ci | Installs locked dependencies for the browser helper. | not measured | yes |  |  |  |  |  |  |  | .github/workflows/publish-extension.yml:32 |
| builds | Responsively-Helper |  | browser-extension | npm, run, start | project | dichiarato | browser-extension/README.md:9 | npm run start | Runs webpack in watch mode and refreshes the browser extension files in dist. | not measured | yes | `[{"root": "browser-extension", "argv": ["npm", "ci"], "declared_in": "browser-extension/README.md:8"}]` |  |  |  |  |  |  |  |
| builds | Responsively-Helper |  | browser-extension | npm, run, build | project | dichiarato | browser-extension/README.md:10 | npm run build | Builds a production browser extension into dist. | not measured | yes | `[{"root": "browser-extension", "argv": ["npm", "ci"], "declared_in": "browser-extension/README.md:8"}]` |  |  |  |  |  |  | .github/workflows/publish-extension.yml:35 |
| starts | Responsively-Helper | Browser extension | browser-extension | npx, web-ext, run, --source-dir=dist | project | dichiarato | browser-extension/README.md:15 | npx web-ext run --source-dir=dist | Loads the prepared extension into Firefox. | not measured | yes | `[{"root": "browser-extension", "argv": ["npm", "ci"], "declared_in": "browser-extension/README.md:8"}, {"root": "browser-extension", "argv": ["npm", "run", "build"], "declared_in": "browser-extension/README.md:10"}]` | web | yes |  |  |  |  |  |
| tests | @responsively/mcp |  | responsively-mcp | npm, test | ci | dichiarato | .github/workflows/test.yml:50 | npm test | Runs the independent bootstrap tests with the Node.js test runner. | not measured |  |  |  |  |  |  | node --test | unit |  |
| builds | Responsively-Helper |  | browser-extension | npm, run, package | project | dichiarato | browser-extension/README.md:12 | npm run package | Build the browser extension archive from dist without submitting it to a browser store. | not measured | yes | `[{"root": "browser-extension", "argv": ["npm", "ci"], "declared_in": "browser-extension/README.md:8"}, {"root": "browser-extension", "argv": ["npm", "run", "build"], "declared_in": "browser-extension/README.md:10"}]` |  |  |  |  |  |  | .github/workflows/publish-extension.yml:41 |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | @responsively/mcp | responsively-mcp | node, index.js | proposal | proposto | Runs the stdio MCP bootstrap from the checkout. | The manifest names index.js as the binary and no script starts it. | responsively-mcp/package.json:37 | not measured |

## 16. Environment variables and credentials

| name | what | units | secret | required | read_in | default_in | used_for | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PORT | Overrides the development renderer server port. | Responsively-App | no | no | desktop-app/.erb/configs/webpack.config.renderer.dev.ts:20, desktop-app/.erb/scripts/check-port-in-use.js:4 | desktop-app/.erb/configs/webpack.config.renderer.dev.ts:20 | starts |  |
| RESPONSIVELY_APP_PATH | Overrides automatic discovery of the installed desktop application. | @responsively/mcp | no | no | responsively-mcp/lib/resolve.js:48 |  | starts | `[{"where": "docs", "how": "literal", "at": "responsively-mcp/README.md:115"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Published integration bootstrap requires a desktop install. | The bootstrap resolves a bridge distributed with the installed desktop app. The standalone npm package does not contain the bridge. |

### Of the graph

| what | why |
| --- | --- |
| Published integration bootstrap requires a desktop install. | The bootstrap resolves a bridge distributed with the installed desktop app. The standalone npm package does not contain the bridge. |

### Of the commands

| what | why | class |
| --- | --- | --- |
| Standalone type and lint checks | The test workflow invokes them separately from Vitest and Playwright. | other_kind |
| Basic local preview and browser helper | The app opens local or remote pages without a project account. | no_login |
| Standalone browser extension lint | browser-extension/README.md:11 declares npm run lint to validate dist with web-ext. It is separate from tests and packaging. | other_kind |
