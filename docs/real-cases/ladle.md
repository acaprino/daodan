# Ladle workspace (`ladle`)

Written by `python tests/references/case_pages.py` from the references in `examples/ladle/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/tajo/ladle |
| commit | 592a3fc3bb83a2fe945cb0d8ab2c3ef35d19bc3e |
| licence | MIT |
| why | React story browser with a Node CLI and programmatic API, local Vite development and production preview, and a pnpm workspace containing examples, docs and browser-test fixtures. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 17 |
| flows | 8 |
| flow steps | 35 |
| modules | 16 |
| entry points | 7 |
| routes joined to callers | 1 |
| external calls | 1 |
| stores | 2 |
| declared commands | 96 |
| proposed commands | 1 |
| environment variables | 9 |
| of which secret | 2 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | proof | members | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ladle workspace | applicazione |  |  | Private workspace coordinates the published React package, story examples, documentation site and browser fixtures. | `[{"at": "package.json:8", "has": "\"private\": true"}]` | . |  |  |  |  |
| Component developer | attore | external |  | Starts a catalogue with project-local React stories and selects stories to inspect. | `[{"at": "README.md:37", "has": "pnpm ladle serve"}]` |  |  |  |  |  |
| Web browser | dispositivo | external |  | Loads the local web catalogue, hosts browser storage and runs Playwright page actions. | `[{"at": "packages/ladle/lib/app/src/index.tsx:6", "has": "document.getElementById(\"ladle-root\")"}]` |  |  |  |  |  |
| Ladle CLI and API | funzionalità |  | Ladle workspace | The published binary and JavaScript subpath exports dispatch development, build, preview and metadata tasks. | `[{"at": "packages/ladle/package.json:28", "has": "\"ladle\": \"./lib/cli/cli.js\""}]` | packages/ladle/lib/cli, packages/ladle/api |  |  |  |  |
| Project configuration | funzionalità |  | Ladle workspace | CLI and programmatic parameters and optional .ladle configuration override defaults. User Vite settings also contribute. | `[{"at": "packages/ladle/lib/cli/apply-cli-config.js:24", "has": "merge(config, params)"}]` | packages/ladle/lib/cli/apply-cli-config.js, packages/ladle/lib/cli/load-config.js, packages/ladle/lib/shared/default-config.js |  |  |  |  |
| Consumer story files | filesystem |  | Ladle workspace | Checked-in example stories and browser fixtures stand in for the consumer's matching JS, TSX and MDX files. | `[{"at": "packages/ladle/lib/shared/default-config.js:7", "has": "src/**/*.stories.{js,jsx,ts,tsx,mdx}"}]` | packages/example/src, e2e |  |  |  |  |
| Development server | funzionalità |  | Ladle workspace | Koa serves the Vite middleware, metadata handler and client reload lifecycle on a configurable local port. | `[{"at": "packages/ladle/lib/cli/vite-dev.js:94", "has": "app.use(connectToKoa(vite.middlewares))"}]` | packages/ladle/lib/cli/vite-dev.js, packages/ladle/lib/cli/open-browser.js |  |  |  |  |
| Ladle story discovery | funzionalità |  | Ladle workspace | Scans the story glob and parses static exports with Babel, converting MDX stories before extraction. Generates a virtual catalogue with lazy story imports. | `[{"at": "packages/ladle/lib/cli/vite-plugin/vite-plugin.js:111", "has": "getGeneratedList(entryData, configFolder, config)"}]` | packages/ladle/lib/cli/vite-plugin |  |  |  |  |
| Ladle story browser | schermata |  | Ladle workspace | React renders the story picker and selected lazy story. Selection updates the browser URL and the story exposes a load marker. | `[{"at": "packages/ladle/lib/app/src/index.tsx:9", "has": "root.render(<App />)"}]` | packages/ladle/lib/app |  |  |  |  |
| Story addons | funzionalità |  | Ladle workspace | Configurable addons provide story controls, source, display modes and opt-in accessibility checks. | `[{"at": "packages/ladle/lib/app/src/app.tsx:199", "has": "<AddonPanel globalState={globalState}"}]` | packages/ladle/lib/app/src/addons, packages/ladle/lib/app/src/addon-panel.tsx |  |  |  |  |
| Browser settings storage | entità |  | Ladle workspace | LocalStorage preserves the sidebar width under a key namespaced to Ladle's app ID. | `[{"at": "packages/ladle/lib/app/src/local-storage.tsx:8", "has": "ladle-settings-"}]` | packages/ladle/lib/app/src/local-storage.tsx |  |  |  |  |
| Production build and preview | funzionalità |  | Ladle workspace | Build bundles static assets and writes metadata. Preview uses Vite to serve an existing output directory with its own port. | `[{"at": "packages/ladle/lib/cli/vite-preview.js:49", "has": "await preview(viteConfig)"}]` | packages/ladle/lib/cli/build.js, packages/ladle/lib/cli/preview.js, packages/ladle/lib/cli/vite-prod.js, packages/ladle/lib/cli/vite-preview.js |  |  |  |  |
| Static catalogue and metadata | filesystem |  | Ladle workspace | Build writes a static site and meta.json under the configured output directory. | `[{"at": "packages/ladle/lib/cli/build.js:31", "has": "config.outDir, \"meta.json\""}]` | packages/ladle/lib/cli/build.js, packages/ladle/lib/cli/vite-prod.js |  |  |  |  |
| Unit and browser tests | funzionalità |  | Ladle workspace | Vitest covers story parsing and metadata. Playwright launches fixtures against the development server and the built preview. | `[{"at": "e2e/playwright-config/src/index.ts:32", "has": "command: getCommand(process.env.TYPE)"}]` | packages/ladle/tests, e2e |  |  |  |  |
| Github Actions | servizio o API | external |  | Installs workspace dependencies and Playwright browsers, then runs checks, build and tests on Windows and Ubuntu. | `[{"at": ".github/workflows/ci.yml:52", "has": "run: pnpm test"}]` |  | github.actions | provider | Workspace build and browser test automation | GitHub Actions workflow |
| Documentation website | funzionalità |  | Ladle workspace | The separate Docusaurus workspace serves documentation and enables hosted DocSearch. | `[{"at": "packages/website/package.json:7", "has": "\"start\": \"docusaurus start\""}]` | packages/website |  |  |  |  |
| Algolia | servizio o API | external |  | Hosted documentation search configured in the website workspace. | `[{"at": "packages/website/docusaurus.config.js:25", "has": "algolia:"}]` |  | algolia | provider | Documentation search | Docusaurus DocSearch |

## 4. Flows

### Serve a local story catalogue

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Component developer, Ladle CLI and API, Project configuration, Development server, Web browser, Ladle story browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Component developer | The developer runs the example's serve script or invokes Ladle in a consumer project. |

**Effects**

| node | what |
| --- | --- |
| Web browser | The browser opens the development catalogue when browser launch is enabled. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Component developer | Ladle CLI and API | Launch the workspace example | chiama | packages/example/package.json:7 | "serve": "ladle serve" |
| 2 | Ladle CLI and API | Project configuration | Resolve effective Ladle options | chiama | packages/ladle/lib/cli/serve.js:14 | await applyCLIConfig(params) |
| 3 | Project configuration | Ladle CLI and API | Merged project options | trasferisce | packages/ladle/lib/cli/apply-cli-config.js:24 | merge(config, params) |
| 4 | Ladle CLI and API | Development server | Start Vite middleware and the local HTTP server | chiama | packages/ladle/lib/cli/serve.js:15 | await viteDev(config, configFolder) |
| 5 | Development server | Web browser | Open the bound server URL if configured | attiva | packages/ladle/lib/cli/vite-dev.js:130 | openBrowser(serverUrl) |
| 6 | Web browser | Ladle story browser | Mount the React story browser | attiva | packages/ladle/lib/app/src/index.tsx:9 | root.render(<App />) |

### Discover and render a story

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Ladle story browser, Consumer story files, Ladle story discovery, Component developer, Web browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Ladle story browser | The browser loads the catalogue or the user selects a story. |

**Effects**

| node | what |
| --- | --- |
| Ladle story browser | The selected React story mounts and the document receives a readiness marker. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Consumer story files | Ladle story discovery | Read a source story selected by the configured glob | legge | packages/ladle/lib/cli/vite-plugin/parse/get-entry-data.js:37 | fs.readFileSync(path.join(IMPORT_ROOT, entry) |
| 2 | Ladle story discovery | Ladle story browser | Import generated story registry and provider | trasferisce | packages/ladle/lib/app/src/story.tsx:5 | from "virtual:generated-list" |
| 3 | Component developer | Ladle story browser | Select a story in the navigation tree | attiva | packages/ladle/lib/app/src/sidebar/tree-view.tsx:291 | onClick={() => onItemClick(treeProps)} |
| 4 | Ladle story browser | Web browser | Update the URL to reflect the selected story | scrive | packages/ladle/lib/app/src/history.ts:50 | history.push(getHref(params)) |
| 5 | Ladle story browser | Web browser | Expose a loaded-story marker in the document | scrive | packages/ladle/lib/app/src/story.tsx:45 | setAttribute("data-storyloaded", "") |

### Refresh the story inventory in development

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Consumer story files, Development server, Ladle story discovery, Web browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Consumer story files | A watched story file is added, changed or removed. |

**Effects**

| node | what |
| --- | --- |
| Web browser | An inventory change invalidates the generated module and sends a browser reload. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Consumer story files | Development server | Observe local story paths while watching is enabled | attiva | packages/ladle/lib/cli/vite-dev.js:170 | chokidar.watch(config.stories |
| 2 | Development server | Ladle story discovery | Recompute metadata for the watched inventory | chiama | packages/ladle/lib/cli/vite-dev.js:177 | await getEntryData( |
| 3 | Development server | Web browser | Ask the Vite client to reload after invalidation | trasferisce | packages/ladle/lib/cli/vite-dev.js:203 | type: "full-reload" |

### Adjust story controls and sidebar width

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Component developer, Story addons, Ladle story browser, Browser settings storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Component developer | The user changes a story control or resizes the navigation panel. |

**Effects**

| node | what |
| --- | --- |
| Ladle story browser | The addon updates control state and the browser retains the catalogue's sidebar width. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Component developer | Story addons | Change a story control input | attiva | packages/ladle/lib/app/src/addons/control.tsx:289 | onChange={(e) => |
| 2 | Story addons | Ladle story browser | Dispatch a new control value | trasferisce | packages/ladle/lib/app/src/addons/control.tsx:296 | ActionType.UpdateControl |
| 3 | Ladle story browser | Browser settings storage | Persist sidebar size by app ID | scrive | packages/ladle/lib/app/src/local-storage.tsx:17 | localStorage.setItem( |
| 4 | Browser settings storage | Ladle story browser | Restore the navigation width | legge | packages/ladle/lib/app/src/sidebar/main.tsx:32 | getSettings().sidebarWidth |

### Read the story manifest

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Unit and browser tests, Development server, Ladle story discovery, Ladle story browser, Web browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Unit and browser tests | A browser test obtains the list of story IDs from the local metadata URL. |

**Effects**

| node | what |
| --- | --- |
| Unit and browser tests | The snapshot fixture creates a test for each eligible story and waits for the story to load before capture. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Unit and browser tests | Development server | Fetch local story metadata | chiama | e2e/playwright/tests/snapshot.spec.ts:18 | /meta.json |
| 2 | Development server | Ladle story discovery | Generate metadata from current entries | chiama | packages/ladle/lib/cli/vite-dev.js:69 | await getEntryData( |
| 3 | Development server | Unit and browser tests | Return the metadata JSON body | trasferisce | packages/ladle/lib/cli/vite-dev.js:75 | ctx.body = jsonContent |
| 4 | Unit and browser tests | Ladle story browser | Navigate to a story in preview mode | chiama | e2e/playwright/tests/snapshot.spec.ts:27 | page.goto( |
| 5 | Unit and browser tests | Web browser | Wait for the story readiness marker | chiama | e2e/playwright/tests/snapshot.spec.ts:29 | page.waitForSelector("[data-storyloaded]") |

### Build and serve the production catalogue

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale, tecnico |
| nodes | Component developer, Ladle CLI and API, Production build and preview, Static catalogue and metadata, Web browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Component developer | The developer builds story assets and starts preview from the same package root. |

**Effects**

| node | what |
| --- | --- |
| Web browser | The preview server hosts the built web catalogue and static metadata. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Component developer | Ladle CLI and API | Run the catalogue build command | chiama | packages/website/docs/setup.mdx:89 | pnpm ladle build |
| 2 | Ladle CLI and API | Production build and preview | Invoke the production Vite build | chiama | packages/ladle/lib/cli/build.js:23 | await viteProd(config, configFolder) |
| 3 | Production build and preview | Static catalogue and metadata | Write meta.json next to the bundle | scrive | packages/ladle/lib/cli/build.js:31 | config.outDir, "meta.json" |
| 4 | Static catalogue and metadata | Production build and preview | Use the configured directory for preview assets | legge | packages/ladle/lib/cli/vite-preview.js:19 | path.join(process.cwd(), config.outDir) |
| 5 | Production build and preview | Web browser | Open the preview URL when enabled | attiva | packages/ladle/lib/cli/vite-preview.js:67 | openBrowser(serverUrl) |

### Validate the workspace in CI

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Ladle workspace, Production build and preview, Unit and browser tests, Development server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | A push to main or an opened or synchronized pull request starts CI. |

**Effects**

| node | what |
| --- | --- |
| Unit and browser tests | Unit and end-to-end results cover parsing and browser behaviour in the configured matrix. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Ladle workspace | Install the frozen pnpm dependency graph | attiva | .github/workflows/ci.yml:37 | pnpm install --frozen-lockfile |
| 2 | Github Actions | Production build and preview | Run workspace build tasks | attiva | .github/workflows/ci.yml:49 | pnpm build |
| 3 | Github Actions | Unit and browser tests | Dispatch unit and browser test scripts | attiva | .github/workflows/ci.yml:52 | pnpm test |
| 4 | Unit and browser tests | Development server | Start the development fixture server for TYPE=dev | attiva | e2e/playwright-config/src/index.ts:6 | return "pnpm serve" |
| 5 | Unit and browser tests | Production build and preview | Start the production preview fixture for TYPE=prod | attiva | e2e/playwright-config/src/index.ts:8 | return "pnpm serve-prod" |

### Search the documentation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Component developer, Documentation website, Algolia |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Component developer | The user invokes the docs site's search UI. |

**Effects**

| node | what |
| --- | --- |
| Documentation website | Docusaurus uses the configured hosted search index for documentation results. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Component developer | Documentation website | Use the documentation site | attiva | packages/website/package.json:7 | docusaurus start |
| 2 | Documentation website | Algolia | Use the configured Algolia search integration | chiama | packages/website/docusaurus.config.js:25 | algolia: |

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
| npm-package | . | package.json |
| npm-package | packages/example | packages/example/package.json |
| npm-package | packages/ladle | packages/ladle/package.json |
| npm-package | packages/website | packages/website/package.json |
| npm-package | e2e/addons | e2e/addons/package.json |
| npm-package | e2e/babel | e2e/babel/package.json |
| npm-package | e2e/config | e2e/config/package.json |
| npm-package | e2e/config-ts | e2e/config-ts/package.json |
| npm-package | e2e/css | e2e/css/package.json |
| npm-package | e2e/decorators | e2e/decorators/package.json |
| npm-package | e2e/playwright | e2e/playwright/package.json |
| npm-package | e2e/playwright-config | e2e/playwright-config/package.json |
| npm-package | e2e/programmatic | e2e/programmatic/package.json |
| npm-package | e2e/provider | e2e/provider/package.json |
| npm-package | e2e/baseweb | e2e/baseweb/package.json |
| npm-package | e2e/msw | e2e/msw/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ladle | support | workspace |  | no | . | npm | package.json | pnpm-lock.yaml | javascript, typescript | pnpm, turborepo, typescript, eslint | Private root of the pnpm workspace: Turbo scripts that build and test every package, lint, type check and release. |
| example | support | example |  | no | packages/example | npm | packages/example/package.json | pnpm-lock.yaml | typescript | pnpm, ladle, react | Example story catalogue served and built with the ladle command. |
| @ladle/react | module | app | web | yes | packages/ladle | npm | packages/ladle/package.json | pnpm-lock.yaml | javascript, typescript | pnpm, node.js, react, vite, babel, koa, vitest | Ladle: the ladle command line and programmatic API that serve, build and preview a React story catalogue in the browser with Vite. |
| website | support | docs |  | no | packages/website | npm | packages/website/package.json | pnpm-lock.yaml | javascript, typescript | pnpm, docusaurus, react | The Ladle documentation site, built with Docusaurus. |
| test-addons | support | test |  | no | e2e/addons | npm | e2e/addons/package.json | pnpm-lock.yaml | typescript | pnpm, playwright | End-to-end fixture: a Ladle story catalogue exercising the add-ons (a11y, actions, backgrounds, controls, docs, MDX, source, width), driven by Playwright tests. |
| test-babel | support | test |  | no | e2e/babel | npm | e2e/babel/package.json | pnpm-lock.yaml | typescript | pnpm, playwright | End-to-end fixture: a Ladle story catalogue exercising a custom Babel setup, driven by Playwright tests. |
| test-config | support | test |  | no | e2e/config | npm | e2e/config/package.json | pnpm-lock.yaml | typescript | pnpm, playwright | End-to-end fixture: a Ladle story catalogue exercising a JavaScript Ladle config, driven by Playwright tests. |
| test-config-ts | support | test |  | no | e2e/config-ts | npm | e2e/config-ts/package.json | pnpm-lock.yaml | typescript | pnpm, playwright | End-to-end fixture: a Ladle story catalogue exercising a TypeScript Ladle config, driven by Playwright tests. |
| test-css | support | test |  | no | e2e/css | npm | e2e/css/package.json | pnpm-lock.yaml | typescript | pnpm, playwright | End-to-end fixture: a Ladle story catalogue exercising CSS handling, driven by Playwright tests. |
| test-decorators | support | test |  | no | e2e/decorators | npm | e2e/decorators/package.json | pnpm-lock.yaml | typescript | pnpm, playwright | End-to-end fixture: a Ladle story catalogue exercising story decorators, driven by Playwright tests. |
| test-playwright | support | test |  | no | e2e/playwright | npm | e2e/playwright/package.json | pnpm-lock.yaml | typescript | pnpm, playwright | End-to-end fixture: a Ladle story catalogue exercising Playwright visual snapshots of stories, driven by Playwright tests. |
| @ladle/playwright-config | support | test |  | no | e2e/playwright-config | npm | e2e/playwright-config/package.json | pnpm-lock.yaml | typescript | pnpm, playwright | Shared Playwright configuration factory for the end-to-end fixtures (base URL and web server command per port). |
| test-programmatic | support | test |  | no | e2e/programmatic | npm | e2e/programmatic/package.json | pnpm-lock.yaml | javascript, typescript | pnpm, playwright | End-to-end fixture: a Ladle story catalogue exercising the programmatic serve, preview, build and meta API, driven by Playwright tests. |
| test-provider | support | test |  | no | e2e/provider | npm | e2e/provider/package.json | pnpm-lock.yaml | typescript | pnpm, playwright | End-to-end fixture: a Ladle story catalogue exercising a global provider, driven by Playwright tests. |
| test-baseweb | support | test |  | no | e2e/baseweb | npm | e2e/baseweb/package.json | pnpm-lock.yaml | typescript | pnpm, playwright | End-to-end fixture: a Ladle story catalogue exercising Base Web components, driven by Playwright tests. |
| test-msw | support | test |  | no | e2e/msw | npm | e2e/msw/package.json | pnpm-lock.yaml | typescript | pnpm, playwright | End-to-end fixture: a Ladle story catalogue exercising Mock Service Worker handlers, driven by Playwright tests. |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| dependency | example | @ladle/react | packages/example/package.json:13 | workspace-dependency |
| dependency | test-addons | @ladle/playwright-config | e2e/addons/package.json:17 | workspace-dependency |
| dependency | test-addons | @ladle/react | e2e/addons/package.json:18 | workspace-dependency |
| dependency | test-babel | @ladle/playwright-config | e2e/babel/package.json:16 | workspace-dependency |
| dependency | test-babel | @ladle/react | e2e/babel/package.json:17 | workspace-dependency |
| dependency | test-config | @ladle/playwright-config | e2e/config/package.json:16 | workspace-dependency |
| dependency | test-config | @ladle/react | e2e/config/package.json:17 | workspace-dependency |
| dependency | test-config-ts | @ladle/playwright-config | e2e/config-ts/package.json:16 | workspace-dependency |
| dependency | test-config-ts | @ladle/react | e2e/config-ts/package.json:17 | workspace-dependency |
| dependency | test-css | @ladle/playwright-config | e2e/css/package.json:16 | workspace-dependency |
| dependency | test-css | @ladle/react | e2e/css/package.json:17 | workspace-dependency |
| dependency | test-decorators | @ladle/playwright-config | e2e/decorators/package.json:16 | workspace-dependency |
| dependency | test-decorators | @ladle/react | e2e/decorators/package.json:17 | workspace-dependency |
| dependency | test-playwright | @ladle/playwright-config | e2e/playwright/package.json:18 | workspace-dependency |
| dependency | test-playwright | @ladle/react | e2e/playwright/package.json:19 | workspace-dependency |
| dependency | test-programmatic | @ladle/playwright-config | e2e/programmatic/package.json:18 | workspace-dependency |
| dependency | test-programmatic | @ladle/react | e2e/programmatic/package.json:19 | workspace-dependency |
| dependency | test-provider | @ladle/playwright-config | e2e/provider/package.json:16 | workspace-dependency |
| dependency | test-provider | @ladle/react | e2e/provider/package.json:17 | workspace-dependency |
| dependency | test-baseweb | @ladle/playwright-config | e2e/baseweb/package.json:16 | workspace-dependency |
| dependency | test-baseweb | @ladle/react | e2e/baseweb/package.json:17 | workspace-dependency |
| dependency | test-msw | @ladle/playwright-config | e2e/msw/package.json:16 | workspace-dependency |
| dependency | test-msw | @ladle/react | e2e/msw/package.json:17 | workspace-dependency |

## 8. External services and projects

| name | type | registry | used_by |
| --- | --- | --- | --- |
| Github Actions | servizio o API | github.actions | .github/workflows/ci.yml:1 |
| Algolia | servizio o API | algolia | packages/website/docusaurus.config.js:25 |

## 9. Entry points

### main

| name | module | at |
| --- | --- | --- |
| Ladle binary dispatch | @ladle/react | packages/ladle/lib/cli/cli.js:66 |
| Story browser mount | @ladle/react | packages/ladle/lib/app/src/index.tsx:9 |
| Programmatic serve, build, preview and meta exports | @ladle/react | packages/ladle/package.json:11 |
| Programmatic browser fixture | test-programmatic | e2e/programmatic/serve.js:3 |
| Documentation site | website | packages/website/package.json:7 |

### test

| module | at |
| --- | --- |
| @ladle/react | packages/ladle/tests/get-meta-json.test.ts:8 |
| test-playwright | e2e/playwright/tests/snapshot.spec.ts:23 |

## 10. Routes and their callers

| method | path | what | handler | caller |
| --- | --- | --- | --- | --- |
| GET | /meta.json | Development story metadata for the default base path. The same build output is a static file. | packages/ladle/lib/cli/vite-dev.js:63 | e2e/playwright/tests/snapshot.spec.ts:18 |

## 11. Calls to external services

| kind | to | caller | operation |
| --- | --- | --- | --- |
| configured integration | Algolia | packages/website/docusaurus.config.js:25 | Docusaurus configures hosted documentation search |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| Browser settings storage | browser localStorage | packages/ladle/lib/app/src/local-storage.tsx:8 | packages/ladle/lib/app/src/local-storage.tsx:24 | packages/ladle/lib/app/src/local-storage.tsx:17 |
| Static catalogue and metadata | filesystem | packages/ladle/lib/shared/default-config.js:18 | packages/ladle/lib/cli/vite-preview.js:19 | packages/ladle/lib/cli/vite-prod.js:32, packages/ladle/lib/cli/build.js:30 |

## 13. Configuration

| name | at |
| --- | --- |
| pnpm workspace members | pnpm-workspace.yaml:1 |
| Node and pnpm pins | package.json:9 |
| Turbo build graph | turbo.json:5 |
| Project-level configuration module | packages/ladle/lib/cli/load-config.js:16 |
| Story source glob | packages/ladle/lib/shared/default-config.js:7 |
| Default development port | packages/ladle/lib/shared/default-config.js:14 |
| Default preview port | packages/ladle/lib/shared/default-config.js:15 |
| Test fixture mode | e2e/playwright-config/src/index.ts:32 |
| Browser selection | packages/ladle/lib/cli/open-browser.js:26 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | whole_system | needs | before | runner | surface | port | port_in | scope | configured_in | env | targets | from_docs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  |  | . | pnpm, install, --frozen-lockfile | ci | dichiarato | .github/workflows/ci.yml:37 | pnpm install --frozen-lockfile | Install the pnpm workspace from the frozen lockfile. Package lifecycle steps may run. | not measured | yes | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | pnpm, exec, playwright, install, --with-deps | ci | dichiarato | .github/workflows/ci.yml:40 | pnpm exec playwright install --with-deps | Install Playwright's browser binaries and platform dependencies. | not measured | yes | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  |  |  |  |  |  |  |  |  |
| builds |  |  | . | pnpm, build | ci | dichiarato | .github/workflows/ci.yml:49 | pnpm build | Run the available Turbo build tasks across the workspace, including the example, docs and browser fixtures. | not measured | yes | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  |  |  |  |  |  |  |  |  |
| tests |  |  | . | pnpm, test | ci | dichiarato | .github/workflows/ci.yml:52 | pnpm test | Run Turbo test tasks with concurrency one. This includes Vitest in the library and dev/prod Playwright runs in the fixture packages. | not measured | yes | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "build"], "declared_in": ".github/workflows/ci.yml:49", "root": "."}]` | Turbo (Vitest and Playwright) |  |  |  |  |  |  |  |  |
| starts | example | Ladle story browser | packages/example | pnpm, run, serve | project | dichiarato | packages/example/package.json:7 | "serve": "ladle serve" | Start the checked-in story catalogue using the workspace link to @ladle/react. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Web browser", "at": "packages/website/docs/setup.mdx:81"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  | web | 61000 | packages/ladle/lib/shared/default-config.js:14 |  |  |  |  |  |
| builds | example | Ladle story browser | packages/example | pnpm, run, build | project | dichiarato | packages/example/package.json:8 | "build": "ladle build" | Build the checked-in example's static story catalogue and metadata. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  |  |  |  |  |  |  |  |  |
| starts | @ladle/react | Ladle story browser | packages/ladle | pnpm, run, serve | project | dichiarato | packages/ladle/package.json:33 | "serve": "node ./lib/cli/cli.js serve" | Start the source-package CLI in this working directory. Story discovery uses cwd and requires a matching story glob. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Web browser", "at": "packages/website/docs/setup.mdx:81"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  | web | 61000 | packages/ladle/lib/shared/default-config.js:14 |  |  |  |  |  |
| tests | @ladle/react |  | packages/ladle | pnpm, run, test | project | dichiarato | packages/ladle/package.json:34 | "test": "cross-env IMPORT_ROOT=\"./\" vitest run" | Run the Vitest parser, naming and metadata checks once. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` | Vitest |  |  |  | unit |  |  |  |  |
| tests | @ladle/react |  | packages/ladle | pnpm, run, test:watch | project | dichiarato | packages/ladle/package.json:35 | "test:watch": "cross-env IMPORT_ROOT=\"./\" vitest" | Start Vitest in watch mode with the same fixture import root. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` | Vitest |  |  |  | unit |  |  |  |  |
| builds | @ladle/react |  | packages/ladle | pnpm, run, types | project | dichiarato | packages/ladle/package.json:36 | "types": "tsc --project tsconfig.typesoutput.json && cp ./typings-for-build/app/exports.d.ts ./typings-for-build/app/exports.d.cts && cp -r -n ./lib/app ./typings-for-build/ \|\| true && ./scripts/update-index-path.js" | Build and stage TypeScript declarations for the distributable package. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  |  |  |  |  |  |  |  |  |
| starts | website | Documentation website | packages/website | pnpm, run, start | project | dichiarato | packages/website/package.json:7 | "start": "docusaurus start" | Start a Docusaurus development server for the docs workspace. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  | web |  |  |  |  |  |  |  |
| builds | website | Documentation website | packages/website | pnpm, run, build | project | dichiarato | packages/website/package.json:8 | "build": "docusaurus build" | Build the static docs website. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  |  |  |  |  |  |  |  |  |
| starts | website | Documentation website | packages/website | pnpm, run, serve | project | dichiarato | packages/website/package.json:11 | "serve": "docusaurus serve" | Serve the existing Docusaurus build locally. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "packages/website/package.json:8", "root": "packages/website"}]` |  | web |  |  |  |  |  |  |  |
| starts | test-addons | Ladle story browser | e2e/addons | pnpm, run, serve | project | dichiarato | e2e/addons/package.json:8 | "serve": "ladle serve -p 61100" | Serve this browser fixture in development. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  | web | 61100 | e2e/addons/playwright.config.ts:4 |  |  |  |  |  |
| builds | test-addons | Ladle story browser | e2e/addons | pnpm, run, build | project | dichiarato | e2e/addons/package.json:10 | "build": "ladle build" | Build this fixture's production story catalogue. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  |  |  |  |  |  |  |  |  |
| starts | test-addons | Ladle story browser | e2e/addons | pnpm, run, serve-prod | project | dichiarato | e2e/addons/package.json:9 | "serve-prod": "ladle preview -p 61100" | Serve the fixture's previously built production assets. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/addons/package.json:10", "root": "e2e/addons"}]` |  | web | 61100 | e2e/addons/playwright.config.ts:4 |  |  |  |  |  |
| tests | test-addons | Ladle story browser | e2e/addons | pnpm, run, test-dev | project | dichiarato | e2e/addons/package.json:12 | "test-dev": "cross-env TYPE=dev pnpm exec playwright test" | Playwright manages a dev server with the fixture's serve script. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}]` | Playwright | web | 61100 | e2e/addons/playwright.config.ts:4 | ui | e2e/addons/playwright.config.ts:3 | `{"TYPE": "dev"}` |  |  |
| tests | test-addons | Ladle story browser | e2e/addons | pnpm, run, test-prod | project | dichiarato | e2e/addons/package.json:13 | "test-prod": "cross-env TYPE=prod pnpm exec playwright test" | Playwright manages a preview server for the existing build. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/addons/package.json:10", "root": "e2e/addons"}]` | Playwright | web | 61100 | e2e/addons/playwright.config.ts:4 | ui | e2e/addons/playwright.config.ts:3 | `{"TYPE": "prod"}` |  |  |
| tests | test-addons | Ladle story browser | e2e/addons | pnpm, run, test | project | dichiarato | e2e/addons/package.json:14 | "test": "pnpm test-dev && pnpm test-prod" | Runs both development and production Playwright modes through the fixture scripts. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/addons/package.json:10", "root": "e2e/addons"}]` | Playwright | web | 61100 | e2e/addons/playwright.config.ts:4 | ui | e2e/addons/playwright.config.ts:3 |  | @ladle/react |  |
| starts | test-babel | Ladle story browser | e2e/babel | pnpm, run, serve | project | dichiarato | e2e/babel/package.json:7 | "serve": "ladle serve -p 61109" | Serve this browser fixture in development. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  | web | 61109 | e2e/babel/playwright.config.ts:4 |  |  |  |  |  |
| builds | test-babel | Ladle story browser | e2e/babel | pnpm, run, build | project | dichiarato | e2e/babel/package.json:9 | "build": "ladle build" | Build this fixture's production story catalogue. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  |  |  |  |  |  |  |  |  |
| starts | test-babel | Ladle story browser | e2e/babel | pnpm, run, serve-prod | project | dichiarato | e2e/babel/package.json:8 | "serve-prod": "ladle preview -p 61109" | Serve the fixture's previously built production assets. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/babel/package.json:9", "root": "e2e/babel"}]` |  | web | 61109 | e2e/babel/playwright.config.ts:4 |  |  |  |  |  |
| tests | test-babel | Ladle story browser | e2e/babel | pnpm, run, test-dev | project | dichiarato | e2e/babel/package.json:11 | "test-dev": "cross-env TYPE=dev pnpm exec playwright test" | Playwright manages a dev server with the fixture's serve script. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}]` | Playwright | web | 61109 | e2e/babel/playwright.config.ts:4 | ui | e2e/babel/playwright.config.ts:3 | `{"TYPE": "dev"}` |  |  |
| tests | test-babel | Ladle story browser | e2e/babel | pnpm, run, test-prod | project | dichiarato | e2e/babel/package.json:12 | "test-prod": "cross-env TYPE=prod pnpm exec playwright test" | Playwright manages a preview server for the existing build. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/babel/package.json:9", "root": "e2e/babel"}]` | Playwright | web | 61109 | e2e/babel/playwright.config.ts:4 | ui | e2e/babel/playwright.config.ts:3 | `{"TYPE": "prod"}` |  |  |
| tests | test-babel | Ladle story browser | e2e/babel | pnpm, run, test | project | dichiarato | e2e/babel/package.json:13 | "test": "pnpm test-dev && pnpm test-prod" | Runs both development and production Playwright modes through the fixture scripts. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/babel/package.json:9", "root": "e2e/babel"}]` | Playwright | web | 61109 | e2e/babel/playwright.config.ts:4 | ui | e2e/babel/playwright.config.ts:3 |  | @ladle/react |  |
| starts | test-config | Ladle story browser | e2e/config | pnpm, run, serve | project | dichiarato | e2e/config/package.json:7 | "serve": "ladle serve -p 61107" | Serve this browser fixture in development. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  | web | 61107 | e2e/config/playwright.config.ts:4 |  |  |  |  |  |
| builds | test-config | Ladle story browser | e2e/config | pnpm, run, build | project | dichiarato | e2e/config/package.json:9 | "build": "ladle build" | Build this fixture's production story catalogue. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  |  |  |  |  |  |  |  |  |
| starts | test-config | Ladle story browser | e2e/config | pnpm, run, serve-prod | project | dichiarato | e2e/config/package.json:8 | "serve-prod": "ladle preview -p 61107" | Serve the fixture's previously built production assets. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/config/package.json:9", "root": "e2e/config"}]` |  | web | 61107 | e2e/config/playwright.config.ts:4 |  |  |  |  |  |
| tests | test-config | Ladle story browser | e2e/config | pnpm, run, test-dev | project | dichiarato | e2e/config/package.json:11 | "test-dev": "cross-env TYPE=dev pnpm exec playwright test" | Playwright manages a dev server with the fixture's serve script. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}]` | Playwright | web | 61107 | e2e/config/playwright.config.ts:4 | ui | e2e/config/playwright.config.ts:3 | `{"TYPE": "dev"}` |  |  |
| tests | test-config | Ladle story browser | e2e/config | pnpm, run, test-prod | project | dichiarato | e2e/config/package.json:12 | "test-prod": "cross-env TYPE=prod pnpm exec playwright test" | Playwright manages a preview server for the existing build. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/config/package.json:9", "root": "e2e/config"}]` | Playwright | web | 61107 | e2e/config/playwright.config.ts:4 | ui | e2e/config/playwright.config.ts:3 | `{"TYPE": "prod"}` |  |  |
| tests | test-config | Ladle story browser | e2e/config | pnpm, run, test | project | dichiarato | e2e/config/package.json:13 | "test": "pnpm test-dev && pnpm test-prod" | Runs both development and production Playwright modes through the fixture scripts. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/config/package.json:9", "root": "e2e/config"}]` | Playwright | web | 61107 | e2e/config/playwright.config.ts:4 | ui | e2e/config/playwright.config.ts:3 |  | @ladle/react |  |
| starts | test-config-ts | Ladle story browser | e2e/config-ts | pnpm, run, serve | project | dichiarato | e2e/config-ts/package.json:7 | "serve": "ladle serve -p 61108" | Serve this browser fixture in development. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  | web | 61108 | e2e/config-ts/playwright.config.ts:4 |  |  |  |  |  |
| builds | test-config-ts | Ladle story browser | e2e/config-ts | pnpm, run, build | project | dichiarato | e2e/config-ts/package.json:9 | "build": "ladle build" | Build this fixture's production story catalogue. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  |  |  |  |  |  |  |  |  |
| starts | test-config-ts | Ladle story browser | e2e/config-ts | pnpm, run, serve-prod | project | dichiarato | e2e/config-ts/package.json:8 | "serve-prod": "ladle preview -p 61108" | Serve the fixture's previously built production assets. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/config-ts/package.json:9", "root": "e2e/config-ts"}]` |  | web | 61108 | e2e/config-ts/playwright.config.ts:4 |  |  |  |  |  |
| tests | test-config-ts | Ladle story browser | e2e/config-ts | pnpm, run, test-dev | project | dichiarato | e2e/config-ts/package.json:11 | "test-dev": "cross-env TYPE=dev pnpm exec playwright test" | Playwright manages a dev server with the fixture's serve script. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}]` | Playwright | web | 61108 | e2e/config-ts/playwright.config.ts:4 | ui | e2e/config-ts/playwright.config.ts:3 | `{"TYPE": "dev"}` |  |  |
| tests | test-config-ts | Ladle story browser | e2e/config-ts | pnpm, run, test-prod | project | dichiarato | e2e/config-ts/package.json:12 | "test-prod": "cross-env TYPE=prod pnpm exec playwright test" | Playwright manages a preview server for the existing build. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/config-ts/package.json:9", "root": "e2e/config-ts"}]` | Playwright | web | 61108 | e2e/config-ts/playwright.config.ts:4 | ui | e2e/config-ts/playwright.config.ts:3 | `{"TYPE": "prod"}` |  |  |
| tests | test-config-ts | Ladle story browser | e2e/config-ts | pnpm, run, test | project | dichiarato | e2e/config-ts/package.json:13 | "test": "pnpm test-dev && pnpm test-prod" | Runs both development and production Playwright modes through the fixture scripts. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/config-ts/package.json:9", "root": "e2e/config-ts"}]` | Playwright | web | 61108 | e2e/config-ts/playwright.config.ts:4 | ui | e2e/config-ts/playwright.config.ts:3 |  | @ladle/react |  |
| starts | test-css | Ladle story browser | e2e/css | pnpm, run, serve | project | dichiarato | e2e/css/package.json:7 | "serve": "ladle serve -p 61102" | Serve this browser fixture in development. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  | web | 61102 | e2e/css/playwright.config.ts:4 |  |  |  |  |  |
| builds | test-css | Ladle story browser | e2e/css | pnpm, run, build | project | dichiarato | e2e/css/package.json:9 | "build": "ladle build" | Build this fixture's production story catalogue. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  |  |  |  |  |  |  |  |  |
| starts | test-css | Ladle story browser | e2e/css | pnpm, run, serve-prod | project | dichiarato | e2e/css/package.json:8 | "serve-prod": "ladle preview -p 61102" | Serve the fixture's previously built production assets. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/css/package.json:9", "root": "e2e/css"}]` |  | web | 61102 | e2e/css/playwright.config.ts:4 |  |  |  |  |  |
| tests | test-css | Ladle story browser | e2e/css | pnpm, run, test-dev | project | dichiarato | e2e/css/package.json:11 | "test-dev": "cross-env TYPE=dev pnpm exec playwright test" | Playwright manages a dev server with the fixture's serve script. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}]` | Playwright | web | 61102 | e2e/css/playwright.config.ts:4 | ui | e2e/css/playwright.config.ts:3 | `{"TYPE": "dev"}` |  |  |
| tests | test-css | Ladle story browser | e2e/css | pnpm, run, test-prod | project | dichiarato | e2e/css/package.json:12 | "test-prod": "cross-env TYPE=prod pnpm exec playwright test" | Playwright manages a preview server for the existing build. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/css/package.json:9", "root": "e2e/css"}]` | Playwright | web | 61102 | e2e/css/playwright.config.ts:4 | ui | e2e/css/playwright.config.ts:3 | `{"TYPE": "prod"}` |  |  |
| tests | test-css | Ladle story browser | e2e/css | pnpm, run, test | project | dichiarato | e2e/css/package.json:13 | "test": "pnpm test-dev && pnpm test-prod" | Runs both development and production Playwright modes through the fixture scripts. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/css/package.json:9", "root": "e2e/css"}]` | Playwright | web | 61102 | e2e/css/playwright.config.ts:4 | ui | e2e/css/playwright.config.ts:3 |  | @ladle/react |  |
| starts | test-decorators | Ladle story browser | e2e/decorators | pnpm, run, serve | project | dichiarato | e2e/decorators/package.json:7 | "serve": "ladle serve -p 61103" | Serve this browser fixture in development. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  | web | 61103 | e2e/decorators/playwright.config.ts:4 |  |  |  |  |  |
| builds | test-decorators | Ladle story browser | e2e/decorators | pnpm, run, build | project | dichiarato | e2e/decorators/package.json:9 | "build": "ladle build" | Build this fixture's production story catalogue. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  |  |  |  |  |  |  |  |  |
| starts | test-decorators | Ladle story browser | e2e/decorators | pnpm, run, serve-prod | project | dichiarato | e2e/decorators/package.json:8 | "serve-prod": "ladle preview -p 61103" | Serve the fixture's previously built production assets. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/decorators/package.json:9", "root": "e2e/decorators"}]` |  | web | 61103 | e2e/decorators/playwright.config.ts:4 |  |  |  |  |  |
| tests | test-decorators | Ladle story browser | e2e/decorators | pnpm, run, test-dev | project | dichiarato | e2e/decorators/package.json:11 | "test-dev": "cross-env TYPE=dev pnpm exec playwright test" | Playwright manages a dev server with the fixture's serve script. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}]` | Playwright | web | 61103 | e2e/decorators/playwright.config.ts:4 | ui | e2e/decorators/playwright.config.ts:3 | `{"TYPE": "dev"}` |  |  |
| tests | test-decorators | Ladle story browser | e2e/decorators | pnpm, run, test-prod | project | dichiarato | e2e/decorators/package.json:12 | "test-prod": "cross-env TYPE=prod pnpm exec playwright test" | Playwright manages a preview server for the existing build. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/decorators/package.json:9", "root": "e2e/decorators"}]` | Playwright | web | 61103 | e2e/decorators/playwright.config.ts:4 | ui | e2e/decorators/playwright.config.ts:3 | `{"TYPE": "prod"}` |  |  |
| tests | test-decorators | Ladle story browser | e2e/decorators | pnpm, run, test | project | dichiarato | e2e/decorators/package.json:13 | "test": "pnpm test-dev && pnpm test-prod" | Runs both development and production Playwright modes through the fixture scripts. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/decorators/package.json:9", "root": "e2e/decorators"}]` | Playwright | web | 61103 | e2e/decorators/playwright.config.ts:4 | ui | e2e/decorators/playwright.config.ts:3 |  | @ladle/react |  |
| starts | test-playwright | Ladle story browser | e2e/playwright | pnpm, run, serve | project | dichiarato | e2e/playwright/package.json:7 | "serve": "ladle serve -p 61110" | Serve this browser fixture in development. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  | web | 61110 | e2e/playwright/playwright.config.ts:4 |  |  |  |  |  |
| builds | test-playwright | Ladle story browser | e2e/playwright | pnpm, run, build | project | dichiarato | e2e/playwright/package.json:10 | "build": "ladle build" | Build this fixture's production story catalogue. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  |  |  |  |  |  |  |  |  |
| starts | test-playwright | Ladle story browser | e2e/playwright | pnpm, run, serve-prod | project | dichiarato | e2e/playwright/package.json:8 | "serve-prod": "ladle preview -p 61110" | Serve the fixture's previously built production assets. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/playwright/package.json:10", "root": "e2e/playwright"}]` |  | web | 61110 | e2e/playwright/playwright.config.ts:4 |  |  |  |  |  |
| tests | test-playwright | Ladle story browser | e2e/playwright | pnpm, run, test-dev | project | dichiarato | e2e/playwright/package.json:12 | "test-dev": "cross-env TYPE=dev pnpm exec playwright test" | Playwright manages a dev server with the fixture's serve script. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}]` | Playwright | web | 61110 | e2e/playwright/playwright.config.ts:4 | ui | e2e/playwright/playwright.config.ts:3 | `{"TYPE": "dev"}` |  |  |
| tests | test-playwright | Ladle story browser | e2e/playwright | pnpm, run, test-prod | project | dichiarato | e2e/playwright/package.json:13 | "test-prod": "cross-env TYPE=prod pnpm exec playwright test" | Playwright manages a preview server for the existing build. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/playwright/package.json:10", "root": "e2e/playwright"}]` | Playwright | web | 61110 | e2e/playwright/playwright.config.ts:4 | ui | e2e/playwright/playwright.config.ts:3 | `{"TYPE": "prod"}` |  |  |
| tests | test-playwright | Ladle story browser | e2e/playwright | pnpm, run, test | project | dichiarato | e2e/playwright/package.json:14 | "test": "pnpm test-dev && pnpm test-prod" | Runs both development and production Playwright modes through the fixture scripts. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/playwright/package.json:10", "root": "e2e/playwright"}]` | Playwright | web | 61110 | e2e/playwright/playwright.config.ts:4 | ui | e2e/playwright/playwright.config.ts:3 |  | @ladle/react |  |
| starts | test-programmatic | Ladle story browser | e2e/programmatic | pnpm, run, serve | project | dichiarato | e2e/programmatic/package.json:8 | "serve": "node serve.js" | Serve this browser fixture in development. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  | web | 61105 | e2e/programmatic/playwright.config.ts:4 |  |  |  |  |  |
| builds | test-programmatic | Ladle story browser | e2e/programmatic | pnpm, run, build | project | dichiarato | e2e/programmatic/package.json:11 | "build": "node build.js" | Build this fixture's production story catalogue. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  |  |  |  |  |  |  |  |  |
| starts | test-programmatic | Ladle story browser | e2e/programmatic | pnpm, run, serve-prod | project | dichiarato | e2e/programmatic/package.json:9 | "serve-prod": "node preview.js" | Serve the fixture's previously built production assets. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/programmatic/package.json:11", "root": "e2e/programmatic"}]` |  | web | 61105 | e2e/programmatic/playwright.config.ts:4 |  |  |  |  |  |
| tests | test-programmatic | Ladle story browser | e2e/programmatic | pnpm, run, test-dev | project | dichiarato | e2e/programmatic/package.json:13 | "test-dev": "cross-env TYPE=dev pnpm exec playwright test" | Playwright manages a dev server with the fixture's serve script. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}]` | Playwright | web | 61105 | e2e/programmatic/playwright.config.ts:4 | ui | e2e/programmatic/playwright.config.ts:3 | `{"TYPE": "dev"}` |  |  |
| tests | test-programmatic | Ladle story browser | e2e/programmatic | pnpm, run, test-prod | project | dichiarato | e2e/programmatic/package.json:14 | "test-prod": "cross-env TYPE=prod pnpm exec playwright test" | Playwright manages a preview server for the existing build. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/programmatic/package.json:11", "root": "e2e/programmatic"}]` | Playwright | web | 61105 | e2e/programmatic/playwright.config.ts:4 | ui | e2e/programmatic/playwright.config.ts:3 | `{"TYPE": "prod"}` |  |  |
| tests | test-programmatic | Ladle story browser | e2e/programmatic | pnpm, run, test | project | dichiarato | e2e/programmatic/package.json:15 | "test": "pnpm test-dev && pnpm test-prod" | Runs both development and production Playwright modes through the fixture scripts. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/programmatic/package.json:11", "root": "e2e/programmatic"}]` | Playwright | web | 61105 | e2e/programmatic/playwright.config.ts:4 | ui | e2e/programmatic/playwright.config.ts:3 |  | @ladle/react |  |
| starts | test-provider | Ladle story browser | e2e/provider | pnpm, run, serve | project | dichiarato | e2e/provider/package.json:7 | "serve": "ladle serve -p 61106" | Serve this browser fixture in development. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  | web | 61106 | e2e/provider/playwright.config.ts:4 |  |  |  |  |  |
| builds | test-provider | Ladle story browser | e2e/provider | pnpm, run, build | project | dichiarato | e2e/provider/package.json:9 | "build": "ladle build" | Build this fixture's production story catalogue. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  |  |  |  |  |  |  |  |  |
| starts | test-provider | Ladle story browser | e2e/provider | pnpm, run, serve-prod | project | dichiarato | e2e/provider/package.json:8 | "serve-prod": "ladle preview -p 61106" | Serve the fixture's previously built production assets. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/provider/package.json:9", "root": "e2e/provider"}]` |  | web | 61106 | e2e/provider/playwright.config.ts:4 |  |  |  |  |  |
| tests | test-provider | Ladle story browser | e2e/provider | pnpm, run, test-dev | project | dichiarato | e2e/provider/package.json:11 | "test-dev": "cross-env TYPE=dev pnpm exec playwright test" | Playwright manages a dev server with the fixture's serve script. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}]` | Playwright | web | 61106 | e2e/provider/playwright.config.ts:4 | ui | e2e/provider/playwright.config.ts:3 | `{"TYPE": "dev"}` |  |  |
| tests | test-provider | Ladle story browser | e2e/provider | pnpm, run, test-prod | project | dichiarato | e2e/provider/package.json:12 | "test-prod": "cross-env TYPE=prod pnpm exec playwright test" | Playwright manages a preview server for the existing build. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/provider/package.json:9", "root": "e2e/provider"}]` | Playwright | web | 61106 | e2e/provider/playwright.config.ts:4 | ui | e2e/provider/playwright.config.ts:3 | `{"TYPE": "prod"}` |  |  |
| tests | test-provider | Ladle story browser | e2e/provider | pnpm, run, test | project | dichiarato | e2e/provider/package.json:13 | "test": "pnpm test-dev && pnpm test-prod" | Runs both development and production Playwright modes through the fixture scripts. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/provider/package.json:9", "root": "e2e/provider"}]` | Playwright | web | 61106 | e2e/provider/playwright.config.ts:4 | ui | e2e/provider/playwright.config.ts:3 |  | @ladle/react |  |
| starts | test-baseweb | Ladle story browser | e2e/baseweb | pnpm, run, serve | project | dichiarato | e2e/baseweb/package.json:7 | "serve": "ladle serve -p 61111" | Serve this browser fixture in development. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  | web | 61111 | e2e/baseweb/playwright.config.ts:4 |  |  |  |  |  |
| builds | test-baseweb | Ladle story browser | e2e/baseweb | pnpm, run, build | project | dichiarato | e2e/baseweb/package.json:9 | "build": "ladle build" | Build this fixture's production story catalogue. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  |  |  |  |  |  |  |  |  |
| starts | test-baseweb | Ladle story browser | e2e/baseweb | pnpm, run, serve-prod | project | dichiarato | e2e/baseweb/package.json:8 | "serve-prod": "ladle preview -p 61111" | Serve the fixture's previously built production assets. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/baseweb/package.json:9", "root": "e2e/baseweb"}]` |  | web | 61111 | e2e/baseweb/playwright.config.ts:4 |  |  |  |  |  |
| tests | test-baseweb | Ladle story browser | e2e/baseweb | pnpm, run, test-dev | project | dichiarato | e2e/baseweb/package.json:11 | "test-dev": "cross-env TYPE=dev pnpm exec playwright test" | Playwright manages a dev server with the fixture's serve script. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}]` | Playwright | web | 61111 | e2e/baseweb/playwright.config.ts:4 | ui | e2e/baseweb/playwright.config.ts:3 | `{"TYPE": "dev"}` |  |  |
| tests | test-baseweb | Ladle story browser | e2e/baseweb | pnpm, run, test-prod | project | dichiarato | e2e/baseweb/package.json:12 | "test-prod": "cross-env TYPE=prod pnpm exec playwright test" | Playwright manages a preview server for the existing build. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/baseweb/package.json:9", "root": "e2e/baseweb"}]` | Playwright | web | 61111 | e2e/baseweb/playwright.config.ts:4 | ui | e2e/baseweb/playwright.config.ts:3 | `{"TYPE": "prod"}` |  |  |
| tests | test-baseweb | Ladle story browser | e2e/baseweb | pnpm, run, test | project | dichiarato | e2e/baseweb/package.json:13 | "test": "pnpm test-dev && pnpm test-prod" | Runs both development and production Playwright modes through the fixture scripts. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/baseweb/package.json:9", "root": "e2e/baseweb"}]` | Playwright | web | 61111 | e2e/baseweb/playwright.config.ts:4 | ui | e2e/baseweb/playwright.config.ts:3 |  | @ladle/react |  |
| starts | test-msw | Ladle story browser | e2e/msw | pnpm, run, serve | project | dichiarato | e2e/msw/package.json:7 | "serve": "ladle serve -p 61112" | Serve this browser fixture in development. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  | web | 61112 | e2e/msw/playwright.config.ts:4 |  |  |  |  |  |
| builds | test-msw | Ladle story browser | e2e/msw | pnpm, run, build | project | dichiarato | e2e/msw/package.json:9 | "build": "ladle build" | Build this fixture's production story catalogue. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  |  |  |  |  |  |  |  |  |
| starts | test-msw | Ladle story browser | e2e/msw | pnpm, run, serve-prod | project | dichiarato | e2e/msw/package.json:8 | "serve-prod": "ladle preview -p 61112" | Serve the fixture's previously built production assets. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/msw/package.json:9", "root": "e2e/msw"}]` |  | web | 61112 | e2e/msw/playwright.config.ts:4 |  |  |  |  |  |
| tests | test-msw | Ladle story browser | e2e/msw | pnpm, run, test-dev | project | dichiarato | e2e/msw/package.json:11 | "test-dev": "cross-env TYPE=dev pnpm exec playwright test" | Playwright manages a dev server with the fixture's serve script. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}]` | Playwright | web | 61112 | e2e/msw/playwright.config.ts:4 | ui | e2e/msw/playwright.config.ts:3 | `{"TYPE": "dev"}` |  |  |
| tests | test-msw | Ladle story browser | e2e/msw | pnpm, run, test-prod | project | dichiarato | e2e/msw/package.json:12 | "test-prod": "cross-env TYPE=prod pnpm exec playwright test" | Playwright manages a preview server for the existing build. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/msw/package.json:9", "root": "e2e/msw"}]` | Playwright | web | 61112 | e2e/msw/playwright.config.ts:4 | ui | e2e/msw/playwright.config.ts:3 | `{"TYPE": "prod"}` |  |  |
| tests | test-msw | Ladle story browser | e2e/msw | pnpm, run, test | project | dichiarato | e2e/msw/package.json:13 | "test": "pnpm test-dev && pnpm test-prod" | Runs both development and production Playwright modes through the fixture scripts. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}, {"argv": ["pnpm", "run", "build"], "declared_in": "e2e/msw/package.json:9", "root": "e2e/msw"}]` | Playwright | web | 61112 | e2e/msw/playwright.config.ts:4 | ui | e2e/msw/playwright.config.ts:3 |  | @ladle/react |  |
| tests | test-playwright | Ladle story browser | e2e/playwright | pnpm, run, test:update | project | dichiarato | e2e/playwright/package.json:15 | "test:update": "cross-env TYPE=update pnpm exec playwright test -u" | Build and preview the visual snapshot fixture, then update Playwright screenshot expectations. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Playwright browsers", "at": ".github/workflows/ci.yml:40"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}, {"argv": ["pnpm", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:40", "root": "."}]` | Playwright | web | 61110 | e2e/playwright/playwright.config.ts:4 | ui | e2e/playwright/playwright.config.ts:3 | `{"TYPE": "update"}` |  |  |
| prepares | test-programmatic |  | e2e/programmatic | pnpm, run, meta | project | dichiarato | e2e/programmatic/package.json:10 | "meta": "node get-meta.js" | Call the programmatic metadata export for this workspace fixture. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}]}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` |  |  |  |  |  |  |  |  |  |
| prepares | @ladle/react |  | . | pnpm, add, @ladle/react, react, react-dom | project | dichiarato | README.md:34 | pnpm add @ladle/react react react-dom | Install the published Ladle package and React peers in a separate consumer project. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm", "at": "README.md:34"}]}` |  |  |  |  |  |  |  |  |  | yes |
| starts | @ladle/react | Ladle story browser | . | pnpm, ladle, serve | project | dichiarato | README.md:37 | pnpm ladle serve | Start the development story browser. Run in the separate consumer project with a React story under src. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm", "at": "README.md:34"}]}` | `[{"argv": ["pnpm", "add", "@ladle/react", "react", "react-dom"], "declared_in": "README.md:34", "root": "."}]` |  | web | 61000 | packages/ladle/lib/shared/default-config.js:14 |  |  |  |  | yes |
| builds | @ladle/react | Ladle story browser | . | pnpm, ladle, build | project | dichiarato | packages/website/docs/setup.mdx:89 | pnpm ladle build | Build the consumer project's catalogue to its configured output directory. Run in the separate consumer project with a React story under src. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm", "at": "README.md:34"}]}` | `[{"argv": ["pnpm", "add", "@ladle/react", "react", "react-dom"], "declared_in": "README.md:34", "root": "."}]` |  |  |  |  |  |  |  |  | yes |
| starts | @ladle/react | Ladle story browser | . | pnpm, ladle, preview | project | dichiarato | packages/website/docs/setup.mdx:117 | pnpm ladle preview | Serve the existing consumer build directory on the preview port. Run in the separate consumer project with a React story under src. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm", "at": "README.md:34"}]}` | `[{"argv": ["pnpm", "add", "@ladle/react", "react", "react-dom"], "declared_in": "README.md:34", "root": "."}, {"argv": ["pnpm", "ladle", "build"], "declared_in": "packages/website/docs/setup.mdx:89", "root": "."}]` |  | web | 8080 | packages/ladle/lib/shared/default-config.js:15 |  |  |  |  | yes |
| prepares | @ladle/react |  | . | yarn, add, @ladle/react, react, react-dom | project | dichiarato | README.md:46 | yarn add @ladle/react react react-dom | Install the published Ladle package and React peers in a separate consumer project. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "yarn", "at": "README.md:46"}]}` |  |  |  |  |  |  |  |  |  | yes |
| starts | @ladle/react | Ladle story browser | . | yarn, ladle, serve | project | dichiarato | README.md:49 | yarn ladle serve | Start the development story browser. Run in the separate consumer project with a React story under src. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "yarn", "at": "README.md:46"}]}` | `[{"argv": ["yarn", "add", "@ladle/react", "react", "react-dom"], "declared_in": "README.md:46", "root": "."}]` |  | web | 61000 | packages/ladle/lib/shared/default-config.js:14 |  |  |  |  | yes |
| builds | @ladle/react | Ladle story browser | . | yarn, ladle, build | project | dichiarato | packages/website/docs/setup.mdx:103 | yarn ladle build | Build the consumer project's catalogue to its configured output directory. Run in the separate consumer project with a React story under src. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "yarn", "at": "README.md:46"}]}` | `[{"argv": ["yarn", "add", "@ladle/react", "react", "react-dom"], "declared_in": "README.md:46", "root": "."}]` |  |  |  |  |  |  |  |  | yes |
| starts | @ladle/react | Ladle story browser | . | yarn, ladle, preview | project | dichiarato | packages/website/docs/setup.mdx:131 | yarn ladle preview | Serve the existing consumer build directory on the preview port. Run in the separate consumer project with a React story under src. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "yarn", "at": "README.md:46"}]}` | `[{"argv": ["yarn", "add", "@ladle/react", "react", "react-dom"], "declared_in": "README.md:46", "root": "."}, {"argv": ["yarn", "ladle", "build"], "declared_in": "packages/website/docs/setup.mdx:103", "root": "."}]` |  | web | 8080 | packages/ladle/lib/shared/default-config.js:15 |  |  |  |  | yes |
| prepares | @ladle/react |  | . | npm, install, @ladle/react, react, react-dom | project | dichiarato | README.md:58 | npm install @ladle/react react react-dom | Install the published Ladle package and React peers in a separate consumer project. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "npm", "at": "README.md:58"}]}` |  |  |  |  |  |  |  |  |  | yes |
| starts | @ladle/react | Ladle story browser | . | npx, ladle, serve | project | dichiarato | README.md:61 | npx ladle serve | Start the development story browser. Run in the separate consumer project with a React story under src. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "npm", "at": "README.md:58"}]}` | `[{"argv": ["npm", "install", "@ladle/react", "react", "react-dom"], "declared_in": "README.md:58", "root": "."}]` |  | web | 61000 | packages/ladle/lib/shared/default-config.js:14 |  |  |  |  | yes |
| builds | @ladle/react | Ladle story browser | . | npx, ladle, build | project | dichiarato | packages/website/docs/setup.mdx:96 | npx ladle build | Build the consumer project's catalogue to its configured output directory. Run in the separate consumer project with a React story under src. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "npm", "at": "README.md:58"}]}` | `[{"argv": ["npm", "install", "@ladle/react", "react", "react-dom"], "declared_in": "README.md:58", "root": "."}]` |  |  |  |  |  |  |  |  | yes |
| starts | @ladle/react | Ladle story browser | . | npx, ladle, preview | project | dichiarato | packages/website/docs/setup.mdx:124 | npx ladle preview | Serve the existing consumer build directory on the preview port. Run in the separate consumer project with a React story under src. | not measured |  | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "npm", "at": "README.md:58"}]}` | `[{"argv": ["npm", "install", "@ladle/react", "react", "react-dom"], "declared_in": "README.md:58", "root": "."}, {"argv": ["npx", "ladle", "build"], "declared_in": "packages/website/docs/setup.mdx:96", "root": "."}]` |  | web | 8080 | packages/ladle/lib/shared/default-config.js:15 |  |  |  |  | yes |
| builds | ladle |  | . | pnpm, run, build | project | dichiarato | package.json:13 | "build": "turbo run build" | Runs the build script of every workspace package through Turbo. | not measured |  |  |  |  |  |  |  |  |  |  | example, website, test-addons, test-babel, test-config, test-config-ts, test-css, test-decorators, test-playwright, test-programmatic, test-provider, test-baseweb, test-msw |  |
| tests | ladle |  | . | pnpm, run, test | project | dichiarato | package.json:12 | "test": "turbo run test --concurrency=1" | Runs the test script of every workspace package through Turbo, one at a time: Vitest in packages/ladle and Playwright in the e2e fixtures. | not measured |  |  |  | Turbo (Vitest and Playwright) |  |  |  | integration |  |  | @ladle/react, test-addons, test-babel, test-config, test-config-ts, test-css, test-decorators, test-playwright, test-programmatic, test-provider, test-baseweb, test-msw |  |
| starts | @ladle/react | Ladle story browser | packages/example | pnpm, ladle, serve | project | dichiarato | CONTRIBUTING.md:33 | pnpm ladle serve | Runs the workspace @ladle/react CLI from source on the example stories, the contributor's development start. | not measured |  |  |  |  | web | 61000 | packages/ladle/lib/shared/default-config.js:14 |  |  |  |  | yes |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | env | before | needs | in_daodan | surface | port | port_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | example | Ladle story browser | packages/example | pnpm, run, serve | proposal | proposto | Start the workspace example with Ladle CLI and Vite plugin debug logging enabled. | The serve script invokes the CLI and the relevant modules register debug namespaces. | packages/example/package.json:7, packages/ladle/lib/cli/debug.js:3, packages/ladle/lib/cli/vite-plugin/vite-plugin.js:11 | `{"DEBUG": "ladle:*"}` | `[{"argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37", "root": "."}]` | `{"tools": [{"name": "Node.js >=22.12.0", "at": "package.json:58"}, {"name": "pnpm 11.9.0", "at": "package.json:9"}, {"name": "Web browser", "at": "packages/website/docs/setup.mdx:81"}]}` | not measured | web | 61000 | packages/ladle/lib/shared/default-config.js:14 |

## 16. Environment variables and credentials

| name | what | units | secret | required | used_for | read_in | default_in |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TYPE | Fixture scripts choose a managed development, production preview or snapshot update server. | test-addons, test-babel, test-config, test-config-ts, test-css, test-decorators, test-playwright, test-programmatic, test-provider, test-baseweb, test-msw | no | yes | tests | e2e/playwright-config/src/index.ts:32 |  |
| IMPORT_ROOT | Unit tests set a relative story import root to remove machine paths from snapshots. | @ladle/react | no | no | tests | packages/ladle/lib/cli/vite-plugin/utils.js:2 | packages/ladle/lib/cli/vite-plugin/utils.js:2 |
| CI | CI forbids focused tests, uses one worker and enables retries. | ladle, test-addons, test-babel, test-config, test-config-ts, test-css, test-decorators, test-playwright, test-programmatic, test-provider, test-baseweb, test-msw | no | no | tests | e2e/playwright-config/src/index.ts:23, e2e/playwright-config/src/index.ts:25, e2e/playwright-config/src/index.ts:27 |  |
| BROWSER | Select a browser or disable automatic opening with none. | @ladle/react, example | no | no | starts | packages/ladle/lib/cli/open-browser.js:26 |  |
| BROWSER_ARGS | Optional arguments for the automatically opened browser. | @ladle/react, example | no | no | starts | packages/ladle/lib/cli/open-browser.js:27 | packages/ladle/lib/cli/open-browser.js:29 |
| VITE_LADLE_APP_ID | The CLI sets the application identifier for browser storage namespacing. | @ladle/react | no | no | starts, builds | packages/ladle/lib/app/src/local-storage.tsx:7 |  |
| DEBUG | The debug library selects Ladle logging namespaces. | @ladle/react, example | no | no | debug | packages/ladle/lib/cli/debug.js:3 |  |
| TURBO_TOKEN | CI can provide the remote cache token through a secret reference. | ladle | yes | no | builds, tests | .github/workflows/ci.yml:15 |  |
| TURBO_TEAM | CI can provide the remote cache team through a workflow secret reference. | ladle | yes | no | builds, tests | .github/workflows/ci.yml:16 |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Workspace member without a package | e2e/commonjs is listed in workspace configuration. This commit has neither its package manifest nor a pnpm lockfile importer. |

### Of the graph

| what | why |
| --- | --- |
| Consumer project variability | Story files, browser choice, port and user Vite options depend on the caller's project. The references use checked-in fixtures. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| @ladle/react | Local story catalogue login | Ladle serves local stories without an application account. | no_login |
| @ladle/react | Consumer project setup | The documented install, serve, build and preview commands apply to the consumer project root. Its files depend on the caller. | outside_repository |
|  | CI lint and type checking run separately from executable tests. | .github/workflows/ci.yml:43–46 runs ESLint and TypeScript checks before the build and test commands. | other_kind |
