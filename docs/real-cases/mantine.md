# Mantine monorepo (`mantine`)

Written by `python tests/references/case_pages.py` from the references in `examples/mantine/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/mantinedev/mantine |
| commit | 49e2bcbfe10f2b231370cd7761d7e777dcca5f16 |
| licence | MIT |
| why | React components and hooks monorepo with Yarn workspaces, build orchestration, Storybook and Jest, two Next.js documentation sites and a documentation MCP package. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 20 |
| flows | 8 |
| flow steps | 34 |
| modules | 34 |
| entry points | 9 |
| routes joined to callers | 7 |
| external calls | 2 |
| stores | 3 |
| declared commands | 40 |
| proposed commands | 1 |
| environment variables | 8 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | proof | members | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Mantine monorepo | applicazione |  |  | Yarn workspace holds published React packages, private docs apps and common build tooling. | `[{"at": "package.json:4", "has": "Mantine Components Monorepo"}]` | . |  |  |  |  |
| React developer | attore | external |  | Develops an app with Mantine or explores an example. | `[{"at": "README.md:24", "has": "@mantine/core"}]` |  |  |  |  |  |
| Theme and provider | funzionalità |  | Mantine monorepo | Provides the merged theme and applies its CSS variables to React consumers. | `[{"at": "packages/@mantine/core/src/core/MantineProvider/MantineProvider.tsx:114", "has": "<MantineThemeProvider theme={theme}>"}]` | packages/@mantine/core/src/core/MantineProvider |  |  |  |  |
| Color scheme manager | funzionalità |  | Mantine monorepo | Resolves the active scheme and updates the document attribute. The default manager persists browser preference. | `[{"at": "packages/@mantine/core/src/core/MantineProvider/use-mantine-color-scheme/use-provider-color-scheme.ts:17", "has": "data-mantine-color-scheme"}]` | packages/@mantine/core/src/core/MantineProvider/use-mantine-color-scheme/use-provider-color-scheme.ts, packages/@mantine/core/src/core/MantineProvider/color-scheme-managers/local-storage-manager.ts |  |  |  |  |
| Browser color preference | entità |  | Mantine monorepo | Browser localStorage stores the selected color scheme. | `[{"at": "packages/@mantine/core/src/core/MantineProvider/color-scheme-managers/local-storage-manager.ts:30", "has": "window.localStorage.setItem"}]` | packages/@mantine/core/src/core/MantineProvider/color-scheme-managers/local-storage-manager.ts |  |  |  |  |
| React form state | funzionalità |  | Mantine monorepo | Hook binds input props and values, runs validation and invokes the caller's success or failure function. | `[{"at": "packages/@mantine/form/src/use-form.ts:281", "has": "const getInputProps"}]` | packages/@mantine/form/src |  |  |  |  |
| Notification API and renderer | funzionalità |  | Mantine monorepo | Notification API updates the queue while the React component subscribes and renders visible messages. | `[{"at": "packages/@mantine/notifications/src/Notifications.tsx:183", "has": "useNotifications(store)"}]` | packages/@mantine/notifications/src |  |  |  |  |
| Notification store | entità |  | Mantine monorepo | Shared in-memory store holds visible and waiting notifications. | `[{"at": "packages/@mantine/notifications/src/notifications.store.ts:106", "has": "createStore<NotificationsState>"}]` | packages/@mantine/notifications/src/notifications.store.ts |  |  |  |  |
| Mantine documentation | schermata |  | Mantine monorepo | Next static documentation site renders MDX pages, component examples and props tables. | `[{"at": "apps/mantine.dev/next.config.mjs:22", "has": "output: 'export'"}]` | apps/mantine.dev |  |  |  |  |
| Mantine help centre | schermata |  | Mantine monorepo | Separate static Next app renders FAQ pages such as contributor guidance. | `[{"at": "apps/help.mantine.dev/next.config.mjs:13", "has": "output: 'export'"}]` | apps/help.mantine.dev |  |  |  |  |
| Documentation search | funzionalità |  | Mantine monorepo | Spotlight search ranks local navigation items with Fuse and opens the selected docs page. | `[{"at": "apps/mantine.dev/src/components/Search/Search.tsx:27", "has": "fuse.search(query)"}]` | apps/mantine.dev/src/components/Search/Search.tsx |  |  |  |  |
| Storybook component catalogue | schermata |  | Mantine monorepo | Storybook loads colocated component stories and optional single-component filters. | `[{"at": ".storybook/main.ts:32", "has": "stories: storiesPath"}]` | .storybook |  |  |  |  |
| Package build pipeline | funzionalità |  | Mantine monorepo | Root build selects all or one package and generates JavaScript bundles, declarations and CSS. | `[{"at": "scripts/build/index.ts:13", "has": "buildAllPackages()"}]` | scripts/build |  |  |  |  |
| Generated documentation data | filesystem |  | Mantine monorepo | Documentation generation produces props declarations and a searchable static MCP dataset. | `[{"at": "scripts/llm/compile-mcp-data.ts:19", "has": "publicMcpPath:"}]` | scripts/docgen, scripts/llm |  |  |  |  |
| Mantine documentation MCP server | funzionalità |  | Mantine monorepo | Node stdio MCP service exposes read-only documentation list, search and lookup tools. | `[{"at": "packages/@mantine/mcp-server/src/server.ts:11", "has": "serveStdio("}]` | packages/@mantine/mcp-server |  |  |  |  |
| Documentation MCP client | attore | external |  | Local MCP client invokes documentation tools over stdio. | `[{"at": "packages/@mantine/mcp-server/src/server.ts:6", "has": "over stdio"}]` |  |  |  |  |  |
| Published Mantine MCP data | servizio o API | external |  | The installed MCP package downloads the published JSON dataset from the documentation site by default. | `[{"at": "packages/@mantine/mcp-server/src/server.ts:9", "has": "https://mantine.dev/mcp"}]` |  | provider | Static documentation data | HTTPS JSON |  |
| Open Collective | servizio o API | external |  | Publishes the sponsors JSON used when generating the docs site. | `[{"at": "scripts/docs/sponsors.ts:21", "has": "opencollective.com/mantinedev/members/all.json"}]` |  | provider | Public sponsor metadata | HTTPS JSON |  |
| Repository checks and Jest | funzionalità |  | Mantine monorepo | Jest tests React components and hooks with jsdom. The root check also formats, lints, type-checks and validates docs links. | `[{"at": "jest.config.ts:3", "has": "jest-environment-jsdom"}]` | jest.config.ts, packages/@mantine/core/src/components/Button, packages/@mantine/form/src/tests |  |  |  |  |
| Github Actions | servizio o API | external |  | Pull request CI installs dependencies, builds packages and checks generated exports and unit tests. | `[{"at": ".github/workflows/npm_test.yml:37", "has": "npm test"}]` |  | provider | Monorepo continuous integration | Github Actions workflows | github.actions |

## 4. Flows

### Apply a React theme and color scheme

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | React developer, Theme and provider, Color scheme manager, Browser color preference |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | React developer | The consuming React application mounts MantineProvider. |

**Effects**

| node | what |
| --- | --- |
| Theme and provider | The selected scheme is reflected on the document and components inherit the resolved CSS variables. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | React developer | Theme and provider | Wrap application content with a theme | attiva | apps/mantine.dev/src/pages/_app.tsx:85 | <MantineProvider theme={theme} |
| 2 | Theme and provider | Color scheme manager | Resolve provider color preference | chiama | packages/@mantine/core/src/core/MantineProvider/MantineProvider.tsx:85 | useProviderColorScheme({ |
| 3 | Browser color preference | Color scheme manager | Read a previously stored choice | legge | packages/@mantine/core/src/core/MantineProvider/color-scheme-managers/local-storage-manager.ts:21 | window.localStorage.getItem(key) |
| 4 | Color scheme manager | Browser color preference | Persist a changed preference | scrive | packages/@mantine/core/src/core/MantineProvider/color-scheme-managers/local-storage-manager.ts:30 | window.localStorage.setItem(key, value) |
| 5 | Color scheme manager | Theme and provider | Apply the computed scheme to the provider root | trasferisce | packages/@mantine/core/src/core/MantineProvider/use-mantine-color-scheme/use-provider-color-scheme.ts:17 | data-mantine-color-scheme |

### Validate and submit a form

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | React developer, React form state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | React developer | The consumer submits a form using the hook's onSubmit handler. |

**Effects**

| node | what |
| --- | --- |
| React developer | The success handler receives transformed values, or the failure handler receives validation errors. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | React developer | React form state | Bind field props in the React app | chiama | packages/@mantine/form/src/use-form.ts:281 | const getInputProps |
| 2 | React developer | React form state | Submit through the hook as demonstrated in the test | attiva | packages/@mantine/form/src/tests/use-form/onSubmit.test.ts:18 | hook.result.current.onSubmit |
| 3 | React form state | React developer | Invoke the failure callback with errors | trasferisce | packages/@mantine/form/src/use-form.ts:346 | handleValidationFailure?.(results.errors |
| 4 | React form state | React developer | Supply transformed current values after successful validation | trasferisce | packages/@mantine/form/src/use-form.ts:350 | transformValues($values.refValues.current) |

### Render a notification

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | React developer, Notification API and renderer, Notification store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | React developer | A consumer event calls showNotification. |

**Effects**

| node | what |
| --- | --- |
| Notification API and renderer | The notification renderer subscribes to state and displays the selected message. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | React developer | Notification API and renderer | Enqueue a message from a component | chiama | packages/@mantine/notifications/src/Notifications.story.tsx:19 | showNotification({ |
| 2 | Notification API and renderer | Notification store | Update the selected notification store | scrive | packages/@mantine/notifications/src/notifications.store.ts:146 | updateNotificationsState(store |
| 3 | Notification store | Notification API and renderer | Subscribe to live notification data | legge | packages/@mantine/notifications/src/Notifications.tsx:183 | useNotifications(store) |
| 4 | Notification API and renderer | React developer | Render a notification container | trasferisce | packages/@mantine/notifications/src/Notifications.tsx:472 | <NotificationContainer |

### Browse documentation and component examples

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | React developer, Documentation search, Mantine documentation, Theme and provider, Mantine help centre |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | React developer | The developer browses a component in the docs or opens the site search. |

**Effects**

| node | what |
| --- | --- |
| Mantine documentation | A selected search result opens its MDX page and the embedded component demo uses the shared theme. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | React developer | Documentation search | Use the documentation Spotlight widget | attiva | apps/mantine.dev/src/components/Search/Search.tsx:63 | <Spotlight |
| 2 | Documentation search | Mantine documentation | Navigate to a matching docs page | attiva | apps/mantine.dev/src/components/Search/Search.tsx:59 | router.push(page.slug) |
| 3 | Mantine documentation | Theme and provider | Wrap docs pages in the shared Mantine theme | chiama | apps/mantine.dev/src/pages/_app.tsx:85 | <MantineProvider theme={theme} |
| 4 | Mantine documentation | React developer | Render the Button example on its MDX page | trasferisce | apps/mantine.dev/src/pages/core/button.mdx:9 | <Demo data={ButtonDemos.configurator} |
| 5 | Mantine help centre | React developer | Serve the separate contributor help article | trasferisce | apps/help.mantine.dev/src/pages/q/how-can-i-contribute.mdx:7 | how-can-i-contribute |

### Explore source components in Storybook

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | React developer, Storybook component catalogue, Theme and provider |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | React developer | The contributor runs the Storybook development command. |

**Effects**

| node | what |
| --- | --- |
| Storybook component catalogue | Storybook discovers source stories for the selected component or the full catalogue. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | React developer | Storybook component catalogue | Start the Storybook development server | attiva | package.json:29 | storybook dev -p 2356 |
| 2 | Theme and provider | Storybook component catalogue | Discover source stories in the component packages | legge | .storybook/main.ts:12 | packages/@mantine/*/src/**/ |
| 3 | Storybook component catalogue | React developer | Expose the configured story list in the browser catalogue | trasferisce | .storybook/main.ts:32 | stories: storiesPath |

### Build packages and generate documentation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | React developer, Package build pipeline, Theme and provider, Generated documentation data, Mantine documentation, Open Collective |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | React developer | The root scripts build the public packages and generate data before a docs export. |

**Effects**

| node | what |
| --- | --- |
| Mantine documentation | Generated data feeds the documentation build, while the package pipeline emits libraries and styles. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | React developer | Package build pipeline | Dispatch a package build | chiama | package.json:44 | tsx scripts/build |
| 2 | Package build pipeline | Theme and provider | Compile package runtime code | trasferisce | scripts/build/build-package.ts:120 | compile(config) |
| 3 | Generated documentation data | Mantine documentation | Generate declaration data for the docs build | trasferisce | scripts/docgen/index.ts:5 | generateDeclarations({ |
| 4 | Mantine documentation | Generated documentation data | Generate the public documentation datasets before next build | scrive | package.json:36 | npm run compile:llm && npm run compile:mcp |
| 5 | Generated documentation data | Open Collective | Fetch public sponsor metadata during the docs workflow | chiama | scripts/docs/sponsors.ts:21 | opencollective.com/mantinedev/members/all.json |

### Retrieve documentation over MCP

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico, funzionale |
| nodes | Documentation MCP client, Mantine documentation MCP server, Published Mantine MCP data |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Documentation MCP client | An MCP host launches the package on a stdio channel. |

**Effects**

| node | what |
| --- | --- |
| Documentation MCP client | The requested doc, prop shape, or matching item is returned from the indexed data. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Documentation MCP client | Mantine documentation MCP server | Invoke the documentation service through the stdio transport | chiama | packages/@mantine/mcp-server/src/server.ts:11 | serveStdio( |
| 2 | Mantine documentation MCP server | Published Mantine MCP data | Load documentation JSON with a timeout | chiama | packages/@mantine/mcp-server/src/data-client.ts:67 | fetch(url, { signal: controller.signal, headers }) |
| 3 | Published Mantine MCP data | Mantine documentation MCP server | Parse the returned JSON and preserve its ETag | trasferisce | packages/@mantine/mcp-server/src/data-client.ts:77 | await response.json() |
| 4 | Mantine documentation MCP server | Documentation MCP client | Return ranked documentation results | trasferisce | packages/@mantine/mcp-server/src/tools.ts:46 | text(await client.search(args)) |

### Validate a pull request

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Mantine monorepo, Package build pipeline, Generated documentation data, Repository checks and Jest |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | A pull request schedules the root CI workflow. |

**Effects**

| node | what |
| --- | --- |
| Repository checks and Jest | The workflow checks generated package entry points, documentation data, lint, types and Jest assertions. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Mantine monorepo | Install the Yarn workspace | attiva | .github/workflows/npm_test.yml:27 | run: yarn |
| 2 | Github Actions | Package build pipeline | Build all public packages | attiva | .github/workflows/npm_test.yml:31 | npm run build all |
| 3 | Github Actions | Generated documentation data | Compile LLM and MCP docs data | attiva | .github/workflows/npm_test.yml:35 | npm run compile:llm && npm run compile:mcp |
| 4 | Github Actions | Repository checks and Jest | Run root test scripts | attiva | .github/workflows/npm_test.yml:37 | npm test |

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
| npm-package | apps/help.mantine.dev | apps/help.mantine.dev/package.json |
| npm-package | apps/mantine.dev | apps/mantine.dev/package.json |
| npm-package | packages/@docs/demos | packages/@docs/demos/package.json |
| npm-package | packages/@docs/styles-api | packages/@docs/styles-api/package.json |
| npm-package | packages/@mantine-tests/core | packages/@mantine-tests/core/package.json |
| npm-package | packages/@mantine-tests/dates | packages/@mantine-tests/dates/package.json |
| npm-package | packages/@mantine/carousel | packages/@mantine/carousel/package.json |
| npm-package | packages/@mantine/charts | packages/@mantine/charts/package.json |
| npm-package | packages/@mantine/code-highlight | packages/@mantine/code-highlight/package.json |
| npm-package | packages/@mantine/colors-generator | packages/@mantine/colors-generator/package.json |
| npm-package | packages/@mantine/core | packages/@mantine/core/package.json |
| npm-package | packages/@mantine/dates | packages/@mantine/dates/package.json |
| npm-package | packages/@mantine/dropzone | packages/@mantine/dropzone/package.json |
| npm-package | packages/@mantine/emoji | packages/@mantine/emoji/package.json |
| npm-package | packages/@mantine/emotion | packages/@mantine/emotion/package.json |
| npm-package | packages/@mantine/form | packages/@mantine/form/package.json |
| npm-package | packages/@mantine/hooks | packages/@mantine/hooks/package.json |
| npm-package | packages/@mantine/lightbox | packages/@mantine/lightbox/package.json |
| npm-package | packages/@mantine/mcp-server | packages/@mantine/mcp-server/package.json |
| npm-package | packages/@mantine/modals | packages/@mantine/modals/package.json |
| npm-package | packages/@mantine/notifications | packages/@mantine/notifications/package.json |
| npm-package | packages/@mantine/nprogress | packages/@mantine/nprogress/package.json |
| npm-package | packages/@mantine/schedule | packages/@mantine/schedule/package.json |
| npm-package | packages/@mantine/spotlight | packages/@mantine/spotlight/package.json |
| npm-package | packages/@mantine/store | packages/@mantine/store/package.json |
| npm-package | packages/@mantine/tiptap | packages/@mantine/tiptap/package.json |
| npm-package | packages/@mantine/vanilla-extract | packages/@mantine/vanilla-extract/package.json |
| npm-package | packages/@mantinex/colors-generator | packages/@mantinex/colors-generator/package.json |
| npm-package | packages/@mantinex/demo | packages/@mantinex/demo/package.json |
| npm-package | packages/@mantinex/dev-icons | packages/@mantinex/dev-icons/package.json |
| npm-package | packages/@mantinex/mantine-header | packages/@mantinex/mantine-header/package.json |
| npm-package | packages/@mantinex/mantine-logo | packages/@mantinex/mantine-logo/package.json |
| npm-package | packages/@mantinex/mantine-meta | packages/@mantinex/mantine-meta/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mantine-a91763c0e2 | support | workspace |  | no | . | npm | package.json | yarn.lock | typescript, javascript | yarn, typescript, jest, storybook, rolldown | Private root of the Yarn workspace: the build, release and docs scripts, the single Jest configuration and the Storybook of the packages. |
| help.mantine.dev | support | docs |  | no | apps/help.mantine.dev | npm | apps/help.mantine.dev/package.json | yarn.lock | typescript, javascript | yarn, typescript, next.js, mdx, react | Mantine help center and FAQ, a Next.js site exported as static pages. |
| docs | support | docs |  | no | apps/mantine.dev | npm | apps/mantine.dev/package.json | yarn.lock | typescript, javascript | yarn, typescript, next.js, mdx, react | The mantine.dev documentation site, a Next.js app with MDX pages exported as static pages. |
| @docs/demos | support | docs |  | no | packages/@docs/demos | npm | packages/@docs/demos/package.json | yarn.lock | typescript | yarn, typescript, react | Demos of Mantine components shown on the mantine.dev website. |
| @docs/styles-api | support | docs |  | no | packages/@docs/styles-api | npm | packages/@docs/styles-api/package.json | yarn.lock | typescript | yarn, typescript, react | Styles API data of the Mantine components, used by the documentation. |
| @mantine-tests/core | support | test |  | no | packages/@mantine-tests/core | npm | packages/@mantine-tests/core/package.json | yarn.lock | typescript | yarn, typescript, react | Shared test helpers for Mantine components (axe, render and props checks). |
| @mantine-tests/dates | support | test |  | no | packages/@mantine-tests/dates | npm | packages/@mantine-tests/dates/package.json | yarn.lock | typescript | yarn, typescript, react | Shared test helpers for the Mantine dates components. |
| @mantine/carousel | module | library |  | no | packages/@mantine/carousel | npm | packages/@mantine/carousel/package.json | yarn.lock | typescript | yarn, typescript, react | Carousel component based on Embla. |
| @mantine/charts | module | library |  | no | packages/@mantine/charts | npm | packages/@mantine/charts/package.json | yarn.lock | typescript | yarn, typescript, react | Chart components built with Recharts and Mantine. |
| @mantine/code-highlight | module | library |  | no | packages/@mantine/code-highlight | npm | packages/@mantine/code-highlight/package.json | yarn.lock | typescript | yarn, typescript, react | Code highlight components with the Mantine theme. |
| @mantine/colors-generator | module | library |  | no | packages/@mantine/colors-generator | npm | packages/@mantine/colors-generator/package.json | yarn.lock | typescript | yarn, typescript, react | Generates 10 shades of a color from a given color value. |
| @mantine/core | module | library |  | no | packages/@mantine/core | npm | packages/@mantine/core/package.json | yarn.lock | typescript | yarn, typescript, react | React components library focused on usability, accessibility and developer experience. |
| @mantine/dates | module | library |  | no | packages/@mantine/dates | npm | packages/@mantine/dates/package.json | yarn.lock | typescript | yarn, typescript, react | Calendars, date and time pickers based on Mantine components. |
| @mantine/dropzone | module | library |  | no | packages/@mantine/dropzone | npm | packages/@mantine/dropzone/package.json | yarn.lock | typescript | yarn, typescript, react | Dropzone component built with the Mantine theme and components. |
| @mantine/emoji | module | library |  | no | packages/@mantine/emoji | npm | packages/@mantine/emoji/package.json | yarn.lock | typescript | yarn, typescript, react | Emoji picker components for Mantine. |
| @mantine/emotion | module | library |  | no | packages/@mantine/emotion | npm | packages/@mantine/emotion/package.json | yarn.lock | typescript | yarn, typescript, react | Emotion bindings for Mantine. |
| @mantine/form | module | library |  | no | packages/@mantine/form | npm | packages/@mantine/form/package.json | yarn.lock | typescript | yarn, typescript, react | Form state management library for React. |
| @mantine/hooks | module | library |  | no | packages/@mantine/hooks | npm | packages/@mantine/hooks/package.json | yarn.lock | typescript | yarn, typescript, react | Collection of React hooks for state and UI management. |
| @mantine/lightbox | module | library |  | no | packages/@mantine/lightbox | npm | packages/@mantine/lightbox/package.json | yarn.lock | typescript | yarn, typescript, react | Full-screen media lightbox with carousel navigation. |
| @mantine/mcp-server | module | service |  | yes | packages/@mantine/mcp-server | npm | packages/@mantine/mcp-server/package.json | yarn.lock | typescript, javascript | yarn, typescript, node.js, model context protocol | MCP server for the Mantine documentation, served over stdio from the published documentation JSON. |
| @mantine/modals | module | library |  | no | packages/@mantine/modals | npm | packages/@mantine/modals/package.json | yarn.lock | typescript | yarn, typescript, react | Modals manager based on Mantine components. |
| @mantine/notifications | module | library |  | no | packages/@mantine/notifications | npm | packages/@mantine/notifications/package.json | yarn.lock | typescript | yarn, typescript, react | Notifications system for Mantine. |
| @mantine/nprogress | module | library |  | no | packages/@mantine/nprogress | npm | packages/@mantine/nprogress/package.json | yarn.lock | typescript | yarn, typescript, react | Navigation progress bar component. |
| @mantine/schedule | module | library |  | no | packages/@mantine/schedule | npm | packages/@mantine/schedule/package.json | yarn.lock | typescript | yarn, typescript, react | Schedule and calendar view components for Mantine. |
| @mantine/spotlight | module | library |  | no | packages/@mantine/spotlight | npm | packages/@mantine/spotlight/package.json | yarn.lock | typescript | yarn, typescript, react | Command center components for React and Mantine. |
| @mantine/store | module | library |  | no | packages/@mantine/store | npm | packages/@mantine/store/package.json | yarn.lock | typescript | yarn, typescript, react | Library to sync external state updates with React. |
| @mantine/tiptap | module | library |  | no | packages/@mantine/tiptap | npm | packages/@mantine/tiptap/package.json | yarn.lock | typescript | yarn, typescript, react | Rich text editor based on Tiptap. |
| @mantine/vanilla-extract | module | library |  | no | packages/@mantine/vanilla-extract | npm | packages/@mantine/vanilla-extract/package.json | yarn.lock | typescript | yarn, typescript, react | Vanilla Extract integration for the Mantine theme. |
| @mantinex/colors-generator | support | docs |  | no | packages/@mantinex/colors-generator | npm | packages/@mantinex/colors-generator/package.json | yarn.lock | typescript | yarn, typescript, react | Colors generator component used on the Mantine websites. |
| @mantinex/demo | support | docs |  | no | packages/@mantinex/demo | npm | packages/@mantinex/demo/package.json | yarn.lock | typescript | yarn, typescript, react | Demo base components used on the *.mantine.dev websites. |
| @mantinex/dev-icons | support | docs |  | no | packages/@mantinex/dev-icons | npm | packages/@mantinex/dev-icons/package.json | yarn.lock | typescript | yarn, typescript, react | Developer icons used on the *.mantine.dev websites. |
| @mantinex/mantine-header | support | docs |  | no | packages/@mantinex/mantine-header | npm | packages/@mantinex/mantine-header/package.json | yarn.lock | typescript | yarn, typescript, react | Components used in the headers of the *.mantine.dev websites. |
| @mantinex/mantine-logo | support | docs |  | no | packages/@mantinex/mantine-logo | npm | packages/@mantinex/mantine-logo/package.json | yarn.lock | typescript | yarn, typescript, react | Mantine logo as a React component. |
| @mantinex/mantine-meta | support | docs |  | no | packages/@mantinex/mantine-meta | npm | packages/@mantinex/mantine-meta/package.json | yarn.lock | typescript | yarn, typescript, react | Metadata for the *.mantine.dev websites. |

## 7. Edges between modules

| kind | from | to | what | at | via |
| --- | --- | --- | --- | --- | --- |
| dependency | help.mantine.dev | @mantine/code-highlight |  | apps/help.mantine.dev/package.json:13 | workspace-dependency |
| dependency | help.mantine.dev | @mantine/core |  | apps/help.mantine.dev/package.json:14 | workspace-dependency |
| dependency | help.mantine.dev | @mantine/dates |  | apps/help.mantine.dev/package.json:15 | workspace-dependency |
| dependency | help.mantine.dev | @mantine/dropzone |  | apps/help.mantine.dev/package.json:16 | workspace-dependency |
| dependency | help.mantine.dev | @mantine/form |  | apps/help.mantine.dev/package.json:17 | workspace-dependency |
| dependency | help.mantine.dev | @mantine/hooks |  | apps/help.mantine.dev/package.json:18 | workspace-dependency |
| dependency | help.mantine.dev | @mantinex/demo |  | apps/help.mantine.dev/package.json:19 | workspace-dependency |
| dependency | help.mantine.dev | @mantinex/dev-icons |  | apps/help.mantine.dev/package.json:20 | workspace-dependency |
| dependency | help.mantine.dev | @mantinex/mantine-header |  | apps/help.mantine.dev/package.json:21 | workspace-dependency |
| dependency | help.mantine.dev | @mantinex/mantine-logo |  | apps/help.mantine.dev/package.json:22 | workspace-dependency |
| dependency | help.mantine.dev | @mantinex/mantine-meta |  | apps/help.mantine.dev/package.json:23 | workspace-dependency |
| dependency | docs | @docs/demos |  | apps/mantine.dev/package.json:20 | workspace-dependency |
| dependency | docs | @docs/styles-api |  | apps/mantine.dev/package.json:21 | workspace-dependency |
| dependency | docs | @mantine/carousel |  | apps/mantine.dev/package.json:23 | workspace-dependency |
| dependency | docs | @mantine/charts |  | apps/mantine.dev/package.json:24 | workspace-dependency |
| dependency | docs | @mantine/code-highlight |  | apps/mantine.dev/package.json:25 | workspace-dependency |
| dependency | docs | @mantine/colors-generator |  | apps/mantine.dev/package.json:26 | workspace-dependency |
| dependency | docs | @mantine/core |  | apps/mantine.dev/package.json:27 | workspace-dependency |
| dependency | docs | @mantine/dates |  | apps/mantine.dev/package.json:28 | workspace-dependency |
| dependency | docs | @mantine/dropzone |  | apps/mantine.dev/package.json:29 | workspace-dependency |
| dependency | docs | @mantine/emoji |  | apps/mantine.dev/package.json:30 | workspace-dependency |
| dependency | docs | @mantine/form |  | apps/mantine.dev/package.json:31 | workspace-dependency |
| dependency | docs | @mantine/hooks |  | apps/mantine.dev/package.json:32 | workspace-dependency |
| dependency | docs | @mantine/lightbox |  | apps/mantine.dev/package.json:33 | workspace-dependency |
| dependency | docs | @mantine/modals |  | apps/mantine.dev/package.json:34 | workspace-dependency |
| dependency | docs | @mantine/notifications |  | apps/mantine.dev/package.json:35 | workspace-dependency |
| dependency | docs | @mantine/nprogress |  | apps/mantine.dev/package.json:36 | workspace-dependency |
| dependency | docs | @mantine/schedule |  | apps/mantine.dev/package.json:37 | workspace-dependency |
| dependency | docs | @mantine/spotlight |  | apps/mantine.dev/package.json:38 | workspace-dependency |
| dependency | docs | @mantine/store |  | apps/mantine.dev/package.json:39 | workspace-dependency |
| dependency | docs | @mantine/tiptap |  | apps/mantine.dev/package.json:40 | workspace-dependency |
| dependency | docs | @mantinex/demo |  | apps/mantine.dev/package.json:41 | workspace-dependency |
| dependency | docs | @mantinex/dev-icons |  | apps/mantine.dev/package.json:42 | workspace-dependency |
| dependency | docs | @mantinex/mantine-header |  | apps/mantine.dev/package.json:43 | workspace-dependency |
| dependency | docs | @mantinex/mantine-logo |  | apps/mantine.dev/package.json:44 | workspace-dependency |
| dependency | docs | @mantinex/mantine-meta |  | apps/mantine.dev/package.json:45 | workspace-dependency |
| dependency | @docs/demos | @docs/styles-api |  | packages/@docs/demos/package.json:46 | workspace-dependency |
| dependency | @docs/demos | @mantine/carousel |  | packages/@docs/demos/package.json:48 | workspace-dependency |
| dependency | @docs/demos | @mantine/charts |  | packages/@docs/demos/package.json:49 | workspace-dependency |
| dependency | @docs/demos | @mantine/code-highlight |  | packages/@docs/demos/package.json:50 | workspace-dependency |
| dependency | @docs/demos | @mantine/core |  | packages/@docs/demos/package.json:51 | workspace-dependency |
| dependency | @docs/demos | @mantine/dates |  | packages/@docs/demos/package.json:52 | workspace-dependency |
| dependency | @docs/demos | @mantine/dropzone |  | packages/@docs/demos/package.json:53 | workspace-dependency |
| dependency | @docs/demos | @mantine/emoji |  | packages/@docs/demos/package.json:54 | workspace-dependency |
| dependency | @docs/demos | @mantine/form |  | packages/@docs/demos/package.json:55 | workspace-dependency |
| dependency | @docs/demos | @mantine/hooks |  | packages/@docs/demos/package.json:56 | workspace-dependency |
| dependency | @docs/demos | @mantine/lightbox |  | packages/@docs/demos/package.json:57 | workspace-dependency |
| dependency | @docs/demos | @mantine/notifications |  | packages/@docs/demos/package.json:58 | workspace-dependency |
| dependency | @docs/demos | @mantine/nprogress |  | packages/@docs/demos/package.json:59 | workspace-dependency |
| dependency | @docs/demos | @mantine/schedule |  | packages/@docs/demos/package.json:60 | workspace-dependency |
| dependency | @docs/demos | @mantine/spotlight |  | packages/@docs/demos/package.json:61 | workspace-dependency |
| dependency | @docs/demos | @mantine/tiptap |  | packages/@docs/demos/package.json:62 | workspace-dependency |
| dependency | @docs/demos | @mantinex/demo |  | packages/@docs/demos/package.json:63 | workspace-dependency |
| dependency | @docs/demos | @mantinex/dev-icons |  | packages/@docs/demos/package.json:64 | workspace-dependency |
| dependency | @docs/demos | @mantinex/mantine-logo |  | packages/@docs/demos/package.json:65 | workspace-dependency |
| dependency | @docs/styles-api | @mantine/carousel |  | packages/@docs/styles-api/package.json:35 | workspace-dependency |
| dependency | @docs/styles-api | @mantine/charts |  | packages/@docs/styles-api/package.json:36 | workspace-dependency |
| dependency | @docs/styles-api | @mantine/code-highlight |  | packages/@docs/styles-api/package.json:37 | workspace-dependency |
| dependency | @docs/styles-api | @mantine/core |  | packages/@docs/styles-api/package.json:38 | workspace-dependency |
| dependency | @docs/styles-api | @mantine/dates |  | packages/@docs/styles-api/package.json:39 | workspace-dependency |
| dependency | @docs/styles-api | @mantine/dropzone |  | packages/@docs/styles-api/package.json:40 | workspace-dependency |
| dependency | @docs/styles-api | @mantine/emoji |  | packages/@docs/styles-api/package.json:41 | workspace-dependency |
| dependency | @docs/styles-api | @mantine/lightbox |  | packages/@docs/styles-api/package.json:42 | workspace-dependency |
| dependency | @docs/styles-api | @mantine/notifications |  | packages/@docs/styles-api/package.json:43 | workspace-dependency |
| dependency | @docs/styles-api | @mantine/nprogress |  | packages/@docs/styles-api/package.json:44 | workspace-dependency |
| dependency | @docs/styles-api | @mantine/spotlight |  | packages/@docs/styles-api/package.json:45 | workspace-dependency |
| dependency | @docs/styles-api | @mantine/tiptap |  | packages/@docs/styles-api/package.json:46 | workspace-dependency |
| dependency | @mantine-tests/core | @mantine/core |  | packages/@mantine-tests/core/package.json:39 | workspace-dependency |
| dependency | @mantine-tests/core | @mantine/hooks |  | packages/@mantine-tests/core/package.json:40 | workspace-dependency |
| dependency | @mantine-tests/dates | @mantine-tests/core |  | packages/@mantine-tests/dates/package.json:40 | workspace-dependency |
| dependency | @mantine-tests/dates | @mantine/core |  | packages/@mantine-tests/dates/package.json:41 | workspace-dependency |
| dependency | @mantine-tests/dates | @mantine/dates |  | packages/@mantine-tests/dates/package.json:42 | workspace-dependency |
| dependency | @mantine-tests/dates | @mantine/hooks |  | packages/@mantine-tests/dates/package.json:43 | workspace-dependency |
| dependency | @mantine/carousel | @mantine-tests/core |  | packages/@mantine/carousel/package.json:55 | workspace-dependency |
| dependency | @mantine/carousel | @mantine/core |  | packages/@mantine/carousel/package.json:56 | workspace-dependency |
| dependency | @mantine/carousel | @mantine/hooks |  | packages/@mantine/carousel/package.json:57 | workspace-dependency |
| dependency | @mantine/charts | @mantine-tests/core |  | packages/@mantine/charts/package.json:48 | workspace-dependency |
| dependency | @mantine/charts | @mantine/core |  | packages/@mantine/charts/package.json:49 | workspace-dependency |
| dependency | @mantine/charts | @mantine/hooks |  | packages/@mantine/charts/package.json:50 | workspace-dependency |
| dependency | @mantine/code-highlight | @mantine-tests/core |  | packages/@mantine/code-highlight/package.json:58 | workspace-dependency |
| dependency | @mantine/code-highlight | @mantine/core |  | packages/@mantine/code-highlight/package.json:59 | workspace-dependency |
| dependency | @mantine/code-highlight | @mantine/hooks |  | packages/@mantine/code-highlight/package.json:60 | workspace-dependency |
| dependency | @mantine/core | @mantine-tests/core |  | packages/@mantine/core/package.json:58 | workspace-dependency |
| dependency | @mantine/core | @mantine/hooks |  | packages/@mantine/core/package.json:59 | workspace-dependency |
| dependency | @mantine/dates | @mantine-tests/core |  | packages/@mantine/dates/package.json:58 | workspace-dependency |
| dependency | @mantine/dates | @mantine-tests/dates |  | packages/@mantine/dates/package.json:59 | workspace-dependency |
| dependency | @mantine/dates | @mantine/core |  | packages/@mantine/dates/package.json:60 | workspace-dependency |
| dependency | @mantine/dates | @mantine/hooks |  | packages/@mantine/dates/package.json:61 | workspace-dependency |
| dependency | @mantine/dropzone | @mantine-tests/core |  | packages/@mantine/dropzone/package.json:59 | workspace-dependency |
| dependency | @mantine/dropzone | @mantine/core |  | packages/@mantine/dropzone/package.json:60 | workspace-dependency |
| dependency | @mantine/dropzone | @mantine/hooks |  | packages/@mantine/dropzone/package.json:61 | workspace-dependency |
| dependency | @mantine/emoji | @mantine-tests/core |  | packages/@mantine/emoji/package.json:50 | workspace-dependency |
| dependency | @mantine/emoji | @mantine/core |  | packages/@mantine/emoji/package.json:51 | workspace-dependency |
| dependency | @mantine/emoji | @mantine/hooks |  | packages/@mantine/emoji/package.json:52 | workspace-dependency |
| dependency | @mantine/emotion | @mantine-tests/core |  | packages/@mantine/emotion/package.json:48 | workspace-dependency |
| dependency | @mantine/emotion | @mantine/core |  | packages/@mantine/emotion/package.json:49 | workspace-dependency |
| dependency | @mantine/emotion | @mantine/hooks |  | packages/@mantine/emotion/package.json:50 | workspace-dependency |
| dependency | @mantine/lightbox | @mantine-tests/core |  | packages/@mantine/lightbox/package.json:57 | workspace-dependency |
| dependency | @mantine/lightbox | @mantine/core |  | packages/@mantine/lightbox/package.json:58 | workspace-dependency |
| dependency | @mantine/lightbox | @mantine/hooks |  | packages/@mantine/lightbox/package.json:59 | workspace-dependency |
| dependency | @mantine/modals | @mantine/core |  | packages/@mantine/modals/package.json:48 | workspace-dependency |
| dependency | @mantine/modals | @mantine/hooks |  | packages/@mantine/modals/package.json:49 | workspace-dependency |
| dependency | @mantine/notifications | @mantine-tests/core |  | packages/@mantine/notifications/package.json:57 | workspace-dependency |
| dependency | @mantine/notifications | @mantine/core |  | packages/@mantine/notifications/package.json:58 | workspace-dependency |
| dependency | @mantine/notifications | @mantine/hooks |  | packages/@mantine/notifications/package.json:59 | workspace-dependency |
| dependency | @mantine/nprogress | @mantine-tests/core |  | packages/@mantine/nprogress/package.json:55 | workspace-dependency |
| dependency | @mantine/nprogress | @mantine/core |  | packages/@mantine/nprogress/package.json:56 | workspace-dependency |
| dependency | @mantine/nprogress | @mantine/hooks |  | packages/@mantine/nprogress/package.json:57 | workspace-dependency |
| dependency | @mantine/schedule | @mantine-tests/core |  | packages/@mantine/schedule/package.json:48 | workspace-dependency |
| dependency | @mantine/schedule | @mantine/core |  | packages/@mantine/schedule/package.json:49 | workspace-dependency |
| dependency | @mantine/schedule | @mantine/dates |  | packages/@mantine/schedule/package.json:50 | workspace-dependency |
| dependency | @mantine/schedule | @mantine/hooks |  | packages/@mantine/schedule/package.json:51 | workspace-dependency |
| dependency | @mantine/spotlight | @mantine-tests/core |  | packages/@mantine/spotlight/package.json:53 | workspace-dependency |
| dependency | @mantine/spotlight | @mantine/core |  | packages/@mantine/spotlight/package.json:54 | workspace-dependency |
| dependency | @mantine/spotlight | @mantine/hooks |  | packages/@mantine/spotlight/package.json:55 | workspace-dependency |
| dependency | @mantine/tiptap | @mantine-tests/core |  | packages/@mantine/tiptap/package.json:55 | workspace-dependency |
| dependency | @mantine/tiptap | @mantine/core |  | packages/@mantine/tiptap/package.json:56 | workspace-dependency |
| dependency | @mantine/tiptap | @mantine/hooks |  | packages/@mantine/tiptap/package.json:57 | workspace-dependency |
| dependency | @mantinex/colors-generator | @mantine-tests/core |  | packages/@mantinex/colors-generator/package.json:44 | workspace-dependency |
| dependency | @mantinex/colors-generator | @mantine/core |  | packages/@mantinex/colors-generator/package.json:45 | workspace-dependency |
| dependency | @mantinex/colors-generator | @mantine/hooks |  | packages/@mantinex/colors-generator/package.json:46 | workspace-dependency |
| dependency | @mantinex/demo | @mantine-tests/core |  | packages/@mantinex/demo/package.json:47 | workspace-dependency |
| dependency | @mantinex/demo | @mantine/code-highlight |  | packages/@mantinex/demo/package.json:48 | workspace-dependency |
| dependency | @mantinex/demo | @mantine/core |  | packages/@mantinex/demo/package.json:49 | workspace-dependency |
| dependency | @mantinex/demo | @mantine/hooks |  | packages/@mantinex/demo/package.json:50 | workspace-dependency |
| dependency | @mantinex/dev-icons | @mantine-tests/core |  | packages/@mantinex/dev-icons/package.json:42 | workspace-dependency |
| dependency | @mantinex/dev-icons | @mantine/core |  | packages/@mantinex/dev-icons/package.json:43 | workspace-dependency |
| dependency | @mantinex/dev-icons | @mantine/hooks |  | packages/@mantinex/dev-icons/package.json:44 | workspace-dependency |
| dependency | @mantinex/mantine-header | @mantine-tests/core |  | packages/@mantinex/mantine-header/package.json:46 | workspace-dependency |
| dependency | @mantinex/mantine-header | @mantine/core |  | packages/@mantinex/mantine-header/package.json:47 | workspace-dependency |
| dependency | @mantinex/mantine-header | @mantine/hooks |  | packages/@mantinex/mantine-header/package.json:48 | workspace-dependency |
| dependency | @mantinex/mantine-logo | @mantine-tests/core |  | packages/@mantinex/mantine-logo/package.json:44 | workspace-dependency |
| dependency | @mantinex/mantine-logo | @mantine/core |  | packages/@mantinex/mantine-logo/package.json:45 | workspace-dependency |
| dependency | @mantinex/mantine-logo | @mantine/hooks |  | packages/@mantinex/mantine-logo/package.json:46 | workspace-dependency |
| dependency | @mantine/lightbox | @mantine/store | The exact runtime declaration resolves to a workspace in yarn.lock. | packages/@mantine/lightbox/package.json:54 | workspace-dependency |
| dependency | @mantine/notifications | @mantine/store | The exact runtime declaration resolves to a workspace in yarn.lock. | packages/@mantine/notifications/package.json:53 | workspace-dependency |
| dependency | @mantine/nprogress | @mantine/store | The exact runtime declaration resolves to a workspace in yarn.lock. | packages/@mantine/nprogress/package.json:52 | workspace-dependency |
| dependency | @mantine/spotlight | @mantine/store | The exact runtime declaration resolves to a workspace in yarn.lock. | packages/@mantine/spotlight/package.json:50 | workspace-dependency |

## 8. External services and projects

| name | type | registry | used_by |
| --- | --- | --- | --- |
| Github Actions | servizio o API | github.actions | .github/workflows/npm_test.yml:1, .github/workflows/docs.yml:1 |
| Published Mantine MCP data | servizio o API |  | packages/@mantine/mcp-server/src/server.ts:9 |
| Open Collective | servizio o API |  | scripts/docs/sponsors.ts:21 |

## 9. Entry points

### main

| name | module | at |
| --- | --- | --- |
| Provider setup | @mantine/core | packages/@mantine/core/src/core/MantineProvider/MantineProvider.tsx:85 |
| Form integration | @mantine/form | packages/@mantine/form/src/use-form.ts:281 |
| Docs application | docs | apps/mantine.dev/src/pages/_app.tsx:85 |
| Help application | help.mantine.dev | apps/help.mantine.dev/src/pages/_app.tsx:30 |
| Story discovery | mantine-a91763c0e2 | .storybook/main.ts:32 |
| Node MCP binary | @mantine/mcp-server | packages/@mantine/mcp-server/bin/mcp-server.cjs:29 |

### test

| module | at |
| --- | --- |
| mantine-a91763c0e2 | jest.config.ts:8 |
| @mantine/form | packages/@mantine/form/src/tests/use-form/onSubmit.test.ts:8 |
| @mantine/mcp-server | packages/@mantine/mcp-server/src/tools.test.ts:49 |

## 10. Routes and their callers

| method | path | what | handler | caller |
| --- | --- | --- | --- | --- |
| GET | /core/button/ | Next static component documentation example. | apps/mantine.dev/src/pages/core/button.mdx:5 |  |
| GET | /q/how-can-i-contribute | Next static help centre article. | apps/help.mantine.dev/src/pages/q/how-can-i-contribute.mdx:7 |  |
| RPC | search_docs | Documentation tool exposed over stdio. | packages/@mantine/mcp-server/src/tools.ts:34 | scripts/llm/mcp-local-smoke.ts:267 |
| RPC | get_item_doc | Documentation tool exposed over stdio. | packages/@mantine/mcp-server/src/tools.ts:50 | scripts/llm/mcp-local-smoke.ts:213 |
| RPC | get_item_props | Documentation tool exposed over stdio. | packages/@mantine/mcp-server/src/tools.ts:79 | scripts/llm/mcp-local-smoke.ts:241 |
| RPC | list_items | Documentation tool exposed over stdio. | packages/@mantine/mcp-server/src/tools.ts:103 | scripts/llm/mcp-local-smoke.ts:275 |
| RPC | get_api | Documentation tool exposed over stdio. | packages/@mantine/mcp-server/src/tools.ts:121 | scripts/llm/mcp-local-smoke.ts:248 |

## 11. Calls to external services

| kind | to | caller | operation |
| --- | --- | --- | --- |
| HTTPS GET | Published Mantine MCP data | packages/@mantine/mcp-server/src/data-client.ts:67 | Fetch public documentation JSON from the configured base URL |
| HTTPS GET | Open Collective | scripts/docs/sponsors.ts:21 | Fetch public member records during docs setup |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| Browser color preference | browser localStorage | packages/@mantine/core/src/core/MantineProvider/color-scheme-managers/local-storage-manager.ts:21 | packages/@mantine/core/src/core/MantineProvider/color-scheme-managers/local-storage-manager.ts:21 | packages/@mantine/core/src/core/MantineProvider/color-scheme-managers/local-storage-manager.ts:30 |
| Notification store | in-memory store | packages/@mantine/notifications/src/notifications.store.ts:106 | packages/@mantine/notifications/src/Notifications.tsx:183 | packages/@mantine/notifications/src/notifications.store.ts:146 |
| Generated documentation data | filesystem | scripts/llm/compile-mcp-data.ts:19 | scripts/llm/mcp-local-smoke.ts:55 | scripts/llm/compile-mcp-data.ts:250 |

## 13. Configuration

| name | at |
| --- | --- |
| Yarn pin | package.json:5 |
| Node workspace pin | .nvmrc:1 |
| Yarn node linker | .yarnrc.yml:6 |
| Docs static export | apps/mantine.dev/next.config.mjs:22 |
| Help static export | apps/help.mantine.dev/next.config.mjs:13 |
| Storybook component filter | .storybook/main.ts:18 |
| Jest environment | jest.config.ts:3 |
| Documentation dataset endpoint | packages/@mantine/mcp-server/src/server.ts:9 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | whole_system | also_in | before | needs | shell | targets | surface | port | port_in | from_docs | env | runner | scope |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  |  | . | corepack, enable | ci | dichiarato | .github/workflows/npm_test.yml:20 | corepack enable | Enable Yarn through Corepack for the workspace. | not measured | yes | apps/mantine.dev/src/pages/contribute.mdx:33 |  |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | yarn | ci | dichiarato | .github/workflows/npm_test.yml:27 | run: yarn | Install workspace dependencies with the checked-in Yarn lockfile configuration. | not measured | yes | apps/mantine.dev/src/pages/contribute.mdx:34 | `[{"argv": ["corepack", "enable"], "declared_in": ".github/workflows/npm_test.yml:20", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | yarn, --frozen-lockfile | ci | dichiarato | .github/workflows/docs.yml:35 | yarn --frozen-lockfile | Install dependencies without changing the branch lockfile. | not measured | yes | .github/workflows/deploy-help-mantine-dev.yml:28, .github/workflows/publish.yml:73 | `[{"argv": ["corepack", "enable"], "declared_in": ".github/workflows/npm_test.yml:20", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | npm, run, setup | ci | dichiarato | .github/workflows/npm_test.yml:29 | npm run setup | Generate docs prop metadata and CSS exports, and fetch sponsor metadata. | not measured | yes | package.json:24, apps/mantine.dev/src/pages/contribute.mdx:35 | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}], "services": [{"name": "Open Collective public member JSON", "at": "scripts/docs/sponsors.ts:21"}]}` |  |  |  |  |  |  |  |  |  |
| prepares | mantine-a91763c0e2 |  | . | npm, run, docs:docgen | project | dichiarato | package.json:33 | "docs:docgen": "tsx scripts/docgen && npm run docs:count" | Generate declarations and docs counts. | not measured |  | apps/mantine.dev/src/pages/contribute.mdx:39 | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  |  |  |  |  |  |  |  |  |
| prepares | mantine-a91763c0e2 |  | . | npm, run, docs:sponsors | project | dichiarato | package.json:34 | "docs:sponsors": "tsx scripts/docs/sponsors" | Fetch public Open Collective sponsor metadata used by the documentation site. | not measured |  | .github/workflows/docs.yml:40 | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}], "services": [{"name": "Open Collective public member JSON", "at": "scripts/docs/sponsors.ts:21"}]}` |  |  |  |  |  |  |  |  |  |
| prepares | mantine-a91763c0e2 |  | . | npm, run, docs:codegen | project | dichiarato | package.json:35 | "docs:codegen": "tsx scripts/codegen" | Generate supporting documentation code from the repository. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  |  |  |  |  |  |  |  |  |
| prepares | mantine-a91763c0e2 |  | . | npm, run, compile:llm | project | dichiarato | package.json:78 | "compile:llm": "tsx scripts/llm/compile-llm-doc.ts" | Compile Markdown documentation for public text exports. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  |  |  |  |  |  |  |  |  |
| prepares | mantine-a91763c0e2 |  | . | npm, run, compile:mcp | project | dichiarato | package.json:80 | "compile:mcp": "tsx scripts/llm/compile-mcp-data.ts" | Compile and validate the index, section data and documents for the MCP server. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "docs:docgen"], "declared_in": "package.json:33", "root": "."}, {"argv": ["npm", "run", "compile:llm"], "declared_in": "package.json:78", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  |  |  |  |  |  |  |  |  |
| prepares | mantine-a91763c0e2 |  | . | npm, run, compile:llm:alpha | project | dichiarato | package.json:79 | "compile:llm:alpha": "LLM_DOCS_SITE_URL=https://alpha.mantine.dev tsx scripts/llm/compile-llm-doc.ts" | Generate text exports with the alpha documentation base URL. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` | yes |  |  |  |  |  |  |  |  |
| prepares | mantine-a91763c0e2 |  | . | npm, run, compile:mcp:alpha | project | dichiarato | package.json:81 | "compile:mcp:alpha": "MCP_DOCS_SITE_URL=https://alpha.mantine.dev tsx scripts/llm/compile-mcp-data.ts" | Generate MCP JSON with the alpha documentation base URL. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "docs:docgen"], "declared_in": "package.json:33", "root": "."}, {"argv": ["npm", "run", "compile:llm:alpha"], "declared_in": "package.json:79", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` | yes |  |  |  |  |  |  |  |  |
| builds |  |  | . | npm, run, build, all | ci | dichiarato | .github/workflows/npm_test.yml:31 | npm run build all | Build the workspace's package libraries, type declarations and unified CSS outputs. | not measured | yes | .github/workflows/docs.yml:37, .github/workflows/deploy-help-mantine-dev.yml:30, .github/workflows/publish.yml:77 | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  |  |  |  |  |  |  |  |  |
| builds | mantine-a91763c0e2 |  | . | npm, run, build | project | dichiarato | package.json:44 | "build": "tsx scripts/build" | With no package argument, builds all packages in dependency order. | not measured |  | apps/mantine.dev/src/pages/contribute.mdx:36 | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  | @docs/demos, @docs/styles-api, @mantine-tests/core, @mantine-tests/dates, @mantine/carousel, @mantine/charts, @mantine/code-highlight, @mantine/colors-generator, @mantine/core, @mantine/dates, @mantine/dropzone, @mantine/emoji, @mantine/emotion, @mantine/form, @mantine/hooks, @mantine/lightbox, @mantine/mcp-server, @mantine/modals, @mantine/notifications, @mantine/nprogress, @mantine/schedule, @mantine/spotlight, @mantine/store, @mantine/tiptap, @mantine/vanilla-extract, @mantinex/colors-generator, @mantinex/demo, @mantinex/dev-icons, @mantinex/mantine-header, @mantinex/mantine-logo, @mantinex/mantine-meta |  |  |  |  |  |  |  |
| builds | @mantine/mcp-server |  | . | yarn, exec, tsx, scripts/build, mcp-server | project | dichiarato | scripts/llm/mcp-local-smoke.ts:63 | yarn exec tsx scripts/build mcp-server | Build only the MCP server's compiled Node package. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  |  |  |  |  |  |  |  |  |
| starts |  | Mantine documentation | . | npm, run, dev | project | dichiarato | package.json:31 | "dev": "npm run docs" | Start the root alias for the primary docs workspace. | not measured | yes |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}, {"argv": ["npm", "run", "build", "all"], "declared_in": ".github/workflows/npm_test.yml:31", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}, {"name": "Web browser", "at": "apps/mantine.dev/src/pages/contribute.mdx:37"}]}` |  | docs | web | 7545 | apps/mantine.dev/package.json:11 |  |  |  |  |
| starts |  | Mantine documentation | . | npm, run, docs | project | dichiarato | package.json:32 | "docs": "cd apps/mantine.dev && npm run dev" | Start the primary Next.js docs development server. | not measured | yes |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}, {"argv": ["npm", "run", "build", "all"], "declared_in": ".github/workflows/npm_test.yml:31", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}, {"name": "Web browser", "at": "apps/mantine.dev/src/pages/contribute.mdx:37"}]}` |  | docs | web | 7545 | apps/mantine.dev/package.json:11 |  |  |  |  |
| starts |  | Mantine help centre | . | npm, run, hc | project | dichiarato | package.json:18 | "hc": "cd apps/help.mantine.dev && npm run dev" | Start the help centre development server. | not measured | yes |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}, {"argv": ["npm", "run", "build", "all"], "declared_in": ".github/workflows/npm_test.yml:31", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}, {"name": "Web browser", "at": "apps/mantine.dev/src/pages/contribute.mdx:37"}]}` |  | help.mantine.dev | web | 4817 | apps/help.mantine.dev/package.json:7 |  |  |  |  |
| starts |  | Storybook component catalogue | . | npm, run, storybook | project | dichiarato | package.json:29 | "storybook": "storybook dev -p 2356" | Start the component Storybook development server. | not measured | yes |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}, {"argv": ["npm", "run", "build", "all"], "declared_in": ".github/workflows/npm_test.yml:31", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}, {"name": "Web browser", "at": "apps/mantine.dev/src/pages/contribute.mdx:37"}]}` |  |  | web | 2356 | package.json:29 |  |  |  |  |
| starts |  | Storybook component catalogue | . | npm, run, storybook:worktree | project | dichiarato | package.json:30 | "storybook:worktree": "tsx scripts/storybook-worktree.ts" | Start Storybook with a worktree-local cache, no browser auto-open and a configurable port. | not measured | yes |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}, {"argv": ["npm", "run", "build", "all"], "declared_in": ".github/workflows/npm_test.yml:31", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}, {"name": "Web browser", "at": "apps/mantine.dev/src/pages/contribute.mdx:37"}]}` |  |  | web | 2358 | scripts/storybook-worktree.ts:7 |  |  |  |  |
| starts |  | Storybook component catalogue | . | npm, run, storybook | project | dichiarato | apps/mantine.dev/src/pages/contribute.mdx:48 | COMPONENT=Tooltip npm run storybook | Start Storybook filtered to the documented Tooltip example. | not measured | yes |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}, {"argv": ["npm", "run", "build", "all"], "declared_in": ".github/workflows/npm_test.yml:31", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}, {"name": "Web browser", "at": "apps/mantine.dev/src/pages/contribute.mdx:37"}]}` |  |  | web | 2356 | package.json:29 | yes | `{"COMPONENT": "Tooltip"}` |  |  |
| starts | docs | Mantine documentation | apps/mantine.dev | npm, run, dev | project | dichiarato | apps/mantine.dev/package.json:11 | "dev": "next dev -p 7545" | Start this Next.js workspace's development server directly. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}, {"argv": ["npm", "run", "build", "all"], "declared_in": ".github/workflows/npm_test.yml:31", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}, {"name": "Web browser", "at": "apps/mantine.dev/src/pages/contribute.mdx:37"}]}` |  |  | web | 7545 | apps/mantine.dev/package.json:11 |  |  |  |  |
| builds | docs | Mantine documentation | apps/mantine.dev | npm, run, build | project | dichiarato | apps/mantine.dev/package.json:6 | "build": "next build && echo 'mantine.dev' > out/CNAME && echo '' > out/.nojekyll" | Run the Next.js static export and write hosting marker files. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}, {"argv": ["npm", "run", "build", "all"], "declared_in": ".github/workflows/npm_test.yml:31", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  |  |  |  |  |  |  |  |  |
| starts | help.mantine.dev | Mantine help centre | apps/help.mantine.dev | npm, run, dev | project | dichiarato | apps/help.mantine.dev/package.json:7 | "dev": "next dev --port 4817" | Start this Next.js workspace's development server directly. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}, {"argv": ["npm", "run", "build", "all"], "declared_in": ".github/workflows/npm_test.yml:31", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}, {"name": "Web browser", "at": "apps/mantine.dev/src/pages/contribute.mdx:37"}]}` |  |  | web | 4817 | apps/help.mantine.dev/package.json:7 |  |  |  |  |
| builds | help.mantine.dev | Mantine help centre | apps/help.mantine.dev | npm, run, build | project | dichiarato | apps/help.mantine.dev/package.json:8 | "build": "next build && touch out/.nojekyll && echo 'help.mantine.dev' > out/CNAME" | Run the Next.js static export and write hosting marker files. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}, {"argv": ["npm", "run", "build", "all"], "declared_in": ".github/workflows/npm_test.yml:31", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  |  |  |  |  |  |  |  |  |
| builds | mantine-a91763c0e2 | Mantine documentation | . | npm, run, docs:build | project | dichiarato | package.json:36 | "docs:build": "npm run docs:docgen && npm run compile:llm && npm run compile:mcp && cd apps/mantine.dev && npm run build" | Regenerate declarations, compile text and MCP datasets, then build the primary documentation site. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}, {"argv": ["npm", "run", "build", "all"], "declared_in": ".github/workflows/npm_test.yml:31", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  | docs |  |  |  |  |  |  |  |
| builds | mantine-a91763c0e2 | Mantine documentation | . | npm, run, docs:build:alpha | project | dichiarato | package.json:37 | "docs:build:alpha": "npm run docs:docgen && cd apps/mantine.dev && npm run build:alpha" | Regenerate declarations and build the selected documentation site export. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}, {"argv": ["npm", "run", "build", "all"], "declared_in": ".github/workflows/npm_test.yml:31", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  | docs |  |  |  |  |  |  |  |
| builds | mantine-a91763c0e2 | Mantine documentation | . | npm, run, docs:build:v7 | project | dichiarato | package.json:83 | "docs:build:v7": "npm run docs:docgen && cd apps/mantine.dev && npm run build:v7" | Regenerate declarations and build the selected documentation site export. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}, {"argv": ["npm", "run", "build", "all"], "declared_in": ".github/workflows/npm_test.yml:31", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  | docs |  |  |  |  |  |  |  |
| builds | mantine-a91763c0e2 | Mantine documentation | . | npm, run, docs:build:v8 | project | dichiarato | package.json:84 | "docs:build:v8": "npm run docs:docgen && cd apps/mantine.dev && npm run build:v8" | Regenerate declarations and build the selected documentation site export. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}, {"argv": ["npm", "run", "build", "all"], "declared_in": ".github/workflows/npm_test.yml:31", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  | docs |  |  |  |  |  |  |  |
| builds | mantine-a91763c0e2 | Mantine help centre | . | npm, run, hc:build | project | dichiarato | package.json:19 | "hc:build": "cd apps/help.mantine.dev && npm run build" | Build help centre static files. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}, {"argv": ["npm", "run", "build", "all"], "declared_in": ".github/workflows/npm_test.yml:31", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  | help.mantine.dev |  |  |  |  |  |  |  |
| tests |  |  | . | npm, test | ci | dichiarato | .github/workflows/npm_test.yml:37 | npm test | Run format, syncpack, type, lint, docs links and Jest checks. | not measured | yes | package.json:56, apps/mantine.dev/src/pages/contribute.mdx:23, .github/workflows/publish.yml:79 | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}, {"argv": ["npm", "run", "build", "all"], "declared_in": ".github/workflows/npm_test.yml:31", "root": "."}, {"argv": ["npm", "run", "compile:llm"], "declared_in": "package.json:78", "root": "."}, {"argv": ["npm", "run", "compile:mcp"], "declared_in": "package.json:80", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  |  |  |  |  |  |  | jest | unit |
| tests | mantine-a91763c0e2 |  | . | npm, run, jest | project | dichiarato | package.json:62 | "jest": "jest" | Run all source tests with the jsdom configuration. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  | @docs/styles-api, @mantine/carousel, @mantine/charts, @mantine/code-highlight, @mantine/core, @mantine/dates, @mantine/dropzone, @mantine/emoji, @mantine/form, @mantine/hooks, @mantine/lightbox, @mantine/mcp-server, @mantine/modals, @mantine/notifications, @mantine/schedule, @mantine/spotlight, @mantine/tiptap |  |  |  |  |  | Jest | unit |
| tests | mantine-a91763c0e2 |  | . | npm, run, jest:update | project | dichiarato | package.json:63 | "jest:update": "jest --updateSnapshot" | Update Jest snapshots. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  | @docs/styles-api, @mantine/carousel, @mantine/charts, @mantine/code-highlight, @mantine/core, @mantine/dates, @mantine/dropzone, @mantine/emoji, @mantine/form, @mantine/hooks, @mantine/lightbox, @mantine/mcp-server, @mantine/modals, @mantine/notifications, @mantine/schedule, @mantine/spotlight, @mantine/tiptap |  |  |  |  |  | Jest | unit |
| tests | mantine-a91763c0e2 |  | . | npm, run, test:exports | project | dichiarato | package.json:57 | "test:exports": "tsx scripts/tests/exports" | Verify package export entries. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}, {"argv": ["npm", "run", "build", "all"], "declared_in": ".github/workflows/npm_test.yml:31", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  |  |  |  |  |  |  | tsx | integration |
| tests | mantine-a91763c0e2 |  | . | npm, run, test:esm-entrypoints | project | dichiarato | package.json:58 | "test:esm-entrypoints": "tsx scripts/tests/esm-entrypoints" | Verify generated ESM packages. | not measured |  | .github/workflows/npm_test.yml:33 | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}, {"argv": ["npm", "run", "build", "all"], "declared_in": ".github/workflows/npm_test.yml:31", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  |  |  |  |  |  |  | tsx | integration |
| tests | mantine-a91763c0e2 |  | . | npm, run, test:conflicts | project | dichiarato | package.json:59 | "test:conflicts": "tsx scripts/tests/conflicts" | Check package conflicts. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}, {"argv": ["npm", "run", "build", "all"], "declared_in": ".github/workflows/npm_test.yml:31", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  |  |  |  |  |  |  | tsx | integration |
| tests | mantine-a91763c0e2 |  | . | npm, run, test:validate-package-json | project | dichiarato | package.json:60 | "test:validate-package-json": "tsx scripts/tests/validate-package-json" | Validate distribution metadata. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}, {"argv": ["npm", "run", "build", "all"], "declared_in": ".github/workflows/npm_test.yml:31", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  |  |  |  |  |  |  | tsx | integration |
| tests | mantine-a91763c0e2 |  | . | npm, run, test:validate-packages-files | project | dichiarato | package.json:61 | "test:validate-packages-files": "tsx scripts/tests/validate-packages-files" | Validate packaged files. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "setup"], "declared_in": ".github/workflows/npm_test.yml:29", "root": "."}, {"argv": ["npm", "run", "build", "all"], "declared_in": ".github/workflows/npm_test.yml:31", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  |  |  |  |  |  |  | tsx | integration |
| tests | mantine-a91763c0e2 |  | . | npm, run, jest, @mantine/charts | project | dichiarato | AGENTS.md:15 | npm run jest @mantine/charts | Run the documented Jest filter for chart tests. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  | @mantine/charts |  |  |  | yes |  | Jest | unit |
| tests | @mantine/mcp-server |  | . | npm, run, mcp:smoke:local | project | dichiarato | package.json:82 | "mcp:smoke:local": "npm run compile:mcp && yarn exec tsx scripts/build mcp-server && tsx scripts/llm/mcp-local-smoke.ts" | Compile MCP JSON and the server, launch an internal local data server, then exercise the server's stdio protocol. | not measured |  |  | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}, {"argv": ["npm", "run", "docs:docgen"], "declared_in": "package.json:33", "root": "."}, {"argv": ["npm", "run", "compile:llm"], "declared_in": "package.json:78", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` |  |  |  | 8787 | scripts/llm/mcp-local-smoke.ts:10 |  |  | Node.js stdio smoke test | integration |
| starts | @mantine/mcp-server |  | packages/@mantine/mcp-server | node, bin/mcp-server.cjs | convention | dichiarato | packages/@mantine/mcp-server/package.json:44 | "bin": "./bin/mcp-server.cjs" | Installed package entry point for a local MCP client over stdio. Default data source is the hosted documentation JSON. | not measured |  |  | `[{"root": ".", "argv": ["yarn", "exec", "tsx", "scripts/build", "mcp-server"], "declared_in": "scripts/llm/mcp-local-smoke.ts:63"}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}], "services": [{"name": "Published Mantine MCP data", "at": "packages/@mantine/mcp-server/src/server.ts:9"}]}` |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | rests_on | before | needs | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | mantine-a91763c0e2 | . | node, --inspect-brk, node_modules/jest/bin/jest.js, --runInBand, packages/@mantine/form/src/tests/use-form/onSubmit.test.ts | proposal | proposto | Pause a single form test in the Node inspector. | Jest is the test runner and its serial mode keeps the test in the inspector process. | package.json:62, jest.config.ts:3, packages/@mantine/form/src/tests/use-form/onSubmit.test.ts:8 | `[{"argv": ["yarn"], "declared_in": ".github/workflows/npm_test.yml:27", "root": "."}]` | `{"tools": [{"name": "Node.js developer pin", "at": ".nvmrc:1"}, {"name": "Yarn 4.18.1", "at": "package.json:5"}, {"name": "npm", "at": "package.json:17"}]}` | not measured |

## 16. Environment variables and credentials

| name | what | units | secret | required | used_for | read_in | default_in |
| --- | --- | --- | --- | --- | --- | --- | --- |
| COMPONENT | Optional Storybook filter for the component and its demo stories. | mantine-a91763c0e2 | no | no | starts | .storybook/main.ts:18 | .storybook/main.ts:19 |
| CACHE_DIR | Worktree wrapper places the Storybook cache under this checkout. | mantine-a91763c0e2 | no | no | starts | scripts/storybook-worktree.ts:11 | scripts/storybook-worktree.ts:4 |
| LLM_DOCS_SITE_URL | Base URL for text exports and a fallback for MCP output. | docs | no | no | builds, prepares | scripts/llm/compile-llm-doc.ts:44, scripts/llm/compile-mcp-data.ts:13 | scripts/llm/compile-llm-doc.ts:44 |
| MCP_DOCS_SITE_URL | Override the docs base used in the generated MCP dataset. | docs | no | no | builds, prepares | scripts/llm/compile-mcp-data.ts:12 | scripts/llm/compile-mcp-data.ts:14 |
| MCP_HELP_SITE_URL | Override the help centre base used for FAQ links in MCP output. | docs | no | no | builds, prepares | scripts/llm/compile-mcp-data.ts:16 | scripts/llm/compile-mcp-data.ts:16 |
| MANTINE_MCP_DATA_URL | Use a different documentation JSON base. The smoke test points to its own local server. | @mantine/mcp-server | no | no | starts, tests | packages/@mantine/mcp-server/src/server.ts:9 | packages/@mantine/mcp-server/src/server.ts:9 |
| MANTINE_MCP_TIMEOUT_MS | Timeout in milliseconds for fetching documentation JSON. | @mantine/mcp-server | no | no | starts, tests | packages/@mantine/mcp-server/src/server.ts:8 | packages/@mantine/mcp-server/src/server.ts:8 |
| MCP_SMOKE_PORT | Port for the smoke test's loopback static server. | @mantine/mcp-server | no | no | tests | scripts/llm/mcp-local-smoke.ts:10 | scripts/llm/mcp-local-smoke.ts:10 |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Consumer usage | The library provides reusable React components and hooks. Their application's runtime and remote services are chosen by the consumer. |

### Of the graph

| what | why |
| --- | --- |
| Consumer installations | Applications select their own workspace and React peers. The reference covers Mantine source and first-party docs tools. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| mantine-a91763c0e2 | Package release and deployment | Publishing and static hosting use separate CI workflows and are outside the mapped local development commands. | other_kind |
|  | Standalone format, type, lint and link diagnostics. | Root package.json:56 runs these checks alongside Jest in the composite npm test workflow. | other_kind |
|  | Local catalogue or documentation login | The mapped Storybook, docs and MCP surfaces are available without application sign-in. | no_login |
